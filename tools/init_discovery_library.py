"""Explicit additive migration for the selected application database. No automatic activation."""
import sqlite3
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from salcapa_discovery import SCHEMA, NAMES
from salcapa_flywheel import SCHEMA as WORK
def initialize(conn):
    try:
        # SQLite does not implicitly begin a transaction for DDL.
        if isinstance(conn, sqlite3.Connection) and not conn.in_transaction:
            conn.execute('BEGIN')
        conn.execute(SCHEMA)
        conn.execute(NAMES)
        conn.execute(WORK)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
if __name__=='__main__':
    if sys.argv[1:]!=['--apply']:raise SystemExit("Run only in a reviewed migration window with --apply")
    from database import connect_database
    db=connect_database()
    try:initialize(db)
    finally:db.close()
