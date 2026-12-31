// Signed out. The preview replaces only the verified organization selector in this browser.
// Never join, submit, download, open a report, or follow an external link.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium,devices}=require('playwright')
const local=name=>fs.readFileSync(path.join(__dirname,name+'.html'),'utf8').replace(/\r/g,'').trim()
const current=local('discovery-organization-links-r5'),candidate=local('discovery-organization-links-r6')
const index=local('discovery-library-topic-index-r19')
const preview=process.argv.includes('--preview')
const prefix=process.env.SALUS_CHECK_OUT
if(prefix)assert(/^[a-z0-9-]+$/.test(prefix)&&!fs.existsSync(prefix+'.ndjson'))
const orgs=['all','salus','hftp','infragard'],labels=['All organizations','Salus','HFTP','InfraGard']
const host='https://www.salus.solutions/discoverylibrary-old'
const cases=[390,1366].flatMap(w=>orgs.map(key=>[key,w])).concat([['all',320],['salus',683],['hftp',780],['infragard',781]])
const subset=process.argv.filter(x=>x.includes('@'))
if(subset.length)assert(subset.every(x=>cases.some(([k,w])=>k+'@'+w===x)))
async function run(b,[key,w]){
 const viewport={width:w,height:w===683?385:840}
 const c=await b.newContext({...(w<500?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,
  acceptDownloads:false,serviceWorkers:'block',reducedMotion:'reduce',forcedColors:'none'})
 const p=await c.newPage(),result={key,w,preview,at:new Date().toISOString(),views:[]}
 const url=host+(key==='all'?'':'?org='+key)
 p.setDefaultTimeout(11500)
 await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true))
 try{
  if(preview)await p.route(url,async route=>{
   const original=await route.fetch({maxRedirects:0}),raw=(await original.text()).replace(/\r/g,'')
   if(original.status()!==200||raw.split(current).length!==2)return route.fulfill({response:original})
   await route.fulfill({response:original,body:raw.replace(current,()=>candidate)})
  })
  const r=await p.goto(url+'#salus-discovery',{waitUntil:'load',timeout:40000})
  assert.equal(result.status=r.status(),200)
  const src=(await r.text()).replace(/\r/g,'')
  assert.equal(src.split(candidate).length,2,'Expected revision missing')
  assert.equal(src.split(index).length,2,'Unexpected change to topic index')
  const nav=p.getByRole('navigation',{name:'Browse by organization',exact:true})
  const currentLink=nav.locator('a[aria-current="page"]')
  await currentLink.waitFor()
  await p.waitForTimeout(3800)
  assert.equal(await nav.count(),1)
  assert.deepEqual(await nav.locator('a').allTextContents(),labels)
  assert.equal(await currentLink.count(),1)
  assert.equal(await currentLink.getAttribute('data-org'),key)
  assert.deepEqual(await nav.locator('a').evaluateAll(ns=>ns.map(n=>n.href)),orgs.map(k=>host+(k==='all'?'':'?org='+k)+'#salus-discovery'))
  for(const mode of ['normal','light','dark']){
   await p.emulateMedia({forcedColors:mode==='normal'?'none':'active',colorScheme:mode==='dark'?'dark':'light'})
   await p.waitForTimeout(200)
   await nav.scrollIntoViewIfNeeded()
   const view=await nav.evaluate(el=>{
    const root=el.getRootNode(),all=Array.from(el.querySelectorAll('a'))
    const shown=e=>e.getClientRects().length>0&&getComputedStyle(e).visibility==='visible'
    const links=all.map(a=>{
     const s=getComputedStyle(a),r=a.getBoundingClientRect()
     return {border:s.borderStyle,width:s.borderWidth,color:s.color,bg:s.backgroundColor,
      fits:a.scrollWidth<=a.clientWidth+1&&a.scrollHeight<=a.clientHeight+1&&r.left>=-1&&r.right<=innerWidth+1,
      underline:s.textDecorationLine.includes('underline'),pos:[r.x,r.y-el.getBoundingClientRect().y,r.width,r.height].map(Math.round)}
    })
    const files=[...document.querySelectorAll('#comp-lf1h0mjc span')].filter(a=>shown(a)&&/\.pdf$/i.test(a.textContent.trim())).length
    const direct=[...root.querySelectorAll('a[href$=".pdf" i]')].filter(a=>shown(a)&&!a.closest('.card')).length
    const browse=[...root.querySelectorAll('.library>.bar>button')].filter(a=>shown(a)&&/Browse all files/i.test(a.textContent)).length
    return {forced:matchMedia('(forced-colors:active)').matches,overflow:document.documentElement.scrollWidth-innerWidth,
     links,files,direct,browse,selected:el.querySelector('[aria-current=page]')?.dataset.org}
   })
   result.views.push(view)
   const i=orgs.indexOf(key),active=view.links[i]
   assert.equal(view.forced,mode!=='normal')
   assert.equal(view.selected,key)
   assert(view.overflow<=1)
   assert(view.links.every(a=>a.fits&&!a.underline&&a.pos[3]>=44))
   assert.equal(view.direct,0)
   if(i>1){assert.equal(view.files,0);assert.equal(view.browse,0)}
   if(mode==='normal'){
    assert.equal(active.bg,'rgb(24, 78, 112)')
    assert.equal(active.color,'rgb(255, 255, 255)')
    assert(view.links.every(a=>a.border==='solid'&&a.width==='1px'))
   }else{
    assert.deepEqual(view.links.map(a=>a.pos),result.views[0].links.map(a=>a.pos))
    assert.equal(active.border,'double')
    assert.equal(active.width,'4px')
    assert(view.links.every((a,j)=>i===j||a.border==='solid'&&a.width==='1px'))
   }
   if(prefix&&((w===390&&key==='hftp')||(w===1366&&key==='infragard')||w===320)){
    await nav.screenshot({path:prefix+'-'+key+'-'+w+'-'+mode+'.png',timeout:6000})
   }
  }
  // Use the adjacent organization only to establish real keyboard focus. Never activate it.
  const i=orgs.indexOf(key)
  await nav.locator('a').nth(i===0?1:i-1).focus()
  await p.keyboard.press(i===0?'Shift+Tab':'Tab')
  const focus=await currentLink.evaluate(a=>{
   const css=getComputedStyle(a)
   return a.getRootNode().activeElement===a&&a.matches(':focus-visible')&&css.outlineStyle==='dashed'&&
    css.outlineWidth==='3px'&&css.borderStyle==='double'&&css.textDecorationLine==='none'
  })
  assert.equal(result.focus=focus,true)
  assert.equal(p.url(),url+'#salus-discovery')
  if(prefix&&w===390&&key==='hftp')await p.screenshot({path:prefix+'-focus.png'})
  result.ok=true
 }catch(e){result.line=e.stack.match(/\.cjs:(\d+):/)?.[1];result.failure=e.name;result.ok=false}
 finally{await c.close();if(prefix)fs.appendFileSync(prefix+'.ndjson',JSON.stringify(result)+'\n')}
 console.log(key,w,result.ok?'passed':'check line '+result.line,result.status)
 return result
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 try{
  const chosen=cases.filter(([k,w])=>!subset.length||subset.includes(k+'@'+w))
  for(let i=0;i<chosen.length;i+=2){
   const rr=await Promise.all(chosen.slice(i,i+2).map(x=>run(b,x)))
   if(rr.some(r=>!r.ok))process.exitCode=1
   if(rr.some(r=>[429,503].includes(r.status)))break
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1})
