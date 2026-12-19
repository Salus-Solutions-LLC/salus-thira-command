"""Capture and compare governed settings during an image-only Discovery Library release."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


APP = "salcapa-dev-b48224"
RESOURCE_GROUP = "rg-salcapa-dev"
API_VERSION = "2025-07-01"
SCHEDULES = {"-kb-scan": "*/2 * * * *", "-scan-worker": "*/5 * * * *", "-obs": "*/15 * * * *"}



def read_azure(kind, name, *, executions=False):
    subscription = os.environ["AZURE_SUBSCRIPTION_ID"]
    require(
        re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", subscription),
        "The Azure subscription identifier is invalid.",
    )
    require(
        (kind == "containerApps" and name == APP)
        or (kind == "jobs" and name in {APP + suffix for suffix in SCHEDULES}),
        "The requested comparison resource is outside release scope.",
    )
    scope = f"/subscriptions/{subscription}/resourceGroups/{RESOURCE_GROUP}/providers/Microsoft.App"
    resource_id = f"{scope}/{kind}/{name}"
    require(not executions or (kind == "jobs" and name == APP + "-obs"), "Execution read is outside release scope.")
    suffix = "/executions" if executions else ""
    result = subprocess.run(
        ["az", "rest", "--method", "get",
         "--url", f"https://management.azure.com{resource_id}{suffix}?api-version={API_VERSION}",
         "--only-show-errors", "--output", "json"],
        capture_output=True,
        check=True,
        timeout=70,
    )
    resource = json.loads(result.stdout)
    if executions:
        require(all(row["id"].casefold().startswith((resource_id + "/executions/").casefold())
                    for row in resource["value"]), "Azure returned an unexpected execution.")
    else:
        require(resource["id"].casefold() == resource_id.casefold(), "Azure returned an unexpected resource.")
    return resource


def require(condition, failure):
    if not condition:
        raise ValueError(failure)


def application_settings(app, image):
    import verify_v3295_alert_settings as design

    properties = app["properties"]
    container, = properties["template"]["containers"]
    require(container["image"] == image, "The serving image changed.")
    require(properties["provisioningState"] == "Succeeded"
            and bool(properties["latestRevisionName"])
            and properties["latestRevisionName"] == properties["latestReadyRevisionName"],
            "The expected application revision is not ready.")
    return design.checked_application(app, image)


def scheduled_settings(scope, baseline_worker):
    import verify_v3295_alert_settings as design

    states = {}
    for suffix, expression in SCHEDULES.items():
        job = read_azure("jobs", APP + suffix)
        if suffix in {"-obs", "-scan-worker"}:
            states[suffix] = design.checked_job(job, suffix, expression, baseline_worker, scope)
        else:
            properties = job["properties"]
            config = properties["configuration"]
            require(
                job["name"] == APP + suffix
                and properties["provisioningState"] == "Succeeded"
                and config["triggerType"] == "Schedule"
                and config["scheduleTriggerConfig"]["cronExpression"] == expression
                and properties["template"]["containers"][0]["image"] == baseline_worker,
                "The governed knowledge worker image or schedule changed.",
            )
            states[suffix] = job["identity"], config, properties["template"]
    executions = read_azure("jobs", APP + "-obs", executions=True)["value"]
    design.latest_success(executions, datetime.now(timezone.utc))
    return states


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def read_fingerprints(image):
    settings, scope = application_settings(read_azure("containerApps", APP), image)
    identity, environment_id, configuration, template = settings
    states = {
        "identity and environment": (identity, environment_id),
        "application configuration": configuration,
        "application template and settings": template,
        **{f"scheduled job {name}": state for name, state in scheduled_settings(scope, os.environ["PREVIOUS_WORKER_IMAGE"]).items()},
    }
    return {name: fingerprint(state) for name, state in states.items()}


def verify_convergence(image, baseline):
    changes = []
    for attempt in range(9):
        try:
            current = read_fingerprints(image)
            changes = sorted(name for name in baseline.keys() | current.keys()
                             if baseline.get(name) != current.get(name))
            if not changes:
                return
        except ValueError as failure:
            if str(failure) != "The expected application revision is not ready.":
                raise
            changes = ["serving revision readiness"]
        if attempt < 8:
            time.sleep(5)
    raise ValueError("Scoped values did not converge in " + ", ".join(changes) + ".")


def main(phase, image):
    require(phase in {"before", "after", "rollback"}, "Unknown promotion phase.")
    require(os.environ["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP, "Azure resource group did not match.")
    receipt = Path(os.environ["RUNNER_TEMP"]) / "salcapa-discovery-promotion.sha256.json"
    if phase == "before":
        with receipt.open("x", encoding="ascii") as file:
            json.dump(read_fingerprints(image), file, sort_keys=True)
    else:
        verify_convergence(image, json.loads(receipt.read_text(encoding="ascii")))
    print("DISCOVERY_PROMOTION_SCOPED_SETTINGS_VERIFIED")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except ValueError as error:
        raise SystemExit(str(error)) from None
    except (KeyError, OSError, TypeError, subprocess.SubprocessError):
        raise SystemExit("Could not verify the governed SalCAPA settings.") from None
