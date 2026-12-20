"""One fictional, previously paid buyer with a draft assessment in memory only."""

from hashlib import sha256
import sqlite3

from salus_customer_identity import CUSTOMER_PROVIDER, identity_hash
from salus_level1a_acceptance import (
    ACCEPTANCE_TABLE_SQL, CONSENT_TEXT_V1, accept_issued_agreement,
)
from salus_level1a_intake import INTAKE_SQL, ensure_paid_assessment
from salus_level1a_order_ledger import ORDER_TABLE_SQL, save_draft
from salus_level1a_payment_ledger import (
    LEVEL1A_PAYMENT_SQL, binding_for_accepted_order, issued_level1a_receipt,
    record_level1a_paid, record_level1a_receipt_document, record_level1a_session,
)
from salus_level1a_quote import QUOTE_TABLE_SQL, quote_for_order
from salus_level1a_receipt import render_level1a_receipt
from salus_level1a_report_source import REPORT_SOURCE_SQL, ensure_report_source
from salus_package_quote import assessment_scope_digest


_SCHEMA = """
CREATE TABLE tenants(id INTEGER PRIMARY KEY, status TEXT);
CREATE TABLE users(
    id INTEGER PRIMARY KEY, tenant_id INTEGER, status TEXT, role TEXT,
    sensitivity_clearance TEXT, email TEXT, identity_provider TEXT, external_subject TEXT
);
CREATE TABLE customer_identity_bindings(
    provider TEXT, subject_sha256 TEXT, tenant_id INTEGER UNIQUE, user_id INTEGER UNIQUE,
    created_at TEXT, PRIMARY KEY(provider, subject_sha256)
);
CREATE TABLE assessments(
    id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id INTEGER, name TEXT, organization TEXT,
    assessment_type TEXT, purpose TEXT, mission TEXT DEFAULT '', scope TEXT,
    covered_operation TEXT, requested_package_level INTEGER, requested_scope_band TEXT,
    requested_access_variant TEXT, exclusions TEXT, status TEXT, executive_sponsor TEXT,
    scope_locked INTEGER, version INTEGER, created_at TEXT, updated_at TEXT
);
INSERT INTO sqlite_sequence(name, seq) VALUES ('assessments', 2);
CREATE TABLE assessment_access(
    id INTEGER PRIMARY KEY, user_id INTEGER, assessment_id INTEGER,
    role_override TEXT DEFAULT '', sensitivity_clearance TEXT DEFAULT '', created_at TEXT,
    UNIQUE(user_id, assessment_id)
);
CREATE TABLE level1a_agreement_versions(
    id INTEGER PRIMARY KEY, tenant_id INTEGER, buyer_user_id INTEGER, order_id INTEGER,
    quote_id INTEGER, scope_version INTEGER, scope_sha256 TEXT, quote_sha256 TEXT,
    content_sha256 TEXT, origin TEXT, status TEXT
);
CREATE TABLE level1a_agreement_downloads(
    id INTEGER PRIMARY KEY, tenant_id INTEGER, buyer_user_id INTEGER, order_id INTEGER,
    agreement_id INTEGER, content_sha256 TEXT, downloaded_at TEXT
);
"""


