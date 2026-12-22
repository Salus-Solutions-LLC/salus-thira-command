#!/usr/bin/env bash
set -euo pipefail

app=salcapa-dev-b48224
group=rg-salcapa-dev
host=https://salcapa.salus.solutions
guard=tools/verify_discovery_promotion_settings.py
source=9c88557e53660856383cb032a2e581dcffd53397
candidate=salcapadevb48224acr.azurecr.io/salcapa@sha256:2e79de20cf9ba12aa1f280fafdc7efe8e0a5ed6c1795daa6d30c3bc653413c14
baseline=salcapadevb48224acr.azurecr.io/salcapa@sha256:9410eb97b4f5f675a5886712f74dd3fb5f6c263eaccd22c97d1ef9d9b26aea48
switch_marker="$RUNNER_TEMP/salcapa-v3299-image-switch-started"

test "$AZURE_RESOURCE_GROUP" = "$group"
test "$SOURCE_COMMIT" = "$source"
test "$IMAGE_DIGEST" = "$candidate"
test "$ROLLBACK_IMAGE" = "$baseline"
test "$PREVIOUS_WORKER_IMAGE" = "$baseline"
test "$(az account show --query id --output tsv)" = "$AZURE_SUBSCRIPTION_ID"
export RESOURCE_GROUP="$group"
export BASELINE_COMMIT=143fa6f9c02b189e7af7249f5e43bac748134dc4
export BASELINE_IMAGE="$baseline"

case "${1:-}" in
  promote)
    test "$GITHUB_RUN_ATTEMPT" = 1
    test "$(git -C frozen-release rev-parse HEAD)" = "$source"
    test ! -e "$switch_marker"
    budget_url="https://management.azure.com/subscriptions/$AZURE_SUBSCRIPTION_ID/resourceGroups/$group/providers/Microsoft.Consumption/budgets/salcapa-dev-b48224-monthly-budget?api-version=2023-11-01"
    az rest --method get --url "$budget_url" --only-show-errors --output json |
      jq -e --argjson cap 0.10 '
        .properties.category == "Cost" and .properties.timeGrain == "Monthly" and
        .properties.currentSpend.unit == "USD" and
        (.properties.amount | type == "number") and
        (.properties.currentSpend.amount | type == "number") and
        .properties.currentSpend.amount + $cap <= .properties.amount
      ' >/dev/null
    python "$guard" before "$baseline"
    bash tools/run_discovery_schema_migration.sh
    python "$guard" after "$baseline"
    touch "$switch_marker"
    az containerapp update --resource-group "$group" --name "$app" \
      --image "$candidate" --only-show-errors --output none
    python "$guard" after "$candidate"
    ;;
  verify)
    test -f "$switch_marker"
    for asset in app.js discovery-manager.js discovery-manager.css observation-alert.js observation-alert.css; do
      case "$asset" in
        app.js) asset_version=3.299 ;;
        observation-alert.js) asset_version=2 ;;
        *) asset_version=1 ;;
      esac
      curl --fail --silent --show-error --max-time 30 "$host/static/$asset?v=$asset_version" \
        --output "$RUNNER_TEMP/salcapa-v3299-$asset"
      cmp "frozen-release/static/$asset" "$RUNNER_TEMP/salcapa-v3299-$asset"
    done
    for endpoint in api/admin/discovery api/salcapa/observation-alert; do
      code="$(curl --silent --show-error --max-time 20 --output /dev/null --write-out '%{http_code}' "$host/$endpoint")"
      test "$code" = 401
    done
    curl --fail --silent --show-error --max-time 30 "$host/api/system/mode" |
      jq -er '.version == "3.299" and .auth_mode == "oidc" and
              .restore_enabled == false and .level1a_purchase_available == false' >/dev/null
    curl --fail --silent --show-error --max-time 30 "$host/health/ready" |
      jq -er '.ready == true' >/dev/null
    python "$guard" after "$candidate"
    echo "DISCOVERY_OBSERVATION_APPLICATION_AND_PUBLIC_BOUNDARIES_VERIFIED"
    ;;
  rollback)
    if ! test -f "$switch_marker"; then
      echo "DISCOVERY_OBSERVATION_NO_IMAGE_SWITCH"
      exit 0
    fi
    app_url="https://management.azure.com/subscriptions/$AZURE_SUBSCRIPTION_ID/resourceGroups/$group/providers/Microsoft.App/containerApps/$app?api-version=2025-07-01"
    current="$(az rest --method get --url "$app_url" \
      --query 'properties.template.containers[0].image' --only-show-errors --output tsv)"
    case "$current" in
      "$candidate")
        az containerapp update --resource-group "$group" --name "$app" \
          --image "$baseline" --only-show-errors --output none
        ;;
      "$baseline") ;;
      *) echo "Unexpected application image. Rollback needs review." >&2; exit 1 ;;
    esac
    python "$guard" rollback "$baseline"
    curl --fail --silent --show-error --max-time 30 "$host/api/system/mode" |
      jq -er '.version == "3.292" and .auth_mode == "oidc" and
              .restore_enabled == false and .level1a_purchase_available == false' >/dev/null
    curl --fail --silent --show-error --max-time 30 "$host/health/ready" |
      jq -er '.ready == true' >/dev/null
    echo "DISCOVERY_OBSERVATION_ROLLBACK_VERIFIED"
    ;;
  *) echo "Select promote, verify, or rollback." >&2; exit 2 ;;
esac
