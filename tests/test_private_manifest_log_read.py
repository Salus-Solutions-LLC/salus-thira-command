import contextlib,hashlib,io,json,tempfile,unittest,urllib.error
from pathlib import Path
from unittest.mock import patch
from tools import read_private_manifest_logs as m

CUSTOMER='11111111-2222-3333-4444-555555555555'
class Response:
 def __init__(self,url,value):self.url=url;self.raw=value if isinstance(value,bytes)else json.dumps(value).encode();self.status=200
 def geturl(self):return self.url
 def read(self,n):return self.raw[:n]
 def __enter__(self):return self
 def __exit__(self,*args):pass
class Opener:
 def __init__(self,values):self.values=list(values);self.calls=[]
 def open(self,request,timeout):
  self.calls.append((request.get_method(),request.full_url,timeout))
  value=self.values.pop(0)
  if isinstance(value,Exception):raise value
  return Response(request.full_url,value)
def result(rows=None):
 return {'tables':[{'columns':[{'name':'TimeGenerated','type':'datetime'},{'name':'Marker','type':'string'}],
 'rows':rows if rows is not None else [['2026-11-28T18:01:00Z','PRIVATE_MANIFEST_STEP=consideration_search']]}]}
def metadata():
 return {'tables':[{'name':'ContainerAppConsoleLogs_CL','columns':[
  {'name':'TimeGenerated','type':'datetime'},{'name':'ContainerGroupName_s','type':'string'},{'name':'Log_s','type':'string'}]}]}

