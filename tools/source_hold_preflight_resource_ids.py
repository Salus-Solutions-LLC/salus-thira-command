"""Proposed one-use prerequisite reads; no job, database, Graph or resource writes."""
import hashlib,json,os,re,subprocess,time
from pathlib import Path

ACT='deploy/azure/activations/source-hold-preflight-resource-ids-20261128.json'
SNAPSHOT='deploy/azure/activations/source-hold-snapshot-20261128.json'
SUB='076f90cd-cc6a-4547-a4ff-de3fc1825472'
TENANT='e06fd260-a201-44da-b03b-9cde7e119d04'
GROUP='rg-salcapa-dev'
BASE=f'https://management.azure.com/subscriptions/{SUB}/resourceGroups/{GROUP}/providers/Microsoft.App'
RESOURCE_ID_BASE=BASE.removeprefix('https://management.azure.com')
COMMANDS=(
 ('ACCOUNT',('account','show')),
 ('APPLICATION',('rest','--method','get','--uri',BASE+'/containerApps/salcapa-dev-b48224?api-version=2025-07-01')),
 ('WORKER',('rest','--method','get','--uri',BASE+'/jobs/salcapa-dev-b48224-kb-scan?api-version=2025-07-01')),
 ('REGISTRY',('acr','repository','show','--name','salcapadevb48224acr','--image','salcapa@sha256:4ef49042f0c998e74b04c51affcdc838a7c3ae940d5667553ad33996b2333db9')),
 ('IDENTITY',('identity','show','--resource-group',GROUP,'--name','salcapa-dev-b48224-identity')),
 ('ENVIRONMENT',('containerapp','env','show','--resource-group',GROUP,'--name','salcapa-dev-b48224-aca-env')),
)
FIELDS=('SALUS_OIDC_TENANT_ID','SALUS_OIDC_CLIENT_ID','SALUS_M365_INTAKE_DRIVE_ID','SALUS_M365_INTAKE_FOLDER_ITEM_ID','SALUS_POSTGRES_HOST','SALUS_POSTGRES_DATABASE','SALUS_POSTGRES_USER','SALUS_POSTGRES_SSLMODE')
ERROR_CODES={'AuthorizationFailed','Forbidden','Unauthorized','ResourceNotFound','RegistryNotFound','ManifestNotFound','AuthenticationFailed','InvalidAuthenticationToken','AADSTS700016','AADSTS700213'}

class Stopped(Exception):pass
def need(ok,code):
 if not ok:raise Stopped(code)
