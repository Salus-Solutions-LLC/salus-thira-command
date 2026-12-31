'use strict'
// With Playwright installed, run from an empty output directory. For example,
// node salus-tools.live.cjs preview chromium review 1-1366 2-390
// "preview" substitutes only the matching public templates in an isolated browser.
// "live" reads the served response without any substitutions. Never submit forms.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const pw = require('playwright')
const pairs = require('./salus-tools.test.cjs')
const [mode,browser,tag,...ids] = process.argv.slice(2)
assert(['live','preview'].includes(mode))
assert(['chromium','firefox','webkit'].includes(browser))
const paths = ['','how-salus-works','salcapa','salintel','salthira','salops',
  'level-1a-assessment','services','protection-advisor','deepdiveintosalus','about','contact']
const folder = 'service-'+mode+'-'+tag+'-'+browser+'-'
const rows = folder+'log.ndjson'
assert(/^[a-z0-9]+$/.test(tag)&&!fs.existsSync(rows)&&ids.length&&new Set(ids).size===ids.length)
assert(ids.every(k=>/^(?:[0-9]|1[01])-(?:390|1366|683|320|1024|768)$/.test(k)))
const origin = 'https://www.salus.solutions'
const rendered = [
  'Salus Solutions designed and built four tools',
  'Salus Solutions designed and built four tools',
  'Salus Solutions provides SalCAPA™ physical security consulting.',
  'Salus Solutions built SalINTEL™ for protective intelligence.',
  'Salus Solutions built SalTHIRA™ for threat and hazard identification and risk assessment.',
  'Salus Solutions built SalOPS™ to plan and carry out protective operations.'
]
const source = pairs.map(({first,next})=>next==='exercise-r10.html'?
  first.replace('gap:20px}}\n#ssExercise','gap:20px}} \n#ssExercise'):first)
