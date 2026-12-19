"""Collect work-contact leads only from explicitly released source projections.

The owner adapter must enforce current per-recipient access before producing a
projection. No crawler, raw message storage, or access to private source stores.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from fastapi import HTTPException
from salus_contacts import FIELDS, clean, extract, stamp, stop


def from_salus(conn, source, row, tenant):
    """Read only pinned, released business excerpts. Never fetch linked URLs."""
    if not conn or not isinstance(row.get('record_id'),int):
        return {}
    if source == 'Shared web links':
        r = conn.execute('SELECT description,version FROM shared_web_links WHERE tenant_id=? AND id=?',
                         (tenant,row['record_id'])).fetchone()
        if not r or str(r['version'])!=str(row['version']):
            return {}
        text = r['description']
    elif source in ('Knowledge Library','OSINT','SalINTEL'):
        r = conn.execute("""SELECT i.content_sha256,d.content_text FROM salintel_material_index i
                    JOIN material_derivatives d ON d.id=i.derivative_id
                    WHERE i.tenant_id=? AND i.id=? AND i.status='Active' AND i.sensitivity='Standard'""",
                         (tenant,row['record_id'])).fetchone()
        if not r or r['content_sha256']!=row['version']:
            return {}
        text = r['content_text']
    else:
        return {}
    start,end = row['start'],row['end']
    if not (isinstance(start,int) and isinstance(end,int) and 0<=start<end<=len(text) and end-start<=2000):
        return {}
    snippet = text[start:end]
    if hashlib.sha256(snippet.encode()).hexdigest()!=row['excerpt_sha256']:
        return {}
    return extract(snippet)


def candidates(spec, tenant, uid, conn=None):
    """An empty or withdrawn manifest immediately hides all of its candidates."""
    found = {}
    for source, filename in spec.get('sources', {}).items():
        path = Path(filename)
        if not path.is_absolute() or not path.is_file() or path.stat().st_size > 12_000_000:
            continue
        with path.open(encoding='utf-8-sig') as stream:
            for line in stream:
                if len(line)>30000:
                    continue
                try:
                    row = json.loads(line)
                    if (row.get('tenant')!=tenant or row.get('recipient')!=uid or
                            row.get('source')!=source or row.get('classification')!='business'
                            or row.get('allow_contact_review') is not True
                            or row.get('held') is not False or row.get('member_restricted') is not False
                            or row.get('personal') is not False):
                        continue
                    until = datetime.fromisoformat(row['expires'])
                    if not until.tzinfo or until<=datetime.now(timezone.utc):
                        continue
                    ref = str(row['reference']).strip()
                    version = str(row['version']).strip()
                    if not ref or not version or len(source)+len(ref)+len(version)>290:
                        continue
                    if 'record_id' in row:
                        data = from_salus(conn,source,row,tenant)
                    else:
                        data = row.get('fields') or extract(row.get('work_text',''))
                    fields = clean(data,FIELDS)
                    if not any(fields[k] for k in ('email','phone','mobile','website')):
                        continue
                    key = hashlib.sha256(json.dumps([tenant,uid,source,ref,version,fields],
                                                    sort_keys=True).encode()).hexdigest()
                    found[key] = {'fields':fields,'source':f'{source} / {ref} / {version}'}
                except (ValueError,TypeError,KeyError,AttributeError,HTTPException):
                    continue
    return found


def qualify(book, spec, tenant, uid, data, conn=None):
    key = data.get('lead')
    if not key:
        return
    if not isinstance(key,str):
        raise ValueError()
    item = candidates(spec,tenant,uid,conn).get(key)
    if not item or key in book.get('processed',{}):
        stop('Source changed, expired, or already reviewed.',409)
    if data.get('action')=='save':
        if data.get('verified') is not True or data.get('incoming'):
            stop('Verify the business details and permitted use at the original source.')
        data['fields']['source'] = item['source']
    elif data.get('action')!='ignore':
        stop('Choose review or dismiss.')
    book.setdefault('processed',{})[key] = {'at':stamp(),'decision':data['action']}
