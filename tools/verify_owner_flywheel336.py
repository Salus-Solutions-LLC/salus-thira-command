"""Governed, configuration-only activation for the pre-verified internal account."""
from copy import deepcopy
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

import verify_reason_switch as release

PRIOR = release.APP + "--library33652664041051"
PILOT = ".github/workflows/azure-v3280-level1a-staff-report-pilot.yml"
PILOT_BLOB = "586cd482bd7e73ccec47fd48a98debcaf942a93e"
ORGS = ("SALUS", "HFTP", "INFRAGARD")


def require(ok):
    if not ok:
        raise ValueError("Owner activation held.")


def command(*args):
    return subprocess.run(args, capture_output=True, check=True, timeout=420).stdout.decode().strip()


def anchor():
    require(command("git", "hash-object", PILOT) == PILOT_BLOB)
    text = Path(PILOT).read_text(encoding="utf-8")
    def read(key):
        value, = re.findall(r"^      " + key + r": ([a-f0-9-]{36})$", text, re.M)
        return value
    require(read("STAFF_OBJECT_ID") != read("BUYER_OBJECT_ID"))
    return read("EXPECTED_TENANT"), read("STAFF_OBJECT_ID")


def digest(value):
    return sha256(value.encode("ascii")).hexdigest()


def settings(items, tenant, staff):
    env = {row["name"]: row.get("value") for row in items}
    require(len(items) == len(env) and env.get("SALUS_OIDC_TENANT_ID") == tenant)
    require(env.get("SALUS_OIDC_PROVIDER_NAME") == "entra" and env.get("SALUS_AUTH_MODE") == "oidc")
    require(env.get("SALUS_STAFF_INTERNAL_ENABLED") == env.get("SALUS_DISCOVERY_CAMPAIGN_ENABLED") == "1")
    require(env.get("SALUS_STAFF_ASSISTANT_ENABLED", "0") in ("0", ""))
    require(not any(name.startswith("SALUS_STAFF_INTERNAL_AI_") for name in env))
    match, = filter(None, (re.fullmatch(r"SALUS_STAFF_INTERNAL_([1-9]\d*)_([1-9]\d*)", n) for n in env))
    tid, uid = match.groups()
    issuer = "https://login.microsoftonline.com/" + tenant + "/v2.0"
    pin = digest("|".join(("salus-internal-v1", tid, uid, digest(issuer), digest(staff))))
    require(hmac.compare_digest(pin, env[match[0]]))
    return {f"SALUS_FLY_{tid}_{uid}_{org}": "owner" for org in ORGS}


def inspect(app, expected_revision, active, ready=True):
    app = deepcopy(app)
    props = app["properties"]
    require(props["latestRevisionName"] == expected_revision)
    require(props["configuration"]["activeRevisionsMode"] == "Single")
    if ready:
        require(props["latestReadyRevisionName"] == expected_revision and props["provisioningState"] == "Succeeded")
    box, = props["template"]["containers"]
    require(box["image"] == release.IMAGE)
    wanted = settings(box["env"], *anchor())
    flags = {v["name"]:v.get("value") for v in box["env"] if v["name"].startswith("SALUS_FLY_")}
    require(flags == (wanted if active else {}))
    box["env"] = [v for v in box["env"] if v["name"] not in wanted]
    return release.snapshot(app, expected_revision, release.IMAGE), wanted


def current():
    return release.read_azure("containerApps", release.APP)


def change(suffix, wanted, active):
    args = (["--set-env-vars"] + [k+"="+v for k,v in wanted.items()] if active
            else ["--remove-env-vars"] + list(wanted))
    command("az", "containerapp", "update", "-g", release.RESOURCE_GROUP, "-n", release.APP,
            "--revision-suffix", suffix, *args, "--only-show-errors", "--output", "none")


def confirm(suffix, baseline, active):
    revision = release.APP + "--" + suffix
    for _ in range(30):
        app = current()
        p = app["properties"]
        require(p["provisioningState"] not in ("Failed", "Canceled"))
        if p["latestRevisionName"] == p["latestReadyRevisionName"] == revision and p["provisioningState"] == "Succeeded":
            require(inspect(app, revision, active) == baseline)
            release.public_checks(True)
            return
        time.sleep(5)
    raise ValueError("Revision not confirmed.")


def main():
    env = os.environ
    require(release.LIBRARY_SWITCH and env["GITHUB_RUN_ATTEMPT"] == "1")
    require(re.fullmatch("[1-9][0-9]{0,17}", env["GITHUB_RUN_ID"]))
    require(env["GITHUB_REF"] == "refs/heads/development/salcapa-platform")
    require(env["AZURE_RESOURCE_GROUP"] == release.RESOURCE_GROUP and env["AZURE_TENANT_ID"] == anchor()[0])
    require(json.loads(command("az", "account", "show", "--query", "[id,tenantId]", "-o", "json"))
            == [env["AZURE_SUBSCRIPTION_ID"], env["AZURE_TENANT_ID"]])
    record = json.loads(Path("deploy/azure/activations/application-dev.json").read_bytes())
    require(record["source_commit"] == release.SOURCE and record["image_digest"] == release.IMAGE)
    require(command("git", "-C", "frozen-release", "rev-parse", "HEAD") == release.SOURCE)
    suffix = "fw336" + env["GITHUB_RUN_ID"]
    baseline = inspect(current(), PRIOR, False)
    release.public_checks(True)
    require(inspect(current(), PRIOR, False) == baseline)
    print("OWNER_BASELINE_VERIFIED", flush=True)
    try:
        change(suffix, baseline[1], True)
        confirm(suffix, baseline, True)
    except Exception:
        for _ in range(12):
            state = current()
            if state["properties"]["latestRevisionName"] != PRIOR:
                require(inspect(state, release.APP + "--" + suffix, True, False) == baseline)
                change(suffix + "off", baseline[1], False)
                confirm(suffix + "off", baseline, False)
                print("OWNER_ROLLBACK_VERIFIED")
                break
            time.sleep(5)
        raise
    print("OWNER_SETTINGS_AND_EXISTING_CONTROLS_VERIFIED")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        import traceback
        print("OWNER_HELD", type(exc).__name__, [x.lineno for x in traceback.extract_tb(exc.__traceback__)])
        sys.exit(1)
