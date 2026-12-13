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
