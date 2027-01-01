// Public service choices. Never enter a form, start an order or change catalog records.
const {chromium,webkit,firefox,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8').trim().replace(/\r/g,'')
const file=read('catalog-choices-r3.html'),previous=read('catalog-choices-r2.html'),body=file.slice(8,-9)
const expected={"title":"Salus Solutions | Find a Service or Request an Assessment","description":"Explore security services, investigations, training and emergency management. Review the Level 1A assessment or request a specific service from Salus.","canonical":"https://www.salus.solutions/category-page","robots":"noindex","og:title":"Salus Solutions | Find a Service or Request an Assessment","og:description":"Salus Solutions provides security assessments, executive protection, investigations, training and emergency management. Contact Salus to discuss your needs.","og:image":"https://static.wixstatic.com/media/9d89df_605ec12a68cc40c59bf994dc159615e6%7Emv2.png/v1/fit/w_2500,h_1330,al_c/9d89df_605ec12a68cc40c59bf994dc159615e6%7Emv2.png","og:image:width":"681","og:image:height":"676","og:url":"https://www.salus.solutions/category-page","og:image:alt":"Salus Solutions logo","twitter:title":"Salus Solutions | Find a Service or Request an Assessment","twitter:description":"Salus Solutions provides security assessments, executive protection, investigations, training and emergency management. Contact Salus to discuss your needs.","twitter:card":"summary","twitter:image":"https://static.wixstatic.com/media/9d89df_605ec12a68cc40c59bf994dc159615e6%7Emv2.png/v1/fit/w_2500,h_1330,al_c/9d89df_605ec12a68cc40c59bf994dc159615e6%7Emv2.png","twitter:image:alt":"Salus Solutions logo"}
const listing=async p=>p.evaluate(keys=>Object.fromEntries(keys.map(key=>{
 const s=key==='title'?'title':key==='canonical'?'link[rel="canonical"]':'meta['+(key.startsWith('og:')?'property':'name')+'="'+key+'"]'
 const tags=document.head.querySelectorAll(s),n=tags[0]
 return [key,tags.length===1?n.content||n.href||n.textContent:null]
})),Object.keys(expected))

const site='https://www.salus.solutions'
const mode=process.argv[2],engine=process.argv[3]||'chromium'
assert(['preview','live'].includes(mode)&&['webkit','firefox','chromium'].includes(engine))
assert(!/\.submit\(|fetch\(|localStorage|\.cookie|innerHTML|sessionStorage|pushState|\.click\(/.test(body))
const tag=process.argv[4]||'check'
assert(/^[a-z0-9-]+$/.test(tag))
const output='listing-'+mode+'-'+engine+'-'+tag+'.ndjson'
assert(/^[a-z0-9-]+\.ndjson$/.test(output)&&!fs.existsSync(path.join(__dirname,output)))
const urls=['/category-page','/category/all-products','/product-page']
const start=engine==='firefox'?[1440]:engine==='webkit'?[375]:[390,1366,320,768]
const campaign=urls.flatMap(address=>start.map(width=>({address,width})))
const settle=p=>p.evaluate(()=>new Promise(end=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>end(0))))))
async function render(browser,{address,width}){
 const viewport={width,height:890}
 const p=await browser.newPage({...(width<600?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,acceptDownloads:false,serviceWorkers:'block',reducedMotion:'reduce'})
 const shot={engine,width,address,mode}
 try{
  await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true))
  await p.route('**/*',r=>{const q=r.request()
   if(q.isNavigationRequest()&&q.frame()===p.mainFrame()&&(q.method()!=='GET'||new URL(q.url()).origin!==site))return r.abort()
   return r.continue()})
  let response=await p.goto(site+address,{waitUntil:'domcontentloaded',timeout:50000})
  assert.equal(response.status(),200)
  if(mode==='preview'){
   assert.equal(new URL(p.url()).pathname,'/category-page')
   await p.route(site+'/category-page',async r=>{
    const original=await r.fetch()
    const t=(await original.text()).replace(/\r/g,'')
    if(original.status()!==200||t.split(previous).length!==2||t.includes(file))return r.abort()
    await r.fulfill({response:original,body:t.replace(previous,()=>file)})
   })
   response=await p.reload({waitUntil:'domcontentloaded',timeout:46000})
  }
  let raw=(await response.text()).replace(/\r/g,'')
  if(mode==='live'&&raw.includes(previous)){
   shot.stale=true
   response=await p.reload({waitUntil:'domcontentloaded',timeout:46000})
   raw=(await response.text()).replace(/\r/g,'')
  }
  assert.equal(response.status(),200)
  assert.equal(raw.includes(previous),false)
  shot.incoming=await p.evaluate(source=>{
   const d=new DOMParser().parseFromString(source,'text/html')
   return {title:d.title,description:!!d.querySelector('meta[name="description"]'),robots:d.querySelector('meta[name="robots"]')?.content,canonical:d.querySelector('link[rel="canonical"]')?.getAttribute('href')}
  },raw)
  shot.count=raw.split(file).length-1
  assert.equal(shot.count,1)
  await p.waitForTimeout(engine==='chromium'?4100:6600)
  assert.equal(new URL(p.url()).pathname,'/category-page')

  const c=p.locator('#ss-catalog-choices')
  await c.waitFor({timeout:8600})
  await settle(p)
  const before=await p.evaluate(()=>getComputedStyle(document.querySelector('[data-hook="HeroDataHook.CategoryName"]')).fontSize)
  await p.waitForTimeout(850)
  const audit=await p.evaluate(()=>{
   const q=x=>document.querySelector(x),v=x=>!!(x&&x.getClientRects().length&&getComputedStyle(x).visibility==='visible')
   const root=q('#ss-catalog-choices'),a=[...root.querySelectorAll('a')]
   const data=a.map(n=>({path:n.getAttribute('href'),label:n.textContent.trim(),visible:v(n),tap:n.offsetHeight,clip:n.scrollWidth-n.clientWidth,underlined:getComputedStyle(n).textDecorationLine.includes('underline'),bottom:Math.round(n.getBoundingClientRect().bottom)}))
   const n=q('[data-hook="HeroDataHook.CategoryName"]')
   return {title:n.textContent,tip:root.querySelector('small').textContent,headings:[...root.querySelectorAll('h2')].map(n=>n.textContent),font:getComputedStyle(n).fontSize,data,one:document.querySelectorAll('#ss-catalog-choices').length,
    old:['counter-sort-container','EmptyCategoryDataHook.Root','extended-gallery-side-filters-container'].filter(h=>v(q('[data-hook="'+h+'"]'))),
    duplicate:v(q('#salus-public-site,#ss31')?.shadowRoot?.querySelector('.ssPath a[href="/services"]')),overflow:document.documentElement.scrollWidth-innerWidth,
    footer:q('footer')?.getBoundingClientRect().top>=root.getBoundingClientRect().bottom-1}
  })
  Object.assign(shot,audit)
  assert.deepEqual(await listing(p),expected)
  shot.rendered=Object.keys(expected).length
  assert.equal(audit.font,before)
  assert.equal(audit.one,1);assert.equal(audit.title,'Find a Salus service')
  assert.equal(audit.headings.length,2);assert(audit.tip.includes('no items for sale'))
  assert.deepEqual(audit.data.map(x=>x.path),['/services','/level-1a-assessment'])
  assert(audit.data.every(x=>x.visible&&x.tap>=44&&x.clip<=1&&!x.underlined))
  assert(audit.overflow<=1&&audit.footer&&!audit.old.length&&!audit.duplicate)
  if(width>=760)assert(Math.abs(audit.data[0].bottom-audit.data[1].bottom)<=2)
  const a=c.locator('a')
  await a.first().focus()
  if(engine!=='webkit'){await p.keyboard.press('Tab');assert(await a.last().evaluate(n=>n===document.activeElement))}
  if(process.env.SALUS_CHECK_PICTURES&&address==='/category-page'){
   await p.evaluate(()=>{document.activeElement.blur();scrollTo(0,0)})
   await p.waitForTimeout(320)
   await p.screenshot({path:path.join(__dirname,'catalog-r3-'+mode+'-'+width+'.jpg'),quality:79,fullPage:true})
  }
  if(mode==='preview'&&address==='/category-page'){
   await p.evaluate(()=>{const e=document.querySelector('[data-hook="ProductsCounterDataHook.Counter"]');e.textContent='1 product'})
   await settle(p)
   assert.equal(await c.count(),0)
   assert.equal(await p.title(),shot.incoming.title)
   assert.equal(await p.locator('meta[name="robots"]').getAttribute('content'),shot.incoming.robots)
   assert.equal(await p.locator('[data-hook="HeroDataHook.CategoryName"]').innerText(),'All Products')
   assert.equal(await p.locator('[data-ss-catalog]').count(),0)
   await p.evaluate(()=>{document.querySelector('[data-hook="ProductsCounterDataHook.Counter"]').textContent='0 products'})
   await settle(p);assert.equal(await c.count(),1)
   assert.deepEqual(await listing(p),expected)
   shot.returned=true
  }
  shot.passed=true
 }catch(err){shot.error=err.message.split('\n')[0].slice(0,98);process.exitCode=1}
 finally{shot.utc=new Date().toISOString();if(output)fs.appendFileSync(path.join(__dirname,output),JSON.stringify(shot)+'\n');console.log(engine,mode,address,width,shot.error||'ok');await p.close()}
}
;(async()=>{
 const b=await ({chromium,firefox,webkit})[engine].launch({headless:true,...(engine==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})})
 async function series(){while(campaign.length)await render(b,campaign.shift())}
 try{await series()}finally{await b.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1})