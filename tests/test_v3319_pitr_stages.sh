#!/usr/bin/env bash
set -euo pipefail
source tools/v3319_pitr_stages.sh

work=$(mktemp -d)
trap 'rm -f -- "$work"/*; rmdir -- "$work"' EXIT
trap 'echo "Offline recovery fixture failed at line $LINENO" >&2; if [ -f "$work/log" ]; then cat "$work/log" >&2; fi' ERR
export PYTHONPATH=tests
scope=/subscriptions/example/resourceGroups/rg-salcapa-dev
GITHUB_RUN_ID=12345678
source_server=salcapa-pitr319-12345678-s
restore_server=salcapa-pitr319-12345678-r
identity=salcapa-pitr319-12345678-id
job=salcapa-pitr319-12345678-job
principal=00000000-0000-0000-0000-000000000003
TENANT_ID=tenant
RESOURCE_GROUP=rg-salcapa-dev
prefix=salcapa-pitr319-12345678
role_scope="$scope/providers/Microsoft.ContainerRegistry/registries/salcapadevb48224acr"
image='salcapadevb48224acr.azurecr.io/salcapa@sha256:31d51bc9547ae6991bf00f96da14341699f51884c25374452fe08a032ebe15f3'
python3 -c 'from test_check_v3319_server import server; import json; print(json.dumps(server()))' > "$work/ready"
jq '.properties.state = "Updating"' "$work/ready" > "$work/updating"
jq '.properties.network.publicNetworkAccess = "Enabled"' "$work/ready" > "$work/public"
jq -n --arg id "$scope/providers/Microsoft.DBforPostgreSQL/flexibleServers/$source_server/administrators/$principal" \
  --arg principal "$principal" --arg identity "$identity" --arg tenant "$TENANT_ID" \
  '{id:$id,properties:{objectId:$principal,principalName:$identity,principalType:"ServicePrincipal",tenantId:$tenant}}' > "$work/grant"

timeout() { shift; "$@"; }
sleep() { :; }
az() {
  case "$*" in
    *'--method put'*)
      echo put >> "$work/calls"
      if [ "$scenario" = denied ]; then
        echo 'ERROR: (AuthorizationFailed) hidden response details' >&2
        return 1
      fi
      ;;
    *'--method get'*'/administrators/'*)
      echo get >> "$work/calls"
      if [ "$scenario" = missing ]; then
        echo 'Code: ResourceNotFound' >&2
        return 1
      fi
      cat "$work/grant"
      ;;
    *'--method get'*)
      echo server >> "$work/calls"
      if [ "$scenario" = delayed ] && [ "$(grep -cx server "$work/calls")" = 1 ]; then
        cat "$work/updating"
      elif [ "$scenario" = public ]; then
        cat "$work/public"
      else
        cat "$work/ready"
      fi
      ;;
    *) echo 'Unexpected mock Azure request' >&2; return 98 ;;
  esac
}

scenario=delayed
: > "$work/calls"
activate_admin "$source_server" > "$work/log" 2>&1
test "$(cat "$work/calls")" = "$(printf 'server\nserver\nput\nget')"
grep -q 'Server readiness: waiting' "$work/log"
grep -q 'Temporary Entra administrator verified' "$work/log"

for scenario in public denied missing; do
  : > "$work/calls"
  if activate_admin "$source_server" > "$work/log" 2>&1; then
    echo "Unexpected successful handoff: $scenario" >&2
    exit 1
  fi
  case "$scenario" in
    public)
      test "$(cat "$work/calls")" = server
      grep -q 'publicNetworkAccess: fail' "$work/log"
      ;;
    denied)
      test "$(cat "$work/calls")" = "$(printf 'server\nput')"
      grep -q 'administrator PUT:.*AuthorizationFailed' "$work/log"
      ! grep -q 'hidden response details' "$work/log" || exit 1
      ;;
    missing)
      test "$(grep -cx get "$work/calls")" = 24
      grep -q 'administrator readback timed out' "$work/log"
      ;;
  esac
