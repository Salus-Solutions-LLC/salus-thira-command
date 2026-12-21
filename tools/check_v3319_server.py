"""Validate the one-time activation and owned PostgreSQL ARM readbacks."""
from datetime import datetime, timezone
from decimal import Decimal
import json
import re
import sys


def server_checks(server, scope, run, name):
    if not re.fullmatch(r"[0-9]{6,16}", run) or name not in (f"salcapa-pitr319-{run}-s", f"salcapa-pitr319-{run}-r"):
        raise ValueError("scope")
    prefix = scope + "/providers/"
    props = server["properties"]
    if not isinstance(props, dict):
        raise ValueError("properties")
    expected = {
        "id": prefix + "Microsoft.DBforPostgreSQL/flexibleServers/" + name,
        "name": name, "tags.salusRun": run, "tags.salusExercise": "v3319-synthetic-pitr",
        "sku.name": "Standard_B2s", "sku.tier": "Burstable",
        "properties.version": "16",
        "properties.availabilityZone": "1", "properties.highAvailability.mode": "Disabled",
        "properties.storage.storageSizeGB": 32,
        "properties.authConfig.passwordAuth": "Disabled",
        "properties.authConfig.activeDirectoryAuth": "Enabled",
        "properties.network.publicNetworkAccess": "Disabled",
        "properties.network.delegatedSubnetResourceId": prefix + "Microsoft.Network/virtualNetworks/salcapa-dev-b48224-vnet/subnets/postgresql",
        "properties.network.privateDnsZoneArmResourceId": prefix + "Microsoft.Network/privateDnsZones/privatelink.postgres.database.azure.com",
        "properties.fullyQualifiedDomainName": name + ".postgres.database.azure.com",
    }
    checks = {"location": server.get("location") in ("southcentralus", "South Central US")}
    for key, target in expected.items():
        value = server
        for part in key.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        if isinstance(value, str) and (key in ("id", "sku.name") or key.endswith("Id")):
            checks[key] = value.casefold() == target.casefold()
        else:
            checks[key] = type(value) is type(target) and value == target
    return checks, props.get("state")


def verify_admin(admin, scope, name, principal, identity, tenant):
    path = f"{scope}/providers/Microsoft.DBforPostgreSQL/flexibleServers/{name}/administrators/{principal}"
    props = admin["properties"]
    return (
        admin["id"].casefold() == path.casefold()
        and props["objectId"].casefold() == principal.casefold()
        and props["tenantId"].casefold() == tenant.casefold()
        and props["principalName"] == identity
        and props["principalType"] == "ServicePrincipal"
    )


def verify_activation(record, jobs, today):
    expected = {
        "schema_version": 1, "operation": "synthetic_pitr_exercise", "target_environment": "dev",
        "location": "southcentralus", "maximum_usd": 5, "attempt": 5, "prior_run": 50906729305,
        "source_commit": "48ba4798182b14ec8efec9b39c593df78ec20dd2",
        "image": "salcapadevb48224acr.azurecr.io/salcapa@sha256:31d51bc9547ae6991bf00f96da14341699f51884c25374452fe08a032ebe15f3",
        "cost_review_date_utc": today,
    }
    values = dict(record)
    prior = values.pop("additional_prior_cost_upper_bound_usd", None)
    if values != expected or type(prior) not in (int, Decimal):
        raise ValueError("activation record and same-day cost review")
    if not Decimal(prior).is_finite() or not 0 <= prior < Decimal("0.1736"):
        raise ValueError("cumulative estimate must remain below USD 5.00")
    for name, conclusion in (("exercise", "failure"), ("cleanup", "success")):
        matches = [job for job in jobs["jobs"] if job["name"] == name]
        if len(matches) != 1 or matches[0]["status"] != "completed" or matches[0]["conclusion"] != conclusion:
            raise ValueError("prior run must have failed with successful independent cleanup")


def read(path):
    with open(path, encoding="utf-8") as source:
        return json.load(source, parse_float=Decimal)


if __name__ == "__main__":
    mode, path, *args = sys.argv[1:]
    try:
        data = read(path)
        if mode == "activation":
            verify_activation(data, read(args[0]), datetime.now(timezone.utc).date().isoformat())
            print("One-time activation, prior cleanup and cumulative budget verified.")
        elif mode == "administrator":
            if not verify_admin(data, *args):
                sys.exit("Temporary administrator readback does not match the expected grant.")
            print("Temporary Entra administrator verified.")
        elif mode == "server":
            checks, state = server_checks(data, *args)
            for field, passed in checks.items():
                print(f"Server {field}: {'pass' if passed else 'fail'}")
            if not all(checks.values()):
                sys.exit("Synthetic server configuration rejected.")
            if state in ("Creating", "Starting", "Updating"):
                print("Server readiness: waiting")
                sys.exit(75)
            if state != "Ready":
                sys.exit("Server readiness: unexpected or missing state")
            print("Server readiness: pass")
        else:
            sys.exit("Unrecognized verification stage.")
    except (OSError, AttributeError, KeyError, TypeError, IndexError, json.JSONDecodeError):
        sys.exit("Provider or activation response unavailable or invalid.")
    except ValueError as exc:
        sys.exit("Verification rejected: " + str(exc))
