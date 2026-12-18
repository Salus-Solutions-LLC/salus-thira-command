"""Transaction-bound observation in the application's existing tenant audit store.

This records a candidate learning lead, never a qualified lesson or approval.
It neither commits nor starts a background process. The calling endpoint owns
the existing transaction, authorization, record lifecycle and response.
"""
import json
import hashlib


def append_review_observation(conn,*,tenant_id,actor,source_audit_id,observed_at,dialect):
    if type(tenant_id)is not int or tenant_id<1 or type(source_audit_id)is not int or source_audit_id<1:
        raise ValueError('SERVER_IDENTITY_REQUIRED')
    if dialect not in ('sqlite','postgres'):raise ValueError('UNSUPPORTED_AUDIT_ADAPTER')
    if dialect=='postgres':
        # Serialize this source event without requiring UPDATE on append-only
        # audit rows. The lock is released with the caller's commit/rollback.
        key=int.from_bytes(hashlib.sha256(f'salus-learning:{tenant_id}:{source_audit_id}'.encode('ascii')).digest()[:8],byteorder='big',signed=True)
        conn.execute('SELECT pg_advisory_xact_lock(?)',(key,))
    row=conn.execute('SELECT action,entity_type,entity_id,user_name FROM audit_log WHERE id=? AND tenant_id=?',
                     (source_audit_id,tenant_id)).fetchone()
    if row is None or row['action']!='MATERIAL_DERIVATIVE_REVIEWED' or row['entity_type']!='material_derivative' or row['user_name']!=actor:
        raise ValueError('SOURCE_AUDIT_BOUNDARY_MISMATCH')
    existing=conn.execute("SELECT id FROM audit_log WHERE tenant_id=? AND action='LEARNING_OBSERVATION' AND entity_type='source_audit' AND entity_id=?",
                          (tenant_id,source_audit_id)).fetchone()
    if existing:return
    detail=json.dumps({'schema_version':1,'source_audit_id':source_audit_id,
        'component':'material_derivative_review','state':'candidate_observation',
        'qualified_lesson':False,'source_promoted':False,'automatic_reuse_allowed':False},sort_keys=True)
    conn.execute('INSERT INTO audit_log(ts,user_name,action,entity_type,entity_id,detail,tenant_id) VALUES(?,?,?,?,?,?,?)',
                 (observed_at,actor,'LEARNING_OBSERVATION','source_audit',source_audit_id,detail,tenant_id))
