#!/usr/bin/env bash
set -euo pipefail

mode=${1:?exercise or cleanup}
[[ "$GITHUB_RUN_ID" =~ ^[0-9]{6,16}$ ]]
[[ "$GITHUB_REPOSITORY" == 'Salus-Solutions-LLC/salus-thira-command' ]]
[[ "$GITHUB_REF" == 'refs/heads/development/salcapa-platform' ]]
test "$RESOURCE_GROUP" = rg-salcapa-dev
test "$(az account show --query id -o tsv)" = "$SUBSCRIPTION_ID"
test "$(az account show --query tenantId -o tsv)" = "$TENANT_ID"
test "$(az group show -n "$RESOURCE_GROUP" --query location -o tsv)" = southcentralus
prefix="salcapa-pitr319-$GITHUB_RUN_ID"
source_server="$prefix-s"
restore_server="$prefix-r"
job="$prefix-job"
identity="$prefix-id"
registry=salcapadevb48224acr
digest=sha256:31d51bc9547ae6991bf00f96da14341699f51884c25374452fe08a032ebe15f3
image="$registry.azurecr.io/salcapa@$digest"
scope="/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP"
role_scope="$scope/providers/Microsoft.ContainerRegistry/registries/$registry"
fixture=tools/v3319_azure_pitr_fixture.py
template=infra/azure/v3319-synthetic-pitr.bicep
work="$RUNNER_TEMP/v3319-azure-pitr"
mkdir -p "$work"
source tools/v3319_pitr_stages.sh

owned_resources() {
  az resource list -g "$RESOURCE_GROUP" -o json | jq --arg s "$source_server" --arg r "$restore_server" --arg j "$job" --arg i "$identity" \
    '[.[] | select(.name == $s or .name == $r or .name == $j or .name == $i)]'
}

assert_owned() {
  jq -e --arg run "$GITHUB_RUN_ID" 'all(.[]; .tags.salusRun == $run and .tags.salusExercise == "v3319-synthetic-pitr")' >/dev/null
}

if [ "$mode" = cleanup ]; then cleanup; exit; fi
test "$mode" = exercise
test "$GITHUB_RUN_ATTEMPT" = 1
owned_resources | jq -e 'length == 0' >/dev/null

# Require a provider-listed PostgreSQL 16 SKU and a matching consumption rate.
# Reserve $3.50 for storage, job, cleanup and the failed first attempt.
az resource list -g "$RESOURCE_GROUP" -o json | jq -e '
  type == "array" and length > 0 and all(.[]; (.name | ascii_downcase | startswith("salcapa-pitr319-")) | not)' >/dev/null
az rest --method get --only-show-errors --output json \
  --url "https://management.azure.com/subscriptions/$SUBSCRIPTION_ID/providers/Microsoft.DBforPostgreSQL/locations/southcentralus/capabilities?api-version=2025-08-01" > "$work/skus.json"
curl -fsSG --max-time 30 'https://prices.azure.com/api/retail/prices' \
  --data-urlencode "\$filter=armRegionName eq 'southcentralus' and priceType eq 'Consumption' and productName eq 'Azure Database for PostgreSQL Flexible Server Burstable BS Series Compute' and armSkuName eq 'B2S'" > "$work/retail.json"
selection=$(python3 tools/select_v3319_pitr.py "$work/skus.json" "$work/retail.json")
read -r sku sku_tier rate <<< "$selection"
[[ "$sku" == Standard_B2s ]]
test "$sku_tier" = Burstable
# Preserve $3.50 and reserve another $1 for the prior B2s attempt and overhead.
test "$rate" = 0.0816 || { echo "Stop: B2s price changed." >&2; exit 1; }
echo "Four server-hours plus cumulative reserves: USD 4.8264."
printf 'Selected temporary SKU: %s %s at %s USD per server-hour, within the bounded estimate.\n' "$sku_tier" "$sku" "$rate"

test "$(az acr manifest show-metadata --registry "$registry" --name "salcapa@$digest" --query digest -o tsv)" = "$digest"
az containerapp show -g "$RESOURCE_GROUP" -n salcapa-dev-b48224 \
  --query '{id:id,image:properties.template.containers[0].image,revision:properties.latestReadyRevisionName}' -o json > "$work/app-before.json"

deploy_phase() {
  local phase="$1" stamp="$2" preview="$work/$1-preview.json"
  local args=(-g "$RESOURCE_GROUP" --name "$prefix-$phase" --template-file "$template"
              --parameters runId="$GITHUB_RUN_ID" tenantId="$TENANT_ID" fixture="$(< "$fixture")" image="$image" \
                restoreUtc="$stamp" phase="$phase" serverSku="$sku" serverTier="$sku_tier")
  echo "Checking synthetic deployment preview: $phase"
  az deployment group what-if "${args[@]}" --no-pretty-print --result-format FullResourcePayloads -o json > "$preview" || return $?
  jq -e --arg scope "${scope,,}" --arg p "$prefix" --arg registry "${role_scope,,}" '
    (.changes | type == "array" and length > 0) and all(.changes[];
    (.resourceId | ascii_downcase) as $id |
    (.changeType == "NoChange" or .changeType == "Ignore") or
    (.changeType == "Create" and (
      $id == ($scope + "/providers/microsoft.dbforpostgresql/flexibleservers/" + $p + "-s") or
      $id == ($scope + "/providers/microsoft.dbforpostgresql/flexibleservers/" + $p + "-r") or
      $id == ($scope + "/providers/microsoft.managedidentity/userassignedidentities/" + $p + "-id") or
      $id == ($scope + "/providers/microsoft.app/jobs/" + $p + "-job") or
      (($id | startswith($registry + "/providers/microsoft.authorization/roleassignments/")) and
       ((.after.properties.roleDefinitionId // "" | ascii_downcase) | endswith("/7f951dda-4ed3-4680-a7ca-43fe172d538d"))))))' "$preview" >/dev/null || {
    echo "Rejected synthetic deployment preview: $phase" >&2
    return 1
  }
  az deployment group create "${args[@]}" --only-show-errors -o none || return $?
  echo "Synthetic deployment completed: $phase"
}

trap 'status=$?; trap - EXIT; cleanup || exit 1; exit "$status"' EXIT
trap 'echo "Exercise reached its deadline or was interrupted." >&2; exit 124' TERM INT
deploy_phase identity ''
principal=$(az identity show -g "$RESOURCE_GROUP" -n "$identity" --query principalId -o tsv)
[[ "$principal" =~ ^[a-fA-F0-9-]{36}$ ]]
az role assignment list --assignee-object-id "$principal" --all -o json | \
  jq -e --arg scope "${role_scope,,}" 'length == 1 and .[0].roleDefinitionName == "AcrPull" and (.[0].scope|ascii_downcase) == $scope' >/dev/null
echo 'Temporary AcrPull grant confirmed before job creation or database allocation.'
exercise_databases
az containerapp show -g "$RESOURCE_GROUP" -n salcapa-dev-b48224 \
  --query '{id:id,image:properties.template.containers[0].image,revision:properties.latestReadyRevisionName}' -o json > "$work/app-after.json"
cmp "$work/app-before.json" "$work/app-after.json"
printf 'V3319_AZURE_PITR_PASS image=%s restore_point=%s; published image read the restored synthetic check and audit history; post-point marker absent; live app unchanged.\n' "$digest" "$restore_point" | tee -a "$GITHUB_STEP_SUMMARY"
