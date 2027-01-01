"""A fictional publisher and worker with no network, credentials or subscription address."""
from dataclasses import replace
import json
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from salcapa_mail_release import Delivery
from salcapa_mail_transfer import private_lookup, publisher_reply


class TestReleaseExchange(unittest.TestCase):
    def setUp(self):
        self.scope = "7:" + "a" * 24
        self.entry = "https://example.test/preferences/salus"
        self.enterContext(patch.dict("os.environ", SALUS_NEWSLETTER_PAGES=json.dumps({self.scope: self.entry})))
        self.item = Delivery(self.scope, "salus", self.entry, "a" * 64,
                             ("alerts", "news"), "immediate", topic="testing")
        self.program = SimpleNamespace(scope=self.scope, organization="salus", entry=self.entry,
                                       store=SimpleNamespace(topics={"testing": "Exercise"}))

    def lookup(self, exchange):
        return private_lookup(self.program, self.item.item, exchange)

    def test_new_call_each_time_and_no_recipient(self):
        read = Mock(side_effect=[self.item, None])
        seen = []
        def exchange(correlation):
            self.assertRegex(correlation, "^[a-f0-9]{32}$")
            seen.append(correlation)
            result = publisher_reply(correlation, read)
            if result:
                self.assertEqual(set(json.loads(result)["release"]),
                                 {"scope","organization","entry","item","kinds","interval","topic","edition"})
            return result
        lookup = self.lookup(exchange)
        self.assertEqual(lookup(), self.item)
        self.assertIsNone(lookup())
        self.assertEqual(read.call_count, 2)
        self.assertNotEqual(*seen)

    def test_stale_reply(self):
        cache = []
        def exchange(correlation):
            if not cache:
                cache.append(publisher_reply(correlation, lambda: self.item))
            return cache[0]
        lookup = self.lookup(exchange)
        self.assertEqual(lookup(), self.item)
        with self.assertRaises(ValueError):
            lookup()

    def test_wrong_item_scope_or_topic(self):
        for change in [dict(organization="hftp"), dict(entry=self.entry+"2"), dict(item="e"*64),
                       dict(topic="withdrawn"), dict(kinds=["news","news"]), dict(kinds=["other"]),
                       dict(kinds="alerts"), dict(kinds=[False]), dict(interval="always"),
                       dict(edition="private"), dict(scope="2:"+"b"*24), dict(account="private"),
                       dict(organization=True), dict(topic="testing#x"), dict(topic=None)]:
            def exchange(correlation):
                raw = json.loads(publisher_reply(correlation, lambda: self.item))
                raw["release"].update(change)
                return json.dumps(raw).encode()
            with self.subTest(field=list(change)), self.assertRaisesRegex(ValueError, "^Publisher response failed validation"):
                self.lookup(exchange)()

    def test_invalid_envelopes(self):
        def duplicate(correlation):
            data = publisher_reply(correlation, lambda: self.item)
            return data.replace(b'"kinds":', b'"kinds":["news"],"kinds":')
        def field(correlation):
            return b'{"recipient":"private",' + publisher_reply(correlation, lambda: self.item)[1:]
        for exchange in (duplicate, field, lambda _: b"\xff", lambda _: b"x"*1048577,
                         lambda _: b"null", lambda _: b"[" * 2000, lambda _: "private"):
            with self.assertRaisesRegex(ValueError, "^Publisher response failed validation"):
                self.lookup(exchange)()

    def test_publisher_checks_before_serializing(self):
        for change in [dict(edition="not empty"), dict(topic=""), dict(item="bad"),
                       dict(kinds=("materials","newsletter")), dict(kinds=("newsletter",),
                            interval="weekly", topic="", edition='["Title",null,{"private":1}]')]:
            with self.assertRaises(ValueError):
                publisher_reply("a"*32, lambda: replace(self.item, **change))
        read = Mock()
        with self.assertRaises(ValueError):
            publisher_reply("not-a-correlation", read)
        read.assert_not_called()

    def test_no_automatic_retry(self):
        for failure in [TimeoutError, ConnectionError]:
            request = Mock(side_effect=failure)
            self.assertIsNone(self.lookup(request)())
            request.assert_called_once()
