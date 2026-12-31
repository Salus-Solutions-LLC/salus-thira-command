'use strict'
// Signed-out visitor checks for the About article and links into it. No forms, user accounts or purchases.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),vm=require('node:vm')
const read=file=>fs.readFileSync(path.resolve(__dirname,file+'.html'),'utf8').replace(/\r/g,'').trim()
const [home,prior,wording]=[
 ['home-sections-r7','5ac811aff86731877a9296742d028ebc661ec80c47b99db3af4cb203249135f6'],
 ['../20261229/home-sections-r6','373bb562cd2e6aa1d7d518ed10039a88737f2631ae51c3a0132eb512a5145433'],
 ['home-content-r16','0434bf998740fc95d78c49aacb91f0613a71fda610f1f5faf89d5fafc4c5160f']
].map(([file,expected])=>{
 const s=read(file)
 assert.equal(crypto.createHash('sha256').update(s).digest('hex'),expected)
 assert(Buffer.byteLength(s)<=15000&&s.includes('<script>')&&s.endsWith('</script>'))
 new vm.Script(s.slice(s.lastIndexOf('<script>')+8,-9))
 return s
})
const mode=process.argv[2]||'source',out=process.argv[3],only=process.argv.slice(4)
const guards=[
 "if(!/^\\/about\\/?$/.test(location.pathname))return","main #comp-mtuj4j8g","What Protected Members and partners say",
 "if(!n&&!h.parentElement.querySelector('[data-salus-thanks]'))","n||document.querySelector('#comp-mtj588il h3')",
 "if(!h||!h.offsetHeight)return","h.focus({preventScroll:true})","location.hash!=='#customer-comments'||moved",
 "if(!moved&&location.hash==='#customer-comments')","'pointerdown','wheel','touchstart','keydown'",
 "if(y<80||y>190)","href=\\\"/about#customer-comments","text-decoration:none","performance.now()>until"
]
for(const term of guards)assert(home.includes(term),term)
assert.equal(home.split('Object.assign(bundle,')[1].split('\n});')[0],prior.split('Object.assign(bundle,')[1].split('\n});')[0])
assert(!/innerHTML|insertAdjacentHTML|document\.write|postMessage|localStorage|sessionStorage|cookie|fetch\(|\.submit\(|sendBeacon|XMLHttpRequest|WebSocket/.test(home.slice(home.indexOf('const t=document.querySelector(\'main #comp-mtuj4j8g'))))
if(mode==='source'){
 // Replay the native heading, lazy page load and user navigation without touching the network.
 const script=new vm.Script(home.split('<script>')[1].split('</script>')[0])
 function view(hash='#customer-comments',missing=false,lazy=false,path='/about'){
  const listeners={},timers=[],events=[],frame=[]
  let ready=!lazy,offset=11650,y=1280,clock=10
  const h={tagName:'H3',textContent:'What Protected Members and partners say',offsetHeight:54,setAttribute(attr,val){events.push([attr,val])},focus({preventScroll}){assert(preventScroll);document.activeElement=this;events.push(['focus'])},getBoundingClientRect(){return {top:offset}}}
  const t={querySelectorAll(s){assert.equal(s,'h3');return missing?[]:[{textContent:'Earlier title'},h]}}
  const document={body:{},activeElement:null,querySelector(s){
   if(s==='main #comp-mtuj4j8g')return ready?t:null
   assert(['#salus-public-site,#ss31','#comp-mtj588il h3'].includes(s),s)
   return null
  },getElementById(s){if(s==='comp-mtj7rsln')return {getBoundingClientRect:()=>({top:y})}
  assert.equal(s,'masterPage');return null}}
  let location={pathname:path,hash,hostname:'www.salus.solutions',href:'https://www.salus.solutions'+path+hash}
  const window={scrollBy({top,behavior}){assert.equal(behavior,'instant');events.push(['by',top]);offset-=top}}
  const obs=[]
  script.runInNewContext({document,location,window,scrollY:0,innerHeight:640,performance:{now:()=>clock},setTimeout:(f,ms)=>timers.push([f,ms]),requestAnimationFrame:f=>frame.push(f),addEventListener:(s,f)=>listeners[s]=f,MutationObserver:class{constructor(f){obs.push(f)}observe(){}disconnect(){}},scrollTo({top}){events.push(['to',top]);y-=top}},{timeout:1000})
  function paint(){while(frame.length)frame.shift()()}
  const render=()=>{obs[0]();paint()}
  return {h,t,obs,events,get(){return [ready,offset,document.activeElement===h,y]},listeners,paint,render,tick(ms){clock=ms;for(const [f,m]of timers)if(m===ms)f();paint()},ready(){ready=true;render()},shift(n){offset+=n;render()},url(u){location.hash=u;location.href=location.href.split('#')[0]+u;listeners.hashchange();paint()}}
 }
 const cases={}
 for(const p of ['/about','/about/']){
  let r=view('#customer-comments',false,false,p);r.paint();assert.deepEqual(r.get(),[true,115,true,1280])
  r.shift(750);assert.equal(r.get()[1],115);r.render();assert.equal(r.events.filter(a=>a[0]==='focus').length,1)
  r.tick(9600);r.shift(800);assert.equal(r.get()[1],915);cases[p]=true
 }
 for(const ev of ['wheel','keydown','touchstart','pointerdown']){
  let r=view();r.paint();r.listeners[ev]();r.shift(-420);assert.equal(r.get()[1],-305)
  let a=view('#customer-comments',false,true);a.listeners[ev]();a.paint();a.ready();assert.equal(a.events.length,0);cases[ev]=true
 }
 for(const h of ['','#other']){
  let r=view(h);r.paint();assert.equal(r.events.length,0);r.url('#customer-comments');assert.equal(r.get()[1],115);r.url('');r.shift(1600);assert.equal(r.get()[1],1715);cases['return'+h]=true
 }
 let late=view('#customer-comments',false,true);late.paint();assert.equal(late.get()[3],220);late.tick(5500);late.ready();assert.equal(late.get()[1],115);cases.late=true
 for(const r of [view('#customer-comments',true),view('#customer-comments',false,false,'/services')]){r.paint();assert.equal(r.events.length,0)}
 cases.unknown=true;cases.services=true
 assert.equal(Object.keys(cases).length,11)
 console.log('16 source checks and 11 bookmark cases passed')
 process.exit(0)
}
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex')
const signatures={main:'034ec80aa7fc2d0bf0251e55fb399900d95fd11837a8eb474ac8a9e94b30cae0',links:'3da4b35f27d303ba9a47fab7faf34f078e6d3b180d9d5140871b50e9413cdd28',quotes:'12db6029af13a8cdd1bf7c90c4cc348fe9a0b6219ada83557ec3b1c7ac4d21de'}
assert(['preview','transition','live'].includes(mode)&&/^[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const {chromium,devices}=require('playwright')
const site='https://www.salus.solutions'
const widths=[320,360,390,412,768,1024,1366,1440,2288,3433]
const targets=['/team','/apply-now','/deepdiveintosalus']
const jobs=[...widths.flatMap(n=>['q'+n,'p'+n]),...[390,1366].flatMap(n=>['h'+n,'s'+n,'d'+n,'t'+n,'a'+n,'m'+n])].filter(k=>!only.length||only.includes(k))
assert(jobs.length)
const results=[]
async function run(b,code){
 const w=Number(code.slice(1)),variant=code[0],deep=variant==='q',via=variant==='h'
 const start=({s:'/services',t:targets[0],a:targets[1],d:targets[2],m:'/home',h:'/'})[variant]||'/about'
 const article=via||start==='/about'
 const screen={width:w,height:w===412?892:844},device=w===412?devices['Pixel 7']:w<=390?devices['iPhone 13']:{}
 const c=await b.newContext({...device,viewport:screen,screen,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 await c.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.blockedSubmit=true},true))
 const p=await c.newPage(),r={code,w,mode,start,at:new Date().toISOString(),errors:[]}
 p.on('pageerror',e=>r.errors.push(e.name))
 p.setDefaultTimeout(16500)
 try{
  if(mode==='preview')for(const url of new Set([start,'/about']))await c.route(u=>u.origin===site&&u.pathname===url,async h=>{
   assert.equal(h.request().method(),'GET')
   const response=await h.fetch({maxRedirects:0,timeout:34000})
   let body=(await response.text()).replace(/\r/g,'')
   body=body.replace(prior,()=>home)
   return h.fulfill({response,body})
  })
  let res=await p.goto(site+start+(deep?'#customer-comments':''),{waitUntil:'domcontentloaded',timeout:41000})
  r.status=res.status()
  if([403,429,503].includes(r.status))jobs.length=0
  assert.equal(r.status,200)
  const inspect=async response=>{
   const html=(await response.text()).replace(/\r/g,'')
   assert([wording,home].every(s=>html.split(s).length===2)&&!html.includes(prior),'Published versions')
   return html
  }
  let html=await inspect(res)
  if(via){
   const link=p.locator('#ssHistory a[href="/about#customer-comments"]')
   await link.waitFor()
   assert.equal(await link.getAttribute('href'),'/about#customer-comments')
   let opened
   p.on('response',x=>{if(x.request().isNavigationRequest()&&x.url().split('#')[0]===site+'/about')opened=x})
   await link.click()
   await p.waitForURL(site+'/about#customer-comments',{waitUntil:'domcontentloaded'})
   r.homeLink=true
   r.preloaded=!opened
   // A speculative navigation may skip the preview route. Verify the destination, then
   // load the preview of that same URL. In live mode never reload or replace a visit.
   if(mode==='preview'&&!opened){
    r.freshPreview=true
    opened=await p.reload({waitUntil:'domcontentloaded'})
   }
   const source=opened||await c.request.get(site+'/about',{maxRedirects:0,timeout:32000})
   assert.equal(source.status(),200)
   html=await inspect(source)
  }
  assert.equal(new URL(p.url()).pathname,article?'/about':start)
  if(article){
   const native=mode==='live',heading='What Protected Members and partners say'
   const visible=native?'main #comp-mtuj4j8g > h3:last-of-type':'main #comp-mtj588il h3'
   const raw=await p.evaluate(html=>{
    const doc=new DOMParser().parseFromString(html,'text/html'),a=doc.querySelector('main #comp-mtuj4j8g')
    if(!a)return null
    const norm=s=>s.replace(/[\u200b\ufeff]/gi,'').replace(/\s+/g,' ').trim()
    const kids=[...a.children],after=kids.slice(139),nav=['comp-mtm5j8kn','comp-mtqvrtf8','comp-mvmn8x3t'].map(id=>doc.getElementById(id)?.querySelector('a')).filter(Boolean)
    return {count:kids.length,head:norm(kids[137]?.textContent||''),old:!!doc.querySelector('#comp-mtj588im,#comp-mtj588il'),
     main:kids.slice(0,137).map(e=>[e.tagName,norm(e.textContent)]),quotes:after.map(e=>norm(e.textContent)),
     links:[...a.querySelectorAll('a'),...nav].map(e=>[norm(e.textContent),e.getAttribute('href'),e.getAttribute('target')])}
   },html)
   assert(raw&&hash(raw.main)===signatures.main&&hash(raw.links)===signatures.links,'Initial About text and link destinations')
   r.input=raw.count
   if(native)assert(raw.count===156&&!raw.old&&raw.head===heading&&hash(raw.quotes)===signatures.quotes,'Native Wix article')
   else assert(raw.count===137&&raw.old,'Earlier layout during transition')
   if(!deep&&!via){
    await p.waitForTimeout(2700)
    for(let i=0;i<65;i++){
     const stop=await p.evaluate(selector=>{
      const h=document.querySelector(selector)
      if(h&&h.getBoundingClientRect().top<.77*innerHeight)return true
      scrollBy({top:.65*innerHeight,behavior:'instant'})
      return false
     },visible)
     await p.waitForTimeout(115)
     if(stop)break
    }
   }
   await p.locator(visible).waitFor()
   await p.waitForTimeout(deep||via?9800:1800)
   assert.equal(await p.locator(visible).count(),1,'The article remains present after the phone layout loads')
   const t=r.reading=await p.evaluate(({native,visible})=>{
    const h=document.querySelector(visible),a=document.querySelector('main #comp-mtuj4j8g'),before=h.previousElementSibling
    const norm=s=>s.replace(/[\u200b\ufeff]/gi,'').replace(/\s+/g,' ').trim()
    const thanks=h.nextElementSibling,ps=native?[...a.children].slice(139):Array.from(document.querySelectorAll('main [id^="comp-mtj588io18__"] p'))
    const links=['comp-mtm5j8kn','comp-mtqvrtf8','comp-mvmn8x3t'].map(id=>document.getElementById(id).querySelector('a'))
    const box=x=>x.getBoundingClientRect(),typical=a.querySelector('p:not([data-sb-space])')
    const fmt=x=>{const s=getComputedStyle(x);return [Math.round(box(x).left),Math.round(box(x).width),s.fontFamily,s.fontSize,s.lineHeight,s.color,s.marginBottom,s.textAlign]}
    const body=norm(document.body.innerText)
    const sequence=[h,thanks,...ps,...links]
    return {count:ps.length,clean:sequence.every((e,i)=>e&&box(e).height>0&&(!i||box(e).top>=box(sequence[i-1]).bottom-1)),
     inside:[h,thanks,...ps].every(e=>e.parentElement===a),old:!!document.querySelector('main #comp-mtj588im,main #comp-mtj588il'),
     safe:links.every(e=>box(e).width>0&&box(e).left>=-1&&box(e).right<=innerWidth+1&&box(e).bottom<=box(document.querySelector('main')).bottom+1),
     once:[h,thanks,...ps].every(e=>body.split(norm(e.textContent)).length===2),
     aligned:[thanks,...ps].every(x=>x.tagName==='P'&&String(fmt(x))===String(fmt(typical))),
     format:fmt(typical),first:fmt(ps[0]),links:links.map(x=>new URL(x.href).pathname),
     heading:norm(h.innerText),offset:Math.round(box(h).top),focused:h===document.activeElement,
     thanks:norm(thanks.textContent)==='Thank you to our customers, friends, and partners for trusting Salus with your most critical concerns.',
     prior:native&&!!before?.querySelector('a[href$="/industries"]'),gap:native&&Math.round(box(h).top-box(before).bottom),
     next:Math.round(box(links[0]).top-box(ps.at(-1)).bottom),
     end:Math.round(box(document.querySelector('main')).bottom-box(links.at(-1)).bottom),
     quotes:ps.map(x=>norm(x.textContent))}
   },{native,visible})
   t.same=hash(t.quotes)===signatures.quotes
   delete t.quotes
   assert(t.same&&t.count===17&&t.once&&t.thanks,'Original comments in order and approved edit')
   assert(t.safe&&native===t.inside&&native!==t.old,'Article identity and link boundaries')
   // The separate former Wix list put links above the last comment on phones.
   // Keep that defect visible during the compatibility check. Reject it on the new page.
   r.legacyOrderIssue=!native&&!t.clean
   if(r.legacyOrderIssue)assert(w<=412&&t.next<0,'Unexpected ordering regression')
   if(native){
    assert(t.clean&&t.aligned&&t.heading===heading&&t.prior&&t.gap>=10&&t.gap<=38,'One column with consistent style and spacing')
    assert(t.next>=0&&t.next<=100&&t.end>=0&&t.end<=120,'No abandoned space at the end')
   }
   assert.deepEqual(t.links,targets)
   if(deep||via)assert(t.offset>=80&&t.offset<=190&&t.focused&&new URL(p.url()).hash==='#customer-comments','Bookmark focus')
   const ax=await c.newCDPSession(p)
   const {nodes}=await ax.send('Accessibility.getFullAXTree')
   const headings=nodes.filter(x=>!x.ignored&&x.role.value==='heading')
   assert.equal(headings.filter(x=>x.properties.some(k=>k.name==='level'&&k.value.value===1)).length,1)
   assert.equal(headings.filter(x=>x.name.value===t.heading).length,1)
   r.headings=true
  }else{
   await p.waitForTimeout(3400)
   assert.equal(await p.locator('main #comp-mtuj4j8g').count(),0)
  }
  await p.evaluate(()=>scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
  await p.waitForTimeout(1100)
  const footer=p.getByRole('group',{name:'Salus Solutions',exact:true})
  await footer.first().waitFor()
  assert.equal(await footer.count(),1)
  r.footer=await footer.locator('a[href]').count()
  assert.equal(r.footer,26)
  assert(await p.evaluate(()=>!window.blockedSubmit&&document.documentElement.scrollWidth<=innerWidth+1),'Viewport and form state')
  if(article&&mode==='live')assert.equal(await p.locator('main #comp-mtuj4j8g > h3:last-of-type ~ p').count(),18)
  assert.equal(r.errors.length,0)
  r.ok=true;r.acceptance=mode==='live'
 }catch(e){r.ok=false;r.error=e.name+' '+e.message.split('\n')[0].slice(0,110)}
 finally{r.end=new Date().toISOString();results.push(r);fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(code,r.ok,r.error||'');await c.close()}
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{const worker=async()=>{while(jobs.length&&results.filter(x=>!x.ok).length<4)await run(b,jobs.shift())}
 await Promise.all([worker(),worker()])}finally{await b.close()}
 if(results.some(v=>!v.ok))process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})
