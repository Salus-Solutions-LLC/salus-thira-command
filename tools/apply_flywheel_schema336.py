"""Add only the missing Flywheel review store. No record, permission or identity changes."""
import os
import re


def require(condition):
    if not condition:
        raise RuntimeError("Flywheel migration held")


def migrate(db, ddl):
    # Sole DDL is the frozen v3.336 schema, in a transaction on the existing application connection.
    columns = ("tenant_id","scope","state","fingerprint","content","route","author","reviewer","receipt","created")
    try:
        q = db.execute
        q("SET LOCAL lock_timeout='3s'")
        q("SET LOCAL statement_timeout='10s'")
        require(tuple(q("SELECT current_schema(), current_user, current_database()").fetchone())
                == ("public","salcapa-dev-b48224-identity","salcapa"))
        require(q("SELECT to_regclass('public.discovery_library_revisions') IS NOT NULL AND "
                  "to_regclass('public.discovery_library_names') IS NOT NULL AND "
                  "to_regclass('public.discovery_work') IS NULL").fetchone()[0])
        require(ddl.strip().startswith("CREATE TABLE IF NOT EXISTS discovery_work (") and ";" not in ddl)
        q(ddl.replace("IF NOT EXISTS discovery_work", "public.discovery_work", 1))
        found = q("SELECT column_name, data_type, is_nullable FROM information_schema.columns "
                  "WHERE table_schema='public' AND table_name='discovery_work' ORDER BY ordinal_position").fetchall()
        require([tuple(r) for r in found] == [(name, "integer" if name in ("tenant_id","author","reviewer")
                 else "text", "YES" if name == "reviewer" else "NO") for name in columns])
        require(q("SELECT count(*) FROM pg_constraint WHERE conrelid='public.discovery_work'::regclass "
                  "AND contype='p' AND conkey=ARRAY[1,2]::smallint[]").fetchone()[0] == 1)
        require(q("SELECT count(*) FROM information_schema.table_privileges WHERE table_schema='public' "
                  "AND table_name='discovery_work' AND grantee='PUBLIC'").fetchone()[0] == 0)
        require(q("SELECT count(*) FROM public.discovery_work").fetchone()[0] == 0)
        db.commit()
    except Exception:
        db.rollback()
        raise


def main():
    from database import connect_database
    from salcapa_flywheel import SCHEMA
    marker = os.environ["SALUS_DISCOVERY_MIGRATION_RECEIPT"]
    require(re.fullmatch("salus_discovery_migration_[0-9a-f]{32}=", marker))
    require(os.environ["SALUS_POSTGRES_AUTH"]=="managed_identity" and os.environ["SALUS_DB_BACKEND"]=="postgres")
    require(os.environ["SALUS_POSTGRES_SSLMODE"] in ("require","verify-full"))
    db = connect_database()
    try:
        require(db.raw.info.host=="salcapa-dev-b48224-pg.postgres.database.azure.com" and db.raw.info.dbname=="salcapa")
        migrate(db.raw, SCHEMA)
        require(db.raw.execute("SELECT to_regclass('public.discovery_work') IS NOT NULL").fetchone()[0])
    finally:
        db.close()
    print(marker + "DISCOVERY_LIVE_ADDITIVE_MIGRATION_READBACK_PASSED")


if __name__ == "__main__":
    main()
