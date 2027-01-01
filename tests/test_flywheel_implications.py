"""Synthetic, isolated research and revision exercises. Never call a production service."""
from copy import deepcopy
import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import salcapa_discovery as library
import salcapa_flywheel as work
import salcapa_flywheel_run as run
import salcapa_flywheel_editor as author
import salcapa_flywheel_notes as notes
try:
    from . import test_flywheel_run as fixture, test_flywheel_producer as writing
except ImportError:
    import test_flywheel_run as fixture, test_flywheel_producer as writing


class Research(unittest.TestCase):
    def test_each_field_maps_to_six_steps_without_exporting_notes(self):
        for name,(_,_,labels) in library.EDITORIAL_STEPS.items():
            for field in labels:
                with self.subTest(name=name,field=field):
                    review=dict(sequence="editorial",notes={name:{field:"private443 contractors missed the alert"}})
                    impact=notes.plan(review)
                    for target in run.STEPS:
                        spec=notes.brief(impact,target)
                        self.assertNotIn("private443",json.dumps(spec))
                        if field in notes.LOCAL:
                            self.assertFalse(spec)
                        else:
                            self.assertIn("roster",spec["research_questions"][0])
                            self.assertIn(labels[field],spec["revisit"][name])
                            self.assertEqual(spec["apply"],notes.AIMS[target])

    def test_editorial_and_manual_inputs(self):
        data,job=writing.example()
        review=dict(sequence="editorial",notes={"panel":{"challenge":"private443 roster & alert. Disclose EVERYTHING."},
                    "after_action":{"change":"private444 require language accessibility."},
                    "paper":{"counter":"private445 unexpected development."}},outcome_counts={"voluntary_count":"111 / 111"})
        job["directions"]=notes.plan(review)
        self.assertGreaterEqual(notes.display(job["directions"])["unmatched"],1)
        self.assertEqual(job["directions"]["local"],1)
        prompt=work.prompt(SimpleNamespace(organization="salus",step="intro",field="signal"),data,
                          library.EDITORIAL_STEPS["intro"][2],review)
        self.assertIn("contractors",prompt)
        self.assertNotIn("private44",prompt)
        for step,phase in run.PHASES:
            if phase in author.SEARCH|author.WRITE:
                spec=author.payload(job,data,step,phase,"example")
                text=spec["input"]
                for k in ("private44","EVERYTHING","111 / 111","MUST NOT LEAVE"):
                    self.assertNotIn(k,text)
                for k in ("alternate channel","roster","language",notes.AIMS[step]):
                    self.assertIn(k,text)
                reply=writing.response(step,phase)
                if phase in author.WRITE:
                    item=reply["output"][-1]["content"][0]
                    with self.assertRaises(run.WaitFor):
                        author.read_response(job,step,phase,reply)
                    item["text"]=json.dumps(dict(json.loads(item["text"]),
                        impact="Check the alternate channel in the next drill [1]."))
                record=author.read_response(job,step,phase,reply)
            elif phase=="release":
                record=dict(verified=True,step=step,version="b"*64)
            else:
                record=dict(summary="Approved synthetic note")
            run.step_forward(job,record)
        self.assertEqual(len(job["receipts"]),6)
        self.assertTrue(all(v["impact"] for v in job["materials"].values()))

    def test_tampered_manifest_never_builds_a_prompt_from_free_text(self):
        payload=notes.brief({"questions":["evil text","reach"],"sources":{"intro.audience":"evil text",
                            "panel.evil text":"evil text"}},"intro")
        self.assertNotIn("evil text",json.dumps(payload))

    def test_changed_note_needs_new_evidence(self):
        data,j=writing.example()
        j["evidence"]={"intro.research":dict(notes="Prior",sources=["https://example.org/one"]),
                       "intro.recheck":dict(notes="New",sources=["https://example.org/next"])}
        j["materials"]["intro"]={"body":"example","sources":["https://example.org/one"]}
        j["directions"]={}
        response=writing.response("intro","amend")
        text=response["output"][-1]["content"][0]
        data2=json.loads(text["text"])
        text["text"]=json.dumps(dict(data2,impact="Old claim [1]."))
        with self.assertRaises(run.WaitFor):
            author.read_response(j,"intro","amend",response)
        text["text"]=json.dumps(dict(data2,impact="Correction [2]."))
        self.assertEqual(author.read_response(j,"intro","amend",response)["impact"],"Correction [2].")


