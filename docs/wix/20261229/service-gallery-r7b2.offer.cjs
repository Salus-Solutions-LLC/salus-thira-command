// Use Node and Playwright with Chromium. No submission or checkout.
const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const base='https://www.salus.solutions/level-1a-assessment'
const read=n=>fs.readFileSync(require("node:path").join(__dirname,n),'utf8').replace(/\r/g,'').trim()
const current=read("service-gallery-r7b.html"),old=read("card-labels-r6.html"),preview=process.argv.includes('--preview')
;(async()=>{
const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
const results=[]
async function run(width,full=false){
 const item={width,preview,full,samples:[]}
 const box={width,height:920}
 const p=await b.newPage({...(width<550?devices['iPhone 13']:{}),viewport:box,screen:box,deviceScaleFactor:1,serviceWorkers:'block'})
 try{
 if(preview)await p.route(base+'*',async route=>{
  const res=await route.fetch({maxRedirects:0}),html=(await res.text()).replace(/\r/g,'')
  if(html.split(old).length!==2){console.log(width,full,'r6 absent, r5:',html.includes('Salus public design'),html.includes('const cardNames='),html.includes('function assessmentHeading('));return route.fulfill({response:res})}
  await route.fulfill({response:res,body:html.replace(old,()=>current)})
 })
 const r=await p.goto(base+(full?'?view=full':''),{waitUntil:'domcontentloaded',timeout:35000})
 assert.equal(r.status(),200)
 assert.equal((await r.text()).replace(/\r/g,'').split(current).length,2,'Unexpected source')
 const ax=await p.context().newCDPSession(p)
 async function sample(step){
 const h=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role?.value==='heading'&&n.properties?.some(pr=>pr.name==='level'&&pr.value?.value===1)).map(n=>n.name.value.trim())
 const a=await p.evaluate(()=>{
 const root=document.querySelector('#salus-public-site,#ss31')?.shadowRoot
 const native=document.querySelector('#comp-mw45r8pu h1')
 const visible=e=>!!e?.offsetHeight&&getComputedStyle(e).visibility==='visible'
 return {hero:visible(root?.querySelector('div.title')),native:visible(native),tail:visible(document.querySelector('#comp-mw16ycgb')),buy:[...document.links].filter(a=>visible(a)&&a.href.includes('/pricing-plans/')).map(a=>a.href),wide:document.documentElement.scrollWidth>innerWidth+1,price:document.body.innerText.includes('$1,495'),canonical:document.querySelector('link[rel=canonical]')?.href,og:document.querySelector('meta[property="og:title"]')?.content===document.title}
 })
 item.samples.push({step,h,...a})
 }
 await p.waitForTimeout(3850);await sample('first')
 await p.evaluate(()=>scrollTo(0,620));await p.waitForTimeout(2300);await sample('buy')
 await p.evaluate(()=>scrollTo(0,document.body.scrollHeight));await p.waitForTimeout(1200);await sample('bottom')
 await p.evaluate(()=>scrollTo(0,0));await p.setViewportSize({width:width>600?1030:412,height:850});await p.waitForTimeout(1150);await sample('back')
 for(const t of item.samples){
 assert.equal(t.h.length,1);assert.equal(t.wide,false);assert.equal(t.canonical,base);assert(t.og)
 if(!full){assert.equal(t.h[0],'Level 1A security assessment');assert(!t.native&&t.hero&&!t.tail)}
 else if(t.step!=='first')assert(t.native)
 if(t.step!=='first'){assert(t.price);assert(t.buy.includes('https://www.salus.solutions/pricing-plans/plans-pricing'))}
 }
 item.pass=true
 }catch(e){item.error=e.message.slice(0,150)}finally{results.push(item);await p.close()}
}
try{await Promise.all((process.argv.includes('--phones')?[320,390]:[320,390,1366]).map(async w=>{await run(w);if(w!==320)await run(w,true)}))
console.log(results.map(i=>[i.width,i.full,i.pass||i.error,i.samples.map(t=>t.h.join('')).join('|')]))
assert(results.every(r=>r.pass))
}finally{await b.close();fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify(results,null,2),{flag:"wx"})}})()
