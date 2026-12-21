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
            "location": "southcentralus", "maximum_usd": 5, "attempt": 5, "prior_run": 50906729305,
            "source_commit": "48ba4798182b14ec8efec9b39c593df78ec20dd2",
            "image": "salcapadevb48224acr.azurecr.io/salcapa@sha256:31d51bc9547ae6991bf00f96da14341699f51884c25374452fe08a032ebe15f3",
            "cost_review_date_utc": self.today, "additional_prior_cost_upper_bound_usd": Decimal("0.10"),
        }
        self.jobs = {"jobs": [
            {"name": "exercise", "status": "completed", "conclusion": "failure"},
            {"name": "cleanup", "status": "completed", "conclusion": "success"},
        ]}

    def test_one_retry_under_remaining_budget(self):
        verify_activation(self.record, self.jobs, self.today)

    def test_old_review_and_budget_boundary_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "same-day"):
            verify_activation(self.record, self.jobs, "2026-12-22")
        for amount in ("0.1736", "0.174", "-0.01", "NaN"):
            self.record["additional_prior_cost_upper_bound_usd"] = Decimal(amount)
            with self.subTest(amount=amount), self.assertRaisesRegex(ValueError, "below USD 5"):
                verify_activation(self.record, self.jobs, self.today)

    def test_running_successful_or_unclean_prior_run_cannot_be_replayed(self):
        for result in ("success", "cancelled", None):
            with self.subTest(result=result), self.assertRaisesRegex(ValueError, "prior run"):
                self.jobs["jobs"][0]["conclusion"] = result
                verify_activation(self.record, self.jobs, self.today)
        self.jobs["jobs"][0]["conclusion"] = "failure"
        self.jobs["jobs"][1]["conclusion"] = "failure"
        with self.assertRaisesRegex(ValueError, "independent cleanup"):
            verify_activation(self.record, self.jobs, self.today)
