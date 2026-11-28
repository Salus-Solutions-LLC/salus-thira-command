"""Emit fixed aggregate completion values; never echo arbitrary job output."""
import argparse,re
from pathlib import Path

PREFIX='SOURCE_HOLD_SNAPSHOT_'
EXPECTED={'RETAINED':'1','OWNER_ONLY_VERIFIED':'1','DATABASE_WRITES':'0','COMPLETE':'1'}
COMPARISONS=('DATABASE_METADATA_EQUAL','PHYSICAL_VERSIONS_EQUAL','PROTECTED_CONTROLS_EQUAL')
KEYS=set(EXPECTED)|set(COMPARISONS)|{'ENCRYPTED_BYTES','ENCRYPTED_SHA256'}

def completion_markers(text):
    rows={}
    for line in text.splitlines():
        match=re.search(r'\bSOURCE_HOLD_SNAPSHOT_([A-Z0-9_]+)=([A-Za-z0-9_]+)\s*$',line)
        if not match or match[1] not in KEYS:continue
        key,value=match.groups()
        if key in rows and rows[key]!=value:raise ValueError('CONFLICTING_SNAPSHOT_MARKERS')
        rows[key]=value
    if any(rows.get(k)!=v for k,v in EXPECTED.items()) or any(rows.get(k) not in {'0','1'} for k in COMPARISONS):
        raise ValueError('SNAPSHOT_COMPLETION_UNVERIFIED')
    if not re.fullmatch('[a-f0-9]{64}',rows.get('ENCRYPTED_SHA256','')):raise ValueError('SNAPSHOT_DIGEST_UNVERIFIED')
    size=rows.get('ENCRYPTED_BYTES','')
    if not size.isdecimal() or not 0<int(size)<=3_200_000:raise ValueError('SNAPSHOT_SIZE_UNVERIFIED')
    return {PREFIX+k:v for k,v in rows.items()}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);a=p.parse_args()
    try:rows=completion_markers(Path(a.log).read_text())
    except ValueError as exc:raise SystemExit(str(exc))from None
    for key,value in sorted(rows.items()):print(key+'='+value)
