#!/usr/bin/env bash
# Sourced by the recovery runner after its subscription and ownership checks.

arm_diagnostic() {
  local stage="$1" file="$2" status="$3"
  # Report only provider identifiers, never the surrounding response or request.
  local code request
  code=$(sed -nE 's/.*([Cc]ode: |"code":[[:space:]]*"|^ERROR: \()([A-Za-z][A-Za-z0-9]{0,63}).*/\2/p' "$file" | sed -n '1p')
  request=$(sed -nE 's/.*[Rr]equest[ -]?[Ii][Dd][":[:space:]]+([0-9a-fA-F-]{36}).*/\1/p' "$file" | sed -n '1p')
  printf '%s: Azure CLI exit %s, provider code %s, request ID %s\n' "$stage" "$status" "${code:-unavailable}" "${request:-unavailable}" >&2
}

arm_call() {
  local stage="$1" output="$2" status
  shift 2
  if timeout 25s az rest --only-show-errors "$@" > "$output" 2> "$work/arm-error"; then
    return 0
  else
    status=$?
    arm_diagnostic "$stage" "$work/arm-error" "$status"
    return "$status"
  fi
}

activate_admin() {
  local server="$1" pg="$work/$1.json" uri status attempt ready=false
  test "$server" = "$source_server" || test "$server" = "$restore_server" || return 1
  uri="https://management.azure.com$scope/providers/Microsoft.DBforPostgreSQL/flexibleServers/$server"
  echo "Reading synthetic server configuration before administrator setup: $server"
  for ((attempt=1; attempt<=12; attempt++)); do
    arm_call "server GET" "$pg" --method get --uri "$uri?api-version=2024-08-01" -o json || return $?
    if python3 tools/check_v3319_server.py server "$pg" "$scope" "$GITHUB_RUN_ID" "$server"; then
      ready=true
      break
    else
      status=$?
      test "$status" = 75 || return "$status"
    fi
    sleep 5
  done
  "$ready" || { echo 'Server readiness did not converge.' >&2; return 1; }

  uri="$uri/administrators/$principal?api-version=2024-08-01"
  jq -n --arg tenant "$TENANT_ID" --arg name "$identity" \
    '{properties:{tenantId:$tenant,principalType:"ServicePrincipal",principalName:$name}}' > "$work/admin.json" || return $?
  arm_call "administrator PUT" "$work/administrator-write" --method put --uri "$uri" --body "@$work/admin.json" -o none || return $?
  echo 'Temporary Entra administrator PUT accepted.'
  for ((attempt=1; attempt<=24; attempt++)); do
    if arm_call "administrator GET" "$work/administrator.json" --method get --uri "$uri" -o json; then
      python3 tools/check_v3319_server.py administrator "$work/administrator.json" "$scope" "$server" "$principal" "$identity" "$TENANT_ID"
      return $?
    elif ! grep -Eiq 'ResourceNotFound|AdministratorNotFound|404 Client Error' "$work/arm-error"; then
      return 1
    fi
    sleep 5
  done
  echo 'Temporary Entra administrator readback timed out.' >&2
  return 1
}

