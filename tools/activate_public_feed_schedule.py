"""Activate one scheduled job for the frozen v3.307 public readers on Azure dev."""
import json
import os
from pathlib import Path
import re
import tempfile
import time

from verify_public_feed_switch import (
    APP, RESOURCE_GROUP, WORKER, FEED_KEYS, SOURCE, command, get, guarded, check_jobs,
    application_settings, scheduled_settings, read_azure, require, runtime, fingerprint,
)

IMAGE = "salcapadevb48224acr.azurecr.io/salcapa@sha256:70ff64c3a0523a22016be2cfe75a527d9f09e97b96643c5da09613a653bad859"
JOB = APP + "-feeds"
FLAG = "SALUS_FEED_WORKER"
CRON = "*/5 * * * *"
TRIGGER = dict(parallelism=1, replicaCompletionCount=1, cronExpression=CRON)
REGISTRY = IMAGE.split("/")[0]
# The web process only reports permission. Only the job invokes run_due.
TASK = """import os
import app
import salcapa_feeds as feeds
tid = int(os.environ['SALUS_FEED_TENANT'])
before = feeds.dashboard(app, tid)['rows']
if len(before) != 11 or not all(row['allowed'] for row in before):
    raise SystemExit('Unexpected public feed scope')
feeds.run_due(app, tid)
after = feeds.dashboard(app, tid)['rows']
changed = [r for r in after if r['revision'] > next(x['revision'] for x in before if x['key'] == r['key'])]
print('PUBLIC_FEED_RECEIPTS', len(changed), sum(r['status'] == 'Retrieved' for r in changed))
if any(r['status'] in ('Failed','Interrupted','Checking') for r in changed):
    raise SystemExit('Check public connection outcomes')
"""


def context():
    env = os.environ
    run = env["GITHUB_RUN_ID"]
    sub = env["AZURE_SUBSCRIPTION_ID"]
    require(env["GITHUB_RUN_ATTEMPT"] == "1" and re.fullmatch("[1-9][0-9]{1,17}", run)
            and env["GITHUB_REF"] == "refs/heads/development/salcapa-platform"
            and env["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP and re.fullmatch("[a-fA-F0-9-]{36}", sub)
            and command("az", "account", "show", "--query", "id", "-o", "tsv").decode().strip() == sub,
            "Unexpected target or replay.")
    activation = json.loads(Path("deploy/azure/activations/application-dev.json").read_bytes())
    require(activation["source_commit"] == SOURCE and activation["image_digest"] == IMAGE
            and activation["source_release"] == "release/v3.307", "Unexpected release.")
    prefix = f"/subscriptions/{sub}/resourceGroups/{RESOURCE_GROUP}/providers/"
    return dict(tag="feeds-" + run, suffix="auto" + run,
                identity=prefix + "Microsoft.ManagedIdentity/userAssignedIdentities/" + APP + "-identity",
                environment=prefix + "Microsoft.App/managedEnvironments/" + APP + "-aca-env",
                url="https://management.azure.com" + prefix + "Microsoft.App/jobs/" + JOB)


def job_settings(env, tenant):
    fixed = dict(SALUS_ENV="dev", SALUS_AUTH_MODE="oidc", SALUS_OIDC_CLIENT_AUTH_METHOD="managed_identity",
                 SALUS_DB_BACKEND="postgres", SALUS_POSTGRES_HOST=APP + "-pg.postgres.database.azure.com",
                 SALUS_POSTGRES_DATABASE="salcapa", SALUS_POSTGRES_USER=APP + "-identity",
                 SALUS_POSTGRES_SSLMODE="require", SALUS_PUBLIC_FEEDS=FEED_KEYS, SALUS_FEED_TENANT=tenant)
    require(all(env.get(k) == v for k, v in fixed.items()) and
            re.fullmatch("[a-fA-F0-9-]{36}", env["AZURE_CLIENT_ID"]) and
            env["SALUS_SECRET_BACKEND"] in ("azure", "azure_keyvault", "keyvault") and
            env["SALUS_KEY_VAULT_URL"].rstrip("/") == "https://" + APP + "-kv.vault.azure.net",
            "Unexpected data connection.")
    fixed.update({k: env[k] for k in ("AZURE_CLIENT_ID", "SALUS_KEY_VAULT_URL", "SALUS_SECRET_BACKEND")})
    return dict(fixed, SALUS_POSTGRES_AUTH="managed_identity", SALUS_SEED_DEMO="0", SALUS_FEED_WORKER="1")


def state(ctx, active):
    app = read_azure("containerApps", APP)
    props = app["properties"]
    identity, = app["identity"]["userAssignedIdentities"]
    require(identity.lower() == ctx["identity"].lower() and
            props["managedEnvironmentId"].lower() == ctx["environment"].lower() and
            app["location"].lower().replace(" ", "") == "southcentralus", "Target mismatch.")
    if active:
        require(props["latestRevisionName"] == APP + "--" + ctx["suffix"], "Another revision owns the app.")
    container, = props["template"]["containers"]
    flags = [e for e in container["env"] if e["name"] == FLAG]
    require(flags == ([dict(name=FLAG, value="1")] if active else []), "Unexpected worker permission.")
    container["env"] = [e for e in container["env"] if e["name"] != FLAG]
    settings, scope = application_settings(guarded(app, True), IMAGE)
    env = job_settings({e["name"]: e.get("value") for e in container["env"]}, scope["SALUS_OBSERVATION_TENANT_ID"])
    return fingerprint([settings, scheduled_settings(scope, WORKER)]), env


def spec(ctx, env):
    config = dict(triggerType="Schedule", scheduleTriggerConfig=TRIGGER, replicaTimeout=260,
                  replicaRetryLimit=0, registries=[dict(server=REGISTRY, identity=ctx["identity"])])
    container = dict(name="feeds", image=IMAGE, command=["python", "-c", TASK],
                     resources=dict(cpu=0.25, memory="0.5Gi"),
                     env=[dict(name=k, value=v) for k, v in env.items()])
    return dict(location="southcentralus", tags=dict(salusRun=ctx["tag"]),
                identity=dict(type="UserAssigned", userAssignedIdentities={ctx["identity"]: {}}),
                properties=dict(environmentId=ctx["environment"], configuration=config,
                                template=dict(containers=[container])))


def rest(ctx, suffix="", method="get", *opts):
    return command("az", "rest", "--method", method, "--url", ctx["url"] + suffix + "?api-version=2025-01-01",
                   "--only-show-errors", "-o", "json" if method == "get" else "none", *opts, timeout=120)


def owned(ctx, env):
    job = json.loads(rest(ctx))
    p = job["properties"]
    identity, = job["identity"]["userAssignedIdentities"]
    container, = p["template"]["containers"]
    require(job["name"] == JOB and job["tags"]["salusRun"] == ctx["tag"] and
            identity.lower() == ctx["identity"].lower() and p["environmentId"].lower() == ctx["environment"].lower()
            and container["image"] == IMAGE and container["command"] == ["python", "-c", TASK]
            and not container.get("args") and len(container["env"]) == len(env)
            and {e["name"]: e["value"] for e in container["env"]} == env, "Unexpected job owner or settings.")
    return p


def execution(ctx):
    rows = json.loads(rest(ctx, "/executions"))["value"]
    for row in rows:
        require(row["name"].startswith(JOB + "-"), "Unexpected execution.")
        status = row["properties"]["status"]
        require(status not in ("Failed", "Stopped", "Degraded"), "Failed scheduled run.")
        if status == "Succeeded":
            return row["name"]
    return None


def verify_schedule(ctx, env):
    for _ in range(65):
        time.sleep(10)
        p = owned(ctx, env)
        require(p["provisioningState"] not in ("Failed", "Canceled"), "Job provisioning failed.")
        if p["provisioningState"] != "Succeeded":
            continue
        config = p["configuration"]
        require(config["triggerType"] == "Schedule" and config["scheduleTriggerConfig"] == TRIGGER
                and config["replicaTimeout"] == 260 and config["replicaRetryLimit"] == 0,
                "Trigger mismatch.")
        name = execution(ctx)
        if name:
            print("FIRST_SCHEDULED_EXECUTION", name, flush=True)
            return
    raise ValueError("Scheduled execution overdue.")


def switch(ctx, active):
    option = ["--set-env-vars", FLAG + "=1"] if active else ["--remove-env-vars", FLAG]
    command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP, "--name", APP,
            "--revision-suffix", ctx["suffix"] + ("" if active else "off"), *option,
            "--only-show-errors", "--output", "none", timeout=420)


