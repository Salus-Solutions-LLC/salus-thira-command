"""Exercise the unselected and selected assignment paths with temporary data only."""
import os
import sqlite3
import unittest
from urllib.parse import urlsplit

from salus_research import assigned


class ResearchAssignmentDatabaseTest(unittest.TestCase):
    def test_sqlite(self):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        self.addCleanup(conn.close)
        self.exercise(conn, conn)

    @unittest.skipUnless(os.getenv("SALUS_RESEARCH_PG_FIXTURE") == "1", "Local PostgreSQL CI fixture only")
    def test_postgres(self):
        dsn = os.environ["SALUS_DATABASE_URL"]
        url = urlsplit(dsn)
        if (url.scheme != "postgresql" or url.hostname != "127.0.0.1"
                or url.port != 5432 or url.path != "/salus_package_ci"
                or url.query or url.fragment or os.getenv("SALUS_DB_BACKEND") != "postgres"):
            self.fail("Expected the isolated package test service")
        import database
        self.assertEqual(database.POSTGRES_AUTH, "dsn")
        conn = database.PostgresConnection(dsn)
        self.addCleanup(conn.close)
        self.exercise(conn, conn.raw)
        print("PostgreSQL assignment list, selection, isolation and revocation passed")

    def exercise(self, conn, raw):
        raw.execute("""CREATE TEMP TABLE users (
            id BIGINT, tenant_id BIGINT, status TEXT, role TEXT, sensitivity_clearance TEXT)""")
        raw.execute("CREATE TEMP TABLE assessment_access (user_id BIGINT, assessment_id BIGINT)")
        raw.execute("""CREATE TEMP TABLE assessments (
            id BIGINT, tenant_id BIGINT, name TEXT, status TEXT, target_completion TEXT, classification TEXT)""")
        raw.execute("INSERT INTO users VALUES (5,1,'Active','System Administrator','Standard')")
        raw.execute("""INSERT INTO assessments VALUES
            (1,1,'Allowed','Open','2026-12-12','Standard'),
            (2,2,'Other tenant','Open','2026-12-12','Standard'),
            (3,1,'Unassigned','Open','2026-12-12','Standard'),
            (4,1,'Above clearance','Open','2026-12-12','Restricted')""")
        raw.execute("INSERT INTO assessment_access VALUES (5,1),(5,2),(8,3),(5,4)")
        ctx = dict(auth_mode="oidc", role="System Administrator", user_id=5, tenant_id=1, clearance="Standard")
        listing = assigned(conn, ctx)
        self.assertEqual([row["id"] for row in listing], [1])
        self.assertEqual(assigned(conn, ctx, 1), listing)
        for denied in (2, 3, 4):
            with self.assertRaises(PermissionError):
                assigned(conn, ctx, denied)
        for change in (dict(role="Auditor"), dict(tenant_id=2), dict(clearance="Sensitive"), dict(user_id=8)):
            with self.assertRaises(PermissionError):
                assigned(conn, {**ctx, **change})
        raw.execute("UPDATE users SET status='Inactive' WHERE id=5")
        with self.assertRaises(PermissionError):
            assigned(conn, ctx)
        raw.execute("UPDATE users SET status='Active' WHERE id=5")
        raw.execute("DELETE FROM assessment_access WHERE user_id=5 AND assessment_id=1")
        for selected in (None, 1):
            with self.assertRaises(PermissionError):
                assigned(conn, ctx, selected)


