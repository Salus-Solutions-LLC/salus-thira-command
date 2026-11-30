import hashlib,json,os,re,unittest
from types import SimpleNamespace
from tools import source_hold_control_once as o,private_source_hold_snapshot as s

def fixtures():
    values=[{},None,True,3,'root scalar',[],{'extraction':None},{'extraction':True},
            {'extraction':3},{'extraction':'scalar'},{'extraction':[]},
            {'extraction':{'status':'Retry Paused','failure_code':'Timeout','retry_eligible':False,'automatic_retry_paused':True,'disposition':'hold','disposition_reason':'fictional'}},
            {'extraction':{k:None for k in ['status','failure_code','retry_eligible','automatic_retry_paused','disposition','disposition_reason']}},
            {'extraction':{'status':{'b':2,'a':1},'failure_code':['a',2],'retry_eligible':0,'automatic_retry_paused':False,'disposition':{},'disposition_reason':[]}},
            {'extraction':{'status':'Rétention 🚦','failure_code':'line\nquote"','retry_eligible':1.25,'automatic_retry_paused':'true','disposition':'','disposition_reason':'slash\\test'}},
            {'ignored':'x'*65536,'extraction':{'status':'Reviewed'}},
            {'other':{'status':'not extraction'}}, {'extraction':{'unknown':'ignored'}}]
    rows=[{'id':i+1,'source_item_id':'SYNTHETIC'+str(i).zfill(8),'status':'fixture','classification_json':json.dumps(v,ensure_ascii=False)}for i,v in enumerate(values)]
    rows.append({'id':100,'source_item_id':'SYNTHETIC00000100','status':'fixture','classification_json':'{"extraction":{"status":"old","status":"new"}}'})
    rows.append({'id':101,'source_item_id':'SYNTHETIC00000101','status':'fixture','classification_json':None})
    return list(reversed(rows))

class Database:
    backend='postgres'
    def __init__(self):self.calls=[];self.rolled=False;self.closed=False
    def execute(self,sql,params=()):self.calls.append((sql,params));return 'cursor'
    def rollback(self):self.rolled=True
    def close(self):self.closed=True
class ControlTests(unittest.TestCase):
    def test_exact_original_query_and_one_parse_cte(self):
        self.assertEqual(o.expected_original_sql(),s.CONTROL_SQL[0]);self.assertEqual(s.CONTROL_SQL[0].count('classification_json::jsonb'),6)
        self.assertEqual(o.OPTIMIZED_CONTROL_SQL.count('classification_json::jsonb'),1)
        self.assertIn('AS MATERIALIZED',o.OPTIMIZED_CONTROL_SQL);self.assertTrue(o.OPTIMIZED_CONTROL_SQL.endswith('ORDER BY id'))
        self.assertFalse(re.search(r'\b(?:INSERT|UPDATE|DELETE|ALTER|CREATE|DROP|GRANT|COMMIT|CALL|COPY)\b',o.OPTIMIZED_CONTROL_SQL,re.I))
        self.assertNotIn(';',o.OPTIMIZED_CONTROL_SQL)
    def test_only_one_exact_control_query_rewritten(self):
        db=Database();conn=o.ControlConnection(db,s)
        for sql in sorted(s.ALLOWED_SQL):
            params=s.RECEIPT_PATTERNS if sql==s.RECEIPT_SQL else ()
            self.assertEqual(conn.execute(sql,params),'cursor')
            self.assertEqual(db.calls[-1],(o.OPTIMIZED_CONTROL_SQL if sql==s.CONTROL_SQL[0]else sql,params))
    def test_caller_cannot_supply_new_sql_or_expand_parameters(self):
        db=Database();conn=o.ControlConnection(db,s)
        for sql,params in [(o.OPTIMIZED_CONTROL_SQL,()),('SELECT * FROM users',()),(s.CONTROL_SQL[0],('x',)),(s.RECEIPT_SQL,('%','%'))]:
            with self.subTest(sql=sql),self.assertRaises(o.ControlScopeError):conn.execute(sql,params)
        self.assertEqual(db.calls,[])
    def test_original_session_controls_and_cleanup_preserved(self):
        db=Database();conn=o.connect_once(lambda:db,s)
        for sql in ['BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY',"SET LOCAL statement_timeout = '15000ms'",'SHOW transaction_read_only']:conn.execute(sql)
        self.assertEqual([x[0]for x in db.calls],['BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY',"SET LOCAL statement_timeout = '15000ms'",'SHOW transaction_read_only'])
        conn.rollback();conn.close();self.assertTrue(db.rolled and db.closed)
    def test_changed_original_or_backend_rejected_and_closed(self):
        for snapshot,backend in [(s,'sqlite'),(SimpleNamespace(CONTROL_SQL=('changed',),FIELDS=s.FIELDS),'postgres')]:
            db=Database();db.backend=backend
            with self.assertRaises(o.ControlScopeError):o.connect_once(lambda:db,snapshot)
            self.assertTrue(db.rolled and db.closed)
    def test_fixture_boundary_is_fictional_and_covers_null_and_complex_json(self):
        rows=fixtures();self.assertEqual(len(rows),20);self.assertTrue(all(r['source_item_id'].startswith('SYNTHETIC')for r in rows));self.assertTrue(any(r['classification_json']is None for r in rows))

@unittest.skipUnless(os.getenv('SALUS_CONTROL_EQUIVALENCE_DSN'),'Disposable PostgreSQL service not configured; local WASM proof is separate')
class PostgresEquivalenceTests(unittest.TestCase):
    def test_real_postgres_rows_hashes_read_only_and_invalid_json_equivalent(self):
        import psycopg
        from psycopg.rows import dict_row
        with psycopg.connect(os.environ['SALUS_CONTROL_EQUIVALENCE_DSN'],autocommit=True,row_factory=dict_row)as db:
            db.execute('CREATE TEMP TABLE m365_knowledge_candidates(id INTEGER PRIMARY KEY,source_item_id TEXT,status TEXT,classification_json TEXT)')
            for r in fixtures():db.execute('INSERT INTO m365_knowledge_candidates VALUES(%s,%s,%s,%s)',tuple(r[k]for k in ['id','source_item_id','status','classification_json']))
            db.execute('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY');db.execute("SET LOCAL statement_timeout = '15000ms'")
            self.assertEqual(db.execute('SHOW transaction_read_only').fetchone()['transaction_read_only'],'on')
            a=[dict(r)for r in db.execute(s.CONTROL_SQL[0]).fetchall()];b=[dict(r)for r in db.execute(o.OPTIMIZED_CONTROL_SQL).fetchall()]
            self.assertEqual(a,b);self.assertEqual([r['id']for r in b],sorted(r['id']for r in b));self.assertEqual(set(b[0]),{'id','source_item_id','status',*s.FIELDS})
            digest=lambda value:hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),default=str).encode()).hexdigest()
            self.assertEqual(digest(a),digest(b));db.execute('ROLLBACK')
            db.execute("INSERT INTO m365_knowledge_candidates VALUES(999,'SYNTHETIC00000999','fixture','{')")
            errors=[]
            for sql in [s.CONTROL_SQL[0],o.OPTIMIZED_CONTROL_SQL]:
                db.execute('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY')
                try:db.execute(sql).fetchall()
                except psycopg.Error as exc:errors.append(exc.sqlstate)
                finally:db.execute('ROLLBACK')
            self.assertEqual(errors,['22P02','22P02'])
if __name__=='__main__':unittest.main()
