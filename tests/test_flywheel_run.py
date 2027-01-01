"""All identities, sites and releases below are fictional. No calls to live services."""
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
import salcapa_discovery as library
import salcapa_flywheel as manual
import salcapa_flywheel_run as run
try:
    from .test_discovery_manager import Example, HEADERS
except ImportError:
    from test_discovery_manager import Example, HEADERS


class Practice:
    def __init__(self):
        self.calls = []
        self.ready = True
        self.gates = set()
        self.fail = False

    def available(self,ctx,job):
        return self.ready

    def reserve(self,conn,ctx,job,phase):
        if "budget" in self.gates:
            raise run.WaitFor("budget")

    def execute(self,ctx,job,topic,current):
        assert current()
        step,phase = run.PHASES[job["index"]]
        self.calls.append((step,phase))
        assert "notes" not in topic and "notes" not in job
        if self.fail:
            raise TimeoutError
        if phase in self.gates:
            raise run.WaitFor(phase if phase in {"recording","themes"} else "clearance")
        if phase=="release":
            return dict(step=step,verified=True,version=manual.digest([step,job["topic"]]))
        if phase in {"prepare","compose","edit"}:
            return {"body":"Example draft", "fields":{"example":"test"},
                    "sources":["https://example.org/"],"not_for_display":"fixture-redacted"}
        return dict(artifact="fixture-redacted")


