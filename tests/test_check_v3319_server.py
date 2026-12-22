"""Offline contracts for the synthetic recovery handoff."""
from decimal import Decimal
import unittest

from tools.check_v3319_server import server_checks, verify_activation, verify_admin


SCOPE = "/subscriptions/example/resourceGroups/rg-salcapa-dev"
RUN = "12345678"
SERVER = f"salcapa-pitr319-{RUN}-s"
IDENTITY = f"salcapa-pitr319-{RUN}-id"
SERVER_ID = f"{SCOPE}/providers/Microsoft.DBforPostgreSQL/flexibleServers/{SERVER}"


def server():
    network = SCOPE + "/providers/Microsoft.Network/"
    return {
        "id": SERVER_ID, "name": SERVER, "location": "southcentralus",
        "tags": {"salusRun": RUN, "salusExercise": "v3319-synthetic-pitr"},
        "sku": {"name": "Standard_B2s", "tier": "Burstable"},
        "properties": {
            "state": "Ready", "version": "16", "availabilityZone": "1",
            "highAvailability": {"mode": "Disabled"},
            "storage": {"storageSizeGB": 32},
            "authConfig": {"passwordAuth": "Disabled", "activeDirectoryAuth": "Enabled"},
            "network": {
                "publicNetworkAccess": "Disabled",
                "delegatedSubnetResourceId": network + "virtualNetworks/salcapa-dev-b48224-vnet/subnets/postgresql",
                "privateDnsZoneArmResourceId": network + "privateDnsZones/privatelink.postgres.database.azure.com",
            },
            "fullyQualifiedDomainName": SERVER + ".postgres.database.azure.com",
        },
    }


class ReadbackTests(unittest.TestCase):
    def test_configuration_passes_during_bounded_readiness_wait(self):
        data = server()
        for state in ("Ready", "Updating"):
            with self.subTest(state=state):
                data["properties"]["state"] = state
                checks, actual = server_checks(data, SCOPE, RUN, SERVER)
                self.assertTrue(all(checks.values()))
                self.assertEqual(actual, state)

    def test_failed_fields_are_precise_and_exclude_values(self):
        data = server()
        data["tags"]["salusRun"] = "different-run"
        data["properties"]["network"]["publicNetworkAccess"] = "Enabled"
        data["properties"]["authConfig"] = {}
        checks, _ = server_checks(data, SCOPE, RUN, SERVER)
        self.assertFalse(checks["tags.salusRun"])
        self.assertFalse(checks["properties.network.publicNetworkAccess"])
        self.assertFalse(checks["properties.authConfig.activeDirectoryAuth"])
        self.assertFalse(checks["properties.authConfig.passwordAuth"])
        self.assertTrue(checks["properties.network.delegatedSubnetResourceId"])
        self.assertNotIn("different-run", str(checks))

    def test_verify_exact_administrator_grant(self):
        args = SCOPE, SERVER, "principal", IDENTITY, "tenant"
        data = {"id": SERVER_ID + "/administrators/principal", "properties": {
            "objectId": "principal", "tenantId": "tenant", "principalName": IDENTITY,
            "principalType": "ServicePrincipal",
        }}
        self.assertTrue(verify_admin(data, *args))
        data["properties"]["principalType"] = "User"
        self.assertFalse(verify_admin(data, *args))


class ActivationTests(unittest.TestCase):
    def setUp(self):
        self.today = "2026-12-21"
        self.record = {
            "schema_version": 1, "operation": "synthetic_pitr_exercise", "target_environment": "dev",
            "location": "southcentralus", "maximum_usd": Decimal("5.3064"), "attempt": 7, "prior_run": 50938968174,
            "source_commit": "48ba4798182b14ec8efec9b39c593df78ec20dd2",
            "image": "salcapadevb48224acr.azurecr.io/salcapa@sha256:31d51bc9547ae6991bf00f96da14341699f51884c25374452fe08a032ebe15f3",
            "cost_review_date_utc": self.today, "additional_prior_cost_upper_bound_usd": Decimal("0.48"),
        }
        self.jobs = []
        for run, sha, exercise, cleanup in (
            (50906729305, "6e99085d9591d9139dd7b4a1fa58ade1c913f4ba", 157140841489, 157149720462),
            (50917121821, "8a41e7106438addc303cd762ec92cc999bb6fcaa", 157176403876, 157183945665),
            (50938968174, "4dddb5da85c41474ba84420feeccdb3d0cfd5f7b", 157250068122, 157257462928),
        ):
            self.jobs.append({"total_count": 2, "jobs": [
                dict(name=name, run_id=run, head_sha=sha, id=number, status="completed", conclusion=status)
                for name, number, status in (("exercise", exercise, "failure"), ("cleanup", cleanup, "success"))
            ]})

    def test_single_eligible_activation(self):
        verify_activation(self.record, self.jobs, self.today)

    def test_stale_or_changed_cost_review(self):
        with self.assertRaises(ValueError):
            verify_activation(self.record, self.jobs, "2026-12-22")
        for field, value in (("attempt", 6), ("maximum_usd", 6), ("prior_run", 50917121821),
                             ("image", "other"), ("source_commit", "other")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify_activation({**self.record, field: value}, self.jobs, self.today)
        for value in (True, 0, Decimal("0.16"), Decimal("0.32"), Decimal("0.43"), Decimal("NaN")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                verify_activation({**self.record, "additional_prior_cost_upper_bound_usd": value}, self.jobs, self.today)

    def test_three_exact_cleanup_receipts_required(self):
        for jobs in ([], self.jobs[:1], self.jobs[::-1], self.jobs * 2):
            with self.assertRaises(ValueError):
                verify_activation(self.record, jobs, self.today)
        for result in self.jobs:
            for row in result["jobs"]:
                for field in ("run_id", "head_sha", "id", "status", "name", "conclusion"):
                    old = row[field]
                    row[field] = None
                    with self.subTest(field=field), self.assertRaises(ValueError):
                        verify_activation(self.record, self.jobs, self.today)
                    row[field] = old
