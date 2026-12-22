"""Exercise the existing SalCAPA report gates with a local fictional assessment."""

import hashlib
import json
import os
import sys
import tempfile
from contextlib import closing
from pathlib import Path


def main(workspace):
    os.environ.update({
        'SALUS_DB_BACKEND': 'sqlite', 'SALUS_DB_PATH': str(workspace / 'report.db'),
        'SALUS_BACKUP_DIR': str(workspace / 'backups'),
        'SALUS_LOCAL_STORAGE_DIR': str(workspace / 'attachments'),
        'SALUS_AUTH_MODE': 'prototype', 'SALUS_SEED_DEMO': '1',
        'SALUS_ENV': 'development', 'SALUS_STORAGE_BACKEND': 'local',
        'SALUS_SECRET_BACKEND': 'env', 'SALUS_RATE_LIMIT_BACKEND': 'memory',
        'SALUS_DISCOVERY_CAMPAIGN_ENABLED': '0',
    })
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from fastapi.testclient import TestClient
    import app as core
    from salcapa_m365_reports import readiness
    from salops_preparedness import register_salops_preparedness

    assert not readiness()['configured'], 'Use the local report fixture without external storage'
    register_salops_preparedness(core.app, vars(core))
    raw = 'FICTIONAL STAFF-ONLY CHECK NOTE'
    vetted = 'Fictional follow-up evidence for the backup notification safeguard'
    with closing(core.db()) as conn, conn:
        conn.execute('INSERT INTO salops_preparedness_protection_checks VALUES(?,?,?,?,?,?)',
                     (1, 'fixture-action', 1, json.dumps({'observation': raw}), 'Fixture reviewer', core.now()))

    director = {'X-Salus-Role':'Assessment Director','X-Salus-Tenant':'1','X-Salus-User':'Fictional director'}
    assessor = {**director,'X-Salus-Role':'Lead Assessor','X-Salus-User':'Fictional assessor'}
    member = {**director,'X-Salus-Role':'Client Executive','X-Salus-User':'Fictional Member executive'}

    with TestClient(core.app) as client:
        def post(path, headers, data=None, code=200):
            result = client.post(path, headers=headers, json=data)
            assert result.status_code == code, (path, result.status_code)
            return result.json()

        initial = post('/api/reports/1', director)
        initial_path = f"/api/reports/versions/{initial['id']}/snapshot"
        assert raw not in client.get(initial_path, headers=director).text
        assert vetted not in client.get(initial_path, headers=director).text

        evidence = post('/api/evidence', director, {
            'assessment_id':1,'title':vetted,'evidence_type':'Exercise Result','verification_status':'Verified',
            'source':'Approved fictional summary after staff evidence review','sensitivity':'Standard',
        })
        report = post('/api/reports/1', director)
        snapshot_path = f"/api/reports/versions/{report['id']}/snapshot"
        transition = f"/api/reports/versions/{report['id']}/transition"
        assert raw not in client.get(snapshot_path, headers=director).text
        assert client.get(snapshot_path, headers=member).status_code == 404
        post(transition, director, {'status':'Released','reason':'Skipped review test'}, 409)
        post(transition, assessor, {'status':'Reviewed','reason':'Checked the fictional evidence and disclosure scope'})
        assert client.get(snapshot_path, headers=member).status_code == 404
        post(transition, member, {'status':'Approved','reason':'Approved fictional report'})
        assert client.get(snapshot_path, headers=member).status_code == 404
        post(transition, director, {'status':'Released','reason':'Issued only in the fictional local fixture'})
        released = client.get(snapshot_path, headers=member)
        assert released.status_code == 200 and raw not in released.text
        assert [item['id'] for item in released.json()['evidence'] if item['title']==vetted] == [evidence['id']]
        assert client.get(snapshot_path, headers={**member,'X-Salus-Tenant':'2'}).status_code == 404
        with closing(core.db()) as conn:
            saved = conn.execute('SELECT snapshot_json FROM report_versions WHERE id=?', (report['id'],)).fetchone()
        assert hashlib.sha256(saved['snapshot_json'].encode()).hexdigest() == report['snapshot_sha256']
        assert vetted not in client.get(initial_path, headers=director).text
    print('Fictional report verified: private check excluded, vetted evidence included once after review, approval and local release.')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as box:
        main(Path(box))
