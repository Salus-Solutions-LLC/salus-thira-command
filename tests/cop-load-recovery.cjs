// Exercise only local browser fixtures. No production access or form submissions.
const {chromium}=require('playwright');
const fs=require('node:fs'),assert=require('node:assert/strict');
const js=fs.readFileSync('static/app.js','utf8');
const start=js.indexOf('const copViewerOrigin');
const end=js.indexOf('\n}',js.indexOf('async function dashboard(){'))+2;
assert.ok(start>0 && end>start);
const code=js.slice(start,end);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_BIN});
 try{
  for(const width of [320,390,1366]){
   const p=await b.newPage({viewport:{width,height:800}});
   const errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   await p.route('**/*',r=>r.abort());
   await p.setContent('<main id="content"></main>');
   await p.addStyleTag({path:'static/styles.css'});
   await p.addScriptTag({content:`
    const $=s=>document.querySelector(s);
    let currentView='common_operating_picture', currentRole='System Administrator', currentUser='staff';
    let accessState={user:currentUser,role:currentRole}, copDecisionRequests=[],copDecisionSources=[];
    const SalusHome={valid:(w,s)=>!!w&&s.user===w.user&&s.role===w.role};
    const waiters=[];
    function api(url,{signal}={}){
      if(url!=='/api/salcapa/common-operating-picture')throw Error('Unexpected path');
      return new Promise((resolve,reject)=>{
        waiters.push({resolve,reject,signal});
        signal?.addEventListener('abort',()=>reject(Error('sensitive example')),{once:true});
      });
    }
    const timers=new Map();
    window.setTimeout=(fn,ms)=>{timers.set(ms,fn);return ms};
    window.clearTimeout=ms=>timers.delete(ms);
    function setView(view){
      currentView=view;
      $('#content').innerHTML='<p class="home-message" role="status">Loading…</p>';
      window.done=dashboard();
    }
   `+code});
   await p.evaluate(()=>{setView('common_operating_picture')});
   const bounded=await p.evaluate(()=>timers.has(45000));
   if(process.argv.includes('--baseline')){
     assert.equal(bounded,false);
     assert.deepEqual(await p.evaluate(async()=>{
       const failure=done.then(()=>false,()=>true);
       waiters[0].reject(Error('private'));
       return [await failure,$('#content').innerText.trim()==='Loading…'];
     }),[true,true]);
     console.log('Baseline reproduced',width);
     await p.close();
     continue;
   }
   assert.ok(bounded);
   await p.evaluate(()=>timers.get(8000)());
   assert.match(await p.locator('main').innerText(),/Still connecting/);
   await p.evaluate(async()=>{timers.get(45000)();await done});
   assert.equal(await p.locator('[role=alert]').count(),1);
   assert.deepEqual(await p.evaluate(()=>[timers.size,waiters.length,waiters[0].signal.aborted]),[0,1,true]);
   await p.getByRole('button',{name:'Try again'}).press('Enter');
   assert.equal(await p.evaluate(()=>waiters.length),2);
   await p.evaluate(async()=>{waiters.at(-1).reject(Error('sensitive example'));await done});
   assert.doesNotMatch(await p.locator('main').innerText(),/sensitive|Loading/);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   for(const status of [401,403,'wrong','malformed']){
     await p.evaluate(async status=>{
       setView('dashboard');
       const request=waiters.at(-1);
       if(typeof status==='number')request.reject(Object.assign(Error('private'),{status}));
       else request.resolve({workspace:status==='wrong'?{user:'private'}:accessState});
       await done;
     },status);
     assert.equal(await p.locator('button').count(),Number(status==='malformed'));
     assert.doesNotMatch(await p.locator('main').innerText(),/private|Loading/);
     assert.equal(await p.locator('[role=alert]').count(),1);
   }
   for(const stop of ['switch','session','role','cancel','supersede']){
     assert.equal(await p.evaluate(async stop=>{
       currentRole='System Administrator';
       setView('dashboard');
       const pending=done,req=waiters.at(-1);
       if(stop==='switch')currentView='home';
       if(stop==='session')accessState={...accessState};
       if(stop==='role')currentRole='other';
       if(stop==='cancel')cancelDashboardLoad();
       if(stop==='supersede')setView('dashboard');
       $('#content').textContent='New view';
       req.reject(Error('sensitive example'));
       await pending;
       const ok=$('#content').innerText==='New view';
       cancelDashboardLoad();await done;
       return ok&&timers.size===0;
     },stop),true);
   }
   assert.deepEqual(errors,[]);
   console.log('Recovery, privacy, keyboard, stale response and cleanup PASS',width);
   await p.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
