"""Isolate the application's actual handlers and schema. No startup, browser, or network."""
from __future__ import annotations

import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
from types import SimpleNamespace as NS
import unittest
import sys
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import salus_wix_observations as wix_inbox

SOURCE = Path(__file__).resolve().parents[1] / 'app.py'
TREE = ast.parse(SOURCE.read_text(encoding='utf8'), filename=str(SOURCE))
NAMES = set("""
    _wix_reviewer review_wix_observation
    actor role tenant_id require clearance_level require_sensitivity _hash_token
    protected_member_request require_salus_component_authority assessment_row_for_request
    _observation_internal_view _observation_member_view _observation_for_request
    _require_observation_authority _check_observation_route_scope observation_detail
    list_observations acknowledge_observation triage_observation route_observation
    close_observation _observation_event
    _observation_route_summary list_ops_requests list_intel_findings decide_ops_request
    require_protected_member_authority accessible_assessment_ids
""".split())
NOW = '2026-12-14T16:00:00Z'
TOKEN = 'synthetic-only'
SECRET = 'PRIVATE FIXTURE'


class Refused(Exception):
    @property
    def status_code(self):
        return self.args[0]


class Database(sqlite3.Connection):
    def close(self):
        # A fresh connection in the service corresponds to this in-memory fixture.
        pass


def isolated(db):
    env = dict(wix_inbox=wix_inbox,
        auth_context=lambda request: request.ctx,
        db=lambda: db, HTTPException=Refused,
        JSONResponse=lambda body,headers:NS(body=body, headers=headers),
        AUTH_MODE='oidc', hashlib=hashlib, datetime=datetime, json=json,
        _iso_now_dt=lambda: datetime(2026,12,14,16,tzinfo=timezone.utc),
        security_event=lambda *args:None, audit=lambda *args,**kwargs:None, now=lambda:NOW,
    )
    for node in TREE.body:
        if isinstance(node,ast.Assign):
            name=getattr(node.targets[0],'id','')
            if name in {'PROTECTED_MEMBER_ROLES','ROLE_PERMISSIONS','SENSITIVITY_LEVELS'}:
                env[name]=ast.literal_eval(node.value)
        if isinstance(node,ast.FunctionDef) and node.name in NAMES:
            node.decorator_list=[]
            exec(compile(ast.Module(body=[node],type_ignores=[]),str(SOURCE),'exec'),env)
        if isinstance(node,ast.FunctionDef) and node.name=='init_db':
            for stmt in node.body:
                if not isinstance(stmt,ast.Expr) or not isinstance(stmt.value,ast.Call):
                    continue
                call=stmt.value
                if (getattr(call.func,'attr','')=='executescript' and call.args
                        and isinstance(call.args[0],ast.Constant)):
                    db.executescript(call.args[0].value)
                if (getattr(call.func,'id','')=='ensure_column' and
                    [getattr(a,'value',None) for a in call.args[:2]]==['assessments','tenant_id']):
                    db.execute('ALTER TABLE assessments ADD COLUMN tenant_id '+call.args[2].value)
    return env


