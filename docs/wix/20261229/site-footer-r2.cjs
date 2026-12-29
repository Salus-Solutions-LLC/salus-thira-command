// Public pages only. No submission, sign-in or checkout.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium,devices}=require('playwright')
const origin='https://www.salus.solutions'
const mode=process.argv[2],out=process.env.SALUS_CHECK_OUT
assert(['preview','live'].includes(mode)&&out&&!fs.existsSync(out))
const load=file=>fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\r/g,'').trim()
const old=load('../20261228/site-footer.html'),next=load('site-footer-r2.html')
const intros=[
 "/group/cyber-enabled-cargo-theft/about",
 "/group/cyber-physical-operational-technology/about",
 "/group/emergency-readiness-across-jurisdictions/about",
 "/group/family-caregivers/about",
 "/group/independent-assurance-for-texas-school-safety/about",
 "/group/los-angeles-wildfires-independent-assessment/about",
 "/group/medical-clinics-protecting-care-and-continuity/about",
 "/group/meeting-professionals-industry-risk/about",
 "/group/synthetic-identity-and-trusted-authority/about",
 "/group/texas-flood-of-2025-independent-assessment/about",
 "/group/venue-safety-and-operational-readiness/about"
]
assert(intros.length===11&&intros.every(s=>/^\/group\/[a-z0-9-]+\/about$/.test(s)))
const price='/pricing-plans/plans-pricing'
const jobs=[...intros,'/','/contact',price].flatMap(route=>[['desktop',1366],['Pixel 7',412]].map(([device,width])=>({device,width,route})))
for(const [device,width] of [['desktop',850],['iPhone 13',390],['desktop',720],['desktop',979]])jobs.push({device,width,route:intros[0]})
const limit=process.argv.slice(3)
jobs.forEach((j,i)=>j.id=i)
const todo=jobs.filter(j=>!limit.length||limit.includes(String(j.id)))
assert(todo.length&&(!limit.length||todo.length===limit.length))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
 async function run(){
 while(todo.length){
 const job=todo.shift(),{route,device,width}=job,screen={width,height:880}
 const p=await b.newPage({...(device==='desktop'?{}:devices[device]),viewport:screen,screen,deviceScaleFactor:1,serviceWorkers:'block'})
 const r={...job,at:new Date().toISOString(),mode}
 try{
 await p.setExtraHTTPHeaders({'Cache-Control':'no-cache'})
 if(mode==='preview')await p.route(origin+route,async h=>{
 const response=await h.fetch({maxRedirects:0}),body=(await response.text()).replace(/\r/g,'')
 if(body.split(old).length!==2||!response.ok())return h.abort()
 await h.fulfill({response,body:body.replace(old,()=>next)})
 },{times:1})
 const res=await p.goto(origin+route,{waitUntil:'domcontentloaded',timeout:38000})
 r.http=res.status()
 assert.equal(r.http,200)
 assert.equal(p.url(),origin+route)
 const html=(await res.text()).replace(/\r/g,'')
 r.version=html.split(next).length-1
 assert.equal(r.version,1)
 await p.waitForTimeout(4700)
 const ax=await p.context().newCDPSession(p)
 // Wix can unmount an offscreen group. Check its title on entry and after the return.
 for(let i=0;i<3;i++){
 if(i===1)for(let j=0;j<3;j++){await p.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}));await p.waitForTimeout(900)}
 if(i===2){await p.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));await p.waitForTimeout(4600)}
 const h=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role?.value==='heading'&&n.properties?.some(k=>k.name==='level'&&k.value?.value===1))
 const state=await p.evaluate(()=>{
 const visible=e=>e&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0&&getComputedStyle(e).visibility!=='hidden'
 const roots=[document];for(const r of roots)for(const n of r.querySelectorAll('*'))if(n.shadowRoot)roots.push(n.shadowRoot)
 const all=s=>roots.flatMap(root=>[...root.querySelectorAll(s)]).filter(visible)
 const hosts=all('[data-salus-footer]'),f=hosts[0],box=f?.getBoundingClientRect(),main=document.querySelector('#PAGES_CONTAINER')?.getBoundingClientRect()
 const foot=f?.shadowRoot,links=foot?[...foot.querySelectorAll('a[href]')]:[]
 const disclosure='Non-disclosure and anonymity are critical components to our operations, thus photographs and images may be real or generated.'
 const left=main?.left||0;const pane=document.querySelector('[id^=TPAMultiSection_]')?.getBoundingClientRect();return {inside:!pane||(pane.left>=-1&&pane.right<=innerWidth+1),hosts:hosts.length,disclosed:!!foot&&[...foot.querySelectorAll('p,small,span,div')].some(x=>visible(x)&&x.innerText?.includes(disclosure)),
 contact:links.some(x=>x.href==='https://www.salus.solutions/contact'),intro:!!document.querySelector('footer[data-salus-public-intro]'),
 title:!!document.title,canonical:document.querySelector('link[rel=canonical]')?.href===location.href,og:!!document.querySelector('meta[property="og:title"]')?.content,
 overflow:document.documentElement.scrollWidth-innerWidth,gap:Math.round(box?.top-main?.bottom),height:Math.round(main?.height),
 price:document.body.innerText.includes('1,495'),form:!!document.querySelector('#comp-lf15xkxo form')?.offsetHeight,
 edge:Math.round(document.documentElement.scrollHeight-innerHeight-scrollY)}
 })
 state.headings=h.length
 r['view'+i]=state
 }
 for(const v of [r.view0,r.view2]){
 assert(v.headings===1&&v.hosts===1&&v.disclosed&&v.contact&&v.title&&v.canonical&&v.og&&v.overflow<=1)
 assert.equal(v.intro,intros.includes(route))
 if(v.intro)assert(v.inside&&v.height>=450&&v.gap>=-1&&v.gap<=135)
 if(route===price)assert(v.price&&v.height>450)
 if(route==='/contact')assert(v.form)
 }
 assert(Math.abs(r.view1.edge)<=4&&r.view1.disclosed&&r.view1.hosts===1&&r.view1.contact&&r.view1.overflow<=1)
 r.pass=true
 }catch(e){r.error=e.name;r.line=e.stack.split('\n').filter(x=>x.includes('.cjs:')).slice(-1).map(x=>x.match(/:(\d+):\d+/)?.[1])[0]||'load'}
 finally{fs.appendFileSync(out,JSON.stringify(r)+'\n');await p.close()}
 }}
 await Promise.all([run(),run(),run()])
 await b.close()
 const rows=fs.readFileSync(out,'utf8').trim().split('\n').map(JSON.parse)
 console.log('checks',rows.length,'verify',rows.filter(x=>!x.pass).map(x=>[x.id,x.line]))
 if(rows.some(x=>!x.pass))process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})