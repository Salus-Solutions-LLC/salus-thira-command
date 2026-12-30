const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path')
const directory=path.resolve(__dirname,'../../..')
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
 let checks=0
 try{
 for(const w of [390,1366]){
 const p=await browser.newPage({viewport:{width:w,height:800}})
 p.setDefaultTimeout(9000)
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.route('**/*',r=>r.request().url()==='https://example.test/'?r.fulfill({contentType:'text/html',body:'<!doctype html><html><head><style>*{box-sizing:border-box}body{margin:0}</style></head><body><main id="content"></main></body></html>'}):r.abort())
 await p.goto('https://example.test/')
 await p.evaluate(()=>{
 Object.assign(window,{accessState:{role:'System Administrator',auth_mode:'oidc',clearance:'Highly Sensitive'},currentRole:'System Administrator',currentView:'discovery',isProtectedMember:()=>false,esc:x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;'),calls:[]})
 window.api=async(u,r)=>{
 if(r?.method){
 const q=JSON.parse(r.body);calls.push(q)
 return {state:{run:'draft',read:'draft',approve:'approved',publish:'queued'}[q.action],fingerprint:'version',owner:true,route:{library:'Discovery Library'},content:'Fictional exercise <b>test</b>'}
 }
 if(u.includes('/campaign?'))return {review:{step:'intro',notes:{},turn:1,sequence:'editorial',question:'What helps caregivers prepare for disruptions?'},
 views:{Flywheel:['Topic introduction or alert','Podcast with one subject matter expert','White paper','Topic board discussion','Expert panel podcast','After-action report']},
 steps:{intro:[0,0,{audience:'Who needs to know and what decision do they face?',signal:'What changed, and why does it matter now?',source:'Source, confidence and limits',question:'What question should the first expert address?'}],interview:[1,1,{}],paper:[2,2,{}],board:[3,3,{}],panel:[4,4,{}],after_action:[5,5,{}]},options:{},prior:[],work_enabled:true}
 return {topics:['salus','hftp','infragard'].map(organization=>({key:organization+'-sample',organization,content:{title:'Sample '+organization,resources:[],category:'Exercise',summary:'Test',question:'Why?'},revision:0,status:'public',live:'https://example.test/sample',board:'https://example.test/board'})),campaign_enabled:true}
 }
 })
 await p.addStyleTag({path:path.join(directory,'static/discovery-manager.css')})
 await p.addScriptTag({path:path.join(directory,'static/discovery-manager.js')})
 for(const org of ['salus','hftp','infragard']){
 await p.evaluate(()=>SalusDiscovery.open())
 const click=a=>p.locator('[data-dl="'+a+'"]').click()
 await click('org:'+org);await click('campaign')
 await p.locator('.dlWork').waitFor()
 assert.equal(await p.locator('.dlCycle').count(),1)
 assert.equal(await p.locator('.dlCycle li').count(),6)
 assert.match(await p.locator('.dlCycle li').nth(1).innerText(),/Podcast with one/)
 assert.match(await p.locator('.dlCycle li').nth(4).innerText(),/panel podcast/)
 assert.equal(await p.locator('[data-dl^="wheel:"]').count(),0)
 assert.equal(await p.locator('.dlWork button').count(),3)
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
 await p.locator('[data-work-target]').selectOption('source')
 const publish=p.locator('[data-dl="work-publish:step"]')
 assert.equal(await publish.isEnabled(),false)
 const run=p.locator('[data-dl="work-run:step"]')
 const colors=await run.evaluate(el=>[getComputedStyle(el).color,getComputedStyle(el).backgroundColor])
 assert.deepEqual(colors,['rgb(255, 255, 255)','rgb(24, 78, 107)'])
 await click('work-run:step');await click('work-read:step')
 assert.equal(await p.locator('.dlWorkStatus b').count(),0)
 await p.locator('[data-check]').check()
 await click('work-approve:source');await click('work-publish:step')
 assert.match(await p.locator('.dlWorkStatus').innerText(),/unverified/)
 const sent=await p.evaluate(()=>calls.splice(0))
 assert.deepEqual(sent.map(x=>x.action),['run','read','approve','publish'])
 assert(sent.every(x=>x.organization===org&&x.key===org+'-sample'&&x.turn===1&&x.field==='source'&&x.step==='intro'))
 assert.equal(sent[2].checked,true)
 await p.locator('[data-work-target]').selectOption('step')
 assert.equal(await p.locator('.dlWorkStatus').innerText(),'')
 checks++
 }
 assert.deepEqual(errors,[])
 await p.close()
 }
 console.log('Passed',checks,'fictional Flywheel sequences')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
