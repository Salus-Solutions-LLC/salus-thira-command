import copy,hashlib,json,random,unittest
from tools import source_hold_lossless_pack as p,private_knowledge_manifest as m

def fixture(count,high_entropy=False):
    candidate=[];bulk=[];physical={}
    for i in range(count):
        sid=hashlib.sha256(('fictional-id-'+str(i)).encode()).hexdigest()[:26].upper()
        digest=hashlib.sha256(('fictional-body-'+str(i)).encode()).hexdigest()
        name=('SYNTHETIC-'+hashlib.sha256(('fictional-name-'+str(i)).encode()).hexdigest()+'.docx')if high_entropy else 'SYNTHETIC policy document '+str(i)+'.docx'
        etag='"'+hashlib.sha256(('fictional-etag-'+str(i)).encode()).hexdigest()[:64 if high_entropy else 32]+'",1'
        candidate.append({'id':i,'source_drive_id':'SYNTHETIC_DRIVE','source_item_id':sid,'source_name':name,'source_etag':etag,'source_sha256':digest,'source_modified_at':'2026-11-30T00:00:00Z','status':'fictional','reviewed_at':None,'source_archive_item_id':None,'source_archive_etag':None})
        bulk.append({'drive_id':'SYNTHETIC_DRIVE','pending_id':'SYNTHETIC_PENDING','item_id':sid,'name':name,'etag':etag,'status':'fictional','updated_at':'2026-11-30T00:00:00Z'})
        physical[sid]={'name':name,'etag':etag,'modified':'2026-11-30T00:00:00Z'}
    before={'observed_at':'2026-11-30T00:00:00Z','metadata':{'candidate':candidate,'bulk':bulk,'hold':[]},'protected_controls':{'count':7,'sha256':'a'*64},'existing_receipts':[]}
    after={**before,'observed_at':'2026-11-30T00:01:00Z'}
    return {'schema':1,'binding':{'task':'synthetic','run':'123','attempt':1},'database_before':before,'database_after':after,'physical_before':physical,'physical_after':physical,'comparison':{'database_metadata_equal':True,'physical_versions_equal':True,'protected_controls_equal':True},'database_writes':0,'new_consideration_receipts':0,'source_content_exported':False,'qualification_completed':False,'reader_activated':False,'scope':'Fictional test only'}

