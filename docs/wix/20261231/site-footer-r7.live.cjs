// A local fixture and a browser-only preview use the real Wix component.
// Use --live for the published website. No link is followed and no form is submitted.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const read=file=>fs.readFileSync(path.resolve(__dirname,file),'utf8').replace(/\r/g,'').trim()
const old=read('../20261230/site-footer-r6.html'),current=read('site-footer-r7.html')
const sha=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
assert.equal(sha(old),'09bb8a2e9516b54b3cd906e50a0bb468592726e727f61de1dd69b57fdd603ddd')
assert.equal(sha(current),'c430d3e8aaf6cd371ecd7b375b378e1951861a64dc0436f9df1d9ca23f0aa940')
const slice=s=>s.match(/atob\('([^']+)'\)/)[1]
assert.equal(slice(old),slice(current))
assert.equal(old.slice(old.indexOf('let pending')),current.slice(current.indexOf('let pending')))
assert.equal(current.replace(".replace('<div class=\"sf\" aria-label=\"Salus Solutions\">','<div class=\"sf\" role=\"group\" aria-label=\"Salus Solutions\">')",''),old)
const site='https://www.salus.solutions', names=['LinkedIn','YouTube','Compliance Podcast Network']
const urls=['https://www.linkedin.com/company/salus-solutions-emergency-management/','https://www.youtube.com/@salussolutions4638','https://compliancepodcastnetwork.net/?s=salus+solutions']
const mode=process.argv[2]||'--local',local=mode==='--local'
assert(['--local','--preview','--live'].includes(mode))
const file=process.env.SALUS_CHECK_OUT
if(file)assert(/^[a-z0-9-]+\.ndjson$/.test(file)&&!fs.existsSync(file))
const almost=(a,b,eps=.18)=>Math.abs(a-b)<eps
async function inspect(p){
 const parent=p.locator('[data-salus-footer]:visible .contact .connect:visible')
 await parent.first().waitFor({state:'visible',timeout:18000})
 assert.equal(await parent.count(),1)
 const info=await parent.evaluate(async el=>{
 const links=[...el.querySelectorAll('a')],rect=e=>e.getBoundingClientRect()
 const contact=el.closest('.contact')
 await Promise.all([...el.querySelectorAll('img')].map(i=>i.decode()))
 return {links:links.map(a=>{const im=a.querySelector('img'),b=rect(im),h=rect(a)
 return {name:im.alt,href:a.href,label:a.getAttribute('aria-label'),target:a.target,safe:a.relList.contains('noopener')&&a.relList.contains('noreferrer'),
 ok:im.naturalWidth>0&&im.complete,left:b.left,right:b.right,top:b.top,width:b.width,height:b.height,boxWidth:h.width,boxHeight:h.height}}),
 off:rect(contact).left,edge:rect(contact).right,inner:innerWidth,overflow:document.documentElement.scrollWidth-innerWidth,
 disclosure:el.getRootNode().textContent.includes('Non-disclosure and anonymity are critical components to our operations, thus photographs and images may be real or generated.')}
 })
 for(let i=0;i<3;i++){
  const a=parent.locator('a').nth(i)
  await a.focus()
  assert(await a.evaluate(el=>el.getRootNode().activeElement===el))
  await a.click({trial:true,timeout:6500})
 }
 return info
}
function validate(info,ratio,prior){
 assert.equal(info.links.length,3)
 for(const [i,l] of info.links.entries()){
   assert.equal(l.name,names[i]);assert.equal(l.href,urls[i]);assert.equal(l.label,'Salus on '+names[i])
   assert(l.ok&&l.safe&&l.target==='_blank','Image, name or link')
   assert(l.boxWidth>=44&&almost(l.boxHeight,44)&&l.left>=0&&l.right<=info.inner+.3,'Target width')
   assert(almost(l.width,ratio*l.boxWidth)&&almost(l.height,l.width*44/86),'Image scale')
   if(prior){const prev=prior.links[i];assert(almost(l.width,prev.width)&&almost(l.height,prev.height)&&almost(l.boxWidth,prev.boxWidth)&&almost(l.boxHeight,prev.boxHeight),'Compare with previous design')}
   assert(almost(l.top,info.links[0].top)&&almost(l.width,info.links[0].width))
   if(i)assert(l.left-info.links[i-1].right>5)
 }
 const tablet=info.inner>595&&info.inner<=950
 assert(almost(tablet?info.links[2].right:info.links[0].left,tablet?info.edge:info.off,1.25),'Alignment')
 assert(info.overflow<=1)
}
async function clearance(p,w,verify) {
 const footer=p.locator('[data-salus-footer]:visible .sf:visible')
 assert.equal(await footer.count(),1)
 const link=footer.locator('.login')
 assert.equal(await link.getAttribute('href'),'https://salcapa.salus.solutions/')
 assert.equal((await link.innerText()).trim(),'Protected Member Login')
 if(!local){
   await link.evaluate(el=>scrollBy(0, el.getBoundingClientRect().top-innerHeight+77))
   await p.waitForTimeout(360)
 }
 const detail=await link.evaluate(el=>{
    const chat=[...document.querySelectorAll('iframe[title="Wix Chat"]')].filter(e=>e.offsetWidth>0&&e.offsetHeight>0)
    const root=el.closest('.sf')
    const box=n=>n.getBoundingClientRect(), visible=n=>n.getClientRects().length>0
    const widgets=chat.map(q=>box(q)).filter(z=>z.width<165&&z.height<180)
    const rect=box(el)
    const links=[...root.querySelectorAll('a')].filter(visible)
    const buttons=[...root.querySelectorAll('.entry a')]
    const header=root.querySelector('.intro h2')
    const last=box(links.reduce((a,b)=>box(a).right>box(b).right?a:b))
    return {
     inside:buttons.every(n=>box(n).left>=0&&box(n).right<=innerWidth+1&&box(n).height>=44),
     separated:box(buttons[0]).left>=box(header).right-1||box(buttons[0]).top>box(header).bottom,
     widest:Math.round(last.right),inner:innerWidth,displayWidth:document.documentElement.clientWidth,
     links:links.length,
     gap:innerWidth-94-rect.right,
     region:Math.round(rect.top),
     frames:widgets.map(z=>[Math.round(z.left),Math.round(z.top),Math.round(z.width),Math.round(z.height)]),
     overlap:widgets.some(c=>c.left<rect.right&&c.right>rect.left&&c.bottom>rect.top&&c.top<rect.bottom),
     edge:widgets.some(c=>c.left<rect.right+6&&c.right>rect.left-6&&c.bottom>rect.top-6&&c.top<rect.bottom+6),
     atBottom:rect.top>=innerHeight-126&&rect.bottom<=innerHeight+1,
     tooWide:[...root.querySelectorAll('a,.ids>div,.intro>div')].filter(visible).filter(e=>e.scrollWidth>e.clientWidth+2&&e.clientWidth>0).length,
     count:buttons.length
    }
 })
 assert(detail.inside&&detail.separated&&detail.count===2,'Check call to action alignment')
 if(verify) {
  if(detail.inner>=951){
   assert(detail.gap>=10,'Space for the closed chat button and focus ring')
   assert(detail.widest<=detail.inner-100,'Footer link in the right margin')
  }
  assert(!detail.overlap&&!detail.edge,'Wix Chat overlap')
  await link.focus()
  assert(await link.evaluate(el=>el.getRootNode().activeElement===el))
  await link.click({trial:true,timeout:4200})
 }
 return detail
}
const widths=[320,360,375,390,412,430,595,596,768,820,950,951,979,980,992,1024,1100,1150,1151,1200,1280,1366,1440,1560,1660,1920]
const cases=[['/category-page',1366],['/category-page',1024],['/category-page',390],['/',1366],['/',390],['/contact',1366],['/contact',390],['/services',1024],['/team',1151],['/about',1440],['/home',768],['/group/discovery-library-all-topics/about',1366]]
const subset=process.env.SALUS_FOOTER_CASES?JSON.parse(process.env.SALUS_FOOTER_CASES):cases
assert(subset.every(a=>cases.some(c=>a[0]===c[0]&&a[1]===c[1])))
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 let failures=0
 try{
 for(const [route,w] of (local?widths.map(w=>['/',w]):subset)){
  const rec={at:new Date().toISOString(),mode,route,w,hash:sha(current)}
  try{
   let prev
   for(const code of local?[old,current]:[current]){
    const ctx=await browser.newContext({...(local||w>=600?{}:w===412?devices['Pixel 7']:devices['iPhone 13']),viewport:{width:w,height:870},screen:{width:w,height:870},serviceWorkers:'block',deviceScaleFactor:1,reducedMotion:'reduce'})
    try{
     const p=await ctx.newPage(),url=site+route
     if(local)await p.route('**/*',h=>h.request().url()===url?h.fulfill({status:200,contentType:'text/html',body:'<!doctype html><meta charset="utf-8"><style>body{margin:0}</style><footer id="SITE_FOOTER"></footer>'+code}):h.abort())
     if(mode==='--preview')await p.route(url,async h=>{
      const r=await h.fetch({maxRedirects:0}),s=(await r.text()).replace(/\r/g,'')
      if(s.split(old).length!==2)return h.fulfill({response:r})
      return h.fulfill({response:r,body:s.replace(old,()=>current)})
     })
     const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000})
     rec.status=res.status()
     assert.equal(res.status(),200)
     const s=(await res.text()).replace(/\r/g,'')
     assert.equal(s.split(code).length,2,'Different revision')
     if(!local){await p.waitForTimeout(3650);await p.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight));await p.waitForTimeout(750)}
     const info=await inspect(p)
     if(code===old){prev=info;validate(info,.8);rec.before=await clearance(p,w,false);continue}
     const group=p.getByRole('group',{name:'Salus Solutions',exact:true})
     assert.equal(await group.count(),1,'Footer group')
     assert.equal(await group.locator('nav').count(),2,'Both footer navigation areas stay inside the group')
     const labelCount=await group.getByRole('navigation',{name:'Explore Salus',exact:true}).count()
     assert.equal(labelCount,1)
     assert.equal(await group.getByRole('navigation',{name:'Member and site links',exact:true}).count(),1)
     const scope=await group.evaluate(e=>[e.className,e.querySelectorAll('a').length,e.querySelectorAll('a[aria-label]').length])
     assert.equal(scope[0],'sf')
     assert(scope[1]===26&&scope[2]>=3)
     rec.footer=scope
     rec.after=await clearance(p,w,true)
     Object.assign(rec,info);validate(info,.8,prev)
     if(!local&&process.argv.includes('--visual')&&['/','/category-page','/team','/contact'].includes(route)){
       await p.locator('[data-salus-footer]:visible .login:visible').first().evaluate(el=>scrollBy(0,el.getBoundingClientRect().top-innerHeight+77))
       await p.waitForTimeout(200)
       await p.mouse.move(2,2)
       await p.screenshot({path:'footer7'+mode+'-'+(route.slice(1)||'root')+'-'+w+'.jpg',quality:90})
     }
     rec.ok=true
    }finally{await ctx.close()}
   }
  }catch(e){rec.err=e.message.split('\n')[0].slice(0,165);failures++;console.log(route,w,rec.err,rec.links?.map(i=>[i.width,i.height,i.boxWidth,i.left]))}
  if(file)fs.appendFileSync(file,JSON.stringify(rec)+'\n')
  if(rec.status===429||rec.status===503||(failures>=2&&mode!=='--live'))break
 }
 }finally{await browser.close()}
 console.log(mode,'Failures',failures)
 if(failures)process.exitCode=1
})().catch(e=>{console.log(e.name,e.message.slice(0,120));process.exitCode=1})