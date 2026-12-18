"""Synthetic tenant and assignment tests. No live sessions or paid services."""
import ast
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from unittest.mock import Mock, patch

from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient
import pytest

import salus_security_review as service

ROUTE = "/api/staff/security-review"
HEADERS = {"X-Salus-Review": "1"}
ADMIN = "System Administrator"
NOW = "2026-12-18T03:55:00Z"
KEY = "SALUS_SECURITY_REVIEW_3"
REVIEW = dict(tenant_id=3, reviewed_at="2026-12-18T03:00:00Z",
              checks=dict(internet="passed", osint="passed", knowledge="open",
                          operations="open", requirements="open"),
              pending=12, findings=None, overdue=None, corrective_actions=None,
              tests_passed=4, tests_run=4, accuracy_percent=None, cost_usd_cents=None,
              readiness="held", status="orange")


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


@pytest.fixture
def setup(tmp_path):
    def db():
        conn = sqlite3.connect(tmp_path / "synthetic.db")
        conn.row_factory = sqlite3.Row
        return conn

    subject, issuer = digest("fixture"), digest("test-issuer")
    conn = db()
    conn.executescript("""
        CREATE TABLE users(id,tenant_id,identity_provider,role,status,sensitivity_clearance,external_subject);
        CREATE TABLE tenants(id,status);
        CREATE TABLE auth_sessions(user_id,token_hash,created_at,expires_at);
        CREATE TABLE identity_acceptance_events(
            tenant_id,user_id,identity_provider,external_subject_sha256,mapped_role,mapped_clearance,
            authority_source,authentication_method,oidc_issuer_sha256,accepted_at,session_expires_at);
        CREATE TABLE audit_log(tenant_id,action,ts,detail);
        CREATE TABLE security_events(tenant_id,severity,ts,detail);
        INSERT INTO tenants VALUES(3,'Active');
        INSERT INTO users VALUES(5,3,'entra','System Administrator','Active','Restricted','fixture');
        INSERT INTO security_events VALUES
            (3,'Info','2026-12-18T00:00:00Z','private'),
            (3,'High','2026-12-18T01:10:00Z','private'),
            (3,'Critical','2026-12-18T01:20:00Z','private'),
            (3,'High','2026-12-17T23:59:59Z','private'),
            (3,'High','2026-12-18T07:00:00Z','private'),
            (NULL,'High','2026-12-18T00:00:00Z','private'),
            (4,'High','2026-12-18T00:00:00Z','private');
        INSERT INTO audit_log VALUES
            (3,'STAFF_AI_REQUEST','2026-12-18T01:00:00Z','private'),
            (3,'STAFF_AI_ANSWER','2026-12-18T01:01:00Z','private'),
            (3,'STAFF_AI_REQUEST','2026-12-18T01:02:00Z','private'),
            (3,'STAFF_AI_UNAVAILABLE','2026-12-18T01:03:00Z','private'),
            (4,'STAFF_AI_REQUEST','2026-12-18T01:04:00Z','private'),
            (3,'STAFF_AI_REQUEST','2026-12-17T23:59:59Z','private'),
            (3,'STAFF_AI_ANSWER','2026-12-18T07:59:59Z','private');
    """)
    conn.execute("INSERT INTO auth_sessions VALUES(5,?,'2026-12-18T01:00:00Z','2026-12-18T05:00:00Z')",
                 (digest("synthetic"),))
    conn.execute("""INSERT INTO identity_acceptance_events VALUES(3,5,'entra',?,?,
                   'Restricted','server_user_mapping','oidc_authorization_code',?,
                   '2026-12-18T01:00:00Z','2026-12-18T05:00:00Z')""", (subject, ADMIN, issuer))
    conn.commit()
    ctx = dict(auth_mode="oidc", role=ADMIN, tenant_id=3, user_id=5, username="private",
               clearance="Restricted", user="synthetic")

    def audit(c, action, kind, target, detail, name, tenant_override):
        c.execute("INSERT INTO audit_log VALUES(?,?,?,?)", (tenant_override, action, NOW, detail))

    def require(request, permission):
        if permission != "admin":
            raise HTTPException(403, "private")

    env = dict(db=db, AUTH_MODE="oidc", OIDC_PROVIDER_NAME="entra", require=require,
               protected_member_request=lambda r: False, auth_context=lambda r: ctx, audit=audit,
               _hash_token=digest, now=lambda: NOW, Request=Request, role=lambda r: ctx["role"],
               actor=lambda r: ctx["user"], PROTECTED_MEMBER_ROLES={"Client Executive", "Contributor"},
               ROLE_PERMISSIONS={ADMIN: {"read", "write", "admin"}})
    # Exercise the actual menu and registration code without loading the live database.
    app = env["app"] = FastAPI()
    path = Path(__file__).resolve().parents[1] / "app.py"
    nodes = ast.parse(path.read_text(encoding="utf-8-sig")).body
    chosen = [n for n in nodes if (isinstance(n, ast.FunctionDef) and n.name == "salcapa_workspace_contract")
              or (isinstance(n, ast.ImportFrom) and n.module == "salus_security_review")
              or (isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
                  and getattr(n.value.func, "id", "") == "register_security_review")]
    exec(compile(ast.Module(body=chosen, type_ignores=[]), str(path), "exec"), env)
    app.get("/menu")(env["salcapa_workspace_contract"])
    pin = digest(f"salus-internal-v1|3|5|{issuer}|{subject}")
    with patch.dict(os.environ, {"SALUS_STAFF_INTERNAL_ENABLED": "1",
                                 "SALUS_STAFF_INTERNAL_3_5": pin, KEY: json.dumps(REVIEW)}, clear=True):
        with TestClient(app) as client:
            client.cookies.set("salus_session", "synthetic")
            yield client, conn, ctx, env
    conn.close()


