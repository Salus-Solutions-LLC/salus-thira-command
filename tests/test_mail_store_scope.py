"""Offline checks of the sender connection guard. No live database or addresses."""
from unittest import TestCase
from unittest.mock import Mock
from salcapa_mail_store import MailDatabase, open_store


class TestStoreScope(TestCase):
    def setUp(self):
        self.conn = Mock(autocommit=False)
        role = "salcapa-library-send"
        self.db = MailDatabase(lambda: self.conn, role)
        self.identity = ["salcapa_library_mail", role, role, True, False, True, False]
        self.rights = [
            ("destinations", "r", True, True, True, False, False, ["blocked", "pending_until", "sealed"]),
            ("library_claim", "r", True, True, False, False, False, []),
            ("library_consent", "r", True, True, False, False, False, []),
            ("library_proof", "r", True, True, True, False, False, []),
            ("rate_events", "r", True, True, True, False, False, []),
            ("reservations", "r", True, True, True, False, False, []),
        ]

    def check(self, identity, rights, allowed=False):
        self.conn.reset_mock()
        cursor = self.conn.execute.return_value
        cursor.fetchone.return_value = tuple(identity)
        cursor.fetchall.return_value = rights
        if allowed:
            open_store(self.db).close()
        else:
            with self.assertRaises(PermissionError):
                open_store(self.db)
        self.conn.close.assert_called_once()
        self.conn.commit.assert_not_called()

    def test_exact_worker(self):
        self.check(self.identity, self.rights, allowed=True)

    def test_wrong_identity_or_permission(self):
        for index, current in enumerate(self.identity):
            row = self.identity.copy()
            row[index] = not current if type(current) is bool else "different"
            self.check(row, self.rights)
        self.conn.autocommit = True
        self.check(self.identity, self.rights)

    def test_table_or_column_drift(self):
        self.check(self.identity, self.rights[1:])
        self.check(self.identity, self.rights + [("unrelated",)])
        for i, grant in enumerate(self.rights):
            for column in range(1, len(grant)):
                rows = self.rights.copy()
                changed = list(grant)
                changed[column] = {1:"v", 7:["account"]}.get(column, not grant[column])
                rows[i] = tuple(changed)
                self.check(self.identity, rows)
