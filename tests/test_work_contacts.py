"""Offline tests. All contacts and mailbox responses are fictional."""
import json
import sqlite3
import uuid
from types import SimpleNamespace

import httpx
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

import salus_contacts as contacts
import salus_contact_sync as worker

PATH='/api/salcapa/work-contacts'
HEADERS={'X-Salus-Contact':'review'}
SPEC={'username':'staff1','mailbox':str(uuid.uuid4()),'business_only':True,'folder':'ExampleFolder'}
CONFIG={'1:1':SPEC,'1:2':{'username':'staff2'},'2:3':{'username':'staff3'}}
PERSON=dict(name='Avery West',company='Test Firm',title='Director',email='avery@example.org',
            phone='+1 202 555 0101',source='Demo',event='Fictional event',followup='2026-12-20')


def db(path):
    con=sqlite3.connect(path)
    con.row_factory=sqlite3.Row
    return con


def setup_server(path,session):
    with db(path) as con:
        con.executescript('''CREATE TABLE users(id INTEGER,tenant_id INTEGER,username TEXT,display_name TEXT,role TEXT,status TEXT);
          CREATE TABLE audit_log(ts TEXT,user_name TEXT,action TEXT,entity_type TEXT,entity_id INTEGER,detail TEXT,tenant_id INTEGER);''')
        for i in (1,2,3):
            con.execute('INSERT INTO users VALUES(?,?,?,?,?,?)',(i,2 if i==3 else 1,'staff'+str(i),'Staff '+str(i),'Lead Assessor','Active'))
    con.close()
    app=FastAPI()
    contacts.install(app,dict(db=lambda:db(path),auth_context=lambda r:session,
        tenant_id=lambda r:session['tenant_id'],audit=contacts.worker_audit))
    return app


@pytest.fixture()
def env(tmp_path,monkeypatch):
    monkeypatch.setenv('SALUS_CONTACTS_ENABLED','1')
    monkeypatch.setenv('SALUS_CONTACT_ACCOUNTS',json.dumps(CONFIG))
    context=dict(user_id=1,tenant_id=1,auth_mode='oidc',role='Lead Assessor')
    path=tmp_path/'db'
    with TestClient(setup_server(path,context)) as client:
        yield client,context,path


def send(client,**kwargs):
    data=dict(action='save',fields=PERSON,confirmed=True,revision=client.get(PATH).json()['revision'])
    return client.post(PATH,headers=HEADERS,json={**data,**kwargs})


def test_private(env):
    c,s,p=env
    assert send(c,share=['2']).status_code==400
    assert send(c,publish=True).status_code==400
    assert send(c,restricted=False,share=['3']).status_code==403
    assert send(c,restricted=False,share=['2']).status_code==200
    assert send(c,revision=0).status_code==409
    assert send(c).status_code==409
    s.update(user_id=2)
    result=c.get(PATH).json()
    assert not result['cards'] and len(result['shared'])==1
    assert 'event' not in result['shared'][0]['fields']
    s.update(user_id=3,tenant_id=2)
    assert not c.get(PATH).json()['shared']
    assert c.post(PATH,json={}).status_code==403
    s.update(auth_mode='prototype')
    assert c.get(PATH).status_code==403
    s.update(auth_mode='oidc',role='Contributor')
    assert c.get(PATH).status_code==403
    assert 'avery' not in str([tuple(r) for r in db(p).execute('SELECT * FROM audit_log')])


def test_capture(env):
    c,_,_=env
    def scan(data,mime):
        return c.post(PATH+'/scan',headers={**HEADERS,'Content-Type':mime},content=data)
    result=scan(b'BEGIN:VCARD\nFN:Avery West\nORG:Test Firm\nTEL;TYPE=CELL:2025550101\nEMAIL:a@example.org\nEND:VCARD','text/plain')
    assert result.json()['fields']==dict(name='Avery West',company='Test Firm',mobile='2025550101',email='a@example.org')
    assert scan(b'bad','image/png').status_code==415
    assert scan(b'x'*24001,'text/plain').status_code==413
    assert not c.get(PATH).json()['cards']
    assert contacts.extract('Avery West\nDirector\nTest Firm\na@example.org\n202-555-0101')['name']=='Avery West'


