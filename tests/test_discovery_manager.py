"""Fictional administrators. No Wix, Microsoft or Azure calls."""
import tempfile, sqlite3, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from fastapi import FastAPI,HTTPException
from fastapi.testclient import TestClient
from salcapa_discovery import register_discovery, SCHEMA, NAMES
from tools.init_discovery_library import initialize

PATH="/api/admin/discovery"
HEADERS={"sec-fetch-site":"same-origin"}
def idea(title):
    return dict(title=title,category="Preparedness",summary="Public overview",question="Where should we start?",resources=[])

class Example:
    def __init__(self,path):
        self.path=path
        self.app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
        self.ctx=dict(auth_mode="oidc",role="System Administrator",tenant_id=5,user_id=7,clearance="Highly Sensitive")
        self.fail=False
        conn=self.db()
        try:
            conn.execute(SCHEMA)
            conn.execute(NAMES)
            conn.execute('CREATE TABLE IF NOT EXISTS trial_log (tenant_id INTEGER,action TEXT, detail TEXT)')
            conn.commit()
        finally:conn.close()
        register_discovery(self)
    def db(self):
        c=sqlite3.connect(self.path,timeout=10)
        c.row_factory=sqlite3.Row
        return c
    def auth_context(self,req):return self.ctx
    def actor(self,req):return "Fictional operator"
    def require(self,req,permission):
        if self.ctx["role"]!="System Administrator" or permission!="admin":raise HTTPException(403)
    def require_sensitivity(self,req,level):
        if self.ctx["clearance"]!=level:raise HTTPException(403)
    def audit(self,c,action,kind,entity,detail,actor,tenant_override):
        if self.fail:raise RuntimeError("Audit unavailable")
        c.execute("INSERT INTO trial_log VALUES(?,?,?)",(tenant_override,action,detail))

