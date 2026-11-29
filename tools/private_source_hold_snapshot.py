"""One proposed metadata-only snapshot; no database writes or source search."""
from __future__ import annotations
import base64
import hashlib
import json
import re
import time
from datetime import datetime, timezone

MAX_ROWS = 150_000
TABLES = ('m365_knowledge_candidates', 'm365_knowledge_holds', 'm365_bulk_items',
          'm365_bulk_extraction_checks', 'm365_knowledge_consideration_receipts')
FIELDS = {'extraction_status':'extraction,status', 'failure_code':'extraction,failure_code',
          'retry_eligible':'extraction,retry_eligible', 'automatic_retry_paused':'extraction,automatic_retry_paused',
          'disposition':'extraction,disposition', 'disposition_reason':'extraction,disposition_reason'}
CONTROL_SQL = (
    'SELECT id,source_item_id,status,' + ','.join(
        "COALESCE(classification_json::jsonb #>> '{" + path + "}','') " + alias
        for alias,path in FIELDS.items()) + ' FROM m365_knowledge_candidates ORDER BY id',
    'SELECT * FROM m365_knowledge_holds ORDER BY source_item_id',
    "SELECT drive_id,pending_id,item_id,status,reason,attempts,next_attempt,lease_owner,lease_until FROM m365_bulk_items WHERE kind='file' ORDER BY drive_id,pending_id,item_id",
    'SELECT candidate_id,attempts,next_attempt,lease_owner,lease_until,last_code FROM m365_bulk_extraction_checks ORDER BY candidate_id',
)
METADATA_SQL = (
    'SELECT id,source_drive_id,source_item_id,source_name,source_etag,source_sha256,source_modified_at,status,reviewed_at,source_archive_item_id,source_archive_etag FROM m365_knowledge_candidates ORDER BY id',
    "SELECT drive_id,pending_id,item_id,name,etag,status,updated_at FROM m365_bulk_items WHERE kind='file' AND status<>'Removed' ORDER BY drive_id,pending_id,item_id",
    "SELECT source_item_id,source_name,status FROM m365_knowledge_holds WHERE status='Governed Hold' ORDER BY source_item_id",
)
RECEIPT_SQL = "SELECT receipt_id,query_sha256,boundary_count,considered_count,matched_count,content_available_count,metadata_only_count,governed_hold_count,actor,created_at FROM m365_knowledge_consideration_receipts WHERE actor LIKE ? OR actor LIKE ? ORDER BY created_at,receipt_id LIMIT 129"
RECEIPT_PATTERNS = ('System Administrator - task consideration salus-planning-charter-20261123%',
                    'System Administrator - task consideration salus-private-source-reconciliation-20261123%')
COUNT_SQL = {f'SELECT COUNT(*) count FROM {table}' for table in TABLES}
ALLOWED_SQL = set(CONTROL_SQL + METADATA_SQL + (RECEIPT_SQL,)) | COUNT_SQL

def require(value, code):
    if not value:
        raise ValueError(code)

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, default=str).encode()

class ReadOnlySession:
    """Fixed SELECTs in a server-enforced read-only transaction; no public SQL input."""
    backend = 'postgres'
    def __init__(self, inner, *, deadline, clock=time.monotonic):
        self.inner,self.deadline,self.clock = inner,deadline,clock
        require(getattr(inner,'backend',None)=='postgres', 'SNAPSHOT_BACKEND')
        require(self.clock() < self.deadline, 'SNAPSHOT_DEADLINE')
        inner.execute('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY')
        inner.execute("SET LOCAL statement_timeout = '15000ms'")
        status = inner.execute('SHOW transaction_read_only').fetchone()
        require(status is not None and str(status[0]).casefold()=='on', 'SNAPSHOT_NOT_READ_ONLY')
        for sql in sorted(COUNT_SQL):
            count = int(self.execute(sql).fetchone()['count'])
            require(0 <= count <= MAX_ROWS, 'SNAPSHOT_ROW_BOUND')
    def execute(self, sql, params=()):
        require(self.clock() < self.deadline, 'SNAPSHOT_DEADLINE')
        require(sql in ALLOWED_SQL, 'SNAPSHOT_SQL_SCOPE')
        require(tuple(params) == (RECEIPT_PATTERNS if sql == RECEIPT_SQL else ()), 'SNAPSHOT_PARAMETER_SCOPE')
        return self.inner.execute(sql,params)
    def close(self):
        # No commit method exists. Ending every read transaction rolls it back.
        try:
            self.inner.rollback()
        finally:
            self.inner.close()

