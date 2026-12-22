"""Verify the approved B2s configuration and whole-server rate before allocation."""
from decimal import Decimal
import json
import sys


def available(item):
    return ("status" not in item or item["status"] in ("Available", "Default")) and item.get("reason") in (None, "")


SKU = "Standard_B2s"
TIER = "Burstable"


def require_one(matches, label):
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {label}")
    return matches[0]


def require_capabilities(capabilities):
    if capabilities.get("nextLink"):
        raise ValueError("Incomplete PostgreSQL capabilities response")
    region = require_one(capabilities["value"], "regional capability record")
    restrictions = [
        feature["status"]
        for feature in region.get("supportedFeatures", [])
        if feature["name"] in ("Restricted", "OfferRestricted")
    ]
    if "restricted" in region:
        restrictions.append(region["restricted"])
    if not restrictions or any(status != "Disabled" for status in restrictions) or not available(region):
        raise ValueError("Region is restricted or unrestricted status could not be established")

    version = require_one([v for v in region["supportedServerVersions"] if v["name"] == "16"], "PostgreSQL 16 entry")
    edition = require_one([e for e in region["supportedServerEditions"] if e["name"] == TIER], "Burstable tier entry")
    if not available(version) or not available(edition):
        raise ValueError("PostgreSQL 16 or Burstable tier is unavailable")
    sku = require_one(
        [s for s in edition["supportedServerSkus"] if s["name"].casefold() == SKU.casefold()],
        "Standard_B2s entry",
    )
    zones = sku.get("supportedZones")
    if not available(sku) or not isinstance(zones, list) or "1" not in zones:
        raise ValueError("Standard_B2s is unavailable in zone 1")

    storage = require_one(
        [s for s in edition["supportedStorageEditions"] if s["name"] == "ManagedDisk"],
        "Premium SSD storage entry",
    )
    size = require_one([s for s in storage["supportedStorageMb"] if s["storageSizeMb"] == 32768], "32 GiB storage entry")
    if not available(storage) or not available(size):
        raise ValueError("32 GiB Premium SSD is unavailable")


def require_hourly_rate(prices):
    if prices.get("NextPageLink"):
        raise ValueError("Incomplete Azure Retail Prices response")
    rows = [r for r in prices["Items"] if r["armRegionName"] == "southcentralus"
            and r["productName"] == "Azure Database for PostgreSQL Flexible Server Burstable BS Series Compute"
            and r["armSkuName"].upper() == "B2S" and r["meterName"].upper() == "B2S"
            and r["type"] == "Consumption" and r["currencyCode"] == "USD"
            and r["unitOfMeasure"] == "1 Hour" and r["tierMinimumUnits"] == 0]
    row = require_one(rows, "South Central US B2s whole-server USD hourly meter")
    rate = row["retailPrice"]
    if not isinstance(rate, Decimal) or not rate.is_finite() or rate <= 0 or rate != row["unitPrice"]:
        raise ValueError("Invalid B2s hourly meter rate")
    estimate = rate * 4 + Decimal("4.98")
    if estimate > Decimal("5.3064"):
        raise ValueError("B2s estimate does not fit within the USD 5.3064 cap")
    return rate, estimate


def read_response(path):
    with open(path, encoding="utf-8") as source:
        return json.load(source, parse_float=Decimal, parse_int=Decimal)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: select_v3319_pitr.py CAPABILITIES_JSON RETAIL_JSON")
    try:
        require_capabilities(read_response(sys.argv[1]))
    except (OSError, TypeError, KeyError, AttributeError, UnicodeError, json.JSONDecodeError):
        sys.exit("Capability check failed before allocation: unreadable or unexpected response")
    except ValueError as error:
        sys.exit(f"Capability check failed before allocation: {error}")
    print("Capability check passed: PostgreSQL 16, Burstable Standard_B2s, zone 1, 32 GiB Premium SSD.", file=sys.stderr)

    try:
        rate, estimate = require_hourly_rate(read_response(sys.argv[2]))
    except (OSError, TypeError, KeyError, AttributeError, ArithmeticError, UnicodeError, json.JSONDecodeError):
        sys.exit("Price check failed before allocation: unreadable or unexpected response")
    except ValueError as error:
        sys.exit(f"Price check failed before allocation: {error}")
    print(f"Price check passed: USD {rate}/server-hour, USD {estimate} with reserve.", file=sys.stderr)
    print(SKU, TIER, rate)