class TestManager(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.core=Example(Path(self.folder.name)/'fictional.db')
        self.client=TestClient(self.core.app,raise_server_exceptions=False)
        self.addCleanup(self.client.close)
    def rows(self):
        r=self.client.get(PATH)
        self.assertEqual(r.status_code,200,r.text[:150])
        self.assertIn('no-store',r.headers['cache-control'])
        return r.json()['topics']
    def post(self,record,action,code=200,**extra):
        r=self.client.post(PATH,json=dict(key=record.get('key',''),revision=record.get('revision',0),action=action,**extra),headers=HEADERS)
        self.assertEqual(r.status_code,code,r.text[:220])
        if code==200:return r.json()
    def test_reference(self):
        topics=self.rows()
        self.assertEqual(len(topics),17)
        self.assertEqual(sum(not x["content"]["summary"] for x in topics),11)
        self.assertEqual(sum(len(x["content"]["resources"]) for x in topics),34)
        self.assertEqual(len(set(x["board"] for x in topics)),17)
        self.assertTrue(all(x["key"] in x["live"] for x in topics))
    def test_access(self):
        for key,value in [('role','Program Owner'),('role','Client Executive'),('auth_mode','prototype'),('auth_mode','session'),('clearance','Standard'),('user_id',None),('tenant_id',0)]:
            prev=self.core.ctx[key]
            self.core.ctx[key]=value
            self.assertEqual(self.client.get(PATH).status_code,403)
            self.post({},'save',403,content=idea("Test"))
            self.core.ctx[key]=prev
        self.assertEqual(self.client.post(PATH,headers={"sec-fetch-site":"cross-site"},json=dict(action='save',revision=0,content=idea("Test"))).status_code,403)
    def test_stages(self):
        x=self.post({},'suggestion',content=idea('Plan exercise'))
        self.post(x,'ready',409)
        x=self.post(x,'draft')
        self.post(x,'review',422)
        t=dict(idea("Plan exercise"),privacy=True,rights=True,accessible=True)
        x=self.post(x,'save',content=t)
        x=self.post(x,'review')
        x=self.post(x,'ready')
        self.assertEqual(x['status'],'ready')
        self.post(x,'publish',422)
        self.post(x,'save',422,content=dict(t,board="https://www.salus.solutions"))
        x=self.post(x,'archived')
        x=self.post(x,'draft')
        self.assertEqual(x["revision"],7)
        self.assertEqual(len(self.rows()),18)
    def test_restore(self):
        orig=self.rows()[0]
        t=dict(orig['content'],summary="Fictional change")
        x=self.post(orig,'save',content=t)
        self.post(orig,'save',409,content=t)
        self.post(x,'restore',422,previous=900)
        x=self.post(x,'restore',previous=0)
        self.assertEqual(self.rows()[0]['content'],orig['content'])
        self.assertEqual(self.rows()[0]['board'],orig['board'])
        self.assertEqual([r["revision"] for r in self.client.get(PATH,params={'key':x['key']}).json()['history']],[2,1,0])
    def test_rollback(self):
        self.core.fail=True
        self.post({},'suggestion',500,content=idea("Can be retried"))
        self.assertEqual(len(self.rows()),17)
        self.core.fail=False
        x=self.post({},'suggestion',content=idea("Can be retried"))
        self.assertEqual(x['revision'],1)
        c=self.core.db()
        try:
            log=c.execute('SELECT * FROM trial_log').fetchall()
            self.assertEqual(len(log),1)
            self.assertNotIn('Can be retried',log[0]['detail'])
        finally:c.close()
    def test_tenant_isolation(self):
        x=self.post({},'save',content=idea("Safety"))
        self.core.ctx["tenant_id"]=6
        self.assertEqual(len(self.rows()),17)
        self.assertEqual(self.client.get(PATH,params={"key":x['key']}).status_code,404)
        self.post(x,'archived',409)
        self.post({},'save',content=idea("Safety"))
    def test_unique(self):
        self.post({},'save',409,content=idea("  MEET   salus Solutions "))
        x=self.post({},'save',content=idea("Public shelter"))
        self.post({},'suggestion',409,content=idea("Public SHELTER"))
        def concurrent(n):
            return self.client.post(PATH,json=dict(action='save',key=x['key'],revision=1,content=idea("Revision "+str(n))),headers=HEADERS).status_code
        with ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(concurrent,[1,2])),[200,409])
    def test_media(self):
        for url in ("http://a.org","javascript:alert(4)","data:text/html,a","https://127.0.0.1/a","https://localhost/a","https://user:password@example.org","https://example.org/?token=private"):
            self.post({},'save',422,content=dict(idea("Link"),resources=[dict(kind="Map",label="Map",url=url)]))
        resources=[dict(kind=k,label=k,url="https://example.org/"+k,description="Accessible description") for k in ("Video","Document","Photo","Map","Audio","Article","Other")]
        self.post({},'save',422,content=dict(idea("Duplicate"),resources=[resources[0]]*2))
        self.post({},'save',content=dict(idea("New links"),resources=resources))
        self.assertEqual(len(self.rows()[-1]['content']['resources']),7)
if __name__=='__main__':unittest.main()

class TestDiscoveryMigration(unittest.TestCase):
    def test_additive_migration_rolls_back_and_retries(self):
        class FailSecondTable(sqlite3.Connection):
            def execute(self, sql, parameters=()):
                if sql == NAMES:
                    raise sqlite3.OperationalError("Synthetic migration failure")
                return super().execute(sql, parameters)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "migration.db"
            conn = sqlite3.connect(path, factory=FailSecondTable)
            try:
                with self.assertRaisesRegex(sqlite3.OperationalError, "Synthetic migration failure"):
                    initialize(conn)
                self.assertEqual(conn.execute(
                    "SELECT COUNT(*) FROM sqlite_master WHERE name LIKE 'discovery_library_%'"
                ).fetchone()[0], 0)
            finally:
                conn.close()
            conn = sqlite3.connect(path)
            try:
                initialize(conn)
                conn.execute("INSERT INTO discovery_library_names VALUES (1, 'fictional', 'topic-fictional')")
                conn.commit()
                initialize(conn)
                self.assertEqual(conn.execute(
                    "SELECT topic_key FROM discovery_library_names"
                ).fetchall(), [('topic-fictional',)])
            finally:
                conn.close()
