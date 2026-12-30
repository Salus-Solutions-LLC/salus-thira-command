// Signed-out checks of the public topic index. Do not open a file or submit an access request.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium,devices}=require('playwright')
const site='https://www.salus.solutions',base=site+'/discoverylibrary-old'
const read=(file,alt)=>fs.readFileSync(path.join(__dirname,fs.existsSync(path.join(__dirname,file))?file:alt),'utf8').replace(/\r/g,'').trim()
const prior=read('discovery-organization-links-r2.html','../20261229/published/discovery-organization-links-r2.html')
const next=read('discovery-organization-links-r3.html')
const digest=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
assert.equal(digest(prior),'d22663ccadf58142293635e05e985c805497b1b2e87553baa580dfa34d3c97ec')
assert.equal(digest(next),'9e564d9af9c09811be8560f6f140445fbb79910988368163c6e043db973e3daf')
assert(Buffer.byteLength(next)<=15000)
new (require('node:vm').Script)(next.slice(8,-9))
const options=process.argv.slice(2),preview=options.includes('--preview')
const out=process.env.SALUS_CHECK_OUT
if(out)assert(/^[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const dest=k=>base+(k==='all'?'':'?org='+k)+'#salus-discovery'
const orgs={all:'All organizations',salus:'Salus',hftp:'HFTP',infragard:'InfraGard'}
async function exercise(b,w){
 const phone=w<500,view={width:w,height:870}
 const ctx=await b.newContext({...(phone?devices['iPhone 13']:{}),viewport:view,screen:view,deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
 const p=await ctx.newPage(),r={at:new Date().toISOString(),preview,w,visits:[],clear:0}
 p.setDefaultTimeout(9500)
 if(preview)await p.route(base+'*',async route=>{
  if(route.request().method()!=='GET'||!route.request().isNavigationRequest())return route.continue()
  const res=await route.fetch({maxRedirects:0}),html=(await res.text()).replace(/\r/g,'')
  return html.split(prior).length===2?route.fulfill({response:res,body:html.replace(prior,()=>next)}):route.fulfill({response:res})
 })
 const lib=p.locator('#salus-discovery'),nav=lib.locator('.orgNav29'),list=lib.locator('.index')
 const search=lib.locator('input[type=search]'),format=lib.locator('[aria-label="Filter by format"]')
 const press=x=>phone?x.tap():x.press('Enter')
 async function open(k){
  const response=await p.goto(dest(k),{waitUntil:'domcontentloaded',timeout:42000})
  assert.equal(response.status(),200)
  assert.equal((await response.text()).replace(/\r/g,'').split(next).length,2,'Earlier organization version')
 }
 async function check(k,how){
  const partner=['hftp','infragard'].includes(k)
  r.state=how+' '+k
  await nav.locator('[data-org="'+k+'"][aria-current]').waitFor()
  await p.waitForLoadState('load')
  // Wix can replace the entire index during startup. Require the selected link on the same
  // rendered node across a full second before checking the rest of the navigation.
  const selected=nav.locator('[data-org="'+k+'"][aria-current]')
  const start=Date.now()
  let settled=false
  while(!settled&&Date.now()-start<10500){
   await selected.waitFor({timeout:5000})
   const node=await selected.elementHandle()
   if(!node)continue
   await p.waitForTimeout(1050)
   settled=await node.evaluate(n=>n.isConnected&&n.getAttribute('aria-current')==='page'&&n.offsetHeight>0&&document.readyState==='complete')
   await node.dispose()
  }
  assert(settled,'Selected organization should survive the page rebuild')
  assert.equal(p.url(),dest(k))
  assert.equal(await nav.locator('[aria-current]').count(),1)
  assert.deepEqual(await nav.locator('a').evaluateAll(nodes=>nodes.map(n=>[n.href,n.textContent])),Object.entries(orgs).map(([x,s])=>[dest(x),s]))
  const one=lib.getByRole('link',{name:'Request access to all topics',exact:true})
  assert.equal(await one.count(),1)
  assert.equal(await one.getAttribute('href'),'/group/discovery-library-all-topics/about')
  const stable=async()=>lib.evaluate(e=>{
   const sh=e.shadowRoot,archive=document.querySelector('#xwa8g #comp-lf1h0mjc')
   const visible=x=>!!x?.getClientRects().length&&x.offsetHeight>0&&getComputedStyle(x).visibility==='visible'
   return {archive:visible(archive),fileRows:archive?[...archive.querySelectorAll('span')].filter(t=>visible(t)&&/\.pdf$/i.test(t.textContent.trim())).length:0,
    allFiles:visible(sh.querySelector('.library>.bar>button')),gap:Math.round(document.querySelector('#SITE_FOOTER').getBoundingClientRect().top-e.getBoundingClientRect().bottom),wide:document.documentElement.scrollWidth-innerWidth,
    under:[...sh.querySelectorAll('a,button')].filter(a=>visible(a)&&getComputedStyle(a).textDecorationLine.includes('underline')).length,cards:sh.querySelectorAll('.index .card').length}
  })
  const a=await stable()
  assert(a.wide<=1&&!a.under)
  r.visits.push({k,how,...a})
  if(partner){
   assert(!a.archive&&!a.allFiles&&!a.fileRows&&a.gap>=-2&&a.gap<140)
   assert(await lib.locator('a[href$=".pdf" i]').evaluateAll(nodes=>nodes.every(a=>a.closest('.card'))))
   if(a.cards===0){
    assert.equal(await list.locator(':scope>p').innerText(),'No public topics have been posted for '+orgs[k]+' yet.')
    assert.equal(await list.getByRole('button',{name:'Browse all organizations'}).count(),1)
   }
   if(how==='direct'){
    await lib.evaluate(e=>e.scrollIntoView({block:'start',behavior:'instant'}))
    await p.waitForTimeout(400)
    if(out&&options.includes('--visual'))await p.screenshot({path:out.split('.')[0]+'-'+k+'-'+w+'.jpg',quality:88})
    await search.fill('no-organization-results-test-xyz')
    await format.selectOption({label:'PDF'})
    const reset=list.getByRole('button',{name:'Clear filters'})
    await reset.waitFor()
    assert(!(await list.innerText()).toLowerCase().includes('browse all files'))
    assert(!(await stable()).archive)
    await press(reset)
    await p.waitForTimeout(300)
    assert.equal(await search.inputValue(),'')
    assert.equal(await format.inputValue(),'All formats')
    assert.equal(await list.locator('.card').count(),a.cards)
    r.clear++
    await p.locator('#SITE_FOOTER').evaluate(e=>e.scrollIntoView({block:'start',behavior:'instant'}))
    await p.waitForTimeout(500)
    const end=await stable()
    assert(!end.archive&&!end.allFiles&&!end.fileRows&&end.gap<140)
   }
  }else{
   assert(a.cards>0)
   const info=await list.locator('a[href*="?topic="]').evaluateAll(nodes=>nodes.map(a=>new URL(a.href).search))
   assert(info.length>0&&info.every(t=>(new URLSearchParams(t).get('org')||'all')===k))
   const names=await list.locator('.card h3').allTextContents()
   return names
  }
 }
 try{
  for(const k of ['hftp','infragard']){await open(k);await check(k,'direct')}
  const browse=list.getByRole('button',{name:'Browse all organizations'})
  await press((await browse.count())?browse:nav.locator('[data-org="all"]'))
  const all=await check('all','browse')
  const go=async k=>{const a=nav.locator('[data-org="'+k+'"]');await a.focus()
   if(!phone){await p.keyboard.press('Tab');await a.focus();assert(await a.evaluate(x=>getComputedStyle(x).outlineStyle!=='none'))}
   await press(a);return check(k,'switch')}
  const salus=await go('salus')
  assert(salus.every(t=>all.includes(t)))
  await go('hftp')
  await go('infragard')
  await p.goBack({waitUntil:'domcontentloaded',timeout:35000})
  await check('hftp','history')
  assert.deepEqual(await go('all'),all)
  assert.equal(r.clear,2)
  r.ok=true
 }catch(e){r.error=e.message.split('\n')[0].slice(0,115)+' '+(e.stack.match(/\.cjs:(\d+):/)?.[1]||'')}
 finally{await ctx.close();if(out)fs.appendFileSync(out,JSON.stringify(r)+'\n')}
 console.log(w,r.ok||r.error,r.visits.length,r.clear,r.state)
 return r
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{
 const sizes=options.filter(t=>/^\d+$/.test(t)).map(Number)
 if(!sizes.length)sizes.push(1366,390,768,320)
 for(let i=0;i<sizes.length;i+=2){
  const results=await Promise.all(sizes.slice(i,i+2).map(w=>exercise(b,w)))
  if(results.some(r=>!r.ok)){process.exitCode=1;break}
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,100));process.exitCode=1})
