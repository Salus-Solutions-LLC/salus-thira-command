// Signed-out check. --preview replaces only the verified preceding script in this test browser.
// By default, test all 25 service pages. --examples tests the ten with two paragraphs.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium,devices}=require('playwright')
const site='https://www.salus.solutions'
const preview=process.argv.includes('--preview')
const read=n=>fs.readFileSync(path.resolve(__dirname,n),'utf8').replace(/\r/g,'').trim()
const next=read('service-heading-r11.html')
const old=read(fs.existsSync(path.join(__dirname,'service-heading-r10b.html'))?'service-heading-r10b.html':'../20261229/service-heading-r10b.html')
const sha=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
assert.equal(sha(next),'510e8c3727d08e1417e82ccbc57be17494b27f33b985aa2cd01113cefff339d9')
assert.equal(sha(old),'63212f7e28bef6080a764b780f9abacf75f001349d22a60edbed5cbaf82cfb9a')
const data=JSON.parse(next.split('],services=')[1].split('\n')[0])
const output=process.env.SALUS_CHECK_OUT
if(output)assert(/^[a-zA-Z0-9-]+\.ndjson$/.test(output)&&!fs.existsSync(output))
let examples=process.argv.includes('--examples'),errors=0
const filter=process.argv.slice(2).filter(x=>!x.startsWith('--'))
assert(!filter.some(name=>!data.some(x=>x[0]===name)))
const pages=data.filter(t=>(!examples||t[3])&&(!filter.length||filter.includes(t[0])))
assert(pages.length>0)
const cases=pages.flatMap(row=>[390,1366].map(w=>({row,w})))
if(process.argv.includes('--small'))cases.unshift({row:data.find(r=>r[0]==='incident-response'),w:320})
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 try{
 for(const {w,row} of cases){
 const [slug,title,...copy]=row
 const record={at:new Date().toISOString(),slug,w,preview,hash:sha(next)},url=site+'/services/'+slug
 const ctx=await b.newContext({...(w<600?devices['iPhone 13']:{}),serviceWorkers:'block',viewport:{width:w,height:860},screen:{width:w,height:860},deviceScaleFactor:1,reducedMotion:'reduce'})
 const p=await ctx.newPage()
 p.setDefaultTimeout(17000)
 try{
 let swapped=false
 if(preview)await p.route(url,async route=>{
   const response=await route.fetch({maxRedirects:0}),html=(await response.text()).replace(/\r/g,'')
   swapped=html.split(old).length===2&&!html.includes(next)
   await route.fulfill({response,body:swapped?html.replace(old,()=>next):html})
 })
 const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000})
 record.status=res.status()
 if([429,503].includes(res.status())){errors++;break}
 assert.equal(res.status(),200);assert.equal(p.url(),url)
 const html=(await res.text()).replace(/\r/g,'')
 record.exact=html.split(next).length===2&&!html.includes(old)&&(!preview||swapped)
 assert(record.exact,'Different revision')
 const summary=p.locator('#ssRoute details > summary:visible').filter({hasText:/^How to test your plan$/})
 await summary.waitFor()
 await p.waitForLoadState('load')
 await p.waitForTimeout(4050)
 await summary.waitFor({state:'visible'})
 const flip=async()=>{if(w<600)await summary.tap();else await summary.press('Enter')}
 if(await summary.evaluate(e=>e.parentElement.open))await flip()
 assert.equal(await summary.evaluate(e=>e.parentElement.open),false)
 await flip()
 await p.waitForTimeout(450)
 const view=await summary.evaluate(el=>{
  const box=el.parentElement,root=el.closest('#ssRoute'),ps=[...box.querySelectorAll(':scope>p')]
  const buy=root.querySelector('a[data-hire]'),talk=root.querySelector('a[href="/contact"]')
  const valid=ps.every(p=>p.offsetHeight>0&&p.scrollWidth<=p.clientWidth+1&&p.getBoundingClientRect().right<=innerWidth+1)
  const heading=[...root.querySelectorAll('h1,[role=heading][aria-level="1"],[aria-level="1"]')].filter(e=>e.offsetHeight)
  return {copy:ps.map(p=>p.innerText.trim()),gap:ps.length===2?Math.round(ps[1].getBoundingClientRect().top-ps[0].getBoundingClientRect().bottom):null,
    heading:heading.map(x=>x.innerText.trim()),valid,open:box.open,contact:talk?.href,scoped:buy?.href,ready:buy?.innerText.trim(),
    left:!!buy&&!!talk&&buy.getBoundingClientRect().right<=talk.getBoundingClientRect().left+1,overflow:document.documentElement.scrollWidth-innerWidth,
    canonical:document.querySelector('link[rel="canonical"]')?.href,desc:!!document.querySelector('meta[name=description]')?.content}
 })
 record.gap=view.gap;record.paragraphs=view.copy.length;record.canonical=view.canonical===url;record.description=view.desc
 assert.deepEqual(view.copy,copy,'Wording or order')
 assert(view.open&&view.valid&&view.overflow<=1&&(view.gap===null||view.gap>=6),'Spacing or width')
 assert.deepEqual(view.heading,[title],'Main heading')
 assert(view.contact===site+'/contact'&&view.ready==='Ready to hire'&&view.scoped===site+'/contact#hire='+slug&&view.left,'Service inquiry links')
 if(process.argv.includes('--visual')&&['incident-response','security-assessments','airport-ops'].includes(slug)){
   await p.evaluate(()=>scrollTo(0,0))
   await p.waitForTimeout(225)
   await p.screenshot({path:'examples-'+(preview?'pre':'live')+'-'+slug+'-'+w+'.jpg',quality:86})
 }
 record.ok=true
 }catch(e){record.err=e.message.split('\n')[0].slice(0,120);errors++}
 finally{
  if(output)fs.appendFileSync(output,JSON.stringify(record)+'\n')
  await ctx.close()
  if(!record.ok)console.log(slug,w,record.err||record.status)
 }
 if(errors>=3&&preview)break
 }
 }finally{await b.close()}
 console.log('Planned',cases.length,'Failure count',errors)
 if(errors)process.exitCode=1
})().catch(e=>{console.log(e.name,e.message.slice(0,120));process.exitCode=1})