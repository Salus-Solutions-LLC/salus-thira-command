"""Campaign review on fictional local records only. No external services."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

try:
    from .test_discovery_manager import Example, HEADERS, PATH, idea
except ImportError:
    from test_discovery_manager import Example, HEADERS, PATH, idea


FLAG = "SALUS_DISCOVERY_CAMPAIGN_ENABLED"


class CampaignGuardTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"SALUS_FLYWHEEL_EDITORIAL":"0"})
        self.env.start()
        self.addCleanup(self.env.stop)
        os.environ.pop(FLAG, None)
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.core = Example(Path(box.name) / "trial.db")
        self.client = TestClient(self.core.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.key = self.client.get(PATH).json()["topics"][0]["key"]

    def test_default_off_preserves_editorial_records_for_earlier_reader(self):
        payload = dict(key=self.key, revision=0, action="campaign",
                       campaign=dict(step="brief", operation="save", fields={"audience":"Trial"}))
        for value in (None, "", "0", "true", "yes", " 1"):
            if value is not None:
                os.environ[FLAG] = value
            with self.subTest(setting=value):
                self.assertEqual(set(self.client.get(PATH).json()), {"topics"})
                response = self.client.get(PATH + "/campaign", params={"key":self.key, "revision":0})
                self.assertEqual(response.status_code, 404)
                self.assertIn("no-store", response.headers["cache-control"])
                for action in ("campaign", "save"):
                    denied = self.client.post(PATH, json={**payload, "action":action}, headers=HEADERS)
                    self.assertEqual(denied.status_code, 404)
                    self.assertIn("no-store", denied.headers["cache-control"])
        # A normal edit still produces only the content and status fields read by v3.304.
        content = idea("Fictional editorial change")
        edit = self.client.post(PATH, json=dict(key=self.key, revision=0, action="save",
                                                content=content), headers=HEADERS)
        self.assertEqual(edit.status_code, 200)
        self.assertEqual(edit.json()["revision"], 1)
        conn = self.core.db()
        try:
            records = conn.execute("SELECT data_json FROM discovery_library_revisions").fetchall()
            self.assertEqual(len(records), 1)
            self.assertEqual(set(json.loads(records[0][0])), {"content", "status"})
            self.assertEqual([r[0] for r in conn.execute("SELECT action FROM trial_log")],
                             ["DISCOVERY_SAVE"])
        finally:
            conn.close()

    def test_cached_client_cannot_write_after_disablement(self):
        os.environ[FLAG] = "1"
        self.assertIs(self.client.get(PATH).json()["campaign_enabled"], True)
        query = {"key":self.key, "revision":0}
        self.assertEqual(self.client.get(PATH + "/campaign", params=query).status_code, 200)
        os.environ.pop(FLAG)
        payload = dict(**query, action="campaign",
                       campaign=dict(step="brief", operation="save", fields={"audience":"Trial"}))
        self.assertEqual(self.client.post(PATH, headers=HEADERS, json=payload).status_code, 404)
        self.assertEqual(self.client.post(PATH, json=payload).status_code, 403)
        self.assertEqual(self.client.get(PATH, params={"key":self.key}).json()["history"][0]["revision"], 0)
        self.core.ctx["role"] = "Client Executive"
        self.assertEqual(self.client.get(PATH + "/campaign", params=query).status_code, 403)
        self.assertEqual(self.client.post(PATH, headers=HEADERS, json=payload).status_code, 403)

    def test_disabled_stage_change_leaves_private_review_only_in_its_original_revision(self):
        draft = dict(key=self.key, revision=0, action="save", content=idea("Fictional draft"))
        self.assertEqual(self.client.post(PATH, headers=HEADERS, json=draft).status_code, 200)
        marker = "Private synthetic note"
        review = dict(key=self.key, revision=1, action="campaign",
                      campaign=dict(step="brief", operation="save", fields={"audience":marker}))
        with patch.dict(os.environ, {FLAG:"1"}):
            self.assertEqual(self.client.post(PATH, headers=HEADERS, json=review).status_code, 200)
        archive = dict(key=self.key, revision=2, action="archived")
        self.assertEqual(self.client.post(PATH, headers=HEADERS, json=archive).status_code, 200)
        for params in ({}, {"key":self.key}):
            self.assertNotIn(marker, self.client.get(PATH, params=params).text)
        conn = self.core.db()
        try:
            records = conn.execute("SELECT data_json FROM discovery_library_revisions ORDER BY revision").fetchall()
            self.assertEqual(len(records), 3)
            self.assertIn(marker, records[1][0])
            self.assertEqual(set(json.loads(records[2][0])), {"content", "status"})
        finally:
            conn.close()


class CampaignTests(unittest.TestCase):
    def setUp(self):
        enabled = patch.dict(os.environ, {FLAG:"1", "SALUS_FLYWHEEL_EDITORIAL":"0"})
        enabled.start()
        self.addCleanup(enabled.stop)
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.core = Example(Path(box.name) / "trial.db")
        self.client = TestClient(self.core.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.topic = self.client.get(PATH).json()["topics"][0]
        self.key, self.rev = self.topic["key"], 0

    def read(self, expected=200):
        r = self.client.get(PATH + "/campaign", params={"key": self.key, "revision": self.rev})
        self.assertEqual(r.status_code, expected, r.text[:160])
        if expected == 200:
            self.assertIn("no-store", r.headers["cache-control"])
            return r.json()

    def request(self, step, **edit):
        return dict(key=self.key, revision=self.rev, action="campaign",
                    campaign=dict(step=step, operation="advance", **edit))

    def send(self, payload, code=200):
        r = self.client.post(PATH, headers=HEADERS, json=payload)
        self.assertEqual(r.status_code, code, r.text[:200])
        if code == 200:
            self.assertEqual(r.json()["key"], self.key)
            self.assertEqual(r.json()["revision"], self.rev + 1)
            self.rev += 1

    def fields(self, step):
        data = self.read()
        self.assertEqual(data["review"]["step"], step)
        return {k: data["options"].get(k, ["Unmeasured" if k.endswith("_count") else "Fictional evidence for " + k])[0]
                for k in data["steps"][step][2]}

    def advance(self, step, **overrides):
        self.send(self.request(step, fields={**self.fields(step), **overrides}))

    def test_gate_evidence_and_optional_format(self):
        self.assertEqual(list(map(len, self.read()["views"].values())), [6, 7])
        self.advance("brief")
        fields = self.fields("conversation")
        for key in ["change", "interest", "value", "need", "distinct"]:
            self.send(self.request("conversation", fields={**fields, key: " "}), 422)
        self.send(self.request("conversation", fields={**fields, "confirmed": "Evidence incomplete"}), 422)
        self.advance("conversation")
        self.send(self.request("format", fields={"format": "two formats", "reason": "test"}), 422)
        self.advance("format", format="Podcast / expert interview")
        self.send(self.request("podcast", fields={**self.fields("podcast"), "reviewed": "Review incomplete"}), 422)
        self.advance("podcast")
        self.send(self.request("format"), 409)
        self.advance("perspectives")
        self.advance("research")
        self.advance("service")
        lesson = self.fields("lessons")
        for invalid in ("70 / 50", "5 / 0", "A person took the next step"):
            self.send(self.request("lessons", fields={**lesson, "voluntary_count": invalid}), 422)
        self.advance("lessons", outcome="Worse", comprehension_count="83/100", voluntary_count="039 / 206")
        bad = self.fields("next")
        bad.pop("need")
        self.send(self.request("next", fields=bad), 422)
        same = dict(self.fields("next"), question=self.topic["content"]["question"].upper())
        self.send(self.request("next", fields=same), 422)
        self.advance("next", question="What changed in the exercise?")
        review = self.read()["review"]
        self.assertTrue(review["closed"])
        self.assertEqual(review["notes"]["lessons"]["outcome"], "Worse")
        self.assertEqual(review["outcome_counts"], {"comprehension_count":"83 / 100", "voluntary_count":"39 / 206"})
        self.assertNotIn("comprehension_count", review["notes"]["lessons"])
        editorial = self.client.get(PATH, params={"key": self.key}).text
        self.assertNotIn("83 / 100", editorial)
        self.assertNotIn("39 / 206", editorial)
        self.assertEqual(review["notes"]["service"]["service"], "No service proposed")
        self.send(self.request("next"), 409)
        payload = self.request("next")
        payload["campaign"]["operation"] = "new_turn"
        self.send(payload)
        data = self.read()
        self.assertEqual(data["review"]["turn"], 2)
        self.assertEqual(data["review"]["question"], "What changed in the exercise?")
        self.assertFalse(data["review"]["notes"])
        self.assertEqual(data["prior"][0]["review"], review)

    def test_no_podcast_and_no_stage_bypass(self):
        self.send(self.request("service"), 409)
        self.advance("brief")
        self.advance("conversation")
        self.advance("format", format="No deep dive")
        self.assertEqual(self.read()["review"]["step"], "perspectives")
        self.send(self.request("podcast"), 409)
        self.send(self.request("perspectives", fields={"views": "Test", "service": "Consulting"}), 422)

    def test_private_progress_park_resume_and_fresh_connection(self):
        marker = "Unpublished trial observations"
        payload = self.request("brief", fields={"audience": marker})
        payload["campaign"]["operation"] = "park"
        self.send(payload, 422)
        payload["campaign"]["reason"] = "Waiting for evidence"
        self.send(payload)
        self.send(payload, 409)
        self.send(self.request("brief"), 409)
        with TestClient(Example(self.core.path).app) as another:
            private = another.get(PATH + "/campaign", params={"key": self.key, "revision": self.rev}).json()
            self.assertIn(marker, json.dumps(private["review"]))
            for params in ({}, {"key": self.key}):
                self.assertNotIn(marker, another.get(PATH, params=params).text)
            row = another.get(PATH).json()["topics"][0]
            self.assertEqual(row["content"], self.topic["content"])
            self.assertEqual(row["status"], self.topic["status"])
            self.assertEqual(len(another.get(PATH).json()["topics"]), 17)
        payload = self.request("brief")
        payload["campaign"]["operation"] = "resume"
        self.send(payload)
        self.assertFalse(self.read()["review"]["parked"])
        c = self.core.db()
        try:
            rows = c.execute("SELECT action,detail FROM trial_log").fetchall()
            self.assertEqual([r["action"] for r in rows], ["DISCOVERY_CAMPAIGN_PARK", "DISCOVERY_CAMPAIGN_RESUME"])
            self.assertNotIn(marker, str([tuple(r) for r in rows]))
        finally:
            c.close()

    def test_only_administrators_same_origin_same_tenant(self):
        self.advance("brief")
        for field, value in [("role", "Client Executive"), ("auth_mode", "prototype"),
                             ("clearance", "Standard"), ("tenant_id", 0)]:
            old = self.core.ctx[field]
            self.core.ctx[field] = value
            self.read(403)
            self.send(self.request("conversation"), 403)
            self.core.ctx[field] = old
        self.assertEqual(self.client.post(PATH, json=self.request("conversation")).status_code, 403)
        self.core.ctx["tenant_id"] = 6
        self.read(409)
        self.send(self.request("conversation"), 409)
        self.rev = 0
        self.assertFalse(self.read()["review"]["notes"])

    def test_source_change_invalidates_review_and_restore_cannot_reinstate(self):
        self.advance("brief")
        self.send(dict(action="save", key=self.key, revision=self.rev, content=idea("Revised public basis")))
        self.assertFalse(self.read()["review"]["notes"])
        self.assertEqual(self.read()["prior"][0]["review"]["step"], "conversation")
        self.send(dict(action="restore", key=self.key, revision=self.rev, previous=1))
        self.assertFalse(self.read()["review"]["notes"])
        self.send(dict(action="archived", key=self.key, revision=self.rev))
        self.send(self.request("brief"), 422)

    def test_incompatible_payloads_and_audit_rollback(self):
        fields = self.fields("brief")
        self.send(self.request("brief", fields={**fields, "strength": "user@example.invalid"}), 422)
        self.send(self.request("brief", fields={**fields, "check": "x" * 421}), 422)
        self.send({**self.request("brief", fields=fields), "content": idea("Wrong path")}, 422)
        self.send({**self.request("brief", fields=fields), "action": "save"}, 422)
        self.send({**self.request("brief", fields=fields), "key": ""}, 422)
        self.core.fail = True
        self.send(self.request("brief", fields=fields), 500)
        self.assertFalse(self.read()["review"]["notes"])

    def test_concurrent_saves_share_one_revision(self):
        payload = self.request("brief", fields={"audience": "Unfinished test"})
        payload["campaign"]["operation"] = "save"
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda _: self.client.post(PATH, headers=HEADERS, json=payload).status_code, [1, 2]))
        self.assertEqual(sorted(results), [200, 409])
        self.rev = 1
        self.assertEqual(self.read()["review"]["notes"]["brief"]["audience"], "Unfinished test")

    def test_empty_review_and_park_preserving_previous_work(self):
        payload = self.request("brief")
        payload["campaign"]["operation"] = "save"
        self.send(payload, 422)
        payload["campaign"]["fields"] = {"strength": "A tested fallback"}
        self.send(payload)
        park = self.request("brief", reason="Awaiting additional evidence")
        park["campaign"]["operation"] = "park"
        self.send(park)
        self.assertEqual(self.read()["review"]["notes"]["brief"]["strength"], "A tested fallback")


class CampaignNavigationTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Requires Node for the staff interface")
    def test_delayed_reads_never_replace_a_newer_view(self):
        # Drive the real navigation handler with deferred responses and a minimal DOM.
        script = r"""
