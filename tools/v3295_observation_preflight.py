"""One aggregate pre-switch check using the previously governed inventory job override.

The scheduled template is verified before and after the one-off run. No session
token, report text, file, address, payment details or user identity leave the database.
"""
import copy
import fnmatch
import hashlib
import json
import os
import re
import secrets
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from verify_v3295_alert_settings import APP, GROUP, ROLLBACK as IMAGE, IMAGE as CANDIDATE, environment

SUBSCRIPTION = "076f90cd-cc6a-4547-a4ff-de3fc1825472"
TENANT = "e06fd260-a201-44da-b03b-9cde7e119d04"
FIELDS = ("transfers_idle", "assigned_reviewer_valid", "session_roles_known",
          "active_staff_session", "pending_notice")

def require(condition):
    if not condition:
        raise ValueError("Held")


def run(*args, timeout=45):
    result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
    require(result.returncode == 0)
    return result.stdout.decode("utf-8", errors="replace").strip()


def azure(*args):
    return json.loads(run("az", *args, "--only-show-errors", "--output", "json"))


def parse(result):
    require(re.fullmatch(r"[01](?:,[01]){4}", result))
    return dict(zip(FIELDS, (v == "1" for v in result.split(","))))


JOB = APP + "-scan-inv"
INVENTORY_IMAGE = "salcapadevb48224acr.azurecr.io/salcapa@sha256:715a9e3b74d981226749af04589e2730f3c44359066392cc8fcf16f78e477b44"
TARGET = ("-g", GROUP, "-n", JOB)


def job_snapshot():
    job = azure("containerapp", "job", "show", *TARGET)
    props = job["properties"]
    prefix = "/subscriptions/" + SUBSCRIPTION + "/resourceGroups/" + GROUP + "/providers/"
    require(job["name"] == JOB and job["id"].lower() == (prefix + "Microsoft.App/jobs/" + JOB).lower())
    require(props["environmentId"].lower() == (prefix + "Microsoft.App/managedEnvironments/" + APP + "-aca-env").lower())
    require(job["identity"]["type"] == "UserAssigned")
    ids = {x.lower() for x in job["identity"]["userAssignedIdentities"]}
    require(ids == {(prefix + "Microsoft.ManagedIdentity/userAssignedIdentities/" + APP + suffix).lower()
                    for suffix in ("-identity", "-scan-worker")})
    config = props["configuration"]
    schedule = config["scheduleTriggerConfig"]
    require(config["triggerType"] == "Schedule" and schedule["cronExpression"] == "0 2 * * *"
            and schedule["parallelism"] == schedule["replicaCompletionCount"] == 1
            and config["replicaRetryLimit"] == 0)
    template = props["template"]
    container, = template["containers"]
    require(container["image"] in (INVENTORY_IMAGE, IMAGE) and container["name"] == "scan-inventory"
            and container["command"] == ["python", "-m", "salus_scan_inventory_worker"]
            and not template.get("initContainers"))
    # Compare keyed Azure arrays independently of response order. Reject duplicate names.
    for obj, key in ((container,"env"),(config,"secrets")):
        if isinstance(obj.get(key), list):
            names = [v["name"] for v in obj[key]]
            require(len(set(names)) == len(names))
            obj[key].sort(key=lambda v:v["name"])
    return job["id"], job["identity"], config, template


def check_permissions(job_id):
    endpoint = ("https://management.azure.com" + job_id +
                "/providers/Microsoft.Authorization/permissions?api-version=2022-04-01")
    permissions = azure("rest", "--method", "get", "--url", endpoint)["value"]
    for suffix in ("read", "start/action", "write"):
        action = "microsoft.app/jobs/" + suffix
        require(any(any(fnmatch.fnmatchcase(action, x.lower()) for x in row.get("actions") or [])
                    and not any(fnmatch.fnmatchcase(action, x.lower()) for x in row.get("notActions") or [])
                    for row in permissions))


def template_for(original, app_env, marker, scope):
    # Pin the read-only check to the exact v3.295 digest. The scheduled job is unchanged.
    template = copy.deepcopy(original)
    container, = template["containers"]
    env = {row["name"]: row.get("value") for row in container["env"]}
    require(len(env) == len(container["env"]))
    expected = {k: app_env[k] for k in ("SALUS_ENV", "SALUS_AUTH_MODE", "SALUS_OIDC_CLIENT_AUTH_METHOD",
                "SALUS_DB_BACKEND", "SALUS_POSTGRES_HOST", "SALUS_POSTGRES_DATABASE",
                "SALUS_POSTGRES_USER", "SALUS_POSTGRES_SSLMODE", "AZURE_CLIENT_ID")}
    expected.update(SALUS_POSTGRES_AUTH="managed_identity", SALUS_SEED_DEMO="0")
    require(all(env.get(k) == v for k, v in expected.items()))
    # Pass only the exact settings needed by the runtime database adapter. No storage,
    # scanning, intake, staff, payment, application secrets or tenant content.
    container["env"] = [{"name": k, "value": v} for k, v in expected.items()]
    fingerprint = hashlib.sha256("\0".join(expected.values()).encode()).hexdigest()
    source = "keys, config, marker = %r\n" % ((tuple(expected), fingerprint, marker),)
    pair = (int(scope["SALUS_OBSERVATION_TENANT_ID"]), int(scope["SALUS_OBSERVATION_REVIEWER_IDS"]))
    source += "params = %r\n" % (pair,)
    source += "_SCOPE_FIELDS = %r\n" % list(FIELDS) + PROBE
    compile(source, "<protected-count>", "exec")
    container["image"] = CANDIDATE
    container["command"] = ["python"]
    container["args"] = ["-c", source]
    return template


