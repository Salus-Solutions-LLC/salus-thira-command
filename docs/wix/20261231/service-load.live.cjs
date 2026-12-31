'use strict'
// Public checks only. This visit never signs in, enters personal data, submits a form or starts checkout.
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),vm=require('node:vm')
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const read=rel=>fs.readFileSync(__dirname+'/'+rel,'utf8').replace(/\r/g,'').trim()
const before=read('../20261229/published/service-industry-and-subpage-navigation-r7.html'),candidate=read('service-industry-navigation-r8.html')
const services=JSON.parse(read('../20261230/ready-to-hire-by-service-r6.html').match(/const services=(\{[^\n]+\})/)[1])
const paths=Object.keys(services)
const guard=read('contact-ready-r3.html')
assert.equal(hash(guard),'14c640e31fb4361b9acf1978f12c5e989d83eee61399d4503dd06c0c0bce0c68')
const names=['armed-security','emergency-planning','intel-and-counter-intel','public-health-threat','security-assessments','weather']
assert.equal(hash(before),'5c50994e4a43e0f99512a7a2d716fad2690b0af7c82750cb839c7b01dbd0430f')
assert.equal(hash(candidate),'93a1415be65e2ec3eb4d39a38f49d054fdfaaa3d2533dc5989416051069dcc38')
assert.equal(paths.length,25)
assert(paths.every(p=>/^\/services\/[a-z.-]+$/.test(p)))
assert(Buffer.byteLength(candidate)<=15000)
assert(!/XMLHttpRequest|fetch\(|localStorage|sessionStorage|document\.cookie|\.submit\(|\.requestSubmit\(/.test(candidate))
const revised=before.replace("const to=new MutationObserver(pageTitle)","const to=new MutationObserver(()=>{pageTitle();if(location.pathname.startsWith('/services/'))sync()})")
 .replace('text-decoration:underline;text-underline-offset:4px','text-decoration:none')
 .replace('.ssTrack a:hover{text-decoration:underline}', '.ssTrack a:hover{color:#96390f}')
 .replace("let st=el(w,'style'","el(w,'style'")
 .replace("let host=D.querySelector('#salus-public-site')||D.querySelector('#ss31'),root=host?.shadowRoot,w=root?.querySelector('#wix')","let w=(D.querySelector('#salus-public-site')||D.querySelector('#ss31'))?.shadowRoot?.querySelector('#wix')")
 .replace(/^\s+/gm,'')
assert.equal(hash(revised),hash(candidate))
new vm.Script(candidate.slice(8,-9))
const priorHeader=read('../20261230/service-heading-r11.html'),newHeader=read('service-heading-r12.html')
assert.equal(hash(priorHeader),'510e8c3727d08e1417e82ccbc57be17494b27f33b985aa2cd01113cefff339d9')
const updateHeader=s=>s.replace('function render(){','let shell\nconst change=new MutationObserver(sync)\nfunction render(){').replace("let w=document.querySelector('#ss31')?.shadowRoot?.querySelector('#wix'),tag=w?.querySelector('#ssRoute')\nif(!w)return\nif(!w.dataset.directoryObserved){w.dataset.directoryObserved='1';new MutationObserver(sync).observe(w,{childList:true,subtree:true})}\n","let root=document.querySelector('#ss31')?.shadowRoot\nif(root!==shell){change.disconnect();shell=root;if(root)change.observe(root,{childList:true,subtree:true})}\nlet w=root?.querySelector('#wix'),tag=w?.querySelector('#ssRoute')\n").replaceAll('text-decoration:underline','text-decoration:none').replace(';text-underline-offset:4px','').replace(/^ +/gm,'')
assert.equal(hash(newHeader),'64de266c550d89f4fff7812f4fa8d8db82c38e419d0662c4f2defb4fa7b5457e')
assert.equal(hash(updateHeader(priorHeader)),hash(newHeader))
assert(Buffer.byteLength(newHeader)<=15000)
new vm.Script(newHeader.slice(8,-9))
const mode=process.argv[2]||'source'
if(mode==='source'){console.log('Service navigation changes checked');process.exit(0)}
const {chromium,devices}=require('playwright')
const out=process.argv[3]
const versions=[[before,candidate],[priorHeader,newHeader],[read('../20261229/published/accessible-control-names-and-headings-r17.html'),read('accessible-headings-r18.html')],[read('../20261230/site-footer-r6.html'),read('site-footer-r7.html')],[read('advisor-service-links-r7.html'),read('advisor-service-links-r8.html')],[read('../20261230/ready-to-hire-by-service-r6.html'),read('ready-to-hire-by-service-r7.html')]]
for(const [,source] of versions){assert(Buffer.byteLength(source)<=15000);new vm.Script(source.slice(8,-9))}
if(mode==='fixture'){
 assert(/^service-delay-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
 const address='https://www.salus.solutions/services/mass-care'

 const actions=read('ready-to-hire-by-service-r7.html')
 const lower=read('advisor-service-links-r8.html')
 ;(async()=>{
  const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
  try{for(const w of [390,1366])for(const rev of [7,8]){
   const c=await b.newContext({viewport:{width:w,height:810},serviceWorkers:'block'})
   const p=await c.newPage(),r={w,rev,errors:[],frames:[]}
   p.on('pageerror',e=>r.errors.push(e.name))
   await p.route('**/*',h=>h.request().url()===address&&h.request().method()==='GET'?h.fulfill({contentType:'text/html',body:'<!doctype html><div id="ss31"></div><main><a data-anchor="SCROLL_TO_BOTTOM" href="/services/mass-care"><span>Take the Next Step ></span></a></main>'}):h.abort())
   await p.goto(address)
   await p.evaluate(()=>{document.querySelector('#ss31').attachShadow({mode:'open'}).innerHTML='<div id="wix"></div>'})
   for(const code of [rev===7?before:candidate,rev===7?priorHeader:newHeader,actions,lower])await p.addScriptTag({content:code.slice(8,-9)})
   await p.waitForTimeout(350)
   for(const turn of [1,2]){
    if(turn===2){
     await p.evaluate(()=>{document.querySelector('#ss31').shadowRoot.innerHTML='<div id="wix"></div>'})
     // Re-render the lower call to action before the service header returns.
     if(rev===8){
      await p.evaluate(()=>{document.querySelector('main').innerHTML='<a data-anchor="SCROLL_TO_BOTTOM" href="/services/mass-care"><span>Take the Next Step ></span></a>'})
      await p.waitForTimeout(90)
      r.during=await p.locator('main a[href$="/contact#hire-mass-care"]').count()
      assert.equal(r.during,1)
     }
     await p.waitForTimeout(200)
    }
    // Delayed content arrives inside the existing site header, without a body change.
    await p.evaluate(()=>{document.querySelector('#ss31').shadowRoot.querySelector('#wix').innerHTML='<section id="ssRoute"><h2>Shift</h2><p>Exercise</p><details><summary>Test</summary><p>Check</p><a href="/contact">Contact</a></details></section>'})
    await p.waitForTimeout(610)
    r.frames.push(await p.evaluate(()=>{
     const root=document.querySelector('#ss31').shadowRoot
     return [root.querySelector('#wix').dataset.flow||'',root.querySelectorAll('#ssRoute a[data-hire][href="/contact#hire-mass-care"]').length,document.querySelectorAll('main a[href$="/contact#hire-mass-care"]').length]
    }))
   }
   if(rev===8){
    await p.evaluate(()=>{
     document.querySelector('#ss31').shadowRoot.replaceChildren()
     history.replaceState(null,'','/services/airport-ops')
     document.querySelector('main').innerHTML='<a data-anchor="SCROLL_TO_BOTTOM" href="/services/airport-ops"><span>Take the Next Step ></span></a>'
    })
    await p.waitForTimeout(120)
    r.other=await p.locator('main a[href$="/contact#hire-mass-care"]').count()
    assert.equal(r.other,0)
   }
   fs.appendFileSync(out,JSON.stringify(r)+'\n')
   assert.equal(r.errors.length,0)
   if(rev===7)assert(r.frames.some(frame=>!frame[1]),'Old navigation should miss a deferred summary')
   else for(const frame of r.frames)assert.deepEqual(frame,['services/mass-care',1,1])
   await c.close()
  }}finally{await b.close()}
 })().catch(e=>{console.error(e.message);process.exitCode=1})
}else{
assert(['preview','live'].includes(mode)&&/^service-check-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const requested=process.argv.slice(4),site='https://www.salus.solutions'
const jobs=paths.flatMap(path=>[390,1366].map(w=>({path,w}))).filter(r=>!requested.length||requested.includes(r.path.slice(10)+'@'+r.w))
assert(jobs.length>0)
const results=[]
async function check(browser,r){
 const {path,w}=r,phone=w===390,viewport={width:w,height:phone?844:850}
 const ctx=await browser.newContext({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 const p=await ctx.newPage()
 p.setDefaultTimeout(16000)
 r.at=new Date().toISOString()
 r.mode=mode
 r.submits=0;r.errors=[]
 p.on('pageerror',e=>{if(r.errors.length<4)r.errors.push(e.name)})
 p.on('console',msg=>{if(msg.text()==='blocked-test-form')r.submits++})
 await ctx.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();console.warn('blocked-test-form')},true))
 const suffix='/contact#hire-'+path.slice(10).replace('.','')
 const destination=site+suffix
 const selector='main a[href$="'+suffix+'"]:visible'
 try{
  await p.route('**/*',async route=>{
   const q=route.request()
   if(q.isNavigationRequest()&&q.frame()===p.mainFrame()){
    const url=new URL(q.url())
    if(q.method()!=='GET'||url.origin!==site||url.search||![path,'/contact'].includes(url.pathname)){r.blocked=true;return route.abort()}
    if(mode==='preview'){
     const response=await route.fetch({maxRedirects:0,timeout:30000})
     let body=(await response.text()).replace(/\r/g,'')
     for(const [before,candidate] of versions)if(body.split(before).length===2){
      body=body.replace(before,()=>candidate)
      const quote=s=>JSON.stringify(s).slice(1,-1)
      for(const esc of [quote,s=>quote(s).replaceAll('</','<\\/'),s=>quote(s).replaceAll('</script>','<\\/script>'),s=>quote(s).replaceAll('/','\\/')])if(body.includes(esc(before)))body=body.replaceAll(esc(before),()=>esc(candidate))
     }
     return route.fulfill({response,body})
    }
   }
   return route.continue()
  })
  const res=await p.goto(site+path,{waitUntil:'domcontentloaded',timeout:38000})
  r.status=res.status()
  if([429,503].includes(r.status))jobs.length=0
  assert.equal(r.status,200)
  const raw=(await res.text()).replace(/\r/g,'')
  r.source=[raw.split(before).length-1,raw.split(candidate).length-1]
  r.current=versions.map(([,x])=>raw.split(x).length-1)
  assert.deepEqual(r.source,[0,1]);assert.deepEqual(r.current,[1,1,1,1,1,1])
  const top=p.locator('#ssRoute a[data-hire]:visible').first()
  await top.waitFor()
  await p.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight))
  const back=p.locator('main a:visible').filter({hasText:/Back to Services/})
  await back.first().waitFor()
  // Check several points in the page's life. Keep transient readings in the results.
  r.samples=[]
  for(const delay of [300,800,1400,2400,800,400,650,850]){
   if(r.samples.length===5){
    // Wix virtualizes the native body. Verify it on returning to its actual position.
    await p.evaluate(()=>document.querySelector('main').scrollIntoView({block:'center',behavior:'instant'}))
   }
   await p.waitForTimeout(delay)
   const metrics=await p.evaluate(x=>{
    const root=(document.querySelector('#salus-public-site')||document.querySelector('#ss31'))?.shadowRoot
    const visible=e=>!!e.offsetWidth&&e.getBoundingClientRect().height>0
    const old=Array.from(document.querySelectorAll('main a[data-anchor=SCROLL_TO_BOTTOM]')).filter(visible)
    const lower=Array.from(document.querySelectorAll('main a')).filter(a=>visible(a)&&a.href===x)
    const upper=root?.querySelector('#ssRoute a[data-hire]')
    return [Math.round(performance.now()),!!upper&&visible(upper)&&upper.href===x,lower.length,old.length,!!document.querySelector('main #comp-lekld1t6:empty'),(document.querySelector('main')?.innerText||'').length]
   },destination)
   r.samples.push(metrics)
  }
  for(const m of r.samples.slice(3)){
   assert(m[1]&&m[3]===0,'service action remained correctly scoped')
   if(m[4]&&m[5]===0)assert.equal(m[2],0)
   else assert.equal(m[2],1,'Service inquiry under the details')
  }
  assert(r.samples.slice(-2).every(m=>!m[4]&&m[5]>220&&m[2]===1),'Native details and service link available on return')
  const last=p.locator(selector)
  r.remaining=await p.locator('main a[data-anchor=SCROLL_TO_BOTTOM]:visible').count()
  r.lower=await last.count()
  const text=await p.locator('main:visible').first().innerText()
  r.old=/\bSalus THIRA\b/.test(text)
  r.new=text.includes('SalTHIRA™')
  r.meta=await p.evaluate(()=>({heading:!!document.title,canonical:document.querySelector('link[rel=canonical]')?.href===location.origin+location.pathname,description:!!document.querySelector('meta[name=description]')?.content}))
  assert.equal(r.remaining,0,'footer shortcut')
  assert.equal(r.lower,1,'lower link')
  assert.equal(r.old,false,'older label')
  if(names.includes(path.slice(10)))assert.equal(r.new,true,'current name')
  assert.equal(await back.count(),1)
  assert.equal(await back.first().evaluate(a=>a.href),site+'/services')
  assert.equal(await p.locator('#ssRoute a:visible').filter({hasText:/Talk to Salus/}).first().evaluate(e=>e.href),site+'/contact')
  const info=async a=>a.evaluate(e=>{
    const box=e.getBoundingClientRect(),s=e.querySelector('span')||e
    const line=document.createRange();line.selectNodeContents(s);const ink=line.getBoundingClientRect()
    return {center:Math.round((ink.left+ink.right-box.left-box.right)/2),name:e.textContent.trim(),label:e.getAttribute('aria-label'),href:e.href,width:Math.floor(box.width),height:Math.floor(box.height),fits:box.left>=-1&&box.right<=innerWidth+1&&s.scrollWidth<=box.width+1,underline:[e,s].some(n=>getComputedStyle(n).textDecorationLine.includes('underline')),overflow:document.documentElement.scrollWidth-innerWidth}
  })
  r.top=await info(top);r.bottom=await info(last)
  for(const link of [r.top,r.bottom]){
   assert.equal(link.href,destination)
   assert.equal(link.name,'Ready to hire')
   assert.equal(link.label,'Ready to hire Salus for '+services[path])
   assert(link.width>=44&&link.height>=44&&link.fits&&!link.underline&&link.overflow<=1,'size, bounds or link style')
  }
  assert(r.bottom.width>=132&&r.bottom.width<=138&&Math.abs(r.bottom.center)<=3,'centered compact lower button')
  await last.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}))
  await p.waitForTimeout(300)
  if(process.env.SALUS_PUBLIC_SCREENSHOTS==='1'&&['/services/security-assessments','/services/business-continuity'].includes(path)){
   await p.screenshot({path:out.replace('.ndjson','')+'-'+path.slice(10)+'-'+w+'.png'})
  }
  if(phone)await last.tap()
  else{await last.focus();assert(await last.evaluate(e=>e.matches(':focus')));await last.press('Enter')}
  r.phase='destination'
  await p.waitForURL(destination,{waitUntil:'domcontentloaded',timeout:27000})
  const expected='Request: '+services[path]
  await p.waitForFunction(x=>!document.querySelector('#salusPreparingContact')&&document.querySelector('#input_comp-lf15xkzq1')?.value===x,expected,{timeout:25000})
  await p.waitForTimeout(850)
  const controls=await p.locator('form#comp-lf15xkyv1 :is(input,textarea):visible').evaluateAll((xs,x)=>({length:xs.length,empty:xs.filter(e=>!e.value).length,match:xs.filter(e=>e.value===x).length}),expected)
  r.contact=await p.evaluate(code=>[...document.scripts].filter(s=>s.textContent.trim()===code.slice(8,-9).trim()).length,guard)
  assert.equal(r.contact,1,'current contact revision')
  r.guard=await p.evaluate(v=>v.map(f=>[...document.scripts].filter(s=>s.textContent.trim()===f.slice(8,-9).trim()).length),versions.slice(-2).map(v=>v[1]))
  assert.deepEqual(r.guard,[1,1],'current service and contact components')
  r.form=controls
  assert.deepEqual(controls,{length:5,empty:4,match:1})
  assert.equal(p.url(),destination)
  if(['/services/security-assessments','/services/business-continuity'].includes(path)){
   r.phase='return'
   await p.goBack({waitUntil:'domcontentloaded',timeout:33000})
   await last.first().waitFor()
   await p.waitForTimeout(2600)
   assert.equal(p.url(),site+path)
   r.returned=await p.locator('main a[data-anchor=SCROLL_TO_BOTTOM]:visible').count()===0&&await last.count()===1&&await top.evaluate(e=>e.href)===destination
   assert(r.returned)
  }
  assert.equal(r.submits,0)
  assert.equal(r.errors.length,0,'Browser error')
  assert(!r.blocked)
  r.ok=true
 }catch(e){r.ok=false;r.error=e.name+' '+e.message.split('\n')[0].slice(0,115);r.line=e.stack.match(/\.cjs:(\d+):/)?.[1]}
 finally{r.end=new Date().toISOString();results.push(r);fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(path,w,r.ok,r.error||'');await ctx.close()}
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{const worker=async()=>{while(jobs.length&&results.filter(r=>!r.ok).length<4)await check(b,jobs.shift())}
 await Promise.all([worker(),worker()])}finally{await b.close()}
 if(results.some(r=>!r.ok))process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})
}