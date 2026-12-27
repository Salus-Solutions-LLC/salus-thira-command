"""Activate only the previously approved single customer sign-in on the pinned web image."""
import json
import os
import pathlib
import re
import subprocess
import time
import urllib.request

PILOT = ".github/workflows/azure-v3271-paid-buyer-intake-pilot.yml"
IMAGE = "salcapadevb48224acr.azurecr.io/salcapa@sha256:af2d6c540c72cc0dceb8386dc9eb3fe451ddf3578ba526154ab0e345a9cf1728"
TARGET = ["-g", "rg-salcapa-dev", "-n", "salcapa-dev-b48224"]
ORIGIN = "https://salcapa.salus.solutions"
SWITCH = "SALUS_CUSTOMER_OIDC_ENABLED"
EMAIL = "SALUS_LEVEL1A_PILOT_EMAIL"
OBJECT = "SALUS_LEVEL1A_PILOT_OBJECT_ID"
CLOSED = ["SALUS_LEVEL1A_" + x + "_ENABLED" for x in ("CHECKOUT", "ORDER_DRAFT", "INTAKE", "UPLOAD", "PUBLIC_LIVE")]


def require(value, msg):
    if not value:
        raise RuntimeError(msg)


def read(*args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=60)
    require(result.returncode == 0, "Protected read failed")
    return result.stdout.strip()


def controls():
    require(read("git", "hash-object", PILOT) == "3afe81b8ef7d4088e3ab71cce08c4c823ad34893", "Anchor changed")
    text = pathlib.Path(PILOT).read_text(encoding="utf-8")
    def only(key, sep, pattern):
        hits = re.findall(r"(?m)^\s*" + key + sep + "(" + pattern + r")\s", text)
        require(len(hits) == 1, "Ambiguous approval reference")
        return hits[0]
    uid = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
    account = json.loads(read("az", "account", "show", "-o", "json"))
    for key, field in (("EXPECTED_TENANT", "tenantId"), ("EXPECTED_SUBSCRIPTION", "id")):
        require(account[field] == only(key, ": ", uid), "Wrong Azure scope")
    return {SWITCH: "1", EMAIL: only(EMAIL, "=", r"[\w.+-]+@[\w.-]+"), OBJECT: only(OBJECT, "=", uid)}


def state():
    app = json.loads(read("az", "containerapp", "show", *TARGET, "--only-show-errors", "-o", "json"))
    return app["properties"]


def check(p, expected, expected_image=IMAGE):
    t = p["template"]
    require(p["configuration"]["activeRevisionsMode"].lower() == "single", "Unexpected traffic mode")
    require(t["scale"]["minReplicas"] == 0 and t["scale"]["maxReplicas"] == 1, "Scaling changed")
    c, = t["containers"]
    require(c["image"] == expected_image, "Web image changed")
    env = {x["name"]: x for x in c["env"]}
    require(len(env) == len(c["env"]), "Duplicate setting")
    def val(k):
        return env[k].get("value") if k in env else ""
    require(val("SALUS_AUTH_MODE") == "oidc", "Staff authentication changed")
    require(all(val(k) in ("0", "", "false") for k in CLOSED), "Commerce must stay closed")
    require(all(val(k) == v for k, v in expected.items()), "Single account boundary mismatch")
    require(val("SALUS_CUSTOMER_OIDC_REDIRECT_URI") == ORIGIN + "/api/auth/customer/callback", "Redirect changed")
    return {k: v for k, v in env.items() if k not in expected}


def preflight():
    for attempt in range(3):
        try:
            live(False, timeout=60)
            return
        except OSError:
            if attempt == 2:
                raise
            time.sleep(5)


def live(active, timeout=15):
    for path in ("/health/ready", "/api/system/mode"):
        with urllib.request.urlopen(ORIGIN + path, timeout=timeout) as r:
            require(r.geturl() == ORIGIN + path, "Unexpected redirect")
            data = json.load(r)
        if path.endswith("ready"):
            require(data["ready"] is True, "Not ready")
        else:
            require(data["version"] == "3.327" and data["auth_mode"] == "oidc" and data["oidc_configured"] is True, "Staff contract")
            require(data["customer_signin_available"] is active and data["level1a_purchase_available"] is False and data["restore_enabled"] is False, "Access contract")


def change(settings):
    result = subprocess.run(["az", "containerapp", "update", *TARGET, "--only-show-errors", "-o", "none",
                             "--set-env-vars", *(k + "=" + v for k, v in settings.items())],
                            capture_output=True, timeout=300)
    require(result.returncode == 0, "Configuration update failed")


def verify(expected, untouched, active):
    for _ in range(16):
        p = state()
        require(check(p, expected) == untouched, "Unrelated settings changed")
        if p.get("latestReadyRevisionName") and p["latestReadyRevisionName"] == p["latestRevisionName"]:
            try:
                live(active)
                return
            except (RuntimeError, OSError):
                pass
        time.sleep(5)
    raise RuntimeError("Revision did not become ready")


def main():
    require(os.environ.get("GITHUB_RUN_ATTEMPT") == "1", "No replay")
    require(os.environ.get("GITHUB_REF") == "refs/heads/development/salcapa-platform", "Wrong branch")
    require(read("git", "ls-remote", "origin", os.environ["GITHUB_REF"]).split()[0] == os.environ["GITHUB_SHA"], "Stale trigger")
    enabled = controls()
    closed = {SWITCH: "0", EMAIL: "", OBJECT: ""}
    original = state()
    require(original.get("latestReadyRevisionName") and original["latestReadyRevisionName"] == original["latestRevisionName"], "Busy")
    untouched = check(original, closed)
    preflight()
    current = state()
    require(current["latestRevisionName"] == original["latestRevisionName"] and
            current["latestReadyRevisionName"] == original["latestRevisionName"] and
            check(current, closed) == untouched, "Configuration changed during readiness check")
    print("Pinned web release and closed controls confirmed", flush=True)
    try:
        change(enabled)
        verify(enabled, untouched, True)
    except Exception:
        print("Restoring closed sign-in", flush=True)
        require(state()["template"]["containers"][0]["image"] == IMAGE, "Concurrent release")
        change(closed)
        verify(closed, untouched, False)
        print("Closed sign-in verified")
        raise
    print("Restricted sign-in configuration verified. Staff controls preserved. Checkout closed.")


if __name__ == "__main__":
    main()
