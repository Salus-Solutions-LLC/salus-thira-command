// Read public pages only. No form interaction, account access or changes.
const {chromium,devices}=require('playwright'), fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict')
const titles=require(require('node:path').join(__dirname,'service-titles.json')).titles
const descriptions=require(require('node:path').join(__dirname,'../20261228/service-descriptions.json')).descriptions
const base='https://www.salus.solutions'
const rows=[],queue=Object.keys(titles)
assert.equal(queue.length,25)
assert.deepEqual(queue.sort(),Object.keys(descriptions).sort())
assert.equal(new Set(Object.values(titles)).size,25)
const requested=process.argv.slice(2)
const jobs=requested.length?requested:queue.flatMap(url=>[url+':390',url+':1366'])
let limited=false
async function sample(browser,job){
 const [url,w]=job.split(':'),width=Number(w)
 assert(queue.includes(url)&&[390,1366].includes(width))

 const expected=titles[url]+' | Salus Solutions'
 const row={url,expected,width}
 rows.push(row)
 const page=await browser.newPage({...(width===390?devices['iPhone 13']:{}),viewport:{width,height:920},screen:{width,height:920},deviceScaleFactor:1,serviceWorkers:'block'})
 try{
  assert(expected.length<=60&&!/\\|[{}]|\bOPS\b/.test(expected))
  const response=await page.goto(base+url,{waitUntil:'domcontentloaded',timeout:35000})
  row.status=response.status()
  if(row.status===429){limited=true;row.retryAfter=response.headers()['retry-after']}
  assert.equal(response.status(),200)
  assert.equal(page.url(),base+url)
  const html=await response.text()
  row.tags=await page.evaluate(html=>{
   const doc=new DOMParser().parseFromString(html,'text/html')
   const values=(sel,field='content')=>Array.from(doc.querySelectorAll(sel),e=>field?e.getAttribute(field):e.textContent)
   return {title:values('title',null),og:values('meta[property="og:title"]'),social:values('meta[name="twitter:title"]'),desc:values('meta[name=description]'),ogdesc:values('meta[property="og:description"]'),socialdesc:values('meta[name="twitter:description"]'),canonical:values('link[rel=canonical]','href'),robots:values('meta[name=robots]'),schema:values('script[type="application/ld+json"]',null).map(x=>JSON.parse(x)['@type']),image:values('meta[property="og:image"]')}
  },html)
  const t=row.tags
  await page.waitForFunction(()=>document.querySelector('#ss31')?.shadowRoot?.querySelector('[data-service-heading]')?.textContent.trim()||[...document.querySelectorAll('main h1')].some(e=>e.offsetHeight&&e.innerText.trim()),undefined,{timeout:14000})
  await page.waitForTimeout(4900)
  row.rendered=await page.title()
  const cd=await page.context().newCDPSession(page)
  const ax=await cd.send('Accessibility.getFullAXTree')
  row.main=ax.nodes.filter(n=>!n.ignored&&n.role?.value==='heading'&&n.properties?.some(p=>p.name==='level'&&p.value?.value===1)).map(n=>n.name.value.trim())
  assert.equal(row.main.length,1)
  assert(row.main[0])
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
  for(const k of ['title','og','social'])assert.deepEqual(t[k],[expected],k)
  for(const k of ['desc','ogdesc','socialdesc'])assert.deepEqual(t[k],[descriptions[url]],k)
  assert.deepEqual(t.canonical,[base+url])
  assert.deepEqual(t.schema,['ImageObject'])
  assert(!t.robots.some(v=>/noindex/i.test(v)))
  assert.equal(t.image.length,1)
  assert.equal(await page.title(),expected)
  row.pass=true
 }catch(e){row.error=e.message.slice(0,145)}finally{await page.close()}
}
;(async()=>{
 const browser=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 try{
  async function check(){while(jobs.length&&!limited)await sample(browser,jobs.shift())}
  await Promise.all([check(),check()])
  if(process.env.SALUS_CHECK_OUT)fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify(rows,null,2),{flag:'wx'})
  console.log(rows.length,rows.filter(t=>t.pass).length,rows.filter(t=>!t.pass).slice(0,2).map(t=>[t.url,t.error]))
  assert(rows.every(t=>t.pass))
 }finally{await browser.close()}
})()
