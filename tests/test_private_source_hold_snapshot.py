import base64,copy,hashlib,json,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from tools import private_source_hold_snapshot as s
from tools import live_planning_evidence_search as helper
from tools import private_knowledge_manifest as m
from tools import private_source_hold_snapshot_payload as builder
from tools.private_source_hold_snapshot_console import completion_markers,EXPECTED,COMPARISONS

ROOT=Path(__file__).resolve().parents[1]
class Cursor:
    def __init__(self,rows):self.rows=rows
    def fetchone(self):return self.rows[0] if self.rows else None
    def fetchall(self):return self.rows

class Database:
    backend='postgres'
    def __init__(self,read_only='on',count=1):
        self.read_only,self.count=read_only,count
        self.calls=[];self.rolled_back=False;self.closed=False
    def execute(self,sql,params=()):
        self.calls.append((sql,params))
        if sql=='SHOW transaction_read_only':return Cursor([(self.read_only,)])
        if sql in s.COUNT_SQL:return Cursor([{'count':self.count}])
        if sql in s.METADATA_SQL:return Cursor([])
        if sql in s.CONTROL_SQL:return Cursor([])
        if sql==s.RECEIPT_SQL:return Cursor([])
        if sql.startswith(('BEGIN ','SET LOCAL ')):return Cursor([])
        raise AssertionError('Unexpected database statement')
    def rollback(self):self.rolled_back=True
    def close(self):self.closed=True

