#!/usr/bin/env bash
set -euo pipefail

test "$RESOURCE_GROUP" = rg-salcapa-dev
test "$SOURCE_COMMIT" = 8834be169d68f1e5d0f31d335a7a0b036102c44e
test "$BASELINE_COMMIT" = 8834be169d68f1e5d0f31d335a7a0b036102c44e
test "$GITHUB_RUN_ATTEMPT" = 1
test "$IMAGE_DIGEST" = salcapadevb48224acr.azurecr.io/salcapa@sha256:a1eb60b353aecd0b455cb1a60c42c87f1cf4d27fdc29f88318d686ba93a4824d
test "$BASELINE_IMAGE" = "$IMAGE_DIGEST"
test "$AZURE_LOCATION" = southcentralus
[[ "$GITHUB_RUN_ID" =~ ^[1-9][0-9]{0,17}$ ]]
scope="https://management.azure.com/subscriptions/$AZURE_SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.App"
test "$(az rest --method get --url "$scope/containerApps/salcapa-dev-b48224?api-version=2025-07-01" \
  --query 'properties.template.containers[0].image' --output tsv)" = "$BASELINE_IMAGE"

job=salcapa-dev-b48224-dl-schema
job_id="/subscriptions/$AZURE_SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.App/jobs/$job"
job_url="https://management.azure.com$job_id?api-version=2025-07-01"
workspace="$(az monitor log-analytics workspace show --resource-group "$RESOURCE_GROUP" \
  --workspace-name salcapa-dev-b48224-logs --query customerId --output tsv)"
