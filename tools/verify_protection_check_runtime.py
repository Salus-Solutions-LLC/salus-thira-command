"""Exercise the production app's protection-check route with fictional SQLite data."""

import os
import sys
import tempfile
from pathlib import Path


def main(workspace):
    os.environ.update({
        "SALUS_DB_BACKEND": "sqlite",
        "SALUS_DB_PATH": str(workspace / "protection-check.db"),
        "SALUS_LOCAL_STORAGE_DIR": str(workspace / "attachments"),
        "SALUS_BACKUP_DIR": str(workspace / "backups"),
        "SALUS_AUTH_MODE": "prototype",
        "SALUS_SEED_DEMO": "1",
        "SALUS_ENV": "development",
        "SALUS_STORAGE_BACKEND": "local",
        "SALUS_SECRET_BACKEND": "env",
        "SALUS_RATE_LIMIT_BACKEND": "memory",
        "SALUS_DISCOVERY_CAMPAIGN_ENABLED": "0",
    })
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from fastapi.testclient import TestClient
    from salcapa_runtime import app

    route = "/api/salops/preparedness/corrective-actions"
    staff = {"X-Salus-Role": "Assessment Director", "X-Salus-Tenant": "1",
             "X-Salus-User": "Fictional director", "X-Salus-Clearance": "Highly Sensitive"}
    member = {**staff, "X-Salus-Role": "Client Executive", "X-Salus-User": "Fictional Member",
              "X-Salus-Clearance": "Standard"}

    with TestClient(app) as client:
        created = client.post(route, headers=staff, json={
            "assessment_id": 1, "title": "Fictional backup notification check",
            "description": "Review the fictional backup notification test",
            "owner": "Fictional action owner", "due_date": "21-12-2026",
        })
        assert created.status_code == 200, ("create", created.status_code, created.text)
        action = f"{route}/{created.json()['id']}"
        check = f"{action}/protection-check"
        # A prototype staff session must not be mistaken for an OIDC reviewer.
        assert client.get(check, headers=staff).status_code == 403
        assert client.get(check, headers=member).status_code == 404
        released = client.post(f"{action}/release", headers=staff,
                               json={"approved_for_member": True, "reason": "Fictional runtime fixture"})
        assert released.status_code == 200, ("release", released.status_code, released.text)
        result = client.get(check, headers=member)
        assert result.status_code == 200, ("protection check", result.status_code, result.text)
        assert result.json() == {"effectiveness": "See the released assessment report"}
        assert result.headers["cache-control"] == "private, no-store"
        assert client.get(check, headers={**member, "X-Salus-Tenant": "2"}).status_code == 404
        # Validation occurs before any write. A missing body must reach the POST
        # handler's request contract, rather than a fallback or a missing route.
        invalid = client.post(check, headers=member, json={})
        assert invalid.status_code == 422, ("POST contract", invalid.status_code, invalid.text)

    print("PROTECTION_CHECK_RUNTIME_PASS: production app route, member readback and access boundaries")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        main(Path(directory))