class Review(unittest.TestCase):
    def setUp(self):
        cfg=patch.dict('os.environ', {'SALUS_OBSERVATION_TENANT_ID':'1','SALUS_OBSERVATION_REVIEWER_IDS':'7'})
        cfg.start()
        self.addCleanup(cfg.stop)
        db=self.db=sqlite3.connect(':memory:',factory=Database)
        self.addCleanup(sqlite3.Connection.close,db)
        db.row_factory=sqlite3.Row
        self.app=isolated(db)
        db.executescript("""
            INSERT INTO tenants(id,name,slug,created_at) VALUES (1,'One','a',''),(2,'Two','b','');
            INSERT INTO users(id,tenant_id,username,password_hash,role,sensitivity_clearance,created_at,updated_at)
                VALUES (7,1,'example','','Assessment Director','Restricted','','');
            INSERT INTO assessments(id,tenant_id,name,organization,classification,created_at,updated_at)
                VALUES (11,1,'A','One','Restricted','',''),(12,1,'B','One','Standard','',''),
                       (21,2,'C','Two','Standard','','');
            INSERT INTO assessment_access(user_id,assessment_id,created_at) VALUES (7,11,'');
        """)
        db.execute("""INSERT INTO auth_sessions(user_id,token_hash,expires_at,created_at,last_seen_at)
                   VALUES (7,?,'2026-12-15T16:00:00Z','','')""",(self.app['_hash_token'](TOKEN),))
        for oid,tenant,kind in [(10,1,'Public'),(20,2,'Public'),(30,1,'Authenticated')]:
            db.execute("""INSERT INTO observations(id,tenant_id,record_key,intake_type,
              receipt_hash,reporter_choice,reporter_name,reporter_contact,report_on_behalf_of,
              title,narrative,location,observed_at,context,source_protection,triage_notes,
              created_by,created_at,updated_at,retention_until) VALUES (?,?,?,?,?,'Confidential Contact',
              ?,?,?,'Test title',?,'Test location',?,?,'Salus Restricted',?,?,?,?,'2033-12-14')""",
              (oid,tenant,'OBS-'+str(oid),kind,SECRET,SECRET,SECRET,SECRET,
               'Restricted narrative',NOW,'Restricted context',SECRET,SECRET,NOW,NOW))
        self.req=NS(state=NS(),cookies={'salus_session':TOKEN},ctx=dict(user_id=7,
            tenant_id=1,user=SECRET,role='Assessment Director',clearance='Restricted',auth_mode='oidc'))
        self.db.commit()

    def identity(self,role,clearance):
        self.req.ctx.update(role=role,clearance=clearance)
        self.db.execute("UPDATE users SET role=?,sensitivity_clearance=? WHERE id=7",(role,clearance))

    def read(self,oid=10):
        changes=self.db.total_changes
        try:
            return self.app['observation_detail'](oid,self.req)
        finally:
            self.assertEqual(changes,self.db.total_changes,'Review must not mutate application records')

    def denied(self,oid=10,code=403):
        with self.assertRaises(Refused) as err:
            self.read(oid)
        self.assertEqual(err.exception.args[0],code)
        self.assertNotIn(SECRET,str(err.exception))

    def test_authorized_staff_fields_and_cache(self):
        for mode in ['oidc','session']:
            self.app['AUTH_MODE']=self.req.ctx['auth_mode']=mode
            for role in ['Assessment Director','Lead Assessor','SME Assessor','Program Owner','System Administrator']:
                with self.subTest(mode=mode,role=role):
                    self.identity(role,'Restricted')
                    result=self.read()
                    self.assertEqual(set(result.body),{'id','record_key','title','narrative','location','observed_at',
                        'context','reported_urgency','source_protection','status','created_at'})
                    self.assertEqual(result.body['narrative'],'Restricted narrative')
                    self.assertNotIn(SECRET,json.dumps(result.body))
                    self.assertIn('no-store',result.headers['Cache-Control'])
                    self.assertEqual(result.headers['Vary'],'Cookie')
                    self.assertEqual(self.read(30).body['status'],'Submitted')

    def test_never_member_auditor_unknown_or_prototype(self):
        for role in ['Client Executive','Contributor','Auditor','Unknown']:
            self.identity(role,'Highly Sensitive')
            self.denied()
            self.denied(30)
        self.identity('System Administrator','Highly Sensitive')
        self.app['AUTH_MODE']=self.req.ctx['auth_mode']='prototype'
        self.denied()

    def test_clearance_and_tenant(self):
        self.denied(20,404)
        self.denied(999,404)
        self.req.state.level1a_report_tenant_id=2
        self.denied(20)
        del self.req.state.level1a_report_tenant_id
        for c in ['Standard','Unknown','']:
            self.identity('Assessment Director',c)
            self.denied()
        self.identity('Assessment Director','Highly Sensitive')
        self.db.execute("UPDATE observations SET source_protection='Unexpected'")
        self.denied()

    def test_session_and_recheck_at_response(self):
        self.req.cookies.clear()
        self.denied()
        self.req.cookies['salus_session']='different'
        self.denied()
        self.req.cookies['salus_session']=TOKEN
        check=self.app['_check_observation_route_scope']
        for sql in ["UPDATE users SET status='Inactive'","UPDATE users SET role='Contributor'",
                    "UPDATE users SET sensitivity_clearance='Standard'","UPDATE users SET tenant_id=2",
                    "DELETE FROM auth_sessions","UPDATE auth_sessions SET expires_at='2026-12-14T16:00:00Z'",
                    "UPDATE auth_sessions SET expires_at='invalid'","UPDATE auth_sessions SET expires_at='2026-12-18'"]:
            with self.subTest(sql=sql):
                def revoke(*args):
                    check(*args)
                    self.db.execute(sql)
                self.app['_check_observation_route_scope']=revoke
                with self.assertRaises(Refused):
                    self.app['observation_detail'](10,self.req)
                self.db.rollback()

    def test_queues_omit_source(self):
        for role in ['Contributor','Client Executive','Auditor','Program Owner','Assessment Director']:
            self.identity(role,'Standard')
            records=self.app['list_observations'](self.req)
            self.assertEqual({x['id'] for x in records},
                             {30} if role in ('Contributor','Client Executive') else {10,30})
            for x in records:
                self.assertFalse({'reporter_name','reporter_contact','created_by','receipt_hash',
                    'triage_notes','narrative','location','context'}.intersection(x))
                self.assertNotIn(SECRET,json.dumps(x))
        self.db.execute("UPDATE observations SET status='Routed',route_target='External Escalation',disposition=?",(SECRET,))
        self.identity('Client Executive','Standard')
        self.assertNotIn(SECRET,json.dumps(self.app['list_observations'](self.req)))

    def route(self,target):
        for f,values in [('acknowledge_observation',dict(reason='Reviewed')),
                ('triage_observation',dict(category='Operational',priority='Routine',assigned_to='Team',notes=SECRET)),
                ('route_observation',dict(target=target,assessment_id=11,member_summary='Summary',
                                          external_reference=SECRET,reason=SECRET))]:
            reply=self.app[f](10,NS(**values),self.req)
            self.assertNotIn(SECRET,json.dumps(reply))
        self.assertEqual(self.read().body['status'],'Routed')

    def test_normal_ack_triage_route_close(self):
        self.route('External Escalation')
        self.app['close_observation'](10,NS(disposition='Referred',reason=SECRET),self.req)
        self.assertEqual(self.read().body['status'],'Closed')
        self.assertEqual([r[0] for r in self.db.execute("SELECT event_type FROM observation_events ORDER BY version_no")],
                         ['Acknowledged','Triaged','Routed','Closed'])

    def wix_pending(self):
        self.db.execute("""UPDATE observations SET intake_type='Wix',title='Wix observation',
            status='Awaiting review',record_key='OBS-WX-0123456789ABCDEF01234567' WHERE id=10""")

    def wix_review(self,decision='Acknowledge'):
        return self.app['review_wix_observation'](10,NS(decision=decision,
            reason=SECRET,staff_reviewed=True),self.req)

    def test_wix_never_forwarded_by_existing_routes(self):
        self.wix_pending()
        self.wix_review()
        self.app['triage_observation'](10,NS(category='Operational',priority='Routine',
            assigned_to='Team',notes=SECRET),self.req)
        for target in ('SalINTEL','SalOPS','SalTHIRA','External Escalation'):
            for assessment in (None,11,12,21):
                with self.subTest(target=target,assessment=assessment):
                    before=self.db.total_changes
                    with self.assertRaises(Refused) as err:
                        self.app['route_observation'](10,NS(target=target,assessment_id=assessment,
                            member_summary='Reviewed summary',external_reference=SECRET,reason=SECRET),self.req)
                    self.assertEqual(err.exception.status_code,409)
                    self.assertIn('close',err.exception.args[1])
                    self.assertEqual(before,self.db.total_changes)
        self.assertEqual(self.read().body['status'],'Triaged')
        for table in ('intel_findings','ops_requests','reassessment_triggers'):
            self.assertEqual(self.db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0],0)
        self.identity('Client Executive','Restricted')
        self.assertEqual(self.app['list_ops_requests'](self.req),[])
        self.assertEqual(self.app['list_intel_findings'](self.req),[])

    def test_wix_triage_and_close_retain_reasons_only_in_restricted_history(self):
        self.wix_pending()
        logs=[]
        self.app['audit']=lambda *args:logs.append(args[1:])
        self.wix_review()
        self.app['triage_observation'](10,NS(category='Operational',priority='Routine',
            assigned_to='Private assignee',notes=SECRET),self.req)
        self.app['close_observation'](10,NS(disposition='Resolved',reason=SECRET),self.req)
        self.assertEqual(self.read().body['status'],'Closed')
        self.assertEqual([e[3] for e in logs],['Acknowledged',
            'Restricted observation triaged.','Restricted observation closed.'])
        self.assertEqual([x[0] for x in self.db.execute('SELECT reason FROM observation_events WHERE observation_id=10 ORDER BY version_no')],
                         [SECRET,SECRET,SECRET])
        self.identity('Client Executive','Restricted')
        self.assertNotIn(10,[x['id'] for x in self.app['list_observations'](self.req)])

    def test_wix_requires_source_review_and_unlinked_pending_record(self):
        self.wix_pending()
        self.db.execute("UPDATE observations SET routed_record_id=44 WHERE id=10")
        with self.assertRaises(Refused):
            self.wix_review()
        self.db.execute("UPDATE observations SET status='Submitted',routed_record_id=NULL WHERE id=10")
        with self.assertRaises(Refused):
            self.app['acknowledge_observation'](10,NS(reason=SECRET),self.req)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM observation_events').fetchone()[0],0)

    def test_existing_wix_links_need_matching_assessment_scope_in_queue(self):
        # Simulate an existing link independently of the blocked Wix route.
        self.route('SalOPS')
        self.db.execute("UPDATE observations SET intake_type='Wix' WHERE id=10")
        ids=lambda: {x['id'] for x in self.app['list_observations'](self.req)}
        self.assertIn(10,ids())
        self.db.execute("UPDATE assessment_access SET assessment_id=12 WHERE user_id=7")
        self.denied()
        self.assertEqual(ids(),{30})
        self.db.execute("UPDATE assessment_access SET assessment_id=11 WHERE user_id=7")
        self.db.execute("UPDATE assessments SET classification='Highly Sensitive' WHERE id=11")
        self.assertNotIn(10,ids())
        self.db.execute("DELETE FROM ops_requests")
        self.assertNotIn(10,ids())

    def test_historical_ops_copy_stays_internal(self):
        self.route('SalOPS')
        self.identity('Auditor','Highly Sensitive')
        entry=self.app['list_ops_requests'](self.req)[0]
        self.assertNotIn('description',entry)
        self.identity('Client Executive','Highly Sensitive')
        result=self.app['decide_ops_request'](entry['id'],NS(
            decision='Authorized',assigned_to='Team',reason='Approved'),self.req)
        self.assertNotIn('description',result)
        self.assertEqual(result['status'],'Authorized')
        self.assertIn('Restricted narrative',self.db.execute('SELECT description FROM ops_requests').fetchone()[0])

    def test_historical_intel_copy_stays_internal(self):
        self.route('SalINTEL')
        self.identity('Auditor','Highly Sensitive')
        self.assertNotIn('details',self.app['list_intel_findings'](self.req)[0])
        self.assertIn('Restricted narrative',self.db.execute('SELECT details FROM intel_findings').fetchone()[0])

    def test_intel_assessment_classification(self):
        self.route('SalINTEL')
        self.db.execute("UPDATE assessments SET classification='Sensitive' WHERE id=11")
        self.denied()
        self.identity('Assessment Director','Sensitive')
        self.assertEqual(self.read().body['id'],10)
        self.db.execute("UPDATE intel_findings SET source_locator='other observation'")
        self.denied()

    def test_salthira_reassignment(self):
        self.route('SalTHIRA')
        self.db.execute("UPDATE assessment_access SET assessment_id=12 WHERE user_id=7")
        self.denied()

    def test_salops_tenant_and_source(self):
        self.route('SalOPS')
        self.db.execute("UPDATE ops_requests SET tenant_id=2")
        self.denied()
        self.db.execute("UPDATE ops_requests SET tenant_id=1,assessment_id=21")
        self.denied()
        self.db.execute("DELETE FROM ops_requests")
        self.denied()

    def test_browser_logic(self):
        subprocess.run(['node',str(SOURCE.parent/'tests/test_observation_review.cjs')],check=True,timeout=15)


if __name__=='__main__':
    unittest.main()
