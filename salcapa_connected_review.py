"""Private review of shared evidence. No external collection or publication."""
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from typing import Literal
import json
import os
import re

from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from salcapa_knowledge_consideration import consider

PATH = "/api/admin/discovery/evidence"
DEST = ("Knowledge Library", "OSINT Library", "Discovery Library", "Flywheel")
SCHEMA = """CREATE TABLE IF NOT EXISTS discovery_evidence_events (
tenant_id INTEGER NOT NULL, topic_key TEXT NOT NULL, sequence_no INTEGER NOT NULL,
event_key TEXT NOT NULL, payload TEXT NOT NULL,
PRIMARY KEY(tenant_id,topic_key,sequence_no), UNIQUE(tenant_id,event_key))"""
ALIASES = ({"blackout", "electricity", "power", "outage", "electrical", "outages"},
           {"drill", "exercise", "exercises", "hseep"},
           {"warning", "alerts", "notification", "notifications", "communications"})


def digest(s):
    return sha256(s.encode()).hexdigest()


def terms(text):
    words = set(re.findall("[a-z0-9]{4,}", text.lower())) - set(
        "what should when where during with that from about this your have which everyone".split())
    for group in ALIASES:
        if group & words:
            words.update(group)
    return words


@lru_cache(maxsize=1)
def register_rows():
    result = {}
    for name in ("GLOBAL_ENDPOINT_REGISTER", "SOURCES_LIBRARY"):
        raw = Path(__file__).with_name("SALUS_OSINT_" + name + ".md").read_text(encoding="utf-8")
        for line in raw.splitlines():
            m = re.match(r"^\|\s*([A-Z][A-Z0-9-]+)\s*\|", line)
            if not m:
                continue
            for title, url in re.findall(r"\[([^]]+)\]\((https://[^()\s]+)\)", line):
                key = digest(url)
                result.setdefault(key, dict(id=key, label=m[1]+" · "+title, url=url,
                                            stamp=digest(line), words=terms(line)))
    return result


def matches(query):
    words = terms(query)
    direct = words - set.union(*ALIASES)
    hits = []
    for key, row in register_rows().items():
        if not words & row["words"]:
            continue
        title = set(re.findall("[a-z0-9]{4,}", row["label"].lower()))
        score = 6 * len(title & direct) + 3 * len(title & words) + len(words & row["words"]) + 4 * int("hseep" in title & words)
        hits.append((score, key))
    return [{k: v for k, v in register_rows()[key].items() if k != "words"}
            for count, key in sorted(hits, reverse=True)[:15] if count]


def references(group):
    ids = {e["library_source"] for e in group if e.get("library_source")}
    if group:
        ids.update(k for k, _ in group[-1].get("candidates", []))
    return ids


def approved(conn, keys):
    # Reference only. No customer names, excerpts, paths or links leave this boundary.
    if not keys:
        return {}
    ids = [r["id"] for r in conn.execute("SELECT id,source_item_id FROM m365_knowledge_candidates")
           if digest(r["source_item_id"]) in keys]
    out = {}
    for start in range(0, len(ids), 100):
        chunk = ids[start:start+100]
        out.update(approved_chunk(conn, chunk))
    return out


