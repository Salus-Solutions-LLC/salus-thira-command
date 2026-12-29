const {chromium,devices}=require("playwright"),fs=require("node:fs"),assert=require("node:assert/strict")
const cfg=JSON.parse(fs.readFileSync(require('node:path').join(__dirname,"salThiraSeoPublic1154.json"),"utf8"))
const base="https://www.salus.solutions/salthira",file=process.env.SALUS_CHECK_OUT,rows=[]
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
try{
await Promise.all((process.argv.slice(2).length?process.argv.slice(2).map(Number):[390,1366]).map(async width=>{
 const screen={width,height:920},p=await b.newPage({...(width===390?devices['iPhone 13']:{}),screen,viewport:screen,deviceScaleFactor:1,serviceWorkers:'block'})
 const res=await p.goto(base,{waitUntil:'domcontentloaded',timeout:40000})
 assert.equal(res.status(),200)
 await p.waitForTimeout(4200)
 const info=await p.evaluate(html=>{
 const get=d=>{const meta=k=>d.querySelector('meta[name="'+k+'"],meta[property="'+k+'"]')?.content
 return{titles:[d.title,meta("og:title"),meta("twitter:title")],descs:[meta("description"),meta("og:description"),meta("twitter:description")],url:d.querySelector('link[rel=canonical]')?.href,image:!!meta("og:image"),robots:meta("robots")||""}}
 const root=document.querySelector('#ss31,#salus-public-site')?.shadowRoot
 return [get(new DOMParser().parseFromString(html,"text/html")),get(document),document.documentElement.scrollWidth>innerWidth+1,!!root?.textContent.includes("threat and hazard identification and risk assessment")]
 },await res.text())
 const ok=info.slice(0,2).every(x=>x.titles.every(t=>t===cfg.after[1].children)&&x.descs.every(t=>t===cfg.after[0].props.content)&&x.url===base&&x.image&&!/noindex/i.test(x.robots))&&!info[2]
 rows.push({width,ok,info,at:new Date().toISOString()})
 console.log(width,ok,info[3],info[0].titles[0])
 await p.close()
}))
assert.ok(rows.every(i=>i.ok))
}finally{await b.close();fs.writeFileSync(file,JSON.stringify(rows,null,2),{flag:'wx'})}})()
