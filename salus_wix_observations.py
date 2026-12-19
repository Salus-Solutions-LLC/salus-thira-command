"""Restricted, pull-only observation inbox. No public inbound credential or payment dependency."""
from __future__ import annotations

import hashlib
import json
import os
import re

SITE = "7cbbad7e-e0ae-43e1-8266-0140cff3e74e"
COLLECTION = "Forms/contact032"
URL = "https://www.wixapis.com/wix-data/v2/items/query"
SOURCE = "Wix observation intake"
TAG = "OBS-WX-"
REVIEW = "Awaiting review"
# Only the incident description, reported time and the selected concern categories.
# No reporter fields, contact proxies, third-party names or physical descriptors.
CHECKS = ("multiCheckboxField",) + tuple("multiCheckboxField" + str(i) for i in range(2, 12))
FIELDS = ("_id", "dateField", "timeField", "longAnswerField", "longAnswerField2") + CHECKS
ROLES = {"System Administrator", "Program Owner", "Lead Assessor", "SME Assessor", "Assessment Director"}


class IntakeError(Exception):
    """Short status suitable for a job log. Never include form answers or credentials."""


def scope():
    organization = os.environ.get("SALUS_OBSERVATION_TENANT_ID", "")
    reviewers = os.environ.get("SALUS_OBSERVATION_REVIEWER_IDS", "")
    if not re.fullmatch(r"[1-9][0-9]{0,14}", organization) or not re.fullmatch(
            r"[1-9][0-9]{0,14}(?:,[1-9][0-9]{0,14}){0,49}", reviewers):
        raise IntakeError("Observation review scope is not configured")
    return int(organization), frozenset(map(int, reviewers.split(",")))


def permitted(conn, ctx, session_hash, current_time):
    """Never infer facility, reviewer or organization from free text or contact data."""
    from datetime import datetime
    try:
        tid, reviewers = scope()
        if (ctx.get("auth_mode") not in ("oidc", "session") or not session_hash
                or ctx.get("tenant_id") != tid or ctx.get("user_id") not in reviewers
                or ctx.get("role") not in ROLES or ctx.get("clearance") not in
                ("Restricted", "Sensitive", "Highly Sensitive")):
            return False
        session = conn.execute(
            """SELECT s.expires_at FROM auth_sessions s JOIN users u ON u.id=s.user_id
               WHERE u.id=? AND u.tenant_id=? AND u.status='Active' AND u.role=?
               AND u.sensitivity_clearance=? AND s.token_hash=?""",
            (ctx["user_id"], tid, ctx["role"], ctx["clearance"], session_hash)).fetchone()
        return bool(session and datetime.fromisoformat(
            str(session["expires_at"]).replace("Z", "+00:00")) > current_time)
    except (IntakeError, ValueError, OverflowError, TypeError):
        return False


def text_value(value, limit):
    if value is None:
        return ""
    if not isinstance(value, str) or len(value) > limit or "\0" in value:
        raise IntakeError("Invalid observation text")
    return value.strip()


def project(item):
    if not isinstance(item, dict) or item.get("dataCollectionId") != COLLECTION:
        raise IntakeError("Unexpected collection")
    data = item.get("data")
    ident = item.get("id")
    if not isinstance(data, dict) or not isinstance(ident, str) or not re.fullmatch(
            r"[A-Za-z0-9_-]{1,128}", ident) or data.get("_id") != ident:
        raise IntakeError("Missing or inconsistent source reference")
    ref = hashlib.sha256(f"{SITE}/{COLLECTION}/{ident}".encode()).hexdigest()
    date = text_value(data.get("dateField"), 80)
    clock = text_value(data.get("timeField"), 48)
    location = text_value(data.get("longAnswerField"), 1000)
    details = text_value(data.get("longAnswerField2"), 12000)
    selected = []
    for field in CHECKS:
        values = data.get(field, [])
        if not isinstance(values, list) or len(values) > 64:
            raise IntakeError("Invalid concern selection")
        selected.extend(text_value(v, 200) for v in values if v is not None)
    if not any((details, location, any(selected))):
        raise IntakeError("Source review required for incomplete observation")
    context = (
        "Unverified Wix observation. Reporter details withheld. The source form shows an "
        "emergency notice but records no acknowledgment. No urgency or time zone inferred.\n"
        f"Incident date and time as entered: {date or 'Not supplied'} / {clock or 'Not supplied'}\n"
        "Reported concerns: " + (" | ".join(selected) or "Not supplied")
    )
    return TAG + ref[:24].upper(), details, location, text_value(context, 4000)


