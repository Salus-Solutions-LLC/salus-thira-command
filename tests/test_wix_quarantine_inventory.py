"""Exercise real inventory and worker code with fictional SQL rows and metadata only."""

from contextlib import closing
import json
import sqlite3
from types import SimpleNamespace

import pytest

from salus_scan_inventory_worker import main


@pytest.fixture
def custody(monkeypatch):
    import app

    uri = 'file:fictional-wix-inventory?mode=memory&cache=shared'

    def db():
        conn = sqlite3.connect(uri, uri=True)
        conn.row_factory = sqlite3.Row
        return conn

    account = 'https://scanner.blob.core.windows.net'
    order = '11111111-1111-4111-8111-111111111111'
    request = '22222222-2222-4222-8222-222222222222'
    name = f"wix-level1a/order-{order}/request-{request}/" + 'a'*32 + '_' + 'b'*16
    version = 'fictional-v1'
    with closing(db()) as conn:
        conn.executescript(app.WIX_TRANSFER_SQL)
        conn.executescript("""
            CREATE TABLE package_intake_pending_scans (tenant_id INTEGER, blob_name TEXT,
                blob_version_id TEXT, size_bytes INTEGER, legal_hold INTEGER);
            CREATE TABLE level1a_pending_scans (tenant_id INTEGER, blob_name TEXT,
                blob_version_id TEXT, size_bytes INTEGER);
            CREATE TABLE level1a_staff_pending_scans (tenant_id INTEGER, blob_name TEXT,
                blob_version_id TEXT, size_bytes INTEGER);
            CREATE TABLE package_quarantine_inventory_exceptions (
                exception_key TEXT UNIQUE, account_url TEXT, exception_type TEXT,
                blob_name TEXT, blob_version_id TEXT, candidate_tenant_id INTEGER,
                status TEXT, first_seen TEXT, last_seen TEXT, disposition TEXT DEFAULT '');
            INSERT INTO package_intake_pending_scans VALUES(7,'package','p',1,0);
            INSERT INTO level1a_pending_scans VALUES(8,'buyer','b',2);
            INSERT INTO level1a_staff_pending_scans VALUES(9,'staff','s',3);
        """)
        conn.execute("""INSERT INTO wix_level1a_file_requests
            (request_id,wix_order_id,wix_member_id,buyer_email,token_hash,status,
             expires_at,created_by_user_id,created_at)
            VALUES(?,?,'synthetic','sample@example.invalid','fixture','Staged','',99,'')""",
                     (request, order))
        conn.execute("""INSERT INTO wix_level1a_pending_scans
            (request_id,wix_order_id,wix_member_id,original_name,blob_name,blob_uri,
             blob_version_id,etag,content_sha256,size_bytes,status,retention_until,received_at)
            VALUES(?,?,'synthetic','sample',?,?,?,'test',?,4,'Pending','retained','')""",
                     (request, order, name, account+'/quarantine/'+name, version, 'b'*64))
        conn.commit()
        blobs = [SimpleNamespace(name=key,version_id=v,size=size,has_legal_hold=False)
                 for key,v,size in [('package','p',1),('buyer','b',2),('staff','s',3),(name,version,4)]]

        def listing(*,include):
            assert include == ['versions','legalhold']
            return iter(blobs)

        reader = SimpleNamespace(account_url=account,container=SimpleNamespace(list_blobs=listing))
        monkeypatch.setattr(app,'PACKAGE_SCAN_MODE','defender')
        monkeypatch.setattr(app,'db',db)

        def run(limit=10000):
            return main(inspect=lambda: app.inspect_package_quarantine_inventory(
                quarantine=reader,max_versions=limit))

        def rows():
            return [tuple(row) for row in conn.execute(
                """SELECT exception_type,candidate_tenant_id,status
                   FROM package_quarantine_inventory_exceptions ORDER BY exception_type""")]

        yield conn,blobs,run,rows


@pytest.mark.parametrize('status,request_status', [
    ('Pending','Staged'), ('Clean','Clean'), ('Malicious','Held'),
    ('Unscanned','Held'), ('Reconcile','Reconcile')])
def test_all_retained_states_count_without_releasing_files(custody,capsys,status,request_status):
    conn,blobs,run,rows = custody
    conn.execute('UPDATE wix_level1a_file_requests SET status=?',(request_status,))
    conn.execute('UPDATE wix_level1a_pending_scans SET status=?,legal_hold=1',(status,))
    conn.commit()
    blobs[-1].has_legal_hold=True
    before = list(conn.iterdump())
    assert run() == 0
    assert json.loads(capsys.readouterr().out) == dict(
        ledger_count=4,azure_version_count=4,azure_bytes=10,exceptions_observed=0)
    assert not rows() and list(conn.iterdump()) == before


@pytest.mark.parametrize('change,kinds', [
    ('missing',['Missing']),('replaced',['Missing','Unlinked']),
    ('size',['SizeMismatch']),('hold',['HoldMismatch']),('orphan',['Unlinked'])])
