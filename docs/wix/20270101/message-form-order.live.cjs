// Run with Playwright, e.g. node message-form-navigation.live.cjs chromium live visit1
// Test public navigation and empty fields only. Output goes to the current directory.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const pw=require('playwright')
const [engine,mode,tag,...picks]=process.argv.slice(2)
assert(['chromium','webkit','firefox'].includes(engine)&&['preview','live'].includes(mode)&&/^[a-z0-9-]{1,16}$/.test(tag))
const original=fs.readFileSync(path.join(__dirname,'mobile-actions.html'),'utf8').replace(/\r/g,'').trim()
const updated=fs.readFileSync(path.join(__dirname,'mobile-actions-r2.html'),'utf8').replace(/\r/g,'').trim()
assert(updated.length<15000&&updated.includes('function followMessageLink()')&&updated.includes('function fieldOrder()'))
assert.equal(updated.replace(/ \/\/ A shared form link[^]*?(?= const quick=)/,''),original)
assert(!/\.value\b|\.click\(|preventDefault|\.submit\(|fetch\(|postMessage|cookie|storage|innerHTML/i.test(updated))
const base='https://www.salus.solutions/contact',target='#comp-lf15xkyv1'
const file='form-nav-'+engine+'-'+mode+'-'+tag
const log=file+'.ndjson'
assert(!fs.existsSync(log),'Use a new output label')
const ids=['input_comp-my94rn1h','input_comp-lf15xkz8','input_comp-my94r4q2','input_comp-lf15xkzq1','textarea_comp-lf15xkzu','BUTTON']
const direct=[320,390,768,1366],films=[390,1366]
const all={chromium:[...direct.map(w=>[w,'direct']),...films.map(w=>[w,'film']),[320,'stop'],[390,'service'],[1366,'change']],webkit:[[375,'direct'],[820,'direct'],[375,'film'],[375,'stop'],[375,'service']],firefox:[[390,'direct'],[1440,'direct'],[1280,'film'],[390,'stop'],[1280,'service']]}[engine]
const rows=all.map(([width,type],i)=>({width,type,i})).filter(x=>!picks.length||picks.includes(String(x.i)))
assert(rows.length&&(!picks.length||rows.length===picks.length))
const height=w=>({320:568,375:667,390:844,1366:768,820:1180}[w]||860)
const pause=(p,ms)=>p.waitForTimeout(ms)
async function test(b,row){
 const {width:w,type,i}=row,h=height(w),phone=engine!=='firefox'&&w<500
 const c=await b.newContext({viewport:{width:w,height:h},reducedMotion:'reduce',serviceWorkers:'block',acceptDownloads:false,...phone?{isMobile:true,hasTouch:true,deviceScaleFactor:1}:{}})
 try{
 const p=await c.newPage()
 await p.addInitScript(()=>{
  window.attempted=0
  document.addEventListener('submit',e=>{window.attempted++;e.preventDefault();e.stopImmediatePropagation()},true)
 })
 if(mode==='preview')await p.route(base,async r=>{
   if(r.request().method()!=='GET'||!r.request().isNavigationRequest())return r.continue()
   const a=await r.fetch({maxRedirects:0})
   let html=(await a.text()).replace(/\r/g,'')
   if(html.split(original).length===2)html=html.replace(original,()=>updated)
   await r.fulfill({response:a,body:html})
 })
 const fragment=type==='service'?'#hire-investigations':type==='direct'||type==='stop'?target:''
 const res=await p.goto(base+fragment,{waitUntil:'domcontentloaded',timeout:50000})
 row.code=res.status()
 assert.equal(row.code,200)
 assert.equal(p.url(),base+fragment)
 assert.equal((await res.text()).replace(/\r/g,'').split(updated).length,2,'one reviewed contact script')
 row.source=true
 const f=p.locator('form'+target)
 await f.waitFor({state:'visible',timeout:25000})
 const cta=p.locator('[data-salus-cinema01] a[rel=help]')
 await cta.waitFor({state:'visible',timeout:20000})
 const stat=()=>p.evaluate(sel=>{
   const form=document.querySelector('form'+sel),a=document.activeElement
   const fields=[...form.querySelectorAll('input:not([type=hidden]),textarea,button')].filter(x=>x.offsetHeight&&(x.tagName!=='BUTTON'||x.type==='submit'))
   const y=e=>Math.round(e.getBoundingClientRect().top)
   return {top:y(form),y:Math.round(scrollY),active:form.contains(a)?a.id||a.tagName:null,ids:fields.map(x=>x.id||x.tagName),ys:fields.map(y),width:document.documentElement.scrollWidth-innerWidth,
    labels:fields.slice(0,-1).every(x=>!!x.labels?.length),matches:fields.every(x=>x.form===form),post:window.attempted}
 },target)
 await pause(p,2000)
 let s=row.initial=await stat()
 assert.deepEqual(s.ids,ids,'native order')
 assert(s.matches&&s.labels&&s.width<=1&&s.ys.every((y,k)=>!k||s.ys[k-1]<y),'visible order and labels')
 if(type==='change'){
   await p.evaluate(t=>{location.hash=t},target)
   await pause(p,1800)
   s=await stat()
 }
 if(['direct','change','stop'].includes(type)){
   assert(s.top>=8&&s.top<=48&&s.ys[0]>s.top&&s.ys[0]+46<h,'opening position')
   assert(!s.active,'no automatic keyboard')
   if(type==='stop'){
     await p.keyboard.press('PageDown')
     await pause(p,300)
     const start=await stat()
     await pause(p,4950)
     const end=await stat()
     row.stop=[start.y,end.y]
     assert(start.y>s.y+40&&Math.abs(start.y-end.y)<5,'visitor scroll must win')
   }else{
     await pause(p,4100)
     const end=row.settled=await stat()
     assert(end.top>=8&&end.top<=48&&!end.active,'settled position')
     await p.screenshot({path:file+'-'+i+'.jpg',type:'jpeg',quality:80})
   }
 }
 if(type==='film'){
   assert.equal(await cta.getAttribute('href'),'/contact'+target)
   if(phone)await cta.tap()
   else await cta.click()
   await pause(p,1150)
   const dest=row.fromFilm=await stat()
   assert.equal(dest.active,ids[0],'start with Name')
   assert(dest.ys[0]>=0&&dest.ys[0]+46<=h,'show Name')
 }
 if(type==='service'){
   const subject=p.locator('#'+ids[3])
   await pause(p,1600)
   assert.equal(await subject.inputValue(),'Request: Investigations')
   const k=row.forService=await stat()
   assert(k.ys[3]>=0&&k.ys[3]+46<=h,'service subject in view')
 }
 if(type!=='stop'){
   await p.locator('#'+ids[0]).focus()
   const sequence=[...(ids.slice(1)),...ids.slice(0,-1).reverse()]
   row.keys=[]
   for(let n=0;n<sequence.length;n++){
    await p.keyboard.press(n<5?'Tab':'Shift+Tab')
    await pause(p,180)
    const current=await stat()
    row.keys.push(current.active)
    assert.equal(current.active,sequence[n],'field traversal '+n)
   }
   if(type==='service')assert.equal(await p.locator('#'+ids[3]).inputValue(),'Request: Investigations')
 }
 assert.equal((await stat()).post,0)
 row.passed=true;row.checked=new Date().toISOString()
 }finally{await c.close()}
}
;(async()=>{
 const b=await pw[engine].launch(engine==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']}:{});try{
 for (const row of rows){
   try{await test(b,row)}catch(err){row.error=err.message.split('\n')[0].slice(0,120);process.exitCode=1}
   console.log(row.i,row.type,row.width,row.passed||row.error)
   fs.appendFileSync(log,JSON.stringify(row)+'\n')
   if([429,503].includes(row.code))break
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,170));process.exitCode=1})
