const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict'),z=require('node:zlib')
process.chdir(__dirname)
const wix='https://www.salus.solutions'
const read=n=>fs.readFileSync(n,'utf8').trim().replace(/\r/g,'')
const prior=read('industry-exercise-r2c.html'),code=read('industry-links-r3.html')
const preview=process.argv.includes('--preview')
const scenarios=JSON.parse(z.gunzipSync(Buffer.from(code.match(/atob\('([^']+)'\)/)[1],'base64')))[0]
const all=scenarios.flatMap((q,i)=>[i+':320',i+':390',i+':1366'])
const requested=process.argv.slice(2).filter(k=>!k.startsWith('--'))
const jobs=requested.length?requested:[...all]
const out=[]
let stop=false
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
 async function one(job){
  assert.ok(all.includes(job))
  const [i,w]=job.split(':').map(Number),q=scenarios[i],box={width:w,height:910}
  const c=await b.newContext({...(w<600?devices['iPhone 13']:{}),screen:box,viewport:box,deviceScaleFactor:1,serviceWorkers:'block'})
  const p=await c.newPage(),row={job,at:new Date().toISOString(),slug:q[0],dest:q[17],steps:[]}
  p.setDefaultTimeout(13500)
  c.on('response',r=>{if(r.request().isNavigationRequest()&&r.status()===429)stop=true})
  async function labels(t){
   const client=await t.context().newCDPSession(t)
   try{return (await client.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role?.value==='heading'&&n.properties?.some(x=>x.name==='level'&&x.value?.value===1)).map(x=>x.name.value.trim())}finally{await client.detach()}
  }
  try{
   if(preview)await c.route(wix+'/services/'+q[17],async route=>{
    const res=await route.fetch({maxRedirects:0}),html=(await res.text()).replace(/\r/g,'')
    const old=read('service-heading-r9.html'),replacement=read('service-heading-r10b.html')
    if(html.split(old).length!==2)return route.fulfill({response:res})
    await route.fulfill({response:res,body:html.replace(old,()=>replacement)})
   })
   if(preview)await p.route(wix+'/'+q[0],async route=>{
    const res=await route.fetch({maxRedirects:0}),html=(await res.text()).replace(/\r/g,'')
    if(html.split(prior).length!==2)return route.fulfill({response:res})
    await route.fulfill({response:res,body:html.replace(prior,()=>code)})
   })
   row.preview=preview
   const r=await p.goto(wix+'/'+q[0],{waitUntil:'domcontentloaded',timeout:45000})
   assert.equal(r.status(),200)
   assert.ok((await r.text()).replace(/\r/g,'').includes(code),'old exercise')
   const host=p.locator('[data-industry]:visible').first()
   const open=host.locator('.start button')
   await open.press('Enter')
   const select=host.locator('select')
   assert.equal(await select.evaluate(e=>e.selectedOptions[0].textContent),q[1])
   const buttons=host.locator('.roles button')
   await buttons.nth(2).press('Enter')
   await host.locator('.reveal').press('Enter')
   await p.waitForTimeout(5600)
   assert.equal(await host.locator('.prompt').innerText(),q[14])
   const go=host.locator('.verdict a:visible').first(),target=wix+'/services/'+q[17]
   if(i===0){await go.scrollIntoViewIfNeeded();await p.screenshot({path:process.env.SALUS_CHECK_OUT+'-industry-'+w+'.png'})}
   row.action=(await go.innerText()).replace(/\s+/g,' ')
   row.box=await go.evaluate(e=>{const b=e.getBoundingClientRect();return [b.left,b.right,b.height,document.documentElement.scrollWidth]})
   assert.ok(row.box[0]>=0&&row.box[1]<=w+1&&row.box[2]>=30&&row.box[3]<=w+1,'Action bounds')
   assert.equal(await go.evaluate(a=>a.href),target)
   row.steps.push('CFO and service')
   const blank=await go.evaluate(a=>a.target==='_blank')
   let t
   if(blank)[t]=await Promise.all([c.waitForEvent('page'),go.press('Enter')])
   else{await go.press('Enter');t=p}
   await t.waitForURL(target,{waitUntil:'domcontentloaded',timeout:35000})
   row.steps.push('service')
   const contact=t.locator('#ssRoute a[href="/contact"]:visible').first()
   await contact.waitFor({state:'visible'})
   await t.waitForTimeout(4700)
   row.h1=await labels(t)
   row.page=await t.evaluate(()=>({url:location.href,canonical:document.querySelector('link[rel=canonical]')?.href,title:document.title,social:document.querySelector('meta[property="og:title"]')?.content,description:document.querySelector('meta[name="description"]')?.content?.length,overflow:document.documentElement.scrollWidth>innerWidth+1}))
   assert.equal(row.page.canonical,target)
   assert.equal(row.page.title,row.page.social)
   assert.ok(row.page.description&&!row.page.overflow)
   assert.ok(row.h1.length===1&&row.h1[0])
   assert.equal(row.action,row.h1[0]+' \u2192')
   if(i===0)await t.screenshot({path:process.env.SALUS_CHECK_OUT+'-service-'+w+'.png'})
   row.secondary=await t.locator('main #comp-leklbrqr h1').allTextContents()
   if(row.secondary.length)assert.deepEqual(row.secondary,['Service details'])
   row.contact=await contact.innerText()
   assert.equal(await contact.evaluate(e=>e.href),wix+'/contact')
   row.steps.push('contact link')
   if(i===0){
    await contact.press('Enter')
    await t.waitForURL(wix+'/contact',{waitUntil:'domcontentloaded'})
    await t.locator('#ssRoute .actions a[href="tel:+18884966668"]').first().waitFor({state:'visible'})
    row.steps.push('contact page')
   }
   row.pass=true
  }catch(e){row.pass=false;row.error=e.message.slice(0,210)}
  finally{out.push(row);console.log(job,row.pass,row.steps.length,row.error||'');await c.close()}
 }
 async function worker(){while(!stop&&jobs.length){await one(jobs.shift());await new Promise(res=>setTimeout(res,1700))}}
 try{await Promise.all([worker(),worker()])}finally{await b.close();fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify(out,null,2),{flag:'wx'})}
 if(stop||out.some(x=>!x.pass))process.exitCode=1
})().catch(e=>{console.log(e.message);process.exitCode=1})
