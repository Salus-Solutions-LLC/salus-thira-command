"""One proposed four-receipt search; exact read plans and insert-only audit guard."""
import hashlib,json,re,time,types
from datetime import datetime

TASK='salus-planning-current-20261130'
ACTOR='System Administrator - task consideration '+TASK
QUERIES=(
 ('planning_evidence','planning evidence assumptions alternatives dependencies authority decision audit lessons'),
 ('crisis_messages','crisis communication warning uncertainty spokesperson correction rumor media care'),
 ('tempo_and_continuity','incident tempo escalation activation handoff sustained response recovery backup'),
 ('plain_language_and_test','plain language readability comprehension accessibility exercise outcome evaluation'))
INSERT='INSERT INTO m365_knowledge_consideration_receipts VALUES(?,?,?,?,?,?,?,?,?,?)'
SCHEMA='SELECT receipt_id,query_sha256,boundary_count,considered_count,matched_count,content_available_count,metadata_only_count,governed_hold_count,actor,created_at FROM m365_knowledge_consideration_receipts WHERE 1=0'
DUPLICATE='SELECT COUNT(*) count FROM m365_knowledge_consideration_receipts WHERE actor LIKE ?'
READBACK='SELECT * FROM m365_knowledge_consideration_receipts WHERE receipt_id=?'
RECEIPT_FIELDS=('receipt_id','query_sha256','boundary_count','considered_count','matched_count','content_available_count','metadata_only_count','governed_hold_count','actor','created_at')
STAGE='setup'

def need(value,code='AUDIT_SCOPE'):
 if not value:raise ValueError(code)

def clone(fn,**overrides):
 ns=dict(fn.__globals__);ns.update(overrides)
 result=types.FunctionType(fn.__code__,ns,fn.__name__,fn.__defaults__,fn.__closure__)
 result.__kwdefaults__=dict(fn.__kwdefaults__) if fn.__kwdefaults__ else None
 return result

class PlanningCursor:
 def fetchone(self):return {'count':150000}
 def fetchall(self):return []

class ReadPlanner:
 """Derive exact possible SELECTs from frozen service,without a database."""
 def __init__(self):self.reads={}
 def execute(self,sql,params=()):
  if sql==INSERT:return PlanningCursor()
  need(sql.lstrip().startswith(('SELECT ','WITH ')))
  self.reads.setdefault(sql,set()).add(tuple(params));return PlanningCursor()
 def commit(self):pass

def read_rules(service,helper):
 planner=ReadPlanner();offline=clone(service.consider,_create_receipt_table=lambda conn:None)
 for label,query in QUERIES:offline(planner,query,ACTOR+' / '+label,'2026-11-30T00:00:00+00:00')
 helper.snapshot(planner);helper.represented_ids(planner)
 planner.reads[SCHEMA]={()};planner.reads[DUPLICATE]={(ACTOR+' / %',)}
 return planner.reads