def read_database(connect, helper, *, deadline, clock=time.monotonic):
    inner=connect(); session=None
    try:
        session=ReadOnlySession(inner,deadline=deadline,clock=clock)
        controls=helper.protected_source_controls(session)
        rows = [[dict(row) for row in session.execute(sql).fetchall()] for sql in METADATA_SQL]
        receipts=[dict(row) for row in session.execute(RECEIPT_SQL,RECEIPT_PATTERNS).fetchall()]
        require(all(len(group)<=MAX_ROWS for group in rows) and len(receipts)<=128,'SNAPSHOT_ROW_BOUND')
        result={'observed_at':datetime.now(timezone.utc).isoformat(),
                'metadata':dict(zip(('candidate','bulk','hold'),rows)),
                'protected_controls':controls,'existing_receipts':receipts}
        require(len(canonical(result))<=24*1024*1024,'SNAPSHOT_PLAINTEXT_BOUND')
        return result
    finally:
        if session is not None:
            session.close()
        else:
            try:inner.rollback()
            finally:inner.close()

def projection(snapshot):
    return {k:v for k,v in snapshot.items() if k!='observed_at'}

def collect(connect, intake, helper, manifest, public_key, binding, *, clock=time.monotonic):
    """Retain complete observations including observed drift; never declare drift safe."""
    deadline=clock()+780
    print('SOURCE_HOLD_SNAPSHOT_STEP=database_before',flush=True)
    before=read_database(connect,helper,deadline=deadline,clock=clock)
    print('SOURCE_HOLD_SNAPSHOT_STEP=physical_before',flush=True)
    physical_before=helper.source_census(intake)
    require(clock()<deadline,'SNAPSHOT_DEADLINE')
    print('SOURCE_HOLD_SNAPSHOT_STEP=physical_after',flush=True)
    physical_after=helper.source_census(intake)
    print('SOURCE_HOLD_SNAPSHOT_STEP=database_after',flush=True)
    after=read_database(connect,helper,deadline=deadline,clock=clock)
    require(clock()<deadline,'SNAPSHOT_DEADLINE')
    state={'database_metadata_equal':projection(before)==projection(after),
           'physical_versions_equal':physical_before==physical_after,
           'protected_controls_equal':before['protected_controls']==after['protected_controls']}
    payload={'schema':1,'binding':binding,'observed_at':datetime.now(timezone.utc).isoformat(),
             'database_before':before,'database_after':after,
             'physical_before':physical_before,'physical_after':physical_after,'comparison':state,
             'database_writes':0,'new_consideration_receipts':0,'source_content_exported':False,
             'qualification_completed':False,'reader_activated':False,
             'scope':'Metadata and existing audit receipts only. Drift is evidence, never approval. No source bodies, source relevance search, qualification, full-task coverage or source-use permission inferred. Protected controls are hash/count projections under the pinned existing helper, not independently reconstructible raw rows.'}
    return manifest.seal(payload,public_key,binding),state

def execute(connect, intake, helper, manifest, activation, binding):
    require(binding['task']=='salus-source-hold-snapshot-20261128' and
            re.fullmatch(r'\d{1,20}',str(binding['run'])) and binding['attempt']==1,'SNAPSHOT_RUN_SCOPE')
    key=base64.b64decode(activation['recipient_public_pem_base64'],validate=True)
    require(hashlib.sha256(key).hexdigest()==activation['public_key_sha256'],'SNAPSHOT_RECIPIENT')
    require(manifest.digest((intake.config.drive_id+':'+intake.config.folder_item_id).encode())==activation['source_root_sha256'],'SNAPSHOT_ROOT')
    destination=manifest.private_destination(intake,activation['destination_sha256'],activation['owner_sha256'])
    envelope,comparison=collect(connect,intake,helper,manifest,key,binding)
    result=manifest.retain_private(intake,destination,envelope,binding,activation['owner_sha256'])
    print('SOURCE_HOLD_SNAPSHOT_RETAINED=1',flush=True)
    print('SOURCE_HOLD_SNAPSHOT_ENCRYPTED_BYTES='+str(result['encrypted_bytes']),flush=True)
    print('SOURCE_HOLD_SNAPSHOT_ENCRYPTED_SHA256='+result['encrypted_sha256'],flush=True)
    print('SOURCE_HOLD_SNAPSHOT_OWNER_ONLY_VERIFIED=1',flush=True)
    print('SOURCE_HOLD_SNAPSHOT_DATABASE_WRITES=0',flush=True)
    for field,value in comparison.items():
        print('SOURCE_HOLD_SNAPSHOT_'+field.upper()+'='+str(int(value)),flush=True)
    print('SOURCE_HOLD_SNAPSHOT_COMPLETE=1',flush=True)
    return result,comparison
