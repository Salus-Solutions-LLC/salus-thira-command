"""Explicit, additive migration. No automatic schema changes on startup."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from salcapa_board_requests import SCHEMA


def initialize(conn):
    try:
        conn.execute(SCHEMA)
        conn.execute("SELECT tenant_id,subject,ticket,issued,state,reviewer,topic FROM discovery_board_review WHERE 1=0")
        conn.commit()
    except Exception:
        conn.rollback()
        raise


if __name__ == "__main__":
    if sys.argv[1:] != ["--apply"]:
        raise SystemExit("Requires a reviewed migration window and --apply")
    from database import connect_database
    conn = connect_database()
    try:
        initialize(conn)
    finally:
        conn.close()
