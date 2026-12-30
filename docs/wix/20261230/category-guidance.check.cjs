// Check the public empty-category instruction without sending inquiries or changing the store.
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict'), {chromium,devices}=require('playwright')
const read=name=>fs.readFileSync(path.resolve(__dirname,name),'utf8').replace(/\r/g,'').trim()
const sha=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const file=process.env.SALUS_CHECK_OUT
if(file)assert(/^[a-z0-9-]+\.ndjson$/.test(file)&&!fs.existsSync(file))
const previous=read(fs.existsSync(path.resolve(__dirname,'profiles-service-r6.html'))?'profiles-service-r6.html':'../20261229/published/practitioner-profiles-and-service-detail-r6.html')
const addition=read('category-guidance.html'), next=previous+'\n'+addition
assert.equal(sha(previous),'9ef60d5db367f2dc6def33c0b31d5bf2f2ed609b6fc2ea7f39aa28447a408a8c')
assert.equal(sha(next),'e7272e65afbe0c0e16428c0943cf19f1a4762f038b4c261d5ad847107324d332')
assert(Buffer.byteLength(next)<15000)
assert(!/fetch\s*\(|\.click\(|cookie|localStorage|\.innerHTML|submit\(|\.remove\(|\.href\s*=/.test(addition))
const old='In the meantime, you can choose a different category to continue shopping.'
const message='Use “Explore services” above to find the service you need. On its page, select “Ready to hire.”'
const site='https://www.salus.solutions', mode=process.argv[2]||'local'
assert(['local','preview','live'].includes(mode))
const body='main [data-hook="EmptyCategoryDataHook.Body"]'
const base='<meta charset="utf-8"><div id="ss31"></div><main><h1 data-hook="HeroDataHook.CategoryName">All Products</h1><h2 data-hook="EmptyCategoryDataHook.Title">No products here yet...</h2><p data-hook="EmptyCategoryDataHook.Body">'+old+'</p></main>'
const root='<div class="ssPath"><a href="/services">Explore services →</a><a href="/level-1a-assessment">Level 1A assessment →</a></div>'
async function fixture(p,rec){
 let html
 await p.route('**/*',r=>r.request().url().startsWith(site+'/')?r.fulfill({contentType:'text/html',body:html}):r.abort())
 const settle=()=>p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(0))))))
 for(const [url,page,control,outcome]of [
 ['/category-page',base,root,message],['/category-page/',base,root,message],
 ['/cart-page',base,root,old],['/contact',base,root,old],['/checkout',base,root,old],
 ['/category-page?filter=x',base,root,old],['/category-page',base,'',old],
 ['/category-page',base,root.replace('Explore services','Shop'),old],
 ['/category-page',base.replace('All Products','Courses'),root,old],
 ['/category-page',base.replace('No products here yet...','One item'),root,old],
 ['/category-page',base.replace(old,'Something else'),root,'Something else'],
 ['/category-page',base.replace(old,'<span>'+old+'</span>'),root,old]]){
  html=page+addition
  await p.goto(site+url)
  await p.locator('#ss31').evaluate((el,text)=>{el.attachShadow({mode:'open'}).innerHTML=text},control)
  await settle()
  assert.equal(await p.locator(body).textContent(),outcome,url+' '+await p.locator(body).textContent())
  if(outcome===message){
   await p.locator('#ss31 .ssPath').evaluate(el=>el.remove());await settle()
   assert.equal(await p.locator(body).textContent(),old)
   await p.locator('#ss31').evaluate((el,v)=>{el.shadowRoot.innerHTML=v},control);await settle()
   assert.equal(await p.locator(body).textContent(),message)
   await p.evaluate(()=>{history.replaceState(null,'','/category-page?filter=items');dispatchEvent(new PopStateEvent('popstate'))});await settle()
   assert.equal(await p.locator(body).textContent(),old)
  }
  rec.cases++
 }
}
async function visit(p,rec){
 const ctx=p.context()
 let sent=false
 await ctx.exposeFunction('recordBlockedInquiry',()=>{sent=true})
 await ctx.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.recordBlockedInquiry()},true))
 if(mode==='preview')await p.route(site+'/category-page',async route=>{
  const r=await route.fetch({maxRedirects:0}),s=(await r.text()).replace(/\r/g,'')
  if(s.split(previous).length!==2)return route.fulfill({response:r})
  await route.fulfill({response:r,body:s.replace(previous,()=>next)})
 })
 let dest=site+rec.path
 // Playwright route substitution only sees the initial request in a redirect chain.
 // Verify the public redirect separately before previewing the real destination.
 if(mode==='preview'&&rec.path==='/category/all-products'){
  const head=await ctx.request.get(dest,{maxRedirects:0})
  assert.equal(head.status(),301)
  dest=new URL(head.headers().location,site).href
  assert.equal(dest,site+'/category-page')
  rec.redirect=head.status()
 }
 const r=await p.goto(dest,{waitUntil:'domcontentloaded',timeout:35000})
 if(mode==='live'&&rec.path==='/category/all-products'){
  const origin=r.request().redirectedFrom()
  assert(origin&&origin.url()===site+rec.path)
  rec.redirect=(await origin.response()).status()
  assert.equal(rec.redirect,301)
 }
 rec.status=r.status()
 assert.equal(r.status(),200)
 assert.equal((await r.text()).replace(/\r/g,'').split(next).length,2,'Earlier version')
 assert.equal(new URL(p.url()).pathname,'/category-page')
 await p.locator(body).waitFor({state:'visible'})
 await p.waitForFunction(([s,m])=>document.querySelector(s)?.innerText.trim()===m,[body,message],{timeout:8500})
 assert.equal(await p.getByRole('heading',{name:'All Products',exact:true}).count(),1)
 const link=p.locator('.ssPath a[href="/services"]:visible')
 assert.equal(await link.count(),1)
 assert.equal(await link.innerText(),'Explore services →')
 assert.equal(await p.locator('.ssPath a[href="/level-1a-assessment"]:visible').count(),1)
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 assert.equal(await p.locator('main button:visible').filter({hasText:/add to cart|buy now/i}).count(),0)
 rec.message=true
 if(process.argv.includes('--visual'))await p.screenshot({fullPage:true,path:'category-'+mode+'-'+rec.w+'-'+(rec.path==='/category-page'?'direct':'other')+'.jpg',quality:86})
 if(rec.path==='/category-page'){
  await link.click()
  await p.waitForURL(site+'/services',{waitUntil:'domcontentloaded'})
  await p.locator('.ssPick>summary:visible').filter({hasText:/Browse all .* services by name/}).click()
  await p.locator('.ssPick nav a[href="/services/incident-response"]:visible').click()
  await p.waitForURL(site+'/services/incident-response',{waitUntil:'domcontentloaded'})
  const button=p.locator('#ssRoute a[data-hire]:visible')
  await button.first().waitFor()
  assert.equal(await button.first().innerText(),'Ready to hire')
  const to=site+'/contact#hire=incident-response'
  assert.equal(new URL(await button.first().getAttribute('href'),site).href,to)
  const target=await button.first().getAttribute('target')==='_blank'?ctx.waitForEvent('page'):Promise.resolve(p)
  await button.first().click()
  const formPage=await target
  await formPage.waitForURL(to,{waitUntil:'domcontentloaded'})
  await formPage.waitForFunction(()=>document.querySelector('#input_comp-lf15xkzq1')?.value==='Request: Incident Response',null,{timeout:23000})
  assert.equal(await formPage.locator('#askSalus h1').innerText(),'Request Incident Response')
  assert.equal(await formPage.locator('form#comp-lf15xkyv1 :is(input,textarea):visible').count(),5)
  assert.equal(await formPage.locator(body).count(),0)
  assert.equal(await formPage.locator('form#comp-lf15xkyv1 :is(input,textarea):visible').evaluateAll(xs=>xs.filter(q=>q.value).length),1)
  rec.request=true
 }
 assert(!sent);rec.submitted=false
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 let errors=0
 const cases=[['/category-page',1366],['/category-page',390],['/category/all-products',1366],['/category/all-products',390]]
 const todo=process.env.SALUS_STORE_CASES?JSON.parse(process.env.SALUS_STORE_CASES):cases
 assert(todo.every(a=>cases.some(c=>a[0]===c[0]&&a[1]===c[1])))
 try{for(const [route,w]of (mode==='local'?cases.slice(0,2):todo)){
  const rec={path:route,w,mode,when:new Date().toISOString(),hash:sha(next),cases:0}
  const viewport={width:w,height:866}
  const ctx=await b.newContext({...(w===390?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
  try{
   const p=await ctx.newPage()
   p.setDefaultTimeout(15500)
   if(mode==='local')await fixture(p,rec)
   else await visit(p,rec)
   rec.ok=true
  }catch(e){rec.error=e.message.trim().split('\n')[0].slice(0,95);console.log(e.stack?.split('\n').filter(l=>/category-guidance/.test(l))[0]?.split('category-guidance').at(-1));errors++}
  finally{await ctx.close()}
  console.log(JSON.stringify(rec))
  if(file)fs.appendFileSync(file,JSON.stringify(rec)+'\n')
  if([429,503].includes(rec.status))break
 }}finally{await b.close()}
 if(errors)process.exitCode=1
})().catch(e=>{console.log(e.name,e.message.slice(0,160));process.exitCode=1})