def approved_chunk(conn, chunk):
    rows = conn.execute("""SELECT c.id,c.source_item_id,c.source_sha256,c.source_etag,
        c.destination_etag,c.reviewed_at,c.classification_json FROM m365_knowledge_candidates c
        WHERE c.status IN ('Ingested and Verified','Promoted') AND c.reviewed_by<>''
        AND c.reviewed_at<>'' AND c.destination_item_id<>'' AND c.destination_etag<>''
        AND c.source_sha256<>'' AND NOT EXISTS (SELECT 1 FROM m365_knowledge_holds h
          WHERE h.source_item_id=c.source_item_id AND h.status='Governed Hold')
        AND NOT EXISTS (SELECT 1 FROM m365_knowledge_candidates n
          WHERE n.source_item_id=c.source_item_id AND n.id>c.id)
        AND c.id IN (""" + ",".join("?" for _ in chunk) + ")", tuple(chunk))
    out = {}
    for r in rows:
        meta = json.loads(r["classification_json"])
        if (meta.get("sensitivity") != "Salus Internal" or meta.get("decision") != "Approved"
                or "SalCAPA" not in meta.get("permit_products", [])
                or meta.get("extraction", {}).get("status") != "Complete"):
            continue
        key = digest(r["source_item_id"])
        stamp = digest(json.dumps([r[k] for k in ("id", "source_sha256", "source_etag",
                       "destination_etag", "reviewed_at", "classification_json")]))
        out[key] = dict(id=key, label="Internal review record #"+str(r["id"]), stamp=stamp)
    return out


