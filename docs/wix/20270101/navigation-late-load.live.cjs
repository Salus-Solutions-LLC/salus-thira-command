// Public layout checks use a new context for every address. Do not authenticate or submit.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const [engine,stage,tag]=process.argv.slice(2)
assert(['chromium','webkit','firefox'].includes(engine)&&['preview','live'].includes(stage)&&/^[a-z][a-z0-9]{0,10}$/.test(tag))
const domain='https://www.salus.solutions',pw=require('playwright'),dir=__dirname
const raw=name=>fs.readFileSync(path.join(dir,name),'utf8').replace(/\r/g,'').trim()
const rules=[raw('return-navigation-r2.html'),raw('navigation-31-r3.html'),raw('course-and-discovery-guidance-r4.html'),raw('site-footer-r9.html')]
assert(rules.every(x=>Buffer.byteLength(x)<15000))
const before=[raw('../20261231/navigation-fit.html'),raw('../20261230/layouts-free-r6.html'),raw('course-and-discovery-guidance-r3b.html'),raw('site-footer-r8.html')]
assert(before.every((x,i)=>x!==rules[i]&&x.length>260))
const destinations=['/','/about','/services','/groups','/group/airport-violence-and-recovery/discussion','/group/discovery-library-all-topics/discussion','/salintel','/contact']
const widths=engine==='chromium'?[320,390,768,1094,1366,1920]:engine==='webkit'?[375,1280]:[390,1400]
const results=path.join(dir,['targets',stage,engine,tag].join('-')+'.ndjson')
assert(!fs.existsSync(results))
const subset=process.env.SALUS_LAYOUT_SAMPLE==='yes'
const pending=destinations.flatMap((address,i)=>widths.map(w=>({i,w,address}))).filter(t=>!subset||[0,3,4].includes(t.i)&&[320,390,1366].includes(t.w))
let failed=0,stop=false,passed=0
;(async()=>{
 const b=await pw[engine].launch(engine==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 async function run(){
  while(!stop&&pending.length){
   const t=pending.shift(),{w,i,address}=t,viewport={width:w,height:876},url=domain+address
   const context=await b.newContext({...(w<600?pw.devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce',acceptDownloads:false})
   try{
    const p=await context.newPage()
    p.setDefaultTimeout(10000)
    p.on('download',d=>d.cancel())
    await p.addInitScript(()=>document.addEventListener('submit',e=>{e.stopImmediatePropagation();e.preventDefault()},true))
    let ok=false
    if(stage==='preview')await p.route(url,async r=>{
     if(r.request().method()!=='GET')return r.abort()
     const source=await r.fetch()
     let html=(await source.text()).replace(/\r/g,'')
     ok=before.every(x=>html.split(x).length===2)
     if(ok)before.forEach((x,k)=>{html=html.replace(x,()=>rules[k])})
     await r.fulfill({response:source,body:html})
    })
    const resp=await p.goto(url,{waitUntil:'domcontentloaded',timeout:48000})
    t.code=resp.status()
    if([429,503].includes(t.code))stop=true
    assert.equal(t.code,200)
    if(stage==='preview')assert(ok)
    const source=(await resp.text()).replace(/\r/g,'')
    assert(rules.every(x=>source.split(x).length===2))
    await p.locator('.head button.more').first().waitFor()
    if(i>=3&&i<=5)await p.locator(i===3?'[data-hook="social-groups-app"]':'[data-hook="group-page"]').first().waitFor()
    const stableHost=await p.locator('.head button.more:visible').first().elementHandle()
    await p.waitForTimeout(i>=3&&i<=5?4400:1500)
    const stats=await p.evaluate(()=>{
     const box=e=>e.getBoundingClientRect()
     const vis=e=>e.getClientRects().length&&box(e).height>0&&box(e).width>0&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('[inert],[hidden],[aria-hidden="true"]')
     const trim=e=>(e.innerText||e.textContent||'').trim().replace(/\s+/g,' ').slice(0,36)
     const log=e=>[trim(e),Math.round(box(e).width),Math.round(box(e).height),e.localName,e.getAttribute('data-hook')||e.closest('[data-hook]')?.getAttribute('data-hook')||'',e.parentElement?.id||'']
     const roots=[...document.querySelectorAll('#salus-public-site,#ss31')].map(e=>e.shadowRoot).filter(Boolean)
     const head=roots.flatMap(r=>[...r.querySelectorAll('.head button.more,.head .topnav a')]).filter(vis)
     const overlap=head.some((a,j)=>head.slice(j+1).some(z=>Math.min(box(a).bottom,box(z).bottom)-Math.max(box(a).top,box(z).top)>1&&Math.min(box(a).right,box(z).right)-Math.max(box(a).left,box(z).left)>1))
     const items=[...document.querySelectorAll('button,a[href],[role="button"]')].filter(vis)
     const selected=items.filter(e=>e.closest('[data-hook="about-widget"],#salus-library-context')||e.getAttribute('data-hook')==='breadcrumbButton'||e.getAttribute('data-hook')==='search-button'||/^(?:Show More|← Discovery Library)$/i.test(trim(e)))
     return {head:head.map(log),overlap,width:document.documentElement.scrollWidth-innerWidth,bounds:head.every(e=>box(e).left>=-0.5&&box(e).right<=innerWidth+1),
      selected:selected.map(log).slice(0,15),small:items.filter(e=>box(e).height<23.5&&getComputedStyle(e).display!=='inline'&&trim(e)).map(log).slice(0,8),
      clips:selected.filter(e=>box(e).right>innerWidth+1||box(e).left< -1||getComputedStyle(e).overflowX==='hidden'&&e.scrollWidth>e.clientWidth+3).map(log)}
    })
    Object.assign(t,stats)
    assert(stats.head.length&&stats.head.some(v=>v[0]==='Menu')&&stats.head.every(v=>v[2]>=44))
    assert(!stats.overlap&&stats.bounds&&stats.width<=1&&!stats.clips.length)
    assert(stats.selected.every(v=>v[2]>=24))
    if(['chromium','webkit'].includes(engine)&&[320,390,375,1366].includes(w)&&[0,3,4,5].includes(i))await p.screenshot({path:path.join(dir,['tap',stage,engine,tag,i,w].join('-')+'.jpg'),quality:77,fullPage:false,timeout:13500})
    const menu=p.locator('.head button.more:visible').first()
    t.sameButton=await stableHost.evaluate(n=>n.isConnected)
    await menu.focus()
    await menu.press('Enter')
    await p.locator('#allnav:visible').first().waitFor()
    assert.equal(await menu.getAttribute('aria-expanded'),'true')
    const origin=await menu.elementHandle()
    const box=p.locator('#allnav input:visible').first()
    await box.fill('ser')
    const initial=await box.elementHandle()
    await p.waitForTimeout(i>=3&&i<=5?700:2300)
    assert(await origin.evaluate(n=>n.isConnected&&n.getAttribute('aria-expanded')==='true'),'menu stays open')
    assert(await initial.evaluate(n=>n.isConnected&&n.value==='ser'&&n.matches(':focus')),'menu search remains focused')
    await p.keyboard.press('Escape')
    await p.locator('#allnav:visible').first().waitFor({state:'hidden'})
    assert.equal(await menu.getAttribute('aria-expanded'),'false')
    await p.waitForTimeout(350)
    await p.locator('.head button.more:focus').first().waitFor({state:'visible',timeout:1200})
    await p.waitForTimeout(1150)
    await p.locator('.head button.more:focus').first().waitFor({state:'visible',timeout:1400})
    assert(await menu.evaluate(e=>e.matches(':focus')&&e.getRootNode().activeElement===e))
    assert(await origin.evaluate(n=>n.isConnected&&n.matches(':focus')),'same button focused')
    passed++
    t.pass=true
   }catch(e){failed++;t.error=e.message.split('\n').filter(Boolean)[0].slice(0,140);t.line=String(e.stack).split('\n').filter(x=>x.includes('.cjs:')).map(x=>x.split('.cjs:').at(-1))[0]}
   finally{fs.appendFileSync(results,JSON.stringify(t)+'\n');await context.close()}
  }
 }
 try{await Promise.all([run(),run()])}finally{await b.close()}
 console.log(engine,stage,tag,{failed,passed,stop})
 if(failed||stop||!passed)process.exitCode=1
})().catch(e=>{console.error(e.name,e.message.slice(0,100));process.exitCode=1})
