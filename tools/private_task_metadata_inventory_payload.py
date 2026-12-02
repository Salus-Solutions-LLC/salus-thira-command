"""Bind a fresh metadata-only inventory to exact source and current runtime evidence."""
import argparse
import base64
import hashlib
import json
import re
import zlib
from pathlib import Path

from tools import private_source_hold_snapshot_transport8 as frozen
from tools.private_task_metadata_inventory import TASK

ACT = "deploy/azure/activations/white-paper-knowledge-inventory-20261201.json"
WORKFLOW = ".github/workflows/salus-white-paper-knowledge-inventory-20261201.yml"
TEMPLATE = "infra/azure/white-paper-knowledge-inventory-job.bicep"
MODULE = "tools/private_task_metadata_inventory.py"
GUARDS = frozenset({WORKFLOW, TEMPLATE, MODULE, "tools/private_task_metadata_inventory_payload.py",
                   "tests/test_private_task_metadata_inventory.py",
                   "tests/test_private_task_metadata_inventory_payload.py"})
LIMITS = {"attempts": 1, "database_writes": 0, "new_consideration_receipts": 0,
          "private_encrypted_files": 1, "execution_seconds": 900,
          "observation_seconds": 780, "replica_retries": 0, "encrypted_bytes": 8_000_000}
PIN_NAMES = ("source_root_sha256", "destination_sha256", "owner_sha256", "public_key_sha256")
FINGERPRINTS = ("resourceFp", "identityFp", "configurationFp")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode()).hexdigest()


def read_activation(root):
    root = Path(root)
    scope = json.loads((root / ACT).read_bytes())
    expected = {"schema", "task", "activation", "limits", "bindings", "guarded_sha256", "base_commit"}
    require(set(scope) == expected and type(scope["schema"]) is int and scope["schema"] == 1
            and re.fullmatch("[a-f0-9]{40}", scope["base_commit"])
            and scope["task"] == TASK and scope["activation"] == "white-paper-knowledge-inventory-20261201"
            and set(scope["limits"]) == set(LIMITS)
            and all(type(scope["limits"][k]) is int and scope["limits"][k] == v
                    for k, v in LIMITS.items()), "TASK_INVENTORY_ACTIVATION_SCOPE")
    guarded = scope["guarded_sha256"]
    require(set(guarded) == GUARDS, "TASK_INVENTORY_GUARD_SCOPE")
    for name, digest in guarded.items():
        require(frozen.sha(frozen.canonical((root / name).read_bytes())) == digest,
                "TASK_INVENTORY_SOURCE_DRIFT")
    binding = scope["bindings"]
    require(set(binding) == {*PIN_NAMES, "receipt_sha256", "runtime_image", "app", "worker"}
            and all(re.fullmatch("[a-f0-9]{64}", binding[k]) for k in (*PIN_NAMES, "receipt_sha256"))
            and re.fullmatch(r"[a-z0-9.]+/salcapa@sha256:[a-f0-9]{64}", binding["runtime_image"]),
            "TASK_INVENTORY_BINDING_SCOPE")
    for resource in ("app", "worker"):
        require(set(binding[resource]) == set(FINGERPRINTS)
                and all(re.fullmatch("[a-f0-9]{64}", v) for v in binding[resource].values()),
                "TASK_INVENTORY_RUNTIME_SCOPE")
    return scope


def validate_runtime(scope, app, worker):
    binding = scope["bindings"]
    for name, obj, resource_type in (
        ("app", app, "microsoft.app/containerapps"), ("worker", worker, "microsoft.app/jobs"),
    ):
        require(str(obj.get("type", "")).lower() == resource_type, "TASK_INVENTORY_RESOURCE_SCOPE")
        props = obj["properties"]
        containers = props["template"]["containers"]
        require(len(containers) == 1 and containers[0]["image"] == binding["runtime_image"],
                "TASK_INVENTORY_RUNTIME_IMAGE")
        selected = {"identity": obj["identity"], "template": props["template"],
                    "configuration": props["configuration"]}
        actual = {
            "resourceFp": hashlib.sha256(obj["id"].encode()).hexdigest(),
            "identityFp": fingerprint(obj["identity"]),
            "configurationFp": fingerprint(selected),
        }
        require(actual == binding[name], "TASK_INVENTORY_RUNTIME_DRIFT")
    entries = worker["properties"]["template"]["containers"][0]["env"]
    names = [entry.get("name") for entry in entries]
    require(len(names) == len(set(names)), "TASK_INVENTORY_WORKER_AMBIGUOUS")
    env = {e["name"]: e.get("value") for e in entries}
    require(env.get("SALUS_DB_BACKEND") == "postgres" and env.get("SALUS_POSTGRES_AUTH") == "entra",
            "TASK_INVENTORY_DB_AUTH")
    source = f'{env["SALUS_M365_INTAKE_DRIVE_ID"]}:{env["SALUS_M365_INTAKE_FOLDER_ITEM_ID"]}'
    require(hashlib.sha256(source.encode()).hexdigest() == binding["source_root_sha256"],
            "TASK_INVENTORY_SOURCE_ROOT")