class Edit(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    key: str = Field(min_length=1, max_length=120)
    revision: int = Field(ge=0, strict=True)
    sequence: int = Field(ge=0, strict=True)
    action: Literal["research", "propose", "qualify", "conflict", "withdraw", "exercise", "confirm"]
    permitted: Literal[True]
    public_source: str = Field(default="", max_length=64)
    library_source: str = Field(default="", max_length=64)
    evidence: str = Field(default="", max_length=500)
    decision: str = Field(default="", max_length=500)
    destination: Literal["", *DEST] = ""
    before: int | None = Field(default=None, ge=0, le=86400, strict=True)
    after: int | None = Field(default=None, ge=0, le=86400, strict=True)


def question(row):
    campaign = row.get("campaign") or {}
    next_q = campaign.get("notes", {}).get("next", {}).get("question")
    return next_q or campaign.get("question") or row["content"]["question"]


def check(value, code=409):
    if not value:
        raise HTTPException(code, "Review the current topic, rights, source versions and decision before continuing.")


class ReviewTransaction:
    """Keep the unchanged corpus reader and the decision in one transaction.

    The reader normally owns a connection. Here the calling review owns it.
    The one receipt DDL statement must not trigger SQLite executescript's
    implicit commit before audit. All original SQL still runs.
    """
    def __init__(self, conn):
        self.execute = conn.execute

    def executescript(self, sql):
        if not sql.strip().startswith("CREATE TABLE IF NOT EXISTS m365_knowledge_consideration_receipts ("):
            raise ValueError("Unexpected consideration DDL")
        return self.execute(sql)

    def commit(self):
        # The outer review commits only after the audit entry succeeds.
        return None


def register(core, authorized, require_campaign, history, read, catalog):
    def scope(req):
        ctx = authorized(req, True)
        require_campaign()
        check(not core.protected_member_request(req), 403)
        check(str(ctx["tenant_id"]) == os.environ.get("SALUS_FEED_TENANT")
              and ctx["tenant_id"] > 0 and ctx["user_id"] > 0, 403)
        return ctx["tenant_id"], ctx["user_id"]

    def load(c, tid):
        events = {}
        for r in c.execute("""SELECT topic_key,payload FROM discovery_evidence_events
                              WHERE tenant_id=? ORDER BY sequence_no""", (tid,)):
            events.setdefault(r["topic_key"], []).append(json.loads(r["payload"]))
        return events

    def current(c, tid, p):
        rows = history(c, tid, p.key)
        check(rows and rows[0]["revision"] == p.revision)
        return rows[0]

    def versions(events, records):
        # A withdrawn edition remains blocked across every use in this tenant.
        revoked = {(e["public_source"], e["public_stamp"]) for group in events.values()
                   for e in group if e["action"] == "withdraw"}

        def valid(e):
            pub, lib = e.get("public_source"), e.get("library_source")
            return bool(pub and lib and register_rows().get(pub, {}).get("stamp") == e["public_stamp"]
                        and records.get(lib, {}).get("stamp") == e["library_stamp"]
                        and (pub, e["public_stamp"]) not in revoked)
        return valid, revoked

    def stage(row, group, valid):
        if not group:
            return "research due"
        e = group[-1]
        if e["revision"] != row["revision"] or row["status"] == "archived":
            return "revision changed"
        if e.get("public_source") and not valid(e):
            return "suspended"
        return e["stage"]

    @core.app.post(PATH + "/read")
    def view(request: Request, response: Response, p: Edit):
        response.headers["Cache-Control"] = "private, no-store"
        tid, uid = scope(request)
        c = core.db()
        try:
            c.execute(SCHEMA)
            events = load(c, tid)
            row = current(c, tid, p)
            group = events.get(p.key, [])
            try:
                records = approved(c, set().union(*(references(g) for g in events.values())))
            except Exception:
                c.rollback()
                records = {}
            valid, revoked = versions(events, records)
            last = group[-1] if group else {}
            state = stage(row, group, valid)
            candidates = last.get("candidates", []) if state == "research" else []
            library = [records[k] for k, stamp in candidates if records.get(k, {}).get("stamp") == stamp]
            public = [x for x in matches(last["query"]) if (x["id"], x["stamp"]) not in revoked
                      and [x["id"], x["stamp"]] in last["sources"]] if state == "research" else []
            topics = {**catalog, **{r["key"]: r for r in read(c, tid)}}
            queue, returned_topics = [], []
            for key, topic in topics.items():
                stream = events.get(key, [])
                status = stage(topic, stream, valid)
                # Outcome review continues after the result reaches every destination.
                # Use only current, permitted topics and never summarize evidence across topics.
                if status == "exercise" and set(stream[-1]["confirmed"]) == set(DEST):
                    returned_topics.append(topic["content"]["title"])
                    continue
                if topic["status"] != "archived" or stream:
                    queue.append(dict(key=key, title=topic["content"]["title"], status=status))
            history_rows = []
            start = max((i for i, e in enumerate(group, 1) if e["action"] == "research"), default=0)
            for i, e in enumerate(group, 1):
                entry = dict(number=i, action=e["action"], revision=e["revision"], at=e["at"],
                             owner=e["owner"], due=e["due"])
                if i >= start and valid(e) and e["revision"] == p.revision and state in ("propose", "qualify", "exercise"):
                    entry.update({k: e[k] for k in ("decision", "evidence", "before", "after", "destination")
                                  if e.get(k) not in ("", None)})
                history_rows.append(entry)
            answer = dict(stage=state, sequence=len(group), question=question(row),
                          library=library, sources=public, history=history_rows,
                          queue=queue, returned_topics=returned_topics, destinations=list(DEST), confirmed=last.get("confirmed", [])
                          if state in ("qualify", "exercise") else [])
            if state in ("propose", "qualify", "exercise"):
                answer.update(source=register_rows()[last["public_source"]]["url"],
                              reference=records[last["library_source"]]["label"],
                              uses=[k for k, stream in events.items()
                                    if any(e.get("public_source") == last["public_source"] for e in stream)])
            if state == "revision changed" and valid(last) and last["stage"] == "exercise":
                previous = next(x for x in reversed(group) if x["action"] == "exercise")
                answer["returned"] = f'{previous["before"]} s to {previous["after"]} s'
            return answer
        finally:
            c.rollback()
            c.close()

    @core.app.post(PATH)
    def change(request: Request, response: Response, p: Edit):
        response.headers["Cache-Control"] = "private, no-store"
        tid, uid = scope(request)
        c = core.db()
        try:
            if getattr(c, "backend", "") == "postgres":
                c.execute("SELECT pg_advisory_xact_lock(?)", (tid,))
            else:
                c.execute("BEGIN IMMEDIATE")
            c.execute(SCHEMA)
            row = current(c, tid, p)
            events = load(c, tid)
            group = events.get(p.key, [])
            key = digest(json.dumps([uid, p.model_dump()], sort_keys=True))
            if p.sequence < len(group) and group[p.sequence]["key"] == key:
                return {"sequence": p.sequence + 1, "duplicate": True}
            check(len(group) == p.sequence)
            last = group[-1] if group else {}
            now = datetime.now(timezone.utc)
            action = p.action
            check(row["status"] != "archived" or action in ("withdraw", "conflict"))
            e = dict(key=key, revision=p.revision, owner=uid, action=action, stage=action,
                     at=now.isoformat(), due=(now + timedelta(hours=24)).isoformat(),
                     confirmed=[], purpose="internal topic assessment", permitted=True)
            if action == "research":
                query = (row["content"]["title"]+" "+question(row))[:300]
                expanded = query+" "+" ".join(sorted(terms(query)))[:195]
                c.execute("SAVEPOINT corpus_review")
                try:
                    receipt = consider(ReviewTransaction(c), expanded, str(uid), e["at"])
                    check(receipt["coverage"]["all_represented_files_considered"])
                    records = approved(c, {r["record_key"] for r in receipt["results"]})
                    e.update(query=query, receipt=receipt["receipt_id"],
                             candidates=[[k, records[k]["stamp"]] for r in receipt["results"]
                                         if (k := r["record_key"]) in records],
                             sources=[[r["id"], r["stamp"]] for r in matches(query)])
                    c.execute("RELEASE SAVEPOINT corpus_review")
                except Exception:
                    c.execute("ROLLBACK TO SAVEPOINT corpus_review")
                    e.update(stage="interrupted", recovery="Restore corpus access and coverage. Run research again.")
            else:
                check(last and (p.evidence or action == "confirm"), 422)
                e.update(evidence=p.evidence)
                if action == "withdraw":
                    check(last.get("public_source") and last["action"] != "withdraw")
                    e.update(public_source=last["public_source"], public_stamp=last["public_stamp"])
                elif action == "conflict":
                    check(last["stage"] != "conflict")
                else:
                    records = approved(c, references(group))
                    valid, revoked = versions(events, records)
                    state = stage(row, group, valid)
                    if action == "propose":
                        check(state == "research" and p.decision and p.library_source in records
                              and p.public_source in register_rows())
                        e.update(public_source=p.public_source, library_source=p.library_source,
                                 library_stamp=records[p.library_source]["stamp"],
                                 public_stamp=register_rows()[p.public_source]["stamp"], preparer=uid)
                        check([p.library_source, e["library_stamp"]] in last["candidates"]
                              and [p.public_source, e["public_stamp"]] in last["sources"] and valid(e))
                        e.update(decision=p.decision)
                    else:
                        check(valid(last))
                        for field in ("public_source", "library_source", "library_stamp", "public_stamp", "preparer"):
                            e[field] = last[field]
                        if action == "qualify":
                            check(state == "propose" and uid != last["preparer"], 403)
                        elif action == "confirm":
                            check(state in ("qualify", "exercise") and p.destination
                                  and p.destination not in last["confirmed"] and p.evidence)
                            e.update(stage=state, destination=p.destination,
                                     confirmed=last["confirmed"]+[p.destination])
                        else:
                            check(state == "qualify" and set(last["confirmed"]) == set(DEST)
                                  and p.before is not None and p.after is not None and p.decision)
                            e.update(before=p.before, after=p.after, decision=p.decision)
            check(scope(request) == (tid, uid), 403)
            current(c, tid, p)
            result = c.execute("""INSERT INTO discovery_evidence_events
                (tenant_id,topic_key,sequence_no,event_key,payload) VALUES(?,?,?,?,?)
                ON CONFLICT DO NOTHING""", (tid, p.key, p.sequence + 1, key, json.dumps(e)))
            check(result.rowcount == 1)
            core.audit(c, "DISCOVERY_EVIDENCE_"+e["stage"].upper(), "discovery_topic", None,
                       "topic="+p.key+" event="+str(p.sequence+1), core.actor(request), tenant_override=tid)
            c.commit()
            return {"sequence": p.sequence+1, "stage": e["stage"]}
        finally:
            c.rollback()
            c.close()
