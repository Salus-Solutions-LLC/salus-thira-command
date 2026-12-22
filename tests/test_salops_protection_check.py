import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from salops_preparedness import register_salops_preparedness


class ProtectionCheckTests(unittest.TestCase):
    path = '/api/salops/preparedness/corrective-actions/example/protection-check'

    def setUp(self):
        self.filename = Path(self.enterContext(tempfile.TemporaryDirectory())) / 'test.db'
        self.app = FastAPI()
        register_salops_preparedness(self.app, {
            'db': self.db, 'now': lambda: '2026-12-21T12:00:00Z',
            'actor': lambda request: 'fictional-reviewer', 'role': lambda request: 'System Administrator',
            'tenant_id': lambda request: int(request.headers.get('x-tenant', '1')),
            'require': self.require, 'require_salus_component_authority': self.require,
            'protected_member_request': lambda request: request.headers.get('x-role') == 'member',
            'assessment_row_for_request': self.assessment,
            'require_sensitivity': self.sensitivity,
            'auth_context': lambda request: dict(role='System Administrator', auth_mode='oidc',
                                                  clearance='Highly Sensitive', user_id=1, tenant_id=1),
            'evidence_is_current': lambda row: not row['valid_until'] or row['valid_until'] >= '2026-12-21',
            'audit': lambda *args: None,
        })
        self.client = self.enterContext(TestClient(self.app))
        with closing(self.db()) as conn, conn:
            conn.executescript('''
                CREATE TABLE decisions (id INTEGER, assessment_id INTEGER, authority TEXT,
                    review_lifecycle_status TEXT, review_date TEXT);
                INSERT INTO decisions VALUES (1, 7, 'Fictional assigned decision maker','Current','2027-01-01');
                CREATE TABLE evidence (id INTEGER, assessment_id INTEGER, evidence_date TEXT,
                    sensitivity TEXT, lifecycle_status TEXT, verification_status TEXT, valid_until TEXT);
                INSERT INTO evidence VALUES
                    (1,7,'2026-12-01','Standard','Current','Verified',''),
                    (2,7,'2026-12-15','Standard','Current','Verified',''),
                    (3,7,'2026-12-17','Highly Sensitive','Current','Verified',''),
                    (4,8,'2026-12-18','Standard','Current','Verified',''),
                    (5,7,'2026-12-22','Standard','Current','Verified',''),
                    (6,7,'2026-12-20','Standard','Current','Pending','');
                CREATE TABLE discovery_library_revisions (tenant_id INTEGER, topic_key TEXT,
                    revision INTEGER, data_json TEXT);
                INSERT INTO discovery_library_revisions VALUES (1,'notification',1,'{"status":"ready"}');
                INSERT INTO salops_preparedness_corrective_actions
                    (id,tenant_id,assessment_id,title,description,owner,due_date,status,created_by,created_at,updated_by,updated_at)
                    VALUES ('example',1,7,'Notification','Check the backup path','Reviewer','20 December 2026',
                            'Awaiting Validation','fixture','fixture','fixture','fixture');
            ''')

    def db(self):
        conn = sqlite3.connect(self.filename)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def require(request, action):
        if request.headers.get('x-role') == 'anonymous' or (
                action != 'read' and request.headers.get('x-role') in ('member', 'viewer')):
            raise HTTPException(403)

    @staticmethod
    def assessment(request, assessment_id):
        if assessment_id != 7 or request.headers.get('x-deny-assessment'):
            raise HTTPException(404)

    @staticmethod
    def sensitivity(request, sensitivity):
        if sensitivity == 'Highly Sensitive' and request.headers.get('x-clearance', 'high') != 'high':
            raise HTTPException(403)

    def post(self, *, headers=None, **changes):
        data = dict(expected_revision=0, decision_id=1, decision='Improve', topic_key='notification',
                    topic_revision=1, risk_or_requirement='Message delivery interruption',
                    current_safeguard='Primary alert channel', acceptance_criterion='Nine of ten act in five minutes',
                    evidence_id=1, observation='Nine people acted', contrary_evidence='One missed the target',
                    effort='Thirty minutes', outcome='Met')
        return self.client.post(self.path, json={**data, **changes}, headers=headers)

    def test_readback_retry_and_later_check(self):
        self.assertEqual(self.client.get(self.path).json()['effectiveness'], 'Unverified')
        self.assertEqual(self.post().status_code, 200)
        self.assertEqual(self.post().json()['revision'], 1)
        saved = self.client.get(self.path).json()['saved_check']
        self.assertEqual(saved['topic_key'], 'notification')
        self.assertEqual(saved['observation'], 'Nine people acted')
        result = self.post(expected_revision=1, evidence_id=2, follow_up=True)
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()['effectiveness'], 'Target met at initial and follow-up checks')
        with closing(self.db()) as conn, conn:
            self.assertEqual(conn.execute('SELECT COUNT(*) FROM salops_preparedness_protection_checks').fetchone()[0], 2)
            self.assertEqual(conn.execute('SELECT COUNT(*) FROM salops_preparedness_events').fetchone()[0], 2)
            conn.execute("UPDATE evidence SET valid_until='2026-12-10' WHERE id=1")
        readback = self.client.get(self.path).json()
        self.assertEqual(readback['effectiveness'], 'Verification needs review')
        self.assertEqual(readback['saved_check']['evidence_id'], 2)

    def test_overdue_decision_and_withdrawn_topic(self):
        self.assertEqual(self.post().status_code, 200)
        with closing(self.db()) as conn, conn:
            conn.execute("UPDATE decisions SET review_date='2026-12-01'")
        self.assertEqual(self.post(expected_revision=1, evidence_id=2, follow_up=True).status_code, 422)
        self.assertEqual(self.client.get(self.path).json()['effectiveness'], 'Verification needs review')
        with closing(self.db()) as conn, conn:
            conn.execute("UPDATE decisions SET review_date='2027-01-01',review_lifecycle_status='Review Overdue'")
        self.assertEqual(self.post(expected_revision=1, evidence_id=2).status_code, 422)
        with closing(self.db()) as conn, conn:
            conn.execute("UPDATE decisions SET review_lifecycle_status='Current'")
            conn.execute('INSERT INTO discovery_library_revisions VALUES (?,?,?,?)',
                         (1, 'notification', 2, '{"status":"archived"}'))
        self.assertEqual(self.post(expected_revision=1, evidence_id=2).status_code, 422)
        self.assertEqual(self.client.get(self.path).json()['saved_check']['topic_revision'], 1)

    def test_contrary_result_and_stale_prior(self):
        self.assertEqual(self.post().status_code, 200)
        with closing(self.db()) as conn, conn:
            conn.execute("UPDATE evidence SET valid_until='2026-12-10' WHERE id=1")
        self.assertEqual(self.post(expected_revision=1, evidence_id=2, follow_up=True).status_code, 422)
        with closing(self.db()) as conn, conn:
            conn.execute("UPDATE evidence SET valid_until='' WHERE id=1")
        result = self.post(expected_revision=1, evidence_id=2, follow_up=True, outcome='Not met')
        self.assertEqual(result.json()['effectiveness'], 'Target not met')
        self.assertEqual(self.post(expected_revision=1, evidence_id=2, outcome='Mixed').status_code, 409)

    def test_scope_eligibility_and_release_boundary(self):
        for headers, status in (({'x-role':'anonymous'},403), ({'x-role':'viewer'},403),
                                ({'x-role':'member'},403), ({'x-tenant':'2'},404),
                                ({'x-deny-assessment':'yes'},404)):
            with self.subTest(headers=headers):
                self.assertEqual(self.post(headers=headers).status_code, status)
        for evidence_id in (4, 5, 6):
            self.assertEqual(self.post(evidence_id=evidence_id).status_code, 422)
        self.assertEqual(self.post(evidence_id=3, headers={'x-clearance':'low'}).status_code, 403)
        self.assertEqual(self.post(topic_revision=99).status_code, 422)
        self.assertEqual(self.post(evidence_id=3, headers={'x-clearance':'high'}).status_code, 200)
        self.assertEqual(self.client.get(self.path, headers={'x-clearance':'low'}).status_code, 403)
        self.assertEqual(self.client.get(self.path, headers={'x-role':'member'}).status_code, 404)
        with closing(self.db()) as conn, conn:
            conn.execute("UPDATE salops_preparedness_corrective_actions SET member_release_status='Released'")
        member = self.client.get(self.path, headers={'x-role':'member'}).json()
        self.assertEqual(set(member), {'effectiveness'})