class StaffReviewDatabaseTest(unittest.TestCase):
    def _local_postgres(self):
        dsn = os.environ["SALUS_DATABASE_URL"]
        url = urlsplit(dsn)
        if (url.scheme != "postgresql" or url.hostname != "127.0.0.1"
                or url.port != 5432 or url.path != "/salus_package_ci"
                or url.query or url.fragment or os.getenv("SALUS_DB_BACKEND") != "postgres"):
            self.fail("Expected the isolated package test service")
        import database

        self.assertEqual(database.POSTGRES_AUTH, "dsn")
        conn = database.PostgresConnection(dsn)
        self.addCleanup(conn.close)
        raw = conn.raw
        self.assertEqual(raw.info.server_version // 10000, 16)
        self.assertEqual(raw.execute("SELECT current_database()").fetchone()[0], "salus_package_ci")
        return conn

    @unittest.skipUnless(os.getenv("SALUS_RESEARCH_PG_FIXTURE") == "1", "Local PostgreSQL CI fixture only")
    def test_review_counts_and_previews_on_postgres16(self):
        from unittest.mock import patch

        import salcapa_knowledge_review as review

        conn = self._local_postgres()
        raw = conn.raw
        raw.execute("SET search_path TO pg_temp")
        raw.execute("""CREATE TEMP TABLE m365_knowledge_candidates (
            id INTEGER, source_item_id TEXT, source_name TEXT, source_relative_path TEXT,
            source_sha256 TEXT, source_modified_at TEXT, source_owner TEXT, status TEXT,
            target_folder TEXT, classification_json TEXT)""")
        raw.execute("""CREATE TEMP TABLE m365_bulk_items (
            item_id TEXT, name TEXT, metadata_json TEXT, status TEXT, reason TEXT, kind TEXT, updated_at INTEGER)""")
        raw.execute("""CREATE TEMP TABLE m365_knowledge_holds (
            source_item_id TEXT, source_name TEXT, source_relative_path TEXT,
            source_area TEXT, hold_reason TEXT, status TEXT)""")
        self.assertTrue(raw.execute("SELECT current_schema()").fetchone()[0].startswith("pg_temp_"))
        values = [
            '{"extraction":{"status":"Complete","text":"fixture a"}}',
            '{"extraction": {"status": "Complete", "text": "fixture b"}}',
            '{"other": {"status": "Complete"}}',
            '{"extraction": {"status": "Complete"}',
            '{"extraction":{"status":"Pending","status":"Complete"}}',
            '{"extraction":{"status":"Complete"},"other":NaN}',
            r'{"extraction":{"status":"Complete"},"other":"\u0000"}',
            '{"extraction":[1]}',
        ]
        for n, value in enumerate(values + [values[0]]):
            raw.execute("""INSERT INTO m365_knowledge_candidates VALUES
                (%s,%s,'fixture','example','test','2026-01-01','fixture','Candidate','example',%s)""",
                        (n, str(n % len(values)), value))
        raw.execute("""INSERT INTO m365_knowledge_holds VALUES
            ('hold','fixture','example','fixture','unavailable','Governed Hold')""")
        with patch.dict(os.environ, {"SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES": "9"}):
            result = review.consider(conn, "fixture", "fixture", "2026-01-01T00:00:00Z")
        coverage = result["coverage"]
        self.assertEqual((coverage["considered_files"], coverage["content_available_files"],
                          coverage["metadata_only_or_unresolved_files"], coverage["governed_hold_files"]),
                         (9, 2, 7, 1))
        self.assertEqual(len(result["results"]), 9)
        self.assertCountEqual([row["content_preview"] for row in result["results"]
                               if row["representation"] == "Extracted content and metadata"],
                              ["fixture a", "fixture b"])
        self.assertFalse(result["protected_member_access"] or result["assignment_or_release_authority"])
        self.assertFalse(any(row["customer_release_ready"] for row in result["results"]))
        self.assertEqual(raw.execute("""SELECT receipt_id, considered_count, content_available_count,
            metadata_only_count, governed_hold_count
            FROM pg_temp.m365_knowledge_consideration_receipts""").fetchall(),
                         [(result["receipt_id"], 9, 2, 7, 1)])
        self.assertEqual([r[0] for r in raw.execute(
            "SELECT classification_json FROM pg_temp.m365_knowledge_candidates ORDER BY id").fetchall()],
            values + [values[0]])
        print("PostgreSQL 16 Knowledge review, previews and temporary receipt passed")

    def test_withdrawn_assignment_audit_on_sqlite(self):
        conn = sqlite3.connect(":memory:", check_same_thread=False)
        conn.row_factory = sqlite3.Row
        self.addCleanup(conn.close)
        self._withdraw_during_guidance(conn, conn, "sqlite")

    @unittest.skipUnless(os.getenv("SALUS_RESEARCH_PG_FIXTURE") == "1", "Local PostgreSQL CI fixture only")
    def test_withdrawn_assignment_audit_on_postgres16(self):
        conn = self._local_postgres()
        conn.raw.execute("SET search_path TO pg_temp")
        self._withdraw_during_guidance(conn, conn.raw, "postgres")
        print("PostgreSQL 16 assignment withdrawal, withheld reply and audit passed")

    def _withdraw_during_guidance(self, conn, raw, backend):
        from unittest.mock import patch
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        import salus_staff_assistant as service

        raw.execute("CREATE TEMP TABLE tenants(id INTEGER)")
        raw.execute("INSERT INTO tenants VALUES(1)")
        raw.execute("""CREATE TEMP TABLE users(id INTEGER, tenant_id INTEGER,
                    status TEXT, role TEXT, sensitivity_clearance TEXT)""")
        raw.execute("CREATE TEMP TABLE assessment_access(user_id INTEGER, assessment_id INTEGER)")
        raw.execute("""CREATE TEMP TABLE assessments(id INTEGER, tenant_id INTEGER,
                    name TEXT, status TEXT, target_completion TEXT, classification TEXT)""")
        raw.execute("""CREATE TEMP TABLE audit_log(id INTEGER PRIMARY KEY,
                    tenant_id INTEGER, action TEXT, ts TEXT, detail TEXT)""")
        raw.execute("INSERT INTO users VALUES(5,1,'Active','Assessment Director','Standard')")
        raw.execute("INSERT INTO assessment_access VALUES(5,1)")
        raw.execute("INSERT INTO assessments VALUES(1,1,'Test','Open','','Standard')")
        conn.commit()
        actor = dict(auth_mode="oidc", role="Assessment Director", tenant_id=1,
                     user_id=5, username="test", clearance="Standard")
        # Keep the single temporary-table connection open for the readback.
        class Session:
            execute = conn.execute
            commit = conn.commit

            def close(self):
                pass

        def audit(db, action, kind, target, detail, name, tenant_override):
            count = raw.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
            db.execute("INSERT INTO audit_log(id,tenant_id,action,ts,detail) VALUES(?,?,?,?,?)",
                       (count + 1, tenant_override, action, "2026-01-01T01:00:00Z", detail))

        def withdraw(*args):
            raw.execute("DELETE FROM assessment_access WHERE user_id=5 AND assessment_id=1")
            conn.commit()
            return "synthetic withheld text"

        app = FastAPI()
        service.register_staff_assistant(app, dict(
            db=Session, DB_BACKEND=backend, AUTH_MODE="oidc", audit=audit,
            auth_context=lambda request: actor, require=lambda request, permission: None,
            protected_member_request=lambda request: False, now=lambda: "2026-01-01T01:00:00Z"))
        with patch.object(service, "configuration", return_value=("fixture", "test-model", 2)), \
                patch.object(service, "guidance", side_effect=withdraw) as simulated, \
                TestClient(app) as client:
            for _ in range(2):
                response = client.post("/api/staff/assistant", headers={"X-Salus-Guidance": "1"},
                                       json={"assessment_id": 1, "area": "work", "question": "start"})
                self.assertEqual(response.status_code, 403)
                self.assertNotIn("synthetic withheld text", response.text)
            simulated.assert_called_once()
        rows = raw.execute("SELECT tenant_id,action,detail FROM audit_log ORDER BY id").fetchall()
        self.assertEqual([tuple(row) for row in rows],
                         [(1, "STAFF_AI_REQUEST", "work/start/test-model"),
                          (1, "STAFF_AI_WITHHELD", "work/start/test-model")])
