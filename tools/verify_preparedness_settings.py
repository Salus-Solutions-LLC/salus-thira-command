"""Image-only v3.305 switch. No campaign activation, migrations or worker writes."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from verify_discovery_promotion_settings import (
    APP, RESOURCE_GROUP, application_settings, fingerprint, read_azure, require, scheduled_settings,
)
from verify_urgent_promotion_settings import normalized_application

SOURCE = "0a434ac2ed389cdf1a00fd5faec67f619efa6f7e"
PREVIOUS = "55a46960f972a058be4390fa045298a4f310530e"
REGISTRY = "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
BASE = REGISTRY + "aac826b7884769523e52cd90312e428a6d2365112e95d60413e5a1817072c6c2"
WORKER = REGISTRY + "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
FLAG = "SALUS_DISCOVERY_CAMPAIGN_ENABLED"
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
            "Unexpected v3.305 switch identity or attempt.")
    activation = json.loads(ACTIVATION.read_bytes())
    expected = {
        "operation": "deploy_application", "target_environment": "dev",
        "source_release": "release/v3.305", "source_commit": SOURCE,
        "activation_key": "salcapa-v3.305-application-" + SOURCE[:8],
        "image_digest": candidate, "previous_application_image_digest": BASE,
        "previous_worker_image_digest": WORKER, "rollback_image_digest": BASE,
        "rollback_release": "release/v3.304", "rollback_commit": PREVIOUS,
    }
    require(all(activation.get(k) == v for k, v in expected.items()), "Unexpected activation record.")
    for folder, commit in (("frozen-release", SOURCE), ("accepted-release", PREVIOUS)):
        require(command("git", "-C", folder, "rev-parse", "HEAD").decode().strip() == commit,
                "Unexpected frozen checkout.")
    require(command("az", "account", "show", "--query", "id", "--output", "tsv").decode().strip()
            == env["AZURE_SUBSCRIPTION_ID"], "Unexpected Azure target.")
    return candidate


def guarded(app):
    # The original receiver guard checks exactly one enabled flag and strips it
    # from a copy for the pre-existing settings contract.
    cleaned = normalized_application(app, True)
    container, = cleaned["properties"]["template"]["containers"]
    require(all(item["name"] != FLAG for item in container["env"]),
            "Campaign setting present. Require compatible recovery review.")
    return cleaned


def snapshot(image):
    app = guarded(read_azure("containerApps", APP))
    props = app["properties"]
    container, = props["template"]["containers"]
    require(props["provisioningState"] not in {"Failed", "Canceled"}, "Application failed to converge.")
    if (container["image"] != image or props["provisioningState"] != "Succeeded"
            or not props.get("latestReadyRevisionName")
            or props["latestReadyRevisionName"] != props.get("latestRevisionName")):
        return None
    settings, scope = application_settings(app, image)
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
    version = "3.305" if promoted else "3.304"
    folder = Path("frozen-release" if promoted else "accepted-release") / "static"
    runtime(version)
    root = get("/")
    assets = {"app.js": version, "observation-alert.js": "3", "observation-alert.css": "2",
              "discovery-manager.css": version if promoted else "1",
              "discovery-manager.js": version if promoted else "1",
              "level1a-member.js": version if promoted else "",
              "level1a-staff.js": version if promoted else ""}
    for asset, label in assets.items():
        url = "/static/" + asset + ("?v=" + label if label else "")
        require(('"' + url + '"').encode() in root and get(url) == (folder / asset).read_bytes(),
                "Application cache label or asset mismatch.")
    for route in ("/api/admin/discovery", "/api/salcapa/observation-alert", "/api/salcapa/observation-wait"):
        get(route, 401)
    if promoted:
        get("/api/admin/discovery/campaign?key=verification&revision=0", 401)
        advisor = get("/protection-advisor/embed")
        require(b'id="privateDecisionCheck"' in advisor and b'id="decisionAfterReview"' in advisor,
                "Expected Advisor guidance was not present.")


def set_image(image):
    command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP, "--name", APP,
            "--image", image, "--only-show-errors", "--output", "none", timeout=420)


def main(phase):
    require(phase in {"promote", "verify", "rollback"}, "Unexpected switch phase.")
    marker = Path(os.environ["RUNNER_TEMP"]) / "v3305-preparedness-switch.json"
    closed = marker.with_suffix(".closed")
    require(not closed.exists(), "Initial switch already closed. Recovery now needs separate review.")
    if phase == "rollback" and not marker.exists():
        print("PREPAREDNESS_NO_SWITCH_STARTED")
        return
    candidate = identities()
    run = os.environ["GITHUB_RUN_ID"]
    if phase == "promote":
        runtime("3.304")
        baseline = snapshot(BASE)
        require(baseline is not None, "v3.304 is not ready.")
        with marker.open("x", encoding="ascii") as handle:
            json.dump({"run": run, "image": candidate, "baseline": baseline}, handle)
        set_image(candidate)
        verify_settings(candidate, baseline)
    else:
        saved = json.loads(marker.read_bytes())
        require(saved["run"] == run and saved["image"] == candidate,
                "Recovery is limited to the original initial switch.")
        baseline = saved["baseline"]
        if phase == "rollback":
            # An unhealthy revision can still be rolled back. Refuse another
            # owner’s image, a changed receiver or any campaign setting.
            app = guarded(read_azure("containerApps", APP))
            image = app["properties"]["template"]["containers"][0]["image"]
            require(image in (BASE, candidate), "Unexpected live image. Recovery requires review.")
            if image == candidate:
                set_image(BASE)
            verify_settings(BASE, baseline)
        public_checks(phase == "verify")
        verify_settings(candidate if phase == "verify" else BASE, baseline)
        # No subsequent reuse of the initial rollback authority, even after a
        # later campaign opt-in has been switched off again.
        marker.rename(closed)
    print("PREPAREDNESS_" + phase.upper() + "_VERIFIED")


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "Expected one switch phase.")
        main(sys.argv[1])
    except (IndexError, KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError):
        raise SystemExit("Preparedness switch check failed. Review the protected run.") from None
