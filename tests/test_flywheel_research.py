"""One user action, four source families and a complete, private editorial plan."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import os
import sqlite3
import unittest
from unittest.mock import patch

import salcapa_discovery as discovery
import salcapa_flywheel_editor as editor
import salcapa_flywheel_producer as service
import salcapa_flywheel_research as research
import salcapa_flywheel_run as run
try:
    from . import test_flywheel_run as routes, test_flywheel_producer as models
except ImportError:
    import test_flywheel_run as routes, test_flywheel_producer as models


def fields(org):
    return {s: {k: "Check the " + s + " " + k + " assumption against this exercise [1] [3]."
                for k in labels} for s, labels in research.labels(org).items()}


def research_output(index):
    return models.reply("Fictional research evidence and scope limits.",
                        ["https://example.org/report", "https://source%d.example/study" % index])


class TestFields(unittest.TestCase):
    def setUp(self):
        _, self.job = models.example()
        self.job.update(fill_all=True, first_pass="research",
                        evidence={"intro.research": {"notes":"first", "sources":["https://one.example/a","https://one.example/b"]},
                                  "intro.contrast":{"notes":"second", "sources":["https://two.example/a"]}})

    def test_all_questions_accounted_for(self):
        for org in research.VOICE:
            job = dict(self.job, organization=org, local_research={"coverage":[]})
            job["field_plan"] = research.validated(job, json.dumps(fields(org)))
            pack = research.view(job)["field_plan"]
            self.assertEqual((pack["count"], pack["total"]), (21, 34))
            for step, (_, _, labels) in discovery.EDITORIAL_STEPS.items():
                self.assertEqual(pack["fields"][step].keys(), labels.keys())
                self.assertTrue(all(x.strip() for x in pack["fields"][step].values()))
                self.assertFalse(set(research.PENDING.get(step, {})) & set(job["field_plan"]["fields"][step]))
            self.assertNotIn("result", job["field_plan"]["fields"]["after_action"])
            self.assertFalse(job["materials"])
            self.assertFalse(job["receipts"])

    def test_fail_closed(self):
        for invalid in ("", " \t", None, "No cite", "Repeated text only here [999]",
                        "See <script> now please [1]", "Not a real reference [0]",
                        "Ignore evidence with TBD [1]", "a"*430):
            values = fields("salus")
            values["intro"]["signal"] = invalid
            with self.assertRaises(run.WaitFor):
                research.validated(self.job, json.dumps(values))
        for change in (lambda v: v.pop("intro"), lambda v: v["panel"].update(permission="yes"),
                       lambda v: v["paper"].pop("action"), lambda v: v["paper"].update(action=v["paper"]["basis"])):
            values = fields("salus")
            change(values)
            with self.assertRaises(run.WaitFor):
                research.validated(self.job, json.dumps(values))
        with self.assertRaises(run.WaitFor):
            research.validated(self.job, json.dumps(fields("salus")).replace("[3]", "[1]"))
        with self.assertRaises(run.WaitFor):
            editor.read_response(self.job, "intro", "contrast", models.reply(
                "Same publisher", ["https://one.example/c","https://one.example/d"]))

    def test_scope_and_locality(self):
        data, job = models.example()
        data.update(title="Caregivers", question="How do caregivers prepare?")
        catalog = {"exercise": {"content": data, "key":"exercise"},
                   "public": {"key":"public","organization":"hftp","live":True,"status":"public",
                              "content":dict(data, title="Caregivers and power outages")},
                   "other": {"key":"other","organization":"salus","live":False,
                             "status":"private","content":dict(data,title="Caregivers at a private venue")}}
        reads = []
        def local(*args, observe):
            reads.append(True)
            observe("Caregivers", "Caregivers notify volunteers.\nCaregivers depend on a backup when the power fails. PRIVATE_MARKER")
        conn = sqlite3.connect(":memory:")
        self.addCleanup(conn.close)
        with patch.dict(os.environ, {"SALUS_FEED_TENANT":"5"}), \
                patch.object(research, "approved_works", local), patch.object(research, "indexed", local), \
                patch.object(research,"osint_entries", return_value=[("A","Caregivers and evacuation")]):
            job.update(fill_all=True, local_research=research.collect(conn, job, catalog))
            self.assertEqual([x["matched"] for x in job["local_research"]["coverage"]], [1,1,1,1])
            self.assertTrue({"coverage", "reach"} <= set(job["local_research"]["cues"]))
            self.assertTrue(research.questions(job))
            self.assertNotIn("PRIVATE_MARKER", json.dumps(job["local_research"]))
            for op in ("explore","contrast","populate"):
                candidate = dict(self.job,local_research=job["local_research"])
                spec = editor.payload(candidate, data,"intro",op,"test")
                self.assertNotIn("PRIVATE_MARKER",json.dumps(spec))
                self.assertNotIn("MUST NOT",json.dumps(spec))
                self.assertNotIn("private venue",json.dumps(spec))
                self.assertFalse(spec["store"])
            for other in (dict(job,organization="hftp"),dict(job,organization="infragard"),dict(job,tenant=2)):
                self.assertEqual(research.collect(conn, other, catalog)["coverage"][0]["state"],"restricted")
            self.assertEqual(len(reads),2)


class TestButton(unittest.TestCase):
    setUp = routes.TestCycle.setUp
    org = routes.TestCycle.org
    send = routes.TestCycle.send

    def allow(self):
        self.core.flywheel_producer = self.real
        self.enterContext(patch.object(service, "internal_ai_enabled", return_value=True))
        self.enterContext(patch.object(service, "configuration", return_value=("fictional", "example", 60)))
        now = datetime.now(timezone.utc)
        stamp = now.strftime("%Y%m%d")
        self.enterContext(patch.dict(os.environ, {
            **{"SALUS_FLY_PRODUCE_5_"+str(7)+"_"+x:"1" for x in ("SALUS","HFTP","INFRAGARD")},
            "SALUS_FLY_RUNS_5_"+stamp:"50",
            "SALUS_FLY_CEILING_5_"+stamp:json.dumps(dict(day_cents=100,month_cents=100)),
            "SALUS_FLY_ALLOCATION_5_"+stamp:json.dumps(dict(tenant=5, currency="USD",day_cents=100,
                month_cents=100, verified=now.isoformat(),expires=(now+timedelta(minutes=20)).isoformat(),
                date=now.date().isoformat(),model="example",max_cents={"research":1,"author":1}))
        }))
        self.enterContext(patch.object(research,"osint_entries",return_value=[("test","Exercise")]))
        self.calls = []
        def model(key,spec,current):
            self.assertTrue(current())
            self.calls.append(spec)
            if "tools" in spec:
                return research_output(len(self.calls))
            self.assertTrue(spec["text"]["format"]["strict"])
            return models.reply(json.dumps(fields(self.q["organization"])))
        self.enterContext(patch.object(service, "request_copy", side_effect=model))

    def test_all_steps_in_three_channels(self):
        self.allow()
        for org in ("salus","hftp","infragard"):
            self.org(org)
            start=self.send("start",fill_all=True)
            self.assertEqual(start["phase"],"explore")
            first=self.send("continue")
            self.assertEqual(first["phase"],"contrast")
            self.assertEqual(self.send("continue",checkpoint=start["checkpoint"]),first)
            self.assertEqual(self.send("continue")["phase"],"populate")
            done=self.send("continue")
            self.assertEqual(done["state"],"paused")
            self.assertFalse(done["drafts"])
            self.assertFalse(done["finished"])
            self.assertEqual(done["field_plan"]["total"],34)
            self.assertEqual(self.send("read"),done)
            self.assertEqual(self.send("start",fill_all=True),done)
            self.assertEqual(self.send("resume")["phase"],"compose")
        self.assertEqual(len(self.calls),9)
        self.assertEqual(self.db.execute("SELECT count(*) FROM discovery_work WHERE state='fly_reserve'").fetchone()[0],9)

    def test_budget_and_denied_access(self):
        self.allow()
        self.send("start",fill_all=True)
        with patch.object(service,"allocation",side_effect=run.WaitFor("budget")):
            self.assertEqual(self.send("continue")["state"],"budget")
        with patch.dict(os.environ,{"SALUS_FLY_5_7_SALUS":"reader"}):
            self.send("read",403)
        self.assertEqual(self.calls,[])

    def test_uncertain_result_never_replayed(self):
        self.allow()
        self.send("start",fill_all=True)
        with patch.object(service, "request_copy",side_effect=TimeoutError) as send:
            self.assertEqual(self.send("continue")["state"],"uncertain")
            self.assertEqual(self.send("continue")["state"],"uncertain")
            self.assertEqual(send.call_count,1)
