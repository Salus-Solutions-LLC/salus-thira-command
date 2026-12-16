"""Synthetic only. All reads use controlled offline fixtures."""
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_observation_review as fixture
import salus_wix_observations as inbox


def item(key="one", **kwargs):
    return dict(id=key, dataCollectionId=inbox.COLLECTION,
                data={"_id": key, "timeField": "18:05", "dateField": "14/12/26",
                      "multiCheckboxField10": ["Facility safety"], "longAnswerField2": "Test only",
                      "longAnswerField": "Entrance", "regionStateProvince": "DO NOT COPY",
                      "copyOfYourPhoneNumber": "DO NOT COPY", "tenant_id": 2,
                      "postalZipCode": "DO NOT COPY", **kwargs})


def page(items):
    return dict(dataItems=items, pagingMetadata={"count": len(items), "total": len(items)})


class Pull(unittest.TestCase):
    def setUp(self):
        fixture.Review.setUp(self)
        self.events=[]
        self.core=NS(now=lambda:fixture.NOW, _observation_retention=lambda:"2028-12-01",
                     _observation_event=self.app["_observation_event"],
                     audit=lambda *args:self.events.append(args[1:]))

    def ingest(self,*rows):
        def fetch(q):
            self.assertEqual(q["dataCollectionId"], "Forms/contact032")
            self.assertFalse(set(q["query"]["fields"]) & {"streetAddress","regionStateProvince",
                              "postalZipCode","copyOfYourName","shortAnswerField","copyOfYourEmailAddress"})
            return page(list(rows))
        return inbox.collect(self.db,self.core,fetch)

    def oid(self):
        return self.db.execute("SELECT id FROM observations WHERE intake_type='Wix'").fetchone()[0]

    def decide(self, decision="Acknowledge", reason="Review recorded.", attested=True):
        return self.app["review_wix_observation"](self.oid(),
            NS(decision=decision,reason=reason,staff_reviewed=attested),self.req)

    def test_off_by_default_and_missing_reviewer(self):
        with patch.dict(os.environ,{},clear=True):
            self.assertEqual(inbox.main(),0)
            with self.assertRaises(inbox.IntakeError): self.ingest(item())
        with patch.dict(os.environ,{"SALUS_OBSERVATION_REVIEWER_IDS":"125"}):
            with self.assertRaises(inbox.IntakeError): self.ingest(item())

    def test_immutable_record_and_replay(self):
        self.assertEqual(self.ingest(item())["received"],1)
        self.assertEqual(self.ingest(item())["unchanged"],1)
        self.assertEqual(self.ingest(item(longAnswerField2="changed"))["held"],1)
        row=dict(self.db.execute("SELECT * FROM observations WHERE id=?",(self.oid(),)).fetchone())
        self.assertEqual((row["tenant_id"],row["status"],row["observed_at"],row["reported_urgency"]),
                         (1,"Awaiting review","","Unspecified"))
        self.assertEqual(row["narrative"],"Test only")
        self.assertEqual(row["reporter_contact"],"")
        self.assertEqual(len(self.events),1)
        snapshot=self.db.execute("SELECT snapshot_json FROM observation_events WHERE observation_id=?",
                                 (self.oid(),)).fetchall()
        self.assertEqual(len(snapshot),1)
        self.assertNotIn("DO NOT COPY",str(dict(snapshot[0])))
        self.assertNotIn("DO NOT COPY",str(row))

    def test_other_forms_malformed_or_mismatched_are_held(self):
        self.assertEqual(self.ingest(dict(item(),dataCollectionId="Forms/contact03"),
                    dict(item(),id="changed"),item(multiCheckboxField="invalid"),
                    item(longAnswerField2="z"*12001),item(timeField={"untrusted":True}))["held"],5)
        self.assertEqual(len(self.events),0)

    def test_review_required_before_triage_or_close(self):
        self.ingest(item())
        for name in ("acknowledge_observation","triage_observation","close_observation"):
            with self.assertRaises(fixture.Refused):
                self.app[name](self.oid(),NS(),self.req)
        for call in (lambda:self.decide(reason="  "),lambda:self.decide(attested=False),
                     lambda:self.decide("Route"),lambda:self.decide(reason="x"*1501)):
            with self.assertRaises(fixture.Refused):call()
        result=self.decide()
        self.assertEqual(result["status"],"Acknowledged")
        self.assertEqual(set(result),{"status","record_key","id"})
        with self.assertRaises(fixture.Refused):self.decide("Close")
        self.assertEqual(self.ingest(item())["unchanged"],1)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM observation_events WHERE observation_id=?",
                         (self.oid(),)).fetchone()[0],2)

    def test_close_and_replay(self):
        self.ingest(item())
        result=self.decide("Close")
        self.assertEqual(result["status"],"Closed")
        self.assertEqual(self.ingest(item())["unchanged"],1)
        with self.assertRaises(fixture.Refused): self.decide()

    def test_active_staff_and_explicit_review_assignment(self):
        self.ingest(item())
        self.assertEqual(self.app['observation_detail'](self.oid(),self.req).body["narrative"],"Test only")
        for role,clearance,allow in [("Auditor","Restricted","7"),("Contributor","Restricted","7"),
                ("Client Executive","Restricted","7"),("Program Owner","Standard","7"),
                ("Assessment Director","Restricted","8"),("Assessment Director","Restricted","")]:
            with self.subTest(role=role,assignment=allow),patch.dict(os.environ,{"SALUS_OBSERVATION_REVIEWER_IDS":allow}):
                fixture.Review.identity(self,role,clearance)
                self.assertNotIn(self.oid(),[r["id"] for r in self.app['list_observations'](self.req)])
                with self.assertRaises(fixture.Refused): self.app['observation_detail'](self.oid(),self.req)
                with self.assertRaises(fixture.Refused): self.decide()
        self.db.execute('DELETE FROM auth_sessions')
        with self.assertRaises(fixture.Refused): self.decide()

    def test_error_rolls_back(self):
        self.core.audit=lambda *args: (_ for _ in ()).throw(ValueError("simulated failure"))
        with self.assertRaises(ValueError):self.ingest(item())
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM observations WHERE intake_type='Wix'").fetchone()[0],0)

    def test_stalled_page_fails_closed(self):
        with self.assertRaises(inbox.IntakeError):
            inbox.collect(self.db,self.core,lambda q:dict(dataItems=[],pagingMetadata=dict(count=0,total=1)))

    def test_paged_reconciliation(self):
        def fetch(q):
            offset=q["query"]["paging"]["offset"]
            return dict(dataItems=[item(str(offset))],pagingMetadata=dict(offset=offset,count=1,total=2))
        self.assertEqual(inbox.collect(self.db,self.core,fetch)["received"],2)
        self.assertEqual(inbox.collect(self.db,self.core,fetch)["unchanged"],2)


if __name__=="__main__":
    unittest.main()
