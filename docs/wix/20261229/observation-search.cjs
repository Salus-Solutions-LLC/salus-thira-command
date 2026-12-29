// Read public source and rendered metadata. No forms are populated or submitted.
const assert=require('node:assert/strict'),fs=require('node:fs'),{chromium,devices}=require('playwright')
const pages=[
  {
    "route": "/observationreport",
    "title": "Submit an Observation Report | Salus Solutions",
    "description": "Report a nonemergency safety or security concern to Salus. This form cannot dispatch help. Salus cannot guarantee anonymity."
  },
  {
    "route": "/observation-report",
    "title": "How to Report a Concern | Salus Solutions",
    "description": "Learn what to include in an observation report, who may see it and how Salus reviews concerns. Salus cannot guarantee anonymity."
  }
]
const origin='https://www.salus.solutions',out=process.env.SALUS_CHECK_OUT
const before=process.argv[2]==='before'
assert(before||process.argv[2]==='live')
assert(out&&!fs.existsSync(out))
const jobs=pages.flatMap(x=>[['desktop',1366],['iPhone 13',390],['Pixel 7',412]].map(([device,width])=>({...x,device,width})))
const rows=[]
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
 async function inspect(){while(jobs.length){
 const {route,title,description,device,width}=jobs.shift(),screen={width,height:880}
 const r={route,device,width,time:new Date().toISOString()}
 const p=await b.newPage({...(device==='desktop'?{}:devices[device]),viewport:screen,screen,deviceScaleFactor:1,serviceWorkers:'block'})
 try{
 await p.setExtraHTTPHeaders({'Cache-Control':'no-cache'})
 const res=await p.goto(origin+route,{waitUntil:'domcontentloaded',timeout:40000})
 r.status=res.status()
 assert.equal(r.status,200)
 assert.equal(p.url(),origin+route)
 await p.waitForTimeout(5800)
 Object.assign(r,await p.evaluate(text=>{
 const collect=d=>{const one=sel=>[...d.querySelectorAll(sel)].map(x=>x.getAttribute('content')||x.getAttribute('href')||x.textContent)
 return {titles:one('title').slice(0,1),desc:one('meta[name=description]'),social:one('meta[property="og:description"]'),twitter:one('meta[name="twitter:description"],meta[property="twitter:description"]'),ogTitle:one('meta[property="og:title"]'),twitterTitle:one('meta[name="twitter:title"],meta[property="twitter:title"]'),robots:one('meta[name=robots]'),canonical:one('link[rel=canonical]')}}
 const roots=[document];for(const t of roots)for(const n of t.querySelectorAll('*'))if(n.shadowRoot)roots.push(n.shadowRoot)
 const all=s=>roots.flatMap(t=>[...t.querySelectorAll(s)]).filter(n=>n.offsetHeight>0&&getComputedStyle(n).visibility!=='hidden')
 const copy=all('p,h1,h2,li').map(n=>n.innerText).join(' ').replace(/\s+/g,' ')
 return {source:collect(new DOMParser().parseFromString(text,'text/html')),render:collect(document),privacy:/cannot guarantee anonymity/i.test(copy),emergency:/cannot dispatch help/i.test(copy),action:all('a[href]').some(n=>n.pathname==='/observationreport'),overflow:document.documentElement.scrollWidth-innerWidth}
 },await res.text()))
 for(const t of [r.source,r.render]){
 assert.deepEqual(t.canonical,[origin+route])
 assert.deepEqual(t.robots,[])
 if(!before){for(const k of ['titles','ogTitle','twitterTitle'])assert.deepEqual(t[k],[title])
 for(const k of ['desc','social','twitter'])assert.deepEqual(t[k],[description])}
 }
 assert(r.privacy&&r.emergency&&r.overflow<=1)
 if(route==='/observation-report')assert(r.action)
 r.pass=true
 }catch(e){r.error=e.name}finally{rows.push(r);await p.close()}
 }}
 await Promise.all([inspect(),inspect()])
 await b.close()
 fs.writeFileSync(out,JSON.stringify(rows,null,2),{flag:'wx'})
 console.log('passed',rows.filter(x=>x.pass).length,'of',rows.length)
 if(rows.length!==6||rows.some(x=>!x.pass))process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})
