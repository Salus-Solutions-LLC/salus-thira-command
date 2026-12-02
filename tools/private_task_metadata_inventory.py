"""Offline candidate component for a separately authorized metadata census.

No command-line execution entry point, credential loading, or retention writes.
Callers must supply previously approved, exact-bound connection and census adapters.
"""
from datetime import datetime, timezone
import hashlib
import re
import time

try:
    import salus_source_hold_snapshot as snapshot
    import salus_control_once as optimized
except ModuleNotFoundError:
    from tools import private_source_hold_snapshot as snapshot
    from tools import source_hold_control_once as optimized

TASK = "SALUS-WHITE-PAPER-24H-MERGE-20261128"
BUDGET_SECONDS = 780

# Only source identity, version, and processing state are needed for the inventory.
TABLE_FIELDS = (
    ("source_item_id", ("source_drive_id", "source_etag", "source_sha256",
                        "source_modified_at", "status", "source_archive_item_id",
                        "source_archive_etag")),
    ("item_id", ("drive_id", "pending_id", "etag", "status", "updated_at")),
    ("source_item_id", ("status",)),
)


def read_database(connect, control_projection, *, deadline, clock):
    connection = optimized.connect_once(connect, snapshot)
    session = None
    try:
        session = snapshot.ReadOnlySession(connection, deadline=deadline, clock=clock)
        controls = control_projection(session)
        observations = []
        for statement, (identity, version_fields) in zip(snapshot.METADATA_SQL, TABLE_FIELDS, strict=True):
            rows = session.execute(statement).fetchall()
            snapshot.require(len(rows) <= snapshot.MAX_ROWS, "INVENTORY_ROW_BOUND")
            observations.append([
                [row[identity], *(row[key] for key in version_fields)] for row in rows
            ])
        result = {"representations": observations, "control_projection": controls}
        snapshot.require(len(snapshot.canonical(result)) <= 24 * 1024 * 1024,
                         "INVENTORY_OBSERVATION_BOUND")
        return result
    finally:
        if session is not None:
            session.close()
        else:
            try:
                connection.rollback()
            finally:
                connection.close()


def collect_inventory(read_observation, source_census, *, binding, clock=time.monotonic):
    """Validate a task-bound pair of observations before generating an inventory."""
    snapshot.require(set(binding) == {"task", "attempt", "run", "workflow_commit"}
                     and binding.get("task") == TASK
                     and type(binding.get("attempt")) is int and binding["attempt"] == 1
                     and re.fullmatch(r"\d{1,20}", str(binding.get("run", "")))
                     and re.fullmatch(r"[a-f0-9]{40}", str(binding.get("workflow_commit", ""))),
                     "INVENTORY_RUN_SCOPE")
    deadline = clock() + BUDGET_SECONDS
    before = read_observation(deadline=deadline, clock=clock)
    physical_before = source_census()
    snapshot.require(clock() < deadline, "INVENTORY_DEADLINE")
    physical_after = source_census()
    after = read_observation(deadline=deadline, clock=clock)
    snapshot.require(clock() < deadline, "INVENTORY_DEADLINE")
    snapshot.require(before["control_projection"] == after["control_projection"],
                     "INVENTORY_CONTROL_DRIFT")
    snapshot.require(before["representations"] == after["representations"]
                     and physical_before == physical_after, "INVENTORY_VERSION_DRIFT")
    snapshot.require(bool(physical_after) and len(physical_after) <= 100_000 and all(
        isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_!.-]{8,256}", key)
        and isinstance(value, (tuple, list)) and len(value) == 2 and all(
            isinstance(field, str) and bool(field) for field in value
        )
        for key, value in physical_after.items()
    ), "INVENTORY_PHYSICAL_IDENTITY")
    representations = after["representations"]
    snapshot.require(isinstance(representations, list) and len(representations) == len(TABLE_FIELDS)
                     and all(isinstance(group, list) and len(group) <= snapshot.MAX_ROWS
                             and all(isinstance(row, list) and len(row) == len(fields) + 1
                                     and isinstance(row[0], str)
                                     and re.fullmatch(r"[A-Za-z0-9_!.-]{8,256}", row[0])
                                     for row in group)
                             for group, (_, fields) in zip(representations, TABLE_FIELDS, strict=True)),
                     "INVENTORY_REPRESENTATION_SHAPE")
    represented = {row[0] for group in representations for row in group}
    snapshot.require(set(physical_after) <= represented, "INVENTORY_UNREPRESENTED_PHYSICAL")
    exact_physical_versions = {(row[0], row[2]) for row in representations[0]}
    exact_physical_versions.update((row[0], row[3]) for row in representations[1])
    unresolved = sorted(source_id for source_id, version in physical_after.items()
                        if (source_id, version[0]) not in exact_physical_versions)
    return {
        "schema": 1,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "binding": dict(binding),
        "physical_versions": dict(physical_after),
        "metadata_columns": [[key, *fields] for key, fields in TABLE_FIELDS],
        "representations": representations,
        "represented_files": len(represented),
        "physical_files": len(physical_after),
        "physical_versions_without_matching_representation": unresolved,
        "control_projection_sha256": hashlib.sha256(
            snapshot.canonical(after["control_projection"])).hexdigest(),
        "database_writes": 0,
        "new_consideration_receipts": 0,
        "source_bodies_exported": False,
        "scope": "Stable source metadata census only. No source consideration or qualification.",
    }


def execute(connect, intake, helper, manifest, activation, binding):
    """Collect and retain metadata only after source and destination checks."""
    import base64

    fields = ("task", "attempt", "run", "workflow_commit")
    expected = {key: binding[key] for key in fields}
    snapshot.require(expected["task"] == TASK and expected["attempt"] == 1,
                     "INVENTORY_RUN_SCOPE")
    root = f"{intake.config.drive_id}:{intake.config.folder_item_id}"
    snapshot.require(manifest.digest(root.encode()) == activation["source_root_sha256"],
                     "SNAPSHOT_ROOT")
    public_key = base64.b64decode(activation["recipient_public_pem_base64"], validate=True)
    snapshot.require(manifest.digest(public_key) == activation["public_key_sha256"],
                     "SNAPSHOT_RECIPIENT")
    destination = manifest.private_destination(intake, activation["destination_sha256"],
                                               activation["owner_sha256"])

    def observe(*, deadline, clock):
        return read_database(connect, helper.protected_source_controls, deadline=deadline, clock=clock)

    result = collect_inventory(observe, lambda: helper.source_census(intake), binding=expected)
    result["binding"] = binding
    envelope = manifest.seal(result, public_key, binding)
    retained = manifest.retain_private(intake, destination, envelope, binding, activation["owner_sha256"])
    print("SOURCE_HOLD_SNAPSHOT_RETAINED=1", flush=True)
    print("SOURCE_HOLD_SNAPSHOT_ENCRYPTED_BYTES=" + str(retained["encrypted_bytes"]), flush=True)
    print("SOURCE_HOLD_SNAPSHOT_ENCRYPTED_SHA256=" + retained["encrypted_sha256"], flush=True)
    for key, value in (
        ("OWNER_ONLY_VERIFIED", 1), ("DATABASE_WRITES", 0), ("DATABASE_METADATA_EQUAL", 1),
        ("PHYSICAL_VERSIONS_EQUAL", 1), ("PROTECTED_CONTROLS_EQUAL", 1), ("COMPLETE", 1),
    ):
        print(f"SOURCE_HOLD_SNAPSHOT_{key}={value}", flush=True)
    print("TASK_METADATA_INVENTORY_SCOPE_VERIFIED=1", flush=True)
