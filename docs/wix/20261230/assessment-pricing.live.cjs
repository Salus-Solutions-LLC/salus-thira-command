// Read the public pricing listing. No checkout, login, or form action.
const assert = require('node:assert/strict')
const { chromium, devices } = require('playwright')
const { route, title, description } = require('./assessment-pricing.json')
const origin = 'https://www.salus.solutions'
const url = origin + route

async function check(page, name) {
  const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 40000 })
  assert.equal(response.status(), 200)
  assert.equal(page.url(), url)
  const raw = await response.text()
  await page.getByRole('button', { name: /Buy Now/i }).first().waitFor({ state: 'visible', timeout: 18000 })
  await page.waitForTimeout(4200)
  const result = await page.evaluate(async html => {
    await document.fonts.ready
    function metadata(doc) {
      const values = selector => [...doc.querySelectorAll(selector)].map(node =>
        node.getAttribute('content') || node.getAttribute('href') || node.textContent)
      const meta = key => values('meta[name="' + key + '"],meta[property="' + key + '"]')
      const services = [...doc.querySelectorAll('script[type="application/ld+json"]')]
        .map(element => JSON.parse(element.textContent))
        .flatMap(item => item['@graph'] || item)
        .filter(item => item['@type'] === 'Service')
      return {
        services,
        title: doc.title,
        description: meta('description'),
        ogTitle: meta('og:title'),
        ogDescription: meta('og:description'),
        twitterTitle: meta('twitter:title'),
        twitterDescription: meta('twitter:description'),
        robots: meta('robots'),
        canonical: values('link[rel="canonical"]')
      }
    }
    const roots = [document]
    for (const root of roots) {
      for (const element of root.querySelectorAll('*')) {
        if (element.shadowRoot) roots.push(element.shadowRoot)
      }
    }
    const visible = selector => roots.flatMap(r => [...r.querySelectorAll(selector)]).filter(
      n => n.offsetHeight && getComputedStyle(n).visibility !== 'hidden')
    const copy = visible('p,h1,h2,li').map(n => n.innerText).join(' ').replace(/\s+/g, ' ')
    return {
      source: metadata(new DOMParser().parseFromString(html, 'text/html')),
      rendered: metadata(document),
      price: /\$\s*1,495/.test(copy),
      outdated: /\$\s*1,500|four (separate )?(reports|sections)/i.test(copy),
      scope: /one defined site or function/i.test(copy),
      timing: /secure file transfer after confirming the paid order/i.test(copy),
      action: visible('button').some(n => /Buy Now/i.test(n.innerText)),
      overflow: document.documentElement.scrollWidth - window.innerWidth
    }
  }, raw)
  for (const view of [result.source, result.rendered]) {
    // The Wix listing already supplies this offer. A template must not add it a second time.
    assert.equal(view.services.length, 1, 'Expected one assessment service')
    const [service] = view.services
    assert.equal(service.url, url)
    assert.equal(service.offers.length, 1, 'Expected one assessment offer')
    const [offer] = service.offers
    assert.equal(offer['@type'], 'Offer')
    assert.equal(offer.url, url)
    assert.equal(offer.priceCurrency, 'USD')
    assert.equal(Number(offer.price), 1495)
    assert.match(offer.name, /Level 1A Assessment/)
    assert.equal(view.title, title)
    assert.deepEqual(view.canonical, [url])
    assert.deepEqual(view.robots, ['index'])
    assert.deepEqual(view.ogTitle, [title])
    assert.deepEqual(view.twitterTitle, [title])
    for (const k of ['description', 'ogDescription', 'twitterDescription']) {
      assert.deepEqual(view[k], [description])
    }
  }
  assert.ok(result.price && !result.outdated, 'Check the price and deliverable')
  assert.ok(result.scope && result.timing, 'Confirm the scope and secure transfer sequence')
  assert.ok(result.action && result.overflow <= 1, 'Check the purchase control and layout')
  console.log('PASS', name)
}

async function main() {
  assert.equal(route, '/pricing-plans/plans-pricing')
  const browser = await chromium.launch(process.env.SALUS_TEST_CHROME ?
    { executablePath: process.env.SALUS_TEST_CHROME } : {})
  try {
    // This wording must be reassessed if a second pricing listing is published.
    const sitemap = await browser.newPage()
    const response = await sitemap.goto(origin + '/pricing-plans-sitemap.xml', { waitUntil: 'load' })
    assert.equal(response.status(), 200)
    const paths = await sitemap.evaluate(xml => {
      const doc = new DOMParser().parseFromString(xml, 'application/xml')
      return [...doc.getElementsByTagNameNS('*', 'loc')].map(node => node.textContent.trim())
    }, await response.text())
    assert.deepEqual(paths, [url])
    await sitemap.close()
    for (const [name, width] of [['desktop', 1366], ['iPhone 13', 390], ['Pixel 7', 412]]) {
      const viewport = { width, height: 880 }
      const page = await browser.newPage({
        ...(name === 'desktop' ? {} : devices[name]), viewport, screen: viewport,
        serviceWorkers: 'block', deviceScaleFactor: 1, reducedMotion: 'reduce'
      })
      try {
        await check(page, name)
      } finally {
        await page.close()
      }
    }
  } finally {
    await browser.close()
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1 })
