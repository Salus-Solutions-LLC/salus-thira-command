"""Real registered ASGI route with synthetic server-side session decisions.

No Entra, live session, production middleware or deployed-service acceptance.
No network listener: TestClient runs the registered module in process.
"""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import salcapa_material_processing as processing


class ApplicationLearningHTTPTests(unittest.TestCase):
    route = '/api/material-processing/derivatives/1/review'

    def setUp(self):
        self.connections = []
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(lambda: [conn.close() for conn in self.connections])
        self.path = Path(self.tmp.name) / 'http-fixture.sqlite'
        conn = self.db()
        conn.executescript('''
          CREATE TABLE tenants(id INTEGER PRIMARY KEY);
          CREATE TABLE materials(id INTEGER PRIMARY KEY, sensitivity TEXT);
          CREATE TABLE audit_log(id INTEGER PRIMARY KEY,ts TEXT,user_name TEXT,
            action TEXT,entity_type TEXT,entity_id INTEGER,detail TEXT,tenant_id INTEGER);
          INSERT INTO tenants VALUES(1);
          INSERT INTO tenants VALUES(2);
          INSERT INTO materials VALUES(1,'Standard');
        ''')
        conn.commit()
        conn.close()
        app = FastAPI()
        sessions = {
            'reviewer': {'actor': 'fixture-reviewer', 'tenant': 1, 'decide': True, 'clearance': True},
            'author': {'actor': 'fixture-author', 'tenant': 1, 'decide': True, 'clearance': True},
            'other-tenant': {'actor': 'fixture-other', 'tenant': 2, 'decide': True, 'clearance': True},
            'reader': {'actor': 'fixture-reader', 'tenant': 1, 'decide': False, 'clearance': True},
            'uncleared': {'actor': 'fixture-uncleared', 'tenant': 1, 'decide': True, 'clearance': False},
        }

        @app.middleware('http')
        async def synthetic_session(request, call_next):
            request.state.fixture_session = sessions.get(request.headers.get('x-fixture-session'))
            return await call_next(request)

        def session(request):
            value = request.state.fixture_session
            if value is None:
                raise HTTPException(401, 'Synthetic session required')
            return value

        def require(request, permission):
            if not session(request)['decide']:
                raise HTTPException(403, 'Fixture authority denied')

        def sensitivity(request, level):
            if not session(request)['clearance']:
                raise HTTPException(403, 'Fixture sensitivity denied')

        core = {
            'db': self.db, 'now': lambda: '2026-12-18T00:00:00Z',
            'actor': lambda r: session(r)['actor'], 'role': lambda r: 'fixture-reviewer',
            'tenant_id': lambda r: session(r)['tenant'], 'require': require,
            'require_sensitivity': sensitivity, 'protected_member_request': lambda r: False,
            'require_salus_component_authority': require,
            'security_event': lambda *args: None, 'clearance_level': lambda r: 0,
            'SENSITIVITY_LEVELS': {'Standard': 0}, 'storage': SimpleNamespace(),
            'collect_tenant_records': lambda *args: {}, 'validate_records': lambda *args: [],
            'replace_tenant_records': lambda *args: None,
        }
        processing.register_salcapa_material_processing(app, core)
        conn = self.db()
        self.insert_fixture(conn, 'material_processing_jobs', {
            'id': 1, 'job_key': 'fixture-job', 'tenant_id': 1,
            'source_material_id': 1, 'requested_by': 'fixture-author',
        })
        self.insert_fixture(conn, 'material_derivatives', {
            'id': 1, 'derivative_key': 'fixture-derivative', 'tenant_id': 1,
            'source_material_id': 1, 'processing_job_id': 1,
            'content_text': 'Neutral test content', 'review_status': 'Awaiting Human Review',
        })
        conn.commit()
        conn.close()
        self.client = TestClient(app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def db(self):
        # Test thread inspects closure after the ASGI worker has returned.
        conn = sqlite3.connect(self.path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        self.connections.append(conn)
        return conn

    @staticmethod
    def insert_fixture(conn, table, overrides):
        values = {r['name']: (0 if 'INT' in r['type'] else '')
                  for r in conn.execute('PRAGMA table_info(' + table + ')')}
        values.update(overrides)
        conn.execute('INSERT INTO ' + table + '(' + ','.join(values) + ') VALUES('
                     + ','.join('?' for _ in values) + ')', tuple(values.values()))

    def rows(self, table):
        conn = self.db()
        try:
            return [dict(row) for row in conn.execute('SELECT * FROM ' + table + ' ORDER BY id')]
        finally:
            conn.close()

    def review(self, token='reviewer', payload=None):
        return self.client.post(self.route,
            headers={'x-fixture-session': token} if token else {},
            json=payload if payload is not None else {
                'status': 'Human Reviewed', 'reason': 'PRIVATE FIXTURE REVIEW BASIS'})

    def unchanged(self):
        self.assertEqual(self.rows('material_derivatives')[0]['review_status'], 'Awaiting Human Review')
        self.assertEqual(self.rows('audit_log'), [])
        self.assertEqual(self.rows('material_derivative_events'), [])

    def test_registered_route_commits_review_and_private_free_observation(self):
        result = self.review()
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()['review_status'], 'Human Reviewed')
        self.assertIn('does not establish the truth', result.json()['authority_note'])
        audit = self.rows('audit_log')
        self.assertEqual(len(audit), 2)
        observation = json.loads(audit[1]['detail'])
        self.assertFalse(observation['qualified_lesson'])
        self.assertFalse(observation['automatic_reuse_allowed'])
        self.assertNotIn('PRIVATE FIXTURE', audit[1]['detail'])
        self.assertEqual(audit[1]['user_name'], 'fixture-reviewer')

    def test_anonymous_session_denied_without_writes(self):
        self.assertEqual(self.review(token=None).status_code, 401)
        self.unchanged()

    def test_authority_tenant_and_sensitivity_denied_without_writes(self):
        for token in ('reader', 'other-tenant', 'uncleared'):
            with self.subTest(token=token):
                self.assertEqual(self.review(token=token).status_code, 403)
                with self.assertRaises(sqlite3.ProgrammingError):
                    self.connections[-1].execute('SELECT 1')
                self.unchanged()

    def test_self_review_denied_without_writes(self):
        self.assertEqual(self.review(token='author').status_code, 409)
        self.unchanged()

    def test_repeat_request_does_not_duplicate_observation(self):
        self.assertEqual(self.review().status_code, 200)
        self.assertEqual(self.review().status_code, 409)
        self.assertEqual(len(self.rows('audit_log')), 2)

    def test_real_request_model_rejects_invalid_fields_and_states(self):
        for payload in ({'status': 'Qualified', 'reason': 'fixture'},
                        {'status': 'Human Reviewed', 'reason': ' '},
                        {'status': 'Human Reviewed', 'reason': 'fixture', 'qualified': True}):
            with self.subTest(payload=payload):
                self.assertEqual(self.review(payload=payload).status_code, 422)
                self.unchanged()

    def test_capture_failure_returns_safe_error_and_rolls_back(self):
        with patch('application_learning_observer.append_review_observation',
                   side_effect=RuntimeError('PRIVATE FAILURE CONTENT')):
            response = self.review()
        self.assertEqual(response.status_code, 500)
        self.assertNotIn('PRIVATE', response.text)
        self.unchanged()

    def test_rejection_is_observation_only(self):
        response = self.review(payload={'status': 'Rejected', 'reason': 'Neutral rejection'})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['review_status'], 'Rejected')
        observation = json.loads(self.rows('audit_log')[1]['detail'])
        self.assertFalse(observation['source_promoted'])
        self.assertFalse(observation['automatic_reuse_allowed'])
