"""Enable board review for the same assigned reader after signed-in verification."""
import copy
import json
import os
import re
import sys
import time

import board_queue_read as reader
import verify_faa_switch as active_release
from verify_discovery_promotion_settings import application_settings, fingerprint, scheduled_settings
from board_queue_read import APP, FIELDS, RESOURCE_GROUP, assert_ok, read_azure

# Requires the exact signed-in read check and a separate approved release.
READ_RUN = 50654731109
READ_HEAD = "2fc4b8aa0465ddaa2549788e19275af96b53a4c3"
REVIEW_PARENT = "72dc3d569eac9fb29de6e327ca79158b778f1ccd"
FAA_HEAD = "72dc3d569eac9fb29de6e327ca79158b778f1ccd"
FAA_RUN = 50656156317
SERVING = active_release.REGISTRY + "a78ad8b86faf6ccba330e7e8726e804374cd1b253d3ca6ea1bfc4c080b7d196e"


def reader_settings(env, scope):
    prefix = "/subscriptions/" + os.environ["AZURE_SUBSCRIPTION_ID"] + "/resourceGroups/" + RESOURCE_GROUP + "/providers/"
    ctx = dict(tag="feeds-50583079700",
               identity=prefix + "Microsoft.ManagedIdentity/userAssignedIdentities/" + APP + "-identity",
               environment=prefix + "Microsoft.App/managedEnvironments/" + APP + "-aca-env",
               url="https://management.azure.com" + prefix + "Microsoft.App/jobs/" + APP + "-feeds")
    scheduled = active_release.feeds
    assert_ok(active_release.BASE == reader.checks.SERVING and scheduled.CRON == "*/5 * * * *")
    expected = scheduled.job_settings(env, scope["SALUS_OBSERVATION_TENANT_ID"])
    # The approved reader verifies image, identity, environment, ownership, command and every job setting.
    prior = scheduled.IMAGE
    try:
        scheduled.IMAGE = SERVING
        job = scheduled.owned(ctx, expected)
    finally:
        scheduled.IMAGE = prior
    config = job["configuration"]
    assert_ok(job["provisioningState"] == "Succeeded" and config["triggerType"] == "Schedule"
          and config["scheduleTriggerConfig"] == scheduled.TRIGGER
          and config["replicaTimeout"] == 260 and config["replicaRetryLimit"] == 0)
    return fingerprint([config, job["template"]])


def boundaries():
    active_release.runtime("3.310")
    for path in ["/api/admin/discovery", "/api/admin/public-feeds",
                 "/api/salcapa/observation-alert", "/api/salcapa/observation-wait"]:
        active_release.get(path, 401)
    for operation in ("sync", "decide"):
        active_release.get("/api/admin/discovery/board-requests/" + operation, 405)


def inspect(app, owner, mode):
    # Reject absent or duplicate fields before comparing the exact original scope.
    clean = copy.deepcopy(app)
    box, = clean["properties"]["template"]["containers"]
    flag, = [r for r in box["env"] if r["name"] == FIELDS[0]]
    assert_ok(mode in ("read", "review") and flag == {"name": FIELDS[0], "value": mode})
    flag["value"] = "read"
    props = clean["properties"]
    assert_ok(clean["name"] == APP and box["image"] == SERVING)
    assert_ok(props["latestReadyRevisionName"] == props["latestRevisionName"] == owner)
    assert_ok(props["configuration"]["ingress"]["allowInsecure"] is False)
    env = {e["name"]: e.get("value") for e in box["env"]}
    assert_ok(len(env) == len(box["env"]) and env.get("SALUS_FEED_WORKER") == "1")
    settings, scope = application_settings(active_release.guarded(clean), SERVING)
    assigned = reader.expected_keys(scope)
    board = {e["name"]: e for e in box["env"] if e["name"].startswith(("SALUS_BOARD_", "SALUS_WIX_BOARD_"))}
    assert_ok(board == {k: {"name": k, "value": v} for k, v in assigned.items()})
    active_release.check_jobs()
    fourth = reader_settings(env, scope)
    return fingerprint([assigned, settings, scheduled_settings(scope, active_release.WORKER), fourth])