class SnapshotTests(unittest.TestCase):
    def session(self,**kwargs):return s.ReadOnlySession(Database(**kwargs),deadline=100,clock=lambda:0)
    def test_session_server_guard_and_no_commit_interface(self):
        conn=self.session()
        self.assertEqual(conn.inner.calls[0][0],'BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY')
        self.assertIn(('SHOW transaction_read_only',()),conn.inner.calls)
        self.assertFalse(hasattr(conn,'commit'))
    def test_write_and_function_escape_rejected_before_database(self):
        conn=self.session();n=len(conn.inner.calls)
        for sql in ['INSERT INTO m365_knowledge_consideration_receipts VALUES (?)','DELETE FROM m365_knowledge_holds',
                    'SELECT pg_terminate_backend(1)','SELECT pg_sleep(30)','SELECT * FROM users',
                    s.CONTROL_SQL[1]+'; UPDATE m365_knowledge_holds SET status=1']:
            with self.subTest(sql=sql),self.assertRaisesRegex(ValueError,'SNAPSHOT_SQL_SCOPE'):conn.execute(sql)
        self.assertEqual(len(conn.inner.calls),n)
    def test_wrong_receipt_filter_and_params_rejected(self):
        conn=self.session()
        with self.assertRaisesRegex(ValueError,'SNAPSHOT_PARAMETER_SCOPE'):conn.execute(s.RECEIPT_SQL,('%',))
        with self.assertRaisesRegex(ValueError,'SNAPSHOT_PARAMETER_SCOPE'):conn.execute(s.CONTROL_SQL[1],('x',))
    def test_server_not_read_only_fails(self):
        with self.assertRaisesRegex(ValueError,'SNAPSHOT_NOT_READ_ONLY'):self.session(read_only='off')
    def test_count_and_deadline_fail_closed(self):
        with self.assertRaisesRegex(ValueError,'SNAPSHOT_ROW_BOUND'):self.session(count=s.MAX_ROWS+1)
        with self.assertRaisesRegex(ValueError,'SNAPSHOT_DEADLINE'):s.ReadOnlySession(Database(),deadline=0,clock=lambda:1)
    def test_pinned_actual_control_helper_fits_fixed_query_scope(self):
        conn=self.session();proof=helper.protected_source_controls(conn)
        self.assertEqual(proof['counts'],{'holds':0,'paused_candidates':0,'protected_candidates':0,'bulk_controls':0,'extraction_controls':0})
        self.assertEqual(len(proof['sha256']),64)
    def test_read_rolls_back_and_closes_success(self):
        db=Database();result=s.read_database(lambda:db,helper,deadline=100,clock=lambda:0)
        self.assertTrue(db.rolled_back and db.closed)
        self.assertEqual(result['metadata'],{'candidate':[],'bulk':[],'hold':[]})
        self.assertEqual(result['existing_receipts'],[])
        self.assertFalse(any(sql.lstrip().upper().startswith(('INSERT','UPDATE','CREATE','DELETE')) for sql,_ in db.calls))
    def test_read_closes_after_constructor_failure(self):
        db=Database(read_only='off')
        with self.assertRaises(ValueError):s.read_database(lambda:db,helper,deadline=100,clock=lambda:0)
        self.assertTrue(db.rolled_back and db.closed)
    def test_read_closes_after_control_failure(self):
        db=Database();bad=SimpleNamespace(protected_source_controls=lambda conn:(_ for _ in ()).throw(ValueError('fail')))
        with self.assertRaises(ValueError):s.read_database(lambda:db,bad,deadline=100,clock=lambda:0)
        self.assertTrue(db.rolled_back and db.closed)
    def test_observed_drift_is_retained_without_false_equality(self):
        snapshots=[{'observed_at':'a','metadata':{'candidate':[{'source_etag':'old'}]},'protected_controls':{'sha256':'a'},'existing_receipts':[]},
                   {'observed_at':'b','metadata':{'candidate':[{'source_etag':'new'}]},'protected_controls':{'sha256':'b'},'existing_receipts':[]}]
        census=iter([{'ID123456':('v1','t1')},{'ID123456':('v2','t2')}])
        h=SimpleNamespace(source_census=lambda _:next(census))
        captured=[];seal=SimpleNamespace(seal=lambda p,*_:captured.append(p) or b'encrypted')
        with patch.object(s,'read_database',side_effect=snapshots):
            _,state=s.collect(None,None,h,seal,b'key',{'task':'fixture'},clock=lambda:0)
        self.assertEqual(set(state.values()),{False})
        self.assertEqual(captured[0]['new_consideration_receipts'],0)
        self.assertEqual(captured[0]['database_before'],snapshots[0])
    def test_incomplete_census_never_seals_or_retains(self):
        census=SimpleNamespace(source_census=lambda _:(_ for _ in ()).throw(ValueError('unavailable')))
        seal=SimpleNamespace(seal=lambda *_:self.fail('incomplete observation sealed'))
        with patch.object(s,'read_database',return_value={}):
            with self.assertRaises(ValueError):s.collect(None,None,census,seal,b'key',{},clock=lambda:0)
    def test_actual_encryption_has_no_plaintext_and_rejects_binding_drift(self):
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.hazmat.primitives import serialization
        key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
        private=key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption())
        public=key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo)
        payload={'source_name':'fictional-private-source','source_content_exported':False};binding={'run':'123','task':'fixture'}
        envelope=m.seal(payload,public,binding)
        self.assertNotIn(b'fictional-private-source',envelope)
        self.assertEqual(m.open_envelope(envelope,private,binding),payload)
        with self.assertRaisesRegex(ValueError,'ENVELOPE_SCOPE'):m.open_envelope(envelope,private,{'run':'124','task':'fixture'})

