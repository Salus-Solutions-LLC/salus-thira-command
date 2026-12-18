"""Explicit Salus internal assignment. No customer record or assessment rights."""
import hashlib
import hmac
import os
import re

from salus_research import LEVELS, STAFF, project_chat_assignment


def _pin_name(tid, uid, owner):
    scope = "SALUS_STAFF_CHAT_OWNER" if owner else "SALUS_STAFF_INTERNAL"
    return f"{scope}_{tid}_{uid}"


def chat_menu_configured(ctx, request, env):
    """Present the menu only to an eligible sign-in with a configured binding."""
    tid, uid = ctx.get("tenant_id"), ctx.get("user_id")
    owner = project_chat_assignment(ctx)
    return (env.get("AUTH_MODE") == "oidc" and env.get("OIDC_PROVIDER_NAME") == "entra"
            and ctx.get("auth_mode") == "oidc" and (owner or ctx.get("role") in STAFF)
            and ctx.get("clearance") in LEVELS
            and getattr(request.state, "level1a_report_tenant_id", None) is None
            and all(type(v) is int and v > 0 for v in (tid, uid))
            and os.getenv("SALUS_STAFF_INTERNAL_ENABLED") == "1"
            and os.getenv("SALUS_STAFF_CHAT_VAULT_ENABLED") == "1"
            and os.getenv("SALUS_SECRET_BACKEND", "").strip().lower()
            in ("azure", "azure_keyvault", "keyvault")
            and bool(re.fullmatch(r"[0-9a-f]{64}", os.getenv(_pin_name(tid, uid, owner), ""))))


def internal_ai_enabled(ctx):
    return (os.getenv(f"SALUS_STAFF_INTERNAL_AI_{ctx['tenant_id']}_{ctx['user_id']}") == "1"
            and os.getenv("SALUS_SECRET_BACKEND", "").strip().lower()
            in ("azure", "azure_keyvault", "keyvault"))


def internal_assignment(conn, ctx, request, env):
    if ctx.get("role") not in STAFF:
        raise PermissionError
    _verify_assignment(conn, ctx, request, env, owner=False)


def dashboard_assignment(conn, ctx, request, env):
    """Project pins are always checked separately from internal work authority."""
    if not chat_menu_configured(ctx, request, env):
        raise PermissionError
    if project_chat_assignment(ctx):
        _verify_assignment(conn, ctx, request, env, owner=True)
        return "project"
    else:
        internal_assignment(conn, ctx, request, env)
        return "personal"


def _verify_assignment(conn, ctx, request, env, *, owner):
    tid, uid = ctx.get("tenant_id"), ctx.get("user_id")
    if (os.getenv("SALUS_STAFF_INTERNAL_ENABLED") != "1"
            or env.get("AUTH_MODE") != "oidc" or ctx.get("auth_mode") != "oidc"
            or env.get("OIDC_PROVIDER_NAME") != "entra"
            or any(type(v) is not int or v <= 0 for v in (tid, uid))
            or ctx.get("clearance") not in LEVELS):
        raise PermissionError
    pin = os.getenv(_pin_name(tid, uid, owner), "")
    token = request.cookies.get("salus_session", "")
    if not token or not re.fullmatch(r"[0-9a-f]{64}", pin):
        raise PermissionError

    # Match the current session to the server's acceptance event for that sign-in.
    # Do not accept a historical login for a different session, role or account.
    rows = conn.execute("""
        SELECT u.external_subject, e.external_subject_sha256, e.oidc_issuer_sha256
        FROM users u JOIN tenants t ON t.id=u.tenant_id
        JOIN auth_sessions s ON s.user_id=u.id
        JOIN identity_acceptance_events e ON e.user_id=u.id AND e.tenant_id=u.tenant_id
            AND e.accepted_at=s.created_at AND e.session_expires_at=s.expires_at
            AND e.mapped_role=u.role AND e.mapped_clearance=u.sensitivity_clearance
            AND e.identity_provider=u.identity_provider
        WHERE u.id=? AND u.tenant_id=? AND u.status='Active' AND t.status='Active'
            AND u.identity_provider='entra' AND u.role=? AND u.sensitivity_clearance=?
            AND e.authority_source='server_user_mapping'
            AND e.authentication_method='oidc_authorization_code'
            AND s.token_hash=? AND s.expires_at>?
        LIMIT 2
    """, (uid, tid, ctx["role"], ctx["clearance"], env["_hash_token"](token), env["now"]())).fetchall()
    if len(rows) != 1:
        raise PermissionError
    row = rows[0]
    subject, issuer = row["external_subject_sha256"], row["oidc_issuer_sha256"]
    if (not row["external_subject"] or not re.fullmatch(r"[0-9a-f]{64}", issuer or "")
            or env["_hash_token"](row["external_subject"]) != subject):
        raise PermissionError
    purpose = "salus-work-chats-owner-v1" if owner else "salus-internal-v1"
    binding = f"{purpose}|{tid}|{uid}|{issuer}|{subject}"
    if not hmac.compare_digest(pin, hashlib.sha256(binding.encode("ascii")).hexdigest()):
        raise PermissionError
