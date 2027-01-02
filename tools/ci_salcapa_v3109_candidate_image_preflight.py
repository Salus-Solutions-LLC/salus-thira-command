#!/usr/bin/env python3
"""Verify the exact v3.109 reference-image boundary without blocking newer governed releases."""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
FROZEN_ROOT = pathlib.Path(os.environ.get("SALCAPA_FROZEN_V3109_ROOT", ROOT / "frozen-v3109"))
CONTRACT = ROOT / "deploy" / "azure" / "candidates" / "v3.109-reference-image-preflight.json"
IMAGE_PUBLICATION = ROOT / "deploy" / "azure" / "activations" / "image-dev.json"
ACCEPTED_APPLICATION = ROOT / "deploy" / "azure" / "activations" / "application-dev.json"
CONTINUITY = ROOT / "docs" / "demo-deployment-continuity.md"
BUILD_CONTINUITY = ROOT / "docs" / "build-continuity.md"

V3109_COMMIT = "361a38300faddd7e9a93153c0629739acef870a0"
V336_COMMIT = "63d513605f908d3308bb5dd1bbdbf1061878452b"
V336_DIGEST = "sha256:746a2e92cdc6e4189a772db65b1a3311b25be42ad65d0f6bc8e5779e86a58b46"
V3111_COMMIT = "8bf4614ec79a27641c40dc1a21e1790746a08604"
V3111_DIGEST = "sha256:6df0d41dd93fa929af33793d619630f41822a41ae91ed9d7050d074981fa0311"
V3112_COMMIT = "1d1759375d37b7de884331c06833de8c727ac5af"
V3112_DIGEST = "sha256:605822c4f48a82ac9823a2f80e846c0cc6b9ac944afe20c95240cae854e549ce"
V3113_COMMIT = "9d9873203fffd8c8ae477123ea94eb35b27c2acd"
V3113_DIGEST = "sha256:84fe4ca875ec1d8478aa617fcd873adcf62c5eba78134ea4575de8471bfd9eb8"
PINNED_BLOBS = {
    "Dockerfile": "15468459038f2ba6786d4e7693a76fda758c3c7d",
    "salcapa_runtime.py": "9f568d750613adaeebdfa22575c533586c8e3b53",
    "requirements.txt": "f5c385199b1d15e86bbdfde866a2f5d9816bc887",
}


