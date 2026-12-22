"""Tenant-scoped service record and manual controls for approved public feed pilots."""
from contextlib import closing
import json
import os
import time
from typing import Literal

from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict

from priority_feeds import FEEDS, RESEARCH, Held, collect

TABLE = """CREATE TABLE IF NOT EXISTS priority_feed_state (
 tenant_id INTEGER NOT NULL, feed_key TEXT NOT NULL, revision INTEGER NOT NULL,
 payload TEXT NOT NULL, PRIMARY KEY (tenant_id,feed_key))"""


def permitted(tid, key):
    return (str(tid) == os.getenv("SALUS_FEED_TENANT") and
            key in FEEDS and key in os.getenv("SALUS_PUBLIC_FEEDS", "").split(","))


def state(db, tid, key):
    row = db.execute("SELECT revision,payload FROM priority_feed_state WHERE tenant_id=? AND feed_key=?",
                     (tid, key)).fetchone()
    if row:
        return dict(json.loads(row["payload"]), revision=row["revision"])
    return dict(revision=0, paused=False, attempt=0, success=0, busy=False, error="",
                count=0, samples=[], history=[])


def save(core, db, tid, key, data, actor, action):
    version = data["revision"]
    payload = json.dumps(data)
    if version:
        result = db.execute("UPDATE priority_feed_state SET revision=?,payload=? "
                            "WHERE tenant_id=? AND feed_key=? AND revision=?",
                            (version + 1, payload, tid, key, version))
    else:
        result = db.execute("INSERT INTO priority_feed_state (tenant_id,feed_key,revision,payload) "
                            "VALUES (?,?,1,?) ON CONFLICT (tenant_id,feed_key) DO NOTHING",
                            (tid, key, payload))
    if result.rowcount != 1:
        raise HTTPException(409, "Refresh the connection list.")
    core.audit(db, "FEED_" + action.upper(), "priority_feed", None,
               f"source={key} revision={version + 1}", actor, tenant_override=tid)
    db.commit()
    return version + 1


def due(data, feed, now):
    return not data["paused"] and (not data["attempt"] or now >= data["attempt"] + feed.minutes * 60)


def dashboard(core, tid):
    now = int(time.time())
    rows = []
    with closing(core.db()) as db:
        db.execute(TABLE)
        db.commit()
        for key, feed in FEEDS.items():
            data = state(db, tid, key)
            allowed = permitted(tid, key)
            ready = due(data, feed, now)
            stale = not data["success"] or now - data["success"] >= feed.minutes * 120
            status = ("Disabled" if not allowed else "Paused" if data["paused"] else
                      "Checking" if data["busy"] and not ready else
                      "Interrupted" if data["busy"] else "Failed" if data["error"] else
                      "Never checked" if not data["success"] else "Overdue" if stale else "Retrieved")
            if status != "Retrieved":
                data.pop("map_remaining", None)
            rows.append(dict(**feed._asdict(), **data, key=key, allowed=allowed, status=status,
                             due=allowed and ready, stale=stale))
    return dict(rows=rows, as_of=now, worker_permitted=os.getenv("SALUS_FEED_WORKER") == "1")


def change(core, tid, actor, key, action, revision, reader=collect):
    if not permitted(tid, key):
        raise HTTPException(403, "Source not authorized.")
    with closing(core.db()) as db:
        db.execute(TABLE)
        db.commit()
        data = state(db, tid, key)
        if data["revision"] != revision:
            raise HTTPException(409, "Refresh the connection list.")
        if action in ("pause", "resume"):
            data.update(paused=action == "pause", busy=False)
            save(core, db, tid, key, data, actor, action)
            return
        now = int(time.time())
        if action != "check" or not due(data, FEEDS[key], now):
            raise HTTPException(409, "Paused or within the refresh interval.")
        data.update(attempt=now, busy=True)
        claimed = save(core, db, tid, key, data, actor, "attempt")
    # Never hold an application database connection while waiting on a publisher.
    try:
        records = reader(key)
        # Keep the existing sample for the overview. Only the minimum current
        # map projection survives outside it, never raw feeds or past snapshots.
        remainder = [{k: item[k] for k in ("title", "public_geometry") if k in item}
                     for item in records[20:]]
        data.update(count=len(records), samples=records[:20], map_remaining=remainder,
                    success=int(time.time()), error="")
    except Held as exc:
        data["error"] = str(exc)
    except Exception:
        data["error"] = "Transport or format failure"
    data.update(busy=False, revision=claimed)
    run = dict(when=now, error=data["error"], count=None if data["error"] else data["count"])
    data["history"] = [run, *data["history"][:9]]
    with closing(core.db()) as db:
        if not permitted(tid, key):
            raise HTTPException(403, "Authorization changed.")
        save(core, db, tid, key, data, actor, "failed" if data["error"] else "retrieved")


def run_due(core, tid):
    """For the separately authorized periodic job. Nothing runs on web startup."""
    if os.getenv("SALUS_FEED_WORKER") != "1" or not any(permitted(tid, k) for k in FEEDS):
        return
    rows = dashboard(core, tid)["rows"]
    # Keep the pilot first. Admit one additional research source per five-minute
    # tick. Prioritize the 15-minute rail feed, then the oldest attempt. A failed attempt also rotates to the back.
    pending = [r for r in rows if r["key"] in RESEARCH and r["due"]]
    selected = min(pending, key=lambda r: (r["key"] != "rail", r["attempt"]), default=None)
    for row in rows:
        if row["due"] and (row["key"] not in RESEARCH or row is selected):
            try:
                change(core, tid, "public-feed-worker", row["key"], "check", row["revision"])
            except HTTPException as exc:
                if exc.status_code != 409:
                    raise


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["check", "pause", "resume"]
    revision: int


def register_feeds(core):
    def access(request, response):
        response.headers["Cache-Control"] = "private, no-store"
        core.require(request, "admin")
        core.require_sensitivity(request, "Highly Sensitive")
        ctx = core.auth_context(request)
        if (ctx.get("role") != "System Administrator" or ctx.get("auth_mode") != "oidc"
                or ctx.get("clearance") != "Highly Sensitive" or not ctx.get("tenant_id")
                or not ctx.get("user_id")):
            raise HTTPException(403, "Restricted workspace.")
        return ctx["tenant_id"]

    @core.app.get("/api/admin/public-feeds")
    def overview(request: Request, response: Response):
        return dashboard(core, access(request, response))

    @core.app.post("/api/admin/public-feeds/{key}")
    def manage(key: str, cmd: Command, request: Request, response: Response):
        tid = access(request, response)
        if (request.headers.get("sec-fetch-site") != "same-origin" or
                request.headers.get("content-type", "").split(";")[0].lower() != "application/json"):
            raise HTTPException(403, "Use the SalCAPA workspace.")
        change(core, tid, core.actor(request), key, cmd.action, cmd.revision)
        return dashboard(core, tid)


if __name__ == "__main__":
    tenant = os.getenv("SALUS_FEED_TENANT", "")
    if (not tenant.isdecimal() or int(tenant) <= 0 or os.getenv("SALUS_FEED_WORKER") != "1"
            or not any(permitted(int(tenant), key) for key in FEEDS)):
        raise SystemExit("An authorized tenant, source list and worker permission are required.")
    import app
    run_due(app, int(tenant))
