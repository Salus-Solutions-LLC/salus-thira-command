"""One-time linkage of the already approved public request to the same reviewer."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.request import HTTPRedirectHandler, Request, build_opener

import board_readiness_3308 as recovery
import verify_owner_flywheel336 as owner
import verify_reason_switch as release

ORIGIN = "https://www.salus.solutions"
SLUG = "discovery-library-all-topics"
PIN = "3bbc912f8223aec4b8cf383beeb18711969004b76db3c6bc17eb4477fd7e0165"
FLAG = "SALUS_LIBRARY_SHARED_GROUP_ID"
SOURCE = "f3d569e9736ba8f03cb1fd3e8bff0a0ff0daf5c0"
PREVIOUS = release.APP + "--requests34053170160976"
APPROVED_IMAGE = "sha256:2d83f69671cf3535280e8a8ad8d04745807a847e10dfda836b0f0950f613b992"


def require(ok):
    if not ok:
        raise ValueError("Shared review on hold")


def checked_id(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", value))
    require(sha256(value.encode("ascii")).hexdigest() == PIN)
    return value


def reject_duplicates(entries):
    result = dict(entries)
    require(len(entries) == len(result))
    return result


def public_identifier(page):
    """Read the shared request's public description only. Never accept a new group."""
    require(len(page) <= 7_000_000)
    decoder = json.JSONDecoder(object_pairs_hook=reject_duplicates)
    matches = set()
    for hit in re.finditer(r'"group"\s*:\s*(?=\{)', page):
        record, _ = decoder.raw_decode(page, hit.end())
        if record.get("slug") != SLUG:
            continue
        require(record.get("privacyStatus") == "PRIVATE")
        require(record.get("accessRestriction", {}).get("type") == "ADMIN_APPROVAL")
        matches.add(checked_id(record.get("id")))
    require(len(matches) == 1)
    return matches.pop()


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("Unexpected request page")


def match_request():
    url = ORIGIN + "/group/" + SLUG + "/about"
    req = Request(url, headers={"Accept": "text/html", "Accept-Encoding": "identity"})
    with build_opener(NoRedirect).open(req, timeout=30) as result:
        require(result.status == 200 and result.url == url and result.headers.get_content_type() == "text/html")
        key = public_identifier(result.read(7_000_001).decode("utf-8"))
    boards = json.loads(Path("frozen-release/discovery_boards.json").read_bytes(), object_pairs_hook=reject_duplicates)
    require(boards and "all-topics" not in boards and len(boards) == len(set(boards.values())))
    require(key not in boards.values())
    return key

def flags(items, pair, request_id, linked):
    # No other reviewer, account, secret reference, organization or board is in scope.
    checked_id(request_id)
    wanted = owner.settings(items, *pair)
    fields = {r["name"]: r.get("value") for r in items}
    require(len(items) == len(fields))
    current = {k: v for k, v in fields.items() if k.startswith("SALUS_FLY_")}
    require(current == wanted and len(wanted) == 3)
    scope = [fields.get("SALUS_BOARD_" + k, "") for k in ("TENANT_ID", "REVIEWER_ID")]
    require(all(re.fullmatch("[1-9][0-9]{0,14}", part) for part in scope))
    require(set(wanted) == {"SALUS_FLY_" + "_".join(scope) + "_" + org for org in owner.ORGS})
    require(fields.get("SALUS_BOARD_MODE") == "review")
    require("SALUS_WIX_BOARD_KEY" not in fields and "SALUS_WIX_BOARD_KEY_KEYVAULT_NAME" not in fields)
    actual = [r for r in items if r["name"] == FLAG]
    require(actual == ([{"name": FLAG, "value": request_id}] if linked else []))
    return [r for r in items if r["name"] != FLAG]


