"""Check an owned synthetic server from the 2024-08-01 ARM GET. Print field names only."""
import json
import re
import sys


def verify(server, scope, run, name):
    if not re.fullmatch(r"[0-9]{6,16}", run) or name not in (f"salcapa-pitr319-{run}-s", f"salcapa-pitr319-{run}-r"):
        raise ValueError("scope")
    prefix = scope + "/providers/"
    p = server["properties"]
    expected = {
        "id": prefix + "Microsoft.DBforPostgreSQL/flexibleServers/" + name,
        "name": name, "tags.salusRun": run, "tags.salusExercise": "v3319-synthetic-pitr",
        "sku.name": "Standard_B2s", "sku.tier": "Burstable",
        "properties.state": "Ready", "properties.version": "16",
        "properties.availabilityZone": "1", "properties.highAvailability.mode": "Disabled",
        "properties.storage.storageSizeGB": 32,
        "properties.authConfig.passwordAuth": "Disabled",
        "properties.authConfig.activeDirectoryAuth": "Enabled",
        "properties.network.publicNetworkAccess": "Disabled",
        "properties.network.delegatedSubnetResourceId": prefix + "Microsoft.Network/virtualNetworks/salcapa-dev-b48224-vnet/subnets/postgresql",
        "properties.network.privateDnsZoneArmResourceId": prefix + "Microsoft.Network/privateDnsZones/privatelink.postgres.database.azure.com",
        "properties.fullyQualifiedDomainName": name + ".postgres.database.azure.com",
    }
    if server.get("location") not in ("southcentralus", "South Central US"):
        raise ValueError("region")
    for key, target in expected.items():
        value = server
        for part in key.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        if key in ("id", "sku.name") or key.endswith("Id"):
            if isinstance(value, str) and value.lower() == target.lower():
                continue
        if type(value) is not type(target) or value != target:
            raise ValueError(key)
    return p["fullyQualifiedDomainName"]


if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as source:
            data = json.load(source)
    except (OSError, ValueError):
        sys.exit("Server readback unavailable")
    try:
        verify(data, *sys.argv[2:])
    except ValueError as exc:
        sys.exit("Synthetic server rejected field " + str(exc))
    except (AttributeError, KeyError, TypeError):
        sys.exit("Server readback shape invalid")
    print("Owned synthetic server configuration verified")
