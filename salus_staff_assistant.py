"""Staff-only, opt-in public methodology help. Never accept a prompt or a file."""
import os
import re

import httpx
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from salus_research import assigned, chat_links
from salus_staff_reference import REFERENCE
from salus_staff_internal import internal_assignment, internal_ai_enabled, dashboard_assignment

AREAS = {
    "work": "organizing a professional assessment task",
    "public": "evaluating public sources and checking independent corroboration",
    "library": "checking document editions, provenance and permitted use",
    "advance": "planning accessible travel, scheduling and service continuity",
    "review": "reviewing evidence quality, uncertainty and contrary evidence",
}
QUESTIONS = {
    "start": "What are the first three steps?",
    "check": "What assumptions should I challenge and how can I check them?",
    "gaps": "What missing evidence would change the conclusion?",
    "example": "Show a short fictional example with a clear limitation.",
    "handoff": "Give me a handoff checklist for a human reviewer.",
}
INSTRUCTIONS = ("Provide general guidance in plain English in 180 words or fewer. "
                "Never infer case facts or make a decision. Identify what needs human verification. "
                "Do not claim to have inspected records or accessed live sources.")
HEADERS = {"Cache-Control": "private, no-store"}


class InternalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    assessment_id: int | None = Field(default=None, gt=0, le=9223372036854775807)
    internal: bool = False
    area: str = Field(max_length=16)
    question: str = Field(max_length=16)


def configuration(ctx):
    if os.getenv("SALUS_STAFF_ASSISTANT_ENABLED") != "1":
        return None
    if os.getenv(f"SALUS_STAFF_ASSISTANT_{ctx['tenant_id']}_{ctx['user_id']}") != "1":
        return None
    # Production uses the existing managed identity, never a browser credential.
    if os.getenv("SALUS_SECRET_BACKEND", "").strip().lower() in ("azure", "azure_keyvault", "keyvault"):
        if (os.getenv("SALUS_STAFF_OPENAI_KEY") is not None
                or os.getenv("SALUS_STAFF_OPENAI_KEY_KEYVAULT_NAME", "salus-staff-openai-key") != "salus-staff-openai-key"):
            return None
        from secret_provider import secret, SecretProviderError
        try:
            key = secret("SALUS_STAFF_OPENAI_KEY").strip()
        except SecretProviderError:
            return None
    else:
        key = os.getenv("SALUS_STAFF_OPENAI_KEY", "").strip()
    model = os.getenv("SALUS_STAFF_OPENAI_MODEL", "")
    limit = os.getenv("SALUS_STAFF_AI_DAILY_REQUESTS", "")
    if not key or not re.fullmatch(r"[a-zA-Z0-9._-]{1,96}", model):
        return None
    if not re.fullmatch(r"[1-9][0-9]{0,3}", limit):
        return None
    return key, model, int(limit)


def public_question(area, question):
    return f"For {AREAS[area]}, answer this question. {QUESTIONS[question]}"


def guidance(key, model, area, question):
    payload = {"model": model, "instructions": INSTRUCTIONS,
               "input": public_question(area, question), "store": False,
               "max_output_tokens": 800}
    response = httpx.post("https://api.openai.com/v1/responses",
                          headers={"Authorization": "Bearer " + key},
                          json=payload, timeout=25, follow_redirects=False, trust_env=False)
    response.raise_for_status()
    data = response.json()
    if data.get("status") != "completed":
        raise ValueError("No completed answer")
    parts = [item["text"] for msg in data["output"]
             if msg.get("type") == "message" and msg.get("role") == "assistant"
             for item in msg["content"] if item.get("type") == "output_text"]
    answer = "\n".join(parts).strip()
    if not answer or len(answer) > 6000:
        raise ValueError("Invalid answer")
    return answer


