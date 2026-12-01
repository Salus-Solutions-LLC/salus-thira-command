import contextlib,hashlib,io,json,os,sqlite3,time,unittest,uuid
from types import SimpleNamespace
from unittest.mock import patch
import salcapa_knowledge_consideration as service
from tools import live_planning_evidence_search as helper,planning_current_consideration as a

class Inner:
 backend='postgres'
 def __init__(self):self.calls=[];self.commits=0;self.fail=False
 def execute(self,sql,params=()):
  self.calls.append((sql,tuple(params)))
  if self.fail:raise RuntimeError('fictional server failure')
  return a.PlanningCursor()
 def commit(self):self.commits+=1
 def rollback(self):pass
 def close(self):pass

class ScopeTests(unittest.TestCase):
 def setUp(self):self.inner=Inner();self.rules=a.read_rules(service,helper);self.db=a.AuditSession(self.inner,self.rules,boundary=23813,represented=23834,deadline=time.monotonic()+100)
 def params(self,n=0):
  label,query=a.QUERIES[n]
  return (str(uuid.uuid4()),hashlib.sha256(query.encode()).hexdigest(),23813,23834,100,15000,8834,93,a.ACTOR+' / '+label,'2026-11-30T00:00:00+00:00')
 def test_exact_four_queries_and_only_four_audit_inserts(self):
  for n in range(4):self.db.execute(a.INSERT,self.params(n));self.db.commit()
  self.assertEqual((self.db.attempts,self.inner.commits),(4,4))
  with self.assertRaises(ValueError):self.db.execute(a.INSERT,self.params())
 def test_every_frozen_read_plan_allowed_and_parameters_bound(self):
  for sql,rows in self.rules.items():
   for params in rows:self.db.execute(sql,params)
  for sql,rows in self.rules.items():
   if sql.rstrip().endswith('LIMIT ?'):
    params=next(iter(rows));self.db.execute(sql,params[:-1]+(1,))
    for limit in [0,101,True,'1']:
     with self.subTest(limit=limit),self.assertRaises(ValueError):self.db.execute(sql,params[:-1]+(limit,))
 def test_ddl_source_writes_new_reads_and_sql_injection_denied(self):
  for sql in ['CREATE TABLE x(a)','DROP TABLE x','DELETE FROM m365_knowledge_holds','UPDATE m365_bulk_items SET status=1','SELECT * FROM users','SELECT 1;DELETE FROM x','WITH changed AS(DELETE FROM x RETURNING *)SELECT * FROM changed']:
   with self.subTest(sql=sql),self.assertRaises(ValueError):self.db.execute(sql)
  with self.assertRaisesRegex(ValueError,'DDL'):self.db.executescript('CREATE TABLE x(a)')
  self.assertEqual(self.inner.calls,[])
 def test_wrong_query_actor_count_and_timestamp_denied(self):
  for index,bad in [(0,'notuuid'),(1,'a'*64),(2,23812),(3,23833),(4,23835),(5,True),(6,1),(7,23835),(8,'otheractor'),(9,'2026-11-30')]:
   params=list(self.params());params[index]=bad
   with self.subTest(index=index),self.assertRaises((ValueError,TypeError)):self.db.execute(a.INSERT,params)
  self.assertEqual(self.db.attempts,0)
 def test_duplicate_query_and_unowned_receipt_readback_denied(self):
  p=self.params();self.db.execute(a.INSERT,p);self.db.commit();self.db.execute(a.READBACK,(p[0],))
  with self.assertRaises(ValueError):self.db.execute(a.INSERT,self.params())
  with self.assertRaises(ValueError):self.db.execute(a.READBACK,(str(uuid.uuid4()),))
 def test_failed_insert_is_consumed_before_uncertain_server_result(self):
  self.inner.fail=True
  with self.assertRaises(RuntimeError):self.db.execute(a.INSERT,self.params())
  self.assertEqual(self.db.attempts,1)
  self.inner.fail=False
  with self.assertRaises(ValueError):self.db.execute(a.INSERT,self.params())
 def test_commit_without_pending_insert_denied(self):
  with self.assertRaises(ValueError):self.db.commit()
  self.assertEqual(self.inner.commits,0)
 def test_deadline_backend_and_minimum_boundary_fail_closed(self):
  self.db.deadline=0
  with self.assertRaisesRegex(ValueError,'DEADLINE'):self.db.execute(a.SCHEMA)
  for b,r in [(23812,23834),(23813,23812),(23813,150001)]:
   with self.assertRaises(ValueError):a.AuditSession(self.inner,self.rules,boundary=b,represented=r,deadline=100)
  self.inner.backend='sqlite'
  with self.assertRaises(ValueError):a.AuditSession(self.inner,self.rules,boundary=23813,represented=23834,deadline=100)
 def test_original_helper_and_service_globals_remain_unchanged(self):
  old=(helper.ACTOR,helper.QUERIES,service._create_receipt_table)
  a.clone(helper.run_search,ACTOR=a.ACTOR);a.clone(service.consider,_create_receipt_table=a.existing_receipt_table)
  self.assertEqual(old,(helper.ACTOR,helper.QUERIES,service._create_receipt_table))