def activation(root,event,attempt):
 a=json.loads((root/ACT).read_text())
 need(event=='push' and attempt=='1','EXECUTION_SCOPE')
 expected={'schema_version':1,'operation':'source_hold_preflight_resource_ids','allowed_attempts':1,'maximum_commands':6,'maximum_seconds':240,'resource_writes':0,'database_reads':0,'database_writes':0,'snapshot_retry':False}
 need(all(a.get(k)==v for k,v in expected.items()),'ACTIVATION_SCOPE')
 need(set(a)==set(expected)|{'guarded_sha256'},'ACTIVATION_SHAPE')
 paths={'tools/source_hold_preflight_resource_ids.py','tests/test_source_hold_preflight_resource_ids.py','.github/workflows/salus-source-hold-preflight-resource-ids-20261128.yml',SNAPSHOT}
 need(set(a['guarded_sha256'])==paths,'SOURCE_SCOPE')
 # New files use canonical LF hashing without changing the consumed snapshot's
 # pinned attributes or source. All other byte differences fail closed.
 for p,h in a['guarded_sha256'].items():need(hashlib.sha256((root/p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h,'SOURCE_DRIFT')
 return json.loads((root/SNAPSHOT).read_text())

def safe_failure(stderr):
 for code in sorted(ERROR_CODES):
  if re.search(r'(?<![A-Za-z0-9])'+re.escape(code)+r'(?![A-Za-z0-9])',stderr):return code
 return 'UNCLASSIFIED'

def inspect(stage,value,source,expected_client):
 need(isinstance(value,dict),'RESPONSE_SHAPE')
 if stage=='ACCOUNT':
  u=value.get('user')or{}
  need(bool(expected_client) and value.get('id')==SUB and value.get('tenantId')==TENANT and u.get('type')=='servicePrincipal' and str(u.get('name','')).lower()==expected_client.lower(),'ACCOUNT_SCOPE')
 elif stage in {'APPLICATION','WORKER'}:
  kind='containerApps'if stage=='APPLICATION'else'jobs';name='salcapa-dev-b48224'if stage=='APPLICATION'else'salcapa-dev-b48224-kb-scan'
  need(str(value.get('id','')).lower()==(RESOURCE_ID_BASE+'/'+kind+'/'+name).lower(),'RESOURCE_SCOPE')
  containers=value.get('properties',{}).get('template',{}).get('containers',[])
  need(len(containers)==1 and containers[0].get('image')==source['expected_runtime_image_digest'],'RUNTIME_IMAGE_MISMATCH')
  if stage=='WORKER':
   rows=containers[0].get('env',[]);names=[v.get('name')for v in rows]
   need(len(names)==len(set(names)),'ENVIRONMENT_AMBIGUOUS')
   env={v.get('name'):v.get('value')for v in rows}
   need(env.get('SALUS_DB_BACKEND')=='postgres'and env.get('SALUS_POSTGRES_AUTH')=='entra','DATABASE_CONFIGURATION_MISMATCH')
   need(all(isinstance(env.get(k),str)and env[k]for k in FIELDS),'REQUIRED_FIELD_MISSING')
 elif stage=='REGISTRY':need(value.get('digest')==source['execution_image_digest'].split('@')[1],'REGISTRY_DIGEST_MISMATCH')
 elif stage=='IDENTITY':
  expected=f'/subscriptions/{SUB}/resourceGroups/{GROUP}/providers/Microsoft.ManagedIdentity/userAssignedIdentities/salcapa-dev-b48224-identity'
  need(str(value.get('id','')).lower()==expected.lower()and bool(re.fullmatch(r'[0-9a-fA-F-]{36}',value.get('clientId',''))),'IDENTITY_SCOPE')
 elif stage=='ENVIRONMENT':need(str(value.get('id','')).lower()==(RESOURCE_ID_BASE+'/managedEnvironments/salcapa-dev-b48224-aca-env').lower(),'ENVIRONMENT_SCOPE')
 else:raise Stopped('STAGE_SCOPE')

def observe(source,expected_client,*,run=subprocess.run,clock=time.monotonic,emit=print):
 start=clock()
 for stage,command in COMMANDS:
  need(clock()-start<240,'TOTAL_DEADLINE')
  emit('SOURCE_HOLD_PREFLIGHT_STAGE='+stage)
  try:r=run(['az',*command,'--output','json','--only-show-errors'],capture_output=True,text=True,timeout=min(35,240-(clock()-start)))
  except subprocess.TimeoutExpired:raise Stopped(stage+'_TIMEOUT')from None
  if r.returncode:raise Stopped(stage+'_'+safe_failure(r.stderr))
  need(len(r.stdout.encode())<=1024*1024,'RESPONSE_BOUND')
  try:value=json.loads(r.stdout)
  except (ValueError,TypeError):raise Stopped(stage+'_INVALID_JSON')from None
  inspect(stage,value,source,expected_client)
  emit('SOURCE_HOLD_PREFLIGHT_PASS='+stage)
 need(clock()-start<240,'TOTAL_DEADLINE')
 emit('SOURCE_HOLD_PREFLIGHT_COMPLETE=1')

def main():
 try:
  root=Path(__file__).resolve().parents[1]
  source=activation(root,os.environ.get('GITHUB_EVENT_NAME'),os.environ.get('GITHUB_RUN_ATTEMPT'))
  observe(source,os.environ.get('EXPECTED_CLIENT_ID',''))
 except Stopped as exc:print('SOURCE_HOLD_PREFLIGHT_FAILURE='+str(exc));return 1
 except Exception:print('SOURCE_HOLD_PREFLIGHT_FAILURE=UNCLASSIFIED');return 1
 return 0
if __name__=='__main__':raise SystemExit(main())