class TestCycle(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        os_env = {"SALUS_DISCOVERY_CAMPAIGN_ENABLED":"1","SALUS_FLYWHEEL_EDITORIAL":"1"}
        self.catalog = library.load_catalog()
        top = next(x for x in self.catalog.values() if x["organization"]=="salus")
        self.primary=top["key"]
        for org in ("salus","hftp","infragard"):
            row = deepcopy(top)
            row.update(key=self.primary if org=="salus" else org+"-example",organization=org)
            if org!="salus":
                row["content"]["title"] = org+" sample topic"
                row["board"]="https://www.salus.solutions/group/"+org+"-example/about"
            self.catalog[row["key"]]=row
            os_env["SALUS_FLY_5_7_"+org.upper()]="owner"
        self.enterContext(patch.dict(os.environ,os_env))
        self.enterContext(patch.object(library,"load_catalog",return_value=self.catalog))
        self.assignment = self.enterContext(patch.object(run, "internal_assignment"))
        self.enterContext(patch.object(manual,"internal_assignment"))
        self.core = Example(Path(t.name)/"cycle.db")
        self.core.protected_member_request=lambda request:False
        self.real = self.core.flywheel_producer
        self.core.flywheel_producer=self.sim=Practice()
        self.db=self.core.db()
        self.addCleanup(self.db.close)
        self.db.execute(manual.SCHEMA)
        self.db.execute("CREATE TABLE audit_log(tenant_id INTEGER, action TEXT, ts TEXT)")
        self.db.commit()
        self.client=TestClient(self.core.app,raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.org("salus")

    def org(self,org):
        self.q=dict(organization=org,key=(self.primary if org=="salus" else org+"-example"),revision=0,turn=1)
        self.tag=""

    def send(self,action,code=200,**more):
        options={**self.q,"action":action,"checkpoint":self.tag,**more}
        r=self.client.post(run.PATH,headers=HEADERS,json=options)
        self.assertEqual(r.status_code,code,r.text[:180])
        if code!=200:
            return
        self.assertIn("no-store",r.headers["cache-control"])
        self.assertNotIn("fixture-redacted",r.text)
        result=r.json()
        self.tag=result["checkpoint"]
        return result

    def test_all_three_cycles(self):
        for n,org in enumerate(("salus","hftp","infragard"),1):
            self.org(org)
            with self.subTest(org=org):
                self.assertEqual(self.send("read")["state"],"idle")
                self.assertEqual(self.send("start")["state"],"ready")
                for stage in run.PHASES:
                    tag=self.tag
                    result=self.send("continue")
                    self.assertNotEqual(self.tag,tag)
                    self.assertEqual(self.sim.calls[-1],stage)
                    self.assertEqual(self.send("continue",checkpoint=tag),result)
                self.assertEqual(result["finished"],list(run.STEPS))
                self.assertEqual(result["state"],"complete")
                self.assertEqual(self.send("start"),result)
                self.assertEqual(self.send("continue"),result)
                self.assertEqual(self.sim.calls,list(run.PHASES)*n)
                self.assertEqual(len(result["drafts"]),6)

    def test_fresh_page_and_topic_scope(self):
        r=self.client.get("/api/admin/discovery",headers=HEADERS)
        self.assertTrue(all(v["production"] for v in r.json()["topics"] if v.get("organization")))
        v=self.client.get("/api/admin/discovery/campaign?key="+self.primary+"&revision=0",headers=HEADERS)
        self.assertEqual(v.json()["production"],True)
        self.send("start",403,organization="hftp")
        self.send("start",403,key="not-found")
        self.send("start",409,turn=2)
        self.send("start",409,revision=1)
        self.send("start",422,topic="intruder")
        self.send("start",422,permission=True)
        self.send("start",422,private_notes="private")
        self.send("start",422,channel="other")
        self.send("start",422,revision=False)
        self.send("start",422,action_override="publish")
        self.send("continue",409)
        self.assertFalse(self.sim.calls)

    def test_access_and_disable(self):
        with patch.dict(os.environ,{"SALUS_FLY_5_7_SALUS":"editor"}):
            self.send("start",403)
        self.assertEqual(self.client.post(run.PATH,json={**self.q,"action":"start"}).status_code,403)
        with patch.dict(os.environ,{"SALUS_DISCOVERY_CAMPAIGN_ENABLED":"0"}):
            self.send("start",404)
        self.core.protected_member_request=lambda r:True
        self.send("start",403)
        self.core.protected_member_request=lambda r:False
        self.assignment.side_effect=PermissionError
        self.send("read",403)
        self.assertFalse(self.sim.calls)

    def test_manual_and_production_cannot_publish_twice(self):
        self.send("start")
        x=self.client.post(manual.PATH,headers=HEADERS,json={**self.q,"action":"run","step":"intro","field":"step"})
        self.assertEqual(x.status_code,409)
        self.org("infragard")
        key=json.dumps([5,"infragard","infragard-example",0,1,"intro","step","v"],separators=(",",":"))
        self.db.execute("INSERT INTO discovery_work VALUES(5,?,'draft','x','body','{}',7,NULL,'','test')",(key,))
        self.db.commit()
        self.assertEqual(self.send("start")["state"],"manual")
        self.assertFalse(self.sim.calls)

    def test_authority_revoked(self):
        original=self.send("start")
        os.environ["SALUS_FLY_5_7_SALUS"]="editor"
        self.send("continue",403)
        os.environ["SALUS_FLY_5_7_SALUS"]="owner"
        self.assertEqual(self.send("read"),original)
        self.catalog[self.primary]["content"]["title"]="A different subject"
        self.assertEqual(self.send("continue")["state"],"changed")
        self.assertFalse(self.sim.calls)

    def test_real_service_is_off_by_default(self):
        self.core.flywheel_producer=self.real
        self.assertEqual(self.send("start")["state"],"setup")
        self.assertEqual(self.send("read")["state"],"idle")
        self.assertEqual(self.db.execute("SELECT count(*) n FROM discovery_work").fetchone()["n"],0)

    def test_pause_and_resume_do_not_run_a_phase(self):
        start=self.send("start")
        self.assertEqual(self.send("start"),start)
        pause=self.send("pause")
        self.assertEqual(pause["state"],"paused")
        self.assertEqual(self.send("read"),pause)
        self.assertEqual(self.send("resume")["state"],"ready")
        self.sim.gates.add("budget")
        self.assertEqual(self.send("continue")["state"],"budget")
        self.assertFalse(self.sim.calls)
        self.sim.gates.clear()
        self.send("resume")
        self.send("continue")
        self.assertEqual(len(self.sim.calls),1)

    def test_two_real_interview_and_feedback_gates(self):
        self.sim.gates.update({"recording","themes"})
        self.send("start")
        for step,op in run.PHASES:
            result=self.send("continue")
            if op in {"recording","themes"}:
                self.assertEqual((result["state"],result["step"]),(op,step))
                self.assertEqual(self.send("read"),result)
                self.sim.gates.remove(op)
                self.send("resume")
                result=self.send("continue")
                self.sim.gates.add(op)
        self.assertEqual(result["state"],"complete")

    def test_failed_call_is_never_replayed(self):
        self.send("start")
        self.sim.fail=True
        held=self.send("continue")
        self.assertEqual(held["state"],"uncertain")
        self.sim.fail=False
        for action in ("continue","resume","start","pause"):
            self.assertEqual(self.send(action),held)
        self.assertEqual(len(self.sim.calls),1)

    def test_tampered_record_rejected(self):
        self.send("start")
        self.db.execute("UPDATE discovery_work SET state='complete'")
        self.db.commit()
        self.send("continue",409)
        self.assertFalse(self.sim.calls)

    def test_failed_audit_stays_idle(self):
        self.core.fail=True
        self.send("start",500)
        self.core.fail=False
        self.assertEqual(self.send("read")["state"],"idle")

    def test_does_not_treat_staging_as_delivery(self):
        j={"index":3,"receipts":{}}
        for receipt in ({"step":"intro","version":"0"*64,"verified":False},
                        {"step":"paper","version":"0"*64,"verified":True},
                        {"step":"intro","version":"queued","verified":True}):
            with self.assertRaises(run.HTTPException):
                run.step_forward(j,receipt)
            self.assertEqual(j,{"index":3,"receipts":{}})
