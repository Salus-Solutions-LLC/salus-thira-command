"""Fixed query-slot evidence only; no new SQL, retries, data or raw error output."""
import re

class TraceScopeError(Exception):pass

def labels(snapshot):
    result={sql:'COUNT_'+str(i).zfill(2)for i,sql in enumerate(sorted(snapshot.COUNT_SQL))}
    for prefix,group in [('CONTROL',snapshot.CONTROL_SQL),('METADATA',snapshot.METADATA_SQL)]:
        result.update({sql:prefix+'_'+str(i).zfill(2)for i,sql in enumerate(group)})
    result[snapshot.RECEIPT_SQL]='RECEIPTS'
    result.update({'BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY':'BEGIN_READ_ONLY',
                   "SET LOCAL statement_timeout = '15000ms'":'SET_TIMEOUT',
                   'SHOW transaction_read_only':'VERIFY_READ_ONLY'})
    return result

def safe_failure(exc):
    state=getattr(exc,'sqlstate',None)
    if type(state)is not str:return 'UNCLASSIFIED','UNKNOWN'
    if state=='57014':
        primary=getattr(getattr(exc,'diag',None),'message_primary',None)
        return ('STATEMENT_TIMEOUT'if primary=='canceling statement due to statement timeout'else'QUERY_CANCELED'),'57014'
    return {'55P03':('LOCK_UNAVAILABLE','55P03'),'42501':('DB_PRIVILEGE','42501'),
            '08006':('DB_CONNECTION','08006'),'08001':('DB_CONNECTION','08001')}.get(state,('UNCLASSIFIED','UNKNOWN'))

def report(exc,label):
    code,state=safe_failure(exc)
    print('SOURCE_HOLD_QUERY_FAILURE_LABEL='+label,flush=True)
    print('SOURCE_HOLD_QUERY_FAILURE_CODE='+code,flush=True)
    print('SOURCE_HOLD_QUERY_SQLSTATE='+state,flush=True)

class TraceCursor:
    def __init__(self,inner,label):self.inner,self.label=inner,label
    def _fetch(self,method):
        try:result=getattr(self.inner,method)()
        except Exception as exc:report(exc,self.label);raise
        print('SOURCE_HOLD_QUERY_FETCHED='+self.label,flush=True)
        return result
    def fetchone(self):return self._fetch('fetchone')
    def fetchall(self):return self._fetch('fetchall')

class TraceConnection:
    backend='postgres'
    def __init__(self,inner,snapshot):
        self.inner,self.snapshot=inner,snapshot;self.slots=labels(snapshot)
        if getattr(inner,'backend',None)!='postgres':raise TraceScopeError('TRACE_BACKEND')
    def execute(self,sql,params=()):
        if sql not in self.slots or tuple(params)!=(self.snapshot.RECEIPT_PATTERNS if sql==self.snapshot.RECEIPT_SQL else ()):
            raise TraceScopeError('TRACE_SQL_SCOPE')
        label=self.slots[sql]
        if not re.fullmatch(r'(?:COUNT_\d{2}|CONTROL_\d{2}|METADATA_\d{2}|RECEIPTS|BEGIN_READ_ONLY|SET_TIMEOUT|VERIFY_READ_ONLY)',label):raise TraceScopeError('TRACE_LABEL')
        print('SOURCE_HOLD_QUERY_BEGIN='+label,flush=True)
        try:cursor=self.inner.execute(sql,params)
        except Exception as exc:report(exc,label);raise
        print('SOURCE_HOLD_QUERY_EXECUTED='+label,flush=True)
        return TraceCursor(cursor,label)
    def rollback(self):return self.inner.rollback()
    def close(self):return self.inner.close()

def connect_traced(connect,snapshot):
    inner=connect()
    try:return TraceConnection(inner,snapshot)
    except Exception:
        try:inner.rollback()
        finally:inner.close()
        raise

LABEL_RE=r'(?:COUNT_0[0-4]|CONTROL_0[0-3]|METADATA_0[0-2]|RECEIPTS|BEGIN_READ_ONLY|SET_TIMEOUT|VERIFY_READ_ONLY)'
def failure_evidence(text):
    values={}
    patterns={'LABEL':LABEL_RE,'CODE':r'(?:STATEMENT_TIMEOUT|QUERY_CANCELED|LOCK_UNAVAILABLE|DB_PRIVILEGE|DB_CONNECTION|UNCLASSIFIED)','SQLSTATE':r'(?:57014|55P03|42501|08006|08001|UNKNOWN)'}
    for key,pattern in patterns.items():
        marker='FAILURE_'+key if key!='SQLSTATE'else key
        found={m[1]for line in text.splitlines()if(m:=re.search(r'\bSOURCE_HOLD_QUERY_'+marker+'=('+pattern+r')\s*$',line))}
        if len(found)>1:raise TraceScopeError('TRACE_CONFLICT')
        if found:values[key]=next(iter(found))
    if not values:return None
    if set(values)!=set(patterns):raise TraceScopeError('TRACE_INCOMPLETE')
    pairs={'STATEMENT_TIMEOUT':{'57014'},'QUERY_CANCELED':{'57014'},'LOCK_UNAVAILABLE':{'55P03'},'DB_PRIVILEGE':{'42501'},'DB_CONNECTION':{'08006','08001'},'UNCLASSIFIED':{'UNKNOWN'}}
    if values['SQLSTATE']not in pairs[values['CODE']]:raise TraceScopeError('TRACE_PAIR')
    return values
