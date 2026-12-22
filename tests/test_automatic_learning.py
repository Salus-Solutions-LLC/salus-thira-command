"""Offline tests for SALUS-LEARN-001."""
import copy
from pathlib import Path
import tempfile
import unittest
from tools import charter_task_compliance as gate


def result(*codes, revision='a', stage='incomplete'):
    return dict(task_id='fictional', checked_at='2026-12-18', task_sha256='task',
                register_sha256=revision, result=stage, errors=list(codes))


class LearningTests(unittest.TestCase):
    def test_repeated_then_returning(self):
        row = result('REQUIREMENTS_OPEN')
        first = gate.learning_feedback([], row)
        self.assertEqual(first['checks'][0]['status'], 'new')
        history = [dict(result=row)]
        self.assertEqual(gate.learning_feedback(history, row)['checks'][0]['status'], 'repeated')
        history.append(dict(result=result('LOCATION_OPEN:knowledge')))
        feedback = gate.learning_feedback(history, row)
        self.assertEqual(feedback['checks'][0]['status'], 'returned')
        self.assertEqual(feedback['no_longer_observed'], ['LOCATION_OPEN:knowledge'])
        self.assertFalse(feedback['verified_retest'])

    def test_separate_stages_and_revisions(self):
        prior = [dict(result=result('x'))]
        for row in (result('x', revision='b'), result('x', stage='candidate_only'),
                    result('x', revision=None)):
            self.assertEqual(gate.learning_feedback(prior, row)['comparable_events'], 0)
        prior.append(dict(result=result('x', revision='b')))
        self.assertEqual(gate.learning_feedback(prior, result('x'))['comparable_events'], 0)

    def test_disappearance_is_not_closure(self):
        prior = [dict(result=result('x'))]
        self.assertFalse(gate.learning_feedback(prior, result())['verified_retest'])
        self.assertTrue(gate.learning_feedback(prior, result(stage='verified_record'))['verified_retest'])

    def test_tamper_detection_and_private_notes(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'journal.json'
            row = result('unknown')
            row['notes'] = 'private note'
            before = copy.deepcopy(row)
            gate.journal(path, row)
            state = gate.read_journal(path, 'fictional')
            self.assertEqual(row, before)
            learning = state['events'][0]['learning']
            self.assertNotIn('private note', str(learning))
            learning['checks'].clear()
            gate.save(path, state)
            with self.assertRaises(ValueError):
                gate.read_journal(path, 'fictional')

    def test_legacy_history_retained(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'journal.json'
            prior = dict(previous_sha256='0'*64, result=result('LOCATION_OPEN:knowledge'),
                         corrections_sha256=gate.fingerprint({}))
            prior['event_sha256'] = gate.fingerprint(prior)
            gate.save(path, dict(task_id='fictional', events=[prior], corrections={}))
            gate.journal(path, result('LOCATION_OPEN:knowledge'))
            events = gate.read_journal(path, 'fictional')['events']
            self.assertEqual(events[0], prior)
            self.assertEqual(events[1]['learning']['checks'][0]['prior_observations'], 1)

    def test_startup_reuses_checks_without_acceptance(self):
        catalog = dict(register_sha256='a', units=[], references=[])
        task = gate.new_task(catalog, 'a', 'fixture')
        review = task['prevention_review']
        self.assertEqual(review['state'], 'review_required')
        self.assertIn('LOCATION_OPEN:knowledge', review['checks'])
        review['checks'].clear()
        self.assertTrue(gate.PREVENTION)
        updated = gate.reconcile(task, dict(catalog, register_sha256='b'))
        self.assertEqual(updated['prevention_review']['register_sha256'], 'b')
        self.assertTrue(updated['prevention_review']['checks'])
        self.assertEqual(updated['started_at'], task['started_at'])
