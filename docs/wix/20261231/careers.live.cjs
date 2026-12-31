'use strict'
// Playwright. Example: node careers.live.cjs preview chromium review directory-390 directory-1366
// Replace preview with live to check public HTML without substitutions. To include a detail
// page, append its public Wix slug, a hyphen and a width. No job content or personal data is logged.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const pw = require('playwright')
require('./careers.test.cjs')
const [mode, engine, tag, ...requested] = process.argv.slice(2)
assert(['preview','live'].includes(mode) && ['chromium','firefox','webkit'].includes(engine))
assert(/^[a-z0-9-]+$/.test(tag))
const output = 'careers-'+engine+'-'+tag+'.ndjson'
assert(!fs.existsSync(output))
const source = name=>fs.readFileSync(path.join(__dirname,name+'.html'),'utf8').replace(/\r/g,'').trim()
const older = source('about-links-r2')
const current = source('about-links-r3')
const addition = source('careers-r1')
const origin = 'https://www.salus.solutions'
const selected = requested.length ? requested : ['directory-1366']
assert(selected.length===new Set(selected).size)
const items = selected.map(id=>{
  const match = /^([a-z0-9]+(?:-[a-z0-9]+)*)-(320|375|390|430|768|1024|1366|1440|1920)$/.exec(id)
  assert(match,'public job slug and viewport required')
  const width = Number(match[2])
  const index = ['directory','trailing'].includes(match[1])
  assert(width>=1024 || engine!=='firefox')
  return {id,index,width,route:index?'/opportunities'+(match[1]==='trailing'?'/':''):'/opportunites/'+match[1]}
})
function measure(index){
  const panel = document.querySelector('main #sc31')
  const room = document.getElementById(index?'Containerxlowr':'Containerkzmnj')
  const route = document.querySelector('#ss31')?.shadowRoot?.querySelector('#ssRoute')
  const all = (el,s)=>[...el.querySelectorAll(s)]
  const plain = s=>(s||'').replace(/[\s\u200b\ufeff]+/g,' ').trim()
  const get = (node,s)=>plain(node.querySelector(s)?.textContent)
  const box = e=>e.getBoundingClientRect()
  const vis = e=>!!e && box(e).width>0 && box(e).height>0 && getComputedStyle(e).visibility!=='hidden'
  const content = el=>{
    const copy = el.cloneNode(true)
    for(const br of all(copy,'br')) br.replaceWith(' ')
    for(const a of all(copy,'style,script')) a.remove()
    return plain(copy.textContent)
  }
  const link = a=>a.origin===location.origin && !a.hash && !a.search ? a.pathname : 'unexpected'
  const matches = (a,b)=>a.length===b.length && a.every((t,i)=>t===b[i])
  const result = {
    one:all(document,'main #sc31').length===1 && all(document,'main h1').filter(vis).length===1,
    native:!!room && !vis(room) && !!route && !vis(route),
    intro:get(panel,'.lead')!=='' && content(panel).includes(get(route,'h2')) && content(panel).includes(get(route,'p')),
    headings:all(panel,'h1,h2,h3').every(el=>{
      const s = getComputedStyle(el)
      return s.fontFamily.includes('Segoe UI') && parseFloat(s.fontSize)>=({H1:30,H2:23,H3:21})[el.tagName] &&
        ['rgb(36, 91, 128)','rgb(33, 89, 121)'].includes(s.color)
    }),
    paragraphs:all(panel,'p:not(.meta,.where)').filter(vis).every(el=>{
      const s = getComputedStyle(el)
      return s.fontFamily.includes('Georgia') && parseFloat(s.fontSize)>=17 && s.color==='rgb(30, 36, 46)'
    }),
    bounds:document.documentElement.scrollWidth<=innerWidth+1 && all(panel,'a,input,button,select,p,h1,h2,h3,summary').filter(vis)
      .every(el=>box(el).left>=-1 && box(el).right<=innerWidth+1 && el.scrollWidth<=el.clientWidth+2),
    targets:all(panel,'a,input,select,button').filter(vis).every(el=>box(el).height>=43.9 && getComputedStyle(el).textDecorationLine==='none'),
    samePage:all(panel,'a').every(a=>link(a)!=='unexpected' && !a.target && plain(a.textContent)),
    noForm:!window.careerSubmission && !panel.querySelector('form') && !document.querySelector('input[type=password]'),
    title:!!document.title && !!document.querySelector('link[rel=canonical]')?.href
  }
  const urls = all(panel,'a').map(link)
  if(index){
    const indexRows = all(room,'#comp-lengwrdq1 [role=listitem]')
    const cards = all(panel,'.card')
    const original = indexRows.map(e=>[get(e,'h3'),get(e,'h4'),link(e.querySelector('a'))].join('|'))
    const shown = cards.map(e=>[get(e,'h3'),get(e,'.where'),link(e)].join('|'))
    result.roles = original.length>0 && matches(original,shown) && new Set(shown).size===original.length
    result.destinations = matches([...all(room,'a[href]').map(link)].sort(),urls.sort())
    result.guidance = ['#comp-mtjb3a34','#comp-mtjb5091','#comp-lq413joc','#comp-lq414ccb']
      .every(s=>content(panel).includes(get(room,s)))
    result.paths = panel.querySelector('.actions .main')?.pathname==='/apply-now' &&
      panel.querySelector('.actions .go:not(.main)')?.pathname==='/apply-now/partnerwithsalus'
  } else {
    const raw = suffix=>room.querySelector('#comp-lengw'+suffix)
    result.headline = [['qzn1','h1'],['qzr2','.where'],['qzt','.meta'],['qzu','aside p:last-of-type']].every(([id,s])=>content(raw(id))===get(panel,s))
    const source = ['r041','r062','r014','r023','r09','r0a2'].map(id=>content(raw(id))).join(' ')
    const presented = all(panel,'.body > p,.body > h2').map(content).join(' ')
    result.allDetails = plain(source)===plain(presented) && all(panel,'.body h2').length===3
    result.paths = matches(urls,['/opportunities','/apply-now','/apply-now','/opportunities']) &&
      link(room.querySelector('#comp-lq42cj8o a'))==='/apply-now'
  }
  result.notPending=!panel.classList.contains('pending')
  result.nativePopulated=room.querySelector('a[href]')!==null
  return {failed:Object.keys(result).filter(k=>!result[k]),checks:Object.keys(result).length,
    cards:all(panel,'.card').length,visibleLinks:urls.length,phone:document.body.classList.contains('device-mobile-optimized'),
    dimensions:[innerWidth,Math.round(box(panel).width),Math.round(box(panel).height)]}
}

