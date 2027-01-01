const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const file=name=>fs.readFileSync(__dirname+'/'+name,'utf8')
const script=file('related-services.html')
const topics=JSON.parse(script.split('const topics=').pop().split('\n')[0])
;(async()=>{
const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
try{
for(const width of [390,1366]){
 const p=await b.newPage({viewport:{width,height:860},serviceWorkers:'block'})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 const body='<body><div id="xwa8g"><div id="comp-mtj6nmgz"></div><div id="comp-lf1h0mjc"></div></div><div id="ss31"></div><script>document.getElementById("ss31").attachShadow({mode:"open"}).innerHTML=\'<div id="ssRoute"><div class="ssDuo"><div class="ssProof"></div></div></div>\'</script>'+['organization-links','topic-index','topic-files'].map(i=>file(i+'.html')).join('')+script
 await p.route('**/*',r=>r.request().resourceType()==='document'?r.fulfill({body,contentType:'text/html'}):r.abort())
 const home='https://www.salus.solutions'
 const check=async url=>{
 const a=p.locator('[data-library-guide]')
 await a.waitFor({timeout:2300})
 assert.equal(await a.count(),1)
 assert.equal(await a.getAttribute('href'),url)
 assert(await a.evaluate(el=>el.scrollWidth<=el.clientWidth+1&&el.getBoundingClientRect().right<=innerWidth+1))
 }
 const visited=new Set()
 for(const [id,title,slug] of topics){
  const path='/discovery-library?topic='+id,svc='/services/'+slug
  await p.goto(home+path)
  await check(svc)
  if(visited.has(slug))continue
  visited.add(slug)
  await p.goto(home+svc)
  await check(path+'#salus-discovery')
 }
 await p.goto(home+'/discovery-library?topic=terminal-evacuation&org=hftp')
 await p.locator('.orgNav29').waitFor({timeout:2000})
 assert.equal(await p.locator('[data-library-guide]').count(),0)
 assert.deepEqual(errors,[])
 console.log(width,topics.length,'topics,',visited.size,'service pages, mismatched organization excluded')
 await p.close()
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