class ReadTests(unittest.TestCase):
 def test_full_read_is_three_gets_and_safe_projection(self):
  resource_id='/subscriptions/076f90cd-cc6a-4547-a4ff-de3fc1825472/resourceGroups/rg-salcapa-dev/providers/Microsoft.OperationalInsights/workspaces/salcapa-dev-b48224-logs'
  op=Opener([{'id':resource_id,'properties':{'customerId':CUSTOMER}},metadata(),result()]);reader=m.Reader(opener=op)
  with contextlib.redirect_stdout(io.StringIO()):rows=m.read_historical(reader,lambda resource:'fixture-token')
  self.assertEqual(rows,[{'at_utc':'2026-11-28T18:01:00Z','marker':'PRIVATE_MANIFEST_STEP=consideration_search'}])
  self.assertEqual(reader.reads,3);self.assertTrue(all(c[0]=='GET'and 0<c[2]<=30 for c in op.calls))
  self.assertIn('take+81',op.calls[-1][1]);self.assertNotIn('fixture-token',op.calls[-1][1])
 def test_existing_role_denial_is_not_retried(self):
  op=Opener([urllib.error.HTTPError(m.ARM_URL,403,'fixture',None,None)]);reader=m.Reader(opener=op)
  with self.assertRaisesRegex(m.Stopped,'EXISTING_READ_DENIED'):reader.get(m.ARM_URL,'fixture')
  self.assertEqual(len(op.calls),1)
 def test_fourth_get_is_denied_before_transport(self):
  op=Opener([{}, {}, {}, {}]);reader=m.Reader(opener=op)
  for _ in range(3):reader.get(m.ARM_URL,'fixture')
  with self.assertRaisesRegex(m.Stopped,'READ_BUDGET'):reader.get(m.ARM_URL,'fixture')
  self.assertEqual(len(op.calls),3)
 def test_other_token_resource_cannot_invoke_cli(self):
  with patch.object(m.subprocess,'run')as cli,self.assertRaisesRegex(m.Stopped,'TOKEN_RESOURCE_SCOPE'):
   m.azure_token('https://graph.microsoft.com')
  cli.assert_not_called()
 def test_existing_federated_identity_context_and_drift(self):
  account={'id':m.EXPECTED['subscription_id'],'tenantId':m.EXPECTED['tenant_id'],
   'user':{'type':'servicePrincipal','name':CUSTOMER}}
  with patch.dict(m.os.environ,{'EXPECTED_CLIENT_ID':CUSTOMER}),patch.object(m.subprocess,'run')as cli:
   cli.return_value.returncode=0;cli.return_value.stdout=json.dumps(account);m.verify_existing_context()
   for changed in [{**account,'tenantId':'other'}, {**account,'id':'other'},
    {**account,'user':{'type':'user','name':CUSTOMER}}]:
    cli.return_value.stdout=json.dumps(changed)
    with self.assertRaisesRegex(m.Stopped,'EXISTING_IDENTITY_SCOPE'):m.verify_existing_context()
 def test_other_endpoint_and_expired_budget_never_read(self):
  op=Opener([]);now=[0];reader=m.Reader(opener=op,clock=lambda:now[0])
  with self.assertRaisesRegex(m.Stopped,'ENDPOINT_SCOPE'):reader.get('https://graph.microsoft.com/v1.0/me','fixture')
  now[0]=121
  with self.assertRaisesRegex(m.Stopped,'READ_BUDGET'):reader.get(m.ARM_URL,'fixture')
  self.assertFalse(op.calls)
 def test_oversize_and_partial_responses_fail(self):
  for value,code in [(b'x'*2097153,'RESPONSE_BOUND'),({'error':{'code':'PartialError'},'tables':[]},'INCOMPLETE_RESPONSE')]:
   with self.subTest(code=code),self.assertRaisesRegex(m.Stopped,code):m.Reader(opener=Opener([value])).get(m.ARM_URL,'fixture')
 def test_workspace_drift_stops_before_log_read(self):
  op=Opener([{'id':'another-workspace','properties':{'customerId':CUSTOMER}}])
  with self.assertRaisesRegex(m.Stopped,'WORKSPACE_SCOPE'):m.read_historical(m.Reader(opener=op),lambda resource:'fixture')
  self.assertEqual(len(op.calls),1)
 def test_missing_known_schema_stops(self):
  op=Opener([{'id':m.ARM_ID,'properties':{'customerId':CUSTOMER}},{'tables':[]}])
  with contextlib.redirect_stdout(io.StringIO()),self.assertRaisesRegex(m.Stopped,'KNOWN_LOG_SCHEMA_UNAVAILABLE'):
   m.read_historical(m.Reader(opener=op),lambda resource:'fixture')
  self.assertEqual(len(op.calls),2)
 def test_partial_query_is_not_accepted(self):
  value=result();value['error']={'code':'PartialError'}
  with self.assertRaisesRegex(m.Stopped,'INCOMPLETE_QUERY'):m.validate_rows(value)
 def test_unknown_private_fields_are_rejected(self):
  for marker in ['PRIVATE_MANIFEST_FAILURE_CODE=fictional_private_source','PRIVATE_MANIFEST_SOURCE_ID=fictional_private_source']:
   with self.subTest(marker=marker),self.assertRaisesRegex(m.Stopped,'RESULT_MARKER_SCOPE'):
    m.validate_rows(result([['2026-11-28T18:01:00Z',marker]]))
 def test_known_failure_is_diagnostic_not_export_success(self):
  rows=m.validate_rows(result([['2026-11-28T18:01:00Z','PRIVATE_MANIFEST_FAILURE_CODE=READ_RETRY_DEFERRED']]))
  self.assertEqual(rows[0]['marker'],'PRIVATE_MANIFEST_FAILURE_CODE=READ_RETRY_DEFERRED')
 def test_zero_rows_does_not_manufacture_completion_marker(self):
  self.assertEqual(m.validate_rows(result([])),[])
 def test_time_row_and_column_bounds(self):
  for value,code in [(result([['2026-11-28T19:00:00Z','PRIVATE_MANIFEST_STEP=initial_controls']]),'RESULT_TIME_SCOPE'),
   (result([['2026-11-28T18:01:00Z','PRIVATE_MANIFEST_STEP=initial_controls']]*81),'RESULT_ROW_BOUND')]:
   with self.subTest(code=code),self.assertRaisesRegex(m.Stopped,code):m.validate_rows(value)
  value=result();value['tables'][0]['columns'].append({'name':'RawMessage','type':'string'})
  with self.assertRaisesRegex(m.Stopped,'RESULT_COLUMNS'):m.validate_rows(value)
 def test_redirect_denied(self):
  with self.assertRaisesRegex(m.Stopped,'REDIRECT_DENIED'):m.NoRedirect().redirect_request(None,None,None,None,None,None)
 def test_activation_hash_scope_and_boolean_attempt_are_strict(self):
  paths=['tools/read_private_manifest_logs.py','tests/test_private_manifest_log_read.py',
   '.github/workflows/salus-private-manifest-log-read-20261128.yml','tools/private_knowledge_manifest.py',
   'tools/recover_knowledge_outside_cohort_schema.py','tools/recover_knowledge_outside_cohort_log.py',
   'tools/validate_knowledge_outside_cohort_drift.py']
  with tempfile.TemporaryDirectory()as tmp:
   root=Path(tmp);a={**m.EXPECTED,'source_sha256':{}}
   for path in paths:
    p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'fixture');a['source_sha256'][path]=hashlib.sha256(b'fixture').hexdigest()
   m.verify_activation(root,a)
   a['allowed_attempts']=True
   with self.assertRaisesRegex(m.Stopped,'ACTIVATION_SCOPE'):m.verify_activation(root,a)
   a['allowed_attempts']=1;(root/paths[0]).write_bytes(b'changed')
   with self.assertRaisesRegex(m.Stopped,'SOURCE_HASH_DRIFT'):m.verify_activation(root,a)
 def test_pr_or_rerun_cannot_obtain_token(self):
  for event,attempt in [('pull_request','1'),('push','2')]:
   with patch.dict(m.os.environ,{'GITHUB_EVENT_NAME':event,'GITHUB_RUN_ATTEMPT':attempt}),patch.object(m,'azure_token')as token,contextlib.redirect_stdout(io.StringIO()),self.assertRaises(SystemExit):m.main()
   token.assert_not_called()

if __name__=='__main__':unittest.main()
