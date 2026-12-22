"""Run the public connection checks against a disposable CI service using the real adapter."""
import os
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import unittest
import uuid
from unittest.mock import patch

import test_public_feeds as suite


@unittest.skipUnless(os.getenv("SALUS_PROGRAM_TEST_DB") == "fixture", "CI fixture disabled")
class PublicFeedsPostgres(suite.Workspace):
    def setUp(self):
        import database
        import psycopg
        from psycopg import sql

        dsn = "postgresql://postgres@127.0.0.1:5432/program_fixture"
        schema = "connector_" + uuid.uuid4().hex

        def execute(statement):
            with psycopg.connect(dsn, autocommit=True) as db:
                db.execute(sql.SQL(statement).format(sql.Identifier(schema)))

        execute("CREATE SCHEMA {}")
        self.addCleanup(execute, "DROP SCHEMA {} CASCADE")
        def connect(core):
            return database.PostgresConnection(dsn + "?options=-csearch_path%3D" + schema)
        adapter = patch.object(suite.Workspace, "db", connect)
        adapter.start()
        self.addCleanup(adapter.stop)
        super().setUp()

    def test_isolated_recovery_and_race(self):
        # Keep the disposable rehearsal entirely within this CI schema.
        self.row()
        barrier = Barrier(2)
        def claim(_):
            barrier.wait(timeout=10)
            try:
                suite.service.change(self, 7, "synthetic", "usgs", "check", 0,
                                       lambda key: [{"title": "synthetic"}])
                return 200
            except suite.HTTPException as exc:
                return exc.status_code
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(claim, range(2))), [200, 409])
        expected = self.row()
        self.assertEqual(expected["count"], 1)
        with closing(self.db()) as conn:
            conn.execute("CREATE TEMP TABLE trial_snapshot AS SELECT * FROM priority_feed_state")
            conn.execute("DELETE FROM priority_feed_state WHERE tenant_id=?", (7,))
            conn.execute("INSERT INTO priority_feed_state SELECT * FROM trial_snapshot")
            conn.commit()
        self.assertEqual(self.row(), expected)
        self.assertFalse(self.row(8)["history"])
