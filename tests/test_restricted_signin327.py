import unittest
import os
from unittest.mock import patch, call
from tools import restricted_signin327 as gate


class RestrictedSignIn(unittest.TestCase):
    def setUp(self):
        self.closed = {gate.SWITCH: "0", gate.EMAIL: "", gate.OBJECT: ""}
        self.named = {gate.SWITCH: "1", gate.EMAIL: "member@example.invalid", gate.OBJECT: "test-object"}
        self.env = [dict(name=k, value=v) for k,v in {
            "SALUS_AUTH_MODE": "oidc",
            "SALUS_CUSTOMER_OIDC_REDIRECT_URI": gate.ORIGIN + "/api/auth/customer/callback",
            **self.closed}.items()]
        self.p = dict(latestRevisionName="r", latestReadyRevisionName="r",
                      configuration=dict(activeRevisionsMode="Single"),
                      template=dict(scale=dict(minReplicas=0, maxReplicas=1),
                                    containers=[dict(image=gate.IMAGE, env=self.env)]))

    def test_guard(self):
        other = gate.check(self.p, self.closed)
        for entry in self.env:
            if entry["name"] in self.named:
                entry["value"] = self.named[entry["name"]]
        self.assertEqual(other, gate.check(self.p, self.named))
        for k in self.named:
            with self.assertRaises(RuntimeError):
                gate.check(self.p, {**self.named, k:"wrong"})

    def test_drift(self):
        for k in gate.CLOSED:
            self.env.append(dict(name=k, value="1"))
            with self.assertRaises(RuntimeError):
                gate.check(self.p, self.closed)
            self.env.pop()
        self.env.append(self.env[0])
        with self.assertRaises(RuntimeError):
            gate.check(self.p, self.closed)
        self.env.pop()
        self.p["template"]["containers"][0]["image"] = "other"
        with self.assertRaises(RuntimeError):
            gate.check(self.p, self.closed)

    def test_only_change_after_checks_and_restore(self):
        with patch.dict(os.environ, GITHUB_REF="refs/heads/development/salcapa-platform", GITHUB_RUN_ATTEMPT="1", GITHUB_SHA="test"), \
                patch.object(gate,"read",return_value="test"), patch.object(gate,"controls",return_value=self.named), \
                patch.object(gate,"state",return_value=self.p), patch.object(gate,"live"), \
                patch.object(gate,"change") as update, patch.object(gate,"verify",side_effect=[RuntimeError("test"),None]) as check:
            with self.assertRaisesRegex(RuntimeError,"test"):
                gate.main()
            self.assertEqual(update.call_args_list,[call(self.named),call(self.closed)])
            self.assertIs(check.call_args.args[-1],False)
            update.reset_mock()
            os.environ["GITHUB_RUN_ATTEMPT"]="2"
            with self.assertRaises(RuntimeError):
                gate.main()
            update.assert_not_called()

    def test_read_only_preflight(self):
        with patch.object(gate.time, "sleep"), patch.object(gate, "change") as update:
            with patch.object(gate, "live", side_effect=[TimeoutError(), None]) as check:
                gate.preflight()
                self.assertEqual(check.call_count, 2)
            with patch.object(gate, "live", side_effect=TimeoutError()) as check:
                with self.assertRaises(TimeoutError):
                    gate.preflight()
                self.assertEqual(check.call_count, 3)
            with patch.object(gate, "live", side_effect=RuntimeError()) as check:
                with self.assertRaises(RuntimeError):
                    gate.preflight()
                self.assertEqual(check.call_count, 1)
            update.assert_not_called()
