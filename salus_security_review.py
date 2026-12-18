"""Read-only staff oversight. No prompts, provider calls, records or activation."""
import json
import os
import re
from contextlib import closing
from datetime import datetime, timedelta

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from salus_staff_internal import internal_assignment


HEADERS = {"Cache-Control": "private, no-store", "Vary": "Cookie"}
CHECKS = {"internet", "osint", "knowledge", "operations", "requirements"}
COUNTS = {"pending", "tests_run", "tests_passed"}
OPTIONAL = {"findings", "overdue", "corrective_actions", "accuracy_percent", "cost_usd_cents"}
FIELDS = COUNTS | OPTIONAL | {"tenant_id", "checks", "reviewed_at", "readiness", "status"}


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate key")
    return result


def _utc(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value):
        raise ValueError("Invalid timestamp")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def _review(tid, now):
    """An optional, time-limited human review. No browser-supplied source or free text."""
    raw = os.getenv(f"SALUS_SECURITY_REVIEW_{tid}", "")
    if not raw or len(raw) > 2048:
        return None
    try:
        data = json.loads(raw, object_pairs_hook=_unique)
        if not isinstance(data, dict) or data.keys() != FIELDS:
            return None
        if type(data["tenant_id"]) is not int or data.pop("tenant_id") != tid:
            return None
        age = _utc(now) - _utc(data["reviewed_at"])
        if not timedelta(0) <= age < timedelta(days=7):
            return None
        checks = data["checks"]
        if not isinstance(checks, dict) or checks.keys() != CHECKS:
            return None
        if any(v not in ("passed", "open", "failed") for v in checks.values()):
            return None
        if data["readiness"] not in ("held", "unverified", "approved"):
            return None
        if data["status"] not in ("green", "yellow", "orange", "red"):
            return None
        for field in COUNTS | OPTIONAL:
            value = data[field]
            if field in OPTIONAL and value is None:
                continue
            if type(value) is not int or not 0 <= value <= 999_999_999:
                return None
        if (data["accuracy_percent"] or 0) > 100 or data["tests_passed"] > data["tests_run"]:
            return None
        if data["pending"] and checks["requirements"] == "passed":
            return None
        # Never infer clearance from a feature switch, a score, or lack of events.
        if data["readiness"] == "approved" or data["status"] == "green":
            if (data["readiness"] != "approved" or set(checks.values()) != {"passed"}
                    or any(data[k] is None for k in OPTIONAL)
                    or any(data[k] for k in ("pending", "overdue", "findings", "corrective_actions"))
                    or not data["tests_run"] or data["tests_run"] != data["tests_passed"]):
                return None
        return data
    except (ValueError, RecursionError):
        return None


def _admin(request, env):
    env["require"](request, "admin")
    ctx = env["auth_context"](request)
    if (ctx.get("role") != "System Administrator" or env["protected_member_request"](request)
            or getattr(request.state, "level1a_report_tenant_id", None) is not None):
        raise PermissionError
    return ctx


def review_available(request, env):
    """An unverified or unavailable assignment must never interrupt normal navigation."""
    try:
        ctx = _admin(request, env)
        with closing(env["db"]()) as conn:
            internal_assignment(conn, ctx, request, env)
        return True
    except Exception:
        return False


def _summary(conn, ctx, now):
    tid = ctx["tenant_id"]
    interval = (tid, now[:10] + "T00:00:00Z", now)
    security = conn.execute("""
        SELECT COUNT(*) AS events_today,
               COUNT(CASE WHEN severity IN ('High','Critical') THEN 1 END) AS alerts_today
          FROM security_events WHERE tenant_id=? AND ts>=? AND ts<=?
    """, interval).fetchone()
    usage = conn.execute("""
        SELECT COUNT(CASE WHEN action='STAFF_AI_REQUEST' THEN 1 END) AS requests_today,
               COUNT(CASE WHEN action='STAFF_AI_ANSWER' THEN 1 END) AS answers_today,
               COUNT(CASE WHEN action='STAFF_AI_UNAVAILABLE' THEN 1 END) AS unavailable_today,
               COUNT(CASE WHEN action='STAFF_AI_WITHHELD' THEN 1 END) AS withheld_today
          FROM audit_log WHERE tenant_id=? AND ts>=? AND ts<=?
           AND action IN ('STAFF_AI_REQUEST','STAFF_AI_ANSWER','STAFF_AI_UNAVAILABLE','STAFF_AI_WITHHELD')
    """, interval).fetchone()
    limit = os.getenv("SALUS_STAFF_AI_DAILY_REQUESTS", "")
    return {
        "tenant_id": tid, "user_id": ctx["user_id"], "as_of": now,
        "security": dict(security),
        "llm": dict(usage, enabled=os.getenv("SALUS_STAFF_ASSISTANT_ENABLED") == "1",
                    daily_limit=int(limit) if re.fullmatch(r"[1-9][0-9]{0,3}", limit) else None),
        "review": _review(tid, now),
    }


def register_security_review(app, env):
    @app.get("/api/staff/security-review")
    def security_review(request: Request):
        try:
            if (request.headers.get("sec-fetch-site", "same-origin") != "same-origin"
                    or request.headers.get("x-salus-review") != "1" or request.query_params):
                raise PermissionError
            ctx = _admin(request, env)
            with closing(env["db"]()) as conn:
                internal_assignment(conn, ctx, request, env)
                data = _summary(conn, ctx, env["now"]())
                internal_assignment(conn, ctx, request, env)
                env["audit"](conn, "STAFF_SECURITY_REVIEW_VIEW", "staff_internal", ctx["user_id"],
                             "summary", ctx["username"], tenant_override=ctx["tenant_id"])
                conn.commit()
                return JSONResponse(data, headers=HEADERS)
        except (PermissionError, HTTPException) as exc:
            code = 401 if isinstance(exc, HTTPException) and exc.status_code == 401 else 403
        except Exception:
            # A failed read or audit cannot be misreported as a clean result.
            code = 503
        return JSONResponse({"detail": "Review unavailable"}, status_code=code, headers=HEADERS)
