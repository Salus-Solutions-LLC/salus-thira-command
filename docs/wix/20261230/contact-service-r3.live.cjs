// With Playwright installed, run from this directory using node contact-service-r3.live.cjs.
// Use a new signed-out context. Test the public journey up to entry. Do not send a form.
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const { createHash } = require('node:crypto')
const { chromium, devices } = require('playwright')
const read = name => fs.readFileSync(path.join(__dirname, name), 'utf8').replace(/\r/g,'').trim()
const digest = data => createHash('sha256').update(data).digest('hex')
const prior = read('../20261229/published/member-link-recovery-r2.html')
const added = read('contact-service-r3.html')
const deployed = prior + '\n' + added
const services = JSON.parse(added.match(/^const services=(\{.+\})$/m)[1])
const base = 'https://www.salus.solutions'
assert.equal(digest(deployed),'090ed42a4514362e7bef4ad3b8acb79995db3566b87063a4403f33f72575ac34')
assert.equal(Object.keys(services).length,25)
assert(Object.keys(services).every(p => /^\/services\/[a-z.-]+$/.test(p)))

async function check(browser, width, servicePath) {
  const context = await browser.newContext({
    ...(width <= 412 ? devices[width === 412 ? 'Pixel 5' : 'iPhone 13'] : {}),
    viewport: { width, height: 850 }, screen: { width, height: 850 },
    serviceWorkers: 'block', reducedMotion: 'reduce', deviceScaleFactor: 1
  })
  try {
    await context.addInitScript(() => {
      document.addEventListener('submit', e => {
        e.preventDefault()
        e.stopImmediatePropagation()
        window.submissionBlocked = true
      }, true)
    })
    const page = await context.newPage()
    const service = services[servicePath] || ''
    let target = page
    const dest = base + '/contact' + (service ? '#hire=' + servicePath.slice('/services/'.length) : '')
    if (service) {
      const response = await page.goto(base + servicePath, { waitUntil: 'domcontentloaded' })
      assert(response.ok())
      const hire = page.locator('#ssRoute a[data-hire]').first()
      const talk = page.locator('#ssRoute .hire29 a:not([data-hire])').first()
      await hire.waitFor({state:'visible'})
      assert.equal(await hire.innerText(), 'Ready to hire')
      assert.equal(await hire.getAttribute('aria-label'), 'Ready to hire Salus for ' + service)
      assert.equal(new URL(await hire.getAttribute('href'),base).href,dest)
      assert.equal(new URL(await talk.getAttribute('href'),base).href,base+'/contact')
      const x = await hire.boundingBox(), y = await talk.boundingBox()
      assert(x.x + x.width <= y.x + 1 && Math.abs(x.y-y.y)<15)
      const next = await hire.getAttribute('target') === '_blank' ? context.waitForEvent('page') : Promise.resolve(page)
      await hire.click()
      target = await next
      await target.waitForURL(dest,{waitUntil:'domcontentloaded'})
    } else {
      const response = await page.goto(dest,{waitUntil:'domcontentloaded'})
      assert(response.ok() && (await response.text()).replace(/\r/g,'').includes(deployed))
    }
    const form = target.locator('form#comp-lf15xkyv1')
    await form.waitFor({state:'visible'})
    await target.locator('#askSalus h1').waitFor({state:'visible'})
    await target.waitForTimeout(12000)
    assert.equal(await target.locator('#askSalus h1').innerText(),service?'Request '+service:'Talk to Salus')
    assert.equal(await form.locator('#input_comp-lf15xkzq1').inputValue(),service?'Request: '+service:'')
    if (service) {
      const title = form.locator('#comp-lf15xkyy')
      assert.equal((await title.innerText()).replace(/\s+/g,' ').trim(),service)
      const rect = await title.boundingBox()
      assert(rect && rect.y>=0 && rect.y + rect.height <= 850)
    }
    assert.equal(await form.locator('input:visible,textarea:visible').count(),5)
    assert.equal(await target.locator('#askSalus a[href="/groups"]').count(),1)
    await target.locator('#askSalus button').press('Enter')
    await target.waitForFunction(()=>!!document.activeElement?.closest('#comp-my94rn1h'))
    assert(await target.evaluate(()=>!window.submissionBlocked && document.documentElement.scrollWidth <= innerWidth))
    assert.equal(target.url(),dest)
  } finally { await context.close() }
}
;(async()=>{
  const browser = await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME || undefined, args:['--mute-audio']})
  try {
    const paths = process.argv.includes('--every-service') ? Object.keys(services) : ['/services/large-event-ops']
    for (const width of [1366,390]) for (const p of ['',...paths]) await check(browser,width,p)
  } finally { await browser.close() }
})().catch(e=>{ console.error(e.name); process.exitCode=1 })
