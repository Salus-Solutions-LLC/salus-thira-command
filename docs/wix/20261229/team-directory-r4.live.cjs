const assert=require('node:assert/strict'),fs=require('node:fs'),{chromium,devices}=require('playwright')
const mode=process.argv[2],file=process.env.SALUS_CHECK_OUT,base='https://www.salus.solutions',url=base+'/team'
assert(['preview','live'].includes(mode)&&file&&!fs.existsSync(file))
const src=v=>fs.readFileSync(__dirname+(v===3?'/published/':'/')+'team-directory-r'+v+'.html','utf8').replace(/\r/g,'').trim()
const old=src(3),next=src(4)
assert.equal(next.replace('// Use the displayed name, role, expertise and action as the accessible link name.\n  card.href=href',"card.href=href;card.setAttribute('aria-label','View biography for '+name+', '+title)"),old)
const jobs=[['desktop',1366],['iPhone 13',390],['Pixel 7',412],['iPhone 13',320],['desktop',768]]
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
async function run(){while(jobs.length){
 const [profile,w]=jobs.shift(),j={w,profile},p=await b.newPage({...(devices[profile]||{}),viewport:{width:w,height:880},screen:{width:w,height:880},deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
 try{
 if(mode==='preview')await p.route(url,async route=>{
 const res=await route.fetch({maxRedirects:0}),body=(await res.text()).replace(/\r/g,'')
 if(body.split(old).length!==2){j.drift=true;return route.fulfill({response:res})}
 await route.fulfill({response:res,body:body.replace(old,()=>next)})
 })
 const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000});const raw=(await res.text()).replace(/\r/g,'')
 j.prior=raw.includes(old);j.age=await res.headerValue('age');assert.equal(res.status(),200);assert.equal(raw.split(next).length,2,'Expected corrected Team layout')
 const cards=p.locator('#salusPeople a.card')
 await cards.nth(18).waitFor({state:'visible',timeout:22000})
 await p.evaluate(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=690){window.scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,80))}window.scrollTo({top:0,behavior:'instant'})})
 await p.waitForTimeout(3000);await cards.nth(18).waitFor({state:'visible',timeout:15000})
 const entries=await cards.evaluateAll(ns=>ns.map(a=>({path:new URL(a.href).pathname,local:a.origin===location.origin,native:!a.hasAttribute('aria-label')&&!a.hasAttribute('aria-labelledby'),hasName:!!a.querySelector('h3')?.textContent.trim(),hasRole:!!a.querySelector('.role')?.textContent.trim(),hasAction:/view biography/i.test(a.innerText),image:a.querySelector('img')?.getAttribute('alt')==='',active:a.tabIndex===0})))
 j.count=entries.length;j.unique=new Set(entries.map(n=>n.path)).size;assert.equal(j.count,19);assert.equal(j.unique,19)
 assert(entries.every(n=>n.path.startsWith('/team/')&&n.local&&n.native&&n.hasName&&n.hasRole&&n.hasAction&&n.image&&n.active))
 const acc=await cards.evaluateAll(as=>as.map(a=>(a.innerText||'').replace(/\s+/g,' ').trim()))
 const session=await p.context().newCDPSession(p)
 const names=(await session.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role?.value==='link').map(n=>n.name?.value?.replace(/\s+/g,' ').trim()).filter(Boolean)
 const clean=x=>x.normalize('NFKC').toLowerCase().replace(/\s+/g,'')
 j.matched=acc.filter(s=>names.some(n=>clean(n).includes(clean(s)))).length
 assert.equal(j.matched,19,'Expected all visible text in accessible names')
 await p.waitForTimeout(1000); for(const link of await cards.all()){await link.focus();assert(await link.evaluate(a=>a.getRootNode().activeElement===a))}
 const q=p.locator('#salusPeople input[type=search]'),reset=p.locator('#salusPeople button').filter({hasText:/^Reset$/})
 await q.fill('zzzz_no_such_specialty_zzzz');await p.waitForTimeout(250);assert.equal(await p.locator('#salusPeople a.card:visible').count(),0)
 await reset.click();await p.waitForTimeout(320);assert.equal(await p.locator('#salusPeople a.card:visible').count(),19)
 j.width=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);assert(j.width<=1)
 j.ok=true
 }catch(e){j.err=e.message.split('\n')[0].slice(0,100);process.exitCode=1}
 finally{j.at=new Date().toISOString();fs.appendFileSync(file,JSON.stringify(j)+'\n');console.log(w,j.count,j.matched,j.ok,j.err||'');await p.close()}
}}
try{await Promise.all([run(),run()])}finally{await b.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1})