def inspect(app, revision, request_id, linked, ready=True):
    state = deepcopy(app)
    p = state["properties"]
    require(state["name"] == release.APP and p["latestRevisionName"] == revision)
    require(p["configuration"]["activeRevisionsMode"] == "Single")
    traffic, = p["configuration"]["ingress"]["traffic"]
    require(traffic.get("latestRevision") is True and traffic.get("weight") == 100)
    if ready:
        require(p["latestReadyRevisionName"] == revision and p["provisioningState"] == "Succeeded")
    template = p["template"]
    container, = template["containers"]
    require(container["image"] == release.IMAGE and container["image"].endswith("@" + APPROVED_IMAGE))
    require(template["scale"].get("minReplicas") == 0 and template["scale"].get("maxReplicas") == 1)
    require(container["resources"]["cpu"] == 0.25 and container["resources"]["memory"] == "0.5Gi")
    container["env"] = flags(container["env"], owner.anchor(), request_id, linked)
    return release.controls(state, revision, release.IMAGE), state


def operational_state(app, revision, request_id, linked):
    baseline, clean = inspect(app, revision, request_id, linked)
    return baseline, release.snapshot(clean, revision, release.IMAGE)


def current():
    return release.read_azure("containerApps", release.APP)


def change(suffix, request_id, enable):
    checked_id(request_id)
    require(re.fullmatch("topic340[1-9][0-9]{0,17}" + ("" if enable else "off"), suffix))
    flags = ["--set-env-vars", FLAG + "=" + request_id] if enable else ["--remove-env-vars", FLAG]
    owner.command("az", "containerapp", "update", "-g", release.RESOURCE_GROUP, "-n", release.APP,
                  "--revision-suffix", suffix, *flags, "--only-show-errors", "--output", "none")


def confirm(suffix, request_id, linked, baseline):
    expected = release.APP + "--" + suffix
    for _ in range(42):
        app = current()
        p = app["properties"]
        require(p.get("provisioningState") not in {"Canceled", "Failed"})
        if p["latestRevisionName"] == p["latestReadyRevisionName"] == expected and p.get("provisioningState") == "Succeeded":
            require(operational_state(app, expected, request_id, linked) == baseline)
            release.public_checks(True)
            require(inspect(current(), expected, request_id, linked)[0] == baseline[0])
            return
        time.sleep(5)
    raise ValueError("Revision not yet confirmed")

BASE = "e378fc793f4c166d485d8b4847009908b723e530"
BRANCH = "development/salcapa-platform"
PREREQUISITES = (
    (50652160834, "8e2961991baa52fee39c7f7ee9416747195f77fe", "azure-board-journal-v3309"),
    (50654731109, "2fc4b8aa0465ddaa2549788e19275af96b53a4c3", "azure-board-queue-read"),
    (50657304701, "59599a11ea71517f8b33ed2fa01e989726386c9e", "azure-board-review"),
    (53170160976, "e378fc793f4c166d485d8b4847009908b723e530", "azure-application-deploy"),
)


def restore_point():
    now = datetime.now(timezone.utc)
    recovery.database(recovery.resource(recovery.DATABASE), now)
    url = "https://management.azure.com/subscriptions/" + os.environ["AZURE_SUBSCRIPTION_ID"] + "/resourceGroups/"
    url += release.RESOURCE_GROUP + "/providers/" + recovery.DATABASE + "/backups?api-version=2024-08-01"
    backups = recovery.read("rest", "--method", "get", "--url", url)
    require(not backups.get("nextLink"))
    dates = [datetime.fromisoformat(row["properties"]["completedTime"].replace("Z", "+00:00"))
             for row in backups["value"] if row["properties"].get("backupType") == "Full"
             and row["properties"].get("completedTime")
             and row["properties"].get("status", "Completed") == "Completed"]
    require(bool(dates) and now - timedelta(hours=25) <= max(dates) <= now)


def approved_branch():
    prefix = "repos/Salus-Solutions-LLC/salus-thira-command/"
    latest = json.loads(owner.command("gh", "api", prefix + "git/ref/heads/" + BRANCH))
    require(latest["object"]["sha"] == os.environ["GITHUB_SHA"])
    frozen = json.loads(owner.command("gh", "api", prefix + "git/ref/heads/release/v3.340"))
    require(frozen["object"]["sha"] == SOURCE)