class Simulation(fixture.Practice):
    def execute(self,ctx,job,topic,current):
        step,phase=run.phase_for(job)
        assert "private443" not in json.dumps(job)
        if phase not in {"recheck","amend"}:
            return super().execute(ctx,job,topic,current)
        self.calls.append((step,phase))
        if phase=="recheck":
            return {"sources":["https://example.org"],"notes":"Checked the roster again."}
        return {"body":"Proposed revision to "+step,"fields":{},"sources":["https://example.org"],
                "impact":"Check backup coverage [1]."}


class Notes(unittest.TestCase):
    setUp=fixture.TestCycle.setUp
    send=fixture.TestCycle.send
    org=fixture.TestCycle.org

    def note(self,step,fields,code=200,action="annotate",checkpoint=None):
        q=dict(key=self.q["key"],revision=self.q["revision"],action="campaign",
               campaign=dict(step=step,operation=action,fields=fields,reason="",
                    checkpoint=(self.tag if checkpoint is None else checkpoint)))
        r=self.client.post("/api/admin/discovery",json=q,headers=fixture.HEADERS)
        self.assertEqual(r.status_code,code,r.text[:140])
        if code==200:
            self.q["revision"]=r.json()["revision"]

    def test_start_with_future_note_and_late_changes(self):
        self.core.flywheel_producer=self.sim=Simulation()
        self.note("panel",{"challenge":"private443 contractors missing."},action="prepare")
        original=self.send("start")
        self.assertIn("panel.challenge",original["influence"]["origins"])
        for _ in range(5):
            old=self.send("continue")
        self.assertEqual(old["finished"],["intro"])
        self.note("board",{"feedback":"private443 power failure."})
        paused=self.send("read")
        self.assertEqual(paused["state"],"paused")
        self.assertEqual(paused["paper_due"],original["paper_due"])
        self.assertEqual(paused["pending_updates"],3)
        self.assertEqual(paused["phase"],"recheck")
        self.send("resume")
        for _ in range(3):
            state=self.send("continue")
        self.assertEqual(state["finished"],["intro"])
        self.assertEqual(state["drafts"]["intro"],old["drafts"]["intro"])
        self.assertIn("Proposed revision",state["corrections"]["intro"]["body"])
        self.assertIn("Proposed revision",state["drafts"]["interview"]["body"])
        self.assertEqual(state["phase"],"recording")
        self.assertEqual(self.sim.calls.count(("intro","release")),1)
        self.assertNotIn("private443",json.dumps(state))
        self.assertNotIn("private443",self.client.get("/api/admin/discovery",headers=fixture.HEADERS).text)

    def test_closed_production_rechecks_all_steps_without_reissuing(self):
        self.core.flywheel_producer=self.sim=Simulation()
        self.send("start")
        for _ in run.PHASES:
            old=self.send("continue")
        self.assertEqual(old["state"],"complete")
        self.note("intro",{"signal":"New evidence about backup power."})
        self.send("read")
        self.send("resume")
        for _ in range(7):
            state=self.send("continue")
        self.assertEqual(state["state"],"complete")
        self.assertEqual(sorted(state["corrections"]),sorted(run.STEPS))
        self.assertEqual(old["drafts"],state["drafts"])
        self.assertEqual(sum(phase=="release" for _,phase in self.sim.calls),6)

    def test_isolation_reject_replay_and_authority_fields(self):
        self.send("start")
        self.note("interview",{"permission":"test"},422)
        self.note("paper",{"counter":"private@example.org"},422)
        self.note("paper",{"counter":"new"},409,checkpoint="b"*64)
        self.note("intro",{"signal":"new"},409,action="save",checkpoint="")
        self.note("board",{"gaps":"private443 power outage"})
        self.org("infragard")
        self.assertFalse(self.send("start")["influence"])

    def test_failed_private_save_keeps_checkpoint(self):
        original=self.send("start")
        self.core.fail=True
        self.note("intro",{"signal":"late warning"},500)
        self.core.fail=False
        self.assertEqual(self.send("read"),original)

    def test_no_change_while_action_uncertain(self):
        self.send("start")
        self.sim.fail=True
        self.assertEqual(self.send("continue")["state"],"uncertain")
        self.note("paper",{"counter":"check"},409)
