"""Offline tests using the pinned PostgreSQL REST and Azure retail response shapes."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.select_v3319_pitr import require_capabilities, require_hourly_rate


def capabilities_fixture():
    return {"value": [{
        "name": "FlexibleServerCapabilities",
        "supportedFeatures": [{"name": "OfferRestricted", "status": "Disabled"}],
        "supportedServerVersions": [{"name": "15"}, {"name": "16"}],
        "supportedServerEditions": [{
            "name": "Burstable",
            "supportedServerSkus": [
                {"name": "Standard_B1ms", "supportedZones": ["1"]},
                {"name": "Standard_B2s", "supportedZones": ["1", "2", "3"]},
            ],
            "supportedStorageEditions": [{
                "name": "ManagedDisk",
                "supportedStorageMb": [{"storageSizeMb": 32768, "defaultIopsTier": "P4"}],
            }],
        }],
    }]}


def prices_fixture(rate="0.0816"):
    return {"Items": [{
        "armRegionName": "southcentralus",
        "productName": "Azure Database for PostgreSQL Flexible Server Burstable BS Series Compute",
        "armSkuName": "B2S",
        "meterName": "B2S",
        "type": "Consumption",
        "currencyCode": "USD",
        "unitOfMeasure": "1 Hour",
        "tierMinimumUnits": 0,
        "retailPrice": Decimal(rate),
        "unitPrice": Decimal(rate),
    }], "NextPageLink": None}


class CapabilityTests(unittest.TestCase):
    def setUp(self):
        self.response = capabilities_fixture()
        self.region = self.response["value"][0]
        self.edition = self.region["supportedServerEditions"][0]
        self.sku = self.edition["supportedServerSkus"][1]
        self.storage = self.edition["supportedStorageEditions"][0]

    def test_omitted_statuses_and_current_restriction_feature(self):
        require_capabilities(self.response)

    def test_explicit_legacy_unrestricted_status(self):
        del self.region["supportedFeatures"]
        self.region.update(restricted="Disabled", status="Default")
        self.sku["status"] = "Available"
        require_capabilities(self.response)

    def test_missing_or_enabled_restriction_fails_closed(self):
        self.region.pop("supportedFeatures")
        with self.assertRaisesRegex(ValueError, "Region is restricted"):
            require_capabilities(self.response)
        self.region["restricted"] = "Disabled"
        self.region["supportedFeatures"] = [{"name": "OfferRestricted", "status": "Enabled"}]
        with self.assertRaisesRegex(ValueError, "Region is restricted"):
            require_capabilities(self.response)

    def test_other_sku_cannot_substitute(self):
        self.edition["supportedServerSkus"].pop()
        with self.assertRaisesRegex(ValueError, "Standard_B2s entry"):
            require_capabilities(self.response)

    def test_zone_or_sku_availability_can_block(self):
        self.sku["supportedZones"] = ["2", "3"]
        with self.assertRaisesRegex(ValueError, "unavailable in zone 1"):
            require_capabilities(self.response)
        self.sku.update(supportedZones=["1"], status="Disabled")
        with self.assertRaisesRegex(ValueError, "unavailable in zone 1"):
            require_capabilities(self.response)

    def test_version_and_storage_must_be_supported(self):
        version = self.region["supportedServerVersions"][1]
        version["status"] = "Disabled"
        with self.assertRaisesRegex(ValueError, "PostgreSQL 16 or Burstable"):
            require_capabilities(self.response)
        version["status"] = "Available"
        self.storage["supportedStorageMb"][0]["storageSizeMb"] = 65536
        with self.assertRaisesRegex(ValueError, "32 GiB storage entry"):
            require_capabilities(self.response)

    def test_partial_capability_response_is_rejected(self):
        self.response["nextLink"] = "https://example.test/next"
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            require_capabilities(self.response)


class PriceTests(unittest.TestCase):
    def test_exact_whole_server_rate_and_reserved_estimate(self):
        self.assertEqual(require_hourly_rate(prices_fixture()), (Decimal("0.0816"), Decimal("5.3064")))

    def test_budget_above_cap_fails_closed(self):
        for rate in ("0.08160001", "0.1075", "0.108"):
            with self.subTest(rate=rate), self.assertRaisesRegex(ValueError, "USD 5.3064 cap"):
                require_hourly_rate(prices_fixture(rate))

    def test_wrong_meters_do_not_match(self):
        for key, value in (
            ("armRegionName", "eastus"), ("armSkuName", "B1MS"),
            ("meterName", "B2s vCore"), ("type", "Reservation"),
            ("currencyCode", "EUR"), ("unitOfMeasure", "1 Month"), ("tierMinimumUnits", 1),
        ):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "whole-server USD hourly meter"):
                prices = prices_fixture()
                prices["Items"][0][key] = value
                require_hourly_rate(prices)

    def test_duplicate_and_partial_meters_fail_closed(self):
        prices = prices_fixture()
        prices["Items"].append(prices["Items"][0].copy())
        with self.assertRaisesRegex(ValueError, "exactly one"):
            require_hourly_rate(prices)
        prices["Items"].pop()
        prices["NextPageLink"] = "https://example.test/next"
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            require_hourly_rate(prices)

    def test_unusable_rates_fail_closed(self):
        for rate in ("0", "-0.01", "NaN", "Infinity"):
            with self.subTest(rate=rate), self.assertRaisesRegex(ValueError, "Invalid"):
                require_hourly_rate(prices_fixture(rate))
        prices = prices_fixture()
        prices["Items"][0]["unitPrice"] = Decimal("0.01")
        with self.assertRaisesRegex(ValueError, "Invalid"):
            require_hourly_rate(prices)

    def test_cli_reports_each_gate_and_returns_only_the_exact_selection(self):
        script = Path(__file__).resolve().parents[1] / "tools" / "select_v3319_pitr.py"
        with tempfile.TemporaryDirectory() as dir_name:
            capability_path = Path(dir_name) / "capabilities.json"
            prices_path = Path(dir_name) / "retail.json"
            capability_path.write_text(json.dumps(capabilities_fixture()), encoding="utf-8")
            prices = prices_fixture()
            row = prices["Items"][0]
            row.update(retailPrice=0.0816, unitPrice=0.0816)
            prices_path.write_text(json.dumps(prices), encoding="utf-8")
            command = [sys.executable, str(script), str(capability_path), str(prices_path)]
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertEqual(result.stdout.strip(), "Standard_B2s Burstable 0.0816")
            self.assertIn("Capability check passed", result.stderr)
            self.assertIn("USD 5.3064 with reserve", result.stderr)

            prices_path.write_text('{"Items":[]}', encoding="utf-8")
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertIn("Price check failed before allocation", result.stderr)

            capability_path.write_text('{"value":[]}', encoding="utf-8")
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertIn("Capability check failed before allocation", result.stderr)
            self.assertNotIn("Price check", result.stderr)
