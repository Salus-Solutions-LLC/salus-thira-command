"""Fictional organization profiles, link transport and publication receipts only."""
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from salcapa_programs import TABLE, identity
from salcapa_library_mail import ProgramMail, NAMES, digest
from salcapa_subscriptions import Options


class TestProgramMail(TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.base = root / "program.db"
        self.data = root / "choices.db"
        self.db = self.connect()
        self.addCleanup(self.db.close)
        self.db.execute(TABLE)
        self.db.execute("""CREATE TABLE discovery_work(tenant_id INTEGER, scope TEXT, state TEXT,
            fingerprint TEXT, content TEXT, route TEXT, author INTEGER, reviewer INTEGER,
            receipt TEXT, created TEXT, PRIMARY KEY(tenant_id,scope))""")
        self.sender = Mock()
        self.sender.verified_for.return_value = self.sender.allows.return_value = True
        self.account = "fictional_subject"
        self.keys, self.catalog, pages = {}, {}, {}
        for i, (org, title) in enumerate(NAMES.items(), 1):
            key = str(i)*24
            self.keys[org] = key
            pages["7:"+key] = "https://example.test/preferences/"+org
            self.db.execute("INSERT INTO program_events VALUES(7,?,'profile',?,1,'test',?)",
                            (i, key, json.dumps({"title":title,"status":"Active"})))
            self.catalog[org] = dict(key=org, organization=org, status="public", content=dict(title=title))
        self.db.commit()
        self.enterContext(patch.dict(os.environ, SALUS_NEWSLETTER_PAGES=json.dumps(pages)))

    def connect(self):
        db = sqlite3.connect(self.base)
        db.row_factory = sqlite3.Row
        return db

    def service(self, org):
        return ProgramMail(self.db, self.data, 7, org, self.keys[org], self.catalog, self.sender)

    def publish(self, org, step="paper", status="published", url=None):
        scope = json.dumps([7,org,org,0,1,step,"step",digest(self.catalog[org]["content"])])
        plan = {"library":"Discovery Library"}
        version = digest([scope,"Test",plan])
        receipt = {"library":url or "https://www.salus.solutions/discoverylibrary-old?topic="+org}
        self.db.execute("INSERT INTO discovery_work VALUES(7,?,?,?,'Test',?,1,2,?,'test')",
                        (scope,status,version,json.dumps(plan),json.dumps(receipt)))
        self.db.commit()
        return scope,version

    def test_all_programs(self):
        for org in NAMES:
            mail = self.service(org)
            self.assertEqual(set(mail.store.topics),{org})
            self.assertEqual(mail.store.change(self.account).kinds,[])
            mail.store.change(self.account,Options(kinds=["alerts","news","materials"],topics=[org]))
            for step in ("intro","interview","paper","panel","after_action"):
                scope, version = self.publish(org,step)
                args = (self.db,self.account,scope,version,["alerts","news"],"immediate")
                self.assertFalse(mail.claim_publication(*args,lambda *a:False))
                self.assertTrue(mail.claim_publication(*args,lambda *a:True))
                self.assertFalse(mail.claim_publication(*args,lambda *a:True))
                with self.assertRaises(ValueError):
                    self.service(next(k for k in NAMES if k!=org)).claim_publication(*args,lambda *a:True)

    def test_unconfirmed_or_private(self):
        mail = self.service("salus")
        for scope,version in (self.publish("salus","board"), self.publish("salus","panel","queued"),
                              self.publish("salus","intro",url="https://www.salus.solutions/discoverylibrary-old?topic=hftp")):
            with self.assertRaises(ValueError):
                mail.claim_publication(self.db,self.account,scope,version,["news"],"immediate",lambda *a:True)
        self.sender.allows.assert_not_called()

    def test_sender(self):
        mail = self.service("hftp")
        self.sender.verified_for.return_value = False
        with self.assertRaises(ValueError):
            self.service("infragard")
        with self.assertRaises(ValueError):
            mail.claim_newsletter(self.db,self.account,"edition",4,lambda *a:True)
        self.sender.issue_private_link.assert_not_called()

    def test_edition(self):
        mail = self.service("salus")
        issue = dict(profile=mail.profile, issue=dict(title="Example"), status="Approved", category="Newsletter",
                     preference_ref=identity(7,mail.profile,mail.entry))
        self.db.execute("INSERT INTO program_events VALUES(7,4,'idea','edition',1,'test',?)",(json.dumps(issue),))
        self.db.commit()
        mail.store.change(self.account,Options(kinds=["newsletter"]))
        args = (self.db,self.account,"edition",4,lambda *a:True)
        with self.assertRaises(ValueError):
            self.service("infragard").claim_newsletter(*args)
        self.sender.allows.return_value = False
        self.assertFalse(mail.claim_newsletter(*args))
        self.sender.allows.return_value = True
        self.assertTrue(mail.claim_newsletter(*args))
        self.assertFalse(mail.claim_newsletter(*args))

    def test_private_links(self):
        self.sender.allow_request.return_value = True
        self.sender.issue_private_link.return_value = self.account
        for org in NAMES:
            mail = self.service(org)
            app = mail.portal(None,"https://example.test/help",self.connect)
            with TestClient(app,headers={"Origin":"https://example.test"},base_url="https://example.test") as c:
                path = "/preferences/"+org
                self.assertEqual(c.post(path+"/link",json={"email":"reader@example.test"}).status_code,200)
                scope, _, link = self.sender.issue_private_link.call_args.args
                self.assertEqual(scope, mail.scope)
                self.assertTrue(link.startswith(mail.entry+"#"))
                v = c.post(path+"/verify",json={"token":link.split("#")[1]}).json()
                self.assertEqual(v["kinds"],[])
                saved = c.post(path+"/save",json={"kinds":["alerts"],"topics":[org]},
                               headers={"X-Library-Proof":v["proof"]})
                self.assertEqual(saved.status_code,200)
                self.assertEqual(saved.json()["topics"],[org])
