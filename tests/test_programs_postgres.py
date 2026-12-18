"""Run the program checks against a disposable CI service using the real adapter."""
import os
import unittest
import uuid
from unittest.mock import patch

import test_programs as suite


@unittest.skipUnless(os.getenv("SALUS_PROGRAM_TEST_DB") == "fixture", "CI fixture disabled")
class ProgramsPostgres(suite.Programs):
    def setUp(self):
        import database
        import psycopg
        from psycopg import sql

        dsn = "postgresql://postgres:disposable_fixture_only@127.0.0.1:5432/program_fixture" # repo-hygiene: allow - fixed disposable localhost CI fixture, never a live credential
        schema = "program_" + uuid.uuid4().hex

        def execute(statement):
            with psycopg.connect(dsn, autocommit=True) as db:
                db.execute(sql.SQL(statement).format(sql.Identifier(schema)))

        execute("CREATE SCHEMA {}")
        self.addCleanup(execute, "DROP SCHEMA {} CASCADE")
        def connect(core):
            return database.PostgresConnection(dsn + "?options=-csearch_path%3D" + schema)
        adapter = patch.object(suite.Core, "db", connect)
        adapter.start()
        self.addCleanup(adapter.stop)
        super().setUp()
