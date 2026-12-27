"""One scoped application and public worker switch with independent recovery images."""
import copy
import json
import os
from pathlib import Path
import re
import sys
import time

import board_review_enable as review
import verify_faa_switch as previous
from board_queue_read import APP, RESOURCE_GROUP, assert_ok, read_azure
from verify_discovery_promotion_settings import fingerprint

import verify_research_switch as prior
import verify_membership_switch as membership

SOURCE = "167299d88f47a55929f630ce47967138f6c50117"
ROLLBACK = "0c732c81e8593a89cdc2a0fc63af0448c7ea5b46"
BASE = previous.REGISTRY + "5ba97191cc310817115b72802b519b0efda55f75029bdf2cb589b94fa3c5df23"
JOB_BASE = prior.IMAGE
IMAGE = previous.REGISTRY + "717a8185dbd5e858734fc2bb3caa8caf1c502188a4b609d56bf8a8c92abb1625"
PRIOR = APP + "--membership31350700183672"
MARK = "analyst314"
ACTIVE_FEED_IMAGE = IMAGE


def identities():
    env = os.environ
    run = env["GITHUB_RUN_ID"]
    assert_ok(env["GITHUB_RUN_ATTEMPT"] == "1" and re.fullmatch("[1-9][0-9]{0,17}", run))
    assert_ok(env["SOURCE_COMMIT"] == SOURCE and env["IMAGE_DIGEST"] == IMAGE
              and env["ROLLBACK_IMAGE"] == BASE == membership.IMAGE and ROLLBACK == membership.SOURCE
              and env["PREVIOUS_WORKER_IMAGE"] == previous.WORKER and JOB_BASE == previous.REGISTRY + "dc338ae145fe33b614d3ebccba630df3489da31d9556b2d3313f86c16727f42e"
              and env["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP)
    for folder, commit in (("frozen-release", SOURCE), ("accepted-release", ROLLBACK)):
        assert_ok(previous.command("git", "-C", folder, "rev-parse", "HEAD").decode().strip() == commit)
    assert_ok(previous.command("az", "account", "show", "--query", "id", "--output", "tsv")
              .decode().strip() == env["AZURE_SUBSCRIPTION_ID"])
    return MARK + run


def prior_evidence():
    for number, sha, name in (
        (50657304701, "59599a11ea71517f8b33ed2fa01e989726386c9e", "azure-board-review"),
        (50666992815, "2ba98626924bf01710fc261f2ff931a819aeef4f", "azure-application-deploy"),
        (50700183672, "db6e6a887825c10e8a245782a83217b7291afe26", "azure-application-deploy"),
        (50704592229, "6404baa0addd904ceb31535ac8a5375908c9ccb3", "azure-image-publish"),
    ):
        url = "repos/Salus-Solutions-LLC/salus-thira-command/actions/runs/" + str(number)
        meta = json.loads(previous.command("gh", "api", url))
        assert_ok(meta["id"] == number and meta["event"] == "push" and meta["run_attempt"] == 1
                  and meta["head_sha"] == sha and meta["head_branch"] == "development/salcapa-platform"
                  and meta["path"] == ".github/workflows/" + name + ".yml"
                  and meta["status"] == "completed" and meta["conclusion"] == "success")


OLD_KEYS = prior.KEYS
KEYS = OLD_KEYS + ",protect,crime,diplomacy,events,media,fatigue,continuity,technology"
scheduled = previous.feeds
TASK = scheduled.TASK.replace("len(before) != 11", f"[r['key'] for r in before] != {KEYS.split(',')!r}")
assert_ok(len(set(KEYS.split(","))) == 34 and TASK != scheduled.TASK)


def binding(container, expected, replacement):
    field, = [e for e in container["env"] if e["name"] == "SALUS_PUBLIC_FEEDS"]
    assert_ok(field == {"name": "SALUS_PUBLIC_FEEDS", "value": expected})
    field["value"] = replacement
    container["env"].sort(key=lambda e: e["name"])


def job_context():
    prefix = "/subscriptions/" + os.environ["AZURE_SUBSCRIPTION_ID"] + "/resourceGroups/" + RESOURCE_GROUP + "/providers/"
    return dict(tag="feeds-50583079700",
                identity=prefix + "Microsoft.ManagedIdentity/userAssignedIdentities/" + APP + "-identity",
                environment=prefix + "Microsoft.App/managedEnvironments/" + APP + "-aca-env",
                url="https://management.azure.com" + prefix + "Microsoft.App/jobs/" + scheduled.JOB)


def job_state(env, scope, active):
    ctx = job_context()
    expected = scheduled.job_settings(env, scope["SALUS_OBSERVATION_TENANT_ID"])
    expected["SALUS_PUBLIC_FEEDS"] = KEYS if active else OLD_KEYS
    # Validate the actual image, exact command and allowlist before comparing all invariant fields.
    old = scheduled.IMAGE, scheduled.TASK
    try:
        scheduled.IMAGE = ACTIVE_FEED_IMAGE if active else JOB_BASE
        scheduled.TASK = TASK if active else prior.TASK
        props = scheduled.owned(ctx, expected)
    finally:
        scheduled.IMAGE, scheduled.TASK = old
    cfg = props["configuration"]
    assert_ok(props["provisioningState"] == "Succeeded" and cfg["triggerType"] == "Schedule"
              and cfg["scheduleTriggerConfig"] == scheduled.TRIGGER and scheduled.CRON == "*/5 * * * *"
              and cfg["replicaTimeout"] == 260 and cfg["replicaRetryLimit"] == 0)
    template = copy.deepcopy(props["template"])
    box, = template["containers"]
    box["image"] = JOB_BASE
    box["command"] = ["python", "-c", prior.TASK]
    binding(box, KEYS if active else OLD_KEYS, OLD_KEYS)
    return template, fingerprint([cfg, template])


def normalized(app, owner, image):
    p = app["properties"]
    assert_ok(app["name"] == APP and owner == p["latestRevisionName"])
    result = copy.deepcopy(app)
    box, = result["properties"]["template"]["containers"]
    assert_ok(image in (BASE, IMAGE) and box["image"] == image)
    binding(box, KEYS if image == IMAGE else OLD_KEYS, previous.FEED_KEYS)
    box["image"] = JOB_BASE
    return result


def controls(app, owner, image):
    clean = normalized(app, owner, image)
    p = clean["properties"]
    p["template"].pop("revisionSuffix", None)
    return fingerprint([clean["identity"], p.get("managedEnvironmentId"), p["configuration"], p["template"]])


def inspect(app, owner, image, active):
    clean = normalized(app, owner, image)
    props = clean["properties"]
    assert_ok(props["latestReadyRevisionName"] == owner and props["provisioningState"] == "Succeeded")
    assert_ok(props["configuration"]["ingress"]["allowInsecure"] is False)
    box, = props["template"]["containers"]
    flag, = [r for r in box["env"] if r["name"] == "SALUS_BOARD_MODE"]
    assert_ok(flag == {"name": "SALUS_BOARD_MODE", "value": "review"})
    flag["value"] = "read"
    env = {e["name"]: e.get("value") for e in box["env"]}
    assert_ok(len(env) == len(box["env"]) and env.get("SALUS_FEED_WORKER") == "1")
    settings, scope = review.application_settings(previous.guarded(clean), JOB_BASE)
    previous.check_jobs()
    template, fourth = job_state(env, scope, active)
    return template, dict(app=controls(app, owner, image),
                          jobs=fingerprint([settings, review.scheduled_settings(scope, previous.WORKER), fourth]))


def verify(owner, image, active, expected):
    for attempt in range(36):
        app = read_azure("containerApps", APP)
        p = app["properties"]
        if p["latestRevisionName"] == owner:
            assert_ok(p["provisioningState"] not in {"Failed", "Canceled"})
            if p["provisioningState"] == "Succeeded" and p["latestReadyRevisionName"] == owner:
                template, observed = inspect(app, owner, image, active)
                assert_ok(observed == expected)
                return template
        if attempt < 35:
            time.sleep(5)
    raise ValueError("Application did not become ready")


def switch_job(owner, baseline, restore=False):
    template = verify(owner, IMAGE, restore, baseline)
    if not restore:
        box, = template["containers"]
        box.update(image=IMAGE, command=["python", "-c", TASK])
        binding(box, OLD_KEYS, KEYS)
    payload = json.dumps({"properties": {"template": template}})
    scheduled.rest(job_context(), "", "patch", "--headers", "Content-Type=application/json", "--body", payload)
    for _ in range(36):
        props = json.loads(scheduled.rest(job_context()))["properties"]
        assert_ok(props["provisioningState"] not in ("Failed", "Canceled"))
        if props["provisioningState"] == "Succeeded" and props["template"]["containers"][0]["image"] == (JOB_BASE if restore else IMAGE):
            verify(owner, IMAGE, not restore, baseline)
            return
        time.sleep(5)
    raise ValueError("Worker readiness timeout")


def change(suffix, baseline, restore=False):
    if restore:
        current = read_azure("containerApps", APP)
        assert_ok(controls(current, APP + "--" + suffix, IMAGE) == baseline["app"])
        suffix += "off"
    else:
        verify(PRIOR, BASE, False, baseline)
    previous.command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP, "--name", APP,
                     "--image", BASE if restore else IMAGE, "--revision-suffix", suffix,
                     "--set-env-vars", "SALUS_PUBLIC_FEEDS=" + (OLD_KEYS if restore else KEYS),
                     "--only-show-errors", "--output", "none", timeout=420)


def main(phase):
    assert_ok(phase in {"promote", "verify", "rollback"})
    marker = Path(os.environ["RUNNER_TEMP"]) / "v3314-first-switch.json"
    closed = marker.with_suffix(".closed")
    assert_ok(not closed.exists())
    if phase == "rollback" and not marker.exists():
        print("ANALYST_NO_SWITCH_STARTED")
        return
    suffix = identities()
    owner = APP + "--" + suffix
    if phase == "promote":
        prior_evidence()
        review.verify_prerequisites()
        digest = JOB_BASE.split("@")[1]
        assert_ok(previous.command("az", "acr", "manifest", "show-metadata", "--registry", scheduled.REGISTRY.split(".")[0],
                                   "--name", "salcapa@" + digest, "--query", "digest", "--output", "tsv").decode().strip() == digest)
        public_checks(False)
        _, baseline = inspect(read_azure("containerApps", APP), PRIOR, BASE, False)
        print("ANALYST_BASELINE_VERIFIED", flush=True)
        with marker.open("x", encoding="ascii") as handle:
            json.dump([owner, IMAGE, baseline], handle)
        change(suffix, baseline)
        verify(owner, IMAGE, False, baseline)
        public_checks(True)
        print("ANALYST_APPLICATION_VERIFIED", flush=True)
        switch_job(owner, baseline)
    else:
        saved_owner, saved_image, baseline = json.loads(marker.read_bytes())
        assert_ok(saved_owner == owner and saved_image == IMAGE)
        image = IMAGE
        if phase == "rollback":
            app = read_azure("containerApps", APP)
            if app["properties"]["latestRevisionName"] == owner:
                assert_ok(controls(app, owner, IMAGE) == baseline["app"])
                job = json.loads(scheduled.rest(job_context()))["properties"]
                current = job["template"]["containers"][0]["image"]
                assert_ok(current in (IMAGE, JOB_BASE))
                if current == IMAGE:
                    switch_job(owner, baseline, restore=True)
                change(suffix, baseline, restore=True)
                owner += "off"
            else:
                assert_ok(app["properties"]["latestRevisionName"] == PRIOR)
                owner = PRIOR
            image = BASE
        verify(owner, image, phase == "verify", baseline)
        public_checks(phase == "verify")
        verify(owner, image, phase == "verify", baseline)
        marker.rename(closed)
    print("ANALYST_" + phase.upper() + "_VERIFIED")




def public_checks(promoted):
    version = "3.314" if promoted else "3.313"
    folder = Path("frozen-release" if promoted else "accepted-release") / "static"
    get, require = membership.public_reader(), previous.require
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
    assets.update({"board-alert.js": "2", "app.js": "boards3"})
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
        print("ANALYST_HELD", type(exc).__name__,
              [item.lineno for item in traceback.extract_tb(exc.__traceback__) if item.filename == __file__])
        raise SystemExit("Review the existing application and release evidence before further action.") from None
