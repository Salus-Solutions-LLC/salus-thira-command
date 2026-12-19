"""Synthetic switch checks only. No live CLI, network, credentials or records."""
from contextlib import chdir
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "tools"), *sys.path]):
    import verify_preparedness_settings as switch

IMAGE = switch.REGISTRY + "c" * 64
URGENT = {"name": "SALUS_OBSERVATION_URGENT", "value": "enabled"}


class TestPreparednessSwitch(unittest.TestCase):
    def setUp(self):
        box = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(box))
        self.enterContext(patch.dict(os.environ, {
            "GITHUB_RUN_ATTEMPT": "1", "SOURCE_COMMIT": switch.SOURCE,
            "IMAGE_DIGEST": IMAGE, "ROLLBACK_IMAGE": switch.BASE, "PREVIOUS_WORKER_IMAGE": switch.WORKER,
            "AZURE_RESOURCE_GROUP": switch.RESOURCE_GROUP, "AZURE_SUBSCRIPTION_ID": "trial",
            "GITHUB_RUN_ID": "trial", "RUNNER_TEMP": box,
        }, clear=True))
        self.record = dict(operation="deploy_application", target_environment="dev",
                           source_release="release/v3.305", source_commit=switch.SOURCE,
                           activation_key="salcapa-v3.305-application-0a434ac2",
                           image_digest=IMAGE, previous_application_image_digest=switch.BASE,
                           previous_worker_image_digest=switch.WORKER, rollback_image_digest=switch.BASE,
                           rollback_release="release/v3.304", rollback_commit=switch.PREVIOUS)
        switch.ACTIVATION.parent.mkdir(parents=True)
        switch.ACTIVATION.write_text(json.dumps(self.record))
        self.container = {"image": switch.BASE, "env": [URGENT.copy()]}
        self.app = {"properties": {"template": {"containers": [self.container]},
                                   "latestReadyRevisionName": "example", "latestRevisionName": "example",
                                   "provisioningState": "Succeeded"}}
        self.writes = []
        self.jobs = {"scheduled": "unchanged"}
        self.pages = {}
        for folder, version in (("accepted-release", "3.304"), ("frozen-release", "3.305")):
            static = Path(folder) / "static"
            static.mkdir(parents=True)
            parts = {"app.js": version, "observation-alert.js": "3", "observation-alert.css": "2",
                     "discovery-manager.css": "1", "discovery-manager.js": "1",
                     "level1a-staff.js": "", "level1a-member.js": ""}
            markup = []
            for name, label in parts.items():
                if version == "3.305" and not name.startswith("observation"):
                    label = version
                url = "/static/" + name + ("?v=" + label if label else "")
                markup.append('"' + url + '"')
                self.pages[url] = name.encode() + b" trial"
                (static / name).write_bytes(self.pages[url])
            self.pages[version] = " ".join(markup).encode()
        self.pages["/health/ready"] = b'{"ready":true}'
        self.pages["/protection-advisor/embed"] = b'id="privateDecisionCheck" id="decisionAfterReview"'
        self.enterContext(patch.object(switch, "command", self.fake_command))
        self.enterContext(patch.object(switch, "print", create=True))
        self.enterContext(patch.object(switch, "read_azure", return_value=self.app))
        self.enterContext(patch.object(switch, "application_settings",
                                       side_effect=lambda app, _: (app["properties"]["template"]["containers"][0]["env"], {})))
        self.enterContext(patch.object(switch, "scheduled_settings", return_value=self.jobs))

    def fake_command(self, *args, **kwargs):
        if args[0] == "git":
            return {"accepted-release": switch.PREVIOUS, "frozen-release": switch.SOURCE}[args[2]].encode()
        if args[:3] == ("az", "account", "show"):
            return b"trial"
        if args[:3] == ("az", "containerapp", "update"):
            image = args[args.index("--image") + 1]
            self.assertEqual(args[3:], ("--resource-group", switch.RESOURCE_GROUP, "--name", switch.APP,
                                        "--image", image, "--only-show-errors", "--output", "none"))
            self.writes.append(image)
            self.container["image"] = image
            return b""
        self.assertEqual(args[0], "curl")
        self.assertTrue(args[-1].startswith(switch.HOST + "/"))
        route = args[-1].removeprefix(switch.HOST)
        version = "3.305" if self.container["image"] == IMAGE else "3.304"
        if route == "/api/system/mode":
            return json.dumps(dict(version=version, auth_mode="oidc", restore_enabled=False,
                                   level1a_purchase_available=False)).encode() + b"200"
        if route == "/":
            return self.pages[version] + b"200"
        if route in self.pages:
            return self.pages[route] + b"200"
        self.assertTrue(route.startswith("/api/"))
        return b"401"

    def test_switch_closes_initial_recovery_window(self):
        switch.main("rollback")
        switch.main("promote")
        switch.main("verify")
        for phase in ("promote", "verify", "rollback"):
            with self.assertRaises(ValueError):
                switch.main(phase)
        self.assertEqual(self.writes, [IMAGE])

    def test_failed_verification_allows_initial_recovery(self):
        switch.main("promote")
        with patch.dict(self.pages, {"3.305": b"unexpected"}), self.assertRaises(ValueError):
            switch.main("verify")
        switch.main("rollback")
        self.assertEqual(self.writes, [IMAGE, switch.BASE])
        self.assertEqual(self.container["env"], [URGENT])

    def test_preconditions(self):
        for setting in ([], [URGENT, URGENT], [dict(URGENT, value="0")],
                        [URGENT, {"name": switch.FLAG, "value": "0"}]):
            self.container["env"] = setting
            with self.assertRaises(ValueError):
                switch.main("promote")
        self.container["env"] = [URGENT]
        for name, value in (("IMAGE_DIGEST", switch.BASE), ("GITHUB_RUN_ATTEMPT", "2"),
                            ("PREVIOUS_WORKER_IMAGE", IMAGE), ("SOURCE_COMMIT", switch.PREVIOUS)):
            with patch.dict(os.environ, {name: value}), self.assertRaises(ValueError):
                switch.main("promote")
        self.record["previous_application_image_digest"] = switch.WORKER
        switch.ACTIVATION.write_text(json.dumps(self.record))
        with self.assertRaises(ValueError):
            switch.main("promote")
        self.assertFalse(self.writes)

    def test_preserve_scope_after_promotion(self):
        switch.main("promote")
        with patch.dict(self.jobs, scheduled="changed"), self.assertRaises(ValueError):
            switch.main("verify")
        with patch.dict(os.environ, GITHUB_RUN_ID="other"), self.assertRaises(ValueError):
            switch.main("rollback")
        with patch.dict(self.container, image="other"), self.assertRaises(ValueError):
            switch.main("rollback")
        for setting in ([], [URGENT, {"name": switch.FLAG, "value": "1"}]):
            self.container["env"] = setting
            for phase in ("verify", "rollback"):
                with self.assertRaises(ValueError):
                    switch.main(phase)
        self.assertEqual(self.writes, [IMAGE])

    def test_boundary_drift(self):
        switch.main("promote")
        for route in ("3.305", "/static/level1a-staff.js?v=3.305", "/protection-advisor/embed",
                      "/api/admin/discovery/campaign?key=verification&revision=0",
                      "/api/salcapa/observation-wait"):
            with patch.dict(self.pages, {route: b"unexpected"}), self.assertRaises(ValueError):
                switch.main("verify")
        self.assertEqual(self.writes, [IMAGE])
