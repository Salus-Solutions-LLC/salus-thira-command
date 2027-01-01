"""One owner request per public topic and cycle. No subscription or access changes."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
import re
from typing import Literal

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from salcapa_flywheel import digest, NO_STORE, ORG, require
from salcapa_flywheel_organizations import Organization
from salus_staff_internal import internal_assignment

PATH = "/api/admin/discovery/campaign/production"
STEPS = ("intro", "interview", "paper", "board", "panel", "after_action")
MEDIA = {"interview", "panel"}
# A completed phase is its own checkpoint. An interrupted side effect never retries itself.
PHASES = (
    ("intro", "research"), ("intro", "compose"), ("intro", "edit"), ("intro", "release"),
    ("interview", "prepare"), ("interview", "recording"), ("interview", "cut"), ("interview", "release"),
    ("paper", "research"), ("paper", "challenge"), ("paper", "compose"), ("paper", "edit"), ("paper", "release"),
    ("board", "compose"), ("board", "edit"), ("board", "release"), ("board", "themes"),
    ("panel", "prepare"), ("panel", "recording"), ("panel", "cut"), ("panel", "release"),
    ("after_action", "compose"), ("after_action", "edit"), ("after_action", "release"),
)
STATES = {"ready", "busy", "paused", "setup", "budget", "recording", "captions", "themes", "clearance",
          "uncertain", "complete", "changed", "evidence"}
WAIT = {"setup", "budget", "recording", "captions", "themes", "clearance", "evidence"}


class RequestPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    key: str = Field(min_length=1, max_length=128)
    organization: Organization
    revision: int = Field(ge=0)
    turn: int = Field(gt=0)
    fill_all: bool = False
    action: Literal["start", "read", "continue", "pause", "resume", "verify"]
    checkpoint: str = Field(default="", pattern=r"^(?:[0-9a-f]{64})?$")


class WaitFor(Exception):
    """No outbound action occurred. Never use this after an ambiguous side effect."""
    def __init__(self, state):
        if state not in WAIT:
            raise ValueError("Not a safe pause")
        self.state = state


def scoped(tid, org, key, turn):
    # Independent of the public work-item keys and the revision. Editing cannot
    # create another paid run or repeat a release in the same cycle.
    return json.dumps(["guided-cycle-v1", tid, org, key, turn], separators=(",", ":"))


def has_manual(conn, tid, org, key, turn):
    """Include earlier topic revisions. A private question is not a release."""
    prefix = json.dumps([tid, org, key], separators=(",", ":"))[:-1] + ","
    for row in conn.execute("SELECT scope FROM discovery_work WHERE tenant_id=? AND scope LIKE ?",
                            (tid, prefix+"%")).fetchall():
        bound = json.loads(row["scope"])
        if (len(bound) == 8 and bound[:3] == [tid, org, key] and bound[4] == turn
                and bound[5] in STEPS and bound[6] == "step"):
            return True
    return False


def moment():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def lock(conn, tid):
    if getattr(conn, "backend", "") == "postgres":
        conn.execute("SELECT id FROM tenants WHERE id=? FOR UPDATE", (tid,)).fetchone()
    else:
        conn.execute("BEGIN IMMEDIATE")


def get_job(conn, tid, scope):
    r = conn.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?", (tid, scope)).fetchone()
    if not r:
        return None, ""
    job = json.loads(r["content"])
    require(r["state"] == job["state"] and r["fingerprint"] == digest([scope, job])
            and r["author"] == job["owner"] and not r["reviewer"], code=409)
    return job, r["fingerprint"]


def save(conn, tid, scope, job, prior):
    job["serial"] += 1
    job["updated"] = moment()
    version = digest([scope, job])
    content = json.dumps(job, ensure_ascii=False, separators=(",", ":"))
    require(len(content.encode()) <= 1_000_000, code=422)
    if not prior:
        result = conn.execute("""INSERT INTO discovery_work
            (tenant_id,scope,state,fingerprint,content,route,author,reviewer,receipt,created)
            VALUES (?,?,?,?,?,'{}',?,NULL,'{}',?) ON CONFLICT(tenant_id,scope) DO NOTHING""",
                              (tid, scope, job["state"], version, content, job["owner"], job["created"]))
    else:
        result = conn.execute("""UPDATE discovery_work SET state=?,fingerprint=?,content=?
            WHERE tenant_id=? AND scope=? AND fingerprint=? AND author=?""",
                              (job["state"], version, content, tid, scope, prior, job["owner"]))
    require(result.rowcount == 1, "Refresh the Flywheel before continuing.", 409)
    return version


def phase_for(job):
    if job.get("changes"):
        step,task=job["changes"][0]
        require((step=="intro" and (task=="recheck" or
                (job.get("fill_all") and task in ("explore","contrast","populate")))) or
                (step in STEPS and task=="amend" and step in job["materials"]),code=409)
        return step,task
    return PHASES[job["index"]] if job["index"]<len(PHASES) else (STEPS[-1],"done")


def public_status(job, version, changed=False):
    if not job:
        return {"state":"idle", "checkpoint":"", "finished":[], "step":"intro"}
    step,phase=phase_for(job)
    from salcapa_flywheel_notes import display
    def preview(pieces):
        return {k:{n:v[n] for n in ("fields","body","sources","impact") if n in v} for k,v in pieces.items()}
    # Staff only. Never return private media locations, publisher bindings or raw
    # service responses. The browser cannot supply fields, sources or permissions.
    from salcapa_flywheel_research import view
    return {**({} if changed else view(job)), "state":"changed" if changed else "verifying" if phase=="release" and job["state"]=="uncertain" else job["state"], "checkpoint":version,
            "step":step, "phase":phase, "finished":list(job["receipts"]),
            "created":job["created"], "updated":job["updated"], "paper_due":job["paper_due"],
            "drafts":preview(job["materials"]),"corrections":preview(job.get("corrections",{})),
            "influence":display(job.get("directions",{})),"pending_updates":len(job.get("changes",[]))}


def step_forward(job, output):
    step,phase=phase_for(job)
    require(type(output) is dict and output, code=409)
    if job.get("changes"):
        if phase in {"explore", "recheck"}:
            job["first_pass"] = "research" if phase == "explore" else "recheck"
            job["evidence"]["intro."+job["first_pass"]] = output
        elif phase == "contrast":
            job["evidence"]["intro.contrast"] = output
        elif phase == "populate":
            job["field_plan"] = output
            # The first search already covers the introduction. Do not charge twice.
            if job["index"] == 0:
                job["index"] = 1
            job["changes"].pop(0)
            job["state"] = "ready" if job["changes"] else "paused"
            return
        elif step in job["receipts"] or step in job["recording"]:
            # An interview already held and an issued article are historical evidence.
            # A new draft is a proposed follow-up only. Do not replay a release.
            job["corrections"][step]=output
        else:
            job["materials"][step]=output
        job["changes"].pop(0)
        job["state"]="ready" if job["changes"] or job["index"]<len(PHASES) else "complete"
        return
    if phase=="recording" and output.get("draft_caption"):
        info=output["draft_caption"]
        require(job.get("transcript_approval") and re.fullmatch("[a-f0-9]{64}",info["draft"]),code=409)
        job.setdefault("caption_drafts",{})[step]=info
        job.pop("transcript_approval",None)
        job["state"]="captions"
        return
    if phase in ("research", "challenge"):
        job["evidence"][step+"."+phase] = output
    elif phase in ("prepare","compose","edit"):
        job["materials"][step] = output
    elif phase == "themes":
        job["themes"] = output
    elif phase in ("recording","cut"):
        job[phase][step] = output
    elif phase == "release":
        require(output.get("verified") is True and output.get("step") == step
                and re.fullmatch("[a-f0-9]{64}", output.get("version", "")), code=409)
        job["receipts"][step] = output
    else:
        raise ValueError("Unknown phase")
    job["index"] += 1
    job["state"] = "complete" if job["index"] == len(PHASES) else "ready"


def eligible(ctx, row, catalog):
    org = row.get("organization")
    topic = catalog.get(row["key"])
    return bool(org in ORG and topic and topic.get("organization") == org
                and row["content"] == topic["content"] and row["status"] == "public"
                and os.getenv(f"SALUS_FLY_{ctx['tenant_id']}_{ctx['user_id']}_{org.upper()}") == "owner")


def register(core, catalog, authorized, enabled, history, initial):
    if not hasattr(core, "flywheel_producer"):
        from salcapa_flywheel_producer import Producer
        core.flywheel_producer = Producer(core, catalog)

    @core.app.post(PATH)
    def production(q: RequestPlan, request: Request):
        enabled()
        require(not q.fill_all or q.action=="start", code=422)
        ctx = authorized(request, True)
        tid, uid = ctx["tenant_id"], ctx["user_id"]
        scope = scoped(tid, q.organization, q.key, q.turn)
        topic = catalog.get(q.key)
        require(topic and topic.get("organization") == q.organization)
        conn = core.db()

        def check_scope():
            enabled()
            require(not core.protected_member_request(request)
                    and getattr(request.state, "level1a_report_tenant_id", None) is None)
            internal_assignment(conn, ctx, request, vars(core))
            items = history(conn, tid, q.key)
            require(items and eligible(ctx, items[0], catalog))
            row = items[0]
            review = row.get("campaign") or initial()
            require(review.get("sequence") == "editorial" and not review["closed"] and not review["parked"]
                    and review["turn"] == q.turn and row["revision"] == q.revision,
                    "The topic changed. Refresh the Flywheel.", 409)
            return review

        def commit(job, old, action):
            new = save(conn, tid, scope, job, old)
            core.audit(conn, "FLY_CYCLE_"+action.upper(), "flywheel_cycle", uid,
                       digest([scope, job["index"], new]), core.actor(request), tenant_override=tid)
            conn.commit()
            return new

        def report(job, version, changed=False):
            return JSONResponse(public_status(job, version, changed), headers=NO_STORE)

        try:
            lock(conn, tid)
            review = check_scope()
            job, old = get_job(conn, tid, scope)
            if job:
                require(job["owner"] == uid)
                if job["source"] != digest(topic["content"]) or job["revision"] != q.revision:
                    return report(job, old, True)
            if not job and q.action=="read" and q.checkpoint:
                require(False,"Reopen the Flywheel.",409)
            if q.action == "read" or (job and q.action == "start"):
                return report(job, old)
            if not job:
                require(q.action == "start" and not q.checkpoint, code=409)
                if has_manual(conn, tid, q.organization, q.key, q.turn):
                    return JSONResponse({"state":"manual", "checkpoint":"", "finished":[], "step":"intro"},
                                        headers=NO_STORE)
                started = datetime.now(timezone.utc).replace(microsecond=0)
                from salcapa_flywheel_notes import plan
                job = dict(tenant=tid, organization=q.organization, topic=q.key, turn=q.turn,
                           directions=plan(review), changes=[], corrections={},
                           revision=q.revision, source=digest(topic["content"]), owner=uid,
                           serial=0, index=0, state="ready", created=started.isoformat(), materials={}, evidence={},
                           paper_due=(started+timedelta(hours=24)).isoformat(),
                           receipts={}, themes={}, recording={}, cut={}, reserves={})
                if q.fill_all:
                    job.update(fill_all=True, changes=[["intro", op] for op in ("explore","contrast","populate")])
                if not runtime_available(core, ctx, job):
                    return JSONResponse({"state":"setup", "checkpoint":"", "finished":[], "step":"intro"},
                                        headers=NO_STORE)
                return report(job, commit(job, old, "requested"))
            if q.action == "verify":
                if (q.checkpoint != old or job["state"] not in {"uncertain","busy"}
                        or phase_for(job)[1]!="release"):
                    return report(job,old)
                # Receipt checks are read-only at the destination. No model,
                # upload, group post, email or extra issue can run here.
                runner = getattr(core,"flywheel_producer",None)
                if not runner or not hasattr(runner,"exchange"):
                    return report(job,old)
                try:
                    found = runner.exchange.reconcile(conn,job,phase_for(job)[0])
                except (WaitFor, ValueError, OSError, KeyError, PermissionError, TypeError):
                    return report(job,old)
                if not found:
                    return report(job,old)
                check_scope()
                step_forward(job,found)
                return report(job,commit(job,old,"verified"))
            if q.checkpoint != old or job["state"] in {"busy", "complete", "uncertain"}:
                return report(job, old)
            if q.action == "pause":
                job["state"] = "paused"
                return report(job, commit(job, old, "paused"))
            if q.action == "resume":
                require(job["state"] in WAIT | {"paused"}, code=409)
                job["state"] = "ready" if runtime_available(core, ctx, job) else "setup"
                return report(job, commit(job, old, "resumed"))
            require(q.action == "continue" and job["state"] == "ready", code=409)
            # Reserve and claim before work. A concurrent click can only read this claim.
            runner = getattr(core, "flywheel_producer", None)
            try:
                if not runtime_available(core, ctx, job):
                    raise WaitFor("setup")
                cost_class = runner.reserve(conn, ctx, job, phase_for(job))
                if cost_class == "research" or cost_class == "author":
                    core.audit(conn, "STAFF_AI_REQUEST", "flywheel_cycle", uid, digest([scope, old]),
                               core.actor(request), tenant_override=tid)
            except WaitFor as pending:
                job["state"] = pending.state
                return report(job, commit(job, old, pending.state))
            job["state"] = "busy"
            claim = commit(job, old, "claimed")

            def current():
                try:
                    check_scope()
                    record, tag = get_job(conn, tid, scope)
                    return bool(record and record["state"] == "busy" and tag == claim)
                finally:
                    conn.rollback()

            try:
                # The service receives only public topic fields and its own checkpoints.
                # It never receives manual notes or a browser-supplied destination.
                if not current():
                    raise PermissionError
                result = runner.execute(ctx, json.loads(json.dumps(job)), topic["content"], current)
                step_forward(job, result)
            except WaitFor as pending:
                job["state"] = pending.state
            except Exception:
                job["state"] = "uncertain"
            conn.rollback()
            lock(conn, tid)
            check_scope()
            return report(job, commit(job, claim, job["state"]))
        except PermissionError:
            raise HTTPException(403, "Production is restricted to the assigned owner.", headers=NO_STORE) from None
        finally:
            conn.close()


def runtime_available(core, ctx, job):
    producer = getattr(core, "flywheel_producer", None)
    return bool(producer and producer.available(ctx, job) is True)
