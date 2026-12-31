'use strict'
const fs=require('fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),zlib=require('node:zlib')
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const site='https://www.salus.solutions'
// The browser checks exercise only public diagrams. They do not submit forms, create records or grant access.
const src=__dirname+'/../20261228/'
const doc=k=>fs.readFileSync(src+'process-'+k+'.html','utf8').replace(/\r/g,'').trim()
const test=fs.readFileSync(src+'process-diagrams.test.cjs','utf8')
const expected=JSON.parse(test.match(/const expected = (\{[^}]*\})/)[1])
const art=doc('assets'),display=fs.readFileSync(__dirname+'/process-display-r4.html','utf8').replace(/\r/g,'').trim()
const graphics=JSON.parse(zlib.gunzipSync(Buffer.from(art.match(/salusArt28="([^"]+)"/)[1],'base64')))
const tools=Object.keys(expected)
assert.deepEqual(graphics.map(hash),Object.values(expected))
assert.equal(hash(display),'6a22573c0dee25a89c42bdd2e1a8d05ed9d91f7cad97cc98fea71fc850561246')
const oldNav=fs.readFileSync(__dirname+'/../20261229/published/display-and-navigation-controls-r13.html','utf8').replace(/\r/g,'').trim()
const newNav=fs.readFileSync(__dirname+'/display-and-navigation-controls-r14.html','utf8').replace(/\r/g,'').trim()
assert.equal(hash(oldNav),'325c1310a0d97c7372b6ec4ba5bc618f098a660bb7810d5b36371fc034fb976b')
assert.equal(hash(newNav),'0631b1ba612f3c61b63ea5bd27b200a39c0238f30b0906f2b354c90d2d2c7e8f')
assert.equal(newNav,oldNav.replace("!(route==='/' && ['#services'","!(page[0]==='home' && ['#services'").replace("route==='/home' ? '/' : route","route==='/home'?'/':route").replace(/^const (\w+) = /gm,'const $1=').replaceAll(' && ','&&').replaceAll(' || ','||'))
assert(Buffer.byteLength(newNav)<15000)
new (require('node:vm').Script)(newNav.slice(8,-9))
const mode=process.argv[2]||'source'
const current=fs.readFileSync(__dirname+'/process-display-r5.html','utf8').replace(/\r/g,'').trim()
assert(['source','preview','live'].includes(mode))
assert.equal(hash(current),'d26f673aae5c1596deb1acde132fd236ae88fc7187899dbb4b477cd7010b0e0b')
assert(Buffer.byteLength(current)<15000)
assert(!/fetch\(|XMLHttpRequest|localStorage|document\.cookie|eval\(/.test(current))
new (require('node:vm').Script)(current.slice(8,-9))
if(mode==='source'){console.log('Verified four unchanged diagrams and the display source');process.exit(0)}
const {chromium,devices}=require('playwright')
const f=process.argv[3]
assert(/^process-[a-z0-9-]+\.ndjson$/.test(f)&&!fs.existsSync(f))
const requested=process.argv.slice(4)
const items=['/','/home','/#approach','/home#approach','/how-salus-works',...tools.map(a=>'/'+a.toLowerCase())].flatMap(u=>[390,1366,683,320].map(w=>({u,w}))).filter(item=>!requested.length||requested.includes(item.u+'@'+item.w))
assert(items.length)
const results=[]
async function one(b,r){
 const {u,w}=r,phone=w<=390,viewport={width:w,height:w===390?844:w===320?720:810}
 const p=await b.newPage({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,reducedMotion:'reduce',deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false})
 try{
 r.start=new Date().toISOString()
 p.setDefaultTimeout(7200)
 await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true))
 if(mode==='preview')await p.route(site+u.split('#')[0],async route=>{
  const response=await route.fetch({maxRedirects:0})
  let body=(await response.text()).replace(/\r/g,'')
  const pair=[display,current]
  for(const [display,current]of [[oldNav,newNav],pair])if(body.split(display).length===2){
   body=body.replace(display,()=>current)
   const q=s=>JSON.stringify(s).slice(1,-1)
   for(const esc of [q,s=>q(s).replaceAll('</','<\\/'),s=>q(s).replaceAll('</script>','<\\/script>'),s=>q(s).replaceAll('/','\\/')])if(body.includes(esc(display)))body=body.replaceAll(esc(display),()=>esc(current))
  }
  return route.fulfill({response,body})
 })
 const response=await p.goto(site+u,{waitUntil:'domcontentloaded',timeout:38000})
 r.status=response.status()
 if([429,503].includes(r.status))items.length=0
 assert.equal(r.status,200)
 const raw=(await response.text()).replace(/\r/g,'')
 r.raw=[raw.split(art).length-1,raw.split(display).length-1,raw.split(current).length-1]
 r.nav=[raw.split(oldNav).length-1,raw.split(newNav).length-1]
 r.mode=mode
 assert.deepEqual(r.nav,[0,1])
 assert.deepEqual(r.raw,[1,0,1])
 await p.waitForTimeout(3200)
 if(!u.endsWith('#approach'))await p.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight))
 await p.waitForTimeout(600)
 const index=tools.findIndex(x=>u==='/'+x.toLowerCase())
 if(u==='/'||u==='/home'||u.endsWith('#approach')){
  const choose=p.locator('#ssExercise details > summary:visible').filter({hasText:/^How Salus works$/i}).first()
  await choose.waitFor()
  if(u.endsWith('#approach')){
   r.direct=await choose.evaluate(e=>{
    const d=e.parentElement,a=d.querySelector('#approach')||e,box=a.getBoundingClientRect()
    return {open:d.open,position:Math.round(box.top),selected:location.hash==='#approach',visible:box.bottom>0&&box.top<innerHeight,width:innerWidth}
   })
   assert(r.direct.open&&r.direct.selected&&r.direct.visible,'direct link must land on the visible section')
  }else {
   r.closed=await choose.evaluate(e=>!e.parentElement.open)
   assert(r.closed,'ordinary visit should stay compact')
  }
  await choose.scrollIntoViewIfNeeded()
  if(!await choose.evaluate(e=>e.parentElement.open)){if(phone)await choose.tap();else await choose.press('Enter')}
  await p.locator('[data-salus-overview] select:visible').first().waitFor()
  await p.waitForTimeout(380)
 }
 const gallery=p.locator('[data-salus-overview] select:visible')
 r.select=await gallery.count()
 r.img=await p.locator('img[data-salus-process]:visible').count()
 r.hidden=await p.locator('img[data-salus-process]').count()
 r.comments=await p.getByRole('link',{name:/customers and partners say|clients and partners say/i}).count()
 r.alternative=await p.getByRole('link',{name:/how salus works|our approach|the four tools|the four capabilities|how we work/i}).count()
 r.summaries=(await p.locator('summary:visible').allTextContents()).map(t=>t.trim().slice(0,66)).slice(0,6)
 if(index<0){
 if(!r.select){const control=p.getByText(/how salus works|how the four|our four|how our tools|see the process/i).filter({visible:true});r.alternativeText=(await control.allTextContents()).map(t=>t.trim().slice(0,60)).slice(0,5)}
 assert.equal(r.select,1,'gallery count')
 if(u!=='/how-salus-works')assert.equal(await gallery.evaluate(g=>g.closest('details')?.querySelector('summary')?.textContent.trim()),'How Salus works')
 assert.equal(await gallery.inputValue(),'0')
 assert.deepEqual(await gallery.locator('option').allTextContents(),tools.map(x=>x+'™ diagram'))
 }
 r.views=[]
 for(const i of (index<0?[0,1,2,3]:[index])){
 const name=tools[i]
 if(index<0)await gallery.selectOption(String(i))
 const im=p.locator('img[data-salus-process="'+name+'"]:visible')
 await im.first().waitFor()
 assert.equal(await im.count(),1)
 const z=im.locator('..')
 if(process.env.SALUS_PUBLIC_SCREENSHOTS==='1'&&i===(index<0?0:index)){
 await im.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}));await p.waitForTimeout(390)
 await p.screenshot({path:f.slice(0,-7)+'-return-'+w+'-'+(u==='/'?'root':u.substring(1).replace('#','-'))+'.png'})
 }
 await z.scrollIntoViewIfNeeded()
 const info=await im.evaluate(async e=>{await e.decode();const b=e.getBoundingClientRect();return {alt:e.alt,spoken:e.parentElement.getAttribute('aria-label'),w:Math.floor(b.width),h:Math.floor(b.height),fit:b.left>=-1&&b.right<=innerWidth+1&&b.width>0&&b.height>0,overflow:document.documentElement.scrollWidth-innerWidth,uri:e.src}})
 const svg=decodeURIComponent(info.uri.split(',').slice(1).join(','))
 const view={name,hash:hash(svg),access:info.alt.startsWith(name+'™.')&&info.alt.length>80&&info.spoken.includes(info.alt.split('. ').slice(1).join('. ')),width:info.w,height:info.h,fit:info.fit,overflow:info.overflow}
 r.views.push(view)
 assert(view.hash===expected[name]&&view.access&&view.fit&&view.overflow<=1,'diagram identity and alternative')
 if(phone)await z.tap()
 else{await z.focus();await z.press('Enter')}
 const modal=p.locator('dialog[open]').filter({has:p.locator('img')})
 await modal.waitFor()
 const close=modal.getByRole('button',{name:'Close',exact:true})
 view.large=await modal.evaluate(async m=>{const im=m.querySelector('img');await im.decode();const box=im.parentElement;const s=box.scrollLeft;box.scrollLeft=box.scrollWidth;const move=box.scrollLeft;box.scrollLeft=s;return {label:m.getAttribute('aria-label')===im.alt,focused:m.querySelector('button').matches(':focus'),fits:m.getBoundingClientRect().width<=innerWidth+1,scrollable:box.scrollWidth<=box.clientWidth||move>0,fullSize:im.getBoundingClientRect().width>=1099}})
 assert(view.large.label&&view.large.fits&&view.large.scrollable&&view.large.fullSize,'enlarged view')
 const fit=modal.getByRole('button',{name:'Fit entire diagram'})
 if(phone){
   const area=modal.getByRole('region')
   await area.focus()
   await p.keyboard.press('ArrowRight')
   await p.waitForTimeout(380)
   view.pan=await area.evaluate(e=>e.scrollWidth<=e.clientWidth+1||e.scrollLeft>0)
   assert(view.pan,'the arrow key pans')
   await fit.tap()
   await modal.getByRole('button',{name:'Enlarge diagram'}).waitFor()
   await p.keyboard.press('Escape')
   await modal.waitFor({state:'detached'})
   await p.waitForTimeout(400)
   view.rapid=await z.evaluate(e=>e.matches(':focus'))
   assert(view.rapid,'focus after immediate Escape')
   await z.tap()
   await modal.waitFor()
 }
 view.fitControl=await fit.isVisible()
 view.margin=await modal.evaluate(m=>{const b=m.getBoundingClientRect(),z=m.querySelector('button[autofocus]');return [b.left,innerWidth-b.right,b.top,innerHeight-b.bottom,z?.getBoundingClientRect()?.height].map(Math.floor)})
 assert(view.margin.every((n,i)=>i===4?n>=44:n>=-1),'dialog and close control')
 if(w<=683)assert(view.fitControl,'narrow screens have a fit control')
 if(view.fitControl){
   if(phone)await fit.tap();else await fit.press('Enter')
   await p.waitForTimeout(150)
   const read=modal.getByRole('button',{name:'Enlarge diagram'})
   assert(await read.isVisible())
   view.fitResult=await modal.evaluate(m=>{const e=m.querySelector('img'),p=e.parentElement;return p.scrollWidth-p.clientWidth<=1&&p.scrollHeight-p.clientHeight<=1&&e.width>150})
   assert(view.fitResult,'fit')
   if(phone)await read.tap();else await read.press('Enter')
   await p.waitForTimeout(120)
   assert(await modal.locator('img').evaluate(e=>e.width>=1099),'enlarge again')
 }
 if(phone)await close.tap();else await p.keyboard.press('Escape')
 await modal.waitFor({state:'detached'})
 await p.waitForTimeout(400)
 view.restore=await z.evaluate(t=>t.matches(':focus'))
 assert(view.restore,'focus return')
 }
 if(index<0){
  await gallery.selectOption('0')
  await p.locator('img[data-salus-process="SalCAPA"]:visible').first().waitFor()
 }
 r.count=await p.locator('img[data-salus-process]:visible').count()
 assert.equal(r.count,1)
 if(u==='/'||u==='/home'||u.endsWith('#approach')){
  const d=p.locator('#ssExercise details > summary:visible').filter({hasText:/^How Salus works$/i}).first()
  if(phone)await d.tap();else await d.press('Enter')
  await p.waitForTimeout(320)
  r.collapsed=await gallery.count()
  assert.equal(r.collapsed,0,'collapsed view')
  if(phone)await d.tap();else await d.press('Enter')
  await gallery.first().waitFor()
  assert.equal(await gallery.count(),1,'reopened view')
  r.reopened=true
 }
 r.ok=true
 }catch(e){r.ok=false;r.error=e.message.split('\n')[0].slice(0,90);r.line=e.stack.match(/\.cjs:(\d+):/)?.[1]}
 finally{results.push(r);fs.appendFileSync(f,JSON.stringify(r)+'\n');console.log(u,w,r.ok,r.views?.length,r.error||'');await p.close()}
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{const worker=async()=>{while(items.length)await one(b,items.shift())}
 await Promise.all([worker(),worker()])}finally{await b.close()}
 if(results.some(x=>!x.ok))process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})