// Offline browser test. Every request, including the sign-in destination, stays in this fixture.
const assert = require('node:assert/strict')
const path = require('node:path')
const fs = require('node:fs')
const pw = require('playwright')
const [engine,tag='test'] = process.argv.slice(2)
assert(['chromium','firefox','webkit'].includes(engine) && /^[a-z0-9]+$/.test(tag))
const read = n => fs.readFileSync(path.join(__dirname,n+'.html'),'utf8')
const current = read('return-navigation-r3e')
assert(current.startsWith(read('return-navigation-r2').trim()))
const footer = read('site-footer-r9')
const fixture = 'https://www.salus.solutions/'
const login = 'https://salcapa.salus.solutions/'
const bname = 'opening-'+engine+'-'+tag
const output = bname+'.ndjson'
assert(!fs.existsSync(output))
const pause = t=>new Promise(resolve=>setTimeout(resolve,t))
async function check(browser,width,scenario,row){
 const context=await browser.newContext({viewport:{width,height:810},serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce',
  ...(engine!=='firefox'&&width<500?{hasTouch:true,isMobile:true,deviceScaleFactor:1}:{})})
 try {
  let seen=[],errors=[],requests=[],cancelled=false
  const p=await context.newPage()
  p.setDefaultTimeout(8000)
  p.on('pageerror',err=>errors.push(err.message))
  p.on('console',m=>{if(m.text()==='Opening cleared')cancelled=true;if(m.text().startsWith('Opening check '))seen.push(JSON.parse(m.text().slice(14)))})
  const wait=scenario==='fast'?30:3550
  await context.route('**/*',async r=>{
   const url=r.request().url()
   if(url===fixture)return r.fulfill({status:200,contentType:'text/html; charset=utf-8',body:'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Test</title><body style="margin:0"><main style="height:300px"><a href="/other">Other link</a></main><footer id="SITE_FOOTER"></footer>'+footer+current+'</body></html>'})
   if(url!==login&&url!==fixture+'other')return r.abort()
   requests.push([url,r.request().method()])
   await pause(wait)
   return r.fulfill({status:200,contentType:'text/html; charset=utf-8',body:'<title>Target</title><main>Fixture</main>'}).catch(()=>{})
  })
  await p.goto(fixture)
  const link=p.locator('[data-salus-footer] a.login')
  await link.waitFor()
  assert.equal(await link.getAttribute('href'),login)
  await link.scrollIntoViewIfNeeded()
  await p.evaluate(()=>{
   const initial=performance.now()
   const control=document.querySelector('[data-salus-footer]').shadowRoot.querySelector('a.login')
   const area=control.getBoundingClientRect()
   addEventListener('keydown',ev=>{
    if(ev.key==='Escape'&&!ev.defaultPrevented&&control.textContent==='Protected Member Login'&&!document.querySelector('[data-salus-opening]'))console.log('Opening cleared')
   })
   const observer=new MutationObserver(()=>{
    const panel=document.querySelector('[data-salus-opening]')
    if(!panel?.textContent)return
    const b=control.querySelector('span').getBoundingClientRect(),l=control.getBoundingClientRect()
    const signal={dims:[l.width,l.height,area.width,area.height,b.left-l.left,l.right-b.right],at:Math.round(performance.now()-initial),text:panel.textContent,count:document.querySelectorAll('[data-salus-opening]').length,
     status:panel.getAttribute('role')==='status'&&panel.getAttribute('aria-live')==='polite'&&panel.getAttribute('aria-atomic')==='true',
     safe:getComputedStyle(panel).pointerEvents==='none'&&b.left>=0&&b.right<=innerWidth+1&&b.top>=0&&b.bottom<=innerHeight+1&&b.top>=l.top&&b.bottom<=l.bottom&&b.left>=l.left&&b.right<=l.right&&control.textContent==='Opening SalCAPA™…'&&Math.abs(l.width-area.width)<2&&Math.abs(l.height-area.height)<2}
    console.log('Opening check '+JSON.stringify(signal))
    observer.disconnect()
   })
   observer.observe(document.body,{childList:true,subtree:true,characterData:true})
  })
  if(scenario==='modified')await p.evaluate(()=>{
   window.addEventListener('click',e=>{ window.modifiedClick={trusted:e.isTrusted,ctrl:e.ctrlKey,defaultPrevented:e.defaultPrevented} },{once:true})
  })
  if(scenario==='cancelled')await link.evaluate(el=>el.addEventListener('click',e=>e.preventDefault(),{once:true}))
  if(scenario==='otherTab')await link.evaluate(el=>el.target='_blank')
  if(scenario==='key'){await link.focus();await p.keyboard.press('Enter')}
  else if(scenario==='other')await p.locator('a[href="/other"]').click({noWaitAfter:true})
  else if(scenario==='modified')await link.click({modifiers:['Control'],noWaitAfter:true})
  else await link.click({noWaitAfter:true})
  const slow=['key','slow','cancel'].includes(scenario)
  if(scenario!=='fast')await pause(1930)
  if(scenario==='cancel')await p.keyboard.press('Escape')
  if(scenario==='slow'&&seen.length)await p.screenshot({path:bname+'-'+width+'.jpg',quality:84,timeout:950}).catch(()=>{})
  Object.assign(row,{requests:requests.length,errors,seen})
  if(slow){
   assert.equal(seen.length,1,'One delay notice')
   const x=seen[0]
   assert(x.safe&&x.status&&x.at>=1200&&x.at<2400&&x.text==='Opening SalCAPA™. Sign-in may take a moment.'&&x.count===1)
  }else assert.equal(seen.length,0)
  if(['slow','key','fast','other'].includes(scenario)){
   const url=scenario==='other'?fixture+'other':login
   await p.waitForURL(url)
   assert.equal(await p.title(),'Target')
   assert.deepEqual(requests,[[url,'GET']])
   await p.goBack()
   await link.waitFor()
   assert.equal(p.url(),fixture)
  }else if(['cancelled','modified','otherTab'].includes(scenario)){
   assert.equal(p.url(),fixture)
   if(scenario==='cancelled')assert.deepEqual(requests,[])
   else if(scenario==='modified'){
    // Headless browsers vary in whether they create a background tab for Ctrl+click.
    assert.deepEqual(await p.evaluate(()=>window.modifiedClick),{trusted:true,ctrl:true,defaultPrevented:false})
    if(requests.length)assert.deepEqual(requests,[[login,'GET']])
   }else assert.deepEqual(requests,[[login,'GET']])
  }
  await pause(250)
  assert.equal(await p.locator('[data-salus-opening]').count(),0)
  if(scenario==='cancel')assert.equal(cancelled,true,'Clear the label immediately on Escape')
  else if(p.url()===fixture){
   assert.equal(await link.textContent(),'Protected Member Login')
   assert.equal(await link.getAttribute('href'),login)
  }
  assert.deepEqual(errors,[])
  row.pass=true
 }finally{await context.close()}
}
;(async()=>{
 const browser=await pw[engine].launch(engine==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 try {
  for(const [width,scenario] of [[390,'slow'],[1366,'key'],[1366,'slow'],[320,'fast'],[390,'cancelled'],[1366,'modified'],[1366,'otherTab'],[1366,'other'],[390,'cancel']]){
   const row={width,scenario}
   try{await check(browser,width,scenario,row)}catch(e){row.failed=e.message.slice(0,170);row.line=e.stack.split('\n').find(x=>x.includes('at check'))?.split(':').slice(-2).join(':');process.exitCode=1}
   fs.appendFileSync(output,JSON.stringify(row)+'\n')
   console.log(width,scenario,row.pass||row.failed,row.line||'')
  }
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
