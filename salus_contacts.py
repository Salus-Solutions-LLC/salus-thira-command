"""Private SalCAPA work contacts. No member records, images or marketing grants."""
import json
import os
import re
import uuid
from contextlib import closing
from datetime import date, datetime, timezone
from hashlib import sha256

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

FIELDS = ('name', 'company', 'title', 'email', 'phone', 'mobile', 'website',
          'street', 'city', 'region', 'postal', 'country')
LOCAL = ('event', 'location', 'met', 'followup', 'relationship', 'source')
ROLES = {'System Administrator', 'Assessment Director', 'Lead Assessor',
         'Program Owner', 'SME Assessor'}
DDL = """CREATE TABLE IF NOT EXISTS salus_contact_books (
 tenant_id INTEGER NOT NULL, owner_id INTEGER NOT NULL, revision INTEGER NOT NULL,
 payload TEXT NOT NULL, PRIMARY KEY(tenant_id,owner_id))"""


def stamp():
    return datetime.now(timezone.utc).isoformat()


def stop(reason, status=400):
    raise HTTPException(status, reason)


def accounts():
    config = json.loads(os.getenv('SALUS_CONTACT_ACCOUNTS', '{}'))
    boxes = set()
    for key, spec in config.items():
        if not re.fullmatch(r'[1-9]\d*:[1-9]\d*', key) or not isinstance(spec, dict):
            stop('Invalid account configuration', 503)
        if spec.get('mailbox'):
            oid = str(uuid.UUID(spec['mailbox']))
            if (oid in boxes or spec.get('business_only') is not True or
                    not re.fullmatch(r'[A-Za-z0-9_=+/-]{8,512}', spec.get('folder', ''))):
                stop('A unique work-only address book is required', 503)
            boxes.add(oid)
    return config


def identity(conn, tenant, uid, cfg):
    spec = cfg.get(f'{tenant}:{uid}')
    row = conn.execute('SELECT username,role,status FROM users WHERE tenant_id=? AND id=?',
                       (tenant, uid)).fetchone()
    if (not spec or not row or row['status'] != 'Active' or row['role'] not in ROLES
            or spec.get('username') != row['username']):
        stop('Work contacts unavailable', 403)
    return spec


def read(conn, tenant, uid):
    row = conn.execute('SELECT revision,payload FROM salus_contact_books WHERE tenant_id=? AND owner_id=?',
                       (tenant, uid)).fetchone()
    if not row:
        return 0, {'cards': {}, 'inbox': {}, 'sync': False}
    return row['revision'], json.loads(row['payload'])


def write(conn, tenant, uid, rev, book, audit, action):
    data = json.dumps(book, ensure_ascii=False)
    if rev:
        result = conn.execute('UPDATE salus_contact_books SET revision=revision+1,payload=? '
                              'WHERE tenant_id=? AND owner_id=? AND revision=?',
                              (data, tenant, uid, rev))
    else:
        result = conn.execute('INSERT INTO salus_contact_books(tenant_id,owner_id,revision,payload) '
                              'VALUES(?,?,1,?) ON CONFLICT(tenant_id,owner_id) DO NOTHING',
                              (tenant, uid, data))
    if result.rowcount != 1:
        stop('The list changed. Refresh before saving.', 409)
    audit(conn, 'CONTACT_'+action, 'contact_book', uid, user_name=f'staff-{uid}', tenant_override=tenant)
    conn.commit()
    return rev+1


def printed_contact_text(report):
    """Only the worker's printed section may supply contact details."""
    header = '[Recognized English printed text — Derived — Unverified]'
    metadata = '[Selected source-stored metadata — not independently verified]'
    start, _, rest = report.partition('\n')
    body, trailer, _ = rest.partition('\n\n[Processing limitations]\n')
    printed = body.partition('\n\n' + metadata + '\n')[0].strip()
    if start != header or not trailer or not printed or printed == '[Printed text not recognized]':
        stop('No readable contact text. Try another photo or paste the details.', 422)
    return printed[:24000]


