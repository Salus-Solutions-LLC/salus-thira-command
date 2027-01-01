"""Fictional topics only. Navigation never authorizes publication or advances a review."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.testclient import TestClient
import salcapa_discovery as d
try:
    from .test_discovery_manager import Example, HEADERS, PATH
except ImportError:
    from test_discovery_manager import Example, HEADERS, PATH


def apply(state, step, operation, **fields):
    return d.campaign_update(state, d.CampaignEdit(step=step, operation=operation, fields=fields))


def through(target):
    state = d.initial_review()
    while state["step"] != target:
        step = state["step"]
        values = {k: d.CAMPAIGN_OPTIONS.get(k, ["Public example " + k])[0]
                  for k in d.EDITORIAL_STEPS[step][2] if not k.endswith("_count")}
        state = apply(state, step, "advance", **values)
    return state


class TestStepNotes(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SALUS_FLYWHEEL_EDITORIAL":"1",
                                                 "SALUS_DISCOVERY_CAMPAIGN_ENABLED":"1"}))

    def test_prepare_any_later_step_does_not_advance(self):
        for i, key in enumerate(d.EDITORIAL_STEPS):
            state = through(key)
            for later in list(d.EDITORIAL_STEPS)[i+1:]:
                with self.subTest(active=key, later=later):
                    field = next(iter(d.EDITORIAL_STEPS[later][2]))
                    draft = apply(state, later, "prepare", **{field:"Private exercise note"})
                    self.assertEqual(draft["step"], key)
                    self.assertEqual(draft["notes"][later][field], "Private exercise note")
                    self.assertNotIn(later, state["notes"])
                    with self.assertRaises(HTTPException):
                        apply(draft, later, "advance")
                    with self.assertRaises(HTTPException):
                        apply(draft, later, "revise", **{field:"Example"})

    def test_previous_correction_reopens_and_rechecks(self):
        prior = through("after_action")
        original = json.dumps(prior, sort_keys=True)
        revised = apply(prior, "intro", "revise", signal="Corrected bulletin")
        self.assertEqual(revised["step"], "intro")
        self.assertEqual(json.dumps(prior, sort_keys=True), original)
        for key in ["interview", "panel"]:
            self.assertEqual(revised["notes"][key]["reviewed"], "")
            self.assertEqual(revised["notes"][key]["access"], prior["notes"][key]["access"])
        revised = apply(revised, "intro", "advance")
        with self.assertRaises(HTTPException):
            apply(revised, "interview", "advance")
        with self.assertRaises(HTTPException):
            apply(revised, "panel", "advance")
        with self.assertRaises(HTTPException):
            apply(prior, "intro", "prepare", signal="No correction authority")

    def test_invalid_fields_counts_and_approvals(self):
        for key, fields in [
            ("board", {"feedback":"x@example.test"}), ("board", {"permission":"Not this form"}),
            ("paper", {"counter":"x"*421}), ("panel", {"reviewed":d.CAMPAIGN_OPTIONS["reviewed"][0]}),
            ("interview", {"reviewed":"Forged"}), ("after_action", {"voluntary_count":"21/12"}),
            ("after_action", {"voluntary_count":"1/0"}), ("missing", {"wrong":"No"}),
            ("intro", {"signal":"No"}), ("board", {}), ("panel", {"experts":"  "})]:
            with self.subTest(step=key), self.assertRaises(HTTPException):
                apply(d.initial_review(), key, "prepare", **fields)
        state = apply(d.initial_review(), "after_action", "prepare", comprehension_count="3/7")
        self.assertEqual(state["outcome_counts"]["comprehension_count"], "3 / 7")
        self.assertNotIn("comprehension_count", state["notes"]["after_action"])

    def test_legacy_closed_and_parked_reviews(self):
        with patch.dict(os.environ, {"SALUS_FLYWHEEL_EDITORIAL":"0"}):
            earlier = d.initial_review()
        for state in [earlier, dict(d.initial_review(), parked="On hold"),
                      dict(through("after_action"), closed=True)]:
            for op in ("prepare", "revise"):
                with self.assertRaises(HTTPException):
                    apply(state, "paper", op, evidence="No")
        with self.assertRaises(HTTPException):
            d.campaign_update(d.initial_review(), d.CampaignEdit(
                operation="prepare", step="paper", fields={"thesis":"Test"}, reason="Wrong operation"))

    def test_private_persistence_identity_revision_and_audit(self):
        box = self.enterContext(tempfile.TemporaryDirectory())
        core = Example(Path(box)/"local.sqlite")
        client = self.enterContext(TestClient(core.app, raise_server_exceptions=False))
        first, other = client.get(PATH).json()["topics"][:2]
        key = first["key"]
        marker = "Fictional staff-only detail"
        query = lambda rev: dict(key=key, revision=rev)
        payload = dict(**query(0), action="campaign",
                       campaign=dict(step="board", operation="prepare", fields={"gaps":marker}))
        def read(rev):
            res = client.get(PATH+"/campaign", params=query(rev))
            self.assertIn("no-store", res.headers["cache-control"])
            return res.json()
        self.assertTrue(read(0)["stage_notes_enabled"])
        self.assertEqual(client.post(PATH, json=payload).status_code, 403)
        core.ctx["role"] = "Client Executive"
        self.assertEqual(client.post(PATH, headers=HEADERS, json=payload).status_code, 403)
        core.ctx["role"] = "System Administrator"
        core.fail = True
        self.assertEqual(client.post(PATH, headers=HEADERS, json=payload).status_code, 500)
        self.assertFalse(read(0)["review"]["notes"])
        core.fail = False
        self.assertEqual(client.post(PATH, headers=HEADERS, json=payload).status_code, 200)
        self.assertEqual(client.post(PATH, headers=HEADERS, json=payload).status_code, 409)
        self.assertEqual(read(1)["review"]["notes"]["board"]["gaps"],marker)
        self.assertEqual(read(1)["review"]["step"], "intro")
        for url, params in [(PATH, {}), (PATH, {"key":key}), (PATH+"/campaign", {"key":other["key"],"revision":0})]:
            self.assertNotIn(marker,client.get(url,params=params).text)
        fields = {k:"Fictional " + k for k in d.EDITORIAL_STEPS["intro"][2]}
        for rev, operation, answers in [(1, "advance",fields), (2,"revise",{"audience":"Updated"})]:
            data = dict(**query(rev),action="campaign",campaign=dict(step="intro",operation=operation,fields=answers))
            self.assertEqual(client.post(PATH, headers=HEADERS, json=data).status_code, 200)
        now = read(3)
        self.assertEqual(now["review"]["step"],"intro")
        self.assertEqual(now["prior"][0]["review"]["step"],"interview")
        self.assertEqual(now["review"]["notes"]["board"]["gaps"],marker)
        old = client.get(PATH,params={"key":key}).json()["history"]
        self.assertTrue(all(t["content"]==first["content"] for t in old))
        db = core.db()
        try:
            events = db.execute("SELECT action,detail FROM trial_log").fetchall()
            self.assertEqual([r[0] for r in events],["DISCOVERY_CAMPAIGN_PREPARE","DISCOVERY_CAMPAIGN_ADVANCE","DISCOVERY_CAMPAIGN_REVISE"])
            self.assertNotIn(marker,str([tuple(row) for row in events]))
        finally:
            db.close()
