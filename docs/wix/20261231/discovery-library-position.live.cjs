// Exercise only the client-side library filters. No submission or storage.
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const out=process.env.SALUS_CHECK_OUT,preview=process.argv.includes('--preview')
assert(/^[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const raw=f=>fs.readFileSync(__dirname+'/'+f,'utf8').replace(/\r/g,'').trim()
const prior=raw('discovery-library-topic-index-r18.html')
const next=raw('discovery-library-topic-index-r19.html')
const orgPrior=raw('discovery-organization-links-r4.html'),orgNext=raw('discovery-organization-links-r5.html')
const url='https://www.salus.solutions/discoverylibrary-old'
async function check(b,org,w){
 assert(['all','salus','hftp','infragard'].includes(org))
 const page=url+(org==='all'?'':'?org='+org)+'#salus-discovery'
 const phone=w<500,viewport={width:w,height:864},ctx=await b.newContext({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,serviceWorkers:'block',deviceScaleFactor:1,reducedMotion:'reduce'})
 const p=await ctx.newPage(),r={at:new Date().toISOString(),w,org,preview},box=p.locator('#salus-discovery')
 const search=box.locator('[type=search]'),format=box.locator('[aria-label="Filter by format"]')
 p.setDefaultTimeout(11000)
 if(preview)await p.route(url+'*',async route=>{
   if(!route.request().isNavigationRequest()||route.request().method()!=='GET')return route.continue()
   const res=await route.fetch({maxRedirects:0})
   const html=(await res.text()).replace(/\r/g,'')
   if(html.split(prior).length!==2||html.split(orgPrior).length!==2)return route.fulfill({response:res})
   return route.fulfill({response:res,body:html.replace(prior,()=>next).replace(orgPrior,()=>orgNext)})
 })
 try{
  const response=await p.goto(page,{waitUntil:'commit',timeout:45000})
  r.status=response.status()
  assert.equal(r.status,200)
  const observe=async()=>box.evaluate(e=>{
   const s=e.shadowRoot,src=s.querySelector('[type=search]'),v=s.querySelector('[aria-label="Filter by format"]'),a=document.querySelector('#xwa8g #comp-lf1h0mjc')
   return [Math.round(performance.now()),src.value==='protection',v.value==='PDF',s.querySelector('[aria-current]')?.dataset.org,s.querySelectorAll('.card').length,!!a?.offsetHeight&&getComputedStyle(a).visibility==='visible',s.activeElement===src,s.activeElement===v]
  })
  await search.waitFor()
  await search.fill('protection')
  await format.selectOption({label:'PDF'})
  await search.focus()
  r.first=await observe()
  assert.equal((await response.text()).replace(/\r/g,'').split(next).length,2)
  await p.waitForLoadState('load')
  await p.waitForTimeout(4200)
  r.final=await observe()
  r.position=await box.evaluate(e=>[Math.round(e.getBoundingClientRect().top),document.documentElement.scrollWidth-innerWidth,e.parentNode?.id])
  assert(r.position[1]<=1)
  assert.equal(r.position[2],'comp-mtj6nmgz')
  assert(r.position[0]>=-4&&r.position[0]<270,'Library moved away from its heading')
  r.where=await box.evaluate(e=>[document.hasFocus(),document.activeElement?.id||document.activeElement?.localName,e.shadowRoot.activeElement?.localName])
  if(r.where[0])assert(r.final[6],'Early typing focus lost')
  assert.equal(p.url(),page)
  assert.equal((await response.text()).replace(/\r/g,'').split(orgNext).length,2)
  await p.keyboard.press('End')
  await p.keyboard.type(' check')
  assert.equal(await search.inputValue(),'protection check')
  await search.fill('protection')
  assert.deepEqual(r.first.slice(1,4),[true,true,org])
  assert.deepEqual(r.final.slice(1,4),[true,true,org])
  assert.equal(r.final[5],false)
  if(['hftp','infragard'].includes(org)){
   assert.equal(r.final[4],0)
   await box.getByRole('button',{name:'Clear filters'}).click()
   assert.equal(await search.inputValue(),'')
   assert.equal(await format.inputValue(),'All formats')
  }else assert(r.final[4]>0)
  r.ok=true
 }catch(e){r.error=e.message.replace(/\s+/g,' ').slice(0,105);process.exitCode=1}
 finally{fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(JSON.stringify(r));await ctx.close()}
}
;(async()=>{
 const args=process.argv.slice(2).filter(x=>/^\w+:\d+$/.test(x))
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{
  for(const arg of args.length?args:['hftp:320','infragard:390','salus:1366','all:768']){
   const [org,width]=arg.split(':')
   await check(b,org,+width)
   if(process.exitCode)break
  }
 }finally{await b.close()}
})()
