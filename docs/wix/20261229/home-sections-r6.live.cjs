const fs=require('node:fs'),{chromium,devices}=require('playwright'),assert=require('node:assert/strict')
const src=n=>fs.readFileSync(__dirname+'/home-sections-r'+n+'.html','utf8').replace(/\r/g,'').trim()
const live=process.argv[2]==='live',old=src(5),next=src(6),out=process.env.SALUS_CHECK_OUT
assert(live||process.argv[2]==='preview')
assert(!fs.existsSync(out))
const cases=[['iPhone 13',390,'/'],['Pixel 7',412,'/'],['desktop',1366,'/'],['iPhone 13',320,'/home'],['desktop',390,'/'],['iPhone 13',430,'/'],['Pixel 7',360,'/home'],['desktop',768,'/home'],['iPhone 13',390,'/about'],['Pixel 7',412,'/services']]
const extra=process.argv.slice(3)
const jobs=cases.map(([name,width,route])=>({name,width,route,k:name.replaceAll(' ','')+'-'+width+'-'+(route.slice(1)||'root')})).filter(x=>!extra.length||extra.includes(x.k))
const rows=[]
;(async()=>{
const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
async function worker(){while(jobs.length){
const {name,width,route,k}=jobs.shift(),mobile=name!=='desktop',home=['/','/home'].includes(route)
const p=await b.newPage({...(mobile?devices[name]:{}),viewport:{width,height:870},screen:{width,height:870},serviceWorkers:'block',deviceScaleFactor:1})
const r={name,width,route,k,at:new Date().toISOString()};rows.push(r)
try{
const url='https://www.salus.solutions'+route
await p.setExtraHTTPHeaders({'Cache-Control':'no-cache'})
if(!live)await p.route(url,async h=>{
 const res=await h.fetch({maxRedirects:0}),body=(await res.text()).replace(/\r/g,'')
 r.old=body.split(old).length-1
 if(r.old!==1||!res.ok())return h.abort()
 await h.fulfill({response:res,body:body.replace(old,()=>next)})
},{times:1})
const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000})
r.http=res.status()
if(r.http===429)jobs.length=0
assert.equal(r.http,200)
const body=(await res.text()).replace(/\r/g,'')
r.rev=body.split(next).length-1
assert.equal(r.rev,1)
const measure=()=>p.evaluate(()=>{
const root=document.querySelector('#salus-public-site,#ss31')?.shadowRoot
const h=root?.querySelector('#ssHistory'),m=document.querySelector('#PAGES_CONTAINER')
const roots=[document];for(const a of roots)for(const el of a.querySelectorAll('*'))if(el.shadowRoot)roots.push(el.shadowRoot)
const f=roots.flatMap(t=>[...t.querySelectorAll('[data-salus-footer]')]).find(e=>e.offsetHeight)
const q=document.querySelector('#QUICK_ACTION_BAR')
const r=e=>e&&[e.getBoundingClientRect().top+scrollY,e.getBoundingClientRect().bottom+scrollY].map(Math.round)
const text=root?.textContent||''
return {marker:document.querySelector('#masterPage')?.hasAttribute('data-salus-home-ready'),history:r(h),comments:h?.querySelector('a')?.getAttribute('href'),footer:r(f),quick:r(q),original:m?.offsetHeight,height:document.documentElement.scrollHeight,x:document.documentElement.scrollWidth-innerWidth,view:innerWidth,lead:text.includes('identify operational and security gaps and turn compliance requirements into practical operations and emergency plans'),year:h?.textContent.includes('since 2017.'),start:!!root?.querySelector('a[href*="protection-advisor"]'),exercise:!!root?.querySelector('#ssExercise[data-choice]'),declaration:f?.shadowRoot?.textContent.includes('photographs and images may be real or generated.'),canonical:document.querySelector('link[rel=canonical]')?.href,title:document.title,desc:!!document.querySelector('meta[name=description]')?.content,og:!!document.querySelector('meta[property="og:title"]')?.content}
})
await p.waitForTimeout(1500)
r.early=await measure()
if(home){
 const start=Date.now()
 // Wix hydrates a second time on phones. Keep the early sample but test the settled layout.
 await p.waitForLoadState('load',{timeout:20000})
 await p.waitForTimeout(3400)
 r.hydrated=await measure()
 await p.waitForFunction(isMobile=>{
   const root=document.querySelector('#salus-public-site,#ss31')?.shadowRoot
   const history=root?.querySelector('#ssHistory')
   const ready=document.querySelector('#masterPage')?.hasAttribute('data-salus-home-ready')
   return history?.offsetWidth&&root.querySelector('#ssExercise[data-choice]')&&root.querySelector('audio[controls][src]')&&(!isMobile||ready)
 },mobile,{timeout:14000})
 r.readyMs=Date.now()-start+1500
 await p.waitForTimeout(720)
}else await p.waitForTimeout(3200)
r.first=await measure()
if(!home){
 assert(!r.first.marker&&r.first.original>0&&r.first.footer)
 r.pass=true;continue
}
assert(r.first.history && r.first.exercise,'Home content disappeared after hydration')
await p.evaluate(y=>window.scrollTo({top:y-90,behavior:'instant'}),r.first.history[0])
await p.waitForTimeout(1600)
r.settled=await measure()
 await p.evaluate(async()=>{
   for(let y=0;y<Math.min(document.documentElement.scrollHeight,10000);y+=600){
     window.scrollTo({top:y,behavior:'instant'})
     await new Promise(resolve=>setTimeout(resolve,130))
   }
   window.scrollTo({top:0,behavior:'instant'})
 })
 await p.waitForTimeout(1800)
 r.returned=await measure()
if(process.env.SALUS_QA_DIR)await p.screenshot({path:process.env.SALUS_QA_DIR+'-'+k+'.jpg',quality:80})
const ax=await p.context().newCDPSession(p)
r.h1=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role.value==='heading'&&n.properties.some(o=>o.name==='level'&&o.value.value===1)).map(n=>n.name.value)
const how=p.locator('summary').filter({hasText:/^How Salus works$/i}).filter({visible:true}).first()
if(mobile){
 await p.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}))
 const summary=p.locator('#ss31 summary').filter({hasText:/^How Salus works$/i}).first()
 await summary.click({timeout:4400})
 const details=summary.locator('..')
 const welcome=p.locator('#ss31 .ssOpening audio[controls]:visible')
 assert.equal(await welcome.count(),1)
 r.audio=await welcome.evaluate(a=>!!a.src&&a.getAttribute('aria-label')?.includes('Welcome to Salus')&&!a.error)
 assert.equal(await p.locator('#ss31 audio[controls]:visible').count(),1)
 const read=p.getByRole('button',{name:'Read transcript for Welcome to Salus',exact:true})
 assert.equal(await read.count(),1)
 r.transcript=await read.isVisible()
 assert(r.transcript)
 assert(await details.getByText('Read the exercise transcript',{exact:true}).first().isVisible())
 const pick=details.locator('select[aria-label="Choose a Salus process diagram"]').first()
 await pick.waitFor({state:'visible',timeout:6000})
 r.diagrams=[]
 for(let i=0;i<4;i++){
  await pick.selectOption(String(i))
  const btn=details.locator('button[aria-label^="Enlarge"]').first()
  await btn.locator('img').evaluate(img=>img.decode())
  r.diagrams.push((await btn.getAttribute('aria-label')).split(' diagram')[0])
 }
 await summary.click()
 await p.waitForTimeout(550)
}
await p.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
await p.waitForTimeout(1400)
r.last=await measure()
for(const v of [r.first,r.settled,r.returned,r.last]){
 assert(v.lead&&v.year&&v.start&&v.exercise&&v.declaration&&v.title&&v.desc&&v.og,'content or footer')
 assert.equal(v.comments,'/about#customer-comments')
 assert.equal(v.canonical,'https://www.salus.solutions/')
 assert(v.x<=1)
 assert(Math.abs(v.footer[0]-v.history[1]-24)<=2,'footer gap')
 assert.equal(v.original,0)
}
assert.deepEqual(r.h1,['Protect your people. Prepare your team.'])
if(mobile){assert(r.audio&&r.transcript);assert.equal(new Set(r.diagrams).size,4)}
r.pass=true
}catch(e){r.error=e.message.slice(0,185)}
finally{await p.close()}
}}
try{await Promise.all([worker(),worker(),worker()])}finally{await b.close()}
fs.writeFileSync(out,JSON.stringify(rows,null,2),{flag:'wx'})
console.log(rows.map(r=>[r.k,r.pass||r.error?.slice(0,61),r.settled?.height]))
if(!rows.length||!rows.every(r=>r.pass))process.exitCode=1
})().catch(e=>{console.error(e.message);process.exitCode=1})