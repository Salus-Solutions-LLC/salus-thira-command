"""Scoped v3.307 switch and internal public feeds. No contact grants, worker writes or migration."""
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

SOURCE = "69677172744aaa9f7dac0bfce3d7e34beaa55935"
PREVIOUS = "0a434ac2ed389cdf1a00fd5faec67f619efa6f7e"
REGISTRY = "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
BASE = REGISTRY + "ee66238433d96a2d2d1eb377ac383ce7521e9bca2866cf6632fd47c95b7ef8d8"
WORKER = REGISTRY + "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
FEED_KEYS = "mo,mn,water,fcdo,faa,tube,usgs,gdacs,fda,nhc,roads"
FEED_SETTINGS = {"SALUS_FEED_TENANT", "SALUS_PUBLIC_FEEDS"}
BLOCKED = {"SALUS_CONTACTS_ENABLED",
           "SALUS_CONTACT_WORKER", "SALUS_FEED_WORKER"}
HOST = "https://salcapa.salus.solutions"
ACTIVATION = Path("deploy/azure/activations/application-dev.json")


def command(*args, timeout=60):
    return subprocess.run(args, capture_output=True, check=True, timeout=timeout).stdout


def identities():
    env = os.environ
    candidate = env["IMAGE_DIGEST"]
    require(env["GITHUB_RUN_ATTEMPT"] == "1" and env["SOURCE_COMMIT"] == SOURCE
            and env["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP and env["ROLLBACK_IMAGE"] == BASE
            and env["PREVIOUS_WORKER_IMAGE"] == WORKER and candidate not in (BASE, WORKER)
            and re.fullmatch(re.escape(REGISTRY) + "[a-f0-9]{64}", candidate),
            "Unexpected v3.307 switch identity or attempt.")
    activation = json.loads(ACTIVATION.read_bytes())
    expected = {
        "operation": "deploy_application", "target_environment": "dev",
        "source_release": "release/v3.307", "source_commit": SOURCE,
        "activation_key": "salcapa-v3.307-application-" + SOURCE[:8],
        "image_digest": candidate, "previous_application_image_digest": BASE,
        "previous_worker_image_digest": WORKER, "rollback_image_digest": BASE,
        "rollback_release": "release/v3.305", "rollback_commit": PREVIOUS,
    }
    require(all(activation.get(k) == v for k, v in expected.items()), "Unexpected activation record.")
    for folder, commit in (("frozen-release", SOURCE), ("accepted-release", PREVIOUS)):
        require(command("git", "-C", folder, "rev-parse", "HEAD").decode().strip() == commit,
                "Unexpected frozen checkout.")
    require(command("az", "account", "show", "--query", "id", "--output", "tsv").decode().strip()
            == env["AZURE_SUBSCRIPTION_ID"], "Unexpected Azure target.")
    return candidate


def guarded(app, active):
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
    settings = {"SALUS_FEED_TENANT": tenant, "SALUS_PUBLIC_FEEDS": FEED_KEYS}
    actual = {k: v for k, v in env.items() if k.startswith(("SALUS_FEED_", "SALUS_PUBLIC_FEED"))}
    require(actual == (settings if active else {}), "Unexpected connector configuration.")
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
    for job in rows:
        require("feed" not in job["name"].lower() and isinstance(job["keys"], list)
                and not any(k.startswith(("SALUS_FEED_", "SALUS_PUBLIC_FEED")) for k in job["keys"]),
                "Reconcile external collection before activation.")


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
        require(props["latestRevisionName"] == APP + "--feeds" + os.environ["GITHUB_RUN_ID"],
                "Another release owns the candidate image.")
    settings, scope = application_settings(guarded(app, image != BASE), image)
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
    version = "3.307" if promoted else "3.305"
    folder = Path("frozen-release" if promoted else "accepted-release") / "static"
    runtime(version)
    root = get("/")
    assets = {"app.js": version, "observation-alert.js": "3", "observation-alert.css": "2",
              "discovery-manager.css": "3.305", "discovery-manager.js": "3.305",
              "level1a-member.js": "3.305", "level1a-staff.js": "3.305"}
    if promoted:
        assets.update({"public-feeds.js": version, "public-feeds.css": version, "role-home.js": version,
                       "work-contacts.js": "3.306", "work-contacts.css": "3.306"})
        get("/api/admin/public-feeds", 401)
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
    cleaned = guarded(app, before != BASE)
    run = os.environ["GITHUB_RUN_ID"]
    require(re.fullmatch("[1-9][0-9]{0,17}", run), "Invalid switch identity.")
    suffix = "feeds" + run
    if image == BASE:
        require(app["properties"]["latestRevisionName"] == APP + "--" + suffix,
                "Another revision owns the application. Stop recovery.")
        suffix += "off"
        options = ["--remove-env-vars", *sorted(FEED_SETTINGS)]
    else:
        _, scope = application_settings(cleaned, BASE)
        options = ["--set-env-vars", "SALUS_FEED_TENANT=" + scope["SALUS_OBSERVATION_TENANT_ID"],
                   "SALUS_PUBLIC_FEEDS=" + FEED_KEYS]
    command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP, "--name", APP,
            "--image", image, "--revision-suffix", suffix, *options, "--only-show-errors", "--output", "none", timeout=420)


def main(phase):
    require(phase in {"promote", "verify", "rollback"}, "Unexpected switch phase.")
    marker = Path(os.environ["RUNNER_TEMP"]) / "v3307-public-feeds-switch.json"
    closed = marker.with_suffix(".closed")
    require(not closed.exists(), "Initial switch already closed. Recovery now needs separate review.")
    if phase == "rollback" and not marker.exists():
        print("PUBLIC_FEEDS_NO_SWITCH_STARTED")
        return
    candidate = identities()
    run = os.environ["GITHUB_RUN_ID"]
    if phase == "promote":
        runtime("3.305")
        check_jobs()
        baseline = snapshot(BASE)
        require(baseline is not None, "v3.305 is not ready.")
        with marker.open("x", encoding="ascii") as handle:
            json.dump({"run": run, "image": candidate, "baseline": baseline}, handle)
        set_image(candidate, BASE)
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
                set_image(BASE, candidate)
            verify_settings(BASE, baseline)
        public_checks(phase == "verify")
        verify_settings(candidate if phase == "verify" else BASE, baseline)
        # No subsequent reuse of the initial rollback authority, even after a
        # later change to the public connections policy.
        marker.rename(closed)
    print("PUBLIC_FEEDS_" + phase.upper() + "_VERIFIED")


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "Expected one switch phase.")
        main(sys.argv[1])
    except (IndexError, KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError):
        raise SystemExit("Public feed switch check failed. Review the protected run.") from None
