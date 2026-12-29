// With Playwright and Chromium installed, follow the public Services menu in both layouts.
const {chromium, devices}=require('playwright')
const assert=require('node:assert/strict')
const site='https://www.salus.solutions'
const directory=site+'/services'
async function run(browser,width){
 const phone=width<500
 const p=await browser.newPage({...(phone?devices['iPhone 13']:{}),viewport:{width,height:950},deviceScaleFactor:1,serviceWorkers:'block'})
 p.setDefaultTimeout(18000)
 try{
 const select=p.locator('.chooseService29 select'), button=p.locator('.chooseService29 button')
 await p.goto(directory,{waitUntil:'domcontentloaded'})
 await select.waitFor({state:'visible'})
 await p.waitForTimeout(3600)
 const items=await select.evaluate(e=>[...e.options].slice(1).map(o=>[o.text,o.value]))
 const expected=await p.locator('.needs29 a[href^="/services/"]').evaluateAll(a=>a.map(e=>e.pathname))
 assert.equal(new Set(expected).size,25)
 assert.deepEqual(items.map(x=>x[1]).sort(),expected.sort())
 assert.equal(await p.locator('.finder select').count(),0)
 for(const [name,path] of items){
  assert.match(path,/^\/services\/[a-z.-]+$/)
  await select.selectOption(path)
  assert.ok(await button.isEnabled())
  if(phone)await button.tap()
  else{await select.press('Tab');assert.ok(await button.evaluate(b=>b.matches(':focus')));await button.press('Enter')}
  await p.waitForURL(site+path,{waitUntil:'domcontentloaded'})
  const title=p.locator('.ssDuo h2').first()
  await p.locator('.ssProof .clear29').first().waitFor({state:'visible'})
  assert.equal((await title.innerText()).trim(),name)
  assert.ok(await p.locator('.ssDuo a[href="/contact"]').first().isVisible())
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1))
  console.log(width,path,'verified')
  await p.goBack({waitUntil:'domcontentloaded'})
  await p.waitForURL(directory)
  await select.waitFor({state:'visible'})
  await p.waitForTimeout(2800)
 }
 await p.goto(site+'/level-1a-assessment',{waitUntil:'domcontentloaded'})
 const footer=p.locator('[data-salus-footer]:visible').first()
 await footer.waitFor({state:'visible'})
 const main=p.locator('#comp-mw45r8pu')
 // On phones Wix can defer the entire assessment until the visitor scrolls.
 // Its height can also change after the first scroll as the content loads.
 const scrollToFooter=()=>footer.evaluate(e=>window.scrollTo({top:scrollY+e.getBoundingClientRect().top-520,behavior:'instant'}))
 await p.waitForTimeout(4400)
 await scrollToFooter()
 await main.locator('h1').waitFor({state:'visible'})
 await main.locator('a:visible').filter({hasText:/Return to Protection Advisor/i}).first().waitFor()
 await scrollToFooter()
 await p.waitForTimeout(1200)
 assert.equal((await main.locator('h1').innerText()).trim(),'Level 1A Assessment')
 assert.ok(await p.locator('#comp-mw16ycgb').isHidden())
 for(const name of [/Buy Level 1A/i,/Return to Protection Advisor/i]){
  assert.ok(await p.locator('#PAGES_CONTAINER a:visible').filter({hasText:name}).first().isVisible())
 }
 const rect=await main.boundingBox()
 const gap=(await footer.boundingBox()).y-rect.y-rect.height
 assert.ok(gap>=-2 && gap<120,'Check the space before the footer')
 console.log(width,'assessment footer verified')
 }finally{await p.close()}
}
;(async()=>{
 const browser=await chromium.launch()
 try{await Promise.all([1366,390].map(width=>run(browser,width)))}finally{await browser.close()}
})().catch(error=>{console.error(error.message);process.exitCode=1})
