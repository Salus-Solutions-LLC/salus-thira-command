"""Scoped v3.310 application and public feed job switch."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from verify_discovery_promotion_settings import (
    APP, RESOURCE_GROUP, SCHEDULES, application_settings, fingerprint, read_azure, require, scheduled_settings,
)
from verify_urgent_promotion_settings import normalized_application
import activate_public_feed_schedule as feeds

SOURCE = "2e2092ddefc481ca5f4d9b1e590de468168d0f86"
PREVIOUS = "8834be169d68f1e5d0f31d335a7a0b036102c44e"
REGISTRY = "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
BASE = REGISTRY + "a1eb60b353aecd0b455cb1a60c42c87f1cf4d27fdc29f88318d686ba93a4824d"
WORKER = REGISTRY + "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
FEED_KEYS = "mo,mn,water,fcdo,faa,tube,usgs,gdacs,fda,nhc,roads"
FEED_SETTINGS = {"SALUS_FEED_TENANT", "SALUS_PUBLIC_FEEDS", feeds.FLAG}
BLOCKED = {"SALUS_CONTACTS_ENABLED",
           "SALUS_CONTACT_WORKER", "SALUS_CONTACT_ACCOUNTS", "SALUS_WIX_BOARD_KEY", "SALUS_CONTACT_SYNC_ENABLED"}
HOST = "https://salcapa.salus.solutions"
ACTIVATION = Path("deploy/azure/activations/application-dev.json")


def command(*args, timeout=60):
    return subprocess.run(args, capture_output=True, check=True, timeout=timeout).stdout


def identities():
    env = os.environ
    candidate = env["IMAGE_DIGEST"]
    require(env["GITHUB_RUN_ATTEMPT"] == "1" and env["SOURCE_COMMIT"] == SOURCE
            and env["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP and env["ROLLBACK_IMAGE"] == BASE
            and env["PREVIOUS_WORKER_IMAGE"] == WORKER and candidate == REGISTRY + "a78ad8b86faf6ccba330e7e8726e804374cd1b253d3ca6ea1bfc4c080b7d196e"
            and re.fullmatch(re.escape(REGISTRY) + "[a-f0-9]{64}", candidate),
            "Unexpected v3.310 switch identity or attempt.")
    activation = json.loads(ACTIVATION.read_bytes())
    expected = {
        "activation_retry_attempt": 2,
        "operation": "deploy_application", "target_environment": "dev",
        "source_release": "release/v3.310", "source_commit": SOURCE,
        "activation_key": "salcapa-v3.310-application-" + SOURCE[:8],
        "image_digest": candidate, "previous_application_image_digest": BASE,
        "previous_worker_image_digest": WORKER, "rollback_image_digest": BASE,
        "rollback_release": "release/v3.309", "rollback_commit": PREVIOUS,
    }
    require(all(activation.get(k) == v for k, v in expected.items()), "Unexpected activation record.")
    for folder, commit in (("frozen-release", SOURCE), ("accepted-release", PREVIOUS)):
        require(command("git", "-C", folder, "rev-parse", "HEAD").decode().strip() == commit,
                "Unexpected frozen checkout.")
    require(command("az", "account", "show", "--query", "id", "--output", "tsv").decode().strip()
            == env["AZURE_SUBSCRIPTION_ID"], "Unexpected Azure target.")
    return candidate


def guarded(app):
    cleaned = normalized_application(app, True)
    container, = cleaned["properties"]["template"]["containers"]
    entries = container["env"]
    env = {item["name"]: item.get("value") for item in entries}
    require(len(env) == len(entries) and not BLOCKED.intersection(env),
            "Duplicate settings or another protected feature present.")
    require(env.get("SALUS_DISCOVERY_CAMPAIGN_ENABLED") == "1",
            "The verified campaign setting changed. Reconcile before promotion.")
    # This internal binding must independently pass the pinned staff assignment
    # and reviewer checks in application_settings before promotion.
    tenant = env.get("SALUS_OBSERVATION_TENANT_ID", "")
    require(re.fullmatch("[1-9][0-9]*", tenant), "Missing internal scope.")
    # #1634 enabled only the assigned reader. application_settings independently
    # validates the observation binding against the pinned staff assignment.
    reviewer = env.get("SALUS_OBSERVATION_REVIEWER_IDS", "")
    board = {e["name"]: e for e in entries if e["name"].startswith(("SALUS_BOARD_", "SALUS_WIX_BOARD_"))}
    desired = {"SALUS_BOARD_MODE": "read", "SALUS_BOARD_TENANT_ID": tenant,
               "SALUS_BOARD_REVIEWER_ID": reviewer}
    require(re.fullmatch("[1-9][0-9]{0,14}", reviewer) and
            board == {k: {"name": k, "value": v} for k, v in desired.items()},
            "Unexpected read-only board assignment.")
    settings = {"SALUS_FEED_TENANT": tenant, "SALUS_PUBLIC_FEEDS": FEED_KEYS, feeds.FLAG: "1"}
    actual = {k: v for k, v in env.items() if k.startswith(("SALUS_FEED_", "SALUS_PUBLIC_FEED"))}
    require(actual == settings, "Unexpected connector configuration.")
    container["env"] = [item for item in entries if item["name"] not in FEED_SETTINGS]
    return cleaned


def check_jobs():
    # Inspect names and setting keys only. Do not print the inventory.
    rows = json.loads(command(
        "az", "containerapp", "job", "list", "--resource-group", RESOURCE_GROUP,
        "--query", "[].{name:name,keys:properties.template.containers[].env[].name}",
        "--only-show-errors", "--output", "json"))
    require({APP + suffix for suffix in SCHEDULES}.issubset({job["name"] for job in rows}),
            "Governed job inventory incomplete.")
    require(sum(job["name"] == feeds.JOB for job in rows) == 1, "Expected one scheduled public reader.")
    for job in rows:
        if job["name"] == feeds.JOB:
            continue
        require("feed" not in job["name"].lower() and isinstance(job["keys"], list)
                and not any(k.startswith(("SALUS_FEED_", "SALUS_PUBLIC_FEED")) for k in job["keys"]),
                "Reconcile external collection before activation.")


def check_reader(app, scope, expected_image):
    sub = os.environ["AZURE_SUBSCRIPTION_ID"]
    prefix = f"/subscriptions/{sub}/resourceGroups/{RESOURCE_GROUP}/providers/"
    ctx = dict(tag="feeds-50583079700",
               identity=prefix + "Microsoft.ManagedIdentity/userAssignedIdentities/" + APP + "-identity",
               environment=prefix + "Microsoft.App/managedEnvironments/" + APP + "-aca-env",
               url="https://management.azure.com" + prefix + "Microsoft.App/jobs/" + feeds.JOB)
    container, = app["properties"]["template"]["containers"]
    env = {e["name"]: e.get("value") for e in container["env"]}
    expected = feeds.job_settings(env, scope["SALUS_OBSERVATION_TENANT_ID"])
    old = feeds.IMAGE
    try:
        # The shared validator pins the command, identity, tenant and all settings.
        feeds.IMAGE = expected_image
        props = feeds.owned(ctx, expected)
    finally:
        feeds.IMAGE = old
    config = props["configuration"]
    require(props["provisioningState"] == "Succeeded"
            and config["triggerType"] == "Schedule" and config["scheduleTriggerConfig"] == feeds.TRIGGER
            and config["replicaTimeout"] == 260 and config["replicaRetryLimit"] == 0,
            "Unexpected public reader configuration.")


def wait_for_web(candidate):
    revision = APP + "--faa" + os.environ["GITHUB_RUN_ID"]
    for _ in range(36):
        app = read_azure("containerApps", APP)
        props = app["properties"]
        container, = props["template"]["containers"]
        require(container["image"] == candidate and props["latestRevisionName"] == revision,
                "Unexpected web revision.")
        require(props["provisioningState"] not in ("Failed", "Canceled"), "Web provisioning failed.")
        if props["provisioningState"] == "Succeeded" and props["latestReadyRevisionName"] == revision:
            runtime("3.310")
            print("FAA_WEB_READY", flush=True)
            return
        time.sleep(5)
    raise ValueError("Web readiness timed out.")


def move_reader(before, after):
    require({before, after} == {feeds.IMAGE, os.environ["IMAGE_DIGEST"]}, "Unexpected reader images.")
    app = read_azure("containerApps", APP)
    container, = app["properties"]["template"]["containers"]
    require(container["image"] == os.environ["IMAGE_DIGEST"] and
            app["properties"]["latestRevisionName"] == APP + "--faa" + os.environ["GITHUB_RUN_ID"],
            "Reader switch requires the owned web revision.")
    _, scope = application_settings(guarded(app), container["image"])
    check_reader(app, scope, before)
    print("FAA_READER_BEFORE_VERIFIED", flush=True)
    command("az", "containerapp", "job", "update", "--resource-group", RESOURCE_GROUP, "--name",
            feeds.JOB, "--image", after, "--only-show-errors", "--output", "none", timeout=360)
    for attempt in range(24):
        try:
            check_reader(app, scope, after)
            return
        except ValueError:
            if attempt == 23:
                raise
            time.sleep(5)


def snapshot(image):
    app = read_azure("containerApps", APP)
    props = app["properties"]
    container, = props["template"]["containers"]
    require(props["provisioningState"] not in {"Failed", "Canceled"}, "Application failed to converge.")
    if (container["image"] != image or props["provisioningState"] != "Succeeded"
            or not props.get("latestReadyRevisionName")
            or props["latestReadyRevisionName"] != props.get("latestRevisionName")):
        return None
    if image != BASE:
        require(props["latestRevisionName"] == APP + "--faa" + os.environ["GITHUB_RUN_ID"],
                "Another release owns the candidate image.")
    settings, scope = application_settings(guarded(app), image)
    check_jobs()
    check_reader(app, scope, feeds.IMAGE if image == BASE else image)
    return fingerprint([settings, scheduled_settings(scope, WORKER)])


def verify_settings(image, baseline):
    for attempt in range(12):
        observed = snapshot(image)
        if observed is not None:
            require(observed == baseline, "Application or scheduled settings changed.")
            return
        if attempt < 11:
            time.sleep(5)
    raise ValueError("Expected application revision was not ready.")


def get(path, status=200):
    # No redirects, authentication, writes, personal data or response logging.
    raw = command("curl", "--disable", "--silent", "--show-error", "--max-time", "25",
                  "--write-out", "%{http_code}", HOST + path, timeout=30)
    require(raw[-3:] == str(status).encode(), "Public route status changed.")
    return raw[:-3]


def runtime(version):
    mode = json.loads(get("/api/system/mode"))
    require(mode["version"] == version and mode["auth_mode"] == "oidc"
            and mode["restore_enabled"] is False and mode["level1a_purchase_available"] is False
            and json.loads(get("/health/ready"))["ready"] is True, "Runtime or access boundary changed.")


def public_checks(promoted):
    version = "3.310" if promoted else "3.309"
    folder = Path("frozen-release" if promoted else "accepted-release") / "static"
    runtime(version)
    root = get("/")
    discovery = "3.308"
    assets = {"app.js": "3.307", "observation-alert.js": "3", "observation-alert.css": "2",
              "discovery-manager.css": discovery, "discovery-manager.js": discovery,
              "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
              "public-feeds.js": "3.307", "public-feeds.css": "3.307", "role-home.js": "3.307",
              "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
    get("/api/admin/public-feeds", 401)
    for operation in ("sync", "decide"):
        get("/api/admin/discovery/board-requests/" + operation, 405)
    get("/api/salcapa/work-contacts?capability=true", 405)
    get("/api/salcapa/work-contacts", 405)
    get("/api/salcapa/work-contacts/scan", 404)
    for asset, label in assets.items():
        url = "/static/" + asset + ("?v=" + label if label else "")
        require(('"' + url + '"').encode() in root and get(url) == (folder / asset).read_bytes(),
                "Application cache label or asset mismatch.")
    for route in ("/api/admin/discovery", "/api/salcapa/observation-alert", "/api/salcapa/observation-wait"):
        get(route, 401)
    get("/api/admin/discovery/campaign?key=verification&revision=0", 401)
    if promoted:
        advisor = get("/protection-advisor/embed")
        require(b'id="privateDecisionCheck"' in advisor and b'id="decisionAfterReview"' in advisor,
                "Expected Advisor guidance was not present.")


def set_image(image, before):
    app = read_azure("containerApps", APP)
    container, = app["properties"]["template"]["containers"]
    require(container["image"] == before, "Application changed before switch.")
    cleaned = guarded(app)
    run = os.environ["GITHUB_RUN_ID"]
    require(re.fullmatch("[1-9][0-9]{0,17}", run), "Invalid switch identity.")
    suffix = "faa" + run
    if image == BASE:
        require(app["properties"]["latestRevisionName"] == APP + "--" + suffix,
                "Another revision owns the application. Stop recovery.")
        suffix += "off"
    else:
        _, scope = application_settings(cleaned, BASE)
        check_reader(app, scope, feeds.IMAGE)
    command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP, "--name", APP,
            "--image", image, "--revision-suffix", suffix, "--only-show-errors", "--output", "none", timeout=420)


def main(phase):
    require(phase in {"promote", "verify", "rollback"}, "Unexpected switch phase.")
    marker = Path(os.environ["RUNNER_TEMP"]) / "v3310-faa-image-switch.json"
    closed = marker.with_suffix(".closed")
    require(not closed.exists(), "Initial switch already closed. Recovery now needs separate review.")
    if phase == "rollback" and not marker.exists():
        print("FAA_IMAGE_NO_SWITCH_STARTED")
        return
    candidate = identities()
    run = os.environ["GITHUB_RUN_ID"]
    if phase == "promote":
        public_checks(False)
        check_jobs()
        baseline = snapshot(BASE)
        require(baseline is not None, "v3.309 is not ready.")
        with marker.open("x", encoding="ascii") as handle:
            json.dump({"run": run, "image": candidate, "baseline": baseline}, handle)
        set_image(candidate, BASE)
        print("FAA_WEB_UPDATE_RETURNED", flush=True)
        wait_for_web(candidate)
        move_reader(feeds.IMAGE, candidate)
        print("FAA_READER_VERIFIED", flush=True)
        verify_settings(candidate, baseline)
    else:
        saved = json.loads(marker.read_bytes())
        require(saved["run"] == run and saved["image"] == candidate,
                "Recovery is limited to the original initial switch.")
        baseline = saved["baseline"]
        if phase == "rollback":
            # An unhealthy revision can still be rolled back. Refuse another
            # owner’s image, a changed receiver or unrelated feature changes.
            app = read_azure("containerApps", APP)
            image = app["properties"]["template"]["containers"][0]["image"]
            require(image in (BASE, candidate), "Unexpected live image. Recovery requires review.")
            if image == candidate:
                reader = command("az", "containerapp", "job", "show", "--resource-group", RESOURCE_GROUP,
                                 "--name", feeds.JOB, "--query", "properties.template.containers[0].image",
                                 "--output", "tsv").decode().strip()
                require(reader in (candidate, feeds.IMAGE), "Unexpected reader image.")
                if reader == candidate:
                    move_reader(candidate, feeds.IMAGE)
                set_image(BASE, candidate)
            verify_settings(BASE, baseline)
        public_checks(phase == "verify")
        verify_settings(candidate if phase == "verify" else BASE, baseline)
        # No subsequent reuse of the initial rollback authority, even after a
        # later access change.
        marker.rename(closed)
    print("FAA_IMAGE_" + phase.upper() + "_VERIFIED")


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "Expected one switch phase.")
        main(sys.argv[1])
    except Exception as exc:
        import traceback
        lines = [f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename == __file__]
        print("FAA_SWITCH_HELD", type(exc).__name__, lines)
        raise SystemExit("FAA switch held. Review protected checks.") from None
