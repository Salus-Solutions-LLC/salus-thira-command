// Public rendering only. Supply a fresh SALUS_CHECK_OUT path. No submissions.
const fs=require('node:fs'),{chromium,devices}=require('playwright'),assert=require('node:assert/strict')
const src=n=>fs.readFileSync(__dirname+'/accessibility-mobile-r'+n+'.html','utf8').replace(/\r/g,'').trim()
const live=process.argv[2]==='live'
assert(live||process.argv[2]==='preview')
const old=src(15),next=src(16),log=process.env.SALUS_CHECK_OUT
assert(!fs.existsSync(log))
const matches={
'/how-salus-works':'How Salus Works',
'/salops-incident-and-crisis-support':'SalOPS™ Incident and Crisis Support',
'/salops-protective-operations':'SalOPS™ Protective Operations',
'/salops-readiness-and-preparedness':'SalOPS™ Readiness and Preparedness',
'/salops-recovery-and-sustainment':'SalOPS™ Recovery and Sustainment',
'/':'Protect your people. Prepare your team.',
'/services':'Salus services — What do you need help with?',
'/level-1a-assessment':'Level 1A security assessment',
'/contact':'Contact'}
const jobs=Object.keys(matches).flatMap((route,i)=>(i<5?[390,1366,320,768,430]:[390,1366]).map(width=>({route,width})))
const results=[]
;(async()=>{
const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
async function worker(){while(jobs.length){
 const {route,width}=jobs.shift(),screen={width,height:900},url='https://www.salus.solutions'+route
 const p=await browser.newPage({...(width<600?devices['iPhone 13']:{}),screen,viewport:screen,deviceScaleFactor:1,serviceWorkers:'block'})
 const r={route,width,at:new Date().toISOString()}
 results.push(r)
 try{
 if(!live)await p.route(url,async h=>{
 const response=await h.fetch({maxRedirects:0}),s=(await response.text()).replace(/\r/g,'')
 r.old=s.split(old).length-1
 if(response.status()===429)jobs.length=0
 if(r.old!==1||!response.ok())return h.abort()
 await h.fulfill({response,body:s.replace(old,()=>next)})
 },{times:1})
 const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:38000})
 if(res.status()===429)jobs.length=0
 r.http=res.status()
 assert.equal(r.http,200)
 assert.equal(p.url(),url)
 const body=(await res.text()).replace(/\r/g,'')
 r.rev=body.split(next).length-1
 assert.equal(r.rev,1)
 assert.equal(body.includes(old),false)
 const ax=await p.context().newCDPSession(p)
 async function read(){
 const t=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role.value==='heading'&&n.properties.some(x=>x.name==='level'&&x.value.value===1)).map(n=>n.name.value.trim())
 return {...await p.evaluate(()=>{
 const doc=document.documentElement
 return {viewport:innerWidth,x:doc.scrollWidth-innerWidth,desc:!!document.querySelector('meta[name=description]')?.content,title:document.title,canonical:document.querySelector('link[rel=canonical]')?.href,og:!!document.querySelector('meta[property="og:title"]')?.content}
 }),t}}
 await p.waitForTimeout(4600)
 r.open=await read()
 await p.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
 await p.waitForTimeout(1550)
 r.end=await read()
 await p.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}))
 await p.waitForTimeout(750)
 r.back=await read()
 for(const s of [r.open,r.end,r.back]){
 assert.deepEqual(s.t,[matches[route]])
 assert(s.x<=1&&s.desc&&s.title&&s.og&&s.canonical===url)
 }
 r.pass=true
 }catch(e){r.error=e.message.slice(0,145)}
 finally{await p.close()}
}}
try{await Promise.all([worker(),worker(),worker()])}finally{await browser.close()}
fs.writeFileSync(log,JSON.stringify(results,null,2),{flag:'wx'})
console.log(results.length,results.filter(r=>!r.pass).map(r=>[r.route,r.width,r.error?.slice(0,75)]))
if(results.length!==33||!results.every(r=>r.pass))process.exitCode=1
})().catch(e=>{console.error(e.message);process.exitCode=1})