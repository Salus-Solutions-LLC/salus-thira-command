"""Promote only the existing public feed job. No new job, schedule or execution."""
import copy
import json
import os
import time

import verify_reason_switch as web

analyst = web.practice.access.analyst
schedule = analyst.scheduled
BASE = "002f20b08b233c0a57619e5889b78b1d9eed69d3"
OWNER = web.APP + "--location32652125838430"
OLD = analyst.ACTIVE_FEED_IMAGE
NEW = web.IMAGE


def require(condition):
    if not condition:
        raise ValueError("Public feed promotion held")


def lineage():
    env = os.environ
    require(web.LOCATION_SWITCH and web.MARK == "location326" and OLD != NEW)
    require(env["GITHUB_RUN_ATTEMPT"] == "1" and env["GITHUB_EVENT_NAME"] == "push"
            and env["GITHUB_REF"] == "refs/heads/development/salcapa-platform"
            and env["BEFORE"] == BASE and env["AZURE_RESOURCE_GROUP"] == web.RESOURCE_GROUP)
    command = web.previous.command
    require(command("az", "account", "show", "--query", "id", "-o", "tsv").decode().strip()
            == env["AZURE_SUBSCRIPTION_ID"])
    web.prior_evidence()
    web.review.verify_prerequisites()
    require(command("git", "-C", "frozen-release", "rev-parse", "HEAD").decode().strip() == web.SOURCE)
    web.public_checks(True)
    repo = "repos/Salus-Solutions-LLC/salus-thira-command/"
    run = json.loads(command("gh", "api", repo + "actions/runs/52125838430"))
    require(run["conclusion"] == "success" and run["head_sha"] == BASE and run["run_attempt"] == 1
            and run["path"] == ".github/workflows/azure-application-deploy.yml")
    branch = json.loads(command("gh", "api", repo + "git/ref/heads/development/salcapa-platform"))
    require(branch["object"]["sha"] == env["GITHUB_SHA"])


def job():
    return json.loads(schedule.rest(analyst.job_context()))


def invariant(record, image):
    props = record["properties"]
    require(record["name"] == schedule.JOB and props["provisioningState"] == "Succeeded")
    template = copy.deepcopy(props["template"])
    box, = template["containers"]
    require(box.pop("image") == image and box["command"] == ["python", "-c", analyst.TASK])
    require(not template.get("initContainers") and not box.get("args"))
    return web.fingerprint([record["identity"], record["tags"], props["environmentId"],
                            props["configuration"], template])


def inspect(image):
    app = web.read_azure("containerApps", web.APP)
    require(app["properties"]["latestReadyRevisionName"] == OWNER)
    before = job()
    key = invariant(before, image)
    previous = analyst.ACTIVE_FEED_IMAGE
    try:
        analyst.ACTIVE_FEED_IMAGE = image
        baseline = web.snapshot(app, OWNER, NEW)
    finally:
        analyst.ACTIVE_FEED_IMAGE = previous
    require(invariant(job(), image) == key)
    return (key, baseline), before


def replacement(record, current, target, key):
    require((current, target) in ((OLD, NEW), (NEW, OLD)) and invariant(record, current) == key)
    template = copy.deepcopy(record["properties"]["template"])
    template["containers"][0]["image"] = target
    return {"properties": {"template": template}}


def change(current, target, baseline):
    check, record = inspect(current)
    require(check == baseline)
    payload = replacement(record, current, target, baseline[0])
    schedule.rest(analyst.job_context(), "", "patch", "--headers", "Content-Type=application/json",
                  "--body", json.dumps(payload))
    for _ in range(24):
        props = job()["properties"]
        require(props["provisioningState"] not in ("Failed", "Canceled"))
        if (props["provisioningState"] == "Succeeded"
                and props["template"]["containers"][0]["image"] == target):
            require(inspect(target)[0] == baseline)
            return
        time.sleep(5)
    raise ValueError("Worker readiness timeout")


def executions():
    rows = json.loads(schedule.rest(analyst.job_context(), "/executions"))["value"]
    require(rows and all(row["name"].startswith(schedule.JOB + "-") for row in rows))
    return {row["name"]: row["properties"]["status"] for row in rows}


def main():
    lineage()
    baseline, _ = inspect(OLD)
    changed = False
    try:
        change(OLD, NEW, baseline)
        changed = True
        seen = executions()
        for _ in range(65):
            time.sleep(10)
            fresh = [status for name, status in executions().items() if name not in seen]
            require(all(v in ("Succeeded", "Running", "Processing", "Pending") for v in fresh))
            if "Succeeded" in fresh:
                require(inspect(NEW)[0] == baseline)
                print("Scheduled execution passed. Verify live public point persistence separately.")
                return
        raise ValueError("No new successful execution")
    except Exception:
        # Never overwrite an ambiguous update or another operator's settings.
        if changed or job()["properties"]["template"]["containers"][0]["image"] == NEW:
            change(NEW, OLD, baseline)
            print("Prior collector restored and verified.")
        raise


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Collector held. Reconcile live state without retrying.") from None
