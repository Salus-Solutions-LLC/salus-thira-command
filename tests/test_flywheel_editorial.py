"""A single six-stage cycle with two independent podcast reviews."""
import os
from unittest import TestCase
from unittest.mock import patch

from fastapi import HTTPException
import salcapa_discovery as d


class TestEditorial(TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SALUS_FLYWHEEL_EDITORIAL":"1"}))

    def advance(self, state, **override):
        step=state["step"]
        fields={k:d.CAMPAIGN_OPTIONS[k][0] if k in d.CAMPAIGN_OPTIONS else "Fictional "+k
                for k in d.EDITORIAL_STEPS[step][2] if k not in d.CAMPAIGN_AGGREGATE_COUNTS}
        return d.campaign_update(state,d.CampaignEdit(step=step,operation="advance",fields={**fields,**override}))

    def test_new_cycle_defaults_to_six_without_rewriting_open_reviews(self):
        with patch.dict(os.environ, {"SALUS_FLYWHEEL_EDITORIAL":"0"}):
            earlier=d.initial_review()
        with patch.dict(os.environ):
            os.environ.pop("SALUS_FLYWHEEL_EDITORIAL",None)
            self.assertEqual(list(d.review_steps(d.initial_review())),
                             ["intro","interview","paper","board","panel","after_action"])
            self.assertEqual(earlier["step"],"brief")
            self.assertIs(d.review_steps(earlier),d.CAMPAIGN_STEPS)
            updated=d.campaign_update(earlier,d.CampaignEdit(
                step="brief",operation="save",fields={"audience":"Fictional team"}))
            self.assertEqual(updated["step"],"brief")
            self.assertEqual(updated["notes"]["brief"]["audience"],"Fictional team")

    def test_cycle(self):
        s=d.initial_review(question="How can we prepare?")
        for step in ["intro","interview","paper","board","panel","after_action"]:
            self.assertEqual(s["step"],step)
            if step in ("interview","panel"):
                for missing in ("permission","access","reviewed"):
                    with self.assertRaises(HTTPException):
                        self.advance(s,**{missing:""})
                with self.assertRaises(HTTPException):
                    self.advance(s,reviewed="Review incomplete")
            if step=="after_action":
                with self.assertRaises(HTTPException):
                    self.advance(s,question=s["question"])
                s=self.advance(s,comprehension_count="5 / 9",question="Which backup worked?")
            else:
                s=self.advance(s)
        self.assertTrue(s["closed"])
        self.assertEqual(s["outcome_counts"]["comprehension_count"],"5 / 9")
        nxt=d.campaign_update(s,d.CampaignEdit(step="after_action",operation="new_turn"))
        self.assertEqual((nxt["question"],nxt["step"],nxt["turn"]),("Which backup worked?","intro",2))
        self.assertEqual(nxt["notes"],{})

    def test_no_skip(self):
        with self.assertRaises(HTTPException):
            d.campaign_update(d.initial_review(),d.CampaignEdit(step="panel",operation="advance"))

    def test_prior_work(self):
        with patch.dict(os.environ,{"SALUS_FLYWHEEL_EDITORIAL":"0"}):
            old=d.initial_review()
        saved=d.campaign_update(old,d.CampaignEdit(step="brief",operation="save",fields={"audience":"Example"}))
        self.assertEqual(saved["step"],"brief")
        self.assertEqual(saved["notes"]["brief"]["audience"],"Example")
        self.assertEqual(d.initial_review()["step"],"intro")