def extract(text):
    """Untrusted OCR/vCard input is data only. Never follow a scanned link."""
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    out = {}
    labels = {'fn':'name', 'name':'name', 'org':'company', 'company':'company',
              'title':'title', 'email':'email', 'url':'website', 'website':'website',
              'tel':'phone', 'phone':'phone', 'mobile':'mobile', 'address':'street'}
    other = []
    for line in lines:
        key, sep, val = line.partition(':')
        label = key.lower().split(';')[0].strip()
        if sep and label == 'adr':
            parts = val.split(';')
            out.update(zip(('street','city','region','postal','country'),parts[2:7]))
        elif sep and label in labels:
            field = 'mobile' if 'cell' in key.lower() else labels[label]
            out.setdefault(field, val.strip().removeprefix('tel:').removeprefix('mailto:'))
        elif re.search(r'[\w.+-]+@[\w.-]+\.\w+', line):
            out.setdefault('email', re.search(r'[\w.+-]+@[\w.-]+\.\w+', line)[0])
        elif re.search(r'(?:https?://|www\.)\S+', line, re.I):
            out.setdefault('website',re.search(r'(?:https?://|www\.)\S+',line,re.I)[0])
        elif re.match(r'^\d+\s+\w+',line) and re.search(r'[a-zA-Z]{3}',line):
            out.setdefault('street',line)
        elif re.search(r'\+?\d[\d ().-]{6,}\d',line):
            out.setdefault('mobile' if 'phone' in out else 'phone',re.search(r'\+?\d[\d ().-]{6,}\d',line)[0])
        elif not sep:
            other.append(line)
    for field, line in zip(('name','title','company'),other):
        out.setdefault(field,line)
    return out


def clean(values, fields):
    if not isinstance(values, dict):
        stop('Review the contact fields.')
    result = {}
    for k in fields:
        v = values.get(k, '')
        if not isinstance(v,str) or len(v)>320 or any(ord(i)<32 for i in v):
            stop('Review the '+k+' field.')
        result[k] = v.strip()
    if result.get('email') and not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',result['email']):
        stop('Review the email address.')
    for key in ('met','followup'):
        if result.get(key):
            try:
                date.fromisoformat(result[key])
            except ValueError:
                stop('Check the date.')
    return result


def matches(a,b):
    def numbers(x):
        return {re.sub(r'\D','',x.get(k,'')) for k in ('phone','mobile')} - {''}
    def same(k):
        return a.get(k) and a[k].casefold()==b.get(k,'').casefold()
    return bool(same('email') or numbers(a)&numbers(b) or
                (same('name') and (same('company') or not a.get('company') or not b.get('company'))))


def binding(spec):
    return sha256(json.dumps([spec.get(k) for k in ('username','mailbox','folder')]).encode()).hexdigest()


