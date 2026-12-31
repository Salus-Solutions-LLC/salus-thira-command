'use strict'
// Public checks only. This visit never signs in, enters personal data, submits a form or starts checkout.
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),vm=require('node:vm')
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const read=rel=>fs.readFileSync(__dirname+'/'+rel,'utf8').replace(/\r/g,'').trim()
const before=read('advisor-service-links-r6.html'),candidate=read('advisor-service-links-r7.html')
const services=JSON.parse(read('../20261230/ready-to-hire-by-service-r6.html').match(/const services=(\{[^\n]+\})/)[1])
const paths=Object.keys(services)
const guard=read('contact-ready-r3.html')
assert.equal(hash(guard),'14c640e31fb4361b9acf1978f12c5e989d83eee61399d4503dd06c0c0bce0c68')
const names=['armed-security','emergency-planning','intel-and-counter-intel','public-health-threat','security-assessments','weather']
assert.equal(hash(before),'eb8d608569ebd2e616a84bd25cd05e8a9cd5651b13e2c20fdbe9d50a208feeb9')
assert.equal(hash(candidate),'f5b79766bb2cc76a659255637dd2aec807865dab00caae736ec9d08684d49b04')
assert.equal(paths.length,25)
assert(paths.every(p=>/^\/services\/[a-z.-]+$/.test(p)))
assert(Buffer.byteLength(candidate)<=15000)
assert(!/XMLHttpRequest|fetch\(|localStorage|sessionStorage|document\.cookie|\.submit\(|\.requestSubmit\(/.test(candidate))
// Changes are confined to starting observation and handling late replacement.
const updated=before.replace('oldPriority,host,scheduled','oldPriority,host=null,scheduled')
 .replace('obs.observe(document.body,options)','obs.observe(document,options)')
 .replace('if(document.body)schedule()', "if(route().startsWith('/services/'))for(const t of [500,1250,2500,4000,6500])setTimeout(schedule,t)\nif(document.body)schedule()")
 .replace(/\bscheduled\b/g,'busy').replace(/\bschedule\b/g,'run').replace(/^ (?= +)/gm,'')
assert.equal(hash(updated),hash(candidate))
new vm.Script(candidate.slice(8,-9))
const mode=process.argv[2]||'source'
if(mode==='source'){console.log('Service controls and layout sources checked');process.exit(0)}
const {chromium,devices}=require('playwright')
const out=process.argv[3]
// Reproduce a header arriving after the first frame and twice-replaced page content.
// Both source versions run in an empty local page. Fulfill or block every request.
if(mode==='fixture'){
assert(/^fixture-refresh-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const site='https://www.salus.solutions',slug='/services/mass-care'
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{
 for(const w of [390,1366])for(const rev of [6,7]){
 const ctx=await b.newContext({viewport:{width:w,height:844},serviceWorkers:'block'})
 const p=await ctx.newPage()
 const s=rev===7?candidate:before
 const errors=[];p.on('pageerror',e=>errors.push(e.name))
 await p.route('**/*',r=>r.request().url()===site+slug?r.fulfill({status:200,contentType:'text/html',body:'<!doctype html><title>Local test</title><body><main></main></body>'}):r.abort())
 await p.goto(site+slug)
 await p.addScriptTag({content:s.slice(8,-9)})
 const result=await p.evaluate(async()=>{
 const tick=()=>new Promise(r=>requestAnimationFrame(r))
 const idle=async()=>{for(let i=0;i<4;i++)await tick()}
 const mk=()=>{const host=document.createElement('section');host.id='ss31'
 const sh=host.attachShadow({mode:'open'});document.body.prepend(host);return sh}
 const set=(sh,path='mass-care')=>sh.innerHTML='<nav id="ssRoute"><a data-hire aria-label="Ready to hire Salus for Mass Care" href="/contact#hire='+path+'">Ready to hire</a></nav>'
 const fresh=()=>document.querySelector('main').innerHTML='<a data-anchor="SCROLL_TO_BOTTOM" href="/services/mass-care"><span>Take the Next Step &gt;</span></a>'
 const sample=()=>Array.from(document.querySelectorAll('main a')).map(a=>[a.getAttribute('data-anchor'),a.pathname+a.hash,a.textContent]).flat()
 await idle()
 const root=mk();fresh();set(root);await idle()
 const first=sample()
 fresh();await idle();const second=sample()
 root.host.remove()
 const next=mk();set(next,'another-service');fresh();await idle()
 const wrong=sample()
 set(next);await idle();const resumed=sample()
 document.querySelector('main').replaceWith(document.createElement('main'));fresh();await idle()
 const later=sample()
 return {first,second,wrong,resumed,later}
 })
 const fresh=[null,'/contact#hire=mass-care','Ready to hire']
 const native=['SCROLL_TO_BOTTOM',slug,'Take the Next Step >']
 assert.deepEqual(result.wrong,native)
 const repaired=['first','second','resumed','later'].map(k=>JSON.stringify(result[k])===JSON.stringify(fresh))
 assert.deepEqual(errors,[])
 if(rev===7)assert(repaired.every(Boolean))
 if(rev===6)assert(!repaired.some(Boolean))
 fs.appendFileSync(out,JSON.stringify({w,rev,errors,repaired,wrongServiceBlocked:true})+'\n')
 console.log(w,rev,repaired)
 await ctx.close()
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
}else{
assert(['preview','live'].includes(mode)&&/^recheck-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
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
 r.submits=0
 p.on('console',msg=>{if(msg.text()==='blocked-test-form')r.submits++})
 await ctx.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();console.warn('blocked-test-form')},true))
 const destination=site+'/contact#hire='+path.slice(10)
 const selector='main a[href$="/contact#hire='+path.slice(10)+'"]:visible'
 try{
  await p.route('**/*',async route=>{
   const q=route.request()
   if(q.isNavigationRequest()&&q.frame()===p.mainFrame()){
    const url=new URL(q.url())
    if(q.method()!=='GET'||url.origin!==site||url.search||![path,'/contact'].includes(url.pathname)){r.blocked=true;return route.abort()}
    if(mode==='preview'&&url.pathname===path){
     const response=await route.fetch({maxRedirects:0,timeout:30000})
     let body=(await response.text()).replace(/\r/g,'')
     if(body.split(before).length===2){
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
  assert.deepEqual(r.source,[0,1])
  const top=p.locator('#ssRoute a[data-hire]:visible').first()
  await top.waitFor()
  await p.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight))
  const back=p.locator('main a:visible').filter({hasText:/Back to Services/})
  await back.first().waitFor()
  // Check several points in the page's life. Keep transient readings in the results.
  r.samples=[]
  for(const delay of [300,800,1400,2400,800]){
   await p.waitForTimeout(delay)
   const metrics=await p.evaluate(x=>{
    const root=(document.querySelector('#salus-public-site')||document.querySelector('#ss31'))?.shadowRoot
    const visible=e=>!!e.offsetWidth&&e.getBoundingClientRect().height>0
    const old=Array.from(document.querySelectorAll('main a[data-anchor=SCROLL_TO_BOTTOM]')).filter(visible)
    const lower=Array.from(document.querySelectorAll('main a')).filter(a=>visible(a)&&a.href===x)
    const upper=root?.querySelector('#ssRoute a[data-hire]')
    return [Math.round(performance.now()),!!upper&&visible(upper)&&upper.href===x,lower.length,old.length]
   },destination)
   r.samples.push(metrics)
  }
  for(const sample of r.samples.slice(-2))assert.deepEqual(sample.slice(1),[true,1,0],'late link replacement')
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