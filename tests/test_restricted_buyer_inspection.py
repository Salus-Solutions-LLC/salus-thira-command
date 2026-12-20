"""Isolated, in-memory checks for the proposed fictional buyer inspection."""

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
with patch.object(sys, "path", [str(HERE.parent), str(HERE), *sys.path]):
    from proposals.restricted_buyer.inspection import (
        Closed, inspect_paid, load_profile, load_window, state_key,
    )
    from restricted_buyer_fixture import sample
    from salus_customer_identity import identity_hash
    from salus_level1a_payment_ledger import _receipt_digest, hold_level1a_payment


START = datetime(2026, 10, 5, 14, tzinfo=timezone.utc)
END = START + timedelta(minutes=15)
ISSUER = "https://issuer.example.test"
SUBJECT = "fictional-subject"
OBJECT = "11111111-2222-4333-8444-555555555555"
EMAIL = "pilot@example.test"


class RestrictedBuyerInspection(unittest.TestCase):
    def setUp(self):
        self.conn, self.receipt, source = sample()
        self.addCleanup(self.conn.close)
        self.read = Mock(return_value=self.receipt)
        self.profile = dict(
            purpose="approved-fictional-sandbox-only",
            opens=int(START.timestamp()), closes=int(END.timestamp()),
            tenant=1, buyer=2, order=1, assessment=3,
            subject_digest=identity_hash(ISSUER, SUBJECT), source_digest=source,
        )

    def window(self, *, instant=START, object_id=OBJECT, contact=EMAIL, **changes):
        return load_window(json.dumps({**self.profile, **changes}), instant=instant,
                           object_id=object_id, contact=contact)

    def inspect(self, window=None, **changes):
        args = dict(issuer=ISSUER, subject=SUBJECT, signed_object=OBJECT,
                    verified_email=EMAIL, read_receipt=self.read, clock=lambda: START)
        args.update(changes)
        before = self.conn.total_changes
        self.conn.execute("PRAGMA query_only=ON")
        try:
            return inspect_paid(self.conn, window or self.window(), **args)
        finally:
            self.assertEqual(self.conn.total_changes, before)
            self.assertEqual(self.conn.execute("PRAGMA query_only").fetchone()[0], 1)
            self.conn.execute("PRAGMA query_only=OFF")

    def test_only_verified_receipt_is_read_and_no_data_is_returned(self):
        self.assertIs(self.inspect(), True)
        digest = sha256(self.receipt).hexdigest()
        self.read.assert_called_once_with(f"level1a/1/1/receipts/{digest}.html")
        self.assertFalse(self.conn.in_transaction)

    def test_writable_database_is_rejected(self):
        with self.assertRaises(Closed):
            inspect_paid(self.conn, self.window(), issuer=ISSUER, subject=SUBJECT,
                         signed_object=OBJECT, verified_email=EMAIL,
                         read_receipt=self.read, clock=lambda: START)
        self.read.assert_not_called()

    def test_postgres_requests_read_only_before_first_query(self):
        # A recording stub checks statement order only, without a database service.
        conn = Mock(backend="postgres")
        conn.execute.side_effect = RuntimeError("read-only mode unavailable")
        with self.assertRaises(RuntimeError):
            inspect_paid(conn, self.window(), issuer=ISSUER, subject=SUBJECT,
                         signed_object=OBJECT, verified_email=EMAIL,
                         read_receipt=self.read, clock=lambda: START)
        conn.execute.assert_called_once_with(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        self.read.assert_not_called()

    def test_combined_profile_requires_both_identity_pins_exactly_once(self):
        full = dict(self.profile, object_id=OBJECT, contact=EMAIL)
        valid = json.dumps(full)
        self.assertEqual(load_profile(valid, instant=START), self.window())
        for name in ("object_id", "contact"):
            partial = full.copy()
            value = partial.pop(name)
            duplicate = valid[:-1] + f', "{name}": "{value}"}}'
            for raw in (json.dumps(partial), duplicate):
                with self.subTest(name=name), self.assertRaises(Closed):
                    load_profile(raw, instant=START)

    def test_exact_profile_required_without_duplicates(self):
        valid = json.dumps(self.profile)
        for raw in (None, "", "{", "[]", valid + " " * 2048,
                    valid[:-1] + ', "buyer": 2}', valid[:-1] + ', "extra": 1}'):
            with self.subTest(raw=repr(raw)[:40]), self.assertRaises(Closed):
                load_window(raw, instant=START, object_id=OBJECT, contact=EMAIL)
        for key in self.profile:
            partial = self.profile.copy()
            del partial[key]
            with self.subTest(missing=key), self.assertRaises(Closed):
                load_window(json.dumps(partial), instant=START, object_id=OBJECT, contact=EMAIL)

    def test_invalid_pins_and_window_lengths(self):
        for key, values in {
            "purpose": ["general"], "tenant": [True, 0], "buyer": ["2", 2.0],
            "assessment": [-1], "order": [2**63], "opens": [self.profile["closes"]],
            "closes": [self.profile["opens"] - 1, self.profile["closes"] + 1],
            "subject_digest": [None, "0" * 64, "a" * 63],
            "source_digest": [True, "g" * 64, "0" * 64],
            "object_id": [None, "", "00000000-0000-0000-0000-000000000000"],
            "contact": [None, "pilot", "two words@example.test", EMAIL.upper()],
        }.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(Closed):
                    self.window(**{key: value})

    def test_state_is_distinct_from_staff_and_bound_to_every_pin(self):
        state = "review.fictional"
        key = state_key(self.window(), state)
        self.assertEqual(state_key(None, "regular"), "regular")
        with self.assertRaises(Closed):
            state_key(None, state)
        with self.assertRaises(Closed):
            state_key(self.window(), "regular")
        for name, value in dict(
            tenant=4, buyer=4, assessment=4, order=4, object_id="2" + OBJECT[1:],
            contact="another@example.test", source_digest="a" * 64, subject_digest="b" * 64,
            closes=self.profile["closes"] - 1,
        ).items():
            with self.subTest(name=name):
                self.assertNotEqual(key, state_key(self.window(**{name: value}), state))

    def test_open_inclusive_close_exclusive_and_aware_clock(self):
        self.window(instant=END - timedelta(microseconds=1))
        for instant in (START - timedelta(microseconds=1), END, START.replace(tzinfo=None)):
            with self.subTest(instant=instant):
                with self.assertRaises(Closed):
                    self.window(instant=instant)
                with self.assertRaises(Closed):
                    self.inspect(clock=lambda: instant)
        self.read.assert_not_called()

    def test_expiration_before_storage_prevents_read(self):
        with self.assertRaises(Closed):
            self.inspect(clock=Mock(side_effect=[START, END]))
        self.read.assert_not_called()

    def test_expiration_during_storage_discards_valid_readback(self):
        now = START

        def delayed_receipt(_name):
            nonlocal now
            now = END
            return self.receipt

        self.read.side_effect = delayed_receipt
        with self.assertRaises(Closed):
            self.inspect(clock=lambda: now)
        self.read.assert_called_once()

    def test_wrong_verified_identity_or_assignment(self):
        for name, value in dict(issuer="https://other.example.test", subject="other",
                                signed_object="2" + OBJECT[1:],
                                verified_email="other@example.test").items():
            with self.subTest(name=name), self.assertRaises(Closed):
                self.inspect(**{name: value})
        for name, value in dict(tenant=4, buyer=4, order=4, assessment=4,
                                subject_digest="a" * 64, source_digest="a" * 64).items():
            with self.subTest(name=name), self.assertRaises(Closed):
                self.inspect(self.window(**{name: value}))
        self.read.assert_not_called()

    def assert_denied_after(self, *statements):
        for statement in statements:
            with self.subTest(statement=statement):
                try:
                    self.assertEqual(self.conn.execute(statement).rowcount, 1)
                    with self.assertRaises(ValueError):
                        self.inspect()
                    self.read.assert_not_called()
                finally:
                    self.conn.rollback()

    def test_revoked_identity_role_and_assignment(self):
        self.assert_denied_after(
            "DELETE FROM customer_identity_bindings",
            "UPDATE customer_identity_bindings SET provider='other'",
            "UPDATE customer_identity_bindings SET subject_sha256='changed'",
            "UPDATE customer_identity_bindings SET tenant_id=4",
            "UPDATE tenants SET status='Suspended'",
            "UPDATE users SET status='Disabled'",
            "UPDATE users SET tenant_id=4",
            "UPDATE users SET role='System Administrator'",
            "UPDATE users SET role='Client Contributor'",
            "UPDATE users SET sensitivity_clearance='Restricted'",
            "UPDATE users SET identity_provider='staff'",
            "UPDATE users SET external_subject='different'",
            "UPDATE users SET email='different@example.test'",
            "DELETE FROM assessment_access",
            "UPDATE assessment_access SET user_id=4",
            "UPDATE assessment_access SET role_override='System Administrator'",
            "UPDATE assessment_access SET sensitivity_clearance='Restricted'",
        )

    def test_unavailable_or_different_assessment(self):
        self.assert_denied_after(
            "UPDATE assessments SET tenant_id=4",
            "UPDATE assessments SET status='Complete'",
            "UPDATE assessments SET requested_package_level=2",
            "UPDATE assessments SET requested_scope_band='B'",
            "UPDATE assessments SET requested_access_variant='Other'",
            "UPDATE assessments SET scope_locked=0",
            "UPDATE assessments SET scope='Changed'",
            "DELETE FROM level1a_assessment_links",
            "UPDATE level1a_assessment_links SET buyer_user_id=4",
            "UPDATE level1a_assessment_links SET assessment_id=4",
            "UPDATE level1a_assessment_links SET receipt_sha256='changed'",
            "DELETE FROM level1a_report_sources",
            "UPDATE level1a_report_sources SET record_sha256='changed'",
        )

    def test_order_acceptance_payment_and_receipt_must_still_match(self):
        self.assert_denied_after(
            "UPDATE level1a_orders SET status='Draft'",
            "DELETE FROM level1a_acceptances",
            "UPDATE level1a_quote_versions SET total_cents=total_cents+1",
            "UPDATE level1a_agreement_versions SET status='Revoked'",
            "UPDATE level1a_checkout_sessions SET status='Pending'",
            "UPDATE level1a_checkout_sessions SET status='Held'",
            "UPDATE level1a_checkout_sessions SET amount_cents=1",
            "UPDATE level1a_checkout_sessions SET receipt_sha256='changed'",
            "UPDATE level1a_checkout_sessions SET receipt_document_sha256=''",
            "UPDATE level1a_checkout_sessions SET receipt_stored_name='other.html'",
        )

    def test_adverse_event_denied_even_if_status_still_says_paid(self):
        hold_level1a_payment(self.conn, "pi_fictional", "evt_fictional_refund",
                             "charge.refunded", "2026-10-05T13:30:00Z")
        with self.assertRaises(Closed):
            self.inspect()
        self.conn.execute("UPDATE level1a_checkout_sessions SET status='Paid'")
        with self.assertRaises(Closed):
            self.inspect()
        self.read.assert_not_called()

    def test_non_sandbox_session_denied_even_with_valid_ledger_digest(self):
        self.conn.execute("UPDATE level1a_checkout_sessions SET stripe_session_id='cs_live_fictional'")
        row = self.conn.execute("SELECT * FROM level1a_checkout_sessions").fetchone()
        digest = _receipt_digest(row, row["payment_intent_id"], row["paid_at"])
        self.conn.execute("UPDATE level1a_checkout_sessions SET receipt_sha256=?", (digest,))
        with self.assertRaises(Closed):
            self.inspect()
        self.read.assert_not_called()

    def test_missing_or_changed_readback(self):
        for value in (None, b"", self.receipt + b"changed"):
            with self.subTest(size=value and len(value)), self.assertRaises(ValueError):
                self.read.return_value = value
                self.inspect()

    def test_issued_packet_on_either_order_or_assessment_denied(self):
        for order, assessment in ((1, 3), (1, 4), (4, 3)):
            with self.subTest(order=order, assessment=assessment):
                self.conn.execute("""
                    INSERT INTO level1a_report_issue_packets
                    (tenant_id, order_id, assessment_id, source_record_sha256, recipient_user_id,
                     reports_json, reconciliation_id, issue_basis, record_sha256, issued_by_user_id, issued_at)
                    VALUES (1, ?, ?, ?, 2, '[]', 1, 'fictional', 'fictional', 4, '2026-10-05T13:30:00Z')
                """, (order, assessment, self.profile["source_digest"]))
                with self.assertRaises(Closed):
                    self.inspect()
                self.conn.rollback()
        self.read.assert_not_called()


if __name__ == "__main__":
    unittest.main()