def test_source_expiry(env,tmp_path,monkeypatch):
    c,_,_=env
    f=tmp_path/'feed'
    config={'1:1':dict(SPEC,sources={'Library':str(f)})}
    monkeypatch.setenv('SALUS_CONTACT_ACCOUNTS',json.dumps(config))
    row=dict(tenant=1,recipient=1,allow_contact_review=True,held=False,member_restricted=False,
             classification='business',personal=False,expires='2099-01-01T00:00:00Z',
             work_text='Avery West\na@example.org',reference='Example1',version='1',source='Library')
    f.write_text('\n'.join(json.dumps({**row,**override}) for override in
        [{},{},{'reference':'held','held':True},{'reference':'restricted','member_restricted':True},
         {'reference':'expired','expires':'2000-01-01T00:00:00Z'},{'reference':'other','recipient':2},
         {'reference':'personal','personal':True}]))
    leads=c.get(PATH).json()['leads']
    assert len(leads)==1
    k=next(iter(leads))
    assert send(c,lead=k).status_code==400
    f.write_text('')
    assert send(c,lead=k,verified=True).status_code==409
    f.write_text(json.dumps(row))
    assert send(c,lead=k,verified=True).status_code==200
    assert not c.get(PATH).json()['leads']
    assert send(c,lead=k,verified=True).status_code==409


class Mailbox:
    def __init__(self):
        self.items=[]
        self.calls=[]
        self.fail=False

    def changes(self,cursor):
        items,self.items=self.items,[]
        return items,'cursor'

    def send(self,card):
        self.calls.append(worker.encode(card['fields']))
        if self.fail:
            raise TimeoutError()
        return {**self.calls[-1],'id':card.get('remote','one'),'@odata.etag':'v1'}


def run(p,m):
    with db(p) as con:
        worker.sync(con,1,1,SPEC,m,contacts.worker_audit)


def test_two_way_and_conflict(env):
    c,_,p=env
    m=Mailbox()
    assert send(c,restricted=False,publish=True).is_success
    run(p,m)
    assert not m.calls
    assert send(c,action='sync',enable=True).is_success
    run(p,m)
    assert len(m.calls)==1 and 'Fictional event' not in str(m.calls)
    key=next(iter(c.get(PATH).json()['cards']))
    m.items=[dict(m.calls[0],id='one',jobTitle='Principal',**{'@odata.etag':'v2'})]
    run(p,m)
    contact=c.get(PATH).json()['cards'][key]
    assert contact['fields']['title']=='Principal' and contact['fields']['event']==PERSON['event']
    assert len(m.calls)==1
    assert send(c,id=key,fields=dict(PERSON,title='Manager'),restricted=False,publish=True).is_success
    m.items=[dict(m.calls[0],id='one',jobTitle='Editor',**{'@odata.etag':'v3'})]
    run(p,m)
    assert c.get(PATH).json()['cards'][key]['conflict']['title']=='Editor'
    assert len(m.calls)==1
    assert send(c,id=key,restricted=False,publish=True,resolved=True).is_success
    run(p,m)
    assert len(m.calls)==2
    m.items=[{'id':'one','@removed':{'reason':'deleted'}}]
    run(p,m)
    assert c.get(PATH).json()['cards'][key]['deleted']
    assert send(c,id=key,action='disconnect').is_success
    assert send(c,id=key,action='archive').is_success