const assert=require("node:assert/strict");
global.window=global;
global.currentView="discovery";
global.currentRole="System Administrator";
global.accessState={role:currentRole,auth_mode:"oidc",clearance:"Highly Sensitive"};
global.innerWidth=1024;
global.isProtectedMember=()=>false;
global.esc=s=>String(s);
const nodes={};
const node=id=>nodes[id]??={querySelector:node,querySelectorAll:()=>[],replaceChildren(){},focus(){},innerHTML:""};
global.document={getElementById:node,querySelector:node};
const topic={key:"sample",revision:1,status:"draft",
             content:{title:"Trial",category:"Example",resources:[]}};
const pending=[];
let capability;
global.api=async url=>url.endsWith("/discovery")?{topics:[topic],campaign_enabled:capability}:
    url.includes("/campaign?")?new Promise(resolve=>pending.push(resolve)):{history:[topic]};
const review={review:{step:"brief",turn:1,notes:{}},views:{staff:["Trial"]},
              steps:{brief:[0,0,{audience:"Decision"}]},options:{},prior:[]};
const click=dl=>node(".dlDesk").onclick({target:{closest:()=>({dataset:{dl}})}});
require("./static/discovery-manager.js");
(async()=>{
  for (capability of [undefined, false, "true", 1]) {
    await SalusDiscovery.open();
    assert(!node("content").innerHTML.includes('data-dl="campaign"'));
    assert(node("content").innerHTML.includes('data-dl="edit"'));
    const blocked=click("campaign");
    assert.equal(pending.length,0);
    await blocked;
    await click("edit");
    assert(!node("content").innerHTML.includes("fresh campaign review"));
  }
  capability=true;
  await SalusDiscovery.open();
  assert(node("content").innerHTML.includes('data-dl="campaign"'));
  for(const next of ["edit","history","pick:sample","campaign"]){
    const stale=click("campaign"),answer=pending.shift();
    const current=click(next);
    if(next==="campaign")pending.shift()(review);
    await current;
    if(next==="campaign")node("#dl-campaign").oninput();
    if(next==="edit")node("#dl-form").oninput({target:{type:"text"}});
    node("content").innerHTML="Preserve this view";
    answer(review);
    await stale;
    assert.equal(node("content").innerHTML,"Preserve this view",next);
    await SalusDiscovery.open();
  }
})().then(()=>{process.exitCode=0}).catch(e=>{console.error(e);process.exitCode=1});
process.exitCode=1; // A pending, unresolved navigation must not give a false pass.
"""
        subprocess.run(["node", "-e", script], cwd=Path(__file__).resolve().parents[1],
                       check=True, timeout=15)