def register_staff_assistant(app, env):
    def identity(request):
        env["require"](request, "read")
        if (env["AUTH_MODE"] not in ("oidc", "session")
                or env["protected_member_request"](request)
                or getattr(request.state, "level1a_report_tenant_id", None) is not None):
            raise PermissionError
        return env["auth_context"](request)

    @app.post("/api/staff/internal-work")
    def internal_work(query: InternalRequest, request: Request):
        if request.headers.get("sec-fetch-site", "same-origin") != "same-origin":
            raise HTTPException(403, "Internal work unavailable")
        conn = env["db"]()
        try:
            ctx = identity(request)
            dashboard = request.headers.get("x-salus-work-chats") == "1"
            authorize = dashboard_assignment if dashboard else internal_assignment
            scope = authorize(conn, ctx, request, env)
            if dashboard:
                # A dashboard request has no case scope or AI dependency.
                links = chat_links(ctx, dashboard=True)
            else:
                links = (chat_links(ctx)
                         if os.getenv("SALUS_STAFF_CHAT_VAULT_ENABLED") == "1" else {})
                assistant = catalog(ctx) if internal_ai_enabled(ctx) else None
            # Vault calls can take time. Recheck the assignment before disclosing any route.
            if authorize(conn, ctx, request, env) != scope:
                raise PermissionError
            env["audit"](conn, "STAFF_INTERNAL_VIEW", "staff_internal", ctx["user_id"],
                         "work_chats" if dashboard else "general", ctx["username"], tenant_override=ctx["tenant_id"])
            conn.commit()
            if dashboard:
                shared = scope == "project" and ctx["role"] == "System Administrator"
                return JSONResponse({**({"project_only": True} if shared else {}),
                                     "chats": links, "user_id": ctx["user_id"],
                                     "tenant_id": ctx["tenant_id"]}, headers=HEADERS)
            return JSONResponse({"chats": links, "reference": REFERENCE, "assistant": assistant},
                                headers=HEADERS)
        except PermissionError:
            raise HTTPException(403, "Internal work unavailable") from None
        finally:
            conn.close()

    @app.post("/api/staff/assistant")
    def ask(query: Question, request: Request):
        if ((query.internal and "assessment_id" in query.model_fields_set)
                or (not query.internal and query.assessment_id is None)):
            raise HTTPException(422, "Select exactly one work area")
        if (query.area not in AREAS or query.question not in QUESTIONS
                or request.headers.get("x-salus-guidance") != "1"
                or request.headers.get("sec-fetch-site", "same-origin") != "same-origin"):
            raise HTTPException(400, "Invalid guidance request")
        conn = env["db"]()
        try:
            ctx = identity(request)
            aid = query.assessment_id
            tid = ctx["tenant_id"]

            def authorize():
                if query.internal:
                    internal_assignment(conn, ctx, request, env)
                    if not internal_ai_enabled(ctx):
                        raise PermissionError
                else:
                    assigned(conn, ctx, aid)

            if query.internal:
                authorize()
            config = configuration(ctx)
            if not config:
                raise PermissionError
            key, model, limit = config
            # Serialize daily reservations for this tenant. Never hold the lock over HTTP.
            if env["DB_BACKEND"] == "sqlite":
                conn.execute("BEGIN IMMEDIATE")
            else:
                conn.execute("SELECT id FROM tenants WHERE id=? FOR UPDATE", (tid,)).fetchone()
            authorize()
            used = conn.execute(
                "SELECT COUNT(*) AS used FROM audit_log WHERE tenant_id=? AND action=? AND ts>=?",
                (tid, "STAFF_AI_REQUEST", env["now"]()[:10] + "T00:00:00Z")).fetchone()["used"]
            if used >= limit:
                raise HTTPException(429, "Daily guidance limit reached")
            def record(action):
                env["audit"](conn, action, "staff_internal" if query.internal else "assessment",
                             ctx["user_id"] if query.internal else aid,
                             f"{query.area}/{query.question}/{model}", ctx["username"],
                             tenant_override=tid)
                conn.commit()
            record("STAFF_AI_REQUEST")
            try:
                answer = guidance(key, model, query.area, query.question)
            except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
                record("STAFF_AI_UNAVAILABLE")
                raise HTTPException(503, "Guidance unavailable") from None
            try:
                authorize()
                if configuration(ctx) != config:
                    raise PermissionError
            except PermissionError:
                # The request consumed quota, but the reply must not be released.
                record("STAFF_AI_WITHHELD")
                raise
            record("STAFF_AI_ANSWER")
            return JSONResponse({"answer": answer}, headers=HEADERS)
        except PermissionError:
            raise HTTPException(403, "Guidance unavailable for this assignment") from None
        finally:
            conn.close()

    def catalog(ctx):
        if not configuration(ctx):
            return None
        return {"instructions": INSTRUCTIONS, "questions": {
            area: {code: public_question(area, code) for code in QUESTIONS} for area in AREAS}}
    return catalog
