const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const live=process.argv.includes('--live'),quick=process.argv.includes('--quick')
const label=process.env.SALUS_RUN_LABEL||'contact-test'
assert(/^[a-z0-9-]{1,25}$/.test(label))
const site='https://www.salus.solutions',dir=__dirname+'/'
const css=fs.readFileSync(dir+'mobile-actions.html','utf8').trim()
assert(!css.includes('url(')&&css.startsWith('<style>')&&css.endsWith('</script>')&&!/fetch\(|\.click\(|\.submit\(|preventDefault|postMessage|storage|cookie|innerHTML|\.value\b/i.test(css))
const log=dir+label+'.ndjson'
assert(!fs.existsSync(log))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{for(const [width,path] of [[390,'/about'],[412,'/'],[320,'/contact'],[390,'/salintel'],[412,'/services'],[320,'/level-1a-assessment'],[390,'/team'],[412,'/discoverylibrary-old'],[390,'/opportunites']].slice(0,quick?2:9)){
 const r={width,path,at:new Date().toISOString()}
 const p=await b.newPage({...devices[width===412?'Pixel 7':'iPhone 13'],viewport:{width,height:830},screen:{width,height:830},deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false})
 try{
 await p.route('**/*',q=>{const v=q.request();if(v.isNavigationRequest()&&v.frame()===p.mainFrame()&&(v.method()!=='GET'||new URL(v.url()).origin!==site))return q.abort();return q.continue()})
 if(!live)await p.route(site+path,async route=>{
 const res=await route.fetch(),body=await res.text()
 if(body.includes(css))return route.fulfill({response:res,body})
 await route.fulfill({response:res,body:body.replace('</head>',()=>css+'</head>')})
 })
 const resp=await p.goto(site+path,{waitUntil:'domcontentloaded',timeout:40000}); r.status=resp.status()
 if([429,503].includes(r.status))return
 assert.equal((await resp.text()).replace(/\r/g,'').split(css).length,2,'source')
 const trigger=p.getByRole('button',{name:'Quick actions',exact:true})
 await trigger.waitFor({timeout:18000});await p.waitForTimeout(4500)
 const shown=()=>p.evaluate(()=>[...document.querySelectorAll('button,[role=button],a[href],[role=menuitem]')].filter(e=>e.getBoundingClientRect().width>0&&e.getBoundingClientRect().top<innerHeight&&e.getBoundingClientRect().bottom>0).map(e=>[e.tagName,e.ariaLabel,e.title,e.innerText.trim().slice(0,45),e.protocol||'']).slice(-16))
 await trigger.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));await p.waitForTimeout(1800)
 for(let i=0;i<3;i++){
  await trigger.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));await p.waitForTimeout(520)
  if(await trigger.evaluate(el=>Math.abs(el.getBoundingClientRect().top-innerHeight/2+25)<12))break
 }
 const rect=async()=>trigger.evaluate(e=>[getComputedStyle(e.parentElement).position,Math.round(e.getBoundingClientRect().y),Math.round(scrollY),innerHeight,Math.round(document.documentElement.scrollWidth-innerWidth)])
 r.start=await rect();assert(r.start[1]>=-1&&r.start[1]+48<r.start[3]+1,'position before test')
 await trigger.tap({timeout:4500});await p.waitForTimeout(850)
 await trigger.tap({timeout:4500});await p.waitForTimeout(850)
 r.closed=await rect()
 assert.equal(r.closed[0],'relative')
 assert.ok(Math.abs(r.closed[1]-r.start[1])<60,'close and return')
 r.before=await shown();await trigger.tap({timeout:4500});await p.waitForTimeout(1000)
 r.menu=await rect()
 r.own=await trigger.evaluate(e=>[...e.parentElement.querySelectorAll('[data-quick-action="action"]')].map(a=>{
  const b=a.getBoundingClientRect()
  return [a.ariaLabel,b.top>=0&&b.bottom<=innerHeight&&b.width>=44&&b.height>=44,a.ariaLabel!=='Phone'||(a.getAttribute('href')||'').startsWith('tel:')]
 }))
 assert.equal(r.own.length,2)
 assert(r.own.every(x=>x[1]&&x[2]),'contact options')
 r.after=await shown();r.expanded=await trigger.getAttribute('aria-expanded',{timeout:1800}).catch(()=>null)
 await p.screenshot({path:dir+label+path.replace(/\//g,'-')+width+'.jpg',quality:85})
 const chat=p.getByText(/^(chat|let.s chat!?|chat with us|wix chat)$/i).filter({visible:true})
 const named=p.getByRole('button',{name:/^chat$|^chat with us$|^let.s chat!?$/i})
 const action=await named.count()===1?named:chat
 if(await action.count()===1&&await action.evaluate(e=>!e.closest('[href],form'))){
 await action.tap({timeout:4800});await p.waitForTimeout(3200)
 const widget=p.frames().find(f=>f.url().includes('chat-widget-server'))
 const close=widget?.getByRole('button',{name:/minimize|close chat/i}).first()
 r.chat=!!close&&await close.isVisible()
 if(r.chat){await close.tap({timeout:4300});await p.waitForTimeout(1400);r.back=await trigger.isVisible();r.end=await rect();await p.waitForTimeout(1000);r.late=await rect();await p.screenshot({path:dir+'exit-'+label+path.replace(/\//g,'-')+width+'.jpg',quality:76})}
 }
 assert(r.expanded==='true'&&r.after.some(g=>g[1]==='Phone')&&r.chat&&r.back&&r.menu[4]<=1&&r.end[4]<=1&&r.end[0]===r.start[0]&&Math.abs(r.start[1]-r.end[1])<60&&Math.abs(r.start[1]-r.late[1])<60,'mobile menu and return')
 r.ok=true
 }catch(e){process.exitCode=1;r.error=e.message.split('\n')[0].slice(0,95)}
 finally{await p.close();fs.appendFileSync(log,JSON.stringify(r)+'\n');console.log([width,path,r.start,r.menu,r.chat,r.back,r.end,r.error])}
 }}finally{await b.close()}
})()
