"""Private Discovery Library queue. Wix retains membership, never site or list access."""
import hashlib
import json
import os
import re
import secrets
import time
from pathlib import Path
from typing import Literal

import httpx
from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from salus_wix_level1a_order import LEVEL1A_WIX_SITE_ID as SITE
from secret_provider import secret

BASE = "https://www.wixapis.com/social-groups-proxy"
KEY = "SALUS_WIX_BOARD_KEY"
UUID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
PATH = "/api/admin/discovery/board-requests"
NO_STORE = {"Cache-Control": "private, no-store"}
# One row per tenant, board and member, with no raw member or contact data.
SCHEMA = """CREATE TABLE IF NOT EXISTS discovery_board_review (
    tenant_id INTEGER NOT NULL, topic TEXT NOT NULL, subject TEXT NOT NULL, ticket TEXT NOT NULL,
    issued BIGINT NOT NULL, state TEXT NOT NULL, reviewer BIGINT NOT NULL,
    PRIMARY KEY (tenant_id,subject)
)"""


class Unavailable(Exception):
    pass


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    topic: str = Field(pattern=r"^[a-z0-9-]{1,100}$")
    member: str = Field(pattern="^" + UUID + "$")
    ticket: str = Field(pattern=r"^[0-9a-f]{48}$")
    decision: Literal["approve", "reject"]
    all_topics: bool = False
    reason: str = Field(default="", max_length=1000)


def problem(status, text):
    return HTTPException(status, text, headers=NO_STORE)


def scoped(ctx):
    values = [os.getenv("SALUS_BOARD_" + k, "") for k in ("TENANT_ID", "REVIEWER_ID")]
    return (os.getenv("SALUS_BOARD_MODE") in ("read", "review")
            and all(re.fullmatch("[1-9][0-9]{0,14}", v) for v in values)
            and [ctx.get("tenant_id"), ctx.get("user_id")] == list(map(int, values)))


# This one-use receipt is outside the real topic and member namespaces. It is
# never eligible for a Wix decision, appears in no queue and stores no message.
PRACTICE_SUBJECT = "test-only:decline-email-20261221"
PRACTICE_ADDRESS_SHA256 = "34ccbbdc0c7d56232620b5b818a0e37896f22c468b1c3582d9bcbf0d14e98ae9"


