"""In-process HTTP fixture for the published image on owned, private test servers."""

import json
import os
import re
from contextlib import closing
from datetime import date, datetime, timezone

run = os.environ["PITR_RUN_ID"]
mode = os.environ["PITR_MODE"]
assert re.fullmatch(r"[0-9]{6,16}", run) and mode in {"seed", "after", "verify"}
prefix = f"salcapa-pitr319-{run}"
host = os.environ["SALUS_POSTGRES_HOST"]
assert host.split(".", 1)[0] == f"{prefix}-{'r' if mode == 'verify' else 's'}"
assert host.endswith(".postgres.database.azure.com")
assert os.environ["SALUS_POSTGRES_USER"] == f"{prefix}-id"
assert os.environ["SALUS_POSTGRES_DATABASE"] == "postgres"
assert os.environ["SALUS_AUTH_MODE"] == "prototype" and os.environ["SALUS_POSTGRES_AUTH"] == "entra"
assert os.environ.get("SALUS_DATABASE_URL", "") == ""

# The non-root test job has no per-user PostgreSQL root.crt. Use the
# image's existing Debian trust store and require host verification.
import ssl

if os.environ.get("SALUS_POSTGRES_SSLMODE") != "verify-full":
    raise RuntimeError("Full server certificate verification is required")
bundle = "/etc/ssl/certs/ca-certificates.crt"
if not ssl.create_default_context(cafile=bundle).get_ca_certs():
    raise RuntimeError("Synthetic recovery trust store is empty")
os.environ["PGSSLROOTCERT"] = bundle

from fastapi.testclient import TestClient
import app as core

fixture_user = "Fictional v3.319 PITR reviewer"
original_auth = core.auth_context


def fixture_auth(request):
    ctx = original_auth(request)
    # This module is an ephemeral test command. TestClient makes in-process
    # requests only, and the job never starts a listening application server.
    if (ctx["tenant_id"] == 1 and ctx["role"] == "System Administrator" and ctx["user"] == fixture_user
            and request.url.path.endswith("/protection-check")):
        return {**ctx, "auth_mode": "oidc", "user_id": 1, "clearance": "Highly Sensitive"}
    return ctx


core.auth_context = fixture_auth
from salcapa_runtime import app

assert app.state.salcapa_release_version == "3.319"
path = "/api/salops/preparedness/corrective-actions"
title = f"Fictional protection test {run}"
topic = f"fictional-pitr-{run}"
sentinel = f"fictional-after-point-{run}"
staff = {"X-Salus-Role": "System Administrator", "X-Salus-Tenant": "1", "X-Salus-User": fixture_user}
member = {**staff, "X-Salus-Role": "Client Executive"}


def expect(response, status=200):
    assert response.status_code == status, (response.request.method, response.request.url.path, response.status_code)
    return response.json()


with TestClient(app) as client:
    if mode == "seed":
        action_id = expect(client.post(path, headers=staff, json={"assessment_id": 1, "title": title,
            "description": "Fictional backup notification", "owner": fixture_user, "due_date": "21 December 2026"}))["id"]
        action = f"{path}/{action_id}"
        for status, extra in [("In Progress", {}), ("Implemented", {"completion_evidence": ["fictional receipt"]}),
                              ("Awaiting Validation", {})]:
            expect(client.post(f"{action}/transition", headers=staff,
                               json={"status": status, "reason": "Synthetic fixture progression", **extra}))
        stamp = core.now()
        with closing(core.db()) as conn:
            from salcapa_discovery import SCHEMA
            conn.execute(SCHEMA)
            decision = conn.execute(
                "INSERT INTO decisions(assessment_id,decision_type,authority,created_at,updated_at) VALUES(?,?,?,?,?) RETURNING id",
                (1, "Approve", fixture_user, stamp, stamp)).fetchone()["id"]
            evidence = conn.execute(
                "INSERT INTO evidence(assessment_id,title,evidence_date,verification_status,lifecycle_status,created_at,updated_at) "
                "VALUES(?,?,?,?,?,?,?) RETURNING id",
                (1, "Fictional evidence", date.today().isoformat(), "Verified", "Current", stamp, stamp)).fetchone()["id"]
            conn.execute("INSERT INTO discovery_library_revisions (tenant_id,topic_key,revision,name_key,data_json,author_id,recorded_at) VALUES(?,?,?,?,?,?,?)",
                         (1, topic, 1, topic, json.dumps({"status": "ready", "content": {"title": title}}), 1, stamp))
            conn.commit()
        saved = expect(client.post(f"{action}/protection-check", headers=staff, json={
            "expected_revision": 0, "decision_id": decision, "decision": "Improve", "topic_key": topic,
            "topic_revision": 1, "risk_or_requirement": "Fictional notification gap", "current_safeguard": "Synthetic alert",
            "acceptance_criterion": "Nine of ten recipients act", "evidence_id": evidence, "observation": "Nine acted",
            "contrary_evidence": "One missed the alert", "effort": "Exercise fixture", "outcome": "Met",
        }))
        assert saved["revision"] == 1
        expect(client.post(f"{action}/release", headers=staff,
                           json={"approved_for_member": True, "reason": "Fictional exercise release"}))
        print("PITR_FIXTURE_COMMITTED_UTC=" + datetime.now(timezone.utc).isoformat(timespec="seconds"))
    elif mode == "after":
        with closing(core.db()) as conn:
            conn.execute("INSERT INTO decisions(assessment_id,decision_type,authority,rationale,created_at,updated_at) VALUES(?,?,?,?,?,?)",
                         (1, "Test", fixture_user, sentinel, core.now(), core.now()))
            conn.commit()
        print("PITR_POST_POINT_MARKER_COMMITTED")
    else:
        with closing(core.db()) as conn:
            matches = conn.execute("SELECT id FROM salops_preparedness_corrective_actions WHERE tenant_id=? AND title=?",
                                   (1, title)).fetchall()
            assert len(matches) == 1
            action_id = matches[0]["id"]
            history = conn.execute("SELECT event_type,changed_by FROM salops_preparedness_events "
                                   "WHERE tenant_id=? AND entity_id=? ORDER BY event_no", (1, action_id)).fetchall()
            assert [(row["event_type"], row["changed_by"]) for row in history] == [
                (event, fixture_user) for event in ("Create", "Transition In Progress", "Transition Implemented",
                    "Transition Awaiting Validation", "Protection Check Reviewed", "Disclosure")]
            assert conn.execute("SELECT id FROM decisions WHERE rationale=?", (sentinel,)).fetchone() is None
        check = f"{path}/{action_id}/protection-check"
        saved = expect(client.get(check, headers=staff))
        assert saved["revision"] == 1 and saved["saved_check"]["topic_key"] == topic
        assert saved["effectiveness"] == "Target met at this check"
        assert expect(client.get(check, headers=member)) == {"effectiveness": "See the released assessment report"}
        expect(client.get(check, headers={**member, "X-Salus-Tenant": "2"}), 404)
        print("V3319_AZURE_PITR_PASS: restored protection check, six audit events, tenant scope, post-point marker absent")
