"""All speakers and organizations in the exercises are fictional. No outgoing calls."""
from datetime import timedelta
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import httpx
from pydantic import ValidationError

import salcapa_flywheel_episode as ep
import salcapa_flywheel_guests as guest
import salcapa_flywheel_guest_sources as src
import salcapa_flywheel_organizations as orgs

try:
    from . import test_flywheel_episode as event
except ImportError:
    import test_flywheel_episode as event


class Public(unittest.TestCase):
    def setUp(self):
        self.subject=guest.topic(dict(title="Storm alerts at convention centers",summary="Radio exercise"),{},"interview")
        src.profiles.cache_clear()
        src.publications.cache_clear()
        self.addCleanup(src.profiles.cache_clear)
        self.addCleanup(src.publications.cache_clear)

    def test_directory_only_use_matching_explicit_biographies(self):
        def pair(name,role,slug,href):
            return ('<a href="'+src.TEAM+'/'+slug+'">link</a><h2><span>'+name+'</span></h2>'+
                    '<h4>'+role+'</h4><a href="'+href+'">bio</a>')
        text=pair("Casey Rivera","Venue safety","casey-r.",src.TEAM+"/casey-r.")
        invalid=pair("Unrelated Person","Public alerts","bad","https://www.salus.solutions.example.org/team/bad")
        hidden="<script>"+pair("Hidden Name","Storm response","sample",src.TEAM+"/sample")+"</script>"
        with patch.object(src,"public_get",return_value=text+invalid+hidden):
            group=src.directory()
        self.assertEqual(group.examined,1)
        self.assertEqual(group.rows[0]["name"],"Casey Rivera")
        self.assertEqual(group.rows[0]["email"],"")

    def test_shared_evidence_is_not_shared_consent(self):
        def c(name,role,src,mail=""):
            return guest.candidate(name,role,src,"Professional profile","1",email=mail)
        pool=[c("Pat Example","Venue operations","A"),c("Pat Example","Emergency alerts","B"),
              c("Chris Lee","Storm response","C","c@example.org"),c("Taylor Sun","Storm alerts","D","c@example.org"),
              c("Casey Green","Agriculture and trade for the world","E")]
        a=guest.rank(self.subject,pool,"interview")
        self.assertEqual(len(a),4)
        self.assertTrue(all(r["check_identity"] for r in a))
        self.assertFalse(any(r["email"] for r in a))
        self.assertEqual(len(guest.rank(self.subject,pool,"panel",["Pat Example"])),2)
        self.assertFalse(guest.rank(self.subject,[pool[-1]],"panel"))
        self.assertFalse(guest.candidate("Editorial Team","Alerts","A","a","1"))
        self.assertIsNone(guest.candidate("Test Person","Post to https://example.org","X","ok","1"))

    def test_byline_does_not_guess_from_an_incidental_mention(self):
        text="File owner: Case Smith\nReviewed by: Morgan Green\nPresenter: River Lee\nAuthors: Em North and Jo South"
        self.assertEqual(sorted(n for n,_ in src.bylines(text,"Venue safety")),
                         ["Em North","Jo South","River Lee"])

    def test_private_information_never_becomes_a_query(self):
        note={"sequence":"editorial","notes":{"interview":{"expert":"SecretName cyber training XZY"}}}
        prompt=guest.topic(dict(title="Emergency shelter exercise"),note,"interview",{"fields":{"expert":"SuperSecret"}})
        self.assertNotIn("secret",prompt["query"].lower())
        self.assertIn("cyber",prompt["local"])
        self.assertNotIn("cyber",prompt["query"])
        self.assertFalse(guest.fit(prompt,"Expert in cybersecurity"))
        with patch.object(src,"public_get",return_value='{"status":"ok","message":{"items":[]}}') as call:
            src.bibliography(prompt)
        self.assertNotIn("secret",str(call.call_args).lower())
        self.assertIn("emergency",str(call.call_args).lower())

    def test_publications_are_named_and_linked_only_to_the_doi(self):
        record={"title":["Storm alert exercises"],"author":[{"given":"Renee","family":"Terry"}],
                "DOI":"10.1234/EXAMPLE","published":{"date-parts":[[2023]]}}
        works=[record,{**record,"DOI":"https://example.org/"},{**record,"update-to":[{"type":"retraction"}]},
               {**record,"title":["Withdrawn paper"]},{**record,"author":[{"name":"A group"}]}]
        with patch.object(src,"publications",return_value=works):
            batch=src.bibliography(self.subject)
        self.assertEqual(batch.examined,5)
        self.assertEqual(len(batch.rows),1)
        self.assertEqual(batch.rows[0]["link"],"https://doi.org/10.1234/EXAMPLE")
        self.assertFalse(batch.rows[0]["email"])
        with self.assertRaises(ValueError):
            src.public_get("https://example.org/")

    def test_public_similarity_does_not_open_private_topics(self):
        draft=dict(key="a",organization="salus",status="public",live="https://example.org/",
                   content={"title":"Storm alerts at convention centers"})
        library={row["key"]:row for row in [draft,{**draft,"key":"b","organization":"infragard"},
                    {**draft,"key":"c","organization":"hftp","status":"draft"},
                    {**draft,"key":"d","organization":"hftp","content":{"title":"Conference budgets"}}]}
        links=src.public_overlap(library,"a",self.subject)
        self.assertEqual([x["key"] for x in links],["b"])
        self.assertNotIn("notes",str(links))

    def test_organization_channel_and_dual_role(self):
        extra={"city":orgs.Workspace("City","City Office","Public information.","organization"),
               "voices":orgs.Workspace("Voices","Voices","First-person accounts.","channel","city","experience"),
               "stories":orgs.Workspace("Stories","Stories","First-person accounts.","channel","","experience")}
        display,brand,voice=orgs.register({**orgs.PROFILES,**extra})
        self.assertEqual(display["city"],"City")
        self.assertIn("recollections",voice["voices"])
        for row in [orgs.Workspace("New","New","Focus.","channel","voices"),
                    orgs.Workspace("New","New","Focus.","channel","missing"),
                    orgs.Workspace("Salus","New","Focus."),orgs.Workspace("<bad>","Other","Do.")]:
            with self.assertRaises(ValueError):
                orgs.register({**orgs.PROFILES,**extra,"bad":row})
        data=dict(key="sample",organization="voices",step="interview",revision=0,turn=1,action="read")
        with self.assertRaises(ValidationError):
            ep.Episode(**data)
        with patch.dict(orgs.PROFILES,extra),patch.dict(orgs.BRAND,brand):
            q=ep.Episode(**data)
            brief=ep.script(q,dict(title="Service",summary="An interview",question="What do you remember?"))
            self.assertIn("Voices",brief["subject"])
            self.assertIn("guest",brief["subject"].lower())
            self.assertIn("pause",brief["rights"])
            self.assertIn("led you",str(brief["points"]))
            self.assertNotIn("City Office",brief["subject"])

    def test_personal_interviews_use_a_distinct_brief_and_the_same_controls(self):
        from types import SimpleNamespace
        from salcapa_flywheel import prompt
        from salcapa_flywheel_editor import payload
        from salcapa_discovery import EDITORIAL_STEPS
        profiles={"voices":orgs.Workspace("Voices","Voices","First-person accounts.","channel","","experience")}
        with patch.dict(orgs.PROFILES,profiles),patch.dict(orgs.VOICE,orgs.register(profiles)[2]):
            topic=dict(title="Service",summary="Fictional",question="What shaped your work?",category="Stories")
            q=SimpleNamespace(organization="voices",step="interview",field="step")
            text=prompt(q,topic,EDITORIAL_STEPS["interview"][2])
            self.assertIn("oral history",text)
            self.assertNotIn("one-expert",text)
            self.assertNotIn("subject matter expert",text)
            self.assertIn("permission to record",text)
            job={"organization":"voices","materials":{"intro":{"fields":{},"body":"Story"}},
                 "evidence":{"intro.research":{"notes":"Background","sources":["https://example.org/b"]}}}
            args=payload(job,topic,"interview","prepare","fixture")
            self.assertIn("oral history",args["instructions"])
            schema=args["text"]["format"]["schema"]["properties"]["fields"]["properties"]
            self.assertIn("Experience",schema["expert"]["description"])
            self.assertNotIn("permission",schema)
            self.assertIn("historical context",payload(job,topic,"intro","research","fixture")["instructions"])
            self.assertIn("subject matter expert",EDITORIAL_STEPS["interview"][2]["expert"])


