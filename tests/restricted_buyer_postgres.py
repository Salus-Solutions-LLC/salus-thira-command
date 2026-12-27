"""Exercise the proposed callback with the disposable PostgreSQL 16 CI service.

Use the existing synthetic buyer, simulated identity provider and receipt. The
state race, transactions, SQL adapter and read-only enforcement run on PostgreSQL.
"""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import os
from pathlib import Path
from queue import Queue
import re
import sys
import time
import unittest
from unittest.mock import patch
import uuid


HERE = Path(__file__).resolve().parent
CI_DSN = "postgresql://salus@127.0.0.1:5432/salus_package_ci"
CI_SERVICE = (os.getenv("GITHUB_ACTIONS") == "true"
              and os.getenv("GITHUB_JOB") == "package-postgres-transaction")


@unittest.skipUnless(CI_SERVICE, "requires the disposable salus_package_ci service in GitHub Actions")
class RestrictedBuyerPostgres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if (os.getenv("SALUS_DB_BACKEND") != "postgres"
                or os.getenv("SALUS_DATABASE_URL") != CI_DSN
                or os.getenv("SALUS_POSTGRES_AUTH", "dsn") != "dsn"
                or any(os.getenv(key) for key in ("PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE"))):
            raise RuntimeError("Only the local disposable PostgreSQL service is permitted")
        with patch.object(sys, "path", [str(HERE.parent), str(HERE), *sys.path]):
            import database
            import psycopg
            import test_restricted_buyer_callback as callback
        if database.POSTGRES_AUTH != "dsn" or database.DATABASE_URL != CI_DSN:
            raise RuntimeError("Database configuration differs from the isolated CI service")
        cls.database, cls.pg, cls.callback = database, psycopg, callback
        callback.CallbackReview.setUpClass()

    def setUp(self):
        self.case = self.callback.CallbackReview()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.schema = "buyer_review_" + uuid.uuid4().hex
        self.dsn = CI_DSN + "?hostaddr=127.0.0.1&connect_timeout=5"
        with self.pg.connect(self.dsn, autocommit=True) as admin:
            self.assertEqual(admin.info.server_version // 10000, 16)
            self.assertEqual(admin.info.dbname, "salus_package_ci")
            self.assertEqual(admin.info.user, "salus")
            admin.execute(self.pg.sql.SQL("CREATE SCHEMA {}").format(self.pg.sql.Identifier(self.schema)))
        self.addCleanup(self.drop_schema)
        self.scoped_dsn = self.dsn + "&options=-csearch_path%3D" + self.schema + "%20-cstatement_timeout%3D20000"
        with closing(self.connect()) as db:
            self.assertEqual(db.execute("SELECT current_schema()").fetchone()[0], self.schema)
            self.tables = []
            for fixture in (self.case.business, self.case.states):
                # Creation order preserves the actual fixture's foreign keys.
                for name, ddl in fixture.execute(
                    "SELECT name, sql FROM sqlite_master WHERE type='table' "
                    "AND name NOT LIKE 'sqlite_%' ORDER BY rowid"
                ):
                    self.assertRegex(name, r"^[a-z0-9_]+$")
                    db.execute(ddl)
                    if name != "customer_oidc_states":
                        self.tables.append(name)
                    for row in fixture.execute(f"SELECT * FROM {name}"):
                        statement = self.pg.sql.SQL("INSERT INTO {} VALUES ({})").format(
                            self.pg.sql.Identifier(name),
                            self.pg.sql.SQL(",").join(self.pg.sql.Placeholder() for _ in row))
                        db.raw.execute(statement, tuple(row))
            db.execute("INSERT INTO customer_oidc_states VALUES ('ordinary','','','2000','2000')")
            db.commit()
        self.before = self.business_rows()

    def connect(self):
        return self.database.PostgresConnection(self.scoped_dsn)

    def drop_schema(self):
        if not re.fullmatch(r"buyer_review_[0-9a-f]{32}", self.schema):
            raise RuntimeError("Unexpected schema")
        with self.pg.connect(self.dsn, autocommit=True) as admin:
            admin.execute(self.pg.sql.SQL("DROP SCHEMA {} CASCADE").format(self.pg.sql.Identifier(self.schema)))

    def business_rows(self):
        with closing(self.connect()) as db:
            query = self.pg.sql.SQL("SELECT * FROM {}")
            return {table: Counter(db.raw.execute(query.format(self.pg.sql.Identifier(table))).fetchall())
                    for table in self.tables}

    def test_verified_read_enforces_repeatable_read_and_forbids_writes(self):
        fixture = self.case
        inspection = self.callback.inspection
        window = inspection.load_profile(fixture.env[self.callback.SETTING], instant=fixture.instant)
        with closing(self.connect()) as db:
            self.assertIs(inspection.inspect_paid(
                db, window, issuer=self.callback.ISSUER, subject=fixture.claims["sub"],
                verified_email=fixture.claims["email"], signed_object=fixture.claims["oid"],
                read_receipt=fixture.read, clock=lambda: fixture.instant,
            ), True)
            self.assertEqual(db.execute("SHOW transaction_isolation").fetchone()[0], "repeatable read")
            self.assertEqual(db.execute("SHOW transaction_read_only").fetchone()[0], "on")
            with self.assertRaises(self.pg.errors.ReadOnlySqlTransaction):
                db.execute("UPDATE assessments SET status=status WHERE FALSE")
            db.rollback()
        fixture.read.assert_called_once()
        self.assertEqual(self.business_rows(), self.before)

    def test_two_callbacks_contend_for_one_state_only_one_can_finish(self):
        fixture = self.case
        fixture.ctx["db"] = self.connect
        fixture.start()
        sessions = Queue()

        def callback_database():
            db = self.connect()
            sessions.put(db.raw.info.backend_pid)
            return db

        def finish():
            try:
                response = fixture.ctx["customer_oidc_callback"](
                    fixture.request, code="fixture", state=fixture.state)
            except self.callback.Denied as exc:
                return exc.args[0]
            self.assertEqual(response.body, self.callback.inspection.RESULT)
            response.set_cookie.assert_not_called()
            return 200

        fixture.ctx["db"] = callback_database
        with closing(self.connect()) as blocker, ThreadPoolExecutor(max_workers=2) as pool:
            rows = blocker.execute("SELECT state_hash FROM customer_oidc_states "
                                   "WHERE state_hash LIKE ? FOR UPDATE", ("review:%",)).fetchall()
            self.assertEqual(len(rows), 1)
            attempts = [pool.submit(finish) for _ in range(2)]
            try:
                # Prove both backend sessions are waiting before releasing the row.
                pids = [sessions.get(timeout=10) for _ in attempts]
                self.assertNotEqual(*pids)
                deadline = time.monotonic() + 10
                while not all(blocker.execute("SELECT cardinality(pg_blocking_pids(?))",
                                             (pid,)).fetchone()[0] for pid in pids):
                    if time.monotonic() >= deadline:
                        self.fail("Both callbacks must contend for the same state")
                    time.sleep(0.02)
            finally:
                blocker.rollback()
            self.assertCountEqual([job.result(timeout=20) for job in attempts], [200, 401])
        self.assertEqual(finish(), 401)
        fixture.provider.post.assert_called_once()
        fixture.decode.assert_called_once()
        fixture.read.assert_called_once()
        fixture.ctx["bind_verified_buyer"].assert_not_called()
        audit = fixture.ctx["security_event"]
        audit.assert_called_once()
        self.assertEqual(audit.call_args.args[1], "BUYER_INSPECTION_VERIFIED")
        with closing(self.connect()) as db:
            self.assertEqual(db.raw.execute("SELECT state_hash FROM customer_oidc_states").fetchall(),
                             [("ordinary",)])
        self.assertEqual(self.business_rows(), self.before)
