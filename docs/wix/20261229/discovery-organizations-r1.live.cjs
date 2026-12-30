const {chromium,devices}=require('playwright')
;(async()=>{let b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
const fs=require("node:fs"),assert=require("node:assert/strict"),rows=[]
const base='https://www.salus.solutions/discoverylibrary-old',keys=['all','salus','hftp','infragard'],labels=['All organizations','Salus','HFTP','InfraGard']
const url=key=>base+(key==='all'?'':'?org='+key)+'#salus-discovery'
try{await Promise.all([320,390,1366].map(async width=>{
const p=await b.newPage({...(width===390?devices['iPhone 13']:{}),viewport:{width,height:800},screen:{width,height:800},deviceScaleFactor:1})
p.setDefaultTimeout(16000)

await p.goto(url('all'),{waitUntil:'domcontentloaded'})
for(const key of keys){
 const row={width,key};rows.push(row)
 try{
 if(key!=='all'){await p.locator('.orgNav29 a[data-org="'+key+'"]').click();await p.waitForURL(url(key),{waitUntil:'domcontentloaded'})}
 await p.locator('.orgNav29 a[aria-current][data-org="'+key+'"]').waitFor()
 await p.waitForTimeout(800)
 const nav=p.locator('.orgNav29')
 row.labels=await nav.locator('a').allTextContents()
 row.hrefs=await nav.locator('a').evaluateAll(a=>a.map(x=>x.href))
 row.count=await p.locator('#salus-discovery .index .card').count()
 row.message=await p.locator('#salus-discovery .index>p').allTextContents()
 row.wide=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
 row.canonical=await p.locator('link[rel=canonical]').first().getAttribute('href')
 assert.deepEqual(row.labels,labels);assert.deepEqual(row.hrefs,keys.map(url));assert(row.wide<=1)
 assert.equal(row.count,['salus','all'].includes(key)?17:0)
 if(!row.count)assert(row.message[0].includes(labels[keys.indexOf(key)]))
 if(key==='hftp'||key==='all')await nav.screenshot({path:'organization-live-check-'+width+'-'+key+'.png'})
 row.ok=true
 }catch(e){row.err=e.message.slice(0,140);break}
}
await p.close()}))}finally{await b.close();fs.writeFileSync('organization-live-check.json',JSON.stringify(rows));console.log(rows.length,rows.filter(r=>r.ok).length);assert.equal(rows.filter(r=>r.ok).length,12)}})()
