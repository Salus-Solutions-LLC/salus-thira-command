"""One separately approved historical GET-only read; no export or runtime action."""
import argparse
from datetime import datetime
import hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
import urllib.error,urllib.parse,urllib.request
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.private_knowledge_manifest import SAFE_FAILURE_CODES
from tools.recover_knowledge_outside_cohort_schema import select_schemas,RecoveryFailure

ACTIVATION='deploy/azure/activations/private-manifest-historical-log-read-20261128.json'
EXPECTED={
 'schema_version':1,'operation':'private_manifest_historical_log_read',
 'source_run_id':46173355465,'source_job_id':141066543202,
 'source_commit':'970d9e8ee557b05091c8a49acef175ada069b665',
 'window_start':'2026-11-28T17:59:00Z','window_end':'2026-11-28T18:16:30Z',
 'subscription_id':'076f90cd-cc6a-4547-a4ff-de3fc1825472',
 'tenant_id':'e06fd260-a201-44da-b03b-9cde7e119d04',
 'resource_group':'rg-salcapa-dev','workspace_name':'salcapa-dev-b48224-logs',
 'job_name':'salcapa-private-manifest-b48224','container_name':'salcapa-private-manifest',
 'allowed_attempts':1,'maximum_get_reads':3,'maximum_read_seconds':120,
 'maximum_response_bytes':2097152,'maximum_rows':80,
 'export_authorized':False,'job_create_start_delete_authorized':False,
 'database_access_authorized':False,'permission_changes_authorized':False,
 'reader_activation_authorized':False,'source_content_authorized':False,
 'partial_query_acceptance_authorized':False,'raw_log_publication_authorized':False}
ARM_RESOURCE='https://management.azure.com'
LOG_RESOURCE='https://api.loganalytics.io'
ARM_ID=('/subscriptions/'+EXPECTED['subscription_id']+'/resourceGroups/'+
        EXPECTED['resource_group']+'/providers/Microsoft.OperationalInsights/workspaces/'+EXPECTED['workspace_name'])
ARM_URL=ARM_RESOURCE+ARM_ID+'?api-version=2023-09-01'
STEPS={'database_connection','initial_controls','initial_metadata','consideration_search',
       'final_metadata','final_controls','source_version_reconciliation','private_retention'}
VALUES={
 'STEP':STEPS,'FAILURE_CODE':SAFE_FAILURE_CODES|{'UNCLASSIFIED'},
 'FAILURE_STAGE':{'preflight','source_consideration','private_retention'},
 'FAILURE_TYPE':{'ValueError','RuntimeError','TypeError','KeyError','AttributeError',
                 'TimeoutError','ModuleNotFoundError','OSError','ConnectionError',
                 'ClientAuthenticationError','HttpResponseError','ServiceRequestError',
                 'CredentialUnavailableError','ServiceResponseError','PermissionError',
                 'AssertionError','OverflowError','JSONDecodeError','ImportError','IndexError'},
 **{k:{'0','1'} for k in ['PROTECTED_CONTROLS_UNCHANGED','RETAINED',
 'OWNER_ONLY_VERIFIED','SOURCE_CONTENT_EXPORTED','PUBLIC_ARTIFACT_CREATED','COMPLETE']}}

class Stopped(Exception):pass
def need(condition,code):
 if not condition:raise Stopped(code)

def verify_activation(root,activation):
 need(isinstance(activation,dict) and set(activation)==set(EXPECTED)|{'source_sha256'},'ACTIVATION_SHAPE')
 need(json.dumps({k:activation[k]for k in EXPECTED},sort_keys=True)==json.dumps(EXPECTED,sort_keys=True),'ACTIVATION_SCOPE')
 bindings=activation['source_sha256'];need(isinstance(bindings,dict) and bool(bindings),'SOURCE_BINDINGS')
 expected_paths={'tools/read_private_manifest_logs.py','tests/test_private_manifest_log_read.py',
 '.github/workflows/salus-private-manifest-log-read-20261128.yml',
 'tools/private_knowledge_manifest.py','tools/recover_knowledge_outside_cohort_schema.py',
 'tools/recover_knowledge_outside_cohort_log.py','tools/validate_knowledge_outside_cohort_drift.py'}
 need(set(bindings)==expected_paths,'SOURCE_BINDING_SCOPE')
 root=Path(root).resolve()
 for path,digest in bindings.items():
  target=(root/path).resolve();need(target.is_relative_to(root),'SOURCE_PATH_SCOPE')
  need(hashlib.sha256(target.read_bytes()).hexdigest()==digest,'SOURCE_HASH_DRIFT')

