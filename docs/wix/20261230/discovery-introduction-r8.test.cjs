// Read-only browser verification. Signed out and no forms or membership requests submitted.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium,devices}=require('playwright')
const site='https://www.salus.solutions',base='/discoverylibrary-old'
const get=(name,alt)=>fs.readFileSync(path.join(__dirname,fs.existsSync(path.join(__dirname,name))?name:alt),'utf8').replace(/\r/g,'').trim()
const old=get('service-gallery-r7b.html','../20261229/service-gallery-r7b.html'),current=get('discovery-introduction-r8.html')
const hash=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
assert.equal(hash(old),'ff77cf672ef9e8350146b5783da22a6d6fbf56a2bbe047a8f553a75b6bfa1346')
assert.equal(hash(current),'4b236b599b5f6e6f9c6a2b766a711119dc9d8c0a0f099710a670ad66f0e5be4c')
assert(Buffer.byteLength(current)<=15000)
new (require('node:vm').Script)(current.slice(8,-9))
const preview=process.argv.includes('--preview'),baseline=process.argv.includes('--baseline')
assert(!(preview&&baseline))
const expected=baseline?old:current,artifact=process.env.SALUS_CHECK_OUT
if(artifact)assert(/^[a-z0-9-]+\.ndjson$/.test(artifact)&&!fs.existsSync(artifact))
async function verify(b,w){
 const view={width:w,height:900},phone=w<500
 const ctx=await b.newContext({...(phone?devices['iPhone 13']:{}),viewport:view,screen:view,deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
 const p=await ctx.newPage(),r={at:new Date().toISOString(),w,preview,baseline,load:[]}
 p.setDefaultTimeout(8000)
 try{
 if(preview)await p.route(site+base+'*',async route=>{
  if(!route.request().isNavigationRequest()||route.request().method()!=='GET')return route.continue()
  const res=await route.fetch({maxRedirects:0}),s=(await res.text()).replace(/\r/g,'')
  return route.fulfill({response:res,body:s.split(old).length===2?s.replace(old,()=>current):s})
 })
 const go=async url=>{
   const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:42000})
   r.load.push(res.status())
   assert.equal(res.status(),200)
   const text=(await res.text()).replace(/\r/g,'')
   assert.equal(text.split(expected).length,2,'Earlier introduction')
   await p.locator('#salus-discovery .bar').first().waitFor()
   await p.waitForLoadState('load')
   await p.waitForTimeout(3200)
 }
 await go(site+base)
 const more=p.locator('#ssRoute details.purpose29'),sum=more.locator('summary')
 const lib=p.locator('#salus-discovery')
 const quick=lib.locator('a[href="/group/discovery-library-all-topics/about"]')
 const cards=lib.locator('.index .card')
 const snap=async()=>p.evaluate(()=>{
   const root=document.querySelector('#ss31,#salus-public-site').shadowRoot
   const lib=document.querySelector('#salus-discovery').shadowRoot
   const desc=x=>x.textContent.trim()
   const seen=x=>x.getClientRects().length&&getComputedStyle(x).visibility==='visible'
   const intro=root.querySelector('#ssRoute')
   const heading=[...document.querySelectorAll('h1'),...root.querySelectorAll('#ssRoute :is(h1,h2)')].filter(seen)
   const other=[...lib.querySelectorAll('a,button,summary'),...root.querySelectorAll('#ssRoute :is(a,button,summary)')].filter(seen)
   return {titles:heading.map(desc),top:Math.round(document.querySelector('h1').getBoundingClientRect().top+scrollY),bar:Math.round(lib.querySelector('.bar').getBoundingClientRect().y+scrollY),h:Math.round(intro.getBoundingClientRect().height),overflow:document.documentElement.scrollWidth-innerWidth,
    under:other.filter(e=>getComputedStyle(e).textDecorationLine.includes('underline')).length,
    hrefs:[...lib.querySelectorAll('a[href]')].map(a=>a.href),media:[...document.querySelectorAll('audio,video'),...root.querySelectorAll('audio,video')].length,
    meta:[document.title,document.querySelector('meta[name="description"]')?.content,document.querySelector('link[rel="canonical"]')?.href,document.querySelector('meta[name="robots"]')?.content]}
 })
 await p.locator('h1').filter({hasText:'Discovery Library'}).first().waitFor()
 await sum.waitFor()
 const before=await snap()
 r.links=hash(JSON.stringify(before.hrefs));r.metadata=hash(JSON.stringify(before.meta))
 const {hrefs,meta,...viewData}=before;r.view=viewData
 if(artifact&&process.argv.includes('--visual'))await p.screenshot({path:artifact.split('.')[0]+'-'+w+'.jpg',quality:86})
 assert.deepEqual(before.titles,baseline?['Discovery Library','Discovery Library']:['Discovery Library'])
 assert(before.overflow<=1&&before.under===0)
 await quick.waitFor();assert.equal(await quick.count(),1)
 r.count=await cards.count();assert(r.count>1)
 assert.equal(await more.count(),1)
 assert.equal(await sum.innerText(),baseline?'Read more':'How to use this library')
 await sum.focus();await p.keyboard.press('Enter')
 assert.equal(await more.evaluate(x=>x.open),true)
 const c=await more.evaluate(e=>[e.parentElement.innerText,getComputedStyle(e.querySelector('summary')).outlineStyle,getComputedStyle(e.querySelector('summary')).textDecorationLine])
 assert(c[0].includes('Browse research, discussions and practical examples by topic.')&&c[0].includes('What should your team test next?')&&c[0].includes('Explore a topic, compare it with your own plan'))
 assert.notEqual(c[1],'none');assert.equal(c[2],'none')
 await p.keyboard.press('Space');assert.equal(await more.evaluate(x=>x.open),false)
 if(phone){await sum.tap();assert(await more.evaluate(x=>x.open));await sum.tap()}
 const after=await snap()
 assert.deepEqual(after.hrefs,before.hrefs);assert.deepEqual(after.meta,before.meta)
 assert.equal(after.media,before.media);assert.equal(after.h,before.h)
 const search=lib.locator('input[type=search]')
 await search.fill('terminal evacuations');assert.equal(await cards.count(),1)
 const pathToTopic=await lib.locator('.index a[href*="topic=terminal-evacuation"]').first().getAttribute('href')
 assert(pathToTopic.startsWith(base+'?topic=terminal-evacuation#'))
 await search.fill('no-matching-test-subject-xyz')
 await lib.getByRole('button',{name:'Clear filters'}).click()
 assert.equal(await cards.count(),r.count)
 const formats=lib.locator('select[aria-label="Filter by format"]')
 await formats.selectOption({label:'PDF'});r.pdf=await cards.count();assert(r.pdf>0)
 await formats.selectOption({label:'All formats'});assert.equal(await cards.count(),r.count)
 r.search=true
 await go(new URL(pathToTopic,site).href)
 const topic=lib.locator('article')
 await topic.waitFor()
 assert((await topic.innerText()).includes('Unplanned terminal evacuations'))
 const board=lib.getByRole('link',{name:'Open this discussion',exact:true})
 await board.waitFor()
 assert.equal(await board.count(),1)
 const boardUrl=new URL(await board.getAttribute('href'),site)
 assert.equal(boardUrl.origin,site)
 assert.equal(boardUrl.pathname,'/group/unplanned-terminal-evacuations/discussion')
 r.board=boardUrl.pathname
  assert.equal(await quick.count(),1)
 assert.equal(new URL(await lib.getByRole('link',{name:/All topics/}).getAttribute('href'),site).href,site+base+'#salus-discovery')
 r.topic=true
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 r.ok=true
 }catch(err){r.err=err.message.split('\n')[0].slice(0,90)+' '+(err.stack.match(/\.cjs:(\d+):/)?.[1]||'')}
 finally{await ctx.close();if(artifact)fs.appendFileSync(artifact,JSON.stringify(r)+'\n')}
 console.log(w,r.ok||r.err,r.view?.top,r.view?.bar,r.count,r.search,r.topic)
 return r
}
;(async()=>{
const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
try{const sizes=process.argv.slice(2).filter(x=>/^\d+$/.test(x)).map(Number)
if(!sizes.length)sizes.push(390,1366,320,768)
for(let i=0;i<sizes.length;i+=2){
 const results=await Promise.all(sizes.slice(i,i+2).map(w=>verify(b,w)))
 if(results.some(r=>!r.ok))process.exitCode=1
 if(results.some(r=>r.load.some(s=>[429,503].includes(s))))break
}}finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,110));process.exitCode=1})