class SqliteAdapter:
 backend='postgres' # SQL guard tested here;actual PostgreSQL control projection has separate native CI.
 def __init__(self,db):self.db=db;self.sql=[]
 def execute(self,sql,params=()):
  self.sql.append(sql)
  if sql=="SET statement_timeout = '45000ms'":return a.PlanningCursor()
  return self.db.execute(sql,params)
 def commit(self):return self.db.commit()
 def rollback(self):return self.db.rollback()
 def close(self):pass

class ActualServiceTests(unittest.TestCase):
 def setUp(self):
  self.raw=sqlite3.connect(':memory:');self.raw.row_factory=sqlite3.Row
  self.raw.executescript('''CREATE TABLE m365_bulk_items(item_id TEXT,name TEXT,metadata_json TEXT,status TEXT,reason TEXT,kind TEXT,updated_at INTEGER);
CREATE TABLE m365_knowledge_candidates(id INTEGER,source_item_id TEXT,source_name TEXT,source_relative_path TEXT,source_sha256 TEXT,source_modified_at TEXT,source_owner TEXT,status TEXT,target_folder TEXT,classification_json TEXT);
CREATE TABLE m365_knowledge_holds(source_item_id TEXT,source_name TEXT,source_relative_path TEXT,source_area TEXT,hold_reason TEXT,status TEXT);''')
  topic='planning crisis communication warning tempo plain language evidence accessibility'
  self.raw.executemany('INSERT INTO m365_bulk_items VALUES(?,?,?,?,?,?,?)',((str(n),topic,'{}','Done','','file',n)for n in range(23813)))
  self.raw.executemany('INSERT INTO m365_knowledge_candidates VALUES(?,?,?,?,?,?,?,?,?,?)',((n,'HISTORY'+str(n),topic,'Reference','a'*64,'2026-11-30','fictional','Candidate','Reference',json.dumps({'extraction':{'status':'Complete','text':topic}}))for n in range(21)))
  self.raw.executemany('INSERT INTO m365_knowledge_holds VALUES(?,?,?,?,?,?)',((str(n),topic,'Restricted','fictional','unavailable','Governed Hold')for n in range(93)))
  service._create_receipt_table(self.raw);self.raw.commit();self.inner=SqliteAdapter(self.raw)
  self.conn=a.AuditSession(self.inner,a.read_rules(service,helper),boundary=23813,represented=23834,deadline=time.monotonic()+100)
  self.census={str(n):('v1','2026-11-30')for n in range(23813)}
  self.run=a.clone(helper.run_search,ACTOR=a.ACTOR);self.selected=a.clone(service.consider,_create_receipt_table=a.existing_receipt_table)
 def tearDown(self):self.raw.close()
 def go(self,**kw):
  with contextlib.redirect_stdout(io.StringIO()):return self.run(self.conn,source_census_fn=kw.pop('source_census_fn',lambda:self.census),minimum_boundary=23813,minimum_represented=23834,queries=a.QUERIES,consider_fn=kw.pop('consider_fn',self.selected),**kw)
 def test_real_service_full_boundary_four_durable_receipts_no_ddl_or_source_write(self):
  rows=self.go();self.assertEqual(len(rows),4)
  for r in rows:self.assertEqual((r['boundary_files'],r['represented_files'],r['considered_files'],r['governed_hold_files']),(23813,23834,23834,93))
  self.assertEqual(self.raw.execute('SELECT COUNT(*) FROM m365_knowledge_consideration_receipts').fetchone()[0],4)
  writes=[s for s in self.inner.sql if not s.lstrip().startswith(('SELECT ','WITH '))]
  self.assertEqual(writes,[a.INSERT]*4)
  with self.assertRaisesRegex(RuntimeError,'already has receipts'):self.go()
 def test_attempted_source_update_by_consideration_is_denied(self):
  def hostile(conn,*args):conn.execute("UPDATE m365_bulk_items SET status='Changed'")
  with self.assertRaises(ValueError):self.go(consider_fn=hostile)
  self.assertEqual(self.raw.execute("SELECT COUNT(*) FROM m365_bulk_items WHERE status='Changed'").fetchone()[0],0)
 def test_partial_receipt_failure_preserved_and_blind_replay_blocked(self):
  counter=0
  def stop(conn,*args):
   nonlocal counter
   counter+=1
   if counter==2:raise RuntimeError('fictional interruption')
   return self.selected(conn,*args)
  with self.assertRaisesRegex(RuntimeError,'interruption'):self.go(consider_fn=stop)
  self.assertEqual(self.raw.execute('SELECT COUNT(*) FROM m365_knowledge_consideration_receipts').fetchone()[0],1)
  with self.assertRaisesRegex(RuntimeError,'already has receipts'):self.go()
 def test_same_count_physical_version_change_is_rejected(self):
  called=0
  def changing():
   nonlocal called
   called+=1;return self.census if called==1 else{**self.census,'0':('v2','2026-11-30')}
  with self.assertRaisesRegex(RuntimeError,'versions changed'):self.go(source_census_fn=changing)
 def test_receipt_readback_tampering_rejected(self):
  def tamper(conn,*args):
   result=self.selected(conn,*args)
   self.raw.execute('UPDATE m365_knowledge_consideration_receipts SET considered_count=0');self.raw.commit();return result
  with self.assertRaisesRegex(RuntimeError,'Durable receipt'):self.go(consider_fn=tamper)
 def runtime(self,control_values):
  before={'sha256':'a'*64,'counts':{'fictional':1}}
  intake=SimpleNamespace(config=SimpleNamespace(drive_id='fictional',folder_item_id='root'))
  activation={'source_root_sha256':hashlib.sha256(b'fictional:root').hexdigest(),'expected_protected_controls':before}
  stream=io.StringIO()
  with patch.object(a,'controls',side_effect=control_values),patch.object(helper,'source_census',return_value=self.census),contextlib.redirect_stdout(stream):
   result=a.execute(lambda:self.inner,intake,helper,service,None,None,activation)
  return result,stream.getvalue()
 def test_runtime_only_completes_after_second_protected_check(self):
  before={'sha256':'a'*64,'counts':{'fictional':1}}
  rows,output=self.runtime([before,before]);self.assertEqual(len(rows),4)
  self.assertIn('TASK_KNOWLEDGE_COMPLETE=1',output);self.assertIn('PLANNING_CURRENT_PRIVATE_FILES_CREATED=0',output)
  self.assertLess(output.index('TASK_KNOWLEDGE_PROTECTED_CONTROLS_AFTER='),output.index('TASK_KNOWLEDGE_COMPLETE=1'))
 def test_runtime_rejects_changed_protected_controls_after_receipts(self):
  before={'sha256':'a'*64,'counts':{'fictional':1}}
  with self.assertRaisesRegex(ValueError,'CONTROL_DRIFT'):self.runtime([before,{'sha256':'b'*64,'counts':{'fictional':1}}])
  self.assertEqual(self.raw.execute('SELECT COUNT(*) FROM m365_knowledge_consideration_receipts').fetchone()[0],4)
 def test_runtime_wrong_initial_control_baseline_prevents_all_receipts(self):
  with self.assertRaisesRegex(ValueError,'CONTROL_BASELINE'):self.runtime([{'sha256':'b'*64,'counts':{}}])
  self.assertEqual(self.raw.execute('SELECT COUNT(*) FROM m365_knowledge_consideration_receipts').fetchone()[0],0)
 def test_runtime_final_readback_rechecks_every_original_receipt_field(self):
  original=a.clone(helper.run_search,ACTOR=a.ACTOR)
  def late_corruption(*args,**kwargs):
   rows=original(*args,**kwargs)
   self.raw.execute('UPDATE m365_knowledge_consideration_receipts SET considered_count=0');self.raw.commit();return rows
  before={'sha256':'a'*64,'counts':{'fictional':1}}
  with patch.object(helper,'run_search',late_corruption),self.assertRaisesRegex(ValueError,'AUDIT_SCOPE'):self.runtime([before,before])

if __name__=='__main__':unittest.main()
