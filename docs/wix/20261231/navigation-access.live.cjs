'use strict'
// Public rendering checks. Do not sign in, submit forms, open external links or start an order.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),vm=require('node:vm')
const read=loc=>fs.readFileSync(path.resolve(__dirname,loc),'utf8').replace(/\r/g,'').trim()
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const previous=[read('../20261229/published/accessible-control-names-and-headings-r17.html'),read('../20261230/site-footer-r6.html'),read('../20261229/published/service-industry-and-subpage-navigation-r7.html'),read('../20261230/service-heading-r11.html'),read('advisor-service-links-r7.html'),read('../20261230/ready-to-hire-by-service-r6.html')]
const next=[read('accessible-headings-r18.html'),read('site-footer-r7.html'),read('service-industry-navigation-r8.html'),read('service-heading-r12.html'),read('advisor-service-links-r8.html'),read('ready-to-hire-by-service-r7.html')]
for(const t of next){
 assert(t.startsWith('<script>')&&t.endsWith('</script>')&&Buffer.byteLength(t)<=15000)
 new vm.Script(t.slice(8,-9))
}
assert.equal(hash(previous[1]),'09bb8a2e9516b54b3cd906e50a0bb468592726e727f61de1dd69b57fdd603ddd')
assert.equal(hash(next[0]),'4fc1e97349e1f6d081b52a15f36d1691d1d81fe6fa1dd8e1ba318a7286d41d5f')
assert.equal(hash(next[1]),'c430d3e8aaf6cd371ecd7b375b378e1951861a64dc0436f9df1d9ca23f0aa940')
assert.equal(hash(previous[0]),'d86a517e7c14e34f53cc7c866c43976b72b21bca9884809257f974e5d0a0c1c3')
assert.equal(hash(next[2]),'93a1415be65e2ec3eb4d39a38f49d054fdfaaa3d2533dc5989416051069dcc38')
assert.equal(hash(next[3]),'64de266c550d89f4fff7812f4fa8d8db82c38e419d0662c4f2defb4fa7b5457e')
assert.equal(hash(next[4]),'9d2fabdecac7c988d94d28749f51d28709c5b5b7a670ad21395f8ff564d4faa3')
assert.equal(hash(next[5]),'93c542f1186bf3395ecc99f7c840269afbd045e5486ca5f4ee29fd4604b0f3c0')
const mode=process.argv[2]||'source',out=process.argv[3],only=process.argv.slice(4)
if(mode==='source'){console.log('Heading and footer sources checked');process.exit(0)}
const {chromium,devices}=require('playwright')
assert(['preview','live'].includes(mode)&&/^nav-verify-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const slugs=['recovery-and-sustainment','incident-and-crisis-support','readiness-and-preparedness','protective-operations']
const pages=[...slugs.map(v=>'/salops-'+v),'/how-salus-works','/about','/apply-now','/legal','/industries','/search','/contact','/','/services','/salintel','/salthira','/salcapa','/salops','/home','/team','/team/simmons-duncan','/aviation-transportation-logistics','/critical-infrastructure-energy','/education-community','/government-public-saftey','/healthcare-ems','/hospitality-events']
const jobs=pages.flatMap((url,i)=>(i<5?[390,412,1366]:[390,1366]).map(w=>({url,w}))).filter(j=>!only.length||only.includes(j.url+'@'+j.w))
assert(jobs.length>0)
const site='https://www.salus.solutions'
const results=[]
async function test(b,r){
 const {url,w}=r,screen={width:w,height:w===412?892:844},device=w===390?devices['iPhone 13']:w===412?devices['Pixel 7']:{}
 const c=await b.newContext({...device,viewport:screen,screen,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 const p=await c.newPage()
 p.setDefaultTimeout(14000)
 r.at=new Date().toISOString();r.mode=mode;r.points=[];r.scriptErrors=[]
 p.on("pageerror",error=>{if(r.scriptErrors.length<5)r.scriptErrors.push(error.name)})
 try{
  if(mode==='preview')await p.route(site+url,async h=>{
   assert.equal(h.request().method(),'GET')
   const response=await h.fetch({maxRedirects:0,timeout:34000})
   let body=(await response.text()).replace(/\r/g,'')
   for(const [i,code]of previous.entries()){
    if(body.split(code).length===2)body=body.replace(code,()=>next[i])
    const esc=q=>JSON.stringify(q).slice(1,-1)
    for(const q of [esc,s=>esc(s).replaceAll('</','<\\/'),s=>esc(s).replaceAll('</script>','<\\/script>'),s=>esc(s).replaceAll('/','\\/')])if(body.includes(q(code)))body=body.replaceAll(q(code),()=>q(next[i]))
   }
   return h.fulfill({response,body})
  })
  const res=await p.goto(site+url,{waitUntil:'domcontentloaded',timeout:38500})
  r.status=res.status()
  if([403,429,503].includes(r.status))jobs.length=0
  assert.equal(r.status,200)
  const body=(await res.text()).replace(/\r/g,'')
  r.code=next.map(x=>body.split(x).length-1)
  assert.deepEqual(r.code,[1,1,1,1,1,1],'current assets')
  const accessibility=await c.newCDPSession(p)
  async function state(step){
   const m=await p.evaluate(()=>{
    const root=(document.querySelector('#ss31')||document.querySelector('#salus-public-site'))?.shadowRoot
    const main=document.querySelector('main#PAGES_CONTAINER')
    const nodes=[document,root].filter(Boolean)
    const links=nodes.flatMap(t=>Array.from(t.querySelectorAll('a[href]'))).filter(x=>x.offsetWidth&&x.offsetHeight&&x.innerText.trim()&&x.checkVisibility({opacityProperty:true,visibilityProperty:true}))
    return {ms:Math.round(performance.now()),body:main?.innerText.trim().length||0,native:main?.querySelectorAll('h1').length||0,bridge:root?.querySelectorAll('[aria-level="1"][role=heading]').length||0,underlined:links.filter(a=>getComputedStyle(a).textDecorationLine.includes('underline')).length,overflow:document.documentElement.scrollWidth-innerWidth,heading:!!document.title,canonical:!!document.querySelector('link[rel=canonical]')}
   })
   m.step=step
   // Wix also uses heading tags for styled subheads. Check the exposed heading role.
   m.primaryInPage=await p.locator('main#PAGES_CONTAINER').getByRole('heading',{level:1}).count()
   // Read actual exposed levels as well. The role locator can return an h1 with aria-level 2.
   const {nodes}=await accessibility.send('Accessibility.getFullAXTree')
   const heads=nodes.filter(x=>!x.ignored&&x.role.value==='heading')
   m.names=heads.filter(x=>x.properties.find(y=>y.name==='level')?.value.value===1).map(x=>String(x.name.value||'').slice(0,91))
   m.levelTwo=heads.filter(x=>x.properties.find(y=>y.name==='level')?.value.value===2).length
   if(url==='/'||url==='/home')m.shortcuts=nodes.filter(x=>!x.ignored&&x.role.value==='navigation'&&x.name.value==='Page shortcuts').length
   m.locator=await p.getByRole('heading',{level:1}).evaluateAll(els=>els.map(x=>(x.getAttribute('aria-label')||x.innerText||'').trim().slice(0,91)))
   r.points.push(m)
   return m
  }
  await p.waitForTimeout(3900)
  await state('opening')
  await p.evaluate(()=>scrollTo({top:230,behavior:'instant'}))
  await p.waitForTimeout(1300)
  await state('scroll')
  await p.evaluate(()=>scrollTo({top:540,behavior:'instant'}))
  await p.waitForTimeout(1650)
  const detail=await state('detail')
  if(url.startsWith('/salops-')){
   assert(detail.body>300,'Service body text')
   assert(detail.primaryInPage===1&&detail.bridge===0,'Only the native title remains')
  }
  await p.evaluate(()=>scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
  const footer=p.getByRole('group',{name:'Salus Solutions',exact:true})
  await footer.first().waitFor()
  assert.equal(await footer.count(),1)
  assert.equal(await footer.getByRole('navigation',{name:'Explore Salus',exact:true}).count(),1)
  assert.equal(await footer.getByRole('navigation',{name:'Member and site links',exact:true}).count(),1)
  r.footerLinks=await footer.locator('a[href]').count()
  assert.equal(r.footerLinks,26)
  await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}))
  await p.waitForTimeout(550)
  await state('return')
  for(const x of r.points){
   assert(x.heading&&x.names.length===1&&x.names[0].length>0,'One primary heading for '+x.step)
   if(url==='/'||url==='/home')assert.equal(x.shortcuts,1,'Page shortcuts group')
   assert(x.underlined===0&&x.overflow<=1,'Link and viewport for '+x.step)
  }
  assert.equal(r.scriptErrors.length,0,'Browser error')
  r.ok=true
 }catch(e){r.ok=false;r.error=e.name+' '+e.message.split('\n')[0].slice(0,104)}
 finally{r.end=new Date().toISOString();results.push(r);fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(url,w,r.ok,r.error||'');await c.close()}
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{const worker=async()=>{while(jobs.length&&results.filter(x=>!x.ok).length<4)await test(b,jobs.shift())}
 await Promise.all([worker(),worker()])}finally{await b.close()}
 if(results.some(v=>!v.ok))process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})