def test_scoped_counts_audit_and_no_provider(setup):
    client, conn, _, _ = setup
    with patch("secret_provider.secret", side_effect=AssertionError), \
            patch("salus_staff_assistant.guidance", side_effect=AssertionError):
        assert client.get("/menu").json()["security_review_available"] is True
        response = client.get(ROUTE, headers=HEADERS)
    assert response.status_code == 200 and "no-store" in response.headers["cache-control"]
    assert response.json() == dict(
        as_of=NOW, tenant_id=3, user_id=5, security=dict(events_today=3, alerts_today=2),
        llm=dict(enabled=False, requests_today=2, answers_today=1, unavailable_today=1, withheld_today=0,
                 daily_limit=None),
        review={k: v for k, v in REVIEW.items() if k != "tenant_id"})
    assert "private" not in response.text
    rows = conn.execute("SELECT * FROM audit_log WHERE action='STAFF_SECURITY_REVIEW_VIEW'").fetchall()
    assert len(rows) == 1 and rows[0]["tenant_id"] == 3 and rows[0]["detail"] == "summary"
    assert conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 8
    assert conn.execute("SELECT COUNT(*) FROM security_events").fetchone()[0] == 7


def test_withheld_counts_use_event_time_and_tenant(setup):
    client, conn, _, _ = setup
    # A reply can be withheld after midnight for an earlier reservation.
    conn.executemany("INSERT INTO audit_log VALUES(?, 'STAFF_AI_WITHHELD', ?, 'private')", [
        (3, '2026-12-17T23:59:59Z'), (3, '2026-12-18T00:00:00Z'),
        (4, '2026-12-18T00:00:01Z'), (3, NOW), (3, '2026-12-18T03:55:01Z'),
    ])
    conn.commit()
    response = client.get(ROUTE, headers=HEADERS)
    assert response.status_code == 200 and "private" not in response.text
    assert response.json()["llm"] == dict(
        enabled=False, requests_today=2, answers_today=1, unavailable_today=1,
        withheld_today=2, daily_limit=None)