[[ "$workspace" =~ ^[a-fA-F0-9-]{36}$ ]]
logs_resource="https://api.loganalytics.io"
logs_endpoint="$logs_resource/v1/workspaces/$workspace/query"
query_matches() {
  local query="$1" start="$2" end="$3"
  jq -n --arg query "$query" --arg timespan "$start/$end" '{query:$query,timespan:$timespan}' \
    > "$RUNNER_TEMP/discovery-migration-logs-request.json"
  timeout 45s az rest --method post --resource "$logs_resource" --url "$logs_endpoint" \
    --headers Content-Type=application/json --body @"$RUNNER_TEMP/discovery-migration-logs-request.json" \
    --only-show-errors --output json > "$RUNNER_TEMP/discovery-migration-logs-response.json" 2>/dev/null || return 2
  jq -er '
    select(.error == null and (.tables | type == "array" and length == 1)) |
    .tables[0] |
    select(.name == "PrimaryResult" and .columns == [{name:"Matches",type:"long"}] and
           (.rows | type == "array" and length == 1 and (.[0] | type == "array" and length == 1))) |
    .rows[0][0] |
    select(type == "number" and . >= 0 and floor == .)
  ' "$RUNNER_TEMP/discovery-migration-logs-response.json" || return 3
}
owner_nonce="$(openssl rand -hex 16)"
receipt_nonce="$(openssl rand -hex 16)"
[[ "$owner_nonce" =~ ^[a-f0-9]{32}$ && "$receipt_nonce" =~ ^[a-f0-9]{32}$ ]]
test "$owner_nonce" != "$receipt_nonce"
marker="salus_board_migration_$receipt_nonce="
owner="${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}-$owner_nonce"
resource_tags() {
  timeout 10s az rest --method get \
    --url "https://management.azure.com$1/providers/Microsoft.Resources/tags/default?api-version=2021-04-01" \
    --only-show-errors --output json
}
owned() {
  local resource="$1" tag_resource tags_marker created_at created_epoch latest_epoch
  jq -e --arg id "$job_id" '(.id | ascii_downcase) == ($id | ascii_downcase)' <<< "$resource" >/dev/null || return 2
  jq -e --arg owner "$owner" '
    (.tags // {}) | type == "object" and
    ((has("discoveryMigrationRun") | not) or .discoveryMigrationRun == $owner)
  ' <<< "$resource" >/dev/null || return 2
  created_at="$(jq -er '.systemData.createdAt | select(type == "string" and length > 0)' <<< "$resource")" || return 1
  created_epoch="$(date -u -d "$created_at" +%s)" || return 1
  latest_epoch="$(date -u -d '30 seconds' +%s)" || return 1
  if [ "$created_epoch" -lt "$started_epoch" ] || [ "$created_epoch" -gt "$latest_epoch" ]; then
    return 2
  fi
  tag_resource="$(resource_tags "$job_id" 2>/dev/null)" || return 1
  jq -e 'type == "object"' <<< "$tag_resource" >/dev/null || return 1
  jq -e --arg scope "$job_id/providers/Microsoft.Resources/tags/default" '
    (has("id") | not) or ((.id | ascii_downcase) == ($scope | ascii_downcase))
  ' <<< "$tag_resource" >/dev/null || return 2
  jq -e --arg owner "$owner" '
    (.properties.tags // {}) | type == "object" and
    ((has("discoveryMigrationRun") | not) or .discoveryMigrationRun == $owner)
  ' <<< "$tag_resource" >/dev/null || return 2
  tags_marker="$(jq -r '.properties.tags.discoveryMigrationRun // empty' <<< "$tag_resource")" || return 1
  [ -n "$tags_marker" ] || return 1
  [ "$tags_marker" = "$owner" ] || return 2
}
absent() {
  local inventory response pattern
  inventory="$(az resource list --resource-group "$RESOURCE_GROUP" --query '[].id' --only-show-errors --output json)" &&
    jq -e --arg id "$job_id" '
      type == "array" and all(.[]; type == "string") and
      all(.[]; ascii_downcase != ($id | ascii_downcase))
    ' <<< "$inventory" >/dev/null || return 1
  if response="$(timeout 15s az rest --method get --url "$job_url" --only-show-errors --output json 2>&1)"; then
    return 1
  fi
  pattern='"code"[[:space:]]*:[[:space:]]*"ResourceNotFound"|Code:[[:space:]]*ResourceNotFound([[:space:]]|$)'
  [[ "$response" =~ $pattern ]]
}
absent
table="https://management.azure.com/subscriptions/$AZURE_SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.OperationalInsights/workspaces/salcapa-dev-b48224-logs/tables/ContainerAppConsoleLogs?api-version=2022-10-01"
az rest --method get --url "$table" --only-show-errors --output json |
  jq -e --arg resource "${table#https://management.azure.com}" '
    (.id | ascii_downcase) == ($resource | split("?")[0] | ascii_downcase) and
    .properties.plan == "Analytics"' >/dev/null
preflight_query="ContainerAppConsoleLogs | where TimeGenerated > ago(5m) and JobName == '$job' and ContainerName == 'discovery-schema-migration' | summarize Matches=count()"
preflight_start="$(date -u -d '5 minutes ago' '+%Y-%m-%dT%H:%M:%SZ')"
preflight_end="$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
if ! baseline_matches="$(query_matches "$preflight_query" "$preflight_start" "$preflight_end")" || [ "$baseline_matches" != 0 ]; then
  echo "The temporary schema migration log preflight did not return its expected empty result." >&2
  exit 1
fi
cleanup() {
  local result="$1"
  trap - EXIT
  if ! wait_for_owner; then
    echo "Refusing to delete the schema job without current-run ownership evidence." >&2
    return 1
  fi
  timeout 3m az containerapp job delete --resource-group "$RESOURCE_GROUP" --name "$job" \
    --yes --only-show-errors >/dev/null 2>&1 || true
  for _ in $(seq 1 24); do
    if absent; then
      echo "BOARD_JOURNAL_JOB_REMOVED" | tee -a "$GITHUB_STEP_SUMMARY"
      return "$result"
    fi
    sleep 5
  done
  echo "Removal of the temporary Discovery Library migration job could not be verified." >&2
  return 1
}
wait_for_owner() {
  local owner_status
  for _ in $(seq 1 18); do
    if resource="$(timeout 10s az rest --method get --url "$job_url" --only-show-errors --output json 2>/dev/null)"; then
      owner_status=0
      owned "$resource" || owner_status=$?
      if [ "$owner_status" = 2 ]; then
        return 2
      fi
      if [ "$owner_status" = 0 ]; then
        return 0
      fi
    fi
    sleep 5
  done
  return 1
}

resource_tags "${job_id%/*}/salcapa-dev-b48224-kb-scan" |
  jq -e '.properties.tags | type == "object"' >/dev/null
az bicep build --file infra/azure/discovery-live-schema-job.bicep --stdout \
  > "$RUNNER_TEMP/discovery-live-schema-job.json"
absent
started_epoch="$(date -u +%s)"
trap 'cleanup "$?"; exit "$?"' EXIT
timeout 5m az deployment group create --resource-group "$RESOURCE_GROUP" \
  --name "salcapa-board-schema-$GITHUB_RUN_ID" \
  --template-file "$RUNNER_TEMP/discovery-live-schema-job.json" \
  --parameters uniqueSuffix=b48224 imageDigest="$IMAGE_DIGEST" \
    sourceCommit="$SOURCE_COMMIT" acceptedCommit="$BASELINE_COMMIT" \
    approvalRecord=SALCAPA-BOARD-JOURNAL-V3309 \
    receiptMarker="$marker" \
    migrationRun="$owner" \
    exerciseScript="$(cat tools/apply_board_journal.py)" \
  --only-show-errors --output none
wait_for_owner
jq -e --arg image "$IMAGE_DIGEST" --arg code "$(cat tools/apply_board_journal.py)" \
  --arg marker "$marker" --arg prefix "${job_id%/Microsoft.App/jobs/*}" '
  .properties as $p | $p.template.containers[0] as $c |
  ($prefix + "/Microsoft.ManagedIdentity/userAssignedIdentities/salcapa-dev-b48224-identity") as $mi |
  (.identity.userAssignedIdentities | keys | map(ascii_downcase)) == [($mi | ascii_downcase)] and
  ($p.environmentId | ascii_downcase) == (($prefix + "/Microsoft.App/managedEnvironments/salcapa-dev-b48224-aca-env") | ascii_downcase) and
  $p.provisioningState == "Succeeded" and $p.configuration.triggerType == "Manual" and
  $p.configuration.replicaRetryLimit == 0 and $p.configuration.replicaTimeout == 1800 and
  $p.configuration.manualTriggerConfig.parallelism == 1 and
  $p.configuration.manualTriggerConfig.replicaCompletionCount == 1 and
  ($p.template.containers | length) == 1 and $c.image == $image and
  $c.name == "discovery-schema-migration" and $c.command == ["python"] and $c.args == ["-c", $code] and
  $c.resources.cpu == 0.25 and $c.resources.memory == "0.5Gi" and
  ([$c.env[] | select(.name == "SALUS_DISCOVERY_MIGRATION_RECEIPT") | .value] == [$marker])
' <<< "$resource" >/dev/null
echo "BOARD_JOURNAL_JOB_SCOPE_VERIFIED"
execution="$(az containerapp job start --resource-group "$RESOURCE_GROUP" --name "$job" \
  --query name --only-show-errors --output tsv)"
[[ "$execution" =~ ^salcapa-dev-b48224-dl-schema-[a-z0-9]+$ ]]
status=""
for _ in $(seq 1 36); do
  status="$(az rest --method get --url "$scope/jobs/$job/executions?api-version=2025-07-01" \
    --only-show-errors --output json | jq -r --arg name "$execution" '.value[] | select(.name == $name) | .properties.status')"
  case "$status" in
    Succeeded) break ;;
    Failed|Stopped|Degraded) exit 1 ;;
  esac
  sleep 10
