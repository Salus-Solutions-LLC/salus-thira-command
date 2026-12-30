// Use a fresh signed-out browser. No account, message, order or form is submitted.
// With Playwright installed, run node r6-cross-check.cjs
const fs = require('node:fs')
const assert = require('node:assert/strict')
const path = require('node:path')
const { createHash } = require('node:crypto')
const { chromium, devices } = require('playwright')
const site = 'https://www.salus.solutions'
const source = fs.readFileSync(path.join(__dirname,'readable-wix-controls-r6.html'),'utf8').replace(/\r/g,'')
assert.equal(createHash('sha256').update(source).digest('hex'),'5d34f35dcd87342c908dfa0a36b277e9765c3f84cca55e9cf16936631b0412a4')

const checks = [
  ['/search', checkSearch],
  ['/apply-now/partnerwithsalus', checkForm],
  ['/healthcare-ems', checkRegion],
  ['/privacy-notice', checkHeadings]
]

async function checkSearch(page) {
  const tabs = page.locator('main [data-hook="search-results-root"] [role=tab]:visible')
  await tabs.nth(1).waitFor()
  assert.equal(await tabs.count(),2)
  for (const [i,action] of [[0,'initial'],[1,'pointer'],[0,'keyboard']]) {
    if (action === 'pointer') {
      if (page.viewportSize().width===390) await tabs.nth(i).tap()
      else await tabs.nth(i).click()
    }
    if (action === 'keyboard') await tabs.nth(i).press('Enter')
    await page.waitForFunction(index=>{
      const root = document.querySelector('main [data-hook="search-results-root"]')
      if(!root)return false
      const tabs = [...root.querySelectorAll('[role=tab]')].filter(t=>t.offsetHeight)
      const tab = tabs[index], id = tab?.getAttribute('aria-controls')
      const panel = id && document.getElementById(id)
      if (!panel || !panel.offsetHeight || !tab.id || !panel.matches('[role=tabpanel]')) return false
      return tab.getAttribute('aria-selected')==='true' && panel.getAttribute('aria-labelledby')===tab.id &&
        document.getElementById(tab.id)===tab && tabs.filter(t=>t.getAttribute('aria-selected')==='true').length===1 &&
        tabs.every(t=>t===tab || t.getAttribute('aria-selected')==='false') &&
        [tab.id,id].every(x=>document.querySelectorAll('[id="'+CSS.escape(x)+'"]').length===1)
    },i,{timeout:17000})
  }
}

async function checkForm(page) {
  const submit = page.locator('main form#comp-ll6s71qc1 button.wixui-button[aria-label="Submit"]:visible')
  await submit.waitFor()
  await page.waitForFunction(()=>{
    const b=document.querySelector('main form#comp-ll6s71qc1 button.wixui-button[aria-label="Submit"]')
    const text=b?.querySelector('.wixui-button__label')
    return text && getComputedStyle(text).color==='rgb(255, 255, 255)' &&
      ['rgb(173, 66, 24)','rgb(146, 55, 18)'].includes(getComputedStyle(b).backgroundColor)
  })
  assert.equal(await submit.count(),1)
}

async function checkRegion(page) {
  const exercise=page.locator('[data-industry][role=region][aria-label="Industry exercise"]')
  await exercise.waitFor({state:'visible'})
  assert.equal(await exercise.count(),1)
}

async function checkHeadings(page) {
  await page.waitForFunction(()=>{
    const heads=[...document.querySelectorAll('main :is(h1,h2,h3,h4,h5,h6,[role=heading])')]
      .filter(n=>n.offsetHeight && n.innerText.trim() && !n.matches('[role=none],[role=presentation]'))
    const levels=heads.map(n=>Number(n.getAttribute('aria-level')||n.tagName[1]))
    return levels.length>1 && levels.every((v,i)=>v>0 && v<=(i?levels[i-1]:0)+1)
  })
}

;(async()=>{
  const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME || undefined,args:['--mute-audio']})
  try {
    for (const width of [1366,390]) {
      const ctx=await browser.newContext({...(width===390 ? devices['iPhone 13'] : {}),
        viewport:{width,height:850},screen:{width,height:850},deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
      try {
        for(const [uri,check] of checks) {
          const page=await ctx.newPage()
          try {
            if(process.argv.includes('--preview')){
              const old=fs.readFileSync(path.join(__dirname,fs.existsSync(path.join(__dirname,'readable-wix-controls-r5.html'))?'readable-wix-controls-r5.html':'readable-wix-controls-r5a.html'),'utf8').replace(/\r/g,'').trim()
              await page.route(site+uri,async route=>{
               const response=await route.fetch({maxRedirects:0})
               const body=(await response.text()).replace(/\r/g,'')
               await route.fulfill({response,body:body.split(old).length===2?body.replace(old,()=>source):body})
              })
            }
            const response=await page.goto(site+uri,{waitUntil:'domcontentloaded',timeout:45000})
            assert.equal(response.status(),200)
            const body=(await response.text()).replace(/\r/g,'')
            assert.equal(body.split(source.trim()).length,2,'Expected one copy of the published controls')
            await page.waitForLoadState('load')
            await page.waitForFunction(()=>!!document.getElementById('salus-readable-actions'))
            await check(page)
            assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
            console.log('Passed',width,uri)
          } catch(e) {
            console.error('Check failed',width,uri,e.name,e.message.split('\n')[0].slice(0,100))
            throw e
          } finally { await page.close() }
        }
      } finally { await ctx.close() }
    }
  } finally { await browser.close() }
})().catch(()=>{ process.exitCode=1 })