class PackTests(unittest.TestCase):
    def test_tag_collisions_null_types_unicode_and_empty_values_round_trip(self):
        values=[None,False,True,0,1,-1,1.25,'','é🚦\n"\\',[],{},[0],[None],[-1,0],{'codec':p.CODEC,'strings':['x'],'tree':[0]},('tuple',1)]
        for v in values:
            with self.subTest(value=v):self.assertEqual(p.canonical(p.unpack(p.pack(v,100000),100000)),p.canonical(v))
    def test_seeded_nested_json_round_trip(self):
        rng=random.Random(20261130)
        def value(depth):
            if depth==0:return rng.choice([None,False,True,1,-3,1.5,'SYNTHETIC','é🚦'])
            return rng.choice([lambda:[value(depth-1)for _ in range(rng.randrange(4))],lambda:{str(i):value(depth-1)for i in range(rng.randrange(4))},lambda:value(0)])()
        for _ in range(100):
            v=value(4);self.assertEqual(p.canonical(p.unpack(p.pack(v,100000),100000)),p.canonical(v))
    def test_changed_observations_and_false_comparisons_are_preserved(self):
        v=fixture(3);v['database_after']=copy.deepcopy(v['database_after']);v['database_after']['metadata']['candidate'][0]['status']='different';v['physical_after']=copy.deepcopy(v['physical_after']);v['physical_after'].pop(next(iter(v['physical_after'])));v['comparison']={k:False for k in v['comparison']}
        self.assertEqual(p.unpack(p.pack(v,m.MAX_PLAINTEXT),m.MAX_PLAINTEXT),v)
    def test_unknown_schema_bad_indices_and_tampered_identity_rejected(self):
        original=p.pack({'x':'text'},1000)
        for change in [lambda x:x.update(extra=1),lambda x:x.update(codec='unknown'),lambda x:x.update(tree=[True]),lambda x:x.update(tree=[-1]),lambda x:x.update(tree=[999]),lambda x:x.update(tree=[]),lambda x:x.update(tree=['raw']),lambda x:x.update(original_sha256='0'*64),lambda x:x.update(original_bytes=True)]:
            v=copy.deepcopy(original);change(v)
            with self.assertRaises(ValueError):p.unpack(v,1000)
        for node in [[-1,0],[-1,-1],[-1,True]]:
            v=copy.deepcopy(original);v['containers']=[node];v['tree']=[-1,0]
            with self.assertRaises(ValueError):p.unpack(v,1000)
    def test_original_plaintext_depth_and_expansion_bounds_remain(self):
        with self.assertRaisesRegex(ValueError,'PLAINTEXT_BOUND'):p.pack('x'*1000,100)
        v=None
        for _ in range(70):v=[v]
        with self.assertRaises(ValueError):p.pack(v,10000)
        v=p.pack(['x'*50]*20,10000);v['original_bytes']=100
        with self.assertRaisesRegex(ValueError,'DECOMPRESSION_BOUND'):p.unpack(v,100)
    def test_manifest_adapter_passes_existing_controls_and_rejects_binding_drift(self):
        adapter=p.PackedManifest(m);self.assertEqual(adapter.MAX_ENVELOPE,3200000);self.assertIs(adapter.retain_private,m.retain_private)
        with self.assertRaisesRegex(ValueError,'ENVELOPE_SCOPE'):adapter.seal({'schema':1,'binding':{}},b'not accessed',{'different':True})
    def test_real_crypto_round_trip_authenticates_binding_and_preserves_all_fields(self):
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
        public=key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo)
        private=key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption())
        v=fixture(10);binding=v['binding'];envelope=p.PackedManifest(m).seal(v,public,binding)
        self.assertEqual(p.open_envelope(envelope,private,binding,m),v)
        with self.assertRaises(ValueError):p.open_envelope(envelope,private,{'different':True},m)
        decoded=json.loads(envelope);decoded['ciphertext']=decoded['ciphertext'][::-1]
        with self.assertRaises(Exception):p.open_envelope(m.canonical(decoded),private,binding,m)
    def test_fixture_preserves_original_bound_and_reduces_repeated_metadata(self):
        import zlib
        v=fixture(20000);raw=p.canonical(v);packed=p.pack(v,m.MAX_PLAINTEXT)
        self.assertLessEqual(len(raw),m.MAX_PLAINTEXT)
        self.assertEqual(p.unpack(packed,m.MAX_PLAINTEXT),v)
        old=len(zlib.compress(raw,9));new=len(zlib.compress(p.canonical(packed),9))
        self.assertGreater(old*4//3,m.MAX_ENVELOPE)
        self.assertLess(new*4//3+4096,m.MAX_ENVELOPE)
    def test_high_entropy_content_that_still_exceeds_limit_is_not_truncated(self):
        import zlib
        v=fixture(20000,high_entropy=True);packed=p.pack(v,m.MAX_PLAINTEXT)
        self.assertEqual(p.unpack(packed,m.MAX_PLAINTEXT),v)
        self.assertGreater(len(zlib.compress(p.canonical(packed),9))*4//3,m.MAX_ENVELOPE)
    def test_transport_round_trip_and_rejection_of_bombs_extra_streams_and_changed_hashes(self):
        import base64,bz2
        packed=p.pack(fixture(2),100000);box=p.pack_transport(packed,100000)
        self.assertEqual(p.open_transport(box,100000),packed)
        for change in [lambda b:b.update(codec='unknown'),lambda b:b.update(packed_bytes=True),lambda b:b.update(packed_bytes=1),lambda b:b.update(data='!'),lambda b:b.update(packed_sha256='0'*64),lambda b:b.update(data=base64.b64encode(base64.b64decode(b['data'])+bz2.compress(b'{}')).decode())]:
            bad=copy.deepcopy(box);change(bad)
            with self.assertRaises(ValueError):p.open_transport(bad,100000)
if __name__=='__main__':unittest.main()
