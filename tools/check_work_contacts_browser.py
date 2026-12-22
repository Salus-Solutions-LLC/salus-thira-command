"""Run from the repository root with Playwright available. Uses a local fictional staff fixture."""
import os,tempfile,subprocess,sys,threading,socket,time
from pathlib import Path
import uvicorn
with tempfile.TemporaryDirectory() as td:
 os.environ.update(SALUS_DB_BACKEND='sqlite',SALUS_DB_PATH=td+'/demo.db',SALUS_BACKUP_DIR=td+'/backups',SALUS_LOCAL_STORAGE_DIR=td+'/files',SALUS_AUTH_MODE='prototype',SALUS_SEED_DEMO='1')
 sys.path.insert(0,os.getcwd())
 import runpy,json
 from fastapi.staticfiles import StaticFiles
 from fastapi.responses import HTMLResponse
 tests=runpy.run_path('tests/test_work_contacts.py')
 os.environ['SALUS_CONTACTS_ENABLED']='1'
 os.environ['SALUS_CONTACT_ACCOUNTS']=json.dumps(tests['CONFIG'])
 web=tests['setup_server'](td+'/db',dict(user_id=1,tenant_id=1,auth_mode='oidc',role='Lead Assessor'))
 web.mount('/static',StaticFiles(directory='static'))
 @web.get('/')
 def html():
  markup=Path('static/index.html').read_text(encoding='utf8').split('<script')[0].replace('signedout','staff').replace('data-page="signin"','data-page="overview"')
  return HTMLResponse(markup+'<script src="/static/work-contacts.js"></script><script>SalusContacts.start()</script></body></html>')
 s=socket.socket()
 s.bind(('127.0.0.1',0))
 port=s.getsockname()[1]
 server=uvicorn.Server(uvicorn.Config(web,log_level='error'))
 t=threading.Thread(target=server.run,kwargs={'sockets':[s]},daemon=True)
 t.start()
 try:
  for i in range(200):
   if server.started:break
   time.sleep(.1)
  assert server.started
  subprocess.run(['node','tests/work_contacts_browser.cjs',str(port),*sys.argv[1:]],check=True,timeout=180)
 finally:
  server.should_exit=True
  t.join(6)
