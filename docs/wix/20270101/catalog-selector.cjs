// Follow public links in isolated contexts. Do not submit inquiries, orders or intake data.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const site='https://www.salus.solutions',zip=fs.readFileSync(path.join(__dirname,'catalog-choices-r2.html'),'utf8').trim().replace(/\r/g,'')
const mode=process.argv[2]
assert(['preview','live'].includes(mode))
async function flow(browser,width,idx){
 const viewport={width,height:920}
 const c=await browser.newContext({...(width<500?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,acceptDownloads:false,serviceWorkers:'block',reducedMotion:'reduce'})
 const attempts=[],log={width,idx,mode}
 try{
  await c.route('**/*',r=>{
   const q=r.request()
   if(q.isNavigationRequest()&&q.frame().parentFrame()===null){
    const u=new URL(q.url())
    if(q.method()!=='GET'||u.origin!==site||!['/category-page','/services','/level-1a-assessment','/services/investigations'].includes(u.pathname)){
     attempts.push(q.method())
     return r.abort()
    }
   }
   return r.continue()
  })
  await c.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true))
  const p=await c.newPage()
  const res=await p.goto(site+'/category-page',{waitUntil:'domcontentloaded',timeout:48000})
  assert.equal(res.status(),200)
  const raw=await res.text()
  assert.equal(raw.replace(/\r/g,'').split(zip).length-1,mode==='preview'?0:1)
  if(mode==='preview')await p.addScriptTag({content:zip.slice(8,-9)})
  const link=p.locator('#ss-catalog-choices a').nth(idx)
  await link.waitFor({timeout:18000})
  const dest=['/services','/level-1a-assessment'][idx]
  assert.equal(await link.getAttribute('href'),dest)
  const activate=async(el,uri)=>{
   const q=await el.evaluate(n=>n.target)
   const wait=q==='_blank'?c.waitForEvent('page',{timeout:18000}):p.waitForURL(u=>u.pathname===uri,{waitUntil:'domcontentloaded',timeout:30000}).then(()=>p)
   wait.catch(()=>{})
   if(width<500)await el.tap({timeout:12000})
   else {await el.focus();await el.press('Enter',{timeout:12000})}
   const next=await wait
   await next.waitForURL(u=>u.pathname===uri,{waitUntil:'domcontentloaded',timeout:30000})
   await next.waitForTimeout(4300)
   assert.equal(new URL(next.url()).origin,site)
   assert.equal(await next.locator('#ss-catalog-choices').count(),0)
   return next
  }
  let tab=await activate(link,dest)
  log.dest=new URL(tab.url()).pathname
  const flags=async q=>q.evaluate(()=>{
   const roots=[document,document.querySelector('#ss31,#salus-public-site')?.shadowRoot].filter(Boolean)
   const labels=roots.map(e=>[...e.querySelectorAll('p,h1,h2,h3,li,a[href],button')].filter(el=>el.offsetHeight>0).map(e=>e.innerText.trim()).join(' ')).join(' ')
   return {price:/\$1,495/.test(labels),one:/one integrated SalCAPA/i.test(labels),hiring:/Ready to hire/i.test(labels),clear:document.documentElement.scrollWidth<=innerWidth+1}
  })
  log.layout=await flags(tab)
  assert(log.layout.clear)
  if(idx===0){
   const pick=tab.locator('select:visible').filter({has:tab.locator('option',{hasText:/^Investigations$/i})})
   log.picker=await pick.count()
   if(log.picker!==1){console.log('Pickers',await tab.locator('select:visible').evaluateAll(o=>o.map(v=>[v.getAttribute('aria-label'),[...v.options].map(z=>z.text).filter(z=>z.toLowerCase().includes('investigat')||z.includes('Choose'))])));throw Error('picker')}
   const value=await pick.locator('option').evaluateAll(o=>o.find(j=>j.text.trim().toLowerCase()==='investigations').value)
   await pick.selectOption(value)
   await tab.waitForTimeout(340)
   const element=tab.locator('button:visible,a:visible').filter({hasText:/^View service/i}).first()
   assert(await element.isEnabled())
   log.serviceHref=await element.getAttribute('href')
   if(log.serviceHref)assert.equal(new URL(log.serviceHref,site).pathname,'/services/investigations')
   let old=tab
   if(tab===p)tab=await activate(element,'/services/investigations')
   else{
    const wait=(await element.evaluate(n=>n.target))==='_blank'?c.waitForEvent('page',{timeout:18000}):old.waitForURL(u=>u.pathname==='/services/investigations',{timeout:25000}).then(()=>old)
    wait.catch(()=>{});await element.click({timeout:11500});tab=await wait;await tab.waitForTimeout(5500)
   }
   log.sub=new URL(tab.url()).pathname
   log.detail=await flags(tab)
   assert.equal(log.sub,'/services/investigations')
   assert(log.detail.hiring&&log.detail.clear)
  }else{assert(log.layout.price&&log.layout.one)}
  assert.equal(attempts.length,0)
  log.passed=true
 }catch(e){log.error=e.message.split('\n')[0].slice(0,116);process.exitCode=1}
 finally{console.log(JSON.stringify(log));await c.close()}
}
;(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.SALUS_TEST_CHROME})
 try{for(const width of [390,1366])await Promise.all([0,1].map(i=>flow(b,width,i)))}finally{await b.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1})