def verify(owner, mode, expected):
    for _ in range(25):
        current = read_azure("containerApps", APP)
        p = current["properties"]
        if p["provisioningState"] == "Succeeded" and p["latestReadyRevisionName"] == p["latestRevisionName"] == owner:
            assert_ok(inspect(current, owner, mode) == expected)
            boundaries()
            return
        time.sleep(5)
    raise ValueError("Review readiness unverified")


def update(suffix, mode):
    assert_ok(mode in ("review", "read"))
    reader.checks.feeds.command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP,
                               "--name", APP, "--revision-suffix", suffix, "--set-env-vars",
                               FIELDS[0] + "=" + mode, "--only-show-errors", "--output", "none", timeout=420)


def switch():
    assert_ok(READ_RUN and READ_HEAD and REVIEW_PARENT and FAA_RUN and FAA_HEAD)
    run = os.environ["GITHUB_RUN_ID"]
    assert_ok(os.environ["GITHUB_RUN_ATTEMPT"] == "1" and re.fullmatch("[1-9][0-9]{0,17}", run))
    assert_ok(os.environ["RESOURCE_GROUP"] == RESOURCE_GROUP and os.environ["AZURE_LOCATION"] == "southcentralus")
    assert_ok(os.environ["BOARD_EVENT_BEFORE"] == REVIEW_PARENT)
    path = "repos/Salus-Solutions-LLC/salus-thira-command/actions/runs/" + str(READ_RUN)
    meta = json.loads(reader.checks.feeds.command("gh", "api", path))
    assert_ok(meta["id"] == READ_RUN and meta["head_sha"] == READ_HEAD and meta["run_attempt"] == 1 and
              meta["event"] == "push" and meta["status"] == "completed" and meta["conclusion"] == "success" and
              meta["path"] == ".github/workflows/azure-board-queue-read.yml")
    path = "repos/Salus-Solutions-LLC/salus-thira-command/actions/runs/" + str(FAA_RUN)
    promotion = json.loads(reader.checks.feeds.command("gh", "api", path))
    assert_ok(promotion["id"] == FAA_RUN and promotion["head_sha"] == FAA_HEAD and promotion["run_attempt"] == 1
              and promotion["event"] == "push" and promotion["conclusion"] == "success" and promotion["status"] == "completed"
              and promotion["path"] == ".github/workflows/azure-application-deploy.yml")
    previous = APP + "--faa" + str(FAA_RUN)
    baseline = inspect(read_azure("containerApps", APP), previous, "read")
    boundaries()
    verify_prerequisites()
    suffix = "boardreview" + run
    owner = APP + "--" + suffix
    assert_ok(inspect(read_azure("containerApps", APP), previous, "read") == baseline)
    try:
        update(suffix, "review")
        verify(owner, "review", baseline)
    except Exception:
        current = read_azure("containerApps", APP)
        if current["properties"]["latestRevisionName"] == owner:
            assert_ok(inspect(current, owner, "review") == baseline)
            update(suffix + "off", "read")
            verify(owner + "off", "read", baseline)
            print("BOARD_REVIEW_REVERTED_TO_READ")
        raise
    print("BOARD_REVIEW_MODE_AND_UNCHANGED_SCOPE_VERIFIED")


def verify_prerequisites():
    from datetime import datetime, timezone
    checks = reader.checks
    account = checks.read("account", "show", "--query", "{id:id,tenantId:tenantId}")
    assert_ok(account["id"] == os.environ["AZURE_SUBSCRIPTION_ID"] and account["tenantId"] == os.environ["AZURE_TENANT_ID"])
    checks.database(checks.resource(checks.DATABASE), datetime.now(timezone.utc))
    checks.evidence()
    checks.monitoring()


if __name__ == "__main__":
    try:
        switch()
    except Exception:
        sys.exit("Review activation held. Reconcile the exact live state without a replay.")
