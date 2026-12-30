// Run with --preview to replace only the preceding public component in a fresh browser.
// The default mode verifies live state. No form, external link or account action.
const fs=require('node:fs'),path=require('node:path'),{chromium,devices}=require('playwright'),assert=require('node:assert/strict')
const sha=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const read=f=>fs.readFileSync(path.resolve(__dirname,f),'utf8').replace(/\r/g,'').trim()
const next=read('visitor-minimal-r7-30.html')
const before=read(fs.existsSync(path.join(__dirname,'visitor-minimal-r6-base.html'))?'visitor-minimal-r6-base.html':'../20261229/visitor-clarity-r6.html')
assert.equal(sha(next),'7d2824b45a973482b7fbcc8b016c00b143345903b5cd1633f692a88bbe9724d6')
assert.equal(sha(before),'33ee71494700ae0d0730c1e3778f21852241c2810f95c274ccae2881556bda02')
assert(Buffer.byteLength(next)<15000)
const preview=process.argv.includes('--preview')
const site='https://www.salus.solutions',url=site+'/services'
const out=process.env.SALUS_CHECK_OUT
if(out)assert(/^[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const cases=[['directory',390],['directory',1366],['topic',390],['topic',1366],['close',390],['close',1366],['multiple',320],['select',412],['select',1366],['keyboard',1366],['all',390],['all',1366]]
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 let failures=0
 try{
 for(const [mode,w] of cases){
 const ctx=await b.newContext({...(w>=600?{}:w===412?devices['Pixel 7']:devices['iPhone 13']),viewport:{width:w,height:880},screen:{width:w,height:880},deviceScaleFactor:1,reducedMotion:'reduce',serviceWorkers:'block'})
 const p=await ctx.newPage(),r={mode,w,at:new Date().toISOString(),preview,hash:sha(next)}
 try{
 p.setDefaultTimeout(11000)
 if(preview)await p.route(url,async h=>{
  const response=await h.fetch({maxRedirects:0}),s=(await response.text()).replace(/\r/g,'')
  if(s.split(before).length!==2)return h.fulfill({response})
  return h.fulfill({response,body:s.replace(before,()=>next)})
 })
 await p.addInitScript(()=>{
 const evidence=window.directoryLog=[]
 let last,state=''
 const inspect=()=>{
  const root=document.querySelector('#ss31,#salus-public-site')?.shadowRoot
  const d=root?.querySelector('.ssPick')
  const visible=d&&d.querySelector('summary')?.textContent.startsWith('Browse all')
  const stateNow=visible?[...root.querySelectorAll('.needs29 details,.ssPick')].map(el=>el.open?'1':'0').join(''):''
  if(last!==d||stateNow!==state){evidence.push([Math.round(performance.now()),d!==last,stateNow]);last=d;state=stateNow}
  if(performance.now()<11000)requestAnimationFrame(inspect)
 }
 requestAnimationFrame(inspect)
 })
 const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:35000});r.status=res.status()
 if([429,503].includes(r.status)){failures++;break}
 assert.equal(r.status,200)
 const source=(await res.text()).replace(/\r/g,'')
 assert.equal(source.split(next).length,2,'Different revision')
 const topic=p.locator('.needs29 details>summary:visible').first(),pick=p.locator('.ssPick>summary:visible').filter({hasText:'Browse all 25 services by name'}),combo=p.getByRole('combobox',{name:'Choose a service'})
 await pick.waitFor()
 const flip=async el=>{if(mode==='keyboard')await el.press('Enter');else if(w<600)await el.tap();else await el.click()}
 const state=async()=>await p.locator('.needs29 details,.ssPick').evaluateAll(xs=>xs.map(el=>el.open?'1':'0').join(''))
 r.initial=await state()
 assert.equal(r.initial,'000000')
 if(mode==='select'){
  await combo.selectOption({value:'/services/incident-response'})
  r.selection=await combo.inputValue()
 }else{
  if(mode==='topic'||mode==='multiple')await flip(topic)
  if(mode!=='topic')await flip(pick)
  if(mode==='close')await flip(pick)
 }
 r.request=await state();r.when=await p.evaluate(()=>Math.round(performance.now()))
 await p.waitForTimeout(4500)
 r.final=await state();r.events=await p.evaluate(()=>window.directoryLog)
 const expected=({topic:'100000',close:'000000',select:'000000',multiple:'100001'})[mode]||'000001'
 assert.equal(r.request,expected,'Initial choice')
 assert.equal(r.final,expected,'Choice lost during load')
 if(mode==='select'){
  r.later=await combo.inputValue()
  assert.equal(r.selection,'/services/incident-response');assert.equal(r.selection,r.later,'Named service selection was lost')
 }
 if(mode==='all'){
  for(const toggle of await p.locator('.needs29 details>summary:visible').all())await flip(toggle)
  assert.equal(await state(),'111111')
  const list=p.locator('.ssPick nav a:visible')
  assert.equal(await list.count(),25)
  const sorted=await list.evaluateAll(xs=>[...new Set(xs.map(a=>a.pathname))])
  assert.equal(sorted.length,25)
  assert(sorted.every(s=>/^\/services\/[a-z.-]+$/.test(s)))
  for(const toggle of await p.locator('.needs29 details>summary:visible,.ssPick>summary:visible').all())await flip(toggle)
  assert.equal(await state(),'000000')
 }
 if(mode==='directory'||mode==='keyboard'){
  const dest=p.locator('.ssPick nav a[href="/services/incident-response"]:visible')
  await flip(dest);await p.waitForURL(site+'/services/incident-response',{waitUntil:'domcontentloaded'})
  await p.locator('#ssRoute a[data-hire]:visible').waitFor()
  r.destination=true
 }
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 r.ok=true
 }catch(e){r.err=e.message.split('\n')[0].slice(0,100);failures++;console.log(mode,w,r.err)}
 finally{if(out)fs.appendFileSync(out,JSON.stringify(r)+'\n');await ctx.close()}
 if(preview&&failures>=3)break
 }
 }finally{await b.close()}
 console.log('Failed checks',failures)
 if(failures)process.exitCode=1
})().catch(e=>{console.log(e.name,e.message.slice(0,115));process.exitCode=1})