"""Fictional private DNS and Azure responses only. No live credential or socket."""
from unittest import TestCase
from unittest.mock import Mock, patch
from salcapa_mail_connection import subscription_database, DATABASE, ROLE, SCOPE


class TestSubscriptionConnection(TestCase):
    def setUp(self):
        self.host = "fixture.postgres.database.azure.com"
        self.client = "11111111-1111-1111-1111-111111111111"
        self.verify = Mock(return_value=True)
        self.enterContext(patch.dict("os.environ", {}, clear=True))
        for name in ("socket.getaddrinfo", "ManagedIdentityCredential", "psycopg.connect"):
            mock = self.enterContext(patch("salcapa_mail_connection." + name))
            setattr(self, name.split(".")[-1], mock)
        self.credential = self.ManagedIdentityCredential.return_value.__enter__.return_value
        self.credential.get_token.return_value.token = "fictional"
        self.getaddrinfo.return_value = [(None, None, None, "", ("10.0.3.6", 5432))]
        self.store = subscription_database(self.host, self.client, self.verify)

    def test_connection_uses_only_approved_identity(self):
        self.assertIs(self.store.connect(), self.connect.return_value)
        self.verify.assert_called_once_with(self.host, DATABASE, ROLE, self.client)
        self.ManagedIdentityCredential.assert_called_once_with(client_id=self.client)
        self.credential.get_token.assert_called_once_with(SCOPE)
        self.connect.assert_called_once_with(
            host=self.host, hostaddr="10.0.3.6", port=5432,
            dbname="salcapa_library_mail", user="salcapa-library-send", password="fictional",
            sslmode="verify-full", sslrootcert="system", gssencmode="disable",
            connect_timeout=5, autocommit=False,
        )
        self.verify.return_value = False
        with self.assertRaises(PermissionError):
            self.store.connect()
        self.assertEqual(self.verify.call_count, 2)
        self.connect.assert_called_once()

    def test_other_server_and_override(self):
        for host in ["elsewhere.example", self.host + ",other", "localhost", self.host + ".example"]:
            with self.assertRaises(ValueError):
                subscription_database(host, self.client, self.verify)
        with patch.dict("os.environ", PGSERVICE="unrelated"):
            with self.assertRaises(PermissionError):
                self.store.connect()
        self.getaddrinfo.assert_not_called()
        self.ManagedIdentityCredential.assert_not_called()

    def test_no_public_or_ambiguous_route(self):
        for ips in [[], ["192.0.2.1"], ["127.0.0.1"], ["10.0.3.6", "192.0.2.1"]]:
            self.getaddrinfo.return_value = [(None, None, None, "", (ip, 5432)) for ip in ips]
            with self.assertRaises(PermissionError):
                self.store.connect()
        self.ManagedIdentityCredential.assert_not_called()
        self.connect.assert_not_called()

    def test_credential_failure_stops_without_fallback(self):
        self.credential.get_token.side_effect = RuntimeError("unavailable")
        with self.assertRaises(RuntimeError):
            self.store.connect()
        self.credential.get_token.assert_called_once()
        self.connect.assert_not_called()