def change(book, data, spec, peers):
    action = data.get('action')
    if action == 'sync':
        if data.get('enable') is True:
            if not spec.get('mailbox') or data.get('confirmed') is not True:
                stop('An approved business-only mailbox is required.')
            if book.get('binding',binding(spec))!=binding(spec):
                stop('Mailbox changed. Reconcile existing links first.',409)
            book['binding'] = binding(spec)
            book['sync'] = True
        else:
            book['sync'] = False
        return 'SYNC_ON' if book['sync'] else 'SYNC_OFF'
    if action=='ignore' and data.get('lead'):
        return 'IGNORE'
    cards = book['cards']
    key = data.get('id','')
    card = cards.get(key)
    incoming = data.get('incoming','')
    item = book['inbox'].get(incoming)
    if (incoming and not item) or (key and not card):
        stop('Refresh your contacts.',409)
    if action=='dismiss' and item:
        book['ignored'] = list(set(book.get('ignored',[])) | {item['remote']})
        del book['inbox'][incoming]
        return 'DISMISS'
    if action=='disconnect' and card and card.get('remote') and not card.get('pending'):
        book['ignored'] = list(set(book.get('ignored',[])) | {card['remote']})
        for k in ('remote','etag','base','conflict'):
            card.pop(k,None)
        card.pop('blocked',None)
        card.update(publish=False)
        return 'DISCONNECT'
    if action=='archive' and card:
        if card.get('remote') or card.get('pending'):
            stop('Resolve the phone link first.',409)
        card.update(archived=True,share=[],publish=False)
        return 'ARCHIVE'
    if action!='save' or data.get('confirmed') is not True:
        stop('Review and confirm the business contact.')
    fields = clean(data.get('fields'), FIELDS+LOCAL)
    if data.get('publish') is True and not fields['name']:
        fields['name'] = fields['company']
    if not (fields['name'] or fields['company']) or not fields['source']:
        stop('Provide a name or organization and the source.')
    shares = data.get('share',[])
    if not isinstance(shares,list) or any(not isinstance(i,str) or i not in peers for i in shares):
        stop('Invalid recipient.',403)
    restricted = data.get('restricted') is not False
    publish = data.get('publish') is True
    if restricted and (shares or publish or incoming):
        stop('Restricted contacts must remain private.')
    if card and card.get('archived'):
        stop('This contact is archived.',409)
    if card and card.get('pending'):
        stop('Reconcile the pending Microsoft write before editing.',409)
    if card and card.get('remote') and (restricted or not publish):
        stop('Disconnect the work copy first. Previously exported copies remain on devices.',409)
    if data.get('lead') and (publish or shares):
        stop('Save and review the new source information privately before distributing it.')
    if item and shares:
        stop('Review the imported contact before sharing it.')
    if item and ((card and card.get('remote')) or not publish):
        stop('Review this work phone link separately.')
    if card and card.get('conflict') and data.get('resolved') is not True:
        stop('Compare the phone and SalCAPA versions first.',409)
    duplicates = [k for k,c in cards.items() if k!=key and not c.get('archived') and matches(fields,c['fields'])]
    if duplicates and data.get('distinct') is not True:
        stop({'message':'Possible duplicate. Open the existing contact or confirm a different person.',
              'matches':duplicates},409)
    if incoming:
        fields['source'] = 'Microsoft 365 work contacts'
    if card and card.get('blocked'):
        stop('Resolve multiple work phone values before editing.',409)
    obj = card or {'created':stamp(),'origin':fields['source']}
    if item:
        obj.update(remote=item['remote'],base=item['fields'],etag=item['etag'])
        del book['inbox'][incoming]
    if obj.get('conflict'):
        if obj['conflict'].get('deleted'):
            stop('Disconnect this missing work copy first.',409)
        obj.update(base=obj['conflict']['fields'],etag=obj['conflict']['etag'])
        del obj['conflict']
    if not obj.get('history') or fields!=obj.get('fields'):
        obj.setdefault('history',[]).append({'at':stamp(),'source':fields['source'],
            'changed':[k for k in fields if fields[k]!=obj.get('fields',{}).get(k)]})
    obj.update(fields=fields,share=shares,restricted=restricted,publish=publish,updated=stamp())
    cards[key or uuid.uuid4().hex] = obj
    return 'UPDATE' if card else 'ADD'

