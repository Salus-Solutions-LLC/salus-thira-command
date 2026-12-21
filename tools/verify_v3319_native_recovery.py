"""Seed or verify a fictional protection check in an isolated PostgreSQL recovery."""

import json
import os
import sys
from contextlib import closing
from urllib.parse import urlsplit

MODE, EXPECTED_HOST = sys.argv[1:]
assert (MODE, EXPECTED_HOST) in {("seed", "v3319-source"), ("verify", "v3319-restored")}
target = urlsplit(os.environ["SALUS_DATABASE_URL"])
assert (target.scheme, target.hostname, target.path) == ("postgresql", EXPECTED_HOST, "/salus_recovery")
assert os.environ["SALUS_AUTH_MODE"] == "prototype"
sys.path.insert(0, "/app")

from fastapi.testclient import TestClient
from salcapa_runtime import app, core

TITLE = "Fictional v3.319 recovery protection action"
DETAILS = {"observation": "Fictional isolation marker", "outcome": "Met", "follow_up": False}
REVIEWER = "Fictional reviewer"
STAMP = "2026-12-21T19:50:00Z"
STAFF = {"X-Salus-Role": "Assessment Director", "X-Salus-Tenant": "1",
         "X-Salus-User": "Fictional recovery director", "X-Salus-Clearance": "Highly Sensitive"}
MEMBER = {**STAFF, "X-Salus-Role": "Client Executive", "X-Salus-Clearance": "Standard"}
PATH = "/api/salops/preparedness/corrective-actions"

with TestClient(app) as client:
    if MODE == "seed":
        created = client.post(PATH, headers=STAFF, json={"assessment_id": 1, "title": TITLE,
            "description": "Fictional backup notification", "owner": REVIEWER, "due_date": "21-12-2026"})
        assert created.status_code == 200, (created.status_code, created.text)
        action_id = created.json()["id"]
        released = client.post(f"{PATH}/{action_id}/release", headers=STAFF,
                               json={"approved_for_member": True, "reason": "Fictional recovery fixture"})
        assert released.status_code == 200, (released.status_code, released.text)
        with closing(core.db()) as conn, conn:
            conn.execute("INSERT INTO salops_preparedness_protection_checks VALUES(?,?,?,?,?,?)",
                         (1, action_id, 1, json.dumps(DETAILS), REVIEWER, STAMP))
            conn.commit()

    with closing(core.db()) as conn:
        result = conn.execute("SELECT id FROM salops_preparedness_corrective_actions WHERE title=?", (TITLE,)).fetchall()
        assert len(result) == 1
        action_id = result[0]["id"]
        row = conn.execute("SELECT * FROM salops_preparedness_protection_checks WHERE tenant_id=? AND action_id=?",
                           (1, action_id)).fetchall()
        assert len(row) == 1 and row[0]["revision"] == 1
        assert json.loads(row[0]["details_json"]) == DETAILS
        assert (row[0]["reviewed_by"], row[0]["reviewed_at"]) == (REVIEWER, STAMP)
        events = conn.execute("SELECT event_type FROM salops_preparedness_events WHERE tenant_id=? AND entity_id=? ORDER BY event_no",
                              (1, action_id)).fetchall()
        assert [event["event_type"] for event in events] == ["Create", "Disclosure"]
        if MODE == "verify":
            archived = core.collect_tenant_records(conn, 1)
            print("Portable tenant export includes protection checks:", "salops_preparedness_protection_checks" in archived)

    check = f"{PATH}/{action_id}/protection-check"
    result = client.get(check, headers=MEMBER)
    assert result.status_code == 200 and result.json() == {"effectiveness": "See the released assessment report"}
    assert client.get(check, headers={**MEMBER, "X-Salus-Tenant": "2"}).status_code == 404

print(f"V3319_NATIVE_RECOVERY_{MODE.upper()}_PASS: fictional protection check, audit events and tenant route")
