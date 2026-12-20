"""Read-only preflight on the current v3.309 application. Never restore, switch, or query members."""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import verify_contact_image_switch as feeds
import activate_public_feed_schedule as scheduled
from verify_discovery_promotion_settings import (
    APP, RESOURCE_GROUP, application_settings, fingerprint, read_azure, scheduled_settings,
)

SERVING = feeds.REGISTRY + "a1eb60b353aecd0b455cb1a60c42c87f1cf4d27fdc29f88318d686ba93a4824d"
BOARD = feeds.REGISTRY + "eae0df7792a4a33fb7437e2bf2916527fc49cd31ccd356f83f1dcdeb17091919"
STORAGE = "Microsoft.Storage/storageAccounts/salcapadevb48224storage"
LOGS = "Microsoft.OperationalInsights/workspaces/salcapa-dev-b48224-logs"
DATABASE = "Microsoft.DBforPostgreSQL/flexibleServers/" + APP + "-pg"
RESOURCES = {
    DATABASE: "2024-08-01",
    STORAGE: "2023-05-01",
    STORAGE + "/blobServices/default": "2023-05-01",
    STORAGE + "/blobServices/default/containers/evidence": "2023-05-01",
    LOGS: "2023-09-01",
    "Microsoft.Insights/components/" + APP + "-appinsights": "2020-02-02",
    "Microsoft.Consumption/budgets/" + APP + "-monthly-budget": "2023-11-01",
}


def check(ok):
    if not ok:
        raise ValueError("Hold")


def read(*args):
    return json.loads(subprocess.run(["az", *args, "--only-show-errors", "--output", "json"],
                                    check=True, capture_output=True, timeout=60).stdout)


def resource(name):
    sub = os.environ["AZURE_SUBSCRIPTION_ID"]
    check(name in RESOURCES and re.fullmatch(r"[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}", sub))
    rid = f"/subscriptions/{sub}/resourceGroups/{RESOURCE_GROUP}/providers/{name}"
    data = read("rest", "--method", "get", "--url",
                "https://management.azure.com" + rid + "?api-version=" + RESOURCES[name])
    check(data["id"].lower() == rid.lower())
    return data


def database(data, now):
    p = data["properties"]
    b = p["backup"]
    check(p["state"] == "Ready" and p["version"] == "16" and b["backupRetentionDays"] == 14)
    check(b["geoRedundantBackup"] == "Disabled" and p["network"]["publicNetworkAccess"] == "Disabled")
    check(p["authConfig"]["activeDirectoryAuth"] == "Enabled" and p["authConfig"]["passwordAuth"] == "Disabled")
    start = datetime.fromisoformat(b["earliestRestoreDate"].replace("Z", "+00:00"))
    check(start.tzinfo is not None and start <= now - timedelta(minutes=15))
    return start.astimezone(timezone.utc).isoformat()


def evidence():
    account = resource(STORAGE)
    p = account["properties"]
    check(account["sku"]["name"] == "Standard_LRS" and p["defaultToOAuthAuthentication"] is True
          and p["allowSharedKeyAccess"] is False and p["allowBlobPublicAccess"] is False
          and p["minimumTlsVersion"] == "TLS1_2" and p["supportsHttpsTrafficOnly"] is True)
    service = resource(STORAGE + "/blobServices/default")["properties"]
    check(service["isVersioningEnabled"] is True)
    for k in ("deleteRetentionPolicy", "containerDeleteRetentionPolicy"):
        check(service[k]["enabled"] is True and service[k]["days"] == 14)
    check(resource(STORAGE + "/blobServices/default/containers/evidence")["properties"]["publicAccess"] == "None")


def verified_alert_amount():
    # Reuse the same read-only, scanner-aware SAL-D093 control as the deployment workflow.
    value = subprocess.run(
        ["bash", "tools/azure_operational_budget.sh", RESOURCE_GROUP, "dev", "b48224", "existing"],
        check=True, capture_output=True, timeout=150,
    ).stdout.strip()
    check(value in (b"25", b"75"))
    return int(value)


def one(mapping, key):
    matches = [k for k in mapping if k.casefold() == key.casefold()]
    check(len(matches) == 1 and matches[0] in (key, key[:1].lower() + key[1:]))
    return mapping[matches[0]]


