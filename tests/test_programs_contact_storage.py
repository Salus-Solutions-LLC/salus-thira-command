"""Work contact storage rehearsal. Fictional data and session-local tables only."""
import os
import sqlite3
import unittest

from fastapi import HTTPException

import salus_contacts as contacts


class ContactStorage(unittest.TestCase):
    def exercise(self, conn):
        self.addCleanup(conn.close)
        conn.execute(contacts.DDL.replace("CREATE TABLE IF NOT EXISTS", "CREATE TEMP TABLE"))
        conn.execute("CREATE TEMP TABLE audit_log(id INTEGER PRIMARY KEY AUTOINCREMENT, "
                     "ts TEXT,user_name TEXT,action TEXT,entity_type TEXT,entity_id INTEGER,"
                     "detail TEXT,tenant_id INTEGER)")
        rev, book = contacts.read(conn, 1, 7)
        self.assertEqual(rev, 0)
        self.assertFalse(book["sync"])
        book["cards"]["sample"] = {"fields": {"email": "avery@example.org"}, "restricted": True}
        self.assertEqual(contacts.write(conn, 1, 7, rev, book, contacts.worker_audit, "ADD"), 1)
        self.assertEqual(contacts.read(conn, 1, 7), (1, book))
        for tenant, user in ((2, 7), (1, 8)):
            self.assertFalse(contacts.read(conn, tenant, user)[1]["cards"])
        conn.execute("CREATE TEMP TABLE saved_contacts AS SELECT * FROM salus_contact_books")
        conn.commit()
        changed = contacts.read(conn, 1, 7)[1]
        changed["cards"]["sample"]["fields"]["email"] = "updated@example.org"
        self.assertEqual(contacts.write(conn, 1, 7, 1, changed, contacts.worker_audit, "UPDATE"), 2)
        for stale in (0, 1):
            with self.assertRaises(HTTPException) as error:
                contacts.write(conn, 1, 7, stale, book, contacts.worker_audit, "UPDATE")
            self.assertEqual(error.exception.status_code, 409)
            conn.rollback()
        self.assertEqual(contacts.read(conn, 1, 7), (2, changed))
        events = conn.execute("SELECT detail,action FROM audit_log ORDER BY id").fetchall()
        self.assertEqual([(r["detail"], r["action"]) for r in events],
                         [("", "CONTACT_ADD"), ("", "CONTACT_UPDATE")])
        conn.execute("DELETE FROM salus_contact_books WHERE tenant_id=1 AND owner_id=7")
        conn.execute("INSERT INTO salus_contact_books SELECT * FROM saved_contacts")
        conn.commit()
        self.assertEqual(contacts.read(conn, 1, 7), (1, book))

    def test_sqlite(self):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        self.exercise(conn)

    @unittest.skipUnless(os.getenv("SALUS_PROGRAM_TEST_DB") == "fixture", "CI fixture disabled")
    def test_postgres(self):
        import database
        self.exercise(database.PostgresConnection(
            "postgresql://postgres@127.0.0.1:5432/program_fixture?options=-csearch_path%3Dpg_temp"
        ))