def install(app, core):
    if os.getenv('SALUS_CONTACTS_ENABLED') != '1':
        return
    with closing(core['db']()) as conn:
        conn.execute(DDL)
        conn.commit()

    def context(request, conn):
        who = core['auth_context'](request)
        t,u = who.get('tenant_id'),who.get('user_id')
        if core.get('protected_member_request') and core['protected_member_request'](request):
            stop('Staff access only.',403)
        if (who.get('auth_mode')!='oidc' or who.get('role') not in ROLES or not u
                or core['tenant_id'](request)!=t):
            stop('Staff sign-in required.',403)
        if request.method=='POST' and (request.headers.get('X-Salus-Contact')!='review'
                or request.headers.get('sec-fetch-site','same-origin')!='same-origin'):
            stop('Open the form from the dashboard.',403)
        cfg = accounts()
        spec = identity(conn,t,u,cfg)
        return t,u,spec,cfg

    def peers_for(conn,t,u,cfg):
        peers = {}
        for key in cfg:
            tid,other = map(int,key.split(':'))
            if tid==t and other!=u:
                try:
                    identity(conn,t,other,cfg)
                except HTTPException:
                    continue
                peers[str(other)] = conn.execute('SELECT display_name FROM users WHERE id=? AND tenant_id=?',
                                                  (other,t)).fetchone()['display_name'] or f'Staff {other}'
        return peers

    def response(obj):
        return JSONResponse(obj,headers={'Cache-Control':'private, no-store'})

    @app.get('/api/salcapa/work-contacts')
    def directory(request:Request, capability:bool=False):
        with closing(core['db']()) as conn:
            t,u,spec,cfg = context(request,conn)
            rev,book = read(conn,t,u)
            if capability:
                due = sum(1 for c in book['cards'].values() if not c.get('archived')
                          and c['fields'].get('followup') and c['fields']['followup']<=date.today().isoformat())
                return response({'available':True,'due':due})
            peers = peers_for(conn,t,u,cfg)
            shared = []
            for other,name in peers.items():
                for card in read(conn,t,int(other))[1]['cards'].values():
                    if not card.get('archived') and not card['restricted'] and str(u) in card['share']:
                        shared.append({'owner':name,'fields':clean(card['fields'],FIELDS)})
            cards = {}
            for k,c in book['cards'].items():
                if c.get('archived'):
                    continue
                cards[k] = {f:c[f] for f in ('fields','origin','share','restricted','publish','updated','created') }
                cards[k].update(linked=bool(c.get('remote')),pending=bool(c.get('pending')),blocked=bool(c.get('blocked')),
                                conflict=c.get('conflict',{}).get('fields'),deleted=bool(c.get('conflict',{}).get('deleted')))
            core['audit'](conn,'CONTACT_VIEW','contact_book',u,user_name=f'staff-{u}',tenant_override=t)
            conn.commit()
            from salus_contact_sources import candidates
            leads = {k:v for k,v in candidates(spec,t,u,conn).items() if k not in book.get('processed',{})}
            return response(dict(leads=leads,revision=rev,cards=cards,shared=shared,peers=peers,
                                 inbox={k:v['fields'] for k,v in book['inbox'].items()},
                                 sync=book['sync'],configured=bool(spec.get('mailbox')),
                                 last=book.get('last'),status=book.get('status')))

    @app.post('/api/salcapa/work-contacts')
    def save(request:Request, data:dict):
        with closing(core['db']()) as conn:
            t,u,spec,cfg = context(request,conn)
            rev,book = read(conn,t,u)
            if data.get('revision')!=rev:
                stop('List changed. Refresh and review again.',409)
            if not all(isinstance(data.get(k,''),str) for k in ('id','incoming','action')):
                stop('Invalid request.')
            from salus_contact_sources import qualify
            if data.get('lead') and (not isinstance(data['lead'],str) or
                    (data.get('action')=='save' and not isinstance(data.get('fields'),dict))):
                stop('Review the source fields.')
            qualify(book,spec,t,u,data,conn)
            action = change(book,data,spec,peers_for(conn,t,u,cfg))
            return response({'revision':write(conn,t,u,rev,book,core['audit'],action)})

    @app.post('/api/salcapa/work-contacts/scan')
    async def scan(request:Request):
        with closing(core['db']()) as conn:
            t,u,_,_ = context(request,conn)
            core['audit'](conn,'CONTACT_SCAN','contact_book',u,user_name=f'staff-{u}',tenant_override=t)
            conn.commit()
        mime = request.headers.get('content-type','').split(';')[0]
        if mime not in ('image/jpeg','image/png','text/plain'):
            stop('Choose a JPEG, PNG or plain text.',415)
        data = bytearray()
        async for part in request.stream():
            if len(data)+len(part)>(24000 if mime=='text/plain' else 8*1024*1024):
                stop('Image or text too large.',413)
            data.extend(part)
        if mime=='text/plain':
            text = data.decode('utf8','replace')
        else:
            from starlette.concurrency import run_in_threadpool
            from salcapa_image_ocr_processing import _decode_image
            ext = 'png' if mime=='image/png' else 'jpg'
            if not data.startswith(b'\x89PNG\r\n\x1a\n' if ext=='png' else b'\xff\xd8\xff'):
                stop('Unexpected image format.',415)
            try:
                text = (await run_in_threadpool(_decode_image,bytes(data),'scan.'+ext,mime))[0]
            except Exception:
                stop('Image could not be read. Paste device-recognized text or try a clearer photo.',422)
        if mime == 'text/plain':
            return response({'fields': extract(text[:24000]), 'text': text[:24000]})
        printed = printed_contact_text(text)
        return response({'fields': extract(printed),
                         'text': 'Unverified text. Compare with the original photo.\n' + printed})


def worker_audit(conn, action, entity_type, entity_id, *, user_name, tenant_override):
    conn.execute('INSERT INTO audit_log(ts,user_name,action,entity_type,entity_id,detail,tenant_id) '
                 'VALUES(?,?,?,?,?,?,?)',
                 (stamp(),'contact-worker',action,entity_type,entity_id,'',tenant_override))
