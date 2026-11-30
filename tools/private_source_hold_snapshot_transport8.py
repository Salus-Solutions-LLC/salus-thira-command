"""Proposed fresh execution binding for the unchanged zero-write snapshot reader."""
import argparse,ast,base64,hashlib,importlib.util,json,re,sys,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OLD='deploy/azure/activations/source-hold-snapshot-20261128.json'
ACT='deploy/azure/activations/source-hold-transport8-20261130.json'
TEMPLATE='infra/azure/source-hold-snapshot-name-job.bicep'
JOB_NAME='salcapa-src-hold-b48224'
GUARDS={TEMPLATE,OLD,'tools/source_hold_transport8.py','tests/test_source_hold_transport8.py','tools/private_source_hold_snapshot_transport8_console.py','tools/source_hold_lossless_pack.py','tests/test_source_hold_lossless_pack.py','tools/source_hold_control_once.py','tests/test_source_hold_control_once.py','tools/source_hold_query_trace.py','tests/test_source_hold_query_trace.py','tools/private_source_hold_snapshot_transport8.py','tests/test_private_source_hold_snapshot_transport8.py','.github/workflows/salus-source-hold-transport8-20261130.yml'}
PHASES={'NAMESPACE','RUNTIME_READ','RUNTIME_IMAGE','REGISTRY','DATABASE_AUTH','IDENTITY','ENVIRONMENT','DEPLOYMENT','START_ONCE','EXECUTION_ID','TERMINAL','CONSOLE','RETENTION','RUNTIME_COMPARE','OWNED_JOB_CLEANUP'}
ERRORS={'AuthorizationFailed','Forbidden','Unauthorized','ResourceNotFound','InvalidTemplate','InvalidTemplateDeployment','ContainerAppInvalidName','InvalidParameter','InvalidApiVersionParameter','MissingSubscriptionRegistration','InvalidResourceReference','RegistryNotFound','ManifestNotFound','AuthenticationFailed','BadRequest'}
RUNTIME_PHASES={'database_before','physical_before','physical_after','database_after'}
BOOTSTRAP_CODES={'SNAPSHOT_BACKEND','SNAPSHOT_DEADLINE','SNAPSHOT_NOT_READ_ONLY','SNAPSHOT_ROW_BOUND','SNAPSHOT_SQL_SCOPE','SNAPSHOT_PARAMETER_SCOPE','SNAPSHOT_PLAINTEXT_BOUND','SNAPSHOT_RUN_SCOPE','SNAPSHOT_RECIPIENT','SNAPSHOT_ROOT','UNCLASSIFIED'}
WORKER_FIELDS=('SALUS_OIDC_TENANT_ID','SALUS_OIDC_CLIENT_ID','SALUS_M365_INTAKE_DRIVE_ID','SALUS_M365_INTAKE_FOLDER_ITEM_ID','SALUS_POSTGRES_HOST','SALUS_POSTGRES_DATABASE','SALUS_POSTGRES_USER','SALUS_POSTGRES_SSLMODE')
class Stopped(Exception):pass
def need(ok,code):
 if not ok:raise Stopped(code)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(raw):return raw.replace(b'\r\n',b'\n')
def valid_job_name(value):
 return isinstance(value,str)and 2<=len(value)<=32 and bool(re.fullmatch('[a-z][a-z0-9-]*[a-z0-9]',value))and '--'not in value

def name_contract(root):
 need(valid_job_name(JOB_NAME),'JOB_NAME_SCOPE')
 text=(Path(root)/TEMPLATE).read_text()
 need(re.findall(r"(?m)^  name: '([^']+)'$",text)==[JOB_NAME],'JOB_TEMPLATE_NAME')
 workflow=(Path(root)/'.github/workflows/salus-source-hold-transport8-20261130.yml').read_text()
 need(workflow.count('JOB='+JOB_NAME)==2 and 'salcapa-source-hold-snapshot-b48224'not in workflow,'WORKFLOW_JOB_NAME')
 need('--template-file '+TEMPLATE in workflow,'WORKFLOW_TEMPLATE_SCOPE')

def activation(root,run,attempt,commit):
 root=Path(root);a=json.loads((root/ACT).read_text())
 need(str(attempt)=='1'and bool(re.fullmatch(r'\d{1,20}',str(run)))and bool(re.fullmatch('[a-f0-9]{40}',commit)),'RUN_SCOPE')
 expected={'schema_version':1,'operation':'private_source_hold_snapshot_transport8','activation_id':'source-hold-transport8-20261130','allowed_attempts':1,'database_writes':0,'audit_receipt_insert_limit':0,'private_encrypted_file_create_limit':1,'max_execution_seconds':900,'replica_retry_limit':0,'cpu':0.25,'memory_gib':0.5,'max_encrypted_bytes':8000000}
 need(set(a)==set(expected)|{'guarded_sha256'}and all(type(a.get(k))is type(v)and a[k]==v for k,v in expected.items()),'ACTIVATION_SCOPE')
 need(set(a['guarded_sha256'])==GUARDS,'SOURCE_SCOPE')
 for p,h in a['guarded_sha256'].items():need(sha(canonical((root/p).read_bytes()))==h,'SOURCE_DRIFT')
 name_contract(root)
 return a,json.loads((root/OLD).read_text())
