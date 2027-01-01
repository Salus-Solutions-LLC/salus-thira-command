"""Assignments operate inside one topic, workspace and review cycle. Fictional accounts only."""
import json
import os
import unittest
from unittest.mock import patch
from fastapi import HTTPException

import salcapa_flywheel_team as team
import salcapa_flywheel_episode as episode
import salcapa_flywheel_notes as notes

try:
    from . import test_flywheel_run as source
except ImportError:
    import test_flywheel_run as source


class TeamTests(unittest.TestCase):
    org=source.TestCycle.org
    send=source.TestCycle.send

    def setUp(self):
        source.TestCycle.setUp(self)
        self.db.executescript("""CREATE TABLE tenants(id INTEGER,status TEXT);
            INSERT INTO tenants VALUES (5,'Active'),(6,'Active');
            CREATE TABLE users(id INTEGER,tenant_id INTEGER,role TEXT,status TEXT,external_subject TEXT,identity_provider TEXT);
            INSERT INTO users VALUES (7,5,'System Administrator','Active','a','entra'),
                (8,5,'Assessment Director','Active','b','entra'),
                (9,5,'Program Owner','Active','c','entra'),
                (10,5,'Client Executive','Active','d','entra'),
                (11,5,'Assessment Director','Disabled','e','entra'),
                (12,6,'Assessment Director','Active','f','entra'),
                (13,5,'Assessment Director','Active','g','entra');""")
        self.db.commit()
        self.operator=self.enterContext(patch.object(team,"internal_assignment"))
        self.program=self.enterContext(patch.object(team,"dashboard_assignment"))
        self.enterContext(patch.object(episode,"internal_assignment"))
        self.enterContext(patch.object(episode,"settings",return_value=None))
        orig=self.core.require
        def allow(req,scope):
            if scope=="read" and self.core.ctx["role"] in team.IDENTITY:
                return
            return orig(req,scope)
        self.core.require=allow
        rights={"SALUS_STAFF_INTERNAL_5_7":"c"*64}
        for uid,name in [(8,"Perry Lane"),(9,"Alex York"),(10,"No Customer"),(11,"No Disabled"),
                         (12,"Wrong Account"),(13,"No Credential")]:
            rights[f"SALUS_FLY_PERSON_5_{uid}"]=name
            if uid!=13:
                prefix="SALUS_STAFF_CHAT_OWNER" if uid==9 else "SALUS_STAFF_INTERNAL"
                rights[f"{prefix}_5_{uid}"]="a"*64
            for channel in ("SALUS","HFTP","INFRAGARD"):
                rights[f"SALUS_FLY_ASSIGN_5_{uid}_{channel}"]="lead-host"
        self.enterContext(patch.dict(os.environ,rights))
        self.set_user(7)
        self.values={"lead":8,"interview":9,"panel":7}

    def set_user(self,uid):
        row=self.db.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
        self.core.ctx.update(user_id=uid,tenant_id=row["tenant_id"],role=row["role"])

    def call(self,url,body=None,code=200,headers=source.HEADERS):
        r=(self.client.get(url,headers=headers) if body is None else self.client.post(url,json=body,headers=headers))
        self.assertEqual(r.status_code,code,r.text[:160])
        if code==200:
            self.assertIn("no-store",r.headers.get("cache-control",""))
            return r.json()

    def assign(self,code=200,tag="",**fields):
        return self.call(team.TEAM,{**self.q,"action":"save","checkpoint":tag,**self.values,**fields},code)

    def mine(self):
        return self.call(team.MINE)["assignments"]

    def test_private_directory_and_role_validation(self):
        info=self.call(team.TEAM,{**self.q,"action":"read"})
        self.assertEqual([i["user"] for i in info["people"]],[7,8,9])
        self.assertNotIn("external_subject",str(info))
        for i in (10,11,12,13):
            self.assign(403,lead=i)
        with patch.dict(os.environ,{"SALUS_FLY_ASSIGN_5_8_SALUS":"host"}):
            self.assign(403)
        with patch.dict(os.environ,{"SALUS_FLY_PERSON_5_8":"Alex York"}):
            self.assign(403)
        self.assign()
        self.assign(409)
        self.set_user(8)
        self.assign(403)
        self.call(team.TEAM,{**self.q,"action":"read"},403)
        self.call("/api/admin/discovery",code=403)
        self.call(source.run.PATH,{**self.q,"action":"start"},403)

    def test_cross_channel_assignments_are_independent(self):
        self.assign()
        self.org("hftp")
        self.assign(lead=9,interview=7,panel=8)
        self.org("infragard")
        self.assign(lead=7,interview=9,panel=9)
        self.set_user(8)
        result={t["organization"]:t["roles"] for t in self.mine()}
        self.assertEqual(result,{"salus":["lead"],"hftp":["panel"]})
        self.set_user(9)
        result={t["organization"]:t["roles"] for t in self.mine()}
        self.assertEqual(result,{"salus":["interview"],"hftp":["lead"],"infragard":["interview","panel"]})
        self.assertTrue(self.program.called)
        self.set_user(12)
        self.assertEqual(self.mine(),[])

    def test_host_only_own_interview_and_room(self):
        self.assign()
        q={**self.q,"step":"interview","action":"read"}
        self.call(episode.PATH,q,403)
        self.set_user(8)
        self.call(team.MINE+"/episode",q,403)
        self.set_user(9)
        self.call(episode.PATH,q,403)
        self.assertEqual(self.call(team.MINE+"/episode",q)["status"],"setup")
        self.call(team.MINE+"/episode",{**q,"step":"panel"},403)
        self.call(team.MINE+"/episode",q,403,headers={"sec-fetch-site":"cross-site"})
        self.call(team.MINE+"/episode",{**q,"organization":"hftp"},403)
        self.call(team.MINE+"/episode",{**q,"turn":2},409)
        for step,status in [("interview",200),("panel",403)]:
            r=self.client.get(team.MINE+"/episode/room",params={**self.q,"step":step})
            self.assertEqual(r.status_code,status)
        with patch.dict(os.environ,{"SALUS_FLY_ASSIGN_5_9_SALUS":"lead"}):
            self.call(team.MINE+"/episode",q,403)
        self.program.side_effect=PermissionError
        self.call(team.MINE,code=403)

    def test_shared_notes_are_scoped_and_not_approval(self):
        self.assign()
        self.set_user(9)
        task=self.mine()[0]
        self.assertEqual(list(task["fields"]),["interview"])
        self.assertFalse(set(task["fields"]["interview"])&notes.LOCAL)
        q={**self.q,"step":"interview","checkpoint":task["checkpoint"],"fields":{"questions":"Check roster gaps and exercise coverage."}}
        url=team.MINE+"/notes"
        self.call(url,{**q,"fields":{"reviewed":"Approved"}},422)
        self.call(url,{**q,"fields":{"expert":"someone@example.org"}},422)
        self.call(url,{**q,"step":"paper"},403)
        self.call(url,{**q,"action":"publish"},422)
        self.call(url,{**q,"checkpoint":"0"*64},409)
        self.assertEqual(self.call(url,q)["revision"],1)
        self.call(url,q,409)
        self.set_user(8)
        t=self.mine()[0]
        self.assertEqual(len(t["fields"]),6)
        self.assertEqual(t["notes"]["interview"],q["fields"])
        self.set_user(7)
        record=self.db.execute("SELECT data_json FROM discovery_library_revisions").fetchone()
        c=json.loads(record[0])["campaign"]
        self.assertEqual(c["step"],"intro")
        self.assertFalse(c["notes"])
        d=notes.plan(c)
        self.assertIn("coverage",d["questions"])
        self.assertNotIn("Check roster gaps",json.dumps(d))
        self.assertNotIn("team_notes",str(self.call("/api/admin/discovery")))

    def test_team_note_pauses_production_without_spending_or_publishing(self):
        self.send("start")
        self.send("continue")
        before=len(self.sim.calls)
        self.assign()
        self.set_user(8)
        t=self.mine()[0]
        q={**self.q,"step":"intro","checkpoint":t["checkpoint"],"fields":{"audience":"Planning for power outages"}}
        self.call(team.MINE+"/notes",q)
        job,_=source.run.get_job(self.db,5,source.run.scoped(5,"salus",self.primary,1))
        self.assertEqual(job["owner"],7)
        self.assertEqual(job["state"],"paused")
        self.assertEqual(job["changes"][0],["intro","recheck"])
        self.assertIn("continuity",job["directions"]["questions"])
        self.assertEqual(len(self.sim.calls),before)

    def test_audit_and_transfer_protection(self):
        self.core.fail=True
        self.assign(500)
        self.core.fail=False
        self.set_user(8)
        self.assertEqual(self.mine(),[])
        self.set_user(7)
        data=self.assign()
        scope=json.dumps(["episode-v1",5,"salus",self.primary,1,"interview"],separators=(",",":"))
        self.db.execute("""INSERT INTO discovery_work VALUES(5,?,'episode_held','f','protected','{}',9,NULL,'{}','now')""",(scope,))
        self.db.commit()
        self.assign(409,data["checkpoint"],interview=8)
        self.set_user(9)
        self.assertEqual(self.mine()[0]["roles"],["interview"])

    def test_only_assigned_topic_history_is_loaded(self):
        self.plan("infragard")
        self.plan("hftp")
        self.assign()
        self.set_user(8)
        seen=[]
        db=self.core.db
        def instrumented():
            conn=db()
            conn.set_trace_callback(lambda sql:seen.append(sql.lower()))
            return conn
        with patch.object(self.core,"db",instrumented):
            self.assertEqual(len(self.mine()),1)
        reads=[sql for sql in seen if "select " in sql and "from discovery_library_revisions" in sql]
        self.assertEqual(len(reads),1)
        self.assertIn(self.primary,reads[0])

    def test_an_account_replacement_cannot_inherit_assignments(self):
        saved=self.assign()
        self.assertNotIn("bindings",saved)
        self.set_user(8)
        self.assertTrue(self.mine())
        for var in ("SALUS_STAFF_INTERNAL_5_7","SALUS_STAFF_INTERNAL_5_8"):
            with patch.dict(os.environ,{var:"b"*64}):
                self.assertEqual(self.mine(),[])
        self.db.execute("UPDATE users SET external_subject='replacement' WHERE id=8")
        self.db.commit()
        self.assertEqual(self.mine(),[])
        self.db.execute("UPDATE users SET external_subject='b' WHERE id=8")
        self.db.execute("UPDATE users SET status='Disabled' WHERE id=7")
        self.db.commit()
        self.assertEqual(self.mine(),[])

    def test_roles_are_rechecked_on_each_request(self):
        self.assign()
        self.set_user(8)
        with patch.dict(os.environ,{"SALUS_FLY_5_7_SALUS":"editor"}):
            self.assertFalse(self.mine())
        self.core.protected_member_request=lambda request:True
        self.call(team.MINE,code=403)
        self.core.protected_member_request=lambda request:False
        self.db.execute("UPDATE users SET status='Disabled' WHERE id=8")
        self.db.commit()
        self.assertFalse(self.mine())
        self.set_user(10)
        self.call(team.MINE,code=403)

    def test_assignment_survives_topic_reload_and_only_selected_people_are_returned(self):
        url="/api/admin/discovery/campaign?key="+self.primary+"&revision=0"
        before=self.call(url)
        self.assertEqual(before["assignments"]["roles"],dict.fromkeys(team.KEYS,7))
        self.assign(interview=8,panel=8)
        updated=self.call(url)["assignments"]
        self.assertEqual(updated["roles"],dict.fromkeys(team.KEYS,8))
        self.assertEqual([p["name"] for p in updated["people"]],["Perry Lane"])
        self.assertNotIn("Perry Lane",str(self.call("/api/admin/discovery")))
        with patch.dict(os.environ,{"SALUS_FLY_ASSIGN_5_8_SALUS":"host"}):
            refreshed=self.call(url)["assignments"]
            self.assertNotIn("lead",refreshed["people"][0]["roles"])
        self.operator.side_effect=PermissionError
        self.assertNotIn("assignments",self.call(url))

    def test_overlapping_subjects_belong_to_independent_channels(self):
        for k in ("hftp-example","infragard-example"):
            self.catalog[k]["content"]["title"]=self.catalog[self.primary]["content"]["title"]
        for channel,host in [("hftp",8),("salus",9),("infragard",7)]:
            self.org(channel)
            self.assign(interview=host,lead=8)
            self.set_user(8)
            x=next(t for t in self.mine() if t["organization"]==channel)
            q={**self.q,"step":"intro","checkpoint":x["checkpoint"],"fields":{"signal":"Source for "+channel}}
            self.assertEqual(self.call(team.MINE+"/notes",q)["revision"],1)
            self.set_user(7)
            d=self.call("/api/admin/discovery/campaign?key="+self.q["key"]+"&revision=1")
            self.assertEqual(d["assignments"]["roles"]["interview"],host)
            self.assertEqual(d["review"]["team_notes"]["intro"],q["fields"])
            self.call("/api/admin/discovery",{"key":self.q["key"],"revision":1,
                      "action":"campaign","campaign":{"step":"intro","operation":"save",
                      "fields":{"signal":"Owner note on "+channel}}})
        rows=self.db.execute("SELECT DISTINCT name_key FROM discovery_library_revisions").fetchall()
        self.assertEqual(len(rows),3)
        same=self.catalog[self.primary]["content"]
        self.call("/api/admin/discovery",{"action":"suggestion","revision":0,"content":same},409)
        self.set_user(8)
        self.assertNotIn("Owner note",str(self.mine()))

    def test_shared_title_does_not_bypass_board_or_channel_uniqueness(self):
        top=self.catalog[self.primary]
        other=self.catalog["hftp-example"]
        other["content"]["title"]=top["content"]["title"]
        q={"key":self.primary,"revision":0,"action":"campaign","campaign":{"operation":"save","step":"intro",
           "fields":{"signal":"Topic for a planning exercise."}}}
        for broken in ({"board":top["board"]},{"organization":"salus"},{"organization":None},{"status":"draft"}):
            with patch.dict(other,broken):
                self.call("/api/admin/discovery",q,409)
        self.assertFalse(self.db.execute("SELECT * FROM discovery_library_revisions").fetchall())

    def plan(self,channel="hftp",code=200,**overrides):
        data=dict(title="Exercise roster review",category="Fictional test",summary="Test phone alerts.",
                  question="Did everyone get the message?",resources=[])
        return self.call("/api/admin/discovery",dict(action="save",revision=0,workspace=channel,
                              content={**data,**overrides}),code)

    def test_separate_planning_for_overlapping_topics_without_public_boards(self):
        url="/api/admin/discovery"
        plans={}
        for org in ("hftp","infragard","salus"):
            p=self.plan(org)
            self.assertTrue(p["key"].startswith("plan-"))
            self.assertEqual(p["status"],"draft")
            self.plan(org,409,title="  Exercise   roster  REVIEW ")
            plans[org]=p["key"]
        result=self.call(url)
        self.assertEqual(set(result["planning_channels"]),set(plans))
        topics=[t for t in result["topics"] if t.get("planning")]
        self.assertEqual({k["organization"]:k["key"] for k in topics},plans)
        self.assertFalse(any(set(t)&{"campaign","board","live","production","plan_owner"} for t in topics))
        self.q=dict(organization="hftp",key=plans["hftp"],turn=1,revision=1)
        self.assign()
        self.set_user(8)
        items=self.mine()
        self.assertEqual(len(items),1)
        self.assertTrue(items[0]["planning"])
        self.assertEqual(items[0]["organization"],"hftp")
        self.call(team.MINE+"/notes",{**self.q,"step":"intro","fields":{"signal":"Test a contact tree."},
                                    "checkpoint":items[0]["checkpoint"]})
        self.set_user(7)
        h=self.call(url+"/campaign?key="+plans["hftp"]+"&revision=2")
        self.assertEqual(h["review"]["team_notes"]["intro"]["signal"],"Test a contact tree.")
        self.assertTrue(h["planning"] and h["staffing"])
        self.assertFalse(h.get("production") or h.get("work_enabled"))
        self.assertNotIn("team_notes",str(self.call(url)))
        self.call(url,{"key":plans["hftp"],"revision":2,"action":"review"},409)
        self.call(url,{"key":plans["hftp"],"revision":2,"action":"save","workspace":"infragard"},403)
        self.q.update(revision=2)
        self.call(source.run.PATH,{**self.q,"action":"start","checkpoint":""},403)
        self.assertFalse(self.sim.calls)

    def test_private_channel_permissions_and_retirement(self):
        self.plan("unknown",403)
        self.core.protected_member_request=lambda request:True
        self.plan("hftp",403)
        self.core.protected_member_request=lambda request:False
        key=self.plan("hftp")["key"]
        url="/api/admin/discovery"
        self.q=dict(organization="hftp",key=key,turn=1,revision=1)
        self.assign()
        with patch.dict(os.environ,{"SALUS_FLY_5_7_HFTP":"editor"}):
            self.assertNotIn(key,str(self.call(url)))
            self.call(url+"?key="+key,code=404)
            self.call(url+"/campaign?key="+key+"&revision=1",code=404)
            self.call(url,dict(key=key,revision=1,action="archived"),404)
            self.set_user(9)
            self.assertFalse(self.mine())
        self.set_user(7)
        self.operator.side_effect=PermissionError
        self.assertNotIn(key,str(self.call(url)))
        self.operator.side_effect=None
        self.call(url,dict(key=key,revision=1,action="archived"))
        self.set_user(9)
        self.assertFalse(self.mine())
        self.set_user(7)
        self.call(url,dict(key=key,revision=2,action="draft"))
        self.plan("hftp",409)
        with patch.dict(os.environ,{"SALUS_DISCOVERY_CAMPAIGN_ENABLED":"0"}):
            self.assertNotIn(key,str(self.call(url)))

    def test_guest_review_for_private_plan_never_contacts_guest_or_queries_topic_externally(self):
        import salcapa_flywheel_guest_sources as directory
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from unittest.mock import Mock
        key=self.plan("hftp")["key"]
        self.q=dict(organization="hftp",key=key,turn=1,revision=1)
        self.assign()
        self.set_user(9)
        target=team.MINE+"/episode"
        q={**self.q,"step":"interview"}
        calendar=Mock()
        with patch.object(directory,"prefetch",return_value=[]) as search,patch.object(episode,"settings",
                return_value=("host@example.org",AESGCM(os.urandom(32)),calendar)),patch.dict(os.environ,
                {"SALUS_FLY_ARTICLES_5_9_HFTP":"1"}):
            status=self.call(target,dict(q,action="read"))
            self.assertTrue(status["planning"])
            self.assertFalse(status["calendar"])
            self.call(target,dict(q,action="suggest"))
            self.assertFalse(search.call_args.args[1])
            pick=dict(q,action="select",guests=[{"name":"Robin Smith"}],confirm=True)
            self.call(target,dict(pick,start="2030-01-01T01:00:00Z",minutes=45),422)
            selected=self.call(target,pick)
            self.assertTrue(selected["planning"])
            self.assertNotIn("Robin Smith",str(self.mine()))
            for op in ("preview","hold","book","invite","move","check","cancel"):
                self.call(target,dict(q,action=op,checkpoint=selected["checkpoint"],confirm=True),409)
            self.assertFalse(calendar.mock_calls)
            r=self.client.get(target+"/room",params=q)
            self.assertEqual(r.status_code,403)
            self.set_user(7)
            self.call("/api/admin/discovery",dict(key=key,revision=1,action="archived"),409)
            self.set_user(9)
            self.call(target,dict(q,action="release",confirm=True,checkpoint=selected["checkpoint"]))
            self.set_user(7)
            self.call("/api/admin/discovery",dict(key=key,revision=1,action="archived"))
            self.assertFalse(calendar.mock_calls)