def test_phone_inbox_and_ambiguous_send(env):
    c,_,p=env
    m=Mailbox()
    send(c,action='sync',enable=True)
    m.items=[dict(id='new',displayName='New Person',mobilePhone='2025550123')]
    run(p,m)
    result=c.get(PATH).json()
    assert not result['cards'] and len(result['inbox'])==1
    assert send(c,restricted=False,publish=True).is_success
    m.fail=True
    with pytest.raises(TimeoutError):run(p,m)
    run(p,m)
    assert len(m.calls)==1


def test_graph_transport():
    calls=[]
    def respond(req):
        calls.append(req)
        if req.method=='PATCH':
            assert req.headers['If-Match']=='v1'
            assert json.loads(req.content)=={'jobTitle':'Lead','displayName':'Test'}
        return httpx.Response(200,json=dict(id='one',displayName='Test',**{'@odata.etag':'v1'}))
    fake=SimpleNamespace(get_token=lambda _:SimpleNamespace(token='synthetic'))
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        g=worker.Graph(SPEC,fake,client)
        with pytest.raises(ValueError):g.changes('https://example.org/redirect')
        assert not calls
        base=worker.decode({'displayName':'Test'})
        g.send(dict(remote='one',base=base,fields=dict(base,title='Lead'),etag='v1'))
    assert [x.method for x in calls]==['GET','PATCH']

def test_approved_index_excerpt_and_withdrawal(env,tmp_path,monkeypatch):
    import hashlib
    c,_,p=env
    f=tmp_path/'source'
    cfg={'1:1':dict(SPEC,sources={'OSINT':str(f)})}
    monkeypatch.setenv('SALUS_CONTACT_ACCOUNTS',json.dumps(cfg))
    text='Avery West\na@example.org'
    fingerprint=hashlib.sha256(text.encode()).hexdigest()
    with db(p) as con:
        con.executescript("""CREATE TABLE salintel_material_index(id INTEGER,tenant_id INTEGER,derivative_id INTEGER,
        content_sha256 TEXT,status TEXT,sensitivity TEXT);
        CREATE TABLE material_derivatives(id INTEGER,content_text TEXT);""")
        con.execute("INSERT INTO salintel_material_index VALUES(1,1,8,?,'Active','Standard')",(fingerprint,))
        con.execute("INSERT INTO material_derivatives VALUES(8,?)",(text,))
    f.write_text(json.dumps(dict(tenant=1,recipient=1,allow_contact_review=True,held=False,
        member_restricted=False,classification='business',personal=False,expires='2099-01-01T00:00:00Z',
        reference='Example2',version=fingerprint,source='OSINT',record_id=1,start=0,end=len(text),
        excerpt_sha256=fingerprint)))
    leads=c.get(PATH).json()['leads']
    assert len(leads)==1
    key=next(iter(leads))
    assert leads[key]['fields']['email']=='a@example.org'
    with db(p) as con:
        con.execute("UPDATE salintel_material_index SET sensitivity='Restricted'")
    assert send(c,lead=key,verified=True).status_code==409
    assert not c.get(PATH).json()['leads']


def test_revoked_recipient_and_duplicate_export(env):
    c,s,p=env
    m=Mailbox()
    assert send(c,action='sync',enable=True).is_success
    assert send(c,restricted=False,share=['2'],publish=True).is_success
    m.items=[dict(id='already',displayName='Avery West',companyName='Test Firm')]
    run(p,m)
    assert not m.calls
    with db(p) as con:
        con.execute("UPDATE users SET status='Disabled' WHERE id=2")
    s.update(user_id=2)
    assert c.get(PATH).status_code==403


def test_graph_pagination_and_rejected_cursor():
    calls=[]
    def respond(req):
        calls.append(req)
        return httpx.Response(200,json={'value':[{'id':'one','displayName':str(len(calls))}],
            '@odata.nextLink' if len(calls)==1 else '@odata.deltaLink':g.url+'/delta?next=1'})
    fake=SimpleNamespace(get_token=lambda _:SimpleNamespace(token='synthetic'))
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        g=worker.Graph(SPEC,fake,client)
        rows,cursor=g.changes(None)
        assert len(calls)==2 and rows==[{'id':'one','displayName':'2'}]
        assert cursor.startswith(g.url)
        with pytest.raises(ValueError):g.changes('https://graph.microsoft.com/v1.0/me/messages')