def load_json(path: pathlib.Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def front_matter(path: pathlib.Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    _, raw, _ = text.split("---", 2)
    return {
        key.strip(): value.strip()
        for line in raw.strip().splitlines()
        for key, separator, value in [line.partition(":")]
        if separator
    }


def git_output(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(FROZEN_ROOT), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


contract = load_json(CONTRACT)
assert contract == {
    "schema_version": 1,
    "operation": "preflight_reference_image",
    "target_environment": "dev",
    "source_release": "release/v3.109",
    "source_commit": V3109_COMMIT,
    "dockerfile_blob": PINNED_BLOBS["Dockerfile"],
    "runtime_blob": PINNED_BLOBS["salcapa_runtime.py"],
    "requirements_blob": PINNED_BLOBS["requirements.txt"],
    "accepted_deployed_release": "v3.36",
    "accepted_deployed_commit": V336_COMMIT,
    "accepted_image_digest": V336_DIGEST,
    "fixture_capability_included": False,
    "publish_authorized": False,
    "deploy_authorized": False,
    "traffic_change_authorized": False,
    "cost_change_authorized": False,
    "purpose": "Verify exact frozen v3.109 image lineage and runtime packaging without contacting or changing Azure.",
    "next_gate": "Freeze a successor release containing the verified Issue #124 fixture and preflight capabilities before publication or deployment.",
}

assert FROZEN_ROOT.is_dir(), "exact frozen v3.109 checkout is required"
assert git_output("rev-parse", "HEAD") == V3109_COMMIT
assert git_output("status", "--porcelain") == ""
for path, expected_blob in PINNED_BLOBS.items():
    assert git_output("hash-object", path) == expected_blob, path

runtime = (FROZEN_ROOT / "salcapa_runtime.py").read_text(encoding="utf-8")
assert 'SALCAPA_RELEASE_VERSION = "3.109"' in runtime
assert not (FROZEN_ROOT / "salcapa_demo_fixtures.py").exists()
assert not (FROZEN_ROOT / "tools" / "reconstruct_salcapa_demo_fixtures.py").exists()

# The historical v3.109 reference remains immutable. Current activation
# records are validated by their own governed lineage rather than a stale
# continuity checkpoint so later releases do not break this historical gate.
image_publication = load_json(IMAGE_PUBLICATION)
accepted_application = load_json(ACCEPTED_APPLICATION)
sha_pattern = re.compile(r"^[0-9a-f]{40}$")
release_pattern = re.compile(r"^release/v[0-9]+[.][0-9]+$")
digest_pattern = re.compile(
    r"^salcapadevb48224acr[.]azurecr[.]io/salcapa@sha256:[0-9a-f]{64}$"
)

assert image_publication["operation"] == "publish_image"
assert image_publication["target_environment"] == "dev"
assert release_pattern.fullmatch(str(image_publication["source_release"]))
assert sha_pattern.fullmatch(str(image_publication["source_commit"]))
image_release = str(image_publication["source_release"]).removeprefix("release/")
assert image_publication["activation_key"] == (
    f"salcapa-{image_release}-image-{str(image_publication['source_commit'])[:8]}"
)

# Image publication intentionally precedes application promotion. The pending
# image must be the immediate successor to the currently accepted application;
# the accepted application remains unchanged until the digest is known and a
# separate deployment activation is validated.
assert accepted_application["operation"] == "deploy_application"
assert accepted_application["target_environment"] == "dev"
assert release_pattern.fullmatch(str(accepted_application["source_release"]))
assert sha_pattern.fullmatch(str(accepted_application["source_commit"]))
assert digest_pattern.fullmatch(str(accepted_application["image_digest"]))

def release_number(value: object) -> tuple[int, int]:
    match = re.fullmatch(r"release/v(?P<major>[0-9]+)[.](?P<minor>[0-9]+)", str(value))
    assert match is not None
    return int(match.group("major")), int(match.group("minor"))

published_version = release_number(image_publication["source_release"])
accepted_version = release_number(accepted_application["source_release"])
if published_version == accepted_version:
    # Deployment-ready: the application activation is bound to the published
    # frozen source and will additionally bind the exact immutable digest.
    assert image_publication["source_commit"] == accepted_application["source_commit"]
else:
    # Publication-staged: ordinarily the next image is the immediate successor.
    # A bounded release gap is allowed only for an exact recorded repair lineage;
    # no generic version skip can qualify an image for publication.
    immediate_successor = (accepted_version[0], accepted_version[1] + 1)
    superseding_successor = (accepted_version[0], accepted_version[1] + 2)
    if (accepted_version, published_version) == ((3, 276), (3, 278)):
        # v3.276 publication was followed by a consumed failed deployment.
        # v3.277 froze but its image request closed before publication after
        # customer copy still promised four reports. Bind this successor to
        # the exact reviewed one-report source and unchanged rollback.
        build = front_matter(BUILD_CONTINUITY)
        continuity = BUILD_CONTINUITY.read_text(encoding="utf-8")
        assert build["current_frozen_release"] == build["candidate_release"] == "v3.278"
        assert build["current_frozen_commit"] == image_publication["source_commit"] == "4a0d3aafb3f387cac43585a4cfafb66df871a713"
        assert "v3277_image_withheld" in continuity
        assert accepted_application["source_commit"] == "7b79b2845aaa6e2bf738e0c115c10b73e4c97dd3"
        assert accepted_application["rollback_release"] == "release/v3.223"
        assert accepted_application["rollback_commit"] == "5dff59b381a0c455f99c6f15d0e2a37c273f4056"
        rollback = "salcapadevb48224acr.azurecr.io/salcapa@sha256:8f5823ef53d08eaa319f8073b00b6d817ab3db5e07b8f55c0dffb72868cd580c"
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
        assert build["deployed_demo_release"] == "v3.223"
    elif (accepted_version, published_version) == ((3, 273), (3, 276)):
        # The v3.273 activation is consumed and rolled back to v3.223.
        # v3.274 failed dependency audit; v3.275 failed CodeQL. Neither
        # withheld source was published. Admit only this exact repair source
        # while preserving the unchanged staged activation and rollback.
        build = front_matter(BUILD_CONTINUITY)
        continuity = BUILD_CONTINUITY.read_text(encoding="utf-8")
        assert build["current_frozen_release"] == "v3.276"
        assert build["candidate_release"] == "v3.276"
        assert build["current_frozen_commit"] == "7b79b2845aaa6e2bf738e0c115c10b73e4c97dd3"
        assert image_publication["source_commit"] == "7b79b2845aaa6e2bf738e0c115c10b73e4c97dd3"
        assert accepted_application["source_commit"] == "3572f2b4cf7c2cb65c772d0a848db7d9e6951944"
        assert accepted_application["activation_key"] == "salcapa-v3.273-application-3572f2b4"
        assert accepted_application["activation_retry_attempt"] == 2
        assert accepted_application["rollback_release"] == "release/v3.223"
        assert accepted_application["rollback_commit"] == "5dff59b381a0c455f99c6f15d0e2a37c273f4056"
        rollback = "salcapadevb48224acr.azurecr.io/salcapa@sha256:8f5823ef53d08eaa319f8073b00b6d817ab3db5e07b8f55c0dffb72868cd580c"
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
        assert build["deployed_demo_release"] == "v3.223"
        assert "v3274_dependency_audit_withheld_before_publication" in continuity
        assert "v3275_codeql_withheld_before_publication" in continuity
    elif (accepted_version, published_version) == ((3, 225), (3, 227)):
        # Frozen v3.226 was withheld before image publication because the
        # generated Word report lacked five graphic descriptions. The reviewed
        # v3.227 source repairs that output while the deployed v3.225 image
        # still retains accepted v3.223 for rollback.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert accepted_application["rollback_release"] == "release/v3.223"
        assert accepted_application["rollback_commit"] == "5dff59b381a0c455f99c6f15d0e2a37c273f4056"
        assert "current_frozen_release: v3.227" in continuity
        assert "current_frozen_commit: 4051de44505bdeb5f29e80292adc81719052feea" in continuity
        assert "candidate_release: v3.227" in continuity
        assert "v3226_superseded_before_publication" in continuity
        assert image_publication["source_commit"] == "4051de44505bdeb5f29e80292adc81719052feea"
    elif (accepted_version, published_version) == ((3, 223), (3, 225)):
        # v3.224 was published but never deployed. The staff review-link
        # repair supersedes that unused image while v3.223 remains accepted.
        # Require the exact frozen successor and recorded rollback lineage.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert accepted_application["rollback_release"] == "release/v3.218"
        assert "current_frozen_release: v3.225" in continuity
        assert "current_frozen_commit: 08f2b45a46949d23455a125d704fa05c9eaeecfc" in continuity
        assert "candidate_release: v3.225" in continuity
        assert "v3224_image_superseded_before_deployment" in continuity
        assert image_publication["source_commit"] == "08f2b45a46949d23455a125d704fa05c9eaeecfc"
    elif (accepted_version, published_version) == ((3, 221), (3, 223)):
        # The v3.221 application activation record remains staged after its
        # protected deployment rolled back to v3.218. The v3.222 image was
        # never published. Require that precise recorded lineage and rollback.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert accepted_application["rollback_release"] == "release/v3.218"
        assert accepted_application["rollback_commit"] == "b6092778f2fdc79c23e43ef998ce8f155a2f225e"
        assert "current_frozen_release: v3.223" in continuity
        assert "current_frozen_commit: 5dff59b381a0c455f99c6f15d0e2a37c273f4056" in continuity
        assert "candidate_release: v3.223" in continuity
        assert "v3221_knowledge_promotion_rolled_back" in continuity
        assert "v3222_superseded_before_image_publication" in continuity
        assert image_publication["source_commit"] == "5dff59b381a0c455f99c6f15d0e2a37c273f4056"
    elif (accepted_version, published_version) == ((3, 218), (3, 223)):
        # v3.221 image publication preceded a protected 103 MB promotion that
        # rolled back; v3.222 froze but failed continuity before image build.
        # Allow only the exact reviewed v3.223 repair source, never a generic
        # version gap or an inference that Member controls are accepted.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert "current_frozen_release: v3.223" in continuity
        assert "current_frozen_commit: 5dff59b381a0c455f99c6f15d0e2a37c273f4056" in continuity
        assert "candidate_release: v3.223" in continuity
        assert "v3221_knowledge_promotion_rolled_back" in continuity
        assert "v3222_superseded_before_image_publication" in continuity
        assert image_publication["source_commit"] == "5dff59b381a0c455f99c6f15d0e2a37c273f4056"
    elif (accepted_version, published_version) == ((3, 218), (3, 221)):
        # The accepted app remains v3.218. Frozen v3.219 and v3.220 each
        # failed release-record CI before an image could be published. Permit
        # only the reviewed v3.221 source after both failures are recorded.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert "current_frozen_release: v3.221" in continuity
        assert "current_frozen_commit: 6e23743a0bcab6eee29530e256246464d791f07d" in continuity
        assert "candidate_release: v3.221" in continuity
        assert "No v3.219 immutable image was built or deployed" in continuity
        assert "No v3.220 immutable image was built or deployed" in continuity
        assert image_publication["source_commit"] == "6e23743a0bcab6eee29530e256246464d791f07d"
    elif (accepted_version, published_version) == ((3, 215), (3, 217)):
        # v3.216 froze the reviewed buyer identity source but its full release
        # CI failed on an obsolete workforce sign-in label assertion. No
        # v3.216 image was published; v3.217 repairs only that smoke check.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert "current_frozen_release: v3.217" in continuity
        assert "current_frozen_commit: 1b0e972946337a45aa4e8b0ec4360913bfbc2779" in continuity
        assert "candidate_release: v3.217" in continuity
        assert "v3216_superseded_before_publication" in continuity
        assert image_publication["source_commit"] == "1b0e972946337a45aa4e8b0ec4360913bfbc2779"
    elif (accepted_version, published_version) == ((3, 210), (3, 215)):
        # v3.214 repaired the scanner worker without promoting the public app.
        # v3.215 freezes the reviewed Level 1A agreement, checkout, receipt,
        # and small-file intake source. None of those Member controls is opened
        # by publishing the image; deployment and live acceptance are separate.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert "current_frozen_release: v3.215" in continuity
        assert "current_frozen_commit: 5d531157db1e920dd7c4b6c19446d3f273745df9" in continuity
        assert "candidate_release: v3.215" in continuity
        assert "v3213_scanner_clean_event_shape_failed" in continuity
        assert "v3215_level1a_image_candidate" in continuity
        assert image_publication["source_commit"] == "5d531157db1e920dd7c4b6c19446d3f273745df9"
    elif (accepted_version, published_version) == ((3, 210), (3, 214)):
        # v3.213 is the running scanner worker, but its fictional Clean event
        # stayed Pending. The reviewed null-details repair is frozen in v3.214;
        # neither v3.211-3.213 became the accepted Member application.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert "current_frozen_release: v3.214" in continuity
        assert "current_frozen_commit: 04b6e6ae47e83dcab9d5c76edb56f95327f1a7fc" in continuity
        assert "candidate_release: v3.214" in continuity
        assert "v3211_superseded_before_publication" in continuity
        assert "v3212_private_scanner_acceptance_failed" in continuity
        assert "v3213_scanner_clean_event_shape_failed" in continuity
        assert image_publication["source_commit"] == "04b6e6ae47e83dcab9d5c76edb56f95327f1a7fc"
    elif (accepted_version, published_version) == ((3, 210), (3, 213)):
        # v3.211 was superseded before publication. The v3.212 image was
        # published only for private scanner acceptance; that test failed and
        # neither release became the accepted Member application. Require the
        # exact recorded repair lineage before allowing this bounded skip.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert "current_frozen_release: v3.213" in continuity
        assert "current_frozen_commit: 7ec414abe94092e631f0a4b7222fd99ce34b7e26" in continuity
        assert "candidate_release: v3.213" in continuity
        assert "v3211_superseded_before_publication" in continuity
        assert "v3212_private_scanner_acceptance_failed" in continuity
        assert image_publication["source_commit"] == "7ec414abe94092e631f0a4b7222fd99ce34b7e26"
    elif (accepted_version, published_version) == ((3, 244), (3, 246)):
        # v3.245 image was published and verified, but its deployment PR
        # remained unmerged. The accepted app still runs v3.244 while the
        # reviewed buyer sign-in repair supersedes that diagnostic image.
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        assert "current_frozen_release: v3.246" in continuity
        assert "current_frozen_commit: f4b0539fc1a155cb1c99819ddbd7b6834ed89b50" in continuity
        assert "candidate_release: v3.246" in continuity
        assert "v3245_image_superseded_before_deployment" in continuity
        assert image_publication["source_commit"] == "f4b0539fc1a155cb1c99819ddbd7b6834ed89b50"
    elif (accepted_version, published_version) == ((3, 287), (3, 289)):
        # The v3.288 image was published, then held before deployment for
        # the Wix member fix. Bind this gap to the verified publication,
        # the approved successor and the unchanged v3.287 activation.
        build = front_matter(BUILD_CONTINUITY)
        assert build["current_frozen_release"] == build["candidate_release"] == "v3.289"
        assert build["current_frozen_commit"] == image_publication["source_commit"] == "981691ca9ade0cec40b56f507a88e061815f9977"
        assert build["deployed_demo_release"] == "v3.287"
        assert build["validation_pr"] == "1474"
        assert build["validation_head"] == "4602f00e9369e0db96240e986c7f6b4248a5abb8"
        assert "v3288_held_for_wix_member_fix" in build["genuine_blockers"]
        lines = BUILD_CONTINUITY.read_text(encoding="utf-8").splitlines()
        records = [line for line in lines if line.startswith("v3288_image_published_held_before_deployment ")]
        assert records == [
            "v3288_image_published_held_before_deployment 6d605eead523b91b183bbf8f4a3409913bfa5e22 49071791498 "
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:3ab3f0f336d3859b75ae3da03c2b168db8f694afe78d86f70d8e757ae19f9546"
        ]
        assert not any("v3288_superseded_before_publication" in line for line in lines)
        assert accepted_application["source_commit"] == "0f43007e88889fd29631f09961b3c40840d2ccb2"
        assert accepted_application["activation_key"] == "salcapa-v3.287-application-0f43007e"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:fe1374186c750fef96e076a506face2ab329c180e098718969340c5d3cc21716"
        assert accepted_application["rollback_release"] == "release/v3.285"
        assert accepted_application["rollback_commit"] == "a62880c99c88af3f4685ab441932f57db91019e6"
        rollback = "salcapadevb48224acr.azurecr.io/salcapa@sha256:6401b52e738b5521a907d2186dac6856c0ab08dc04228aa00dc148267187962a"
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
    elif accepted_version == (3, 292) and published_version in ((3, 294), (3, 295)):
        # Both held-image sequences start from the exact live v3.292 activation.
        build = front_matter(BUILD_CONTINUITY)
        if published_version == (3, 294):
            frozen = "64e673fde4152885e7394881642a7cfc5230ec14"
            assert build["current_frozen_release"] == build["candidate_release"] == "v3.294"
            assert build["validation_pr"] == "1532"
            assert build["validation_head"] == frozen
        else:
            # The alert-only maintenance commit is distinct from its review merge.
            frozen = "a756a7c2e9ef651a46d1ffb5483b232c24dcdb1e"
            assert build["current_frozen_release"] == build["candidate_release"] == "v3.295"
            assert build["validation_pr"] == "1535"
            assert build["validation_head"] == "e0192957976d4ecc195b95800fe5130f41959269"
            assert build["validation_branch"] == "candidate/review-alert-only-v3295"
            prefix = "v3294_image_published_held_before_deployment "
            lines = BUILD_CONTINUITY.read_text(encoding="utf-8").splitlines()
            assert [line for line in lines if line.startswith(prefix)] == [
                prefix + "64e673fde4152885e7394881642a7cfc5230ec14 50237608755 "
                "salcapadevb48224acr.azurecr.io/salcapa@sha256:95069d29d1038336271d234cbff94a973402cdeb925a5fe57af8bbb48e772de7"
            ]
        assert build["current_frozen_commit"] == image_publication["source_commit"] == frozen
        assert build["deployed_demo_release"] == "v3.292"
        held_prefix = "v3293_image_published_held_before_deployment "
        records = [line for line in BUILD_CONTINUITY.read_text(encoding="utf-8").splitlines()
                   if line.startswith(held_prefix)]
        assert records == [
            held_prefix + "11212349175ccec892d58a77194b3afd659e9b7e 50230664388 "
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "4fdd36f8df269184af713520b74681f76cb5a7f72b10ea993d075dd8b1cfeae8"
        ]
        assert accepted_application["source_commit"] == "143fa6f9c02b189e7af7249f5e43bac748134dc4"
        assert accepted_application["activation_key"] == "salcapa-v3.292-application-143fa6f9"
        assert accepted_application["image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
        )
        assert accepted_application["rollback_release"] == "release/v3.290"
        assert accepted_application["rollback_commit"] == "0f4a69c7ac189a4bbd338aa85548b910086f6f97"
        rollback = (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "082c35d881bd380952ebece6aa95ee0fe7e62c6f938dc777c6759f8d1c07e2b7"
        )
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
    elif (accepted_version, published_version) == ((3, 295), (3, 298)):
        # The v3.298 publication is separate from the recorded v3.295 activation
        # and from any retry of its preflight. No application switch is implied.
        build = front_matter(BUILD_CONTINUITY)
        assert build["current_frozen_release"] == build["candidate_release"] == "v3.298"
        assert build["current_frozen_commit"] == image_publication["source_commit"] == "2a38796cf62bfe0a3671684f59ecc29cfc25c1af"
        assert build["validation_head"] == image_publication["source_commit"]
        assert build["validation_pr"] == "1545"
        assert build["validation_base"] == "release/v3.295"
        assert build["validation_branch"] == "candidate/discovery-observation-v3298"
        records = BUILD_CONTINUITY.read_text(encoding="utf-8").splitlines()
        prefix = "v3296_frozen_source_image_request_held "
        assert [line for line in records if line.startswith(prefix)] == [
            prefix + "2a736bf676a48dd59ab281a8bc858441fb18713a 50310380029 1542"
        ]
        assert accepted_application["source_commit"] == "a756a7c2e9ef651a46d1ffb5483b232c24dcdb1e"
        assert accepted_application["activation_key"] == "salcapa-v3.295-application-a756a7c2"
        assert accepted_application["image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "e8bb3536d3086742fcc16d0fc482d053e4256966360ee62b6f2bb490bbd2d2ea"
        )
        assert accepted_application["rollback_release"] == "release/v3.292"
        assert accepted_application["rollback_commit"] == "143fa6f9c02b189e7af7249f5e43bac748134dc4"
        rollback = (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
        )
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
    elif (accepted_version, published_version) == ((3, 295), (3, 299)):
        build = front_matter(BUILD_CONTINUITY)
        assert build["current_frozen_release"] == build["candidate_release"] == "v3.299"
        assert build["current_frozen_commit"] == image_publication["source_commit"] == "9c88557e53660856383cb032a2e581dcffd53397"
        assert build["validation_head"] == image_publication["source_commit"]
        assert build["validation_pr"] == "1558"
        assert build["validation_base"] == "release/v3.298"
        assert build["validation_branch"] == "candidate/discovery-observation-v3299"
        records = BUILD_CONTINUITY.read_text(encoding="utf-8").splitlines()
        prefix = "v3298_image_published_held_before_deployment "
        assert [line for line in records if line.startswith(prefix)] == [
            prefix + "2a38796cf62bfe0a3671684f59ecc29cfc25c1af 50320332557 "
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "f5b5d690fb0806090f54ff634863e894daae9937a0669cffd6651035ea6d2030"
        ]
        assert accepted_application["activation_retry_attempt"] == 2
        assert accepted_application["source_commit"] == "a756a7c2e9ef651a46d1ffb5483b232c24dcdb1e"
        assert accepted_application["activation_key"] == "salcapa-v3.295-application-a756a7c2"
        assert accepted_application["image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "e8bb3536d3086742fcc16d0fc482d053e4256966360ee62b6f2bb490bbd2d2ea"
        )
        assert accepted_application["rollback_release"] == "release/v3.292"
        assert accepted_application["rollback_commit"] == "143fa6f9c02b189e7af7249f5e43bac748134dc4"
        rollback = (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
        )
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
    elif (accepted_version, published_version) == ((3, 295), (3, 300)):
        build = front_matter(BUILD_CONTINUITY)
        assert build["current_frozen_release"] == build["candidate_release"] == "v3.300"
        assert build["current_frozen_commit"] == image_publication["source_commit"] == "18940fe21eb860df8620fcbfd7cef454647bc335"
        assert build["validation_head"] == image_publication["source_commit"]
        assert build["validation_pr"] == "1561"
        assert build["validation_base"] == "release/v3.299"
        assert build["validation_branch"] == "candidate/material-review-learning-v3300"
        records = BUILD_CONTINUITY.read_text(encoding="utf-8").splitlines()
        prefix = "v3300_learning_source_lineage "
        assert [line for line in records if line.startswith(prefix)] == [
            prefix + "9c88557e53660856383cb032a2e581dcffd53397 1556 caa9b74a85198e562a412e5f1c93721fa8268a21"
        ]
        assert accepted_application["activation_retry_attempt"] == 2
        assert accepted_application["source_commit"] == "a756a7c2e9ef651a46d1ffb5483b232c24dcdb1e"
        assert accepted_application["activation_key"] == "salcapa-v3.295-application-a756a7c2"
        assert accepted_application["image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "e8bb3536d3086742fcc16d0fc482d053e4256966360ee62b6f2bb490bbd2d2ea"
        )
        assert accepted_application["rollback_release"] == "release/v3.292"
        assert accepted_application["rollback_commit"] == "143fa6f9c02b189e7af7249f5e43bac748134dc4"
        rollback = (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
        )
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
    elif (accepted_version, published_version) == ((3, 295), (3, 302)):
        build = front_matter(BUILD_CONTINUITY)
        assert build["current_frozen_release"] == build["candidate_release"] == "v3.302"
        assert build["current_frozen_commit"] == image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert build["validation_head"] == image_publication["source_commit"]
        assert build["validation_pr"] == "1570"
        assert build["validation_base"] == "release/v3.300"
        assert build["validation_branch"] == "candidate/material-review-learning-v3301-image-fix"
        records = BUILD_CONTINUITY.read_text(encoding="utf-8").splitlines()
        prefix = "v3302_archive_source_lineage "
        assert [line for line in records if line.startswith(prefix)] == [
            prefix + "18940fe21eb860df8620fcbfd7cef454647bc335 1570 1c2c8613a791b67d3f10d2ce505825b6d706ae61 a773f950975752a5e7823872716ff07ee5a900d45e0de576046d04838b0ceeab"
        ]
        assert accepted_application["activation_retry_attempt"] == 2
        assert accepted_application["source_commit"] == "a756a7c2e9ef651a46d1ffb5483b232c24dcdb1e"
        assert accepted_application["activation_key"] == "salcapa-v3.295-application-a756a7c2"
        assert accepted_application["image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "e8bb3536d3086742fcc16d0fc482d053e4256966360ee62b6f2bb490bbd2d2ea"
        )
        assert accepted_application["rollback_release"] == "release/v3.292"
        assert accepted_application["rollback_commit"] == "143fa6f9c02b189e7af7249f5e43bac748134dc4"
        rollback = (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
        )
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
    elif (accepted_version, published_version) == ((3, 299), (3, 302)):
        # v3.299 uses its separate publication and retains the v3.292 rollback.
        build = front_matter(BUILD_CONTINUITY)
        assert build["current_frozen_release"] == build["candidate_release"] == "v3.302"
        assert build["current_frozen_commit"] == image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3299-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.299"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "9c88557e53660856383cb032a2e581dcffd53397"
        assert accepted_application["activation_key"] == "salcapa-v3.299-application-9c88557e"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:2e79de20cf9ba12aa1f280fafdc7efe8e0a5ed6c1795daa6d30c3bc653413c14"
        assert accepted_application["rollback_release"] == "release/v3.292"
        assert accepted_application["rollback_commit"] == "143fa6f9c02b189e7af7249f5e43bac748134dc4"
        rollback = (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:"
            "9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
        )
        assert accepted_application["rollback_image_digest"] == rollback
        assert accepted_application["previous_application_image_digest"] == rollback
        assert accepted_application["previous_worker_image_digest"] == rollback
    elif (accepted_version, published_version) == ((3, 304), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3304-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.304"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "55a46960f972a058be4390fa045298a4f310530e"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.304-application-55a46960"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:aac826b7884769523e52cd90312e428a6d2365112e95d60413e5a1817072c6c2"
        assert accepted_application["rollback_release"] == "release/v3.299"
        assert accepted_application["rollback_commit"] == "9c88557e53660856383cb032a2e581dcffd53397"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:2e79de20cf9ba12aa1f280fafdc7efe8e0a5ed6c1795daa6d30c3bc653413c14"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 305), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3305-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.305"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "0a434ac2ed389cdf1a00fd5faec67f619efa6f7e"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.305-application-0a434ac2"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:ee66238433d96a2d2d1eb377ac383ce7521e9bca2866cf6632fd47c95b7ef8d8"
        assert accepted_application["rollback_release"] == "release/v3.304"
        assert accepted_application["rollback_commit"] == "55a46960f972a058be4390fa045298a4f310530e"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:aac826b7884769523e52cd90312e428a6d2365112e95d60413e5a1817072c6c2"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 341), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3341-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.341"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "178a17488e326904530bfaefcbfcda4ebf70631d"
        assert separate_publication["activation_key"] == "salcapa-v3.341-image-178a1748"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.341-application-178a1748"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:0126b2b04ba4dd0b157862beec245b9c0f1f77765cf29c124c00812dab8d47c9"
        assert accepted_application["rollback_release"] == "release/v3.340"
        assert accepted_application["rollback_commit"] == "f3d569e9736ba8f03cb1fd3e8bff0a0ff0daf5c0"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:2d83f69671cf3535280e8a8ad8d04745807a847e10dfda836b0f0950f613b992"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 342), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3342-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.342"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "f1f8498e83f3087a6ea86bf21bb6dfc78cccba6e"
        assert separate_publication["activation_key"] == "salcapa-v3.342-image-f1f8498e"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.342-application-f1f8498e"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:20db93c803554fc25d3994c36012280454fa648afccb1287c80973c603e04bc8"
        assert accepted_application["rollback_release"] == "release/v3.341"
        assert accepted_application["rollback_commit"] == "178a17488e326904530bfaefcbfcda4ebf70631d"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:0126b2b04ba4dd0b157862beec245b9c0f1f77765cf29c124c00812dab8d47c9"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 343), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3343-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.343"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "abb1129c48f22d018771bb44fc7d59f84a0ce62f"
        assert separate_publication["activation_key"] == "salcapa-v3.343-image-abb1129c"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.343-application-abb1129c"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:09e5cb952514558e969c6f81bd392522aafc72af152c9e58c3b1c459c5ec9bea"
        assert accepted_application["rollback_release"] == "release/v3.342"
        assert accepted_application["rollback_commit"] == "f1f8498e83f3087a6ea86bf21bb6dfc78cccba6e"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:20db93c803554fc25d3994c36012280454fa648afccb1287c80973c603e04bc8"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 340), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3340-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.340"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "f3d569e9736ba8f03cb1fd3e8bff0a0ff0daf5c0"
        assert separate_publication["activation_key"] == "salcapa-v3.340-image-f3d569e9"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.340-application-f3d569e9"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:2d83f69671cf3535280e8a8ad8d04745807a847e10dfda836b0f0950f613b992"
        assert accepted_application["rollback_release"] == "release/v3.339"
        assert accepted_application["rollback_commit"] == "40d23f70ad0d86d4345a1a07b9bcc248e5aa8f9f"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:9b751a35d2de15d87565654156d2a2a9585655dd9e11f4e62a299da195f90842"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 339), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3339-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.339"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "40d23f70ad0d86d4345a1a07b9bcc248e5aa8f9f"
        assert separate_publication["activation_key"] == "salcapa-v3.339-image-40d23f70"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.339-application-40d23f70"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9b751a35d2de15d87565654156d2a2a9585655dd9e11f4e62a299da195f90842"
        assert accepted_application["rollback_release"] == "release/v3.338"
        assert accepted_application["rollback_commit"] == "bd41e13f2e03b73909737afe22146340ff9f1a09"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:5250d73b9b5c88094fd5cd569d10eb1bc677a381fb2feea015cbcd4ad681992c"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 338), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3338-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.338"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "bd41e13f2e03b73909737afe22146340ff9f1a09"
        assert separate_publication["activation_key"] == "salcapa-v3.338-image-bd41e13f"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.338-application-bd41e13f"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:5250d73b9b5c88094fd5cd569d10eb1bc677a381fb2feea015cbcd4ad681992c"
        assert accepted_application["rollback_release"] == "release/v3.337"
        assert accepted_application["rollback_commit"] == "9c8fc9bc39201886711383ca99b8d201771be4e2"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:06fd0566d17f9e1c92cfb500469936646503786769dddddee520a0a00105a72d"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 337), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3337-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.337"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "9c8fc9bc39201886711383ca99b8d201771be4e2"
        assert separate_publication["activation_key"] == "salcapa-v3.337-image-9c8fc9bc"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.337-application-9c8fc9bc"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:06fd0566d17f9e1c92cfb500469936646503786769dddddee520a0a00105a72d"
        assert accepted_application["rollback_release"] == "release/v3.336"
        assert accepted_application["rollback_commit"] == "609f9b3849ef6223371f44e9a0c136f7a12a6ce6"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:df232962c9b6a264ba0fdeba739da7ba06ff5cad33a1423d5f97e1c99dabb03a"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 336), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3336-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.336"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "609f9b3849ef6223371f44e9a0c136f7a12a6ce6"
        assert separate_publication["activation_key"] == "salcapa-v3.336-image-609f9b38"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.336-application-609f9b38"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:df232962c9b6a264ba0fdeba739da7ba06ff5cad33a1423d5f97e1c99dabb03a"
        assert accepted_application["rollback_release"] == "release/v3.335"
        assert accepted_application["rollback_commit"] == "eec63297bc2f2f91668d1608cbd2cf98c0508a6d"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:380308f1f5b535171dd262d40dfb9f747f5be90f70f50061c1407a341d36045e"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 335), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3335-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.335"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "eec63297bc2f2f91668d1608cbd2cf98c0508a6d"
        assert separate_publication["activation_key"] == "salcapa-v3.335-image-eec63297"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.335-application-eec63297"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:380308f1f5b535171dd262d40dfb9f747f5be90f70f50061c1407a341d36045e"
        assert accepted_application["rollback_release"] == "release/v3.334"
        assert accepted_application["rollback_commit"] == "1077a56440ed6c4ef87dd9d6428c11c190ec0f90"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:dd5b37831ae96606d2a28a3e7098717916a88b9e1ef10c7fcd443fc6a1c44213"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 334), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3334-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.334"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "1077a56440ed6c4ef87dd9d6428c11c190ec0f90"
        assert separate_publication["activation_key"] == "salcapa-v3.334-image-1077a564"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.334-application-1077a564"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:dd5b37831ae96606d2a28a3e7098717916a88b9e1ef10c7fcd443fc6a1c44213"
        assert accepted_application["rollback_release"] == "release/v3.333"
        assert accepted_application["rollback_commit"] == "f1f10889671081ce8bd6f6f09975030179a343ef"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:6e3f801066cba68036ff2eef2bda2eb5749c5d964bc61d56652f7c787f7105cc"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 333), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3333-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.333"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "f1f10889671081ce8bd6f6f09975030179a343ef"
        assert separate_publication["activation_key"] == "salcapa-v3.333-image-f1f10889"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.333-application-f1f10889"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:6e3f801066cba68036ff2eef2bda2eb5749c5d964bc61d56652f7c787f7105cc"
        assert accepted_application["rollback_release"] == "release/v3.332"
        assert accepted_application["rollback_commit"] == "0eca5abed3ec13da24afe01a8c2b759b7cedb407"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:8d528e6d5fab71049c1a39513e07d5e60048463c545e2f1035eeb906fb6400c2"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 332), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3332-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.332"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "0eca5abed3ec13da24afe01a8c2b759b7cedb407"
        assert separate_publication["activation_key"] == "salcapa-v3.332-image-0eca5abe"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.332-application-0eca5abe"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:8d528e6d5fab71049c1a39513e07d5e60048463c545e2f1035eeb906fb6400c2"
        assert accepted_application["rollback_release"] == "release/v3.331"
        assert accepted_application["rollback_commit"] == "05fcc8cbc77842933b4a5a5b4ec7f3c77fe12a15"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:0f30f16c95ca5566127211a0c8db90f63a268fea515dc156bcbc1a344a3d6239"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 331), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3331-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.331"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "05fcc8cbc77842933b4a5a5b4ec7f3c77fe12a15"
        assert separate_publication["activation_key"] == "salcapa-v3.331-image-05fcc8cb"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.331-application-05fcc8cb"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:0f30f16c95ca5566127211a0c8db90f63a268fea515dc156bcbc1a344a3d6239"
        assert accepted_application["rollback_release"] == "release/v3.330"
        assert accepted_application["rollback_commit"] == "a94c1126fd4f59e45355363156d2a6dbe704799d"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:ce8e363eb78474a5c9f79616cc7e204ef83e2f21c03914af757377030b3d0114"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 330), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3330-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.330"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "a94c1126fd4f59e45355363156d2a6dbe704799d"
        assert separate_publication["activation_key"] == "salcapa-v3.330-image-a94c1126"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.330-application-a94c1126"
        assert accepted_application["activation_retry_attempt"] == 2
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:ce8e363eb78474a5c9f79616cc7e204ef83e2f21c03914af757377030b3d0114"
        assert accepted_application["rollback_release"] == "release/v3.328"
        assert accepted_application["rollback_commit"] == "86cf16ab179a3cb481e5ebfce6aecf8a251332f6"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:2e7e6c7198daf15c0b26e8030883bec7682417f1943ea4a201a3fe13c4af41eb"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 328), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3328-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.328"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "86cf16ab179a3cb481e5ebfce6aecf8a251332f6"
        assert separate_publication["activation_key"] == "salcapa-v3.328-image-86cf16ab"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.328-application-86cf16ab"
        assert accepted_application["activation_retry_attempt"] == 2
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:2e7e6c7198daf15c0b26e8030883bec7682417f1943ea4a201a3fe13c4af41eb"
        assert accepted_application["rollback_release"] == "release/v3.327"
        assert accepted_application["rollback_commit"] == "4617ebb4a364682fceed858e5321b50a10028d4c"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:af2d6c540c72cc0dceb8386dc9eb3fe451ddf3578ba526154ab0e345a9cf1728"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 327), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3327-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.327"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "4617ebb4a364682fceed858e5321b50a10028d4c"
        assert separate_publication["activation_key"] == "salcapa-v3.327-image-4617ebb4"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.327-application-4617ebb4"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:af2d6c540c72cc0dceb8386dc9eb3fe451ddf3578ba526154ab0e345a9cf1728"
        assert accepted_application["rollback_release"] == "release/v3.326"
        assert accepted_application["rollback_commit"] == "5330a221b2f6d1553079c2323591e04e9b9619c3"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:1deb008e65666447f0d4933eb2bbb9e5039ed19d358d785c64d22e7a0baad2d3"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 326), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3326-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.326"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "5330a221b2f6d1553079c2323591e04e9b9619c3"
        assert separate_publication["activation_key"] == "salcapa-v3.326-image-5330a221"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.326-application-5330a221"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:1deb008e65666447f0d4933eb2bbb9e5039ed19d358d785c64d22e7a0baad2d3"
        assert accepted_application["rollback_release"] == "release/v3.325"
        assert accepted_application["rollback_commit"] == "1eef2e0b28dd0918bc88b35b5d4d1cd31af9e899"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:bb0cc8f729dfc2443da5399efba31407fe9bcd9fdb9c3579f1913a10103541ee"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 325), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3325-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.325"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "1eef2e0b28dd0918bc88b35b5d4d1cd31af9e899"
        assert separate_publication["activation_key"] == "salcapa-v3.325-image-1eef2e0b"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.325-application-1eef2e0b"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:bb0cc8f729dfc2443da5399efba31407fe9bcd9fdb9c3579f1913a10103541ee"
        assert accepted_application["rollback_release"] == "release/v3.324"
        assert accepted_application["rollback_commit"] == "bead50c33831b519dc39db1f23c1440207c936d8"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:516385b0df17869cfba17f9ddd0e5727a97bb942c5aefebcc0dff541663f2f18"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 324), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3324-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.324"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "bead50c33831b519dc39db1f23c1440207c936d8"
        assert separate_publication["activation_key"] == "salcapa-v3.324-image-bead50c3"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.324-application-bead50c3"
        assert "activation_retry_attempt" not in accepted_application
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:516385b0df17869cfba17f9ddd0e5727a97bb942c5aefebcc0dff541663f2f18"
        assert accepted_application["rollback_release"] == "release/v3.323"
        assert accepted_application["rollback_commit"] == "ccf5c0473a386b36f73229dae102f457f923a275"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:f3a4c1dc4677778a183e5874538a3a52168b571e924c9d0b55ff02406bea075a"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 323), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3323-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.323"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "ccf5c0473a386b36f73229dae102f457f923a275"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.323-application-ccf5c047"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:f3a4c1dc4677778a183e5874538a3a52168b571e924c9d0b55ff02406bea075a"
        assert accepted_application["rollback_release"] == "release/v3.318"
        assert accepted_application["rollback_commit"] == "b41f0f3211a85aacf79b1b5f2726fbbd53434c24"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:7c3c04f42ef02321168251f5cf9b132f9f6471f1f8cf06e81214f8f511e22078"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 318), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3318-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.318"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "b41f0f3211a85aacf79b1b5f2726fbbd53434c24"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.318-application-b41f0f32"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:7c3c04f42ef02321168251f5cf9b132f9f6471f1f8cf06e81214f8f511e22078"
        assert accepted_application["rollback_release"] == "release/v3.316"
        assert accepted_application["rollback_commit"] == "30ad75c4d0b3430a1050c7b5f99fc10d270db684"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:2eeba10b1e7cabf4318b6d22dc13bdbf20740234e0ac3b596fa3f154f8406b8e"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 316), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3316-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.316"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "30ad75c4d0b3430a1050c7b5f99fc10d270db684"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.316-application-30ad75c4"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:2eeba10b1e7cabf4318b6d22dc13bdbf20740234e0ac3b596fa3f154f8406b8e"
        assert accepted_application["rollback_release"] == "release/v3.315"
        assert accepted_application["rollback_commit"] == "4c0ae592b276341aed8734e01b253f37273133f6"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:fc9d4f360fa2e0fb3158d9d56f83c437e1e229584ee034e65b28ba353958e323"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 315), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3315-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.315"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "4c0ae592b276341aed8734e01b253f37273133f6"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.315-application-4c0ae592"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:fc9d4f360fa2e0fb3158d9d56f83c437e1e229584ee034e65b28ba353958e323"
        assert accepted_application["rollback_release"] == "release/v3.314"
        assert accepted_application["rollback_commit"] == "167299d88f47a55929f630ce47967138f6c50117"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:717a8185dbd5e858734fc2bb3caa8caf1c502188a4b609d56bf8a8c92abb1625"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 314), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3314-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.314"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "167299d88f47a55929f630ce47967138f6c50117"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.314-application-167299d8"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:717a8185dbd5e858734fc2bb3caa8caf1c502188a4b609d56bf8a8c92abb1625"
        assert accepted_application["rollback_release"] == "release/v3.313"
        assert accepted_application["rollback_commit"] == "0c732c81e8593a89cdc2a0fc63af0448c7ea5b46"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:5ba97191cc310817115b72802b519b0efda55f75029bdf2cb589b94fa3c5df23"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 313), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3313-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.313"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "0c732c81e8593a89cdc2a0fc63af0448c7ea5b46"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.313-application-0c732c81"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:5ba97191cc310817115b72802b519b0efda55f75029bdf2cb589b94fa3c5df23"
        assert accepted_application["rollback_release"] == "release/v3.312"
        assert accepted_application["rollback_commit"] == "372f9bd4ca2892349dbdadb1a1691e3fa88668c3"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:dc338ae145fe33b614d3ebccba630df3489da31d9556b2d3313f86c16727f42e"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 312), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3312-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.312"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "372f9bd4ca2892349dbdadb1a1691e3fa88668c3"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.312-application-372f9bd4"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:dc338ae145fe33b614d3ebccba630df3489da31d9556b2d3313f86c16727f42e"
        assert accepted_application["rollback_release"] == "release/v3.311"
        assert accepted_application["rollback_commit"] == "3273ed57c760b08d6fd3315b7cc5c42c79116ad7"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:9547a7d72fb21c44cf579312da30ae182c7788f60a5077a42d8909c8d341d08b"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 311), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3311-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.311"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "3273ed57c760b08d6fd3315b7cc5c42c79116ad7"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.311-application-3273ed57"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9547a7d72fb21c44cf579312da30ae182c7788f60a5077a42d8909c8d341d08b"
        assert accepted_application["rollback_release"] == "release/v3.310"
        assert accepted_application["rollback_commit"] == "2e2092ddefc481ca5f4d9b1e590de468168d0f86"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:a78ad8b86faf6ccba330e7e8726e804374cd1b253d3ca6ea1bfc4c080b7d196e"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 310), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3310-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.310"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "2e2092ddefc481ca5f4d9b1e590de468168d0f86"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.310-application-2e2092dd"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:a78ad8b86faf6ccba330e7e8726e804374cd1b253d3ca6ea1bfc4c080b7d196e"
        assert accepted_application["rollback_release"] == "release/v3.309"
        assert accepted_application["rollback_commit"] == "8834be169d68f1e5d0f31d335a7a0b036102c44e"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:a1eb60b353aecd0b455cb1a60c42c87f1cf4d27fdc29f88318d686ba93a4824d"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 309), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3309-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.309"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "8834be169d68f1e5d0f31d335a7a0b036102c44e"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.309-application-8834be16"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:a1eb60b353aecd0b455cb1a60c42c87f1cf4d27fdc29f88318d686ba93a4824d"
        assert accepted_application["rollback_release"] == "release/v3.307"
        assert accepted_application["rollback_commit"] == "69677172744aaa9f7dac0bfce3d7e34beaa55935"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:70ff64c3a0523a22016be2cfe75a527d9f09e97b96643c5da09613a653bad859"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif (accepted_version, published_version) == ((3, 307), (3, 302)):
        separate_publication = load_json(IMAGE_PUBLICATION.with_name("image-v3307-dev.json"))
        assert separate_publication["operation"] == "publish_image"
        assert separate_publication["target_environment"] == accepted_application["target_environment"] == "dev"
        assert separate_publication["source_release"] == accepted_application["source_release"] == "release/v3.307"
        assert separate_publication["source_commit"] == accepted_application["source_commit"] == "69677172744aaa9f7dac0bfce3d7e34beaa55935"
        assert image_publication["source_commit"] == "1c2c8613a791b67d3f10d2ce505825b6d706ae61"
        assert accepted_application["activation_key"] == "salcapa-v3.307-application-69677172"
        assert accepted_application["image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:70ff64c3a0523a22016be2cfe75a527d9f09e97b96643c5da09613a653bad859"
        assert accepted_application["rollback_release"] == "release/v3.305"
        assert accepted_application["rollback_commit"] == "0a434ac2ed389cdf1a00fd5faec67f619efa6f7e"
        assert accepted_application["rollback_image_digest"] == accepted_application["previous_application_image_digest"] == (
            "salcapadevb48224acr.azurecr.io/salcapa@sha256:ee66238433d96a2d2d1eb377ac383ce7521e9bca2866cf6632fd47c95b7ef8d8"
        )
        assert accepted_application["previous_worker_image_digest"] == "salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48"
    elif published_version == superseding_successor:
        continuity = (ROOT / "docs" / "build-continuity.md").read_text(encoding="utf-8")
        skipped = f"v{immediate_successor[0]}.{immediate_successor[1]}"
        published = f"v{published_version[0]}.{published_version[1]}"
        # The skipped branch was frozen, but the accepted runtime can remain
        # two versions behind while a blocking repair supersedes that branch.
        if skipped == "v3.177":
            assert "current_frozen_release: v3.176" in continuity
            assert "v3.177_abandoned_before_publication" in continuity
        else:
            assert f"current_frozen_release: {skipped}" in continuity
        assert f"candidate_release: {published}" in continuity
        assert f"{skipped.replace('.', '')}_superseded_before_publication" in continuity
    else:
        assert published_version == immediate_successor
    assert image_publication["source_commit"] != accepted_application["source_commit"]

# The current accepted activation must itself retain a distinct, structurally
# valid rollback release while the successor image is being published.
assert release_pattern.fullmatch(str(accepted_application["rollback_release"]))
assert sha_pattern.fullmatch(str(accepted_application["rollback_commit"]))
assert digest_pattern.fullmatch(str(accepted_application["rollback_image_digest"]))
assert accepted_application["rollback_release"] != accepted_application["source_release"]
assert accepted_application["rollback_commit"] != accepted_application["source_commit"]
assert accepted_application["rollback_image_digest"] != accepted_application["image_digest"]

for forbidden in ("password", "client_secret", "access_token", "connection_string"):
    assert not re.search(rf'(?i)"{forbidden}"\s*:', CONTRACT.read_text(encoding="utf-8"))

print(
    "Exact frozen v3.109 reference-image lineage passed; newer image publication "
    "is bound to the currently frozen governed release without altering historical evidence."
)
