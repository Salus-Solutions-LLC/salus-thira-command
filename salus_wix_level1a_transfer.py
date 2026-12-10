"""One-use Wix buyer file requests, separate from Stripe-paid SalCAPA orders.

Only staff may issue a request after an authenticated Wix paid-order and member
readback. The public upload bearer is short lived and cannot read any file.
"""

from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
import uuid


WIX_TRANSFER_SQL = """
CREATE TABLE IF NOT EXISTS wix_level1a_file_requests (
  request_id TEXT PRIMARY KEY,
  wix_order_id TEXT NOT NULL,
  wix_member_id TEXT NOT NULL,
  buyer_email TEXT NOT NULL,
  token_hash TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL CHECK(status IN ('Issued','Staged','Held','Clean','Reconcile')),
  expires_at TEXT NOT NULL,
  created_by_user_id INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  staged_at TEXT NOT NULL DEFAULT '',
  FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE RESTRICT
);
CREATE INDEX IF NOT EXISTS idx_wix_file_request_order
  ON wix_level1a_file_requests(wix_order_id, wix_member_id, request_id);
CREATE TABLE IF NOT EXISTS wix_level1a_pending_scans (
  request_id TEXT PRIMARY KEY,
  wix_order_id TEXT NOT NULL,
  wix_member_id TEXT NOT NULL,
  original_name TEXT NOT NULL,
  blob_name TEXT NOT NULL UNIQUE,
  blob_uri TEXT NOT NULL UNIQUE,
  blob_version_id TEXT NOT NULL,
  etag TEXT NOT NULL,
  content_sha256 TEXT NOT NULL,
  size_bytes INTEGER NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('Pending','Clean','Malicious','Unscanned','Reconcile')),
  retention_until TEXT NOT NULL,
  legal_hold INTEGER NOT NULL DEFAULT 0,
  scan_result TEXT NOT NULL DEFAULT '',
  scan_event_id TEXT NOT NULL DEFAULT '',
  clean_stored_name TEXT NOT NULL DEFAULT '',
  received_at TEXT NOT NULL,
  scanned_at TEXT NOT NULL DEFAULT '',
  FOREIGN KEY (request_id) REFERENCES wix_level1a_file_requests(request_id)
    ON DELETE RESTRICT
);
"""


class WixFileRequestError(ValueError):
    pass


def _utc(value):
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise WixFileRequestError('A timezone-aware time is required.')
    return value.astimezone(timezone.utc)


def issue_wix_file_request(conn, *, paid_proof, buyer_email, staff_user_id,
                           at):
    """Create one link; callers must verify the Wix order and member first."""
    at = _utc(at)
    if (not isinstance(buyer_email, str) or '@' not in buyer_email or
            type(staff_user_id) is not int or staff_user_id < 1 or
            not getattr(paid_proof, 'order_id', None) or
            not getattr(paid_proof, 'member_id', None)):
        raise WixFileRequestError('The paid buyer or staff scope is incomplete.')
    request_id = str(uuid.uuid4())
    token = secrets.token_urlsafe(32)
    expires = at + timedelta(hours=24)
    conn.execute('''INSERT INTO wix_level1a_file_requests
        (request_id,wix_order_id,wix_member_id,buyer_email,token_hash,
         status,expires_at,created_by_user_id,created_at)
        VALUES(?,?,?,?,?,'Issued',?,?,?)''',
        (request_id, paid_proof.order_id, paid_proof.member_id,
         buyer_email.strip().casefold(), hashlib.sha256(token.encode()).hexdigest(),
         expires.isoformat(), staff_user_id, at.isoformat()))
    return request_id, token


def claim_wix_file_request(conn, *, request_id, token, at):
    """Atomically claim one issued bearer under the caller's transaction."""
    at = _utc(at)
    if (not isinstance(request_id, str) or not isinstance(token, str) or
            not token or len(token) > 256):
        raise WixFileRequestError('The file request is invalid.')
    row = conn.execute('SELECT * FROM wix_level1a_file_requests WHERE request_id=?',
                       (request_id,)).fetchone()
    if not row:
        raise WixFileRequestError('The file request is unavailable.')
    observed = hashlib.sha256(token.encode()).hexdigest()
    if (not hmac.compare_digest(row['token_hash'], observed) or
            row['status'] != 'Issued' or
            datetime.fromisoformat(row['expires_at']) <= at):
        raise WixFileRequestError('The file request is unavailable.')
    changed = conn.execute('''UPDATE wix_level1a_file_requests
        SET status='Staged',staged_at=? WHERE request_id=? AND status='Issued' ''',
        (at.isoformat(), request_id))
    if changed.rowcount != 1:
        raise WixFileRequestError('The file request was already used.')
    return row


def record_wix_pending_scan(conn, *, request, original_name, manifest, at,
                            retention_until):
    """Bind original bytes and version to the claimed request, never mark clean."""
    at = _utc(at)
    if (not isinstance(manifest, dict) or
            manifest.get('order_id') != request['wix_order_id'] or
            manifest.get('request_id') != request['request_id'] or
            manifest.get('status') != 'Pending' or
            not isinstance(original_name, str) or not original_name):
        raise WixFileRequestError('The quarantined original differs from the request.')
    conn.execute('''INSERT INTO wix_level1a_pending_scans
        (request_id,wix_order_id,wix_member_id,original_name,blob_name,
         blob_uri,blob_version_id,etag,content_sha256,size_bytes,status,
         retention_until,received_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,'Pending',?,?)''',
        (request['request_id'], request['wix_order_id'], request['wix_member_id'],
         original_name, manifest['blob_name'], manifest['blob_uri'],
         manifest['blob_version_id'], manifest['etag'], manifest['sha256'],
         manifest['size_bytes'], retention_until, at.isoformat()))