def execute_once(template):
    # The only Start in this workflow. Never resubmit on a timeout or uncertain response.
    with tempfile.TemporaryDirectory() as private:
        path = os.path.join(private, "template.json")
        with open(path, "x", encoding="utf-8") as f:
            json.dump(template, f)
        start = azure("containerapp", "job", "start", *TARGET, "--yaml", path)
    name = start["name"]
    require(re.fullmatch(re.escape(JOB) + r"-[a-z0-9]+", name))
    print("observation_preflight_execution=" + name, flush=True)
    return name


def optional(*args):
    # Retry only reads of this execution, never a start or a database request.
    try:
        return run("az", *args, "--only-show-errors", timeout=25)
    except (ValueError, OSError, subprocess.TimeoutExpired):
        return ""


def await_terminal(name):
    deadline = time.monotonic() + 360
    while time.monotonic() < deadline:
        raw = optional("containerapp", "job", "execution", "list", *TARGET, "-o", "json")
        rows = [row for row in json.loads(raw or "[]") if row["name"] == name]
        require(len(rows) <= 1)
        if rows:
            status = rows[0]["properties"]["status"]
            if status in ("Succeeded", "Failed"):
                return status
            require(status not in ("Stopped", "Degraded"))
        time.sleep(5)
    raise ValueError("Missing completion")


def log_rows(raw):
    if not raw:
        return
    try:
        data = json.loads(raw)
    except ValueError:
        return
    if isinstance(data, dict) and "tables" in data:
        for table in data["tables"]:
            names = [col["name"] for col in table["columns"]]
            for row in table["rows"]:
                yield dict(zip(names, row))
    elif isinstance(data, list):
        yield from data
    elif isinstance(data, dict):
        yield from data.get("value", [])


def read_receipt(name, marker, workspace):
    # The structured service log is the evidence, not the az console's presentation.
    # The execution name and the cryptographic nonce must both match the one Start.
    require(re.fullmatch(re.escape(JOB) + r"-[a-z0-9]+", name))
    require(re.fullmatch(r"salus_v3295_[0-9a-f]{32}=", marker))
    require(re.fullmatch(r"[a-fA-F0-9-]{36}", workspace))
    query = ("ContainerAppConsoleLogs | where TimeGenerated > ago(30m)"
             " | where ContainerGroupName startswith '" + name + "-' or ContainerGroupName == '" + name + "'"
             " | where Log contains_cs '" + marker + "' | project Receipt=tostring(Log) | take 2")
    raw = optional("monitor", "log-analytics", "query", "--workspace", workspace,
                   "--analytics-query", query, "-o", "json")
    if not raw:
        return None
    data = json.loads(raw)
    require(isinstance(data, list) or (isinstance(data, dict) and not data.get("error") and
            (len(data.get("tables", [])) == 1 or isinstance(data.get("value"), list))))
    result = list(log_rows(raw))
    if not result:
        return None
    require(len(result) == 1)
    line = result[0]["Receipt"]
    require(isinstance(line, str) and line.startswith(marker))
    return parse(line[len(marker):])


def collect(name, marker):
    workspace = run("az", "monitor", "log-analytics", "workspace", "show", "-g", GROUP,
                    "-n", APP + "-logs", "--query", "customerId", "-o", "tsv", "--only-show-errors")
    # Ingestion can trail a successful execution. Retry only the same bounded log read.
    deadline = time.monotonic() + 480
    while time.monotonic() < deadline:
        counts = read_receipt(name, marker, workspace)
        if counts is not None:
            return counts
        time.sleep(20)
    raise ValueError("No receipt")


