"""One protected dev change. No image switch, content reads or data writes."""
import json
import os
import re
import subprocess
import time

from verify_discovery_promotion_settings import (
    APP, RESOURCE_GROUP, application_settings, fingerprint, read_azure, require, scheduled_settings,
)
from verify_preparedness_settings import (
    ACTIVATION, FLAG, REGISTRY, SOURCE, WORKER, command, guarded, public_checks,
)

IMAGE = REGISTRY + "ee66238433d96a2d2d1eb377ac383ce7521e9bca2866cf6632fd47c95b7ef8d8"
ENABLED = {"name": FLAG, "value": "1"}


def check_target():
    run = os.environ["GITHUB_RUN_ID"]
    require(re.fullmatch("[1-9][0-9]{0,17}", run)
            and os.environ["GITHUB_RUN_ATTEMPT"] == "1"
            and os.environ["GITHUB_REF"] == "refs/heads/development/salcapa-platform"
            and os.environ["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP, "Unexpected operation.")
    record = json.loads(ACTIVATION.read_bytes())
    require(record["operation"] == "deploy_application" and record["target_environment"] == "dev"
            and record["source_release"] == "release/v3.305" and record["source_commit"] == SOURCE
            and record["image_digest"] == IMAGE and record["previous_worker_image_digest"] == WORKER,
            "Deployment record changed.")
    require(command("git", "-C", "frozen-release", "rev-parse", "HEAD").decode().strip() == SOURCE,
            "Unexpected release checkout.")
    account = json.loads(command("az", "account", "show", "--query", "[id,tenantId]", "-o", "json"))
    require(all(account) and account == [os.environ["AZURE_SUBSCRIPTION_ID"], os.environ["AZURE_TENANT_ID"]],
            "Unexpected Azure scope.")
    return "fw" + run


def inspect_revision(active, suffix=None, *, ready=True):
    # Remove the allowed settings from a copy only. Keep every other setting
    # in the comparison. Even recovery must belong to this exact revision.
    app = read_azure("containerApps", APP)
    props = app["properties"]
    container, = props["template"]["containers"]
    require(container["image"] == IMAGE, "Unexpected serving image.")
    if suffix is not None:
        require(props["latestRevisionName"] == APP + "--" + suffix, "Another revision owns this app.")
    if ready:
        require(props["latestRevisionName"] and props["provisioningState"] == "Succeeded"
                and props["latestRevisionName"] == props["latestReadyRevisionName"], "App is not ready.")
    flags = [item for item in container["env"] if item["name"] == FLAG]
    require(flags == ([ENABLED] if active else []), "Unexpected Flywheel setting.")
    if active:
        container["env"].remove(ENABLED)
    return guarded(app)


def snapshot(active, suffix=None):
    app = inspect_revision(active, suffix)
    settings, scope = application_settings(app, IMAGE)
    return app["properties"]["latestRevisionName"], fingerprint([settings, scheduled_settings(scope, WORKER)])


def update(suffix, active):
    flag = ("--set-env-vars", FLAG + "=1") if active else ("--remove-env-vars", FLAG)
    command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP, "--name", APP,
            "--revision-suffix", suffix, *flag, "--only-show-errors", "--output", "none", timeout=420)


def confirm(active, suffix, baseline):
    for attempt in range(12):
        props = read_azure("containerApps", APP)["properties"]
        require(props["provisioningState"] not in {"Failed", "Canceled"}, "Revision failed.")
        if (props["provisioningState"] == "Succeeded"
                and props["latestRevisionName"] == props["latestReadyRevisionName"] == APP + "--" + suffix):
            break
        if attempt == 11:
            raise ValueError("Revision did not converge.")
        time.sleep(5)
    public_checks(True)
    require(snapshot(active, suffix)[1] == baseline, "Unrelated settings changed.")


def recover(suffix, previous, baseline):
    # A command can time out before Azure exposes the new revision. Allow
    # propagation, but never target a different owner's revision or image.
    for attempt in range(12):
        app = read_azure("containerApps", APP)
        revision = app["properties"]["latestRevisionName"]
        if revision != previous:
            require(revision == APP + "--" + suffix, "Release ownership changed.")
            inspect_revision(True, suffix, ready=False)
            update(suffix + "off", False)
            confirm(False, suffix + "off", baseline)
            print("FLYWHEEL_SAME_IMAGE_RECOVERY_VERIFIED")
            return
        if attempt < 11:
            time.sleep(5)
    require(snapshot(False) == (previous, baseline), "Reconcile live state before recovery.")
    print("FLYWHEEL_ORIGINAL_STATE_VERIFIED")


def main():
    suffix = check_target()
    public_checks(True)
    previous, baseline = snapshot(False)
    require(inspect_revision(False)["properties"]["latestRevisionName"] == previous,
            "Baseline changed before activation.")
    try:
        update(suffix, True)
        confirm(True, suffix, baseline)
    except Exception:
        # A timeout can leave the update applied. Never repeat activation or
        # modify a different release. A failed change remains a failed run.
        recover(suffix, previous, baseline)
        raise
    print("FLYWHEEL_SETTING_VERIFIED")


if __name__ == "__main__":
    try:
        main()
    except (IndexError, KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError):
        raise SystemExit("Flywheel change failed. Review the protected run and verify live state.") from None
