"""Staff program planning. Isolated from public publishing and external schedulers."""
import hashlib
import re as _subscription_re
import json
import os
from salcapa_newsletter import Issue, render
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import httpx
from defusedxml import ElementTree
from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator

CENTRAL = ZoneInfo("America/Chicago")
TABLE = """CREATE TABLE IF NOT EXISTS program_events (
 tenant_id INTEGER NOT NULL, seq INTEGER NOT NULL, kind TEXT NOT NULL,
 item TEXT NOT NULL, actor_id INTEGER NOT NULL, stamp TEXT NOT NULL,
 payload TEXT NOT NULL, PRIMARY KEY (tenant_id,seq))"""
STEPS = {"Inbox": ["Review", "Archived"], "Review": ["Inbox", "Approved", "Archived"],
         "Approved": ["Review", "Scheduled", "Archived"],
         "Scheduled": ["Review", "Delivered", "Archived"], "Delivered": ["Archived"],
         "Archived": ["Inbox"]}
FORMATS = ["Talk", "Newsletter", "Panel", "Workshop", "Tour", "Exercise", "Other"]
SOURCES = ["Discovery", "FTC", "CISA"]
Text = lambda: Field(default="", max_length=1200)


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=2, max_length=160)
    owner: str = Field(min_length=1, max_length=100)
    focus: str = Text()
    sources: list[Literal["Discovery", "FTC", "CISA"]] = Field(default_factory=list, max_length=3)
    cadence: Literal["Manual", "Daily", "Weekly"] = "Manual"
    weekday: int = Field(default=0, ge=0, le=6)
    clock: str = Field(default="10:00", pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")
    profile: str = Field(default="", max_length=32)
    category: Literal["Talk", "Newsletter", "Panel", "Workshop", "Tour", "Exercise", "Other"] = "Talk"
    priority: Literal["High", "Normal", "Low"] = "Normal"
    pitch: str = Text()
    benefit: str = Text()
    source: str = Text()
    speaker: str = Text()
    activity: str = Text()
    notes: str = Text()
    planned: date | None = None
    checked: bool = False
    issue: Issue | None = None
    learn: bool = True
    response: Literal["Unknown","Useful","Needs work"] = "Unknown"
    highlight: str = Field(default="", max_length=155)
    attendance: int | None = Field(default=None, ge=0, le=1000000)

    @field_validator("source")
    @classmethod
    def public_reference(cls, value):
        if value:
            u = urlsplit(value)
            if u.scheme != "https" or not u.hostname or u.username is not None or "\\" in value:
                raise ValueError("Use a public HTTPS reference.")
        return value


class Change(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["profile", "idea", "transition", "scan"]
    version: int = Field(ge=0)
    key: str = Field(default="", pattern=r"^[a-f0-9]{0,24}$")
    target: str = Field(default="", max_length=24)
    data: Record | None = None
    evidence: str = Field(default="", max_length=240)


def preference_page(tid, profile):
    """Resolve a reviewed public entry point, never a recipient-specific URL."""
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError()
        return dict(pairs)
    try:
        pages = json.loads(os.getenv("SALUS_NEWSLETTER_PAGES", "{}"), object_pairs_hook=unique)
        if not isinstance(pages, dict):
            return None
        used = set()
        for key, url in pages.items():
            if not _subscription_re.fullmatch(r"[1-9][0-9]*:[a-f0-9]{24}", key):
                return None
            if not isinstance(url, str) or len(url) > 300 or not _subscription_re.fullmatch(
                    r"https://(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}"
                    r"(?:/[a-z0-9][a-z0-9_-]{0,63})+/?", url):
                return None
            if url.rstrip("/") in used:
                return None
            used.add(url.rstrip("/"))
        return pages.get(f"{tid}:{profile}")
    except (ValueError, RecursionError):
        return None


def identity(*parts):
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:24]


def collect(source):
    if source == "Discovery":
        for row in json.loads(Path(__file__).with_name("discovery_catalog.json").read_text("utf8")):
            yield row["title"], row["board"], row.get("summary", "")
        return
    url = {"FTC": "https://www.ftc.gov/feeds/press-release.xml",
           "CISA": "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"}[source]
    with httpx.stream("GET", url, timeout=10, follow_redirects=False) as result:
        result.raise_for_status()
        buf = bytearray()
        for chunk in result.iter_bytes(65536):
            buf.extend(chunk)
            if len(buf) > 8000000:
                raise ValueError("Feed exceeds limit")
    if source == "FTC":
        for node in ElementTree.fromstring(bytes(buf)).findall(".//item"):
            yield node.findtext("title"), node.findtext("link"), node.findtext("pubDate", "")
    else:
        for item in sorted(json.loads(buf)["vulnerabilities"], key=lambda x:x["dateAdded"], reverse=True)[:80]:
            yield item["vulnerabilityName"], url + "#" + item["cveID"], item["dateAdded"]


def lessons(p, rows):
    """One current rating per delivered item. Never compare raw attendance across programs."""
    result = dict(count=0, preferred="", section="", terms=[], enabled=p.get("learn",True))
    if not result["enabled"]:
        return result
    import collections
    from collections import Counter
    votes = collections.defaultdict(Counter)
    recent = sorted((r for r in rows.values() if r["kind"] == "idea" and
                     r["profile"] == p["key"] and r["status"] == "Delivered" and
                     r.get("response","Unknown") != "Unknown"),
                    key=lambda r:r["revision"], reverse=True)[:24]
    result["count"] = len(recent)
    for r in recent:
        value = r["response"]
        votes["preferred"][r["category"],value] += 1
        if r.get("highlight") and r["category"]=="Newsletter":
            votes["section"][r["highlight"],value] += 1
        for term in set(t.strip().casefold() for t in p["focus"].split(",") if t.strip()):
            if term in r["title"].casefold():
                votes["terms"][term,value] += 1
    for field, tally in votes.items():
        scores = [(n-tally[k,"Needs work"],k) for (k,v),n in tally.items()
                  if v=="Useful" and n>=3 and n>=3*tally[k,"Needs work"]]
        scores.sort(reverse=True)
        if field=="terms":
            result[field]=[k for _,k in scores[:3]]
        elif scores and (len(scores)==1 or scores[0][0]>scores[1][0]):
            result[field]=scores[0][1]
    return result


def scan(p, rows, read):
    terms = [t.strip().casefold() for t in p["focus"].split(",") if t.strip()]
    seen = {x["source"] for x in rows.values() if x["kind"] == "idea" and x["profile"] == p["key"]}
    learned = lessons(p, rows)
    batch, coverage = {}, {}
    for name in p["sources"]:
        count = 0
        try:
            for title, link, detail in read(name):
                if not title or not link:
                    continue
                count += 1
                if link in seen or not any(t in (title + " " + detail).casefold() for t in terms):
                    continue
                key = identity("idea", p["key"], " ".join(title.split()).casefold()[:160])
                if key in rows or key in batch:
                    continue
                idea = Record(category=learned["preferred"] or "Talk", title=" ".join(title.split())[:160], owner=p["owner"], profile=p["key"],
                              source=link, notes=(name+" • "+detail)[:1100])
                batch[key] = dict(idea.model_dump(mode="json"), status="Inbox")
                seen.add(link)
                if len(batch) >= 15:
                    break
            coverage[name] = f"{count} checked" if count else "Empty feed"
        except Exception:
            coverage[name] = "Failed"
        if len(batch) >= 15:
            break
    for name in p["sources"]:
        coverage.setdefault(name, "Deferred at batch limit")
    # Prioritize matches without removing novel topics or changing approval status.
    batch = dict(sorted(batch.items(), key=lambda item: not any(
        t in item[1]["title"].casefold() for t in learned["terms"])))
    return batch, coverage


def state(db, tid, history=""):
    rows, runs, changes, seq = {}, [], [], 0
    for r in db.execute("SELECT * FROM program_events WHERE tenant_id=? ORDER BY seq", (tid,)):
        seq = r["seq"]
        data = dict(json.loads(r["payload"]), kind=r["kind"], key=r["item"], updated=r["stamp"],
                    revision=seq, actor=r["actor_id"])
        if history and history == r["item"]:
            changes.append(data)
        if r["kind"] != "run":
            data.setdefault("learn",True)
            data.setdefault("response","Unknown")
            data.setdefault("highlight","")
        if r["kind"] == "run":
            runs.append(data)
        else:
            rows[r["item"]] = data
    return rows, runs, changes[::-1], seq


def fail(message="Records changed. Refresh and try again.", code=409):
    raise HTTPException(code, message)


def update(core, tid, uid, actor, change, read=collect, slot="", now=None):
    db = core.db()
    try:
        db.execute(TABLE)
        rows, runs, _, seq = state(db, tid)
        if change.version != seq:
            fail()
        stamp = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
        key, action = change.key, change.action
        old = rows.get(key)
        if key and not old:
            fail("Unknown item.", 404)

        def append(kind, item, payload):
            nonlocal seq
            seq += 1
            result = db.execute("""INSERT INTO program_events
              (tenant_id,seq,kind,item,actor_id,stamp,payload) VALUES (?,?,?,?,?,?,?)
              ON CONFLICT(tenant_id,seq) DO NOTHING""",
              (tid, seq, kind, item, uid, stamp, json.dumps(payload)))
            if result.rowcount != 1:
                fail()
            core.audit(db, "PROGRAM_"+kind.upper(), "program_event", None,
                       f"item={item} revision={seq} action={action}", actor, tenant_override=tid)

        if change.evidence and (action != "transition" or change.target != "Delivered"):
            fail("Only record evidence at delivery.", 422)
        if action == "scan":
            if not old or old["kind"] != "profile" or old["status"] != "Active":
                fail("Select an active profile.")
            if slot and any(r["profile"] == key and r["slot"] == slot for r in runs):
                return
            batch, coverage = scan(old, rows, read)
            for k, item in batch.items():
                append("idea", k, item)
            append("run", identity(key, seq), dict(profile=key, coverage=coverage, count=len(batch), slot=slot))
        elif action == "transition":
            if not old:
                fail("Choose a record.", 422)
            target = change.target
            transitions = STEPS if old["kind"] == "idea" else {
                "Active": ["Paused", "Archived"], "Paused": ["Active","Archived"], "Archived": ["Paused"]}
            if target not in transitions[old["status"]]:
                fail("Invalid stage change.")
            page_ref = old.get("preference_ref", "")
            if target in ("Inbox", "Review"):
                page_ref = ""
            if target == "Approved" and old["category"] == "Newsletter":
                if not old["issue"] or not old["planned"]:
                    fail("Complete the issue and publication date first.", 422)
                page = preference_page(tid, old["profile"])
                if not page:
                    fail("Verify this organization's subscription page before approval.")
                page_ref = identity(tid, old["profile"], page)
                render(old["title"], Issue.model_validate(old["issue"]), date.fromisoformat(old["planned"]), preferences=page)
            if target == "Approved" and not all(old[k] for k in ("pitch","benefit","source","checked")):
                fail("Add a pitch, benefit, reference and human review first.", 422)
            if target == "Delivered" and (len(change.evidence.strip()) < 5 or "@" in change.evidence
                                          or any(ord(c) < 32 for c in change.evidence)):
                fail("Enter a delivery record reference without addresses.", 422)
            if target == "Scheduled" and old["category"] == "Newsletter":
                page = preference_page(tid, old["profile"])
                if not page or page_ref != identity(tid, old["profile"], page):
                    fail("Verify the subscription page and approve this edition again.")
            if target == "Scheduled" and not old["planned"]:
                fail("Set the event date before scheduling.", 422)
            if target == "Archived" and old["kind"] == "profile" and any(
                    v["profile"] == key and v["status"] not in ("Archived","Delivered") for v in rows.values()):
                fail("Resolve active ideas before archiving this profile.")
            if old["kind"] == "idea" and target not in ("Archived","Delivered") and rows[old["profile"]]["status"] == "Archived":
                fail("Restore the profile first.")
            append(old["kind"], key, dict(Record.model_validate({k:old[k] for k in Record.model_fields}).model_dump(mode="json"),
                                           status=target, preference_ref=page_ref, delivery_evidence=(change.evidence.strip() if target=="Delivered"
                                           else "" if target=="Inbox" else old.get("delivery_evidence","")), response="Unknown" if target=="Inbox" else old["response"],
                                           highlight="" if target=="Inbox" else old["highlight"], checked=False if target in ("Inbox","Review") else old["checked"]))
        else:
            if not change.data or (old and (old["kind"] != action or old["status"] == "Archived")):
                fail("Select an editable record.", 422)
            data = change.data.model_dump(mode="json")
            if any(ord(c)<32 for c in data["title"]):
                fail("Use a single-line title.", 422)
            if data["issue"] and (action!="idea" or data["category"]!="Newsletter"):
                fail("Select newsletter format.", 422)
            if data["response"]!="Unknown" or data["highlight"]:
                if not old or old["status"]!="Delivered" or not old.get("delivery_evidence") or not data["notes"]:
                    fail("Record evidence on a delivered item before rating it.",422)
                if data["highlight"] and (data["response"]=="Unknown" or not data["issue"] or
                        data["highlight"] not in [x["heading"] for x in data["issue"]["sections"]]):
                    fail("Choose a section from the rated issue.",422)
            if action == "profile":
                if data["profile"] or not data["focus"].strip(" ,") or not data["sources"]:
                    fail("Choose sources and comma-separated terms.", 422)
                status = old["status"] if old else "Paused"
            else:
                profile = rows.get(data["profile"])
                if not profile or profile["kind"] != "profile" or profile["status"] == "Archived":
                    fail("Select an available profile.", 422)
                status = old["status"] if old else "Inbox"
                if old and old["profile"] != data["profile"]:
                    fail("Profile cannot change.")
                if status == "Delivered" and any(old[k]!=data[k] for k in data if k not in ("notes","attendance","response","highlight")):
                    fail("Only outcomes and feedback may change after delivery.")
                if status in ("Approved", "Scheduled"):
                    status, data["checked"] = "Review", False
            norm = lambda s:" ".join(s.split()).casefold()
            if any(k!=key and v["kind"]==action and v["profile"]==data["profile"] and
                   norm(v["title"])==norm(data["title"]) for k,v in rows.items()):
                fail("Title exists. Open the existing record, including archived items.")
            key = key or identity(action, data["profile"], norm(data["title"]))
            if key in rows and not old:
                fail("Title is reserved. Edit the existing record.")
            append(action, key, dict(data, status=status, delivery_evidence=old.get("delivery_evidence","") if old else ""))
        db.commit()
        return {"key":key, "version":seq}
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def snapshot(core, tid, history=""):
    db = core.db()
    try:
        db.execute(TABLE)
        db.commit()
        return state(db, tid, history)
    finally:
        db.close()


def run_due(core, tid, now, read=collect):
    """Called by an approved periodic job, once per tenant. No browser session needed."""
    if os.getenv("SALUS_PROGRAM_WORKER") != "1":
        return
    local = now.astimezone(CENTRAL)
    rows, _, _, version = snapshot(core, tid)
    for key, p in rows.items():
        if p["kind"] != "profile" or p["status"] != "Active" or p["cadence"] == "Manual":
            continue
        if local.strftime("%H:%M") < p["clock"] or (p["cadence"] == "Weekly" and local.weekday()!=p["weekday"]):
            continue
        result = update(core, tid, 0, "program-worker", Change(action="scan", key=key, version=version),
                        read, local.date().isoformat(), now)
        if result:
            version = result["version"]


def register_programs(core):
    def access(req, response, edit=False):
        response.headers["Cache-Control"] = "private, no-store"
        core.require(req, "admin")
        core.require_sensitivity(req, "Highly Sensitive")
        ctx = core.auth_context(req)
        if (ctx.get("role")!="System Administrator" or ctx.get("auth_mode")!="oidc" or
            ctx.get("clearance")!="Highly Sensitive" or not ctx.get("tenant_id") or not ctx.get("user_id")):
            fail("Restricted workspace.", 403)
        if edit and (req.headers.get("sec-fetch-site")!="same-origin" or
                     req.headers.get("content-type","").split(";")[0].lower()!="application/json"):
            fail("Use the SalCAPA workspace.", 403)
        return ctx

    @core.app.get("/api/admin/programs")
    def get_programs(request: Request, response: Response, history: str=""):
        ctx = access(request, response)
        rows, runs, changes, version = snapshot(core, ctx["tenant_id"], history)
        return dict(lessons={k:lessons(p,rows) for k,p in rows.items() if p["kind"]=="profile"},
                    rows=list(rows.values()), runs=runs[-100:][::-1], changes=changes,
                    version=version, steps=STEPS, formats=FORMATS, sources=SOURCES,
                    enabled=os.getenv("SALUS_PROGRAM_WORKER")=="1")

    @core.app.get("/api/admin/programs/issue")
    def issue(request: Request, response: Response, key: str, revision: int, draft: bool=False):
        ctx = access(request, response)
        rows, _, _, _ = snapshot(core, ctx["tenant_id"])
        row = rows.get(key)
        if not row or not row["issue"] or row["status"]=="Archived":
            fail("Unknown newsletter.", 404)
        if row["revision"]!=revision:
            fail()
        if draft and (request.headers.get("sec-fetch-site") != "same-origin" or
                      request.headers.get("x-program-export") != "1"):
            fail("Export from the signed-in workspace.", 403)
        if draft and row["status"] not in ("Approved","Scheduled"):
            fail("Approve this edition before exporting.", 409)
        page = preference_page(ctx["tenant_id"], row["profile"])
        if draft and (not page or row.get("preference_ref") != identity(ctx["tenant_id"], row["profile"], page)):
            fail("Verify the subscription page and approve the newsletter again before export.")
        html, eml = render(row["title"], Issue.model_validate(row["issue"]),
                           date.fromisoformat(row["planned"]) if row["planned"] else None, preferences=page)
        if draft:
            db = core.db()
            try:
                core.audit(db,"PROGRAM_EXPORT","program_event",None,f"item={key} revision={revision}",
                           core.actor(request),tenant_override=ctx["tenant_id"])
                db.commit()
            finally:
                db.close()
        return Response(eml if draft else html, media_type="message/rfc822" if draft else "text/html",
                        headers={"Cache-Control":"private, no-store",
                                 "Content-Security-Policy":"default-src 'none'; style-src 'unsafe-inline'; sandbox",
                                 "Content-Disposition":'attachment; filename="newsletter.eml"' if draft else "inline"})

    @core.app.post("/api/admin/programs")
    def save_program(change: Change, request: Request, response: Response):
        ctx = access(request, response, True)
        return update(core, ctx["tenant_id"], ctx["user_id"], core.actor(request), change)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--tenant", type=int, required=True)
    args = parser.parse_args()
    if args.tenant <= 0 or os.getenv("SALUS_PROGRAM_WORKER") != "1":
        parser.error("A positive tenant and enabled worker are required.")
    import app
    run_due(app, args.tenant, datetime.now(timezone.utc))
