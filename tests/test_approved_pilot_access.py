"""Only synthetic staff and assessments. No external identity or network calls."""
import ast
import hashlib
import json
import os
import secrets
import sqlite3
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Literal
from unittest.mock import patch

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Rejected(Exception):
    pass


class Routes:
    def post(self, path):
        return lambda fn: fn
    get = post


def isolated_application():
    # As in test_member_assignment_scope, skip module-level database initialization.
    source = ast.parse((Path(__file__).resolve().parents[1]/'app.py').read_text('utf-8-sig'))
    functions = set('''now _iso_now_dt _hash_token audit auth_context actor role require clearance_level
        require_sensitivity PilotAccessApproval PilotAccessConfirmation _pilot_review_digest
        _pilot_access_plan apply_pilot_access list_pilot_users'''.split())
    constants = {'ROLE_PERMISSIONS','SENSITIVITY_LEVELS','PROTECTED_MEMBER_ROLES'}
    nodes = [n for n in source.body
             if (isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in functions)
             or (isinstance(n,ast.Assign) and any(getattr(t,'id',None) in constants for t in n.targets))]
    if len(nodes) != len(functions)+len(constants):
        raise RuntimeError('Missing staff access policy definition')
    module = ModuleType('isolated_access')
    module.__dict__.update(app=Routes(), HTTPException=Rejected, Request=object, db=None,
                           AUTH_MODE=None, OIDC_PROVIDER_NAME=None, datetime=datetime, timezone=timezone,
                           os=os, json=json, secrets=secrets, hashlib=hashlib, Literal=Literal,
                           BaseModel=BaseModel, ConfigDict=ConfigDict, Field=Field, ValidationError=ValidationError)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'app.py','exec'),module.__dict__)
    return module


app = isolated_application()


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


