"""Offline, synthetic checks. An internal assignment cannot grant case access."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

import salus_staff_assistant as staff
import secret_provider


def digest(s):
    return sha256(s.encode()).hexdigest()


class InternalWork(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)

        def db():
            con = sqlite3.connect(folder.name + "/main.db")
            con.row_factory = sqlite3.Row
            return con

        self.db = db
        self.con = c = db()
        self.addCleanup(c.close)
        # No assessments, access table, or report tables.
        c.executescript("""
            CREATE TABLE users(id,tenant_id,identity_provider,role,status,sensitivity_clearance,external_subject);
            CREATE TABLE tenants(id,status);
            CREATE TABLE auth_sessions(user_id,token_hash,created_at,expires_at);
            CREATE TABLE identity_acceptance_events(
                tenant_id,user_id,identity_provider,external_subject_sha256,mapped_role,mapped_clearance,
                authority_source,authentication_method,oidc_issuer_sha256,accepted_at,session_expires_at);
            CREATE TABLE audit_log(tenant_id,action,ts,kind,target,detail);
            INSERT INTO tenants VALUES(3,'Active');
            INSERT INTO users VALUES(5,3,'entra','Assessment Director','Active','Standard','test-subject');
        """)
        subject, issuer = digest("test-subject"), digest("test-issuer")
        c.execute("INSERT INTO auth_sessions VALUES(5,?,'2026-12-12T01:00:00Z','2026-12-12T05:00:00Z')",
                  (digest("fixture"),))
        c.execute("""INSERT INTO identity_acceptance_events VALUES(3,5,'entra',?,'Assessment Director',
                  'Standard','server_user_mapping','oidc_authorization_code',?,
                  '2026-12-12T01:00:00Z','2026-12-12T05:00:00Z')""", (subject, issuer))
        c.commit()
        self.ctx = dict(auth_mode="oidc", role="Assessment Director", tenant_id=3,
                        user_id=5, username="test", clearance="Standard")
        self.member = self.report = False

        def audit(conn, action, kind, target, detail, name, tenant_override):
            conn.execute("INSERT INTO audit_log VALUES(?,?,'2026-12-12T02:00:00Z',?,?,?)",
                         (tenant_override, action, kind, target, detail))

        def require(request, perm):
            if self.report:
                request.state.level1a_report_tenant_id = 101

        self.env = dict(db=db, AUTH_MODE="oidc", OIDC_PROVIDER_NAME="entra", DB_BACKEND="sqlite",
                        require=require, protected_member_request=lambda r: self.member,
                        auth_context=lambda r: self.ctx, audit=audit, _hash_token=digest,
                        now=lambda: "2026-12-12T02:00:00Z")
        app = FastAPI()
        staff.register_staff_assistant(app, self.env)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.client.cookies.set("salus_session", "fixture")
        self.pin = digest(f"salus-internal-v1|3|5|{issuer}|{subject}")
        cfg = patch.dict(os.environ, {"SALUS_STAFF_INTERNAL_ENABLED": "1",
                                      "SALUS_STAFF_INTERNAL_3_5": self.pin}, clear=True)
        cfg.start()
        self.addCleanup(cfg.stop)
        for owner, key in ((secret_provider, "secret"), (staff, "guidance")):
            mock = patch.object(owner, key)
            setattr(self, key, mock.start())
            self.addCleanup(mock.stop)

    def load(self, **body):
        return self.client.post("/api/staff/internal-work", json=body)

    def ask(self, **extra):
        body = dict(internal=True, area="public", question="check")
        body.update(extra)
        return self.client.post("/api/staff/assistant", json=body, headers={"X-Salus-Guidance": "1"})

    def enable_ai(self):
        self.secret.return_value = "fake"
        os.environ.update(SALUS_STAFF_ASSISTANT_ENABLED="1", SALUS_STAFF_ASSISTANT_3_5="1",
                          SALUS_STAFF_OPENAI_MODEL="fake_model", SALUS_STAFF_AI_DAILY_REQUESTS="1",
                          SALUS_SECRET_BACKEND="azure_keyvault")

    def test_reference_without_customer_or_provider(self):
        r = self.load()
        self.assertEqual(r.status_code, 200)
        self.assertIn("no-store", r.headers["cache-control"])
        result = r.json()
        self.assertEqual(set(result), {"reference", "chats", "assistant"})
        self.assertFalse(result["chats"])
        self.assertIsNone(result["assistant"])
        self.assertEqual(set(result["reference"]), set(staff.AREAS))
        for answers in result["reference"].values():
            self.assertEqual(set(answers), set(staff.QUESTIONS))
            self.assertTrue(all(isinstance(v, str) and v.strip() for v in answers.values()))
        self.assertEqual(self.ask().status_code, 403)
        self.secret.assert_not_called()
        self.guidance.assert_not_called()

    def test_denials_before_secret_resolution(self):
        self.enable_ai()
        os.environ.update(SALUS_STAFF_INTERNAL_AI_3_5="1", SALUS_STAFF_CHAT_VAULT_ENABLED="1")
        for change in ({"SALUS_STAFF_INTERNAL_ENABLED": "0"}, {"SALUS_STAFF_INTERNAL_3_5": "0"*64}):
            with patch.dict(os.environ, change):
                self.assertEqual(self.load().status_code, 403)
                self.assertEqual(self.ask().status_code, 403)
        for changes in (dict(tenant_id=2), dict(user_id=9), dict(role="Auditor"),
                        dict(role="System Administrator"), dict(auth_mode="session")):
            with patch.dict(self.ctx, changes):
                self.assertEqual(self.load().status_code, 403)
        for key in ("member", "report"):
            with patch.object(self, key, True):
                self.assertEqual(self.load().status_code, 403)
                self.assertEqual(self.ask().status_code, 403)
        path = "/api/staff/internal-work"
        self.assertEqual(self.client.post(path, json={}, headers={"Sec-Fetch-Site":"cross-site"}).status_code, 403)
        self.client.cookies.clear()
        self.assertEqual(self.load().status_code, 403)
        self.secret.assert_not_called()
        self.guidance.assert_not_called()

    def test_scoped_links_without_paid_requests(self):
        os.environ.update(SALUS_STAFF_CHAT_VAULT_ENABLED="1", SALUS_SECRET_BACKEND="azure_keyvault")
        self.secret.return_value = "00000000-0000-4000-8000-000000000001"
        data = self.load().json()
        self.assertEqual(set(data["chats"]), {"OSINT", "LIBRARY", "ADVON", "ROLLOUT"})
        self.assertTrue(all(call.args[0].startswith("SALUS_STAFF_CHAT_3_5_")
                            for call in self.secret.call_args_list))
        self.assertNotIn(self.secret.return_value, str(list(map(tuple, self.con.execute("SELECT * FROM audit_log")))))
        self.assertNotIn(self.pin, str(data))
        self.guidance.assert_not_called()

    def dashboard(self, **body):
        return self.client.post("/api/staff/internal-work", json=body, headers={"X-Salus-Work-Chats":"1"})

    def test_dashboard_six_private_links_only(self):
        self.enable_ai()
        os.environ.update(SALUS_STAFF_CHAT_VAULT_ENABLED="1", SALUS_STAFF_INTERNAL_AI_3_5="1")
        areas = ["ROLLOUT", "OSINT", "LIBRARY", "ADVON", "WHITE_PAPERS", "CRISIS_COMMUNICATIONS"]
        keys = {f"SALUS_STAFF_CHAT_3_5_{area}": f"00000000-0000-4000-8000-{i:012d}"
                for i, area in enumerate(areas, 1)}
        self.secret.side_effect = keys.__getitem__
        response = self.dashboard()
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response.headers["cache-control"])
        data = response.json()
        self.assertEqual(set(data), {"tenant_id","user_id","chats"})
        self.assertEqual((data["tenant_id"],data["user_id"]),(3,5))
        self.assertEqual(set(data["chats"]), set(areas))
        for name, url in data["chats"].items():
            prefix = "https://chatgpt.com/c/" if name == "ADVON" else "codex://threads/"
            self.assertEqual(url, prefix + keys["SALUS_STAFF_CHAT_3_5_" + name])
        self.assertEqual(self.secret.call_count, 6)
        log = str(list(map(tuple, self.con.execute("SELECT * FROM audit_log"))))
        self.assertIn("work_chats", log)
        self.assertFalse(any(value in log for value in [*keys.values(), self.pin]))
        self.guidance.assert_not_called()

    def configure_owner(self):
        self.ctx["role"] = "Program Owner"
        self.con.execute("UPDATE users SET role='Program Owner'")
        self.con.execute("UPDATE identity_acceptance_events SET mapped_role='Program Owner'")
        self.con.commit()
        issuer, subject = digest("test-issuer"), digest("test-subject")
        pin = digest(f"salus-work-chats-owner-v1|3|5|{issuer}|{subject}")
        os.environ.update(SALUS_STAFF_CHAT_VAULT_ENABLED="1", SALUS_SECRET_BACKEND="azure_keyvault",
                          SALUS_STAFF_CHAT_OWNER_3_5=pin)
        return pin

    def owner_project(self):
        areas = ("ADVON", "OSINT", "WHITE_PAPERS", "CRISIS_COMMUNICATIONS", "LIBRARY", "ROLLOUT")
        return {"binding": self.configure_owner(), "project": "g-p-" + "a" * 32,
                "chats": {area: f"00000000-0000-4000-8000-{i:012d}" for i, area in enumerate(areas, 1)}}

    def test_owner_only_gets_six_own_shortcuts(self):
        record = self.owner_project()
        pin, keys = record["binding"], record["chats"]
        del os.environ["SALUS_STAFF_INTERNAL_3_5"]
        self.secret.return_value = json.dumps(record)
        response = self.dashboard()
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response.headers["cache-control"])
        data = response.json()
        self.assertEqual(set(data), {"tenant_id", "user_id", "chats"})
        self.assertEqual((data["tenant_id"], data["user_id"]), (3, 5))
        prefix = "https://chatgpt.com/g/" + record["project"] + "/c/"
        self.assertEqual(data["chats"], {area: prefix + value for area, value in keys.items()})
        self.secret.assert_called_once_with("SALUS_STAFF_CHAT_TEAM_3_5")
        self.assertNotIn(pin, response.text)
        log = str(list(map(tuple, self.con.execute("SELECT * FROM audit_log"))))
        self.assertIn("work_chats", log)
        self.assertFalse(any(value in log for value in [*keys.values(), pin]))
        self.secret.reset_mock()
        self.enable_ai()
        os.environ.update(SALUS_STAFF_INTERNAL_AI_3_5="1", SALUS_STAFF_INTERNAL_3_5=self.pin)
        self.assertEqual(self.load().status_code, 403)
        self.assertEqual(self.ask().status_code, 403)
        self.assertEqual(self.dashboard(user_id=7).status_code, 422)
        self.secret.assert_not_called()
        self.guidance.assert_not_called()

    def test_promoted_account_retains_only_its_own_project(self):
        record = self.owner_project()
        del os.environ["SALUS_STAFF_INTERNAL_3_5"]
        self.secret.return_value = json.dumps(record)
        self.ctx.update(role="System Administrator", clearance="Highly Sensitive")
        self.con.execute("UPDATE users SET role='System Administrator', sensitivity_clearance='Highly Sensitive'")
        self.con.commit()
        self.assertEqual(self.dashboard().status_code, 403)
        self.secret.assert_not_called()
        self.con.execute("UPDATE identity_acceptance_events SET mapped_role='System Administrator', "
                         "mapped_clearance='Highly Sensitive'")
        self.con.commit()
        data = self.dashboard().json()
        self.assertIs(data['project_only'], True)
        self.assertEqual(len(data['chats']), 6)
        self.assertTrue(all('/g/'+record['project']+'/c/' in v for v in data['chats'].values()))
        self.secret.assert_called_once_with('SALUS_STAFF_CHAT_TEAM_3_5')
        self.assertEqual(self.load().status_code, 403)
        with patch.dict(os.environ, SALUS_STAFF_CHAT_OWNER_3_5='0'*64):
            self.assertEqual(self.dashboard().status_code, 403)
        # If the project is withdrawn during the vault request, a separate staff
        # assignment must not release the earlier set of project links.
        def withdraw(key):
            os.environ.pop("SALUS_STAFF_CHAT_OWNER_3_5")
            os.environ['SALUS_STAFF_INTERNAL_3_5'] = self.pin
            return json.dumps(record)
        self.secret.side_effect = withdraw
        self.assertEqual(self.dashboard().status_code, 403)

    def test_owner_project_is_atomic_and_identity_bound(self):
        record = self.owner_project()
        chats = record["chats"]
        for bad in ({"binding": self.pin}, {"binding": "0" * 64}, {"binding": None},
                    {"project": "g-p-" + "A"*32}, {"project": record["project"]+"/c/other"},
                    {"extra": True}, {"chats": []}, {"chats": {**chats, "OTHER": chats["ADVON"]}},
                    {"chats": {k: v for k, v in chats.items() if k != "OSINT"}}):
            with self.subTest(changed=list(bad)):
                self.secret.return_value = json.dumps({**record, **bad})
                self.assertEqual(self.dashboard().json()["chats"], {})
        for value in ([], None, chats["OSINT"], "codex://threads/" + chats["LIBRARY"],
                      "https://example.invalid/", chats["LIBRARY"] + "?test", chats["LIBRARY"] + "\n"):
            with self.subTest(value=value):
                self.secret.return_value = json.dumps({**record, "chats": {**chats, "LIBRARY": value}})
                self.assertEqual(self.dashboard().json()["chats"], {})
        serialized = json.dumps(record)
        for raw in ("", None, "x"*2049, "[]", serialized.replace('"ADVON":', '"ADVON":0,"ADVON":')):
            self.secret.return_value = raw
            self.assertEqual(self.dashboard().json()["chats"], {})
        self.guidance.assert_not_called()

    def test_owner_rejects_managed_overrides_and_personal_fallback(self):
        record = self.owner_project()
        key = "SALUS_STAFF_CHAT_TEAM_3_5"
        for suffix in ("", "_KEYVAULT_NAME"):
            with patch.dict(os.environ, {key + suffix: json.dumps(record)}):
                self.assertEqual(self.dashboard().json()["chats"], {})
        self.secret.assert_not_called()
        self.secret.side_effect = secret_provider.SecretProviderError("synthetic outage")
        self.assertEqual(self.dashboard().json()["chats"], {})
        self.secret.assert_called_once_with(key)
        self.assertNotIn(record["project"], str(list(map(tuple, self.con.execute("SELECT * FROM audit_log")))))

    def test_owner_requires_separate_pin_and_current_role(self):
        pin = self.configure_owner()
        for other in ("", self.pin, "0"*64):
            with patch.dict(os.environ, SALUS_STAFF_CHAT_OWNER_3_5=other):
                self.assertEqual(self.dashboard().status_code, 403)
        for attr in ("report", "member"):
            with patch.object(self, attr, True):
                self.assertEqual(self.dashboard().status_code, 403)
        for key in ("SALUS_STAFF_INTERNAL_ENABLED", "SALUS_STAFF_CHAT_VAULT_ENABLED"):
            with patch.dict(os.environ, {key: "0"}):
                self.assertEqual(self.dashboard().status_code, 403)
        with patch.dict(os.environ, SALUS_STAFF_CHAT_OWNER_3_6=pin):
            with patch.dict(self.ctx, user_id=6):
                self.assertEqual(self.dashboard().status_code, 403)
        self.con.execute("UPDATE identity_acceptance_events SET mapped_role='Assessment Director'")
        self.con.commit()
        self.assertEqual(self.dashboard().status_code, 403)
        self.secret.assert_not_called()

    def test_owner_withdrawal_during_lookup_blocks_all_links(self):
        self.configure_owner()
        def revoke(key):
            os.environ.pop("SALUS_STAFF_CHAT_OWNER_3_5", None)
            return "00000000-0000-4000-8000-000000000001"
        self.secret.side_effect = revoke
        response = self.dashboard()
        self.assertEqual(response.status_code, 403)
        self.assertNotIn("codex://", response.text)
        self.assertEqual(self.con.execute("SELECT count(*) FROM audit_log").fetchone()[0], 0)

    def test_dashboard_assignment_and_input_limits(self):
        self.assertEqual(self.dashboard().status_code, 403)
        os.environ.update(SALUS_STAFF_CHAT_VAULT_ENABLED="1", SALUS_SECRET_BACKEND="azure_keyvault")
        for body in [{"tenant_id":3},{"user_id":5},{"assessment_id":1},{"url":"https://example.invalid/"}]:
            self.assertEqual(self.dashboard(**body).status_code, 422)
        for attr in ["member","report"]:
            with patch.object(self, attr, True):
                self.assertEqual(self.dashboard().status_code, 403)
        with patch.dict(self.ctx, role="Program Owner"):
            self.assertEqual(self.dashboard().status_code, 403)
        with patch.dict(self.ctx, tenant_id=1):
            self.assertEqual(self.dashboard().status_code, 403)
        with patch.dict(os.environ, SALUS_SECRET_BACKEND="env"):
            self.assertEqual(self.dashboard().status_code, 403)
        self.client.cookies.clear()
        self.assertEqual(self.dashboard().status_code, 403)
        self.secret.assert_not_called()

    def test_dashboard_refuses_invalid_or_unavailable_links(self):
        os.environ.update(SALUS_STAFF_CHAT_VAULT_ENABLED="1", SALUS_SECRET_BACKEND="azure_keyvault",
                          SALUS_STAFF_CHAT_3_5_WHITE_PAPERS="00000000-0000-4000-8000-000000000001",
                          SALUS_STAFF_CHAT_3_5_CRISIS_COMMUNICATIONS_KEYVAULT_NAME="different")
        def read(key):
            if key.endswith("ADVON"):
                raise secret_provider.SecretProviderError("synthetic outage")
            return "https://example.invalid/redirect"
        self.secret.side_effect = read
        self.assertEqual(self.dashboard().json()["chats"], {})
        self.assertEqual(self.secret.call_count, 4)

    def test_dashboard_withdrawal_while_reading(self):
        os.environ.update(SALUS_STAFF_CHAT_VAULT_ENABLED="1", SALUS_SECRET_BACKEND="azure_keyvault")
        def revoke(key):
            con = self.db()
            con.execute("DELETE FROM auth_sessions")
            con.commit()
            con.close()
            return "00000000-0000-4000-8000-000000000001"
        self.secret.side_effect = revoke
        response = self.dashboard()
        self.assertEqual(response.status_code, 403)
        self.assertNotIn("codex://", response.text)
        self.assertEqual(self.con.execute("SELECT count(*) FROM audit_log").fetchone()[0],0)

    def test_scope_confusion_is_denied(self):
        for body in ({"assessment_id": 1}, {"user_id": 3}, {"tenant_id": 8}, {"term": "private"}):
            self.assertEqual(self.load(**body).status_code, 422)
        for extra in (dict(assessment_id=1),dict(assessment_id=None),dict(internal=False),
                      dict(internal=1),dict(prompt="private")):
            self.assertEqual(self.ask(**extra).status_code, 422)

    def test_ai_requires_separate_grant_and_shares_quota(self):
        self.enable_ai()
        self.assertIsNone(self.load().json()["assistant"])
        self.assertEqual(self.ask().status_code, 403)
        self.secret.assert_not_called()
        os.environ["SALUS_STAFF_INTERNAL_AI_3_5"] = "1"
        self.assertEqual(len(self.load().json()["assistant"]["questions"]), 5)
        self.guidance.return_value = "fixture answer"
        self.assertEqual(self.ask().json(), {"answer": "fixture answer"})
        self.guidance.assert_called_once_with("fake", "fake_model", "public", "check")
        self.assertEqual(self.ask().status_code, 429)
        rows = list(map(tuple, self.con.execute("SELECT kind,target FROM audit_log")))
        self.assertEqual(set(rows), {("staff_internal", 5)})

    def test_withdrawal_during_call(self):
        self.enable_ai()
        os.environ["SALUS_STAFF_INTERNAL_AI_3_5"] = "1"

        def revoke(*args):
            con = self.db()
            con.execute("DELETE FROM auth_sessions")
            con.commit()
            con.close()
            return "withheld"

        self.guidance.side_effect = revoke
        r = self.ask()
        self.assertEqual(r.status_code, 403)
        self.assertNotIn("withheld", r.text)
        self.assertEqual(self.load().status_code, 403)
        events = list(map(tuple, self.con.execute(
            "SELECT tenant_id, action, kind, target FROM audit_log ORDER BY rowid")))
        self.assertEqual(events, [(3, "STAFF_AI_REQUEST", "staff_internal", 5),
                                  (3, "STAFF_AI_WITHHELD", "staff_internal", 5)])

    def test_switch_withdrawal_records_outcome_and_preserves_quota(self):
        self.enable_ai()
        os.environ["SALUS_STAFF_INTERNAL_AI_3_5"] = "1"

        def disable(*args):
            os.environ["SALUS_STAFF_ASSISTANT_ENABLED"] = "0"
            return "private draft"

        self.guidance.side_effect = disable
        reply = self.ask()
        self.assertEqual(reply.status_code, 403)
        self.assertNotIn("private draft", reply.text)
        self.assertEqual(self.ask().status_code, 403)
        os.environ["SALUS_STAFF_ASSISTANT_ENABLED"] = "1"
        self.assertEqual(self.ask().status_code, 429)
        self.assertEqual(self.guidance.call_count, 1)
        events = list(map(tuple, self.con.execute(
            "SELECT action, detail FROM audit_log ORDER BY rowid")))
        self.assertEqual([a for a, _ in events], ["STAFF_AI_REQUEST", "STAFF_AI_WITHHELD"])
        self.assertNotIn("private draft", str(events))


class InternalInterface(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_internal_interface(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", "tests/test_staff_internal_ui.cjs"], cwd=root, timeout=20, check=True)