def sample():
    """Return the database, sandbox receipt bytes and verified report source digest."""
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row
    for schema in (_SCHEMA, ORDER_TABLE_SQL, QUOTE_TABLE_SQL, ACCEPTANCE_TABLE_SQL,
                   LEVEL1A_PAYMENT_SQL, INTAKE_SQL, REPORT_SOURCE_SQL):
        conn.executescript(schema)
    email = 'pilot@example.test'
    subject = identity_hash('https://issuer.example.test', 'fictional-subject')
    conn.execute("INSERT INTO tenants VALUES (1, 'Active')")
    conn.execute("""INSERT INTO users VALUES
        (2, 1, 'Active', 'Client Executive', 'Standard', ?, ?, ?)""",
                 (email, CUSTOMER_PROVIDER, subject))
    conn.execute("INSERT INTO customer_identity_bindings VALUES (?, ?, 1, 2, ?)",
                 (CUSTOMER_PROVIDER, subject, '2026-10-05T12:00:00Z'))

    buyer = dict(tenant_id=1, buyer_user_id=2)
    values = dict(
        buyer_legal_name='Fictional Pilot LLC', unit_kind='Site',
        unit_name='Fictional training site', covered_boundary='One building',
        operating_activity='Training', exclusions='Other locations',
        decision_owner_role='Chief executive', notice_email=email,
        service_use_address='100 Example Street, Austin, Texas',
        service_use_postal_code='78701', use_country='US', use_region='TX',
    )
    order, _ = save_draft(conn, **buyer, idempotency_key='fictional-order-001',
                          values=values, timestamp='2026-10-05T12:01:00Z')
    quote = quote_for_order(conn, **buyer, order_id=order['id'],
                            timestamp='2026-10-05T12:02:00Z')
    # Model an already issued and downloaded agreement without opening Word files.
    word = b'PK\x03\x04fictional-agreement'
    digest = sha256(word).hexdigest()
    conn.execute("""INSERT INTO level1a_agreement_versions VALUES
        (1, 1, 2, 1, ?, ?, ?, ?, ?, 'SalusGenerated', 'Issued')""",
                 (quote['id'], order['scope_version'], order['scope_sha256'],
                  quote['quote_sha256'], digest))
    conn.execute("INSERT INTO level1a_agreement_downloads VALUES (1, 1, 2, 1, 1, ?, ?)",
                 (digest, '2026-10-05T12:04:00Z'))
    accept_issued_agreement(
        conn, **buyer, order_id=1, quote_id=quote['id'], agreement_id=1,
        expected_agreement_sha256=digest, readback=word,
        consent_text=CONSENT_TEXT_V1, typed_name='Fictional Buyer',
        authority_basis='Chief executive with contracting authority',
        idempotency_key='fictional-consent-001', timestamp='2026-10-05T12:05:00Z',
    )
    binding = binding_for_accepted_order(conn, **buyer, order_id=1)
    session = dict(
        id='cs_test_fictional12345', object='checkout.session', status='complete',
        payment_status='paid', mode='payment', livemode=False, currency='usd',
        amount_subtotal=150_000, amount_total=150_000, total_details={'amount_tax': 0},
        client_reference_id=str(binding.acceptance_id), metadata=binding.metadata(),
        payment_intent='pi_fictional',
    )
    record_level1a_session(conn, binding, 1, session['id'],
                           'https://checkout.stripe.com/c/pay/fictional',
                           '2026-10-05T12:06:00Z')
    paid = record_level1a_paid(conn, binding, session, 'evt_fictional_paid',
                               'checkout.session.completed', '2026-10-05T13:00:00Z',
                               expected_livemode=False)
    order = conn.execute('SELECT * FROM level1a_orders WHERE id=1').fetchone()
    agreement = conn.execute('SELECT * FROM level1a_agreement_versions WHERE id=1').fetchone()
    receipt = render_level1a_receipt(order, quote, agreement, paid)
    key = f'level1a/1/1/receipts/{sha256(receipt).hexdigest()}.html'
    record_level1a_receipt_document(conn, binding, paid['id'], receipt, key, receipt)
    paid = issued_level1a_receipt(conn, binding, receipt)
    link, _ = ensure_paid_assessment(conn, binding=binding, paid=paid, order=order,
                                     timestamp='2026-10-05T13:01:00Z')
    assessment = conn.execute('SELECT * FROM assessments WHERE id=3').fetchone()
    source, _ = ensure_report_source(
        conn, binding=binding, paid=paid, link=link,
        assessment_scope_sha256=assessment_scope_digest(assessment),
        timestamp='2026-10-05T13:02:00Z',
    )
    conn.commit()
    return conn, receipt, source['record_sha256']
