import copy,json,subprocess,unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from tools import source_hold_preflight_resource_ids as p
ROOT=Path(__file__).resolve().parents[1]
SOURCE=json.loads((ROOT/p.SNAPSHOT).read_text())
class PreflightTests(unittest.TestCase):
 def values(self):
  image=SOURCE['expected_runtime_image_digest']
  return [
   {'id':p.SUB,'tenantId':p.TENANT,'user':{'type':'servicePrincipal','name':'fixture'}},
   {'id':'/subscriptions/076f90cd-cc6a-4547-a4ff-de3fc1825472/resourceGroups/rg-salcapa-dev/providers/Microsoft.App/containerApps/salcapa-dev-b48224','properties':{'template':{'containers':[{'image':image}]}}},
   {'id':'/subscriptions/076f90cd-cc6a-4547-a4ff-de3fc1825472/resourceGroups/rg-salcapa-dev/providers/Microsoft.App/jobs/salcapa-dev-b48224-kb-scan','properties':{'template':{'containers':[{'image':image,'env':[{'name':k,'value':'present'}for k in p.FIELDS]+[{'name':'SALUS_DB_BACKEND','value':'postgres'},{'name':'SALUS_POSTGRES_AUTH','value':'entra'}]}]}}},
   {'digest':SOURCE['execution_image_digest'].split('@')[1]},
   {'id':f'/subscriptions/{p.SUB}/resourceGroups/{p.GROUP}/providers/Microsoft.ManagedIdentity/userAssignedIdentities/salcapa-dev-b48224-identity','clientId':'a'*8+'-'+'a'*4+'-'+'a'*4+'-'+'a'*4+'-'+'a'*12},
   {'id':'/subscriptions/076f90cd-cc6a-4547-a4ff-de3fc1825472/resourceGroups/rg-salcapa-dev/providers/Microsoft.App/managedEnvironments/salcapa-dev-b48224-aca-env'}]
 def test_six_reads_once_and_safe_output(self):
  values=iter(self.values());calls=[];output=[]
  def run(cmd,**kw):calls.append(cmd);return SimpleNamespace(returncode=0,stdout=json.dumps(next(values)),stderr='')
  p.observe(SOURCE,'fixture',run=run,clock=lambda:0,emit=output.append)
  self.assertEqual(len(calls),6);self.assertEqual(output[-1],'SOURCE_HOLD_PREFLIGHT_COMPLETE=1')
  self.assertFalse(any('present'in line or 'fixture'in line for line in output))
  self.assertEqual([tuple(c[1:-3])for c in calls],[cmd for _,cmd in p.COMMANDS])
 def test_command_allowlist_has_no_resource_mutation_or_snapshot(self):
  self.assertEqual([cmd[:2]for _,cmd in p.COMMANDS],[('account','show'),('rest','--method'),('rest','--method'),('acr','repository'),('identity','show'),('containerapp','env')])
  for _,cmd in p.COMMANDS:
   self.assertFalse(set(cmd)&{'create','start','update','delete','set','exec','invoke','query'})
   if cmd[0]=='rest':self.assertEqual(cmd[2],'get')
 def test_failure_never_echoes_arbitrary_error_and_stops(self):
  calls=[]
  def run(*a,**kw):calls.append(1);return SimpleNamespace(returncode=1,stdout='private',stderr='AuthorizationFailed private source and bearer secret')
  with self.assertRaisesRegex(p.Stopped,'^ACCOUNT_AuthorizationFailed$'):p.observe(SOURCE,'fixture',run=run,clock=lambda:0,emit=lambda _:None)
  self.assertEqual(len(calls),1)
  self.assertEqual(p.safe_failure('sensitive unknown details'),'UNCLASSIFIED')
 def test_timeout_no_retry(self):
  calls=[]
  def run(*a,**kw):calls.append(1);raise subprocess.TimeoutExpired('private',35)
  with self.assertRaisesRegex(p.Stopped,'ACCOUNT_TIMEOUT'):p.observe(SOURCE,'fixture',run=run,clock=lambda:0,emit=lambda _:None)
  self.assertEqual(len(calls),1)
 def test_invalid_and_oversize_response(self):
  for raw in ['invalid','a'*(1024*1024+1)]:
   with self.assertRaises(p.Stopped):p.observe(SOURCE,'fixture',run=lambda *a,**k:SimpleNamespace(returncode=0,stdout=raw,stderr=''),clock=lambda:0,emit=lambda _:None)
 def test_context_and_resource_drift(self):
  for index in range(6):
   value=self.values()[index];value['id']='wrong';value['digest']='wrong'
   with self.assertRaises(p.Stopped):p.inspect(p.COMMANDS[index][0],value,SOURCE,'fixture')
 def test_worker_image_backend_auth_required_field_and_duplicate_drift(self):
  original=self.values()[2]
  for mode in ['image','backend','auth','field','duplicate']:
   value=copy.deepcopy(original);c=value['properties']['template']['containers'][0]
   if mode=='image':c['image']='wrong'
   if mode=='backend':c['env'][-2]['value']='wrong'
   if mode=='auth':c['env'][-1]['value']='wrong'
   if mode=='field':c['env'][0]['value']=''
   if mode=='duplicate':c['env'].append(c['env'][0])
   with self.subTest(mode=mode),self.assertRaises(p.Stopped):p.inspect('WORKER',value,SOURCE,'fixture')
 def test_deadline_stops_before_command(self):
  times=iter([0,241])
  with self.assertRaisesRegex(p.Stopped,'TOTAL_DEADLINE'):p.observe(SOURCE,'fixture',run=lambda *_:self.fail(),clock=lambda:next(times))
 def test_activation_and_consumed_attempt_rejected(self):
  self.assertEqual(p.activation(ROOT,'push','1'),SOURCE)
  for event,attempt in [('push','2'),('workflow_dispatch','1'),('pull_request','1')]:
   with self.assertRaises(p.Stopped):p.activation(ROOT,event,attempt)
 def test_source_tampering_rejected_and_crlf_only_equivalent(self):
  a=json.loads((ROOT/p.ACT).read_text())
  with tempfile.TemporaryDirectory()as d:
   dest=Path(d)
   for name in [p.ACT,*a['guarded_sha256']]:
    file=dest/name;file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes((ROOT/name).read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))
   self.assertEqual(p.activation(dest,'push','1'),SOURCE)
   with (dest/'tools/source_hold_preflight_resource_ids.py').open('ab')as f:f.write(b'# changed')
   with self.assertRaisesRegex(p.Stopped,'SOURCE_DRIFT'):p.activation(dest,'push','1')
 def test_workflow_is_separately_gated_and_does_not_rearm_snapshot(self):
  text=(ROOT/'.github/workflows/salus-source-hold-preflight-resource-ids-20261128.yml').read_text()
  self.assertIn('environment: salcapa-dev-approval',text)
  self.assertNotIn('workflow_dispatch',text);self.assertNotIn('upload-artifact',text)
  self.assertNotIn('job start',text);self.assertNotIn('job create',text)
  self.assertEqual(text.count('run: python tools/source_hold_preflight_resource_ids.py'),1)
 def test_independent_provider_shaped_ids_pass_and_old_validator_fails(self):
  # ARM response id is a path, distinct from the HTTPS request URI. See the
  # 2025-07-01 Container Apps/Jobs/Managed Environments GET sample responses.
  # Literal fixture paths are deliberately independent of implementation BASE.
  from tools import source_hold_preflight as prior
  for index in [1,2,5]:
   stage=p.COMMANDS[index][0];value=self.values()[index]
   self.assertTrue(value['id'].startswith('/subscriptions/'))
   p.inspect(stage,value,SOURCE,'fixture')
   with self.assertRaises(prior.Stopped):prior.inspect(stage,value,SOURCE,'fixture')
 def test_request_url_is_rejected_as_response_resource_id(self):
  for index in [1,2,5]:
   value=self.values()[index];value['id']='https://management.azure.com'+value['id']
   with self.assertRaises(p.Stopped):p.inspect(p.COMMANDS[index][0],value,SOURCE,'fixture')
 def test_exact_scope_drift_query_and_extra_path_rejected(self):
  for index in [1,2,5]:
   original=self.values()[index]
   variants=[original['id'].replace('076f90cd','00000000'),original['id'].replace('rg-salcapa-dev','other-group'),original['id'].replace('Microsoft.App','Other.Provider'),original['id']+'-other',original['id']+'?api-version=2025-07-01',original['id']+'/child']
   for changed in variants:
    value=copy.deepcopy(original);value['id']=changed
    with self.subTest(index=index,changed=changed),self.assertRaises(p.Stopped):p.inspect(p.COMMANDS[index][0],value,SOURCE,'fixture')
 def test_resource_id_case_is_insensitive(self):
  for index in [1,2,5]:
   value=self.values()[index];value['id']=value['id'].upper();p.inspect(p.COMMANDS[index][0],value,SOURCE,'fixture')
 def test_fixed_read_commands_match_approved_engine(self):
  from tools import source_hold_preflight as prior
  self.assertEqual(p.COMMANDS,prior.COMMANDS)
 def test_protected_gate_and_branch_login_remain_split(self):
  text=(ROOT/'.github/workflows/salus-source-hold-preflight-resource-ids-20261128.yml').read_text()
  gate=text.split('  authorize_scoped:',1)[1].split('  prerequisite_read:',1)[0]
  run=text.split('  prerequisite_read:',1)[1]
  self.assertIn('environment: salcapa-dev-approval',gate);self.assertIn('permissions: {}',gate)
  self.assertNotIn('azure/login',gate);self.assertIn('needs: authorize_scoped',run)
  self.assertNotIn('environment:',run);self.assertEqual(run.count('azure/login@'),1)
if __name__=='__main__':unittest.main()
