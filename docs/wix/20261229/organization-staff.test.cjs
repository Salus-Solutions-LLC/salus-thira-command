const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const dir=path.resolve(__dirname,'../../..')
;(async()=>{
const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME}),errors=[],passed=[]
try{
for(const width of [320,390,1366]){
 const p=await b.newPage({viewport:{width,height:800},serviceWorkers:'block'})
 p.on('pageerror',e=>errors.push(e.message.slice(0,90)))
 await p.route('**/*',r=>r.request().isNavigationRequest()&&r.request().url().startsWith('https://example.test/')?r.fulfill({contentType:'text/html',body:'<!doctype html><html><head><style>*{box-sizing:border-box}</style></head><body><main id="content"></main></body></html>'}):(errors.push('network'),r.abort()))
 await p.goto('https://example.test/?view=discovery&org=hftp')
 const seed=JSON.parse(fs.readFileSync(path.join(dir,'discovery_catalog.json'),'utf8')).map(t=>({key:t.key,organization:t.organization,content:{...t,resources:[]},live:'https://example.test/topic',board:'https://example.test/board',revision:0,status:'public'}))
 assert.equal(seed.filter(t=>t.organization==='salus').length,17)
 await p.evaluate(seed=>{
 Object.assign(window,{accessState:{role:'System Administrator',auth_mode:'oidc',clearance:'Highly Sensitive'},currentRole:'System Administrator',currentView:'discovery',isProtectedMember:()=>false,esc:x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;'),seed,writes:0,reads:0})
 window.api=async(u,r)=>{
 if(r?.method){writes++;throw Error('Unexpected request')}
 reads++
 if(u.includes('/campaign?'))return {review:{step:'brief',notes:{},turn:1},views:{Review:['Test'],Return:['Test']},steps:{brief:[0,0,{question:'Decision'}]},options:{},prior:[]}
 if(u==='/api/admin/programs')return {rows:[{kind:'profile',key:'h',title:'HFTP',status:'Active',sources:[],cadence:'Manual'},{kind:'profile',key:'s',title:'Salus',status:'Active',sources:[],cadence:'Manual'}],runs:[],steps:{}}
 return {topics:structuredClone(seed),campaign_enabled:true}
 }
 },seed)
 for(const f of ['discovery-manager','programs']){
 await p.addStyleTag({path:path.join(dir,'static',f+'.css')})
 await p.addScriptTag({path:path.join(dir,'static',f+'.js')})
 }
 await p.evaluate(()=>SalusDiscovery.open())
 p.setDefaultTimeout(3000)
 const org=k=>p.locator('[data-dl="org:'+k+'"]'),cards=p.locator('#dl-list button'),campaign=p.locator('[data-dl="campaign"]')
 assert.equal(await org('hftp').getAttribute('aria-pressed'),'true')
 assert.equal(await cards.count(),0)
 assert.equal(await campaign.count(),0)
 await org('all').click();assert.equal(await cards.count(),17)
 await org('salus').click();assert.equal(await cards.count(),17)
 await org('infragard').click();assert.equal(await cards.count(),0)
 await p.evaluate(()=>{for(const k of ['hftp','infragard'])seed.push({...seed[0],key:k,organization:k,content:{...seed[0].content,title:'Fictional '+k}});seed.push({...seed[0],key:'unknown',live:'',organization:undefined,content:{...seed[0].content,title:'HFTP unassigned'}})})
 await p.evaluate(()=>SalusDiscovery.open())
 for(const k of ['hftp','infragard']){
 await org(k).click()
 assert.equal(await cards.count(),1)
 assert.equal(await p.locator('#dl-title').innerText(),'Fictional '+k)
 assert.equal(await p.locator('.dlDetail a').count()>=2,true)
 assert.equal(await p.locator('.dlOrgs a').last().getAttribute('href'),'/?view=programs&org='+k)
 await campaign.click();await p.locator('#dl-campaign').waitFor()
 assert.equal(await p.locator('#dl-title').innerText(),'Fictional '+k)
 await p.locator('#dl-campaign textarea[name="question"]').fill('Fictional pending change')
 p.once('dialog',d=>d.dismiss())
 await org('all').click()
 assert.equal(await p.locator('#dl-campaign textarea[name="question"]').inputValue(),'Fictional pending change')
 p.once('dialog',d=>d.accept())
 await p.locator('[data-dl="cancel"]').click()
 }
 await org('all').click();assert.equal(await cards.count(),20)
 assert(await p.evaluate(()=>[...document.querySelectorAll('.dlOrgs button')].every(n=>n.getBoundingClientRect().right<=innerWidth&&n.offsetHeight>=44)))
 await p.evaluate(()=>{history.replaceState({},'','/?view=programs&org=hftp');currentView='programs';return SalusPrograms.open()})
 assert.equal(await p.locator('[data-profile]').inputValue(),'h')
 await p.evaluate(()=>{history.replaceState({},'','/?view=programs&org=infragard');return SalusPrograms.open()})
 assert.match(await p.locator('.pgm [role="status"]').innerText(),/No unique/)
 assert.equal(await p.locator('.pg-list article').count(),0)
 assert.equal(await p.evaluate(()=>writes),0)
 for(const states of [['Paused'],['Archived'],['Active'],['Active','Active'],['Paused','Active'],['Archived','Active'],['Paused','Archived'],['Unknown']]){
 const check=await p.evaluate(async states=>{
 const orig=api;const before=writes
 window.api=async (u,options)=>{if(options?.method){writes++;throw Error('Unexpected write')}if(u!=='/api/admin/programs')throw Error('unexpected endpoint')
 return {rows:states.map((status,i)=>({kind:'profile',key:'item'+i,title:'HFTP',status,sources:[],cadence:'Manual'})),runs:[],steps:{}}}
 try{history.replaceState({},'','/?view=programs&org=hftp');currentView='programs';await SalusPrograms.open()
 let msg=document.querySelector('.pgm [role="status"]')?.innerText||''
 const unique=states.filter(t=>t==='Active').length===1
 return {valid:(unique?document.querySelector('[data-profile]')?.value==='item'+states.indexOf('Active')&&/Showing the HFTP/.test(msg):/No unique/.test(msg))&&before===writes}
 }finally{window.api=orig}
 },states)
 assert(check.valid, 'Expected one active profile or no automatic selection for '+states.join(', '))
 }
 for(const gate of ['member','role','session','clearance','auth']){
 assert(await p.evaluate(async gate=>{
 const orig=accessState,role=currentRole,isMember=isProtectedMember,read=reads;accessState={...orig}
 try{
 if(gate==='member')isProtectedMember=()=>true
 if(gate==='role')currentRole='Contributor'
 if(gate==='session')accessState.role='Contributor'
 if(gate==='clearance')accessState.clearance='Public'
 if(gate==='auth')accessState.auth_mode='session'
 currentView='programs';await SalusPrograms.open();return reads===read&&writes===0&&!document.querySelector('.pgm')
 }finally{accessState=orig;currentRole=role;isProtectedMember=isMember}
 },gate))
 }
 const denied=await p.evaluate(async()=>{const start=reads;isProtectedMember=()=>true;currentView='discovery';await SalusDiscovery.open();return start===reads&&!document.querySelector('.dlOrgs')})
 assert(denied);passed.push(width);await p.close()
}
}finally{await b.close();console.log(JSON.stringify({passed,errors}))}
assert.deepEqual(errors,[])
})().catch(e=>{console.error(e.message.slice(0,300),e.stack.split('\n').find(l=>l.includes('.cjs:')));process.exitCode=1})
