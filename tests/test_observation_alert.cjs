// Offline dashboard UI checks. Run with Node, Playwright and Chromium. No external requests.
'use strict';
const assert=require('node:assert/strict'), fs=require('fs'), path=require('path');
const {chromium}=require('playwright');
const base=path.join(__dirname,'../static');
const origin='https://staff.example.test';
const wideRole='Assessment Director';
async function check(browser, width, role, review){
 const ctx=await browser.newContext({viewport:{width,height:880},serviceWorkers:'block'});
 const page=await ctx.newPage(), errors=[], paths=[];
 page.on('pageerror',e=>errors.push(e.message.slice(0,140)));
 const member=['Contributor','Client Executive'].includes(role);
 const session={user:'Synthetic',tenant_id:1,user_id:7,authenticated:true,auth_mode:'oidc',role,clearance:review?'Restricted':'Standard'};
 const workspace={...session,experience:member?'Protected Member':'Salus Personnel',can_coordinate:!member&&role!=='Auditor',available_views:[]};
 const cop={workspace,metrics:{},see:{intelligence:[],alerts:[],accepted_risks:[],operations:[],engagements:[],deliverables:[],observations:[]},coordinate:{threads:[]},act:{decision_requests:[]}};
 let state={pending:false}, status=200, calls=0;
 const sample={id:31,intake_type:'Wix',record_key:'OBS-WX-0123456789ABCDEF01234567',title:'Wix observation',source_protection:'Salus Restricted',reported_urgency:'Unspecified',status:'Awaiting review'};
 const actions=[];
 await ctx.route('**/*',async route=>{
   const q=route.request(), url=new URL(q.url()), key=url.pathname;
   if(url.origin!==origin)return route.abort();
   if(q.method()!=='GET'){actions.push(key);return route.abort()}
   if(key==='/')return route.fulfill({path:path.join(base,'index.html')});
   if(key.startsWith('/static/')){
    const file=path.basename(key);
    if((file.endsWith('.css') || ['role-home.js','observation-alert.js','app.js'].includes(file)) && fs.existsSync(path.join(base,file)))return route.fulfill({path:path.join(base,file)});
    return route.fulfill({contentType:file.endsWith('.css')?'text/css':'text/javascript',body:''})
   }
   paths.push(key);
   const data={'/api/system/mode':{auth_mode:'oidc'},'/api/auth/session':session,
    '/api/salcapa/workspace':workspace,'/api/salcapa/common-operating-picture':cop,
    '/api/observations':review?[sample]:[], '/api/assessments':[],'/api/salintel/findings':[]};
   if(key==='/api/salcapa/observation-alert'){calls++;return route.fulfill({status,json:state})}
   return route.fulfill({json:data[key]||[]})
 });
 page.setDefaultTimeout(4000);
 await page.clock.install();
 await page.goto(origin);
 await page.locator('#identity-box').waitFor({state:'attached'});
 const panel=page.locator('#observation-alert');
 const alert=panel.locator('strong');
 const poll=async()=>{await page.clock.fastForward(61000)}
 if(member){
   await poll();assert.equal(calls,0);assert.equal(await panel.innerText(),'')
 }else{
   assert.equal(await panel.innerText(),'');
   state={pending:true,revision:'1'.repeat(24),review,extra:'DO NOT DISPLAY'};
   await poll();await alert.waitFor();
   assert.equal(await alert.innerText(),'Observation report received');
   assert(!/OBS-WX|DO NOT DISPLAY|Synthetic|Entrance/.test(await panel.innerText()));
   assert(!paths.includes('/api/observations'));
   const button=panel.getByRole('button');
   const label=review?'Open review queue':'Open Common Operating Picture (COP)';
   assert.equal(await button.innerText(),label);
   await button.focus();await poll();
   assert(await button.evaluate(b=>b===document.activeElement),'repeat lost focus');
   await page.keyboard.press('Enter');
   if(review){
     await page.locator('#pending-wix-title').waitFor();
     await page.waitForFunction(()=>document.activeElement.id==='pending-wix-title')
     assert.equal(await page.getByRole('button',{name:/Review observation/}).count(),1)
   }else{
     await page.locator('body[data-page="common_operating_picture"] .readiness-overview').waitFor()
     assert(await alert.isVisible())
     assert(!await button.isVisible())
     assert(!paths.includes('/api/observations'));
     assert.equal(await page.locator('#pending-wix-title').count(),0);
   }
   const fit=await panel.evaluate(el=>el.scrollWidth<=el.clientWidth+1 && el.getBoundingClientRect().right<=innerWidth+1);
   assert(fit,'alert overflow '+width);
   state={pending:true,revision:'2'.repeat(24),review:false};
   await poll();
   await panel.getByText('Open Common Operating Picture (COP)').waitFor({state:'attached'});
   assert.equal(await panel.getByText('Open review queue').count(),0);
   assert.equal(await page.locator('#pending-wix-title').count(),0)
   assert(!(await page.locator('body').innerText()).includes('OBS-WX-'))
   status=503;await poll();await panel.getByText('Check now').waitFor();
   status=200;state={pending:false};
   await panel.getByRole('button',{name:'Check now'}).click();await alert.waitFor({state:'detached'});
   state={pending:true,revision:'3'.repeat(24),review:false};
   await poll();await alert.waitFor();
   status=403;await poll();await alert.waitFor({state:'detached'});
   const n=calls;await poll();assert.equal(calls,n);
 }
 assert.deepEqual(errors,[]);assert.deepEqual(actions,[]);
 console.log('PASS',width,role,review?'review':'generic/hidden',calls);
 await ctx.close()
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined});
try{const outcomes=await Promise.allSettled([[1366,wideRole,true],[390,wideRole,true],[1366,'Program Owner',false],[390,'Auditor',false],[320,'Lead Assessor',false],[390,'Contributor',false],[1366,'Client Executive',false]].map(x=>check(b,...x)));
for(const r of outcomes)if(r.status==='rejected'){console.log(r.reason.stack.slice(0,280));process.exitCode=1}}
finally{await b.close()}})()
