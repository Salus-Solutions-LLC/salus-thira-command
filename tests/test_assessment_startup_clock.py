"""Synthetic startup rehearsal; no real assessment or human approval implied."""
from copy import deepcopy
from datetime import datetime,timedelta
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from assessment_startup_clock import check_startup


class StartupClockTests(unittest.TestCase):
    def record(self):
        r=json.loads((ROOT/'templates/assessment_startup_record.json').read_text(encoding='utf-8'))
        r.update(task_id='SYNTHETIC-NOT-AN-ASSESSMENT',instruction_reference='fictional instruction',decision_unit='fictional bounded function',analyst_role='fictional analyst',capacity_evidence_reference='fictional capacity record',source_inventory_reference='fictional inventory',quality_record_reference='fictional open-quality record')
        r['clock'].update(accepted_at='2026-11-28T10:00:00-06:00',original_acceptance_at='2026-11-28T10:00:00-06:00',original_deadline_at='2026-11-29T10:00:00-06:00')
        return r

    def test_blank_form_is_not_ready(self):
        r=json.loads((ROOT/'templates/assessment_startup_record.json').read_text(encoding='utf-8'))
        result=check_startup(r,'2026-11-28T12:00:00-06:00')
        self.assertFalse(result['record_valid']);self.assertEqual(result['reader_state'],'disabled')

    def test_open_clock_does_not_grant_release_or_complete_reviews(self):
        r=self.record();result=check_startup(r,'2026-11-28T12:00:00-06:00')
        self.assertTrue(result['record_valid']);self.assertEqual(result['time_state'],'open_before_deadline')
        self.assertEqual(result['quality_state'],'open');self.assertEqual(result['startup_state'],'not_started')
        self.assertTrue(all(p['state']=='not_performed' for p in r['substantive_reviews']))
        self.assertEqual(r['release']['permission_to_send'],'not_granted')

    def test_original_clock_cannot_reset(self):
        r=self.record();r['clock']['accepted_at']='2026-11-28T11:00:00-06:00';r['clock']['original_deadline_at']='2026-11-29T11:00:00-06:00'
        result=check_startup(r,'2026-11-28T12:00:00-06:00')
        self.assertIn('ORIGINAL_CLOCK_DRIFT',result['errors'])

    def test_late_unreturned_work_is_a_breach(self):
        result=check_startup(self.record(),'2026-11-29T10:00:01-06:00')
        self.assertTrue(result['record_valid']);self.assertEqual(result['time_state'],'deadline_breached_no_return')

    def test_pending_qualification_and_missing_issue_authority_fail(self):
        r=self.record();r['quality_state']='verified_for_issue';r['release']['permission_to_send']='granted'
        result=check_startup(r,'2026-11-28T12:00:00-06:00')
        self.assertFalse(result['record_valid']);self.assertIn('QUALIFICATION_CONFLICT_WITH_ISSUE_QUALITY',result['errors']);self.assertIn('ISSUE_AUTHORITY_MISSING',result['errors'])


if __name__=='__main__':unittest.main()
