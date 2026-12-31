// Run against the exact Wix scripts with the network blocked. Do not open a board or submit data.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium}=require('playwright'),{createHash}=require('node:crypto')
const source=file=>fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\r/g,'').trim()
const digest=text=>createHash('sha256').update(text).digest('hex')
const index=source('discovery-library-topic-index-r18.html')
const org=source('discovery-organization-links-r4.html')
const before=source('../20261230/discovery-library-topic-index-r17.html')
const files=source('../20261230/existing-wix-file-controls-on-topic-cards-r3.html')
assert.equal(digest(before),'88e3c8c2b828d163462c93f888e89d490f4b373816a0b2c684042f090fb52537')
assert.equal(digest(files),'9d6919cb65c4daccd968d8637b2f6f156c3351f69106edd5b438535e6bc8bee3')
for(const str of [index,org,files]){
 assert(Buffer.byteLength(str,'utf8')<=15000)
 new (require('node:vm').Script)(str.slice(8,-9))
}
assert.equal(index.split('function sync()')[0],before.split('function sync()')[0])
assert.equal(index.split("host=document.createElement('div')")[1].split('intro.append(host)')[0],
 before.split("host=document.createElement('div')")[1].split('intro.append(host)')[0])
const url='https://www.salus.solutions/discoverylibrary-old'
async function check(b,width){
 const p=await b.newPage({viewport:{width,height:840},serviceWorkers:'block',reducedMotion:'reduce'})
 const external=[],errors=[]
 p.setDefaultTimeout(5000)
 p.on('pageerror',e=>errors.push(e.message))
 await p.route('**/*',r=>{
  if(r.request().isNavigationRequest()&&r.request().url()===url)
   return r.fulfill({contentType:'text/html',body:'<!doctype html><style>body{margin:0}</style><button id=leave>Other control</button><main id=xwa8g><div id=comp-mtj6nmgz></div><div id=comp-lf1h0mjc></div></main>'})
  external.push(r.request().method())
  return r.abort()
 })
 await p.goto(url)
 for(const s of [org,index,files])await p.addScriptTag({content:s.slice(8,-9)})
 const box=p.locator('#salus-discovery'),input=box.locator('input[type=search]'),format=box.locator('[aria-label="Filter by format"]')
 const frame=()=>p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))))
 const act=()=>box.evaluate(e=>[e.shadowRoot.activeElement?.localName||'',document.activeElement?.id||''])
 const detach=async()=>{
  await p.evaluate(()=>document.getElementById('comp-mtj6nmgz').remove())
  await frame()
  assert.equal(await box.count(),0)
 }
 const mount=async()=>{
  await p.evaluate(()=>{
   const intro=document.createElement('div')
   intro.id='comp-mtj6nmgz'
   document.querySelector('#xwa8g').prepend(intro)
  })
  await frame()
  assert.equal(await box.count(),1)
 }
 async function page(orgName){
  const address=url+(orgName==='all'?'':'?org='+orgName)+'#salus-discovery'
  await p.evaluate(address=>{history.pushState(null,'',address);dispatchEvent(new PopStateEvent('popstate'))},address)
  await frame()
  await box.locator('[data-org="'+orgName+'"][aria-current=page]').waitFor()
  assert.equal(await box.locator('.orgNav29 [aria-current]').count(),1)
  assert.equal(await input.inputValue(),'')
  assert.equal(await format.inputValue(),'All formats')
  return address
 }
 let cases=0
 for(const orgName of ['hftp','infragard','salus','all']){
  const address=await page(orgName),partner=['hftp','infragard'].includes(orgName)
  await input.fill('protection')
  await format.selectOption({label:'PDF'})
  await input.focus()
  const count=await box.locator('.index .card').count()
  assert.equal(count===0,partner)
  await detach()
  await mount()
  assert.equal(await input.inputValue(),'protection')
  assert.equal(await format.inputValue(),'PDF')
  assert.deepEqual(await act(),['input','salus-discovery'])
  assert.equal(await box.locator('.index .card').count(),count)
  if(partner){
   assert.equal(await p.locator('#comp-lf1h0mjc').isVisible(),false)
   assert.equal(await box.locator('.index a[href$=".pdf" i]').count(),0)
  }
  await p.keyboard.press('End')
  await p.keyboard.type(' test')
  assert.equal(await input.inputValue(),'protection test')
  await box.getByRole('button',{name:'Clear filters'}).click()
  await frame()
  await detach()
  await mount()
  assert.equal(await input.inputValue(),'')
  assert.equal(await format.inputValue(),'All formats')
  assert.equal(await box.locator('.orgNav29 [aria-current]').getAttribute('data-org'),orgName)
  await format.focus()
  await detach()
  await mount()
  assert.deepEqual(await act(),['select','salus-discovery'])
  await input.fill('not a real topic')
  await detach()
  await p.locator('#leave').focus()
  await mount()
  assert.deepEqual(await act(),['','leave'])
  await input.focus()
  await detach()
  await p.evaluate(()=>{const d=document.createElement('div');d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.textContent='Test dialog';document.body.append(d)})
  await mount()
  assert.equal((await act())[0],'')
  await p.locator('[role=dialog]').evaluate(d=>d.remove())
  assert.equal(p.url(),address)
  assert.equal(await p.evaluate(()=>sessionStorage.length+localStorage.length),0)
  cases++
 }
 await p.evaluate(()=>{history.pushState(null,'','?view=full');dispatchEvent(new PopStateEvent('popstate'))})
 await frame()
 assert.equal(await box.count(),0)
 assert.equal(await p.evaluate(()=>!!document.querySelector('#comp-lf1h0mjc')),true)
 assert.deepEqual(errors,[])
 assert.deepEqual(external,[])
 console.log(width,cases,'organization views, inputs, continued typing, keyboard, external focus, dialog and isolation passed')
 await p.close()
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{for(const w of [320,390,768,1366])await check(b,w)}finally{await b.close()}
})().catch(e=>{console.error(e.message,e.stack?.split('\n').filter(l=>/\.cjs:/.test(l)).slice(-2));process.exitCode=1})
