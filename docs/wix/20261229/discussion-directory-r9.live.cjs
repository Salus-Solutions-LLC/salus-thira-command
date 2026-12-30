const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const base='https://www.salus.solutions',name='salus-discovery-library-discussion-styling-r'
const src=n=>fs.readFileSync(__dirname+(n===8?'/published/':'/')+name+n+'.html','utf8').replace(/\r/g,'').trim()
const old=src(8),next=src(9),mode=process.argv[2],out=process.env.SALUS_CHECK_OUT
assert(['preview','live'].includes(mode)&&out&&!fs.existsSync(out))
const jobs=['/groups','/group/discovery-library-all-topics/discussion','/group/discovery-library-all-topics/about','/group/family-caregivers/discussion','/group/family-caregivers/about','/services'].flatMap(path=>[1366,390].map(w=>({w,path})))
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
async function run(){while(jobs.length){
const j=jobs.shift(),{path,w}=j,url=base+path
const p=await b.newPage({...(w===390?devices['iPhone 13']:{}),viewport:{width:w,height:860},screen:{width:w,height:860},deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
try{
if(mode==='preview')await p.route(url,async h=>{const r=await h.fetch({maxRedirects:0}),s=(await r.text()).replace(/\r/g,'');if(s.split(old).length!==2)return h.fulfill({response:r});await h.fulfill({response:r,body:s.replace(old,()=>next)})})
const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:38000})
assert.equal(res.status(),200);assert.equal((await res.text()).replace(/\r/g,'').split(next).length,2,'Version not loaded')
await p.waitForTimeout(5000)
const app=p.locator('[data-hook="social-groups-app"]')
if(path!=='/services')await app.first().waitFor({state:'visible',timeout:12000})
Object.assign(j,await p.evaluate(()=>{
 const get=s=>[...document.querySelectorAll(s)].filter(n=>n.getClientRects().length&&n.offsetHeight)
 const headings=get('[data-hook=social-groups-app] [data-hook=title] [role=heading]')
 const rows=get('[data-hook=group-list-item-cta]')
 return {intro:get('[data-hook="social-groups-app"] h1').length,accessNotice:/private group|request access|only members|join group|ask to join/i.test(document.body.innerText),post:get('[data-hook="social-groups-app"] [contenteditable=true],[data-hook="social-groups-app"] textarea').length,level:headings.length,missing:headings.filter(e=>!e.hasAttribute('aria-level')).length,count:rows.length,separated:rows.filter(n=>n.getAttribute('role')==='group'&&n.tabIndex===-1&&n.querySelector('[data-salus-open-topic][role=button][tabindex="0"]')&&n.querySelector('button,a[href]')).length,nested:rows.filter(n=>n.getAttribute('role')==='button'&&n.querySelector('button,a[href]')).length,wide:document.documentElement.scrollWidth-innerWidth,requestPaths:get('[data-salus-request]').map(n=>n.pathname),state:get('[data-hook=restricted-state]').length}
}))
assert.equal(j.missing,0);assert.equal(j.nested,0);assert(j.wide<=1)
assert(j.requestPaths.every(p=>p==='/group/discovery-library-all-topics/about'))
if(path==='/services'){assert.equal(j.level+j.count+j.requestPaths.length,0)}
else if(path==='/groups'){
 assert(j.level>0)
 if(w===1366)assert(j.count>0&&j.separated===j.count,'Directory keyboard stops')
 if(j.separated){
 // Intercept in capture phase so a keyboard test cannot open a group or request access.
 await p.evaluate(()=>{window.testStops=[];window.addEventListener('click',e=>{e.preventDefault();e.stopImmediatePropagation();window.testStops.push(e.target.matches('[data-salus-open-topic]')?'topic':'other')},true)})
 const button=p.locator('[data-salus-open-topic]').first()
 await button.focus();await button.press('Enter');await button.press('Space')
 assert.deepEqual(await p.evaluate(()=>window.testStops),['topic','topic'])
 await p.keyboard.press('Tab')
 assert(await p.evaluate(()=>document.activeElement.matches('button,a[href]')&&!!document.activeElement.closest('[data-hook="group-list-item-cta"]')),'Access action reachable')
 }
}else if(path.endsWith('/discussion')){assert(j.state>0&&j.level>0,'Signed out access gate');assert.equal(j.post,0)}else{assert.equal(j.intro,1,'Group overview heading');assert.equal(j.post,0);assert(j.accessNotice,'Signed out access notice')}
j.ok=true
}catch(e){j.err=e.message.split('\n')[0].slice(0,82);process.exitCode=1}
finally{j.at=new Date().toISOString();fs.appendFileSync(out,JSON.stringify(j)+'\n');console.log(path,w,j.count,j.missing,j.nested,j.ok||j.err);await p.close()}
}}
try{await Promise.all([run(),run(),run()])}finally{await b.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1})