"""Recovery proof for the authorized temporary PostgreSQL copy only."""

import json
import os
import re
from uuid import uuid4

from database import connect_database
from salcapa_discovery import NAMES, SCHEMA


EXPECTED_HOST = "salcapa-dev-b48224-dl-pitr-20261219-r10.postgres.database.azure.com"
SYNTHETIC_TENANT = 2_000_000_111
OTHER_SYNTHETIC_TENANT = 2_000_000_112


def connect_to_restore():
    if (
        os.environ.get("SALUS_POSTGRES_HOST") != EXPECTED_HOST
        or os.environ.get("SALUS_POSTGRES_DATABASE") != "salcapa"
        or os.environ.get("SALUS_DB_BACKEND") != "postgres"
        or os.environ.get("SALUS_POSTGRES_AUTH") != "managed_identity"
        or os.environ.get("SALUS_POSTGRES_SSLMODE") not in {"require", "verify-full"}
    ):
        raise RuntimeError("Recovery proof requires the exact private restore target")
    db = connect_database()
    if db.raw.info.host != EXPECTED_HOST or db.raw.info.dbname != "salcapa":
        db.close()
        raise RuntimeError("Recovery connection did not match the temporary host")
    return db


def temporary_row(db, key):
    return db.execute(
        """SELECT revision,data_json FROM discovery_library_revisions
        WHERE tenant_id=? AND topic_key=?""",
        (SYNTHETIC_TENANT, key),
    ).fetchone()


def audit_count(db, key):
    return db.execute(
        """SELECT COUNT(*) FROM audit_log
        WHERE tenant_id=? AND action='DISCOVERY_SAVE' AND detail=?""",
        (SYNTHETIC_TENANT, f"topic={key} revision=1"),
    ).fetchone()[0]


def main():
    receipt = os.environ.get("SALUS_DISCOVERY_RECOVERY_RECEIPT", "")
    if not re.fullmatch(r"salus_discovery_recovery_[0-9a-f]{32}=", receipt):
        raise RuntimeError("Recovery proof requires the exact execution receipt marker")
    db = connect_to_restore()
    topic_key = f"recovery-fictional-{uuid4().hex}"
    try:
        db.execute(SCHEMA)
        db.execute(NAMES)
        db.commit()
        db.execute(SCHEMA)
        db.execute(NAMES)
        db.commit()
        if audit_count(db, topic_key) != 0:
            raise RuntimeError("Synthetic exercise key already exists")
        db.execute(
            "INSERT INTO discovery_library_names (tenant_id,name_key,topic_key) VALUES (?,?,?)",
            (SYNTHETIC_TENANT, topic_key, topic_key),
        )
        db.execute(
            """INSERT INTO discovery_library_revisions
            (tenant_id,topic_key,revision,name_key,data_json,author_id,recorded_at)
            VALUES (?,?,1,?,?,?,CURRENT_TIMESTAMP::text)""",
            (SYNTHETIC_TENANT, topic_key, topic_key,
             json.dumps({"status": "draft", "content": {"title": "Fictional recovery check"}}), 1),
        )
        db.execute(
            """INSERT INTO audit_log (ts,user_name,action,entity_type,detail,tenant_id)
            VALUES (CURRENT_TIMESTAMP::text,'Fictional recovery check','DISCOVERY_SAVE','discovery_topic',?,?)""",
            (f"topic={topic_key} revision=1", SYNTHETIC_TENANT),
        )
        db.commit()
    finally:
        db.close()

    db = connect_to_restore()
    try:
        row = temporary_row(db, topic_key)
        if not row or row[0] != 1 or json.loads(row[1])["status"] != "draft":
            raise RuntimeError("Synthetic draft could not be read from a new session")
        if db.execute(
            "SELECT 1 FROM discovery_library_names WHERE tenant_id=? AND topic_key=?",
            (OTHER_SYNTHETIC_TENANT, topic_key),
        ).fetchone():
            raise RuntimeError("Synthetic reservation was visible under the wrong tenant")
        if audit_count(db, topic_key) != 1:
            raise RuntimeError("Synthetic audit evidence is missing or duplicated")
        db.execute(
            "DELETE FROM discovery_library_revisions WHERE tenant_id=? AND topic_key=?",
            (SYNTHETIC_TENANT, topic_key),
        )
        db.rollback()
        if not temporary_row(db, topic_key):
            raise RuntimeError("Synthetic revision was lost after rollback")
    finally:
        db.close()
    print(receipt + "DISCOVERY_TEMPORARY_COPY_SCHEMA_DRAFT_AUDIT_AND_ROLLBACK_PASSED")


if __name__ == "__main__":
    main()