def monitoring():
    logs = resource(LOGS)
    print("BOARD_WORKSPACE_READ")
    p = logs["properties"]
    check(p["retentionInDays"] == 30 and p["workspaceCapping"]["dailyQuotaGb"] == 0.1
          and p["provisioningState"] == "Succeeded")
    print("BOARD_WORKSPACE_VERIFIED")
    a = resource("Microsoft.Insights/components/" + APP + "-appinsights")["properties"]
    print("BOARD_INSIGHTS_READ")
    check(one(a, "RetentionInDays") == 30 and one(a, "SamplingPercentage") == 5)
    print("BOARD_INSIGHTS_RETENTION_AND_SAMPLE_VERIFIED")
    check(one(a, "WorkspaceResourceId").lower() == logs["id"].lower())
    print("BOARD_INSIGHTS_TARGET_VERIFIED")
    b = resource("Microsoft.Consumption/budgets/" + APP + "-monthly-budget")["properties"]
    print("BOARD_BUDGET_READ")
    check(b["timeGrain"] == "Monthly" and b["amount"] in (25, 75))
    print("BOARD_BUDGET_PERIOD_VERIFIED")
    check(b["amount"] == verified_alert_amount())
    print("BOARD_SCANNER_BUDGET_PAIR_VERIFIED")
    for k, threshold, purpose in (("Actual80Percent", 80, "Actual"), ("Forecast100Percent", 100, "Forecasted"),
                                  ("Actual100Percent", 100, "Actual")):
        rule = one(b["notifications"], k)
        check(rule["enabled"] is True and rule["threshold"] == threshold and rule["thresholdType"] == purpose
              and rule["operator"] == "GreaterThanOrEqualTo")
        print("BOARD_NOTIFICATION_VERIFIED", k)


def verify_schedule(env, scope):
    prefix = "/subscriptions/" + os.environ["AZURE_SUBSCRIPTION_ID"] + "/resourceGroups/" + RESOURCE_GROUP + "/providers/"
    ctx = dict(tag="feeds-50583079700",
               identity=prefix + "Microsoft.ManagedIdentity/userAssignedIdentities/" + APP + "-identity",
               environment=prefix + "Microsoft.App/managedEnvironments/" + APP + "-aca-env",
               url="https://management.azure.com" + prefix + "Microsoft.App/jobs/" + APP + "-feeds")
    check(feeds.BASE == scheduled.IMAGE and scheduled.CRON == "*/5 * * * *")
    expected = scheduled.job_settings(env, scope["SALUS_OBSERVATION_TENANT_ID"])
    # The approved reader verifies image, identity, environment, ownership, command and every job setting.
    job = scheduled.owned(ctx, expected)
    config = job["configuration"]
    check(job["provisioningState"] == "Succeeded" and config["triggerType"] == "Schedule"
          and config["scheduleTriggerConfig"] == scheduled.TRIGGER
          and config["replicaTimeout"] == 260 and config["replicaRetryLimit"] == 0)
    return fingerprint([config, job["template"]])


def serving():
    app = read_azure("containerApps", APP)
    props = app["properties"]
    container, = props["template"]["containers"]
    check(not any(x["name"].startswith(("SALUS_BOARD_", "SALUS_WIX_BOARD_")) for x in container["env"]))
    check(props["configuration"]["ingress"]["allowInsecure"] is False)
    check(props["latestReadyRevisionName"] == APP + "--contacts50646991582")
    flag = [x for x in container["env"] if x["name"] == scheduled.FLAG]
    check(flag == [{"name": "SALUS_FEED_WORKER", "value": "1"}])
    settings, scope = application_settings(feeds.guarded(app), SERVING)
    feeds.check_jobs()
    fourth = verify_schedule({e["name"]: e.get("value") for e in container["env"]}, scope)
    feeds.runtime("3.309")
    return fingerprint([props["latestReadyRevisionName"], settings, scheduled_settings(scope, feeds.WORKER), fourth])


def main():
    check(os.environ["GITHUB_RUN_ATTEMPT"] == "1" and os.environ["RESOURCE_GROUP"] == RESOURCE_GROUP
          and os.environ["AZURE_LOCATION"] == "southcentralus")
    account = read("account", "show", "--query", "{id:id,tenantId:tenantId}")
    check(account["id"] == os.environ["AZURE_SUBSCRIPTION_ID"] and account["tenantId"] == os.environ["AZURE_TENANT_ID"])
    for image in (SERVING, BOARD, feeds.BASE):
        digest = image.split("@")[1]
        check(read("acr", "manifest", "show-metadata", "--registry", "salcapadevb48224acr",
                   "--name", "salcapa@" + digest, "--query", "digest") == digest)
    before = serving()
    start = database(resource(DATABASE), datetime.now(timezone.utc))
    print("BOARD_READINESS_RESTORE_WINDOW_START", start)
    evidence()
    print("BOARD_READINESS_RETENTION_VERIFIED")
    try:
        monitoring()
        print("BOARD_READINESS_MONITORING_VERIFIED")
    finally:
        check(serving() == before)
        print("BOARD_UNCHANGED_APPLICATION_AND_FOUR_SCHEDULES")
    print("BOARD_READINESS_BASELINE_AND_SCHEDULES_VERIFIED_NO_RESTORE")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit("Board recovery readiness not established. No restore or deployment attempted.")