def persist(conn, tenant, item, core, *, urgent=False):
    # A new external inbox item is never an assertion of public API consent, a
    # verified finding, or a member submission. Leave unknown times unpopulated.
    key, details, location, context = project(item)
    ts = core.now()
    try:
        row = conn.execute(
            """INSERT INTO observations (tenant_id,record_key,intake_type,reporter_choice,
               title,narrative,location,observed_at,context,reported_urgency,source_protection,
               status,retention_until,created_by,created_at,updated_at)
               VALUES(?,?,'Wix','Withheld','Wix observation',?,?,'',?,?,
               'Salus Restricted',?,?,?,?,?) ON CONFLICT(record_key) DO NOTHING RETURNING id""",
            (tenant, key, details, location, context, "Urgent" if urgent else "Unspecified", REVIEW, core._observation_retention(),
             SOURCE, ts, ts)).fetchone()
        if row is None:
            known = conn.execute(
                """SELECT narrative,location,context FROM observations WHERE record_key=?
                   AND tenant_id=? AND intake_type='Wix' AND source_protection='Salus Restricted'""",
                (key, tenant)).fetchone()
            if known is None or (known["narrative"], known["location"], known["context"]) != (
                    details, location, context):
                raise IntakeError("Source changed or scope mismatch")
            conn.rollback()
            return "unchanged"
        core._observation_event(conn, row["id"], "Received", "Pending restricted human review.", SOURCE)
        core.audit(conn, "OBSERVATION_WIX_RECEIVED", "observation", row["id"],
                   "Unverified observation received for review.", SOURCE)
        if urgent:
            conn.execute("SELECT pg_notify('salus_urgent','')")
        conn.commit()
        return "received"
    except Exception:
        conn.rollback()
        raise


def active_tenant(conn):
    tenant, reviewers = scope()
    active = conn.execute("""SELECT id,role,sensitivity_clearance FROM users
        WHERE tenant_id=? AND status='Active'""", (tenant,)).fetchall()
    if not any(r["id"] in reviewers and r["role"] in ROLES and r["sensitivity_clearance"]
               in ("Restricted", "Sensitive", "Highly Sensitive") for r in active):
        raise IntakeError("No authorized reviewer")
    conn.rollback()
    return tenant


def collect(conn, core, fetch):
    tenant = active_tenant(conn)
    counts = {"received": 0, "unchanged": 0, "held": 0}
    # Reconcile from the start so a delayed row cannot be skipped by a timestamp cursor.
    offset, seen = 0, set()
    while offset < 5000:
        payload = {"dataCollectionId": COLLECTION, "query": {
            "fields": list(FIELDS), "paging": {"limit": 50, "offset": offset},
            "sort": [{"fieldName": "_createdDate", "order": "ASC"},
                     {"fieldName": "_id", "order": "ASC"}]}, "returnTotalCount": True}
        page = fetch(payload)
        items, meta = page.get("dataItems"), page.get("pagingMetadata", {})
        total = meta.get("total")
        if (not isinstance(items, list) or len(items) > 50 or type(total) is not int
                or total < offset + len(items) or meta.get("tooManyToCount")
                or meta.get("offset", 0) != offset or meta.get("count") != len(items)):
            raise IntakeError("Unverified Wix page")
        for item in items:
            try:
                key = project(item)[0]
                if key in seen:
                    raise IntakeError("Duplicate record on page")
                seen.add(key)
                counts[persist(conn, tenant, item, core)] += 1
            except IntakeError:
                counts["held"] += 1
        offset += len(items)
        if offset == total:
            return counts
        if not items:
            raise IntakeError("Incomplete Wix page")
    raise IntakeError("Observation volume requires reconciliation")


def main():
    if os.getenv("SALUS_WIX_OBSERVATION_PULL") != "enabled":
        print("Wix observation pull disabled")
        return 0
    try:
        scope()
        if (os.getenv("SALUS_AUTH_MODE") != "oidc" or os.getenv("SALUS_DB_BACKEND") != "postgres"
                or os.getenv("SALUS_SECRET_BACKEND") not in ("azure", "azure_keyvault", "keyvault")
                or os.getenv("SALUS_WIX_OBSERVATION_READ_KEY")
                or os.getenv("SALUS_WIX_OBSERVATION_READ_KEY_KEYVAULT_NAME")):
            raise IntakeError("Deployment configuration incomplete")
        import httpx
        import app as core
        from secret_provider import secret
        key = secret("SALUS_WIX_OBSERVATION_READ_KEY")
        if not key or key != key.strip():
            raise IntakeError("Dedicated reader is missing")
        with httpx.Client(follow_redirects=False, timeout=15, trust_env=False) as client:
            def fetch(payload):
                response = client.post(URL, json=payload, headers={"Authorization": key,
                                       "wix-site-id": SITE, "Content-Type": "application/json"})
                if response.status_code != 200 or len(response.content) > 4_000_000:
                    raise IntakeError("Wix page unavailable")
                return response.json()
            conn = core.db()
            try:
                counts = collect(conn, core, fetch)
            finally:
                conn.close()
        print(json.dumps(counts, sort_keys=True))
        return int(bool(counts["held"]))
    except Exception:
        print("Observation collection incomplete. Check reader configuration and reconciliation.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
