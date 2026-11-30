import contextlib,copy,hashlib,io,json,unittest
from types import SimpleNamespace
from tools import source_hold_transport8 as t,source_hold_lossless_pack as p,private_knowledge_manifest as m
from tools import private_source_hold_snapshot_console as old_console
from tools import private_source_hold_snapshot_transport8_console as console
from tools import private_source_hold_snapshot_transport8 as controller

class TransportTests(unittest.TestCase):
    def markers(self,size):
        return '\n'.join('SOURCE_HOLD_SNAPSHOT_'+k+'='+v for k,v in {'RETAINED':'1','OWNER_ONLY_VERIFIED':'1','DATABASE_WRITES':'0','COMPLETE':'1','DATABASE_METADATA_EQUAL':'0','PHYSICAL_VERSIONS_EQUAL':'1','PROTECTED_CONTROLS_EQUAL':'0','ENCRYPTED_BYTES':str(size),'ENCRYPTED_SHA256':'a'*64}.items())
    def test_changed_cap_is_explicit_and_original_module_globals_stay_frozen(self):
        adapter=t.TransportManifest(m)
        self.assertEqual(adapter.MAX_ENVELOPE,8000000);self.assertEqual(adapter.MAX_PLAINTEXT,m.MAX_PLAINTEXT)
        for fn in ['calculate','retain_private','open_envelope']:
            old={'calculate':m.seal,'retain_private':m.retain_private,'open_envelope':m.open_envelope}[fn];new=getattr(adapter,fn)
            self.assertIs(new.__code__,old.__code__);self.assertIsNot(new.__globals__,old.__globals__)
            self.assertEqual({k:v for k,v in new.__globals__.items()if k!='MAX_ENVELOPE'},{k:v for k,v in old.__globals__.items()if k!='MAX_ENVELOPE'})
        self.assertEqual(m.MAX_ENVELOPE,3200000)
    def test_wrong_original_scope_is_rejected(self):
        for cap,plain in [(8000000,m.MAX_PLAINTEXT),(3200000,m.MAX_PLAINTEXT+1),(True,m.MAX_PLAINTEXT)]:
            with self.assertRaisesRegex(ValueError,'ENVELOPE_SCOPE'):t.TransportManifest(SimpleNamespace(MAX_ENVELOPE=cap,MAX_PLAINTEXT=plain))
    def test_actual_crypto_round_trip_for_fictional_payload_above_old_cap(self):
        import random
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
        public=key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo)
        private=key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption())
        payload={'schema':1,'binding':{'run':'fictional'},'fictional_entropy':random.Random(20261130).randbytes(3_000_000).hex()}
        with self.assertRaisesRegex(ValueError,'ENCRYPTED_TRANSPORT_BOUND'):p.PackedManifest(m).seal(payload,public,payload['binding'])
        output=io.StringIO();adapter=t.TransportManifest(m)
        with contextlib.redirect_stdout(output):envelope=p.PackedManifest(adapter).seal(payload,public,payload['binding'])
        self.assertGreater(len(envelope),3200000);self.assertLessEqual(len(envelope),8000000)
        self.assertEqual(p.open_envelope(envelope,private,payload['binding'],adapter),payload)
        self.assertEqual(output.getvalue().splitlines(),['SOURCE_HOLD_ENCRYPTED_CANDIDATE_BYTES='+str(len(envelope)),'SOURCE_HOLD_ENCRYPTED_LIMIT_BYTES=8000000'])
        with self.assertRaisesRegex(ValueError,'ENVELOPE_BOUND'):m.open_envelope(envelope,private,payload['binding'])
        self.assertEqual(m.MAX_ENVELOPE,3200000)
    def test_candidate_above_new_cap_stops_before_retention_and_logs_sizes_only(self):
        adapter=t.TransportManifest(m);adapter.calculate=lambda *a:b'x'*8000001;output=io.StringIO()
        with contextlib.redirect_stdout(output),self.assertRaisesRegex(ValueError,'ENCRYPTED_TRANSPORT_BOUND'):adapter.seal({'sensitive':'must not print'},b'',{})
        self.assertEqual(output.getvalue(),'SOURCE_HOLD_ENCRYPTED_CANDIDATE_BYTES=8000001\nSOURCE_HOLD_ENCRYPTED_LIMIT_BYTES=8000000\n')
    def test_new_console_accepts_bounded_size_without_treating_drift_as_pass(self):
        values=console.completion_markers(self.markers(8000000));self.assertEqual(values['SOURCE_HOLD_SNAPSHOT_PROTECTED_CONTROLS_EQUAL'],'0')
        with self.assertRaisesRegex(ValueError,'SNAPSHOT_SIZE_UNVERIFIED'):old_console.completion_markers(self.markers(8000000))
        for size in [0,8000001]:
            with self.assertRaises(ValueError):console.completion_markers(self.markers(size))
    def test_console_retains_full_owner_completion_digest_and_conflict_checks(self):
        text=self.markers(4000000)
        for value in [text.replace('OWNER_ONLY_VERIFIED=1','OWNER_ONLY_VERIFIED=0'),text.replace('COMPLETE=1','COMPLETE=0'),text.replace('ENCRYPTED_SHA256='+'a'*64,'ENCRYPTED_SHA256=bad'),text+'\nSOURCE_HOLD_SNAPSHOT_ENCRYPTED_BYTES=1']:
            with self.assertRaises(ValueError):console.completion_markers(value)
    def test_failure_size_evidence_is_bounded_complete_and_numeric_only(self):
        good='SOURCE_HOLD_ENCRYPTED_CANDIDATE_BYTES=9000000\nSOURCE_HOLD_ENCRYPTED_LIMIT_BYTES=8000000'
        self.assertEqual(controller.transport_sizes(good),{'CANDIDATE_BYTES':9000000,'LIMIT_BYTES':8000000})
        self.assertEqual(controller.transport_sizes('unrelated private message'),{})
        for value in [good.replace('9000000','100663297'),good.replace('LIMIT_BYTES=8000000','LIMIT_BYTES=9000000'),good.splitlines()[0],good+'\nSOURCE_HOLD_ENCRYPTED_CANDIDATE_BYTES=1']:
            with self.assertRaises(controller.Stopped):controller.transport_sizes(value)
if __name__=='__main__':unittest.main()
