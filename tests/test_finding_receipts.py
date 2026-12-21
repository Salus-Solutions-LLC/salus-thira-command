"""Synthetic action replay checks against the actual handler and table definitions."""
import ast
import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional

import pytest
from fastapi import HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError

SOURCE = (Path(__file__).resolve().parents[1] / 'app.py').read_text('utf-8-sig')
KEY = 'a' * 32


@pytest.fixture
def flow(tmp_path):
    def connect():
        c = sqlite3.connect(tmp_path / 'practice.sqlite', timeout=8)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        return c

    c = connect()
    c.executescript("""
        CREATE TABLE tenants(id INTEGER PRIMARY KEY);
        INSERT INTO tenants VALUES(1),(2);
        CREATE TABLE assessments(id INTEGER PRIMARY KEY);
        INSERT INTO assessments VALUES(11),(12);
        CREATE TABLE audit_test(tenant INTEGER, finding INTEGER);
    """)
    for table in ('intel_findings', 'intel_collection_receipts'):
        start = SOURCE.index('CREATE TABLE IF NOT EXISTS ' + table + ' (')
        c.executescript(SOURCE[start:SOURCE.index(');', start)+2])
    c.close()

    def check(req, gate):
        if req.get('deny') == gate:
            raise HTTPException(403, 'Access denied')

    def audit(conn, action, kind, fid, message, actor, tenant_override):
        assert action == 'SALINTEL_COLLECT'
        conn.execute('INSERT INTO audit_test VALUES(?,?)', (tenant_override, fid))
        if state.get('fault'):
            raise RuntimeError('Simulated interruption')

    state = {}
    env = dict(globals(), require=check, require_salus_component_authority=check,
               tenant_id=lambda req: req['tenant_id'], actor=lambda req: req['user'],
               auth_context=lambda req: req, assessment_row_for_request=check,
               audit=audit, db=connect, now=lambda: 'test')
    nodes = [n for n in ast.parse(SOURCE).body
             if getattr(n, 'name', '') in ('IntelFindingIn', 'create_intel_finding')]
    for node in nodes:
        node.decorator_list = []
    exec(compile(ast.Module(body=nodes, type_ignores=[]), 'app.py', 'exec'), env)

    def submit(ctx=None, **changes):
        req = dict(user='Example', user_id=1, tenant_id=1, auth_mode='session')
        req.update(ctx or {})
        fields = dict(request_key=KEY, title='Practice', source='Exercise', assessment_id=11)
        fields.update(changes)
        return env['create_intel_finding'](env['IntelFindingIn'](**fields), req)

    def counts():
        conn = connect()
        try:
            return tuple(conn.execute('SELECT COUNT(*) FROM '+name).fetchone()[0]
                         for name in ('intel_findings', 'intel_collection_receipts', 'audit_test'))
        finally:
            conn.close()

    return submit, counts, state, connect


def test_concurrent_then_repeat(flow):
    submit, counts, _, _ = flow
    start = threading.Barrier(2)
    def attempt():
        start.wait(timeout=5)
        return submit()
    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = [f.result() for f in [pool.submit(attempt) for _ in range(2)]]
    assert a == b == submit() and a['id'] > 0 and 'request_key' not in a
    assert counts() == (1, 1, 1)


def test_no_content_based_merging(flow):
    submit, counts, _, _ = flow
    rows = [submit(), submit(dict(user_id=2)), submit(dict(tenant_id=2), assessment_id=12),
            submit(request_key='b'*32), submit(request_key=None)]
    assert len({r['id'] for r in rows}) == 5
    assert counts() == (5, 4, 5)


def test_recheck_scope_on_every_call(flow):
    submit, counts, _, _ = flow
    first = submit()
    for ctx in [dict(deny=gate) for gate in ('write', 'SalINTEL', 11)] + [
            dict(auth_mode='prototype'), dict(user_id=None), dict(user_id=True)]:
        with pytest.raises(HTTPException) as exc:
            submit(ctx)
        assert exc.value.status_code == 403
    assert submit(dict(auth_mode='oidc')) == first
    assert counts() == (1, 1, 1)


def test_unresolved_or_changed_receipt(flow):
    submit, counts, _, connect = flow
    first = submit()
    for changes in [dict(title='New'), dict(source='Other'), dict(source_locator='Other'),
                    dict(details='New'), dict(assessment_id=12), dict(assessment_id=None)]:
        with pytest.raises(HTTPException) as exc:
            submit(**changes)
        assert exc.value.status_code == 409 and first['title'] not in exc.value.detail
    assert counts() == (1, 1, 1)
    conn = connect()
    conn.execute('DELETE FROM intel_findings WHERE id=?', (first['id'],))
    conn.commit()
    conn.close()
    with pytest.raises(HTTPException) as exc:
        submit()
    assert exc.value.status_code == 409
    assert counts() == (0, 1, 1)


def test_later_review_is_not_an_original_receipt(flow):
    submit, counts, _, connect = flow
    first = submit()
    conn = connect()
    conn.execute("UPDATE intel_findings SET status='Qualified', operational_significance='Review' "
                 "WHERE id=?", (first['id'],))
    conn.commit()
    conn.close()
    with pytest.raises(HTTPException) as exc:
        submit()
    assert exc.value.status_code == 409 and 'Review' not in exc.value.detail
    assert counts() == (1, 1, 1)


