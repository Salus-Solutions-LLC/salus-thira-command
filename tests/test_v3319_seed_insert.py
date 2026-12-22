"""Exercise the real recovery insert against the application schema without Azure."""
import ast
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def test_seed_revision_insert():
    root = Path(__file__).resolve().parents[1]
    schema = ast.parse((root / "salcapa_discovery.py").read_text(encoding="utf8"))
    definition, = [ast.literal_eval(n.value) for n in schema.body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "SCHEMA" for t in n.targets)]
    fixture = ast.parse((root / "tools/v3319_azure_pitr_fixture.py").read_text(encoding="utf8"))
    insert, = [n for n in ast.walk(fixture) if isinstance(n, ast.Call)
               and isinstance(n.func, ast.Attribute) and n.func.attr == "execute"
               and n.args and isinstance(n.args[0], ast.Constant)
               and str(n.args[0].value).startswith("INSERT INTO discovery_library_revisions ")]
    sql = ast.literal_eval(insert.args[0])
    assert sql.count("?") == len(insert.args[1].elts) == 7
    assert any(isinstance(n, ast.Call) and ast.unparse(n) == "conn.execute(SCHEMA)"
               and n.lineno < insert.lineno for n in ast.walk(fixture))
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute(definition)
        db.execute(definition)
        row = (1, "topic", 1, "topic", json.dumps({"status": "ready"}), 1, "2026-12-22")
        db.execute(sql, row)
        assert db.execute("SELECT * FROM discovery_library_revisions").fetchall() == [row]
