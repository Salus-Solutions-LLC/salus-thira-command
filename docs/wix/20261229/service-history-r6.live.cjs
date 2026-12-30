const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const mode=process.argv[2],name=process.env.SALUS_QA_DIR
const expected={"lead":"Serving government agencies and private organizations since 2017.","cta":"What our clients and partners say","thanks":"Thank you to our customers, friends, and partners for trusting Salus with your most critical concerns.","intro":"Salus provides armed security, executive protection, investigations and emergency management. We use intelligence to assess risks, identify operational and security gaps and turn compliance requirements into practical operations and emergency plans. We train the people who will use those plans, test them in exercises and document what worked, what fell short and what changed."}
const [old,fresh]=[5,6].map(z=>fs.readFileSync(__dirname+'/home-sections-r'+z+'.html','utf8').replace(/\r/g,'').trim())
const jobs=['','home'].flatMap(alias=>[390,1366,320,768].map(width=>({alias,width})))
const rows=[]
;(async()=>{
const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
async function work(){while(jobs.length){
const {alias,width}=jobs.shift(),screen={width,height:940},url='https://www.salus.solutions/'+alias
const p=await b.newPage({...(width<600?devices['iPhone 13']:{}),screen,viewport:screen,deviceScaleFactor:1,serviceWorkers:'block',extraHTTPHeaders:{'Cache-Control':'no-cache'}})
const row={alias,width};rows.push(row)
try{
if(mode==='preview')await p.context().route(u=>u.hostname==='www.salus.solutions'&&['/','/home','/about'].includes(u.pathname),async rt=>{
const r=await rt.fetch({maxRedirects:0})
const src=(await r.text()).replace(/\r/g,'')
await rt.fulfill({response:r,body:src.replace(old,()=>fresh)})
})
const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:40000})
row.homeSrc=(await r.text()).replace(/\r/g,'').split(fresh).length-1
await p.waitForTimeout(5300)
let shot=[320,390,1366].includes(width)
const link=p.locator('#ssHistory a')
row.has=await p.evaluate(()=>{const r=document.querySelector('#salus-public-site,#ss31')?.shadowRoot;return [!!r,!!r?.querySelector('.ssBottom'),!!r?.querySelector('#ssExercise'),!!r?.querySelector('.article.inner'),!!r?.querySelector('#ssHistory')]})
await link.first().scrollIntoViewIfNeeded({timeout:6500})
await p.waitForTimeout(500)
await link.waitFor({state:"visible",timeout:5000});row.home=await p.evaluate(e=>{
const r=document.querySelector('#salus-public-site,#ss31').shadowRoot,h=r.querySelector('#ssHistory')
const a=h.querySelector('a'),b=h.getBoundingClientRect(),fold=r.querySelectorAll('.ssFold'),go=r.querySelector('.stormGo')
return {count:r.querySelectorAll('#ssHistory').length,old:r.textContent.includes('Keeping Organizations Safe Since 2017'),copy:h.querySelector('span').textContent===e.lead&&a.innerText.trim()===e.cta,link:a.getAttribute('href'),w:innerWidth,x:document.documentElement.scrollWidth-innerWidth,legible:b.height>40&&b.width<=innerWidth&&b.left>=0,position:h.previousElementSibling?.className,intro:r.textContent.includes(e.intro)||Array.from(r.querySelectorAll('.ssOpening .ssSummary30,.ssOpening .ssDetail30'),n=>n.innerText.trim()).join(' ')===e.intro,audio:!!r.querySelector('audio'),exercise:!!go&&go.offsetWidth>0,folds:fold.length,title:document.title,seo:!!document.querySelector('meta[name=description]')&&!!document.querySelector('link[rel=canonical]')}
},expected)
if(shot)await p.screenshot({path:name+alias+'-home-'+width+'.jpg',quality:80})
await link.click({timeout:5500})
await p.waitForURL('https://www.salus.solutions/about#customer-comments',{timeout:16000,waitUntil:'domcontentloaded'})
await p.waitForTimeout(6900)
if(mode==='preview'&&!await p.evaluate(()=>Array.from(document.scripts).some(x=>x.text.includes('ssHistory')))){row.previewReload=true;await p.reload({waitUntil:'domcontentloaded'});await p.waitForTimeout(4400)}
row.about=await p.evaluate(e=>{
const h=document.querySelector('#comp-mtj588il h3'),v=document.querySelector('[data-salus-thanks]'),q=document.querySelector('#comp-mtj588im'),b=h.getBoundingClientRect()
return {top:b.top,preferredMargin:b.top>=55&&b.top<=210,clear:[b.top+3,b.bottom-3].every(y=>{const hit=document.elementFromPoint(b.left+20,y);return hit&&h.contains(hit)}),focus:document.activeElement===h,copy:v?.textContent===e.thanks,visible:v?.offsetHeight>0,quotes:q?.innerText.length,gap:q?.getBoundingClientRect().top-v?.getBoundingClientRect().bottom,count:document.querySelectorAll('[data-salus-thanks]').length,x:document.documentElement.scrollWidth-innerWidth,seo:!!document.title&&!!document.querySelector('meta[name=description]')&&!!document.querySelector('link[rel=canonical]')}
},expected)
if(shot)await p.screenshot({path:name+alias+'-about-'+width+'.jpg',quality:80})
let h=row.home,t=row.about
assert(r.status()===200&&row.homeSrc===1&&h.count===1&&!h.old&&h.copy&&h.x<=1&&h.position==='ssBottom'&&h.legible&&h.intro&&h.audio&&h.exercise&&h.folds>=(width<600?3:4)&&h.seo,'home')
assert(t.copy&&t.visible&&t.count===1&&t.clear&&t.top>=0&&t.top<=210&&t.quotes>400&&t.gap>=0&&t.x<=1&&t.seo,'about')
await p.mouse.wheel(0,400);await p.waitForTimeout(450)
row.canScroll=await p.locator('#comp-mtj588il h3').evaluate(h=>h.getBoundingClientRect().top<0)
assert(row.canScroll)
row.ok=true
}catch(e){row.error=e.message.slice(0,95)}finally{await p.close()}
}}
try{await Promise.all([work(),work(),work()])}finally{await b.close()}
fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify(rows,null,2),{flag:'wx'})
console.log(rows.map(t=>[t.alias,t.width,t.error||'ok',t.homeSrc,t.about?.top,t.about?.gap]))
assert(rows.length===8&&rows.every(t=>t.ok))
})().catch(e=>{console.error(e.message);process.exitCode=1})
