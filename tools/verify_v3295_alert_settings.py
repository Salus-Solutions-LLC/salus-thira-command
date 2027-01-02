"""Verify the live v3.292 settings and unchanged intake before and after the isolated alert deployment."""
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

APP = "salcapa-dev-b48224"
GROUP = "rg-salcapa-dev"
BASE = "143fa6f9c02b189e7af7249f5e43bac748134dc4"
SOURCE = "a756a7c2e9ef651a46d1ffb5483b232c24dcdb1e"
ROLLBACK = "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
IMAGE = "salcapadevb48224acr.azurecr.io/salcapa@sha256:e8bb3536d3086742fcc16d0fc482d053e4256966360ee62b6f2bb490bbd2d2ea"
ASSIGNMENT = "2aaf88fe045b95c3392ab704ede54bb7c372ccf644fe71a7ae0fa42f53d05445"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def az(*args):
    result = subprocess.run(["az", "containerapp", *args, "--resource-group", GROUP, "--only-show-errors",
                             "--output", "json"], timeout=75, capture_output=True, check=True)
    return json.loads(result.stdout)


def environment(container):
    values = container["env"]
    env = {i["name"]: i.get("value") for i in values}
    require(len(env) == len(values), "duplicate settings")
    return env


def check_access_controls(env):
    controls = {
        "SALUS_ENV": "dev", "SALUS_AUTH_MODE": "oidc", "SALUS_OIDC_AUTO_PROVISION": "0",
        "SALUS_OIDC_CLIENT_AUTH_METHOD": "managed_identity", "SALUS_DB_BACKEND": "postgres",
        "SALUS_POSTGRES_AUTH": "entra", "SALUS_WIX_LEVEL1A_TRANSFER_ENABLED": "1",
        "SALUS_PACKAGE_SCAN_MODE": "defender", "SALUS_PACKAGE_SCANNER_ACCEPTED": "1",
        "SALUS_SCAN_QUARANTINE_URL": "https://salcapadevb48224scan.blob.core.windows.net/",
        "SALUS_LEVEL1A_CHECKOUT_ENABLED": "0", "SALUS_CUSTOMER_OIDC_ENABLED": "0"
    }
    if os.environ.get("SOURCE_COMMIT") in (
            "86cf16ab179a3cb481e5ebfce6aecf8a251332f6",
            "a94c1126fd4f59e45355363156d2a6dbe704799d",
            "05fcc8cbc77842933b4a5a5b4ec7f3c77fe12a15",
            "0eca5abed3ec13da24afe01a8c2b759b7cedb407",
            "f1f10889671081ce8bd6f6f09975030179a343ef",
            "1077a56440ed6c4ef87dd9d6428c11c190ec0f90",
            "eec63297bc2f2f91668d1608cbd2cf98c0508a6d",
            "609f9b3849ef6223371f44e9a0c136f7a12a6ce6",
            "9c8fc9bc39201886711383ca99b8d201771be4e2",
            "bd41e13f2e03b73909737afe22146340ff9f1a09",
            "40d23f70ad0d86d4345a1a07b9bcc248e5aa8f9f",
            "f3d569e9736ba8f03cb1fd3e8bff0a0ff0daf5c0",
            "178a17488e326904530bfaefcbfcda4ebf70631d",
            "f1f8498e83f3087a6ea86bf21bb6dfc78cccba6e",
            "abb1129c48f22d018771bb44fc7d59f84a0ce62f"):
        import restricted_signin327 as restricted
        # Match the same pinned identity as the outer image gate. Never allow a general sign-in.
        controls.update(restricted.controls())
        require(all(env.get(k, "0") in ("", "0", "false") for k in restricted.CLOSED),
                "Commerce must remain closed")
    require(all(env.get(k) == v for k, v in controls.items()) and
            env.get("SALUS_LEVEL1A_PUBLIC_LIVE_ENABLED", "") in ("", "0"), "screened transfer or access")


