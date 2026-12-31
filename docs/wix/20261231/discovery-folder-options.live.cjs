// Check the published folder pages signed out. Only open the menu and dismiss it.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const base='https://www.salus.solutions/discoverylibrary-old'
const args=process.argv.slice(2),live=args.includes('--live')
const read=n=>fs.readFileSync(path.resolve(__dirname,n),'utf8').trim().replace(/\r/g,'')
const previous=read(fs.existsSync(path.resolve(__dirname,'existing-wix-file-controls-on-topic-cards-r3.html'))?'existing-wix-file-controls-on-topic-cards-r3.html':'../20261230/existing-wix-file-controls-on-topic-cards-r3.html')
const current=read('existing-wix-file-controls-on-topic-cards-r4.html')
const routes=[...previous.matchAll(/'([a-f0-9-]{36})'/g)].map(m=>base+'/'+m[1])
assert.equal(new Set(routes).size,3)
assert.deepEqual([...current.matchAll(/'([a-f0-9-]{36})'/g)].map(m=>base+'/'+m[1]),routes)
const output=process.env.SALUS_CHECK_OUT
assert(output&&!fs.existsSync(output))
let jobs=routes.flatMap((url,i)=>[390,1366,320,412].map(w=>({url,i,w})))
if(args.includes('--quick'))jobs=jobs.filter(j=>j.w===390&&j.i===0)
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath(),args:['--mute-audio']})
 async function work(){
 while(jobs.length){
 const {url,i,w}=jobs.shift()
 const p=await b.newPage({...(w===412?devices['Pixel 7']:w<600?devices['iPhone 13']:{}),viewport:{width:w,height:860},screen:{width:w,height:860},deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 p.setDefaultTimeout(9500)
 const row={i,w,live}
 try{
 if(!live)await p.route(url,async route=>{
  const r=await route.fetch()
  const html=(await r.text()).replace(/\r/g,'')
  row.before=html.split(previous).length-1
  if(row.before!==1)return route.fulfill({response:r})
  await route.fulfill({response:r,body:html.replace(previous,()=>current)})
 })
 const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:38000})
 row.status=r.status();if([429,503].includes(row.status))jobs.length=0
 assert.equal(r.status(),200)
 if(live)assert((await r.text()).replace(/\r/g,'').includes(current))
 else assert.equal(row.before,1)
 await p.locator('[data-hook="tpa-components-provider"] button').first().waitFor({state:'attached'})
 await p.waitForTimeout(3250)
 const menu=p.getByRole('button',{name:'File options',exact:true})
 row.labels=await menu.count()
 row.unnamed=await p.getByRole('button',{name:'',exact:true}).count()
 row.width=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
 assert.equal(row.unnamed,0)
 assert(row.width<=1)
 row.dialogs=await p.getByRole('menu').count()
 assert.equal(row.dialogs,0)
 if(w<600){
  assert.equal(row.labels,1)
  assert.equal(await menu.getAttribute('aria-haspopup'),'menu')
  row.icon=await menu.evaluate(b=>!!b.querySelector('svg path')&&!!b.closest('[data-hook="tpa-components-provider"]')&&b.type==='button'&&!b.closest('form'))
  assert(row.icon)
  if(w===412)await menu.tap()
  else await menu.press('Enter')
  const open=p.getByRole('menu')
  await open.waitFor({state:'visible'})
  // The container becomes visible before Wix finishes adding its actions.
  const options=open.getByRole('menuitem')
  await options.nth(3).waitFor({state:'visible'})
  row.options=await options.count()
  assert.equal(row.options,4)
  await p.keyboard.press('Escape')
  await open.waitFor({state:'hidden'})
  assert.equal(await menu.count(),1)
 }else assert.equal(row.labels,0)
 assert.equal(p.url(),url)
 assert.equal(p.context().pages().length,1)
 row.pass=true
 }catch(e){row.error=e.name;row.line=(e.stack||'').match(/\.cjs:(\d+):/)?.[1];row.pass=false;process.exitCode=1}
 finally{row.at=new Date().toISOString();fs.appendFileSync(output,JSON.stringify(row)+'\n');await p.close()}
 }}
 try{await Promise.all([work(),work()])}finally{await b.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1})
