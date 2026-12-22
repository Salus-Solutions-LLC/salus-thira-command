import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient
import salus_staff_assistant as assistant


class StaffAssistantTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        def connect():
            conn = sqlite3.connect(tmp.name + "/test.db")
            conn.row_factory = sqlite3.Row
            return conn
        self.connect = connect
        db = connect()
        db.executescript("""
            CREATE TABLE users(id,tenant_id,role,status,sensitivity_clearance);
            CREATE TABLE assessments(id,tenant_id,name,status,target_completion,classification);
            CREATE TABLE assessment_access(user_id,assessment_id);
            CREATE TABLE audit_log(tenant_id,action,ts,detail);
            INSERT INTO users VALUES(5,1,'Assessment Director','Active','Standard');
            INSERT INTO assessments VALUES(1,1,'private case','Draft','','Standard'),
              (2,2,'other','Draft','','Standard'),(3,1,'restricted','Draft','','Restricted');
            INSERT INTO assessment_access VALUES(5,1),(5,2),(5,3);
        """)
        db.close()
        def audit(conn, action, kind, aid, detail, user, tenant_override):
            conn.execute("INSERT INTO audit_log VALUES(?,?,?,?)",
                         (tenant_override, action, '2026-12-12T12:00:00Z', detail))
        self.ctx = dict(user_id=5, tenant_id=1, username="private staff",
                        role="Assessment Director", clearance="Standard", auth_mode="oidc")
        env = dict(db=connect, DB_BACKEND="sqlite", AUTH_MODE="oidc",
                   protected_member_request=lambda r: self.member,
                   require=lambda r, p: None, auth_context=lambda r: self.ctx,
                   audit=audit, now=lambda: "2026-12-12T12:00:00Z")
        self.member = False
        app = FastAPI()
        self.catalog = assistant.register_staff_assistant(app, env)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.headers = {"X-Salus-Guidance": "1"}
        self.settings = {"SALUS_STAFF_ASSISTANT_ENABLED": "1", "SALUS_STAFF_ASSISTANT_1_5": "1",
                         "SALUS_STAFF_OPENAI_KEY": "fixture", "SALUS_STAFF_OPENAI_MODEL": "fake",
                         "SALUS_STAFF_AI_DAILY_REQUESTS": "2"}
        settings = patch.dict(os.environ, self.settings)
        settings.start()
        self.addCleanup(settings.stop)
        fake = patch.object(assistant.httpx, "post")
        self.post = fake.start()
        self.addCleanup(fake.stop)
        self.post.return_value.json.return_value = {"status": "completed", "output": [
            {"type": "message", "role": "assistant", "content": [
                {"type": "output_text", "text": "draft only"}]}]}

    def ask(self, **extra):
        body = dict(assessment_id=1, area="advance", question="start")
        body.update(extra)
        return self.client.post("/api/staff/assistant", json=body, headers=self.headers)

    def test_closed(self):
        for k in self.settings:
            with patch.dict(os.environ, {k: ""}):
                self.assertIsNone(self.catalog(self.ctx))
                self.assertEqual(self.ask().status_code, 403)
        self.post.assert_not_called()

    def test_scope(self):
        for aid in (2, 3, 4):
            self.assertEqual(self.ask(assessment_id=aid).status_code, 403)
        self.member = True
        self.assertEqual(self.ask().status_code, 403)
        self.post.assert_not_called()

    def test_bad_request(self):
        self.assertEqual(self.ask(prompt="private case").status_code, 422)
        self.assertEqual(self.ask(question="other").status_code, 400)
        self.headers["sec-fetch-site"] = "cross-site"
        self.assertEqual(self.ask().status_code, 400)
        self.post.assert_not_called()

    def test_public_only_and_limit(self):
        response = self.ask()
        self.assertEqual(response.json(), {"answer": "draft only"})
        self.assertIn("no-store", response.headers["cache-control"])
        body = self.post.call_args.kwargs["json"]
        self.assertFalse(body["store"])
        self.assertEqual(body["input"], self.catalog(self.ctx)["questions"]["advance"]["start"])
        self.assertNotIn("private", str(body))
        self.assertNotIn("fixture", str(body))
        self.assertEqual(self.ask().status_code, 200)
        self.assertEqual(self.ask().status_code, 429)
        self.assertEqual(self.post.call_count, 2)
        db = self.connect()
        rows = [tuple(r) for r in db.execute("SELECT * FROM audit_log")]
        db.close()
        self.assertEqual(len(rows), 4)
        self.assertNotIn("draft only", str(rows))

    def test_revoked(self):
        def revoke(*args, **kwargs):
            db = self.connect()
            db.execute("DELETE FROM assessment_access")
            db.commit()
            db.close()
            return self.post.return_value
        self.post.side_effect = revoke
        reply = self.ask()
        self.assertEqual(reply.status_code, 403)
        self.assertNotIn("draft only", reply.text)
        db = self.connect()
        self.addCleanup(db.close)
        events = list(map(tuple, db.execute(
            "SELECT tenant_id, action, detail FROM audit_log ORDER BY rowid")))
        self.assertEqual([(tid, action) for tid, action, _ in events],
                         [(1, "STAFF_AI_REQUEST"), (1, "STAFF_AI_WITHHELD")])
        self.assertNotIn("draft only", str(events))
        self.assertNotIn("fixture", str(events))

    def test_errors_are_private(self):
        self.post.side_effect = httpx.TimeoutException("private provider detail")
        result = self.ask()
        self.assertEqual(result.status_code, 503)
        self.assertNotIn("private provider detail", result.text)
        self.post.assert_called_once()
