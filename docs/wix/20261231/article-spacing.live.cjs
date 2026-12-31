'use strict'
// Playwright. Run node article-spacing.live.cjs preview chromium pass1
// or node article-spacing.live.cjs live webkit pass2. Optional case IDs follow the run label.
// Preview replaces only the exact previous fragment in an isolated browser. Live reads unchanged.
// Public articles only. No playback, applications, purchases or form submissions.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const pw = require('playwright')
require('./article-spacing.test.cjs')
const [mode,engine,tag,...only] = process.argv.slice(2)
assert(['preview','live'].includes(mode) && ['chromium','webkit','firefox'].includes(engine))
assert(/^[a-z0-9-]+$/.test(tag))
const output = 'article-spacing-'+engine+'-'+tag+'.ndjson'
assert(!fs.existsSync(output))
const origin = 'https://www.salus.solutions'
const read = n => fs.readFileSync(path.join(__dirname,'about-links-r'+n+'.html'),'utf8').replace(/\r/g,'').trim()
const prior = read(2), release = read(3)
const pages = {
  about:['/about#customer-comments','mtuj4j8g'],
  detail:['/deepdiveintosalus','mtvnpk3z','mtpsuhqo2','/about'],
  aviation:['/aviation-transportation-logistics','mtj4er5b11','mtlmwni0','/industries'],
  energy:['/critical-infrastructure-energy','mtj4a73h9','mtlmw4dg','/industries'],
  education:['/education-community','mtj4li44','mtlmxpya','/industries'],
  government:['/government-public-saftey','mtj43xlp6','mtlmt6aa','/industries'],
  healthcare:['/healthcare-ems','mtj4i7tl5','mtlmx9o7','/industries'],
  events:['/hospitality-events','mtj4osma2','mtlmy9r9','/industries'],
  privacy:['/privacy-notice','muumselo3','muumsels4','/legal'],
  jobs:['/opportunites/business-development','lengwr0a2','lq42cj8o','/apply-now'],
  operations:['/salops','mttiei37']
}
const sizes = engine === 'firefox' ? [1366] : [390,1366]
const jobs = Object.keys(pages).flatMap(key => sizes.map(width => key+'-'+width))
assert(only.every(x => jobs.includes(x)) && new Set(only).size === only.length)
const selected = only.length ? only : jobs
async function keyboardProbe(browser, mobile) {
  const p = await browser.newPage(mobile ? pw.devices['iPhone 13'] : {})
  try {
    await p.setContent('<button>Before</button><a href="#target">Test</a><button>After</button>')
    await p.locator('button').first().focus()
    await p.keyboard.press('Tab')
    const active = await p.evaluate(()=>document.activeElement.tagName)
    assert(active==='A' || (engine==='webkit' && active==='BUTTON'),'unexpected tab behavior')
    return active==='A'
  } finally {await p.close()}
}
async function visit(browser,id,tabsToLinks) {
  const [key,widthText] = id.split('-'), width = Number(widthText)
  const [route,article,back,destination] = pages[key]
  const url = origin + route, mobile = width < 600
  const viewport = {width,height:mobile?844:900}
  const context = await browser.newContext({...(mobile ? pw.devices['iPhone 13'] : {}),
    viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
  const p = await context.newPage()
  const r = {at:new Date().toISOString(),id,engine,mode,ok:false,errors:[]}
  p.setDefaultTimeout(18000)
  try {
    p.on('pageerror',e => r.errors.push(e.name))
    await context.addInitScript(() => {
      window.addEventListener('keydown',e=>{
        if (e.isTrusted && e.key==='Enter' && e.target===window.testTarget) window.testKey = true
      },true)
      document.addEventListener('submit',e => {
        e.preventDefault()
        e.stopImmediatePropagation()
        window.blockedForm = true
      },true)
      document.addEventListener('play',e => {e.target.pause(); window.unexpectedMedia = true},true)
    })
    await context.route('**/*',async req => {
      const q = req.request()
      if (!q.isNavigationRequest() || q.frame() !== p.mainFrame()) return req.continue()
      if (q.method() !== 'GET' || q.url().split('#')[0] !== url.split('#')[0]) return req.abort()
      if (mode === 'live') return req.continue()
      const response = await req.fetch({maxRedirects:0})
      r.status = response.status()
      const body = (await response.text()).replace(/\r/g,'')
      const parts = body.split(prior)
      if (parts.length !== 2 || body.includes(release)) return req.abort()
      await req.fulfill({response,body:parts.join(release)})
    })
    const res = await p.goto(url,{waitUntil:'domcontentloaded',timeout:43000})
    r.status = res.status()
    assert.equal(r.status,200)
    r.copies = (await res.text()).replace(/\r/g,'').split(release).length-1
    assert.equal(r.copies,1)
    await p.waitForTimeout(3100)
    await p.evaluate(async () => {await document.fonts.ready})
    assert.equal(await p.locator('input[type=password]:visible').count(),0)
    const main = 'main #comp-' + (key === 'jobs' && !mobile ? 'lengwr023' : article)
    if (key === 'about') {
      const h = p.locator(main + ' > h3:last-of-type')
      await p.waitForFunction(selector => {
        const el = document.querySelector(selector+' > h3:last-of-type')
        return el && el === document.activeElement && el.getBoundingClientRect().top >= 80 && el.getBoundingClientRect().top <= 190
      },main)
      const m = await h.evaluate(e => {
        const article = e.parentElement, children = [...article.children]
        return {count:children.length,quotes:children.slice(139).length,
          wording:children[139].textContent.includes('environments and operations all over') &&
            children[139].textContent.includes('the best there is.'),
          gap:Math.round(e.getBoundingClientRect().top-e.previousElementSibling.getBoundingClientRect().bottom),
          duplicate:!!document.getElementById('comp-mtj588im')}
      })
      r.about = m
      assert.deepEqual(m,{count:156,quotes:17,wording:true,gap:28,duplicate:false})
    } else if (key==='jobs' && mode==='live' && await p.locator('main #sc31').count()) {
      // The careers presentation supersedes the native application layout after activation.
      // The dedicated careers checks exercise both layouts and compare the original wording.
      r.careers = true
      const apply = p.locator('main #sc31 .end .main')
      assert(await apply.isVisible())
      assert.equal(await apply.evaluate(a=>a.href),origin+destination)
      await apply.scrollIntoViewIfNeeded()
      assert((await apply.boundingBox()).height>=44)
    } else if (key === 'operations') {
      if (mobile) {
        for (let i=0; i<20; i++) {
          const loaded = await p.evaluate(s=>{
            const box = document.querySelector(s)?.getBoundingClientRect()
            if (box && box.height>200 && box.top<innerHeight) return true
            scrollBy({top:innerHeight*.7,behavior:'instant'})
            return false
          },main)
          if (loaded) break
          await p.waitForTimeout(180)
        }
        await p.waitForTimeout(900)
        assert(await p.evaluate(()=>document.body.classList.contains("device-mobile-optimized")))
        const empty = p.locator(main+' > h1[role="presentation"]:nth-child(n+9):nth-child(-n+19)')
        r.placeholders = await empty.evaluateAll(items => items.filter(e =>
          !e.textContent.replace(/[\s\u200b\ufeff]/g,'') && !e.getBoundingClientRect().height).length)
        assert.equal(r.placeholders,11)
        assert((await p.locator(main).boundingBox()).height > 500)
      } else {
        assert(await p.locator('main:visible').first().isVisible())
        assert(await p.getByRole('heading',{level:1}).count() === 1)
      }
    } else {
      const link = p.locator('main #comp-'+back+' a[href]')
      // Wix can defer a section until a visitor approaches it. Walk down the page,
      // including intermediate sections, before testing the end of the article.
      if (key==='jobs') {
        await p.waitForTimeout(2800)
        await link.scrollIntoViewIfNeeded()
      }
      let loaded = false
      for (let n=0; n<85; n++) {
        loaded = await p.evaluate(backId=>{
          const box = document.querySelector('main #comp-'+backId+' a[href]')?.getBoundingClientRect()
          if (box && box.height>0 && box.top<innerHeight && box.bottom>0) return true
          if (box && box.height>0 && box.bottom<=0) scrollBy({top:box.top-innerHeight/2,behavior:'instant'})
          else scrollBy({top:innerHeight*.68,behavior:'instant'})
          return false
        },back)
        if (loaded) break
        await p.waitForTimeout(135)
      }
      assert(loaded,'full article did not load')
      await link.scrollIntoViewIfNeeded()
      await p.waitForTimeout(650)
      const m = await link.evaluate((el,selector) => {
        const text = document.querySelector(selector)
        const a = el.getBoundingClientRect(), box = text.getBoundingClientRect()
        const x = document.elementFromPoint(a.x+a.width/2,a.y+a.height/2)
        const roots = [document]
        for (const root of roots) for (const child of root.querySelectorAll('*')) if (child.shadowRoot) roots.push(child.shadowRoot)
        const footer = roots.flatMap(e => [...e.querySelectorAll('.sf')]).find(e => e.getBoundingClientRect().height>10)
        const spacer = document.getElementById('comp-lengwr051')
        return {gap:Math.round(a.y-box.bottom),height:Math.round(a.height),
          toFooter:footer && Math.round(footer.getBoundingClientRect().top-a.bottom),
          spacer:spacer?.getBoundingClientRect().height || 0,href:el.href,
          fits:a.x>=-1 && a.right<=innerWidth+1 && box.height>0,
          reachable:el === x || el.contains(x),decoration:getComputedStyle(el).textDecorationLine}
      },main)
      r.link = m
      assert.equal(m.href,origin+destination)
      assert(m.fits && m.reachable && m.decoration==='none' && m.height>=44,'usable link')
      assert(m.gap>=-1 && m.gap<90 && m.toFooter>=0 && m.toFooter<165,'end of article')
      if (key==='jobs' && mobile) assert.equal(m.spacer,0)
      if (key==='detail') {
        const more = p.locator(main+' h4 a[href="'+origin+'/how-salus-works"]')
        assert(await more.isVisible())
        assert((await more.boundingBox()).height>=44)
        assert.equal(await more.evaluate(e=>getComputedStyle(e).color),'rgb(36, 91, 128)')
      }
      // Some WebKit installations skip normal links when tabbing. Check a plain local
      // link first so a site-specific keyboard problem cannot be excused as a browser default.
      const field = () => link.evaluate(e => [document.activeElement===e,getComputedStyle(e).outlineStyle,
        getComputedStyle(e).outlineWidth,e.tabIndex,e.matches(':focus-visible')])
      r.tabsToLinks = tabsToLinks
      await p.keyboard.press('ArrowUp')
      await link.focus()
      if (tabsToLinks) {
        await p.keyboard.press('Shift+Tab')
        assert(!(await field())[0],'focus leaves link')
        await p.keyboard.press('Tab')
      }
      r.focus = await field()
      assert(r.focus[0] && r.focus[1]!=='none' && parseFloat(r.focus[2])>=1 && r.focus[3]===0 && r.focus[4],'keyboard focus')
      // Check Enter while suppressing the default action locally, including the application link.
      // Wix may forward the real key press as a scripted click on its button.
      await link.evaluate(el=>{
        window.testTarget = el
        el.addEventListener('click',e=>{
          e.preventDefault()
          e.stopImmediatePropagation()
          window.returnCheck = [window.testKey===true,el.href,e.isTrusted]
        },{capture:true,once:true})
      })
      await p.keyboard.press('Enter')
      const [pressed,href,nativeClick] = await p.evaluate(()=>window.returnCheck || [])
      assert(pressed && href===origin+destination,'Enter targets the correct link')
      assert(nativeClick || key==='jobs','check event source')
      r.forwarded = !nativeClick
      r.activation = true
    }
    assert(await p.evaluate(() => !window.blockedForm && !window.unexpectedMedia &&
      document.documentElement.scrollWidth <= innerWidth+1))
    assert.deepEqual(r.errors,[])
    r.ok = true
  } catch(e) {
    r.error = e.message.split('\n')[0].slice(0,110)
    r.line = e.stack.match(/\.cjs:(\d+)/)?.[1]
  } finally {await context.close()}
  r.end = new Date().toISOString()
  fs.appendFileSync(output,JSON.stringify(r)+'\n')
  console.log(id,r.ok,r.error||'')
  return r
}
;(async () => {
  const opts = {headless:true}
  if(engine === 'chromium'){
    opts.args = ['--mute-audio']
    if(process.env.SALUS_TEST_CHROME) opts.executablePath = process.env.SALUS_TEST_CHROME
  }
  const browser = await pw[engine].launch(opts)
  const results = []
  try {
    const tabs = {1366:await keyboardProbe(browser,false)}
    if(sizes.includes(390)) tabs[390] = await keyboardProbe(browser,true)
    for (const id of selected) {
      const r = await visit(browser,id,tabs[id.split('-')[1]])
      results.push(r)
      if([403,429,503].includes(r.status)) break
    }
  } finally {await browser.close()}
  assert.equal(results.filter(i=>i.ok).length,selected.length)
})().catch(e => {console.error(e.message.slice(0,130));process.exitCode=1})
