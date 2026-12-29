"""Exercise with fictional authority, records and measured results. No network."""
from contextlib import closing
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
try:
    from .test_discovery_manager import Example, HEADERS, idea
except ImportError:
    from test_discovery_manager import Example, HEADERS, idea
from salcapa_connected_review import PATH, DEST, matches


class ConnectedReview(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, SALUS_DISCOVERY_CAMPAIGN_ENABLED="1", SALUS_FEED_TENANT="5",
                         SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES="1")
        env.start()
        self.addCleanup(env.stop)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.core = Example(Path(folder.name)/"fiction.db")
        self.member = False
        self.core.protected_member_request = lambda req: self.member
        self.client = TestClient(self.core.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        c = self.core.db()
        c.executescript("""
            CREATE TABLE m365_knowledge_candidates(id INTEGER, source_item_id TEXT,source_name TEXT,
              source_relative_path TEXT,source_sha256 TEXT,source_modified_at TEXT,source_owner TEXT,
              status TEXT,target_folder TEXT,classification_json TEXT,reviewed_by TEXT,reviewed_at TEXT,
              destination_item_id TEXT,destination_etag TEXT,source_etag TEXT);
            CREATE TABLE m365_bulk_items(item_id TEXT,name TEXT,metadata_json TEXT,
              status TEXT,reason TEXT,kind TEXT,updated_at INTEGER);
            CREATE TABLE m365_knowledge_holds(source_item_id TEXT,source_name TEXT,
              source_relative_path TEXT,source_area TEXT,hold_reason TEXT,status TEXT);
        """)
        for i, level in enumerate(("Salus Internal", "Restricted"), 1):
            c.execute("INSERT INTO m365_knowledge_candidates VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (i, str(i), "Power exercise private title", "private path", "sha", "date", "writer",
                       "Ingested and Verified", "reference", json.dumps(dict(sensitivity=level, decision="Approved",
                       permit_products=["SalCAPA"], extraction={"status":"Complete","text":"power failure"})),
                       "reviewer", "date", "destination", "version", "etag"))
        c.commit()
        c.close()
        self.topic("Power exercise")

    def topic(self, title):
        self.data = dict(idea(title), question="How will we reach everyone during a power failure?")
        r = self.client.post("/api/admin/discovery", headers=HEADERS, json=dict(
            key="", revision=0, action="suggestion", content=self.data))
        self.assertEqual(r.status_code, 200, r.text)
        self.base = dict(key=r.json()["key"], revision=1, sequence=0, permitted=True)

    def send(self, action="research", expect=200, read=False, **fields):
        payload = dict(self.base, action=action, **fields)
        r = self.client.post(PATH+("/read" if read else ""), headers=HEADERS, json=payload)
        self.assertEqual(r.status_code, expect, r.text[:220])
        if expect == 200:
            self.assertNotIn("private title", r.text)
            self.assertNotIn("private path", r.text)
            if not read:
                self.base.update(sequence=r.json()["sequence"])
            return r.json()

    def view(self):
        return self.send(read=True)

    def propose(self):
        self.assertEqual(self.send()["stage"], "research")
        result = self.view()
        self.assertEqual(len(result["library"]), 1)
        candidate = next(r for r in result["sources"] if "exercise" in r["label"].lower()
                         or "hseep" in r["label"].lower())
        self.send("propose", library_source=result["library"][0]["id"], public_source=candidate["id"],
                  evidence="Simulated source checked with limits and rights recorded.",
                  decision="Use a backup call tree.")

    def qualify(self):
        self.propose()
        self.send("qualify", 403, evidence="Self review")
        self.core.ctx["user_id"] += 1
        self.send("qualify", evidence="Reviewed with independent drill observer.")

    def test_round_trip(self):
        self.qualify()
        self.send("exercise", 409, before=90, after=120, evidence="Drill 2", decision="Repeat")
        for dest in DEST:
            self.send("confirm", destination=dest, evidence="Read back at destination")
        self.send("exercise", before=90, after=120, evidence="Drill 2", decision="Repeat")
        result = self.view()
        self.assertEqual(result["history"][-1]["after"], 120)
        self.assertEqual(result["confirmed"], [])
        self.send("conflict", evidence="Backup team missed the call")
        self.assertNotIn("call tree", str(self.view()))
        self.assertEqual(self.view()["stage"], "conflict")

    def finish_return(self, after):
        self.qualify()
        for dest in DEST:
            self.send("confirm", destination=dest, evidence="Checked decision at destination")
        self.assertFalse(self.view()["returned_topics"])
        self.send("exercise", before=52, after=after, evidence="Fictional drill", decision="Review coverage")
        for dest in reversed(DEST):
            self.assertFalse(self.view()["returned_topics"])
            self.send("confirm", destination=dest, evidence="Checked the result and limitations")
        result = self.view()
        self.assertEqual(result["returned_topics"], [self.data["title"]])
        self.assertNotIn(self.base["key"], [item["key"] for item in result["queue"]])
        self.assertEqual(self.view()["history"], result["history"])

    def test_slower_result_remains_findable_without_evidence_on_other_topics(self):
        self.finish_return(81)
        self.topic("Second power exercise")
        result = self.view()
        self.assertEqual(result["returned_topics"], ["Power exercise"])
        self.assertNotIn("Fictional drill", str(result))
        self.assertNotIn("Review coverage", str(result))
        self.member = True
        self.send(read=True, expect=403)

    def test_unchanged_result_stops_on_hold(self):
        self.finish_return(52)
        with closing(self.core.db()) as db:
            db.execute("INSERT INTO m365_knowledge_holds(source_item_id,status) VALUES('1','Governed Hold')")
            db.commit()
        self.assertFalse(self.view()["returned_topics"])
        self.assertEqual(self.view()["stage"], "suspended")

    def test_faster_result_stops_on_conflict(self):
        self.finish_return(40)
        self.send("conflict", evidence="A contractor was omitted")
        self.assertFalse(self.view()["returned_topics"])
        self.assertNotIn("Fictional drill", str(self.view()))

    def test_new_revision_removes_old_result_from_current_list(self):
        self.finish_return(50)
        r = self.client.post("/api/admin/discovery", headers=HEADERS, json=dict(
            key=self.base["key"], revision=1, action="save", content=dict(self.data, summary="Correction")))
        self.assertEqual(r.status_code, 200)
        self.base["revision"] = 2
        self.assertFalse(self.view()["returned_topics"])
        self.assertEqual(self.view()["stage"], "revision changed")

    def test_retry_no_duplicate_receipt(self):
        self.send()
        self.assertTrue(self.send(sequence=0)["duplicate"])
        self.assertEqual(len(self.view()["history"]), 1)
        with closing(self.core.db()) as c:
            self.assertEqual(c.execute("SELECT count(*) FROM m365_knowledge_consideration_receipts").fetchone()[0], 1)
        self.send("conflict", 409, sequence=0, evidence="Old response")

    def test_access(self):
        self.qualify()
        self.member = True
        self.send(read=True, expect=403)
        self.member = False
        self.core.ctx["tenant_id"] = 6
        self.send(read=True, expect=403)
        self.core.ctx["tenant_id"] = 5
        self.send(expect=422, permitted=False)
        self.send("withdraw", 422, evidence="  ")
        os.environ["SALUS_DISCOVERY_CAMPAIGN_ENABLED"] = "0"
        self.send(read=True, expect=404)

    def test_global_withdrawal(self):
        self.qualify()
        saved = dict(self.base)
        self.topic("Power exercise 2")
        self.qualify()
        self.assertEqual(len(self.view()["uses"]), 2)
        self.send("withdraw", evidence="Publisher withdrew edition")
        self.base = saved
        self.assertEqual(self.view()["stage"], "suspended")
        self.assertNotIn("call tree", str(self.view()))

    def test_hold_suspends_reuse(self):
        self.qualify()
        c = self.core.db()
        c.execute("INSERT INTO m365_knowledge_holds(source_item_id,status) VALUES('1','Governed Hold')")
        c.commit()
        c.close()
        self.assertEqual(self.view()["stage"], "suspended")
        self.send("confirm", 409, destination=DEST[0], evidence="Outdated")

    def test_revision(self):
        self.qualify()
        r = self.client.post("/api/admin/discovery", headers=HEADERS, json=dict(
            key=self.base["key"], revision=1, action="save", content=dict(self.data, summary="Correction")))
        self.assertEqual(r.status_code, 200, r.text)
        self.send(read=True, expect=409)
        self.base["revision"] = 2
        self.assertEqual(self.view()["stage"], "revision changed")
        self.assertNotIn("call tree", str(self.view()))

    def test_audit_failure_and_recovery(self):
        self.core.fail = True
        self.send(expect=500)
        self.core.fail = False
        self.assertFalse(self.view()["history"])
        with closing(self.core.db()) as c:
            self.assertIsNone(c.execute("SELECT name FROM sqlite_master WHERE name='m365_knowledge_consideration_receipts'").fetchone())
        os.environ["SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES"] = "5"
        self.assertEqual(self.send()["stage"], "interrupted")
        self.assertTrue(self.view()["history"][0]["due"])
        os.environ["SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES"] = "1"
        self.assertEqual(self.send()["stage"], "research")

    def test_aliases(self):
        self.assertEqual(matches("blackout"), matches("power"))
