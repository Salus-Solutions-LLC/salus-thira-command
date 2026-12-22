"""Enable the assigned Discovery board reader after the verified database update."""
import copy
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

import board_readiness_3308 as checks
from verify_discovery_promotion_settings import (
    APP, RESOURCE_GROUP, application_settings, fingerprint, read_azure, scheduled_settings,
)

# Require the successful, single-use journal workflow and its exact source.
JOURNAL_RUN = 50652160834
JOURNAL_HEAD = "8e2961991baa52fee39c7f7ee9416747195f77fe"
READ_PARENT = "0305122276cf966d62346c13b80a837c1c584737"
PREVIOUS = APP + "--contacts50646991582"
RESTORED = APP + "--faa50653203696off"
ROLLBACK_HEAD = "0305122276cf966d62346c13b80a837c1c584737"
FIELDS = ("SALUS_BOARD_MODE", "SALUS_BOARD_TENANT_ID", "SALUS_BOARD_REVIEWER_ID")


def assert_ok(ok):
    if not ok:
        raise ValueError("Board read access held")


def expected_keys(scope):
    # The existing staff binding is verified by application_settings.
    # Adopt it only after the approved account has been independently confirmed.
    tenant = scope["SALUS_OBSERVATION_TENANT_ID"]
    reviewer = scope["SALUS_OBSERVATION_REVIEWER_IDS"]
    assert_ok(all(isinstance(v, str) and re.fullmatch("[1-9][0-9]{0,14}", v) for v in (tenant, reviewer)))
    return dict(zip(FIELDS, ("read", tenant, reviewer)))


def inspect(app, owner, active):
    cleaned = copy.deepcopy(app)
    props = cleaned["properties"]
    c, = props["template"]["containers"]
    assert_ok(cleaned["name"] == APP and c["image"] == checks.SERVING)
    assert_ok(props["latestReadyRevisionName"] == props["latestRevisionName"] == owner)
    assert_ok(props["configuration"]["ingress"]["allowInsecure"] is False)
    names = [e["name"] for e in c["env"]]
    assert_ok(len(names) == len(set(names)))
    board = {e["name"]: e for e in c["env"] if e["name"].startswith(("SALUS_BOARD_", "SALUS_WIX_BOARD_"))}
    c["env"] = [e for e in c["env"] if e["name"] not in board]
    env = {e["name"]: e.get("value") for e in c["env"]}
    settings, scope = application_settings(checks.feeds.guarded(cleaned), checks.SERVING)
    desired = expected_keys(scope)
    assert_ok(board == ({k: {"name": k, "value": v} for k, v in desired.items()} if active else {}))
    assert_ok(env.get("SALUS_FEED_WORKER") == "1")
    checks.feeds.check_jobs()
    fourth = checks.verify_schedule(env, scope)
    return fingerprint([settings, scheduled_settings(scope, checks.feeds.WORKER), fourth]), desired


def boundaries():
    checks.feeds.runtime("3.309")
    for path in ["/api/admin/discovery", "/api/admin/public-feeds",
                 "/api/salcapa/observation-alert", "/api/salcapa/observation-wait"]:
        checks.feeds.get(path, 401)
    for operation in ("sync", "decide"):
        checks.feeds.get("/api/admin/discovery/board-requests/" + operation, 405)


def converge(owner, active, expected):
    for _ in range(25):
        app = read_azure("containerApps", APP)
        p = app["properties"]
        if p["provisioningState"] == "Succeeded" and p["latestReadyRevisionName"] == p["latestRevisionName"] == owner:
            assert_ok(inspect(app, owner, active) == expected)
            boundaries()
            return
        time.sleep(5)
    raise ValueError("Readiness unverified")


def update(suffix, desired):
    opts = (["--set-env-vars", *(k + "=" + desired[k] for k in FIELDS)] if desired
            else ["--remove-env-vars", *FIELDS])
    checks.feeds.command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP,
                         "--name", APP, "--revision-suffix", suffix, *opts,
                         "--only-show-errors", "--output", "none", timeout=420)


def verify_recovery():
    # Both allowed owners require the same v3.309 image and the same four jobs.
    # The failed successor must have completed its original rollback step.
    endpoint = "repos/Salus-Solutions-LLC/salus-thira-command/actions/jobs/156299259522"
    job = json.loads(checks.feeds.command("gh", "api", endpoint))
    assert_ok(job["id"] == 156299259522 and job["run_id"] == 50653203696
              and job["head_sha"] == ROLLBACK_HEAD and job["run_attempt"] == 1
              and job["name"] == "deploy" and job["status"] == "completed" and job["conclusion"] == "failure")
    prior, = [s for s in job["steps"] if s["name"] == "Restore accepted rollback release if promotion verification fails"]
    assert_ok(prior["conclusion"] == "success")
    account = checks.read("account", "show", "--query", "{id:id,tenantId:tenantId}")
    assert_ok(account["id"] == os.environ["AZURE_SUBSCRIPTION_ID"] and account["tenantId"] == os.environ["AZURE_TENANT_ID"])
    for image in (checks.SERVING, checks.BOARD, checks.feeds.BASE):
        digest = image.split("@")[1]
        assert_ok(checks.read("acr", "manifest", "show-metadata", "--registry", "salcapadevb48224acr",
                              "--name", "salcapa@" + digest, "--query", "digest") == digest)
    checks.database(checks.resource(checks.DATABASE), datetime.now(timezone.utc))
    checks.evidence()
    checks.monitoring()


def switch():
    assert_ok(JOURNAL_RUN and JOURNAL_HEAD and READ_PARENT)
    run = os.environ["GITHUB_RUN_ID"]
    assert_ok(os.environ["GITHUB_RUN_ATTEMPT"] == "1" and re.fullmatch("[1-9][0-9]{0,17}", run))
    assert_ok(os.environ["RESOURCE_GROUP"] == RESOURCE_GROUP and os.environ["AZURE_LOCATION"] == "southcentralus")
    assert_ok(os.environ["BOARD_EVENT_BEFORE"] == READ_PARENT)
    meta = json.loads(checks.feeds.command("gh", "api", "repos/Salus-Solutions-LLC/salus-thira-command/actions/runs/" + str(JOURNAL_RUN)))
    assert_ok(meta["id"] == JOURNAL_RUN and meta["head_sha"] == JOURNAL_HEAD and meta["run_attempt"] == 1 and
              meta["event"] == "push" and meta["status"] == "completed" and meta["conclusion"] == "success" and
              meta["path"] == ".github/workflows/azure-board-journal-v3309.yml")
    verify_recovery()
    app = read_azure("containerApps", APP)
    previous = app["properties"]["latestReadyRevisionName"]
    assert_ok(previous in (PREVIOUS, RESTORED))
    baseline = inspect(app, previous, False)
    suffix = "boardread" + run
    owner = APP + "--" + suffix
    boundaries()
    assert_ok(inspect(read_azure("containerApps", APP), previous, False) == baseline)
    try:
        update(suffix, baseline[1])
        converge(owner, True, baseline)
    except Exception:
        current = read_azure("containerApps", APP)
        if current["properties"]["latestRevisionName"] == owner:
            # Roll back only our exact three settings and never another operator's changes.
            assert_ok(inspect(current, owner, True) == baseline)
            update(suffix + "off", None)
            converge(owner + "off", False, baseline)
            print("BOARD_READ_REVERTED")
        raise
    print("BOARD_READ_CONFIGURATION_ONLY_VERIFIED")


if __name__ == "__main__":
    try:
        switch()
    except Exception:
        sys.exit("Read mode held. Check exact live state before any further action.")