const count = (s,p)=>s.split(p).length-1
async function visit(b,id){
  const [i,width] = id.split('-').map(Number)
  const url = origin+'/'+paths[i]
  const viewport = {width,height:width===683?420:868}
  const c = await b.newContext({...(width<500?pw.devices['iPhone 13']:{}),viewport,screen:viewport,
    serviceWorkers:'block',reducedMotion:'reduce',deviceScaleFactor:1,acceptDownloads:false})
  const p = await c.newPage()
  const r = {id,at:new Date().toISOString(),url,mode,browser,ok:false,blocked:0,errors:[]}
  p.setDefaultTimeout(19000)
  const name = folder+id
  const photo = label=>p.screenshot({path:name+'-'+label+'.jpg',quality:88,animations:'disabled'})
  try{
    p.on('pageerror',e=>r.errors.push(e.name))
    await c.addInitScript(()=>{
      window.serviceActivity = 0
      document.addEventListener('submit',e=>{
        e.preventDefault()
        e.stopImmediatePropagation()
        window.serviceActivity++
      },true)
      document.addEventListener('play',e=>{e.target.pause();window.serviceActivity++},true)
    })
    await c.route('**/*',async route=>{
      const q = route.request()
      if(!q.isNavigationRequest())return route.continue()
      if(q.method()!=='GET'||(q.frame()===p.mainFrame()&&q.url()!==url)){
        r.blocked++
        return route.abort()
      }
      if(q.frame()!==p.mainFrame()||mode==='live')return route.continue()
      try{
        const response = await route.fetch({maxRedirects:0})
        r.status = response.status()
        if(r.status!==200)return route.abort()
        let body = (await response.text()).replace(/\r/g,'')
        r.base = source.map(old=>count(body,old))
        if(!r.base.every(n=>n===1))return route.abort()
        pairs.forEach(({current},j)=>{body=body.replace(source[j],()=>current)})
        return route.fulfill({response,body})
      }catch(e){r.transport=e.name;return route.abort()}
    })
    const response = await p.goto(url,{waitUntil:'domcontentloaded',timeout:45000})
    r.status = response.status()
    assert.equal(r.status,200)
    const raw = (await response.text()).replace(/\r/g,'')
    r.sources = pairs.map(({current})=>count(raw,current))
    assert(r.sources.every(n=>n===1),'templates missing or duplicated')
    assert(source.every(old=>!raw.includes(old)),'old copy remains')
    const root = p.locator('#salus-public-site,#ss31')
    await root.waitFor({state:'attached'})
    const selector = i===0?'#work p:first-of-type':i===5?'.lead':'#ssRoute .lead'
    const lead = root.locator(selector)
    if(i===0){
      const open = root.locator('summary').filter({hasText:/^How Salus works$/i})
      await open.first().waitFor()
      if(!await open.first().evaluate(el=>el.parentElement.open))await open.first().click()
    }
    if(i<6){
      await lead.first().waitFor()
      await p.waitForFunction(({selector,text})=>{
        const shadow = document.querySelector('#salus-public-site,#ss31')?.shadowRoot
        return shadow?.querySelector(selector)?.textContent.includes(text)
      },{selector,text:rendered[i]})
    }
    await p.waitForLoadState('load')
    await p.waitForFunction(()=>performance.now()>=9200)
    if(i<6)await root.locator('audio').first().waitFor({state:'attached'})
    await p.evaluate(async()=>{await document.fonts.ready})
    if(i===0){
      const open = root.locator('summary').filter({hasText:/^How Salus works$/i}).first()
      if(!await open.evaluate(el=>el.parentElement.open))await open.click()
    }
    if(i===0)await lead.first().evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}))
    if(i<6){
      const text = (await lead.first().innerText()).trim()
      assert(text.includes(rendered[i]),'missing service statement')
      if(i<2)assert(/standalone product.*team/.test(text))
      if(i>=2)assert(/on (its|their) own/.test(text))
      await lead.first().waitFor()
      r.first = text
      r.layout = await lead.first().evaluate(el=>{
        const box=el.getBoundingClientRect(),s=getComputedStyle(el)
        return {width:box.width,height:box.height,font:s.fontFamily,size:parseFloat(s.fontSize),
          inside:box.left>=-1&&box.right<=innerWidth+1&&el.scrollWidth<=el.clientWidth+2&&el.scrollHeight<=el.clientHeight+2}
      })
      assert(r.layout.inside&&r.layout.size>=16,'lead outside its column')
    }
    await photo('lead')
    if(i===0){
      const block = root.locator('#work')
      assert((await block.innerText()).includes('SalCAPA™ physical security consulting'))
      const expanded = root.locator('#services .three11')
      if(await expanded.count()){
        assert((await root.locator('#services').innerText()).includes('SalCAPA™ physical security consulting'))
        r.explanation = 'full'
      }else{
        const compact = block.locator('.ssRiskPurpose')
        assert.match(await compact.innerText(),/SalINTEL™ checks.*SalTHIRA™ identifies.*SalOPS™ rehearses/)
        assert.equal(await compact.locator('a').getAttribute('href'),'/salthira')
        r.explanation = 'compact'
      }
      await block.evaluate(el=>el.scrollIntoView({block:'start',behavior:'instant'}))
      await photo('drill')
    }
    if(i===1||i===2){
      // Wix loads the lower page when a visitor approaches it on a phone.
      for(let step=0;step<5;step++){
        await p.evaluate(()=>window.scrollBy({top:Math.floor(innerHeight*0.62),behavior:'instant'}))
        await p.waitForTimeout(315)
        if(await p.locator('main h1').count())break
      }
      await p.waitForFunction(i=>{
        const native=document.querySelector('main')
        return native&&(i===1?native.textContent.includes('SalINTEL™'):native.textContent.includes('Your priorities'))
      },i)
    }
    if(i===2){
      const example = root.locator('#ssRoute .purpose29 summary')
      assert.equal(await example.count(),1)
      if(await example.count()){
        if(!await example.first().evaluate(e=>e.parentElement.open))await example.first().click()
        const detail=root.locator('#ssRoute .purpose29')
        await detail.first().evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}))
        r.example = (await detail.first().innerText()).includes('12 contractors')
        assert(r.example)
        await photo('drill')
      }
      const title = p.locator('main #comp-mtluevgc1 h1')
      await title.waitFor()
      assert.equal((await title.innerText()).trim(),'Your priorities')
      await title.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}))
      await photo('priorities')
    }
    await p.evaluate(async()=>{
      for(let j=0;j<52;j++){
        window.scrollBy({top:600,behavior:'instant'})
        await new Promise(resolve=>setTimeout(resolve,90))
        if(innerHeight+scrollY>=document.documentElement.scrollHeight-2)break
      }
    })
    await p.waitForTimeout(540)
    if(i===1||i===2)await p.waitForFunction(i=>{
      const main=document.querySelector('main')
      return main&&(i===1?main.textContent.includes('SalINTEL™'):main.textContent.includes('Your priorities'))
    },i)
    if(i<6)await root.locator('audio').first().waitFor({state:'attached'})
    r.final = await p.evaluate(()=>{
      const root = document.querySelector('#salus-public-site,#ss31').shadowRoot
      const main = document.querySelector('main')
      const summary = [root,main].filter(Boolean).map(n=>Array.from(n.querySelectorAll('p,h1,h2,h3,h4,.title,.lead,.eyebrow'))
        .map(v=>v.textContent.trim()).join('\n')).join('\n')
      const links = [root,main].filter(Boolean).flatMap(n=>Array.from(n.querySelectorAll('a[href]')))
      const audio = [root,main].filter(Boolean).flatMap(n=>Array.from(n.querySelectorAll('audio')))
      return {activity:window.serviceActivity,overflow:document.documentElement.scrollWidth-innerWidth,
        title:document.title,canonical:document.querySelector('link[rel=canonical]')?.href,
        old:/SalCAPA™ is (?:your|the shared) dashboard|^Your dashboard$/im.test(summary),
        memberLogin:links.some(a=>a.hostname==='salcapa.salus.solutions'),
        audio:audio.length,paused:audio.every(a=>a.paused),
        reports:/one integrated SalCAPA™ report/.test(summary),
        roles:['SalCAPA™','SalINTEL™','SalTHIRA™','SalOPS™'].map(k=>summary.includes(k)),
        physical:summary.includes('SalCAPA™ physical security consulting'),
        method:summary.includes('Collect · Analyze · Prioritize · Act'),
        active:summary.includes('Salus Solutions designed and built four tools'),
        action:summary.includes('Common Operating Picture'),
        controls:links.length}
    })
    assert.equal(p.url(),url)
    assert(!r.blocked&&!r.final.activity&&r.final.paused&&r.final.overflow<=1&&r.final.controls&&r.final.canonical)
    assert.equal(r.final.canonical.replace(/\/$/,''),url.replace(/\/$/,''))
    assert(!r.final.old)
    if(i===0||i===1)assert(r.final.active&&r.final.roles.every(Boolean))
    if(i===0||i===2)assert(r.final.physical&&r.final.method)
    if(i===0||i===6)assert(r.final.reports)
    if(i===5)assert(r.final.action)
    if(i<6)assert(r.final.audio&&r.final.memberLogin)
    assert.deepEqual(r.errors,[])
    r.ok = true
  }catch(e){
    r.error = e.message.split('\n')[0].slice(0,100)
    r.line = e.stack.match(/\.cjs:(\d+)/)?.[1]
  }finally{await c.close()}
  r.end = new Date().toISOString()
  fs.appendFileSync(rows,JSON.stringify(r)+'\n')
  console.log(id,r.ok,r.line||'',r.error||'')
  return r
}
;(async()=>{
  const opts={headless:true}
  if(browser==='chromium'){
    opts.args=['--mute-audio']
    if(process.env.SALUS_TEST_CHROME)opts.executablePath=process.env.SALUS_TEST_CHROME
  }
  const b=await pw[browser].launch(opts)
  let passed=0
  try{for(const id of ids){
    const r=await visit(b,id)
    if(r.ok)passed++
    if([403,429,503].includes(r.status)||r.base&&!r.base.every(n=>n===1))break
  }}finally{await b.close()}
  assert.equal(passed,ids.length)
})().catch(e=>{console.error(e.message.slice(0,100));process.exitCode=1})
