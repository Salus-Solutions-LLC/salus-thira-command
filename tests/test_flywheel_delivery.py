"""No network, sign-in, member records or video assets."""
import json
import sqlite3
from hashlib import sha256
from unittest import TestCase
from unittest.mock import Mock, patch

from salcapa_flywheel import SCHEMA, digest
from salcapa_flywheel_delivery import deliver, Unconfirmed


class Delivery(TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.addCleanup(self.conn.close)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(SCHEMA)
        self.scope = json.dumps([5,"salus","sample",0,1,"brief","step","source"])
        self.payload = b"fictional video bytes"
        self.plan = {"library":"Discovery Library","youtube":{
            "channel":"UC"+"A"*22, "sha256":sha256(self.payload).hexdigest(), "title":"Sample",
            "description":"Test only", "privacy":"unlisted", "madeForKids":False, "synthetic":True}}
        self.version = digest([self.scope, "Example", self.plan])
        self.conn.execute("INSERT INTO discovery_work VALUES(?,?,'queued',?,'Example',?,7,1,'','')",
                          (5,self.scope,self.version,json.dumps(self.plan)))
        self.conn.commit()
        self.client = self.enterContext(patch("salcapa_flywheel_delivery.httpx.Client")).return_value.__enter__.return_value
        self.channels = Mock()
        self.channels.json.return_value = {"items":[{"id":"UC"+"A"*22}]}
        self.item = {"id":"testvideo01","snippet":{"title":"Sample","description":"Test only",
                "channelId":"UC"+"A"*22},"status":{"uploadStatus":"processed","privacyStatus":"unlisted"}}
        result = Mock()
        result.json.return_value = {"items":[self.item]}
        self.client.get.side_effect = [self.channels,result]
        self.client.post.return_value.headers = {"Location":"https://www.googleapis.com/upload/youtube/v3/videos?upload_id=sample"}
        self.client.put.return_value.json.return_value = {"id":"testvideo01"}
        self.publish = Mock(return_value="https://www.salus.solutions/discoverylibrary-old?topic=sample")
        self.verify = Mock(return_value=True)

    def release(self):
        deliver(self.conn,5,self.scope,lambda *a: True,self.publish,self.verify,lambda *a:("mock",self.payload))

    def test_once(self):
        self.release()
        self.assertEqual(self.conn.execute("SELECT state FROM discovery_work").fetchone()[0],"published")
        self.assertEqual(self.publish.call_args.args[2],"https://www.youtube.com/watch?v=testvideo01")
        with self.assertRaises(Unconfirmed):
            self.release()
        self.client.put.assert_called_once()

    def test_wrong_file(self):
        self.payload=b"other"
        with self.assertRaises(Unconfirmed):
            self.release()
        self.client.get.assert_not_called()

    def test_wrong_channel(self):
        self.channels.json.return_value={"items":[{"id":"other"}]}
        with self.assertRaises(Unconfirmed):
            self.release()
        self.client.post.assert_not_called()

    def test_wrong_target(self):
        self.client.post.return_value.headers={"Location":"https://example.test/upload/youtube/v3/videos"}
        with self.assertRaises(Unconfirmed):
            self.release()
        self.client.put.assert_not_called()

    def test_processing(self):
        self.item["status"]["uploadStatus"]="uploaded"
        with self.assertRaises(Unconfirmed):
            self.release()
        self.publish.assert_not_called()
        row=self.conn.execute("SELECT * FROM discovery_work").fetchone()
        self.assertEqual(row["state"],"uncertain")
        self.assertEqual(json.loads(row["receipt"])["video_id"],"testvideo01")

    def test_no_library_receipt(self):
        self.verify.return_value=False
        with self.assertRaises(Unconfirmed):
            self.release()
        self.assertEqual(self.conn.execute("SELECT state FROM discovery_work").fetchone()[0],"uncertain")

    def board_plan(self, plan):
        scope = json.dumps([5, "salus", "sample", 0, 1, "board", "step", "source"])
        version = digest([scope, "Example", plan])
        self.conn.execute("UPDATE discovery_work SET scope=?,fingerprint=?,route=?", (scope, version, json.dumps(plan)))
        self.conn.commit()
        return scope, version

    def test_board_only(self):
        scope, version = self.board_plan({"discussion":"This topic's private board"})
        post = Mock(return_value="post")
        verify = Mock(return_value=True)
        deliver(self.conn, 5, scope, lambda *a: True, self.publish, self.verify, post_board=post, verify_board=verify)
        post.assert_called_once_with(json.loads(scope), "Example", version)
        verify.assert_called_once_with(json.loads(scope), "post", version, "Example")
        self.publish.assert_not_called()
        self.client.post.assert_not_called()

    def test_board_cannot_go_to_library(self):
        scope, _ = self.board_plan({"library":"Discovery Library"})
        with self.assertRaises(Unconfirmed):
            deliver(self.conn, 5, scope, lambda *a: True, self.publish, self.verify)
        self.publish.assert_not_called()