class AuditSession:
 """Allow the frozen four query plans and at most four exact receipt INSERTs."""
 backend='postgres'
 def __init__(self,inner,rules,*,boundary,represented,deadline,clock=time.monotonic):
  need(getattr(inner,'backend',None)=='postgres')
  need(type(boundary)is int and type(represented)is int and 23813<=boundary<=represented<=150000)
  self.inner,self.rules,self.boundary,self.represented=inner,rules,boundary,represented
  self.deadline,self.clock=deadline,clock;self.attempts=0;self.pending=False;self.created=set();self.used=set();self.expected_rows={}
  self.expected={hashlib.sha256(query.encode()).hexdigest():ACTOR+' / '+label for label,query in QUERIES}
 def execute(self,sql,params=()):
  need(self.clock()<self.deadline,'AUDIT_DEADLINE');params=tuple(params)
  if sql==INSERT:
   need(not self.pending and self.attempts<4 and len(params)==10)
   rid,qhash,boundary,total,matched,available,metadata,held,actor,stamp=params
   need(type(rid)is str and bool(re.fullmatch(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}',rid))and rid not in self.created)
   need(qhash in self.expected and qhash not in self.used and actor==self.expected[qhash])
   need(all(type(n)is int and 0<=n<=150000 for n in params[2:8]))
   need(boundary==self.boundary and total==self.represented and matched<=total and available+metadata==total and held<=total)
   need(type(stamp)is str and len(stamp)<=40)
   parsed=datetime.fromisoformat(stamp);need(parsed.tzinfo is not None)
   # Consume before execution:ambiguous server outcome must not permit a retry.
   self.attempts+=1;self.used.add(qhash);self.created.add(rid);self.expected_rows[rid]=params;self.pending=True
   return self.inner.execute(sql,params)
  if sql==READBACK:
   need(len(params)==1 and params[0]in self.created)
  else:
   allowed=self.rules.get(sql);need(allowed is not None)
   exact=params in allowed
   bounded_limit=sql.rstrip().endswith('LIMIT ?')and params and type(params[-1])is int and 1<=params[-1]<=100 and any(params[:-1]==p[:-1]for p in allowed)
   need(exact or bounded_limit)
  return self.inner.execute(sql,params)
 def commit(self):
  need(self.pending and self.clock()<self.deadline);self.pending=False;return self.inner.commit()
 def executescript(self,*args,**kwargs):raise ValueError('AUDIT_DDL_DENIED')
 def rollback(self):return self.inner.rollback()
 def close(self):return self.inner.close()

def existing_receipt_table(conn):conn.execute(SCHEMA).fetchall()

def controls(connect,helper,snapshot,optimized,deadline):
 inner=optimized.connect_once(connect,snapshot);session=None
 try:
  session=snapshot.ReadOnlySession(inner,deadline=deadline)
  return helper.protected_source_controls(session)
 finally:
  if session is not None:session.close()
  else:
   try:inner.rollback()
   finally:inner.close()

def execute(connect,intake,helper,service,snapshot,optimized,activation):
 global STAGE
 deadline=time.monotonic()+780
 need(hashlib.sha256((intake.config.drive_id+':'+intake.config.folder_item_id).encode()).hexdigest()==activation['source_root_sha256'],'AUDIT_ROOT')
 STAGE='protected_before';before=controls(connect,helper,snapshot,optimized,deadline)
 need(before==activation['expected_protected_controls'],'AUDIT_CONTROL_BASELINE')
 print('TASK_KNOWLEDGE_PROTECTED_CONTROLS_BEFORE='+before['sha256'],flush=True)
 conn=None
 try:
  STAGE='initial_census';initial=helper.source_census(intake)
  need(time.monotonic()<deadline,'AUDIT_DEADLINE')
  inner=connect();inner.execute("SET statement_timeout = '45000ms'")
  try:
   initial_membership=helper.snapshot(inner)
   conn=AuditSession(inner,read_rules(service,helper),boundary=len(initial),represented=initial_membership[1],deadline=deadline)
  except Exception:
   try:inner.rollback()
   finally:inner.close()
   raise
  # First census is reused exactly once,not recollected without comparison.
  calls=0
  def census():
   nonlocal calls
   calls+=1
   need(calls<=2 and time.monotonic()<deadline,'AUDIT_DEADLINE')
   return initial if calls==1 else helper.source_census(intake)
  selected=clone(service.consider,_create_receipt_table=existing_receipt_table)
  run=clone(helper.run_search,ACTOR=ACTOR)
  STAGE='four_fixed_queries'
  rows=run(conn,source_census_fn=census,minimum_boundary=23813,minimum_represented=23834,queries=QUERIES,consider_fn=selected)
  need(calls==2 and len(rows)==4 and conn.attempts==4 and not conn.pending)
  STAGE='durable_recheck'
  for row,(label,query)in zip(rows,QUERIES):
   stored=conn.execute(READBACK,(row['receipt_id'],)).fetchone()
   need(stored is not None and tuple(stored[k]for k in RECEIPT_FIELDS)==conn.expected_rows[row['receipt_id']])
 finally:
  if conn is not None:
   try:conn.rollback()
   finally:conn.close()
  STAGE='protected_after';after=controls(connect,helper,snapshot,optimized,deadline)
  print('TASK_KNOWLEDGE_PROTECTED_CONTROLS_AFTER='+after['sha256'],flush=True)
  need(after==before,'AUDIT_CONTROL_DRIFT')
  print('TASK_KNOWLEDGE_PROTECTED_CONTROLS_UNCHANGED=1',flush=True)
 STAGE='complete'
 print('TASK_KNOWLEDGE_COMPLETE=1',flush=True)
 print('PLANNING_CURRENT_AUDIT_INSERTS=4',flush=True)
 print('PLANNING_CURRENT_SOURCE_WRITES=0',flush=True)
 print('PLANNING_CURRENT_PRIVATE_FILES_CREATED=0',flush=True)
 return rows
