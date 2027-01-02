"""Fictional staff and mail transport only."""
from dataclasses import replace
from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import patch
from salcapa_staff_delivery import StaffRoute, Assignment, Delivery, staff_delivery, validate, NAMES

class Cases(TestCase):
    def setUp(self):
        self.first=StaffRoute(1,2,"a"*64,"one@example.test","00000000-0000-4000-8000-000000000001")
        self.other=StaffRoute(1,3,"b"*64,"two@example.test","00000000-0000-4000-8000-000000000002")
        self.rows=[self.first,self.other]

    def run_case(self, worker, actor, org="salus", change=None, valid=True):
        binding=Assignment(1,"profile",org,"https://example.test/",worker.mailbox,worker.workload,4102444800)
        item=Delivery(binding.scope,org,binding.entry,"d"*64,("article",),"daily",topic="test")
        program=NS(scope=binding.scope,sender=NS(binding=binding,verified_for=lambda *args:valid))
        gateway=NS(programs={org:program})
        def simulate(g,o,a,read):
            self.assertEqual(read(),item)
            if change: change()
            return read()==item
        with patch("salcapa_staff_delivery.deliver",side_effect=simulate):
            return staff_delivery(gateway,org,"fictional",lambda:self.rows,lambda:(actor() if callable(actor) else actor,item))

    def test_both_identities_all_channels(self):
        for person in self.rows:
            for org in NAMES:
                self.assertTrue(self.run_case(person,person,org))
    def test_no_fallback(self):
        for a,b in (self.rows,self.rows[::-1]):
            with self.assertRaises(ValueError):self.run_case(a,b)
    def test_ambiguous(self):
        for field in ("mailbox","subject_pin","user","workload"):
            with self.assertRaises(ValueError):validate([self.first,replace(self.other,**{field:getattr(self.first,field)})])
    def test_revoked_at_claim(self):
        with self.assertRaises(ValueError):self.run_case(self.other,self.other,change=self.rows.pop)
    def test_invalid_permission(self):
        with self.assertRaises(ValueError):self.run_case(self.first,self.first,valid=False)
    def test_unknown_identity(self):
        with self.assertRaises(ValueError):self.run_case(self.other,replace(self.other,tenant=7))

    def test_reassigned_during_claim(self):
        def change():
            self.rows[0] = replace(self.first,user=9,subject_pin="e"*64)
        with self.assertRaises(ValueError):
            self.run_case(self.first,lambda:self.rows[0],change=change)
