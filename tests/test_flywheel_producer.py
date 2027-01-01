"""Source, privacy, quota, retry and approval boundaries. Uses only fictional content."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import os
import sqlite3
import unittest
from unittest.mock import patch

from salcapa_flywheel import SCHEMA,digest
import salcapa_flywheel_editor as author
import salcapa_flywheel_producer as charges
import salcapa_flywheel_run as engine


def example():
    data=dict(title="Shift change exercise",summary="Fictional venue",category="Exercise",
              question="Who acknowledges the alert?",private="MUST NOT LEAVE THE SERVICE")
    job=dict(tenant=5,organization="salus",owner=7,source=digest(data),topic="exercise",turn=1,revision=0,
             index=0,state="ready",serial=1,reserves={},materials={},receipts={},evidence={},recording={},
             cut={},themes={},notes="MUST NOT LEAVE THE SERVICE",created=datetime.now(timezone.utc).isoformat())
    return data,job


def reply(body,urls=()):
    message={"type":"message","role":"assistant","content":[{"type":"output_text","text":body,
        "annotations":[{"type":"url_citation","url":u} for u in urls]}]}
    search=[{"type":"web_search_call","status":"completed"}] if urls else []
    return {"status":"completed","output":[*search,message]}


def response(step,phase):
    if phase in author.SEARCH:
        other="another" if phase=="challenge" else "prior"
        return reply("Fictional finding, limitations and verification approach.",
                     ["https://standards.example/first","https://"+other+".example/next"])
    value={"body":("An illustrative choice with limitations. "*80)+"[1] [2]"+(" [3]" if step=="paper" else ""),
           "fields":{k:"Working text" for k in author.FIELDS[step]}}
    return reply(json.dumps(value))


class TestContent(unittest.TestCase):
    def test_all_editorial_inputs_and_outputs(self):
        data,j=example()
        counts=[0,0,0]
        for step,phase in engine.PHASES:
            if phase in author.SEARCH|author.WRITE:
                spec=author.payload(j,data,step,phase,"fixture")
                self.assertFalse(spec["store"])
                self.assertNotIn("MUST NOT LEAVE",json.dumps(spec))
                self.assertNotIn("private credential",json.dumps(spec))
                if phase in author.SEARCH:
                    counts[0]+=1
                    self.assertEqual(spec["tool_choice"],"required")
                    self.assertEqual(spec["max_tool_calls"],2)
                    self.assertNotIn("Screened expert summary",spec["input"])
                    self.assertNotIn("Themes approved for reuse",spec["input"])
                else:
                    counts[1]+=1
                    self.assertNotIn("tools",spec)
                    schema=spec["text"]["format"]["schema"]
                    self.assertEqual(set(schema["properties"]["fields"]["required"]),set(author.FIELDS[step]))
                    self.assertFalse(set(author.FIELDS[step]) &
                                     {"permission","reviewed","access","voluntary_count","reuse","findings"})
                    if step=="after_action":
                        self.assertIn("Screened panel summary",spec["input"])
                        self.assertIn("Themes approved for reuse",spec["input"])
                result=author.read_response(j,step,phase,response(step,phase))
            elif phase=="release":
                counts[2]+=1
                result=dict(step=step,version="b"*64,verified=True)
            elif phase=="recording":
                result={"summary":"Screened "+("expert" if step=="interview" else "panel")+" summary",
                        "private":"private credential"}
            elif phase=="themes":
                result={"summary":"Themes approved for reuse","private":"private credential"}
            else:
                result={"edited":"demo"}
            engine.step_forward(j,result)
        self.assertEqual(counts,[3,10,6])
        self.assertEqual(j["state"],"complete")

    def test_research_requires_actual_search_and_independent_challenge(self):
        data,j=example()
        good=response("intro","research")
        for bad in [reply("claims with no tool activity"),dict(good,status="incomplete"),
                    reply("notes",["https://a.example/","file:///C:/test"]),
                    reply("notes",["https://a.example/","https://a.example/"])]:
            with self.assertRaises(engine.WaitFor):
                author.read_response(j,"intro","research",bad)
        j["evidence"]["paper.research"]=author.read_response(j,"paper","research",good)
        with self.assertRaises(engine.WaitFor):
            author.read_response(j,"paper","challenge",good)

    def test_no_local_or_credential_urls(self):
        for raw in ["https://a:pass@a.example/","https://127.0.0.1:80/","http://a.example/",
                    "https://localhost/","javascript:invalid","https://a.example:9000/","https://[::1]/",
                    "https://host.internal/","https://a.example/a b","https://a.example\\@b.example"]:
            self.assertEqual(author.source_url(raw),"")

    def test_missing_reference_or_hidden_approval_rejected(self):
        data,j=example()
        j["evidence"]["intro.research"]=author.read_response(j,"intro","research",response("intro","research"))
        fields={k:"text" for k in author.FIELDS["intro"]}
        for result in [dict(body="No reference",fields=fields),dict(body="Unknown [9]",fields=fields),
                dict(body="Read [1]",fields=dict(fields,permission=True)),
                dict(body="<a>test</a> [1]",fields=fields),dict(body="Text [1]",fields={}),
                dict(body="Test [1]",fields=dict(fields,signal="a"*421))]:
            with self.assertRaises(engine.WaitFor):
                author.read_response(j,"intro","compose",reply(json.dumps(result)))

    def test_http_request_has_no_history_or_redirects(self):
        with patch.object(author.httpx,"Client") as client:
            with self.assertRaises(engine.WaitFor):
                author.request_copy("mock",{},lambda:False)
            client.assert_not_called()
            spec=author.payload(example()[1],example()[0],"intro","research","mock")
            author.request_copy("mock",spec,lambda:True)
            self.assertFalse(client.call_args.kwargs["follow_redirects"])
            self.assertFalse(client.call_args.kwargs["trust_env"])
            send=client.return_value.__enter__.return_value.post
            send.assert_called_once()
            self.assertEqual(send.call_args.args[0],"https://api.openai.com/v1/responses")
            self.assertFalse(send.call_args.kwargs["json"]["store"])


class TestSpending(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2027,1,1,10,30,tzinfo=timezone.utc)
        self.settings=("mock","fixture",10)
        self.ctx=dict(tenant_id=5,user_id=7)
        self.db=sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.row_factory=sqlite3.Row
        self.db.execute(SCHEMA)
        self.db.execute("CREATE TABLE audit_log(tenant_id INTEGER,action TEXT,ts TEXT)")
        self.data,self.job=example()
        self.config={"verified":(self.now-timedelta(minutes=5)).isoformat(),
          "expires":(self.now+timedelta(minutes=15)).isoformat(),"model":"fixture","tenant":5,
          "date":"2027-01-01","currency":"USD","day_cents":7,"month_cents":80,
          "max_cents":{"research":4,"author":3,"video":5,"delivery":1}}
        self.key="SALUS_FLY_ALLOCATION_5_20270101"
        self.enterContext(patch.dict(os.environ,{self.key:json.dumps(self.config),
            "SALUS_FLY_CEILING_5_20270101":json.dumps({"day_cents":7,"month_cents":80}),
            "SALUS_FLY_RUNS_5_20270101":"8","SALUS_FLY_PRODUCE_5_7_SALUS":"1","SALUS_FLY_5_7_SALUS":"owner"}))

    def reserve(self,kind="research"):
        charges.spend(self.db,self.ctx,self.job,kind,self.settings,self.now)
        self.job["serial"]+=1

    def test_day_limit_all_organizations_and_replays(self):
        self.reserve()
        self.job["organization"]="hftp"
        with self.assertRaises(engine.WaitFor):
            self.reserve()
        self.reserve("author")
        with self.assertRaises(engine.WaitFor):
            self.reserve("delivery")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM discovery_work").fetchone()[0],2)

    def test_missing_stale_wrong_or_high(self):
        for change in [{"max_cents":{}},{"model":"other"},{"day_cents":0},{"day_cents":1001},{"tenant":6},
                       {"month_cents":10001},{"currency":"EUR"},{"expires":self.now.isoformat()},
                       {"verified":"2026-12-31T10:30:00+00:00"},{"max_cents":{"research":True}}]:
            os.environ[self.key]=json.dumps({**self.config,**change})
            with self.assertRaises(engine.WaitFor):
                self.reserve()
        del os.environ[self.key]
        with self.assertRaises(engine.WaitFor):
            self.reserve()

    def test_spending_allowance_never_raises_the_approved_limit(self):
        key="SALUS_FLY_CEILING_5_20270101"
        for cap in [{},{"day_cents":6,"month_cents":80},{"day_cents":7,"month_cents":79},
                    {"day_cents":True,"month_cents":80},{"day_cents":"7","month_cents":80}]:
            with patch.dict(os.environ,{key:json.dumps(cap)}):
                with self.assertRaises(engine.WaitFor):
                    self.reserve()
        del os.environ[key]
        with self.assertRaises(engine.WaitFor):
            self.reserve()
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM discovery_work").fetchone()[0],0)

    def test_global_request_limit_and_drift(self):
        self.settings=("mock","fixture",1)
        self.db.execute("INSERT INTO audit_log VALUES(5,'STAFF_AI_REQUEST','2027-01-01')")
        with self.assertRaises(engine.WaitFor):
            self.reserve()
        self.settings=("mock","fixture",10)
        self.reserve()
        self.db.execute("UPDATE discovery_work SET fingerprint='different'")
        with self.assertRaises(engine.WaitFor):
            self.reserve("author")

    def test_quota_shared_with_manual_work(self):
        os.environ["SALUS_FLY_RUNS_5_20270101"]="1"
        self.db.execute("""INSERT INTO discovery_work VALUES
                (5,'[5,"salus","private"]','draft','x','text','{}',7,NULL,'','2027-01-01')""")
        with self.assertRaises(engine.WaitFor):
            self.reserve()

    def test_change_after_charge_reservation_never_calls_the_model(self):
        with patch.object(charges,"internal_ai_enabled",return_value=True),\
             patch.object(charges,"configuration",return_value=self.settings),\
             patch.object(charges,"utc",return_value=self.now),\
             patch.object(charges,"request_copy") as send:
            real=charges.Producer(None,{"exercise":{"content":self.data}},exchange=object())
            real.reserve(self.db,self.ctx,self.job,engine.PHASES[0])
            os.environ[self.key]=json.dumps({**self.config,"day_cents":5})
            with self.assertRaises(engine.WaitFor):
                real.execute(self.ctx,self.job,self.data,lambda:True)
            send.assert_not_called()
