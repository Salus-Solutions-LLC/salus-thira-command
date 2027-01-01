import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
from salcapa_subscriptions import library_button, Preferences, VerifiedMailbox, create_portal


class SubscriptionTests(TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.db = str(Path(folder) / "test.sqlite")
        self.scope = "5:" + "a"*24
        self.other = "5:" + "b"*24
        self.address = "fictional@example.test"
        self.account = "synthetic_person"
        self.time = 1000
        self.links = []
        self.provider = VerifiedMailbox(self.db, lambda *args:True, self.issue, lambda:self.time)
        self.store = Preferences(self.db, self.scope, {"water":"Water", "air":"Air"})
        self.origin = "https://example.test"
        self.path = "/preferences/a"
        self.entry = self.origin + self.path
        self.enterContext(patch.dict(os.environ, {"SALUS_NEWSLETTER_PAGES":json.dumps({self.scope:self.entry})}))
        self.app = create_portal(self.store, "Sample", self.entry, self.origin+"/apply", self.origin+"/help", self.provider)
        self.client = self.enterContext(TestClient(self.app, base_url=self.origin, headers={"Origin": self.origin}))
        self.data = dict(revision=0, kinds=["news","alerts","materials"], topics=["water"], frequency="daily")

    def issue(self, scope, email, link):
        self.links.append(link)
        return self.account

    def token(self):
        self.assertEqual(self.post("link",dict(email=self.address)).json(), {"requested":True})
        return self.links[-1].split("#")[-1]

    def post(self, action, data, **kw):
        return self.client.post(self.path+"/"+action, json=data, **kw)

    def login(self):
        resp = self.post("verify",dict(token=self.token()))
        self.assertEqual(resp.status_code,200)
        self.client.headers["X-Library-Proof"] = resp.json()["proof"]
        return resp.json()

    def test_public_page(self):
        r = self.client.get(self.path)
        self.assertEqual(r.status_code,200)
        self.assertIn("no-store",r.headers["Cache-Control"])
        self.assertIn("frame-ancestors 'none'",r.headers["Content-Security-Policy"])
        self.assertIn("One request covers all topics.",r.text)
        self.assertIn("Request access to all topics",r.text)
        self.assertNotRegex(r.text, r"all [0-9]+ (?:boards|topics)")
        self.assertIn("Contact us for help",r.text)
        self.assertNotIn("reader@example.test",r.text)
        self.assertNotIn("__CONFIG__",r.text)
        self.assertEqual(self.post("save",self.data).status_code,403)
        self.assertEqual(self.post("link",dict(email=self.address),headers={"Origin":"https://elsewhere.test"}).status_code,403)
        self.assertEqual(self.links,[])

    def test_proof(self):
        token = self.token()
        self.assertEqual(self.provider.redeem_once(self.other,token),(None,None))
        self.assertEqual(self.post("verify",dict(token=token)).json()["kinds"],[])
        self.assertEqual(self.post("verify",dict(token=token)).status_code,403)
        self.assertNotIn(token.encode(),Path(self.db).read_bytes())
        self.assertNotIn(self.address.encode(),Path(self.db).read_bytes())
        token = self.token()
        self.time += 901
        self.assertEqual(self.post("verify",dict(token=token)).status_code,403)

    def test_expired_and_replaced_sessions(self):
        old = self.login()["proof"]
        self.login()
        self.assertEqual(self.post("save",self.data,headers={"X-Library-Proof":old}).status_code,403)
        self.time += 901
        self.assertEqual(self.post("save",self.data).status_code,403)

    def test_save_and_isolation(self):
        self.login()
        self.assertEqual(self.post("save",dict(**self.data, email=self.address)).status_code,422)
        self.assertEqual(self.post("save",{**self.data,"topics":["other"]}).status_code,422)
        self.assertEqual(self.post("save",self.data).json()["revision"],1)
        self.assertEqual(self.post("save",self.data).status_code,409)
        self.assertEqual(self.login()["topics"],["water"])
        self.assertEqual(Preferences(self.db,self.other,{}).change(self.account).kinds,[])
        self.assertEqual(self.store.change("fictional_other").kinds,[])

    def test_overlap_pause_and_opt_out(self):
        def claim(item, kinds, interval="immediate", allowed=True, approved=True, topic="water"):
            return self.store.claim(self.account,item,kinds,[topic],interval,approved=approved,
                                    sender_allows=lambda *a:allowed)
        self.assertFalse(claim("item",["news"]))
        self.login()
        self.post("save",self.data)
        self.assertFalse(claim("item",["news"],allowed=False))
        self.assertFalse(claim("item",["news"],approved=False))
        self.assertFalse(claim("item",["alerts"],topic="air"))
        self.assertTrue(claim("item",["news","alerts"]))
        self.assertFalse(claim("item",["materials"],"daily"))
        self.assertFalse(claim("new",["materials"]))
        self.assertTrue(claim("new",["materials"],"daily"))
        self.post("save",{**self.data,"paused":True,"revision":1})
        self.assertFalse(claim("again",["news"]))
        self.post("save",dict(revision=2,kinds=["newsletter"]))
        self.assertTrue(claim("edition",["newsletter"],"weekly"))
        self.assertFalse(claim("again",["news"]))
        self.post("save",dict(revision=3,kinds=[]))
        self.assertFalse(claim("next",["newsletter"],"weekly"))
        self.assertEqual(self.login()["kinds"],[])

    def test_hide_suppression(self):
        self.provider.allow = lambda *args:False
        self.assertEqual(self.post("link",dict(email=self.address)).json(), {"requested":True})
        self.assertEqual(self.links,[])

    def test_unconfigured(self):
        with self.assertRaises(ValueError):
            create_portal(self.store,"Example",self.origin+"/other",None,self.origin+"/help",self.provider)

    def test_wix_button(self):
        html = "link(bar,'Request access to all topics','/group/discovery-library-all-topics/about')\nfunction show(){}"
        self.assertEqual(library_button(html, {}), html)
        page = library_button(html, {"Salus":self.entry})
        self.assertIn("name+' email preferences'", page)
        self.assertEqual(page.count("Request access to all topics"), 1)
        self.assertIn("setAccess(org.selectedIndex?org.value:'')", page)
        self.assertNotIn("accessLink.hidden", page)
        with self.assertRaises(ValueError):
            library_button(page, {"Salus":self.entry})
        with self.assertRaises(ValueError):
            library_button(html, {"HFTP":self.entry+"/", "Salus":self.entry})
        self.assertIn(self.entry, page)
        self.assertIn("Choose an organization to manage its email updates.", page)
        with self.assertRaises(ValueError):
            library_button(html, {"Salus":None})
        for cfg in [{"Salus":self.entry+"?token=example"}, {"Salus":self.entry,"HFTP":self.entry}]:
            with self.assertRaises(ValueError):
                library_button(html, cfg)
