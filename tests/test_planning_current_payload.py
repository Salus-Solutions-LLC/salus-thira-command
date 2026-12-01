import ast,base64,copy,hashlib,json,pathlib,sys,tempfile,types,unittest,zlib
from unittest.mock import patch
from tools import planning_current_payload as p,planning_current_consideration as a
ROOT=pathlib.Path(__file__).resolve().parents[1]
RUN='123';COMMIT='a'*40
def markers():
 d={'PLANNING_CURRENT_RUN':RUN,'PLANNING_CURRENT_COMMIT':COMMIT,'PLANNING_CURRENT_AUDIT_INSERTS':'4','PLANNING_CURRENT_SOURCE_WRITES':'0','PLANNING_CURRENT_PRIVATE_FILES_CREATED':'0','TASK_KNOWLEDGE_VERIFIED_RECEIPTS':'4','TASK_KNOWLEDGE_COMPLETE':'1','TASK_KNOWLEDGE_SOURCE_MEMBERSHIP_STABLE':'1','TASK_KNOWLEDGE_SOURCE_CENSUS_STABLE':'1','TASK_KNOWLEDGE_PROTECTED_MEMBER_ACCESS':'0','TASK_KNOWLEDGE_ASSIGNMENT_OR_RELEASE_AUTHORITY':'0','TASK_KNOWLEDGE_UNREPRESENTED_CURRENT_SOURCE_FILES':'0','TASK_KNOWLEDGE_PROTECTED_CONTROLS_UNCHANGED':'1','TASK_KNOWLEDGE_PROTECTED_CONTROLS_BEFORE':p.CONTROL['sha256'],'TASK_KNOWLEDGE_PROTECTED_CONTROLS_AFTER':p.CONTROL['sha256'],'TASK_KNOWLEDGE_PRECHECK_BOUNDARY_FILES':'23813','TASK_KNOWLEDGE_PRECHECK_REPRESENTED_FILES':'23834'}
 for n,(_,query)in enumerate(a.QUERIES,1):
  row={'QUERY_NUMBER':n,'RECEIPT_ID':f'{n:08x}-1111-2222-3333-444444444444','QUERY_SHA256':hashlib.sha256(query.encode()).hexdigest(),'BOUNDARY_FILES':23813,'REPRESENTED_FILES':23834,'CONSIDERED_FILES':23834,'HISTORICAL_ADDITIONAL_REPRESENTATIONS':21,'MATCHED_FILES':200,'CONSIDERED_WITHOUT_MATCH':23634,'CONTENT_AVAILABLE_FILES':15000,'METADATA_ONLY_OR_UNRESOLVED_FILES':8834,'GOVERNED_HOLD_FILES':93,'ALL_BOUNDARY_FILES_CONSIDERED':1,'ALL_REPRESENTED_FILES_CONSIDERED':1,'BOUNDED_CANDIDATE_RESULTS':100}
  d.update({f'TASK_KNOWLEDGE_Q{n}_'+k:str(v)for k,v in row.items()})
 return d
def text(d):return '\n'.join('prefix '+k+'='+v for k,v in d.items())
class ConsoleTests(unittest.TestCase):
 def test_complete_aggregate_proof_and_private_lines_not_returned(self):
  result=p.verify(text(markers())+'\nPRIVATE SOURCE BODY SHOULD NOT ESCAPE',RUN,COMMIT)
  self.assertEqual(len([k for k in result if k.endswith('RECEIPT_ID')]),4)
  self.assertNotIn('PRIVATE SOURCE BODY SHOULD NOT ESCAPE',json.dumps(result))
 def test_missing_or_partial_and_bad_bindings_rejected(self):
  for key in markers():
   d=markers();del d[key]
   with self.subTest(key=key),self.assertRaises((ValueError,KeyError)):p.verify(text(d),RUN,COMMIT)
  for run,commit in [('124',COMMIT),(RUN,'b'*40)]:
   with self.assertRaises(ValueError):p.verify(text(markers()),run,commit)
 def test_conflicting_duplicate_markers_fail(self):
  with self.assertRaises(ValueError):p.verify(text(markers())+'\nTASK_KNOWLEDGE_COMPLETE=0',RUN,COMMIT)
 def test_changed_query_control_counts_and_write_authority_fail(self):
  for key,value in [('PLANNING_CURRENT_AUDIT_INSERTS','5'),('PLANNING_CURRENT_SOURCE_WRITES','1'),('PLANNING_CURRENT_PRIVATE_FILES_CREATED','1'),('TASK_KNOWLEDGE_PROTECTED_CONTROLS_AFTER','0'*64),('TASK_KNOWLEDGE_Q1_QUERY_SHA256','0'*64),('TASK_KNOWLEDGE_Q2_CONSIDERED_FILES','23833'),('TASK_KNOWLEDGE_Q3_CONTENT_AVAILABLE_FILES','1'),('TASK_KNOWLEDGE_Q4_GOVERNED_HOLD_FILES','94'),('TASK_KNOWLEDGE_Q1_BOUNDED_CANDIDATE_RESULTS','101'),('TASK_KNOWLEDGE_Q2_RECEIPT_ID','00000001-1111-2222-3333-444444444444')]:
   d=markers();d[key]=value
   with self.subTest(key=key),self.assertRaises(ValueError):p.verify(text(d),RUN,COMMIT)

class PayloadTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=pathlib.Path(self.temp.name)
  for file in p.GUARDS|{p.ACT}:
   q=self.root/file;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.canonical((ROOT/file).read_bytes()))
 def test_actual_activation_bootstrap_compiles_and_includes_only_bound_modules(self):
  encoded=p.bundle(self.root,RUN,'1',COMMIT);script=base64.b64decode(encoded).decode();compile(script,'<test>','exec');tree=ast.parse(script)
  # Parse without executing the bootstrap or opening any network/database.
  packed=next(n.args[0].value for n in ast.walk(tree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='b64decode'and len(n.args)==1 and isinstance(n.args[0],ast.Constant)and isinstance(n.args[0].value,str))
  payload=json.loads(zlib.decompress(base64.b64decode(packed)))
  self.assertEqual((payload['run'],payload['attempt'],payload['commit']),(RUN,1,COMMIT));self.assertEqual({m['name']for m in payload['modules']},set(p.MODULES))
  for row in payload['modules']:self.assertEqual(hashlib.sha256(base64.b64decode(row['source'])).hexdigest(),row['sha256'])
  with patch.dict(sys.modules):
   for row in payload['modules']:
    module=types.ModuleType(row['name']);sys.modules[row['name']]=module
    exec(compile(base64.b64decode(row['source']),'<bound-module-test>','exec'),module.__dict__)
   self.assertEqual(sys.modules['salus_current_consideration'].TASK,'salus-planning-current-20261130')
  self.assertLess(len(script.encode()),100000)
 def test_retry_unknown_attempt_and_source_drift_rejected(self):
  for run,attempt,commit in [(RUN,'2',COMMIT),('notrun','1',COMMIT),(RUN,'1','notsha')]:
   with self.assertRaises(ValueError):p.bundle(self.root,run,attempt,commit)
  path=self.root/'tools/planning_current_consideration.py';path.write_text(path.read_text()+'\n# drift\n')
  with self.assertRaises(ValueError):p.bundle(self.root,RUN,'1',COMMIT)
 def test_each_bound_runtime_module_is_compiled_before_bundle_is_returned(self):
  name='tools/planning_current_consideration.py';path=self.root/name;path.write_text('def broken(:\n')
  act=self.root/p.ACT;value=json.loads(act.read_text());value['guarded_sha256'][name]=hashlib.sha256(p.canonical(path.read_bytes())).hexdigest();act.write_text(json.dumps(value))
  with self.assertRaises(SyntaxError):p.bundle(self.root,RUN,'1',COMMIT)
 def test_activation_write_export_access_and_resource_scope_changes_rejected(self):
  path=self.root/p.ACT;original=json.loads(path.read_text())
  for key,value in [('allowed_attempts',2),('audit_receipt_insert_limit',5),('ddl_allowed',True),('private_file_create_limit',1),('reader_activation',True),('cpu',1),('expected_protected_controls',{}),('source_root_sha256','a'*64),('max_execution_seconds',901)]:
   d=copy.deepcopy(original);d[key]=value;path.write_text(json.dumps(d))
   with self.subTest(key=key),self.assertRaises(ValueError):p.activation(self.root)
  path.write_text(json.dumps(original))
 def test_missing_extra_guards_and_bool_for_integer_denied(self):
  path=self.root/p.ACT;original=json.loads(path.read_text())
  for variant in ['missing','extra','typed']:
   d=copy.deepcopy(original)
   if variant=='missing':d['guarded_sha256'].pop(next(iter(d['guarded_sha256'])))
   elif variant=='extra':d['guarded_sha256']['extra']='a'*64
   else:d['allowed_attempts']=True
   path.write_text(json.dumps(d))
   with self.assertRaises(ValueError):p.activation(self.root)
 def test_lf_crlf_canonicalization_preserves_checked_source(self):
  for name in p.GUARDS:
   path=self.root/name;path.write_bytes(path.read_bytes().replace(b'\n',b'\r\n'))
  p.activation(self.root)

if __name__=='__main__':unittest.main()
