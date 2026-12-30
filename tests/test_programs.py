"""Offline integration checks. Run with python -m unittest discover -s tests -p test_programs.py."""
from contextlib import closing
import os
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

import salcapa_programs as pm


class Core:
    def __init__(self, path):
        self.path = path
        self.app = FastAPI()
        self.ctx = dict(user_id=3, tenant_id=7, role="System Administrator",
                        auth_mode="oidc", clearance="Highly Sensitive")
        pm.register_programs(self)

    def db(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def auth_context(self, req):
        return self.ctx

    def actor(self, req):
        return "synthetic"

    def require(self, req, role):
        assert role == "admin"

    def require_sensitivity(self, req, level):
        assert level == "Highly Sensitive"

    def audit(self, db, action, entity, value, detail, actor, tenant_override):
        db.execute("CREATE TABLE IF NOT EXISTS checks (tenant INTEGER)")
        db.execute("INSERT INTO checks VALUES (?)", (tenant_override,))


def fixture(name):
    if name == "FTC":
        raise ValueError("unavailable")
    return [("Planning example", "https://example.org/topic", "Sample")]*2


class Programs(unittest.TestCase):
    url = "/api/admin/programs"
    profile = dict(title="Example", owner="Editor", focus="planning", cadence="Daily",
                   clock="09:00", sources=["Discovery","FTC"])

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.core = Core(str(Path(temp.name)/"events.db"))
        self.client = TestClient(self.core.app)
        self.v = self.get()["version"]

    def get(self):
        return self.client.get(self.url).json()

    def send(self, action, key="", code=200, **kwargs):
        r = self.client.post(self.url, headers={"sec-fetch-site":"same-origin"},
                             json=dict(action=action, key=key, version=self.v, **kwargs))
        self.assertEqual(r.status_code, code, r.text)
        if code==200:
            self.v = r.json()["version"]
            return r.json()["key"]

    def test_scope(self):
        self.send("profile",data=self.profile)
        self.core.ctx["tenant_id"] = 9
        self.assertEqual(self.get()["rows"], [])
        self.assertEqual(self.client.post(self.url,json=dict(action="profile",version=0,data=self.profile)).status_code,403)
        for k in ("role","auth_mode","clearance","user_id","tenant_id"):
            with patch.dict(self.core.ctx, {k:None}):
                self.assertEqual(self.client.get(self.url).status_code,403)
                self.send("profile",data=self.profile,code=403)

    def test_editorial(self):
        k = self.send("profile",data=self.profile)
        self.send("profile",data=self.profile,code=409)
        idea = dict(title="Panel",owner="Editor",profile=k)
        self.send("idea",data=dict(idea,source="javascript:alert(1)"),code=422)
        i = self.send("idea",data=idea)
        self.send("transition",i,target="Scheduled",code=409)
        self.send("transition",k,target="Archived",code=409)
        self.send("transition",i,target="Review")
        self.send("transition",i,target="Approved",code=422)
        idea.update(checked=True,source="https://example.org",benefit="Practice",pitch="Test")
        self.send("idea",i,data=idea)
        self.send("transition",i,target="Approved")
        self.send("transition",i,target="Scheduled",code=422)
        idea.update(planned="2027-03-12")
        self.send("idea",i,data=idea)
        self.assertEqual(self.get()["rows"][1]["status"],"Review")
        self.send("idea",i,data=idea)
        for stage in ["Approved","Scheduled"]:
            self.send("transition",i,target=stage)
        for ref in ("", "test@example.org","a"):
            self.send("transition",i,target="Delivered",code=422,evidence=ref)
        self.send("transition",i,target="Delivered",evidence="2027-03-12 receipt 42")
        self.send("idea",i,data=dict(idea,attendance=25))
        self.send("transition",i,target="Archived")
        self.send("transition",i,target="Inbox")
        history = self.client.get(self.url+"?history="+i).json()["changes"]
        self.assertEqual(history[-1]["status"],"Inbox")
        self.assertEqual(history[0]["attendance"],25)
        self.assertEqual(history[1]["delivery_evidence"],"2027-03-12 receipt 42")
        self.assertEqual(history[0]["delivery_evidence"],"")
        with closing(self.core.db()) as conn:
            self.assertEqual(conn.execute("SELECT count(*) FROM checks WHERE tenant=7").fetchone()[0], self.v)

    def test_schedule(self):
        k = self.send("profile",data=self.profile)
        self.send("scan",k,code=409)
        self.send("transition",k,target="Active")
        now = datetime(2026,12,18,16,tzinfo=timezone.utc)
        with patch.dict(os.environ,SALUS_PROGRAM_WORKER="1"):
            pm.run_due(self.core,7,now.replace(hour=13),fixture)
            self.assertFalse(self.get()["runs"])
            for dt in [now,now,now.replace(day=19)]:
                pm.run_due(self.core,7,dt,fixture)
            self.assertEqual([r["count"] for r in self.get()["runs"]],[0,1])
            self.assertEqual(self.get()["runs"][0]["coverage"]["FTC"],"Failed")
            self.send("transition",k,target="Paused",code=409)
            self.v = self.get()["version"]
            self.send("transition",k,target="Paused")
            pm.run_due(self.core,7,now.replace(day=20),fixture)
            self.assertEqual(len(self.get()["runs"]),2)

    def test_atomic(self):
        with patch.object(self.core,"audit",side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.send("profile",data=self.profile)
        self.assertEqual(self.get()["version"],0)

    def test_subscription_pages_are_organization_specific(self):
        import json
        from salcapa_programs import preference_page
        a, b = "a"*24, "b"*24
        page = "https://example.org/preferences/one"
        second = "https://example.org/preferences/two"
        def check(mapping):
            with patch.dict(os.environ, SALUS_NEWSLETTER_PAGES=json.dumps(mapping)):
                self.assertIsNone(preference_page(7, a))
        with patch.dict(os.environ, SALUS_NEWSLETTER_PAGES=json.dumps({"7:"+a:page, "7:"+b:second})):
            self.assertEqual(preference_page(7, a),page)
            self.assertEqual(preference_page(7, b),second)
            self.assertIsNone(preference_page(8, a))
        check({"7:"+a:page, "7:"+b:page+"/"})
        check({"8:"+a:page})
        for url in [None, "http://example.org/preferences", page+"?subscriber=123",
                    page+"#secret", page+"/../two", "https://name@example.org/test",
                    "https://127.0.0.1/test", "javascript:alert(1)", page+"\n"]:
            check({"7:"+a:url})
        for text in ["{", "[]", '{"7:%s":"%s","7:%s":"%s"}' % (a,page,a,second)]:
            with patch.dict(os.environ, SALUS_NEWSLETTER_PAGES=text):
                self.assertIsNone(preference_page(7, a))

    def test_newsletter(self):
        from email import policy
        from email.parser import BytesParser
        import json
        k = self.send("profile",data=self.profile)
        settings = patch.dict(os.environ, SALUS_NEWSLETTER_PAGES="{}")
        settings.start()
        self.addCleanup(settings.stop)
        page = "https://example.org/preferences/chapter"
        configure = lambda value: os.environ.update(SALUS_NEWSLETTER_PAGES=json.dumps({"7:"+k:value}))
        data = dict(title="An exercise", owner="Editor", category="Newsletter", profile=k,
                    pitch="Try it", benefit="Practice", planned="2027-03-12", source="https://example.org",
                    issue=dict(masthead="Example", preheader="Try this", photo="https://example.org/photo.jpg",
                               origin="https://example.org",credit="Photo credit",
                               sections=[dict(heading="Example",body="<script>bad</script>",link="https://example.org/map")]))
        i = self.send("idea",data=data)
        def get(draft=True):
            return self.client.get(self.url+"/issue",params=dict(key=i,revision=self.v,draft=draft),
                                   headers={"sec-fetch-site":"same-origin","x-program-export":"1"})
        self.assertEqual(get().status_code,409)
        self.assertIn("&lt;script&gt;",get(False).text)
        self.send("transition",i,target="Review")
        self.send("idea",i,data=dict(data,checked=True))
        self.send("transition",i,target="Approved",code=409)
        self.assertIn("Preview only",get(False).text)
        configure(page)
        self.assertIn(page,get(False).text)
        self.send("transition",i,target="Approved")
        configure("https://example.org/preferences/different")
        self.assertEqual(get().status_code,409)
        self.send("transition",i,target="Scheduled",code=409)
        configure(page)
        self.send("transition",i,target="Scheduled")
        for site in ("cross-site","same-origin"):
            denied=self.client.get(self.url+"/issue",params=dict(key=i,revision=self.v,draft=True),
                                   headers={"sec-fetch-site":site})
            self.assertEqual(denied.status_code,403)
        r = get()
        self.assertEqual(r.status_code,200)
        msg=BytesParser(policy=policy.default).parsebytes(r.content)
        self.assertIsNone(msg["To"])
        self.assertEqual(msg["X-Unsent"],"1")
        for kind in ("plain","html"):
            content = msg.get_body((kind,)).get_content()
            self.assertIn("https://example.org/map",content)
            self.assertEqual(content.count(page),1)
            self.assertIn("Manage subscriptions",content)
        self.core.ctx["tenant_id"]=99
        self.assertEqual(get().status_code,404)

    def test_bcc_only(self):
        from email.message import EmailMessage
        from salcapa_newsletter import check_envelope
        msg=EmailMessage()
        check_envelope(msg)
        with self.assertRaises(ValueError):
            check_envelope(msg,handoff=False)
        msg["Bcc"]="list@example.org"
        check_envelope(msg,handoff=False)
        with self.assertRaises(ValueError):
            check_envelope(msg)
        for header in ("To","Cc","Resent-To","Resent-Cc"):
            msg[header]="visible@example.org"
            with self.assertRaises(ValueError):
                check_envelope(msg,handoff=False)
            del msg[header]

    def test_learning(self):
        profile=dict(key="sample",focus="planning, training",learn=True, sources=["Discovery"])
        rows={}
        for n in range(3):
            rows[str(n)] = dict(kind="idea",profile="sample",status="Delivered",response="Useful",
                 title=f"Planning {n}",category="Newsletter",highlight="Training and credentials",
                 revision=n,source=f"https://example.org/{n}")
        rows["other"]=dict(rows["0"],profile="different",revision=5,response="Needs work")
        rows["unknown"]=dict(rows["0"],revision=6,response="Unknown")
        rows["draft"]=dict(rows["0"],status="Inbox",revision=7)
        result=pm.lessons(profile,rows)
        self.assertEqual(result["count"],3)
        self.assertEqual(result["terms"],["planning"])
        self.assertEqual(result["section"],"Training and credentials")
        self.assertEqual(pm.lessons(dict(profile,learn=False),rows)["preferred"],"")
        batch,_=pm.scan(dict(profile,owner="Editor"),rows,fixture)
        item=next(iter(batch.values()))
        self.assertEqual(item["category"],"Newsletter")
        self.assertEqual(item["status"],"Inbox")
        rows["1"]["response"]="Needs work"
        self.assertEqual(pm.lessons(profile,rows)["preferred"],"")
        self.assertFalse(pm.lessons(profile,rows)["terms"])
