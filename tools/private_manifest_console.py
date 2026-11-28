"""Verify fixed private-manifest completion markers without echoing raw logs."""
import argparse
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.private_knowledge_manifest import SAFE_FAILURE_CODES

EXPECTED = {'RETAINED':'1','OWNER_ONLY_VERIFIED':'1','SOURCE_CONTENT_EXPORTED':'0',
            'PUBLIC_ARTIFACT_CREATED':'0','PROTECTED_CONTROLS_UNCHANGED':'1','COMPLETE':'1'}
KEYS = {'PRIVATE_MANIFEST_'+key for key in EXPECTED} | {
    'PRIVATE_MANIFEST_ENCRYPTED_SHA256','PRIVATE_MANIFEST_ENCRYPTED_BYTES'}
STEPS = {'database_connection','initial_controls','initial_metadata',
         'consideration_search','final_metadata','final_controls',
         'source_version_reconciliation','private_retention'}

def safe_diagnostic_markers(text):
    rows={}
    allowed={'PRIVATE_MANIFEST_FAILURE_CODE':SAFE_FAILURE_CODES|{'UNCLASSIFIED'},
             'PRIVATE_MANIFEST_FAILURE_STAGE':{'preflight','source_consideration','private_retention'},
             'PRIVATE_MANIFEST_STEP':STEPS}
    for line in text.splitlines():
        match=re.search(r'(PRIVATE_MANIFEST_[A-Z0-9_]+)=([a-zA-Z0-9_-]+)\s*$',line)
        if not match:
            continue
        key,value=match.groups()
        if key in allowed and value in allowed[key]:
            rows['PRIVATE_MANIFEST_LAST_STEP' if key=='PRIVATE_MANIFEST_STEP' else key]=value
    return rows

def completion_markers(text):
    rows = {}
    for line in text.splitlines():
        match = re.search(r'(PRIVATE_MANIFEST_[A-Z0-9_]+)=([a-zA-Z0-9_-]+)\s*$', line)
        if not match:
            continue
        key, value = match.groups()
        # Progress/failure telemetry is not a completion assertion. Repeated
        # progress steps are expected, and arbitrary log text is never emitted.
        if key not in KEYS:
            continue
        if key in rows and rows[key] != value:
            raise ValueError('CONFLICTING_COMPLETION_MARKERS')
        rows[key] = value
    if any(rows.get('PRIVATE_MANIFEST_'+key) != value for key,value in EXPECTED.items()):
        raise ValueError('MANIFEST_COMPLETION_UNVERIFIED')
    if not re.fullmatch('[a-f0-9]{64}', rows.get('PRIVATE_MANIFEST_ENCRYPTED_SHA256','')):
        raise ValueError('ENCRYPTED_DIGEST_UNVERIFIED')
    value = rows.get('PRIVATE_MANIFEST_ENCRYPTED_BYTES','')
    if not value.isdecimal() or not 0 < int(value) <= 3_200_000:
        raise ValueError('ENCRYPTED_SIZE_UNVERIFIED')
    return rows

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--log',required=True)
    args=parser.parse_args()
    text=Path(args.log).read_text()
    for key,value in sorted(safe_diagnostic_markers(text).items()):
        print(key+'='+value)
    try:
        rows=completion_markers(text)
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    for key in sorted(rows):
        print(key+'='+rows[key])

if __name__=='__main__':
    main()