def test_unlinked_review_and_switch_are_not_clearance(setup):
    client, _, _, _ = setup
    del os.environ[KEY]
    os.environ.update(SALUS_STAFF_ASSISTANT_ENABLED="1", SALUS_STAFF_AI_DAILY_REQUESTS="12")
    data = client.get(ROUTE, headers=HEADERS).json()
    assert data["review"] is None and data["llm"]["enabled"] is True
    assert data["llm"]["daily_limit"] == 12
    os.environ["SALUS_STAFF_AI_DAILY_REQUESTS"] = "99999"
    assert client.get(ROUTE, headers=HEADERS).json()["llm"]["daily_limit"] is None


def test_other_roles_and_identity_mismatch_hide_review(setup):
    client, _, ctx, env = setup
    for role in ("Program Owner", "Assessment Director", "Lead Assessor", "SME Assessor",
                 "Auditor", "Contributor", "Client Executive", "Other"):
        with patch.dict(ctx, role=role):
            assert "security_review_available" not in client.get("/menu").json()
            assert client.get(ROUTE, headers=HEADERS).status_code == 403
    for change in (dict(tenant_id=4), dict(user_id=9), dict(clearance="Standard"),
                   dict(auth_mode="session"), dict(auth_mode="prototype")):
        with patch.dict(ctx, change):
            assert "security_review_available" not in client.get("/menu").json()
            assert client.get(ROUTE, headers=HEADERS).status_code == 403
    for change in (dict(AUTH_MODE="session"), dict(OIDC_PROVIDER_NAME="other"),
                   dict(protected_member_request=lambda r: True)):
        with patch.dict(env, change):
            assert client.get(ROUTE, headers=HEADERS).status_code == 403
    env["require"] = lambda r, perm: setattr(r.state, "level1a_report_tenant_id", 4)
    assert "security_review_available" not in client.get("/menu").json()
    assert client.get(ROUTE, headers=HEADERS).status_code == 403


def test_project_shortcuts_do_not_grant_review_access(setup):
    client, conn, ctx, _ = setup
    conn.execute("UPDATE users SET sensitivity_clearance='Highly Sensitive'")
    conn.execute("UPDATE identity_acceptance_events SET mapped_clearance='Highly Sensitive'")
    conn.commit()
    ctx["clearance"] = "Highly Sensitive"
    independent = os.environ.pop("SALUS_STAFF_INTERNAL_3_5")
    owner = digest(f"salus-work-chats-owner-v1|3|5|{digest('test-issuer')}|{digest('fixture')}")
    os.environ.update(SALUS_STAFF_CHAT_OWNER_3_5=owner, SALUS_STAFF_CHAT_VAULT_ENABLED="1",
                      SALUS_SECRET_BACKEND="azure")
    # In the v3.292 line the project PIN is reserved for the Program Owner.
    # It must never confer review access, even after a role transition.
    def set_role(role):
        conn.execute("UPDATE users SET role=?", (role,))
        conn.execute("UPDATE identity_acceptance_events SET mapped_role=?", (role,))
        conn.commit()
        ctx["role"] = role

    def owner_only():
        set_role("Program Owner")
        menu = client.get("/menu").json()
        assert menu["work_chats_available"] is True
        assert "security_review_available" not in menu
        assert client.get(ROUTE, headers=HEADERS).status_code == 403

    def unassigned_admin():
        set_role(ADMIN)
        menu = client.get("/menu").json()
        assert "work_chats_available" not in menu
        assert "security_review_available" not in menu
        assert client.get(ROUTE, headers=HEADERS).status_code == 403

    owner_only()
    unassigned_admin()
    os.environ["SALUS_STAFF_INTERNAL_3_5"] = independent
    assigned = client.get("/menu").json()
    assert assigned["work_chats_available"] is True
    assert assigned["security_review_available"] is True
    assert client.get(ROUTE, headers=HEADERS).status_code == 200
    del os.environ["SALUS_STAFF_INTERNAL_3_5"]
    unassigned_admin()
    owner_only()
    assert conn.execute(
        "SELECT COUNT(*) FROM audit_log WHERE action='STAFF_SECURITY_REVIEW_VIEW'"
    ).fetchone()[0] == 1


