"""Synthetic settings only. Never call a service, read topics or change a real environment."""
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "tools"), *sys.path]):
    import verify_flywheel_setting as setting


class FlywheelSettingTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {
            "GITHUB_RUN_ID": "123", "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_REF": "refs/heads/development/salcapa-platform",
            "AZURE_RESOURCE_GROUP": setting.RESOURCE_GROUP, "AZURE_SUBSCRIPTION_ID": "demo",
            "AZURE_TENANT_ID": "example",
        }, clear=True))
        self.container = {"image": setting.IMAGE, "env": [
            {"name": "SALUS_OBSERVATION_URGENT", "value": "enabled"}, {"name": "OTHER", "value": "same"}
        ]}
        self.props = {"latestRevisionName": "initial", "latestReadyRevisionName": "initial",
                      "provisioningState": "Succeeded", "template": {"containers": [self.container]}}
        self.calls = []
        self.workers = {"example": "unchanged"}
        self.record = {"operation": "deploy_application", "target_environment": "dev",
                       "source_commit": setting.SOURCE, "source_release": "release/v3.305",
                       "image_digest": setting.IMAGE, "previous_worker_image_digest": setting.WORKER}
        self.enterContext(patch.object(setting, "ACTIVATION")).read_bytes.side_effect = lambda: json.dumps(self.record)
        self.enterContext(patch.object(setting, "read_azure",
                                       side_effect=lambda *_: {"properties": deepcopy(self.props)}))
        self.enterContext(patch.object(setting, "scheduled_settings", return_value=self.workers))
        self.enterContext(patch.object(setting, "application_settings",
                                       side_effect=lambda app, _: (app["properties"]["template"], {})))
        self.enterContext(patch.object(setting, "command", side_effect=self.command))
        self.output = self.enterContext(patch.object(setting, "print", create=True))
        self.verify = self.enterContext(patch.object(setting, "public_checks"))
        self.enterContext(patch.object(setting.time, "sleep"))

    def command(self, *args, **kwargs):
        if args[0] == "git":
            return setting.SOURCE.encode()
        if args[:3] == ("az", "account", "show"):
            return b'["demo","example"]'
        active = not self.calls
        suffix = "fw123" if active else "fw123off"
        option = ("--set-env-vars", setting.FLAG + "=1") if active else ("--remove-env-vars", setting.FLAG)
        self.assertEqual(args, ("az", "containerapp", "update", "--resource-group", setting.RESOURCE_GROUP,
                                "--name", setting.APP, "--revision-suffix", suffix, *option,
                                "--only-show-errors", "--output", "none"))
        self.calls.append(active)
        if active:
            self.container["env"].append(setting.ENABLED.copy())
        else:
            self.container["env"].remove(setting.ENABLED)
        self.props["latestRevisionName"] = self.props["latestReadyRevisionName"] = setting.APP + "--" + suffix

    def test_success_and_no_second_activation(self):
        setting.main()
        self.output.assert_called_once_with("FLYWHEEL_SETTING_VERIFIED")
        self.assertEqual(self.verify.call_count, 2)
        with self.assertRaises(ValueError):
            setting.main()
        self.assertEqual(self.calls, [True])

    def test_invalid_authority_and_artifact(self):
        for key in ("GITHUB_REF", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "AZURE_RESOURCE_GROUP",
                    "AZURE_SUBSCRIPTION_ID", "AZURE_TENANT_ID"):
            with self.subTest(key=key), patch.dict(os.environ, {key: "unexpected"}), self.assertRaises(ValueError):
                setting.main()
        for key in self.record:
            with self.subTest(key=key), patch.dict(self.record, {key: "unexpected"}), self.assertRaises(ValueError):
                setting.main()
        self.assertFalse(self.calls)

    def test_existing_flag_receiver_or_image_drift(self):
        for env in ([], self.container["env"] + [setting.ENABLED],
                    self.container["env"] + [{"name": setting.FLAG, "value": "0"}]):
            with patch.dict(self.container, env=env), self.assertRaises(ValueError):
                setting.main()
        self.container["image"] = "different"
        with self.assertRaises(ValueError):
            setting.main()
        self.assertFalse(self.calls)

    def test_failed_checks_remove_only_the_flag(self):
        before = deepcopy(self.container)
        self.verify.side_effect = [None, ValueError("test"), None]
        with self.assertRaises(ValueError):
            setting.main()
        self.assertEqual(self.calls, [True, False])
        self.assertEqual(self.container, before)
        self.output.assert_called_once_with("FLYWHEEL_SAME_IMAGE_RECOVERY_VERIFIED")

    def test_timeout_after_application_is_not_replayed(self):
        def simulated_timeout(*args, **kwargs):
            result = self.command(*args, **kwargs)
            if self.calls == [True]:
                raise TimeoutError
            return result
        with patch.object(setting, "command", side_effect=simulated_timeout), self.assertRaises(TimeoutError):
            setting.main()
        self.assertEqual(self.calls, [True, False])
        self.output.assert_called_once_with("FLYWHEEL_SAME_IMAGE_RECOVERY_VERIFIED")

    def test_no_write_after_ambiguous_loss_of_ownership(self):
        def another_revision(active):
            if self.calls:
                self.props["latestRevisionName"] = "another-release"
                raise ValueError("changed owner")
        self.verify.side_effect = another_revision
        with self.assertRaises(ValueError):
            setting.main()
        self.assertEqual(self.calls, [True])
        self.output.assert_not_called()

    def test_unrelated_worker_change_prevents_acceptance(self):
        def drift(active):
            if self.calls:
                self.workers["example"] = "changed"
        self.verify.side_effect = drift
        with self.assertRaises(ValueError):
            setting.main()
        self.assertEqual(self.calls, [True, False])
        self.output.assert_not_called()

    def test_failed_write_without_activation(self):
        with patch.object(setting, "update", side_effect=TimeoutError), self.assertRaises(TimeoutError):
            setting.main()
        self.assertFalse(self.calls)
        self.output.assert_called_once_with("FLYWHEEL_ORIGINAL_STATE_VERIFIED")
