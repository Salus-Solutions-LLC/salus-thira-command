const pw=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const paths={
  "0": "organization-links.html",
  "2": "discussion-layout.html",
  "11": "header-footer.html",
  "16": "topic-index.html",
  "17": "page-layouts.html",
  "18": "discussion-style.html",
  "23": "member-links.html",
  "25": "accessibility.html",
  "27": "service-decisions.html",
  "28": "topic-files.html",
  "29": "body-copy.html",
  "30": "subpage-navigation.html",
  "32": "related-services.html",
  "35": "practitioner-profiles.html",
  "45": "homepage.html",
  "46": "visitor-navigation.html",
  "47": "introductions.html",
  "57": "discussion-guidance.html"
}
const build=i=>fs.readFileSync(__dirname+'/'+paths[i],'utf8')
for(const i of Object.keys(paths)){
 const html=build(i)
 assert(!html.includes('discoverylibrary-old')&&html.length<=15000)
 for(const [,body] of html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g))new vm.Script(body)
}
const header=build(11);assert.equal(header.split('>Discovery Library</a>').length,4)
const fresh='/discovery-library'
;(async()=>{
const b=await pw.chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
try{
for(const width of [390,1366]){
const p=await b.newPage({viewport:{width,height:850},serviceWorkers:'block'})
let errors=[]
p.on('pageerror',e=>errors.push(e.message))
let body
await p.route('**/*',r=>r.request().resourceType()==='document'?r.fulfill({contentType:'text/html',body}):r.abort())
for(const [mode,path] of [['final',fresh]]){
 body='<html><meta name="viewport" content="width=device-width"><body><div id="xwa8g"><div id="comp-mtj6nmgz"></div><div id="comp-lf1h0mjc"></div></div>'+[0,16,28].map(i=>build(i,mode)).join('')+'</body></html>'
 await p.goto('https://www.salus.solutions'+path)
 const cards=p.locator('#salus-discovery .index .card')
 await cards.first().waitFor({timeout:2500})
 const n=await cards.count()
 assert(n>10)
 await p.locator('.orgNav29').waitFor({timeout:2000})
 assert.equal(await p.locator('.orgNav29 a').count(),4)
 const link=p.locator('a[href*="?topic=terminal-evacuation"]').first()
 assert((await link.getAttribute('href')).startsWith(path))
 await link.click({timeout:2200})
 await p.locator('#salus-discovery article h2').waitFor({timeout:2200})
 assert((await p.locator('#salus-discovery article h2').innerText()).includes('terminal'))
 assert(await p.locator('#salus-discovery a.doc').count()>0)
 assert.equal(await p.locator('#salus-discovery a[href$="/discussion"]').count(),1)
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 console.log(width,mode,path,n,'cards and topic OK')
}
body='<body><div id="ss31"></div>'+header+'<script>document.getElementById("ss31").attachShadow({mode:"open"}).innerHTML=window.SSPublic20261217a.head</script>'+build(46)
await p.goto('https://www.salus.solutions/services')
await p.locator('.plainNav29 a[href="/discovery-library"]').waitFor({timeout:2300})
assert.equal(await p.locator('.plainNav29 a[href="/services"] + a[href="/discovery-library"]').count(),1)
assert.equal(await p.locator('#allnav a[href="/discovery-library"]').count(),1)
assert.deepEqual(errors,[])
await p.close()
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