class EmailExercise(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal["decline-fictional-request"]
    reason: str = Field(min_length=1, max_length=1000)


def practice_recipient(ctx):
    address = str(ctx.get("username") or "").strip().lower()
    if (ctx.get("auth_mode") == "oidc" and scoped(ctx)
            and os.getenv("SALUS_BOARD_MODE") == "review"
            and hashlib.sha256(address.encode()).hexdigest() == PRACTICE_ADDRESS_SHA256):
        return address
    return None


async def send_exercise(address, reason):
    from public_protection_advisor import _send_graph_email
    return await _send_graph_email(
        address, "TEST ONLY | Discussion Board Access Request declined",
        "Salus Solutions\n\nTEST ONLY · Fictional discussion board\n\n"
        "Your Discussion Board Access Request was declined.\n\n"
        f"Reason for declining\n{reason}\n\n"
        "This was a SalCAPA™ practice exercise. No Wix request or membership changed."
    )


def client():
    if (os.getenv("SALUS_SECRET_BACKEND") not in ("azure", "azure_keyvault", "keyvault")
            or KEY in os.environ or KEY + "_KEYVAULT_NAME" in os.environ):
        raise Unavailable()
    value = secret(KEY)
    if not value or not value.strip():
        raise Unavailable()
    return httpx.Client(headers={"Authorization": value, "wix-site-id": SITE},
                        timeout=6, follow_redirects=False, trust_env=False)


def body(response):
    if response.status_code != 200:
        raise Unavailable()
    obj = response.json()
    if not isinstance(obj, dict):
        raise Unavailable()
    return obj


def count(group, board):
    if (group.get("id") != board["id"] or group.get("slug") != board["slug"]
            or group.get("privacyStatus") != "PRIVATE"
            or group.get("accessRestriction", {}).get("type") != "ADMIN_APPROVAL"):
        raise Unavailable()
    n = group.get("pendingMembersCount")
    if type(n) is not int or not 0 <= n <= 1000:
        raise Unavailable()
    return n


def _complete_pages(fetch, field, key):
    """Reject truncated or shifting results before any membership operation."""
    result = {}
    total = None
    deadline = time.monotonic() + 18
    while time.monotonic() < deadline:
        offset = len(result)
        data = body(fetch({"limit": 100, "offset": offset}))
        rows, meta = data[field], data["metadata"]
        size = meta["total"]
        if (not isinstance(rows, list) or type(size) is not int or size < 0
                or total not in (None, size) or meta.get("tooManyToCount")
                or meta.get("offset", 0) != offset or meta.get("count", len(rows)) != len(rows)
                or len(rows) != min(100, size - offset)):
            raise Unavailable()
        total = size
        for row in rows:
            uid = row[key]
            if not isinstance(uid, str) or not uid or uid in result:
                raise Unavailable()
            result[uid] = row
        if len(result) == total:
            return result
    raise Unavailable()


def inventory(wix):
    return _complete_pages(lambda page: wix.post(BASE + "/groups/v2/groups/query",
                           json={"query": {"paging": page}}), "groups", "id")


def path(board):
    return BASE + "/join/v2/groups/" + board["id"] + "/join-requests"


def request_states(wix, board, group):
    expected = count(group, board)
    states = {}
    total = None
    for offset in range(0, 1000, 100):
        data = body(wix.get(path(board), params={"limit": 100, "offset": offset}))
        rows, meta = data["joinGroupRequests"], data["metadata"]
        size = meta["total"]
        if (type(size) is not int or not 0 <= size <= 1000 or meta.get("tooManyToCount")
                or meta.get("offset", 0) != offset or meta.get("count", len(rows)) != len(rows)
                or len(rows) != min(100, size - offset) or total not in (None, size)):
            raise Unavailable()
        total = size
        for row in rows:
            member = row["siteMemberId"]
            if (not re.fullmatch(UUID, member) or member in states or
                    row["status"] not in ("PENDING", "APPROVED", "REJECTED", "CANCELED")):
                raise Unavailable()
            states[member] = row["status"]
        if len(states) == total:
            if sum(s == "PENDING" for s in states.values()) != expected:
                raise Unavailable()
            return states
    raise Unavailable()


def subject(board, member):
    return hashlib.sha256((SITE + "/" + board["id"] + "/" + member).encode()).hexdigest()


def current(wix, board):
    group = body(wix.get(BASE + "/groups/v2/groups/" + board["id"]))["group"]
    return request_states(wix, board, group)


def ticket(conn, ctx, topic, digest, now):
    tid, uid = ctx["tenant_id"], ctx["user_id"]
    # Never retry an indeterminate external decision, including after restart.
    token = secrets.token_hex(24)
    conn.execute("""INSERT INTO discovery_board_review
        (tenant_id,topic,subject,ticket,issued,state,reviewer) VALUES (?,?,?,?,?,'pending',?)
        ON CONFLICT(tenant_id,subject) DO NOTHING""", (tid, topic, digest, token, now, uid))
    conn.execute("""UPDATE discovery_board_review SET ticket=?,issued=?,state='pending',reviewer=?
        WHERE tenant_id=? AND subject=? AND
        (state='absent' OR (state='pending' AND (issued<=? OR reviewer<>?)))""",
        (token, now, uid, tid, digest, now - 120, uid))
    row = conn.execute("SELECT ticket,state FROM discovery_board_review WHERE tenant_id=? AND subject=?",
                       (tid, digest)).fetchone()
    return row["ticket"] if row["state"] == "pending" else None


def snapshot(wix, boards):
    groups = inventory(wix)
    result = []
    deadline = time.monotonic() + 18
    for topic, board in boards.items():
        item = {"topic": topic, "title": board["title"], "requests": None}
        try:
            if time.monotonic() >= deadline:
                raise Unavailable()
            group = groups[board["id"]]
            if count(group, board):
                states = request_states(wix, board, group)
                item["requests"] = sorted(mid for mid, state in states.items() if state == "PENDING")
            else:
                item["requests"] = []
        except (Unavailable, httpx.HTTPError, TypeError, ValueError, KeyError, AttributeError):
            pass  # Unknown must never be shown as zero.
        result.append(item)
    return result


def library_memberships(wix, member):
    url = BASE + "/members/v2/members/" + member + "/memberships"
    values = _complete_pages(lambda page: wix.get(url, params=page), "memberships", "groupId")
    return {uid: row["status"] for uid, row in values.items()}


def grant_topics(wix, member, boards, confirm, record):
    """One reviewed request. No role changes, invitations on retry or implicit renewals."""
    if not boards or "all-topics" in boards or len({b["id"] for b in boards.values()}) != len(boards):
        raise Unavailable()
    memberships = library_memberships(wix, member)
    groups = inventory(wix)
    # Verify the full allowlist before the first topic write.
    for board in boards.values():
        count(groups[board["id"]], board)
    for topic, board in boards.items():
        confirm()
        gid = board["id"]
        if gid in memberships:
            continue
        # Never override an existing decision, withdrawal, deletion or unresolved request.
        state = current(wix, board).get(member)
        if state is not None:
            continue
        confirm()
        record(topic, "intent")
        result = wix.post(BASE + "/members/v2/groups/" + gid + "/members",
                          json={"memberIds":[member]})
        if result.status_code not in (200, 201):
            raise Unavailable()
        record(topic, "submitted")
    after = library_memberships(wix, member)
    confirmed = [k for k,b in boards.items() if after.get(b["id"]) == "JOINED"]
    missing = [k for k in boards if k not in confirmed]
    for k in confirmed:
        record(k, "joined")
    return {"verified":len(confirmed), "unconfirmed":missing}


def register_boards(core, authorized, catalog):
    ids = json.loads(Path(__file__).with_name("discovery_boards.json").read_text("utf-8"))
    approved = {key for key, topic in catalog.items()
                if topic.get("organization") == "salus" and topic.get("board")}
    if not ids or "all-topics" in ids or set(ids) != approved or len(set(ids.values())) != len(ids) or any(
            k not in catalog or not re.fullmatch(UUID, val) for k, val in ids.items()):
        raise ValueError("Invalid Discovery board mapping")
    boards = {k: dict(id=val, slug=catalog[k]["board"].split("/")[-2],
                      title=catalog[k]["content"]["title"]) for k, val in ids.items()}

    # One private intake covers exactly the approved topic boards.
    shared = os.getenv("SALUS_LIBRARY_SHARED_GROUP_ID", "")
    if shared:
        if not re.fullmatch(UUID, shared) or shared in ids.values():
            raise ValueError("Invalid shared Discovery group")
        boards["all-topics"] = dict(id=shared, slug="discovery-library-all-topics",
                                   title="Discovery Library · Request for all topics")

    def access(req, response, write=False):
        response.headers.update(NO_STORE)
        ctx = authorized(req, True)
        if not scoped(ctx) or (write and os.getenv("SALUS_BOARD_MODE") != "review"):
            raise problem(403, "Board approval is not enabled for this account.")
        return ctx

    @core.app.post(PATH + "/practice-email")
    async def email_exercise(p: EmailExercise, request: Request, response: Response):
        ctx = access(request, response, True)
        address = practice_recipient(ctx)
        if not address:
            raise problem(403, "Email practice is unavailable.")
        reason = p.reason.strip()
        if not reason or re.search(r"[<>\x00-\x09\x0b\x0c\x0e-\x1f\x7f]", p.reason):
            raise problem(400, "Enter a fictional plain-text reason.")
        # Commit the unique claim before the external call. Never retry a send
        # with unknown delivery, including after a browser or worker restart.
        conn = core.db()
        try:
            claim = conn.execute("""INSERT INTO discovery_board_review
                (tenant_id,topic,subject,ticket,issued,state,reviewer)
                VALUES (?, 'test:email', ?, '', ?, 'TEST_ONLY_CLAIM', ?)
                ON CONFLICT(tenant_id,subject) DO NOTHING""",
                (ctx["tenant_id"], PRACTICE_SUBJECT, int(time.time()), ctx["user_id"]))
            if claim.rowcount != 1:
                raise problem(409, "This email test was already attempted. Check your inbox.")
            core.audit(conn, "TEST_EMAIL_CLAIM", "discovery_board", None,
                       "Fictional decline, single email attempt", core.actor(request),
                       tenant_override=ctx["tenant_id"])
            conn.commit()
        finally:
            conn.close()
        try:
            accepted, _ = await send_exercise(address, reason)
        except Exception:
            accepted = False
        if not accepted:
            raise problem(503, "Test email unconfirmed. Do not resend.")
        return {"submitted": True}

    @core.app.get(PATH + "/alert")
    def alert(request: Request, response: Response):
        # A count-only poll. No member list, decision tickets or database writes.
        access(request, response, True)
        checked = waiting = 0
        try:
            with client() as wix:
                groups = inventory(wix)
            for board in boards.values():
                try:
                    waiting += count(groups[board["id"]], board)
                    checked += 1
                except (Unavailable, KeyError, TypeError, AttributeError):
                    continue
        except Exception:
            checked = waiting = 0
        access(request, response, True)
        return {"pending": waiting if checked else None, "checked": checked, "expected": len(boards)}

    @core.app.post(PATH + "/sync")
    def sync(request: Request, response: Response):
        ctx = access(request, response)
        try:
            write = os.getenv("SALUS_BOARD_MODE") == "review"
            previous = []
            if write:
                conn = core.db()
                try:
                    previous = conn.execute("""SELECT topic,subject,ticket,state FROM discovery_board_review
                        WHERE tenant_id=? AND state IN ('pending','APPROVED','REJECTED')""",
                        (ctx["tenant_id"],)).fetchall()
                finally:
                    conn.close()
            with client() as wix:
                items = snapshot(wix, boards)
            now = int(time.time())
            conn = core.db()
            try:
                for item in items:
                    if item["requests"] is None:
                        continue
                    board = boards[item["topic"]]
                    # Invalidate disappeared requests, but never a newer or indeterminate decision.
                    active = {subject(board, m) for m in item["requests"]}
                    for old in previous:
                        if old["topic"] == item["topic"] and old["subject"] not in active:
                            conn.execute("""UPDATE discovery_board_review SET state='absent'
                                WHERE tenant_id=? AND subject=? AND ticket=? AND state=?""",
                                (ctx["tenant_id"], old["subject"], old["ticket"], old["state"]))
                    rows = []
                    for mid in item["requests"]:
                        digest = subject(board, mid)
                        token = ticket(conn, ctx, item["topic"], digest, now) if write else None
                        rows.append({"member": mid, "ticket": token})
                    item["requests"] = rows
                result = {"boards": items, "expected": len(boards), "review": write, "checked": now}
                if practice_recipient(ctx):
                    used = conn.execute("""SELECT 1 FROM discovery_board_review
                        WHERE tenant_id=? AND subject=?""", (ctx["tenant_id"], PRACTICE_SUBJECT)).fetchone()
                    if not used:
                        result["email_exercise"] = True
                conn.commit()
            finally:
                conn.close()
            return result
        except Exception:
            raise problem(503, "Wix could not verify the discussion board access requests.") from None

    def record(conn, request, ctx, p, digest, state):
        core.audit(conn, "BOARD_" + state.upper(), "discovery_board", None,
                   f"topic={p.topic} subject={digest} decision={p.decision}",
                   core.actor(request), tenant_override=ctx["tenant_id"])
        conn.commit()

    @core.app.post(PATH + "/decide")
    def decide(p: Decision, request: Request, response: Response):
        ctx = access(request, response, True)
        reason = p.reason.strip()
        if (p.decision != "reject" and reason) or re.search(r"[<>\x00-\x09\x0b\x0c\x0e-\x1f\x7f]", reason):
            raise problem(400, "Use plain text only for a decline reason.")
        if (p.topic == "all-topics") != p.all_topics:
            raise problem(409, "Refresh and confirm the scope of the access request.")
        board = boards.get(p.topic)
        if not board:
            raise problem(404, "Unknown discussion board.")
        digest, tid = subject(board, p.member), ctx["tenant_id"]
        changed = problem(409, "Refresh the queue. This request is no longer actionable.")
        uncertain = problem(503, "Decision unconfirmed. Check Wix before taking any further action.")
        claimed = False
        try:
            with client() as wix:
                # Recheck the board, mode and exact pending member immediately before one write.
                active = current(wix, board).get(p.member) == "PENDING"
                conn = core.db()
                try:
                    now = int(time.time())
                    args = (tid, digest, p.ticket, ctx["user_id"], now - 120, now)
                    condition = """ WHERE tenant_id=? AND subject=? AND ticket=? AND reviewer=?
                        AND issued>? AND issued<=? AND state='pending'"""
                    result = conn.execute("UPDATE discovery_board_review SET state=?" + condition,
                                          ("sending" if active else "absent", *args))
                    if result.rowcount != 1:
                        raise changed
                    if not active:
                        conn.commit()
                        raise changed
                    access(request, response, True)
                    record(conn, request, ctx, p, digest, "intent")
                    claimed = True
                    # Wix test emails leave the placeholder visible for an empty string. A space renders blank.
                    payload = ({"memberIds": [p.member]} if p.decision == "approve"
                               else {"rejections": [{"memberId": p.member, "reason": reason or " "}]})
                    rows = body(wix.post(path(board) + "/" + p.decision, json=payload))["joinGroupRequests"]
                    expected = "APPROVED" if p.decision == "approve" else "REJECTED"
                    if (len(rows) != 1 or rows[0]["siteMemberId"] != p.member or
                            rows[0]["status"] != expected):
                        raise uncertain
                    # A withdrawal or disappearance is not proof of the human's decision.
                    if current(wix, board).get(p.member) != expected:
                        raise uncertain
                    done = conn.execute("""UPDATE discovery_board_review SET state=?
                        WHERE tenant_id=? AND subject=? AND ticket=? AND state='sending'""",
                        (expected, tid, digest, p.ticket))
                    if done.rowcount != 1:
                        raise uncertain
                    record(conn, request, ctx, p, digest, expected)
                    response_data = {"status": expected, "topic": p.topic}
                    if p.topic == "all-topics" and expected == "APPROVED":
                        def confirm():
                            access(request, response, True)
                            if os.getenv("SALUS_LIBRARY_SHARED_GROUP_ID") != board["id"]:
                                raise Unavailable()
                        def receipt(topic, state):
                            core.audit(conn, "LIBRARY_" + state.upper(), "discovery_board", None,
                                       "topic=" + topic + " subject=" + digest, core.actor(request),
                                       tenant_override=tid)
                            conn.commit()
                        response_data["coverage"] = grant_topics(
                            wix, p.member, {k:boards[k] for k in ids}, confirm, receipt)
                    return response_data
                finally:
                    conn.close()
        except HTTPException:
            raise
        except Exception:
            if claimed:
                raise uncertain from None
            raise problem(503, "Wix verification failed. No decision was sent.") from None