def checked_application(app, image):
    props = app["properties"]
    cfg = props["configuration"]
    ingress = cfg["ingress"]
    template = copy.deepcopy(props["template"])
    container, = template["containers"]
    require(app["name"] == APP and container.pop("image") == image and
            props["latestRevisionName"] == props["latestReadyRevisionName"] and
            props["provisioningState"] == "Succeeded" and cfg["activeRevisionsMode"] == "Single",
            "active application revision")
    require(ingress["external"] and not ingress.get("allowInsecure") and
            any(d["name"] == "salcapa.salus.solutions" and d.get("certificateId")
                for d in ingress["customDomains"]) and not cfg.get("secrets") and
            template["scale"]["minReplicas"] == 0 and template["scale"]["maxReplicas"] == 1 and
            app["identity"]["type"] == "UserAssigned" and len(app["identity"]["userAssignedIdentities"]) == 1,
            "application controls")
    env = environment(container)
    enabled = {k: v for k, v in env.items() if k.startswith("SALUS_STAFF_") and v not in ("", "0")}
    require(enabled.pop("SALUS_STAFF_INTERNAL_ENABLED", "") == "1" and
            enabled.pop("SALUS_STAFF_CHAT_VAULT_ENABLED", "") == "1", "staff access")
    owner, = [k for k in enabled if k.startswith("SALUS_STAFF_CHAT_OWNER_")]
    require(re.fullmatch("[a-f0-9]{64}", enabled.pop(owner)), "owner setting")
    (key, value), = enabled.items()
    require(re.fullmatch(r"SALUS_STAFF_INTERNAL_[1-9][0-9]*_[1-9][0-9]*", key) and
            hashlib.sha256((key + "|" + value).encode("ascii")).hexdigest() == ASSIGNMENT,
            "prior staff assignment")
    tenant, reviewer = key.split("_")[-2:]
    scope = {"SALUS_OBSERVATION_TENANT_ID": tenant, "SALUS_OBSERVATION_REVIEWER_IDS": reviewer}
    require({k: v for k, v in env.items() if k.startswith(("SALUS_OBSERVATION_", "SALUS_WIX_OBSERVATION_"))}
            == scope, "reviewer restriction")
    check_access_controls(env)
    container["env"].sort(key=lambda entry: entry["name"])
    template.pop("revisionSuffix", None)
    return [app["identity"], props.get("managedEnvironmentId"), cfg, template], scope


def checked_job(job, suffix, cron, image, scope):
    props = job["properties"]
    config = props["configuration"]
    container, = props["template"]["containers"]
    require(job["name"] == APP + suffix and props["provisioningState"] == "Succeeded" and
            config["triggerType"] == "Schedule" and
            config["scheduleTriggerConfig"]["cronExpression"] == cron and container["image"] == image,
            "intake or scan job")
    if suffix == "-obs":
        env = environment(container)
        require(job["tags"]["salusRun"] == "obs-49968853276" and env.get("OBS_STAGE") == "scheduled" and
                env.get("SALUS_WIX_OBSERVATION_PULL") == "enabled" and
                all(env.get(k) == v for k, v in scope.items()), "collector scope")
    return [job["identity"], config, props["template"]]


def latest_success(entries, now):
    finished = [j["properties"] for j in entries if j["properties"]["status"] != "Running"]
    last = max(finished, key=lambda p: p["startTime"])
    age = now - datetime.fromisoformat(last["startTime"].replace("Z", "+00:00"))
    require(last["status"] == "Succeeded" and timedelta() <= age <= timedelta(minutes=35), "collector freshness")


def check_release(a):
    require(a["source_release"] == "release/v3.295" and a["source_commit"] == SOURCE and
            a["rollback_release"] == "release/v3.292" and a["rollback_commit"] == BASE and
            a["image_digest"] == IMAGE and
            re.fullmatch(r"salcapadevb48224acr\.azurecr\.io/salcapa@sha256:[0-9a-f]{64}", IMAGE) and
            a["previous_application_image_digest"] == a["previous_worker_image_digest"] ==
            a["rollback_image_digest"] == ROLLBACK, "release or rollback identity")


