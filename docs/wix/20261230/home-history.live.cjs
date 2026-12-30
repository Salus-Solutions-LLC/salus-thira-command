// Check the original Wix page before enhancements and the rendered visitor view.
// With Playwright installed, run node home-history.live.cjs
const assert = require('node:assert/strict')
const { chromium, devices } = require('playwright')
const base = 'https://www.salus.solutions'
const heading = 'Serving organizations since 2017'
const history = 'Serving government agencies and private organizations since 2017.'
const body = 'Salus Solutions supports government agencies and private organizations in public safety, national and homeland security, emergency management, and operational readiness.'
const legacy = /Salus(?: Solutions)?\s+(?:celebrates|marks|is celebrating)\s+(?:ten|nine|\d+)\s+years?\b/i

async function visit(browser,device,route,scripts) {
  const page=await browser.newPage({
    ...(device==='Desktop' ? {viewport:{width:1366,height:900}} : devices[device]),
    serviceWorkers:'block',reducedMotion:'reduce',javaScriptEnabled:scripts,deviceScaleFactor:1
  })
  try {
    const response=await page.goto(base+route,{waitUntil:'domcontentloaded',timeout:45000})
    assert.equal(response.status(),200)
    const html=await response.text()
    const original=html.replace(/<(script|style|template)\b[^>]*>[\s\S]*?<\/\1>/gi,' ')
      .replace(/<[^>]+>/g,' ').replace(/&nbsp;|\u00a0/g,' ').replace(/\s+/g,' ')
    assert(original.includes(heading) && original.includes(body),'Original text must include the verified year and service scope')
    assert(!legacy.test(original),'A rotating year count remains in the original homepage')
    const canonical = await page.locator('link[rel="canonical"]').getAttribute('href')
    assert.equal(new URL(canonical).href,base+'/')
    if(scripts) {
      const record=page.locator('#ssHistory')
      await record.waitFor({state:'visible'})
      await page.waitForLoadState('load')
      await record.scrollIntoViewIfNeeded()
      await page.waitForFunction(()=>!!document.querySelector('#salus-public-site,#ss31')?.shadowRoot?.querySelector('#ssExercise[data-choice]'))
      assert.equal(await record.count(),1)
      assert.equal(await record.locator('span').innerText(),history)
      assert.equal(await record.locator('a').getAttribute('href'),'/about#customer-comments')
      assert(!legacy.test(await page.locator('body').innerText()))
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    }
    console.log('Passed',device,route,scripts?'rendered':'original')
  } finally { await page.close() }
}

;(async()=>{
  const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME || undefined,args:['--mute-audio']})
  try {
    for(const route of ['/','/home']) {
      for(const device of ['iPhone 13','Pixel 7','Desktop']) await visit(browser,device,route,true)
      await visit(browser,'iPhone 13',route,false)
    }
  } finally { await browser.close() }
})().catch(e=>{console.error(e.name,e.message.split('\n')[0].slice(0,120));process.exitCode=1})
