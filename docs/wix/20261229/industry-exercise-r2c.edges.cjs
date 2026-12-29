const {chromium,devices}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict')
process.chdir(__dirname)
const pages=['industries','healthcare-ems','aviation-transportation-logistics','government-public-saftey','critical-infrastructure-energy','education-community','hospitality-events']
const preview=process.argv.includes('--preview'),cases=process.argv.slice(2).filter(x=>!x.startsWith('--'))
const file=n=>fs.readFileSync(n,'utf8').trim().replace(/\r/g,'')
const prior=file('../20261228/industry-exercises.html'),current=file('industry-exercise-r2c.html')
const jobs=cases.length?cases:pages.flatMap(k=>[k+':390',k+':1366'])
let out=[],halt=false
;(async()=>{
const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
async function one(job){
 const [key,v]=job.split(':'),width=+v,phone=width===390,box={width,height:920}
 assert.ok(pages.includes(key)&&[390,1366].includes(width))
 const p=await b.newPage({...(phone?devices['iPhone 13']:{}),viewport:box,screen:box,deviceScaleFactor:1,serviceWorkers:'block'})
 let r={job,at:new Date().toISOString()},start=Date.now()
 try{
 p.setDefaultTimeout(8500)
 const url='https://www.salus.solutions/'+key
 if(preview)await p.route(url,async route=>{
  const res=await route.fetch({maxRedirects:0})
  const text=(await res.text()).replace(/\r/g,'')
  if(text.split(prior).length!==2)return route.fulfill({response:res})
  await route.fulfill({response:res,body:text.replace(prior,()=>current)})
 })
 const response=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000})
 if(response.status()===429)halt=true
 assert.equal(response.status(),200)
 assert.equal(response.url(),url)
 r.preview=preview
 assert.equal((await response.text()).replace(/\r/g,'').split(current).length,2,'Check exercise version')
 const host=p.locator('[data-industry]:visible').first(),open=host.locator('.start button'),pick=host.locator('select')
 const action=async e=>phone?e.tap():e.click()
 await host.waitFor({state:'visible'})
 const openButton=await open.isVisible()
 r.opener=openButton
 if(openButton)await action(open)
 r.ms=Date.now()-start
 await pick.waitFor({state:'visible'})
 const label=async()=>pick.evaluate(e=>e.selectedOptions[0].textContent)
 r.initial=await label()
 if(key==='industries')await pick.selectOption({index:2})
 r.chosen=await label()
 const role=host.locator('.roles button').filter({hasText:'Risk Manager'}).first()
 await action(role)
 const prompt=host.locator('.prompt')
 const closing=key==='healthcare-ems'
 const moved=key==='government-public-saftey'
 const compare=host.locator('.reveal')
 if(closing)await action(host.locator('.close'))
 else if(moved){
  await role.press('Tab')
  await p.keyboard.press('Tab')
  await p.keyboard.press('Tab')
  await p.keyboard.press('Tab')
  await compare.press('Enter')
  await compare.waitFor({state:'visible'})
 }else await action(compare)
 await p.waitForTimeout(5800)
 if(closing){
  assert.ok(await open.isVisible()&&!await pick.isVisible(),'intentional close lost')
  await open.press('Enter')
  assert.ok(await pick.isVisible())
 }else{
  assert.ok(await host.locator('.verdict a').isVisible(),'comparison closed')
  if(moved)assert.ok(await compare.evaluate(e=>e.matches(':focus')),'moved focus lost')
  await host.locator('.again').press('Enter')
  assert.ok(await host.locator('.verdict').isHidden())
 }
 assert.equal(await label(),r.chosen)
 assert.equal(await role.getAttribute('aria-pressed'),'true')
 const roles=host.locator('.roles button'),texts=[]
 for(let i=0;i<5;i++){
  await roles.nth(i).press('Enter');texts.push(await prompt.innerText())
  assert.equal(await roles.nth(i).getAttribute('aria-pressed'),'true')
 }
 assert.equal(new Set(texts).size,5)
 r.ok=true
 }catch(e){r.error=e.message.slice(0,155);r.ok=false}
 finally{out.push(r);await p.close();console.log(job,r.ok,r.h1,r.error||'')}
}
try{async function worker(){while(jobs.length&&!halt){await one(jobs.shift());await new Promise(resolve=>setTimeout(resolve,1500))}}
await Promise.all([worker(),worker()])}finally{await b.close();fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify(out,null,2),{flag:'wx'})}
if(halt||out.some(t=>!t.ok))process.exitCode=1
})().catch(e=>{console.error(e.message);process.exitCode=1})
