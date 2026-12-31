'use strict'
// Public contact loading and navigation checks. No form entry, account or submission.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8').replace(/\r/g,'')
const sha=s=>crypto.createHash('sha256').update(s).digest('hex')
const prior=read('contact-ready-r3.html')
const current=fs.readFileSync(path.join(__dirname,'contact-ready-r4.html'),'utf8').replace(/\r/g,'')
const hire=read('ready-to-hire-by-service-r7.html')
assert.equal(sha(prior),'14c640e31fb4361b9acf1978f12c5e989d83eee61399d4503dd06c0c0bce0c68')
assert.equal(sha(current),'179c2143229818713174cc208a3259a6c32f2a01398967dec26b867cde7bca26')
assert.equal(sha(hire),'93c542f1186bf3395ecc99f7c840269afbd045e5486ca5f4ee29fd4604b0f3c0')
const start=current.indexOf('  if (/^\\/contact'),end=current.indexOf('  const bundle =')
assert(start>0&&end>start&&Buffer.byteLength(current)<=15000)
assert.equal(current,prior.replace("setTimeout(finish,5000)","setTimeout(finish,10000)").replace("setTimeout(finish,12000)","setTimeout(finish,16000)"))
const change=current.slice(start,end)
assert(!/\.value\b|fetch\(|cookie|storage|XMLHttpRequest|postMessage|innerHTML|\.submit\(|FormData|\.focus\(|preventDefault/i.test(change))
assert(change.includes('pagehide')&&change.includes('disconnect()')&&change.includes('visibility:hidden')&&change.includes('status'))
new vm.Script(current.slice(8,-9))
const mode=process.argv[2]||'source'
if(mode==='source'){console.log('Contact display only, approved source and form behavior preserved.');process.exit(0)}
const {chromium,devices}=require('playwright')
const site='https://www.salus.solutions',out=process.argv[3],requested=process.argv.slice(4)
assert(['preview','live'].includes(mode)&&/^contact-ready-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const routes={plain:'/contact',hire:'/contact#hire=business-continuity',header:'/',home:'/',services:'/services',advisor:'/protection-advisor'}
const jobs=Object.keys(routes).flatMap(k=>(['plain','hire','header'].includes(k)?[390,1366,320,683,768]:[390,1366]).map(w=>({k,w,mode}))).filter(r=>!requested.length||requested.includes(r.k+'@'+r.w))
assert(jobs.length)
function watch(){
 const trace=window.contactTrace=[]
 const ids=new WeakMap()
 let n=0,prior=''
 document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.blockedSubmission=true},true)
 function inspect(){
  if(performance.now()>12000)return
  if(location.pathname==='/contact'){
   const form=document.querySelector('#comp-lf15xkyv1')
   const fields=[...form?.querySelectorAll('input,textarea')||[]].filter(x=>x.type!=='hidden'&&x.offsetHeight&&getComputedStyle(x).visibility==='visible')
   const visible=fields.find(x=>x.id==='input_comp-my94rn1h')||fields.find(x=>x.localName==='textarea')
   if(visible&&!ids.has(visible))ids.set(visible,++n)
   const pending=document.getElementById('salusPreparingContact')
   const msg=[...document.querySelectorAll('div[role=status]')].find(x=>x.offsetHeight>0&&x.textContent==='Loading the contact form…')
   let blocked=false
   if(msg){
    const b=msg.getBoundingClientRect()
    blocked=b.left<-1||b.right>innerWidth+1||Array.from(document.links).some(a=>{
     if(!a.offsetWidth||!['mailto:','tel:'].includes(a.protocol)||!a.checkVisibility({opacityProperty:true,visibilityProperty:true}))return false
     const c=a.getBoundingClientRect()
     return b.right>c.left&&c.right>b.left&&b.top<c.bottom&&c.top<b.bottom
    })
   }
   const data=[!!pending,!!msg,!!form,ids.get(visible)||0,fields.length,blocked]
   if(data.join()!==prior&&trace.length<55){prior=data.join();trace.push([Math.floor(performance.now()),...data])}
  }
  requestAnimationFrame(inspect)
 }
 requestAnimationFrame(inspect)
}
async function visit(browser,r){
 const {k,w}=r,phone=w<=390
 const viewport={width:w,height:w===320?675:w===683?384:w===1366?768:854}
 const ctx=await browser.newContext({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,reducedMotion:'reduce',serviceWorkers:'block',acceptDownloads:false})
 const p=await ctx.newPage()
 let dest=p
 try{
  r.at=new Date().toISOString()
  await ctx.addInitScript(watch)
  const cd=await ctx.newCDPSession(p)
  await cd.send('Network.enable')
  await cd.send('Network.emulateNetworkConditions',{offline:false,latency:140,downloadThroughput:450000,uploadThroughput:125000})
  if(mode==='preview')await ctx.route(url=>url.origin===site&&['/','/contact','/services','/protection-advisor'].includes(url.pathname)&&!url.search,async route=>{
    if(!route.request().isNavigationRequest()||route.request().method()!=='GET')return route.continue()
    const response=await route.fetch({maxRedirects:0})
    let body=(await response.text()).replace(/\r/g,'')
    if(body.split(prior).length===2){
     const q=s=>JSON.stringify(s).slice(1,-1)
     body=body.replace(prior,()=>current)
     for(const encode of [q,s=>q(s).replaceAll('</','<\\/'),s=>q(s).replaceAll('/','\\/')])body=body.replaceAll(encode(prior),()=>encode(current))
    }
    await route.fulfill({response,body})
  })
  const versions=async res=>{
   const text=(await res.text()).replace(/\r/g,'')
   return [prior,current,hire].map(src=>text.split(src).length-1)
  }
  const res=await p.goto(site+routes[k],{waitUntil:'domcontentloaded',timeout:39500})
  r.status=res.status()
  if([429,503].includes(r.status))jobs.length=0
  assert.equal(r.status,200)
  r.versions=await versions(res)
  assert.deepEqual(r.versions,[0,1,1],'public source')
  if(k==='header'){
   await p.waitForTimeout(3000)
   const a=p.locator('a[href$="/contact"]:visible').filter({hasText:/^(Contact|Talk to Salus|Speak with a Salus expert)/i}).first()
   await a.waitFor({timeout:12000})
   assert.equal(await a.evaluate(e=>e.href),site+'/contact')
   const popup=await a.evaluate(e=>e.target==='_blank')
   const opened=popup?p.waitForEvent('popup',{timeout:21000}):Promise.resolve(p)
   if(phone)await a.tap({timeout:11000});else await a.press('Enter',{timeout:11000})
   dest=await opened
   await dest.waitForURL(site+'/contact',{timeout:15000,waitUntil:'domcontentloaded'})
   r.popup=popup
   const landing=()=>dest.evaluate(sources=>{
    const tags=Array.from(document.querySelectorAll('script:not([src])'),s=>s.textContent.trim())
    return sources.map(text=>tags.filter(t=>t===text.slice(8,-9).trim()).length)
   },[prior,current,hire])
   r.arrival=await dest.evaluate(()=>performance.getEntriesByType('navigation')[0].responseStatus)
   assert.equal(r.arrival,200)
   r.landing=await landing()
   // The first response in a new tab can bypass preview routing. Only preview may reload it.
   if(mode==='preview'&&popup&&r.landing.join()==='1,0,1'){
    const res=await dest.reload({waitUntil:'domcontentloaded'})
    assert.equal(res.status(),200)
    r.previewReload=true
    r.landing=await versions(res)
   }
   assert.deepEqual(r.landing,[0,1,1],'contact source')
  }
  const contact=['header','plain','hire'].includes(k)
  if(contact){
   const form=dest.locator('form#comp-lf15xkyv1')
   await form.locator('textarea:visible').waitFor({timeout:21000})
   await dest.waitForTimeout(3700)
   r.trace=await dest.evaluate(()=>window.contactTrace)
   const index=r.trace.findIndex(s=>s[4])
   assert(index>=0&&r.trace.slice(index).every(s=>s[4]===1&&!s[1]&&!s[2]),'temporary controls exposed')
   assert(r.trace.slice(0,index).some(s=>s[1]&&s[2]&&s[3]&&s[5]===0),'loading feedback')
   assert(!r.trace.some(s=>s[6]),'status must leave contact details clear')
   r.readyMs=r.trace[index][0]
   r.before=await form.evaluate((el,hire)=>{
     const fields=['my94rn1h','lf15xkz8','my94r4q2','lf15xkzq1','lf15xkzu'].map(id=>el.querySelector('#comp-'+id+' :is(input,textarea)'))
     const box=fields.map(s=>s.getBoundingClientRect())
     return {fit:box.every(b=>b.left>=-1&&b.right<=innerWidth+1&&b.width>=200&&b.height>=40),labels:fields.map(s=>!!s.labels?.length),matched:fields[3].value===(hire?'Request: Business Continuity':''),untouched:fields.every((s,i)=>i===3||!s.value),span:Math.round(box[0].width),send:el.querySelectorAll('button').length}
   },k==='hire')
   assert(r.before.fit&&r.before.labels.every(Boolean)&&r.before.matched&&r.before.untouched&&r.before.send>=1,'unchanged layout and subject')
   const input=form.locator('#comp-my94rn1h input')
   await input.focus()
   await dest.keyboard.press('Tab')
   r.next=await dest.evaluate(()=>!!document.activeElement?.matches('form#comp-lf15xkyv1 :is(input,textarea)'))
   assert(r.next,'keyboard stays in form')
  }else{
   await dest.waitForTimeout(3700)
   assert.equal(await dest.locator('#salusPreparingContact').count(),0)
   r.normal=await dest.evaluate(()=>window.contactTrace.length===0&&document.title.length>0&&document.querySelectorAll('main').length>0)
   assert(r.normal)
  }
  r.layout=await dest.evaluate(()=>({width:document.documentElement.scrollWidth-innerWidth,active:!!document.getElementById('salusPreparingContact'),submit:!!window.blockedSubmission}))
  assert(r.layout.width<=1&&!r.layout.active&&!r.layout.submit)
  if(process.env.SALUS_PUBLIC_SCREENSHOTS==='1'&&k==='plain'&&[390,1366].includes(w)){
   await dest.locator('form#comp-lf15xkyv1').evaluate(x=>x.scrollIntoView({block:'center',behavior:'instant'}))
   await dest.screenshot({path:out.slice(0,-7)+'-'+w+'.png'})
  }
  if(k==='hire'){
   await ctx.setOffline(true)
   const subject=dest.locator('form#comp-lf15xkyv1 input#input_comp-lf15xkzq1')
   r.original=await subject.inputValue();await subject.blur();await dest.evaluate(()=>location.hash='hire=executive-protection')
   await dest.waitForTimeout(1600)
   r.current=await subject.inputValue();r.fragment=await dest.evaluate(()=>location.hash);r.switched=await subject.inputValue()==='Request: Executive Protection'
   assert(r.switched)
  }
  r.ok=true
 }catch(e){
   r.ok=false;r.error=e.message.split('\n')[0].slice(0,110);r.line=e.stack.match(/\.cjs:(\d+):/)?.[1]
   r.trace=await dest.evaluate(()=>window.contactTrace).catch(()=>[])
 }finally{fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(k,w,r.ok,r.readyMs,r.line||'',r.error||'');await ctx.close()}
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 let failures=0
 try{const task=async()=>{while(jobs.length&&failures<4){const r=jobs.shift();await visit(b,r);if(!r.ok)failures++}}
 await Promise.all([task(),task()])}finally{await b.close()}
 if(failures)process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})