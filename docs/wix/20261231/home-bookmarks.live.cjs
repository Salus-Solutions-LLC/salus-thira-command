'use strict'
// Signed-out checks of existing public bookmarks. No submissions, login, checkout or private data.
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),vm=require('node:vm')
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const read=f=>fs.readFileSync(__dirname+'/'+f+'.html','utf8').replace(/\r/g,'').trim()
const oldNav=read('display-and-navigation-controls-r14'),oldPage=read('homepage-exercise-r10')
const nav=read('display-and-navigation-controls-r15'),page=read('homepage-exercise-r11'),diagram=read('process-display-r5')
const oldRole=read('../20261228/exercise-roles'),role=read('exercise-roles-r3')
const oldReplay=read('../20261228/exercise-replay'),replay=read('exercise-replay-r2')
const oldIndustry=read('../20261229/industry-links-r3'),industry=read('industry-links-r4')
const values=[oldNav,oldPage,nav,page,diagram,oldRole,role,oldReplay,replay,oldIndustry,industry]
assert.deepEqual(values.map(hash),[
 '0631b1ba612f3c61b63ea5bd27b200a39c0238f30b0906f2b354c90d2d2c7e8f',
 '8c569b7d4fbf0425586311371115207ec19ea628a05fde33a121f42cc1129405',
 '5e7a23d3871d556f0afe36cf33215635017d2b8d8bbf129afecb13ac1af7d894',
 '9314e49189ffed576fe916aad5e7ce54622eb04b3d7c140bafea756d778ba0da',
 'd26f673aae5c1596deb1acde132fd236ae88fc7187899dbb4b477cd7010b0e0b',
 '5504aa830d4f0b82572e9c0896b047dcbcb51c634c796b3532cd85ad09303ba6',
 '2f83ebf1e5dacfcd4a6a5102a24096995cb342edcc9623444303e324b817ff2d',
 '4ab4b440b923fd161f7123105f07cec2e6681bc639baa3d855690b6a268b6cd7',
 'f08ef09dd1c6ce672f6216fadd25ac576b0ba20dced1476c0e2cc2b49dc3eab8',
 '5b0079f91b16bc9444338437c78503d8d1e19ff8e10ac9e3e269d9f7f2e57c31',
 'd7057477a3d8106478000660a8a8dc8918e35d702b6dcac6f4f1507c9c281c28'
])
assert.equal(nav,oldNav.replace("['#services','#approach','#home']","['#services','#approach','#home','#industry-exercise','#who-got-the-message','#the-missing-twelve','#exercise']").replace("const scope='#salus-public-site + #SITE_CONTAINER #masterPage:has","const outer='#salus-public-site+#SITE_CONTAINER',scope=outer+' #masterPage:has").replaceAll("\n'#salus-public-site + #SITE_CONTAINER","\nouter+'").replaceAll("if (","if(").replaceAll(") return;",")return;").replaceAll(") {","){"))
const normalize=s=>s.replace(/const openTarget=\(\)=>\{[\s\S]*?\naddEventListener\('hashchange',openTarget/,"addEventListener('hashchange',openTarget").replace(/\nfor\(let e of \['touchstart'.*?\n/,'\n').replace('3300,4250','3300').replace("host.scrollIntoView({block:'start',behavior:'instant'})},ms)","host.scrollIntoView({block:'start'})},ms)")
assert.equal(normalize(page.replace("function align(){if(!signal.aborted&&!touched&&hash[location.hash])host.scrollIntoView({behavior:'instant'})}\nalign()\nfor(let ms of [120,660,1900,3300,4250])setTimeout(align,ms)","for(let ms of [80,660,1900,3300,4250])setTimeout(()=>{if(!signal.aborted&&!touched&&hash[location.hash])host.scrollIntoView({block:'start',behavior:'instant'})},ms)")).replace('manual,moved','manual').replace('let touched=!!manual||moved===location.href','let touched=!!manual').replace('manual=moved=null','manual=null').replace('&&hash[location.hash])host.scrollIntoView','&&Object.hasOwn(hash,location.hash))host.scrollIntoView'),normalize(oldPage))
assert.equal(role,oldRole.replace("if(location.hash==='#who-got-the-message')requestAnimationFrame(()=>host.scrollIntoView({block:'start'}))","// The shared exercise menu positions direct links after the role panel is ready."))
assert.equal(replay,oldReplay.replace("function byHash(){if(location.hash","function byHash(){\nif(role.closest('#ssExercise[data-choice]'))return\nif(location.hash").replace("requestAnimationFrame(byHash)\n","").replace("for(const ms of [500,1600,2800])setTimeout(()=>{if(untouched&&box.isConnected)byHash()},ms)","setTimeout(()=>{if(untouched&&box.isConnected)byHash()},1600)"))
assert(page.includes("id!=='approach'||d.querySelector('#work')")&&page.includes("el.id=id"))
assert(!/fetch\(|localStorage|sessionStorage|document\.cookie|XMLHttpRequest/.test(page.slice(page.indexOf('const openTarget='),page.indexOf('go.textContent='))))
for(const s of [page,nav,role,replay,industry]){assert(Buffer.byteLength(s)<15000);new vm.Script(s.slice(8,-9))}
const mode=process.argv[2]||'source'
if(mode==='source'){console.log('Bookmark controls and previous versions match');process.exit(0)}
const {chromium,devices}=require('playwright')
const site='https://www.salus.solutions',out=process.argv[3]
assert(['preview','live'].includes(mode)&&/^bookmarks-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const requested=process.argv.slice(4)
const actions={'#services':'closed','#industry-exercise':'menu','#who-got-the-message':'roles','#the-missing-twelve':'replay','#exercise':'timeline','#approach':'closed','':'closed'}
const jobs=['/','/home'].flatMap(home=>Object.keys(actions).flatMap(code=>[390,1366,683,320].map(w=>({u:home+code,code,w,mode})))).filter(j=>!requested.length||requested.includes(j.u+'@'+j.w))
assert(jobs.length)
const wait=ms=>new Promise(r=>setTimeout(r,ms))
async function visit(b,r){
 const {u,code,w}=r,phone=w<=390,viewport={width:w,height:w===320?680:w===390?844:880}
 const p=await b.newPage({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,serviceWorkers:'block',deviceScaleFactor:1,reducedMotion:'reduce',acceptDownloads:false})
 p.setDefaultTimeout(6400)
 try{
  r.at=new Date().toISOString()
  await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true))
  if(mode==='preview')await p.route(site+u.split('#')[0],async route=>{
   const response=await route.fetch({maxRedirects:0})
   let body=(await response.text()).replace(/\r/g,'')
   const q=s=>JSON.stringify(s).slice(1,-1)
   for(const [prev,next]of [[oldNav,nav],[oldPage,page],[oldRole,role],[oldReplay,replay],[oldIndustry,industry]])if(body.split(prev).length===2){
    body=body.replace(prev,()=>next)
    for(const escape of [q,s=>q(s).replaceAll('</','<\\/'),s=>q(s).replaceAll('</script>','<\\/script>'),s=>q(s).replaceAll('/','\\/')])body=body.replaceAll(escape(prev),()=>escape(next))
   }
   await route.fulfill({response,body})
  })
  const res=await p.goto(site+u,{waitUntil:'domcontentloaded',timeout:39000})
  r.status=res.status()
  if([429,503].includes(r.status))jobs.length=0
  assert.equal(r.status,200)
  const raw=(await res.text()).replace(/\r/g,'')
  r.versions=values.map(z=>raw.split(z).length-1)
  assert.deepEqual(r.versions,[0,0,1,1,1,0,1,0,1,0,1])
  if(actions[code]!=='closed'){
   const chooser=p.locator('#ssChoose nav:visible')
   await chooser.waitFor()
   r.positions=[]
   for(const ms of [800,920,1180,1510,1320,1390]){
    await wait(ms)
    r.positions.push(await chooser.evaluate(el=>{const b=el.getBoundingClientRect();return [Math.floor(b.top),Math.ceil(b.bottom),innerHeight]}))
   }
   assert(r.positions.every(([t,b,h])=>t<h-16&&b>=20),'keep exercise controls visible through redraw')
  }else await p.waitForTimeout(4900)
  const em=p.locator('#ssExercise:visible')
  const target=em.locator('#services:visible')
  const menu=em.locator('#ssChoose nav:visible')
  const grade=async x=>x.evaluate(e=>{const box=e.getBoundingClientRect();return {top:Math.floor(box.top),bottom:Math.ceil(box.bottom),near:box.top>=-3&&box.top<innerHeight-16,seen:box.bottom>=20&&box.top<innerHeight-16,fit:box.left>=-1&&box.right<=innerWidth+1}})
  const count=async()=>p.getByRole('heading',{level:1}).count()
  r.headings=await count()
  r.exercises=await em.count()
  assert.equal(r.headings,1,'single heading')
  assert.equal(r.exercises,1,'one exercise')
  r.display=await em.evaluate(e=>({choice:e.dataset.choice,path:location.pathname+location.hash,overflow:document.documentElement.scrollWidth-innerWidth,expanded:e.querySelectorAll('details.ssFold[open]').length,host:e.getRootNode().host?.id}))
  assert.equal(r.display.choice,actions[code])
  assert.equal(r.display.path,u)
  assert(r.display.overflow<=1)
  const main=p.locator('.ssOpening:visible')
  assert.equal(await main.count(),1)
  const expectOpen=code==='#services'||code==='#approach'
  if(expectOpen){
   assert.equal(r.display.expanded,1)
   if(code==='#services'){
    assert.equal(await target.count(),1)
    r.target=await grade(target)
    assert(r.target.seen&&r.target.fit,'service options visible')
    const svc=em.locator('.ssFold[open] a:visible').filter({hasText:/services/i})
    r.toServices=await svc.evaluateAll(links=>links.filter(a=>a.href===location.origin+'/services'&&getComputedStyle(a).textDecorationLine.indexOf('underline')===-1).length)
    assert(r.toServices>=1,'directory link')
   }else{
    const item=em.locator('details.ssFold[open] #approach:visible')
    r.target=await grade((await item.count())?item:em.locator('details.ssFold[open]>summary:visible'))
    assert(r.target.seen,'approach visible')
    assert.equal(await em.locator('[data-salus-overview] select:visible').count(),1)
   }
  }else{
   assert.equal(r.display.expanded,0,'keep unrelated sections compact')
   if(!code){r.top=await main.evaluate(()=>scrollY<2);assert(r.top)}
   else{
    assert.equal(await menu.count(),1)
    r.target=await grade(menu)
    assert(r.target.seen&&r.target.fit,'exercise controls in view')
    const bns=menu.locator('button')
    r.keys=await bns.evaluateAll(ls=>ls.map(e=>[e.value,e.getAttribute('aria-pressed'),Math.floor(e.getBoundingClientRect().height),getComputedStyle(e).textDecorationLine]))
    assert.deepEqual(r.keys.map(x=>x[0]),['roles','replay','timeline','closed'])
    const pick=actions[code]
    assert.deepEqual(r.keys.filter(x=>x[1]==='true').map(x=>x[0]),pick==='menu'?[]:[pick])
    const link=menu.locator('a')
    r.industry=await link.evaluate(a=>({href:a.pathname+a.hash,line:getComputedStyle(a).textDecorationLine}))
    assert.equal(r.industry.href,'/industries#industry-exercise')
    assert.equal(r.industry.line,'none')
   }
  }
  if(process.env.SALUS_PUBLIC_SCREENSHOTS==='1'&&u.startsWith('/#')&&['#industry-exercise','#services'].includes(code)){
   await p.screenshot({path:out.slice(0,-7)+'-'+w+'-'+code.slice(1)+'.png'})
  }
  const press=async el=>{if(phone)await el.tap();else await el.press('Enter')}
  if(expectOpen){
   const summary=em.locator('details.ssFold[open]>summary:visible')
   await press(summary);await wait(330)
   assert.equal(await em.locator('details.ssFold[open]').count(),0)
  }else{
   if(!code)await press(p.locator('.stormGo:visible'))
   await press(menu.locator('button[value=closed]'))
   await wait(370)
   assert.equal(await em.getAttribute('data-choice'),'closed')
   assert.equal(await menu.count(),0)
   r.returned=await p.locator('.stormGo:visible').evaluate(e=>e.matches(':focus'))
   assert(r.returned,'focus returns to exercise control')
  }
  r.final=await count()
  assert.equal(r.final,1)
  r.ok=true
 }catch(e){r.ok=false;r.error=e.message.split('\n')[0].slice(0,110);r.line=e.stack.match(/\.cjs:(\d+):/)?.[1]}
 finally{fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(u,w,r.ok,r.line||'',r.error||'');await p.close()}
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 let failures=0
 try{const task=async()=>{while(jobs.length&&failures<5){const r=jobs.shift();await visit(b,r);if(!r.ok)failures++}}
 await Promise.all([task(),task()])}finally{await b.close()}
 if(failures)process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})