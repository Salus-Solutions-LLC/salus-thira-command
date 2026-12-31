'use strict'
// Test the first seconds of the customer-comments link, including the Wix article replacement.
// Run with Playwright. Preview substitutes one reviewed file only in the local browser.
// Live mode reads the published site unchanged. No account, playback, purchase or form submission.
const assert = require('node:assert/strict')
const crypto = require('node:crypto')
const fs = require('node:fs')
const path = require('node:path')
const pw = require('playwright')
const [mode, engine, tag, ...subset] = process.argv.slice(2)
assert(['preview','live'].includes(mode) && ['chromium','firefox','webkit'].includes(engine))
assert(/^[a-z0-9-]+$/.test(tag))
const output = 'article-position-' + engine + '-' + tag + '.ndjson'
assert(!fs.existsSync(output))
const url = 'https://www.salus.solutions/about'
const digest = x => crypto.createHash('sha256').update(x).digest('hex')
const local = f => fs.readFileSync(path.join(__dirname, f), 'utf8').replace(/\r/g, '')
const previous = local('about-links-r1.html')
const released = local('about-links-r2.html')
assert.equal(digest(previous), '6a7d09260636ae37d04224b0066c63f3ca6ea2e276188847ad015c096a857c7b')
assert.equal(digest(released), 'a3d7fa1ed23db12666c3eb8d190bf863231655d45ddab866b69c9164e6884d2a')
assert(released.startsWith(previous.trimEnd() + '\n<script>'))
assert(!/\b(fetch|XMLHttpRequest|cookie|localStorage|sessionStorage|sendBeacon|postMessage|innerHTML|eval|preventDefault|stopPropagation)\b/.test(released))
const jobs = ['1366-wheel-440','1366-wheel-600-slow','1366-up-640','768-key-550',
  '390-wait-0','1366-wheel-6300','1366-wait-0','1366-second-540']
