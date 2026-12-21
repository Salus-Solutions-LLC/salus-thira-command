"""Match the 2024-08-01 PostgreSQL capabilities model to one-priced whole servers."""
from decimal import Decimal
import json
import sys


def available(item):
    return ("status" not in item or item["status"] in ("Available", "Default")) and item.get("reason") in (None, "")


def select(capabilities, prices):
    if capabilities.get("nextLink") or prices.get("NextPageLink"):
        raise ValueError("Incomplete provider response")
    region, = capabilities["value"]
    if region["restricted"] != "Disabled" or not available(region):
        raise ValueError("Region unavailable")
    version, = [v for v in region["supportedServerVersions"] if v["name"] == "16"]
    edition, = [e for e in region["supportedServerEditions"] if e["name"] == "Burstable"]
    if not available(version) or not available(edition):
        raise ValueError("PostgreSQL 16 or Burstable unavailable")
    suffix = "B2s"
    name = "Standard_" + suffix
    matches = [s for s in edition["supportedServerSkus"] if s["name"].lower() == name.lower()]
    if not matches:
        raise ValueError("Required capability or meter missing")
    sku, = matches
    zones = sku.get("supportedZones")
    if not available(sku) or not isinstance(zones, list) or "1" not in zones:
        raise ValueError("Required capability or meter missing")
    rows = [r for r in prices["Items"] if r["armRegionName"] == "southcentralus"
            and r["productName"] == "Azure Database for PostgreSQL Flexible Server Burstable BS Series Compute"
            and r["armSkuName"].upper() == suffix.upper() and r["meterName"].upper() == suffix.upper()
            and r["type"] == "Consumption" and r["currencyCode"] == "USD"
            and r["unitOfMeasure"] == "1 Hour" and r["tierMinimumUnits"] == 0]
    if not rows:
        raise ValueError("Required capability or meter missing")
    row, = rows
    rate = row["retailPrice"]
    if isinstance(rate, Decimal) and rate.is_finite() and rate == row["unitPrice"] and 0 < rate and rate * 4 + Decimal("3.50") < 5:
        return name, "Burstable", rate
    raise ValueError("No eligible zone 1 SKU and matching hourly price within the reserve")


if __name__ == "__main__":
    try:
        inputs = []
        for path in sys.argv[1:]:
            with open(path, encoding="utf-8") as source:
                inputs.append(json.load(source, parse_float=Decimal))
        print(*select(*inputs))
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError):
        sys.exit("Recovery stopped before allocation. Check region, version, zone, SKU and whole-server rate.")
