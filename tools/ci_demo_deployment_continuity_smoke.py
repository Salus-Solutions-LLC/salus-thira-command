#!/usr/bin/env python3
"""Deterministic checks for the governed Azure demonstration continuity record."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "demo-deployment-continuity.md"
BUILD_RECORD = ROOT / "docs" / "build-continuity.md"

REQUIRED_KEYS = {
    "schema_version",
    "record_kind",
    "last_verified_at",
    "environment",
    "deployed_release",
    "deployed_commit",
    "image_digest",
    "deployed_at",
    "deployment_workflow_run",
    "deployment_acceptance",
    "current_stable_release",
    "current_stable_commit",
    "promotion_candidate",
    "promotion_candidate_image_commit",
    "promotion_candidate_image_digest",
    "promotion_candidate_image_reference",
    "promotion_candidate_image_published_at",
    "promotion_candidate_image_workflow_run",
    "promotion_candidate_image_acceptance",
    "promotion_readiness",
    "fictional_member_seed_state",
    "critical_journey_acceptance",
    "rollback_baseline",
    "genuine_blocker",
}

DATE_TIME = re.compile(
    r"\d{2} (January|February|March|April|May|June|July|August|September|October|November|December) "
    r"\d{4} \d{2}:\d{2} (CST|CDT)"
)


def front_matter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path.name} must begin with front matter"
    _, raw, _ = text.split("---", 2)
    values: dict[str, str] = {}
    for line in raw.strip().splitlines():
        key, separator, value = line.partition(":")
        assert separator and key.strip() and value.strip(), f"invalid field: {line!r}"
        assert key.strip() not in values, f"duplicate field: {key.strip()}"
        values[key.strip()] = value.strip()
    return values


def version(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"v(\d+)\.(\d+)", value)
    assert match, f"invalid release version: {value}"
    return int(match.group(1)), int(match.group(2))


def main() -> None:
    values = front_matter(RECORD)
    build = front_matter(BUILD_RECORD)

    assert set(values) == REQUIRED_KEYS, (REQUIRED_KEYS - set(values), set(values) - REQUIRED_KEYS)
    assert values["schema_version"] == "1"
    assert values["record_kind"] == "salcapa_demo_deployment_continuity"
    assert values["environment"] == "azure_development_demonstration"
    assert DATE_TIME.fullmatch(values["last_verified_at"])
    assert DATE_TIME.fullmatch(values["deployed_at"])
    assert re.fullmatch(r"[0-9a-f]{40}", values["deployed_commit"])
    assert re.fullmatch(r"[0-9a-f]{40}", values["current_stable_commit"])
    assert re.fullmatch(r"[0-9a-f]{40}", values["promotion_candidate_image_commit"])
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", values["image_digest"])
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", values["promotion_candidate_image_digest"])
    assert values["promotion_candidate_image_reference"].endswith(
        "@" + values["promotion_candidate_image_digest"]
    )
    if values["promotion_candidate"] == "v3.278":
        assert values["promotion_candidate_image_commit"] == "4a0d3aafb3f387cac43585a4cfafb66df871a713"
        assert values["promotion_candidate_image_digest"] == "sha256:442a334c274d6ca945039d224ec26a3abec1bc98688f87f008569fdc0c03fce0"
        assert values["promotion_candidate_image_workflow_run"] == "46578965551"
        if values["deployed_release"] == "v3.278":
            assert values["deployed_commit"] == values["current_stable_commit"] == values["promotion_candidate_image_commit"]
            assert values["image_digest"] == values["promotion_candidate_image_digest"]
            assert values["deployment_workflow_run"] == "46682668808"
    assert values["deployment_workflow_run"].isdigit()
    assert values["promotion_candidate_image_workflow_run"].isdigit()
    assert DATE_TIME.fullmatch(values["promotion_candidate_image_published_at"])
    assert values["promotion_candidate_image_acceptance"] in {
        "immutable_image_published_not_deployed",
        "immutable_image_deployed_awaiting_live_acceptance",
        "immutable_image_deployed_and_accepted",
    }
    assert values["deployment_acceptance"] in {
        "live_runtime_readiness_accepted",
        "full_demonstration_acceptance",
    }
    assert values["promotion_readiness"] in {"not_ready", "preflight_ready", "deployed_awaiting_live_acceptance", "accepted"}
    assert values["fictional_member_seed_state"] in {
        "not_verified",
        "foundation_verified_not_deployed",
        "cross_functional_records_verified_not_deployed",
        "role_preflight_verified_not_deployed",
        "migration_recovery_rehearsal_verified_not_deployed",
        "candidate_image_boundary_verified_not_deployed",
        "v310_publication_contract_verified_not_deployed",
        "v310_image_published_not_deployed",
        "v311_image_published_not_deployed",
        "v312_image_published_not_deployed",
        "v313_image_published_not_deployed",
        "v313_deployed_awaiting_live_acceptance",
        "v312_deployed_awaiting_live_acceptance",
        "v3278_deployed_awaiting_live_acceptance",
        "v311_live_copy_migration_accepted_not_deployed",
        "verified",
    }
    assert values["critical_journey_acceptance"] in {"not_verified", "verified"}

    comparison_release = build["current_frozen_release"]
    if values["promotion_candidate"] == "v3.305" and comparison_release == "v3.302":
        assert build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert build["candidate_release"] == "v3.302"
        activations = ROOT / "deploy/azure/activations"
        previous = json.loads((activations / "image-v3304-dev.json").read_text(encoding="utf-8"))
        frozen_app = json.loads((activations / "image-v3305-dev.json").read_text(encoding="utf-8"))
        assert previous["operation"] == frozen_app["operation"] == "publish_image"
        assert previous["target_environment"] == frozen_app["target_environment"] == "dev"
        assert previous["source_release"] == "release/v3.304"
        assert previous["source_commit"] == "55a46960f972a058be4390fa045298a4f310530e"
        previous_digest = "sha256:aac826b7884769523e52cd90312e428a6d2365112e95d60413e5a1817072c6c2"
        assert frozen_app["source_release"] == "release/v3.305"
        assert frozen_app["source_commit"] == values["promotion_candidate_image_commit"] == "0a434ac2ed389cdf1a00fd5faec67f619efa6f7e"
        assert values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:ee66238433d96a2d2d1eb377ac383ce7521e9bca2866cf6632fd47c95b7ef8d8"
        assert values["promotion_candidate_image_workflow_run"] == "50541258106"
        assert values["deployed_release"] == values["current_stable_release"] == values["rollback_baseline"]
        assert values["deployed_commit"] == values["current_stable_commit"]
        if values["deployed_release"] == "v3.305":
            # The activation describes the original switch. Its v3.304 fallback
            # expired on verification. Future recovery must protect campaign notes.
            publication = json.loads((activations / "image-dev.json").read_text(encoding="utf-8"))
            assert publication["operation"] == "publish_image"
            assert publication["target_environment"] == "dev"
            assert publication["source_release"] == "release/" + build["current_frozen_release"]
            assert publication["source_commit"] == build["current_frozen_commit"]
            application = json.loads((activations / "application-dev.json").read_text(encoding="utf-8"))
            assert application["operation"] == "deploy_application"
            assert application["target_environment"] == "dev"
            assert application["activation_key"] == "salcapa-v3.305-application-0a434ac2"
            assert application["source_release"] == frozen_app["source_release"]
            assert application["source_commit"] == values["deployed_commit"] == frozen_app["source_commit"]
            assert application["image_digest"] == values["promotion_candidate_image_reference"]
            assert application["rollback_release"] == previous["source_release"]
            assert application["rollback_commit"] == previous["source_commit"]
            prior_image = "salcapadevb48224acr.azurecr.io/salcapa@" + previous_digest
            assert application["previous_application_image_digest"] == application["rollback_image_digest"] == prior_image
            assert application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
            assert values["image_digest"] == values["promotion_candidate_image_digest"]
            assert values["deployment_workflow_run"] == "50553338450"
            assert values["deployed_at"] == "19 December 2026 17:25 CST"
            assert values["deployment_acceptance"] == "live_runtime_readiness_accepted"
            assert values["promotion_readiness"] == "deployed_awaiting_live_acceptance"
            assert values["genuine_blocker"] == "v3305_signed_in_acceptance_pending"
        else:
            assert values["deployed_release"] == "v3.304"
            assert values["deployed_commit"] == previous["source_commit"]
            assert values["image_digest"] == previous_digest
            assert values["deployment_workflow_run"] == "50522365273"
        comparison_release = frozen_app["source_release"].split("/", 1)[1]
    if values["promotion_candidate"] == "v3.341" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "53170160976"
        assert values["promotion_candidate_image_workflow_run"] == "53198785495"
        assert values["genuine_blocker"] == "v3341_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.340"
        assert values["current_stable_commit"] == "f3d569e9736ba8f03cb1fd3e8bff0a0ff0daf5c0"
        comparison_release = "v3.341"
    if values["promotion_candidate"] == "v3.342" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "53209389739"
        assert values["promotion_candidate_image_workflow_run"] == "53215968665"
        assert values["genuine_blocker"] == "v3342_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.341"
        assert values["current_stable_commit"] == "178a17488e326904530bfaefcbfcda4ebf70631d"
        comparison_release = "v3.342"
    if values["promotion_candidate"] == "v3.343" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "53218920609"
        assert values["promotion_candidate_image_workflow_run"] == "53325789297"
        assert values["genuine_blocker"] == "v3343_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.342"
        assert values["current_stable_commit"] == "f1f8498e83f3087a6ea86bf21bb6dfc78cccba6e"
        comparison_release = "v3.343"
    if values["promotion_candidate"] == "v3.340" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "53117675469"
        assert values["promotion_candidate_image_workflow_run"] == "53165926149"
        assert values["genuine_blocker"] == "v3340_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.339"
        assert values["current_stable_commit"] == "40d23f70ad0d86d4345a1a07b9bcc248e5aa8f9f"
        comparison_release = "v3.340"
    if values["promotion_candidate"] == "v3.339" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "53105710149"
        assert values["promotion_candidate_image_workflow_run"] == "53115483334"
        assert values["genuine_blocker"] == "v3339_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.338"
        assert values["current_stable_commit"] == "bd41e13f2e03b73909737afe22146340ff9f1a09"
        comparison_release = "v3.339"
    if values["promotion_candidate"] == "v3.338" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52877267790"
        assert values["promotion_candidate_image_workflow_run"] == "53103622774"
        assert values["genuine_blocker"] == "v3338_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.337"
        assert values["current_stable_commit"] == "9c8fc9bc39201886711383ca99b8d201771be4e2"
        comparison_release = "v3.338"
    if values["promotion_candidate"] == "v3.337" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52664041051"
        assert values["promotion_candidate_image_workflow_run"] == "52874119396"
        assert values["genuine_blocker"] == "v3337_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.336"
        assert values["current_stable_commit"] == "609f9b3849ef6223371f44e9a0c136f7a12a6ce6"
        comparison_release = "v3.337"
    if values["promotion_candidate"] == "v3.336" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52651563355"
        assert values["promotion_candidate_image_workflow_run"] == "52661965224"
        assert values["genuine_blocker"] == "v3336_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.335"
        assert values["current_stable_commit"] == "eec63297bc2f2f91668d1608cbd2cf98c0508a6d"
        comparison_release = "v3.336"
    if values["promotion_candidate"] == "v3.335" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52537747560"
        assert values["promotion_candidate_image_workflow_run"] == "52578984821"
        assert values["genuine_blocker"] == "v3335_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.334"
        assert values["current_stable_commit"] == "1077a56440ed6c4ef87dd9d6428c11c190ec0f90"
        comparison_release = "v3.335"
    if values["promotion_candidate"] == "v3.334" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52447530419"
        assert values["promotion_candidate_image_workflow_run"] == "52529833952"
        assert values["genuine_blocker"] == "v3334_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.333"
        assert values["current_stable_commit"] == "f1f10889671081ce8bd6f6f09975030179a343ef"
        comparison_release = "v3.334"
    if values["promotion_candidate"] == "v3.333" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52378697860"
        assert values["promotion_candidate_image_workflow_run"] == "52444799026"
        assert values["genuine_blocker"] == "v3333_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.332"
        assert values["current_stable_commit"] == "0eca5abed3ec13da24afe01a8c2b759b7cedb407"
        comparison_release = "v3.333"
    if values["promotion_candidate"] == "v3.332" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52335268365"
        assert values["promotion_candidate_image_workflow_run"] == "52374915146"
        assert values["genuine_blocker"] == "v3332_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.331"
        assert values["current_stable_commit"] == "05fcc8cbc77842933b4a5a5b4ec7f3c77fe12a15"
        comparison_release = "v3.332"
    if values["promotion_candidate"] == "v3.331" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52239030159"
        assert values["promotion_candidate_image_workflow_run"] == "52328344413"
        assert values["genuine_blocker"] == "v3331_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.330"
        assert values["current_stable_commit"] == "a94c1126fd4f59e45355363156d2a6dbe704799d"
        comparison_release = "v3.331"
    if values["promotion_candidate"] == "v3.330" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52170885055"
        assert values["promotion_candidate_image_workflow_run"] == "52231276721"
        assert values["genuine_blocker"] == "v3330_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.328"
        assert values["current_stable_commit"] == "86cf16ab179a3cb481e5ebfce6aecf8a251332f6"
        comparison_release = "v3.330"
    if values["promotion_candidate"] == "v3.328" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52151613670"
        assert values["promotion_candidate_image_workflow_run"] == "52166475276"
        assert values["genuine_blocker"] == "v3328_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.327"
        assert values["current_stable_commit"] == "4617ebb4a364682fceed858e5321b50a10028d4c"
        comparison_release = "v3.328"
    if values["promotion_candidate"] == "v3.327" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52125838430"
        assert values["promotion_candidate_image_workflow_run"] == "52149765982"
        assert values["genuine_blocker"] == "v3327_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.326"
        assert values["current_stable_commit"] == "5330a221b2f6d1553079c2323591e04e9b9619c3"
        comparison_release = "v3.327"
    if values["promotion_candidate"] == "v3.326" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52049431609"
        assert values["promotion_candidate_image_workflow_run"] == "52124104521"
        assert values["genuine_blocker"] == "v3326_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.325"
        assert values["current_stable_commit"] == "1eef2e0b28dd0918bc88b35b5d4d1cd31af9e899"
        comparison_release = "v3.326"
    if values["promotion_candidate"] == "v3.325" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "52029098804"
        assert values["promotion_candidate_image_workflow_run"] == "52047441330"
        assert values["genuine_blocker"] == "v3325_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.324"
        assert values["current_stable_commit"] == "bead50c33831b519dc39db1f23c1440207c936d8"
        comparison_release = "v3.325"
    if values["promotion_candidate"] == "v3.324" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "51225711192"
        assert values["promotion_candidate_image_workflow_run"] == "51975541066"
        assert values["genuine_blocker"] == "v3324_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.323"
        assert values["current_stable_commit"] == "ccf5c0473a386b36f73229dae102f457f923a275"
        comparison_release = "v3.324"
    if values["promotion_candidate"] == "v3.323" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50877713621"
        assert values["promotion_candidate_image_workflow_run"] == "51167203603"
        assert values["genuine_blocker"] == "v3323_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.318"
        assert values["current_stable_commit"] == "b41f0f3211a85aacf79b1b5f2726fbbd53434c24"
        comparison_release = "v3.323"
    if values["promotion_candidate"] == "v3.318" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50855550262"
        assert values["promotion_candidate_image_workflow_run"] == "50874490106"
        assert values["genuine_blocker"] == "v3318_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.316"
        assert values["current_stable_commit"] == "30ad75c4d0b3430a1050c7b5f99fc10d270db684"
        comparison_release = "v3.318"
    if values["promotion_candidate"] == "v3.316" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50716248801"
        assert values["promotion_candidate_image_workflow_run"] == "50852092711"
        assert values["genuine_blocker"] == "v3316_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.315"
        assert values["current_stable_commit"] == "4c0ae592b276341aed8734e01b253f37273133f6"
        comparison_release = "v3.316"
    if values["promotion_candidate"] == "v3.315" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50711354809"
        assert values["promotion_candidate_image_workflow_run"] == "50714437994"
        assert values["genuine_blocker"] == "v3315_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.314"
        assert values["current_stable_commit"] == "167299d88f47a55929f630ce47967138f6c50117"
        comparison_release = "v3.315"
    if values["promotion_candidate"] == "v3.314" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50700183672"
        assert values["promotion_candidate_image_workflow_run"] == "50704592229"
        assert values["genuine_blocker"] == "v3314_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.313"
        assert values["current_stable_commit"] == "0c732c81e8593a89cdc2a0fc63af0448c7ea5b46"
        comparison_release = "v3.314"
    if values["promotion_candidate"] == "v3.313" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50680344884"
        assert values["promotion_candidate_image_workflow_run"] == "50688692973"
        assert values["genuine_blocker"] == "v3313_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.312"
        assert values["current_stable_commit"] == "372f9bd4ca2892349dbdadb1a1691e3fa88668c3"
        comparison_release = "v3.313"
    if values["promotion_candidate"] == "v3.312" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50666992815"
        assert values["promotion_candidate_image_workflow_run"] == "50673622136"
        assert values["genuine_blocker"] == "v3312_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.311"
        assert values["current_stable_commit"] == "3273ed57c760b08d6fd3315b7cc5c42c79116ad7"
        comparison_release = "v3.312"
    if values["promotion_candidate"] == "v3.311" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50656156317"
        assert values["promotion_candidate_image_workflow_run"] == "50665701501"
        assert values["genuine_blocker"] == "v3311_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.310"
        assert values["current_stable_commit"] == "2e2092ddefc481ca5f4d9b1e590de468168d0f86"
        comparison_release = "v3.311"
    if values["promotion_candidate"] == "v3.310" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50646991582"
        assert values["promotion_candidate_image_workflow_run"] == "50651068611"
        assert values["genuine_blocker"] == "v3310_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.309"
        assert values["current_stable_commit"] == "8834be169d68f1e5d0f31d335a7a0b036102c44e"
        comparison_release = "v3.310"
    if values["promotion_candidate"] == "v3.309" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50580205096"
        assert values["promotion_candidate_image_workflow_run"] == "50582676833"
        assert values["genuine_blocker"] == "v3309_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.307"
        assert values["current_stable_commit"] == "69677172744aaa9f7dac0bfce3d7e34beaa55935"
        comparison_release = "v3.309"
    if values["promotion_candidate"] == "v3.307" and comparison_release == "v3.302":
        assert values["deployment_workflow_run"] == "50553338450"
        assert values["promotion_candidate_image_workflow_run"] == "50579014939"
        assert values["genuine_blocker"] == "v3307_application_switch_and_signed_in_acceptance_pending"
        assert values["deployed_release"] == values["current_stable_release"] == "v3.305"
        assert values["current_stable_commit"] == "0a434ac2ed389cdf1a00fd5faec67f619efa6f7e"
        comparison_release = "v3.307"
    assert version(values["current_stable_release"]) <= version(comparison_release)
    if values["current_stable_release"] == build["current_frozen_release"]:
        assert values["current_stable_commit"] == build["current_frozen_commit"]
    else:
        frozen = version(build["current_frozen_release"])
        candidate_value = build["candidate_release"]
        if candidate_value == "none":
            # A bounded source-only increment may validate against the current
            # frozen release without proposing a new release or deployment.
            assert build["validation_pr"].isdigit()
            assert build["validation_gate_state"] in {
                "github_validation_running",
                "controlled_validation_in_progress",
                "controlled_validation_passed_closed_without_merge",
            }
        else:
            candidate = version(candidate_value)
            abandoned_gap = (
                candidate == (frozen[0], frozen[1] + 2)
                and build["root_cause"] == (
                    "v3.164_abandoned_before_image_publication_after_release_identity_mismatch"
                )
                and build["active_increment"] == "knowledge_promotion_v3165"
            )
            failed_job_rollout = (
                candidate == (frozen[0], frozen[1] + 2)
                and build["root_cause"] == "v3.183_abandoned_before_azure_acceptance_after_job_name_validation"
                and build["failed_workflows"] == "v3.183_deployment_failed_invalid_job_name"
            )
            failed_release_identity = (
                frozen == (3, 185)
                and candidate == (3, 187)
                and build["root_cause"] == "v3.186_abandoned_before_publication_after_release_identity_mismatch"
                and build["failed_workflows"] == "v3.186_image_publication_failed_release_identity"
            )
            assert candidate in {frozen, (frozen[0], frozen[1] + 1)} or abandoned_gap or failed_job_rollout or failed_release_identity
            if candidate != frozen and not abandoned_gap and not failed_job_rollout and not failed_release_identity:
                # A new source candidate does not supersede a held frozen image
                # until its own freeze, publication and acceptance are proved.
                assert ("superseded" in build["genuine_blockers"]
                        or f"v{frozen[0]}{frozen[1]}_held" in build["genuine_blockers"])
                assert f"v{frozen[0]}{frozen[1]}" in build["last_completed_increment"]
            failed_worker_auth = (
                frozen == (3, 184)
                and candidate == (3, 185)
                and version(values["current_stable_release"]) == (3, 182)
                and build["root_cause"] == "v3.184_abandoned_after_worker_secret_lookup"
                and build["failed_workflows"] == "v3.184_live_worker_secret_lookup_failed"
            )
            failed_worker_timeout = (
                frozen == (3, 185)
                and candidate == (3, 186)
                and version(values["current_stable_release"]) == (3, 182)
                and build["root_cause"] == "v3.185_abandoned_after_worker_timeout"
                and build["failed_workflows"] == "v3.185_live_worker_timeout"
            )
            failed_pending_traversal = (
                frozen == (3, 187)
                and candidate == (3, 188)
                and version(values["current_stable_release"]) == (3, 182)
                and build["root_cause"] == "v3.187_abandoned_after_pending_traversal_limit"
                and build["failed_workflows"] == "v3.187_live_pending_traversal_limit"
            )
            failed_recording_timeout = (
                frozen == (3, 188)
                and candidate == (3, 189)
                and version(values["current_stable_release"]) == (3, 182)
                and build["root_cause"] == "v3.188_abandoned_after_bounded_batch_timeout"
                and build["failed_workflows"] == "v3.188_second_live_batch_timed_out"
            )
            failed_reconstructed_audio = (
                frozen == (3, 189)
                and candidate == (3, 190)
                and version(values["current_stable_release"]) == (3, 182)
                and build["root_cause"] == "v3.189_image_reconstructed_outdated_audio_module"
                and build["failed_workflows"] == "v3.189_live_worker_audio_signature_mismatch"
            )
            if abandoned_gap or failed_job_rollout or failed_worker_auth or failed_worker_timeout or failed_release_identity or failed_pending_traversal or failed_recording_timeout or failed_reconstructed_audio:
                assert build["validation_pr"] in {"pending", "none"} or build["validation_pr"].isdigit()
            else:
                assert build["validation_pr"].isdigit() or (
                    candidate != frozen
                    and build["validation_pr"] == "pending"
                    and build["validation_gate_state"] == "controlled_validation_in_progress"
                )
            if not failed_job_rollout:
                assert build["genuine_blockers"] != "none"
    if version(values["promotion_candidate"]) > version(values["current_stable_release"]):
        # A published successor awaiting approval must remain distinct from
        # the accepted runtime. Bind that pending state to both exact image
        # and application records instead of relabelling it as accepted.
        assert values["promotion_readiness"] in {"preflight_ready", "not_ready"}
        assert values["critical_journey_acceptance"] == "not_verified"
        held_source_candidate = (
            values["promotion_candidate"] == "v3.276"
            and values["promotion_candidate_image_commit"] == "7b79b2845aaa6e2bf738e0c115c10b73e4c97dd3"
            and values["promotion_candidate_image_digest"] == "sha256:550cd447b280c83594a70d541d757c91ee3b3ff4833ce9a1713279e6cdc6d944"
            and build["current_frozen_release"] == "v3.277"
            and build["current_frozen_commit"] == "10ba814538dd4d4cf2221035a2c0a219426d2164"
            and build["candidate_release"] == "v3.278"
            and build["active_increment"] == "level1a_v3278_source_copy_candidate"
            and values["promotion_readiness"] == "not_ready"
            and "v3277_held_image_withheld" in build["genuine_blockers"]
        )
        held_image_request = (
            values["promotion_candidate"] == "v3.276"
            and values["promotion_candidate_image_commit"] == "7b79b2845aaa6e2bf738e0c115c10b73e4c97dd3"
            and values["promotion_candidate_image_digest"] == "sha256:550cd447b280c83594a70d541d757c91ee3b3ff4833ce9a1713279e6cdc6d944"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.278"
            and build["current_frozen_commit"] == "4a0d3aafb3f387cac43585a4cfafb66df871a713"
            and build["active_increment"] == "level1a_v3278_immutable_image_publication"
            and build["validation_pr"].isdigit()
            and values["promotion_readiness"] == "not_ready"
            and "v3277_held" in build["genuine_blockers"]
        )
        parallel_observation_publication = (
            values["promotion_candidate"] == "v3.295"
            and values["promotion_candidate_image_commit"] == "a756a7c2e9ef651a46d1ffb5483b232c24dcdb1e"
            and values["promotion_candidate_image_digest"] == "sha256:e8bb3536d3086742fcc16d0fc482d053e4256966360ee62b6f2bb490bbd2d2ea"
            and build["current_frozen_release"] == build["candidate_release"]
            and (build["current_frozen_release"], build["current_frozen_commit"]) in {
                ("v3.298", "2a38796cf62bfe0a3671684f59ecc29cfc25c1af"),
                ("v3.299", "9c88557e53660856383cb032a2e581dcffd53397"),
                ("v3.300", "18940fe21eb860df8620fcbfd7cef454647bc335"),
                ("v3.302", "1c2c8613a791b67d3f10d2ce505825b6d706ae61"),
            }
        )
        parallel_discovery_promotion = (
            values["promotion_candidate"] == "v3.299"
            and values["promotion_candidate_image_commit"] == "9c88557e53660856383cb032a2e581dcffd53397"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:2e79de20cf9ba12aa1f280fafdc7efe8e0a5ed6c1795daa6d30c3bc653413c14"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_urgent_promotion = (
            values["promotion_candidate"] == "v3.304"
            and values["promotion_candidate_image_commit"] == "55a46960f972a058be4390fa045298a4f310530e"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:aac826b7884769523e52cd90312e428a6d2365112e95d60413e5a1817072c6c2"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_preparedness_promotion = (
            values["promotion_candidate"] == "v3.305"
            and values["promotion_candidate_image_commit"] == "0a434ac2ed389cdf1a00fd5faec67f619efa6f7e"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:ee66238433d96a2d2d1eb377ac383ce7521e9bca2866cf6632fd47c95b7ef8d8"
            and values["deployed_release"] == "v3.304"
            and values["deployed_commit"] == "55a46960f972a058be4390fa045298a4f310530e"
            and values["image_digest"] == "sha256:aac826b7884769523e52cd90312e428a6d2365112e95d60413e5a1817072c6c2"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_flywheel_promotion = (
            values["promotion_candidate"] == "v3.341"
            and values["promotion_candidate_image_commit"] == "178a17488e326904530bfaefcbfcda4ebf70631d"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:0126b2b04ba4dd0b157862beec245b9c0f1f77765cf29c124c00812dab8d47c9"
            and values["deployed_release"] == "v3.340"
            and values["deployed_commit"] == "f3d569e9736ba8f03cb1fd3e8bff0a0ff0daf5c0"
            and values["image_digest"] == "sha256:2d83f69671cf3535280e8a8ad8d04745807a847e10dfda836b0f0950f613b992"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_flywheel_research_promotion = (
            values["promotion_candidate"] == "v3.342"
            and values["promotion_candidate_image_commit"] == "f1f8498e83f3087a6ea86bf21bb6dfc78cccba6e"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:20db93c803554fc25d3994c36012280454fa648afccb1287c80973c603e04bc8"
            and values["deployed_release"] == "v3.341"
            and values["deployed_commit"] == "178a17488e326904530bfaefcbfcda4ebf70631d"
            and values["image_digest"] == "sha256:0126b2b04ba4dd0b157862beec245b9c0f1f77765cf29c124c00812dab8d47c9"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_calendar_promotion = (
            values["promotion_candidate"] == "v3.343"
            and values["promotion_candidate_image_commit"] == "abb1129c48f22d018771bb44fc7d59f84a0ce62f"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:09e5cb952514558e969c6f81bd392522aafc72af152c9e58c3b1c459c5ec9bea"
            and values["deployed_release"] == "v3.342"
            and values["deployed_commit"] == "f1f8498e83f3087a6ea86bf21bb6dfc78cccba6e"
            and values["image_digest"] == "sha256:20db93c803554fc25d3994c36012280454fa648afccb1287c80973c603e04bc8"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_request_promotion = (
            values["promotion_candidate"] == "v3.340"
            and values["promotion_candidate_image_commit"] == "f3d569e9736ba8f03cb1fd3e8bff0a0ff0daf5c0"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:2d83f69671cf3535280e8a8ad8d04745807a847e10dfda836b0f0950f613b992"
            and values["deployed_release"] == "v3.339"
            and values["deployed_commit"] == "40d23f70ad0d86d4345a1a07b9bcc248e5aa8f9f"
            and values["image_digest"] == "sha256:9b751a35d2de15d87565654156d2a2a9585655dd9e11f4e62a299da195f90842"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_menu_promotion = (
            values["promotion_candidate"] == "v3.339"
            and values["promotion_candidate_image_commit"] == "40d23f70ad0d86d4345a1a07b9bcc248e5aa8f9f"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9b751a35d2de15d87565654156d2a2a9585655dd9e11f4e62a299da195f90842"
            and values["deployed_release"] == "v3.338"
            and values["deployed_commit"] == "bd41e13f2e03b73909737afe22146340ff9f1a09"
            and values["image_digest"] == "sha256:5250d73b9b5c88094fd5cd569d10eb1bc677a381fb2feea015cbcd4ad681992c"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_entry_promotion = (
            values["promotion_candidate"] == "v3.338"
            and values["promotion_candidate_image_commit"] == "bd41e13f2e03b73909737afe22146340ff9f1a09"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:5250d73b9b5c88094fd5cd569d10eb1bc677a381fb2feea015cbcd4ad681992c"
            and values["deployed_release"] == "v3.337"
            and values["deployed_commit"] == "9c8fc9bc39201886711383ca99b8d201771be4e2"
            and values["image_digest"] == "sha256:06fd0566d17f9e1c92cfb500469936646503786769dddddee520a0a00105a72d"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_scope_promotion = (
            values["promotion_candidate"] == "v3.337"
            and values["promotion_candidate_image_commit"] == "9c8fc9bc39201886711383ca99b8d201771be4e2"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:06fd0566d17f9e1c92cfb500469936646503786769dddddee520a0a00105a72d"
            and values["deployed_release"] == "v3.336"
            and values["deployed_commit"] == "609f9b3849ef6223371f44e9a0c136f7a12a6ce6"
            and values["image_digest"] == "sha256:df232962c9b6a264ba0fdeba739da7ba06ff5cad33a1423d5f97e1c99dabb03a"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_library_promotion = (
            values["promotion_candidate"] == "v3.336"
            and values["promotion_candidate_image_commit"] == "609f9b3849ef6223371f44e9a0c136f7a12a6ce6"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:df232962c9b6a264ba0fdeba739da7ba06ff5cad33a1423d5f97e1c99dabb03a"
            and values["deployed_release"] == "v3.335"
            and values["deployed_commit"] == "eec63297bc2f2f91668d1608cbd2cf98c0508a6d"
            and values["image_digest"] == "sha256:380308f1f5b535171dd262d40dfb9f747f5be90f70f50061c1407a341d36045e"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_recovery_promotion = (
            values["promotion_candidate"] == "v3.335"
            and values["promotion_candidate_image_commit"] == "eec63297bc2f2f91668d1608cbd2cf98c0508a6d"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:380308f1f5b535171dd262d40dfb9f747f5be90f70f50061c1407a341d36045e"
            and values["deployed_release"] == "v3.334"
            and values["deployed_commit"] == "1077a56440ed6c4ef87dd9d6428c11c190ec0f90"
            and values["image_digest"] == "sha256:dd5b37831ae96606d2a28a3e7098717916a88b9e1ef10c7fcd443fc6a1c44213"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_result_promotion = (
            values["promotion_candidate"] == "v3.334"
            and values["promotion_candidate_image_commit"] == "1077a56440ed6c4ef87dd9d6428c11c190ec0f90"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:dd5b37831ae96606d2a28a3e7098717916a88b9e1ef10c7fcd443fc6a1c44213"
            and values["deployed_release"] == "v3.333"
            and values["deployed_commit"] == "f1f10889671081ce8bd6f6f09975030179a343ef"
            and values["image_digest"] == "sha256:6e3f801066cba68036ff2eef2bda2eb5749c5d964bc61d56652f7c787f7105cc"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_return_promotion = (
            values["promotion_candidate"] == "v3.333"
            and values["promotion_candidate_image_commit"] == "f1f10889671081ce8bd6f6f09975030179a343ef"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:6e3f801066cba68036ff2eef2bda2eb5749c5d964bc61d56652f7c787f7105cc"
            and values["deployed_release"] == "v3.332"
            and values["deployed_commit"] == "0eca5abed3ec13da24afe01a8c2b759b7cedb407"
            and values["image_digest"] == "sha256:8d528e6d5fab71049c1a39513e07d5e60048463c545e2f1035eeb906fb6400c2"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_graphics_promotion = (
            values["promotion_candidate"] == "v3.332"
            and values["promotion_candidate_image_commit"] == "0eca5abed3ec13da24afe01a8c2b759b7cedb407"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:8d528e6d5fab71049c1a39513e07d5e60048463c545e2f1035eeb906fb6400c2"
            and values["deployed_release"] == "v3.331"
            and values["deployed_commit"] == "05fcc8cbc77842933b4a5a5b4ec7f3c77fe12a15"
            and values["image_digest"] == "sha256:0f30f16c95ca5566127211a0c8db90f63a268fea515dc156bcbc1a344a3d6239"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_timing_promotion = (
            values["promotion_candidate"] == "v3.331"
            and values["promotion_candidate_image_commit"] == "05fcc8cbc77842933b4a5a5b4ec7f3c77fe12a15"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:0f30f16c95ca5566127211a0c8db90f63a268fea515dc156bcbc1a344a3d6239"
            and values["deployed_release"] == "v3.330"
            and values["deployed_commit"] == "a94c1126fd4f59e45355363156d2a6dbe704799d"
            and values["image_digest"] == "sha256:ce8e363eb78474a5c9f79616cc7e204ef83e2f21c03914af757377030b3d0114"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_connected_promotion = (
            values["promotion_candidate"] == "v3.330"
            and values["promotion_candidate_image_commit"] == "a94c1126fd4f59e45355363156d2a6dbe704799d"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:ce8e363eb78474a5c9f79616cc7e204ef83e2f21c03914af757377030b3d0114"
            and values["deployed_release"] == "v3.328"
            and values["deployed_commit"] == "86cf16ab179a3cb481e5ebfce6aecf8a251332f6"
            and values["image_digest"] == "sha256:2e7e6c7198daf15c0b26e8030883bec7682417f1943ea4a201a3fe13c4af41eb"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_landing_promotion = (
            values["promotion_candidate"] == "v3.328"
            and values["promotion_candidate_image_commit"] == "86cf16ab179a3cb481e5ebfce6aecf8a251332f6"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:2e7e6c7198daf15c0b26e8030883bec7682417f1943ea4a201a3fe13c4af41eb"
            and values["deployed_release"] == "v3.327"
            and values["deployed_commit"] == "4617ebb4a364682fceed858e5321b50a10028d4c"
            and values["image_digest"] == "sha256:af2d6c540c72cc0dceb8386dc9eb3fe451ddf3578ba526154ab0e345a9cf1728"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_workflow_promotion = (
            values["promotion_candidate"] == "v3.327"
            and values["promotion_candidate_image_commit"] == "4617ebb4a364682fceed858e5321b50a10028d4c"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:af2d6c540c72cc0dceb8386dc9eb3fe451ddf3578ba526154ab0e345a9cf1728"
            and values["deployed_release"] == "v3.326"
            and values["deployed_commit"] == "5330a221b2f6d1553079c2323591e04e9b9619c3"
            and values["image_digest"] == "sha256:1deb008e65666447f0d4933eb2bbb9e5039ed19d358d785c64d22e7a0baad2d3"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_location_promotion = (
            values["promotion_candidate"] == "v3.326"
            and values["promotion_candidate_image_commit"] == "5330a221b2f6d1553079c2323591e04e9b9619c3"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:1deb008e65666447f0d4933eb2bbb9e5039ed19d358d785c64d22e7a0baad2d3"
            and values["deployed_release"] == "v3.325"
            and values["deployed_commit"] == "1eef2e0b28dd0918bc88b35b5d4d1cd31af9e899"
            and values["image_digest"] == "sha256:bb0cc8f729dfc2443da5399efba31407fe9bcd9fdb9c3579f1913a10103541ee"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_shortcut_promotion = (
            values["promotion_candidate"] == "v3.325"
            and values["promotion_candidate_image_commit"] == "1eef2e0b28dd0918bc88b35b5d4d1cd31af9e899"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:bb0cc8f729dfc2443da5399efba31407fe9bcd9fdb9c3579f1913a10103541ee"
            and values["deployed_release"] == "v3.324"
            and values["deployed_commit"] == "bead50c33831b519dc39db1f23c1440207c936d8"
            and values["image_digest"] == "sha256:516385b0df17869cfba17f9ddd0e5727a97bb942c5aefebcc0dff541663f2f18"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_cop_promotion = (
            values["promotion_candidate"] == "v3.324"
            and values["promotion_candidate_image_commit"] == "bead50c33831b519dc39db1f23c1440207c936d8"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:516385b0df17869cfba17f9ddd0e5727a97bb942c5aefebcc0dff541663f2f18"
            and values["deployed_release"] == "v3.323"
            and values["deployed_commit"] == "ccf5c0473a386b36f73229dae102f457f923a275"
            and values["image_digest"] == "sha256:f3a4c1dc4677778a183e5874538a3a52168b571e924c9d0b55ff02406bea075a"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_triage_promotion = (
            values["promotion_candidate"] == "v3.323"
            and values["promotion_candidate_image_commit"] == "ccf5c0473a386b36f73229dae102f457f923a275"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:f3a4c1dc4677778a183e5874538a3a52168b571e924c9d0b55ff02406bea075a"
            and values["deployed_release"] == "v3.318"
            and values["deployed_commit"] == "b41f0f3211a85aacf79b1b5f2726fbbd53434c24"
            and values["image_digest"] == "sha256:7c3c04f42ef02321168251f5cf9b132f9f6471f1f8cf06e81214f8f511e22078"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_reason_promotion = (
            values["promotion_candidate"] == "v3.318"
            and values["promotion_candidate_image_commit"] == "b41f0f3211a85aacf79b1b5f2726fbbd53434c24"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:7c3c04f42ef02321168251f5cf9b132f9f6471f1f8cf06e81214f8f511e22078"
            and values["deployed_release"] == "v3.316"
            and values["deployed_commit"] == "30ad75c4d0b3430a1050c7b5f99fc10d270db684"
            and values["image_digest"] == "sha256:2eeba10b1e7cabf4318b6d22dc13bdbf20740234e0ac3b596fa3f154f8406b8e"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_practice_promotion = (
            values["promotion_candidate"] == "v3.316"
            and values["promotion_candidate_image_commit"] == "30ad75c4d0b3430a1050c7b5f99fc10d270db684"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:2eeba10b1e7cabf4318b6d22dc13bdbf20740234e0ac3b596fa3f154f8406b8e"
            and values["deployed_release"] == "v3.315"
            and values["deployed_commit"] == "4c0ae592b276341aed8734e01b253f37273133f6"
            and values["image_digest"] == "sha256:fc9d4f360fa2e0fb3158d9d56f83c437e1e229584ee034e65b28ba353958e323"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_board_access_promotion = (
            values["promotion_candidate"] == "v3.315"
            and values["promotion_candidate_image_commit"] == "4c0ae592b276341aed8734e01b253f37273133f6"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:fc9d4f360fa2e0fb3158d9d56f83c437e1e229584ee034e65b28ba353958e323"
            and values["deployed_release"] == "v3.314"
            and values["deployed_commit"] == "167299d88f47a55929f630ce47967138f6c50117"
            and values["image_digest"] == "sha256:717a8185dbd5e858734fc2bb3caa8caf1c502188a4b609d56bf8a8c92abb1625"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_analyst_promotion = (
            values["promotion_candidate"] == "v3.314"
            and values["promotion_candidate_image_commit"] == "167299d88f47a55929f630ce47967138f6c50117"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:717a8185dbd5e858734fc2bb3caa8caf1c502188a4b609d56bf8a8c92abb1625"
            and values["deployed_release"] == "v3.313"
            and values["deployed_commit"] == "0c732c81e8593a89cdc2a0fc63af0448c7ea5b46"
            and values["image_digest"] == "sha256:5ba97191cc310817115b72802b519b0efda55f75029bdf2cb589b94fa3c5df23"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_membership_promotion = (
            values["promotion_candidate"] == "v3.313"
            and values["promotion_candidate_image_commit"] == "0c732c81e8593a89cdc2a0fc63af0448c7ea5b46"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:5ba97191cc310817115b72802b519b0efda55f75029bdf2cb589b94fa3c5df23"
            and values["deployed_release"] == "v3.312"
            and values["deployed_commit"] == "372f9bd4ca2892349dbdadb1a1691e3fa88668c3"
            and values["image_digest"] == "sha256:dc338ae145fe33b614d3ebccba630df3489da31d9556b2d3313f86c16727f42e"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_research_promotion = (
            values["promotion_candidate"] == "v3.312"
            and values["promotion_candidate_image_commit"] == "372f9bd4ca2892349dbdadb1a1691e3fa88668c3"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:dc338ae145fe33b614d3ebccba630df3489da31d9556b2d3313f86c16727f42e"
            and values["deployed_release"] == "v3.311"
            and values["deployed_commit"] == "3273ed57c760b08d6fd3315b7cc5c42c79116ad7"
            and values["image_digest"] == "sha256:9547a7d72fb21c44cf579312da30ae182c7788f60a5077a42d8909c8d341d08b"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_board_promotion = (
            values["promotion_candidate"] == "v3.311"
            and values["promotion_candidate_image_commit"] == "3273ed57c760b08d6fd3315b7cc5c42c79116ad7"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9547a7d72fb21c44cf579312da30ae182c7788f60a5077a42d8909c8d341d08b"
            and values["deployed_release"] == "v3.310"
            and values["deployed_commit"] == "2e2092ddefc481ca5f4d9b1e590de468168d0f86"
            and values["image_digest"] == "sha256:a78ad8b86faf6ccba330e7e8726e804374cd1b253d3ca6ea1bfc4c080b7d196e"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_faa_promotion = (
            values["promotion_candidate"] == "v3.310"
            and values["promotion_candidate_image_commit"] == "2e2092ddefc481ca5f4d9b1e590de468168d0f86"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:a78ad8b86faf6ccba330e7e8726e804374cd1b253d3ca6ea1bfc4c080b7d196e"
            and values["deployed_release"] == "v3.309"
            and values["deployed_commit"] == "8834be169d68f1e5d0f31d335a7a0b036102c44e"
            and values["image_digest"] == "sha256:a1eb60b353aecd0b455cb1a60c42c87f1cf4d27fdc29f88318d686ba93a4824d"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_contacts_promotion = (
            values["promotion_candidate"] == "v3.309"
            and values["promotion_candidate_image_commit"] == "8834be169d68f1e5d0f31d335a7a0b036102c44e"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:a1eb60b353aecd0b455cb1a60c42c87f1cf4d27fdc29f88318d686ba93a4824d"
            and values["deployed_release"] == "v3.307"
            and values["deployed_commit"] == "69677172744aaa9f7dac0bfce3d7e34beaa55935"
            and values["image_digest"] == "sha256:70ff64c3a0523a22016be2cfe75a527d9f09e97b96643c5da09613a653bad859"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_feeds_promotion = (
            values["promotion_candidate"] == "v3.307"
            and values["promotion_candidate_image_commit"] == "69677172744aaa9f7dac0bfce3d7e34beaa55935"
            and values["promotion_candidate_image_reference"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:70ff64c3a0523a22016be2cfe75a527d9f09e97b96643c5da09613a653bad859"
            and values["deployed_release"] == "v3.305"
            and values["deployed_commit"] == "0a434ac2ed389cdf1a00fd5faec67f619efa6f7e"
            and values["image_digest"] == "sha256:ee66238433d96a2d2d1eb377ac383ce7521e9bca2866cf6632fd47c95b7ef8d8"
            and build["current_frozen_release"] == build["candidate_release"] == "v3.302"
            and build["current_frozen_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        )
        parallel_promotion = parallel_observation_publication or parallel_discovery_promotion or parallel_urgent_promotion or parallel_preparedness_promotion or parallel_feeds_promotion or parallel_contacts_promotion or parallel_faa_promotion or parallel_board_promotion or parallel_research_promotion or parallel_membership_promotion or parallel_analyst_promotion or parallel_board_access_promotion or parallel_practice_promotion or parallel_reason_promotion or parallel_triage_promotion or parallel_cop_promotion or parallel_shortcut_promotion or parallel_location_promotion or parallel_workflow_promotion or parallel_landing_promotion or parallel_connected_promotion or parallel_timing_promotion or parallel_graphics_promotion or parallel_return_promotion or parallel_result_promotion or parallel_recovery_promotion or parallel_library_promotion or parallel_scope_promotion or parallel_entry_promotion or parallel_menu_promotion or parallel_request_promotion or parallel_flywheel_promotion or parallel_flywheel_research_promotion or parallel_calendar_promotion
        assert values["promotion_candidate"] == build["current_frozen_release"] or held_source_candidate or held_image_request or parallel_promotion
        if build["candidate_release"] != values["promotion_candidate"] and not held_source_candidate and not held_image_request and not parallel_promotion:
            assert build["validation_pr"] == "pending"
            assert build["validation_gate_state"] == "controlled_validation_in_progress"
        if not held_source_candidate and not held_image_request and not parallel_promotion:
            assert values["promotion_candidate_image_commit"] == build["current_frozen_commit"]
        assert values["promotion_candidate_image_acceptance"] == "immutable_image_published_not_deployed"
        assert values["deployed_release"] == values["current_stable_release"] == values["rollback_baseline"]
        assert values["deployed_commit"] == values["current_stable_commit"]
        publication = json.loads((ROOT / "deploy/azure/activations/image-dev.json").read_text(encoding="utf-8"))
        application = json.loads((ROOT / "deploy/azure/activations/application-dev.json").read_text(encoding="utf-8"))
        assert publication["operation"] == "publish_image"
        assert application["operation"] == "deploy_application"
        assert publication["target_environment"] == application["target_environment"] == "dev"
        if held_image_request:
            assert publication["source_release"] == "release/v3.278"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert application["source_release"] == "release/v3.276"
            assert application["source_commit"] == values["promotion_candidate_image_commit"]
        elif parallel_observation_publication:
            assert publication["source_release"] == "release/" + build["current_frozen_release"]
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert application["source_release"] == "release/v3.295"
            assert application["source_commit"] == values["promotion_candidate_image_commit"]
        elif parallel_urgent_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3304-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.304"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
        elif parallel_preparedness_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3305-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.305"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
        elif parallel_flywheel_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3341-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.341"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.341-application-178a1748"
        elif parallel_flywheel_research_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3342-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.342"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.342-application-f1f8498e"
        elif parallel_calendar_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3343-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.343"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.343-application-abb1129c"
        elif parallel_request_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3340-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.340"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.340-application-f3d569e9"
        elif parallel_menu_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3339-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.339"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.339-application-40d23f70"
        elif parallel_entry_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3338-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.338"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.338-application-bd41e13f"
        elif parallel_scope_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3337-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.337"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.337-application-9c8fc9bc"
        elif parallel_library_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3336-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.336"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.336-application-609f9b38"
        elif parallel_recovery_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3335-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.335"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.335-application-eec63297"
        elif parallel_result_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3334-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.334"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.334-application-1077a564"
        elif parallel_return_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3333-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.333"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.333-application-f1f10889"
        elif parallel_graphics_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3332-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.332"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.332-application-0eca5abe"
        elif parallel_timing_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3331-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.331"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.331-application-05fcc8cb"
        elif parallel_connected_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3330-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.330"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.330-application-a94c1126"
        elif parallel_landing_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3328-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.328"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.328-application-86cf16ab"
        elif parallel_workflow_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3327-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.327"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.327-application-4617ebb4"
        elif parallel_location_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3326-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.326"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.326-application-5330a221"
        elif parallel_shortcut_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3325-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.325"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.325-application-1eef2e0b"
        elif parallel_cop_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3324-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.324"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.324-application-bead50c3"
        elif parallel_triage_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3323-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.323"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.323-application-ccf5c047"
        elif parallel_reason_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3318-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.318"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.318-application-b41f0f32"
        elif parallel_practice_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3316-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.316"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.316-application-30ad75c4"
        elif parallel_board_access_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3315-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.315"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.315-application-4c0ae592"
        elif parallel_analyst_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3314-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.314"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.314-application-167299d8"
        elif parallel_membership_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3313-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.313"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.313-application-0c732c81"
        elif parallel_research_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3312-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.312"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.312-application-372f9bd4"
        elif parallel_board_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3311-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.311"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.311-application-3273ed57"
        elif parallel_faa_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3310-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.310"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.310-application-2e2092dd"
        elif parallel_contacts_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3309-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.309"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.309-application-8834be16"
        elif parallel_feeds_promotion:
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3307-dev.json").read_text(encoding="utf-8")
            )
            assert publication["source_release"] == "release/v3.302"
            assert publication["source_commit"] == build["current_frozen_commit"]
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.307"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
            assert application["activation_key"] == "salcapa-v3.307-application-69677172"
        elif parallel_discovery_promotion:
            assert publication["source_release"] == "release/" + build["current_frozen_release"]
            assert publication["source_commit"] == build["current_frozen_commit"]
            separate_publication = json.loads(
                (ROOT / "deploy/azure/activations/image-v3299-dev.json").read_text(encoding="utf-8")
            )
            assert separate_publication["operation"] == "publish_image"
            assert separate_publication["target_environment"] == application["target_environment"] == "dev"
            assert separate_publication["source_release"] == application["source_release"] == "release/v3.299"
            assert separate_publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
        else:
            assert publication["source_release"] == application["source_release"] == "release/" + values["promotion_candidate"]
            assert publication["source_commit"] == application["source_commit"] == values["promotion_candidate_image_commit"]
        assert application["image_digest"] == values["promotion_candidate_image_reference"]
        assert application["rollback_release"] == "release/" + values["current_stable_release"]
        assert application["rollback_commit"] == values["current_stable_commit"]
        rollback = "salcapadevb48224acr.azurecr.io/salcapa@" + values["image_digest"]
        assert application["rollback_image_digest"] == rollback
        assert application["previous_application_image_digest"] == rollback
        if parallel_urgent_promotion or parallel_preparedness_promotion or parallel_feeds_promotion or parallel_contacts_promotion or parallel_faa_promotion or parallel_board_promotion or parallel_research_promotion or parallel_membership_promotion or parallel_analyst_promotion or parallel_board_access_promotion or parallel_practice_promotion or parallel_reason_promotion or parallel_triage_promotion or parallel_cop_promotion or parallel_shortcut_promotion or parallel_location_promotion or parallel_workflow_promotion or parallel_landing_promotion or parallel_connected_promotion or parallel_timing_promotion or parallel_graphics_promotion or parallel_return_promotion or parallel_result_promotion or parallel_recovery_promotion or parallel_library_promotion or parallel_scope_promotion or parallel_entry_promotion or parallel_menu_promotion or parallel_request_promotion or parallel_flywheel_promotion or parallel_flywheel_research_promotion or parallel_calendar_promotion:
            assert application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
        else:
            assert application["previous_worker_image_digest"] == rollback
        if values["promotion_candidate"] == "v3.278":
            assert application["activation_key"] == "salcapa-v3.278-application-4a0d3aaf"
            assert application["previous_application_image_digest"] == rollback
            assert application["previous_worker_image_digest"] == rollback
    if values["promotion_candidate"] == values["current_stable_release"]:
        assert values["promotion_candidate_image_commit"] == values["current_stable_commit"]
    assert version(values["current_stable_release"]) >= version(values["deployed_release"])
    assert version(values["rollback_baseline"]) <= version(values["deployed_release"])

    if values["promotion_readiness"] == "accepted":
        assert values["deployed_release"] == values["current_stable_release"]
        assert values["promotion_candidate_image_acceptance"] == "immutable_image_deployed_and_accepted"
        assert values["fictional_member_seed_state"] == "verified"
        assert values["critical_journey_acceptance"] == "verified"
        assert values["genuine_blocker"] == "none"
    elif values["promotion_readiness"] == "preflight_ready":
        assert values["genuine_blocker"] != "none"
        assert values["deployed_release"] != values["promotion_candidate"]
    elif values["promotion_readiness"] == "deployed_awaiting_live_acceptance":
        assert values["deployed_release"] == values["promotion_candidate"]
        assert values["deployed_release"] == values["current_stable_release"]
        assert values["promotion_candidate_image_acceptance"] == "immutable_image_deployed_awaiting_live_acceptance"
        assert values["fictional_member_seed_state"] in {
            "v312_deployed_awaiting_live_acceptance",
            "v313_deployed_awaiting_live_acceptance",
            "v3278_deployed_awaiting_live_acceptance",
        }
        assert values["critical_journey_acceptance"] == "not_verified"
        assert values["genuine_blocker"] != "none"
    else:
        assert values["genuine_blocker"] != "none"

    text = RECORD.read_text(encoding="utf-8")
    required_phrases = (
        "FICTIONAL DEMONSTRATION",
        "fails closed",
        "server-controlled",
        "immutable image digest",
        "cross-tenant isolation",
        "Database rollback uses an independently validated restore",
        "does not authorize production cutover",
    )
    for phrase in required_phrases:
        assert phrase.lower() in text.lower(), phrase

    credential = re.compile(
        r"(?im)^\s*(password|passwd|token|api[_-]?key|client[_-]?secret|connection[_-]?string)\s*[:=]\s*\S+"
    )
    assert not credential.search(text), "demonstration continuity contains credential-like material"
    assert "-----BEGIN " not in text, "demonstration continuity contains private key material"
    print("SalCAPA demonstration deployment continuity checks passed.")


if __name__ == "__main__":
    main()
