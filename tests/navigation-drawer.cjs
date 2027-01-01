// Run with node tests/navigation-drawer.cjs. Playwright only, no account or external server.
'use strict'
const assert = require('node:assert/strict')
const path = require('node:path')
const browserName = process.argv[2] || 'chromium'
assert(['chromium','firefox','webkit'].includes(browserName))
const engine = require('playwright')[browserName]
const asset = file => path.resolve(__dirname, '../static', file)
const opts = browserName === 'chromium' && process.env.SALUS_TEST_CHROME
  ? {executablePath:process.env.SALUS_TEST_CHROME} : {}

async function check(browser, width) {
  const context = await browser.newContext({viewport:{width,height:700},reducedMotion:'reduce'})
  const page = await context.newPage()
  page.setDefaultTimeout(5000)
  let requests = 0
  const errors = []
  await context.route('**/*', r => { requests++; return r.abort() })
  page.on('pageerror', e => errors.push(e.message))
  try {
    await page.setContent(`<!DOCTYPE html><html lang="en"><body data-shell="member">
      <div class="app-shell"><aside class="sidebar">
        <div class="brand">Salus Solutions</div>
        <nav id="nav">
          <button data-view="home">My work</button>
          <details><summary>Reports</summary><button data-view="read">Open report</button></details>
          <button type="button" hidden>Unavailable</button>
          <div hidden><button>Parked control</button></div>
          <button id="help">Help</button>
        </nav></aside>
        <main class="main"><header class="topbar"><button>Sign out</button></header></main>
      </div></body></html>`)
    for(const css of ['mobile-shell.css','role-home.css']) await page.addStyleTag({path:asset(css)})
    await page.addScriptTag({path:asset('mobile-shell.js')})
    const toggle = page.locator('.mobile-nav-toggle')
    const close = page.getByRole('button',{name:'Close menu'})
    const drawer = page.locator('.sidebar')
    const state = async open => {
      assert.equal(await toggle.getAttribute('aria-expanded'),String(open))
      assert.equal(await drawer.getAttribute('aria-hidden'),String(!open))
      assert.equal(await drawer.evaluate(el=>el.inert),!open)
      assert.equal(await page.locator('main').evaluate(el=>el.inert),open)
      assert.equal(await close.isVisible(),open)
      assert.equal(await page.locator('body').evaluate(el=>el.classList.contains('mobile-nav-open')),open)
    }
    const focused = async locator => assert(await locator.evaluate(el=>document.activeElement === el))
    await state(false)
    await toggle.click()
    await state(true)
    await focused(close)
    const size = await close.boundingBox()
    assert(size.width >= 44 && size.height >= 44 && size.x >= 0 && size.x+size.width <= width)
    await page.keyboard.press('Shift+Tab')
    await focused(page.locator('#help'))
    await page.keyboard.press('Tab')
    await focused(close)
    await page.keyboard.press('Escape')
    await state(false)
    await focused(toggle)
    await toggle.click()
    await close.click()
    await state(false)
    await focused(toggle)
    await toggle.click()
    await page.locator('summary').click()
    await page.getByText('Open report',{exact:true}).click()
    await state(false)
    await toggle.click()
    await page.mouse.click(width-6,220)
    await state(false)
    await focused(toggle)
    await toggle.click()
    await page.setViewportSize({width:1024,height:720})
    await page.waitForFunction(()=>!document.querySelector('main').inert)
    assert(!await toggle.isVisible())
    assert(!await page.locator('.mobile-nav-close').isVisible())
    assert(await drawer.isVisible())
    assert.equal(await drawer.getAttribute('aria-hidden'),null)
    await page.setViewportSize({width,height:700})
    await page.waitForFunction(()=>document.querySelector('.sidebar').inert)
    await state(false)
    await toggle.click()
    await page.locator('body').evaluate(el=>el.dataset.shell='signedout')
    await page.waitForFunction(()=>!document.querySelector('main').inert)
    assert(!await page.locator('.mobile-nav-close').isVisible())
    assert.equal(await drawer.getAttribute('aria-hidden'),null)
    assert.equal(requests,0)
    assert.deepEqual(errors,[])
  } finally {
    await context.close()
  }
}

;(async () => {
  const browser = await engine.launch(opts)
  try {
    for (const width of [320,390,760]) await check(browser,width)
    console.log(browserName, 'passed 3 menu widths and desktop transitions')
  } finally {
    await browser.close()
  }
})().catch(e=>{console.error(e);process.exitCode=1})