class ApprovedAccessTest(unittest.TestCase):
    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'test.db'
        self.c = self.connect()
        self.addCleanup(self.c.close)
        self.c.executescript("""
            CREATE TABLE tenants (id INTEGER PRIMARY KEY, name TEXT, status TEXT);
            CREATE TABLE users (id INTEGER PRIMARY KEY, tenant_id INTEGER, username TEXT UNIQUE,
                display_name TEXT, email TEXT, identity_provider TEXT, external_subject TEXT,
                role TEXT, sensitivity_clearance TEXT, status TEXT, created_at TEXT, updated_at TEXT);
            CREATE TABLE audit_log (id INTEGER PRIMARY KEY, ts TEXT, user_name TEXT, action TEXT,
                entity_type TEXT, entity_id INTEGER, detail TEXT, tenant_id INTEGER);
            CREATE TABLE assessment_access (user_id INTEGER, assessment_id INTEGER);
            CREATE TABLE assessments (id INTEGER PRIMARY KEY, tenant_id INTEGER);
            CREATE TABLE auth_sessions (id INTEGER PRIMARY KEY, user_id INTEGER, token_hash TEXT,
                expires_at TEXT, last_seen_at TEXT);
            INSERT INTO tenants VALUES (5,'Example Enterprise','Active'), (6,'Separate Org','Active');
            INSERT INTO users VALUES
                (7,5,'a','Test Admin','admin@example.invalid','entra','actor-oid',
                 'System Administrator','Highly Sensitive','Active','start','a0'),
                (8,5,'b','Test Owner','owner@example.invalid','entra','target-oid',
                 'Program Owner','Standard','Active','start','b0'),
                (9,6,'c','Other Staff','other@example.invalid','entra','other-oid',
                 'Program Owner','Standard','Active','start','c0');
            INSERT INTO assessments VALUES (30,5);
        """)
        for uid in (7,8,9):
            self.session(uid)
        self.c.commit()
        self.plan = dict(change_id='test_12345', operation='grant', tenant_id=5, actor_id=7,
                         target_id=8, actor_subject_sha256=digest('actor-oid'),
                         target_subject_sha256=digest('target-oid'), expected_updated_at='b0',
                         starts_utc=int(time.time())-10, expires_utc=int(time.time())+900)
        self.enterContext(patch.dict(os.environ, {'SALUS_PILOT_ACCESS_APPROVAL': json.dumps(self.plan)}))
        self.enterContext(patch.multiple(app, db=self.connect, AUTH_MODE='oidc', OIDC_PROVIDER_NAME='entra'))
        self.review = self.rows()[1]['approved_access']['review']

    def session(self, uid):
        self.c.execute("INSERT INTO auth_sessions(user_id,token_hash,expires_at) VALUES(?,?,'2099-12-31T00:00:00Z')",
                       (uid, digest('fictional-' + str(uid))))
        self.c.commit()

    def request(self, uid=7):
        return SimpleNamespace(state=SimpleNamespace(), cookies={'salus_session':'fictional-' + str(uid)},
                               headers={'content-type':'application/json','sec-fetch-site':'same-origin'})

    def rows(self):
        return sorted(app.list_pilot_users(self.request()), key=lambda x:x['id'])

    def submit(self, uid=8, *, confirm=True, request=None):
        return app.apply_pilot_access(uid, app.PilotAccessConfirmation(review=self.review,confirm=confirm),
                                      request or self.request())

    def check_unchanged(self):
        self.assertEqual(tuple(self.c.execute("SELECT role,sensitivity_clearance FROM users WHERE id=8").fetchone()),
                         ('Program Owner','Standard'))
        self.assertEqual(self.c.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0], 0)
        self.assertEqual(self.c.execute("SELECT COUNT(*) FROM auth_sessions WHERE user_id=8").fetchone()[0], 1)

    def change(self, **values):
        os.environ['SALUS_PILOT_ACCESS_APPROVAL'] = json.dumps({**self.plan,**values})

    def test_grant_then_audited_restore(self):
        rows = self.rows()
        self.assertEqual([u['id'] for u in rows if 'approved_access' in u],[8])
        self.assertFalse(any('external_subject' in u or 'username' in u for u in rows))
        self.assertNotIn('target-oid',json.dumps(rows))
        cols = 'id,username,display_name,tenant_id,email,identity_provider,external_subject,status,created_at'
        before = list(self.c.execute('SELECT '+cols+' FROM users ORDER BY id'))
        saved = self.submit()
        with self.assertRaises(app.HTTPException):
            self.submit()
        self.assertEqual(before,list(self.c.execute('SELECT '+cols+' FROM users ORDER BY id')))
        self.assertEqual([r[0] for r in self.c.execute('SELECT user_id FROM auth_sessions ORDER BY user_id')],[7,9])
        with self.assertRaises(app.HTTPException):
            app.auth_context(self.request(8))
        self.session(8)
        admin = app.auth_context(self.request(7))
        target = app.auth_context(self.request(8))
        for key in ('role','clearance','tenant_id'):
            self.assertEqual(target[key],admin[key])
        for permission in ('admin','decide','read','write'):
            app.require(self.request(8),permission)
        app.require_sensitivity(self.request(8),'Highly Sensitive')
        self.assertEqual(self.rows()[1]['assessment_scope'],'organization')
        self.assertNotIn('approved_access',self.rows()[1])
        self.change(operation='restore',change_id='test_99999',expected_updated_at=saved['updated_at'])
        self.assertNotIn('approved_access',self.rows()[1])
        self.change(operation='restore',expected_updated_at=saved['updated_at'])
        self.review = self.rows()[1]['approved_access']['review']
        self.submit()
        self.assertEqual(before,list(self.c.execute('SELECT '+cols+' FROM users ORDER BY id')))
        self.assertEqual(self.rows()[1]['role'],'Program Owner')
        self.assertEqual(self.rows()[1]['sensitivity_clearance'],'Standard')
        self.assertNotIn('approved_access',self.rows()[1])
        with self.assertRaises(app.HTTPException):
            app.auth_context(self.request(8))
        self.session(8)
        for perm in ('admin','decide'):
            with self.assertRaises(app.HTTPException):
                app.require(self.request(8),perm)
        log = list(self.c.execute('SELECT * FROM audit_log ORDER BY id'))
        self.assertEqual([r['action'] for r in log],['PILOT_ADMIN_GRANT','PILOT_ADMIN_RESTORE'])
        self.assertTrue(all(r['tenant_id']==5 and r['entity_id']==8 and 'actor=7' in r['detail']
                            and '@' not in r['detail'] and 'target-oid' not in r['detail'] for r in log))
        self.change(expected_updated_at=self.rows()[1]['updated_at'])
        self.assertNotIn('approved_access',self.rows()[1])

    def test_concurrent_confirmations_commit_once(self):
        def apply_once(_):
            try:
                self.submit()
                return 'saved'
            except Rejected as exc:
                return exc.args[0]
        with ThreadPoolExecutor(max_workers=2) as workers:
            self.assertCountEqual(workers.map(apply_once,range(2)), ['saved',409])
        self.assertEqual(self.c.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0],1)

    def test_no_approval_or_bad_approval(self):
        for raw in ('','bad','{}'):
            with self.subTest(raw=raw):
                os.environ['SALUS_PILOT_ACCESS_APPROVAL']=raw
                self.assertFalse(any('approved_access' in u for u in self.rows()))
                with self.assertRaises(app.HTTPException):
                    self.submit()
                self.check_unchanged()
        for override in (dict(tenant_id=6),dict(actor_id=8),dict(target_id=7),dict(target_id=9),
                         dict(actor_subject_sha256=digest('other')),dict(target_subject_sha256=digest('other')),
                         dict(expected_updated_at='changed'),dict(expires_utc=1),dict(starts_utc=int(time.time())+100),
                         dict(expires_utc=int(time.time())+1810),dict(operation='restore'),dict(role='Auditor')):
            with self.subTest(override=override):
                self.change(**override)
                self.assertFalse(any('approved_access' in u for u in self.rows()))
                with self.assertRaises(app.HTTPException):
                    self.submit()
                self.check_unchanged()

    def test_no_client_selected_target_or_permission(self):
        for uid in (7,9,300):
            with self.subTest(uid=uid), self.assertRaises(app.HTTPException):
                self.submit(uid)
        for key,value in [('sec-fetch-site','cross-site'),('content-type','text/plain')]:
            req = self.request()
            req.headers[key]=value
            with self.assertRaises(app.HTTPException):
                self.submit(request=req)
        with self.assertRaises(app.HTTPException):
            self.submit(confirm=False)
        with self.assertRaises(app.HTTPException):
            self.submit(request=self.request(8))
        with self.assertRaises(ValueError):
            app.PilotAccessConfirmation(review=self.review,confirm=True,role='System Administrator')
        with patch.object(app,'AUTH_MODE','session'), self.assertRaises(app.HTTPException):
            self.submit()
        with patch.object(app,'OIDC_PROVIDER_NAME','other'), self.assertRaises(app.HTTPException):
            self.submit()
        self.check_unchanged()

    def test_stale_review_and_failed_audit(self):
        for sql in (
            "UPDATE users SET tenant_id=6 WHERE id=8",
            "UPDATE users SET display_name='Changed' WHERE id=8",
            "UPDATE users SET email='changed@example.invalid' WHERE id=8",
            "UPDATE users SET status='Disabled' WHERE id=8",
            "UPDATE users SET external_subject='' WHERE id=8",
            "UPDATE users SET external_subject='target-oid' WHERE id=9",
            "UPDATE users SET identity_provider='other' WHERE id=8",
            "UPDATE users SET updated_at='new' WHERE id=8",
            "UPDATE users SET sensitivity_clearance='Standard' WHERE id=7",
            "UPDATE tenants SET status='Disabled' WHERE id=5",
            "INSERT INTO assessment_access VALUES (8,30)",
        ):
            with self.subTest(sql=sql):
                self.c.execute(sql)
                self.c.commit()
                with self.assertRaises(app.HTTPException):
                    self.submit()
                self.check_unchanged()
                self.c.execute("UPDATE users SET tenant_id=5,display_name='Test Owner',email='owner@example.invalid',"
                               "status='Active',external_subject='target-oid',identity_provider='entra',updated_at='b0' WHERE id=8")
                self.c.execute("UPDATE users SET external_subject='other-oid' WHERE id=9")
                self.c.execute("UPDATE users SET sensitivity_clearance='Highly Sensitive' WHERE id=7")
                self.c.execute("UPDATE tenants SET status='Active' WHERE id=5")
                self.c.execute("DELETE FROM assessment_access")
                self.c.commit()
        with patch.object(app,'audit',side_effect=RuntimeError('simulated failure')), self.assertRaises(RuntimeError):
            self.submit()
        self.check_unchanged()


if __name__ == '__main__':
    unittest.main()
