const fs=require('node:fs'),{chromium,devices}=require('playwright'),assert=require('node:assert/strict')
const adverse=process.argv.includes('--adverse')||process.env.SALUS_ADVERSE==='1'
const routes=['crisis-communications','incident-response','business-continuity']
const preview=process.argv[2]==='preview'
const path=require('node:path')
const source=name=>fs.readFileSync(path.join(__dirname,name),'utf8').replace(/\r/g,'').trim()
const original=source('service-disclosures-r2.html'),current=source('service-disclosures-r2.html')
const base='https://www.salus.solutions/services/'
const results=[]
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
 let done=false
 try{
 async function check(width){
 const phone=width<600,box={width,height:900}
 for(let i=0;i<(adverse?2:routes.length)&&!done;i++){
  const key=routes[i],url=base+key,row={width,key},p=await b.newPage({...(phone?devices['iPhone 13']:{}),viewport:box,screen:box,deviceScaleFactor:1,serviceWorkers:'block'})
  try{
  p.setDefaultTimeout(11000)
  let matched=false
  if(preview)await p.route(url,async route=>{
   const res=await route.fetch({maxRedirects:0})
   let html=(await res.text()).replace(/\r/g,'')
   const old=source('service-heading-r9.html'),newHeading=source('service-heading-r10b.html')
   if(html.split(old).length!==2){await route.fulfill({response:res});return}
   html=html.replace(old,()=>newHeading)
   matched=html.split(original).length===2
   if(!matched){await route.fulfill({response:res});return}
   await route.fulfill({response:res,body:html.replace(original,()=>current)})
  })
  const start=Date.now(),r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:30000})
  if(r.status()!==200){done=true;throw Error('HTTP '+r.status())}
  if(preview)assert.ok(matched,'preview source')
  else assert.ok((await r.text()).replace(/\r/g,'').includes(source('service-heading-r10b.html')),'live source')
  const proof=p.locator('#ssRoute .ssProof')
  const example=proof.locator('summary',{hasText:'Fictional exercise'}).first()
  const test=proof.locator('summary',{hasText:'How to test your plan'}).first()
  const first=i===1?(adverse?proof.locator('summary',{hasText:'Watch the exercise and compare the plan'}).first():test):example
  await first.waitFor({state:'visible'})
  row.visibleMs=Date.now()-start
  const opened=el=>el.evaluate(t=>t.parentElement.open)
  row.initial=[await opened(example),await opened(test)]
  assert.deepEqual(row.initial,[false,false])
  if(phone)await first.tap();else await first.click()
  row.tapMs=Date.now()-start
  row.immediate=await opened(first)
  if(adverse&&i===0){if(phone)await first.tap();else await first.click();assert.equal(await opened(first),false)}
  await p.waitForTimeout(6100)
  row.final=await opened(first)
  row.sections=await proof.locator(':scope > details > summary').count()
  row.overflow=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1)
  row.seo=await p.evaluate(()=>[document.querySelector('link[rel=canonical]')?.href===location.href,document.title===document.querySelector('meta[property="og:title"]')?.content,!!document.querySelector('meta[name=description]')?.content])
  const ax=await p.context().newCDPSession(p)
  for(let i=0;i<6;i++){
  row.headings=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role?.value==='heading'&&n.properties?.some(pr=>pr.name==='level'&&pr.value?.value===1)).length
  if(row.headings)break
  await p.waitForTimeout(1100)
  }
  await ax.detach()
  if(row.final){await first.focus();await first.press('Enter');await p.waitForTimeout(350)}
  row.closed=!(await opened(first))
  await first.press('Enter');await p.waitForTimeout(450)
  row.reopen=await opened(first)
  row.focus=await first.evaluate(e=>e.matches(':focus'))
  row.ok=!!(row.immediate&&row.final===(!adverse||i===1)&&row.closed&&row.reopen&&row.focus&&row.sections===3&&!row.overflow&&row.headings===1&&row.seo.every(Boolean))
  }catch(e){row.ok=false;row.error=e.message.slice(0,140)}
  finally{results.push(row);console.log(key,width,row.ok,row.immediate,row.final,row.sections,row.focus,row.headings,row.error||'');await p.close()}
  await new Promise(r=>setTimeout(r,1700))
 }}
 await Promise.all([check(390),check(1366)])
 }finally{await b.close()}
 if(process.env.SALUS_QA_DIR)fs.writeFileSync(process.env.SALUS_QA_DIR+'.json',JSON.stringify({at:new Date().toISOString(),preview,results}),{flag:'wx'})
 if(results.length!==(adverse?4:6)||results.some(t=>!t.ok))process.exitCode=1
})().catch(e=>{console.error(e.message);process.exitCode=1})