async function filters(p){
  const panel = p.locator('main #sc31')
  const list = panel.locator('.card:visible'), n = await list.count()
  const input = panel.locator('input'), places = panel.locator('select')
  assert(n>0 && await panel.locator('output').innerText()===n+' of '+n+' listings')
  const names = await panel.locator('h3').allTextContents()
  const locations = await panel.locator('.where').allTextContents()
  const options = await places.locator('option').allTextContents()
  assert.deepEqual(options.slice(1),[...new Set(locations)].sort())
  for (const place of options.slice(1)){
    await places.selectOption({label:place})
    assert.equal(await list.count(),locations.filter(v=>v===place).length)
    assert.deepEqual(await list.locator('.where').allTextContents(),locations.filter(v=>v===place))
  }
  await places.selectOption({index:0})
  const term = names[0].trim().split(' ')[0]
  await input.fill(' '+term.toLowerCase()+' ')
  assert(await list.count()>0)
  const expected = names.filter((n,i)=>(n+' '+locations[i]).toLowerCase().includes(term.toLowerCase()))
  assert.deepEqual(await list.locator('h3').allTextContents(),expected)
  await places.selectOption({label:locations[0]})
  assert.equal(await list.count(),names.filter((name,i)=>expected.includes(name)&&locations[i]===locations[0]).length)
  await input.fill('no-such-role-00000')
  assert.equal(await list.count(),0)
  assert(await panel.getByText('No matches.',{exact:false}).isVisible())
  const reset = panel.getByRole('button',{name:'Reset'})
  await reset.scrollIntoViewIfNeeded()
  await p.waitForTimeout(160)
  await reset.click()
  await panel.getByText(n+' of '+n+' listings',{exact:true}).waitFor()
  assert.equal(await list.count(),n)
  assert.equal(await input.inputValue(),'')
  assert.equal(await places.inputValue(),'')
  assert(await input.evaluate(e=>document.activeElement===e))
  await panel.locator('summary').click()
  assert(await panel.locator('details p').first().isVisible())
  await panel.locator('summary').click()
  return options.length-1
}
async function run(browser,job){
  const {id,route,width,index} = job
  const mobile = width<980
  const viewport = {width,height:mobile?844:900}
  const context = await browser.newContext({...(mobile?pw.devices['iPhone 13']:{}),viewport,screen:viewport,
    acceptDownloads:false,deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
  const p = await context.newPage()
  const r = {at:new Date().toISOString(),id,width,mode,engine,index,errors:[],ok:false}
  p.setDefaultTimeout(17500)
  try {
    p.on('pageerror',e=>r.errors.push(e.name))
    await context.addInitScript(()=>document.addEventListener('submit',e=>{
      window.careerSubmission=true
      e.preventDefault()
      e.stopImmediatePropagation()
    },true))
    let detail
    await context.route('**/*',async h=>{
      const q = h.request()
      if(!q.isNavigationRequest()||q.frame()!==p.mainFrame())return h.continue()
      const u = new URL(q.url())
      if(q.method()!=='GET'||u.origin!==origin||u.search||u.hash||
        (u.pathname.replace(/\/$/,'')!==route.replace(/\/$/,'')&&u.pathname!==detail))return h.abort()
      if(mode==='live')return h.continue()
      const res = await h.fetch({maxRedirects:0})
      r.status = res.status()
      if(r.status!==200)return h.abort()
      const html = (await res.text()).replace(/\r/g,'')
      if(html.includes(addition)||html.split(older).length!==2||html.split('</body>').length!==2)return h.abort()
      const body = html.replace(older,()=>current).replace('</body>',()=>addition+'</body>')
      await h.fulfill({response:res,body})
    })
    const response = await p.goto(origin+route,{waitUntil:'domcontentloaded',timeout:45000})
    r.status = response.status()
    assert.equal(r.status,200)
    if(route.endsWith('/')){
      assert.equal(mode,'live')
      assert.equal(new URL(response.url()).pathname,route.slice(0,-1))
      assert.equal(new URL(response.url()).origin,origin)
      r.redirect=true
    }
    const src = (await response.text()).replace(/\r/g,'')
    r.sources = [current,addition].map(fragment=>src.split(fragment).length-1)
    assert.deepEqual(r.sources,[1,1])
    const host = p.locator('main #sc31')
    await host.waitFor()
    assert.equal(await host.count(),1)
    r.paint = Math.round(await p.evaluate(()=>performance.now()))
    // Read or type as soon as the page becomes usable, including the Wix startup transition.
    if(index){
      const field = host.locator('input')
      await field.fill('sa')
      await p.waitForTimeout(5200)
      r.retained = await field.evaluate(e=>e.value==='sa' && document.activeElement===e)
      assert(r.retained,'early search or focus lost')
      await field.fill('')
    } else {
      await p.keyboard.press('PageDown')
      await p.waitForTimeout(410)
      const start = await p.evaluate(()=>scrollY)
      await p.waitForTimeout(4840)
      const last = await p.evaluate(()=>scrollY)
      r.reading = [start,last]
      assert(start>30 && Math.abs(last-start)<=8,'reading position changed')
      await p.keyboard.press('Home')
      await p.waitForTimeout(440)
      assert((await p.evaluate(()=>scrollY))<10,'cannot return to top')
    }
    await p.evaluate(async()=>{await document.fonts.ready})
    r.top = await p.evaluate(measure,index)
    assert.equal(mobile,r.top.phone)
    assert.deepEqual(r.top.failed,[])
    if(index)r.locations=await filters(p)
    await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}))
    const anchors = host.locator('a:visible')
    r.usable = 0
    for (const a of await anchors.all()){
      await a.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}))
      await p.waitForTimeout(85)
      assert(await a.evaluate(el=>{
        const b = el.getBoundingClientRect()
        const x = document.elementFromPoint(b.left+b.width/2,b.top+b.height/2)
        return el===x||el.contains(x)
      }),'obscured link')
      r.usable++
    }
    assert.equal(r.usable,r.top.visibleLinks)
    await p.keyboard.press('ArrowUp')
    const first = anchors.first()
    await first.focus()
    const visibleFocus = el=>el===document.activeElement && el.tabIndex===0 &&
      getComputedStyle(el).outlineStyle==='solid' && parseFloat(getComputedStyle(el).outlineWidth)>=3
    if(engine!=='webkit'){
      await p.keyboard.press('Tab')
      assert(await anchors.nth(1).evaluate(visibleFocus),'next action')
      await p.keyboard.press('Shift+Tab')
      assert(await first.evaluate(visibleFocus),'return to first action')
    }
    r.keyboard = await first.evaluate(visibleFocus)
    assert(r.keyboard,'first action focus')
    await p.evaluate(()=>scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
    await p.waitForTimeout(570)
    const end = await p.evaluate(measure,index)
    assert.deepEqual(end.failed,[])
    assert.equal(end.cards,r.top.cards)
    assert.equal(end.visibleLinks,r.usable)
    if(mode==='preview' && width===1366 && index){
      // Exercise a source change in the isolated preview only. The Wix links must return.
      await p.evaluate(()=>{
        const trial = document.createElement('button')
        trial.id='newJobControlProbe'
        document.querySelector('#Containerxlowr').append(trial)
      })
      await host.waitFor({state:'detached'})
      assert(await p.locator('#Containerxlowr a[href]').first().isVisible())
      await p.locator('#newJobControlProbe').evaluate(e=>e.remove())
      await host.waitFor()
      assert.deepEqual((await p.evaluate(measure,true)).failed,[])
      r.fallback=true
    }
    if(engine==='chromium' && ['directory-390','directory-1366'].includes(id)){
      // Follow an actual listing and use the two return links. Wix can focus a plain section here.
      const card = host.locator('.card').first()
      detail = await card.evaluate(a=>a.pathname)
      assert(/^\/opportunites\/[a-z0-9-]+\/?$/.test(detail))
      async function open(link,url){
        assert.equal(await link.evaluate(a=>a.href),origin+url)
        if(mobile)await link.tap()
        else {await link.focus();await p.keyboard.press('Enter')}
        await p.waitForURL(origin+url,{waitUntil:'domcontentloaded'})
      }
      await open(card,detail)
      const back=host.locator(mobile?'.back':'.end .go:not(.main)')
      await back.waitFor()
      await p.waitForTimeout(2200)
      assert.deepEqual((await p.evaluate(measure,false)).failed,[])
      await open(back,'/opportunities')
      await card.waitFor()
      await p.waitForTimeout(2100)
      const returned = await p.evaluate(measure,true)
      assert.deepEqual(returned.failed,[])
      assert.equal(returned.cards,r.top.cards)
      r.returned=true
    }
    assert.deepEqual(r.errors,[])
    r.ok=true
  } catch(e){
    r.error=e.message.split('\n')[0].slice(0,90)
    r.line=e.stack.match(/\.cjs:(\d+)/)?.[1]
  } finally {await context.close()}
  r.end=new Date().toISOString()
  fs.appendFileSync(output,JSON.stringify(r)+'\n')
  console.log(r.id,r.ok,r.top?.failed||r.error)
  return r
}
;(async()=>{
  const opts={headless:true}
  if(engine==='chromium'){
    opts.args=['--mute-audio']
    if(process.env.SALUS_TEST_CHROME)opts.executablePath=process.env.SALUS_TEST_CHROME
  }
  const browser=await pw[engine].launch(opts)
  const results=[]
  try {
    for(const job of items){
      const row=await run(browser,job)
      results.push(row)
      if([403,429,503].includes(row.status)||results.length>=3&&results.slice(-3).every(t=>!t.ok))break
    }
  } finally {await browser.close()}
  assert.equal(results.filter(r=>r.ok).length,items.length)
})().catch(e=>{console.error(e.message.slice(0,110));process.exitCode=1})
