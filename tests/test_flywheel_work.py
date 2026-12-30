"""Offline work and release tests. All external calls are replaced."""
import json
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient

import salcapa_flywheel as work
import salcapa_discovery as library
try:
    from .test_discovery_manager import Example, HEADERS
except ImportError:
    from test_discovery_manager import Example, HEADERS


class TestWork(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.core = Example(Path(tmp.name) / "example.db")
        self.core.protected_member_request = lambda req: False
        db = self.core.db()
        db.execute(work.SCHEMA)
        db.execute("CREATE TABLE audit_log(tenant_id INTEGER, action TEXT, ts TEXT)")
        db.commit()
        db.close()
        self.client = TestClient(self.core.app, raise_server_exceptions=False)
        self.topic = next(iter(library.load_catalog()))
        self.q = dict(organization="salus", key=self.topic, revision=0, turn=1, step="brief", field="step")
        self.datekey = "SALUS_FLY_RUNS_5_" + datetime.now(timezone.utc).strftime("%Y%m%d")
        self.role = "SALUS_FLY_5_7_SALUS"
        self.enterContext(patch.dict(os.environ, {self.datekey:"3", self.role:"owner", "SALUS_FLYWHEEL_EDITORIAL":"0",
                                                 "SALUS_DISCOVERY_CAMPAIGN_ENABLED":"1"}))
        self.enterContext(patch.object(work, "internal_assignment"))
        self.enterContext(patch.object(work, "internal_ai_enabled", return_value=True))
        self.enterContext(patch.object(work, "configuration", return_value=("mock","mock",5)))
        self.model = self.enterContext(patch.object(work, "generate", return_value="Fictional draft"))

    def send(self, action, code=200, **extra):
        r = self.client.post(work.PATH, headers=HEADERS, json={**self.q, "action":action, **extra})
        self.assertEqual(r.status_code, code, r.text[:120])
        return r.json()

    def test_scope(self):
        self.send("run",403,organization="infragard")
        self.send("run",409,turn=2)
        self.send("run",409,revision=1)
        self.send("run",409,step="lessons")
        self.send("run",422,field="bogus")
        self.send("run",422,prompt="override")
        os.environ.pop(self.datekey)
        self.send("run",429)
        self.model.assert_not_called()

    def test_version(self):
        draft = self.send("run")
        self.assertEqual(draft,self.send("run"))
        self.model.assert_called_once()
        fp = draft["fingerprint"]
        self.send("approve",409,checked=True,fingerprint="wrong")
        self.send("publish",409,fingerprint=fp)
        self.send("approve",409,fingerprint=fp)
        os.environ[self.role] = "editor"
        self.send("approve",403,checked=True,fingerprint=fp)
        os.environ[self.role] = "owner"
        self.assertEqual(self.send("approve",checked=True,fingerprint=fp)["state"],"approved")
        self.assertEqual(self.send("publish",fingerprint=fp)["state"],"queued")
        self.send("publish",409,fingerprint=fp)
        self.assertEqual(self.send("read")["state"],"queued")

    def test_private_field(self):
        self.q["field"] = "limits"
        draft = self.send("run")
        self.assertIn("staff",draft["route"])
        self.assertIn(library.CAMPAIGN_STEPS["brief"][2]["limits"],self.model.call_args.args[-1])
        self.send("approve",checked=True,fingerprint=draft["fingerprint"])
        self.assertEqual(self.send("publish",fingerprint=draft["fingerprint"])["state"],"filed")

    def test_no_retry(self):
        self.model.side_effect = ValueError
        self.send("run",503)
        self.assertEqual(self.send("run")["state"],"uncertain")
        self.model.assert_called_once()

    def test_all_prompts(self):
        self.assertEqual(set(work.WORK),set(library.CAMPAIGN_STEPS) | set(library.EDITORIAL_STEPS))
        prompts=set()
        for org in work.ORG:
            for step,(_,_,labels) in {**library.CAMPAIGN_STEPS,**library.EDITORIAL_STEPS}.items():
                for field in ["step",*labels]:
                    q=work.Draft(**{**self.q,"organization":org,"step":step,"field":field})
                    text=work.prompt(q,dict(title="Sample",summary="",question="",category="Example"),labels)
                    self.assertIn(work.ORG[org], text)
                    self.assertIn(work.WORK[step], text)
                    if field!="step":
                        self.assertIn(labels[field],text)
                    self.assertNotIn(text,prompts)
                    prompts.add(text)

    def test_new_editorial_work(self):
        with patch.dict(os.environ, {"SALUS_FLYWHEEL_EDITORIAL":"1"}):
            self.send("run", 409, step="brief")
            draft = self.send("run", step="intro")
            self.assertIn("library", draft["route"])
            self.assertIn(work.WORK["intro"], self.model.call_args.args[-1])

    def test_podcast_release_uses_saved_review(self):
        topic = library.load_catalog()[self.topic]
        for revision, step in enumerate(("interview", "panel", "podcast"), 1):
            with self.subTest(step=step), patch.dict(os.environ, {"SALUS_FLYWHEEL_EDITORIAL":str(int(step != "podcast"))}):
                review = dict(library.initial_review(), step=step)
                fields = {k:"Fictional reference" for k in library.review_steps(review)[step][2]}
                review["notes"][step] = fields
                fields["reviewed"] = library.CAMPAIGN_OPTIONS["reviewed"][0]

                def save_fixture():
                    db = self.core.db()
                    data = json.dumps(dict(content=topic["content"], status=topic["status"], campaign=review))
                    db.execute("INSERT OR REPLACE INTO discovery_library_revisions VALUES(5,?,?,'example',?,7,'test')",
                               (self.topic, revision, data))
                    db.commit()
                    db.close()

                self.q.update(revision=revision, step=step)
                fields["permission"] = ""
                save_fixture()
                version = self.send("run")["fingerprint"]
                self.send("approve", 422, checked=True, fingerprint=version)
                fields["permission"] = "Fictional consent"
                save_fixture()
                self.send("approve", checked=True, fingerprint=version)
                fields["access"] = ""
                save_fixture()
                self.send("publish", 422, fingerprint=version)
                self.assertEqual(self.send("read")["state"], "approved")
                fields["access"] = "Fictional transcript"
                save_fixture()
                self.assertEqual(self.send("publish", fingerprint=version)["state"], "queued")
