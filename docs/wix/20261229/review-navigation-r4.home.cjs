const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const file=process.env.SALUS_CHECK_OUT,rows=[],url='https://www.salus.solutions/',preview=process.argv[2]==='preview'
const read=n=>fs.readFileSync(require('node:path').join(__dirname,'review-navigation-r'+n+'.html'),'utf8').replace(/\r/g,'').trim()
const fresh=read(4),old=read(3)
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
try{
 await Promise.all((process.argv.slice(3).length?process.argv.slice(3).map(Number):[320,390,1366]).map(async width=>{
  const box={width,height:900},p=await b.newPage({...(width<600?devices['iPhone 13']:{}),viewport:box,screen:box,deviceScaleFactor:1,serviceWorkers:'block'})
  const item={width,preview,ok:false}
  try{
   if(preview)await p.route(url,async route=>{
    const res=await route.fetch({maxRedirects:0}),html=(await res.text()).replace(/\r/g,'')
    if(html.split(old).length!==2)return route.fulfill({response:res})
    await route.fulfill({response:res,body:html.replace(old,()=>fresh)})
   })
   const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000})
   assert.equal(res.status(),200)
   assert.equal((await res.text()).replace(/\r/g,'').split(fresh).length,2,'Unexpected source')
   await p.waitForTimeout(3300)
   for(let i=0;i<5;i++){await p.evaluate(()=>scrollBy(0,790));await p.waitForTimeout(690)}
   const area=p.locator('main #comp-mtwdn64h p').filter({hasText:'You can start with the free Protection Advisor'})
   const snap=await p.evaluate(()=>{
    const root=document.querySelector('#salus-public-site,#ss31')?.shadowRoot
    const native=[...document.querySelectorAll('main #comp-mtwdn64h p')].filter(n=>n.offsetHeight&&n.innerText.includes('Level 1'))
    return {title:document.title,canonical:document.querySelector('[rel=canonical]')?.href,description:document.querySelector('meta[name="description"]')?.content,
      overflow:document.documentElement.scrollWidth>innerWidth+1,links:[...new Set([document,root].filter(Boolean).flatMap(scope=>[...scope.querySelectorAll('a[href]')].filter(a=>a.offsetHeight&&a.origin===location.origin).map(a=>a.pathname)))],
      mobile:native.map(n=>n.innerText),shadow:root?.textContent.includes('$1,495')&&root?.textContent.includes('one integrated SalCAPA') }
   })
   Object.assign(item,snap)
   assert.equal(new URL(snap.canonical).href,url)
   assert.ok(snap.title&&snap.description&&!snap.overflow&&snap.shadow)
   for(const path of ['/protection-advisor','/level-1a-assessment','/services','/contact'])assert.ok(snap.links.includes(path),path)
   if(width<600){
    assert.equal(snap.mobile.length,1)
    assert.ok(snap.mobile[0].includes('$1,495 Level 1A assessment covers one site or function'))
    await area.evaluate(n=>n.scrollIntoView({block:'center'}))
    await p.waitForTimeout(800)
    await p.screenshot({path:file+'-'+width+'.png'})
    const metrics=await area.evaluate(n=>{
     const r=n.getBoundingClientRect(),next=[...document.querySelectorAll('main a[href]')].filter(a=>a.offsetHeight&&a.pathname==='/contact').map(a=>a.getBoundingClientRect().top-r.bottom).filter(d=>d>-r.height).sort((a,b)=>a-b)
     return [next[0],n.scrollWidth<=n.clientWidth+1,n.scrollHeight<=n.clientHeight+1]
    })
    item.metrics=metrics
    assert.ok(metrics[0]>=0&&metrics[1]&&metrics[2])
   }
   item.ok=true
  }catch(e){item.error=e.message.slice(0,175)}finally{rows.push(item);await p.close()}
 }))
 console.log(rows.map(i=>[i.width,i.ok,i.error,i.metrics]))
 if(!rows.every(i=>i.ok))process.exitCode=1
}finally{await b.close();fs.writeFileSync(file,JSON.stringify(rows,null,2),{flag:'wx'})}})()
