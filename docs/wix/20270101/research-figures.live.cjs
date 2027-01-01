const {chromium,devices}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict')
const read=n=>fs.readFileSync(require('node:path').join(__dirname,n),'utf8').trim().replace(/\r/g,'')
const preview=process.argv.includes('--preview'),before=read('../20261231/research-goals.html'),after=read('research-figures.html')
const exact={"about": "Our Knowledge Library contains over 24,000 documents, and over 18,000 live OSINT sources.", "salintel": "Our libraries contain over 24,000 documents and use over 18,000 live sources of open-source intelligence (OSINT)."}
assert.ok(after.length<3000)
const site='https://www.salus.solutions'
const queue=['about','salintel'].flatMap(path=>[390,1366,320,768].map(w=>({path,w})))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 let failures=0
 async function run(){
 while(queue.length){
 const {path,w}=queue.shift(),url=site+'/'+path
 const p=await b.newPage({...(w<600?devices['iPhone 13']:{}),viewport:{width:w,height:930},deviceScaleFactor:1,serviceWorkers:'block'})
 try{
 let found=0
 if(preview)await p.route(url,async route=>{
 const response=await route.fetch(),body=(await response.text()).replace(/\r/g,'')
 found=body.split(before).length-1
 await route.fulfill({response,body:body.replace(before,()=>after)})
 })
 const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000})
 if([429,503].includes(res.status()))queue.length=0
 assert.equal(res.status(),200)
 if(preview)assert.equal(found,1,'original')
 assert.equal((await res.text()).replace(/\r/g,'').split(after).length,2,'source')
 assert.ok(!(await res.text()).replace(/\r/g,'').includes(before))
 const item=p.locator('#ss31 .researchScope')
 await item.waitFor({timeout:15000})
 await p.waitForTimeout(3500)
 await item.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}))
 await p.waitForTimeout(650)
 assert.ok((await item.innerText()).endsWith(exact[path]))
 const result=await item.evaluate(e=>{
 const b=e.getBoundingClientRect(),r=e.getRootNode(),tip=e.nextElementSibling
 return [r.querySelectorAll('.researchScope').length,b.left>=0&&b.right<=innerWidth+1,b.bottom<=tip.getBoundingClientRect().top+1,document.documentElement.scrollWidth<=innerWidth+1,!!r.querySelector('.lead')?.innerText,tip.matches('details.purpose29'),e.innerText.includes('24,000')&&e.innerText.includes('18,000')&&!e.innerText.includes('goals'),!!r.querySelector('audio')]
 })
 console.log(path,w,result.map(Number).join(''))
 if(process.env.SALUS_PUBLIC_SCREENSHOTS==='1')await p.screenshot({path:'research-'+(preview?'preview':'live')+path+w+'.jpg'})
 assert.ok(result[0]===1&&result.slice(1,7).every(Boolean))
 const toggle=p.locator('#ss31 .purpose29 summary').first()
 await toggle.press('Enter',{timeout:5000})
 assert.ok(await toggle.evaluate(e=>e.parentElement.open))
 }catch(e){console.error(path,w,e.message.slice(0,80));failures++}
 finally{await p.close()}
 }}
 try{await Promise.all([run(),run()])}finally{await b.close()}
 if(failures)process.exitCode=1
})()