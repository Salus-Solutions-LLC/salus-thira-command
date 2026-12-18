"""No services, live sessions, form submissions or notification sends."""
import json
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_observation_review as source
import test_wix_observation_pull as pull


class Notice(unittest.TestCase):
    ingest = pull.Pull.ingest
    identity = source.Review.identity

    def setUp(self):
        with patch.object(source, 'NAMES', source.NAMES | {'observation_alert'}):
            pull.Pull.setUp(self)

    def notice(self):
        before = self.db.total_changes
        result = self.app['observation_alert'](self.req)
        self.assertEqual(self.db.total_changes, before)
        self.assertEqual(result.headers, {'Cache-Control':'private, no-store','Vary':'Cookie'})
        data = result.body
        self.assertEqual(set(data), {'pending','revision','review'} if data['pending'] else {'pending'})
        if data['pending']:
            self.assertRegex(data['revision'], '^[0-9a-f]{24}$')
            for secret in [source.SECRET, source.TOKEN, 'OBS-WX-', 'Entrance', 'DO NOT COPY','Test only']:
                self.assertNotIn(secret, json.dumps(data))
        return data

    def denied(self, status=403):
        with self.assertRaises(source.Refused) as error:
            self.notice()
        self.assertEqual(error.exception.status_code,status)

    def test_import_replay_new_receipt_and_close(self):
        self.assertFalse(self.notice()['pending'])
        self.assertEqual(self.ingest(pull.item())['received'],1)
        first=self.notice()
        self.assertTrue(first['review'])
        self.assertEqual(self.ingest(pull.item())['unchanged'],1)
        self.assertEqual(first,self.notice())
        self.ingest(pull.item(),pull.item('two'))
        second=self.notice()
        self.assertNotEqual(first['revision'],second['revision'])
        ids=[r[0] for r in self.db.execute("SELECT id FROM observations WHERE intake_type='Wix' ORDER BY id DESC")]
        self.assertEqual(len(ids),2)
        for i,oid in enumerate(ids):
            self.app['review_wix_observation'](oid, NS(decision='Acknowledge',reason='Reviewed in test',staff_reviewed=True),self.req)
            self.assertEqual(self.notice(),second if i==0 else {'pending':False})
        self.ingest(pull.item(),pull.item('two'))
        self.assertFalse(self.notice()['pending'])
        self.assertEqual(len(self.events),2)

    def test_all_signed_in_staff_generic_only(self):
        self.ingest(pull.item())
        with patch.dict('os.environ',SALUS_OBSERVATION_REVIEWER_IDS='8'):
            for role in sorted(pull.inbox.ROLES | {'Auditor'}):
                self.identity(role,'Standard')
                data=self.notice()
                self.assertTrue(data['pending'])
                self.assertFalse(data['review'])
                self.assertFalse(any(r.get('intake_type')=='Wix' for r in self.app['list_observations'](self.req)))
                with self.assertRaises(source.Refused):
                    self.app['observation_detail'](31,self.req)
        for role in ('Contributor','Client Executive','Other'):
            self.identity(role,'Highly Sensitive')
            self.denied()

    def test_revoked_assignment_clearance_session_and_role(self):
        self.ingest(pull.item())
        self.assertTrue(self.notice()['review'])
        with patch.dict('os.environ',SALUS_OBSERVATION_REVIEWER_IDS='8'):
            self.assertFalse(self.notice()['review'])
        self.identity('Assessment Director','Standard')
        self.assertFalse(self.notice()['review'])
        self.db.execute("UPDATE users SET role='Contributor'")
        self.denied()
        self.identity('Assessment Director','Restricted')
        self.db.execute("UPDATE users SET status='Inactive'")
        self.denied()
        self.db.execute("UPDATE users SET status='Active'")
        self.db.execute("UPDATE auth_sessions SET expires_at='2025-05-03T10:00:00Z'")
        self.denied()
        self.db.execute("DELETE FROM auth_sessions")
        self.denied()

    def test_cross_organization_anonymous_and_prototype(self):
        self.ingest(pull.item())
        self.req.ctx['tenant_id']=2
        self.denied()
        self.req.ctx['tenant_id']=1
        with patch.dict('os.environ',SALUS_OBSERVATION_TENANT_ID=''):
            self.denied(503)
        self.req.ctx['auth_mode']='prototype'
        self.denied()
        self.req.ctx['auth_mode']='oidc'
        self.req.cookies.clear()
        self.denied()

    def test_held_exercise_other_tenant_and_routed_excluded(self):
        self.assertEqual(self.ingest(pull.item(longAnswerField=123))['held'],1)
        self.assertFalse(self.notice()['pending'])
        source.Review.wix_pending(self)
        self.db.execute("UPDATE observations SET record_key='OBS-WX-B805F9E5D10EBC3EF63B444F' WHERE id=10")
        self.assertFalse(self.notice()['pending'])
        source.Review.wix_pending(self)
        self.db.execute("UPDATE observations SET tenant_id=2 WHERE id=10")
        self.assertFalse(self.notice()['pending'])
        self.db.execute("UPDATE observations SET tenant_id=1,route_target='External Escalation' WHERE id=10")
        self.assertFalse(self.notice()['pending'])

    def test_failed_audit_never_announces_then_retry(self):
        with patch.object(self.core,'audit',side_effect=RuntimeError('Offline')):
            with self.assertRaises(RuntimeError):
                self.ingest(pull.item())
        self.assertFalse(self.notice()['pending'])
        self.ingest(pull.item())
        self.assertTrue(self.notice()['pending'])

    def test_session_rotation_changes_signal_and_rejects_previous_cookie(self):
        self.ingest(pull.item())
        first=self.notice()
        self.db.execute("UPDATE auth_sessions SET token_hash=?", (self.app['_hash_token']('rotated'),))
        self.denied()
        self.req.cookies['salus_session']='rotated'
        self.assertNotEqual(first['revision'],self.notice()['revision'])

    def test_two_staff_accounts_get_no_shared_reference(self):
        self.ingest(pull.item())
        prior=self.notice()
        self.db.execute("""INSERT INTO users(id,tenant_id,username,password_hash,role,
            sensitivity_clearance,created_at,updated_at) VALUES (9,1,'second','','Program Owner','Standard','','')""")
        self.db.execute("""INSERT INTO auth_sessions(user_id,token_hash,expires_at,created_at,last_seen_at)
            VALUES(9,?,'2026-12-15T16:00:00Z','','')""",(self.app['_hash_token']('second-session'),))
        self.req.ctx.update(user_id=9,role='Program Owner',clearance='Standard')
        self.denied()
        self.req.cookies['salus_session']='second-session'
        second=self.notice()
        self.assertTrue(second['pending'])
        self.assertFalse(second['review'])
        self.assertNotEqual(prior['revision'],second['revision'])
        self.assertFalse(any(r.get('intake_type')=='Wix' for r in self.app['list_observations'](self.req)))


if __name__ == '__main__':
    unittest.main()
