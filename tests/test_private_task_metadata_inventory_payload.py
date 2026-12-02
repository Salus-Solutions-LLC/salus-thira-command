"""Guard tests use fictional Azure and inventory records only."""
import base64
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from tools import private_task_metadata_inventory as reader
from tools import private_task_metadata_inventory_payload as workflow


class TaskInventoryValidation(unittest.TestCase):
    def sample_resources(self):
        image = "example.invalid/salcapa@sha256:" + "c" * 64
        env = [{"name": k, "value": v} for k, v in (
            ("SALUS_DB_BACKEND", "postgres"), ("SALUS_POSTGRES_AUTH", "entra"),
            ("SALUS_M365_INTAKE_DRIVE_ID", "testdrive"),
            ("SALUS_M365_INTAKE_FOLDER_ITEM_ID", "testroot"),
        )]
        def resource(kind):
            return {"id": kind, "type": "Microsoft.App/" + kind,
                    "identity": {"type": "UserAssigned"},
                    "properties": {"template": {"containers": [{"image": image, "env": env}]},
                                   "configuration": {"triggerType": "Schedule"}}}
        app, worker = resource("containerApps"), resource("jobs")
        bind = {"runtime_image": image,
                "source_root_sha256": hashlib.sha256(b"testdrive:testroot").hexdigest()}
        for name, obj in (("app", app), ("worker", worker)):
            bind[name] = {
                "resourceFp": hashlib.sha256(obj["id"].encode()).hexdigest(),
                "identityFp": workflow.fingerprint(obj["identity"]),
                "configurationFp": workflow.fingerprint({"identity": obj["identity"], **obj["properties"]}),
            }
        return {"bindings": bind}, app, worker

    def test_runtime_match_and_config_drift(self):
        scope, app, worker = self.sample_resources()
        workflow.validate_runtime(scope, app, worker)
        worker["properties"]["configuration"]["triggerType"] = "Manual"
        with self.assertRaisesRegex(ValueError, "TASK_INVENTORY_RUNTIME_DRIFT"):
            workflow.validate_runtime(scope, app, worker)

    def test_other_job_is_rejected(self):
        scope, app, worker = self.sample_resources()
        worker["id"] = "different-job"
        with self.assertRaisesRegex(ValueError, "TASK_INVENTORY_RUNTIME_DRIFT"):
            workflow.validate_runtime(scope, app, worker)

    def test_console_requires_task_marker_and_unchanged_projections(self):
        lines = [f"SOURCE_HOLD_SNAPSHOT_{v}=1" for v in
                 ("DATABASE_METADATA_EQUAL", "PHYSICAL_VERSIONS_EQUAL", "PROTECTED_CONTROLS_EQUAL")]
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "console.log"
            path.write_text("\n".join(lines))
            with self.assertRaisesRegex(ValueError, "TASK_INVENTORY_MARKER_UNVERIFIED"):
                workflow.verify_console(path)
            lines.append("TASK_METADATA_INVENTORY_SCOPE_VERIFIED=1")
            path.write_text("\n".join(lines))
            workflow.verify_console(path)
            path.write_text("\n".join(lines + ["SOURCE_HOLD_SNAPSHOT_DATABASE_METADATA_EQUAL=0"]))
            with self.assertRaisesRegex(ValueError, "TASK_INVENTORY_DRIFT_OR_DUPLICATE"):
                workflow.verify_console(path)

    def test_exact_bootstrap_binds_task_and_discards_legacy_execution(self):
        root = Path(__file__).resolve().parents[1]
        script = base64.b64decode(workflow.bundle(root, "123", "1", "a" * 40)).decode()
        _, payload = workflow.frozen.unpack(script)
        self.assertEqual(payload["binding"]["task"], reader.TASK)
        self.assertNotIn("snapshot.execute(", script)
        self.assertIn("salus_task_metadata_inventory'].execute(", script)
        self.assertEqual(len([x for x in payload["modules"] if x["name"] == "salus_task_metadata_inventory"]), 1)
        self.assertIn("binding_receipt_sha256", payload["binding"])
        with self.assertRaises(ValueError):
            workflow.bundle(root, "123", "2", "a" * 40)

    def test_owner_destination_is_checked_before_collection_and_retention(self):
        a = {"source_root_sha256": hashlib.sha256(b"drive:root").hexdigest(),
             "recipient_public_pem_base64": base64.b64encode(b"public").decode(),
             "public_key_sha256": hashlib.sha256(b"public").hexdigest(),
             "destination_sha256": "destination", "owner_sha256": "owner"}
        b = {"task": reader.TASK, "attempt": 1, "run": "123", "workflow_commit": "a" * 40}
        m = Mock()
        m.digest.side_effect = lambda value: hashlib.sha256(value).hexdigest()
        m.private_destination.side_effect = ValueError("DENIED")
        intake = Mock()
        intake.config.drive_id = "drive"
        intake.config.folder_item_id = "root"
        database = Mock()
        helper = Mock()
        with self.assertRaisesRegex(ValueError, "DENIED"):
            reader.execute(database, intake, helper, m, a, b)
        database.assert_not_called()
        helper.source_census.assert_not_called()
        m.retain_private.assert_not_called()


if __name__ == "__main__":
    unittest.main()
