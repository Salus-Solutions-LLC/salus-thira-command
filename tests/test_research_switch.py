"""Offline checks for the existing Azure job, access scope and two-image recovery."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "tools"), *sys.path]):
    import verify_research_switch as switch

from priority_feeds import ANALYST, FEEDS


class ResearchSwitch(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, AZURE_SUBSCRIPTION_ID="example", GITHUB_RUN_ID="52",
                              GITHUB_RUN_ATTEMPT="1", SOURCE_COMMIT=switch.SOURCE, IMAGE_DIGEST=switch.IMAGE,
                              ROLLBACK_IMAGE=switch.BASE, PREVIOUS_WORKER_IMAGE=switch.previous.WORKER,
                              AZURE_RESOURCE_GROUP=switch.RESOURCE_GROUP, SALUS_FEED_TENANT="9")
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_separate_recovery_images_and_exact_checkouts(self):
        self.assertEqual(switch.JOB_BASE, switch.review.SERVING)
        self.assertEqual(len({switch.BASE, switch.JOB_BASE, switch.previous.WORKER, switch.IMAGE}), 4)
        with patch.object(switch.previous, "command", side_effect=[
                switch.SOURCE.encode(), switch.ROLLBACK.encode(), b"example"]):
            self.assertEqual(switch.identities(), switch.MARK + "52")
        with patch.dict(os.environ, PREVIOUS_WORKER_IMAGE=switch.JOB_BASE), self.assertRaises(ValueError):
            switch.identities()

    def test_worker_scope(self):
        # The historical v3.312 command must still reject all later additions.
        original = [k for k in FEEDS if k not in ANALYST]
        self.assertEqual(original, switch.KEYS.split(","))
        self.assertEqual(len(original), 26)
        fake = Mock()
        rows = [dict(key=k, allowed=True, revision=0) for k in FEEDS]
        fake.dashboard.return_value = {"rows": rows}
        with patch.dict(sys.modules, {"app": Mock(), "salcapa_feeds": fake}):
            with self.assertRaises(SystemExit):
                exec(switch.TASK, {})
            fake.run_due.assert_not_called()
            rows[:] = [r for r in rows if r["key"] in original]
            exec(switch.TASK, {})
            fake.run_due.assert_called_once()
            rows[-1]["key"] = "different"
            with self.assertRaises(SystemExit):
                exec(switch.TASK, {})
            fake.run_due.assert_called_once()

    def test_web_settings(self):
        owner = switch.PRIOR
        box = {"image": switch.BASE, "env": [{"name": "SALUS_PUBLIC_FEEDS", "value": switch.OLD_KEYS}]}
        app = {"name": switch.APP, "identity": {}, "properties": {"latestRevisionName": owner,
               "configuration": {}, "template": {"containers": [box]}}}
        before = switch.controls(app, owner, switch.BASE)
        box["image"] = switch.IMAGE
        with self.assertRaises(ValueError):
            switch.controls(app, owner, switch.IMAGE)
        box["env"][0]["value"] = switch.KEYS
        self.assertEqual(switch.controls(app, owner, switch.IMAGE), before)
        box["env"].append(dict(name="OTHER", value="1"))
        self.assertNotEqual(switch.controls(app, owner, switch.IMAGE), before)
        with self.assertRaises(ValueError):
            switch.controls(app, "other", switch.IMAGE)

    def test_job_both_directions(self):
        ctx = switch.job_context()
        cfg = dict(triggerType="Schedule", scheduleTriggerConfig=switch.scheduled.TRIGGER,
                   replicaTimeout=260, replicaRetryLimit=0)
        def resource(template):
            return dict(name=switch.scheduled.JOB, tags=dict(salusRun=ctx["tag"]),
                        identity=dict(userAssignedIdentities={ctx["identity"]: {}}),
                        properties=dict(template=template, environmentId=ctx["environment"],
                                        configuration=cfg, provisioningState="Succeeded"))
        template = dict(containers=[dict(image=switch.JOB_BASE, command=["python", "-c", switch.scheduled.TASK],
                                         env=[dict(name="SALUS_PUBLIC_FEEDS", value=switch.OLD_KEYS)])])
        live = resource(template)
        def rest(ctx, suffix="", method="get", *opts):
            if method == "patch":
                self.assertEqual(opts[-2], "--body")
                live.update(resource(json.loads(opts[-1])["properties"]["template"]))
            return json.dumps(live).encode()
        def check(active):
            return switch.job_state({}, {"SALUS_OBSERVATION_TENANT_ID": "9"}, active)
        with patch.object(switch.scheduled, "rest", side_effect=rest), patch.object(
                switch.scheduled, "job_settings", side_effect=lambda *_: dict(SALUS_PUBLIC_FEEDS=switch.OLD_KEYS)):
            original, fingerprint = check(False)
            def verify(owner, image, active, baseline):
                normalized, observed = check(active)
                self.assertEqual(observed, baseline)
                return normalized
            with patch.object(switch, "verify", side_effect=verify):
                switch.switch_job("owner", fingerprint)
                self.assertEqual(check(True)[1], fingerprint)
                switch.switch_job("owner", fingerprint, restore=True)
                self.assertEqual(live["properties"]["template"], original)
            cfg["replicaTimeout"] = 360
            with self.assertRaises(ValueError):
                check(False)

    def test_rollback_never_replays(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, RUNNER_TEMP=folder), \
                patch.object(switch, "identities", return_value="test"), \
                patch.object(switch, "read_azure", return_value={"properties": {"latestRevisionName": switch.PRIOR}}), \
                patch.object(switch, "verify"), patch.object(switch, "public_checks"), \
                patch.object(switch, "change") as change:
            switch.main("rollback")
            Path(folder, "v3312-first-switch.json").write_text(json.dumps([switch.APP+"--test", switch.IMAGE, {}]))
            switch.main("rollback")
            change.assert_not_called()
            with self.assertRaises(ValueError):
                switch.main("rollback")
