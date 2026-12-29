// Optional public smoke test. Requires Playwright with Chromium. No sign-in or form submissions.
const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const html=fs.readFileSync(require('node:path').join(__dirname,'visitor-clarity.html'),'utf8').trim().replace(/\r/g,''),code=html.slice(8,-9)
const jobs=['root','services','protection-advisor','level-1a-assessment','contact','services/crisis-communications'].flatMap(x=>[x+':1366',x+':390'])
;(async()=>{const b=await chromium.launch()
try{
for(let job of jobs){
const [k,size]=job.split(':'),w=Number(size)
let p=await b.newPage({...(w<550?devices['iPhone 13']:{}),viewport:{width:w,height:915},screen:{width:w,height:915},deviceScaleFactor:1,serviceWorkers:'block'})
let d={k,w},err=[];p.setDefaultTimeout(6500)
p.on('pageerror',e=>{if(e.stack?.includes('visitor-clarity'))err.push(e.message.slice(0,110))})
try{
const r=await p.goto('https://www.salus.solutions/'+(k==='root'?'':k),{waitUntil:'domcontentloaded',timeout:35000});d.status=r.status();assert.equal(d.status,200)
assert.equal((await r.text()).replace(/\r/g,'').split(code).length,2)
await p.locator('header .plainNav29').first().waitFor({state:'attached',timeout:14000})
await p.waitForTimeout(2800)
let q=s=>p.locator(s).first()
Object.assign(d,await p.evaluate(()=>{
const root=(document.querySelector('#salus-public-site')||document.querySelector('#ss31')).shadowRoot
const items=s=>[...root.querySelectorAll(s)],vis=e=>e.getBoundingClientRect().width&&e.getBoundingClientRect().height&&getComputedStyle(e).visibility!=='hidden'
let nav=items('.plainNav29 a'),actions=items('.ssOpening .actions a,.hero .actions a,#ssRoute .actions a')
return {menu:nav.map(a=>a.getAttribute('href')),display:nav.some(vis),heading:root.querySelector('.ssOpening .title,.hero h1,.hero .title,#ssRoute .title,#ssRoute .ssDuo h2,#ssRoute h2')?.textContent.slice(0,90),action:actions.map(a=>a.getAttribute('href')),report:items('a[href*="observation-report"]').filter(vis).length,viewport:document.documentElement.clientWidth,width:document.documentElement.scrollWidth,clip:items('.clear29,.needs29,.compare29,.plainNav29,.head').filter(e=>vis(e)&&e.scrollWidth>e.clientWidth+3).map(e=>e.className),body:document.body.scrollHeight}
}))
d.errors=err;assert.equal(err.length,0);assert.ok(d.width<=w+1&&d.width<=d.viewport+1);assert.equal(d.clip.length,0)
assert.deepEqual(d.menu,['/','/services','/level-1a-assessment','/contact','/observation-report'])
if(w>=1200)assert.ok(d.display)
if(!d.display){await q('header button.more').click();for(const url of ['/services','/level-1a-assessment','/contact','/observation-report'])assert.ok(await p.locator('.menuLinks a:visible').evaluateAll((all,u)=>all.some(a=>a.pathname===u&&a.origin===location.origin),url),url);await q('header button.more').click()}
if(k==='root'||k==='home'){assert.equal(await q('.ssOpening .primary').innerText(),'Start a free review →');assert.equal(d.heading,'Protect your people. Prepare your team.');assert.equal(d.action[0],'/protection-advisor');assert.equal(await q('#ssExercise').getAttribute('data-choice'),'closed');assert.ok(d.report>0);assert.ok(await q('.stormPic img').evaluate(i=>i.naturalWidth>0&&i.src.includes('9ffddf61')))}
if(k==='services'){
assert.equal(await p.locator('.needs29 details').count(),5);assert.equal(new Set(await p.locator('.needs29 a[href^="/services/"]').evaluateAll(a=>a.map(x=>x.pathname))).size,25)
await q('.needs29 summary').click();assert.ok(await q('.needs29 a[href="/services/crisis-communications"]').isVisible())
await q('.ssPick summary').click();await q('.ssPick input').fill('training');assert.equal(await p.locator('.ssPick nav a:visible').count(),1);await q('.ssPick input').fill('')
}
if(k.startsWith('services/')){assert.ok(d.heading);assert.ok(await q('.ssDuo a[href="/contact"]').isVisible());
assert.equal(await p.locator('.ssProof .clear29').count(),1);assert.equal(await p.locator('.ssProof details[open]').count(),0);await q('.ssProof .clear29 summary').click();assert.ok(await q('.ssProof .clear29 p').isVisible())
await q('details[data-film] summary').click();await q('salus-drill').waitFor({state:'visible'})
}
if(k==='protection-advisor'&&w<550){assert.ok(await q('.start29').isVisible());assert.equal(await q('.start29').getAttribute('href'),'https://salcapa.salus.solutions/protection-advisor/embed')}else if(k==='protection-advisor'){assert.equal(d.heading,'Free security review');assert.equal(d.action[0],'https://salcapa.salus.solutions/protection-advisor/embed');assert.equal(await p.locator('details.clear29').count(),2);assert.ok(!await q('.sample').isVisible());await q('.clear29 summary').click();assert.ok(await q('.sample').isVisible());assert.ok(await q('.hero .audio').isVisible())}
if(k==='contact')assert.ok(d.action.includes('tel:+18884966668'))
if(k==='level-1a-assessment')assert.equal(await q('.free29').getAttribute('href'),'/protection-advisor')
d.ok=true
console.log(k,w,'verified')
}finally{await p.close()}
await new Promise(r=>setTimeout(r,950))
}}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1})