def observed_application(phase):
    # A healthy HTTP response can precede the new revision receiving traffic.
    # Retry only the read while rollback is converging, never a deployment or an email.
    for attempt in range(13):
        app = az("show", "-n", APP)
        props = app["properties"]
        if phase != "rollback":
            return app
        image = props["template"]["containers"][0]["image"]
        require(image in (IMAGE, ROLLBACK), "active application revision")
        if (image == ROLLBACK and props.get("latestRevisionName")
                and props["latestRevisionName"] == props.get("latestReadyRevisionName")
                and props.get("provisioningState") == "Succeeded"):
            return app
        require(props.get("provisioningState") not in ("Failed", "Canceled"), "active application revision")
        if attempt < 12:
            time.sleep(5)
    raise ValueError("active application revision")


def fingerprints(config):
    # Retain the original exact comparison of the whole record. Component checks
    # are additional diagnostics only. No values, field names or hashes in logs.
    def digest(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()
    identity, managed, cfg, template, collector, scanner = config
    container, = template["containers"]
    groups = {
        "complete": config,
        "app identity": [identity, managed],
        "routing": cfg.get("ingress"),
        "app policy": {k: v for k, v in cfg.items() if k != "ingress"},
        "app template": {k: v for k, v in template.items() if k != "containers"},
        "app container": {k: v for k, v in container.items() if k != "env"},
        "app settings": container["env"],
        "Wix intake": collector,
        "scanner": scanner,
    }
    return {key: digest(value) for key, value in groups.items()}


def compare_settings(baseline, current):
    if baseline != current:
        changed = [key for key in current if key != "complete" and current[key] != baseline.get(key)]
        print("Configuration change in " + (", ".join(changed) or "unclassified component") + ".")
        raise ValueError("configuration changed")


def main(phase):
    require(phase in ("preview", "verify", "rollback"), "invalid phase")
    require(os.environ["RESOURCE_GROUP"] == GROUP, "resource group")
    check_release(json.loads(Path("deploy/azure/activations/application-dev.json").read_text()))
    path = Path(os.environ["RUNNER_TEMP"]) / "salcapa-observation-configuration.sha256"
    app = observed_application(phase)
    config, scope = checked_application(app, IMAGE if phase == "verify" else ROLLBACK)
    for suffix, cron in (("-obs", "*/15 * * * *"), ("-scan-worker", "*/5 * * * *")):
        config.append(checked_job(az("job", "show", "-n", APP + suffix), suffix, cron, ROLLBACK, scope))
    fingerprint = fingerprints(config)
    if phase == "preview":
        latest_success(az("job", "execution", "list", "--name", APP + "-obs"), datetime.now(timezone.utc))
        from v3295_observation_preflight import check
        check(app, scope)
        require(az("show", "-n", APP)["properties"]["latestRevisionName"] ==
                app["properties"]["latestRevisionName"], "active application revision")
        require(checked_application(az("show", "-n", APP), ROLLBACK)[0] == config[0:-2],
                "configuration changed")
        with path.open("x", encoding="ascii") as handle:
            json.dump(fingerprint, handle, sort_keys=True)
    else:
        compare_settings(json.loads(path.read_text(encoding="ascii")), fingerprint)
    print("Alert-only " + phase + " verified. Staff, reviewer, intake, scanner and checkout controls preserved.")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Exception as exc:
        reason = exc.args[0] if type(exc) is ValueError and len(exc.args) == 1 and exc.args[0] in (
            "release or rollback identity", "application controls", "prior staff assignment", "staff access",
            "active application revision", "reviewer restriction", "screened transfer or access", "collector scope",
            "intake or scan job", "collector freshness", "configuration changed") else "closed"
        raise SystemExit("Observation deployment check stopped. " + reason) from None
