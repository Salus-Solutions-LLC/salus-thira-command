// Read only. Use Playwright with Chromium. Set SALUS_TEST_CHROME for a local browser.
const { chromium, devices } = require('playwright')
const fs = require('node:fs')
const assert = require('node:assert/strict')
const path = require('node:path')
const source = fs.readFileSync(path.join(__dirname,'page-headings.html'),'utf8').replace(/\r/g,'').trim()
const site = 'https://www.salus.solutions/'
const routes = ['level-1a-assessment','','home','services','salintel','salcapa','salthira','salops']

async function check(page, width, route) {
  const response = await page.goto(site + route, { waitUntil:'domcontentloaded', timeout:40000 })
  assert.equal(response.status(), 200)
  assert.equal((await response.text()).replace(/\r/g,'').split(source).length, 2, 'Check public revision')
  await page.locator('header .plainNav29').first().waitFor({state:'attached'})
  const session = await page.context().newCDPSession(page)
  try {
    const titles = async () => (await session.send('Accessibility.getFullAXTree')).nodes
      .filter(n => !n.ignored && n.role?.value === 'heading' &&
        n.properties?.some(p => p.name === 'level' && p.value.value === 1))
      .map(n => n.name?.value?.trim())
    const first = await titles()
    await page.waitForTimeout(3100)
    const middle = await titles()
    if (middle.length !== 1) await page.waitForTimeout(650)
    const again = middle.length === 1 ? middle : await titles()
    await page.waitForTimeout(2800)
    const last = await titles()
    console.log(route || '/',width,'heading counts', [first,middle,again,last].map(a=>a.length))
    if (middle.length !== 1) console.warn('Transient heading count during load. Retain for follow-up.')
    for (const list of [first,again,last]) {
      assert.equal(list.length,1)
      assert.ok(list[0])
    }
    if (['salintel','salcapa','salthira','salops'].includes(route)) {
      assert.equal(last[0].toLowerCase(),route+'™')
    }
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1), true)
    assert.ok(await page.title())
    assert.ok(await page.locator('meta[name=description]').first().getAttribute('content'))
    const canonical = await page.locator('link[rel=canonical]').first().getAttribute('href')
    assert.equal(new URL(canonical,site).pathname, route==='home' ? '/' : '/'+route)
  } finally { await session.detach() }
}

;(async()=>{
  const browser = await chromium.launch(process.env.SALUS_TEST_CHROME ? {executablePath:process.env.SALUS_TEST_CHROME} : {})
  try {
    for (const width of [320,390,1366]) {
      const page = await browser.newPage({
        ...(width<550 ? devices['iPhone 13'] : {}),
        viewport:{width,height:915}, screen:{width,height:915}, deviceScaleFactor:1, serviceWorkers:'block'
      })
      for (const route of routes) await check(page,width,route)
      await page.close()
    }
  } finally { await browser.close() }
})().catch(e=>{console.error(e.message);process.exitCode=1})
