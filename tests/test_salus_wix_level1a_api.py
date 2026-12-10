"""Fictional end-to-end Wix file request, quarantine and scan gates."""

import os
import subprocess
import sys
import textwrap


def test_wix_paid_buyer_transfer_stays_held_until_exact_clean_scan(tmp_path):
    env = os.environ.copy()
    env.update(SALUS_DB_PATH=str(tmp_path / 'orders.db'),
               SALUS_LOCAL_STORAGE_DIR=str(tmp_path / 'files'),
               SALUS_BACKUP_DIR=str(tmp_path / 'backups'),
               SALUS_SEED_DEMO='0', SALUS_AUTH_MODE='session',
               PYTHONPATH=os.pathsep.join(filter(None, (os.getcwd(), env.get('PYTHONPATH', '')))))
    program = textwrap.dedent('''
        import hashlib
        from types import SimpleNamespace
        from fastapi.testclient import TestClient
        import app

        order_id='3f2a1b4c-5d6e-4f70-8a9b-0c1d2e3f4a5b'
        member_id='2e61d6fa-2e39-4523-88e5-b97a46e850ac'
        topic='/subscriptions/fictional/resourceGroups/test/providers/Microsoft.EventGrid/topics/scan'
        data=b'fictional buyer record only'
        digest=hashlib.sha256(data).hexdigest()
        conn=app.db()
        staff_id=conn.execute('INSERT INTO users (tenant_id,username,display_name,role,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?)',
            (1,'fictional-wix-staff','Fictional Staff','System Administrator','Active',app.now(),app.now())).lastrowid
        conn.commit();conn.close()
        app.WIX_LEVEL1A_TRANSFER_ENABLED=True
        app.PACKAGE_SCANNER_ACCEPTED=True
        app.PACKAGE_SCAN_MODE='defender'
        app.auth_context=lambda request: {'auth_mode':'oidc','user_id':staff_id,
            'role':'System Administrator','user':'fictional-wix-staff','tenant_id':1}
        app._wix_read_key=lambda: 'fictional-read-key'
        app.read_wix_level1a_paid_order=lambda **kwargs: SimpleNamespace(
            order_id=order_id,member_id=member_id)
        app.read_wix_member_binding=lambda **kwargs: 'buyer@example.test'

        class FakeQuarantine:
            def __init__(self): self.objects={};self.wrong_version=False
            def stage_wix_bytes(self,*,order_id,request_id,data):
                digest=hashlib.sha256(data).hexdigest()
                name=f'wix-level1a/order-{order_id}/request-{request_id}/'+('a'*32)+'_'+digest[:16]
                uri='https://fictionalscan.blob.core.windows.net/quarantine/'+name
                manifest=dict(order_id=order_id,request_id=request_id,status='Pending',
                    blob_name=name,blob_uri=uri,blob_version_id='fictional-v1',
                    etag='"0xABC"',sha256=digest,size_bytes=len(data))
                self.objects[uri]=(manifest,data)
                return manifest
            def read_wix_version(self,manifest):
                saved,raw=self.objects[manifest['blob_uri']]
                return dict(blob_uri=saved['blob_uri'],
                    blob_version_id='wrong' if self.wrong_version else saved['blob_version_id'],
                    etag=saved['etag'],bytes=raw)
        quarantine=FakeQuarantine()
        app.wix_level1a_quarantine=lambda **kwargs: quarantine
        client=TestClient(app.app)
        created=client.post('/api/staff/wix-level1a/file-requests',json={
            'order_id':order_id,'member_id':member_id,'buyer_email':'buyer@example.test'})
        assert created.status_code==200,created.text
        request_id=created.json()['request_id']
        token=created.json()['upload_url'].split('#token=',1)[1]
        assert client.get(f'/wix-level1a/upload/{request_id}').status_code==200
        url=f'/api/wix-level1a/file-requests/{request_id}/files'
        assert client.post(url,headers={'X-Salus-Upload-Token':'wrong'},
            files={'file':('record.pdf',data,'application/pdf')}).status_code==403
        verified_order=app.read_wix_level1a_paid_order
        def withdrawn_order(**kwargs):
            raise app.WixOrderVerificationError('Fictional payment was withdrawn.')
        app.read_wix_level1a_paid_order=withdrawn_order
        assert client.post(url,headers={'X-Salus-Upload-Token':token},
            files={'file':('record.pdf',data,'application/pdf')}).status_code==409
        assert quarantine.objects=={}
        app.read_wix_level1a_paid_order=verified_order
        staged=client.post(url,headers={'X-Salus-Upload-Token':token},
            files={'file':('record.pdf',data,'application/pdf')})
        assert staged.status_code==200 and staged.json()['scan_status']=='Pending',staged.text
        assert client.post(url,headers={'X-Salus-Upload-Token':token},
            files={'file':('record.pdf',data,'application/pdf')}).status_code==403
        download=f'/api/staff/wix-level1a/orders/{order_id}/files/{request_id}/download'
        assert client.get(download).status_code==423
        uri=next(iter(quarantine.objects))
        event={'id':'fictional-clean-event','topic':topic,
            'eventType':'Microsoft.Security.MalwareScanningResult',
            'data':{'blobUri':uri,'eTag':'0xABC','scanResultType':'No threats found'}}
        wrong={**event,'id':'fictional-wrong-etag',
            'data':{**event['data'],'eTag':'0xDEF'}}
        assert app.process_wix_level1a_scan_result(wrong,expected_topic=topic)=='Unmatched'
        quarantine.wrong_version=True
        try:
            app.process_wix_level1a_scan_result(event,expected_topic=topic)
            assert False,'Wrong Blob version must not be promoted'
        except app.QuarantineError: pass
        assert client.get(download).status_code==423
        quarantine.wrong_version=False
        assert app.process_wix_level1a_scan_result(event,expected_topic=topic)=='Clean'
        assert client.get(download).content==data
        contrary={**event,'id':'fictional-contrary-result',
            'data':{**event['data'],'scanResultType':'Malicious'}}
        assert app.process_wix_level1a_scan_result(contrary,expected_topic=topic)=='Reconcile'
        assert client.get(download).status_code==423
        files=client.get(f'/api/staff/wix-level1a/orders/{order_id}/files').json()['files']
        assert files[0]['content_sha256']==digest and files[0]['scan_status']=='Reconcile'
    ''')
    result = subprocess.run([sys.executable, '-c', program], env=env,
                            capture_output=True, text=True, timeout=90)
    assert result.returncode == 0, result.stdout + result.stderr
