"""Disposable PostgreSQL16 proof;never connects without an explicit test DSN."""
import contextlib,io,json,os,time,unittest
from tools import planning_current_consideration as a,live_planning_evidence_search as helper
import salcapa_knowledge_consideration as service

@unittest.skipUnless(os.getenv('SALUS_CONTROL_EQUIVALENCE_DSN'),'Disposable PostgreSQL16 DSN not supplied;mandatory in proposed CI')
class NativeAuditTests(unittest.TestCase):
 def test_native_full_boundary_four_receipts_and_denied_source_write(self):
  import psycopg
  from psycopg.rows import dict_row
  with psycopg.connect(os.environ['SALUS_CONTROL_EQUIVALENCE_DSN'],row_factory=dict_row)as db:
   db.execute('CREATE TEMP TABLE m365_bulk_items(item_id TEXT,name TEXT,metadata_json TEXT,status TEXT,reason TEXT,kind TEXT,updated_at INTEGER)')
   db.execute('CREATE TEMP TABLE m365_knowledge_candidates(id INTEGER,source_item_id TEXT,source_name TEXT,source_relative_path TEXT,source_sha256 TEXT,source_modified_at TEXT,source_owner TEXT,status TEXT,target_folder TEXT,classification_json TEXT)')
   db.execute('CREATE TEMP TABLE m365_knowledge_holds(source_item_id TEXT,source_name TEXT,source_relative_path TEXT,source_area TEXT,hold_reason TEXT,status TEXT)')
   db.execute('CREATE TEMP TABLE m365_knowledge_consideration_receipts(receipt_id TEXT PRIMARY KEY,query_sha256 TEXT,boundary_count INTEGER,considered_count INTEGER,matched_count INTEGER,content_available_count INTEGER,metadata_only_count INTEGER,governed_hold_count INTEGER,actor TEXT,created_at TEXT)')
   topic='planning crisis communication warning tempo plain language evidence accessibility'
   db.execute("INSERT INTO m365_bulk_items SELECT n::text,%s,'{}','Done','','file',n FROM generate_series(0,23812)n",(topic,))
   db.execute("INSERT INTO m365_knowledge_candidates SELECT n,'HISTORY'||n,%s,'Reference',repeat('a',64),'2026-11-30','fictional','Candidate','Reference',%s FROM generate_series(0,20)n",(topic,json.dumps({'extraction':{'status':'Complete','text':topic}})))
   db.execute("INSERT INTO m365_knowledge_holds SELECT n::text,%s,'Restricted','fictional','unavailable','Governed Hold' FROM generate_series(0,92)n",(topic,));db.commit()
   class Adapter:
    backend='postgres'
    def __init__(self):self.sql=[]
    def execute(self,sql,params=()):
     self.sql.append(sql)
     return db.execute(sql.replace('?','%s'),params)if params else db.execute(sql)
    def commit(self):return db.commit()
    def rollback(self):return db.rollback()
    def close(self):pass
   inner=Adapter();conn=a.AuditSession(inner,a.read_rules(service,helper),boundary=23813,represented=23834,deadline=time.monotonic()+120)
   run=a.clone(helper.run_search,ACTOR=a.ACTOR);selected=a.clone(service.consider,_create_receipt_table=a.existing_receipt_table)
   with contextlib.redirect_stdout(io.StringIO()):rows=run(conn,source_census_fn=lambda:{str(n):('v1','fictional')for n in range(23813)},minimum_boundary=23813,minimum_represented=23834,queries=a.QUERIES,consider_fn=selected)
   self.assertEqual(len(rows),4);self.assertEqual(db.execute('SELECT COUNT(*) n FROM m365_knowledge_consideration_receipts').fetchone()['n'],4)
   for r in rows:self.assertEqual((r['boundary_files'],r['represented_files'],r['considered_files'],r['governed_hold_files']),(23813,23834,23834,93))
   with self.assertRaises(ValueError):conn.execute("UPDATE m365_knowledge_holds SET status='Changed'")
   self.assertEqual(db.execute("SELECT COUNT(*) n FROM m365_knowledge_holds WHERE status='Governed Hold'").fetchone()['n'],93)
   self.assertEqual([s for s in inner.sql if not s.lstrip().startswith(('SELECT ','WITH '))],[a.INSERT]*4)