def test_origin_session_permission_and_revocation(setup):
    client, conn, _, env = setup
    assert client.get(ROUTE).status_code == 403
    assert client.get(ROUTE + "?tenant_id=4", headers=HEADERS).status_code == 403
    assert client.get(ROUTE, headers={**HEADERS, "Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert client.post(ROUTE, headers=HEADERS).status_code == 405
    for code in (401, 403):
        with patch.dict(env, require=Mock(side_effect=HTTPException(code, "private"))):
            r = client.get(ROUTE, headers=HEADERS)
            assert r.status_code == code and "private" not in r.text
    client.cookies.clear()
    assert client.get(ROUTE, headers=HEADERS).status_code == 403
    client.cookies.set("salus_session", "synthetic")
    original = service._summary

    def withdraw(*args):
        data = original(*args)
        del os.environ["SALUS_STAFF_INTERNAL_3_5"]
        return data

    with patch.object(service, "_summary", withdraw):
        assert client.get(ROUTE, headers=HEADERS).status_code == 403
    assert "security_review_available" not in client.get("/menu").json()
    assert conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 7


def test_audit_failure_and_unavailable_database_stay_private(setup):
    client, _, _, env = setup
    for key in ("audit", "db"):
        with patch.dict(env, {key: Mock(side_effect=RuntimeError("private"))}):
            response = client.get(ROUTE, headers=HEADERS)
            assert response.status_code == 503 and response.json() == {"detail": "Review unavailable"}
            assert "no-store" in response.headers["cache-control"]
            if key == "db":
                home = client.get("/menu")
                assert home.status_code == 200 and "security_review_available" not in home.json()


def test_review_schema_scope_and_expiry(monkeypatch):
    for change in (dict(tenant_id=4), dict(tenant_id=True), dict(secret="private"),
                   dict(reviewed_at="2026-12-11T03:55:00Z"), dict(reviewed_at="2026-12-18T03:55:01Z"),
                   dict(reviewed_at=12), dict(checks=dict(REVIEW["checks"], private="text")),
                   dict(checks=dict(REVIEW["checks"], internet="unknown")), dict(overdue=-1),
                   dict(status="green"), dict(tests_passed=5), dict(tests_run=True),
                   dict(accuracy_percent=101), dict(readiness="approved")):
        monkeypatch.setenv(KEY, json.dumps({**REVIEW, **change}))
        assert service._review(3, NOW) is None
    for raw in ("[", "x" * 2049, json.dumps(REVIEW)[:-1] + ',"pending":0}', '{"private":1}'):
        monkeypatch.setenv(KEY, raw)
        assert service._review(3, NOW) is None
    monkeypatch.setenv(KEY, json.dumps(dict(REVIEW, reviewed_at="2026-12-11T03:55:01Z")))
    assert service._review(3, NOW)["pending"] == 12


def test_review_never_infers_approval(monkeypatch):
    complete = dict(REVIEW, checks=dict.fromkeys(REVIEW["checks"], "passed"), pending=0,
                    findings=0, overdue=0, corrective_actions=0, accuracy_percent=95,
                    cost_usd_cents=200, status="green", readiness="approved")
    monkeypatch.setenv(KEY, json.dumps(complete))
    assert service._review(3, NOW)["readiness"] == "approved"
    for change in (dict(tests_passed=0, tests_run=0), dict(pending=1), dict(tests_passed=3),
                   dict(accuracy_percent=None), dict(cost_usd_cents=None), dict(findings=None),
                   dict(overdue=1), dict(checks=dict(complete["checks"], osint="open")),
                   dict(readiness="held")):
        monkeypatch.setenv(KEY, json.dumps(dict(complete, **change)))
        assert service._review(3, NOW) is None