class Sources(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(":memory:")
        self.addCleanup(self.c.close)
        self.c.row_factory=sqlite3.Row
        self.c.executescript("""CREATE TABLE m365_knowledge_candidates(id INTEGER PRIMARY KEY,source_item_id TEXT,
            reviewed_by TEXT,reviewed_at TEXT,source_sha256 TEXT,source_etag TEXT,destination_item_id TEXT,
            destination_etag TEXT,status TEXT,classification_json TEXT);
            CREATE TABLE m365_knowledge_holds(source_item_id TEXT,status TEXT);
            CREATE TABLE salintel_material_index(id INTEGER,tenant_id INTEGER,derivative_id INTEGER,
            source_material_id INTEGER,content_sha256 TEXT,status TEXT,sensitivity TEXT,evidence_status TEXT);
            CREATE TABLE material_derivatives(id INTEGER,tenant_id INTEGER,review_status TEXT,
            source_material_id INTEGER,content_text TEXT);
            CREATE TABLE materials(id INTEGER,title TEXT,sensitivity TEXT,disposition_status TEXT,immutable_original INTEGER);
            CREATE TABLE users(id INTEGER,tenant_id INTEGER,username TEXT,role TEXT,status TEXT);
            INSERT INTO users VALUES (7,5,'sample','System Administrator','Active');
            CREATE TABLE salus_contact_books(tenant_id INTEGER,owner_id INTEGER,revision INTEGER,payload TEXT);""")
        self.t=guest.topic({"title":"Convention security and emergency alerts"},{},"interview")
        self.enterContext(patch.dict(os.environ,{"SALUS_FEED_TENANT":"5"}))

    def add(self,num,ref,**kw):
        blob="Speaker: Jordan Lake\nFile owner: Alex Hill"
        attrs={"sensitivity":"Salus Internal","decision":"Approved","permit_products":["SalCAPA"],
               "extraction":{"text":blob,"status":"Complete"},
               "citation_metadata":{"authors":["Alex Hill"],"source_owner":"Alex Hill",
                  "document_title":"Emergency alerts at a convention","source_sha256":"x"}}
        attrs.update(kw)
        self.c.execute("""INSERT INTO m365_knowledge_candidates VALUES (?,?,'employee','today','x',
                         'v1','dest','v2','Promoted',?)""",(num,ref,json.dumps(attrs)))

    def find(self,org="salus",n=5):
        return src.research(self.c,n,7,org,self.t,"interview",[],ep.address)

    def test_whole_reviewed_corpus_and_holds(self):
        self.add(1,"superseded")
        self.add(2,"held")
        self.add(3,"restricted",sensitivity="Restricted")
        self.add(4,"declined",decision="Declined")
        self.add(5,"superseded",decision="Pending")
        self.c.execute("INSERT INTO m365_knowledge_holds VALUES ('held','Governed Hold')")
        for n in range(10,136):
            self.add(n,str(n),extraction={"status":"Complete","text":"Room list\nAlex Hill"})
        self.add(136,"confirmed")
        a=self.find()
        self.assertEqual(a["coverage"][0]["examined"],127)
        self.assertEqual([r["name"] for r in a["candidates"]],["Jordan Lake"])
        self.assertEqual(a["candidates"][0]["reference"],"Reviewed work #136")
        self.assertNotIn("Alex Hill",str(a))
        self.assertFalse(self.find(n=6)["candidates"])
        self.assertFalse(self.find("hftp")["candidates"])
        self.assertFalse(self.find("infragard")["candidates"])

    def test_salus_material_requires_current_human_review_and_matching_hash(self):
        body="Author: Erin River"
        self.c.execute("INSERT INTO materials VALUES (5,'Convention alerts','Standard','Active',1)")
        self.c.execute("INSERT INTO material_derivatives VALUES (2,5,'Human Reviewed',5,?)",(body,))
        self.c.execute("""INSERT INTO salintel_material_index VALUES
                      (1,5,2,5,?,'Active','Standard','Human Reviewed Source Aid')""",(sha256(body.encode()).hexdigest(),))
        self.assertEqual(self.find()["candidates"][0]["name"],"Erin River")
        self.c.execute("UPDATE material_derivatives SET content_text='Author: New Person'")
        self.assertFalse(self.find()["candidates"])
        self.c.execute("UPDATE material_derivatives SET content_text=?",(body,))
        self.c.execute("UPDATE materials SET disposition_status='Removed'")
        self.assertFalse(self.find()["candidates"])

    def test_scoped_contacts_are_never_inferred_from_directory(self):
        data={"fields":{"name":"Taylor Green","title":"Venue safety","email":"guest@example.org"},
              "restricted":False}
        book={"cards":{"active":data}}
        for flag in ("held","restricted","blocked","archived","pending","conflict","personal","do_not_contact"):
            book["cards"][flag]={**data,flag:True,"fields":{"name":"Wrong Person","title":"Venue safety"}}
        self.c.execute("INSERT INTO salus_contact_books VALUES (5,7,1,?)",(json.dumps(book),))
        config={"5:7":{"username":"sample","business_only":True,"podcast_research":{
                "salus":{"sources":["Work contacts"]},"hftp":{"sources":["Work contacts"]}}}}
        with patch.dict(os.environ,{"SALUS_CONTACT_ACCOUNTS":json.dumps(config)}):
            for org in ("salus","hftp"):
                self.assertEqual([r["name"] for r in self.find(org)["candidates"]],["Taylor Green"])
            self.assertFalse(self.find("infragard")["candidates"])
            self.c.execute("UPDATE users SET status='Disabled'")
            self.assertFalse(self.find()["candidates"])

    def test_external_business_projections_and_withdrawal(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"public_examples"
            row=dict(source="Discovery Library",allow_contact_review=True,member_restricted=False,personal=False,
                     expires="2099-06-01T00:00:00+00:00",tenant=5,recipient=7,classification="business",
                     held=False,reference="X",version="1",fields=dict(name="Alex Bay",title="Emergency alerts",
                     email="a@example.org"))
            def show(items):
                f.write_text("\n".join(json.dumps(r) for r in items),"utf8")
            show([row,{**row,"recipient":8},{**row,"held":True}])
            config={"5:7":{"username":"sample","business_only":True,"sources":{"Discovery Library":str(f)},
                           "podcast_research":{"salus":{"sources":["Discovery Library"]}}}}
            with patch.dict(os.environ,{"SALUS_CONTACT_ACCOUNTS":json.dumps(config)}):
                self.assertEqual([r["name"] for r in self.find()["candidates"]],["Alex Bay"])
                self.assertFalse(self.find("hftp")["candidates"])
                show([{**row,"member_restricted":True},{**row,"expires":"2021-01-02T00:00:00Z"}])
                self.assertFalse(self.find()["candidates"])


class Schedule(unittest.TestCase):
    setUp=event.EpisodeTest.setUp
    org=event.EpisodeTest.org
    connect=event.EpisodeTest.connect
    do=event.EpisodeTest.do

    def start(self):
        self.unpack=[]
        self.result="free"
        self.guest=dict(name="Jordan River",email="guest@example.org")
        self.other=dict(name="Sky Taylor",email="panelist@example.org")
        self.guest_list=[self.guest]
        original=event.Graph.handle
        def serve(graph,req):
            if req.url.path!="/v1.0/me/calendar/getSchedule":
                return original(graph,req)
            self.assertEqual(req.method,"POST")
            x=json.loads(req.content)
            self.assertEqual(sorted(x),["availabilityViewInterval","endTime","schedules","startTime"])
            self.assertEqual(x["availabilityViewInterval"],5)
            self.unpack.append(x)
            rows=[]
            window=(event.datetime.fromisoformat(x["endTime"]["dateTime"])-
                    event.datetime.fromisoformat(x["startTime"]["dateTime"]))
            slots=int(window.total_seconds()//300)
            for i,address in enumerate(x["schedules"]):
                row=dict(scheduleId=address.upper(),availabilityView="0"*slots,scheduleItems=[])
                if address!=graph.owner:
                    mode=self.result
                    if mode=="unavailable":
                        return httpx.Response(403)
                    if mode=="unknown":
                        row["error"]={"responseCode":"Unknown","message":"details not to be retained"}
                    if mode=="truncated":
                        row["availabilityView"]="0"
                    if mode=="missing":
                        continue
                    if mode=="duplicate":
                        rows.append(row.copy())
                    if mode=="away":
                        row["scheduleItems"]=[{"start":x["startTime"],"end":x["endTime"],
                                             "status":"workingElsewhere","subject":"Sensitive event"}]
                    if mode=="first_busy":
                        row["availabilityView"]="2"+"0"*(slots-1)
                    if mode=="last_busy" and slots>9 and address=="panelist@example.org":
                        row["availabilityView"]="0"*(slots-1)+"1"
                    if mode=="busy_after_hold" and self.graph.post:
                        row["availabilityView"]="3"*slots
                rows.append(row)
            return httpx.Response(200,json={"value":rows[::-1]})
        self.enterContext(patch.object(event.Graph,"handle",serve))
        self.connect()
        self.clock={k:v for k,v in self.form.items() if k!="people"}
        self.candidates=[src.Collection("Fictional sources")]
        for index,p in enumerate([self.guest,self.other]):
            self.candidates[0].add(p["name"],"Public communications and venue safety","Team",
                                   "Biography",str(index),email=p["email"])
        self.enterContext(patch.object(src,"prefetch",return_value=self.candidates))
        self.enterContext(patch.object(src,"topic",return_value=guest.topic(
            {"title":"Convention center alerts and venue safety"},{},"interview")))

    def save(self,windows=2):
        return self.do("select",guests=self.guest_list,confirm=True,windows=windows,**self.clock)

    def draft(self,plus=0):
        offset=event.cal.iso(self.when+timedelta(minutes=45*plus))
        self.plan={**self.clock,"start":offset,"people":[g["email"] for g in self.guest_list]}
        return self.do("preview",**self.plan)

    def test_approve_save_check_then_invite_one_guest(self):
        self.start()
        a=self.do("suggest")
        self.assertFalse(self.unpack)
        self.assertEqual(len(a["candidates"]),2)
        found=next(p for p in a["candidates"] if p["name"]=="Jordan River")
        self.guest["ref"]=found["ref"]
        b=self.save()
        self.assertEqual(self.unpack[0]["schedules"],[self.graph.owner,self.guest["email"]])
        self.assertEqual(b["selected"][0]["name"],"Jordan River")
        self.assertFalse(self.graph.post)
        a=self.draft()
        self.assertTrue(a["can_book"])
        tag=self.tag
        r=self.do("book",**self.plan,confirm=True,proof=a["proof"])
        self.assertEqual(r["status"],"invited")
        self.assertFalse(r["confirmed"])
        self.assertEqual(self.graph.post,1)
        self.assertEqual(self.graph.patch,1)
        self.do("book",409,**self.plan,confirm=True,proof=a["proof"],checkpoint=tag)
        self.assertEqual(self.graph.post,1)
        self.assertFalse(self.do("check")["confirmed"])
        self.graph.event["attendees"][0]["status"]={"response":"accepted"}
        self.assertTrue(self.do("check")["confirmed"])
        for k in ["Jordan River","guest@example.org",self.graph.join]:
            self.assertNotIn(k,str([tuple(r) for r in self.db.execute("SELECT * FROM discovery_work")]))
            self.assertNotIn(k,self.graph.event["body"]["content"])

    def test_never_book_an_unknown_or_busy_slot(self):
        self.start()
        for result in ["missing","unknown","truncated","duplicate","away"]:
            self.result=result
            a=self.save()
            self.assertEqual(a["availability"]["slots"][0]["status"],"unknown")
            self.assertNotIn("Sensitive event",str(a))
            draft=self.draft()
            self.assertFalse(draft["can_book"])
            self.do("book",409,**self.plan,confirm=True,proof=draft["proof"])
        self.result="first_busy"
        self.assertEqual([s["status"] for s in self.save()["availability"]["slots"]],["busy","free"])
        self.do("preview",409,**self.form)
        draft=self.draft(1)
        self.assertTrue(draft["can_book"])
        self.do("book",409,**self.plan,confirm=True,proof=draft["proof"])
        self.assertEqual(self.graph.post,0)
        self.result="unavailable"
        self.assertEqual(self.save()["availability"]["status"],"unavailable")

    def test_recheck_each_guest_and_a_changed_calendar(self):
        self.start()
        self.save()
        p=self.draft()
        self.result="busy_after_hold"
        r=self.do("book",confirm=True,proof=p["proof"],**self.plan)
        self.assertEqual(r["status"],"held")
        self.do("invite",409,confirm=True)
        self.do("move",409,start=event.cal.iso(self.when+timedelta(days=1)),minutes=45,confirm=True)
        self.assertEqual(self.do("read")["status"],"held")
        self.assertEqual(self.graph.patch,0)

    def test_scoped_guest_proof_and_panel(self):
        self.start()
        self.save()
        self.step="panel"
        self.tag=""
        a=self.do("suggest")
        self.assertEqual([p["name"] for p in a["candidates"]],["Sky Taylor"])
        self.do("select",422,confirm=True,guests=[self.guest])
        self.do("select",422,confirm=True,guests=[self.other,self.other])
        self.guest_list=[dict(name="Another Person",email="second@example.org"),self.other]
        self.result="last_busy"
        self.assertEqual([s["status"] for s in self.save()["availability"]["slots"]],["free","busy"])
        self.assertEqual(len(self.unpack[-1]["schedules"]),3)
        draft=self.draft()
        self.do("book",409,confirm=True,proof="0"*64,**self.plan)
        a=self.do("book",confirm=True,proof=draft["proof"],**self.plan)
        self.assertEqual(len(a["replies"]),2)
        self.graph.event["attendees"][0]["status"]={"response":"accepted"}
        self.graph.event["attendees"][1]["status"]={"response":"declined"}
        self.assertFalse(self.do("check")["confirmed"])
        self.graph.event["attendees"][1]["status"]={"response":"accepted"}
        self.assertTrue(self.do("check")["confirmed"])
        self.org("hftp")
        self.assertEqual(self.do("read")["status"],"idle")

    def test_no_automatic_contact_before_review_or_from_name_alone(self):
        self.start()
        self.do("select",409,guests=[self.guest])
        self.do("select",422,confirm=True,guests=[{"name":"do\nnot","email":"host@example.org"}])
        self.do("select",422,guests=[{**self.guest,"notes":"secret"}])
        a=self.do("select",confirm=True,guests=[{"name":"First Last"}])
        self.assertEqual(a["availability"]["status"],"address")
        self.assertEqual(self.do("read")["selected"][0]["name"],"First Last")
        self.do("preview",409,**self.form)
        self.assertFalse(self.unpack)
        self.assertEqual(self.graph.post,0)

    def test_pinned_identity_and_source_withdrawal(self):
        self.start()
        ref=self.do("suggest")["candidates"][0]["ref"]
        g={**self.guest,"ref":ref}
        self.do("select",409,confirm=True,guests=[{**g,"name":"Someone Different"}])
        self.candidates.clear()
        self.do("select",409,confirm=True,guests=[g])
        self.assertFalse(self.unpack)
        self.do("select",confirm=True,guests=[self.other])
        self.assertEqual(self.do("read")["selected"][0]["name"],"Sky Taylor")

    def test_no_implicit_calendar_authority(self):
        self.start()
        with patch.dict(os.environ,{"SALUS_FLY_CALENDAR_CREDENTIAL_5_7_SALUS":""}):
            self.assertEqual(self.save()["availability"]["status"],"setup")
            self.assertEqual(self.do("read")["selected"][0]["name"],"Jordan River")
            self.do("preview",409,**self.form)
        self.assertFalse(self.unpack)

    def test_all_three_workspaces_can_consider_the_same_person(self):
        self.start()
        for org in ("salus","hftp","infragard"):
            self.org(org)
            self.assertEqual(self.do("read")["status"],"idle")
            self.assertEqual(len(self.do("suggest")["candidates"]),2)
            self.assertEqual(self.save()["selected"][0]["name"],"Jordan River")
        self.assertEqual(self.graph.patch,0)

    def test_recovery_is_read_only_after_ambiguous_send(self):
        self.start()
        self.save()
        a=self.draft()
        self.graph.timeout=True
        r=self.do("book",confirm=True,proof=a["proof"],**self.plan)
        self.assertEqual(r["status"],"unconfirmed")
        self.assertNotIn("join",r)
        self.do("book",409,confirm=True,proof=a["proof"],**self.plan)
        self.assertEqual(self.do("check")["status"],"invited")
        self.assertEqual(self.graph.patch,1)

    def test_external_unknown_is_only_an_explicit_time_proposal(self):
        self.start()
        self.result="unknown"
        self.save()
        draft=self.draft()
        self.assertFalse(draft["can_book"])
        hold=self.do("hold",confirm=True,proof=draft["proof"],**self.plan)
        self.assertTrue(hold["proposal"])
        self.assertFalse(self.graph.patch)
        self.do("invite",409,confirm=False)
        self.result="first_busy"
        self.do("invite",409,confirm=True)
        self.assertFalse(self.graph.patch)
        self.result="unknown"
        result=self.do("invite",confirm=True)
        self.assertEqual(result["status"],"invited")
        self.assertFalse(result["confirmed"])
        self.assertEqual(self.graph.patch,1)