class ConsoleTests(unittest.TestCase):
    def valid(self,comparison='1'):
        return '\n'.join(['SOURCE_HOLD_SNAPSHOT_'+k+'='+v for k,v in EXPECTED.items()]+
            ['SOURCE_HOLD_SNAPSHOT_'+k+'='+comparison for k in COMPARISONS]+
            ['SOURCE_HOLD_SNAPSHOT_ENCRYPTED_BYTES=1234','SOURCE_HOLD_SNAPSHOT_ENCRYPTED_SHA256='+'a'*64])
    def test_repeated_progress_and_raw_source_never_echoed(self):
        result=completion_markers('SOURCE_HOLD_SNAPSHOT_STEP=database_before\nSOURCE_HOLD_SNAPSHOT_STEP=database_after\nSOURCE_HOLD_SNAPSHOT_TITLE=private\n'+self.valid())
        self.assertEqual(len(result),9)
        self.assertFalse(any(v=='private' for v in result.values()))
    def test_zero_comparison_remains_zero(self):
        result=completion_markers(self.valid('0'))
        self.assertEqual(result['SOURCE_HOLD_SNAPSHOT_PROTECTED_CONTROLS_EQUAL'],'0')
    def test_partial_conflicting_size_and_hash_fail(self):
        for text in ['SOURCE_HOLD_SNAPSHOT_STEP=database_after',self.valid()+'\nSOURCE_HOLD_SNAPSHOT_COMPLETE=0',
                     self.valid().replace('BYTES=1234','BYTES=0'),self.valid().replace('a'*64,'bad')]:
            with self.subTest(text=text[:40]),self.assertRaises(ValueError):completion_markers(text)

class BindingWorkflowTests(unittest.TestCase):
    def activation(self):return json.loads((ROOT/'deploy/azure/activations/source-hold-snapshot-20261128.json').read_text())
    def test_guarded_bytes_use_canonical_lf_on_all_platforms(self):
        for file in self.activation()['guarded_source_sha256']:
            self.assertNotIn(b'\r\n',(ROOT/file).read_bytes(),file)
    def test_exact_activation_compiles_and_binds_all_code(self):
        a=self.activation();result=builder.bundle(ROOT,a,'12345','1','a'*40)
        compile(base64.b64decode(result),'<test>','exec')
        self.assertNotIn(b'PRIVATE KEY',base64.b64decode(result))
    def test_rerun_wrong_operation_write_scope_and_code_drift_rejected(self):
        with self.assertRaises(ValueError):builder.bundle(ROOT,self.activation(),'12345','2','a'*40)
        for k,value in [('audit_receipt_insert_limit',4),('source_permission_changes',True),('operation','other')]:
            a=self.activation();a[k]=value
            with self.subTest(k=k),self.assertRaises(ValueError):builder.bundle(ROOT,a,'12345','1','a'*40)
        a=self.activation();a['guarded_source_sha256']['tools/private_source_hold_snapshot.py']='0'*64
        with self.assertRaisesRegex(ValueError,'SNAPSHOT_SOURCE_BINDING'):builder.bundle(ROOT,a,'12345','1','a'*40)
    def test_workflow_has_exact_gate_ownership_cleanup_and_no_rearm(self):
        import yaml
        path=ROOT/'.github/workflows/salus-source-hold-snapshot-20261128.yml'
        text=path.read_text();flow=yaml.load(text,Loader=yaml.BaseLoader)
        self.assertNotIn('workflow_dispatch',flow['on'])
        self.assertEqual(flow['on']['push']['paths'],['deploy/azure/activations/source-hold-snapshot-20261128.json'])
        self.assertEqual(flow['jobs']['authorize_scoped']['environment'],'salcapa-dev-approval')
        self.assertEqual(flow['jobs']['authorize_scoped']['if'],"github.event_name == 'push'")
        self.assertEqual(flow['jobs']['source_hold_snapshot']['needs'],'authorize_scoped')
        self.assertIn('tags.salusRunId',text)
        self.assertEqual(text.count('az containerapp job start '),1)
        self.assertNotIn('upload-artifact',text)
        self.assertIn('if: always()',text)
        for job in flow['jobs'].values():
            for step in job.get('steps',[]):
                for match in __import__('re').finditer(r'python (tools/[A-Za-z0-9_]+\.py)',step.get('run','')):
                    self.assertTrue((ROOT/match[1]).is_file(),match[1])

if __name__=='__main__':unittest.main()
