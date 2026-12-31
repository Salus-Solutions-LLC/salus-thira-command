'use strict'
// Public rendering checks. Do not sign in, submit forms, open external links or start an order.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),vm=require('node:vm')
const read=loc=>fs.readFileSync(path.resolve(__dirname,loc),'utf8').replace(/\r/g,'').trim()
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const original=read('../20261229/published/process-graphic-r1.html')
const updated=read('process-graphic-r2.html')
assert.equal(hash(original),'f31ac8af2465f29dd372e8b2973b5c1147fdc41516425f49c3a60431cd05f283')
assert.equal(hash(updated),'4555cec11e8ccf66360d225fc7edac61362b05a7b2eafcfddeea11bfc59c021e')
assert(updated.startsWith(original.slice(0,-9))&&updated.endsWith('</script>')&&Buffer.byteLength(updated)<=15000)
new vm.Script(updated.slice(8,-9))
const added=updated.slice(original.length-9,-9)
assert(!/innerHTML|\.href\b|localStorage|sessionStorage|XMLHttpRequest|document\.cookie|fetch\(|sendBeacon|\.click\(|postMessage|\.submit\(/.test(added))
const mode=process.argv[2]||'source',out=process.argv[3],only=process.argv.slice(4)
if(mode==='source'){console.log('Graphic and dashboard explanation sources checked');process.exit(0)}
const {chromium,devices}=require('playwright')
assert(['preview','live'].includes(mode)&&/^prompts-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const site='https://www.salus.solutions'
const jobs=['/salcapa','/salintel','/salops','/salthira','/how-salus-works'].flatMap((url,i)=>
 (i===0?[320,360,390,412,768,1024,1366,1440]:[390,1366]).map(w=>({url,w}))).filter(r=>!only.length||only.includes(r.url+'@'+r.w))
assert(jobs.length)
const results=[]
async function test(b,r){
 const {url,w}=r,screen={width:w,height:w===412?892:844}
 const device=w===412?devices['Pixel 7']:w<=390?devices['iPhone 13']:{}
 const c=await b.newContext({...device,viewport:screen,screen,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 await c.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.blockedSubmit=true},true))
 const p=await c.newPage()
 p.setDefaultTimeout(15000)
 r.at=new Date().toISOString();r.mode=mode;r.scriptErrors=[]
 p.on('pageerror',e=>r.scriptErrors.push(e.name))
 try{
  if(mode==='preview')await p.route(site+url,async h=>{
   assert.equal(h.request().method(),'GET')
   const response=await h.fetch({maxRedirects:0,timeout:34000})
   const body=(await response.text()).replace(/\r/g,'')
   if(body.split(original).length!==2)return h.fulfill({response})
   return h.fulfill({response,body:body.replace(original,()=>updated)})
  })
  const res=await p.goto(site+url,{waitUntil:'domcontentloaded',timeout:41000})
  r.status=res.status()
  if([403,429,503].includes(r.status))jobs.length=0
  assert.equal(r.status,200)
  assert.equal(new URL(p.url()).pathname,url)
  const body=(await res.text()).replace(/\r/g,'')
  r.current=body.split(updated).length===2&&!body.includes(original)
  assert(r.current,'Published presentation version')
  const ax=await c.newCDPSession(p)
  async function titles(){
   const {nodes}=await ax.send('Accessibility.getFullAXTree')
   const heads=nodes.filter(n=>!n.ignored&&n.role.value==='heading')
   const level=v=>heads.filter(n=>n.properties.some(q=>q.name==='level'&&q.value.value===v)).map(n=>n.name.value)
   const names=level(1)
   assert(names.length===1&&names[0].trim(),'One primary title')
   return {title:names[0],dashboard:level(2).includes('Your dashboard'),decision:level(2).includes('How to track a decision')}
  }
  await p.waitForTimeout(3400)
  for(let j=0;j<4;j++){
   await p.evaluate(()=>scrollBy({top:innerHeight*.69,behavior:'instant'}))
   await p.waitForTimeout(565)
  }
  if(url==='/salcapa'){
   const title=p.locator('main #comp-mtluevgc1[data-ss-dashboard] h1')
   await title.waitFor()
   await title.scrollIntoViewIfNeeded()
   await p.waitForTimeout(680)
   r.checks=await p.evaluate(()=>{
    const host=document.querySelector('#ss31,#salus-public-site')?.shadowRoot
    const intro=host.querySelector('#ssRoute')
    const h=document.querySelector('main #comp-mtluevgc1 h1')
    const s=document.querySelector('main #comp-mtn6mthp p')
    const d=document.querySelector('main #comp-mtt1o5kj h2:first-of-type')
    const q=d.nextElementSibling
    const txt=q.innerText
    let following=q.nextElementSibling
    while(following&&!following.getClientRects().length)following=following.nextElementSibling
    const qr=document.querySelector('main img[alt*="Observation Report"]')
    const graphic=document.querySelector('[data-salus-process]')
    const whole=e=>!!e&&e.offsetWidth>0&&e.scrollWidth<=e.clientWidth+1&&e.checkVisibility({visibilityProperty:true})
    const space=(a,b)=>b.getBoundingClientRect().top>=a.getBoundingClientRect().bottom-1
    return {
     method:intro.innerText.includes('Collect · Analyze · Prioritize · Act')&&['SalINTEL™','SalTHIRA™','SalOPS™'].every(k=>intro.innerText.includes(k)),
     recording:intro.innerText.includes('Semonia Salus')&&!!intro.querySelector('audio[controls]')&&intro.innerText.includes('Read transcript'),
     title:h.innerText.trim()==='Your dashboard'&&s.innerText.trim()==='Coordinate work with Salus and track decisions.',
     example:d.innerText.trim()==='How to track a decision'&&['four steps','five prompts','see a problem','decide what to do','coordinate the work','act and prove','next test message?'].every(t=>txt.includes(t)),
     qr:!!qr&&qr.naturalWidth>0&&qr.offsetWidth>0,
     diagram:!!graphic&&graphic.getBoundingClientRect().width>0,
     report:!!document.querySelector('main a[href$="/observationreport"]'),
     layout:[h,s,d,q].every(whole)&&space(h,s)&&space(s,d)&&space(d,q)&&whole(following)&&following.innerText.trim().startsWith('SalCAPA™ connects')&&space(q,following)
    }
   })
   for(const [key,value]of Object.entries(r.checks))assert(value,key)
  }else assert.equal(await p.locator('[data-ss-dashboard]').count(),0)
  r.settled=await titles()
  await p.evaluate(()=>scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
  const footer=p.getByRole('group',{name:'Salus Solutions',exact:true})
  await footer.first().waitFor()
  assert.equal(await footer.count(),1)
  assert.equal(await footer.locator('a[href]').count(),26)
  await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}))
  await p.waitForTimeout(710)
  r.returned=await titles()
  for(const t of [r.settled,r.returned]){
   assert.equal(t.dashboard,url==='/salcapa')
   assert.equal(t.decision,url==='/salcapa')
   if(url==='/salcapa')assert.equal(t.title,'SalCAPA™')
  }
  assert(await p.evaluate(()=>!window.blockedSubmit&&document.documentElement.scrollWidth<=innerWidth+1),'Viewport and form state')
  assert.equal(r.scriptErrors.length,0)
  r.ok=true
 }catch(e){r.ok=false;r.error=e.name+' '+e.message.split('\n')[0].slice(0,100)}
 finally{r.end=new Date().toISOString();results.push(r);fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(url,w,r.ok,r.error||'');await c.close()}
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{const worker=async()=>{while(jobs.length&&results.filter(x=>!x.ok).length<4)await test(b,jobs.shift())}
 await Promise.all([worker(),worker()])}finally{await b.close()}
 if(results.some(v=>!v.ok))process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})
