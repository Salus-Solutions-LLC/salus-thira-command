"""Fictional organizers and speakers. All requests terminate in the in-process fake."""
import base64
from datetime import datetime, timedelta, timezone
import json
import os
import unittest
from unittest.mock import patch
import httpx
import salcapa_flywheel_calendar as cal
import salcapa_flywheel_episode as ep
try:
    from . import test_flywheel_run as fixture
except ImportError:
    import test_flywheel_run as fixture


class Graph:
    def __init__(self):
        self.owner="host@example.org"
        self.post=self.patch=self.cancel=0
        self.event=None
        self.timeout=False
        self.address=self.owner
        self.join="https://teams.microsoft.com/l/meetup-join/example/0?context=fictional"
        self.token="temporary-credential-for-test-only"

    def handle(self,r):
        assert r.url.host=="graph.microsoft.com" and r.url.scheme=="https"
        assert r.headers.get("Authorization")=="Bearer "+self.token
        path=r.url.path
        if path=="/v1.0/me/calendar":
            return httpx.Response(200,json={"owner":{"address":self.address},"canEdit":True,
                                  "allowedOnlineMeetingProviders":["teamsForBusiness"]})
        if path=="/v1.0/me/calendar/getSchedule":
            assert r.method=="POST"
            data=json.loads(r.content)
            start=datetime.fromisoformat(data["startTime"]["dateTime"])
            end=datetime.fromisoformat(data["endTime"]["dateTime"])
            count=int((end-start).total_seconds()//300)
            return httpx.Response(200,json={"value":[{"scheduleId":mail,"availabilityView":"0"*count,
                         "scheduleItems":[]} for mail in data["schedules"]]})
        if path=="/v1.0/me/events":
            assert r.method=="POST"
            self.post+=1
            d=json.loads(r.content)
            assert not d["attendees"] and d["hideAttendees"] and d["sensitivity"]=="private"
            self.event={**d,"id":"eventExample","isOrganizer":True,"isCancelled":False,
                        "organizer":{"emailAddress":{"address":self.owner}},
                        "onlineMeeting":{"joinUrl":self.join},"@odata.etag":'W/"sample"'}
            return httpx.Response(201,json=self.event)
        if path.endswith("/cancel"):
            assert r.method=="POST"
            self.cancel+=1
            self.event['isCancelled']=True
            return httpx.Response(202)
        assert path=="/v1.0/me/events/eventExample"
        if r.method=="PATCH":
            assert r.headers["If-Match"]==self.event["@odata.etag"]
            d=json.loads(r.content)
            assert set(d) in ({"attendees"},{"start","end"})
            self.patch+=1
            self.event.update(d)
            if self.timeout:
                self.timeout=False
                raise httpx.ReadTimeout("fictional")
        else:
            assert r.method=="GET"
        return httpx.Response(200,json=self.event)


class EpisodeTest(unittest.TestCase):
    setUp=fixture.TestCycle.setUp
    org=fixture.TestCycle.org

    def connect(self):
        self.graph=Graph()
        self.enterContext(patch.object(ep,"internal_assignment"))
        opts={}
        for org in ("SALUS","HFTP","INFRAGARD"):
            opts.update({"SALUS_FLY_"+k+"_5_7_"+org:v for k,v in (
                ("ORGANIZER",self.graph.owner),("INVITATION_KEY",base64.b64encode(os.urandom(32)).decode()),
                ("CALENDAR_CREDENTIAL",self.graph.token))})
        self.enterContext(patch.dict(os.environ,opts))
        self.enterContext(patch.object(ep,"protected",side_effect=lambda n:os.getenv(n,"")))
        self.enterContext(patch.object(ep,"Outlook",lambda owner,token:cal.Outlook(
            owner,token,httpx.MockTransport(self.graph.handle))))
        self.step="interview"
        self.when=(datetime.now(timezone.utc)+timedelta(days=2)).replace(second=0,microsecond=0)
        self.form=dict(start=cal.iso(self.when),minutes=45,people=["guest@example.org"])

    def do(self,action,code=200,**kw):
        q={**self.q,"step":self.step,"checkpoint":self.tag,"action":action,**kw}
        r=self.client.post(ep.PATH,headers=fixture.HEADERS,json=q)
        self.assertEqual(r.status_code,code,r.text[:160])
        self.assertNotIn(self.graph.token,r.text)
        self.assertNotIn("eventExample",r.text)
        if code==200:
            o=r.json()
            self.assertIn("no-store",r.headers["cache-control"])
            self.tag=o["checkpoint"]
            return o

    def approve(self):
        guests=[dict(name=name,email=mail) for name,mail in zip(("Jordan River","Sky Taylor"),self.form["people"])]
        self.do("select",guests=guests,start=self.form["start"],minutes=self.form["minutes"],confirm=True)

    def hold(self):
        self.approve()
        a=self.do("preview",**self.form)
        self.assertEqual(a["status"],"preview")
        self.assertEqual(self.graph.post,0)
        self.assertIn("password",a["plan"]["brief"])
        h=self.do("hold",**self.form,proof=a["proof"],confirm=True)
        self.assertEqual(h["status"],"held")
        self.assertEqual(self.graph.patch,0)
        self.assertEqual(h["join"],self.graph.join)
        self.assertNotIn("guest@example.org",self.graph.event["body"]["content"])
        self.assertFalse(self.graph.event["attendees"])

    def test_single_and_reschedule(self):
        self.connect()
        self.hold()
        old=self.tag
        self.do("invite",409,confirm=False)
        self.assertEqual(self.do("invite",confirm=True)["status"],"invited")
        self.do("invite",409,confirm=True,checkpoint=old)
        self.do("invite",409,confirm=True)
        self.assertEqual(self.graph.patch,1)
        self.graph.event["attendees"][0]["status"]={"response":"accepted"}
        self.assertEqual(self.do("check")["replies"]["guest@example.org"],"Accepted")
        later=cal.iso(self.when+timedelta(hours=1))
        self.assertEqual(self.do("move",start=later,minutes=60,confirm=True)["plan"]["start"],later)
        self.assertEqual((self.graph.post,self.graph.patch),(1,2))
        self.assertEqual(self.do("cancel",confirm=True)["status"],"cancelling")
        self.do("cancel",409,confirm=True)
        self.assertEqual(self.graph.cancel,1)
        self.assertEqual(self.do("check")["status"],"cancelled")

    def test_panel_org_isolation_and_private_storage(self):
        self.connect()
        self.org("hftp")
        self.step="panel"
        self.do("preview",422,**self.form)
        self.form["people"].append("second@example.org")
        self.hold()
        self.assertIn("HFTP",self.graph.event["subject"])
        self.assertEqual(len(self.do("invite",confirm=True)["replies"]),2)
        raw=str([tuple(x) for x in self.db.execute("SELECT * FROM discovery_work").fetchall()])
        for s in ("guest@example.org","second@example.org",self.graph.token,self.graph.join):
            self.assertNotIn(s,raw)
        self.org("infragard")
        self.assertEqual(self.do("read")["status"],"idle")
        self.step="interview"
        self.org("hftp")
        self.assertEqual(self.do("read")["status"],"idle")

    def test_bad_link_wrong_organizer(self):
        self.connect()
        for u in ("javascript:alert(1)","https://teams.microsoft.com.bad.org/meet/1",
                  "https://evil@teams.microsoft.com/meet/1","https://teams.microsoft.com/a",
                  "http://teams.microsoft.com/meet/2","https://teams.microsoft.com/meet/2#callback"):
            self.assertFalse(cal.teams_link(u))
        self.approve()
        p=self.do("preview",**self.form)
        self.graph.address="unrelated@example.org"
        self.do("hold",409,confirm=True,proof=p["proof"],**self.form)
        self.assertEqual(self.do("read")["status"],"selected")
        self.assertEqual(self.graph.post,0)

    def test_never_send_wrong_copy_or_link(self):
        self.connect()
        self.hold()
        self.graph.event["body"]["content"]="Unreviewed change"
        self.assertEqual(self.do("invite",confirm=True)["status"],"unconfirmed")
        self.assertEqual(self.graph.patch,0)
        self.do("invite",409,confirm=True)

    def test_no_automatic_retry_when_provider_times_out(self):
        self.connect()
        self.hold()
        self.graph.timeout=True
        self.assertEqual(self.do("invite",confirm=True)["status"],"unconfirmed")
        self.do("invite",409,confirm=True)
        self.assertEqual(self.do("check")["status"],"invited")
        self.assertEqual(self.graph.patch,1)

    def test_reject_unexpected_input_or_guest_change(self):
        self.connect()
        self.do("read",422,step="intro")
        self.do("read",403,organization="hftp")
        self.do("read",409,turn=2)
        self.do("read",422,join="https://example.org/")
        for guest in ["http://x","bad\nheader@example.org","host@example.org"]:
            self.do("preview",422,**{**self.form,"people":[guest]})
        self.do("preview",422,**self.form,points=["Private","email@example.org"])
        self.do("preview",409,**self.form)
        self.do("hold",409,confirm=True,proof="a"*64,**self.form)
        self.approve()
        p=self.do("preview",**self.form)
        self.form["people"]=["different@example.org"]
        self.do("hold",409,**self.form,confirm=True,proof=p["proof"])
        self.assertEqual(self.graph.post,0)

    def test_no_permission_escalation(self):
        self.connect()
        with patch.dict(os.environ,{"SALUS_FLY_INVITATION_KEY_5_7_SALUS":""}):
            self.assertEqual(self.do("read")["status"],"setup")
            self.do("preview",409,**self.form)
        with patch.dict(os.environ,{"SALUS_FLY_5_7_SALUS":"editor"}):
            self.do("read",403)
        with patch.object(ep,"internal_assignment",side_effect=PermissionError):
            self.do("read",403)
        self.assertEqual(self.graph.post,0)

    def test_no_calendar_secrets_from_environment(self):
        name="SALUS_FLY_CALENDAR_CREDENTIAL_5_7_SALUS"
        with patch.dict(os.environ,{"SALUS_SECRET_BACKEND":"azure",name:"not-a-real-key"}):
            self.assertFalse(ep.protected(name))
        with patch.dict(os.environ,{"SALUS_SECRET_BACKEND":"env"}):
            self.assertFalse(ep.protected(name))

    def test_no_member_data_or_private_notes_in_guest_suggestions(self):
        c=dict(title="Topic",summary="Question under study",question="How do you test this?")
        q=ep.Episode(**self.q,step="panel",action="read")
        v=ep.script(q,c,{"fields":{"challenge":"What would an exercise reveal? [1]","permission":"SECRET"},
                        "impact":"SECRET"})
        self.assertIn("What would an exercise reveal?",v["points"])
        self.assertNotIn("SECRET",json.dumps(v))
        v=ep.script(q,c,{"fields":{"challenge":"Ask guest@example.org?"}})
        self.assertNotIn("@",json.dumps(v))

    def test_private_recorder_download_is_isolated(self):
        self.connect()
        uri=ep.PATH+"/room"
        q={k:v for k,v in self.q.items() if k!="organization"}
        for step in ["panel","interview"]:
            r=self.client.get(uri,headers=fixture.HEADERS,params={**q,"step":step})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.headers["content-disposition"],
                             f'attachment; filename="Salus-{step}-recording-room.html"')
            self.assertEqual(r.headers["x-content-type-options"],"nosniff")
            self.assertEqual(r.text,ep.recording_page(step))
            self.assertNotIn(self.q["key"],r.text)
            self.assertIn("connect-src 'none'",r.text)
            self.assertIn("script-src 'sha256-",r.text)
            self.assertNotIn(self.graph.owner,r.text)
            self.assertNotIn(self.graph.token,r.text)
            self.assertNotIn("fetch(",r.text)
        self.assertEqual(self.client.get(uri,headers=fixture.HEADERS,
                         params={**q,"step":"panel","turn":2}).status_code,403)

    def test_download_uses_fixed_templates_and_integrity_checked_scripts(self):
        from hashlib import sha256
        import re
        rooms=set()
        for step in ("panel","interview"):
            for story in (True,False):
                page=ep.recording_page(step,story)
                rooms.add(page)
                self.assertIn('"personal": '+("true" if story else "false"),page)
                self.assertEqual(page.count("<script>"),1)
                self.assertEqual(page.count("</script>"),1)
                for tag in ("script","style"):
                    data=re.search("<"+tag+">(.*?)</"+tag+">",page,re.S)[1].encode()
                    expected=base64.b64encode(sha256(data).digest()).decode()
                    self.assertIn(tag+"-src 'sha256-"+expected+"'",page)
        self.assertEqual(len(rooms),4)
        with patch.dict(ep.QUESTIONS,{"panel":("Review <recording> & attribution",)}):
            page=ep.recording_page("panel")
            self.assertNotIn("<recording>",page)
            self.assertIn(r"\u003crecording\u003e \u0026",page)

    def test_release_guest_selection_does_not_reissue_or_share_guest_addresses(self):
        self.connect()
        self.approve()
        saved=self.tag
        self.do("release",409)
        self.do("release",409,confirm=True,checkpoint="")
        self.assertEqual(self.do("release",confirm=True)["status"],"released")
        self.assertEqual(self.do("read")["status"],"idle")
        self.do("release",409,checkpoint=saved,confirm=True)
        old=self.db.execute("SELECT * FROM discovery_work WHERE state='episode_archived'").fetchall()
        self.assertEqual(len(old),1)
        self.assertNotIn("guest@example.org",str(tuple(old[0])))
        self.assertFalse(self.graph.post)
        self.hold()
        self.do("release",409,confirm=True)
        self.do("invite",confirm=True)
        self.do("release",409,confirm=True)
        self.do("cancel",confirm=True)
        self.do("release",409,confirm=True)
        self.assertEqual(self.do("check")["status"],"cancelled")
        self.assertEqual(self.do("release",confirm=True)["status"],"released")
        self.assertEqual(self.do("read")["status"],"idle")
        self.assertEqual((self.graph.post,self.graph.patch,self.graph.cancel),(1,1,1))

    def test_unresolved_calendar_change_blocks_parallel_booking_for_same_interviewer(self):
        self.connect()
        self.approve()
        p=self.do("preview",**self.form)
        self.db.execute("""INSERT INTO discovery_work VALUES(5,'other','episode_pending','f','sealed','{}',7,NULL,'{}','now')""")
        self.db.commit()
        self.do("book",409,**self.form,proof=p["proof"],confirm=True)
        self.assertEqual(self.graph.post,0)
        self.db.execute("UPDATE discovery_work SET author=8 WHERE scope='other'")
        self.db.commit()
        self.assertEqual(self.do("book",**self.form,proof=p["proof"],confirm=True)["status"],"invited")

    def test_past_event_requires_readback_before_handoff(self):
        self.connect()
        self.hold()
        self.do("invite",confirm=True)
        after=(self.when+timedelta(hours=3)).isoformat()
        with patch.object(ep,"moment",return_value=after):
            self.do("release",409,confirm=True)
            self.do("cancel",409,confirm=True)
            checked=self.do("check")
            self.assertTrue(checked["may_release"])
            self.assertFalse(checked["confirmed"])
            self.do("release",confirm=True)
            self.assertEqual(self.do("read")["status"],"idle")
        self.assertEqual((self.graph.post,self.graph.patch,self.graph.cancel),(1,1,0))
