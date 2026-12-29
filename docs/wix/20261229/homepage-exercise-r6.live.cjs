const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const site='https://www.salus.solutions/'
const next=fs.readFileSync(require('node:path').join(__dirname,'homepage-exercise-r6.html'),'utf8').replace(/\r/g,'').trim()
const rows=[]
async function test(b,width,path,scenario) {
 const row={width,path,scenario};rows.push(row)
 const p=await b.newPage({...(width<600?devices['iPhone 13']:{}),viewport:{width,height:918},screen:{width,height:918},deviceScaleFactor:1,serviceWorkers:'block'})
 p.setDefaultTimeout(5500)
 const url=site+path
 try{
 const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:30000})
 assert.equal(r.status(),200)
 assert((await r.text()).replace(/\r/g,'').includes(next),'source')
 const summary=p.locator('summary').filter({hasText:'How Salus works'}).first(),button=p.locator('.salusReadButton')
 const dialog=p.locator('dialog.salusReading[open]')
 const audio=p.locator('audio[aria-label="Listen to Welcome to Salus"]')
 await summary.waitFor({state:'visible'})
 if(scenario==='settled')await p.waitForTimeout(3600)
 if(scenario!=='never'){
  await summary.click()
  await button.press('Enter')
  await dialog.waitFor({state:'visible'})
  assert.equal(await dialog.locator('h2').innerText(),'Welcome to Salus')
  if(scenario==='read'){
   row.y=await dialog.locator('[role=region]').evaluate(el=>{el.scrollTop=115;return el.scrollTop})
  }
  if(scenario==='escape')await p.keyboard.press('Escape')
  if(scenario==='close')await dialog.getByRole('button',{name:'Close transcript'}).click()
  if(scenario==='close-fold'){await p.keyboard.press('Escape');await summary.click()}
 }
 await p.waitForTimeout(4000)
 const active=['read','settled'].includes(scenario)
 assert.equal(await dialog.isVisible(),active,'dialog state')
 assert.equal(await button.isVisible(),!['never','close-fold'].includes(scenario),'section state')
 assert(await audio.evaluate(e=>e.paused),'audio paused')
 if(active){
  if(scenario==='read'){
   row.lastY=await dialog.locator('[role=region]').evaluate(el=>el.scrollTop)
   assert(Math.abs(row.lastY-row.y)<=1,'reading position')
  }
  assert(await dialog.evaluate(d=>d.scrollWidth<=d.clientWidth+1))
  row.focus=await dialog.evaluate(e=>e.matches(':focus-within'))
  assert(row.focus,'modal focus')
  await p.keyboard.press('Escape')
  await p.locator('dialog.salusReading').waitFor({state:'detached'})
  assert(await button.evaluate(e=>e.matches(':focus')),'return focus')
  await p.waitForTimeout(400)
  row.button=await button.boundingBox()
  assert(row.button.y>=0&&row.button.y+row.button.height<=918,'return in view')
 }
 const meta=await p.evaluate(()=>[document.documentElement.scrollWidth<=innerWidth+1,document.title===document.querySelector('meta[property="og:title"]')?.content,document.querySelector('link[rel=canonical]')?.href,!!document.querySelector('meta[name=description]')?.content])
 assert.deepEqual(meta,[true,true,site,true])
 if(scenario==='read'){
  await p.locator('header button.more:visible').click()
  await p.locator('.menuLinks a[href="/cart-page"]:visible').waitFor()
  const input=p.locator('.menu input:visible')
  await input.press('Escape')
  assert(await p.locator('header button.more:visible').evaluate(e=>e.matches(':focus')))
  await p.locator('summary').filter({hasText:'Explore more scenarios'}).first().click()
  const section=p.locator('section[aria-labelledby="readiness-title"]')
  const alt=section.getByRole('button',{name:'Try another scenario'})
  row.topics=[]
  for(let i=0;i<12;i++){
   let title=await section.locator('.over').first().innerText()
   let a=section.locator('details a').first()
   let link=await a.getAttribute('href')
   row.topics.push([title,link])
   assert(link.startsWith('/'),'service destination')
   assert(await section.locator('.feature').innerText())
   assert.equal(await section.getByRole('link',{name:'Start a free review'}).getAttribute('href'),'/protection-advisor')
   await alt.click()
   await p.waitForTimeout(120)
  }
  row.distinct=new Set(row.topics.map(t=>t[0])).size
  await p.locator('.ssBottom a[href="/services"]').click()
  await p.waitForURL(site+'services')
  await p.waitForTimeout(1500)
  assert(!await dialog.count()&&!await audio.count(),'route clean')
  assert.equal(row.distinct,12,'distinct scenarios')
 }
 row.pass=true
 }catch(e){row.error=e.message.slice(0,210)}finally{await p.close()}
}
;(async()=>{
 const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 try{
 for(let pair of [[[390,'','read'],[1366,'','read']],[[320,'home','read'],[430,'','settled']],[[390,'','escape'],[390,'','close']],[[390,'','close-fold'],[390,'','never']]])await Promise.all(pair.map(a=>test(b,...a)))
 console.log(rows.map(t=>[t.width,t.scenario,t.distinct,t.pass||t.error]))
 assert(rows.every(t=>t.pass))
 }finally{await b.close()}
})()
