import json
import os
import sqlite3
import unittest

from salcapa_knowledge_review import _create_receipt_table, consider


class KnowledgeReviewTest(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
          CREATE TABLE m365_bulk_items(item_id TEXT,name TEXT,metadata_json TEXT,
            status TEXT,reason TEXT,kind TEXT,updated_at INTEGER);
          CREATE TABLE m365_knowledge_candidates(id INTEGER,source_item_id TEXT,
            source_name TEXT,source_relative_path TEXT,source_sha256 TEXT,
            source_modified_at TEXT,source_owner TEXT,status TEXT,target_folder TEXT,
            classification_json TEXT);
          CREATE TABLE m365_knowledge_holds(source_item_id TEXT,source_name TEXT,
            source_relative_path TEXT,source_area TEXT,hold_reason TEXT,status TEXT);
        """)
        for n, name in enumerate(("Knowledge source", "Conversation capture", "Held source", "Removed source")):
            self.conn.execute("INSERT INTO m365_bulk_items VALUES(?,?,?,?,?,?,?)",
                (str(n), name, "{}", "Removed" if n == 3 else "Done", "", "file", n))
        for n, identity in enumerate(("0", "1", "historical")):
            classification = {"extraction": {"status": "Pending" if identity == "1" else "Complete",
                "text": "" if identity == "1" else "Knowledge strategy evidence"}}
            self.conn.execute("INSERT INTO m365_knowledge_candidates VALUES(?,?,?,?,?,?,?,?,?,?)",
                (n, identity, "Conversation capture" if identity == "1" else "Knowledge source",
                 "Reference", "a" * 64, "2026-11-14", "Salus", "Candidate", "Reference",
                 json.dumps(classification)))
        self.conn.execute("INSERT INTO m365_knowledge_holds VALUES(?,?,?,?,?,?)",
            ("2", "Held source", "Restricted", "Hold", "unavailable", "Governed Hold"))
        _create_receipt_table(self.conn)
        self.conn.commit()
        self.previous = os.environ.get("SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES")
        os.environ["SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES"] = "999"

    def tearDown(self):
        self.conn.close()
        if self.previous is None:
            os.environ.pop("SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES", None)
        else:
            os.environ["SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES"] = self.previous

    def _probe(self, value):
        os.environ["SALUS_KNOWLEDGE_MINIMUM_BOUNDARY_FILES"] = "3"
        self.conn.execute("UPDATE m365_knowledge_candidates SET classification_json=? WHERE id=2", (value,))
        return consider(self.conn, "knowledge", "fixture", "2026-11-14")

    def test_count_is_independent_of_spacing_and_duplicate_sources(self):
        self.conn.execute("INSERT INTO m365_knowledge_candidates SELECT * FROM m365_knowledge_candidates WHERE id=0")
        obj = {"extraction": {"status": "Complete", "text": "fixture"}}
        for value in (json.dumps(obj), json.dumps(obj, separators=(",", ":")), json.dumps(obj, indent=4)):
            with self.subTest(value=value):
                result = self._probe(value)
                self.assertEqual(result["coverage"]["content_available_files"], 2)
                self.assertEqual(result["coverage"]["metadata_only_or_unresolved_files"], 2)
                self.assertEqual(result["results"][0]["content_preview"], "fixture")
        rows = self.conn.execute("SELECT content_available_count,metadata_only_count "
                                 "FROM m365_knowledge_consideration_receipts").fetchall()
        self.assertEqual([tuple(row) for row in rows], [(2, 2)] * 3)

    def test_invalid_or_unrelated_status_is_unresolved(self):
        for value in ("{", "null", "false", '["Complete"]', '"Complete"', "1", '{"extraction": [1]}',
                      '{"extraction": {"status": "Complete"}', '{"status": "Complete"}',
                      '{"extraction": {"status": ["Complete"]}}',
                      '{"extraction": {"status": "Pending"}, "other": {"status": "Complete"}}'):
            with self.subTest(value=value):
                result = self._probe(value)
                self.assertEqual(result["coverage"]["content_available_files"], 1)
                self.assertEqual(result["coverage"]["metadata_only_or_unresolved_files"], 3)
                self.assertEqual(result["results"][0]["content_preview"], "")
                self.assertFalse(result["protected_member_access"])
                self.assertFalse(result["assignment_or_release_authority"])

    def test_ambiguous_or_invalid_json_is_unresolved_for_receipt_and_preview(self):
        for value in ('{"extraction":{"status":"Complete","status":"Pending"}}',
                      '{"extraction":{"status":"Pending","status":"Complete"}}',
                      '{"extraction":{"status":"Complete"},"other":NaN}',
                      r'{"extraction":{"status":"Complete"},"other":"\u0000"}',
                      r'{"extraction":{"status":"Complete"},"other":{"a":1,"\u0061":2}}'):
            with self.subTest(value=value):
                result = self._probe(value)
                self.assertEqual(result["coverage"]["content_available_files"], 1)
                self.assertEqual(result["results"][0]["content_preview"], "")
                self.assertEqual(result["results"][0]["representation"], "Metadata and unresolved extraction record")
                receipt = self.conn.execute("SELECT content_available_count,metadata_only_count "
                                            "FROM m365_knowledge_consideration_receipts WHERE receipt_id=?",
                                            (result["receipt_id"],)).fetchone()
                self.assertEqual(tuple(receipt), (1, 3))

    def test_escaped_backslash_is_valid_text(self):
        result = self._probe(r'{"extraction":{"status":"Complete","text":"\\u0000"}}')
        self.assertEqual(result["coverage"]["content_available_files"], 2)
        self.assertEqual(result["results"][0]["content_preview"], r"\u0000")

    def test_nonobject_citation_and_nontext_preview(self):
        result = self._probe('{"extraction":{"status":"Complete","text":[1]},"citation_metadata":42}')
        self.assertEqual(result["results"][0]["citation_metadata"], {})
        self.assertEqual(result["results"][0]["content_preview"], "")
        self.assertFalse(result["results"][0]["customer_release_ready"])

    def test_malformed_or_nonobject_bulk_metadata(self):
        for raw in ("[1]", "bad"):
            with self.subTest(raw=raw):
                self.conn.execute("UPDATE m365_bulk_items SET name='Knowledge source',metadata_json=? WHERE item_id='2'", (raw,))
                result = self._probe("{}")
                self.assertEqual(result["results"][-1]["representation"], "Provenance-bound metadata")
                self.assertEqual(result["results"][-1]["relative_path"], "")


    def test_registered_review_checks_role_before_opening_a_receipt(self):
        from fastapi import FastAPI, HTTPException, Request
        from fastapi.testclient import TestClient
        from salcapa_knowledge_review import register_knowledge_consideration

        app = FastAPI()
        role = {"role": "Auditor", "username": "fixture"}
        opens = []

        def open_db():
            opens.append(True)
            return self.conn

        register_knowledge_consideration(app, dict(
            Request=Request, HTTPException=HTTPException, db=open_db,
            auth_context=lambda _: role, now=lambda: "2026-01-01T00:00:00Z",
            protected_member_request=lambda request: request.headers.get("x-test-member") == "1"))
        path = "/api/integrations/m365/knowledge/consideration"
        with TestClient(app) as client:
            self.assertEqual(client.get(path, params={"q": "knowledge"}).status_code, 403)
            role["role"] = "System Administrator"
            self.assertEqual(client.get(path, params={"q": "knowledge"},
                                        headers={"x-test-member": "1"}).status_code, 403)
        self.assertEqual(opens, [])
        self.assertEqual(self.conn.execute(
            "SELECT COUNT(*) FROM m365_knowledge_consideration_receipts").fetchone()[0], 0)
