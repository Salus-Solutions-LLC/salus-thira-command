// The public catalog is unchanged. Check organization and topic links without opening a PDF, video, form, or board.
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const raw=f=>fs.readFileSync(__dirname+'/'+f,'utf8').replace(/\r/g,'').trim()
const prior=raw('discovery-library-topic-index-r18.html'),next=raw('discovery-library-topic-index-r19.html')
const before=raw('discovery-organization-links-r4.html'),after=raw('discovery-organization-links-r5.html')
const base='https://www.salus.solutions/discoverylibrary-old'
const out=process.env.SALUS_CHECK_OUT,preview=process.argv.includes('--preview')
assert(/^[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const cases=[
 ['infragard','terminal-evacuation',390],['hftp','terminal-evacuation',1366],
 ['hftp','insider-threats',390],['infragard','insider-threats',1366],
 ['salus','terminal-evacuation',390],['all','insider-threats',1366]
]
async function inspect(b,[org,topic,w]){
 const addr=base+'?topic='+topic+(org==='all'?'':'&org='+org)+'#salus-discovery'
 const phone=w<500,viewport={width:w,height:850},ctx=await b.newContext({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 const p=await ctx.newPage(),r={org,topic,w,preview,at:new Date().toISOString()}
 try{
  p.setDefaultTimeout(13000)
  if(preview)await p.route(base+'*',async route=>{
   if(route.request().method()!=='GET'||!route.request().isNavigationRequest())return route.continue()
   const response=await route.fetch({maxRedirects:0}),html=(await response.text()).replace(/\r/g,'')
   return route.fulfill({response,body:html.replace(prior,()=>next).replace(before,()=>after)})
  })
  const res=await p.goto(addr,{waitUntil:'load',timeout:46000})
  assert.equal(r.status=res.status(),200)
  const html=(await res.text()).replace(/\r/g,'')
  for(const current of [next,after])assert.equal(html.split(current).length,2)
  const box=p.locator('#salus-discovery')
  await box.waitFor()
  await p.waitForTimeout(3500)
  assert.equal(p.url(),addr)
  const partner=['hftp','infragard'].includes(org)
  r.overflow=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
  assert(r.overflow<=1)
  r.docs=await box.locator('.doc').count()
  assert.equal(await p.locator('#comp-lf1h0mjc').isVisible(),false)
  if(partner){
   assert.equal(await box.locator('article,.spread,.related,.doc').count(),0)
   assert.equal(await box.locator('.orgNav29 [aria-current]').getAttribute('data-org'),org)
   assert.equal(await box.getByText('That topic is unavailable in this view.',{exact:false}).count(),1)
   assert.equal(await box.getByRole('button',{name:'Browse all organizations'}).count(),1)
   assert.equal(await box.locator('.tools [role=status]').innerText(),'Topics')
  }else{
   assert(r.docs>0)
   assert.equal(await box.locator('.library>.bar>a').first().evaluate(a=>a.href),base+(org==='salus'?'?org=salus':'')+'#salus-discovery')
   assert.equal(await box.locator('article h2').count(),1)
   assert.equal(await box.getByRole('link',{name:'Open this discussion'}).count(),1)
  }
  assert.equal(await box.getByRole('link',{name:'Request access to all topics'}).count(),1)
  r.ok=true
 }catch(e){r.error=e.message.split('\n')[0].slice(0,100);r.line=e.stack?.match(/\.cjs:(\d+)/)?.[1];process.exitCode=1}
 finally{await ctx.close();fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(r.org,r.topic,w,r.status,r.docs,r.ok||r.error,r.line||'')}
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{for(const c of cases){await inspect(b,c);if(process.exitCode)break}}finally{await b.close()}
})()