def check(app, scope):
    require(os.environ["GITHUB_RUN_ATTEMPT"] == "1" and os.environ["RESOURCE_GROUP"] == GROUP)
    account = azure("account", "show")
    require(account["id"] == SUBSCRIPTION and account["tenantId"] == TENANT)
    now = datetime.now(timezone.utc)
    require(not (100 <= now.hour * 60 + now.minute <= 140))
    before = job_snapshot()
    check_permissions(before[0])
    marker = "salus_v3295_" + secrets.token_hex(16) + "="
    template = template_for(before[3], environment(app["properties"]["template"]["containers"][0]), marker, scope)
    require(job_snapshot() == before)
    print("Verified original inventory configuration. Requesting one read-only check.", flush=True)
    step = "start"
    try:
        execution = execute_once(template)
        step = "execution"
        require(await_terminal(execution) == "Succeeded")
        print("Read-only execution succeeded. Checking its structured receipt.", flush=True)
        step = "receipt"
        counts = collect(execution, marker)
        step = "transfer"
        require(counts["transfers_idle"])
        step = "reviewer"
        require(counts["assigned_reviewer_valid"])
        step = "roles"
        require(counts["session_roles_known"])
    except Exception:
        print("Observation preflight held at " + step + ".", flush=True)
        raise
    finally:
        try:
            require(job_snapshot() == before)
        except Exception:
            print("Observation preflight held at inventory configuration readback.", flush=True)
            raise
    print("Read-only assignment, role and transfer readiness passed. Scheduled configuration preserved.")


PROBE = r'''from hashlib import sha256
from os import environ as env

_SCOPE = """
WITH cfg AS (SELECT CAST(? AS bigint) AS tenant, CAST(? AS bigint) AS reviewer),
signed_in AS (
 SELECT DISTINCT u.role FROM public.users u JOIN public.auth_sessions s ON s.user_id=u.id
 JOIN cfg ON cfg.tenant=u.tenant_id
 WHERE u.status='Active' AND s.expires_at::timestamptz > CURRENT_TIMESTAMP
)
SELECT NOT EXISTS(SELECT 1 FROM public.wix_level1a_file_requests
                    WHERE status='Staged' OR (status='Issued' AND expires_at::timestamptz>CURRENT_TIMESTAMP))
       AND NOT EXISTS(SELECT 1 FROM public.wix_level1a_pending_scans WHERE status='Pending')
       AND NOT EXISTS(SELECT 1 FROM public.level1a_pending_scans WHERE status='Pending') AS transfers_idle,
       EXISTS(SELECT 1 FROM public.users u JOIN cfg ON cfg.tenant=u.tenant_id AND cfg.reviewer=u.id
              JOIN public.tenants t ON t.id=u.tenant_id AND t.status='Active'
              WHERE u.status='Active' AND u.identity_provider='entra' AND u.role='System Administrator'
              AND u.sensitivity_clearance IN ('Restricted','Sensitive','Highly Sensitive')) AS assigned_reviewer_valid,
       NOT EXISTS(SELECT 1 FROM signed_in WHERE role IS NULL OR role NOT IN
          ('System Administrator','Program Owner','Assessment Director','Lead Assessor','SME Assessor',
           'Auditor','Client Executive','Contributor')) AS session_roles_known,
       EXISTS(SELECT 1 FROM signed_in WHERE role IN ('System Administrator','Program Owner',
          'Assessment Director','Lead Assessor','SME Assessor','Auditor')) AS active_staff_session,
       EXISTS(SELECT 1 FROM public.observations o JOIN cfg ON o.tenant_id=cfg.tenant
              WHERE o.intake_type='Wix' AND o.source_protection='Salus Restricted'
                AND o.record_key LIKE 'OBS-WX-%' AND o.record_key<>'OBS-WX-B805F9E5D10EBC3EF63B444F'
                AND o.route_target='' AND o.routed_record_type='' AND o.routed_record_id IS NULL
                AND o.status='Awaiting review') AS pending_notice
"""
_GUARD = """
SELECT current_setting('transaction_read_only') = 'on'
   AND current_database() = 'salcapa'
   AND current_user::text = ?
   AS verified
"""


def require(value):
    if not value:
        raise ValueError


phase = 'environment'
try:
    require(sha256('\0'.join(env.get(k,'') for k in keys).encode()).hexdigest() == config)
    phase = 'connection'
    from database import connect_database
    conn = connect_database()
    try:
        phase = 'target'
        raw = conn.raw
        info = raw.info
        require(conn.backend == 'postgres' and not raw.autocommit and info.transaction_status == 0
                and info.port == 5432 and info.dbname == 'salcapa'
                and info.host == env['SALUS_POSTGRES_HOST'] and info.user == env['SALUS_POSTGRES_USER'])
        phase = 'read_only'
        raw.read_only = True
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '5s'")
        conn.execute("SET LOCAL lock_timeout = '1s'")
        conn.execute("SET LOCAL idle_in_transaction_session_timeout = '10s'")
        require(conn.execute(_GUARD, (info.user,)).fetchone()['verified'] is True)
        phase = 'query'
        rows = conn.execute(_SCOPE,params).fetchall()
        phase = 'counts'
        require(len(rows) == 1 and list(rows[0].keys()) == _SCOPE_FIELDS)
        counts = [rows[0][k] for k in _SCOPE_FIELDS]
        require(all(type(n) is bool for n in counts))
        counts = list(map(int,counts))
        phase = 'cleanup'
    finally:
        try:
            conn.rollback()
        finally:
            conn.close()
except Exception:
    print(marker + "STOP:" + phase, flush=True)
    raise SystemExit(1)
print(marker + ",".join(map(str, counts)), flush=True)
'''
