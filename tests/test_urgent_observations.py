"""Offline checks only. No access to a deployed service, credentials or form data."""
import hashlib
import hmac
import secrets
import time
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from starlette.requests import Request
from fastapi import HTTPException
import urgent_observations as rapid
import salus_wix_observations as inbox


class Urgent(unittest.TestCase):
    def test_signed_empty_request(self):
        key, nonce = secrets.token_hex(32), secrets.token_hex(16)
        stamp = str(int(time.time()))
        sig = hmac.new(key.encode(), f"salus-urgent-v1\n{stamp}\n{nonce}".encode(),
                       hashlib.sha256).hexdigest()
        headers = [(b"x-salus-nonce", nonce.encode()), (b"x-salus-time", stamp.encode()),
                   (b"x-salus-signature", sig.encode())]
        def request(extra):
            return Request({"type": "http", "path": "/", "headers": headers + extra, "query_string": b""})
        with patch.object(rapid, "_key", return_value=key), patch.object(rapid, "_seen", {}):
            for extra in [[headers[0]], [(b"cookie", b"user")], [(b"content-length", b"5")]]:
                self.assertFalse(rapid._signed(request(extra)))
            with patch.object(time, "time", return_value=int(stamp)+100):
                self.assertFalse(rapid._signed(request([])))
            self.assertTrue(rapid._signed(request([])))
            self.assertFalse(rapid._signed(request([])))

    def test_only_explicit_recent_request(self):
        now = datetime.now(timezone.utc).isoformat()
        item = {"id": "test", "dataCollectionId": inbox.COLLECTION,
                "data": {"_id": "test", "_createdDate": {"$date": now},
                         "longAnswerField": "[URGENT] other field"}}
        for value in ("Test", "[URGENT]", "Comment [URGENT] Test", "[URGENT]   "):
            item["data"]["longAnswerField2"] = value
            self.assertFalse(rapid._eligible(item))
        item["data"]["longAnswerField2"] = "[URGENT] Synthetic test"
        self.assertTrue(rapid._eligible(item))
        for when in (None, "2020-01-01T00:00:00Z", "invalid"):
            item["data"]["_createdDate"] = when
            self.assertFalse(rapid._eligible(item))

    def test_fixed_reader(self):
        with patch.object(rapid.httpx, "Client") as client, patch.object(rapid, "_key", return_value="synthetic"):
            post = client.return_value.__enter__.return_value.post
            post.return_value.status_code = 200
            post.return_value.content = b"{}"
            post.return_value.json.return_value = {"dataItems": [], "pagingMetadata": {"count": 0}}
            self.assertEqual(rapid._page(), [])
            self.assertEqual(post.call_args.args, (inbox.URL,))
            self.assertFalse(client.call_args.kwargs['follow_redirects'])
            body = post.call_args.kwargs["json"]
            self.assertEqual(body["query"]["fields"], list(inbox.FIELDS)+["_createdDate"])
            self.assertTrue(body["consistentRead"])
            self.assertEqual(body["dataCollectionId"], inbox.COLLECTION)
            post.return_value.json.return_value = {"dataItems": [], "pagingMetadata": {"count": 1}}
            with self.assertRaises(inbox.IntakeError):
                rapid._page()

    def test_listener_closed_without_data(self):
        from unittest.mock import MagicMock
        core, loop, ready = MagicMock(), MagicMock(), MagicMock()
        rapid._listen(core, loop, ready)
        db = core.db.return_value
        db.raw.execute.assert_called_once_with("LISTEN salus_urgent")
        db.raw.notifies.return_value.close.assert_called_once()
        db.close.assert_called_once()

    def test_closed_by_default(self):
        with patch.dict(rapid.os.environ, {}, clear=True):
            self.assertFalse(rapid.enabled())
            with self.assertRaises(HTTPException) as disabled:
                rapid.receive(None, None)
            self.assertEqual(disabled.exception.status_code, 404)
