"""Exercise managed sender isolation with synthetic credentials and no network."""
import unittest
from unittest.mock import Mock, patch

from salcapa_mail_connection import DATABASE, ROLE, subscription_database


class SenderDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.host = "mail.postgres.database.azure.com"
        self.assignments = {
            ROLE: "11111111-1111-4111-8111-111111111111",
            ROLE + "-02": "22222222-2222-4222-8222-222222222222",
        }
        self.enterContext(patch.dict("os.environ", {}, clear=True))
        self.dns = self.enterContext(patch("salcapa_mail_connection.socket.getaddrinfo"))
        self.dns.return_value = [(0, 0, 0, "", ("10.0.0.1", 5432))]
        self.identity = self.enterContext(patch("salcapa_mail_connection.ManagedIdentityCredential"))
        self.pg = self.enterContext(patch("salcapa_mail_connection.psycopg.connect"))

    def verify(self, host, database, role, client):
        return (host == self.host and database == DATABASE
                and self.assignments.get(role) == client)

    def test_matching_pair_and_revocation(self):
        for role, client in list(self.assignments.items()):
            with self.subTest(role=role):
                store = subscription_database(self.host, client, self.verify, worker_role=role)
                store.connect()
                self.assertEqual(store.role, role)
                self.assertEqual(self.pg.call_args.kwargs["user"], role)
                self.identity.assert_called_once_with(client_id=client)
                self.identity.reset_mock()
                self.pg.reset_mock()
                del self.assignments[role]
                with self.assertRaises(PermissionError):
                    store.connect()
                self.pg.assert_not_called()
                self.identity.assert_not_called()

    def test_crossed_pair(self):
        for role, client in self.assignments.items():
            wrong = next(x for x in self.assignments.values() if x != client)
            store = subscription_database(self.host, wrong, self.verify, worker_role=role)
            with self.assertRaises(PermissionError):
                store.connect()
        self.dns.assert_not_called()
        self.identity.assert_not_called()
        self.pg.assert_not_called()

    def test_unknown_role(self):
        for role in ("postgres", "", None, True, ROLE + "-03"):
            with self.assertRaises(PermissionError):
                subscription_database(self.host, self.assignments[ROLE],
                                      Mock(return_value=True), worker_role=role)
        self.identity.assert_not_called()
