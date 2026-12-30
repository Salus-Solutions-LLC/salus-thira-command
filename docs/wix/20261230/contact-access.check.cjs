// Test the existing Wix contact shortcuts through a deferred section load.
// Modes: local, preview, live. No form submission, message, sign-in or order.
const {chromium,devices}=require('playwright')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8').replace(/\r/g,'').trim()
const exists=n=>fs.existsSync(path.join(__dirname,n))
const legacy=read(exists('member-link-recovery-r2.html')?'member-link-recovery-r2.html':'../20261229/published/member-link-recovery-r2.html')
const prior=exists('member-link-recovery-r3e.html')?read('member-link-recovery-r3e.html'):legacy+'\n'+read('contact-service-r3.html')
const contact=read(exists('contact-service-r4a.html')?'contact-service-r4a.html':'contact-service-r4.html')
const next=legacy+'\n'+contact
const oldPosition=read(exists('hire-current30.html')?'hire-current30.html':'../20261229/published/ready-to-hire-by-service-r5.html')
const position=read(exists('ready-to-hire-by-service-r6b.html')?'ready-to-hire-by-service-r6b.html':'ready-to-hire-by-service-r6.html')
const digest=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
const mode=process.argv[2]||'local',dest=process.env.SALUS_CHECK_OUT
assert(['local','preview','live'].includes(mode))
if(dest)assert(/^[a-z0-9-]+\.ndjson$/.test(dest)&&!fs.existsSync(dest))
assert.equal(digest(next),'e9bb1504b29d3df94fbca940360f48eaaabebeed92bbdf4bc504c9e63f3dd6a6')
assert.equal(digest(prior),'090ed42a4514362e7bef4ad3b8acb79995db3566b87063a4403f33f72575ac34')
assert(Buffer.byteLength(next)<15000&&Buffer.byteLength(position)<15000)
assert.equal(digest(oldPosition),'3de386c1f8005d9c9d1fba4a236fc51c914210f2e21d78017d3e93454e3a96e6')
assert.equal(digest(position),'f54c98e2723e9a3be5d7d297e35d232618200a32af043248f5cbdd5b7bc5babf')
const services=JSON.parse(contact.match(/^const services=(\{.+\})$/m)[1])
assert.equal(Object.keys(services).length,25)
const site='https://www.salus.solutions/contact'
const fixture='<!doctype html><html lang="en"><head><meta charset="utf-8"></head><body><div id="ss31"><template shadowrootmode="open"><div id="wix"><div class="intro" id="ssRoute"><p class="lead">Tell us what you need.</p><div class="actions"><a href="tel:+18884966668">Call +1-888-496-6668</a></div></div></template></div><main><div id="comp-mtj80md1"><h1>Contact</h1></div><div id="comp-ldnqgb95"></div><form id="comp-lf15xkyv1"><span id="comp-lf15xkyy">Send us a message.</span><div id="comp-my94rn1h"><input aria-label="Name"></div><input id="input_comp-lf15xkzq1" aria-label="Subject"><textarea aria-label="Message"></textarea></form></main>'
const native='<section id="comp-ldnqgb95"><div id="comp-it00ssvs"><a href="/contact" data-anchor="message">Send Us a Message</a></div><a href="tel:+1-888-496-6668">Call Salus</a><a href="mailto:Contact@Salus.Solutions">Email</a><div id="comp-mtqwoh7w"><a href="/">Groups &gt;</a></div></section>'
async function local(p,rec){
 let code=prior
 await p.route('**/*',rt=>rt.request().url().split('#')[0]===site?rt.fulfill({contentType:'text/html',body:fixture+code+'</body></html>'}):rt.abort())
 await p.goto(site)
 await p.waitForTimeout(260)
 assert.equal(await p.locator('#askSalus').count(),0,'old regression not reproduced')
 code=next+'\n'+position
 await p.reload()
 const first=p.locator('#askSalus button'),field=p.getByRole('textbox',{name:'Subject',exact:true})
 await first.waitFor()
 await field.fill('Offline placeholder')
 await first.focus()
 const original=await first.elementHandle()
 assert.equal(await p.locator('div#comp-ldnqgb95[data-salus-replaced]').count(),0)
 await p.evaluate(s=>document.getElementById('comp-ldnqgb95').outerHTML=s,native)
 await p.locator('section#comp-ldnqgb95[data-salus-replaced]').waitFor({state:'attached'})
 assert(await original.evaluate(e=>e.isConnected&&e===e.getRootNode().activeElement))
 assert.equal(await field.inputValue(),'Offline placeholder')
 await p.keyboard.press('Enter')
 assert(await p.locator('form #comp-my94rn1h input').evaluate(e=>e===document.activeElement))
 for(const [name,label]of Object.entries(services)){
  await p.evaluate(s=>location.hash='hire='+s,name.slice(10))
  await p.waitForFunction(v=>document.querySelector('#ss31').shadowRoot.querySelector('#askSalus h1')?.innerText===v,'Request '+label)
  assert.equal(await field.inputValue(),'Offline placeholder')
  assert.equal(await p.locator('#askSalus a').count(),3)
  rec.cases++
 }
 await p.evaluate(()=>location.hash='hire=not-a-service')
 await p.waitForFunction(()=>document.querySelector('#ss31').shadowRoot.querySelector('#askSalus h1')?.innerText==='Talk to Salus')
 for(const alt of [native.replace('Contact@Salus.Solutions','example@example.org'),native.replace('</section>','<input aria-label="New field"></section>'),native.replace('href="/"','href="/unexpected"')]){
  await p.evaluate(s=>document.getElementById('comp-ldnqgb95').outerHTML=s,alt)
  await p.locator('#askSalus').waitFor({state:'detached'})
  assert.equal(await p.locator('main h1:visible').count(),1)
  assert(await p.locator('main section').isVisible())
  await p.evaluate(s=>document.getElementById('comp-ldnqgb95').outerHTML=s,native)
  await first.waitFor()
 }
 await p.evaluate(()=>document.querySelector('#comp-mtj80md1 h1').textContent='Different page')
 await p.locator('#askSalus').waitFor({state:'detached'})
 assert(await p.locator('main h1').isVisible())
 assert.equal(await field.inputValue(),'Offline placeholder')
 rec.preserved=true
 // Isolated fictional form. Exercise the two components together after a delayed section.
 await p.evaluate(()=>location.hash='hire=incident-response')
 await p.reload()
 await p.waitForFunction(()=>document.getElementById('input_comp-lf15xkzq1')?.value==='Request: Incident Response')
 await field.fill('A local edit')
 await p.evaluate(s=>document.getElementById('comp-ldnqgb95').outerHTML=s,native)
 await p.waitForTimeout(930)
 assert(await field.evaluate(e=>e===document.activeElement))
 assert.equal(await field.inputValue(),'A local edit')
 // Ctrl+Home moves the caret inside a text input. Move to a button for page navigation.
 await first.focus()
 await p.keyboard.press('Control+Home')
 await p.waitForFunction(()=>scrollY===0)
 await p.waitForTimeout(1580)
 assert.equal(await field.inputValue(),'A local edit')
 assert.equal(await p.evaluate(()=>scrollY),0)
 assert.equal(await p.locator('#askSalus h1').innerText(),'Request Incident Response')
 rec.edited=true
}
async function check(p,rec){
 if(mode==='preview')await p.route(site,async route=>{
  const response=await route.fetch({maxRedirects:0})
  const src=(await response.text()).replace(/\r/g,'')
  let copy=src
  if(copy.split(prior).length===2)copy=copy.replace(prior,()=>next)
  if(copy.split(oldPosition).length===2)copy=copy.replace(oldPosition,()=>position)
  return route.fulfill({response,body:copy})
 })
 const url=site+(rec.slug?'#hire='+rec.slug:''),label=services['/services/'+rec.slug]
 const response=await p.goto(url,{waitUntil:'domcontentloaded',timeout:36000})
 rec.status=response.status()
 assert.equal(rec.status,200)
 assert.equal((await response.text()).replace(/\r/g,'').split(next).length,2,'Earlier revision')
 assert.equal((await response.text()).replace(/\r/g,'').split(position).length,2,'Earlier position')
 await p.waitForTimeout(7200)
 const c=p.locator('#askSalus')
 await c.waitFor({state:'visible'})
 const form=p.locator('form#comp-lf15xkyv1'),f=form.locator('input:visible,textarea:visible')
 const verify=async()=>{
  assert.equal(await c.locator('h1').innerText(),label?'Request '+label:'Talk to Salus')
  assert.equal(await p.locator('h1:visible').count(),1)
  assert.equal(await p.locator('#ssRoute:visible').count(),0)
  assert.equal(await c.locator('a').count(),3)
  assert.equal(await c.locator('a[href="tel:+18884966668"]').count(),1)
  assert.equal(await c.locator('a[href="mailto:Contact@Salus.Solutions"]').count(),1)
  assert.equal(await c.locator('a[href="/groups"]').count(),1)
  assert.equal(await f.count(),5)
  assert.equal(await form.locator('#input_comp-lf15xkzq1').inputValue(),label?'Request: '+label:'')
  assert.equal(await f.evaluateAll(es=>es.filter(e=>!!e.value).length),label?1:0)
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0)
 }
 await verify()
 rec.placeholder=await p.locator('main div#comp-ldnqgb95:empty').count()===1
 const same=await c.elementHandle()
 if(dest&&process.argv.includes('--visual'))await p.screenshot({path:dest.slice(0,-7)+'-'+rec.w+'-'+rec.h+'-'+(rec.slug||'general')+'-initial.jpg',quality:85})
 if(label){
  rec.start=await form.evaluate(el=>['#comp-lf15xkyy','#comp-my94rn1h input'].map(s=>{
   const e=el.querySelector(s),r=e.getBoundingClientRect()
   return [Math.round(r.top),Math.round(r.bottom),r.height>0&&r.top>=-0.5&&r.bottom<=innerHeight+0.5]
  }))
  rec.innerHeight=await p.evaluate(()=>innerHeight)
  if(rec.innerHeight<820)assert(Math.abs(rec.start[0][0]-24)<=2,'Form spacing')
  assert(rec.start.every(r=>r[2]),'The service name or first field is outside the opening view')
 }
 await p.keyboard.press('Control+Home')
 await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}))
 await p.waitForTimeout(1300)
 await verify()
 assert(await p.evaluate(()=>scrollY<2),'Unexpected scroll after navigation')
 assert(await same.evaluate(e=>e.isConnected))
 if(dest&&process.argv.includes('--visual'))await p.screenshot({path:dest.slice(0,-7)+'-'+rec.w+'-'+rec.h+'-'+(rec.slug||'general')+'-header.jpg',quality:85})
 const button=c.getByRole('button',{name:'Send a message',exact:true})
 await button.focus()
 await p.keyboard.press('Enter')
 await p.waitForFunction(()=>document.activeElement?.closest('#comp-my94rn1h'))
 await p.waitForTimeout(850)
 rec.focus=await p.evaluate(()=>{const i=document.activeElement,b=i.getBoundingClientRect();return !!i.closest('#comp-my94rn1h')&&b.top>=0&&b.bottom<=innerHeight})
 assert(rec.focus,'Name outside window')
 await verify()
 assert.equal(p.url(),url)
 rec.beforeAndAfter=true
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 try{
 const jobs=[[683,384,''],[683,384,'incident-response'],[1366,384,'incident-response'],[390,844,'incident-response'],[1366,768,''],[320,568,'large-event-ops'],[768,420,'transport-and-med-care'],[1366,768,'unknown-service'],[667,320,''],[844,390,'incident-response'],[390,812,'large-event-ops'],[1366,768,'incident-response'],[320,820,'large-event-ops'],[390,660,'training-and-exercise']]
 const requested=process.env.SALUS_CASES?JSON.parse(process.env.SALUS_CASES):jobs.map((_,i)=>i)
 assert(requested.every(i=>Number.isInteger(i)&&i>=0&&i<jobs.length))
 const queue=(mode==='local'?[0,3]:requested).slice()
 const run=async()=>{while(queue.length){
  const index=queue.shift(),[w,h,slug]=jobs[index],viewport={width:w,height:h}
  const ctx=await b.newContext({...(w<500?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
  const rec={index,w,h,slug,at:new Date().toISOString(),sha:digest(next),position:digest(position),mode,cases:0}
  try{
   await ctx.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.sentGuard=true},true))
   const p=await ctx.newPage()
   p.setDefaultTimeout(11000)
   if(mode==='local')await local(p,rec)
   else await check(p,rec)
   rec.submitted=await p.evaluate(()=>!!window.sentGuard)
   assert.equal(rec.submitted,false)
   rec.ok=true
  }catch(e){rec.error=e.message.split('\n')[0].slice(0,85);rec.line=e.stack?.match(/contact-access.check.cjs:(\d+)/)?.[1];process.exitCode=1}
  finally{await ctx.close()}
  console.log(JSON.stringify(rec))
  if(dest)fs.appendFileSync(dest,JSON.stringify(rec)+'\n')
  if([429,503].includes(rec.status))queue.length=0
 }}
 await Promise.all([run(),run()])
 }finally{await b.close()}
})().catch(e=>{console.log(e.name,e.message.slice(0,120));process.exitCode=1})