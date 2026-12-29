const {chromium,devices}=require('playwright')
const assert=require('node:assert/strict'),fs=require('node:fs')
process.chdir(__dirname)
const tests=[1366,390,320,1024,768,1920]
const src=fs.readFileSync('review-navigation.html','utf8').replace(/\r/g,'').trim()
const site='https://www.salus.solutions',url=site+'/protection-advisor'
const embed='https://salcapa.salus.solutions/protection-advisor/embed'
;(async()=>{
 const b=await chromium.launch()
 const work=tests.map(Number)
 async function run(){
 while(work.length){
 const w=work.shift(),touch=w<550,controls={...(touch?devices['iPhone 13']:{}),viewport:{width:w,height:880},screen:{width:w,height:880},deviceScaleFactor:1,serviceWorkers:'block'}
 const p=await b.newPage(controls)
 const q={w,requests:0,extraTabs:0};p.setDefaultTimeout(9000)
 p.on('request',r=>{if(r.url()===embed)q.requests++})
 p.on('popup',()=>q.extraTabs++)
 try{
 const res=await p.goto(url,{waitUntil:'domcontentloaded'})
 assert.equal((await res.text()).replace(/\r/g,'').split(src).length,2,'version')
 await p.waitForTimeout(4900)
 const start=p.locator('a[href="'+embed+'"]:visible').first()
 q.start=await start.innerText()
 assert.equal(q.requests,0)
 if(touch)await start.tap();else await start.press('Enter')
 const box=p.locator('#salusReviewDialog29'),back=box.getByRole('button',{name:'Back to Salus website'})
 await back.waitFor({state:'visible'})
 const input=p.frameLocator('iframe[title="Protection Advisor readiness questions"]').locator('select:visible').first()
 await input.waitFor({state:'visible',timeout:22000})
 await p.waitForTimeout(1300)
 q.home=await box.locator('header a').getAttribute('href')
 assert.equal(q.home,'/')
 q.ready=await box.locator('aside').isHidden()
 assert.equal(q.ready,true)
 assert.equal(await box.locator('iframe').getAttribute('src'),embed)
 assert.equal(await box.evaluate(e=>e.scrollWidth<=e.clientWidth+1),true)
 assert.equal(await input.evaluate(e=>e.ownerDocument.documentElement.scrollWidth<=e.ownerDocument.documentElement.clientWidth+1),true)
 const size=await back.boundingBox()
 assert.ok(size.y>=0&&size.height>=44&&size.y<80)
 await input.selectOption({index:1})
 const val=await input.inputValue()
 await input.evaluate(e=>e.ownerDocument.defaultView.scrollTo(0,500))
 assert.ok(Math.abs((await back.boundingBox()).y-size.y)<1)
 if(touch)await back.tap();else await back.click()
 await box.waitFor({state:'hidden'})
 assert.equal(p.url(),url)
 if(touch)await start.tap();else await start.press('Enter')
 await back.waitFor()
 assert.equal(await input.inputValue(),val)
 if(touch)await back.tap();else await p.keyboard.press('Escape')
 await box.waitFor({state:'hidden'})
 assert.equal(q.extraTabs,0)
 assert.equal(q.requests,1)
 q.ok=true
 }catch(e){q.error=e.message.slice(0,180);process.exitCode=1}
 finally{console.log(q);await p.close()}
 }
 }
 try{await Promise.all([run(),run()])}finally{await b.close()}
})()
