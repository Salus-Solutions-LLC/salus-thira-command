// Run with Playwright. Read the public index and exercise only local controls.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),pw=require('playwright')
const [platform,mode,tag,...args]=process.argv.slice(2)
assert(['chromium','firefox','webkit'].includes(platform)&&['preview','live'].includes(mode)&&/^[a-z0-9]+$/.test(tag))
const base='https://www.salus.solutions/discoverylibrary-old'
const read=s=>fs.readFileSync(path.join(__dirname,'existing-wix-file-controls-on-topic-cards-'+s+'.html'),'utf8').replace(/\r/g,'').trim()
const prior=read('r5'),updated=read('r6b')
assert(updated.includes("const board=card")&&updated.length<15000)
const label='topic-views-'+platform+'-'+mode+'-'+tag,log=label+'.ndjson'
assert(!fs.existsSync(log))
const matrix=platform==='chromium'?[[320,'all'],[390,'all'],[768,'all'],[1366,'all'],[1366,'salus'],[390,'salus'],[390,'infragard'],[1366,'infragard'],[390,'hftp'],[1366,'hftp']]:[[375,'all'],[1366,'all'],[390,'salus']]
const readout=async page=>page.evaluate(()=>{
 const q=document.getElementById('salus-discovery').shadowRoot
 const visible=e=>e&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0
 const qs=(s,e=q)=>[...e.querySelectorAll(s)].filter(visible)
 const style=e=>getComputedStyle(e)
 const cards=qs('.index .card')
 const findings=new Set(),add=k=>findings.add(k)
 const links=[]
 for(const el of cards){
  const h=el.querySelector('h3'),a=el.matches('a')?el:el.querySelector('h3 a')
  const label=h?.textContent.trim().replace(/ *→$/,'')
  if(!label||!a?.href?.includes('?topic='))add('topic')
  const text=el.querySelector('p')
  if(style(h).fontSize!=='19px'||style(h).fontWeight!=='600'||style(a.querySelector('h3')||a).fontWeight!=='600')add('heading')
  if(style(text).color!=='rgb(30, 36, 46)')add('body')
  const actions=qs('.bar a',el)
  if(!el.matches('a')&&actions.length!==2)add('actions')
  for(const b of actions){
   if(!b.getAttribute('aria-label')?.includes(label))add('name')
   if(!b.href.startsWith('https://'))add('url')
   if(b.textContent==='Open board'&&!b.href.includes('/discussion'))add('discussion')
   if(b.textContent==='Download PDF'&&!(/\.pdf$/i.test(new URL(b.href).pathname)))add('document')
  }
  links.push([label,a.href,...actions.map(v=>v.href)])
 }
 const buttons=qs('.index .entry :is(a,button)')
 for(const el of buttons){
  const b=el.getBoundingClientRect()
  if(el.matches('a')&&el.getAttribute('tabindex')!=='0')add('keyboard')
  if(b.height<43.95||b.width<43.95)add('tap target')
  if(b.left<-1||b.right>innerWidth+1||el.scrollWidth>el.clientWidth+1)add('clipped')
  if(style(el).textDecorationLine!=='none')add('underline')
 }
 if(document.documentElement.scrollWidth>innerWidth+1)add('overflow')
 const access=qs('.library>.bar a').filter(v=>v.getAttribute('href')==='/group/discovery-library-all-topics/about'||v.href.endsWith('/group/discovery-library-all-topics/about')).length
 const files=qs('.index [data-paper]').length
 return {cards:cards.length,videos:qs('.index a.card').length,papers:qs('.index div.card').length,files,
  count:buttons.length,disabled:qs('.index [data-paper]:disabled').length,issues:[...findings],access,
  unique:new Set(links.map(v=>v[1])).size,links,
  org:q.querySelector('.orgNav29 [aria-current]')?.textContent,empty:qs('.emptyOrg30').length}
})
async function record(b,row){
 const c=await b.newContext({viewport:{width:row.width,height:860},...(platform!=='firefox'&&row.width<500?{isMobile:true,hasTouch:true,deviceScaleFactor:1}:{}),serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 try {
  const p=await c.newPage()
  p.setDefaultTimeout(12000)
  const url=base+(row.org==='all'?'':'?org='+row.org)
  await p.route('**/*',async r=>{
   const req=r.request()
   if(req.isNavigationRequest()&&req.frame()===p.mainFrame()){
    if(req.method()!=='GET'||req.url()!==url)return r.abort()
    if(mode==='preview'){
     const res=await r.fetch({maxRedirects:0}),html=(await res.text()).replace(/\r/g,'')
     if(html.split(prior).length!==2)return r.fulfill({response:res})
     return r.fulfill({response:res,body:html.replace(prior,()=>updated)})
    }
   }
   return r.continue()
  })
  const response=await p.goto(url,{waitUntil:'domcontentloaded',timeout:45000})
  row.status=response.status();row.retry=response.headers()['retry-after']
  assert.equal(row.status,200)
  const body=(await response.text()).replace(/\r/g,'')
  row.before=body.includes(prior)
  row.after=body.split(updated).length===2
  assert(row.after,'reviewed component')
  const org=p.locator('#salus-discovery .orgNav29 [aria-current]')
  await org.waitFor()
  await p.waitForTimeout(2200)
  const search=p.locator('#salus-discovery input[type=search]')
  if(['infragard','hftp'].includes(row.org)){
   const v=await readout(p)
   assert.equal(v.org,row.org==='hftp'?'HFTP':'InfraGard')
   assert.equal(v.cards,0);assert.equal(v.empty,1);assert(!v.issues.length)
   row.empty=true
  }else {
   await p.waitForFunction(()=>{const q=document.querySelector('#salus-discovery')?.shadowRoot
    return q?.querySelector('.entry div.card')&&q?.querySelector('.index .entry a.card')&&!q?.querySelector('[data-paper]:disabled')},null,{timeout:18000})
   const v=await readout(p)
   const {links,...summary}=v
   Object.assign(row,summary)
   assert.deepEqual(v.issues,[])
   assert.equal(v.cards,v.unique)
   assert(v.videos>0&&v.papers>0&&v.files>0&&v.access===1)
   const title=links.find(item=>item.length===4)[0]
   await search.fill(title)
   await p.waitForTimeout(550)
   const filter=await readout(p)
   assert(filter.cards>0&&filter.cards<v.cards&&filter.links.some(x=>x[0]===title))
   assert.deepEqual(filter.issues,[])
   const heading=p.locator('#salus-discovery .index .entry div.card h3 a').first()
   await heading.focus()
   await p.keyboard.press('Tab')
   assert(await p.evaluate(()=>document.querySelector('#salus-discovery').shadowRoot.activeElement.textContent==='Download PDF'))
   await p.keyboard.press('Tab')
   assert(await p.evaluate(()=>document.querySelector('#salus-discovery').shadowRoot.activeElement.textContent==='Open board'))
   await p.keyboard.press('Shift+Tab')
   assert(await p.evaluate(()=>document.querySelector('#salus-discovery').shadowRoot.activeElement.textContent==='Download PDF'))
   await p.keyboard.press('Shift+Tab')
   assert(await heading.evaluate(el=>el.getRootNode().activeElement===el))
   assert(await heading.evaluate(el=>getComputedStyle(el).outlineStyle!=='none'))
   row.keyMoves=4
   await search.fill('')
   const format=p.locator('#salus-discovery select[aria-label="Filter by format"]')
   await format.selectOption({label:'Video'})
   await p.waitForTimeout(450)
   assert.equal((await readout(p)).cards,v.videos)
   await format.selectOption({label:'All formats'})
   await p.waitForTimeout(500)
   const restored=await readout(p)
   assert.deepEqual(restored.links,links)
   assert.deepEqual(restored.issues,[])
   if(row.i<4){
    const shot=async(selector,suffix)=>p.locator('#salus-discovery .index .entry:has('+selector+')').first().screenshot({path:label+'-'+row.width+'-'+suffix+'.jpg',quality:85})
    await shot('a.card','video')
    await shot('div.card','paper')
   }
  }
  row.pass=true
 }finally{await c.close()}
}
;(async()=>{
 const b=await pw[platform].launch(platform==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 try{
  for(const [i,[width,org]] of matrix.entries()){
   if(args.length&&!args.includes(String(i)))continue
   const row={width,org,i,at:new Date().toISOString()}
   try{await record(b,row)}catch(e){row.error=e.message.slice(0,270);row.line=e.stack?.split('\n').find(l=>l.includes('at record'))?.split(':').slice(-2).join(':');process.exitCode=1}
   fs.appendFileSync(log,JSON.stringify(row)+'\n')
   console.log(i,width,org,row.pass||row.error,row.line||'')
   if([429,503].includes(row.status))break
   await new Promise(done=>setTimeout(done,2400))
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
