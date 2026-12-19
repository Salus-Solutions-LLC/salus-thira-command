"""Verify the exact isolated v3.299 recovery record before application activation."""

import json
import os
from pathlib import Path
import re
import subprocess


REPOSITORY = "Salus-Solutions-LLC/salus-thira-command"
SOURCE = "9c88557e53660856383cb032a2e581dcffd53397"
IMAGE = (
    "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
    "2e79de20cf9ba12aa1f280fafdc7efe8e0a5ed6c1795daa6d30c3bc653413c14"
)
# The independent acceptance digest must be bound before activation.
RECOVERY_MERGE = "a342a42c964029e8bbff7074c4501f545ee953df"
RECOVERY_RUN = 50502518221
REVIEW_RECORD_SHA256 = "90700a5f8d6364ca65e496c6deb207ceb610aeb8725cbf817983e5fc0b45114a"
MARKERS = (
    "DISCOVERY_EXISTING_RECEIPT_PREFLIGHT_PASSED",
    "DISCOVERY_SOURCE_PROVIDER_READBACK_PASSED",
    "DISCOVERY_EXACT_ISOLATED_RESTORE_SCOPE_PASSED",
    "DISCOVERY_EXACT_ISOLATED_EXECUTION_SUCCEEDED",
    "DISCOVERY_TEMPORARY_RESOURCES_REMOVED",
    "DISCOVERY_EXACT_ISOLATED_RECEIPT_VERIFIED",
    "DISCOVERY_FINAL_LIVE_CONFIGURATION_READBACK_PASSED",
)
FINGERPRINTS = (
    "DISCOVERY_SCOPED_LIVE_BEFORE_SHA256",
    "DISCOVERY_SCOPED_LIVE_PRECREATE_SHA256",
    "DISCOVERY_SCOPED_LIVE_AFTER_CLEANUP_SHA256",
    "DISCOVERY_SCOPED_LIVE_FINAL_SHA256",
)


def actions(endpoint):
    return subprocess.run(
        ["gh", "api", f"repos/{REPOSITORY}/actions/{endpoint}"],
        capture_output=True, check=True, timeout=30,
    ).stdout


def verify(receipt):
    fields = {
        "schema_version", "candidate_source", "candidate_image", "recovery_merge",
        "recovery_run", "recovery_attempt", "technical_result", "cleanup", "review",
        "review_record_sha256",
    }
    if (
        set(receipt) != fields
        or type(receipt["schema_version"]) is not int or receipt["schema_version"] != 1
        or receipt["candidate_source"] != SOURCE or receipt["candidate_image"] != IMAGE
        or type(receipt["recovery_run"]) is not int or receipt["recovery_run"] != RECOVERY_RUN
        or type(receipt["recovery_attempt"]) is not int or receipt["recovery_attempt"] != 1
        or receipt["recovery_merge"] != RECOVERY_MERGE
        or not re.fullmatch(r"[a-f0-9]{40}", receipt["recovery_merge"])
        or receipt["technical_result"] != "passed" or receipt["cleanup"] != "verified"
        or receipt["review"] != "independently_accepted"
        or receipt["review_record_sha256"] != REVIEW_RECORD_SHA256
        or not re.fullmatch(r"[a-f0-9]{64}", receipt["review_record_sha256"])
    ):
        raise ValueError("The exact v3.299 recovery and independent review receipt is required.")

    run_id = receipt["recovery_run"]
    run = json.loads(actions(f"runs/{run_id}"))
    if (
        run["head_sha"] != receipt["recovery_merge"] or run["status"] != "completed"
        or run["conclusion"] != "success" or run["event"] != "push"
        or run["head_branch"] != "development/salcapa-platform" or run["run_attempt"] != 1
        or run["path"].split("@", 1)[0] != ".github/workflows/azure-discovery-copy-recovery.yml"
    ):
        raise ValueError("The governed GitHub recovery run did not match the receipt.")
    jobs = json.loads(actions(f"runs/{run_id}/attempts/1/jobs"))["jobs"]
    acceptance = [job for job in jobs if job["name"] == "accept"]
    if len(acceptance) != 1 or acceptance[0]["conclusion"] != "success":
        raise ValueError("The exact isolated acceptance job is required.")
    log = actions(f"jobs/{acceptance[0]['id']}/logs").decode()
    allowed = "|".join(map(re.escape, MARKERS))
    rendered = tuple(re.findall(rf"(?m)^\d{{4}}-\d\d-\d\dT\S+Z ({allowed})\s*$", log))
    if rendered != MARKERS:
        raise ValueError("The isolated execution, cleanup and final readbacks were not verified.")
    fingerprint_names = "|".join(map(re.escape, FINGERPRINTS))
    fingerprints = re.findall(
        rf"(?m)^\d{{4}}-\d\d-\d\dT\S+Z ({fingerprint_names})=([a-f0-9]{{64}})\s*$",
        log,
    )
    if (
        tuple(name for name, _ in fingerprints) != FINGERPRINTS
        or len({value for _, value in fingerprints}) != 1
    ):
        raise ValueError("The four governed live configuration readbacks did not match.")


def main():
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise ValueError("The recovery verifier is outside the governed repository.")
    receipt = json.loads(Path("deploy/azure/recovery-evidence/v3299-accepted.json").read_text(encoding="utf-8"))
    verify(receipt)
    print("DISCOVERY_V3299_RECOVERY_AND_CLEANUP_ACCEPTANCE_BOUND")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError):
        raise SystemExit("The protected recovery evidence check failed.") from None
