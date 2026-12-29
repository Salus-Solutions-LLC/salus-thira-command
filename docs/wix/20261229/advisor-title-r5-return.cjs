const fs=require('node:fs'),{chromium,devices}=require('playwright'),assert=require('node:assert/strict')
const src=n=>fs.readFileSync(__dirname+'/advisor-title-r'+n+'.html','utf8').replace(/\r/g,'').trim()
const mode=process.argv[2],out=process.env.SALUS_CHECK_OUT
assert(['live','preview','before'].includes(mode)&&!fs.existsSync(out))
const old=fs.readFileSync(__dirname+'/review-navigation-r4.html','utf8').replace(/\r/g,'').trim(),next=src(5)
const widths=process.argv.slice(3).map(Number)
const jobs=widths.length?widths:[320,390,430,768,1024,1366,1920]
const rows=[],url='https://www.salus.solutions/protection-advisor'
;(async()=>{
const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
async function worker(){while(jobs.length){
const width=jobs.shift(),screen={width,height:960}
const page=await browser.newPage({...(width<600?devices['iPhone 13']:{}),screen,viewport:screen,deviceScaleFactor:1,serviceWorkers:'block'})
const r={width,at:new Date().toISOString()};rows.push(r)
try{
await page.setExtraHTTPHeaders({'Cache-Control':'no-cache'})
if(mode==='preview')await page.route(url,async h=>{
 const res=await h.fetch({maxRedirects:0}),body=(await res.text()).replace(/\r/g,'')
 r.old=body.split(old).length-1
 if(r.old!==1||!res.ok())return h.abort()
 return h.fulfill({response:res,body:body.replace(old,()=>next)})
},{times:1})
const res=await page.goto(url,{waitUntil:'domcontentloaded',timeout:38000})
assert.equal(page.url(),url)
r.http=res.status()
if(r.http===429)jobs.length=0
assert.equal(r.http,200)
const body=(await res.text()).replace(/\r/g,'')
r.rev=body.split(mode==='before'?old:next).length-1
assert.equal(r.rev,1)
const ax=await page.context().newCDPSession(page)
async function inspect(){
 const a=await page.evaluate(()=>{
 const roots=[document];for(const root of roots)for(const n of root.querySelectorAll('*'))if(n.shadowRoot)roots.push(n.shadowRoot)
 const find=s=>roots.flatMap(t=>[...t.querySelectorAll(s)]).filter(e=>e.offsetWidth&&e.offsetHeight&&getComputedStyle(e).visibility!=='hidden')
 const rect=e=>e&&[e.getBoundingClientRect().top,e.getBoundingClientRect().bottom,e.offsetWidth].map(Math.round)
 const h=find('h1,[role=heading][aria-level="1"]').find(n=>n.textContent.trim()==='Free security review'||n.textContent.includes('Protection Advisor'))
 const a=find('a').find(e=>e.getAttribute('aria-haspopup')==='dialog'&&/Start the free review/.test(e.innerText))
 return {viewport:innerWidth,x:document.documentElement.scrollWidth-innerWidth,h:rect(h),button:rect(a),target:a?.href,section:document.querySelector('#comp-mu2rk1uk6 h2')?.innerText,brand:find('span').filter(t=>t.innerText.trim()==='Protection Advisor™').length,transcript:find('a,button,summary').some(t=>/transcript/i.test(t.innerText)),audio:find('[class*=MusicPlayer],audio,[aria-label*=play i]').length,title:document.title,description:document.querySelector('meta[name=description]')?.content,canonical:document.querySelector('link[rel=canonical]')?.href,og:document.querySelector('meta[property="og:title"]')?.content}
 })
 a.h1=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role.value==='heading'&&n.properties.some(k=>k.name==='level'&&k.value.value===1)).map(n=>n.name.value)
 return a
}
await page.waitForTimeout(4800)
r.start=await inspect()
if(process.env.SALUS_QA_DIR)await page.screenshot({path:process.env.SALUS_QA_DIR+'-'+width+'.jpg',quality:82})
await page.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
await page.waitForTimeout(1250)
await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}))
await page.waitForTimeout(1250)
r.back=await inspect()
for(const v of [r.start,r.back]){
 if(mode!=='before')assert.deepEqual(v.h1,['Free security review'])
 assert.equal(v.target,'https://salcapa.salus.solutions/protection-advisor/embed')
 assert(v.h&&v.button&&v.button[0]>=v.h[1]&&v.x<=1)
 assert(v.title&&v.description&&v.og&&v.canonical===url)
 if(width<600&&mode!=='before')assert(v.brand===1&&v.section==='How it works')
}
const start=page.getByRole("link",{name:/^Start the free review/i}).first()
const control=await start.elementHandle({timeout:6000})
await start.focus()
await page.keyboard.press('Enter')
const dialog=page.getByRole('dialog',{name:'Free security review'})
await dialog.waitFor({state:'visible',timeout:8000})
const back=dialog.getByRole('button',{name:'Back to Salus website'})
assert(await back.isVisible())
assert.equal(await dialog.locator('iframe').getAttribute('src'),r.start.target)
assert(await back.evaluate(e=>document.activeElement===e))
if(width===390)await page.keyboard.press('Escape')
else await back.click()
await dialog.waitFor({state:'hidden',timeout:6000})
assert.equal(page.url(),url)
await page.waitForTimeout(550)
r.focus=await control.evaluate(e=>e.getRootNode().activeElement===e)
assert.equal(r.focus,true)
assert.equal(await control.getAttribute('aria-haspopup'),'dialog')
assert.match((await control.innerText()).trim(),/^Resume the free review/)
r.pass=true
}catch(e){r.error=e.message.slice(0,170)}finally{await page.close()}
}}
try{await Promise.all([worker(),worker(),worker()])}finally{await browser.close()}
fs.writeFileSync(out,JSON.stringify(rows,null,2),{flag:'wx'})
console.log(rows.map(r=>[r.width,r.pass||r.error?.slice(0,48),r.start?.h1]))
if(!rows.every(x=>x.pass))process.exitCode=1
})().catch(e=>{console.error(e.message);process.exitCode=1})