def test_mixed_or_reused_mailbox_is_denied(env,monkeypatch):
    monkeypatch.setenv('SALUS_CONTACT_ACCOUNTS',json.dumps({'1:1':dict(SPEC,business_only=False)}))
    with pytest.raises(HTTPException):contacts.accounts()
    monkeypatch.setenv('SALUS_CONTACT_ACCOUNTS',json.dumps({'1:1':SPEC,'1:2':SPEC}))
    with pytest.raises(HTTPException):contacts.accounts()

def test_image_review_uses_bounded_worker_and_no_raw_storage(env,monkeypatch):
    import salcapa_image_ocr_processing as ocr
    c,_,p=env
    def fake(data, filename, mime):
        assert filename=='scan.jpg' and mime=='image/jpeg'
        return ('[Recognized English printed text — Derived — Unverified]\n'
                'Test Only\nORG:Example\nEMAIL:test@example.org\n\n'
                '[Selected source-stored metadata — not independently verified]\n'
                'TEL:2025550101\n\n[Processing limitations]\nReview only', '', False, '', '')
    monkeypatch.setattr(ocr,'_decode_image',fake)
    r=c.post(PATH+'/scan',content=b'\xff\xd8\xffsample',headers={**HEADERS,'Content-Type':'image/jpeg'})
    assert r.json()['fields'] == dict(name='Test Only', company='Example', email='test@example.org')
    assert 'Unverified' in r.json()['text'] and '2025550101' not in r.text
    assert not c.get(PATH).json()['cards']
    assert b'test@example.org' not in p.read_bytes()


def test_no_cross_origin_write_or_stale_revision(env):
    c,s,p=env
    assert c.post(PATH,json={},headers={**HEADERS,'Sec-Fetch-Site':'cross-site'}).status_code==403
    assert send(c).is_success
    assert send(c,revision=0).status_code==409
    with db(p) as conn:
        conn.execute("UPDATE users SET username='different' WHERE id=1")
    assert c.get(PATH).status_code==403


def test_phone_contact_requires_confirmation_and_keeps_notes_local(env):
    c,_,p=env
    m=Mailbox()
    assert send(c,action='sync',enable=True).is_success
    m.items=[dict(id='new',displayName='Avery West',mobilePhone='2025550123',
                  personalNotes='PRIVATE',homePhones=['5550000'],**{'@odata.etag':'abc'})]
    run(p,m)
    result=c.get(PATH).json()
    assert 'PRIVATE' not in str(result) and '5550000' not in str(result)
    k=next(iter(result['inbox']))
    assert send(c,incoming=k,publish=True,restricted=False,confirmed=False).status_code==400
    assert send(c,incoming=k,publish=True,restricted=False,fields=dict(result['inbox'][k],source='Work')).is_success
    run(p,m)
    assert not c.get(PATH).json()['inbox'] and not m.calls


def test_changed_mailbox_and_stop(env):
    c,_,p=env
    class NoReads:
        def changes(self,_):
            raise AssertionError('Mailbox must not be read')
    send(c,action='sync',enable=True)
    with db(p) as conn:
        worker.sync(conn,1,1,dict(SPEC,folder='Different'),NoReads(),contacts.worker_audit)
    send(c,action='sync',enable=False)
    run(p,NoReads())

def test_personal_category_and_multiple_addresses_never_enter_review(env):
    c,_,p=env
    m=Mailbox()
    assert send(c,action='sync',enable=True).is_success
    m.items=[dict(id='p',displayName='Never Import',categories=['Personal']),
             dict(id='second',displayName='Two Addresses',emailAddresses=[{},{}])]
    run(p,m)
    assert not c.get(PATH).json()['inbox']
    assert 'Never Import' not in str(contacts.read(db(p),1,1))
    assert send(c,restricted=False,publish=True).is_success
    run(p,m)
    assert not m.calls


