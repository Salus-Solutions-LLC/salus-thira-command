"""One fixed read-only rewrite: parse candidate extraction JSON once per row."""
OPTIMIZED_CONTROL_SQL = """WITH candidate_control AS MATERIALIZED (
 SELECT id,source_item_id,status,classification_json::jsonb #> '{extraction}' AS extraction
 FROM m365_knowledge_candidates
)
SELECT id,source_item_id,status,
 COALESCE(extraction #>> '{status}','') extraction_status,
 COALESCE(extraction #>> '{failure_code}','') failure_code,
 COALESCE(extraction #>> '{retry_eligible}','') retry_eligible,
 COALESCE(extraction #>> '{automatic_retry_paused}','') automatic_retry_paused,
 COALESCE(extraction #>> '{disposition}','') disposition,
 COALESCE(extraction #>> '{disposition_reason}','') disposition_reason
FROM candidate_control ORDER BY id"""
EXPECTED_FIELDS={'extraction_status':'extraction,status','failure_code':'extraction,failure_code',
                 'retry_eligible':'extraction,retry_eligible','automatic_retry_paused':'extraction,automatic_retry_paused',
                 'disposition':'extraction,disposition','disposition_reason':'extraction,disposition_reason'}

class ControlScopeError(Exception):pass

def expected_original_sql():
    return 'SELECT id,source_item_id,status,'+','.join(
        "COALESCE(classification_json::jsonb #>> '{"+path+"}','') "+alias
        for alias,path in EXPECTED_FIELDS.items())+' FROM m365_knowledge_candidates ORDER BY id'

class ControlConnection:
    backend='postgres'
    def __init__(self,inner,snapshot):
        self.inner,self.snapshot=inner,snapshot
        if getattr(inner,'backend',None)!='postgres'or snapshot.CONTROL_SQL[0]!=expected_original_sql()or snapshot.FIELDS!=EXPECTED_FIELDS:
            raise ControlScopeError('CONTROL_SOURCE_SCOPE')
        self.allowed=set(snapshot.ALLOWED_SQL)|{'BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY',
                                             "SET LOCAL statement_timeout = '15000ms'",'SHOW transaction_read_only'}
    def execute(self,sql,params=()):
        if sql not in self.allowed or tuple(params)!=(self.snapshot.RECEIPT_PATTERNS if sql==self.snapshot.RECEIPT_SQL else ()):
            raise ControlScopeError('CONTROL_SQL_SCOPE')
        target=OPTIMIZED_CONTROL_SQL if sql==self.snapshot.CONTROL_SQL[0]else sql
        return self.inner.execute(target,params)
    def rollback(self):return self.inner.rollback()
    def close(self):return self.inner.close()

def connect_once(connect,snapshot):
    inner=connect()
    try:return ControlConnection(inner,snapshot)
    except Exception:
        try:inner.rollback()
        finally:inner.close()
        raise
