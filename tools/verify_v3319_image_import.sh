#!/usr/bin/env bash
set -euo pipefail

work="${1:?Provide an isolated working directory}"
activation=deploy/azure/activations/image-v3319-verified-import-dev.json
source=48ba4798182b14ec8efec9b39c593df78ec20dd2
digest=sha256:31d51bc9547ae6991bf00f96da14341699f51884c25374452fe08a032ebe15f3
artifact=17474820654
run=50884533351
zip_sha=e6472cb244068aa782b6422578758d86d51c413d9399c8c516fe4fd2d603337f
archive_sha=0758c9e86b15161c43de2ae673695ed575790170376e6b16fa9229275325dd5d

test "$GITHUB_REPOSITORY" = Salus-Solutions-LLC/salus-thira-command
jq -e --arg source "$source" --arg digest "$digest" --arg zip "$zip_sha" --arg tar "$archive_sha" \
  --argjson artifact "$artifact" --argjson run "$run" '. == {
  schema_version: 1, operation: "import_verified_image", target_environment: "dev", repository: "salcapa",
  location: "southcentralus", unique_suffix: "b48224", source_release: "release/v3.319",
  source_commit: $source, approval_record: "MD-APPROVAL-AZURE-LEAN-20260904", verification_run: $run,
  artifact_id: $artifact, artifact_sha256: $zip, archive_sha256: $tar, manifest_digest: $digest
}' "$activation" >/dev/null
test "$(gh api "repos/$GITHUB_REPOSITORY/git/ref/heads/release/v3.319" --jq .object.sha)" = "$source"
gh api "repos/$GITHUB_REPOSITORY/actions/runs/$run" | jq -e '
  .conclusion == "success" and .head_sha == "cb489dfc347e0bc655a3aa79a15db2e413229195" and
  .head_branch == "build-proof/salcapa-v3319-48ba479"' >/dev/null
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$artifact" | \
  jq -e --arg d "sha256:$zip_sha" --argjson run "$run" '
    .expired == false and .digest == $d and .workflow_run.id == $run and
    .name == "salcapa-v3319-48ba479-verified-image"' >/dev/null

mkdir -p "$work"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$artifact/zip" > "$work/proof.zip"
printf '%s  %s\n' "$zip_sha" "$work/proof.zip" | sha256sum -c -
unzip -p "$work/proof.zip" salcapa-v3319-48ba479-image.tar > "$work/image.tar"
printf '%s  %s\n' "$archive_sha" "$work/image.tar" | sha256sum -c -
tar --extract --no-same-owner --file "$work/image.tar" --directory "$work" image
printf '%s  %s\n' "${digest#sha256:}" "$work/image/manifest.json" | sha256sum -c -
config="$(jq -er '.config.digest | select(test("^sha256:[a-f0-9]{64}$"))' "$work/image/manifest.json")"
printf '%s  %s\n' "${config#sha256:}" "$work/image/${config#sha256:}" | sha256sum -c -
jq -e --arg sha "$source" '.architecture == "amd64" and .os == "linux" and
  .config.Labels["org.opencontainers.image.revision"] == $sha and
  .config.Labels["org.opencontainers.image.version"] == "3.319"' "$work/image/${config#sha256:}" >/dev/null
printf 'APPROVED_ARTIFACT_VERIFIED=%s\n' "$digest"
