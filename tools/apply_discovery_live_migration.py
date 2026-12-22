"""Add the Discovery Library schema to the exact governed live database."""

import os
import re

from database import connect_database
from tools.init_discovery_library import initialize


LIVE_HOST = "salcapa-dev-b48224-pg.postgres.database.azure.com"
TABLES = {"discovery_library_revisions", "discovery_library_names"}


def main():
    marker = os.environ.get("SALUS_DISCOVERY_MIGRATION_RECEIPT", "")
    if (
        not re.fullmatch(r"salus_discovery_migration_[0-9a-f]{32}=", marker)
        or os.environ.get("SALUS_POSTGRES_HOST") != LIVE_HOST
        or os.environ.get("SALUS_POSTGRES_DATABASE") != "salcapa"
        or os.environ.get("SALUS_DB_BACKEND") != "postgres"
        or os.environ.get("SALUS_POSTGRES_AUTH") != "managed_identity"
        or os.environ.get("SALUS_POSTGRES_SSLMODE") not in {"require", "verify-full"}
    ):
        raise RuntimeError("Live migration is outside its governed database scope")

    db = connect_database()
    try:
        if db.raw.info.host != LIVE_HOST or db.raw.info.dbname != "salcapa":
            raise RuntimeError("Connection did not match the governed live database")
        if not db.execute("SELECT has_schema_privilege(current_user, 'public', 'CREATE')").fetchone()[0]:
            raise RuntimeError("Managed identity lacks the existing additive migration privilege")
        initialize(db)
        rows = db.execute(
            """SELECT tablename FROM pg_catalog.pg_tables
            WHERE schemaname = 'public' AND tablename IN (?, ?)""",
            tuple(sorted(TABLES)),
        ).fetchall()
        if {row[0] for row in rows} != TABLES:
            raise RuntimeError("Discovery Library tables did not pass readback")
    finally:
        db.close()

    print(marker + "DISCOVERY_LIVE_ADDITIVE_MIGRATION_READBACK_PASSED")


if __name__ == "__main__":
    main()
