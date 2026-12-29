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
 r.immediate=await prompt.innerText()
 r.hadFocus=await role.evaluate(e=>e.matches(':focus'))
 await p.waitForTimeout(5800)
 r.focus=await role.evaluate(e=>e.matches(':focus'))
 r.stayed=await pick.isVisible()&&await label()===r.chosen&&await prompt.innerText()===r.immediate&&await role.getAttribute('aria-pressed')==='true'
 const c=await p.context().newCDPSession(p)
 r.h1=(await c.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role?.value==='heading'&&n.properties?.some(pr=>pr.name==='level'&&pr.value?.value===1)).map(n=>n.name.value.trim())
 await c.detach()
 Object.assign(r,await p.evaluate(()=>({title:document.title,social:document.querySelector('meta[property="og:title"]')?.content,desc:document.querySelector('meta[name=description]')?.content?.length,canonical:document.querySelector('link[rel=canonical]')?.href,overflow:document.documentElement.scrollWidth>innerWidth+1})))
 if(!r.stayed&&await open.isVisible())await action(open)
 r.roles=await host.locator('.roles button').allTextContents()
 const compare=host.locator('button:visible').filter({hasText:/Compare the records/}).first()
 await compare.focus()
 await compare.press('Enter')
 await host.locator('.verdict a').waitFor({state:'visible'})
 r.service=await host.locator('.verdict a').getAttribute('href')
 const im=host.locator('img').first()
 await im.scrollIntoViewIfNeeded()
 await im.evaluate(e=>e.decode())
 r.alt=await im.getAttribute('alt')
 r.ok=!!((!r.hadFocus||r.focus)&&r.stayed&&r.alt&&r.h1.length===1&&r.h1[0]&&r.roles.length===5&&r.title===r.social&&r.desc&&r.canonical===url&&!r.overflow&&r.service?.startsWith('https://www.salus.solutions/services/'))
 }catch(e){r.error=e.message.slice(0,155);r.ok=false}
 finally{out.push(r);await p.close();console.log(job,r.ok,r.h1,r.error||'')}
}
try{async function worker(){while(jobs.length&&!halt){await one(jobs.shift());await new Promise(resolve=>setTimeout(resolve,1500))}}
await Promise.all([worker(),worker()])}finally{await b.close();fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify(out,null,2),{flag:'wx'})}
if(halt||out.some(t=>!t.ok))process.exitCode=1
})().catch(e=>{console.error(e.message);process.exitCode=1})
