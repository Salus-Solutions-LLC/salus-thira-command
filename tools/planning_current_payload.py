"""Bind the proposed single audit search to exact sources and aggregate-only proof."""
import argparse,base64,hashlib,json,re,zlib
from pathlib import Path
ACT='deploy/azure/activations/planning-current-consideration-20261130.json'
MODULES={'salcapa_knowledge_consideration':'salcapa_knowledge_consideration.py','salus_manifest_helper':'tools/live_planning_evidence_search.py','salus_source_hold_snapshot':'tools/private_source_hold_snapshot.py','salus_control_once':'tools/source_hold_control_once.py','salus_private_manifest':'tools/private_knowledge_manifest.py','salus_current_consideration':'tools/planning_current_consideration.py'}
GUARDS=set(MODULES.values())|{'tools/planning_current_payload.py','tests/test_planning_current_consideration.py','tests/test_planning_current_payload.py','tests/test_planning_current_postgres.py','.github/workflows/salus-planning-current-20261130.yml','infra/azure/planning-current-consideration-job.bicep','tools/knowledge_inventory_azure_transport.py','tools/private_source_hold_snapshot_transport8.py','tests/test_source_hold_control_once.py','deploy/azure/activations/source-hold-snapshot-20261128.json'}
CONTROL={'sha256':'c1c71d6adaecf3955608d106145efa68f927a414f8d65d5d30dfeec07c581be8','counts':{'holds':93,'paused_candidates':733,'protected_candidates':733,'bulk_controls':752,'extraction_controls':733}}
def need(value):
 if not value:raise ValueError('PLANNING_CURRENT_SCOPE')
def canonical(raw):return raw.replace(b'\r\n',b'\n')
def digest(raw):return hashlib.sha256(raw).hexdigest()
def activation(root):
 a=json.loads((root/ACT).read_text())
 expected={'schema_version':1,'operation':'planning_current_consideration','activation_id':'planning-current-consideration-20261130','task_key':'salus-planning-current-20261130','allowed_attempts':1,'max_execution_seconds':900,'cpu':0.25,'memory_gib':0.5,'replica_retry_limit':0,'audit_receipt_insert_limit':4,'source_write_limit':0,'private_file_create_limit':0,'ddl_allowed':False,'source_content_exported':False,'reader_activation':False,'processing_or_retry_resume':False,'qualification_or_release_authority':False,'production_deployment_authorized':False,'source_root_sha256':'141efd153a289deedb8f8d94fe72ac83877087d03c197a859cf3b2312c937598','expected_protected_controls':CONTROL}
 need(set(a)==set(expected)|{'guarded_sha256'}and all(type(a.get(k))is type(v)and a[k]==v for k,v in expected.items()))
 need(set(a['guarded_sha256'])==GUARDS)
 for name,sha in a['guarded_sha256'].items():need(digest(canonical((root/name).read_bytes()))==sha)
 return a
def bundle(root,run,attempt,commit):
 root=Path(root);a=activation(root)
 need(str(attempt)=='1'and bool(re.fullmatch(r'\d{1,20}',str(run)))and bool(re.fullmatch(r'[a-f0-9]{40}',commit)))
 modules=[]
 for name,path in MODULES.items():
  raw=canonical((root/path).read_bytes());compile(raw,path,'exec')
  modules.append({'name':name,'sha256':digest(raw),'source':base64.b64encode(raw).decode()})
 payload={'activation':a,'run':str(run),'attempt':1,'commit':commit,'modules':modules}
 packed=base64.b64encode(zlib.compress(json.dumps(payload,separators=(',',':')).encode(),9)).decode()
 script='''import base64,hashlib,json,os,sys,types,zlib
payload=json.loads(zlib.decompress(base64.b64decode(PAYLOAD)))
for row in payload['modules']:
 raw=base64.b64decode(row['source'],validate=True)
 if hashlib.sha256(raw).hexdigest()!=row['sha256']:raise SystemExit(1)
 module=types.ModuleType(row['name']);sys.modules[row['name']]=module
 exec(compile(raw,'<frozen-current-search>','exec'),module.__dict__)
from database import connect_database
from salcapa_m365_intake import GovernedM365Config,GovernedM365Intake
import salus_manifest_helper as helper
import salcapa_knowledge_consideration as service
import salus_source_hold_snapshot as snapshot
import salus_control_once as optimized
import salus_private_manifest as private
import salus_current_consideration as search
intake=None
print('PLANNING_CURRENT_RUN='+payload['run'],flush=True)
print('PLANNING_CURRENT_COMMIT='+payload['commit'],flush=True)
try:
 search.need(os.getenv('SALUS_DB_BACKEND','').lower()=='postgres')
 intake=GovernedM365Intake(GovernedM365Config.from_environment())
 intake.client=private.ReadRetryClient(intake.client,seconds=780)
 search.execute(connect_database,intake,helper,service,snapshot,optimized,payload['activation'])
except Exception as exc:
 allowed={'AUDIT_SCOPE','AUDIT_DDL_DENIED','AUDIT_DEADLINE','AUDIT_ROOT','AUDIT_CONTROL_BASELINE','AUDIT_CONTROL_DRIFT'}
 code=exc.args[0]if type(exc)is ValueError and len(exc.args)==1 else 'UNCLASSIFIED'
 print('PLANNING_CURRENT_FAILURE_CODE='+(code if type(code)is str and code in allowed else 'UNCLASSIFIED'),flush=True)
 print('PLANNING_CURRENT_FAILURE_STAGE='+search.STAGE,flush=True)
 print('PLANNING_CURRENT_FAILURE_TYPE='+type(exc).__name__,flush=True)
 raise SystemExit(1)from None
finally:
 if intake is not None:intake.client.close();intake.credential.close()
'''.replace('PAYLOAD',repr(packed))
 need(len(script.encode())<=100000);compile(script,'<frozen-current-search>','exec')
 return base64.b64encode(script.encode()).decode()