done

(
  identity_id="$scope/providers/Microsoft.ManagedIdentity/userAssignedIdentities/$identity"
  jq -n --arg run "$GITHUB_RUN_ID" --arg identity "$identity_id" --arg image "$image" '{
    tags:{salusRun:$run,salusExercise:"v3319-synthetic-pitr"},
    properties:{configuration:{registries:[{server:"salcapadevb48224acr.azurecr.io",identity:$identity}]},
    template:{containers:[{image:$image,env:[{name:"PITR_MODE",value:"unconfigured"}]}]}}
  }' > "$work/job-fixture"
  az() {
    case "$*" in
      *'--method get'*'/executions?'*)
        if [ -f "$work/job-started" ]; then
          jq -n --arg name "$job-pull" '{value:[{name:$name,properties:{status:"Succeeded"}}]}'
        else
          echo '{"value":[]}'
        fi
        ;;
      *'--method get'*)
        cat "$work/job-fixture"
        ;;
      'containerapp job start'*)
        jq -e --arg image "$image" '
          .containers[0] | .image == $image and .env == [] and .command == ["python"] and
          (.args[1] | contains("PITR_EXACT_IMAGE_STARTED"))' "$work/job-template.json" >/dev/null || return 1
        touch "$work/job-started"
        ;;
      *) return 98 ;;
    esac
  }
  run_probe pull "" 0 > "$work/log"
  grep -q 'Synthetic pull execution succeeded' "$work/log"
  jq '.properties.template.containers[0].image = "wrong"' "$work/job-fixture" > "$work/wrong-image"
  mv -- "$work/wrong-image" "$work/job-fixture"
  rm -f -- "$work/job-started"
  if run_probe pull "" 0 > "$work/log" 2>&1; then exit 1; fi
  test ! -e "$work/job-started"
  grep -q 'Job image or container configuration mismatch' "$work/log"
)

(
  deploy_phase() { echo "deploy $1" >> "$work/sequence"; }
  activate_admin() { echo "admin $1" >> "$work/sequence"; }
  run_probe() {
    echo "probe $1" >> "$work/sequence"
    test "$1" != "$failed_probe"
  }
  az() { printf '2026-01-01T00:00:00Z\n'; }
  for failed_probe in pull seed after verify ''; do
    : > "$work/sequence"
    if exercise_databases > "$work/log"; then
      test -z "$failed_probe"
    else
      test -n "$failed_probe"
    fi
    test "$(head -2 "$work/sequence")" = "$(printf 'deploy job\nprobe pull')"
    case "$failed_probe" in
      pull) test "$(wc -l < "$work/sequence")" -eq 2 ;;
      seed|after) ! grep -q '^deploy restore' "$work/sequence" || exit 1 ;;
      *) test "$(grep -cx 'deploy restore' "$work/sequence")" = 1 ;;
    esac
  done
)

(
  # Confirm independent cleanup can verify the grant after the identity is gone.
  fixture_principal="$principal"
  owned_resources() { echo '[]'; }
  assert_owned() { jq -e 'length == 0' >/dev/null; }
  az() {
    case "$*" in
      *temporaryPrincipalId*) printf '%s\n' "$fixture_principal" ;;
      'deployment group list'*) : ;;
      'role assignment list'*) test -f "$work/removed" && echo '[]' || jq -n --arg scope "$role_scope" \
          '[{scope:$scope,roleDefinitionName:"AcrPull",id:($scope + "/providers/Microsoft.Authorization/roleAssignments/example")}]' ;;
      'role assignment delete'*) touch "$work/removed" ;;
      *) return 98 ;;
    esac
  }
  cleanup > "$work/log"
  grep -q 'Temporary registry grant absent' "$work/log"
  grep -q 'V3319_AZURE_PITR_CLEANUP_PASS' "$work/log"
)
echo 'Offline recovery handoff, ordered stop gates and cleanup passed.'
