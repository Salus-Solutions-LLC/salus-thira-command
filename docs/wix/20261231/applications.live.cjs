'use strict'
// With Playwright available, run this file with preview or live, browser, run label, then optional cases.
// Example: node applications.live.cjs preview chromium review individual-390 partner-1366
// Only open public pages in a clean context. Do not type, upload or submit anything.
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const pw = require('playwright')
require('./applications.test.cjs')
const [mode,engine,tag,...cases]=process.argv.slice(2)
assert(['native','preview','live'].includes(mode)&&['chromium','webkit','firefox'].includes(engine))
assert(/^[a-z0-9-]+$/.test(tag))
const out='application-view-'+engine+'-'+tag+'.ndjson'
assert(!fs.existsSync(out))
const markup=fs.readFileSync(path.join(__dirname,'applications-r1.html'),'utf8').replace(/\r/g,'').trim()
const paths=['/apply-now','/apply-now/partnerwithsalus']
const origin='https://www.salus.solutions'
const names=['individual','partner']
const requested=cases.length?cases:['individual-390','partner-390','individual-1366','partner-1366']
assert(new Set(requested).size===requested.length)
function inspect(i){
 const visible=n=>n.getBoundingClientRect().height>0&&getComputedStyle(n).visibility==='visible'
 const inScreen=n=>{const r=n.getBoundingClientRect();return r.width>0&&r.left>=-1&&r.right<=innerWidth+1}
 const rect=n=>n.getBoundingClientRect()
 const main=document.querySelector('main')
 const front=document.querySelector('#ss31,#salus-public-site')?.shadowRoot
 const intro=front?.querySelector('#ssRoute')
 const form=main?.querySelector('form')
 if(!form||!intro||!main)return {pending:true}
 const end=main.querySelector('#saEnd31')
 const links=n=>n?[...n.querySelectorAll('a[href]')].filter(visible):[]
 const active=[...links(intro),...links(main)]
 const tiny=e=>e.textContent.replace(/[\s\u200b]+/g,' ').trim()
 const labels=[...form.querySelectorAll('label,legend')].filter(visible).map(tiny).filter(Boolean)
 // Compare the public control structure only. Wix can mount a hidden textarea later.
 const list=[...form.querySelectorAll('input:not([type=hidden]),textarea,select,button')]
 const auxiliary=list.filter(el=>el.tagName==='TEXTAREA'&&el.getBoundingClientRect().height===0&&el.getBoundingClientRect().width===0)
 const controls=list.filter(el=>!auxiliary.includes(el)).map(n=>n.tagName.toLowerCase()+'-'+(n.getAttribute('type')||'default'))
 const questions=labels.map(x=>x.replace('Salus THIRA','SalTHIRA™').replace("Mark your orgnizaton's capilities","Select your organization's capabilities"))
 const city=[...form.querySelectorAll('label')].find(e=>tiny(e)==='City')
 const whole=rect(form)
 const target=intro.querySelector('h2')
 const meta=n=>document.querySelector(n)?.getAttribute('content')
 const footer=[...document.querySelectorAll('*')].map(e=>e.shadowRoot?.querySelector('.sf')).find(n=>n&&visible(n))
 const submit=[...form.querySelectorAll('button')].filter(n=>tiny(n)==='Submit'&&visible(n))
 const h=main.querySelector('h1')
 return {
  title:document.title,address:location.href,canonical:document.querySelector('link[rel=canonical]')?.href,desc:meta('meta[name=description]'),
  intro:tiny(target),count:main.querySelectorAll('form').length,header:main.querySelectorAll('[data-app31]').length,
  controls,questions,unrenderedTextarea:auxiliary.length,spelling:labels.includes(i?"Select your organization's capabilities":"SalTHIRA™"),
  footer:footer?.querySelectorAll('a[href]').length,
  nav:active.map(n=>n.pathname),outside:active.filter(n=>n.origin!==location.origin).length,
  safe:active.every(n=>rect(n).bottom<=whole.top+1||rect(n).top>=whole.bottom-1),
  taps:active.every(n=>inScreen(n)&&rect(n).height>=43.9&&getComputedStyle(n).textDecorationLine==='none'),
  city:!!city&&visible(city)&&inScreen(city),
  components:!!h&&!visible(h)&&target?.getAttribute('aria-level')==='1'&&intro?.dataset.intro31===location.pathname.slice(1),
  endGap:end?Math.round(rect(end).top-whole.bottom):null,
  startGap:Math.round(whole.top-rect(intro).bottom),overflow:document.documentElement.scrollWidth-innerWidth,
  widths:inScreen(form)&&inScreen(intro)&&inScreen(target),
  action:submit.length===1&&inScreen(submit[0]),submit:window.formSubmitCount,
  details:tiny(intro.querySelector('details summary')),height:Math.round(whole.height)
 }
}
async function check(browser,id){
 const [kind,size]=id.split('-'),i=names.indexOf(kind),width=Number(size)
 assert(i>=0&&[320,375,390,430,768,1024,1366,1920].includes(width))
 const target=origin+paths[i]
 const ctx=await browser.newContext({...(width<980?pw.devices['iPhone 13']:{}),viewport:{width,height:860},deviceScaleFactor:1,reducedMotion:'reduce',serviceWorkers:'block',acceptDownloads:false})
 const page=await ctx.newPage()
 page.setDefaultTimeout(14000)
 const r={id,mode,engine,width,at:new Date().toISOString(),blocked:0,errors:[],ok:false}
 try{
  page.on('pageerror',err=>r.errors.push(err.name))
  await ctx.addInitScript(()=>{
   window.formSubmitCount=0
   document.addEventListener('submit',event=>{event.preventDefault();event.stopImmediatePropagation();window.formSubmitCount++},true)
   document.addEventListener('play',event=>event.target.pause(),true)
  })
  await ctx.route('**/*',async route=>{
   const req=route.request()
   if(!req.isNavigationRequest())return route.continue()
   if(req.method()!=='GET'){r.blocked++;return route.abort()}
   if(req.frame()!==page.mainFrame())return route.continue()
   if(req.url()!==target){r.blocked++;return route.abort()}
   if(mode!=='preview')return route.continue()
   const res=await route.fetch({maxRedirects:0})
   if(res.status()!==200)return route.fulfill({response:res})
   const html=(await res.text()).replace(/\r/g,'')
   if(html.includes(markup)||html.split('</body>').length!==2)return route.abort()
   await route.fulfill({response:res,body:html.replace('</body>',()=>markup+'</body>')})
  })
  const response=await page.goto(target,{waitUntil:'domcontentloaded',timeout:45000})
  r.status=response.status()
  assert.equal(r.status,200)
  const raw=(await response.text()).replace(/\r/g,'')
  r.source=raw.split(markup).length-1
  assert.equal(r.source,Number(mode!=='native'))
  await page.waitForTimeout(4200)
  // Wix may defer the form until the visitor reaches it on a short screen.
  async function reachForm(){
   await page.evaluate(()=>scrollTo({top:400,behavior:'instant'}))
   await page.locator('main form').waitFor()
   if(mode!=='native')await page.locator('#saEnd31').waitFor({state:'attached'})
  }
  await reachForm()
  await page.locator('#ssRoute h2').first().waitFor()
  await page.locator('.sf').first().waitFor()
  async function nextLink(first,other){
   await first.focus()
   const selected=el=>el===el.getRootNode().activeElement
   assert(await first.evaluate(selected),'first anchor')
   assert(await other.evaluate(el=>el.tabIndex===0&&el.hasAttribute('href')),'native link')
   await page.keyboard.press('Tab')
   let key='Tab'
   if(!await other.evaluate(selected)&&engine==='webkit'){
    await first.focus()
    await page.keyboard.press('Alt+Tab')
    key='Alt+Tab'
   }
   if(!await other.evaluate(selected)&&engine==='webkit'){
    await other.focus()
    await other.evaluate(el=>{
     el.addEventListener('click',ev=>{ev.preventDefault();ev.stopImmediatePropagation();el.dataset.testKey='ok'},{once:true,capture:true})
    })
    await page.keyboard.press('Enter')
    assert(await other.evaluate(el=>el.dataset.testKey==='ok'),'keyboard activation')
    key='Focused anchor and Enter'
   }
   assert(await other.evaluate(selected),'next anchor')
   assert(await other.evaluate(el=>getComputedStyle(el).outlineStyle!=='none'),'focus style')
   return key
  }
  if(mode!=='native'){
   const top=page.locator('#ssRoute nav a').first()
   r.topKey=await nextLink(top,page.locator('#ssRoute nav a').nth(1))
   const more=page.locator('#ssRoute details summary')
   await more.focus()
   await page.keyboard.press('Enter')
   assert(await more.evaluate(el=>el.parentElement.open))
   await page.keyboard.press('Enter')
   assert(await more.evaluate(el=>!el.parentElement.open))
   r.keyboard=true
  }
  for(let step=0;step<30;step++){
   const edge=await page.evaluate(()=>{
    scrollBy({top:610,behavior:'instant'})
    return document.documentElement.scrollHeight-scrollY-innerHeight
   })
   await page.waitForTimeout(110)
   if(edge<2)break
  }
  await page.waitForTimeout(320)
  for(let t=0;t<4;t++){
   await page.evaluate(()=>scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
   await page.waitForTimeout(240)
   r.distance=await page.evaluate(()=>document.documentElement.scrollHeight-scrollY-innerHeight)
   if(r.distance<3)break
  }
  assert(r.distance<3,'end')
  await reachForm()
  await page.waitForTimeout(600)
  const info=await page.evaluate(inspect,i)
  r.bottom=true
  const {controls,questions,desc,...evidence}=info
  r.view=evidence
  assert(!info.pending&&info.count===1&&info.address===target&&info.canonical===target&&info.title&&desc,'identity')
  assert(!info.submit&&!info.outside&&info.overflow<=1&&info.city&&info.action,'form or city')
  assert.equal(info.footer,26)
  assert(controls.length>15&&questions.length>15)
  r.agreement={controls,questions,desc}
  if(mode!=='native'){
   assert(info.header===1&&info.widths&&info.components&&info.spelling,'presentation')
   assert.deepEqual(info.nav,['/opportunities',paths[1-i],'/opportunities','/about','/deepdiveintosalus'])
   assert(info.safe&&info.taps&&info.endGap>=8&&info.endGap<70&&info.startGap>=0&&info.startGap<80,'positions')
   assert.equal(info.details,'Before you apply')
   const item=page.locator('#saEnd31 a').first()
   r.endKey=await nextLink(item,page.locator('#saEnd31 a').nth(1))
  }
  assert.equal(r.blocked,0)
  assert.deepEqual(r.errors,[])
  r.ok=true
 }catch(e){r.error=e.message.split('\n')[0].slice(0,120);r.line=e.stack.match(/\.cjs:(\d+)/)?.[1]}
 finally{await ctx.close()}
 r.end=new Date().toISOString()
 fs.appendFileSync(out,JSON.stringify(r)+'\n')
 console.log(r.id,r.ok,r.view?.startGap,r.view?.endGap,r.line,r.error)
 return r
}
;(async()=>{
 const b=await pw[engine].launch({headless:true,...engine==='chromium'?{args:['--mute-audio'],executablePath:process.env.SALUS_TEST_CHROME}:{}})
 let passed=0
 try{
  for(const id of requested){
   const x=await check(b,id)
   if(x.ok)passed++
   if([403,429,503].includes(x.status))break
  }
 }finally{await b.close()}
 assert.equal(passed,requested.length)
})().catch(e=>{console.error(e.message.slice(0,100));process.exitCode=1})