def verify(text,run,commit):
 try:from .planning_current_consideration import QUERIES
 except ImportError:from planning_current_consideration import QUERIES
 records={}
 for line in text.splitlines():
  match=re.search(r'\b((?:TASK_KNOWLEDGE|PLANNING_CURRENT)_[A-Z0-9_]+)=([0-9a-f-]+)\s*$',line)
  if match:
   k,v=match.groups();need(k not in records or records[k]==v);records[k]=v
 required={'PLANNING_CURRENT_RUN':str(run),'PLANNING_CURRENT_COMMIT':commit,'PLANNING_CURRENT_AUDIT_INSERTS':'4','PLANNING_CURRENT_SOURCE_WRITES':'0','PLANNING_CURRENT_PRIVATE_FILES_CREATED':'0','TASK_KNOWLEDGE_VERIFIED_RECEIPTS':'4','TASK_KNOWLEDGE_COMPLETE':'1','TASK_KNOWLEDGE_SOURCE_MEMBERSHIP_STABLE':'1','TASK_KNOWLEDGE_SOURCE_CENSUS_STABLE':'1','TASK_KNOWLEDGE_PROTECTED_MEMBER_ACCESS':'0','TASK_KNOWLEDGE_ASSIGNMENT_OR_RELEASE_AUTHORITY':'0','TASK_KNOWLEDGE_UNREPRESENTED_CURRENT_SOURCE_FILES':'0','TASK_KNOWLEDGE_PROTECTED_CONTROLS_UNCHANGED':'1','TASK_KNOWLEDGE_PROTECTED_CONTROLS_BEFORE':CONTROL['sha256'],'TASK_KNOWLEDGE_PROTECTED_CONTROLS_AFTER':CONTROL['sha256']}
 need(all(records.get(k)==v for k,v in required.items()))
 receipt_ids=set()
 for i,(_,query)in enumerate(QUERIES,1):
  prefix=f'TASK_KNOWLEDGE_Q{i}_';get=lambda k:int(records[prefix+k])
  rid=records.get(prefix+'RECEIPT_ID','');need(bool(re.fullmatch(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}',rid))and rid not in receipt_ids);receipt_ids.add(rid)
  need(records.get(prefix+'QUERY_SHA256')==digest(query.encode()))
  need(get('QUERY_NUMBER')==i and 23813<=get('BOUNDARY_FILES')<=get('REPRESENTED_FILES')<=150000)
  need(get('BOUNDARY_FILES')==int(records['TASK_KNOWLEDGE_PRECHECK_BOUNDARY_FILES'])and get('REPRESENTED_FILES')==int(records['TASK_KNOWLEDGE_PRECHECK_REPRESENTED_FILES']))
  need(get('CONSIDERED_FILES')==get('REPRESENTED_FILES')and get('HISTORICAL_ADDITIONAL_REPRESENTATIONS')==get('REPRESENTED_FILES')-get('BOUNDARY_FILES'))
  need(get('MATCHED_FILES')+get('CONSIDERED_WITHOUT_MATCH')==get('REPRESENTED_FILES')and get('CONTENT_AVAILABLE_FILES')+get('METADATA_ONLY_OR_UNRESOLVED_FILES')==get('REPRESENTED_FILES'))
  need(get('GOVERNED_HOLD_FILES')==93 and get('ALL_BOUNDARY_FILES_CONSIDERED')==1 and get('ALL_REPRESENTED_FILES_CONSIDERED')==1)
  need(0<=get('BOUNDED_CANDIDATE_RESULTS')<=min(100,get('MATCHED_FILES')))
 return {k:v for k,v in records.items()if k in required or re.fullmatch(r'TASK_KNOWLEDGE_Q[1-4]_[A-Z0-9_]+',k)}
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['payload','verify']);p.add_argument('--root',default='.');p.add_argument('--run',required=True);p.add_argument('--attempt');p.add_argument('--commit',required=True);p.add_argument('--log');a=p.parse_args()
 try:
  if a.mode=='payload':print(bundle(a.root,a.run,a.attempt,a.commit))
  else:
   for k,v in sorted(verify(Path(a.log).read_text(),a.run,a.commit).items()):print(k+'='+v)
 except Exception:
  print('PLANNING_CURRENT_VALIDATION_FAILED=1');return 1
 return 0
if __name__=='__main__':raise SystemExit(main())