run_probe() {
  local phase="$1" server="$2" seed="$3" host='' execution state job_uri attempt status
  case "$phase" in
    pull) test -z "$server" || return 1 ;;
    seed|after|verify) host=$(jq -er .properties.fullyQualifiedDomainName "$work/$server.json") || return $? ;;
    *) return 1 ;;
  esac
  echo "Starting synthetic $phase check."
  job_uri="https://management.azure.com$scope/providers/Microsoft.App/jobs/$job"
  arm_call "job GET" "$work/job.json" --method get --uri "$job_uri?api-version=2025-01-01" -o json || return $?
  jq -e \
    --arg run "$GITHUB_RUN_ID" --arg phase "$phase" --arg host "$host" --arg seed "$seed" --arg image "$image" \
    --arg identity_id "$scope/providers/Microsoft.ManagedIdentity/userAssignedIdentities/$identity" '
      if .tags.salusRun != $run or .tags.salusExercise != "v3319-synthetic-pitr" then error("Job ownership mismatch") else . end |
      if any(.properties.configuration.registries[]?;
        .server == "salcapadevb48224acr.azurecr.io" and ((.identity // "") | ascii_downcase) == ($identity_id | ascii_downcase))
      then . else error("Job registry identity mismatch") end |
      .properties.template |
      if (.containers | length) != 1 or .containers[0].image != $image or ((.initContainers // []) | length) != 0
      then error("Job image or container configuration mismatch") else . end |
      if $phase == "pull" then
        .containers[0] |= (.command = ["python"] | .args = ["-c", "print(\"PITR_EXACT_IMAGE_STARTED\")"] | .env = [])
      else
        .containers[0].env |= (map(select(.name != "PITR_MODE")) + [
          {name:"PITR_MODE",value:$phase},{name:"SALUS_POSTGRES_HOST",value:$host},
          {name:"SALUS_POSTGRES_DATABASE",value:"postgres"},{name:"SALUS_POSTGRES_AUTH",value:"entra"},
          {name:"SALUS_POSTGRES_SSLMODE",value:"verify-full"},
          {name:"SALUS_DB_BACKEND",value:"postgres"},{name:"SALUS_AUTH_MODE",value:"prototype"},
          {name:"SALUS_ENV",value:"development"},{name:"SALUS_SEED_DEMO",value:$seed},
          {name:"SALUS_STORAGE_BACKEND",value:"local"},{name:"SALUS_SECRET_BACKEND",value:"env"},
          {name:"SALUS_RATE_LIMIT_BACKEND",value:"memory"},{name:"SALUS_DISCOVERY_CAMPAIGN_ENABLED",value:"0"},
          {name:"SALUS_LOCAL_STORAGE_DIR",value:"/tmp/pitr-evidence"},{name:"SALUS_BACKUP_DIR",value:"/tmp/pitr-backups"}])
      end' "$work/job.json" > "$work/job-template.json" || return $?
  arm_call "job execution list before start" "$work/executions-before.json" --method get \
    --uri "$job_uri/executions?api-version=2025-01-01" -o json || return $?
  jq -e '(.nextLink | not) and (.value | type == "array")' "$work/executions-before.json" >/dev/null || return 1
  if timeout 60s az containerapp job start -g "$RESOURCE_GROUP" -n "$job" --yaml "$work/job-template.json" \
    --only-show-errors -o none 2> "$work/arm-error"; then
    echo "Synthetic $phase job start accepted."
  else
    status=$?
    arm_diagnostic "$phase job start" "$work/arm-error" "$status"
    return "$status"
  fi
  for ((attempt=1; attempt<=65; attempt++)); do
    arm_call "job execution list after start" "$work/executions-after.json" --method get \
      --uri "$job_uri/executions?api-version=2025-01-01" -o json || return $?
    execution=$(jq -er --slurpfile before "$work/executions-before.json" --arg job "$job" '
      if .nextLink or (.value | type != "array") then error("Incomplete job execution list") else .value end |
      map(select(.name as $n | ($before[0].value | map(.name) | index($n)) == null)) |
      if length == 0 then "" elif length == 1 and (.[0].name | startswith($job + "-"))
      then .[0].name else error("Unexpected or ambiguous new execution") end
    ' "$work/executions-after.json") || return $?
    state=$(jq -r --arg run "$execution" '.value[] | select(.name == $run) | .properties.status' "$work/executions-after.json") || return $?
    case "$state" in
      Succeeded) printf 'Synthetic %s execution succeeded at %s: %s\n' "$phase" "$(date -u +%FT%TZ)" "$execution"; return 0 ;;
      Failed|Degraded|Stopped) echo "Synthetic $phase execution failed: $execution ($state)" >&2; return 1 ;;
    esac
    sleep 10
  done
  echo "Synthetic $phase execution exceeded its observation deadline." >&2
  return 1
}

exercise_databases() {
  local earliest
  deploy_phase job '' || return $?
  run_probe pull '' 0 || return $?
  deploy_phase source '' || return $?
  activate_admin "$source_server" || return $?
  run_probe seed "$source_server" 1 || return $?
  restore_point=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  printf 'Synthetic restore cutoff after confirmed seed: %s\n' "$restore_point"
  sleep 3
  run_probe after "$source_server" 0 || return $?
  # Allow a WAL archive interval after the later transaction, with one restore write.
  sleep 360
  earliest=$(az rest --method get --only-show-errors \
    --uri "https://management.azure.com$scope/providers/Microsoft.DBforPostgreSQL/flexibleServers/$source_server?api-version=2024-08-01" \
    --query properties.backup.earliestRestoreDate -o tsv) || return $?
  if [ -z "$earliest" ] || ! test "$(date -u -d "$restore_point" +%s)" -gt "$(date -u -d "$earliest" +%s)"; then
    echo 'Point-in-time restore cutoff is outside the confirmed backup window.' >&2
    return 1
  fi
  deploy_phase restore "$restore_point" || return $?
  activate_admin "$restore_server" || return $?
  run_probe verify "$restore_server" 0
}

cleanup() {
  local resources principal='' recorded_principal assignments role_id phase state attempt failed=false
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
    az containerapp job delete -g "$RESOURCE_GROUP" -n "$job" --yes --only-show-errors || failed=true
  fi
  for server in "$restore_server" "$source_server"; do
    if jq -e --arg n "$server" 'any(.[]; .name == $n)' <<< "$resources" >/dev/null; then
      az postgres flexible-server delete -g "$RESOURCE_GROUP" -n "$server" --yes --only-show-errors || failed=true
    fi
  done
  if jq -e --arg n "$identity" 'any(.[]; .name == $n)' <<< "$resources" >/dev/null; then
    principal=$(az identity show -g "$RESOURCE_GROUP" -n "$identity" --query principalId -o tsv) || return 1
    [[ "$principal" =~ ^[a-fA-F0-9-]{36}$ ]] || return 1
  fi
  recorded_principal=$(az deployment group list -g "$RESOURCE_GROUP" \
    --query "[?name=='$prefix-identity'].properties.outputs.temporaryPrincipalId.value | [0]" -o tsv) || return 1
  if [ -n "$recorded_principal" ]; then
    test -z "$principal" || test "$principal" = "$recorded_principal" || return 1
    principal="$recorded_principal"
  fi
  if [ -n "$principal" ]; then
    [[ "$principal" =~ ^[a-fA-F0-9-]{36}$ ]] || return 1
    assignments=$(az role assignment list --assignee-object-id "$principal" --all -o json) || return 1
    role_id=$(jq -er --arg scope "${role_scope,,}" '
      if all(.[]; (.scope|ascii_downcase) == $scope and .roleDefinitionName == "AcrPull") and length <= 1
      then .[0].id // "" else error("Unexpected temporary identity permissions") end' <<< "$assignments") || return 1
    if [ -n "$role_id" ]; then
      az role assignment delete --ids "$role_id" --only-show-errors || return 1
    fi
    for ((attempt=1; attempt<=12; attempt++)); do
      assignments=$(az role assignment list --assignee-object-id "$principal" --all -o json) || return 1
      if jq -e 'type == "array" and length == 0' <<< "$assignments" >/dev/null; then break; fi
      sleep 5
    done
    jq -e 'type == "array" and length == 0' <<< "$assignments" >/dev/null || return 1
    echo 'Temporary registry grant absent for the recorded principal.'
  fi
  if jq -e --arg n "$identity" 'any(.[]; .name == $n)' <<< "$resources" >/dev/null; then
    az identity delete -g "$RESOURCE_GROUP" -n "$identity" --only-show-errors || return 1
  fi
  for ((attempt=1; attempt<=24; attempt++)); do
    if owned_resources | jq -e 'length == 0' >/dev/null; then
      echo 'V3319_AZURE_PITR_CLEANUP_PASS: both temporary servers, job and identity absent'
      return 0
    fi
    sleep 5
  done
  if "$failed"; then echo 'At least one temporary resource deletion returned an error.' >&2; fi
  echo 'Temporary recovery resource removal could not be verified.' >&2
  return 1
}
