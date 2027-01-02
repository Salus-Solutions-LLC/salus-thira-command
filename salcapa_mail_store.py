"""Isolated subscription store. Runtime credentials cannot migrate the production schema."""
from dataclasses import dataclass
import sqlite3

SCHEMA = """
CREATE SCHEMA IF NOT EXISTS private_mailing;
REVOKE ALL ON SCHEMA private_mailing FROM PUBLIC;
CREATE TABLE IF NOT EXISTS private_mailing.library_proof(
 scope TEXT, kind TEXT, proof TEXT, subject TEXT, expiry BIGINT, PRIMARY KEY(scope,kind,proof));
CREATE TABLE IF NOT EXISTS private_mailing.library_consent(
 scope TEXT, account TEXT, rev INTEGER, stamp TEXT, choices TEXT, PRIMARY KEY(scope,account,rev));
CREATE TABLE IF NOT EXISTS private_mailing.library_claim(
 scope TEXT, account TEXT, item TEXT, rev INTEGER, stamp TEXT, PRIMARY KEY(scope,account,item));
CREATE TABLE IF NOT EXISTS private_mailing.destinations(
 scope TEXT, account TEXT, sealed BYTEA, blocked INTEGER NOT NULL, pending_until BIGINT, PRIMARY KEY(scope,account));
CREATE TABLE IF NOT EXISTS private_mailing.rate_events(subject TEXT NOT NULL,stamp BIGINT NOT NULL);
CREATE INDEX IF NOT EXISTS rate_idx ON private_mailing.rate_events(subject,stamp);
CREATE TABLE IF NOT EXISTS private_mailing.reservations(
 scope TEXT, account TEXT, expiry BIGINT NOT NULL, PRIMARY KEY(scope,account));
REVOKE ALL ON ALL TABLES IN SCHEMA private_mailing FROM PUBLIC;
"""


@dataclass(frozen=True)
class MailDatabase:
    connect: object
    role: str


class Store:
    """Adapter for the fixed subscription statements only, never user-supplied SQL."""
    def __init__(self, db):
        self.conn = db.connect()
        try:
            cur = self.conn.execute
            cur("SET LOCAL search_path = pg_catalog, private_mailing")
            cur("SET LOCAL lock_timeout = '3s'")
            cur("SET LOCAL statement_timeout = '8s'")
            if self.conn.autocommit or type(db.role) is not str or db.role not in ("salcapa-library-send", "salcapa-library-send-02"):
                raise PermissionError("Expected a dedicated subscription transaction")
            row = cur("""SELECT current_database(), current_user, session_user,
                rolcanlogin AND NOT (rolsuper OR rolcreatedb OR rolcreaterole OR
                  rolreplication OR rolbypassrls OR EXISTS
                  (SELECT 1 FROM pg_auth_members WHERE member=r.oid)),
                has_database_privilege(current_database(),'CREATE,TEMP'),
                has_schema_privilege('private_mailing','USAGE'),
                EXISTS (SELECT 1 FROM pg_namespace n
                        WHERE left(nspname,3) <> 'pg_' AND nspname <> 'information_schema'
                        AND (has_schema_privilege(n.oid,'CREATE') OR
                            (nspname <> 'private_mailing' AND has_schema_privilege(n.oid,'USAGE'))))
                FROM pg_roles r WHERE rolname=current_user""").fetchone()
            if row != ("salcapa_library_mail", db.role, db.role, True, False, True, False):
                raise PermissionError("Unexpected subscription role or database")
            # Check effective table AND column privileges on every new connection.
            # A revoked grant or an extra right must stop the worker before it reads data.
            grants = cur("""SELECT c.relname, c.relkind, has_table_privilege(c.oid,'SELECT'),
                has_table_privilege(c.oid,'INSERT'), has_table_privilege(c.oid,'DELETE'),
                has_table_privilege(c.oid,'UPDATE,TRUNCATE,REFERENCES,TRIGGER,SELECT WITH GRANT OPTION,
                    INSERT WITH GRANT OPTION,DELETE WITH GRANT OPTION'),
                has_any_column_privilege(c.oid,'REFERENCES,UPDATE WITH GRANT OPTION,
                    SELECT WITH GRANT OPTION,INSERT WITH GRANT OPTION'),
                ARRAY(SELECT a.attname::text FROM pg_attribute a
                      WHERE a.attrelid=c.oid AND a.attnum>0 AND NOT a.attisdropped
                      AND has_column_privilege(c.oid,a.attnum,'UPDATE') ORDER BY a.attname)
                FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
                WHERE n.nspname='private_mailing' AND c.relkind IN ('r','p','f','v','m')
                ORDER BY c.relname""").fetchall()
            expected = [(name, "r", True, True, name not in ("library_claim","library_consent"),
                         False, False, ["blocked","pending_until","sealed"] if name=="destinations" else [])
                        for name in ("destinations","library_claim","library_consent",
                                     "library_proof","rate_events","reservations")]
            if grants != expected:
                raise PermissionError("Unexpected subscription table or column permissions")
        except Exception:
            self.conn.close()
            raise

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc, *_):
        if exc:
            self.conn.rollback()
        else:
            self.conn.commit()

    def executescript(self, sql):
        # Only used by the SQLite constructors. PostgreSQL must be migrated independently.
        if not sql.lstrip().startswith("CREATE TABLE IF NOT EXISTS"):
            raise ValueError("Unsupported operation")
        for table in ("destinations","rate_events","reservations","library_consent","library_claim","library_proof"):
            self.conn.execute("SELECT 1 FROM private_mailing."+table+" LIMIT 0")

    def execute(self, sql, args=()):
        if sql.startswith("CREATE TABLE IF NOT EXISTS library_proof"):
            return self.conn.execute("SELECT 1 FROM private_mailing.library_proof LIMIT 0")
        if sql == "BEGIN IMMEDIATE":
            return self.conn.execute("SELECT pg_advisory_xact_lock(734830, 19)")
        if sql.startswith("INSERT OR IGNORE INTO "):
            sql = sql.replace("INSERT OR IGNORE INTO ", "INSERT INTO ", 1) + " ON CONFLICT DO NOTHING"
        if sql.startswith("INSERT OR REPLACE INTO destinations "):
            sql = ("INSERT INTO destinations VALUES(?,?,NULL,1,NULL) ON CONFLICT(scope,account) "
                   "DO UPDATE SET sealed=NULL,blocked=1,pending_until=NULL")
        return self.conn.execute(sql.replace("?", "%s"),args)

    def executemany(self, sql, values):
        with self.conn.cursor() as cursor:
            cursor.executemany(sql.replace("?", "%s"),values)


def open_store(db):
    if isinstance(db, MailDatabase):
        return Store(db)
    return sqlite3.connect(db)