def test_wix_discrepancies_stay_restricted(custody,capsys,change,kinds):
    conn,blobs,run,rows = custody
    if change == 'missing':
        blobs.pop()
    elif change == 'replaced':
        blobs[-1].version_id='fictional-v2'
    elif change == 'size':
        blobs[-1].size+=1
    elif change == 'hold':
        blobs[-1].has_legal_hold=True
    else:
        conn.execute('DELETE FROM wix_level1a_pending_scans')
        conn.commit()
    assert run() == 2
    summary = json.loads(capsys.readouterr().out)
    assert summary['exceptions_observed'] == len(kinds)
    assert set(summary) == {'ledger_count','azure_version_count','azure_bytes','exceptions_observed'}
    assert rows() == [(kind,None,'Open') for kind in kinds]
    assert run() == 2 and rows() == [(kind,None,'Open') for kind in kinds]


def test_legacy_attribution_and_historical_disposition_are_preserved(custody):
    conn,blobs,run,rows = custody
    blobs[-1].size+=1
    blobs[2].has_legal_hold=True
    assert run() == 2
    assert rows() == [('HoldMismatch',9,'Open'),('SizeMismatch',None,'Open')]
    conn.execute("UPDATE package_quarantine_inventory_exceptions SET status='Reviewed',disposition='hold'")
    conn.commit()
    blobs[-1].size-=1
    blobs[2].has_legal_hold=False
    assert run() == 0
    assert rows() == [('HoldMismatch',9,'Reviewed'),('SizeMismatch',None,'Reviewed')]
    assert [r[0] for r in conn.execute(
        'SELECT disposition FROM package_quarantine_inventory_exceptions')] == ['hold','hold']


@pytest.mark.parametrize('violation', [
    'order','member','issued','name','digest','uri','hold','duplicate','limit','missing_table'])
def test_incomplete_or_invalid_inventory_stops_without_disclosure(custody,capsys,violation):
    conn,blobs,run,rows = custody
    invalid = {
        'order':"UPDATE wix_level1a_file_requests SET wix_order_id='other'",
        'member':"UPDATE wix_level1a_file_requests SET wix_member_id='other'",
        'issued':"UPDATE wix_level1a_file_requests SET status='Issued'",
        'name':"UPDATE wix_level1a_pending_scans SET blob_name='other'",
        'digest':"UPDATE wix_level1a_pending_scans SET content_sha256='other'",
        'uri':"UPDATE wix_level1a_pending_scans SET blob_uri='other'",
        'hold':'UPDATE wix_level1a_pending_scans SET legal_hold=2',
        'duplicate':"""INSERT INTO level1a_staff_pending_scans
            SELECT 9,blob_name,blob_version_id,size_bytes FROM wix_level1a_pending_scans""",
        'missing_table':'DROP TABLE wix_level1a_pending_scans',
    }
    if violation != 'limit':
        conn.execute(invalid[violation])
        conn.commit()
    assert run(3 if violation == 'limit' else 10000) == 1
    failure=json.loads(capsys.readouterr().out)
    assert set(failure) == {'inventory','error_type'} and failure['inventory']=='failed'
    assert failure['error_type'] in {'InventoryError','QuarantineError','OperationalError'}
    assert not rows()


@pytest.mark.parametrize("staff_count,wix_count,unknown", [(22,0,0),(21,1,0),(20,1,1)])
def test_same_totals_do_not_establish_custody(custody, capsys, staff_count, wix_count, unknown):
    """Three fictional populations have identical storage and legacy counts."""
    conn, blobs, run, rows = custody
    if not wix_count:
        conn.execute("DELETE FROM wix_level1a_pending_scans")
        blobs.pop()
    for index in range(3):
        key = f"buyer-{index}"
        conn.execute("INSERT INTO level1a_pending_scans VALUES(8,?,'version',2)", (key,))
        blobs.append(SimpleNamespace(name=key,version_id="version",size=2,has_legal_hold=False))
    for index in range(1, staff_count):
        key = f"staff-{index}"
        conn.execute("INSERT INTO level1a_staff_pending_scans VALUES(9,?,'version',3)", (key,))
        blobs.append(SimpleNamespace(name=key,version_id="version",size=3,has_legal_hold=False))
    conn.commit()
    if unknown:
        blobs.append(SimpleNamespace(name="unclaimed",version_id="version",size=4,has_legal_hold=False))
    assert len(blobs) == 27
    assert run() == (2 if unknown else 0)
    counts = json.loads(capsys.readouterr().out)
    assert counts["azure_version_count"] == 27
    assert counts["ledger_count"] == 27 - unknown
    assert counts["exceptions_observed"] == unknown
    assert rows() == ([("Unlinked",None,"Open")] if unknown else [])


@pytest.mark.parametrize("scan,request_state", [
    ("Clean","Held"), ("Clean","Staged"), ("Malicious","Clean"), ("Unscanned","Clean"),
    ("Reconcile","Held"), ("Pending","Clean"),
])
def test_conflicting_statuses_stop_custody_check(custody, capsys, scan, request_state):
    conn, _, run, rows = custody
    conn.execute("UPDATE wix_level1a_file_requests SET status=?", (request_state,))
    conn.execute("UPDATE wix_level1a_pending_scans SET status=?", (scan,))
    conn.commit()
    before = list(conn.iterdump())
    assert run() == 1
    assert json.loads(capsys.readouterr().out) == {"inventory":"failed","error_type":"QuarantineError"}
    assert not rows() and list(conn.iterdump()) == before
