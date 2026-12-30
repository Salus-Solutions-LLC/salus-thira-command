"""Fictional identity and same-image recovery tests."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import verify_owner_flywheel336 as target


class TestActivation(unittest.TestCase):
    def setUp(self):
        d = target.digest
        issuer = d("https://login.microsoftonline.com/tenant/v2.0")
        self.env = dict(SALUS_STAFF_INTERNAL_ENABLED="1", SALUS_DISCOVERY_CAMPAIGN_ENABLED="1",
                        SALUS_OIDC_TENANT_ID="tenant", SALUS_OIDC_PROVIDER_NAME="entra", SALUS_AUTH_MODE="oidc",
                        SALUS_STAFF_INTERNAL_1_2=d(f"salus-internal-v1|1|2|{issuer}|{d('staff')}"))

    def items(self):
        return [dict(name=k, value=v) for k,v in self.env.items()]

    def test_target(self):
        flags = target.settings(self.items(), "tenant", "staff")
        self.assertEqual(flags, {"SALUS_FLY_1_2_"+k:"owner" for k in ("SALUS","HFTP","INFRAGARD")})
        for person in ("buyer","other",""):
            with self.assertRaises(ValueError):
                target.settings(self.items(), "tenant", person)
        with self.assertRaises(ValueError):
            target.settings(self.items()*2, "tenant", "staff")
        self.env["SALUS_STAFF_INTERNAL_AI_1_2"] = "1"
        with self.assertRaises(ValueError):
            target.settings(self.items(), "tenant", "staff")

    def test_exact_scope(self):
        box = {"env":self.items(),"image":target.release.IMAGE}
        app = {"properties":{"template":{"containers":[box]},"configuration":{"activeRevisionsMode":"Single"},
              "provisioningState":"Succeeded","latestRevisionName":"abc","latestReadyRevisionName":"abc"}}
        with patch.object(target, "anchor", return_value=("tenant","staff")), patch.object(
                target.release, "snapshot", side_effect=lambda x,*_:x):
            before, flags = target.inspect(app,"abc",False)
            self.env.update(flags)
            box["env"] = self.items()
            self.assertEqual(target.inspect(app,"abc",True)[0],before)
            with self.assertRaises(ValueError):
                target.inspect(app,"wrong",True)
            box["env"].append(dict(name="SALUS_FLY_1_3_SALUS",value="owner"))
            with self.assertRaises(ValueError):
                target.inspect(app,"abc",True)

    def test_recovery_removes_only_added_roles(self):
        with patch.object(target,"command") as cmd:
            flags = target.settings(self.items(), "tenant", "staff")
            target.change("exampleoff",flags,False)
            args=cmd.call_args.args
            self.assertEqual(list(args[args.index("--remove-env-vars")+1:args.index("--only-show-errors")]),list(flags))
