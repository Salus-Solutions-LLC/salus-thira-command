import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from tools import source_hold_preflight_next as n
ROOT=Path(__file__).resolve().parents[1]
class NextTests(unittest.TestCase):
 def test_exact_new_activation_and_no_replay(self):
  self.assertEqual(n.activate(ROOT,'push','1'),json.loads((ROOT/n.core.SNAPSHOT).read_text()))
  for event,attempt in [('push','2'),('pull_request','1'),('workflow_dispatch','1')]:
   with self.assertRaises(n.core.Stopped):n.activate(ROOT,event,attempt)
 def test_source_drift_and_canonical_windows_bytes(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d)
   for p in [n.ACT,*n.PATHS]:
    dest=root/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/p).read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))
   n.activate(root,'push','1')
   with (root/'tools/source_hold_preflight.py').open('ab')as f:f.write(b'# drift')
   with self.assertRaisesRegex(n.core.Stopped,'SOURCE_DRIFT'):n.activate(root,'push','1')
 def test_still_six_fixed_read_commands(self):
  self.assertEqual(len(n.core.COMMANDS),6)
  self.assertFalse(any(set(cmd)&{'create','start','update','delete','set','exec'}for _,cmd in n.core.COMMANDS))
 def test_main_calls_only_existing_read_engine_after_new_activation(self):
  with patch.dict('os.environ',{'GITHUB_EVENT_NAME':'push','GITHUB_RUN_ATTEMPT':'1','EXPECTED_CLIENT_ID':'fixture'}),patch.object(n.core,'observe')as observe:
   self.assertEqual(n.main(),0);self.assertEqual(observe.call_count,1)
 def test_failure_keeps_fixed_code_without_source_values(self):
  import contextlib,io
  output=io.StringIO()
  with patch.dict('os.environ',{'GITHUB_EVENT_NAME':'push','GITHUB_RUN_ATTEMPT':'1'}),patch.object(n.core,'observe',side_effect=RuntimeError('secret source value')),contextlib.redirect_stdout(output):
   self.assertEqual(n.main(),1)
  self.assertEqual(output.getvalue(),'SOURCE_HOLD_PREFLIGHT_FAILURE=UNCLASSIFIED\n')
 def test_split_gate_preserves_branch_identity_and_dependency(self):
  text=(ROOT/'.github/workflows/salus-source-hold-preflight-next-20261128.yml').read_text()
  gate=text.split('  authorize_scoped:',1)[1].split('  prerequisite_read:',1)[0]
  run=text.split('  prerequisite_read:',1)[1]
  self.assertIn('environment: salcapa-dev-approval',gate);self.assertIn('permissions: {}',gate)
  self.assertNotIn('azure/login',gate)
  self.assertIn('needs: authorize_scoped',run);self.assertNotIn('environment:',run)
  self.assertIn('azure/login@',run);self.assertNotIn('workflow_dispatch',text)
  self.assertNotIn('job start',text);self.assertNotIn('upload-artifact',text)
if __name__=='__main__':unittest.main()
