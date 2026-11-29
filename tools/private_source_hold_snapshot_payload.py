"""Freeze the proposed one-use metadata-only source/hold snapshot."""
import argparse,base64,hashlib,json,re,zlib
from pathlib import Path

MODULES={'salcapa_knowledge_consideration':'salcapa_knowledge_consideration.py',
         'salus_manifest_helper':'tools/live_planning_evidence_search.py',
         'salus_private_manifest':'tools/private_knowledge_manifest.py',
         'salus_source_hold_snapshot':'tools/private_source_hold_snapshot.py'}
DENIED=('source_content_exported','source_permission_changes','reader_activation',
        'processing_or_retry_resume','operational_implementation','public_artifacts',
        'qualification_or_release_authority','production_deployment_authorized')

def bundle(root, activation, run, attempt, commit):
    root=Path(root).resolve()
    if not (str(attempt)=='1' and re.fullmatch(r'\d{1,20}',str(run)) and re.fullmatch('[a-f0-9]{40}',commit)):
        raise ValueError('SNAPSHOT_RUN_BINDING')
    expected={'operation':'private_source_hold_snapshot','task_key':'salus-source-hold-snapshot-20261128',
              'activation_id':'source-hold-snapshot-20261128','target_environment':'dev','resource_group':'rg-salcapa-dev',
              'allowed_attempts':1,'max_execution_seconds':900,'replica_retry_limit':0,'cpu':0.25,'memory_gib':0.5,
              'database_writes':0,'audit_receipt_insert_limit':0,'private_encrypted_file_create_limit':1}
    if any(type(activation.get(k)) is not type(v) or activation[k]!=v for k,v in expected.items()) or any(activation.get(k) is not False for k in DENIED):
        raise ValueError('SNAPSHOT_ACTIVATION_SCOPE')
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    public=base64.b64decode(activation['recipient_public_pem_base64'],validate=True)
    key=serialization.load_pem_public_key(public)
    if not (isinstance(key,rsa.RSAPublicKey) and key.key_size>=3072 and hashlib.sha256(public).hexdigest()==activation['public_key_sha256']):
        raise ValueError('SNAPSHOT_PUBLIC_KEY')
    required=set(MODULES.values())|{'tools/private_source_hold_snapshot_payload.py','tests/test_private_source_hold_snapshot.py',
        '.github/workflows/salus-source-hold-snapshot-20261128.yml','infra/azure/source-hold-snapshot-job.bicep','tools/knowledge_inventory_azure_transport.py','tools/private_source_hold_snapshot_console.py','.gitattributes'}
    if set(activation['guarded_source_sha256'])!=required:
        raise ValueError('SNAPSHOT_GUARD_MEMBERSHIP')
    for file,expected_hash in activation['guarded_source_sha256'].items():
        path=(root/file).resolve()
        if not path.is_relative_to(root) or hashlib.sha256(path.read_bytes()).hexdigest()!=expected_hash:
            raise ValueError('SNAPSHOT_SOURCE_BINDING')
    binding={'task':activation['task_key'],'run':str(run),'attempt':1,'workflow_commit':commit,
             'source_bindings':activation['guarded_source_sha256'],'public_key_sha256':activation['public_key_sha256']}
    modules=[{'name':name,'source':base64.b64encode((root/file).read_bytes()).decode()}for name,file in MODULES.items()]
    payload=base64.b64encode(zlib.compress(json.dumps({'modules':modules,'activation':activation,'binding':binding},separators=(',',':')).encode(),9)).decode()
    script='''import base64,json,os,sys,types,zlib
payload=json.loads(zlib.decompress(base64.b64decode(PAYLOAD)))
for row in payload['modules']:
 module=types.ModuleType(row['name']);sys.modules[row['name']]=module
 exec(compile(base64.b64decode(row['source']),'<frozen-snapshot-source>','exec'),module.__dict__)
from database import connect_database
from salcapa_m365_intake import GovernedM365Config,GovernedM365Intake
import salus_manifest_helper as helper
import salus_private_manifest as manifest
import salus_source_hold_snapshot as snapshot
intake=None
try:
 snapshot.require(os.getenv('SALUS_DB_BACKEND','').lower()=='postgres','SNAPSHOT_BACKEND')
 intake=GovernedM365Intake(GovernedM365Config.from_environment())
 intake.client=manifest.ReadRetryClient(intake.client)
 snapshot.execute(connect_database,intake,helper,manifest,payload['activation'],payload['binding'])
except Exception as exc:
 code=exc.args[0] if type(exc) is ValueError and len(exc.args)==1 else ''
 allowed={'SNAPSHOT_BACKEND','SNAPSHOT_DEADLINE','SNAPSHOT_NOT_READ_ONLY','SNAPSHOT_ROW_BOUND','SNAPSHOT_SQL_SCOPE','SNAPSHOT_PARAMETER_SCOPE','SNAPSHOT_PLAINTEXT_BOUND','SNAPSHOT_RUN_SCOPE','SNAPSHOT_RECIPIENT','SNAPSHOT_ROOT'}
 print('SOURCE_HOLD_SNAPSHOT_FAILURE_CODE='+(code if type(code)is str and code in allowed else manifest.diagnostic_failure_code(exc)),flush=True)
 print('SOURCE_HOLD_SNAPSHOT_FAILURE_TYPE='+type(exc).__name__,flush=True)
 raise SystemExit(1) from None
finally:
 if intake is not None:intake.client.close();intake.credential.close()
'''.replace('PAYLOAD',repr(payload))
    if len(script.encode())>100000:raise ValueError('SNAPSHOT_BOOTSTRAP_BOUND')
    return base64.b64encode(script.encode()).decode()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',default='.');p.add_argument('--activation',required=True)
    p.add_argument('--run',required=True);p.add_argument('--attempt',required=True);p.add_argument('--commit',required=True);a=p.parse_args()
    print(bundle(a.root,json.loads(Path(a.activation).read_text()),a.run,a.attempt,a.commit))
