const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path'),{chromium,devices}=require('playwright')
const mode=process.argv[2],name=process.env.SALUS_QA_DIR
const before="Salus provides armed security, executive protection, investigations and emergency management. We use intelligence to assess risks, identify security gaps and turn compliance requirements into practical emergency plans. We train the people who will use those plans, test them in exercises and document what worked, what fell short and what changed.", after="Salus provides armed security, executive protection, investigations and emergency management. We use intelligence to assess risks, identify operational and security gaps and turn compliance requirements into practical operations and emergency plans. We train the people who will use those plans, test them in exercises and document what worked, what fell short and what changed."
const files=[['home-content',14],['homepage-exercise',9],['visitor-clarity',5]].map(([t,r])=>[r-1,r].map(z=>fs.readFileSync(path.join(__dirname,t+'-r'+z+'.html'),'utf8').replace(/\r/g,'').trim()))
const jobs=['','home'].flatMap(alias=>[390,1366,320,768].map(width=>({alias,width})))
const rows=[]
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
 async function worker(){
 while(jobs.length){
 const {alias,width}=jobs.shift(),url='https://www.salus.solutions/'+alias,screen={width,height:900}
 const p=await b.newPage({...(width<600?devices['iPhone 13']:{}),screen,extraHTTPHeaders:{'Cache-Control':'no-cache','Pragma':'no-cache'},viewport:screen,deviceScaleFactor:1,serviceWorkers:'block'})
 const row={alias,width};rows.push(row)
 try{
 if(mode==='preview')await p.route(url,async route=>{
 const res=await route.fetch({maxRedirects:0});let html=(await res.text()).replace(/\r/g,'')
 row.old=files.map(([a])=>html.split(a).length-1)
 for(const [a,z] of files)html=html.replace(a,()=>z)
 await route.fulfill({response:res,body:html})
 })
 const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:35000})
 const html=(await r.text()).replace(/\r/g,'')
 row.fresh=files.map(([a,z])=>html.split(z).length-1)
 row.extra=html.split(before).length-1;row.more=html.split(before).slice(0,-1).map(t=>t.slice(-95))
 await p.waitForTimeout(3200)
 const read=()=>p.evaluate(({before,after})=>{
 const root=document.querySelector('#salus-public-site,#ss31')?.shadowRoot||document;const node=[...root.querySelectorAll('.lead')].find(x=>x.offsetWidth&&x.innerText.includes('Salus provides'))
 const button=[...root.querySelectorAll('a[href*="/protection-advisor"]')].find(x=>x.offsetWidth&&/start a free review/i.test(x.innerText))
 const h=root.querySelector('h1,.title')
 return {view:innerWidth,w:node?.clientWidth,actual:node?.innerText,good:node?.innerText.trim()===after,stale:root.textContent.includes(before)||document.body.innerText.includes(before),x:document.documentElement.scrollWidth-innerWidth,y:node?.getBoundingClientRect().bottom,button:button?.getBoundingClientRect().top,heading:h?.innerText,canonical:document.querySelector('link[rel=canonical]')?.href,seo:[document.title,document.querySelector('meta[name=description]')?.content,document.querySelector('meta[property="og:title"]')?.content].every(Boolean),audio:!!root.querySelector('audio[aria-label="Listen to Welcome to Salus"]')}
 },{before,after})
 row.early=await read();await p.waitForTimeout(2600)
 row.last=await read()
 if([390,1366].includes(width)&&!alias)await p.screenshot({path:name+'-'+width+'.jpg',quality:75})
 if(!alias&&width<600){await p.evaluate(()=>{const root=document.querySelector('#salus-public-site,#ss31')?.shadowRoot||document;[...root.querySelectorAll('.lead')].find(x=>x.offsetWidth&&x.innerText.includes('Salus provides'))?.scrollIntoView({block:'center',behavior:'instant'})});await p.waitForTimeout(400);await p.screenshot({path:name+'-lead-'+width+'.jpg',quality:85})}
 assert.equal(r.status(),200)
 if(mode==='live')assert.equal(row.extra,0)
 assert(row.fresh.every(n=>n===1),'source mismatch')
 for(const t of [row.early,row.last])assert(t.good&&!t.stale&&t.x<=1&&t.button>=t.y-1&&t.seo&&t.audio&&t.canonical&&t.heading,'render')
 row.ok=true
 }catch(e){row.error=e.message.slice(0,105)}
 finally{await p.close()}
 }}
 try{await Promise.all([worker(),worker(),worker()])}finally{await b.close()}
 fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify(rows,null,2),{flag:'wx'})
 console.log(rows.map(x=>[x.width,x.alias,x.ok,x.error,x.extra,x.fresh,x.last?.button]))
 assert(rows.length===8&&rows.every(x=>x.ok))
})().catch(e=>{console.error(e.message);process.exitCode=1})
