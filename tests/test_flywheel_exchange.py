"""Temporary publisher folders with fictional approvals. No live board, mail or public site."""
from datetime import datetime,timedelta,timezone
import json
import os
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from salcapa_flywheel import digest,SCHEMA
from salcapa_flywheel_delivery import Unconfirmed
from salcapa_flywheel_exchange import Exchange,binding,evidence_id,packet_key,publishable
from salcapa_flywheel_outlets import public_url
from salcapa_flywheel_run import WaitFor


def utc(delta=0):
    return (datetime.now(timezone.utc)+timedelta(seconds=delta)).isoformat()


class IssueTest(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        data={"title":"Fictional topic"}
        self.catalog={"example":{"content":data,"organization":"salus",
                               "board":"https://www.salus.solutions/group/fictional/about"}}
        self.job={"tenant":5,"topic":"example","organization":"salus","turn":1,"revision":0,
            "source":digest(data),"owner":7,"created":utc(-15),"materials":{},"receipts":{},
            "cut":{},"recording":{},"notes":"EXCLUDE"}
        for step in ("intro","board","interview","paper","panel","after_action"):
            self.job["materials"][step]={"body":"Practice work [1]","fields":{"review":"EXCLUDE"},
                "sources":["https://example.org/demo"],"basis":digest([step])}
        def db():
            c=sqlite3.connect(self.root/"test.db",timeout=1)
            c.row_factory=sqlite3.Row
            return c
        self.db=db()
        self.addCleanup(self.db.close)
        self.db.execute(SCHEMA)
        self.ex=Exchange(SimpleNamespace(db=db),self.catalog)
        names={}
        for name in ("INPUT","OUTPUT","ISSUE","PROOFS"):
            p=self.root/name
            p.mkdir()
            names["SALUS_FLY_"+name+"_5_SALUS"]=str(p)
            if name in {"INPUT","OUTPUT"}:
                (p/packet_key(self.job)).mkdir()
        self.enterContext(patch.dict(os.environ,names))
        self.where=self.ex.location(self.job)
        self.proofs=self.root/"PROOFS"
        self.issue=self.root/"ISSUE"
        self.card=public_url(binding(self.job))
        self.board=self.catalog["example"]["board"]
        self.binding={"tenant":5,"organization":"salus","verified":utc(-3),
            "topics":{"example":{"readback":True,"private_board":True,"url":self.card,"board":self.board}}}
        (self.proofs/"destinations.json").write_text(json.dumps(self.binding),"utf8")

    def release(self,step,**changes):
        j=self.job
        parts=binding(j)+[step,"step",j["source"]]
        scope=json.dumps(parts,separators=(",",":"))
        plan={"discussion":"This topic’s private board"} if step=="board" else {"library":"Discovery Library"}
        content=publishable(j,step)
        if step=="paper":
            content+="\n\n"+changes["document_url"]
        v=digest([scope,content,plan])
        doc={"bind":binding(j),"scope":evidence_id(j,step,"release"),"step":step,"owner":7,
             "kind":"release","decision":"d"*64,"reviewed_at":utc(-1),"expires":utc(900),
             "release":True,"privacy":True,"reuse":True,"rights":True,"sources_checked":True,
             "accuracy_checked":True,"accessible":True,"board":self.board,"version":v,
             "destination":self.board if step=="board" else self.card,**changes}
        (self.where/(step+"-release.json")).write_text(json.dumps(doc),"utf8")
        return v

    def observation(self,v,**changes):
        data=json.loads((self.issue/(v+".json")).read_text("utf8"))
        self.assertEqual((self.issue/(v+".ready")).read_text("ascii"),digest(data))
        self.assertNotIn("EXCLUDE",json.dumps(data))
        result={"version":v,"verified":utc(),"destination":data["destination"],
                "observed":digest(data),"private_board":data["private_board"],
                "organization":data["organization"],"topic":data["topic"],
                "rendered":True,"occurrences":1}
        if data["private_board"]:
            result.update(private=True,post_id="example_post")
        result.update(changes)
        (self.proofs/(v+".json")).write_text(json.dumps(result),"utf8")

    def test_pending_release_and_receipt(self):
        v=self.release("intro")
        with self.assertRaises(Unconfirmed):
            self.ex.execute(self.job,"intro","release",lambda:True)
        issued=self.issue/(v+".json")
        before=issued.stat().st_mtime_ns
        self.assertEqual(self.db.execute("SELECT state FROM discovery_work").fetchone()[0],"uncertain")
        for change in (dict(topic="unrelated"),dict(organization="infragard"),dict(rendered=False),
                       dict(occurrences=2),dict(observed="wrong"),dict(verified=utc(-600)),
                       dict(destination="https://example.org/")):
            self.observation(v,**change)
            with self.assertRaises(WaitFor):
                self.ex.reconcile(self.db,self.job,"intro")
        self.observation(v)
        receipt=self.ex.reconcile(self.db,self.job,"intro")
        self.db.commit()
        self.assertTrue(receipt["verified"])
        self.assertEqual(receipt["version"],v)
        self.assertEqual(self.db.execute("SELECT state FROM discovery_work").fetchone()[0],"published")
        with self.assertRaises(RuntimeError):
            self.ex.execute(self.job,"intro","release",lambda:True)
        self.assertEqual(issued.stat().st_mtime_ns,before)

    def test_private_board_only(self):
        v=self.release("board")
        with self.assertRaises(Unconfirmed):
            self.ex.execute(self.job,"board","release",lambda:True)
        staged=json.loads((self.issue/(v+".json")).read_text("utf8"))
        self.assertTrue(staged["private_board"])
        self.assertEqual(staged["destination"],self.board)
        self.observation(v,private=False)
        with self.assertRaises(WaitFor):
            self.ex.reconcile(self.db,self.job,"board")
        self.observation(v)
        self.assertTrue(self.ex.reconcile(self.db,self.job,"board")["verified"])
        receipt=json.loads(self.db.execute("SELECT receipt FROM discovery_work").fetchone()[0])
        self.assertEqual(receipt,{"discussion":"example_post"})

    def test_clearance_is_for_one_version(self):
        for changes in [{"privacy":False},{"rights":False},{"accuracy_checked":False},{"owner":8},
                        {"expires":utc(-60)},{"scope":"e"*64},{"destination":self.board},
                        {"release":False},{"sources_checked":False},{"accessible":False}]:
            self.release("intro",**changes)
            with self.assertRaises(WaitFor):
                self.ex.ready(self.job,"intro","release")
        self.release("intro")
        self.job["materials"]["intro"]["body"]="Changed [1]"
        with self.assertRaises(WaitFor):
            self.ex.ready(self.job,"intro","release")
        self.assertFalse(list(self.issue.iterdir()))

    def test_no_topic_board_mixing_or_implicit_public_release(self):
        self.release("board",board="https://www.salus.solutions/group/different/about")
        with self.assertRaises(WaitFor):
            self.ex.ready(self.job,"board","release")
        self.release("board")
        self.catalog["example"]["organization"]="hftp"
        with self.assertRaises(WaitFor):
            self.ex.ready(self.job,"board","release")

    def test_late_note_cannot_change_recording_or_inherit_release(self):
        j=self.job
        step="interview"
        movie=self.where/"interview.mp4"
        captions=self.where/"interview.srt"
        movie.write_bytes(b"fictional only")
        captions.write_text("1\n00:00:00,000 --> 00:00:02,000\nPractice\n","utf8")
        from salcapa_flywheel_media import fingerprint
        record=dict(bind=binding(j),scope=evidence_id(j,step,"recording"),step=step,owner=7,kind="recording",
                    decision="b"*64,reviewed_at=utc(-1),expires=utc(300),privacy=True,reuse=True,rights=True,
                    deidentified=True,for_editor=True,summary="Practice",screened=True,participant_permissions=True,
                    transcript_checked=True,editing_rights=True,start_ms=0,end_ms=2000,
                    movie=fingerprint(movie),captions=fingerprint(captions))
        (self.where/"interview-recording.json").write_text(json.dumps(record),"utf8")
        j["recording"][step]=self.ex.execute(j,step,"recording",lambda:True)
        old=evidence_id(j,step,"release")
        j["revision"]+=1
        self.assertNotEqual(evidence_id(j,step,"release"),old)
        self.assertEqual(self.ex.ready(j,step,"cut"),record)
        movie.write_bytes(b"different source")
        with self.assertRaises(WaitFor):
            self.ex.ready(j,step,"cut")

    def test_missing_or_wrong_recordings(self):
        for stage in ("interview","panel"):
            with self.assertRaises(WaitFor) as e:
                self.ex.ready(self.job,stage,"recording")
            self.assertEqual(e.exception.state,"recording")
        with self.assertRaises(WaitFor) as e:
            self.ex.ready(self.job,"board","themes")
        self.assertEqual(e.exception.state,"themes")
        self.assertFalse(list(self.issue.iterdir()))

    def test_paper_file_review(self):
        for url in ("https://example.org/a.pdf","https://www.salus.solutions/path.pdf?x=1",
                    "https://www.salus.solutions/path.txt","http://www.salus.solutions/test.docx"):
            self.release("paper",document_url=url,document_sha256="b"*64,approved_template=True,
                         layout_checked=True,render_checked=True,lessons_recorded=True)
            with self.assertRaises(WaitFor):
                self.ex.ready(self.job,"paper","release")
        self.release("paper",document_url="https://www.salus.solutions/test.docx",
                     document_sha256="b"*64,approved_template=True,layout_checked=True,
                     render_checked=True,lessons_recorded=True)
        with patch("salcapa_flywheel_outlets.httpx.stream") as stream:
            r=stream.return_value.__enter__.return_value
            r.status_code=200
            r.iter_bytes.return_value=[b"Not the approved copy"]
            with self.assertRaises(WaitFor):
                self.ex.execute(self.job,"paper","release",lambda:True)
        self.assertFalse(list(self.issue.iterdir()))

    def test_draft_caption_is_a_stop_for_review_not_a_release(self):
        from salcapa_flywheel_run import PHASES,step_forward
        from salcapa_flywheel_media import fingerprint
        step="interview"
        j=self.job
        j.update(index=PHASES.index((step,"recording")),state="busy")
        original_index=j["index"]
        movie=self.where/"interview.mp4"
        movie.write_bytes(b"Fictional screened sample")
        values=dict(bind=binding(j),step=step,owner=7,decision="b"*64,reviewed_at=utc(-1),expires=utc(300),
                    privacy=True,reuse=True,rights=True,screened=True,participant_permissions=True,
                    editing_rights=True,start_ms=0,end_ms=2000,movie=fingerprint(movie))
        session=dict(values,kind="session",language="en",transcribe=True,scope=evidence_id(j,step,"session"))
        path=self.where/"interview-session.json"
        for unapproved in [{"transcribe":False},{"screened":False},{"participant_permissions":False},{"owner":8},
                           {"movie":"2"*64},{"editing_rights":False},{"language":"und"},{"scope":"0"*64}]:
            path.write_text(json.dumps({**session,**unapproved}),"utf8")
            with self.assertRaises(WaitFor):
                self.ex.ready(j,step,"recording")
        path.write_text(json.dumps(session),"utf8")
        self.assertEqual(self.ex.ready(j,step,"recording"),session)
        draft={"draft":"c"*64,"recording":values["movie"],"source_start":0,"source_end":2000}
        with patch("salcapa_flywheel_transcript.prepare",return_value=draft) as action:
            with self.assertRaises(WaitFor):
                self.ex.execute(j,step,"transcribe",lambda:True)
            self.assertFalse(action.called)
            j["transcript_approval"]=digest(session)
            step_forward(j,self.ex.execute(j,step,"transcribe",lambda:True))
        self.assertEqual(j["index"],original_index)
        self.assertEqual(j["state"],"captions")
        self.assertNotIn("transcript_approval",j)
        self.assertFalse(j["receipts"] or j["recording"] or j["cut"])
        with self.assertRaises(WaitFor) as why:
            self.ex.ready(j,step,"recording")
        self.assertEqual(why.exception.state,"captions")
        captions=self.where/"interview.srt"
        captions.write_text("1\n00:00:00,000 --> 00:00:02,000\nReviewed sample\n","utf8")
        final=dict(values,kind="recording",deidentified=True,for_editor=True,summary="Checked sample",
                   transcript_checked=True,captions=fingerprint(captions),scope=evidence_id(j,step,"recording"),
                   reviewed_draft=draft["draft"])
        approval=self.where/"interview-recording.json"
        for altered in ({"reviewed_draft":"2"*64},{"end_ms":2040},{"transcript_checked":False}):
            approval.write_text(json.dumps({**final,**altered}),"utf8")
            with self.assertRaises(WaitFor):
                self.ex.execute(j,step,"recording",lambda:True)
        approval.write_text(json.dumps(final),"utf8")
        step_forward(j,self.ex.execute(j,step,"recording",lambda:True))
        self.assertEqual(j["index"],original_index+1)
        self.assertEqual(PHASES[j["index"]],("interview","cut"))
        self.assertFalse(j["receipts"] or j["cut"])
