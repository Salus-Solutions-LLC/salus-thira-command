// Load public Wix pages. In delay tests replace only the response to the final sign-in GET.
// In "public" mode check the real sign-in screen without entering credentials.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),pw=require('playwright')
const [engine,mode,tag]=process.argv.slice(2)
assert(['chromium','webkit','firefox'].includes(engine)&&['preview','live','public'].includes(mode)&&/^[a-z0-9]+$/.test(tag))
const read=n=>fs.readFileSync(path.join(__dirname,n+'.html'),'utf8').replace(/\r/g,'').trim()
const first=read('return-navigation-r2'),current=read('return-navigation-r3e')
const prefix='www-opening-'+engine+'-'+mode+'-'+tag
const file=prefix+'.ndjson'
assert(!fs.existsSync(file)&&current.startsWith(first))
const target='https://salcapa.salus.solutions/',site='https://www.salus.solutions'
const pause=ms=>new Promise(r=>setTimeout(r,ms))
async function test(browser,row){
 const ctx=await browser.newContext({viewport:{width:row.width,height:840},serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce',
  ...(row.width<500&&engine!=='firefox'?{hasTouch:true,isMobile:true,deviceScaleFactor:1}:{})})
 const url=site+row.path
 const fake=mode!=='public'
 let nav=[],notice=[]
 try{
  const page=await ctx.newPage()
  page.setDefaultTimeout(22000)
  page.on('console',m=>{if(m.text().startsWith('Opening sample '))notice.push(JSON.parse(m.text().slice(15)))})
  await page.route('**/*',async r=>{
   const q=r.request()
   if(!q.isNavigationRequest()||q.frame()!==page.mainFrame())return r.continue()
   if(q.method()!=='GET'||![target,url].includes(q.url()))return r.abort()
   if(q.url()===url&&mode==='preview'){
    const res=await r.fetch({maxRedirects:0})
    if(res.status()!==200)return r.fulfill({response:res})
    const body=(await res.text()).replace(/\r/g,'')
    if(body.split(first).length!==2)return r.fulfill({response:res})
    return r.fulfill({response:res,body:body.replace(first,()=>current)})
   }
   if(q.url()===target){
    nav.push(q.method())
    if(fake){
     await pause(3700)
     return r.fulfill({status:200,contentType:'text/html; charset=utf-8',body:'<!doctype html><title>Response fixture</title><main>Navigation complete</main>'}).catch(()=>{})
    }
   }
   return r.continue()
  })
  const response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:50000})
  row.status=response.status()
  assert.equal(row.status,200)
  const content=(await response.text()).replace(/\r/g,'')
  assert.equal(content.split(current).length,2,'Current published code')
  const a=page.locator('[data-salus-footer] a.login:visible')
  await a.first().waitFor()
  await page.waitForTimeout(1600)
  // Wix replaces the initial contact footer while mounting the native contact form.
  if(row.path==='/contact')await page.locator('#comp-lf15xkxo form').first().waitFor({state:'attached'})
  await a.first().waitFor()
  assert.equal(await a.count(),1)
  assert.equal(await a.getAttribute('href'),target)
  assert(!await a.getAttribute('target'))
  if(row.path==='/about'){
   // Wix builds the inner About video element when its section enters view.
   const section=page.locator('#comp-mtj7rsln')
   await section.waitFor({state:'attached'})
   await section.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}))
   const anchor=page.locator('#comp-mtj7rsln #comp-mtnfdz3o')
   await anchor.waitFor({state:'attached'})
   await anchor.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}))
  }
  const film=page.locator('[data-salus-cinema01]').first()
  await film.waitFor({state:'attached',timeout:18000}).catch(async e=>{
   const state=await page.evaluate(()=>{
    const q=s=>document.querySelector(s)
    const older=q('#comp-mtj588i51 video')
    return {loaded:!!window.salusPublicFilms01,old:!!older,oldSource:!!older?.currentSrc,oldMatch:!!older?.currentSrc?.includes('/9d89df_c04c85abdc174088b1f6a53f869a417d/'),anchor:q('#comp-mtj7rsln #comp-mtnfdz3o')?.offsetWidth,title:q('#ss31,#salus-public-site')?.shadowRoot?.querySelector('#ssRoute .title')?.offsetWidth}
   })
   console.log('Render',state)
   throw e
  })
  await film.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}))
  await page.waitForFunction(expected=>document.querySelector('[data-salus-cinema01]')?.shadowRoot?.querySelector('video')?.textTracks[0]?.cues?.length===expected,row.path==='/about'?42:37)
  row.film=await film.getAttribute('data-salus-cinema01')
  assert.equal(row.film,row.path)
  await page.waitForTimeout(2300)
  await a.scrollIntoViewIfNeeded()
  await page.waitForTimeout(850)
  await a.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}))
  await page.waitForTimeout(260)
  assert(await a.evaluate(el=>el.getBoundingClientRect().top>=0&&el.getBoundingClientRect().bottom<=innerHeight))
  assert.equal(await a.textContent(),'Protected Member Login')
  await a.evaluate(control=>{
   const start=control.getBoundingClientRect()
   const watch=new MutationObserver(()=>{
    const x=document.querySelector('[data-salus-opening]')
    if(!x?.textContent)return
    const label=control.querySelector('span')
    const y=label.getBoundingClientRect(),box=control.getBoundingClientRect()
    console.log('Opening sample '+JSON.stringify({label:x.textContent,live:x.getAttribute('aria-live'),status:x.getAttribute('role'),inView:y.top>=0&&y.bottom<=innerHeight&&y.left>=0&&y.right<=innerWidth+1&&y.top>=box.top&&y.bottom<=box.bottom&&y.left>=box.left&&y.right<=box.right&&Math.abs(start.x-box.x)<2&&Math.abs(start.width-box.width)<2&&Math.abs(start.height-box.height)<2&&control.textContent==='Opening SalCAPA™…'&&getComputedStyle(label).pointerEvents==='none'&&getComputedStyle(x).width==='1px'}))
    watch.disconnect()
   })
   watch.observe(document.body,{subtree:true,childList:true})
  })
  const start=Date.now()
  const arrived=page.waitForURL(target,{waitUntil:'domcontentloaded',timeout:80000}).then(()=>true,()=>false)
  if(row.width<500)await a.click({noWaitAfter:true})
  else{await a.focus();await page.keyboard.press('Enter')}
  if(fake){
   await pause(1900)
   if(notice.length)await page.screenshot({path:prefix+'-'+row.width+'.jpg',timeout:1200,quality:80}).catch(()=>{})
  }
  assert(await arrived,'Sign-in destination')
  row.elapsed=Date.now()-start
  assert.deepEqual(nav,['GET'])
  row.notices=notice.length
  if(fake)assert.equal(await page.title(),'Response fixture')
  else{
   await page.getByText(/Sign in|Log in/i).first().waitFor({state:'visible',timeout:65000})
   row.entry=true
  }
  if(fake||row.elapsed>3000)assert.equal(notice.length,1)
  if(notice.length)assert.deepEqual(notice,[{label:'Opening SalCAPA™. Sign-in may take a moment.',live:'polite',status:'status',inView:true}])
  row.url=page.url()===target
  assert(row.url)
  assert.equal(await page.locator('[data-salus-opening]').count(),0)
  row.pass=true
 }finally{await ctx.close()}
}
;(async()=>{
 const browser=await pw[engine].launch(engine==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 try{
  const cases=mode==='public'?[[390,'/about']]:[[390,'/about'],[1366,'/contact']]
  for(const [width,path]of cases){
   const row={width,path,at:new Date().toISOString(),mode}
   try{await test(browser,row)}catch(e){row.error=e.message.split('\n').slice(0,4).join(' ').slice(0,200);row.line=e.stack?.split('\n').find(t=>t.includes('at test'))?.split(':').slice(-2).join(':');process.exitCode=1}
   fs.appendFileSync(file,JSON.stringify(row)+'\n')
   console.log(width,row.pass||row.error,row.line||'')
   if([429,503].includes(row.status))break
   await pause(4000)
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