def old_builder(root):
 spec=importlib.util.spec_from_file_location('frozen_snapshot_payload',Path(root)/'tools/private_source_hold_snapshot_payload.py')
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def unpack(script):
 tree=ast.parse(script)
 matches=[n for n in tree.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='payload']
 need(len(matches)==1,'PAYLOAD_SHAPE');node=matches[0].value
 for module,method in [('json','loads'),('zlib','decompress'),('base64','b64decode')]:
  need(isinstance(node,ast.Call)and isinstance(node.func,ast.Attribute)and isinstance(node.func.value,ast.Name)and node.func.value.id==module and node.func.attr==method and len(node.args)==1 and not node.keywords,'PAYLOAD_SHAPE');node=node.args[0]
 need(isinstance(node,ast.Constant)and isinstance(node.value,str),'PAYLOAD_SHAPE')
 encoded=node.value;need(script.count(repr(encoded))==1,'PAYLOAD_SHAPE')
 return encoded,json.loads(zlib.decompress(base64.b64decode(encoded,validate=True)))
def bundle(root,run,attempt,commit):
 root=Path(root);a,parent=activation(root,run,attempt,commit)
 raw=old_builder(root).bundle(root,parent,run,attempt,commit)
 script=base64.b64decode(raw,validate=True).decode();encoded,payload=unpack(script)
 need(payload['binding']['run']==str(run)and payload['binding']['attempt']==1 and payload['binding']['workflow_commit']==commit,'PARENT_BINDING')
 payload['modules'].append({'name':'salus_source_query_trace','source':base64.b64encode((root/'tools/source_hold_query_trace.py').read_bytes()).decode()})
 payload['modules'].append({'name':'salus_control_once','source':base64.b64encode((root/'tools/source_hold_control_once.py').read_bytes()).decode()})
 payload['modules'].append({'name':'salus_lossless_pack','source':base64.b64encode((root/'tools/source_hold_lossless_pack.py').read_bytes()).decode()})
 payload['modules'].append({'name':'salus_transport8','source':base64.b64encode((root/'tools/source_hold_transport8.py').read_bytes()).decode()})
 payload['binding'].update(execution_activation_id=a['activation_id'],execution_activation_sha256=sha(canonical((root/ACT).read_bytes())),execution_source_bindings=a['guarded_sha256'])
 updated=base64.b64encode(zlib.compress(json.dumps(payload,separators=(',',':')).encode(),9)).decode()
 script=script.replace(repr(encoded),repr(updated),1)
 old_call="snapshot.execute(connect_database,intake,helper,manifest,payload['activation'],payload['binding'])"
 need(script.count(old_call)==1,'TRACE_BOOTSTRAP_SHAPE')
 script=script.replace(old_call,"snapshot.execute(lambda: sys.modules['salus_source_query_trace'].connect_traced(lambda: sys.modules['salus_control_once'].connect_once(connect_database,snapshot),snapshot),intake,helper,sys.modules['salus_lossless_pack'].PackedManifest(sys.modules['salus_transport8'].TransportManifest(manifest)),payload['activation'],payload['binding'])",1); need(len(script.encode())<=100000,'BOOTSTRAP_BOUND')
 compile(script,'<bound-next-snapshot>','exec')
 return base64.b64encode(script.encode()).decode()
def configs_equal(before_app,after_app,before_worker,after_worker):
 def projection(value):
  need(isinstance(value,dict)and isinstance(value.get('properties'),dict),'CONFIG_SHAPE')
  props=value['properties'];need('identity'in value and 'template'in props and 'configuration'in props,'CONFIG_SHAPE')
  return {'identity':value['identity'],'template':props['template'],'configuration':props['configuration']}
 def encoded(value):return json.dumps(projection(value),sort_keys=True,separators=(',',':'))
 return encoded(before_app)==encoded(after_app)and encoded(before_worker)==encoded(after_worker)
def trace_module():
 spec=importlib.util.spec_from_file_location('fixed_query_trace',ROOT/'tools/source_hold_query_trace.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

def failure(phase,stderr):
 need(phase in PHASES,'FAILURE_PHASE')
 if phase in {'RETENTION','TERMINAL'}:
  traced=trace_module().failure_evidence(stderr)
  if traced:return traced['CODE']
  tree=ast.parse((ROOT/'tools/private_knowledge_manifest.py').read_text())
  value=next(n.value for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='SAFE_FAILURE_CODES'for t in n.targets))
  need(isinstance(value,ast.Call)and len(value.args)==1,'SAFE_CODE_SHAPE')
  allowed=ast.literal_eval(value.args[0]);need(isinstance(allowed,set)and len(allowed)<=100 and all(isinstance(v,str)and re.fullmatch('[A-Z0-9_]+',v)for v in allowed),'SAFE_CODE_SHAPE')
  codes=[m[1]for line in stderr.splitlines()if (m:=re.search(r'\bSOURCE_HOLD_SNAPSHOT_FAILURE_CODE=([A-Z0-9_]+)\s*$',line))]
  known=set(codes)&(allowed|BOOTSTRAP_CODES);need(len(known)<=1,'CONFLICTING_FAILURE_CODES')
  if known:return next(iter(known))
 for code in sorted(ERRORS):
  if re.search(r'(?<![A-Za-z0-9])'+re.escape(code)+r'(?![A-Za-z0-9])',stderr):return code
 return 'UNCLASSIFIED'
