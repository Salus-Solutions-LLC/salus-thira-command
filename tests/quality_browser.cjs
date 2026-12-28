// Anonymous test fixture only. Do not request a production endpoint.
const assert=require('node:assert/strict'),fs=require('node:fs'),{chromium}=require('playwright');
(async()=>{
const browser=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{});
try{
for(const width of [320,390,1366]){
 const p=await browser.newPage({viewport:{width,height:830}});
 const requests=[];
 await p.route('**/*',route=>{requests.push(route.request().url());return route.abort()});
 await p.setContent('<main id="content"></main>');
 await p.addStyleTag({path:'static/quality-index.css'});
 await p.evaluate(()=>{
 Object.assign(window,{currentRole:'System Administrator',currentView:'quality',
  workspaceState:{role:'System Administrator',experience:'Salus Personnel'},
  accessState:{role:'System Administrator',auth_mode:'oidc',clearance:'Highly Sensitive'},
  SalusDiscovery:{allowed:()=>true},isProtectedMember:()=>false,
  testStatus:200,stage:'open',release:'3.329',calls:[],reads:0});
 window.api=async (path,opts)=>{
  calls.push([path,opts.cache]);
  if(testStatus!==200)throw Object.assign(Error('sensitive diagnostics'),{status:testStatus});
  if(path==='/api/system/mode')return {version:'3.329',auth_mode:'oidc'};
  if(path==='/api/admin/readiness')return {version:'1.16.0',release_version:'3.329',ready:true,auth_mode:'oidc',private:'sensitive diagnostics'};
  throw Error('Unexpected request');
 };
 window.showOpenFilePicker=async()=>[{getFile:async()=>{
  reads++;
  const rows=Array.from({length:35},(_,i)=>({id:i+1,owner:'Local test',version:'3.329',due:'2026-12-28',reviewer:'Independent test',status:stage,critical:false,evidence:'Example',verification:'Local fixture'}));
  return new File([JSON.stringify({standard:'SALUS-QUALITY-001',release,rows})],'example.json')
 }}];
 });
 await p.addScriptTag({path:'static/quality-index.js'});
 await p.evaluate(()=>SalusQuality.open());
 const text=()=>p.locator('main').innerText();
 assert.match(await text(),/Service ready/);
 assert.match(await text(),/Pending/);
 await p.getByText('Follow a local review file').click();
 await p.getByText(/Linked for this visit/).waitFor({timeout:3500});
 assert.match(await text(),/Linked for this visit/);
 await p.evaluate(()=>{stage='passed';dispatchEvent(new Event('focus'))});
 await p.getByText('100.0 / 100').waitFor({timeout:3500});
 assert.match(await text(),/100.0 . 100/);
 assert.equal(await p.evaluate(()=>reads),2);
 await p.evaluate(()=>{release='3.328';dispatchEvent(new Event('focus'))});
 await p.getByText(/summary does not identify/).waitFor({timeout:3500});
 assert.doesNotMatch(await text(),/100.0 . 100/);
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
 await p.evaluate(()=>{testStatus=503;dispatchEvent(new Event('focus'))});
 await p.getByText(/Linked for this visit/).waitFor({timeout:3500});
 assert.match(await text(),/Service status unknown/);
 assert.doesNotMatch(await text(),/sensitive diagnostics|100.0 . 100/);
 await p.evaluate(()=>{testStatus=403;dispatchEvent(new Event('focus'))});
 assert.equal((await text()).trim(),'');
 assert(await p.evaluate(()=>calls.every(([path,cache])=>['/api/admin/readiness','/api/system/mode'].includes(path)&&cache==='no-store')));
 await p.evaluate(()=>{testStatus=200;SalusQuality.open();SalusQuality.clear();dispatchEvent(new Event('focus'))});
 assert.equal((await text()).trim(),'');
 await p.evaluate(()=>{currentRole='Client Executive';SalusQuality.open()});
 assert.equal((await text()).trim(),'');
 assert.deepEqual(requests,[]);
 await p.close();console.log('Passed isolated Quality Index',width);
}
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
