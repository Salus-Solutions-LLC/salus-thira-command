const {chromium,devices}=require('playwright')
const assert=require('node:assert/strict'),fs=require('node:fs')
process.chdir(__dirname)

const src=fs.readFileSync('review-navigation.html','utf8').replace(/\r/g,'').trim()
const site='https://www.salus.solutions'
;(async()=>{
 const b=await chromium.launch()
 const work=['incident-and-crisis-support','recovery-and-sustainment','protective-operations','readiness-and-preparedness'].flatMap(k=>[390,1366].map(w=>[k,w]))
 async function run(){
 while(work.length){
 const [k,w]=work.shift(),url=site+'/salops-'+k
 const p=await b.newPage({...(w===390?devices['iPhone 13']:{}),viewport:{width:w,height:950},deviceScaleFactor:1,serviceWorkers:'block'})
 try{
 const res=await p.goto(url,{waitUntil:'domcontentloaded'})
 assert.equal((await res.text()).replace(/\r/g,'').split(src).length,2,'version')
 await p.waitForTimeout(4500)
 const footer=p.locator('[data-salus-footer]:visible').first()
 for(let i=0;i<2;i++){await footer.evaluate(e=>window.scrollTo({top:scrollY+e.getBoundingClientRect().top-540,behavior:'instant'}));await p.waitForTimeout(1100)}
 const paths=await p.locator('#PAGES_CONTAINER a:visible').evaluateAll(links=>links.filter(a=>/Explore .*SalOPS|Back to SalOPS/i.test(a.innerText)).map(a=>a.pathname))
 console.log(w,k,paths)
 assert.deepEqual(paths.sort(),['/salops','/services'])
 }catch(e){console.log(w,k,e.message.slice(0,110));process.exitCode=1}finally{await p.close()}
 }
 }
 try{await Promise.all([run(),run()])}finally{await b.close()}
})()