def evidence():
    require(release.REQUEST_SWITCH and release.MENU_SWITCH and release.SOURCE == SOURCE)
    require(owner.command("git", "-C", "frozen-release", "rev-parse", "HEAD") == SOURCE)
    record = json.loads(Path("deploy/azure/activations/application-dev.json").read_bytes())
    require(record["source_commit"] == SOURCE and record["image_digest"] == release.IMAGE)
    require(record["source_release"] == "release/v3.340")
    for n, sha, name in PREREQUISITES:
        run = json.loads(owner.command("gh", "api",
                         "repos/Salus-Solutions-LLC/salus-thira-command/actions/runs/" + str(n)))
        require(run["id"] == n and run["head_sha"] == sha and run["run_attempt"] == 1)
        require(run["head_branch"] == BRANCH and run["event"] == "push")
        require(run["path"] == ".github/workflows/" + name + ".yml")
        require(run["status"] == "completed" and run["conclusion"] == "success")
    restore_point()
    recovery.evidence()
    recovery.monitoring()


def release_window():
    # A bounded, single-use change. Refresh the operator's cost and restore review if it expires.
    now = datetime.now(timezone.utc)
    require(datetime(2027, 1, 1, 14, tzinfo=timezone.utc) <= now < datetime(2027, 1, 1, 22, tzinfo=timezone.utc))
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    ctx = os.environ
    require(event["before"] == BASE and event["after"] == ctx["GITHUB_SHA"])
    require(owner.command("git", "rev-parse", "HEAD^1") == BASE)
    require(owner.command("git", "rev-parse", "HEAD") == ctx["GITHUB_SHA"])
    require(ctx["GITHUB_REF"] == "refs/heads/" + BRANCH and ctx["GITHUB_RUN_ATTEMPT"] == "1")
    require(ctx["GITHUB_REPOSITORY"] == "Salus-Solutions-LLC/salus-thira-command")
    require(re.fullmatch(r"[1-9][0-9]{0,17}", ctx["GITHUB_RUN_ID"]))
    require(ctx["AZURE_RESOURCE_GROUP"] == release.RESOURCE_GROUP and ctx["AZURE_TENANT_ID"] == owner.anchor()[0])
    require(json.loads(owner.command("az", "account", "show", "--query", "[id,tenantId]", "-o", "json"))
            == [ctx["AZURE_SUBSCRIPTION_ID"], ctx["AZURE_TENANT_ID"]])
    return "topic340" + ctx["GITHUB_RUN_ID"]


def revert_owned(suffix, request_id, baseline):
    # Do not repeat an ambiguous activation or overwrite another operator's revision.
    expected = release.APP + "--" + suffix
    for _ in range(12):
        app = current()
        if app["properties"]["latestRevisionName"] != PREVIOUS:
            require(inspect(app, expected, request_id, True, ready=False)[0] == baseline[0])
            change(suffix + "off", request_id, False)
            confirm(suffix + "off", request_id, False, baseline)
            print("TOPIC_LINK_REVERTED", flush=True)
            return
        require(inspect(app, PREVIOUS, request_id, False, ready=False)[0] == baseline[0])
        time.sleep(5)
    print("TOPIC_LINK_REQUIRES_READBACK", flush=True)


def main():
    suffix = release_window()
    approved_branch()
    evidence()
    request_id = match_request()
    baseline = operational_state(current(), PREVIOUS, request_id, False)
    release.public_checks(True)
    require(match_request() == request_id)
    require(release_window() == suffix)
    approved_branch()
    require(inspect(current(), PREVIOUS, request_id, False)[0] == baseline[0])
    print("TOPIC_LINK_BASELINE_VERIFIED", flush=True)
    try:
        change(suffix, request_id, True)
        confirm(suffix, request_id, True, baseline)
        require(match_request() == request_id)
    except Exception:
        revert_owned(suffix, request_id, baseline)
        raise
    print("TOPIC_LINK_AND_PRIOR_CONTROLS_VERIFIED", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        import traceback
        print("TOPIC_LINK_HELD", type(error).__name__, [f.lineno for f in traceback.extract_tb(error.__traceback__)])
        sys.exit(1)
