// Run with Playwright, axe-core and a fresh signed-out Chromium browser.
// The preview substitutes the exact prior embed locally. Live checks are read-only.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const site='https://www.salus.solutions'
const read=(a,alt)=>fs.readFileSync(path.resolve(__dirname,fs.existsSync(path.resolve(__dirname,a))?a:alt||a),'utf8').replace(/\r/g,'').trim()
const current=read('readable-wix-controls-r5.html','readable-wix-controls-r5a.html')
const next=read('readable-wix-controls-r6.html')
const sha=t=>require('node:crypto').createHash('sha256').update(t).digest('hex')
assert.equal(sha(current),'3370fa859734e1e473ffa0588cd498c61744a2b45ee32cf2ad10d8053e0f34f2')
assert.equal(sha(next),'5d34f35dcd87342c908dfa0a36b277e9765c3f84cca55e9cf16936631b0412a4')
assert(Buffer.byteLength(next)<15000)
assert.equal(next.replace(/const tags=\{'\/cart-page'.*?\n\}\n/s,''),current.split('\n').map(v=>v.trim()).join('\n'))
const cases={'/cart-page':['Shopping cart','Cart contents'],'/challenge-thanks':['Program enrollment'],'/thank-you-page-1':['Order details']}
const script=read('local-browser-checks/axe.min.js',fs.existsSync(path.join(__dirname,'local-browser-checks/axe.min.js'))?undefined:require.resolve('axe-core/axe.min.js'))
const dest=process.env.SALUS_CHECK_OUT
if(dest)assert(/^[a-z0-9-]+\.ndjson$/.test(dest)&&!fs.existsSync(dest))
const choose=process.env.SALUS_CHECK_CASES?JSON.parse(process.env.SALUS_CHECK_CASES):null
const preview=process.argv.includes('--preview')
const test=async(b,u,w)=>{
 const ctx=await b.newContext({...(w===390?devices['iPhone 13']:{}),deviceScaleFactor:1,viewport:{width:w,height:872},screen:{width:w,height:872},serviceWorkers:'block',reducedMotion:'reduce'})
 const r={u,w,at:new Date().toISOString(),preview,sha:sha(next)}
 const p=await ctx.newPage()
 p.setDefaultTimeout(9200)
 try{
 if(preview)await p.route(site+u,async h=>{
 const resp=await h.fetch({maxRedirects:0}),s=(await resp.text()).replace(/\r/g,'')
 return h.fulfill({response:resp,body:s.split(current).length===2?s.replace(current,()=>next):s})
 })
 const response=await p.goto(site+u,{waitUntil:'domcontentloaded',timeout:37000})
 r.status=response.status();assert.equal(r.status,200)
 const text=(await response.text()).replace(/\r/g,'')
 assert.equal(text.split(next).length,2,'Earlier revision')
 await p.waitForFunction(()=>document.querySelector('main#PAGES_CONTAINER main[aria-label]'))
 // Wix replaces the initial order component while resolving the signed-out view.
 await p.waitForLoadState('load')
 await p.waitForTimeout(4200)
 await p.waitForFunction(names=>{
 const sub=[...document.querySelectorAll('main#PAGES_CONTAINER main')]
 return sub.length===names.length&&sub.every((x,i)=>x.offsetHeight>0&&x.getAttribute('aria-label')===names[i])
 },cases[u])
 await p.waitForTimeout(700)
 const app=p.locator('main#PAGES_CONTAINER')
 const marks=app.locator('main')
 const expected=cases[u]
 assert.equal(await marks.count(),expected.length)
 for(let i=0;i<expected.length;i++){
 const m=marks.nth(i)
 assert(await m.isVisible())
 assert.equal(await m.getAttribute('aria-label'),expected[i])
 assert.equal(await m.getAttribute('role'),null)
 assert.equal(await m.getAttribute('aria-hidden'),null)
 assert.equal(await p.getByRole('main',{name:expected[i],exact:true}).count(),1)
 }
 const snap=await app.ariaSnapshot()
 assert(expected.every(x=>snap.includes('main "'+x+'"')))
 const meta=async()=>await app.evaluate(el=>({
  actions:[...el.querySelectorAll('a,button,input,select,textarea,[role=button]')].map(e=>[e.tagName,e.getAttribute('tabindex'),e.hasAttribute('disabled'),e.getAttribute('href'),e.getAttribute('aria-disabled'),e.offsetHeight>0,e.offsetWidth>0]),
  nested:[...el.querySelectorAll('main')].map(x=>[x.tagName,x.getAttribute('data-hook'),x.getAttribute('tabindex')]),
  controls:el.querySelectorAll('a,button,input,select,textarea').length
 }))
 const before=await meta()
 assert(before.controls>0)
 await p.evaluate(script)
 const ax=async()=>p.evaluate(async()=>{const out=await axe.run({runOnly:{type:'rule',values:['landmark-unique','landmark-main-is-top-level','landmark-no-duplicate-main','aria-allowed-attr','aria-allowed-role','aria-prohibited-attr','button-name','link-name','label','heading-order','aria-valid-attr','aria-valid-attr-value','duplicate-id-aria']}});return {fail:out.violations.map(x=>x.id),pass:out.passes.map(x=>x.id)}})
 const check=await ax()
 r.open=check.fail
 assert(check.pass.includes('landmark-unique'),'Distinct regions not exposed')
 assert(r.open.every(x=>['landmark-main-is-top-level','landmark-no-duplicate-main'].includes(x)),'A different violation was detected')
 assert.deepEqual(before,await meta())
 r.controls=before.controls;r.names=expected.length
 if(preview){
  const handles=await app.locator('a,button,input,select,textarea,[role=button]').elementHandles()
  await marks.first().evaluate(e=>e.setAttribute('aria-label','Existing site label'))
  await p.evaluate(()=>window.dispatchEvent(new Event('resize')))
  await p.waitForTimeout(340)
  assert.equal(await marks.first().getAttribute('aria-label'),'Existing site label')
  await marks.first().evaluate(e=>e.removeAttribute('aria-label'))
  await p.evaluate(()=>window.dispatchEvent(new Event('resize')))
  await p.waitForTimeout(380)
  assert.equal(await marks.first().getAttribute('aria-label'),expected[0])
  assert.deepEqual(before,await meta())
  for(const h of handles)assert(await h.evaluate(e=>e.isConnected))
 }
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 r.ok=true
 }catch(e){r.err=e.message.split('\n')[0].slice(0,95)+' '+(e.stack.match(/\.cjs:(\d+):/)?.[1]||'');console.log([u,w,r.err,r.open])}
 finally{if(dest)fs.appendFileSync(dest,JSON.stringify(r)+'\n');await ctx.close()}
 return r
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 let bad=0
 try{
 for(const u in cases)for(const w of [390,1366]){
 if(choose&&!choose.includes(u+'@'+w))continue
 const r=await test(b,u,w)
 if(!r.ok)bad++
 if([429,503].includes(r.status))throw Error('Service unavailable')
 }
 }finally{await b.close()}
 console.log('Failed checks',bad);if(bad)process.exitCode=1
})().catch(e=>{console.log(e.name,e.message.slice(0,125));process.exitCode=1})