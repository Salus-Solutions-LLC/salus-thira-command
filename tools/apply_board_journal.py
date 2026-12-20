"""One additive journal on the verified board release. No membership reads or writes."""
import os
import re
import sys

from salcapa_board_requests import SCHEMA

COLUMNS = (('tenant_id','bigint'),('topic','text'),('subject','text'),('ticket','text'),
           ('issued','bigint'),('state','text'),('reviewer','bigint'))


class ShapeError(ValueError):
    pass


def matches(conn, required):
    info=conn.execute("""SELECT c.relkind AS kind,c.relpersistence AS persistence,c.relrowsecurity AS rls,
        c.relowner=(SELECT oid FROM pg_catalog.pg_roles WHERE rolname=current_user) AS owned,
        c.relispartition OR c.relhasrules OR c.relhastriggers OR c.relhassubclass AS extended
        FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname='public' AND c.relname='discovery_board_review'""").fetchone()
    if not info and not required:
        return False
    if not info or info['kind']!='r' or info['persistence']!='p' or info['rls'] or not info['owned'] or info['extended']:
        raise ShapeError("Journal ownership or type requires review")
    columns=conn.execute("""SELECT column_name, data_type, is_nullable, column_default, is_generated, is_identity
        FROM information_schema.columns WHERE table_schema='public' AND table_name='discovery_board_review'
        ORDER BY ordinal_position""").fetchall()
    expected=[(k,t,'NO',None,'NEVER','NO') for k,t in COLUMNS]
    observed=[tuple(r[z] for z in ('column_name','data_type','is_nullable','column_default','is_generated','is_identity')) for r in columns]
    keys=conn.execute("""SELECT pg_catalog.pg_get_constraintdef(oid) AS definition
        FROM pg_catalog.pg_constraint WHERE conrelid='public.discovery_board_review'::regclass
          AND contype IN ('p','u','c','f','x')""").fetchall()
    if observed!=expected or [r['definition'] for r in keys]!=['PRIMARY KEY (tenant_id, subject)']:
        raise ShapeError("Journal structure requires review")
    indexes = conn.execute("""SELECT indisprimary, indisvalid, indisready FROM pg_catalog.pg_index
        WHERE indrelid='public.discovery_board_review'::regclass""").fetchall()
    if len(indexes) != 1 or not all(indexes[0][k] for k in ('indisprimary', 'indisvalid', 'indisready')):
        raise ShapeError("Journal index requires review")
    return True


def migrate(conn):
    try:
        conn.execute("SET LOCAL lock_timeout = '5s'")
        conn.execute("SET LOCAL statement_timeout = '30s'")
        if not matches(conn,False):
            conn.execute(SCHEMA.replace('IF NOT EXISTS discovery_board_review','public.discovery_board_review'))
        matches(conn,True)
        conn.commit()
        matches(conn, True)
        conn.rollback()  # End the independent readback transaction.
    except Exception:
        conn.rollback()
        raise

def main():
    marker = os.environ.get("SALUS_DISCOVERY_MIGRATION_RECEIPT", "")
    host = "salcapa-dev-b48224-pg.postgres.database.azure.com"
    expected = {
        "SALUS_POSTGRES_HOST": host, "SALUS_POSTGRES_DATABASE": "salcapa",
        "SALUS_POSTGRES_USER": "salcapa-dev-b48224-identity",
        "SALUS_DB_BACKEND": "postgres", "SALUS_POSTGRES_AUTH": "managed_identity",
        "SALUS_POSTGRES_SSLMODE": "require", "SALUS_ALLOW_RESTORE": "0",
        "SALUS_SEED_DEMO": "0", "SALUS_SECRET_BACKEND": "environment",
    }
    if (not re.fullmatch(r"salus_board_migration_[0-9a-f]{32}=", marker)
            or not all(os.environ.get(k) == v for k, v in expected.items())
            or any(k.startswith(("SALUS_BOARD_", "SALUS_WIX_BOARD_")) for k in os.environ)):
        raise ShapeError("Unexpected migration scope")
    from database import connect_database
    db = connect_database()
    try:
        if db.raw.autocommit or db.raw.info.host != host or db.raw.info.dbname != "salcapa":
            raise ShapeError("Unexpected database")
        result = db.execute("""SELECT current_user, current_schema(),
            has_schema_privilege(current_user, 'public', 'CREATE')""").fetchone()
        if result[0] != expected["SALUS_POSTGRES_USER"] or result[1] != "public" or not result[2]:
            raise ShapeError("Unexpected identity or schema")
        migrate(db)
    finally:
        db.close()
    print(marker + "BOARD_JOURNAL_VERIFIED")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit("Board migration not verified. Reconcile without replay.")
