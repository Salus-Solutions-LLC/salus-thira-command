"""New separately approved activation; reuse fixed reads without replaying a run."""
import hashlib,importlib.util,json,os
from pathlib import Path
spec=importlib.util.spec_from_file_location('source_hold_preflight_core',Path(__file__).with_name('source_hold_preflight.py'))
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
ACT='deploy/azure/activations/source-hold-preflight-next-20261128.json'
PATHS={'tools/source_hold_preflight_next.py','tests/test_source_hold_preflight_next.py','.github/workflows/salus-source-hold-preflight-next-20261128.yml','tools/source_hold_preflight.py','deploy/azure/activations/source-hold-preflight-20261128.json',core.SNAPSHOT}
def activate(root,event,attempt):
 a=json.loads((root/ACT).read_text())
 core.need(event=='push'and attempt=='1','EXECUTION_SCOPE')
 expected={'schema_version':1,'operation':'source_hold_preflight_next','allowed_attempts':1,'maximum_commands':6,'maximum_seconds':240,'resource_writes':0,'database_reads':0,'database_writes':0,'snapshot_retry':False}
 core.need(set(a)==set(expected)|{'guarded_sha256'}and all(a.get(k)==v for k,v in expected.items()),'ACTIVATION_SCOPE')
 core.need(set(a['guarded_sha256'])==PATHS,'SOURCE_SCOPE')
 for p,h in a['guarded_sha256'].items():core.need(hashlib.sha256((root/p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h,'SOURCE_DRIFT')
 return json.loads((root/core.SNAPSHOT).read_text())
def main():
 try:
  source=activate(Path(__file__).resolve().parents[1],os.environ.get('GITHUB_EVENT_NAME'),os.environ.get('GITHUB_RUN_ATTEMPT'))
  core.observe(source,os.environ.get('EXPECTED_CLIENT_ID',''))
 except core.Stopped as exc:print('SOURCE_HOLD_PREFLIGHT_FAILURE='+str(exc));return 1
 except Exception:print('SOURCE_HOLD_PREFLIGHT_FAILURE=UNCLASSIFIED');return 1
 return 0
if __name__=='__main__':raise SystemExit(main())
