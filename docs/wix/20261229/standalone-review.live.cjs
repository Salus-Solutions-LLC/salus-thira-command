const {chromium,devices}=require('playwright')
const assert=require('node:assert/strict')
process.chdir(__dirname)
const url='https://salcapa.salus.solutions/protection-advisor/embed'
const site='https://www.salus.solutions'
;(async()=>{
 const b=await chromium.launch()
 try{for(let w of [1366,390,320,1024]){
 const p=await b.newPage({...(w<550?devices['iPhone 13']:{}),viewport:{width:w,height:810},deviceScaleFactor:1,serviceWorkers:'block'})
 p.setDefaultTimeout(10000)
 const r=await p.goto(url,{waitUntil:'domcontentloaded'})
 assert.equal(r.status(),200)
 const nav=p.locator('.review-site-nav')
 await nav.waitFor()
 const link=nav.locator('a')
 assert.deepEqual(await link.evaluateAll(a=>a.map(e=>e.href)),[site+'/',site+'/services'])
 assert.ok(await p.locator('a[href="#accountAccess"]').first().isVisible())
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 const field=p.locator('select:visible').first()
 await field.selectOption({index:1})
 const val=await field.inputValue()
 await p.evaluate(()=>window.scrollTo(0,500))
 assert.ok((await nav.boundingBox()).y<=10)
 for(let i=0;i<2;i++){
 const created=p.context().waitForEvent('page')
 if(w<550)await link.nth(i).tap();else await link.nth(i).press('Enter')
 const dest=await created
 await dest.waitForURL(i?site+'/services':site+'/',{waitUntil:'domcontentloaded'})
 assert.equal(await dest.evaluate(()=>window.opener===null),true)
 await dest.close()
 assert.equal(await field.inputValue(),val)
 }
 await p.goto(site+'/protection-advisor',{waitUntil:'domcontentloaded'})
 await p.waitForTimeout(4100)
 await p.locator('a[href="'+url+'"]:visible').first().click()
 await p.locator('#salusReviewDialog29 button').waitFor()
 const review=p.frameLocator('#salusReviewDialog29 iframe')
 await review.locator('.review-site-nav').waitFor({state:'attached'})
 assert.equal(await review.locator('.review-site-nav').isHidden(),true)
 assert.ok(await review.locator('select:visible').first().isVisible())
 console.log(w,'direct home, services, embedded navigation OK')
 await p.close()
 }}finally{await b.close()}
})()