def azure_token(resource):
 need(resource in {ARM_RESOURCE,LOG_RESOURCE},'TOKEN_RESOURCE_SCOPE')
 try:
  result=subprocess.run(['az','account','get-access-token','--resource',resource,
   '--query','accessToken','--output','tsv','--only-show-errors'],capture_output=True,text=True,timeout=30)
 except (OSError,subprocess.TimeoutExpired):raise Stopped('EXISTING_TOKEN_UNAVAILABLE')from None
 need(result.returncode==0 and 0<len(result.stdout.strip())<=32768,'EXISTING_TOKEN_UNAVAILABLE')
 return result.stdout.strip()

def verify_existing_context():
 try:
  result=subprocess.run(['az','account','show','--output','json','--only-show-errors'],
   capture_output=True,text=True,timeout=30)
  need(result.returncode==0,'EXISTING_CONTEXT_UNAVAILABLE');account=json.loads(result.stdout)
 except (OSError,subprocess.TimeoutExpired,json.JSONDecodeError):raise Stopped('EXISTING_CONTEXT_UNAVAILABLE')from None
 need(isinstance(account,dict),'EXISTING_CONTEXT_UNAVAILABLE')
 expected_client=os.environ.get('EXPECTED_CLIENT_ID','')
 need(bool(re.fullmatch(r'[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}',expected_client)),'EXISTING_IDENTITY_SCOPE')
 user=account.get('user')or{}
 need(account.get('id')==EXPECTED['subscription_id']and account.get('tenantId')==EXPECTED['tenant_id']
  and user.get('type')=='servicePrincipal'and str(user.get('name','')).lower()==expected_client.lower(),'EXISTING_IDENTITY_SCOPE')

class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise Stopped('REDIRECT_DENIED')

class Reader:
 def __init__(self,opener=None,clock=time.monotonic):
  self.opener=opener or urllib.request.build_opener(NoRedirect());self.clock=clock
  self.deadline=clock()+EXPECTED['maximum_read_seconds'];self.reads=0;self.allowed={ARM_URL}
 def get(self,url,token):
  need(url in self.allowed,'ENDPOINT_SCOPE')
  remaining=self.deadline-self.clock();need(remaining>0 and self.reads<3,'READ_BUDGET')
  self.reads+=1
  request=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/json'},method='GET')
  try:
   with self.opener.open(request,timeout=min(30,remaining))as response:
    need(response.status==200 and response.geturl()==url,'RESPONSE_SCOPE')
    raw=response.read(EXPECTED['maximum_response_bytes']+1)
   need(len(raw)<=EXPECTED['maximum_response_bytes'],'RESPONSE_BOUND')
   result=json.loads(raw);need(isinstance(result,dict)and result.get('error')is None,'INCOMPLETE_RESPONSE')
   need(self.clock()<=self.deadline,'READ_BUDGET');return result
  except urllib.error.HTTPError as exc:
   raise Stopped('EXISTING_READ_DENIED'if exc.code in(401,403)else'PROVIDER_HTTP_FAILURE')from None
  except (urllib.error.URLError,TimeoutError,OSError,json.JSONDecodeError):raise Stopped('READ_UNAVAILABLE')from None

def query(tables):
 need(bool(tables)and len(tables)==len(set(tables))and set(tables)<={'ContainerAppConsoleLogs','ContainerAppConsoleLogs_CL'},'TABLE_SCOPE')
 first=tables[0]if len(tables)==1 else'union '+', '.join(tables)
 return first+''' | where TimeGenerated between (datetime(2026-11-28T17:59:00Z) .. datetime(2026-11-28T18:16:30Z))
 | extend Job=tostring(column_ifexists('ContainerJobName_s',column_ifexists('ContainerJobName',''))), App=tostring(column_ifexists('ContainerAppName_s',column_ifexists('ContainerAppName',''))), Group=tostring(column_ifexists('ContainerGroupName_s',column_ifexists('ContainerGroupName',''))), Container=tostring(column_ifexists('ContainerName_s',column_ifexists('ContainerName',''))), Message=tostring(column_ifexists('Log_s',column_ifexists('Log','')))
 | where Job == 'salcapa-private-manifest-b48224' or App == 'salcapa-private-manifest-b48224' or Group == 'salcapa-private-manifest-b48224' or Group startswith 'salcapa-private-manifest-b48224-' or Container == 'salcapa-private-manifest'
 | extend Marker=extract(@'^(PRIVATE_MANIFEST_(?:STEP|FAILURE_CODE|FAILURE_STAGE|FAILURE_TYPE|PROTECTED_CONTROLS_UNCHANGED|RETAINED|OWNER_ONLY_VERIFIED|SOURCE_CONTENT_EXPORTED|PUBLIC_ARTIFACT_CREATED|COMPLETE)=[A-Za-z0-9_-]+)$',1,Message)
 | where isnotempty(Marker) | project TimeGenerated, Marker | order by TimeGenerated asc | take 81'''

