const { chromium, devices }=require('playwright')
const fs=require('node:fs'), assert=require('node:assert/strict')
const url='https://www.salus.solutions/opportunities'
const title='Careers and Partnership Opportunities | Salus Solutions'
const description='Explore security, investigations and disaster response roles at Salus Solutions. Review the qualifications, share your experience or propose a partnership.'
const before=process.argv.includes('--inspect')
async function check(b,w) {
 const size={width:w,height:940}
 const p=await b.newPage({...(w<550?devices['iPhone 13']:{}),viewport:size,screen:size,deviceScaleFactor:1,serviceWorkers:'block'})
 try {
  const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:30000})
  assert.equal(r.status(),200)
  const html=await r.text()
  await p.locator('main a').filter({hasText:'View Opportunity'}).first().waitFor({state:'visible',timeout:18000})
  // The application links can appear after the opportunity cards.
  const ready=()=>p.waitForFunction(()=>['Partner with Salus','Join Salus','View Opportunity'].every(t=>
    [...document.querySelectorAll('main a[href]')].some(a=>a.offsetHeight>0&&a.innerText.includes(t))
  ),undefined,{timeout:12000})
  await ready()
  await p.waitForTimeout(3500)
  await ready()
  const result=await p.evaluate(html=>{
   const collect=d=>{
    const fields=['description','og:title','og:description','twitter:title','twitter:description','og:url','robots']
    const tags=Object.fromEntries(fields.map(k=>[k,d.querySelector('meta[name="'+k+'"],meta[property="'+k+'"]')?.content]))
    const graph=[...d.querySelectorAll('script[type="application/ld+json"]')].map(e=>JSON.parse(e.textContent)).flatMap(v=>v['@graph']||v)
    const main=graph.find(x=>x['@type']==='CollectionPage')
    return {title:d.title,canonical:d.querySelector('link[rel="canonical"]')?.href,tags,
    jobs:JSON.stringify(graph).split('JobPosting').length-1,page:main?.url,heading:main?.name,summary:main?.description,org:graph.some(x=>x['@type']==='Organization'),site:graph.some(x=>x['@type']==='WebSite')}
   }
   const links=[...document.querySelectorAll('main a[href]')].filter(a=>a.offsetHeight&&/Join Salus|Partner with Salus|View Opportunity/i.test(a.innerText)).map(a=>[a.innerText.trim(),new URL(a.href).pathname])
   return {source:collect(new DOMParser().parseFromString(html,'text/html')),rendered:collect(document),links,overflow:document.documentElement.scrollWidth>innerWidth+1,lead:document.querySelector('main').innerText.slice(0,1420)}
  },html)
  if(!before){
   for(const x of [result.source,result.rendered]){
    assert.equal(x.canonical,url)
    assert.equal(x.tags['og:url'],url)
    assert.equal(x.title,title)
    assert.equal(x.page,url)
    assert.equal(x.jobs,0)
    assert.ok(x.org&&x.site&&!/noindex/i.test(x.tags.robots||''))
    assert.equal(x.heading,title)
    assert.equal(x.summary,description)
    for(const k of ['og:title','twitter:title'])assert.equal(x.tags[k],title)
    for(const k of ['description','og:description','twitter:description'])assert.equal(x.tags[k],description)
   }
   assert.ok(!result.overflow)
   for(const t of ['Partner with Salus','Join Salus','View Opportunity'])assert.ok(result.links.some(([name])=>name.includes(t)))
  }
  const links=result.links
  assert.ok(links.some(([n,k])=>n.includes('Partner with Salus')&&k==='/apply-now/partnerwithsalus'))
  assert.ok(links.some(([n,k])=>n.includes('Join Salus')&&k==='/apply-now'))
  return {w,...result}
 }finally{await p.close()}
}
;(async()=>{
 const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 try{
 const views=await Promise.all([390,1366].map(w=>check(b,w)))
 if(process.env.SALUS_CHECK_OUT)fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify({at:new Date().toISOString(),views},null,2),{flag:'wx'})
 console.log(views.map(v=>[v.w,v.source.title,v.rendered.title,v.rendered.jobs,v.links.length,v.overflow]))
 }finally{await b.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
