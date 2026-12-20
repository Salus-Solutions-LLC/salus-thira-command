"""Exercise the release guard without cloud access or real accounts."""
import copy
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "tools"), *sys.path]):
    import verify_membership_switch as switch


class MembershipSwitch(unittest.TestCase):
    def setUp(self):
        self.suffix = switch.MARK + "101"
        self.owner = switch.APP + "--" + self.suffix
        self.app = {"name": switch.APP, "identity": {"type": "UserAssigned"},
                    "properties": {"latestRevisionName": switch.PRIOR, "configuration": {"test": True},
                                   "managedEnvironmentId": "sample", "template": {
                                       "revisionSuffix": "old", "scale": {"minReplicas": 0},
                                       "containers": [{"env": [{"name": "SALUS_BOARD_MODE", "value": "review"}],
                                                       "image": switch.BASE}]}}}
        self.after = copy.deepcopy(self.app)
        p = self.after["properties"]
        p["latestRevisionName"] = self.owner
        p["template"]["revisionSuffix"] = self.suffix
        p["template"]["containers"][0]["image"] = switch.IMAGE
        self.baseline = {"app": switch.controls(self.app, switch.PRIOR, switch.BASE),
                         "review_and_jobs": "stable"}

    def test_only_image_and_suffix_change(self):
        with patch.object(switch.research, "inspect", return_value=({}, "stable")) as inspect:
            self.assertEqual(switch.snapshot(self.after, self.owner, switch.IMAGE), self.baseline)
            self.assertEqual(inspect.call_args.args[1:], (self.owner, switch.BASE, True))
            self.assertEqual(self.after["properties"]["template"]["containers"][0]["image"], switch.IMAGE)
        with self.assertRaises(ValueError):
            switch.controls(self.after, self.owner, switch.BASE)

    def test_exact_switch_and_owned_reversal(self):
        with patch.object(switch, "read_azure", side_effect=[self.app, self.after]), \
                patch.object(switch.research, "inspect", return_value=({}, "stable")), \
                patch.object(switch.previous, "command") as command:
            switch.change(self.suffix, self.baseline)
            switch.change(self.suffix, self.baseline, True)
            self.assertEqual(command.call_count, 2)
            for call, image, label in zip(command.call_args_list, (switch.IMAGE, switch.BASE),
                                          (self.suffix, self.suffix + "off")):
                self.assertEqual(call.args, ("az", "containerapp", "update", "--resource-group",
                                              switch.RESOURCE_GROUP, "--name", switch.APP, "--image", image,
                                              "--revision-suffix", label, "--only-show-errors", "--output", "none"))

    def test_reject_drift_or_other_owner(self):
        for key in ("identity", "managedEnvironmentId", "configuration", "scale", "env",
                    "latestRevisionName", "image"):
            row = copy.deepcopy(self.after)
            p = row["properties"]
            template = p["template"]
            for item in (row, p, template, template["containers"][0]):
                if key in item:
                    item[key] = "unexpected"
                    break
            with self.subTest(key=key), patch.object(switch, "read_azure", return_value=row), \
                    patch.object(switch.previous, "command") as command:
                with self.assertRaises(ValueError):
                    switch.change(self.suffix, self.baseline, True)
                command.assert_not_called()

    def test_changed_job_stops_before_switch(self):
        with patch.object(switch, "read_azure", return_value=self.app), \
                patch.object(switch.research, "inspect", return_value=({}, "drift")), \
                patch.object(switch.previous, "command") as command:
            with self.assertRaises(ValueError):
                switch.change(self.suffix, self.baseline)
            command.assert_not_called()

    def test_no_replay_or_unowned_rollback(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"RUNNER_TEMP": folder}), \
                patch.object(switch, "identities", return_value=self.suffix), \
                patch.object(switch, "prior_evidence") as evidence, patch.object(switch, "change") as update:
            switch.main("rollback")
            Path(folder, "v3313-first-switch.closed").touch()
            for phase in ("promote", "verify", "rollback"):
                with self.assertRaises(ValueError):
                    switch.main(phase)
            evidence.assert_not_called()
            update.assert_not_called()

    def test_wrong_attempt_stops(self):
        with patch.dict(os.environ, {"GITHUB_RUN_ID": "101", "GITHUB_RUN_ATTEMPT": "2"}):
            with self.assertRaises(ValueError):
                switch.identities()