def validate_rows(result):
 need(isinstance(result,dict)and result.get('error')is None,'INCOMPLETE_QUERY')
 tables=result.get('tables');need(isinstance(tables,list)and len(tables)==1,'RESULT_TABLE_SCOPE')
 table=tables[0];need(isinstance(table,dict),'RESULT_TABLE_SCOPE')
 columns=table.get('columns');need(isinstance(columns,list)and all(isinstance(c,dict)for c in columns),'RESULT_COLUMNS')
 need([(c.get('name'),c.get('type'))for c in columns]==[('TimeGenerated','datetime'),('Marker','string')],'RESULT_COLUMNS')
 rows=table.get('rows');need(isinstance(rows,list)and len(rows)<=80,'RESULT_ROW_BOUND');safe=[]
 for row in rows:
  need(isinstance(row,list)and len(row)==2 and all(isinstance(v,str)for v in row),'RESULT_ROW_SHAPE')
  at,marker=row;need(len(at)<=40 and len(marker)<=128,'RESULT_FIELD_BOUND')
  try:clock=datetime.fromisoformat(at.replace('Z','+00:00'))
  except ValueError:raise Stopped('RESULT_TIME_SCOPE')from None
  need(clock.tzinfo is not None,'RESULT_TIME_SCOPE')
  need(datetime.fromisoformat(EXPECTED['window_start'].replace('Z','+00:00'))<=clock<=datetime.fromisoformat(EXPECTED['window_end'].replace('Z','+00:00')),'RESULT_TIME_SCOPE')
  match=re.fullmatch(r'PRIVATE_MANIFEST_([A-Z_]+)=([A-Za-z0-9_-]+)',marker)
  need(bool(match)and match[1]in VALUES and match[2]in VALUES[match[1]],'RESULT_MARKER_SCOPE')
  safe.append({'at_utc':at,'marker':marker})
 return safe

def read_historical(reader,token_fn=azure_token):
 workspace=reader.get(ARM_URL,token_fn(ARM_RESOURCE))
 need(str(workspace.get('id','')).lower()==ARM_ID.lower(),'WORKSPACE_SCOPE')
 customer=str((workspace.get('properties')or{}).get('customerId',''))
 need(bool(re.fullmatch(r'[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}',customer)),'WORKSPACE_SHAPE')
 base='https://api.loganalytics.azure.com/v1/workspaces/'+customer
 reader.allowed.add(base+'/metadata');token=token_fn(LOG_RESOURCE)
 try:tables=select_schemas(reader.get(base+'/metadata',token))
 except RecoveryFailure:raise Stopped('KNOWN_LOG_SCHEMA_UNAVAILABLE')from None
 url=base+'/query?'+urllib.parse.urlencode({'query':query(tables),'timespan':EXPECTED['window_start']+'/'+EXPECTED['window_end']})
 reader.allowed.add(url);return validate_rows(reader.get(url,token))

def main():
 try:
  root=Path(__file__).resolve().parents[1]
  need(os.environ.get('GITHUB_EVENT_NAME')=='push'and os.environ.get('GITHUB_RUN_ATTEMPT')=='1','EXECUTION_SCOPE')
  need(os.environ.get('SUBSCRIPTION_ID')==EXPECTED['subscription_id'],'SUBSCRIPTION_SCOPE')
  verify_activation(root,json.loads((root/ACTIVATION).read_text(encoding='utf-8')))
  verify_existing_context()
  reader=Reader();rows=read_historical(reader)
  for row in rows:print('MANIFEST_LOG_READ_MARKER='+json.dumps(row,separators=(',',':')),flush=True)
  print('MANIFEST_LOG_READ_GETS='+str(reader.reads),flush=True)
  print('MANIFEST_LOG_READ_ROWS='+str(len(rows)),flush=True)
  print('MANIFEST_LOG_READ_COMPLETED=1',flush=True)
 except Stopped as exc:
  print('MANIFEST_LOG_READ_FAILURE='+str(exc),flush=True);raise SystemExit(1)from None
 except Exception:
  print('MANIFEST_LOG_READ_FAILURE=UNCLASSIFIED',flush=True);raise SystemExit(1)from None

if __name__=='__main__':main()