def runtime_phase(text):
 values=[m[1]for line in text.splitlines()if (m:=re.search(r'\bSOURCE_HOLD_SNAPSHOT_STEP=([a-z_]+)\s*$',line))and m[1]in RUNTIME_PHASES]
 return values[-1]if values else None
def worker_inputs(worker,parent):
 containers=worker.get('properties',{}).get('template',{}).get('containers',[])
 need(len(containers)==1,'WORKER_SHAPE');rows=containers[0].get('env',[])
 names=[r.get('name')for r in rows];need(len(names)==len(set(names)),'WORKER_AMBIGUOUS')
 env={r.get('name'):r.get('value')for r in rows}
 need(all(isinstance(env.get(k),str)and env[k]for k in WORKER_FIELDS),'WORKER_FIELD_MISSING')
 need(env.get('SALUS_DB_BACKEND')=='postgres'and env.get('SALUS_POSTGRES_AUTH')=='entra','WORKER_AUTH_SCOPE')
 need(sha((env['SALUS_M365_INTAKE_DRIVE_ID']+':'+env['SALUS_M365_INTAKE_FOLDER_ITEM_ID']).encode())==parent['source_root_sha256'],'WORKER_SOURCE_SCOPE')
def transport_sizes(text):
 rows={}
 for line in text.splitlines():
  m=re.search(r'\bSOURCE_HOLD_ENCRYPTED_(CANDIDATE_BYTES|LIMIT_BYTES)=([0-9]+)\s*$',line)
  if not m:continue
  key,value=m[1],int(m[2]);need(key not in rows or rows[key]==value,'SIZE_EVIDENCE_SCOPE');rows[key]=value
 if not rows:return {}
 need(set(rows)=={'CANDIDATE_BYTES','LIMIT_BYTES'}and rows['LIMIT_BYTES']==8000000 and 0<rows['CANDIDATE_BYTES']<=100663296,'SIZE_EVIDENCE_SCOPE')
 return rows

def read_json(path):
 raw=Path(path).read_bytes();need(len(raw)<=8*1024*1024,'CONFIG_BOUND');return json.loads(raw)
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['payload','configs','failure','worker-inputs']);p.add_argument('--root',default=str(ROOT));p.add_argument('--run');p.add_argument('--attempt');p.add_argument('--commit');p.add_argument('--phase');p.add_argument('--error-file');p.add_argument('--before-app');p.add_argument('--after-app');p.add_argument('--before-worker');p.add_argument('--after-worker');a=p.parse_args()
 try:
  if a.mode=='payload':print(bundle(a.root,a.run,a.attempt,a.commit))
  elif a.mode=='configs':
   ok=configs_equal(*(read_json(v)for v in [a.before_app,a.after_app,a.before_worker,a.after_worker]))
   print('SOURCE_HOLD_SNAPSHOT_RUNTIME_UNCHANGED='+str(int(ok)));return 0 if ok else 1
  elif a.mode=='worker-inputs':
   worker_inputs(read_json(a.before_worker),json.loads((Path(a.root)/OLD).read_text()));print('SOURCE_HOLD_NEXT_WORKER_INPUTS_VERIFIED=1')
  else:
   raw=Path(a.error_file).read_bytes()if a.error_file and Path(a.error_file).is_file()else b''
   need(len(raw)<=1024*1024,'ERROR_BOUND');code=failure(a.phase,raw.decode('utf-8',errors='replace'))
   print('SOURCE_HOLD_NEXT_FAILURE_STAGE='+a.phase);print('SOURCE_HOLD_NEXT_FAILURE_CODE='+code)
   step=runtime_phase(raw.decode('utf-8',errors='replace'))
   if step:print('SOURCE_HOLD_NEXT_RUNTIME_PHASE='+step)
   for key,value in transport_sizes(raw.decode('utf-8',errors='replace')).items():print('SOURCE_HOLD_ENCRYPTED_'+key+'='+str(value))
   traced=trace_module().failure_evidence(raw.decode('utf-8',errors='replace'))
   if traced:
    print('SOURCE_HOLD_NEXT_QUERY_LABEL='+traced['LABEL']);print('SOURCE_HOLD_NEXT_QUERY_SQLSTATE='+traced['SQLSTATE'])
 except Stopped as exc:print('SOURCE_HOLD_NEXT_FAILURE_CODE='+str(exc),file=sys.stderr);return 1
 except Exception:print('SOURCE_HOLD_NEXT_FAILURE_CODE=UNCLASSIFIED',file=sys.stderr);return 1
 return 0
if __name__=='__main__':raise SystemExit(main())