def ready(ctx, expected, active):
    for _ in range(30):
        p = read_azure("containerApps", APP)["properties"]
        if p["provisioningState"] == "Succeeded" and p["latestReadyRevisionName"] == p["latestRevisionName"]:
            require(state(ctx, active) == expected, "Existing settings changed.")
            runtime("3.307")
            get("/api/admin/public-feeds", 401)
            return
        time.sleep(5)
    raise ValueError("Readiness timeout.")


def activate():
    ctx = context()
    runtime("3.307")
    expected = state(ctx, False)
    env = expected[1]
    check_jobs()
    attempted = False
    with tempfile.TemporaryDirectory() as folder:
        body = Path(folder) / "job.json"
        body.write_text(json.dumps(spec(ctx, env)), encoding="utf-8")
        try:
            rest(ctx, "", "put", "--body", "@" + str(body), "--headers",
                 "Content-Type=application/json", "If-None-Match=*")
            verify_schedule(ctx, env)
            require(state(ctx, False) == expected, "Application drift.")
            attempted = True
            switch(ctx, True)
            ready(ctx, expected, True)
            owned(ctx, env)
            print("SCHEDULE_AND_APP_VERIFIED")
        except Exception:
            # Never delete or overwrite another run's job or application revision.
            owned(ctx, env)
            rest(ctx, "", "delete")
            for _ in range(30):
                time.sleep(5)
                names = json.loads(command("az", "containerapp", "job", "list", "-g", RESOURCE_GROUP,
                                           "--query", "[].name", "-o", "json"))
                if JOB not in names:
                    break
            require(JOB not in names, "Review job cleanup.")
            if attempted:
                p = read_azure("containerApps", APP)["properties"]
                if p["latestRevisionName"] == APP + "--" + ctx["suffix"]:
                    require(p["template"]["containers"][0]["image"] == IMAGE, "Recovery image changed.")
                    switch(ctx, False)
            ready(ctx, expected, False)
            print("SCHEDULE_RECOVERY_VERIFIED")
            raise


if __name__ == "__main__":
    try:
        activate()
    except Exception as exc:
        # Do not disclose command arguments, tenant bindings or provider responses.
        import traceback
        print("Schedule held", type(exc).__name__, [f.lineno for f in traceback.extract_tb(exc.__traceback__)
                                                   if f.filename == __file__])
        raise SystemExit(1) from None
