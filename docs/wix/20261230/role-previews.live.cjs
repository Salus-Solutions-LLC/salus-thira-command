// Run with Node and Playwright. Read-only checks on published career pages.
// Keep the existing public spelling of /opportunites/ so incoming links survive.
const assert = require('node:assert/strict')
const { chromium, devices } = require('playwright')
const { origin, index, preview, roles } = require('./role-previews.json')
const profiles = [1366, 390]
const fresh = process.argv.includes('--fresh')
const stamp = Date.now()
const address = path => origin + path + (fresh ? '?previewCheck=' + stamp : '')

async function inspect(context, width, role) {
  const page = await context.newPage()
  try {
    const response = await page.goto(address(role.path), { waitUntil: 'domcontentloaded', timeout: 45000 })
    assert.equal(response.status(), 200)
    const raw = await response.text()
    await page.waitForFunction(() => [...document.querySelectorAll('main a[href]')].some(
      a => a.origin === location.origin && a.pathname === '/apply-now' && a.offsetHeight > 0
    ), null, { timeout: 20000 })
    // Initial Wix markup can be replaced during hydration. Wait for its footer and layout.
    await page.waitForTimeout(4000)
    await page.evaluate(async () => {
      await document.fonts.ready
      for (let y = 0; y < Math.min(document.body.scrollHeight, 35000); y += 640) {
        window.scrollTo({ top: y, behavior: 'instant' })
        await new Promise(resolve => setTimeout(resolve, 100))
      }
    })
    await page.waitForFunction(() => {
      const root = document.documentElement
      window.scrollTo({ top: root.scrollHeight, behavior: 'instant' })
      return window.scrollY + window.innerHeight >= root.scrollHeight - 2 &&
        [...document.querySelectorAll('main a[href]')].some(a =>
          a.origin === location.origin && a.pathname === '/apply-now' && a.offsetHeight > 0)
    }, null, { timeout: 15000, polling: 250 })
    await page.waitForTimeout(850)
    const result = await page.evaluate(({ raw, fields }) => {
      function collect(doc) {
        const values = {}
        for (const key of fields) {
          const selector = 'meta[' + (key.startsWith('og:') ? 'property' : 'name') + '="' + key + '"]'
          values[key] = [...doc.querySelectorAll(selector)].map(node => node.content)
        }
        return {
          title: doc.title,
          canonical: [...doc.querySelectorAll('link[rel="canonical"]')].map(a => a.getAttribute('href')),
          values
        }
      }
      return {
        source: collect(new DOMParser().parseFromString(raw, 'text/html')),
        rendered: collect(document),
        location: location.origin + location.pathname,
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        atBottom: window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2,
        apply: [...document.querySelectorAll('main a[href]')].filter(a =>
          a.origin === location.origin && a.pathname === '/apply-now' && a.offsetHeight > 0
        ).length
      }
    }, { raw, fields: [...Object.keys(preview), 'description', 'robots', 'og:url', 'og:title',
      'twitter:title', 'og:description', 'twitter:description'] })
    const url = origin + role.path
    assert.equal(result.location, url)
    assert.ok(result.overflow <= 1, 'horizontal overflow')
    assert.ok(result.atBottom, 'page did not finish loading')
    assert.equal(result.apply, 1)
    for (const view of [result.source, result.rendered]) {
      assert.equal(view.title, role.title)
      assert.deepEqual(view.canonical, [url])
      assert.deepEqual(view.values['og:url'], [url])
      assert.deepEqual(view.values.robots, ['index'])
      const desc = view.values.description
      assert.equal(desc.length, 1)
      assert.ok(desc[0].startsWith(role.title) && desc[0].includes('Salus Solutions'), 'description mismatch')
      for (const service of ['og', 'twitter']) {
        assert.deepEqual(view.values[service + ':title'], [role.title])
        assert.deepEqual(view.values[service + ':description'], desc)
      }
      for (const [name, content] of Object.entries(preview)) {
        assert.deepEqual(view.values[name], [content], name)
      }
    }
    assert.deepEqual(result.source, result.rendered)
    console.log('PASS', role.path, width)
  } finally {
    await page.close()
  }
}

async function run() {
  assert.equal(origin, 'https://www.salus.solutions')
  assert.equal(index, '/opportunities')
  assert.ok(roles.length > 0 && roles.every(r => /^\/opportunites\/[a-z0-9-]+$/.test(r.path)))
  assert.equal(new Set(roles.map(r => r.path)).size, roles.length)
  const browser = await chromium.launch(process.env.SALUS_TEST_CHROME ?
    { executablePath: process.env.SALUS_TEST_CHROME } : {})
  let failures = 0
  try {
    const proof = await browser.newPage()
    const response = await proof.goto(address(index), { waitUntil: 'domcontentloaded' })
    assert.equal(response.status(), 200)
    const image = await proof.locator('meta[property="og:image"]').getAttribute('content')
    assert.equal(image, preview['og:image'])
    assert.equal(image, preview['twitter:image'])
    assert.equal(new URL(image).origin, 'https://static.wixstatic.com')
    const logo = await proof.goto(image, { waitUntil: 'load' })
    assert.equal(logo.status(), 200)
    assert.deepEqual(await proof.locator('img').evaluate(img => [img.naturalWidth, img.naturalHeight]),
      [Number(preview['og:image:width']), Number(preview['og:image:height'])])
    await proof.close()
    await Promise.all(profiles.map(async width => {
      const viewport = { width, height: 860 }
      const context = await browser.newContext({
        ...(width === 390 ? devices['iPhone 13'] : {}), viewport, screen: viewport,
        serviceWorkers: 'block', deviceScaleFactor: 1, reducedMotion: 'reduce'
      })
      try {
        for (const role of roles) {
          try {
            await inspect(context, width, role)
          } catch (error) {
            failures++
            console.error('FAIL', role.path, width, error.message.split('\n')[0])
          }
        }
      } finally {
        await context.close()
      }
    }))
  } finally {
    await browser.close()
  }
  console.log({ profiles, pages: roles.length, fresh, failures })
  assert.equal(failures, 0)
}

run().catch(error => { console.error(error.message); process.exitCode = 1 })