def test_consumer_permission_rechecked_during_delivery(env):
    c,_,p=env
    m=Mailbox()
    assert send(c,action='sync',enable=True).is_success
    assert send(c,restricted=False,publish=True).is_success
    def revoked():
        raise PermissionError('no longer assigned')
    with db(p) as conn,pytest.raises(PermissionError):
        worker.sync(conn,1,1,SPEC,m,contacts.worker_audit,check=revoked)
    assert not m.calls


@pytest.mark.parametrize('source',['Knowledge Library','OSINT','Outlook','Teams','Calendar','SalINTEL','SalOPS','Wix','Contact register'])
def test_approved_projections_are_review_only(env,tmp_path,monkeypatch,source):
    c,_,p=env
    f=tmp_path/'released'
    monkeypatch.setenv('SALUS_CONTACT_ACCOUNTS',json.dumps({'1:1':dict(SPEC,sources={source:str(f)})}))
    f.write_text(json.dumps(dict(tenant=1,recipient=1,allow_contact_review=True,held=False,
        member_restricted=False,classification='business',personal=False,expires='2099-01-01T00:00:00Z',
        reference='sample',version='1',source=source,fields=PERSON)))
    result=c.get(PATH).json()
    assert not result['cards'] and len(result['leads'])==1
    lead=next(iter(result['leads']))
    assert send(c,lead=lead,verified=True,restricted=False,publish=True).status_code==400
    assert send(c,lead=lead,verified=True).is_success
    assert not c.get(PATH).json()['leads']
    assert next(iter(c.get(PATH).json()['cards'].values()))['origin'].startswith(source)

def test_live_application_route_order_and_denial():
    """The generic table route must not intercept the staff contact API."""
    import subprocess
    import sys
    from textwrap import dedent
    script = dedent("""
        import os,tempfile
        from pathlib import Path
        from fastapi.testclient import TestClient
        with tempfile.TemporaryDirectory() as td:
         os.environ.update(SALUS_DB_BACKEND='sqlite',SALUS_DB_PATH=td+'/test.db',SALUS_BACKUP_DIR=td+'/backup',SALUS_LOCAL_STORAGE_DIR=td+'/files',SALUS_SEED_DEMO='0',SALUS_AUTH_MODE='prototype',SALUS_CONTACTS_ENABLED='1',SALUS_CONTACT_ACCOUNTS='{}')
         import app
         with TestClient(app.app) as c:
          assert c.get('/api/salcapa/work-contacts').status_code==403
          assert c.get('/api/salcapa/work-contacts?capability=true').status_code==403
          assert c.post('/api/salcapa/work-contacts',json={'action':'sync','enable':True}).status_code==403
          assert c.get('/static/work-contacts.js').status_code==200
          assert c.get('/static/work-contacts.css').status_code==200
          assert 'work-contacts.js' in c.get('/').text
          db=app.db()
          assert db.execute('SELECT COUNT(*) FROM salus_contact_books').fetchone()[0]==0
          db.close()
          print('PASS real application route registration, static assets, unauthorized reads/writes blocked, empty database')
    """)
    subprocess.run([sys.executable,'-B','-c',script],check=True)


@pytest.mark.parametrize('body', ['', '[Printed text not recognized]'])
def test_unreadable_photo_never_uses_metadata(body):
    report = ('[Recognized English printed text — Derived — Unverified]\n' + body +
              '\n\n[Selected source-stored metadata — not independently verified]\n'
              'EMAIL:private@example.org\n\n[Processing limitations]\nReview')
    with pytest.raises(HTTPException) as exc:
        contacts.printed_contact_text(report)
    assert exc.value.status_code == 422
