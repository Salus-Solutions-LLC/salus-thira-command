"""Run periodically as one controlled job with its own mailbox-scoped identity."""
import json
import os
import uuid
from contextlib import closing
from urllib.parse import quote, urlsplit, urlencode

import httpx

from salus_contacts import FIELDS, accounts, binding, clean, identity, matches, read, stamp, write

SELECT = 'id,changeKey,categories,displayName,companyName,jobTitle,emailAddresses,businessPhones,mobilePhone,businessHomePage,businessAddress'
ADDRESS = dict(street='street',city='city',region='state',postal='postalCode',country='countryOrRegion')


def encode(fields):
    name = fields['name'] or fields['company']
    return dict(displayName=name,companyName=fields['company'],jobTitle=fields['title'],
                emailAddresses=[dict(address=fields['email'],name=name)] if fields['email'] else [],
                businessPhones=[fields['phone']] if fields['phone'] else [],
                mobilePhone=fields['mobile'],businessHomePage=fields['website'],
                businessAddress={v:fields[k] for k,v in ADDRESS.items()})


def decode(row):
    if any(str(x).strip().casefold() in {'private','personal','restricted','do not sync','confidential'}
           for x in row.get('categories') or []):
        raise ValueError('Not eligible for work sync')
    emails,phones = row.get('emailAddresses') or [],row.get('businessPhones') or []
    if len(emails)>1 or len(phones)>1:
        raise ValueError('Multiple values require mailbox review')
    values = dict(name=row.get('displayName'),company=row.get('companyName'),
                  title=row.get('jobTitle'),email=emails[0].get('address') if emails else '',
                  phone=phones[0] if phones else '',mobile=row.get('mobilePhone'),
                  website=row.get('businessHomePage'))
    values.update({k:(row.get('businessAddress') or {}).get(v) for k,v in ADDRESS.items()})
    return clean({k:v or '' for k,v in values.items()},FIELDS)


class Graph:
    def __init__(self, spec, credential, client):
        self.credential,self.client = credential,client
        self.path = '/v1.0/users/'+str(uuid.UUID(spec['mailbox']))+'/contactFolders/'+quote(spec['folder'],safe='')+'/contacts'
        self.url = 'https://graph.microsoft.com'+self.path

    def call(self, method, url, data=None, etag=None):
        dest = urlsplit(url)
        if (dest.scheme!='https' or dest.netloc!='graph.microsoft.com' or
                not (dest.path==self.path or dest.path.startswith(self.path+'/')) or
                '..' in dest.path or dest.fragment):
            raise ValueError('Unexpected Graph destination')
        headers = {'Authorization':'Bearer '+self.credential.get_token('https://graph.microsoft.com/.default').token}
        if etag:
            headers['If-Match'] = etag
        res = self.client.request(method,url,headers=headers,json=data,follow_redirects=False)
        res.raise_for_status()
        return res.json()

    def changes(self, cursor):
        url = cursor or self.url+'/delta?'+urlencode({'$select':SELECT})
        seen = {}
        for _ in range(200):
            page = self.call('GET',url)
            for item in page['value']:
                seen[item['id']] = item
            if '@odata.deltaLink' in page:
                return list(seen.values()),page['@odata.deltaLink']
            url = page['@odata.nextLink']
        raise ValueError('Too many pages')

    def send(self, card):
        body = encode(card['fields'])
        if not card.get('remote'):
            return self.call('POST',self.url,body)
        url = self.url+'/'+quote(card['remote'],safe='')
        existing = self.call('GET',url+'?'+urlencode({'$select':SELECT}))
        if not card.get('etag') or existing.get('@odata.etag')!=card['etag'] or decode(existing)!=card['base']:
            raise ValueError('Concurrent change')
        previous = encode(card['base'])
        patch = {k:v for k,v in body.items() if previous[k]!=v}
        if not patch:
            return existing
        patch['displayName'] = body['displayName']
        return self.call('PATCH',url,patch,card['etag'])