def bundle(root, run, attempt, commit):
    root = Path(root)
    require(attempt == '1' and re.fullmatch(r'[0-9]{1,20}', str(run))
            and re.fullmatch(r'[a-f0-9]{40}', commit), 'TASK_INVENTORY_RUN_SCOPE')
    scope = read_activation(root)
    # Compile the frozen successful transport template offline. No consumed trigger or job is invoked.
    script = base64.b64decode(frozen.bundle(root, run, attempt, commit), validate=True).decode()
    encoded, data = frozen.unpack(script)
    route = data["activation"]
    require(all(route[key] == scope["bindings"][key] for key in PIN_NAMES),
            "TASK_INVENTORY_PRIVATE_ROUTE_DRIFT")
    data["binding"] = {
        "task": TASK, "run": str(run), "attempt": 1, "workflow_commit": commit,
        "activation_sha256": frozen.sha(frozen.canonical((root / ACT).read_bytes())),
        "binding_receipt_sha256": scope["bindings"]["receipt_sha256"],
        "source_bindings": scope["guarded_sha256"], "public_key_sha256": route["public_key_sha256"],
    }
    data["modules"].append({"name": "salus_task_metadata_inventory",
                            "source": base64.b64encode((root / MODULE).read_bytes()).decode()})
    fresh = base64.b64encode(zlib.compress(json.dumps(data, separators=(",", ":")).encode(), 9)).decode()
    require(script.count(repr(encoded)) == 1 and script.count("snapshot.execute(") == 1,
            "TASK_INVENTORY_FROZEN_TEMPLATE_SCOPE")
    script = script.replace(repr(encoded), repr(fresh), 1)
    script = script.replace("snapshot.execute(", "sys.modules['salus_task_metadata_inventory'].execute(", 1)
    script = script.replace(
        "lambda: sys.modules['salus_source_query_trace'].connect_traced(lambda: sys.modules['salus_control_once'].connect_once(connect_database,snapshot),snapshot)",
        "connect_database", 1)
    require("snapshot.execute(" not in script and "connect_traced(" not in script
            and len(script.encode()) <= 100000, "TASK_INVENTORY_BOOTSTRAP_SCOPE")
    compile(script, "<bound-task-metadata-inventory>", "exec")
    return base64.b64encode(script.encode()).decode()


def verify_console(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    expected = ("DATABASE_METADATA_EQUAL", "PHYSICAL_VERSIONS_EQUAL", "PROTECTED_CONTROLS_EQUAL")
    for field in expected:
        require([m.group(1) for line in lines if (m := re.search(
            rf"\bSOURCE_HOLD_SNAPSHOT_{field}=([01])\s*$", line))] == ["1"],
            "TASK_INVENTORY_DRIFT_OR_DUPLICATE")
    require(sum(line.rstrip().endswith("TASK_METADATA_INVENTORY_SCOPE_VERIFIED=1")
                for line in lines) == 1, "TASK_INVENTORY_MARKER_UNVERIFIED")


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_subparsers(dest="mode", required=True)
    payload = modes.add_parser("payload")
    for key in ("run", "attempt", "commit"):
        payload.add_argument("--" + key, required=True)
    preflight = modes.add_parser("preflight")
    preflight.add_argument("--app", required=True)
    preflight.add_argument("--worker", required=True)
    console = modes.add_parser("console")
    console.add_argument("--log", required=True)
    args = parser.parse_args()
    try:
        if args.mode == "payload":
            print(bundle(Path.cwd(), args.run, args.attempt, args.commit))
        elif args.mode == "preflight":
            validate_runtime(read_activation(Path.cwd()), frozen.read_json(args.app),
                             frozen.read_json(args.worker))
            print("TASK_METADATA_INVENTORY_RUNTIME_BINDINGS_VERIFIED=1")
        else:
            verify_console(args.log)
            print("TASK_METADATA_INVENTORY_TERMINAL_SCOPE_VERIFIED=1")
    except Exception:
        raise SystemExit("TASK_METADATA_INVENTORY_GUARD_STOP") from None


if __name__ == "__main__":
    main()
