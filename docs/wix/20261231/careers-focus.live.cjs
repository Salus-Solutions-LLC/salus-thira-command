'use strict'
// Run in an empty output directory. Dependencies match careers.live.cjs.
// node careers-focus.live.cjs preview chromium check directory-1024 directory-1280
// Use live for the published source. No form entries, link activations or chat messages.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const pw = require('playwright')
require('./careers-focus.test.cjs')
const read = n=>fs.readFileSync(path.join(__dirname,'careers-r'+n+'.html'),'utf8').replace(/\r/g,'').trim()
const [old,css] = [read(1),read(2)]
const [mode,engine,label,...cases] = process.argv.slice(2)
assert(['preview','live'].includes(mode))
assert(['chromium','firefox','webkit'].includes(engine))
assert(/^[a-z0-9]+$/.test(label))
const target='careers-focus-'+engine+'-'+label+'.ndjson'
assert(!fs.existsSync(target))
const tasks=cases.length?cases:['directory-1024','directory-1280']
assert(new Set(tasks).size===tasks.length)
const outputs=[]
const sizes=/^(directory|listing)-(320|390|768|960|1024|1280|1366|1920)$/
assert(tasks.every(k=>sizes.test(k)))
const site='https://www.salus.solutions'
async function inspect(b,id) {
  const [,kind,raw]=sizes.exec(id)
  const url=site+(kind==='directory'?'/opportunities':'/opportunites/commissioned-security-officers-in-chicago')
  const width=Number(raw)
  const ctx=await b.newContext({...(width<500?pw.devices['iPhone 13']:{}),viewport:{width,height:842},
    reducedMotion:'reduce',deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false})
  const p=await ctx.newPage()
  const rec={id,mode,engine,began:new Date().toISOString(),status:0,errors:[],blocked:0,steps:[],ok:false}
  p.on('pageerror',e=>rec.errors.push(e.name))
  p.setDefaultTimeout(16000)
  try{
    await ctx.addInitScript(()=>{
      window.focusAudit=0
      document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.focusAudit++},true)
      document.addEventListener('play',e=>{e.target.pause();window.focusAudit++},true)
    })
    await ctx.route('**/*',async h=>{
      const r=h.request()
      if(!r.isNavigationRequest())return h.continue()
      if(r.method()!=='GET'||r.frame()===p.mainFrame()&&r.url()!==url){
        rec.blocked++
        return h.abort()
      }
      if(mode==='live'||r.frame()!==p.mainFrame())return h.continue()
      const response=await h.fetch({maxRedirects:0})
      if(response.status()!==200)return h.fulfill({response})
      const body=(await response.text()).replace(/\r/g,'')
      if(body.split(old).length!==2||body.includes(css))return h.abort()
      return h.fulfill({response,body:body.replace(old,()=>css)})
    })
    const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:45000})
    rec.status=r.status()
    assert.equal(rec.status,200)
    const page=(await r.text()).replace(/\r/g,'')
    rec.copies=[page.split(css).length-1,page.split(old).length-1]
    assert.deepEqual(rec.copies,[1,0])
    const host=p.locator('#sc31:not(.pending)')
    await host.waitFor()
    await p.waitForTimeout(4100)
    // Wix may still be swapping its list. Record this and require the final, single active view.
    rec.hydrating = (await host.count())===0
    await host.waitFor({state:'visible',timeout:6500})
    assert.equal(await host.count(),1)
    const controls=host.locator(':is(a[href],button,select,input,summary):visible')
    const count=await controls.count()
    assert.equal(count,kind==='directory'?18:4)
    rec.chat=await p.locator('iframe[title="Wix Chat"]:visible').count()
    for(let j=0;j<count;j++){
      const el=controls.nth(j)
      if(j===0)await el.focus()
      else await p.keyboard.press('Tab')
      let tab=await el.evaluate(e=>e===document.activeElement)
      // Some platforms use a shorter native Tab order. Also check each link with explicit focus.
      if(!tab)await el.focus()
      await p.waitForTimeout(110)
      const point=await el.evaluate(e=>{
        const c=getComputedStyle(e)
        const box=e.getBoundingClientRect()
        const visible=document.elementFromPoint(box.left+box.width/2,box.top+box.height/2)
        const gap=Math.max(0,parseFloat(c.outlineWidth)||0)+Math.max(0,parseFloat(c.outlineOffset)||0)
        const launcher=Array.from(document.querySelectorAll('iframe[title="Wix Chat"]'))
          .map(f=>f.getBoundingClientRect()).filter(f=>f.width>20&&f.height>20)
        const hit=launcher.some(f=>f.left<box.right+gap&&f.right>box.left-gap&&f.top<box.bottom+gap&&f.bottom>box.top-gap)
        return {focus:document.activeElement===e,hit,margin:c.scrollMarginBottom,top:c.scrollMarginTop,
          center:!!visible&&e.contains(visible),outline:gap,inside:box.left>=-1&&box.right<=innerWidth+1,
          activated:window.focusAudit,overflow:document.documentElement.scrollWidth-innerWidth}
      })
      rec.steps.push({tab,...point})
      assert(point.focus&&point.inside&&point.center&&!point.hit&&point.overflow<=1&&!point.activated)
      assert.equal(point.margin,'108px')
      assert.equal(point.top,'108px')
    }
    assert.equal(rec.blocked,0)
    assert.equal(p.url(),url)
    assert.equal(ctx.pages().length,1)
    assert.deepEqual(rec.errors,[])
    rec.ok=true
  }catch(e){
    rec.error=String(e.message).split('\n').slice(0,3).join(' ').slice(0,120)
    rec.line=e.stack.match(/\.cjs:(\d+)/)?.[1]
  }finally{await ctx.close()}
  rec.end=new Date().toISOString()
  fs.appendFileSync(target,JSON.stringify(rec)+'\n')
  console.log(id,rec.ok,rec.chat,rec.steps.length,rec.line)
  return rec
}
;(async()=>{
  const b=await pw[engine].launch({headless:true,...engine==='chromium'?{args:['--mute-audio'],executablePath:process.env.SALUS_TEST_CHROME}:{}})
  try{for(const id of tasks){
    const r=await inspect(b,id)
    outputs.push(r)
    if([403,429,503].includes(r.status))break
  }}finally{await b.close()}
  assert.equal(outputs.filter(r=>r.ok).length,tasks.length)
})().catch(e=>{console.error(String(e.message).slice(0,120));process.exitCode=1})