"""Exercise the candidate diff in memory. No application import, network or real tokens."""
import ast
import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import secrets
import sqlite3
import sys
from types import SimpleNamespace as Box
import unittest
from unittest.mock import Mock, patch
import urllib.parse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
with patch.object(sys, "path", [str(ROOT), str(HERE), *sys.path]):
    from restricted_buyer_fixture import sample
    from salus_customer_identity import identity_hash
    from proposals.restricted_buyer import inspection


def candidate(original):
    """Check all context, including on hosts without git, without touching the checkout."""
    diff = (ROOT / "proposals/restricted_buyer/callback.patch").read_text(encoding="utf-8")
    assert diff.splitlines()[2:4] == ["--- a/app.py", "+++ b/app.py"]
    hunks = re.split(r"^@@ [^\n]+@@\n", diff, flags=re.M)[1:]
    assert hunks
    tail, output = original, ""
    for hunk in hunks:
        lines = hunk.splitlines(keepends=True)
        before = "".join(line[1:] if line != "\n" else line for line in lines if line[0] != "+")
        after = "".join(line[1:] if line != "\n" else line for line in lines if line[0] != "-")
        left, found, tail = tail.partition(before)
        if not found:
            raise AssertionError("Reconcile the proposal against the current customer callback")
        output += left + after
    return output + tail


def selected(source, names):
    items = []
    for node in ast.parse(source).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names:
            node.decorator_list = []
            items.append(node)
    assert {n.name for n in items} == names
    return items


class Denied(Exception):
    pass


class Response:
    def __init__(self, body, **kwargs):
        self.body, self.options = body, kwargs
        self.set_cookie, self.delete_cookie = Mock(), Mock()


SETTING = "SALUS_FICTIONAL_BUYER_CHECK"
COOKIE = "salus_customer_oidc_state"
ISSUER = "https://issuer.example.test"
START = datetime(2026, 10, 5, 14, tzinfo=timezone.utc)
DISABLED = ("CUSTOMER_OIDC_ENABLED", "OIDC_AUTO_PROVISION", "LEVEL1A_ORDER_DRAFT_ENABLED",
            "LEVEL1A_CHECKOUT_ENABLED", "LEVEL1A_PUBLIC_LIVE_ENABLED", "LEVEL1A_UPLOAD_ENABLED",
            "LEVEL1A_INTAKE_ENABLED")


class CallbackReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = (ROOT / "app.py").read_text(encoding="utf-8")
        cls.patched = candidate(cls.original)
        compile(cls.patched, "app.py", "exec")
        provider = (ROOT / "salus_customer_oidc.py").read_text(encoding="utf-8")
        nodes = selected(provider, {
            "CustomerEmailMissing", "CustomerEmailInvalid", "CustomerVerifiedEmailMismatch",
            "CustomerEmailVerificationContradicted", "CustomerEmailVerificationMissing",
            "CustomerOtpMethodMissing", "verified_customer_email", "customer_email_otp_contact",
            "pkce_challenge",
        }) + selected(cls.patched, {
            "_hash_token", "_inspection_window", "_inspection_result", "customer_oidc_configured",
            "customer_oidc_discovery", "customer_oidc_start", "customer_oidc_callback",
        })
        cls.code = compile(ast.Module(body=nodes, type_ignores=[]), "review-only", "exec")

    def setUp(self):
        self.instant = START
        self.business, receipt, source = sample()
        self.addCleanup(self.business.close)
        self.business.execute("PRAGMA query_only=ON")
        self.changes = self.business.total_changes
        self.states = sqlite3.connect(":memory:")
        self.states.row_factory = sqlite3.Row
        self.addCleanup(self.states.close)
        self.states.execute("""CREATE TABLE customer_oidc_states(
            state_hash TEXT PRIMARY KEY, nonce TEXT, code_verifier TEXT,
            expires_at TEXT, created_at TEXT)""")
        self.auth_db = Box(execute=self.states.execute, commit=self.states.commit, close=Mock())
        self.profile = dict(
            purpose="approved-fictional-sandbox-only", tenant=1, buyer=2, order=1, assessment=3,
            source_digest=source, subject_digest=identity_hash(ISSUER, "fictional-subject"),
            object_id="11111111-2222-4333-8444-555555555555", contact="pilot@example.test",
            opens=int(START.timestamp()), closes=int(START.timestamp()) + 90,
        )
        self.claims = dict(iat=self.profile["opens"], exp=self.profile["closes"] + 60,
                           oid=self.profile["object_id"], tid="directory", sub="fictional-subject",
                           email=self.profile["contact"], amr=["otp"], idp="mail")
        self.request = Box(cookies={})
        self.env = {SETTING: json.dumps(self.profile)}
        self.decode = Mock(return_value=self.claims)
        self.read = Mock(return_value=receipt)
        self.config = dict(issuer=ISSUER, authorization_endpoint=ISSUER + "/authorize",
                           token_endpoint=ISSUER + "/token", jwks_uri=ISSUER + "/keys")
        self.provider = Mock()
        self.provider.post.return_value.json.return_value = dict(id_token="fixture")
        self.ctx = dict(
            os=Box(environ=self.env), Request=object, HTTPException=Denied,
            datetime=datetime, timezone=timezone, timedelta=timedelta, secrets=secrets,
            urllib=urllib, base64=base64, hashlib=hashlib, httpx=self.provider,
            _iso_now_dt=lambda: self.instant, now=lambda: self.instant.strftime("%Y-%m-%dT%H:%M:%SZ"),
            ENVIRONMENT="dev", AUTH_MODE="oidc", DB_BACKEND="postgres", COOKIE_SECURE=True,
            LEVEL1A_PILOT_OBJECT_ID="", LEVEL1A_PILOT_EMAIL="", OIDC_STATE_MINUTES=10,
            _CUSTOMER_TENANT_ID="directory", CUSTOMER_OIDC_TENANT_ID="directory",
            _CUSTOMER_HOST="issuer.example.test", CUSTOMER_OIDC_HOST="issuer.example.test",
            _CUSTOMER_CLIENT_ID="fixture-app", CUSTOMER_OIDC_CLIENT_ID="fixture-app",
            CUSTOMER_OIDC_DISCOVERY_URL=ISSUER + "/directory/v2.0/.well-known/openid-configuration",
            CUSTOMER_OIDC_REDIRECT_URI="https://salcapa.salus.solutions/api/auth/customer/callback",
            _customer_oidc_cache={"config": self.config}, CLIENT_ASSERTION_TYPE="fixture",
            create_certificate_assertion_from_pfx=Mock(return_value="fixture"),
            secret=Mock(return_value="fixture"), jwt=Box(PyJWKClient=Mock(), decode=self.decode),
            RedirectResponse=Response, HTMLResponse=Response, db=Mock(return_value=self.auth_db),
            security_event=Mock(), storage=Box(get_bytes=self.read), bind_verified_buyer=Mock(),
            **dict.fromkeys(DISABLED, False),
        )
        exec(self.code, self.ctx)

    def tearDown(self):
        self.ctx["bind_verified_buyer"].assert_not_called()

    def start(self):
        response = self.ctx["customer_oidc_start"](self.request)
        params = urllib.parse.parse_qs(urllib.parse.urlsplit(response.body).query)
        self.state = params["state"][0]
        self.claims["nonce"] = params["nonce"][0]
        self.request.cookies[COOKIE] = self.state
        return response

    def finish(self):
        self.ctx["db"].side_effect = [self.auth_db, self.business]
        return self.ctx["customer_oidc_callback"](self.request, code="fixture", state=self.state)

    def test_diff_preserves_staff_handlers_and_ordinary_session_path(self):
        prefix, rest = self.original.split("def customer_oidc_configured():", 1)
        self.assertTrue(self.patched.startswith(prefix))
        marker = "    session_token = secrets.token_urlsafe(32)"
        self.assertTrue(self.patched.endswith(marker + rest.split(marker, 1)[1]))
        self.assertEqual(self.patched.count("@app."), self.original.count("@app."))

    def test_ordinary_configuration_off_and_on(self):
        self.env.clear()
        with self.assertRaises(Denied):
            self.start()
        self.ctx["CUSTOMER_OIDC_ENABLED"] = True
        self.assertTrue(self.ctx["customer_oidc_configured"]())
        self.start()
        self.assertFalse(self.state.startswith("review."))
        self.assertEqual(self.states.execute("SELECT state_hash FROM customer_oidc_states").fetchone()[0],
                         self.ctx["_hash_token"](self.state))
        self.env[SETTING] = json.dumps(self.profile)
        self.ctx["CUSTOMER_OIDC_ENABLED"] = False
        with self.assertRaises(Denied):
            self.finish()
        self.provider.post.assert_not_called()

    def test_success_has_no_session_data_links_or_forms(self):
        self.assertFalse(self.ctx["customer_oidc_configured"]())
        redirect = self.start()
        self.assertTrue(self.state.startswith("review."))
        self.assertEqual(redirect.set_cookie.call_args.args, (COOKIE, self.state))
        self.assertEqual(redirect.set_cookie.call_args.kwargs["max_age"], 90)
        self.assertNotIn(self.claims["email"], redirect.body)
        row = self.states.execute("SELECT * FROM customer_oidc_states").fetchone()
        self.assertEqual(row["expires_at"], "2026-10-05T14:01:30Z")
        self.assertTrue(row["state_hash"].startswith("review:"))
        self.read.side_effect = self.assert_read_only
        response = self.finish()
        self.read.assert_called_once()
        self.assertEqual(self.decode.call_args.kwargs["audience"], "fixture-app")
        self.assertEqual(self.decode.call_args.kwargs["issuer"], ISSUER)
        self.assertEqual(self.provider.post.call_args.kwargs["data"]["code_verifier"], row["code_verifier"])
        self.assertEqual(response.body, inspection.RESULT)
        for value in ("<a ", "<script", "<form", "href=", "src=", self.claims["oid"],
                      self.claims["email"], self.claims["sub"], self.profile["source_digest"]):
            self.assertNotIn(value, response.body)
        response.set_cookie.assert_not_called()
        self.assertEqual(response.delete_cookie.call_args.args, (COOKIE,))
        self.assertEqual(response.options["headers"]["Cache-Control"], "no-store")
        self.assertIn("default-src 'none'", response.options["headers"]["Content-Security-Policy"])
        with self.assertRaises(Denied):
            self.finish()
        self.provider.post.assert_called_once()

    def assert_read_only(self, name):
        self.assertEqual(self.changes, self.business.total_changes)
        self.assertTrue(name.startswith("level1a/1/1/receipts/"))
        return self.read.return_value

    def test_no_fallback_on_invalid_enablement(self):
        for field, value in [*( (k, True) for k in DISABLED ), ("DB_BACKEND", "sqlite"),
                             ("AUTH_MODE", "prototype"), ("ENVIRONMENT", "production"),
                             ("LEVEL1A_PILOT_EMAIL", "pilot@example.test"),
                             ("LEVEL1A_PILOT_OBJECT_ID", self.claims["oid"]), ("COOKIE_SECURE", False),
                             ("CUSTOMER_OIDC_REDIRECT_URI", ISSUER), ("CUSTOMER_OIDC_HOST", "other"),
                             ("CUSTOMER_OIDC_CLIENT_ID", "other"), ("CUSTOMER_OIDC_TENANT_ID", "other"),
                             ("CUSTOMER_OIDC_DISCOVERY_URL", ISSUER), ("OIDC_STATE_MINUTES", 0)]:
            with self.subTest(field=field), patch.dict(self.ctx, {field: value}), self.assertRaises(Denied):
                self.start()
        for raw in ("", "{}", "{", json.dumps(self.profile)[:-1] + ', "buyer": 2}'):
            with patch.dict(self.env, {SETTING: raw}), self.assertRaises(Denied):
                self.start()
        self.ctx["db"].assert_not_called()

    def test_staff_cookie_rejected_and_untouched_in_both_steps(self):
        with patch.dict(self.request.cookies, salus_session="staff"), self.assertRaises(Denied):
            self.start()
        self.start()
        self.request.cookies["salus_session"] = "staff"
        with self.assertRaises(Denied):
            self.finish()
        self.assertEqual(self.request.cookies["salus_session"], "staff")
        self.provider.post.assert_not_called()

    def test_disabling_or_changing_profile_midway_denies_callback(self):
        self.start()
        self.env[SETTING] = json.dumps(dict(self.profile, order=9))
        with self.assertRaises(Denied):
            self.finish()
        self.env.clear()
        self.ctx["CUSTOMER_OIDC_ENABLED"] = True
        with self.assertRaises(Denied):
            self.finish()
        self.provider.post.assert_not_called()

    def test_no_reuse_after_failed_provider_verification(self):
        self.start()
        self.decode.side_effect = ValueError("simulated provider rejection")
        with self.assertRaises(Denied):
            self.finish()
        self.decode.side_effect = None
        with self.assertRaises(Denied):
            self.finish()
        self.provider.post.assert_called_once()
        self.read.assert_not_called()

    def test_verified_claim_requirements(self):
        for key, value in (("nonce", "other"), ("tid", "other"), ("sub", ""), ("amr", ["pwd"]),
                           ("email_verified", False), ("idp", "other"), ("exp", self.profile["opens"]),
                           ("iat", self.profile["opens"] - 1), ("iat", self.profile["opens"] + 1)):
            with self.subTest(key=key):
                self.ctx["db"].side_effect = None
                self.start()
                with patch.dict(self.claims, {key: value}), self.assertRaises(Denied):
                    self.finish()
        self.read.assert_not_called()

    def test_other_signed_account_denied(self):
        self.start()
        self.claims["oid"] = "22222222-2222-4333-8444-555555555555"
        with self.assertRaises(Denied):
            self.finish()
        self.read.assert_not_called()

    def test_expiry_and_cleanup_are_scoped(self):
        self.states.execute("INSERT INTO customer_oidc_states VALUES('ordinary','','','2000','2000')")
        self.start()
        self.instant += timedelta(seconds=90)
        with self.assertRaises(Denied):
            self.finish()
        with self.assertRaises(Denied):
            self.start()
        self.ctx["db"].side_effect = None
        self.env[SETTING] = json.dumps(dict(self.profile, opens=self.profile["closes"],
                                          closes=self.profile["closes"] + 90))
        self.start()
        keys = self.states.execute("SELECT state_hash FROM customer_oidc_states").fetchall()
        self.assertEqual(len(keys), 2)
        self.assertIn("ordinary", [row[0] for row in keys])
        self.provider.post.assert_not_called()

    def test_expiry_during_discovery_or_audit_is_closed(self):
        def advance(*args, **kwargs):
            self.instant += timedelta(seconds=90)
            return self.config
        with patch.dict(self.ctx, customer_oidc_discovery=advance), self.assertRaises(Denied):
            self.start()
        self.instant = START
        self.start()
        self.ctx["security_event"].side_effect = advance
        with self.assertRaises(Denied):
            self.finish()


if __name__ == "__main__":
    unittest.main()
