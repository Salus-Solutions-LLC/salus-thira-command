const {chromium,devices}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict')
process.chdir(__dirname)
const preview=process.argv.includes('--preview')
const source=name=>fs.readFileSync(name,'utf8').replace(/\r/g,'').trim()
const pairs=[['visitor-clarity.html','service-disclosures-r2.html'],['service-heading-r8.html','service-heading-r9.html']].map(x=>x.map(source))
const results=[]
;(async()=>{
const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
const site='https://www.salus.solutions'
try{
for(let w of [390,1366]){
let page=await b.newPage({...(w===390?devices['iPhone 13']:{}),viewport:{width:w,height:920},screen:{width:w,height:920},deviceScaleFactor:1,serviceWorkers:'block'})
let path=[],seen=0
if(preview)await page.route(/^https:\/\/www\.salus\.solutions\//,async r=>{
 if(!r.request().isNavigationRequest()||r.request().frame()!==page.mainFrame())return r.continue()
 const res=await r.fetch({maxRedirects:0})
 if(res.status()!==200)return r.fulfill({response:res})
 let html=(await res.text()).replace(/\r/g,'')
 for(const [old,now] of pairs){
  if(html.split(old).length!==2)return r.fulfill({response:res})
  html=html.replace(old,()=>now)
 }
 seen++
 await r.fulfill({response:res,body:html})
})
try {
page.setDefaultTimeout(16000)
const go=async(url,sel)=>{
 const a=page.locator(sel+':visible').first()
 await a.waitFor({state:'visible'})
 assert.equal(await a.evaluate(e=>e.href),site+url)
 await a.click()
 await page.waitForURL(site+url,{waitUntil:'domcontentloaded'})
 await page.locator('.plainNav29').first().waitFor({state:'attached'})
 path.push(url)
}
const follow=async url=>{
 if(w===390)await page.locator('header button.more:visible').first().click()
 await go(url,(w===390?'.menuLinks':'.plainNav29')+' a[href$="'+url+'"]')
}
const home=await page.goto(site+'/',{waitUntil:'domcontentloaded'})
assert.equal(home.status(),200)
if(preview)assert.ok(seen>0,'Preview not installed')
else {const html=(await home.text()).replace(/\r/g,'');for(const [,now] of pairs)assert.ok(html.includes(now),'Stale public source')}
await page.locator('#ssExercise[data-choice="closed"]').first().waitFor({state:'attached'})
await go('/protection-advisor','.ssOpening a.primary')
await page.locator(w===390?'.start29':'.hero .primary').first().waitFor({state:'visible'})
await follow('/level-1a-assessment')
assert.match(await page.locator('#ssRoute .lead').first().innerText(),/1,495.*one integrated/)
await go('/protection-advisor','a.free29')
await follow('/services')
await page.locator('.needs29 summary').first().click()
await go('/services/crisis-communications','.needs29 a[href="/services/crisis-communications"]')
assert.equal(await page.locator('.ssProof details[open]').count(),0)
await go('/contact','.ssDuo a[href="/contact"]')
assert.equal(await page.locator('#ssRoute .actions a').first().getAttribute('href'),'tel:+18884966668')
results.push({w,path,preview,seen})
console.log(w,'paths OK',path.join(' '))
}catch(e){console.log(w,path,e.message.slice(0,290));process.exitCode=1}finally{await page.close()}
}
}finally{await b.close();if(process.env.SALUS_QA_DIR)fs.writeFileSync(process.env.SALUS_QA_DIR+'.json',JSON.stringify({at:new Date().toISOString(),results}),{flag:'wx'})}})().catch(e=>{console.log(e.message);process.exitCode=1})
