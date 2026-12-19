#!/usr/bin/env bash
set -euo pipefail

app=salcapa-dev-b48224
group=rg-salcapa-dev
host=https://salcapa.salus.solutions
source=55a46960f972a058be4390fa045298a4f310530e
candidate=salcapadevb48224acr.azurecr.io/salcapa@sha256:aac826b7884769523e52cd90312e428a6d2365112e95d60413e5a1817072c6c2
baseline=salcapadevb48224acr.azurecr.io/salcapa@sha256:2e79de20cf9ba12aa1f280fafdc7efe8e0a5ed6c1795daa6d30c3bc653413c14
worker=salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48
guard=tools/verify_urgent_promotion_settings.py
marker="$RUNNER_TEMP/v3304-urgent-switch-started"
flag=SALUS_OBSERVATION_URGENT

test "$AZURE_RESOURCE_GROUP" = "$group"
test "$SOURCE_COMMIT" = "$source"
test "$IMAGE_DIGEST" = "$candidate"
test "$ROLLBACK_IMAGE" = "$baseline"
test "$PREVIOUS_WORKER_IMAGE" = "$worker"
test "$(az account show --query id --output tsv)" = "$AZURE_SUBSCRIPTION_ID"

check_runtime() {
  curl --fail --silent --show-error --max-time 25 "$host/api/system/mode" |
    jq -e --arg version "$1" '.version == $version and .auth_mode == "oidc" and
      .restore_enabled == false and .level1a_purchase_available == false' >/dev/null
  curl --fail --silent --show-error --max-time 25 "$host/health/ready" |
    jq -e '.ready == true' >/dev/null
}

case "${1:-}" in
  promote)
    test "$GITHUB_RUN_ATTEMPT" = 1
    test "$(git -C frozen-release rev-parse HEAD)" = "$source"
    test ! -e "$marker"
    check_runtime 3.299
    python "$guard" before "$baseline"
    (set -o noclobber; : > "$marker")
    az containerapp update --resource-group "$group" --name "$app" \
      --image "$candidate" --set-env-vars "$flag=enabled" --only-show-errors --output none
    python "$guard" after "$candidate"
    ;;
  verify)
    test -f "$marker"
    for asset in app.js observation-alert.js observation-alert.css; do
      case "$asset" in
        app.js) version=3.304 ;;
        observation-alert.js) version=3 ;;
        observation-alert.css) version=2 ;;
      esac
      curl --fail --silent --show-error --max-time 25 "$host/static/$asset?v=$version" \
        --output "$RUNNER_TEMP/v3304-$asset"
      cmp "frozen-release/static/$asset" "$RUNNER_TEMP/v3304-$asset"
    done
    for route in api/admin/discovery api/salcapa/observation-alert api/salcapa/observation-wait; do
      status="$(curl --silent --show-error --max-time 20 --output /dev/null --write-out '%{http_code}' "$host/$route")"
      test "$status" = 401
    done
    check_runtime 3.304
    python "$guard" after "$candidate"
    echo "OBSERVATION_URGENT_RECEIVER_RELEASE_AND_PUBLIC_BOUNDARIES_VERIFIED"
    ;;
  rollback)
    if ! test -f "$marker"; then
      echo "OBSERVATION_URGENT_NO_IMAGE_SWITCH"
      exit 0
    fi
    uri="https://management.azure.com/subscriptions/$AZURE_SUBSCRIPTION_ID/resourceGroups/$group/providers/Microsoft.App/containerApps/$app?api-version=2025-07-01"
    container="$(az rest --method get --url "$uri" --query 'properties.template.containers[0]' --only-show-errors --output json)"
    image="$(jq -er '.image' <<< "$container")"
    case "$image" in
      "$candidate")
        jq -e --arg flag "$flag" '[.env[] | select(.name==$flag)] | length==1 and .[0].value=="enabled" and .[0].secretRef==null' <<< "$container" >/dev/null
        az containerapp update --resource-group "$group" --name "$app" \
          --image "$baseline" --remove-env-vars "$flag" --only-show-errors --output none
        ;;
      "$baseline") ;;
      *) echo "Unexpected live image. Rollback requires review." >&2; exit 1 ;;
    esac
    python "$guard" rollback "$baseline"
    check_runtime 3.299
    echo "OBSERVATION_URGENT_ROLLBACK_VERIFIED"
    ;;
  *) echo "Invalid urgent receiver operation." >&2; exit 2 ;;
esac
