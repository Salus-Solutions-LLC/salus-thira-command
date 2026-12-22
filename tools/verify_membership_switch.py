"""One application-only switch with the existing board reviewer and all four schedules."""
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

import board_review_enable as review
import verify_research_switch as research
import verify_faa_switch as previous
from board_queue_read import APP, RESOURCE_GROUP, assert_ok, read_azure
from verify_discovery_promotion_settings import fingerprint

SOURCE = "0c732c81e8593a89cdc2a0fc63af0448c7ea5b46"
ROLLBACK = "372f9bd4ca2892349dbdadb1a1691e3fa88668c3"
BASE = research.IMAGE
IMAGE = previous.REGISTRY + "5ba97191cc310817115b72802b519b0efda55f75029bdf2cb589b94fa3c5df23"
PRIOR = APP + "--research31250680344884"
MARK = "membership313"


def identities():
    env = os.environ
    run = env["GITHUB_RUN_ID"]
    assert_ok(env["GITHUB_RUN_ATTEMPT"] == "1" and re.fullmatch("[1-9][0-9]{0,17}", run))
    assert_ok(env["SOURCE_COMMIT"] == SOURCE and env["IMAGE_DIGEST"] == IMAGE
              and env["ROLLBACK_IMAGE"] == BASE and research.SOURCE == ROLLBACK
              and env["PREVIOUS_WORKER_IMAGE"] == previous.WORKER
              and env["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP)
    for folder, commit in (("frozen-release", SOURCE), ("accepted-release", ROLLBACK)):
        assert_ok(previous.command("git", "-C", folder, "rev-parse", "HEAD").decode().strip() == commit)
    assert_ok(previous.command("az", "account", "show", "--query", "id", "--output", "tsv")
              .decode().strip() == env["AZURE_SUBSCRIPTION_ID"])
    return MARK + run


def prior_evidence():
    for number, sha, name in (
        (50657304701, "59599a11ea71517f8b33ed2fa01e989726386c9e", "azure-board-review"),
        (50680344884, "cf399b985dad50e11895eae3e8488ab97d3a22a5", "azure-application-deploy"),
        (50688692973, "f7bc932b4f94835b31557651c629b30bb4b978fb", "azure-image-publish"),
    ):
        url = "repos/Salus-Solutions-LLC/salus-thira-command/actions/runs/" + str(number)
        meta = json.loads(previous.command("gh", "api", url))
        assert_ok(meta["id"] == number and meta["event"] == "push" and meta["run_attempt"] == 1
                  and meta["head_sha"] == sha and meta["head_branch"] == "development/salcapa-platform"
                  and meta["path"] == ".github/workflows/" + name + ".yml"
                  and meta["status"] == "completed" and meta["conclusion"] == "success")


def controls(app, owner, image):
    # Check the exact revision and actual image before comparing all non-image controls.
    p = app["properties"]
    assert_ok(app["name"] == APP and owner == p["latestRevisionName"])
    template = copy.deepcopy(p["template"])
    box, = template["containers"]
    assert_ok(image in (BASE, IMAGE) and box.pop("image") == image)
    template.pop("revisionSuffix", None)
    return fingerprint([app["identity"], p.get("managedEnvironmentId"), p["configuration"], template])


def snapshot(app, owner, image):
    original = controls(app, owner, image)
    # Check the live v3.312 feed worker and all 26 keys while changing only the web image.
    comparable = copy.deepcopy(app)
    comparable["properties"]["template"]["containers"][0]["image"] = BASE
    return {"app": original, "review_and_jobs": research.inspect(comparable, owner, BASE, True)[1]}


def verify(owner, image, expected):
    for attempt in range(36):
        app = read_azure("containerApps", APP)
        p = app["properties"]
        if p["latestRevisionName"] == owner:
            assert_ok(p["provisioningState"] not in {"Failed", "Canceled"})
            if p["provisioningState"] == "Succeeded" and p["latestReadyRevisionName"] == owner:
                assert_ok(snapshot(app, owner, image) == expected)
                return
        if attempt < 35:
            time.sleep(5)
    raise ValueError("Application did not become ready")


def change(suffix, baseline, restore=False):
    current = read_azure("containerApps", APP)
    if restore:
        # A failed candidate may never be ready. Require the exact owner and full original settings.
        assert_ok(controls(current, APP + "--" + suffix, IMAGE) == baseline["app"])
        suffix += "off"
        image = BASE
    else:
        assert_ok(snapshot(current, PRIOR, BASE) == baseline)
        image = IMAGE
    previous.command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP, "--name", APP,
                     "--image", image, "--revision-suffix", suffix, "--only-show-errors", "--output", "none",
                     timeout=420)


def main(phase):
    assert_ok(phase in {"promote", "verify", "rollback"})
    marker = Path(os.environ["RUNNER_TEMP"]) / "v3313-first-switch.json"
    closed = marker.with_suffix(".closed")
    assert_ok(not closed.exists())
    if phase == "rollback" and not marker.exists():
        print("MEMBERSHIP_NO_SWITCH_STARTED")
        return
    suffix = identities()
    owner = APP + "--" + suffix
    if phase == "promote":
        prior_evidence()
        review.verify_prerequisites()
        public_checks(False)
        baseline = snapshot(read_azure("containerApps", APP), PRIOR, BASE)
        print("MEMBERSHIP_BASELINE_AND_FOUR_SCHEDULES_VERIFIED", flush=True)
        with marker.open("x", encoding="ascii") as handle:
            json.dump([owner, IMAGE, baseline], handle)
        change(suffix, baseline)
        verify(owner, IMAGE, baseline)
    else:
        saved_owner, saved_image, baseline = json.loads(marker.read_bytes())
        assert_ok(saved_owner == owner and saved_image == IMAGE)
        image = IMAGE
        if phase == "rollback":
            app = read_azure("containerApps", APP)
            if app["properties"]["latestRevisionName"] == owner:
                change(suffix, baseline, restore=True)
                owner += "off"
            else:
                assert_ok(snapshot(app, PRIOR, BASE) == baseline)
                owner = PRIOR
            image = BASE
        verify(owner, image, baseline)
        public_checks(phase == "verify")
        verify(owner, image, baseline)
        marker.rename(closed)
    print("MEMBERSHIP_" + phase.upper() + "_VERIFIED")


def public_reader():
    # Limit retries across a verification pass, including all assets. Public GETs only.
    remaining = 2

    def get(path, status=200):
        nonlocal remaining
        label = {"/api/system/mode": "mode", "/health/ready": "readiness"}.get(path, "public")
        while True:
            try:
                return previous.get(path, status)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
                code = getattr(error, "returncode", 28)
                print("MEMBERSHIP_PUBLIC_TRANSPORT", label, code, flush=True)
                if code not in {6, 7, 18, 28, 52, 55, 56, 92} or remaining == 0:
                    raise
                remaining -= 1
                time.sleep(5)

    return get


def public_checks(promoted):
    version = "3.313" if promoted else "3.312"
    folder = Path("frozen-release" if promoted else "accepted-release") / "static"
    get, require = public_reader(), previous.require
    mode = json.loads(get("/api/system/mode"))
    require(mode["version"] == version and mode["auth_mode"] == "oidc"
            and mode["restore_enabled"] is False and mode["level1a_purchase_available"] is False
            and json.loads(get("/health/ready"))["ready"] is True, "Runtime or access boundary changed.")
    root = get("/")
    discovery = "boards2"
    assets = {"app.js": "3.307", "observation-alert.js": "3", "observation-alert.css": "2",
              "discovery-manager.css": discovery, "discovery-manager.js": discovery,
              "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
              "public-feeds.js": "3.307", "public-feeds.css": "3.307", "role-home.js": "3.307",
              "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
    assets.update({"board-alert.js": "2" if promoted else "1", "app.js": "boards3" if promoted else "boards2"})
    require(get("/?view=board-requests") == root, "Review destination differs from the dashboard.")
    get("/api/admin/discovery/board-requests/alert", 401)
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


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Exception as exc:
        import traceback
        print("MEMBERSHIP_HELD", type(exc).__name__,
              [item.lineno for item in traceback.extract_tb(exc.__traceback__) if item.filename == __file__])
        raise SystemExit("Review the existing application and release evidence before further action.") from None
