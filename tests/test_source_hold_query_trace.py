import contextlib,io,json,unittest
from types import SimpleNamespace
from tools import source_hold_query_trace as t,private_source_hold_snapshot as s

class Cursor:
    def fetchone(self):return {'count':1}
    def fetchall(self):return [{'source_name':'private-synthetic-row'}]
class Database:
    backend='postgres'
    def __init__(self,exc=None):self.exc=exc;self.calls=[];self.closed=False;self.rolled=False
    def execute(self,sql,params=()):
        self.calls.append((sql,params))
        if self.exc:raise self.exc
        return Cursor()
    def close(self):self.closed=True
    def rollback(self):self.rolled=True
class Cancelled(Exception):
    sqlstate='57014'
    diag=SimpleNamespace(message_primary='canceling statement due to statement timeout')
class TraceTests(unittest.TestCase):
    def test_labels_cover_exact_frozen_sql_and_session_controls(self):
        slots=t.labels(s)
        self.assertEqual(set(slots),s.ALLOWED_SQL|{'BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY',"SET LOCAL statement_timeout = '15000ms'",'SHOW transaction_read_only'})
        self.assertEqual(len(set(slots.values())),len(slots))
    def test_rows_queries_and_parameters_are_not_printed(self):
        db=Database();out=io.StringIO()
        with contextlib.redirect_stdout(out):
            conn=t.TraceConnection(db,s);rows=conn.execute(s.RECEIPT_SQL,s.RECEIPT_PATTERNS).fetchall()
        self.assertEqual(rows,[{'source_name':'private-synthetic-row'}]);self.assertEqual(db.calls,[(s.RECEIPT_SQL,s.RECEIPT_PATTERNS)])
        for private in ['private-synthetic-row',s.RECEIPT_SQL,*s.RECEIPT_PATTERNS]:self.assertNotIn(private,out.getvalue())
        self.assertIn('SOURCE_HOLD_QUERY_FETCHED=RECEIPTS',out.getvalue())
    def test_write_unknown_query_and_parameter_expansion_stop_before_db(self):
        db=Database();conn=t.TraceConnection(db,s)
        for sql,args in [('UPDATE m365_knowledge_holds SET status=1',()),('SELECT pg_sleep(30)',()),(s.RECEIPT_SQL,('%','%'))]:
            with self.subTest(sql=sql),self.assertRaises(t.TraceScopeError):conn.execute(sql,args)
        self.assertEqual(db.calls,[])
    def test_statement_timeout_emits_safe_exact_slot_not_raw_error(self):
        out=io.StringIO();sql=sorted(s.COUNT_SQL)[0]
        with contextlib.redirect_stdout(out),self.assertRaises(Cancelled):t.TraceConnection(Database(Cancelled('private credential')),s).execute(sql)
        text=out.getvalue();self.assertNotIn('private credential',text);self.assertNotIn(sql,text)
        self.assertEqual(t.failure_evidence(text),{'LABEL':'COUNT_00','CODE':'STATEMENT_TIMEOUT','SQLSTATE':'57014'})
    def test_non_timeout_cancel_is_distinguished_and_unknown_state_redacted(self):
        exc=Cancelled();exc.diag=SimpleNamespace(message_primary='private cancellation detail')
        self.assertEqual(t.safe_failure(exc),('QUERY_CANCELED','57014'))
        exc.sqlstate='PRIVATE_SOURCE';self.assertEqual(t.safe_failure(exc),('UNCLASSIFIED','UNKNOWN'))
        exc.sqlstate=['private'];self.assertEqual(t.safe_failure(exc),('UNCLASSIFIED','UNKNOWN'))
    def test_fetch_cancellation_is_also_evidenced(self):
        class BadCursor:
            def fetchall(self):raise Cancelled('private')
        out=io.StringIO()
        with contextlib.redirect_stdout(out),self.assertRaises(Cancelled):t.TraceCursor(BadCursor(),'METADATA_01').fetchall()
        self.assertEqual(t.failure_evidence(out.getvalue())['LABEL'],'METADATA_01')
    def test_rollback_close_preserved_and_bad_backend_closed(self):
        db=Database();conn=t.connect_traced(lambda:db,s);conn.rollback();conn.close();self.assertTrue(db.rolled and db.closed)
        db=Database();db.backend='sqlite'
        with self.assertRaises(t.TraceScopeError):t.connect_traced(lambda:db,s)
        self.assertTrue(db.rolled and db.closed)
    def test_unknown_conflicting_and_incomplete_failure_evidence_rejected(self):
        self.assertIsNone(t.failure_evidence('SOURCE_HOLD_QUERY_FAILURE_LABEL=private-source'))
        with self.assertRaises(t.TraceScopeError):t.failure_evidence('SOURCE_HOLD_QUERY_FAILURE_CODE=QUERY_CANCELED')
        text='SOURCE_HOLD_QUERY_FAILURE_LABEL=COUNT_00\nSOURCE_HOLD_QUERY_FAILURE_CODE=QUERY_CANCELED\nSOURCE_HOLD_QUERY_SQLSTATE=57014'
        with self.assertRaises(t.TraceScopeError):t.failure_evidence(text+'\nSOURCE_HOLD_QUERY_FAILURE_LABEL=COUNT_01')
        with self.assertRaises(t.TraceScopeError):t.failure_evidence(text.replace('57014','42501'))
        with self.assertRaises(t.TraceScopeError):t.failure_evidence(text.replace('COUNT_00','COUNT_99'))
    def test_actual_frozen_reader_sql_order_rows_and_rollback_unchanged(self):
        from tools import live_planning_evidence_search as helper
        class Rows:
            def __init__(self,rows):self.rows=rows
            def fetchone(self):return self.rows[0]if self.rows else None
            def fetchall(self):return self.rows
        class FullDatabase(Database):
            def execute(self,sql,params=()):
                self.calls.append((sql,params))
                if sql=='SHOW transaction_read_only':return Rows([('on',)])
                if sql in s.COUNT_SQL:return Rows([{'count':0}])
                return Rows([])
        plain=FullDatabase();traced=FullDatabase();out=io.StringIO()
        with contextlib.redirect_stdout(out):
            a=s.read_database(lambda:plain,helper,deadline=100,clock=lambda:0)
            b=s.read_database(lambda:t.TraceConnection(traced,s),helper,deadline=100,clock=lambda:0)
        self.assertEqual(plain.calls,traced.calls);a.pop('observed_at');b.pop('observed_at');self.assertEqual(a,b)
        self.assertTrue(plain.rolled and traced.rolled and plain.closed and traced.closed)
        self.assertIn(("SET LOCAL statement_timeout = '15000ms'",()),traced.calls)
    def test_actual_reader_rolls_back_and_closes_after_traced_constructor_cancel(self):
        db=Database(Cancelled('private'))
        with contextlib.redirect_stdout(io.StringIO()),self.assertRaises(Cancelled):
            s.read_database(lambda:t.TraceConnection(db,s),SimpleNamespace(),deadline=100,clock=lambda:0)
        self.assertTrue(db.rolled and db.closed)
if __name__=='__main__':unittest.main()
