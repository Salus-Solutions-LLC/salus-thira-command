// Offline interaction with the original public topic metadata and simulated Wix rows.
// Capture a click locally. No external request, files or membership changes.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium}=require('playwright')
const read=file=>fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\r/g,'').trim()
const old=read('../20261229/published/discovery-library-topic-index-r16.html')
const index=read('discovery-library-topic-index-r17.html')
const files=read('existing-wix-file-controls-on-topic-cards-r3.html')
const org=read('discovery-organization-links-r3.html')
const url='https://www.salus.solutions/discoverylibrary-old'
const pdf=['Executive Protection Organizational Resilience','Risk Management and Compliance Independent Assessment','Twelve Connected Risks to People and Operations']
const folders=['3efda25a-f8a8-4f93-be99-f188ffa4cb4a','ac7d197b-8f8a-4dac-95e6-520cc104f891','370b6ae6-9c9b-4c1d-b21e-e705dbf0d840']
const stable=s=>s.match(/(?:9d89df_[a-z0-9]{32}\.pdf|https:\/\/youtu.be\/[a-zA-Z0-9_-]+|\/group\/[a-z0-9-]+\/about)/g)
assert.deepEqual(stable(old),stable(index))
for(const source of [index,files,org]){
 assert(Buffer.byteLength(source)<=15000)
 new(require('node:vm').Script)(source.slice(8,-9))
}
async function exercise(browser,w){
 const p=await browser.newPage({viewport:{width:w,height:820},serviceWorkers:'block'}),miss=[],errors=[]
 p.setDefaultTimeout(4000)
 p.on('pageerror',e=>errors.push(e.message))
 await p.route('**/*',r=>{
  if(r.request().isNavigationRequest()&&r.request().url()===url)
   return r.fulfill({contentType:'text/html',body:'<!doctype html><style>body{margin:0}</style><main id=xwa8g><div id=comp-mtj6nmgz></div><div id=comp-lf1h0mjc></div></main>'})
  miss.push(r.request().method());return r.abort()
 })
 const loc=p.locator('#salus-discovery'),archive=p.locator('#comp-lf1h0mjc')
 const tools=loc.locator('.related'),search=loc.getByRole('searchbox'),format=loc.locator('[aria-label="Filter by format"]'),cards=loc.locator('.index .card')
 const go=async route=>{await p.evaluate(href=>{history.pushState({},'',href);dispatchEvent(new PopStateEvent('popstate'))},url+route)}
 const attach=async(shown=pdf)=>{await p.evaluate(labels=>{
   const a=document.getElementById('comp-lf1h0mjc'),n=a.cloneNode(false)
   for(const t of ['Example attachment',...labels]){
    const row=document.createElement('span');row.textContent=t+'.pdf';row.onclick=()=>{(window.opened??=[]).push(t)}
    n.append(row)
   }
   a.replaceWith(n)
 },shown)}
 const hidden=async()=>{
  assert(!await archive.isVisible())
  assert(!await loc.locator('.library>.bar>button').count())
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 }
 for(const order of [[org,index,files],[files,index,org]]){
  await p.goto(url)
  for(const html of order)await p.addScriptTag({content:html.slice(8,-9)})
  await loc.locator('.orgNav29 a[aria-current]').waitFor()
  await tools.locator('a').first().waitFor()
  const count=await cards.count()
  assert(count>3);await hidden()
  const folderURLs=await tools.locator('a').evaluateAll(nodes=>nodes.map(v=>v.href))
  assert.deepEqual(folderURLs,folders.map(id=>url+'/'+id))
  await format.selectOption({label:'PDF'})
  const filtered=await cards.count()
  assert(filtered>2&&filtered<=count)
  await search.fill(pdf[0]);await tools.locator('button').first().waitFor()
  assert.equal(await cards.count(),1);assert(await tools.locator('button').first().isDisabled())
  await attach()
  await tools.locator('button:enabled').first().waitFor()
  await hidden()
  for(const title of pdf){
   await search.fill(title)
   const btn=tools.locator('button').filter({hasText:title})
   await btn.waitFor();assert.equal(await cards.count(),1)
   assert.equal(await btn.count(),1)
   assert.equal(await btn.evaluate(n=>getComputedStyle(n).textDecorationLine),'none')
   await btn.focus();await p.keyboard.press('Enter')
  }
  assert.deepEqual(await p.evaluate(()=>window.opened),pdf)
  await attach([...pdf,pdf[2]])
  await tools.locator('button:disabled').first().waitFor()
  await attach()
  await tools.locator('button:not(:disabled)').last().waitFor()
  await search.fill('no-such-paper-33492')
  await loc.getByRole('button',{name:'Clear filters'}).click()
  assert.equal(await cards.count(),count);await hidden()
  await go('?org=salus&topic=salthira#salus-discovery')
  await loc.getByRole('link',{name:'← Salus topics'}).waitFor()
  await tools.locator('button:enabled').last().waitFor()
  assert.equal(await tools.locator('button').count(),2)
  assert.equal(await tools.locator('h3').innerText(),'Documents')
  await hidden()
  for(const k of ['hftp','infragard']){
   await go('?org='+k+'#salus-discovery')
   await loc.locator('.orgNav29 [data-org="'+k+'"][aria-current]').waitFor()
   assert.equal(await tools.count(),0)
   await attach()
   await search.fill(pdf[0]);await format.selectOption({label:'PDF'})
   await loc.getByRole('button',{name:'Clear filters'}).click();await hidden()
   assert.equal(await tools.count(),0)
   await loc.getByRole('button',{name:'Browse all organizations'}).waitFor()
  }
  await go('?view=full')
  await loc.waitFor({state:'detached'});assert(await archive.isVisible())
  assert.equal(await archive.locator('span').count(),pdf.length+1)
  assert.deepEqual(await p.evaluate(()=>window.opened),pdf)
 }
 assert.deepEqual(miss,[]);assert.deepEqual(errors,[]);await p.close()
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{for(const w of [320,390,768,1366]){await exercise(b,w);console.log(w,'two loading orders passed')}}finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,240),e.stack.match(/\.cjs:(\d+):/)?.[1]);process.exitCode=1})
