"""Proposed development-only read after the existing verified External ID callback.

No route, credential, application session, entitlement or business write. The
caller must have completed the existing code exchange, signature, issuer,
audience, nonce, tenant and email OTP checks before calling inspect_paid().
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
import re

from salus_customer_identity import CUSTOMER_PROVIDER, identity_hash
from salus_level1a_payment_ledger import (
    binding_for_accepted_order, issued_level1a_receipt, verified_level1a_receipt,
)
from salus_level1a_report_source import verified_report_source
from salus_package_quote import assessment_scope_digest


class Closed(ValueError):
    """Never return internal failure reasons to a visitor."""


def require(condition):
    if not condition:
        raise Closed("Inspection unavailable")


def unique_fields(pairs):
    require(len(pairs) == len(dict(pairs)))
    return dict(pairs)


@dataclass(frozen=True, repr=False)
class Window:
    opens: int
    closes: int
    tenant: int
    buyer: int
    order: int
    assessment: int
    subject_digest: str
    source_digest: str
    object_id: str
    contact: str
    tag: str

    def check(self, instant):
        require(instant.tzinfo is not None and self.opens <= instant.timestamp() < self.closes)


def parse_fields(raw):
    require(isinstance(raw, str) and 0 < len(raw) <= 2048)
    try:
        data = json.loads(raw, object_pairs_hook=unique_fields)
    except (json.JSONDecodeError, RecursionError):
        raise Closed("Inspection unavailable") from None
    require(type(data) is dict)
    return data


def load_profile(raw, *, instant):
    """One protected value, independent of ordinary pilot and staff settings."""
    data = parse_fields(raw)
    object_id = data.pop('object_id', None)
    contact = data.pop('contact', None)
    return load_window(json.dumps(data), instant=instant, object_id=object_id, contact=contact)


def load_window(raw, *, instant, object_id, contact):
    """Only a server-controlled, separately reviewed fictional source can be pinned."""
    data = parse_fields(raw)
    numbers = ('opens', 'closes', 'tenant', 'buyer', 'order', 'assessment')
    require(type(data) is dict and set(data) == set(numbers) | {'subject_digest', 'source_digest', 'purpose'})
    require(data.pop('purpose') == 'approved-fictional-sandbox-only')
    require(all(type(data[k]) is int and 0 < data[k] < 2**63 for k in numbers))
    require(0 < data['closes'] - data['opens'] <= 900)
    for key in ('subject_digest', 'source_digest'):
        require(isinstance(data[key], str))
        require(re.fullmatch(r'[a-f0-9]{64}', data[key]) and data[key] != '0' * 64)
    require(isinstance(object_id, str) and isinstance(contact, str))
    require(re.fullmatch(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}', object_id)
            and object_id.replace('-', '') != '0' * 32)
    require(re.fullmatch(r'[^@\s]+@[^@\s]+', contact) and contact == contact.casefold())
    tag = sha256(json.dumps([data, object_id, contact], sort_keys=True).encode()).hexdigest()
    window = Window(**data, object_id=object_id, contact=contact, tag=tag)
    window.check(instant)
    return window


def state_key(window, state):
    # Distinct server-side state namespace. No identifiers in the browser state.
    require(bool(window) == state.startswith('review.'))
    return ('inspection:' + window.tag + ':' + state) if window else state


def utcnow():
    return datetime.now(timezone.utc)


def inspect_paid(connection, window, *, issuer, subject, signed_object, verified_email,
                 read_receipt, clock=utcnow):
    """Verify the single pinned, unissued source. Never return database values."""
    window.check(clock())
    require(signed_object == window.object_id and verified_email.casefold() == window.contact)
    digest = identity_hash(issuer, subject)
    require(digest == window.subject_digest)
    keys = (window.tenant, window.buyer, window.order, window.assessment)
    # A fresh connection owned by this inspection. No lifecycle or update handlers.
    if getattr(connection, 'backend', '') == 'postgres':
        connection.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
    else:
        import sqlite3
        require(isinstance(connection, sqlite3.Connection)
                and connection.execute('PRAGMA query_only').fetchone()[0] == 1)
    bound = connection.execute("""
        SELECT u.email FROM customer_identity_bindings b
        JOIN users u ON u.id=b.user_id AND u.tenant_id=b.tenant_id
        JOIN tenants t ON t.id=b.tenant_id
        JOIN assessment_access m ON m.user_id=u.id
        JOIN assessments a ON a.id=m.assessment_id AND a.tenant_id=t.id
        WHERE b.provider=? AND b.subject_sha256=? AND b.tenant_id=? AND b.user_id=?
        AND u.identity_provider=b.provider AND u.external_subject=b.subject_sha256
        AND t.status='Active' AND u.status='Active' AND u.role='Client Executive'
        AND u.sensitivity_clearance='Standard' AND a.id=? AND a.status='Draft'
        AND a.requested_package_level=1 AND a.requested_scope_band='A'
        AND a.requested_access_variant='Access' AND a.scope_locked=1
        AND m.role_override='' AND m.sensitivity_clearance IN ('','Standard')
        """, (CUSTOMER_PROVIDER, digest, window.tenant, window.buyer, window.assessment)).fetchall()
    require(len(bound) == 1 and bound[0]['email'].casefold() == window.contact)
    links = connection.execute("""SELECT * FROM level1a_assessment_links
        WHERE tenant_id=? AND buyer_user_id=? AND order_id=? AND assessment_id=?""", keys).fetchall()
    require(len(links) == 1)
    issued = connection.execute("""SELECT 1 FROM level1a_report_issue_packets
        WHERE tenant_id=? AND (order_id=? OR assessment_id=?) LIMIT 1""",
        (window.tenant, window.order, window.assessment)).fetchone()
    require(issued is None)
    binding = binding_for_accepted_order(connection, tenant_id=window.tenant,
        buyer_user_id=window.buyer, order_id=window.order)
    paid = verified_level1a_receipt(connection, binding)
    require(paid and paid['stripe_session_id'].startswith('cs_test_'))
    hold = connection.execute("""SELECT 1 FROM level1a_payment_holds
        WHERE payment_intent_id=? LIMIT 1""", (paid['payment_intent_id'],)).fetchone()
    require(hold is None)
    assessment = connection.execute('SELECT * FROM assessments WHERE tenant_id=? AND id=?',
        (window.tenant, window.assessment)).fetchone()
    source = verified_report_source(connection, binding=binding, paid=paid, link=links[0],
        assessment_scope_sha256=assessment_scope_digest(assessment))
    require(source['record_sha256'] == window.source_digest)
    receipt = paid['receipt_document_sha256']
    require(re.fullmatch(r'[a-f0-9]{64}', receipt))
    name = f'level1a/{window.tenant}/{window.order}/receipts/{receipt}.html'
    require(paid['receipt_stored_name'] == name)
    window.check(clock())
    require(issued_level1a_receipt(connection, binding, read_receipt(name)) == paid)
    window.check(clock())
    return True


RESULT = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Protected Member sign-in check</title></head><body><main>
<h1>Protected Member sign-in check</h1>
<p>Fictional assessment · Read-only test</p>
<h2>My assessment</h2><p>Your verified account matches the assigned draft and its sandbox receipt.</p>
<h2>Messages and decisions</h2><p>This check does not open messages or record decisions.</p>
<h2>Updates and results</h2><p>No report has been issued for this assessment.</p>
<p>The check is complete. Close this tab. No ongoing access was created.</p>
</main></body></html>"""
