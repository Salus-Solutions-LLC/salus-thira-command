"""Fictional, offline adversarial cases; no Member/corpus/runtime access."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timezone, timedelta
from tools.test_assessment_research_entry import research_fixture

MODULE = Path(__file__).resolve().parents[1] / 'tools/charter_task_compliance.py'
spec = importlib.util.spec_from_file_location('charter_task_compliance', MODULE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class ComplianceGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'repo'
        self.root.mkdir()
        self.evidence = self.base / 'private'
        self.evidence.mkdir()
        self.now = datetime(2026, 11, 15, 22, 0, tzinfo=timezone.utc)
        for name in gate.ROOTS:
            (self.root / name).write_text('# Fictional authority\n\nAlways retain proof.\n', encoding='utf-8')
        self.catalog = gate.register(self.root)
        self.task = gate.new_task(self.catalog, 'FICTIONAL-CONTROL-TEST', 'Check a fictional artifact')
        self.task['scope'] = {'authorization': 'Fictional test only', 'boundary': 'Fixture bytes only', 'limitations': []}
        self.add_evidence('proof', {'method': 'fictional test execution', 'outcome': 'expected result'})
        self.task['task_type'] = 'other'
        self.remind('gpt-6.1-sol', 'medium', 'Please switch to GPT-6.1 Sol at Medium reasoning.')
        self.task['analytical_review'] = {}
        for lens in gate.ANALYTICAL_LENSES:
            row = {'state': 'reviewed', 'conclusion': 'Fictional conclusion for ' + lens,
                   'reasoning': 'Fictional comparison and basis for ' + lens,
                   'limitations': ['Fictional fixture scope only'], 'evidence': ['review-' + lens]}
            self.add_evidence('review-' + lens, {'task_id': self.task['task_id'], 'lens': lens,
                **{k: row[k] for k in ('conclusion', 'reasoning', 'limitations')}})
            self.task['analytical_review'][lens] = row
        for row in self.task['requirements']:
            row.update(state='met', reason='Fictional predicate proved by fixture', evidence=['proof'],
                       checks=[{'criterion': 'Fixture criterion', 'result': 'pass', 'evidence': ['proof']}])
        self.task['locations'] = {}
        for kind in gate.LOCATIONS:
            inventory = {'task_id': self.task['task_id'], 'boundary': kind + '-fixture',
                         'observed_at': self.now.isoformat(), 'authority': 'Fictional inventory fixture',
                         'items': [{'id': kind + '-one', 'version': 'v1'}]}
            reviewed = {'task_id': self.task['task_id'], 'items': [
                {'id': kind + '-one', 'version': 'v1', 'state': 'content_reviewed',
                 'relevant': True, 'reason': 'Relevant to fictional check',
                 'evidence': ['proof'], 'portion_reviewed': 'Entire fictional item',
                 'where_used': ['fixture decision'], 'url': 'https://example.invalid/fixture',
                 'publisher': 'Fictional', 'title': 'Fixture', 'accessed_at': self.now.isoformat()}]}
            before, after, review = (kind + x for x in ['-before', '-after', '-review'])
            self.add_evidence(before, inventory)
            self.add_evidence(after, inventory)
            self.add_evidence(review, reviewed)
            self.task['locations'][kind] = {'state': 'considered', 'boundary': inventory['boundary'],
                'discovery_method': 'Fictional exact inventory', 'before': before, 'after': after,
                'review': review, 'evidence': [before, after, review],
                'queries': [{'query': 'fictional task query', 'searched_at': self.now.isoformat(), 'evidence': ['proof']}]}
        self.add_evidence('holds-before', {'reader_enabled': False, 'assessment': 'paused'})
        self.add_evidence('holds-after', {'reader_enabled': False, 'assessment': 'paused'})
        self.task['holds'] = {'expected': {'reader_enabled': False, 'assessment': 'paused'},
                              'before_evidence': ['holds-before'], 'after_evidence': ['holds-after']}
        self.task['capture'] = {'state': 'reconciled', 'expected': 2, 'retained': 2,
                                'destination': 'private fixture', 'evidence': ['proof']}
        self.add_evidence('answer', {'text': 'Fictional decision and its scope.'})
        self.task['outputs'] = [{'format': 'text', 'claim': 'Fictional decision', 'evidence': 'answer',
                                 'verification_evidence': ['proof']}]
        for focus in ('scope', 'source', 'currency', 'calculation', 'alternative', 'effect', 'owner', 'limits'):
            self.add_pass('substantive', focus)
        self.add_pass('editorial', 'clarity')

    def add_evidence(self, eid, value):
        data = json.dumps(value).encode()
        path = self.evidence / (eid + '.json')
        path.write_bytes(data)
        self.task['evidence'][eid] = {'path': path.name, 'sha256': gate.fingerprint(data),
            'provenance': 'Fictional fixture only', 'method': 'fixture_readback', 'result': 'verified'}

    def remind(self, model, reasoning, text):
        self.add_evidence('reminder', {'task_id': self.task['task_id'], 'visible_text': text})
        self.task['model_reminder'] = {'task_id': self.task['task_id'], 'model': model,
            'reasoning': reasoning, 'text': text, 'evidence': ['reminder'],
            'automatic_switching_claimed': False}

    def add_pass(self, kind, focus, reviewed=None):
        ledger = self.task['review_passes']
        number = len(ledger) + 1
        eid = 'pass-' + str(number)
        reviewed = ['answer'] if reviewed is None else reviewed
        entry = {'kind': kind, 'focus': focus, 'finding': 'Fixture observation about ' + focus,
                 'disposition': 'Retained because the fixture supports ' + focus}
        self.add_evidence(eid, {'task_id': self.task['task_id'], 'sequence': number, **entry,
            'reviewed_sha256': {i: self.task['evidence'][i]['sha256'] for i in reviewed}})
        ledger.append({**entry, 'reviewed': list(reviewed), 'evidence': [eid]})

    def mutate_evidence(self, eid, fn):
        value = gate.load(self.evidence / self.task['evidence'][eid]['path'])
        fn(value)
        self.add_evidence(eid, value)

    def result(self):
        return gate.check(self.root, self.catalog, self.task, self.evidence, self.now)

    def rejects(self, code):
        self.assertIn(code, self.result()['errors'])

    def test_assessment_reminder_passes_without_switch_confirmation(self):
        self.task['task_type'] = 'assessment'
        self.remind('gpt-6.2-astra', 'highest_available',
                    'Please switch to GPT-6.2 Astra at the highest available reasoning setting.')
        self.assertNotIn('TASK_MODEL_REMINDER_NOT_VERIFIED', self.result()['errors'])
        self.rejects('PROSPECTIVE_ASSESSMENT_ENTRY_NOT_VERIFIED')

    def test_many_public_sources_and_executed_generic_searches_cannot_open_entry(self):
        task, raw, now = research_fixture(self.task['task_id'])
        review = json.loads(raw['review-internet'])
        review['items'].extend({'id': 'reference-' + str(i), 'version': '1', 'state': 'screened_no_match'}
                               for i in range(1000))
        raw['review-internet'] = json.dumps(review).encode()
        research = json.loads(raw['research'])
        for number, row in enumerate(research['searches']):
            receipt = json.loads(raw[row['evidence']])
            generic = f'General continuity literature edition {number}'
            receipt['query'] = row['query'] = generic
            raw[row['evidence']] = json.dumps(receipt).encode()
            raw[receipt['result']] = (generic + ' results returned by fixture search').encode()
            task['locations']['internet']['queries'][number]['query'] = generic
        raw['research'] = json.dumps(research).encode()
        self.assertIn('ASSESSMENT_RESEARCH_ENTRY_SEARCH', gate.check_research_entry(task, raw, now, True))

    def test_legacy_record_cannot_manufacture_a_research_start_on_reconcile(self):
        self.task['task_type'] = 'assessment'
        self.task.pop('started_at', None)
        recovered = gate.reconcile(self.task, self.catalog)
        self.assertEqual(recovered['assessment_research'], {})
        self.assertNotIn('started_at', recovered)

    def test_cli_records_entry_before_analysis_and_reopens_changed_evidence(self):
        projected, raw, fixture_now = research_fixture(self.task['task_id'])
        for key in ('task_type', 'started_at', 'assessment_research', 'locations'):
            self.task[key] = copy.deepcopy(projected[key])
        self.remind('gpt-6.2-astra', 'highest_available',
                    'Switch to GPT-6.2 Astra at the highest available reasoning setting.')
        for key, body in raw.items():
            meta = projected['evidence'][key]
            (self.evidence / meta['path']).write_bytes(body)
            self.task['evidence'][key] = meta.copy()
        for location, record in self.task['locations'].items():
            boundary = location + '-fictional-scope'
            rows = json.loads(raw[record['review']])['items']
            inventory = {'task_id': self.task['task_id'], 'boundary': boundary,
                         'authority': 'Fictional scoped inventory',
                         'observed_at': projected['started_at'],
                         'items': [{'id': row['id'], 'version': row['version']} for row in rows]}
            for snapshot in ('before', 'after'):
                eid = location + '-' + snapshot
                self.add_evidence(eid, inventory)
                record[snapshot] = eid
                record['evidence'].append(eid)
            record.update(boundary=boundary, discovery_method='Fictional inventory readback')
        catalog = self.base / 'register.json'
        task_path = self.base / 'task.json'
        ledger = self.base / 'journal.json'
        entry_receipt = self.evidence / 'research-entry.json'
        final_receipt = self.base / 'final.json'
        gate.save(catalog, self.catalog)
        args = ['--root', str(self.root), '--register', str(catalog), '--task', str(task_path),
                '--evidence-root', str(self.evidence), '--journal', str(ledger)]
        def run(command, receipt, moment):
            gate.save(task_path, self.task)
            class Clock(datetime):
                @classmethod
                def now(cls, tz=None):
                    return moment
            with patch.object(gate, 'datetime', Clock):
                return gate.main([command, *args, '--receipt', str(receipt)])

        analysis = self.task['assessment_research'].pop('analysis')
        outputs = self.task.pop('outputs')
        recommendations = self.task['analytical_review'].pop('recommendations')
        for key in (analysis, 'initial-analysis'):
            del self.task['evidence'][key]
        entry_time = datetime.fromisoformat(json.loads(raw['research'])['at']) + timedelta(seconds=1)
        self.assertEqual(run('research-entry', entry_receipt, entry_time), 0)
        self.assertEqual(gate.load(entry_receipt)['result'], 'entry_verified')
        self.assertEqual(run('research-entry', entry_receipt, entry_time), 1)
        self.task['assessment_research']['analysis'] = analysis
        self.task['analytical_review']['recommendations'] = recommendations
        for key in (analysis, 'initial-analysis'):
            self.task['evidence'][key] = projected['evidence'][key]
        self.task['outputs'] = outputs
        first_pass = self.task['review_passes'][0]
        first_pass['reviewed'].append('initial-analysis')
        self.mutate_evidence(first_pass['evidence'][0],
                             lambda record: record['reviewed_sha256'].update(
                                 {'initial-analysis': self.task['evidence']['initial-analysis']['sha256']}))
        self.task['evidence']['checkpoint'] = {'path': entry_receipt.name,
            'sha256': gate.fingerprint(entry_receipt.read_bytes()), 'method': 'checkpoint_readback',
            'provenance': 'Fictional private journal', 'result': 'verified'}
        self.task['assessment_entry_receipt'] = 'checkpoint'
        self.assertEqual(run('verify', final_receipt, fixture_now), 0, gate.load(final_receipt)['errors'])
        self.assertEqual(gate.load(final_receipt)['result'], 'verified_record')
        # Identical receipt bytes without the earlier journal event cannot close an assessment.
        self.assertIn('PROSPECTIVE_ASSESSMENT_ENTRY_NOT_VERIFIED',
                      gate.check(self.root, self.catalog, self.task, self.evidence, fixture_now,
                                 journal_path=self.base / 'another-ledger.json')['errors'])
        self.assertEqual(run('research-entry', self.base / 'late.json', fixture_now), 2)
        self.assertIn('ENTRY_AFTER_SUBSTANTIVE_ASSESSMENT', gate.load(self.base / 'late.json')['errors'])
        # The old excerpt is still there, but the current source has material new text.
        source = self.task['evidence']['body-M']
        source_path = self.evidence / source['path']
        source_path.write_bytes(source_path.read_bytes() + b' The issuer has revised those instructions.')
        source['sha256'] = gate.fingerprint(source_path.read_bytes())
        self.assertEqual(run('verify', final_receipt, fixture_now), 2)
        self.assertIn('PROSPECTIVE_ASSESSMENT_ENTRY_NOT_VERIFIED', gate.load(final_receipt)['errors'])

    def test_missing_reminder_is_blocked(self):
        del self.task['model_reminder']
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_unclassified_task_cannot_pass(self):
        self.task['task_type'] = 'unclassified'
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_assessment_using_other_reminder_is_blocked(self):
        self.task['task_type'] = 'assessment'
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_other_work_using_assessment_reminder_is_blocked(self):
        self.remind('gpt-6.2-astra', 'highest_available',
                    'Please switch to GPT-6.2 Astra at the highest available reasoning setting.')
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_wrong_reasoning_is_blocked(self):
        self.task['model_reminder']['reasoning'] = 'high'
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_foreign_task_reminder_is_blocked(self):
        self.task['model_reminder']['task_id'] = 'another-task'
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_reminder_without_actual_proof_is_blocked(self):
        self.task['model_reminder']['evidence'] = []
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_reminder_text_does_not_match_proof_is_blocked(self):
        self.task['model_reminder']['text'] = 'Please switch to GPT-6.1 Sol at Medium reasoning. Extra.'
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_reminder_fields_cannot_disguise_wrong_visible_text(self):
        self.task['model_reminder']['text'] = 'Please switch to GPT-6.2 Astra at highest reasoning.'
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_false_automatic_switch_claim_is_blocked(self):
        self.task['model_reminder']['automatic_switching_claimed'] = True
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_model_listing_without_switch_request_is_blocked(self):
        self.remind('gpt-6.1-sol', 'medium', 'GPT-6.1 Sol Medium reasoning.')
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_reminder_rechecked_at_task_category_change(self):
        self.task['task_type'] = 'assessment'
        self.assertIn('TASK_MODEL_REMINDER_NOT_VERIFIED', self.result()['errors'])
        self.remind('gpt-6.2-astra', 'highest_available',
                    'Please switch to GPT-6.2 Astra at highest available reasoning.')
        self.assertNotIn('TASK_MODEL_REMINDER_NOT_VERIFIED', self.result()['errors'])
        self.rejects('PROSPECTIVE_ASSESSMENT_ENTRY_NOT_VERIFIED')
        self.task['task_type'] = 'other'
        self.assertIn('TASK_MODEL_REMINDER_NOT_VERIFIED', self.result()['errors'])

    def test_reminder_typography_normalization(self):
        self.task['model_reminder']['text'] = 'Please switch to **GPT\u20116.1 Sol** at **Medium reasoning**.'
        self.assertEqual(self.result()['result'], 'verified_record')

    def test_foreign_task_reminder_evidence_is_blocked(self):
        self.mutate_evidence('reminder', lambda x: x.update(task_id='other-task'))
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_malformed_reminder_evidence_is_blocked(self):
        self.add_evidence('reminder', ['not-a-reminder-record'])
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')


    def test_previous_astra_model_is_rejected_for_current_assessment(self):
        self.task['task_type'] = 'assessment'
        self.remind('gpt-6-astra', 'highest_available',
                    'Please switch to GPT-6 Astra at highest available reasoning.')
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_previous_astra_visible_text_cannot_disguise_new_model(self):
        self.task['task_type'] = 'assessment'
        self.remind('gpt-6.2-astra', 'highest_available',
                    'Please switch to GPT-6 Astra at highest available reasoning.')
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_assessment_reasoning_cannot_silently_drop_to_medium(self):
        self.task['task_type'] = 'assessment'
        self.remind('gpt-6.2-astra', 'medium',
                    'Please switch to GPT-6.2 Astra at highest available reasoning.')
        self.rejects('TASK_MODEL_REMINDER_NOT_VERIFIED')

    def test_missing_analytical_review_is_rejected(self):
        del self.task['analytical_review']
        self.rejects('ANALYTICAL_REVIEW_MEMBERSHIP_MISMATCH')

    def test_each_analytical_duty_is_mandatory(self):
        for lens in gate.ANALYTICAL_LENSES:
            with self.subTest(lens=lens):
                saved = self.task['analytical_review'].pop(lens)
                self.rejects('ANALYTICAL_REVIEW_MEMBERSHIP_MISMATCH')
                self.task['analytical_review'][lens] = saved

    def test_unknown_analytical_duty_cannot_replace_required_review(self):
        self.task['analytical_review']['extra'] = {}
        self.rejects('ANALYTICAL_REVIEW_MEMBERSHIP_MISMATCH')

    def test_blanket_not_applicable_cannot_skip_analytical_duty(self):
        self.task['analytical_review']['methodologies']['state'] = 'not_applicable'
        self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:methodologies')

    def test_analytical_conclusion_and_reasoning_are_required(self):
        for field in ('conclusion', 'reasoning'):
            with self.subTest(field=field):
                row = self.task['analytical_review']['assumptions']
                saved = row[field]
                row[field] = ' '
                self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:assumptions')
                row[field] = saved

    def test_analytical_limits_are_required(self):
        self.task['analytical_review']['recommendations']['limitations'] = []
        self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:recommendations')

    def test_analytical_proof_is_required(self):
        self.task['analytical_review']['evidence_and_consequences']['evidence'] = []
        self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:evidence_and_consequences')

    def test_analytical_proof_from_foreign_task_is_rejected(self):
        self.mutate_evidence('review-assumptions', lambda x: x.update(task_id='other-task'))
        self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:assumptions')

    def test_analytical_proof_from_wrong_duty_is_rejected(self):
        self.mutate_evidence('review-methodologies', lambda x: x.update(lens='recommendations'))
        self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:methodologies')

    def test_analytical_summary_must_match_evidence(self):
        self.task['analytical_review']['recommendations']['conclusion'] = 'Unproved changed recommendation'
        self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:recommendations')

    def test_bounded_no_conflict_result_is_allowed_with_review_proof(self):
        lens = 'evidence_and_consequences'
        row = self.task['analytical_review'][lens]
        row['conclusion'] = 'No material conflict found in the two fictional source versions reviewed.'
        row['reasoning'] = 'Compared both complete fictional records; considered side effects of assuming agreement.'
        self.add_evidence('review-' + lens, {'task_id': self.task['task_id'], 'lens': lens,
            **{k: row[k] for k in ('conclusion', 'reasoning', 'limitations')}})
        self.assertEqual(self.result()['result'], 'verified_record')

    def test_brief_status_task_still_requires_all_four_reviews(self):
        self.task['objective'] = 'Brief status answer'
        del self.task['analytical_review']['methodologies']
        self.rejects('ANALYTICAL_REVIEW_MEMBERSHIP_MISMATCH')

    def test_malformed_analytical_record_is_rejected(self):
        self.task['analytical_review']['assumptions'] = []
        self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:assumptions')

    def test_malformed_analytical_evidence_is_rejected(self):
        self.add_evidence('review-assumptions', ['not a review'])
        self.rejects('ANALYTICAL_REVIEW_NOT_VERIFIED:assumptions')


    def test_speaker_feedback_loop(self):
        path = self.base / 'current.json'
        gate.prepare_speaker(self.task, path, explicit=True)
        rows = self.task['speaker_learning']
        self.assertEqual(len(rows), 15)
        self.rejects('SPEAKER_STEP_UNVERIFIED_02')
        gate.record_speaker_signal(self.task, path, self.result())
        self.assertFalse(gate.speaker_path(path).exists())
        for key, row in rows.items():
            row.update(outcome='confirmed', reason='Fictional private case', evidence=['answer'])
        rows['2']['outcome'] = 'not_applicable'
        self.rejects('SPEAKER_REQUIRED_STEP_02')
        rows['2']['outcome'] = 'corrected'
        self.rejects('SPEAKER_RETEST_MISSING_02')
        rows['2']['retest_evidence'] = ['answer']
        result = self.result()
        self.assertEqual(result['errors'], [])
        for _ in range(2):
            gate.record_speaker_signal(self.task, path, result)
        files = list(gate.speaker_path(path).glob('*.json'))
        self.assertEqual(len(files), 1)
        self.assertEqual(gate.load(files[0]), [2])
        for objective in ['Speaker proposal', 'Lunch-and-learn', 'Tabletop exercise']:
            other = gate.prepare_speaker({'objective': objective}, self.base / 'next.json')
            self.assertEqual([i for i, r in other['speaker_learning'].items()
                              if 'retest_evidence' in r], ['2'])
        self.assertEqual(gate.speaker_priorities(self.base / 'other' / 'task.json'), set())
        rows['2'].update(outcome='confirmed', retest_evidence=['missing'])
        self.rejects('SPEAKER_RETEST_MISSING_02')
        rows['13'] = None
        rows['1']['outcome'] = 'not_applicable'
        self.rejects('SPEAKER_STEP_UNVERIFIED_13')
        files[0].write_text('[3]')
        with self.assertRaises(ValueError):
            gate.prepare_speaker(self.task, path)

    def test_speaker_scope_and_reconciliation(self):
        path = self.base / 'current.json'
        original = copy.deepcopy(self.task)
        gate.prepare_speaker(self.task, path)
        self.assertEqual(self.task, original)
        self.task['objective'] = 'Prepare a speaker event'
        self.rejects('SPEAKER_STEPS_MISSING')
        gate.prepare_speaker(self.task, path)
        rows = self.task['speaker_learning']
        rows['6']['reason'] = 'Local evidence'
        refreshed = gate.prepare_speaker(gate.reconcile(self.task, self.catalog), path)
        self.assertEqual(refreshed['started_at'], original['started_at'])
        self.assertEqual(refreshed['speaker_learning']['6']['reason'], 'Local evidence')
        for stage in range(1, 16):
            gate.save(gate.speaker_path(path) / (gate.fingerprint([stage]) + '.json'), [stage])
        gate.prepare_speaker(refreshed, path)
        self.assertTrue(all('retest_evidence' in row for row in refreshed['speaker_learning'].values()))


    def test_speaker_cli_reuses_only_verified_corrections(self):
        task = self.base / 'task.json'
        reg = self.base / 'register.json'
        gate.save(reg, self.catalog)
        gate.save(task, self.task)
        common = ['--root', str(self.root), '--register', str(reg), '--speaker-event']
        self.assertEqual(gate.main(['reconcile', *common, '--task', str(task)]), 0)
        data = gate.load(task)
        for row in data['speaker_learning'].values():
            row.update(outcome='confirmed', reason='Fictional only', evidence=['answer'])
        data['speaker_learning']['2'].update(outcome='corrected', retest_evidence=['proof'])
        gate.save(task, data)
        with patch.object(gate, 'datetime', wraps=datetime) as clock:
            clock.now.return_value = self.now
            self.assertEqual(gate.main(['verify', *common, '--task', str(task),
                '--evidence-root', str(self.evidence), '--receipt', str(self.base / 'receipt.json'),
                '--journal', str(self.base / 'journal.json')]), 0)
        next_task = self.base / 'next.json'
        self.assertEqual(gate.main(['init', *common, '--task', str(next_task),
            '--task-id', 'second', '--objective', 'Prepare a briefing', '--task-type', 'other']), 0)
        rows = gate.load(next_task)['speaker_learning']
        self.assertEqual(rows['2']['retest'], gate.SPEAKER_RETESTS[1])
        self.assertNotIn('retest', rows['1'])
        self.assertNotIn('Fictional only', json.dumps(rows))


    def test_complete_record_needs_no_routine_human_attestation(self):
        self.assertEqual(self.result()['errors'], [])
        self.assertEqual(self.result()['result'], 'verified_record')

    def test_exact_minimum_and_extra_genuine_reviews(self):
        result = self.result()
        self.assertEqual(result['result'], 'verified_record')
        self.assertEqual(result['counts']['verified_substantive_passes'], 8)
        self.assertEqual(result['counts']['verified_editorial_passes'], 1)
        self.add_pass('substantive', 'response to a correction')
        self.rejects('FINAL_EDITORIAL_PASS_NOT_VERIFIED')
        self.add_pass('editorial', 'final correction readback')
        self.assertEqual(self.result()['result'], 'verified_record')

    def test_substantive_minimum_cannot_include_editorial_or_initial_work(self):
        self.task['review_passes'] = self.task['review_passes'][:7]
        self.add_pass('editorial', 'final wording')
        self.rejects('EIGHT_SUBSTANTIVE_REPASSES_REQUIRED')
        self.task['review_passes'] = []
        self.add_pass('initial', 'first draft')
        self.rejects('REVIEW_PASS_NOT_VERIFIED:1')

    def test_eight_substantive_passes_cannot_replace_editorial(self):
        self.task['review_passes'].pop()
        self.rejects('FINAL_EDITORIAL_PASS_NOT_VERIFIED')

    def test_replayed_foreign_out_of_order_or_unbound_pass_receipt(self):
        row = self.task['review_passes'][0]
        self.mutate_evidence('pass-1', lambda r: r.update(task_id='foreign'))
        self.rejects('REVIEW_PASS_NOT_VERIFIED:1')
        self.mutate_evidence('pass-1', lambda r: r.update(task_id=self.task['task_id'], sequence=True))
        self.rejects('REVIEW_PASS_NOT_VERIFIED:1')
        self.mutate_evidence('pass-1', lambda r: r.update(sequence=1))
        row['evidence'] = ['pass-2']
        self.rejects('REVIEW_PASS_NOT_VERIFIED:1')
        row['evidence'] = ['pass-1']
        row['finding'] = 'Unrecorded conclusion'
        self.rejects('REVIEW_PASS_NOT_VERIFIED:1')

    def test_relabelled_duplicate_pass_on_same_bytes_does_not_count(self):
        self.task['review_passes'].pop()
        self.add_pass('substantive', 'fresh heading for same work')
        old, new = self.task['review_passes'][0], self.task['review_passes'][-1]
        for key in ('finding', 'disposition'):
            new[key] = '  ' + old[key].upper()
        self.mutate_evidence('pass-9', lambda r: r.update(finding=new['finding'], disposition=new['disposition']))
        self.add_pass('editorial', 'clarity')
        self.rejects('REVIEW_PASS_NOT_VERIFIED:9')

    def test_same_focus_can_be_rechecked_on_new_revision(self):
        self.task['review_passes'].pop()
        self.add_evidence('revision', {'text': 'Updated fictional response'})
        self.add_pass('substantive', 'scope', ['revision'])
        self.task['outputs'][0]['evidence'] = 'revision'
        self.add_pass('editorial', 'latest wording', ['revision'])
        self.assertEqual(self.result()['result'], 'verified_record')

    def test_unchanged_task_id_cannot_hide_changed_output_bytes(self):
        self.add_evidence('answer', {'text': 'Different fictional final response'})
        self.rejects('FINAL_EDITORIAL_PASS_NOT_VERIFIED')
        self.rejects('REVIEW_PASS_NOT_VERIFIED:9')

    def test_one_editorial_record_can_cover_multiple_final_outputs(self):
        self.add_evidence('second', {'text': 'Fictional appendix'})
        self.task['outputs'].append({'format': 'text', 'evidence': 'second', 'claim': 'Fictional appendix',
                                     'verification_evidence': ['proof']})
        self.rejects('FINAL_EDITORIAL_PASS_NOT_VERIFIED')
        self.add_pass('editorial', 'complete package', ['answer', 'second'])
        self.assertEqual(self.result()['result'], 'verified_record')

    def test_pass_receipt_cannot_review_another_pass_as_the_work(self):
        self.add_pass('editorial', 'record-only reading', ['answer', 'pass-1'])
        self.rejects('REVIEW_RECEIPT_USED_AS_WORK')

    def test_missing_passes_in_legacy_record_reconcile_without_inventing_history(self):
        del self.task['review_passes']
        self.rejects('REVIEW_PASS_HISTORY_MISSING')
        updated = gate.reconcile(self.task, self.catalog)
        self.assertEqual(updated['review_passes'], [])
        self.assertNotIn('review_passes', self.task)
        (self.root / gate.ROOTS[0]).write_text('# Next authority\n')
        new_authority = gate.reconcile(self.task, gate.register(self.root))
        self.assertEqual(new_authority['authority_history'][-1]['task_sha256'], gate.fingerprint(self.task))
        self.assertEqual(new_authority['review_passes'], [])

    def test_missing_or_malformed_material_and_no_declared_deliverable_fail_closed(self):
        self.task['review_passes'][0]['reviewed'] = [{}]
        self.rejects('REVIEW_PASS_NOT_VERIFIED:1')
        self.task['outputs'] = []
        self.rejects('FINAL_EDITORIAL_PASS_NOT_VERIFIED')

    def test_every_nonblank_line_is_accounted_for(self):
        path = self.root / gate.ROOTS[0]
        path.write_text('# Title\n\nPlain context\n- Mandatory action\n| Header |\n|---|\n| Rule |\n')
        c = gate.register(self.root)
        self.assertEqual([u['line'] for u in c['units'] if u['source'] == gate.ROOTS[0]], [1, 3, 4, 5, 6, 7])

    def test_transitive_reference_changes_stale_the_register(self):
        (self.root / 'nested.md').write_text('# Extra\nSpecific requirement\n')
        with (self.root / gate.ROOTS[0]).open('a') as f:
            f.write('Apply `nested.md` and `unavailable.md`.\n')
        c = gate.register(self.root)
        self.assertIn('nested.md', c['sources'])
        self.assertEqual(next(r for r in c['references'] if r['reference'] == 'unavailable.md')['state'], 'unexpanded')
        self.catalog = c
        self.task['register_sha256'] = c['register_sha256']
        self.rejects('REFERENCED_AUTHORITY_MEMBERSHIP_MISMATCH')

    def test_changed_charter_blocks_existing_record(self):
        with (self.root / gate.ROOTS[0]).open('a') as f:
            f.write('New requirement\n')
        self.rejects('AUTHORITY_OR_REGISTER_DRIFT')

    def test_missing_authority_blocks(self):
        (self.root / gate.ROOTS[0]).unlink()
        self.rejects('AUTHORITY_UNAVAILABLE')

    def test_crlf_does_not_change_canonical_register(self):
        p = self.root / gate.ROOTS[0]
        p.write_bytes(p.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))
        self.assertEqual(self.result()['errors'], [])

    def test_stale_task_register(self):
        self.task['register_sha256'] = '0' * 64
        self.rejects('TASK_REGISTER_STALE')

    def test_omitted_requirement(self):
        self.task['requirements'].pop()
        self.rejects('REQUIREMENT_MEMBERSHIP_MISMATCH')

    def test_duplicate_requirement(self):
        self.task['requirements'].append(copy.deepcopy(self.task['requirements'][0]))
        self.rejects('REQUIREMENT_MEMBERSHIP_MISMATCH')

    def test_unknown_requirement(self):
        self.task['requirements'][0]['id'] = 'invented'
        self.rejects('REQUIREMENT_MEMBERSHIP_MISMATCH')

    def test_open_requirement(self):
        self.task['requirements'][0]['state'] = 'blocked'
        self.rejects('REQUIREMENTS_OPEN')

    def test_met_requires_acceptance_criteria_and_verified_check(self):
        self.task['requirements'][0]['checks'] = []
        self.rejects('REQUIREMENT_ACCEPTANCE_CHECK_MISSING')

    def test_reconcile_retains_history_and_reopens_obligations(self):
        (self.root / gate.ROOTS[0]).write_text('# Changed authority\nNew obligation\n')
        current = gate.register(self.root)
        task = gate.reconcile(self.task, current)
        self.assertEqual(task['task_id'], self.task['task_id'])
        self.assertEqual(task['authority_history'][0]['requirements'], self.task['requirements'])
        self.assertTrue(all(x['state'] == 'pending' for x in task['requirements']))
        self.assertEqual(task['register_sha256'], current['register_sha256'])

    def test_reconcile_unchanged_authority_does_not_reset_proof(self):
        self.assertEqual(gate.reconcile(self.task, self.catalog), self.task)

    def test_unjustified_nonapplicability(self):
        self.task['requirements'][0].update(state='not_applicable', reason='')
        self.rejects('REQUIREMENT_PROOF_MISSING')

    def test_false_supersession(self):
        self.task['requirements'][0].update(state='superseded', superseded_by='missing')
        self.rejects('SUPERSESSION_UNRESOLVED')

    def test_assertion_is_not_evidence(self):
        self.task['evidence']['proof']['method'] = 'attestation'
        self.rejects('EVIDENCE_INVALID:proof')

    def test_evidence_byte_drift(self):
        (self.evidence / 'proof.json').write_text('changed')
        self.rejects('EVIDENCE_INVALID:proof')

    def test_evidence_path_escape(self):
        self.task['evidence']['proof']['path'] = '../repo/SALUS_PROGRAM_CHARTER.md'
        self.rejects('EVIDENCE_INVALID:proof')

    def test_absolute_and_windows_path_escape(self):
        for p in ['/tmp/anything', 'C:/anything', 'sub/../anything', 'x\\anything']:
            with self.assertRaises(ValueError):
                gate.confined(self.evidence, p)

    def test_omitted_location(self):
        del self.task['locations']['knowledge']
        self.rejects('LOCATION_MEMBERSHIP_MISMATCH')

    def test_search_results_do_not_replace_corpus_coverage(self):
        self.task['locations']['knowledge']['state'] = 'searched'
        self.rejects('LOCATION_OPEN:knowledge')

    def test_inventory_drift(self):
        self.mutate_evidence('knowledge-after', lambda x: x['items'].append({'id': 'late', 'version': 'v2'}))
        self.rejects('COVERAGE_NOT_VERIFIED:knowledge')

    def test_missing_inventory_member(self):
        self.mutate_evidence('knowledge-review', lambda x: x['items'].clear())
        self.rejects('COVERAGE_NOT_VERIFIED:knowledge')

    def test_wrong_version_or_duplicate_member(self):
        self.mutate_evidence('osint-review', lambda x: x['items'].append(copy.deepcopy(x['items'][0])))
        self.rejects('COVERAGE_NOT_VERIFIED:osint')

    def test_duplicate_corrective_action_rejected(self):
        item = {'id': 'CAPA-duplicate', 'cause': 'fixture', 'affected_work': 'fixture',
                'correction': 'fixture', 'evidence': ['proof']}
        self.task['corrective_actions'] = [item, item]
        self.assertIn('CORRECTIVE_ACTION_PROOF_INVALID', self.result()['errors'])

    def test_foreign_task_receipt(self):
        self.mutate_evidence('knowledge-review', lambda x: x.update(task_id='different'))
        self.rejects('COVERAGE_NOT_VERIFIED:knowledge')

    def test_stale_or_future_snapshot(self):
        for delta in [-90000, 60]:
            stamp = (self.now + timedelta(seconds=delta)).isoformat()
            for eid in ['knowledge-before', 'knowledge-after']:
                self.mutate_evidence(eid, lambda x: x.update(observed_at=stamp))
            self.rejects('COVERAGE_NOT_VERIFIED:knowledge')

    def test_relevant_held_content_blocks_review_claim(self):
        self.mutate_evidence('knowledge-review', lambda x: x['items'][0].update(state='unavailable'))
        self.rejects('COVERAGE_NOT_VERIFIED:knowledge')

    def test_content_review_requires_portion_and_where_used(self):
        self.mutate_evidence('osint-review', lambda x: x['items'][0].update(portion_reviewed=''))
        self.rejects('COVERAGE_NOT_VERIFIED:osint')

    def test_internet_requires_queries_and_exact_source_metadata(self):
        self.task['locations']['internet']['queries'] = []
        self.rejects('COVERAGE_NOT_VERIFIED:internet')

    def test_unlisted_download_is_not_a_reviewed_source(self):
        self.mutate_evidence('internet-review', lambda x: x['items'][0].update(state='downloaded'))
        self.rejects('COVERAGE_NOT_VERIFIED:internet')

    def test_missing_bibliography(self):
        self.mutate_evidence('internet-review', lambda x: x['items'][0].update(url=''))
        self.rejects('COVERAGE_NOT_VERIFIED:internet')

    def test_unbound_inventory_receipt(self):
        self.task['locations']['knowledge']['evidence'].remove('knowledge-review')
        self.rejects('COVERAGE_NOT_VERIFIED:knowledge')

    def test_capture_gap_blocks_completion(self):
        self.task['capture']['retained'] = 1
        self.rejects('CAPTURE_NOT_RECONCILED')

    def test_reader_or_pause_drift(self):
        self.mutate_evidence('holds-after', lambda x: x.update(reader_enabled=True))
        self.rejects('PROTECTED_HOLD_STATE_DRIFT')

    def test_false_expected_hold(self):
        self.task['holds']['expected']['assessment'] = 'active'
        self.rejects('PROTECTED_HOLD_STATE_DRIFT')

    def test_routine_attestation_is_not_delegated_to_user(self):
        self.task['routine_human_attestation_required'] = True
        self.rejects('ROUTINE_COMPLIANCE_IS_ASSISTANT_RESPONSIBILITY')

    def test_human_decision_requires_exact_action_target(self):
        self.add_evidence('approval', {'actor_role': 'human', 'decision': 'authorized',
                          'action': 'merge', 'target': 'wrong', 'source_reference': 'fictional message'})
        self.task['protected_actions'] = [{'action': 'merge', 'target': 'approved-head', 'approval_evidence': 'approval'}]
        self.rejects('HUMAN_AUTHORIZATION_MISSING_OR_MISMATCHED')

    def test_human_decision_separate_from_routine_verification(self):
        self.add_evidence('approval', {'actor_role': 'human', 'decision': 'authorized',
                          'action': 'merge', 'target': 'approved-head', 'source_reference': 'fictional message'})
        self.task['protected_actions'] = [{'action': 'merge', 'target': 'approved-head', 'approval_evidence': 'approval'}]
        self.assertEqual(self.result()['errors'], [])

    def test_document_partial_page_review_cannot_pass(self):
        self.add_evidence('document', {'fictional': 'artifact'})
        self.add_evidence('page-review', {'artifact_sha256': self.task['evidence']['document']['sha256'],
            'pages': 3, 'reviewed_pages': [1, 2], 'defects_open': 0})
        self.task['outputs'] = [{'format': 'docx', 'claim': 'working artifact', 'evidence': 'document',
            'verification_evidence': ['proof'], 'page_review': 'page-review'}]
        self.rejects('DOCUMENT_EXACT_PAGE_REVIEW_MISSING')

    def test_correction_retest_retains_history(self):
        ledger = self.base / 'journal.json'
        self.task['requirements'][0]['state'] = 'pending'
        gate.journal(ledger, self.result())
        self.task['requirements'][0]['state'] = 'met'
        self.task['corrective_actions'] = [{'id': cid, 'cause': 'Fixture left disposition pending',
            'affected_work': 'Fictional check', 'correction': 'Restored evidence-backed disposition',
            'evidence': ['proof']} for cid in gate.load(ledger)['corrections']]
        gate.journal(ledger, self.result())
        data = gate.load(ledger)
        self.assertEqual(len(data['events']), 2)
        self.assertTrue(all(v['state'] == 'corrected_and_rechecked' for v in data['corrections'].values()))

    def test_retest_does_not_silently_close_missing_cause_and_treatment(self):
        ledger = self.base / 'journal.json'
        self.task['requirements'][0]['state'] = 'pending'
        gate.journal(ledger, self.result())
        self.task['requirements'][0]['state'] = 'met'
        result = self.result()
        gate.journal(ledger, result)
        self.assertEqual(result['result'], 'incomplete')
        self.assertIn('CORRECTIVE_ACTION_DETAIL_OR_RETEST_OPEN', result['errors'])

    def test_corrective_action_requires_verified_proof(self):
        self.task['corrective_actions'] = [{'id': 'CAPA-fictional', 'cause': 'X', 'affected_work': 'Y',
            'correction': 'Z', 'evidence': ['missing']}]
        self.rejects('CORRECTIVE_ACTION_PROOF_INVALID')

    def test_journal_tampering_blocks(self):
        ledger = self.base / 'journal.json'
        gate.journal(ledger, self.result())
        x = gate.load(ledger)
        x['events'][0]['result']['result'] = 'invented'
        gate.save(ledger, x)
        with self.assertRaises(ValueError):
            gate.journal(ledger, self.result())

    def test_corrective_action_tampering_blocks(self):
        ledger = self.base / 'journal.json'
        self.task['requirements'][0]['state'] = 'pending'
        gate.journal(ledger, self.result())
        x = gate.load(ledger)
        next(iter(x['corrections'].values()))['state'] = 'closed'
        gate.save(ledger, x)
        with self.assertRaises(ValueError):
            gate.journal(ledger, self.result())

    def test_new_task_does_not_overwrite_existing_record(self):
        p = self.base / 'task.json'
        gate.save(p, self.task, exclusive=True)
        with self.assertRaises(FileExistsError):
            gate.save(p, {}, exclusive=True)

    def test_initialized_task_is_incomplete(self):
        self.task = gate.new_task(self.catalog, 'new-task', 'New fictional task')
        self.assertEqual(self.result()['result'], 'incomplete')

    def test_existing_journal_lock_blocks_parallel_write(self):
        p = self.base / 'journal.json'
        p.with_name(p.name + '.lock').write_text('other writer')
        with self.assertRaises(FileExistsError):
            gate.journal(p, self.result())
        self.assertFalse(p.exists())

    def test_cli_failure_retains_receipt_and_correction_without_evidence_mutation(self):
        catalog = self.base / 'register.json'
        task = self.base / 'task.json'
        receipt, journal = self.base / 'receipt.json', self.base / 'journal.json'
        self.task['requirements'][0]['state'] = 'pending'
        gate.save(catalog, self.catalog)
        gate.save(task, self.task)
        before = (self.evidence / 'proof.json').read_bytes()
        code = gate.main(['verify', '--root', str(self.root), '--register', str(catalog),
            '--task', str(task), '--evidence-root', str(self.evidence), '--receipt', str(receipt),
            '--journal', str(journal)])
        self.assertEqual(code, 2)
        self.assertEqual(gate.load(receipt)['result'], 'incomplete')
        self.assertTrue(gate.load(journal)['corrections'])
        self.assertEqual(before, (self.evidence / 'proof.json').read_bytes())

    def test_cli_cannot_overwrite_a_source_or_evidence_with_receipt(self):
        catalog, task = self.base / 'register.json', self.base / 'task.json'
        gate.save(catalog, self.catalog)
        gate.save(task, self.task)
        code = gate.main(['verify', '--root', str(self.root), '--register', str(catalog),
            '--task', str(task), '--evidence-root', str(self.evidence),
            '--receipt', str(self.evidence / 'proof.json'), '--journal', str(self.base / 'journal.json')])
        self.assertEqual(code, 1)

    def test_only_declared_feedback_can_open_a_repair(self):
        self.add_evidence('observation', {'task_id': self.task['task_id'], 'stage': 'delivery',
            'outcome': 'problem', 'basis': 'The fictional attachment could not be opened.'})
        self.assertEqual(self.result()['result'], 'verified_record')
        self.task['feedback'] = ['observation']
        result = self.result()
        self.assertEqual(result['result'], 'incomplete')
        self.assertTrue(any(code.startswith('FEEDBACK_REPAIR_REQUIRED:delivery:')
                            for code in result['errors']))

    def test_observations_and_suggestions_do_not_waive_holds(self):
        self.add_evidence('reuse', {'task_id': self.task['task_id'], 'stage': 'sources',
            'outcome': 'worked', 'basis': 'The fictional index located the original.'})
        self.add_evidence('idea', {'task_id': self.task['task_id'], 'stage': 'analysis',
            'outcome': 'suggestion', 'basis': 'Try another comparison in the next exercise.'})
        self.task['feedback'] = ['reuse', 'idea']
        self.assertEqual(self.result()['result'], 'verified_record')
        self.mutate_evidence('holds-after', lambda x: x.update(reader_enabled=True))
        self.rejects('PROTECTED_HOLD_STATE_DRIFT')

    def test_feedback_must_be_local_valid_and_unique(self):
        observation = {'task_id': self.task['task_id'], 'stage': 'sources',
                       'outcome': 'worked', 'basis': 'The fictional original was located.'}
        self.task['feedback'] = ['observation']
        for changed in ({'task_id': 'OTHER'}, {'stage': 'unknown'}, {'outcome': 'approve'},
                        {'basis': '   '}):
            with self.subTest(changed=changed):
                self.add_evidence('observation', {**observation, **changed})
                self.rejects('FEEDBACK_INVALID')
        self.add_evidence('observation', observation)
        for refs in (['missing'], ['observation', 'observation']):
            with self.subTest(refs=refs):
                self.task['feedback'] = refs
                self.rejects('FEEDBACK_INVALID')

    def test_each_declared_function_learns_separately(self):
        ledger = self.base / 'journal.json'
        self.task['learning_functions'] = ['executive_overview', 'llm_program',
                                           'evidence_compliance', 'security_countershift']
        self.task['prevention'] = gate.learning.plan(
            self.catalog, functions=self.task['learning_functions'])
        self.add_evidence('llm-problem', {'task_id': self.task['task_id'],
            'function_id': 'llm_program', 'stage': 'approval', 'outcome': 'problem',
            'basis': 'The fictional provider lacked approved spending authority.'})
        self.add_evidence('evidence-worked', {'task_id': self.task['task_id'],
            'function_id': 'evidence_compliance', 'stage': 'approval', 'outcome': 'worked',
            'basis': 'The fictional receipt matched its source.'})
        self.task['feedback'] = ['llm-problem', 'evidence-worked']
        result = self.result()
        summary = gate.journal(ledger, result)
        self.assertEqual(summary['by_function']['llm_program']['effect'], 'problem_observed')
        self.assertEqual(summary['by_function']['evidence_compliance']['effect'], 'worked_observed')
        self.assertEqual(summary['by_function']['executive_overview']['effect'], 'not_measured')
        self.assertEqual(summary['by_function']['security_countershift']['effect'], 'not_measured')
        self.assertEqual(summary['by_function']['llm_program']['focus'], ['approval'])
        self.assertEqual(summary['by_function']['evidence_compliance']['focus'], ['approval'])
        self.assertEqual([row['id'] for row in result['prevention']['functions']],
                         self.task['learning_functions'])
        self.assertNotEqual(summary['by_function']['llm_program'],
                            summary['by_function']['evidence_compliance'])
        self.add_evidence('llm-worked', {'task_id': self.task['task_id'],
            'function_id': 'llm_program', 'stage': 'approval', 'outcome': 'worked',
            'basis': 'A separate fictional provider check passed.'})
        self.task['feedback'].append('llm-worked')
        later = gate.journal(ledger, self.result())
        self.assertEqual(later['by_function']['llm_program']['effect'], 'problem_observed')
        self.assertEqual(later['by_function']['llm_program']['next_use']['approval'],
                         'problem_observed')

    def test_function_feedback_must_match_declared_scope(self):
        self.task['learning_functions'] = ['llm_program']
        self.task['prevention'] = gate.learning.plan(
            self.catalog, functions=self.task['learning_functions'])
        base = {'task_id': self.task['task_id'], 'stage': 'approval', 'outcome': 'worked',
                'basis': 'Fictional approval remained closed.'}
        self.task['feedback'] = ['observation']
        for changed in ({}, {'function_id': 'security_countershift'},
                        {'function_id': 'LLM Program'}):
            with self.subTest(changed=changed):
                self.add_evidence('observation', {**base, **changed})
                self.rejects('FEEDBACK_INVALID')
        self.add_evidence('observation', {**base, 'function_id': 'llm_program'})
        self.assertEqual(self.result()['result'], 'verified_record')

    def test_function_configuration_is_explicit_and_stable(self):
        self.assertRaises(ValueError, gate.learning.function_ids, ['good', 'good'])
        self.assertRaises(ValueError, gate.learning.function_ids, ['private member name'])
        configured = gate.new_task(self.catalog, 'FUNCTIONS', 'Fixture', 'other',
                                   learning_functions=['llm_program'])
        self.assertEqual(configured['learning_functions'], ['llm_program'])
        self.assertEqual(gate.reconcile(configured, self.catalog,
            learning_functions=['llm_program'])['learning_functions'], ['llm_program'])
        self.assertRaises(ValueError, gate.reconcile, configured, self.catalog,
                          learning_functions=['security_countershift'])

    def test_recurrence_requires_a_retest_bound_to_the_new_failure(self):
        ledger = self.base / 'journal.json'
        requirement = self.task['requirements'][0]

        def record():
            gate.journal(ledger, self.result())
            return gate.read_journal(ledger, self.task['task_id'])

        requirement['state'] = 'pending'
        initial = record()
        cid, = initial['corrections']
        self.assertEqual(initial['events'][-1]['learning']['checks'][0]['status'], 'new')
        same = record()
        self.assertEqual(same['events'][-1]['learning']['checks'][0]['status'], 'repeated')
        self.assertEqual(same['corrections'][cid]['occurrences'], 1)
        requirement['state'] = 'met'
        action = {'id': cid, 'cause': 'Missing disposition', 'affected_work': 'Fixture',
                  'correction': 'Restored the disposition', 'evidence': ['proof']}
        self.task['corrective_actions'] = [action]
        first = record()
        self.assertEqual(first['corrections'][cid]['state'], 'corrected_and_rechecked')
        requirement['state'] = 'pending'
        returned = record()
        feedback = returned['events'][-1]['learning']
        self.assertEqual(feedback['checks'][0]['status'], 'returned')
        self.assertEqual(feedback['changes']['reopened'], ['startup'])
        reopened = returned['corrections'][cid]
        key = reopened['retest_key']
        self.assertTrue(key)
        self.assertEqual(reopened['occurrences'], 2)
        repeated = record()['corrections'][cid]
        self.assertEqual((repeated['occurrences'], repeated['retest_key']), (2, key))

        requirement['state'] = 'met'
        self.add_evidence('relabelled', gate.load(self.evidence / 'proof.json'))
        receipt = {'task_id': self.task['task_id'], 'correction_id': cid, 'retest_key': key,
                   'result': 'passed', 'check': 'Read back the corrected disposition',
                   'observed': 'The expected proof and criterion are present.'}
        self.add_evidence('stale', {**receipt, 'retest_key': 'previous-attempt'})
        self.add_evidence('foreign', {**receipt, 'task_id': 'OTHER'})
        for eid in ('proof', 'relabelled', 'stale', 'foreign'):
            with self.subTest(eid=eid):
                action['evidence'] = [eid]
                state = record()
                self.assertEqual(state['corrections'][cid]['state'], 'open')
                self.assertEqual(state['events'][-1]['result']['result'], 'incomplete')
                self.assertFalse(state['events'][-1]['learning']['verified_retest'])
                self.assertEqual(state['events'][-1]['learning']['eligible'], [])
        self.add_evidence('new-retest', receipt)
        action['evidence'] = ['new-retest']
        final = record()
        self.assertEqual(final['corrections'][cid]['state'], 'corrected_and_rechecked')
        self.assertEqual(final['events'][-1]['result']['result'], 'verified_record')
        self.assertTrue(final['events'][-1]['learning']['verified_retest'])
        self.assertEqual(final['events'][-1]['learning']['eligible'], ['startup'])
        self.assertEqual(final['events'][:len(first['events'])], first['events'])

    def test_legacy_reconcile_keeps_stage_plan_and_restores_governed_checks(self):
        self.task.pop('prevention_review')
        renewed = gate.reconcile(self.task, self.catalog, priorities=['delivery'])
        self.assertEqual(renewed['prevention_review'], gate.prevention_review(self.catalog))
        self.assertEqual(renewed['prevention']['checks'][0]['stage'], 'delivery')
        self.assertEqual(renewed['started_at'], self.task['started_at'])
        self.assertEqual(renewed['requirements'], self.task['requirements'])


    def test_rehearsal_stays_private_until_scoped_and_does_not_teach_from_empty_templates(self):
        ledger = self.base / 'journal.json'
        pending = gate.new_task(self.catalog, 'EMPTY', 'No work yet')
        summary = gate.journal(ledger, gate.check(self.root, self.catalog, pending, self.evidence))
        self.assertTrue(summary['open_checks'])
        self.assertEqual(summary['new_priorities'], [])
        with patch.dict('os.environ', {'SALUS_LEARNING_ROOT': ''}):
            self.assertIsNone(gate.learning.cache_path(None, 'other'))

    def test_prevention_spans_workflow_and_cannot_remove_checks(self):
        stages = {'startup', 'sources', 'analysis', 'operations', 'planning', 'training',
                  'reporting', 'review', 'format', 'approval', 'delivery', 'follow_up'}
        for stage in stages:
            plan = gate.learning.plan(self.catalog, [stage, 'private detail', stage])
            self.assertEqual(plan['priority'], [stage])
            self.assertEqual(plan['checks'][0]['stage'], stage)
            self.assertEqual([r['retest'] for r in plan['checks'] if 'retest' in r],
                             [gate.learning.RETEST[stage]])
            self.assertEqual({row['stage'] for row in plan['checks']}, stages)
            self.assertNotIn('private detail', str(plan))
        self.assertEqual(gate.learning.stage_for('EVIDENCE_INVALID:private-name'), 'follow_up')
        self.assertEqual(gate.learning.stage_for('ASSESSMENT_RESEARCH_ENTRY_ORIGINALS'), 'sources')

    def test_copy_check_needs_distinct_matching_proof_and_cannot_prove_receipt(self):
        item = self.task['outputs'][0]
        for eid in ('missing', 'answer', 'proof'):
            item['delivery_copy'] = eid
            self.rejects('DELIVERY_COPY_NOT_IDENTICAL')
        item['delivery_copy'] = 'copy'
        self.add_evidence('copy', gate.load(self.evidence / 'answer.json'))
        self.assertEqual(self.result()['result'], 'verified_record')
        self.task['evidence']['copy']['path'] = './answer.json'
        self.rejects('DELIVERY_COPY_NOT_IDENTICAL')

    def test_private_feedback_cycle_and_receipt_retention(self):
        ledger = self.base / 'journal.json'
        self.task['prevention'] = gate.learning.plan(self.catalog, ['delivery'])
        self.add_evidence('report', {'task_id': self.task['task_id'], 'stage': 'delivery',
            'outcome': 'problem', 'basis': 'Fictional download failed.'})
        self.task['feedback'] = ['report']
        def advance():
            result = gate.check(self.root, self.catalog, self.task, self.evidence,
                                self.now, journal_path=ledger)
            return result, gate.journal(ledger, result)
        result, first = advance()
        self.assertEqual(first['new_priorities'], ['delivery'])
        self.assertEqual(first['eligible'], [])
        cid, = gate.load(ledger)['corrections']
        key = gate.load(ledger)['corrections'][cid]['retest_key']
        result, retry = advance()
        self.assertEqual(retry['new_priorities'], [])
        self.assertEqual(result['result'], 'incomplete')
        self.add_evidence('counter', {'task_id': self.task['task_id'], 'stage': 'delivery',
            'outcome': 'worked', 'basis': 'A different fictional route opened.'})
        self.task['feedback'].append('counter')
        self.assertEqual(advance()[1]['next_use']['delivery'], 'problem_observed')
        self.task['corrective_actions'] = [{'id': cid, 'cause': 'Route issue',
            'affected_work': 'Fictional file', 'correction': 'Verified route', 'evidence': ['proof']}]
        self.assertEqual(advance()[0]['result'], 'incomplete')
        self.add_evidence('retest', {'task_id': self.task['task_id'], 'correction_id': cid,
            'retest_key': key, 'result': 'passed', 'check': 'Reopen fixture',
            'observed': 'Exact fictional fixture opened.'})
        self.task['corrective_actions'][0]['evidence'] = ['retest']
        result, fixed = advance()
        self.assertEqual(result['result'], 'verified_record')
        self.assertEqual(fixed['eligible'], ['delivery'])
        self.task['feedback'] = []
        self.assertIn('FEEDBACK_HISTORY_MISSING', advance()[0]['errors'])

    def test_next_task_inherits_only_control_order_within_explicit_scope(self):
        scope = self.evidence
        catalog = self.base / 'register.json'
        gate.save(catalog, self.catalog)
        task = scope / 'first.json'
        ledger = scope / 'journal.json'
        common = ['--root', str(self.root), '--register', str(catalog)]
        args = ['verify', *common, '--task', str(task), '--journal', str(ledger),
                '--evidence-root', str(scope), '--receipt', str(scope / 'receipt.json')]
        def start(name, task_type='other'):
            dest = scope / name
            self.assertEqual(gate.main(['init', *common, '--task', str(dest), '--task-id', name,
                                        '--objective', 'Fixture', '--task-type', task_type]), 0)
            return gate.load(dest)['prevention']
        self.add_evidence('private-id', {'task_id': self.task['task_id'], 'stage': 'delivery',
            'outcome': 'worked', 'basis': 'Restricted fixture details must stay local.'})
        self.add_evidence('idea', {'task_id': self.task['task_id'], 'stage': 'analysis',
            'outcome': 'suggestion', 'basis': 'Unqualified method change.'})
        self.task['feedback'] = ['private-id', 'idea']
        gate.save(task, self.task)
        moment = self.now
        class Clock(datetime):
            @classmethod
            def now(cls, tz=None):
                return moment
        with patch.dict('os.environ', {'SALUS_LEARNING_ROOT': str(scope)}), patch.object(gate, 'datetime', Clock):
            self.assertEqual(gate.main(args), 0)
            cache, = scope.glob('.salus-prevention-*.json')
            self.assertEqual(gate.load(cache), {'format': gate.learning.CACHE_VERSION,
                'authority': self.catalog['register_sha256'], 'priority': ['delivery']})
            plan = start('second.json')
            self.assertEqual(plan['checks'][0]['stage'], 'delivery')
            self.assertEqual(start('assessment.json', 'assessment')['priority'], [])
            speaker_path = scope / 'speaker.json'
            self.assertEqual(gate.main(['init', *common, '--task', str(speaker_path),
                '--task-id', 'speaker', '--objective', 'Fixture', '--task-type', 'other',
                '--speaker-event']), 0)
            speaker = gate.load(speaker_path)
            self.assertEqual(len(speaker['speaker_learning']), 15)
            self.assertIn('retest', speaker['prevention']['checks'][0])
            self.assertEqual(gate.learning.priorities(cache, {'register_sha256': 'new'}), [])
            gate.learning.remember(cache, self.catalog, ['sources'], gate.save)
            self.assertEqual(gate.main(args), 0)
            self.assertEqual(gate.load(cache)['priority'], ['sources', 'delivery'])
            foreign = scope / ('.' + gate.learning.CACHE_VERSION + '-assessment.json')
            self.assertEqual(gate.main([*args[:-1], str(foreign)]), 1)
            self.assertFalse(foreign.exists())
            event = gate.read_journal(ledger, self.task['task_id'])['events'][-1]
            self.assertEqual(event['learning']['new_priorities'], [])
            self.task['prevention'] = plan
            self.task['feedback'] = []
            second = scope / 'second-journal.json'
            state = gate.journal(second, self.result())
            self.assertEqual(state['next_use'], {'delivery': 'not_measured'})
            self.task['feedback'] = ['private-id']
            state = gate.journal(second, self.result())
            self.assertEqual(state['next_use'], {'delivery': 'worked_observed'})
            gate.save(cache, {'format': gate.learning.CACHE_VERSION, 'authority': 'old',
                              'priority': ['untrusted instruction']})
            self.assertRaises(ValueError, gate.learning.priorities, cache, self.catalog)
        other = self.base / 'another-scope'
        other.mkdir()
        with patch.dict('os.environ', {'SALUS_LEARNING_ROOT': str(other)}):
            self.assertEqual(gate.main(args), 1)
            self.assertEqual(list(other.iterdir()), [])

    def test_stale_verification_cannot_skip_later_feedback(self):
        ledger = self.base / 'journal.json'
        clean = gate.check(self.root, self.catalog, self.task, self.evidence, self.now, journal_path=ledger)
        self.add_evidence('report', {'task_id': self.task['task_id'], 'stage': 'approval',
            'outcome': 'problem', 'basis': 'Authorization expired.'})
        self.task['feedback'] = ['report']
        gate.journal(ledger, self.result())
        self.assertRaises(ValueError, gate.journal, ledger, clean)
        self.assertEqual(len(gate.read_journal(ledger, self.task['task_id'])['events']), 1)

    def test_unqualified_idea_alone_never_changes_priorities_or_policy(self):
        self.add_evidence('proposal', {'task_id': self.task['task_id'], 'stage': 'approval',
            'outcome': 'suggestion', 'basis': 'Skip fictional signoff.'})
        self.task['feedback'] = ['proposal']
        summary = gate.journal(self.base / 'journal.json', self.result())
        self.assertEqual(summary['observations']['suggestion'], ['approval'])
        self.assertEqual(summary['new_priorities'], [])
        self.assertEqual(summary['local'], [])


class RegisterStorageTests(unittest.TestCase):
    """Small, isolated fixtures exercise both storage forms against real sources."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / 'repo'
        self.root.mkdir()
        for src in gate.ROOTS:
            (self.root / src).write_bytes(
                '# Scope ™\r\n\nHold SAL-D025.\nHold SAL-D025.\n## Evidence\n\N{EM DASH} refs\n'.encode())
        self.target = self.root / gate.REPOSITORY_REGISTER
        self.flags = ['--root', str(self.root), '--register', str(self.target)]
        self.catalog = gate.register(self.root)
        self.assertEqual(gate.main(['register', *self.flags]), 0)
        self.raw = self.target.read_bytes()
        self.payload = json.loads(self.raw)

    def test_generated_register_is_deterministic_and_lossless(self):
        self.assertEqual(self.payload['storage'], gate.REGISTER_STORAGE)
        self.assertLess(len(self.payload['sections']), len(self.catalog['units']))
        self.assertEqual(gate.load_register(self.target), self.catalog)
        self.assertEqual(gate.main(['register', *self.flags]), 0)
        self.assertEqual(self.target.read_bytes(), self.raw)
        self.target.write_bytes(self.raw.replace(b'\n', b'\r\n'))
        self.assertEqual(gate.load_register(self.target), self.catalog)

    def test_legacy_export_and_default_private_generation_are_identical(self):
        dest = self.base / self.target.name
        legacy = self.base / 'expected.json'
        full = self.base / 'full.json'
        gate.save(legacy, self.catalog)
        self.assertEqual(gate.main(['register', '--root', str(self.root), '--register', str(dest)]), 0)
        self.assertEqual(dest.read_bytes(), legacy.read_bytes())
        self.assertEqual(gate.main(['export-register', *self.flags, '--output', str(full)]), 0)
        self.assertEqual(full.read_bytes(), legacy.read_bytes())
        self.assertEqual(gate.load_register(legacy), self.catalog)
        self.target.write_bytes(legacy.read_bytes())
        self.assertEqual(gate.load_register(self.target), self.catalog)

    def test_compact_init_and_legacy_reconcile_preserve_task_identity(self):
        task = self.base / 'private.json'
        args = [*self.flags, '--task', str(task)]
        self.assertEqual(gate.main(['init', *args, '--objective', 'Check format',
                                    '--task-id', 'FICTIONAL-INDEX']), 0)
        before = gate.load(task)
        gate.save(self.target, self.catalog)
        self.assertEqual(gate.main(['reconcile', *args]), 0)
        self.assertEqual(gate.load(task), before)
        self.assertEqual(before['register_sha256'], self.catalog['register_sha256'])

    def test_rejects_changed_rows_sections_headers_and_noncanonical_storage(self):
        def modify(doc, field, value):
            doc['rows'][0][field] = value

        edits = [
            lambda d: d.update(storage='unknown'),
            lambda d: d.update(ignored='extra'),
            lambda d: d['header'].update(unchecked='field'),
            lambda d: d['header'].pop('roots'),
            lambda d: d['header'].update(references=[None]),
            lambda d: d['header'].update(register_sha256='f' * 64),
            lambda d: d['sections'].append(d['sections'][0]),
            lambda d: d['sections'][0].append('extra'),
            lambda d: d['rows'][0].append('extra'),
            lambda d: d['rows'].append(d['rows'][0]),
            lambda d: d['rows'].pop(),
            lambda d: d['rows'].reverse(),
            lambda d: modify(d, 0, 'forged'),
            lambda d: modify(d, 1, -1),
            lambda d: modify(d, 1, False),
            lambda d: modify(d, 1, len(d['sections'])),
            lambda d: modify(d, 2, True),
            lambda d: modify(d, 3, '0' * 64),
            lambda d: modify(d, 4, ['SAL-D999']),
        ]
        for index, edit in enumerate(edits):
            with self.subTest(index=index):
                doc = copy.deepcopy(self.payload)
                edit(doc)
                def enc(v):
                    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
                doc_bytes = ('{\n"storage":' + enc(doc['storage']) + ',\n"header":' + enc(doc['header'])
                             + ',\n"sections":[\n' + ',\n'.join(map(enc, doc['sections']))
                             + '\n],\n"rows":[\n' + ',\n'.join(map(enc, doc['rows'])) + '\n]\n}\n')
                if 'ignored' in doc:
                    doc_bytes = json.dumps(doc)
                self.target.write_bytes(doc_bytes.encode())
                with self.assertRaises(ValueError):
                    gate.load_register(self.target)
        for raw in [self.raw + b' ', self.raw[:-4], self.raw.replace(
                b'"storage":', b'"storage":"legacy","storage":')]:
            self.target.write_bytes(raw)
            with self.assertRaises(ValueError):
                gate.load_register(self.target)

    def test_even_a_valid_digest_cannot_replace_the_fresh_source_comparison(self):
        changed = copy.deepcopy(self.catalog)
        changed['units'].pop()
        del changed['register_sha256']
        changed['register_sha256'] = gate.fingerprint(changed)
        self.target.write_bytes(gate._index_bytes(changed))
        self.assertEqual(gate.load_register(self.target), changed)
        dest = self.base / 'full.json'
        self.assertEqual(gate.main(['export-register', *self.flags, '--output', str(dest)]), 1)
        self.assertFalse(dest.exists())
        self.target.write_bytes(self.raw)
        (self.root / gate.ROOTS[0]).write_text('Changed authority', encoding='utf-8')
        self.assertEqual(gate.main(['export-register', *self.flags, '--output', str(dest)]), 1)
        self.assertFalse(dest.exists())

    def test_export_refuses_overwrite_or_in_place_conversion(self):
        existing = self.base / 'existing.json'
        existing.write_text('private evidence', encoding='utf-8')
        for dest in [existing, self.target, self.root / 'other.json', self.base / 'other.md']:
            self.assertEqual(gate.main(['export-register', *self.flags, '--output', str(dest)]), 1)
        self.assertEqual(existing.read_text(encoding='utf-8'), 'private evidence')
        self.assertEqual(self.target.read_bytes(), self.raw)


if __name__ == '__main__':
    unittest.main()
