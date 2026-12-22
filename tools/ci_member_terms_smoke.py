"""Local acceptance exercise for administrative access terms, with synthetic records only."""
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
root = tempfile.TemporaryDirectory()
os.environ.update(SALUS_DB_BACKEND='sqlite', SALUS_AUTH_MODE='session', SALUS_SEED_DEMO='0',
                  SALUS_DB_PATH=str(Path(root.name)/'test.db'), SALUS_BACKUP_DIR=root.name,
                  SALUS_LOCAL_STORAGE_DIR=root.name)
from fastapi.testclient import TestClient
import app
import member_access_terms as terms


def main():
    c = app.db()
    now = app.now()
    tid = c.execute("INSERT INTO tenants(name,slug,created_at) VALUES ('Demo','term-demo',?)",(now,)).lastrowid
    uid = c.execute("INSERT INTO users (tenant_id,username,role,created_at,updated_at) "
                    "VALUES (?, 'admin-test','System Administrator',?,?)",(tid,now,now)).lastrowid
    def session(id):
        client = TestClient(app.app, base_url='https://testserver')
        token=os.urandom(32).hex()
        c.execute("INSERT INTO auth_sessions(user_id,token_hash,expires_at,created_at,last_seen_at) "
                  "VALUES (?,?,?,?,?)",(id,app._hash_token(token),'2098-01-01T00:00:00Z',now,now))
        c.commit()
        client.cookies.set('salus_session',token)
        return client
    admin = session(uid)
    base='/api/admin/pilot/users'
    def expect(r, code=200):
        assert r.status_code==code,(r.status_code,r.text[:240])
        return r.json()
    def account():
        return next(u for u in expect(admin.get(base)) if u['id']==target)
    def change(p,code=200):
        return expect(admin.post(base+f'/{target}/access-term',json=p),code)
    data=dict(tenant_id=tid,email='user@example.invalid',display_name='Example person',
              role='Contributor',sensitivity_clearance='Standard')
    start=int(datetime(2026,12,21,tzinfo=timezone.utc).timestamp())
    with patch.object(terms,'stamp',return_value=start) as clock:
        expect(admin.post(base,json=dict(data,guest_minutes=43201)),422)
        target=expect(admin.post(base,json=data))['id']
        assert account()['term']['expires']==start+30*terms.DAY
        guest=session(target)
        expect(guest.get('/api/auth/session'))
        expect(guest.get(base),403)
        clock.return_value=start+30*terms.DAY
        expect(guest.get('/api/auth/session'),401)
        clock.return_value=start
        term=dict(kind='personnel',version=account()['term']['version'],agreement_end='2027-07-31',
                  assignment_end='2027-06-20',verified=True,confirmation='test_00012')
        change(term,422)
        a=c.execute("INSERT INTO assessments (tenant_id,name,organization,created_at,updated_at) "
                    "VALUES (?,'Sample','Demo',?,?)",(tid,now,now)).lastrowid
        c.commit()
        scope=base+f'/{target}/assessment-access'
        expect(admin.post(scope,json=dict(assessment_ids=[a])))
        change(term,409)
        term.update(version=account()['term']['version'])
        change(dict(term,verified=False),422)
        change(dict(term,agreement_end='2025-01-01'),422)
        change(dict(term,confirmation=''),422)
        first=change(term)
        assert first['version']==account()['term']['version']
        assert first['expires']==start+90*terms.DAY
        change(term,409)
        change(dict(term,version=first['version']),409)
        member=session(target)
        clock.return_value=start+89*terms.DAY
        assert account()['term']['state']=='Due soon'
        expect(member.get('/api/auth/session'))
        clock.return_value=start+90*terms.DAY
        expect(member.get('/api/auth/session'),401)
        term.update(version=account()['term']['version'],agreement_end='2027-04-01',confirmation='test_00013')
        assert change(term)['expires']==terms.end_of_day('2027-04-01')
        revoked=session(target)
        expect(admin.post(scope,json=dict(assessment_ids=[])))
        expect(revoked.get('/api/auth/session'),401)
        assert account()['term']['state']=='Review required'
        change(dict(kind='guest',version=account()['term']['version'],minutes=60))
        member=session(target)
        expect(admin.post(base+f'/{target}/status',json=dict(status='Disabled')))
        expect(member.get('/api/auth/session'),401)
        expect(admin.post(base+f'/{target}/status',json=dict(status='Active')))
        assert not terms.allowed(c,target)
        assert account()['term']['state']=='Review required'
        assert c.execute("SELECT COUNT(*) FROM audit_log WHERE action='MEMBER_TERM_REVIEW'").fetchone()[0]==3
        assert terms.allowed(c,uid)
        assert terms.details('{',tid,'Contributor',[])['state']=='Review required'
    c.close()
    print('PASS access limits, authority, scope, review lapse, earlier end, stale change, audit, revocation')


if __name__=='__main__':
    main()