if (engine === 'firefox') jobs.push('390-wheel-550','390-key-500')
else jobs.push('390-touch-550','390-tap-580','320-touch-680-slow','390-touch-5800')
assert(subset.every(v => jobs.includes(v)) && new Set(subset).size === subset.length)
const selected = subset.length ? subset : jobs
const measure = () => {
  const h = document.querySelector('main #comp-mtuj4j8g > h3:last-of-type')
  return [Math.round(performance.now()), h && Math.round(h.getBoundingClientRect().top), !!h && h === document.activeElement]
}
async function check(browser, code) {
  const [size, input, delay, slow] = code.split('-')
  const width = Number(size)
  const screen = {width, height: width < 720 ? 844 : 940}
  const mobile = width < 500 && engine !== 'firefox' ? pw.devices['iPhone 13'] : {}
  const c = await browser.newContext({...mobile, viewport:screen, screen, deviceScaleFactor:1,
    serviceWorkers:'block', reducedMotion:'reduce', acceptDownloads:false})
  const p = await c.newPage()
  const r = {code, engine, mode, width, input, at:new Date().toISOString(), ok:false, errors:[]}
  p.setDefaultTimeout(19000)
  try {
    p.on('pageerror', e => r.errors.push(e.name))
    await p.addInitScript(() => document.addEventListener('submit', e => {
      e.preventDefault()
      e.stopImmediatePropagation()
      window.testSubmission = true
    }, true))
    if (slow) await p.route('**/*', async route => {
      const lag = {script:300, stylesheet:400, image:650, font:540}[route.request().resourceType()]
      if (lag) await new Promise(done => setTimeout(done, lag))
      await route.continue().catch(() => {})
    })
    if (mode === 'preview') await p.route(u => u.href.split('#')[0] === url, async route => {
      const response = await route.fetch()
      const raw = (await response.text()).replace(/\r/g,'')
      const chunks = raw.split(previous.trim())
      r.before = chunks.length - 1
      if (r.before !== 1 || raw.includes(released.trim())) return route.abort()
      await route.fulfill({response, body:chunks.join(released.trim())})
    })
    const res = await p.goto(url + '#customer-comments', {waitUntil:'domcontentloaded', timeout:44000})
    r.status = res.status()
    assert.equal(r.status, 200)
    r.copies = (await res.text()).replace(/\r/g,'').split(released.trim()).length - 1
    assert.equal(r.copies, 1)
    const handle = await p.waitForFunction(() => {
      const h = document.querySelector('main #comp-mtuj4j8g > h3:last-of-type')
      const y = h?.getBoundingClientRect().top
      return h && h === document.activeElement && y >= 80 && y <= 190 ? h : null
    })
    r.landing = await p.evaluate(measure)
    await p.waitForTimeout(Number(delay))
    r.early = await p.evaluate(measure)
    if (input === 'key') await p.keyboard.press('PageDown')
    else if (input === 'touch' || input === 'tap') {
      await p.touchscreen.tap(92, 330)
      // A touch contact plus a separate scroll tests the position without relying on a swipe driver.
      if (input === 'touch') await p.evaluate(() => scrollBy({top:620, behavior:'instant'}))
    } else if (input !== 'wait') {
      await p.mouse.move(width / 2, 361)
      await p.mouse.wheel(0, input === 'up' ? -632 : 632)
      if (input === 'second') {
        await p.waitForTimeout(150)
        await p.mouse.wheel(0, 235)
      }
    }
    await p.waitForTimeout(550)
    r.sample = await p.evaluate(measure)
    await p.waitForTimeout(Math.max(1950, 10300 - r.sample[0]))
    r.end = await p.evaluate(measure)
    r.replaced = await handle.evaluate(h => !h.isConnected)
    await handle.dispose()
    await p.waitForTimeout(710)
    r.later = await p.evaluate(measure)
    const a = await p.evaluate(() => {
      const article = document.querySelector('main #comp-mtuj4j8g')
      const h = article?.children[137]
      if (!h) return null
      const ps = Array.from(article.children).slice(139)
      const box = n => n.getBoundingClientRect()
      return {lines:ps.map(t => t.textContent.replace(/[\u200B\uFEFF]/g,'').replace(/\s+/g,' ').trim()),
        heading:h.textContent.trim(), position:Math.round(box(h).top),
        gap:Math.round(box(h).top - box(h.previousElementSibling).bottom),
        complete:ps.every((t,i) => t.tagName === 'P' && box(t).height && box(t).left >= -1 &&
          box(t).right <= innerWidth + 1 && box(t).top >= box(i ? ps[i-1] : h).bottom - 1),
        one:document.querySelectorAll('main #comp-mtuj4j8g').length === 1 && !document.getElementById('comp-mtj588im'),
        hash:location.hash, submission:!!window.testSubmission}
    })
    assert(a, 'Article unavailable')
    r.comments = a.lines.length
    r.text = digest(JSON.stringify(a.lines))
    r.gap = a.gap
    assert.equal(r.text,'12db6029af13a8cdd1bf7c90c4cc348fe9a0b6219ada83557ec3b1c7ac4d21de')
    assert(a.complete && a.one && !a.submission && a.hash === '#customer-comments')
    assert.equal(a.heading,'What Protected Members and partners say')
    assert.equal(a.gap,28)
    assert.equal(r.comments,17)
    assert(Math.abs(r.later[1] - r.end[1]) < 8, 'Unstable after loading')
    if (input === 'wait' || input === 'tap') {
      assert(a.position >= 75 && a.position <= 195, 'Lost the heading')
      if (input === 'wait') assert(r.later[2], 'Lost focus')
    } else if (input === 'up') assert(a.position > 350 && a.position < 1050, 'Lost upward movement')
    else assert(a.position < (input === 'second' ? -525 : -210) && a.position > -1080, 'Lost downward movement')
    if (r.sample[1] !== null && input !== 'wait' && input !== 'tap' &&
      Math.abs(r.sample[1]) < 1200 && Math.abs(r.sample[1] - 115) > 235) {
      assert(Math.abs(a.position - r.sample[1]) <= 110, 'Reading position changed')
    }
    // The next deliberate keyboard action should still work after load.
    await p.keyboard.press('End')
    await p.waitForTimeout(1050)
    r.footer = await p.evaluate(() => {
      const last = document.querySelector('main #comp-mvmn8x3t a')
      return last && last.getBoundingClientRect().top < innerHeight && !window.testSubmission
    })
    assert(r.footer)
    assert.deepEqual(r.errors, [])
    r.ok = true
  } catch(e) {
    r.error = e.message.split('\n')[0].slice(0,120)
  } finally {await c.close()}
  r.completed = new Date().toISOString()
  fs.appendFileSync(output, JSON.stringify(r)+'\n')
  console.log(code, r.ok, r.replaced, r.end?.[1], r.error || '')
  return r
}
;(async () => {
  const options = {headless:true}
  if (engine === 'chromium') {
    if (process.env.SALUS_TEST_CHROME) options.executablePath = process.env.SALUS_TEST_CHROME
    options.args = ['--mute-audio']
  }
  const browser = await pw[engine].launch(options)
  const results = []
  try {
    for (let i=0; i<selected.length; i+=2) {
      const pair = await Promise.all(selected.slice(i,i+2).map(k => check(browser,k)))
      results.push(...pair)
      if (pair.some(t => [403,429,503].includes(t.status))) break
    }
  } finally {await browser.close()}
  assert.equal(results.filter(x => x.ok).length, selected.length)
})().catch(e => {console.error(e.message.slice(0,160)); process.exitCode = 1})
