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

owned_resources() {
  az resource list -g "$RESOURCE_GROUP" -o json | jq --arg s "$source_server" --arg r "$restore_server" --arg j "$job" --arg i "$identity" \
    '[.[] | select(.name == $s or .name == $r or .name == $j or .name == $i)]'
}

assert_owned() {
  jq -e --arg run "$GITHUB_RUN_ID" 'all(.[]; .tags.salusRun == $run and .tags.salusExercise == "v3319-synthetic-pitr")' >/dev/null
}

cleanup() {
  local resources principal assignments role_id phase state
  for phase in identity source job restore; do
    state=$(az deployment group list -g "$RESOURCE_GROUP" \
      --query "[?name=='$prefix-$phase'].properties.provisioningState | [0]" -o tsv) || return 1
    if [[ "$state" == Running || "$state" == Accepted ]]; then
      az deployment group cancel -g "$RESOURCE_GROUP" -n "$prefix-$phase" --only-show-errors || return 1
    fi
  done
  resources=$(owned_resources) || return 1
  printf '%s' "$resources" | assert_owned || return 1
  if jq -e --arg n "$job" 'any(.[]; .name == $n)' <<< "$resources" >/dev/null; then
    az containerapp job delete -g "$RESOURCE_GROUP" -n "$job" --yes --only-show-errors || return 1
  fi
  for server in "$restore_server" "$source_server"; do
    if jq -e --arg n "$server" 'any(.[]; .name == $n)' <<< "$resources" >/dev/null; then
      az postgres flexible-server delete -g "$RESOURCE_GROUP" -n "$server" --yes --only-show-errors || return 1
    fi
  done
  if jq -e --arg n "$identity" 'any(.[]; .name == $n)' <<< "$resources" >/dev/null; then
    principal=$(az identity show -g "$RESOURCE_GROUP" -n "$identity" --query principalId -o tsv) || return 1
    [[ "$principal" =~ ^[a-fA-F0-9-]{36}$ ]] || return 1
    assignments=$(az role assignment list --assignee-object-id "$principal" --all -o json) || return 1
    role_id=$(jq -er --arg scope "${role_scope,,}" '
      if all(.[]; (.scope|ascii_downcase) == $scope and .roleDefinitionName == "AcrPull") and length <= 1
      then .[0].id // "" else error("Unexpected temporary identity permissions") end' <<< "$assignments") || return 1
    if [ -n "$role_id" ]; then
      az role assignment delete --ids "$role_id" --only-show-errors || return 1
    fi
    az role assignment list --assignee-object-id "$principal" --all -o json | jq -e 'length == 0' >/dev/null || return 1
    az identity delete -g "$RESOURCE_GROUP" -n "$identity" --only-show-errors || return 1
  fi
  for attempt in $(seq 1 24); do
    if owned_resources | jq -e 'length == 0' >/dev/null; then
      echo 'V3319_AZURE_PITR_CLEANUP_PASS: both temporary servers, job and identity absent'
      return 0
    fi
    sleep 5
  done
  echo 'Temporary recovery resource removal could not be verified.' >&2
  return 1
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
  az deployment group what-if "${args[@]}" --no-pretty-print --result-format FullResourcePayloads -o json > "$preview"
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
       ((.after.properties.roleDefinitionId // "" | ascii_downcase) | endswith("/7f951dda-4ed3-4680-a7ca-43fe172d538d"))))))' "$preview" >/dev/null
  az deployment group create "${args[@]}" --only-show-errors -o none
  echo "Synthetic deployment completed: $phase"
}

activate_admin() {
  local server="$1" pg="$work/$1.json" uri
  test "$server" = "$source_server" || test "$server" = "$restore_server"
  uri="https://management.azure.com$scope/providers/Microsoft.DBforPostgreSQL/flexibleServers/$server"
  az rest --method get --uri "$uri?api-version=2024-08-01" --only-show-errors -o json > "$pg"
  python3 tools/check_v3319_server.py "$pg" "$scope" "$GITHUB_RUN_ID" "$server"
  uri="$uri/administrators/$principal?api-version=2024-08-01"
  jq -n --arg tenant "$TENANT_ID" --arg name "$identity" \
    '{properties:{tenantId:$tenant,principalType:"ServicePrincipal",principalName:$name}}' > "$work/admin.json"
  az rest --method put --uri "$uri" --body "@$work/admin.json" --only-show-errors -o none
  for attempt in $(seq 1 30); do
    if az rest --method get --uri "$uri" --only-show-errors -o json 2>/dev/null | \
        jq -e --arg id "$principal" --arg name "$identity" '.properties.objectId == $id and .properties.principalName == $name' >/dev/null; then
      echo 'Synthetic server administrator verified.'
      return 0
    fi
    sleep 5
  done
  echo 'Synthetic server administrator did not converge.' >&2
  return 1
}

run_probe() {
  local phase="$1" server="$2" seed="$3" host execution state
  host=$(jq -er .properties.fullyQualifiedDomainName "$work/$server.json")
  az containerapp job show -g "$RESOURCE_GROUP" -n "$job" -o json | jq -e \
    --arg run "$GITHUB_RUN_ID" --arg phase "$phase" --arg host "$host" --arg seed "$seed" --arg image "$image" '
      select(.tags.salusRun == $run and .tags.salusExercise == "v3319-synthetic-pitr") |
      .properties.template | select(.containers[0].image == $image) |
      .containers[0].env |= (map(select(.name != "PITR_MODE")) + [
        {name:"PITR_MODE",value:$phase},{name:"SALUS_POSTGRES_HOST",value:$host},
        {name:"SALUS_POSTGRES_DATABASE",value:"postgres"},{name:"SALUS_POSTGRES_AUTH",value:"entra"},
        {name:"SALUS_POSTGRES_SSLMODE",value:"verify-full"},
        {name:"SALUS_DB_BACKEND",value:"postgres"},{name:"SALUS_AUTH_MODE",value:"prototype"},
        {name:"SALUS_ENV",value:"development"},{name:"SALUS_SEED_DEMO",value:$seed},
        {name:"SALUS_STORAGE_BACKEND",value:"local"},{name:"SALUS_SECRET_BACKEND",value:"env"},
        {name:"SALUS_RATE_LIMIT_BACKEND",value:"memory"},{name:"SALUS_DISCOVERY_CAMPAIGN_ENABLED",value:"0"},
        {name:"SALUS_LOCAL_STORAGE_DIR",value:"/tmp/pitr-evidence"},{name:"SALUS_BACKUP_DIR",value:"/tmp/pitr-backups"}])' > "$work/job-template.json"
  execution=$(az containerapp job start -g "$RESOURCE_GROUP" -n "$job" --yaml "$work/job-template.json" --query name -o tsv)
  [[ "$execution" == "$job-"* ]]
  for attempt in $(seq 1 65); do
    state=$(az containerapp job execution show -g "$RESOURCE_GROUP" -n "$job" --job-execution-name "$execution" --query properties.status -o tsv 2>/dev/null || true)
    case "$state" in
      Succeeded) echo "Synthetic $phase execution succeeded: $execution"; return 0 ;;
      Failed|Degraded|Stopped) echo "Synthetic $phase execution failed: $execution ($state)" >&2; return 1 ;;
    esac
    sleep 10
  done
  echo "Synthetic $phase execution exceeded its observation deadline." >&2
  return 1
}

trap 'status=$?; trap - EXIT; cleanup || exit 1; exit "$status"' EXIT
deploy_phase identity ''
principal=$(az identity show -g "$RESOURCE_GROUP" -n "$identity" --query principalId -o tsv)
[[ "$principal" =~ ^[a-fA-F0-9-]{36}$ ]]
az role assignment list --assignee-object-id "$principal" --all -o json | \
  jq -e --arg scope "${role_scope,,}" 'length == 1 and .[0].roleDefinitionName == "AcrPull" and (.[0].scope|ascii_downcase) == $scope' >/dev/null
echo 'Temporary AcrPull grant confirmed before source and job creation.'
deploy_phase source ''
activate_admin "$source_server"
sleep 90
deploy_phase job ''
run_probe seed "$source_server" 1
restore_point=$(date -u +%Y-%m-%dT%H:%M:%SZ)
sleep 3
run_probe after "$source_server" 0
# Allow a WAL archive interval after the later transaction, without retrying restore writes.
sleep 360
earliest=$(az rest --method get --only-show-errors \
  --uri "https://management.azure.com$scope/providers/Microsoft.DBforPostgreSQL/flexibleServers/$source_server?api-version=2024-08-01" \
  --query properties.backup.earliestRestoreDate -o tsv)
test -n "$earliest"
test "$(date -u -d "$restore_point" +%s)" -gt "$(date -u -d "$earliest" +%s)"
deploy_phase restore "$restore_point"
activate_admin "$restore_server"
run_probe verify "$restore_server" 0
az containerapp show -g "$RESOURCE_GROUP" -n salcapa-dev-b48224 \
  --query '{id:id,image:properties.template.containers[0].image,revision:properties.latestReadyRevisionName}' -o json > "$work/app-after.json"
cmp "$work/app-before.json" "$work/app-after.json"
printf 'V3319_AZURE_PITR_PASS image=%s restore_point=%s; published image read the restored synthetic check and audit history; post-point marker absent; live app unchanged.\n' "$digest" "$restore_point" | tee -a "$GITHUB_STEP_SUMMARY"