done
test "$status" = Succeeded
echo "BOARD_JOURNAL_EXECUTION_SUCCEEDED"
cleanup 0
receipt="${marker}BOARD_JOURNAL_VERIFIED"
receipt_sha="$(printf '%s' "$receipt" | sha256sum | cut -d ' ' -f 1)"
query_start="$(date -u -d "@$started_epoch" '+%Y-%m-%dT%H:%M:%SZ')"
query_end="$(date -u -d '1 minute' '+%Y-%m-%dT%H:%M:%SZ')"
query="$(cat <<KQL
ContainerAppConsoleLogs
| where TimeGenerated between (datetime($query_start) .. datetime($query_end))
| where JobName == '$job' and ContainerName == 'discovery-schema-migration'
| where ContainerGroupName == '$execution' or ContainerGroupName startswith_cs '${execution}-'
| where hash_sha256(Log) == '$receipt_sha'
| summarize Matches=count()
KQL
)"
receipt_deadline="$(( $(date -u +%s) + 900 ))"
last_query_state="pending"
while [ "$(date -u +%s)" -lt "$receipt_deadline" ]; do
  if matches="$(query_matches "$query" "$query_start" "$query_end")"; then
    case "$matches" in
      1)
        {
          echo "BOARD_JOURNAL_VERIFIED"
          printf 'Migration receipt SHA-256 %s\n' "$receipt_sha"
        } | tee -a "$GITHUB_STEP_SUMMARY"
        exit 0
        ;;
      0) last_query_state="no_matching_receipt" ;;
      *) echo "Multiple receipts matched the one migration execution." >&2; exit 1 ;;
    esac
  else
    query_status=$?
    case "$query_status" in
      2) last_query_state="logs_api_unavailable" ;;
      *) last_query_state="unexpected_logs_response" ;;
    esac
  fi
  sleep 10
done
echo "The exact migration execution receipt could not be verified: $last_query_state." >&2
exit 1
