// Read-only live verification. --preview swaps only the matching r9 source inside this browser.
const {chromium,devices}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const read=n=>fs.readFileSync(path.join(__dirname,'service-heading-r'+n+'.html'),'utf8').trim().replace(/\r/g,'')
const preview=process.argv.includes('--preview'), current=read('10b')
const routes=JSON.parse(current.split('\n').find(l=>l.includes('],services=[[')).split('services=')[1])
assert.equal(routes.length,25)
const cases=process.argv.slice(2).filter(x=>!x.startsWith('--'))
const jobs=cases.length?cases:process.argv.includes('--desktop')?routes.map(([s])=>s+':1366'):routes.flatMap(([s])=>[s+':390',s+':1366'])
const results=[],errors=[]
async function run(b,job){
 const [slug,size]=job.split(':'),width=Number(size)
 const [key,title]=routes.find(r=>r[0]===slug)
 const box={width,height:920}
 const p=await b.newPage({...(width<550?devices['iPhone 13']:{}),viewport:box,screen:box,deviceScaleFactor:1,serviceWorkers:'block'})
 let swapped=false
 try{
 const url='https://www.salus.solutions/services/'+key
 if(preview)await p.route(url,async route=>{
  const res=await route.fetch(),html=(await res.text()).replace(/\r/g,'')
  const old=read(9)
  swapped=html.split(old).length===2
  await route.fulfill({response:res,body:swapped?html.replace(old,()=>current):html})
 })
 const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000})
 if(r.status()===429)jobs.length=0
 assert.equal(r.status(),200)
 if(preview)assert.ok(swapped,'Expected revision 9')
 else assert.equal((await r.text()).replace(/\r/g,'').split(current).length,2,'Expected revision 10')
 await p.waitForFunction(()=>document.querySelector('#ss31')?.shadowRoot?.querySelector('[data-service-heading]')?.textContent.trim().length>0||[...document.querySelectorAll('main h1')].some(e=>e.offsetHeight&&e.innerText.trim()),undefined,{timeout:14000})
 await p.waitForTimeout(4900)
 const snap=await p.evaluate(()=>{
  const root=document.querySelector('#ss31')?.shadowRoot
  const h=root?.querySelector('[data-service-heading]')
  const native=document.querySelector('main #comp-leklbrqr h1')
  return {secondary:native?.textContent.trim(),nativeLevel:native?.getAttribute('aria-level'),name:h?.textContent.trim(),label:h?.getAttribute('aria-label'),visible:!!h?.offsetHeight,
  contact:!!root?.querySelector('#ssRoute a[href="/contact"]'),exercise:root?.querySelectorAll('#ssRoute details').length,
  canonical:document.querySelector('link[rel="canonical"]')?.href,title:document.title,
  desc:document.querySelector('meta[name="description"]')?.content?.length,overflow:document.documentElement.scrollWidth>innerWidth+1}
 })
 const ax=await p.context().newCDPSession(p)
 const headings=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role?.value==='heading'&&n.properties?.some(pr=>pr.name==='level'&&pr.value?.value===1)).map(n=>n.name.value.trim())
 assert.equal(snap.canonical,url)
 assert.ok(snap.desc&&snap.title&&!snap.overflow,'Metadata and layout')
 assert.equal(headings.length,1,'Primary headings '+JSON.stringify(headings))
 assert.ok(headings[0]&&!headings[0].includes(title+' — '+title),'Repeated accessible heading')
 if(snap.visible){
  assert.equal(snap.name,title)
  assert.equal(headings[0],title)
  if(snap.secondary){
   assert.equal(snap.nativeLevel,'2')
   assert.notEqual(snap.secondary.toLowerCase(),title.toLowerCase())
  }
  assert.equal(snap.label,null)
  assert.ok(snap.contact&&snap.exercise>=2,'Contact and exercises')
 }
 if(['training-and-exercise','airport-ops','active-shooter'].includes(key))await p.screenshot({path:'service-heading-r10b-'+(preview?'pre':'live')+'-'+job.replace(':','-')+'.png'})
 results.push({job,headings,...snap})
 }finally{await p.close()}
}
;(async()=>{
 const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 try{
 async function worker(){while(jobs.length){await new Promise(r=>setTimeout(r,1000));if(!jobs.length)break;const job=jobs.shift();try{await run(b,job)}catch(e){errors.push({job,error:e.message.slice(0,210)})}}}
 await Promise.all([worker(),worker()])
 const r={at:new Date().toISOString(),preview,results,errors}
 if(process.env.SALUS_CHECK_OUT)fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify(r,null,2),{flag:'wx'})
 console.log(results.length,'verified',errors.length,'errors',errors.slice(0,4))
 assert.equal(errors.length,0)
 }finally{await b.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
