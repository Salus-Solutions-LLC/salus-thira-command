"""Security boundary for one-use buyer transfer links."""

from datetime import datetime, timedelta, timezone
import sqlite3
from types import SimpleNamespace

import pytest

from salus_wix_level1a_transfer import (WIX_TRANSFER_SQL,
                                         WixFileRequestError,
                                         issue_wix_file_request,
                                         claim_wix_file_request,
                                         record_wix_pending_scan)


ORDER_ID = '3f2a1b4c-5d6e-4f70-8a9b-0c1d2e3f4a5b'
MEMBER_ID = '2e61d6fa-2e39-4523-88e5-b97a46e850ac'
AT = datetime(2026, 12, 9, 20, 0, tzinfo=timezone.utc)


def database():
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row
    conn.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)')
    conn.execute('INSERT INTO users(id) VALUES(7)')
    conn.executescript(WIX_TRANSFER_SQL)
    return conn


def test_request_is_one_use_and_bound_to_paid_wix_scope():
    conn = database()
    proof = SimpleNamespace(order_id=ORDER_ID, member_id=MEMBER_ID)
    request_id, token = issue_wix_file_request(
        conn, paid_proof=proof, buyer_email='Buyer@Example.com',
        staff_user_id=7, at=AT)
    assert token not in str(dict(conn.execute(
        'SELECT * FROM wix_level1a_file_requests').fetchone()))
    with pytest.raises(WixFileRequestError):
        claim_wix_file_request(conn, request_id=request_id,
                               token='wrong', at=AT)
    row = claim_wix_file_request(conn, request_id=request_id,
                                 token=token, at=AT)
    assert row['wix_order_id'] == ORDER_ID
    assert row['wix_member_id'] == MEMBER_ID
    assert row['buyer_email'] == 'buyer@example.com'
    with pytest.raises(WixFileRequestError):
        claim_wix_file_request(conn, request_id=request_id,
                               token=token, at=AT)
    conn.close()


def test_expired_request_is_never_claimed():
    conn = database()
    request_id, token = issue_wix_file_request(
        conn, paid_proof=SimpleNamespace(order_id=ORDER_ID,
                                         member_id=MEMBER_ID),
        buyer_email='buyer@example.com', staff_user_id=7, at=AT)
    with pytest.raises(WixFileRequestError):
        claim_wix_file_request(conn, request_id=request_id,
                               token=token, at=AT + timedelta(hours=24))
    conn.close()


def test_pending_scan_cannot_be_misbound_to_another_order():
    conn = database()
    request_id, token = issue_wix_file_request(
        conn, paid_proof=SimpleNamespace(order_id=ORDER_ID,
                                         member_id=MEMBER_ID),
        buyer_email='buyer@example.com', staff_user_id=7, at=AT)
    request = claim_wix_file_request(conn, request_id=request_id,
                                     token=token, at=AT)
    manifest = {
        'order_id': ORDER_ID, 'request_id': request_id, 'status': 'Pending',
        'blob_name': 'wix-level1a/test', 'blob_uri': 'https://example.invalid/blob',
        'blob_version_id': 'v1', 'etag': '0xE1',
        'sha256': 'a' * 64, 'size_bytes': 10,
    }
    with pytest.raises(WixFileRequestError):
        record_wix_pending_scan(conn, request=request, original_name='record.pdf',
                                manifest={**manifest, 'order_id': MEMBER_ID}, at=AT,
                                retention_until='2033-12-09T20:00:00Z')
    record_wix_pending_scan(conn, request=request, original_name='record.pdf',
                            manifest=manifest, at=AT,
                            retention_until='2033-12-09T20:00:00Z')
    assert conn.execute('SELECT status FROM wix_level1a_pending_scans').fetchone()[0] == 'Pending'
    conn.close()
