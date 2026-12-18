"""Actual endpoint function and audit helper, isolated from unavailable ASGI deps.
No HTTP/Entra/PostgreSQL or deployed-route acceptance is claimed by this harness.
"""
import ast,json,sqlite3,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from application_learning_observer import append_review_observation


class EndpointError(Exception):
    def __init__(self,status,detail):self.status_code=status


class ApplicationHookTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'test.sqlite'
        self.actor='fixture-reviewer';self.tenant=1;self.authorized=True
        conn=self.db()
        conn.executescript('''CREATE TABLE materials(id INTEGER PRIMARY KEY,sensitivity TEXT);
        CREATE TABLE material_processing_jobs(id INTEGER PRIMARY KEY,requested_by TEXT);
        CREATE TABLE material_derivatives(id INTEGER PRIMARY KEY,tenant_id INTEGER,source_material_id INTEGER,processing_job_id INTEGER,
          review_status TEXT,reviewed_by TEXT,reviewed_by_role TEXT,reviewed_at TEXT,review_basis TEXT,updated_at TEXT);
        CREATE TABLE material_derivative_events(id INTEGER PRIMARY KEY,tenant_id INTEGER,derivative_id INTEGER,event_type TEXT,from_status TEXT,to_status TEXT,reason TEXT,changed_by TEXT,changed_by_role TEXT,created_at TEXT);
        CREATE TABLE audit_log(id INTEGER PRIMARY KEY,ts TEXT,user_name TEXT,action TEXT,entity_type TEXT,entity_id INTEGER,detail TEXT,tenant_id INTEGER);
        INSERT INTO materials VALUES(1,'Standard');
        INSERT INTO material_processing_jobs VALUES(1,'fixture-author');
        INSERT INTO material_derivatives(id,tenant_id,source_material_id,processing_job_id,review_status)VALUES(1,1,1,1,'Awaiting Human Review');''')
        conn.commit();conn.close()
        source=Path(__file__).resolve().parents[1]/'salcapa_material_processing.py'
        tree=ast.parse(source.read_text(encoding='utf-8'))
        register=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='register_salcapa_material_processing')
        nodes=[n for n in register.body if isinstance(n,ast.FunctionDef)and n.name in ('audit','review_derivative')]
        for n in nodes:n.decorator_list=[]
        self.env={'Request':object,'DerivativeReviewIn':object,'HTTPException':EndpointError,
            'db':self.db,'now':lambda:'2026-12-18T00:00:00Z','actor':lambda req:self.actor,
            'role':lambda req:'fixture-authorized-reviewer','tenant_id':lambda req:self.tenant,
            'require':lambda *a:self.auth(),'require_salus_component_authority':lambda *a:self.auth(),
            'require_sensitivity':lambda *a:self.auth(),'security_event':lambda *a:None,
            'database_support':SimpleNamespace(DB_BACKEND='sqlite'),'public_derivative':dict}
        exec(compile(ast.Module(body=nodes,type_ignores=[]),'<actual review endpoint and helper>','exec'),self.env)

    def db(self):
        conn=sqlite3.connect(self.path);conn.row_factory=sqlite3.Row;return conn

    def auth(self):
        if not self.authorized:raise EndpointError(403,'denied')

    def run_review(self):
        return self.env['review_derivative'](1,SimpleNamespace(status='Human Reviewed',reason='PRIVATE FIXTURE BASIS'),object())

    def rows(self,table):
        conn=self.db()
        try:return [dict(x)for x in conn.execute('SELECT * FROM '+table)]
        finally:conn.close()

    def test_actual_endpoint_commits_review_and_candidate_observation_together(self):
        result=self.run_review();self.assertEqual(result['review_status'],'Human Reviewed')
        rows=self.rows('audit_log');self.assertEqual(len(rows),2)
        observation=json.loads(rows[1]['detail'])
        self.assertEqual(observation['state'],'candidate_observation')
        self.assertFalse(observation['qualified_lesson']);self.assertFalse(observation['source_promoted'])
        self.assertNotIn('PRIVATE',rows[1]['detail'])

    def test_capture_failure_rolls_back_review_and_audit(self):
        with patch('application_learning_observer.append_review_observation',side_effect=RuntimeError('fixture persistence failure')):
            with self.assertRaises(RuntimeError):self.run_review()
        self.assertEqual(self.rows('material_derivatives')[0]['review_status'],'Awaiting Human Review')
        self.assertEqual(self.rows('material_derivative_events'),[])
        self.assertEqual(self.rows('audit_log'),[])

    def test_existing_authority_and_tenant_denials_remain(self):
        self.authorized=False
        with self.assertRaises(EndpointError)as err:self.run_review()
        self.assertEqual(err.exception.status_code,403)
        self.authorized=True;self.tenant=2
        with self.assertRaises(EndpointError)as err:self.run_review()
        self.assertEqual(err.exception.status_code,403)
        self.assertEqual(self.rows('audit_log'),[])

    def test_self_review_and_repeat_review_do_not_create_learning(self):
        self.actor='fixture-author'
        with self.assertRaises(EndpointError):self.run_review()
        self.actor='fixture-reviewer';self.run_review()
        with self.assertRaises(EndpointError):self.run_review()
        self.assertEqual(len(self.rows('audit_log')),2)

    def test_observer_duplicate_and_foreign_tenant_guard(self):
        self.run_review();conn=self.db()
        append_review_observation(conn,tenant_id=1,actor=self.actor,source_audit_id=1,observed_at='time',dialect='sqlite')
        conn.commit();self.assertEqual(len(self.rows('audit_log')),2)
        with self.assertRaises(ValueError):append_review_observation(conn,tenant_id=2,actor=self.actor,source_audit_id=1,observed_at='time',dialect='sqlite')
        conn.close()

    def test_rollback_after_observation_leaves_no_partial_rows(self):
        conn=self.db();row=conn.execute("INSERT INTO audit_log(ts,user_name,action,entity_type,entity_id,detail,tenant_id)VALUES('time',?,'MATERIAL_DERIVATIVE_REVIEWED','material_derivative',1,'',1)",(self.actor,))
        append_review_observation(conn,tenant_id=1,actor=self.actor,source_audit_id=row.lastrowid,observed_at='time',dialect='sqlite')
        conn.rollback();conn.close();self.assertEqual(self.rows('audit_log'),[])