def test_rollback_all_or_nothing(flow):
    submit, counts, state, _ = flow
    state['fault'] = True
    with pytest.raises(RuntimeError, match='interruption'):
        submit()
    assert counts() == (0, 0, 0)
    state.clear()
    assert submit() == submit()
    assert counts() == (1, 1, 1)


def test_reject_invalid_fields(flow):
    submit, counts, _, _ = flow
    for fields in [dict(request_key=''), dict(request_key='g'*32), dict(request_key=KEY+'a'),
                   dict(user_id=5), dict(tenant_id=2)]:
        with pytest.raises(ValidationError):
            submit(**fields)
    assert counts() == (0, 0, 0)


def test_portable_finding_receipts(tmp_path):
    """Exercise the real tenant archive and restore in an isolated demo process."""
    import os
    import subprocess
    import sys

    env = {k: v for k, v in os.environ.items() if not k.startswith("SALUS_")}
    env.update(SALUS_DB_BACKEND="sqlite", SALUS_DB_PATH=str(tmp_path/"demo.sqlite"),
               SALUS_BACKUP_DIR=str(tmp_path/"backups"), SALUS_AUTH_MODE="prototype",
               SALUS_LOCAL_STORAGE_DIR=str(tmp_path/"storage"), SALUS_SEED_DEMO="1")
    source = r"""
from types import SimpleNamespace
import json
import app
from portable_backup import collect_tenant_records, replace_tenant_records, validate_records

conn = app.db()
uid = conn.execute(
    "INSERT INTO users(tenant_id,username,role,created_at,updated_at) "
    "VALUES(1,'test-finding-author','Assessment Director','t','t')"
).lastrowid
conn.commit()
app.auth_context = lambda req: dict(auth_mode="session", user_id=uid, tenant_id=1,
                                    role="Assessment Director", user="test-finding-author")
def send(key):
    body = app.IntelFindingIn(title="Fictional observation", source="Practice", request_key=key)
    return app.create_intel_finding(body, SimpleNamespace(state=SimpleNamespace()))

def blocked(key):
    try:
        send(key)
    except app.HTTPException as exc:
        assert exc.status_code == 409
    else:
        raise AssertionError("Action was replayed without an original receipt")

first, later = '1'*32, '2'*32
original = send(first)
archive = json.loads(json.dumps(collect_tenant_records(conn, 1)))
table = "intel_collection_receipts"
assert table in archive, "The portable archive lost the receipt table"
assert len(archive[table]) == 1
stamp = archive[table][0]
assert stamp['finding_id'] == original['id']
assert not validate_records(archive, 1)
for patch in (dict(tenant_id=2), dict(finding_id=-1), dict(user_id=999999),
              dict(request_key="invalid"), dict(user_id=True), dict(finding_id=True)):
    invalid = {**archive,table:[{**stamp,**patch}]}
    assert validate_records(invalid,1)
    try:
        replace_tenant_records(conn,1,invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("Bad receipt accepted")
assert validate_records({**archive,table:[stamp,stamp]},1)
assert validate_records({**archive,table:[stamp,dict(stamp,request_key=later)]},1)
assert validate_records({**archive,table:None},1)
for collection, linked in [('users',uid),('intel_findings',original['id'])]:
    for wrong in (2,True):
        rows = [dict(row,tenant_id=wrong) if row['id']==linked else row for row in archive[collection]]
        assert validate_records({**archive,collection:rows},1)
# The export must exclude another tenant's spent key and preserve it during restore.
conn.execute("INSERT INTO tenants(id,name,slug,status,created_at) "
             "VALUES(81,'Other','receipt-other','Active','t')")
conn.execute("INSERT INTO intel_collection_receipts(tenant_id,user_id,request_key,finding_id) "
             "VALUES(81,17,?,NULL)",(first,))
conn.commit()
assert collect_tenant_records(conn,1)[table] == archive[table]

assert send(first) == original
# A clean destination starts with no local receipts.
conn.execute("DELETE FROM intel_collection_receipts WHERE tenant_id=1")
conn.commit()
replace_tenant_records(conn,1,archive)
conn.commit()
assert send(first) == original
assert send(later)['id'] != original['id']
# Restoring an earlier snapshot cannot make a later action replayable.
replace_tenant_records(conn,1,archive)
conn.commit()
assert send(first) == original
blocked(later)
# An older archive lacking the new table is readable. Local keys stay spent.
legacy = {k:v for k,v in archive.items() if k!=table}
replace_tenant_records(conn,1,legacy)
conn.commit()
blocked(first)
blocked(later)
assert conn.execute("SELECT COUNT(*) FROM intel_findings WHERE tenant_id=1").fetchone()[0] == len(archive['intel_findings'])
assert not validate_records(collect_tenant_records(conn,1),1)
assert conn.execute("SELECT COUNT(*) FROM intel_collection_receipts WHERE tenant_id=81").fetchone()[0] == 1
# Restore a backup containing spent keys on a clean destination.
spent = collect_tenant_records(conn,1)
conn.execute("DELETE FROM intel_collection_receipts WHERE tenant_id=1")
conn.commit()
replace_tenant_records(conn,1,spent)
conn.commit()
blocked(first)
blocked(later)

conn.close()
"""
    result = subprocess.run([sys.executable, "-B", "-c", source], env=env,
                            cwd=Path(__file__).resolve().parents[1], capture_output=True,
                            text=True, timeout=60)
    assert result.returncode == 0, result.stderr[-1000:]