def receive(book, rows):
    cards = book['cards']
    linked = {c['remote']:c for c in cards.values() if c.get('remote')}
    queued = {c['remote']:k for k,c in book['inbox'].items()}
    blocked = set(book.get('blocked_ids',[]))
    for row in rows:
        rid = row['id']
        blocked.discard(rid)
        if rid in book.get('ignored',[]):
            continue
        card = linked.get(rid)
        if '@removed' in row:
            if card:
                card['conflict'] = {'deleted':True}
            if rid in queued:
                del book['inbox'][queued[rid]]
            continue
        try:
            fields = decode(row)
            if not (fields['name'] or fields['company']):
                raise ValueError()
        except Exception:
            blocked.add(rid)
            if rid in queued:
                del book['inbox'][queued[rid]]
            if card:
                card['blocked'] = True
            continue
        item = dict(remote=rid,fields=fields,etag=row.get('@odata.etag'))
        if not card:
            book['inbox'][queued.get(rid,uuid.uuid4().hex)] = item
            continue
        card.pop('blocked',None)
        local = clean(card['fields'],FIELDS)
        if card.get('pending') or card.get('conflict') or (fields!=card['base'] and fields!=local and (
                local!=card['base'] or card.get('share') or
                any(matches(fields,c['fields']) for c in cards.values() if c is not card and not c.get('archived')))):
            card['conflict'] = item
        else:
            if fields!=card['base']:
                changed = [k for k in FIELDS if fields[k]!=card['fields'][k]]
                card.setdefault('history',[]).append({'at':stamp(),'source':'Microsoft 365 work contacts','changed':changed})
                card['fields'].update(fields)
                card['updated'] = stamp()
            card.update(base=fields,etag=item['etag'])
    book['blocked_ids'] = sorted(blocked)
    book['exceptions'] = bool(blocked)
    return len(blocked)


def sync(conn,t,u,spec,graph,audit,check=None):
    rev,book = read(conn,t,u)
    if not book['sync'] or book.get('binding')!=binding(spec):
        return
    def commit(action):
        nonlocal rev
        if check:
            check()
        rev = write(conn,t,u,rev,book,audit,action)
    previous,start_rev = book.get("status"),rev
    rows,cursor = graph.changes(book.get('cursor'))
    receive(book,rows)
    book['cursor'] = cursor

    book['status'] = 'Review skipped or multi-value work contacts.' if book.get('exceptions') else 'Work mailbox checked'
    if rows or not book.get('last'):
        commit('PULL')
    for card in book['cards'].values():
        if (not card.get('publish') or card['restricted'] or card.get('archived')
                or card.get('pending') or card.get('conflict') or card.get('blocked')):
            continue
        fields = clean(card['fields'],FIELDS)
        if fields==card.get('base'):
            continue
        if not card.get('remote') and any(matches(fields,x['fields']) for x in book['inbox'].values()):
            book['status'] = 'Review possible duplicates before phone export.'
            continue
        if not card.get('remote') and book.get('exceptions'):
            book['status'] = 'Review skipped contacts before creating phone copies.'
            continue
        if card.get('remote') and not card.get('etag'):
            book['status'] = 'Work contact lacks a version tag. Export paused.'
            continue
        if check:
            check()
        card['pending'] = True
        commit('RESERVE')
        # A timed-out write stays reserved. Never blindly repeat it.
        result = graph.send(card)
        if card.get('remote') and result['id']!=card['remote']:
            raise ValueError('Contact changed')
        confirmed = decode(result)
        card.update(remote=result['id'],base=confirmed,etag=result.get('@odata.etag'))
        if fields!=confirmed:
            card['conflict'] = {'fields':confirmed,'etag':card['etag']}
        card.pop('pending')
        commit('PUSH')
    if any(c.get('pending') for c in book['cards'].values()):
        book['status'] = 'A work contact write requires reconciliation.'
    if rows or not book.get('last') or book.get('status')!=previous or rev!=start_rev:
        book['last'] = stamp()
        commit('CHECK')


def main():
    if os.getenv('SALUS_CONTACTS_ENABLED')!='1' or os.getenv('SALUS_CONTACT_WORKER')!='1':
        raise SystemExit('Work contact sync disabled')
    from azure.identity import ManagedIdentityCredential
    from database import connect_database
    from salus_contacts import worker_audit
    cfg = accounts()
    failures = 0
    with ManagedIdentityCredential(client_id=str(uuid.UUID(os.environ['SALUS_CONTACT_IDENTITY']))) as cred:
        with httpx.Client(timeout=20,trust_env=False) as client:
            for key,spec in cfg.items():
                if not spec.get('mailbox'):
                    continue
                t,u = map(int,key.split(':'))
                try:
                    with closing(connect_database()) as conn:
                        identity(conn,t,u,cfg)
                        sync(conn,t,u,spec,Graph(spec,cred,client),worker_audit,
                             check=lambda:identity(conn,t,u,cfg))
                except Exception:
                    failures += 1
    if failures:
        raise SystemExit('Work contact sync needs review. No automatic write retries.')


if __name__=='__main__':
    import sys
    import time
    if sys.argv[1:]==['--watch']:
        interval = int(os.environ['SALUS_CONTACT_POLL_SECONDS'])
        if not 300<=interval<=86400:
            raise SystemExit('Choose a job interval between five minutes and one day')
        while True:
            main()
            time.sleep(interval)
    elif len(sys.argv)==1:
        main()
    else:
        raise SystemExit('Use --watch or run once')
