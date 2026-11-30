import base64,copy,hashlib,json,re,tempfile,unittest
from pathlib import Path
from tools import private_source_hold_snapshot_transport8 as n
ROOT=Path(__file__).resolve().parents[1]
class NextSnapshotTests(unittest.TestCase):
 def config(self):return {'identity':{'type':'UserAssigned'},'properties':{'template':{'image':'fixture'},'configuration':{'enabled':False}}}
 def test_actual_bundle_preserves_frozen_reader_and_adds_fresh_execution_binding(self):
  encoded=n.bundle(ROOT,'123456789','1','a'*40);script=base64.b64decode(encoded).decode();compile(script,'<test>','exec')
  _,payload=n.unpack(script);a=json.loads((ROOT/n.ACT).read_text())
  self.assertEqual(payload['binding']['execution_activation_id'],'source-hold-transport8-20261130')
  self.assertEqual(payload['binding']['execution_activation_sha256'],n.sha(n.canonical((ROOT/n.ACT).read_bytes())))
  self.assertEqual(payload['binding']['execution_source_bindings'],a['guarded_sha256'])
  self.assertEqual(payload['binding']['run'],'123456789');self.assertEqual(payload['binding']['workflow_commit'],'a'*40)
  self.assertEqual(payload['activation'],json.loads((ROOT/n.OLD).read_text()))
  for row in payload['modules']:
   file={'salus_source_query_trace':'tools/source_hold_query_trace.py','salus_control_once':'tools/source_hold_control_once.py','salus_lossless_pack':'tools/source_hold_lossless_pack.py','salus_transport8':'tools/source_hold_transport8.py'}.get(row['name'])or n.old_builder(ROOT).MODULES[row['name']]
   self.assertEqual(base64.b64decode(row['source']),(ROOT/file).read_bytes())
  self.assertEqual(len(payload['modules']),8)
  self.assertIn("sys.modules['salus_source_query_trace'].connect_traced(lambda: sys.modules['salus_control_once'].connect_once(connect_database,snapshot),snapshot)",script)
  self.assertIn("sys.modules['salus_lossless_pack'].PackedManifest(sys.modules['salus_transport8'].TransportManifest(manifest))",script)
  self.assertNotIn('PRIVATE KEY',script)
 def test_consumed_attempt_bad_run_and_commit_rejected(self):
  for run,attempt,commit in [('1','2','a'*40),('x','1','a'*40),('1','1','bad')]:
   with self.subTest(run=run,attempt=attempt),self.assertRaises(n.Stopped):n.bundle(ROOT,run,attempt,commit)
 def test_new_source_and_parent_activation_drift_fail_closed(self):
  for target in ['.github/workflows/salus-source-hold-transport8-20261130.yml',n.OLD]:
   with tempfile.TemporaryDirectory()as d:
    dest=Path(d)
    for p in [n.ACT,*n.GUARDS]:
     q=dest/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes((ROOT/p).read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))
    n.activation(dest,'1','1','a'*40)
    with (dest/target).open('ab')as f:f.write(b'# drift')
    with self.assertRaisesRegex(n.Stopped,'SOURCE_DRIFT'):n.activation(dest,'1','1','a'*40)
 def test_scope_increase_or_unknown_field_rejected(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);p=root/n.ACT;p.parent.mkdir(parents=True)
   original=json.loads((ROOT/n.ACT).read_text())
   for key,value in [('max_encrypted_bytes',8000001),('database_writes',1),('max_execution_seconds',1800),('replica_retry_limit',1),('private_encrypted_file_create_limit',2),('extra',True)]:
    a=copy.deepcopy(original);a[key]=value;p.write_text(json.dumps(a))
    with self.subTest(key=key),self.assertRaisesRegex(n.Stopped,'ACTIVATION_SCOPE'):n.activation(root,'1','1','a'*40)
 def test_payload_shape_never_executes_or_accepts_injected_source(self):
  for script in ['payload = dangerous()','payload = {}','import os; os.system("bad")','payload = json.loads(zlib.decompress(base64.b64decode(123)))']:
   with self.subTest(script=script),self.assertRaises(n.Stopped):n.unpack(script)
 def test_provider_name_boundaries_and_actual_old_failure(self):
  self.assertFalse(n.valid_job_name('salcapa-source-hold-snapshot-b48224'))
  for value in ['a','a'*33,'1a','Aa','a-','a--b','a_b']:
   with self.subTest(value=value):self.assertFalse(n.valid_job_name(value))
  for value in ['ab','a'*32,'a-1',n.JOB_NAME]:self.assertTrue(n.valid_job_name(value))
  n.name_contract(ROOT)
 def test_template_name_drift_and_workflow_mismatch_stop(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d)
   for path in [n.TEMPLATE,'.github/workflows/salus-source-hold-transport8-20261130.yml']:
    dest=root/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/path).read_bytes())
   n.name_contract(root)
   target=root/n.TEMPLATE;target.write_text(target.read_text().replace(n.JOB_NAME,'other-name'))
   with self.assertRaisesRegex(n.Stopped,'JOB_TEMPLATE_NAME'):n.name_contract(root)
   target.write_bytes((ROOT/n.TEMPLATE).read_bytes())
   target=root/'.github/workflows/salus-source-hold-transport8-20261130.yml';target.write_text(target.read_text().replace('JOB='+n.JOB_NAME,'JOB=other-name',1))
   with self.assertRaisesRegex(n.Stopped,'WORKFLOW_JOB_NAME'):n.name_contract(root)
 def test_trace_failure_has_specific_slot_and_cause_without_raw_values(self):
  text='SOURCE_HOLD_QUERY_FAILURE_LABEL=METADATA_01\nSOURCE_HOLD_QUERY_FAILURE_CODE=STATEMENT_TIMEOUT\nSOURCE_HOLD_QUERY_SQLSTATE=57014\nSOURCE_HOLD_SNAPSHOT_FAILURE_CODE=UNCLASSIFIED\n'
  self.assertEqual(n.failure('RETENTION',text),'STATEMENT_TIMEOUT')
  self.assertEqual(n.trace_module().failure_evidence(text)['LABEL'],'METADATA_01')
 def test_unchanged_configs_pass(self):
  self.assertTrue(n.configs_equal(*(self.config()for _ in range(4))))
 def test_application_only_drift_is_rejected_when_worker_unchanged(self):
  before=self.config();after=copy.deepcopy(before);after['properties']['template']['image']='changed'
  self.assertFalse(n.configs_equal(before,after,self.config(),self.config()))
 def test_worker_only_drift_rejected(self):
  before=self.config();after=copy.deepcopy(before);after['properties']['configuration']['enabled']=True
  self.assertFalse(n.configs_equal(self.config(),self.config(),before,after))
 def test_identity_and_missing_configuration_rejected(self):
  before=self.config();after=copy.deepcopy(before);after['identity']['type']='SystemAssigned'
  self.assertFalse(n.configs_equal(before,after,self.config(),self.config()))
  for invalid in [{},{'identity':{},'properties':{}}]:
   with self.assertRaises(n.Stopped):n.configs_equal(invalid,self.config(),self.config(),self.config())
 def test_json_numeric_boolean_difference_does_not_false_match(self):
  before=self.config();after=copy.deepcopy(before);after['properties']['configuration']['enabled']=0
  self.assertFalse(n.configs_equal(before,after,self.config(),self.config()))
 def test_error_output_is_fixed_code_and_phase_only(self):
  self.assertEqual(n.failure('DEPLOYMENT','AuthorizationFailed secret source values'),'AuthorizationFailed')
  self.assertEqual(n.failure('REGISTRY','private unknown details'),'UNCLASSIFIED')
  with self.assertRaises(n.Stopped):n.failure('private source name','AuthorizationFailed')
 def test_safe_runtime_code_and_last_known_phase_survive_failure(self):
  text='private row\nSOURCE_HOLD_SNAPSHOT_STEP=database_before\nSOURCE_HOLD_SNAPSHOT_STEP=physical_before\nSOURCE_HOLD_SNAPSHOT_FAILURE_CODE=DESTINATION_BYTE_READBACK\n'
  self.assertEqual(n.failure('RETENTION',text),'DESTINATION_BYTE_READBACK')
  self.assertEqual(n.runtime_phase(text),'physical_before')
  self.assertEqual(n.failure('RETENTION','SOURCE_HOLD_SNAPSHOT_FAILURE_CODE=PRIVATE_SOURCE_TITLE'),'UNCLASSIFIED')
  self.assertIsNone(n.runtime_phase('SOURCE_HOLD_SNAPSHOT_STEP=private_source_title'))
  with self.assertRaises(n.Stopped):n.failure('RETENTION',text+'SOURCE_HOLD_SNAPSHOT_FAILURE_CODE=SNAPSHOT_ROOT\n')
 def test_missing_duplicate_wrong_root_and_auth_inputs_fail_before_deployment(self):
  original=self.config();env=[{'name':k,'value':'fixture'}for k in n.WORKER_FIELDS]+[{'name':'SALUS_DB_BACKEND','value':'postgres'},{'name':'SALUS_POSTGRES_AUTH','value':'entra'}]
  original['properties']['template']={'containers':[{'env':env}]};parent={'source_root_sha256':hashlib.sha256(b'fixture:fixture').hexdigest()}
  n.worker_inputs(original,parent)
  for mode in ['missing','duplicate','root','auth']:
   value=copy.deepcopy(original);rows=value['properties']['template']['containers'][0]['env']
   if mode=='missing':rows[0]['value']=''
   if mode=='duplicate':rows.append(rows[0])
   if mode=='root':rows[2]['value']='other'
   if mode=='auth':rows[-1]['value']='wrong'
   with self.subTest(mode=mode),self.assertRaises(n.Stopped):n.worker_inputs(value,parent)
 def test_workflow_requires_fresh_activation_protected_gate_one_start_and_owned_cleanup(self):
  text=(ROOT/'.github/workflows/salus-source-hold-transport8-20261130.yml').read_text()
  self.assertNotIn('workflow_dispatch',text);self.assertNotIn('upload-artifact',text)
  self.assertIn("paths: ['deploy/azure/activations/source-hold-transport8-20261130.json']",text)
  self.assertEqual(text.count('az containerapp job start '),1)
  self.assertIn('needs: authorize_scoped',text);self.assertIn('environment: salcapa-dev-approval',text)
  self.assertIn('trap on_error ERR',text);self.assertIn('if: always()',text)
  self.assertNotIn('for KIND in app worker',text);self.assertIn(' configs --before-app ',text)
  for field in ['salusOperation','salusTaskKey','salusRunId']:self.assertIn('.tags.'+field,text)
  for phase in re.findall(r'PHASE=([A-Z_]+)',text):self.assertIn(phase,n.PHASES)
  run=text.split('  source_hold_snapshot:',1)[1];self.assertNotIn('    environment:',run)
if __name__=='__main__':unittest.main()
