// Read-only checks for public Services. Use an unused SALUS_CHECK_OUT file.
const assert=require('node:assert/strict')
const fs=require('node:fs')
const {chromium,devices}=require('playwright')
const file=process.env.SALUS_CHECK_OUT
assert.ok(file && !fs.existsSync(file))
const read=name=>fs.readFileSync(require('node:path').join(__dirname,name),'utf8').replace(/\r/g,'').trim()
const routes=JSON.parse(read('service-heading-r10b.html').split('\n').find(line=>line.includes('],services=[[')).split('services=')[1])
const services=new Map(routes.map(([key,name])=>['/services/'+key,name]))
assert.equal(services.size,25)
const site='https://www.salus.solutions'
const rows=[]

async function verify(browser,width){
 const box={width,height:910}
 const page=await browser.newPage({...(width<600?devices['iPhone 13']:{}),viewport:box,screen:box,deviceScaleFactor:1,serviceWorkers:'block'})
 try{
  const response=await page.goto(site+'/services',{waitUntil:'domcontentloaded',timeout:45000})
  assert.equal(response.status(),200)
  assert.equal((await response.text()).replace(/\r/g,'').split(read('card-labels-r6.html')).length,2)
  const select=page.getByRole('combobox',{name:'Choose a service',exact:true})
  await select.waitFor({state:'visible'})
  await page.waitForTimeout(3000)
  const choices=await select.evaluate(e=>[...e.options].filter(o=>o.value).map(o=>[o.value,o.textContent.trim()]))
  assert.equal(choices.length,25)
  assert.deepEqual(new Map(choices),services)
  const groups=page.locator('details:has(a[href^="/services/"]) > summary:visible')
  assert.equal(await groups.count(),6)
  for(const group of await groups.all()){
   if(!await group.evaluate(e=>e.parentElement.open)){
    await group.focus()
    await group.press('Enter')
   }
   assert.ok(await group.evaluate(e=>e.parentElement.open))
  }
  // The native gallery mounts only after Wix receives a scroll event.
  await page.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight))
  await page.waitForTimeout(2600)
  await page.evaluate(()=>window.scrollBy(0,-220))
  const selector='main #comp-leklbweh a.wixui-button[href*="/services/"]'
  const expected=width<600?25:50
  await page.locator(selector).first().scrollIntoViewIfNeeded({timeout:26000})
  await page.waitForFunction(([css,count])=>{
   const links=[...document.querySelectorAll(css)]
   return links.length===count && links.every(a=>/^(Explore |Read More about )/.test(a.getAttribute('aria-label')))
  },[selector,expected],{timeout:15000})
  await page.waitForTimeout(1800)
  const meta=await page.evaluate(()=>({
   canonical:document.querySelector('link[rel=canonical]')?.href,
   title:document.title,description:document.querySelector('meta[name=description]')?.content,
   overflow:document.documentElement.scrollWidth>innerWidth+1
  }))
  assert.equal(meta.canonical,site+'/services')
  assert.ok(meta.title && meta.description && !meta.overflow)
  const client=await page.context().newCDPSession(page)
  const nodes=(await client.send('Accessibility.getFullAXTree')).nodes.filter(node=>!node.ignored)
  await client.detach()
  const prop=(node,name)=>node.properties?.find(x=>x.name===name)?.value?.value
  assert.equal(nodes.filter(node=>node.role?.value==='heading' && prop(node,'level')===1).length,1)
  const links=nodes.filter(node=>node.role?.value==='link')
  for(const [path,title] of services){
   const names=links.filter(node=>prop(node,'url')===site+path).map(node=>node.name?.value)
   assert.equal(names.filter(name=>name===title).length>=2,true,path)
   assert.ok(names.includes('Explore '+title),path)
   if(width>=600)assert.ok(names.includes('Read More about '+title),path)
   assert.ok(!names.some(name=>['Button','Read More'].includes(name)),path)
  }
  rows.push({width,at:new Date().toISOString(),choices:choices.length,groups:6,controls:expected,meta})
 }finally{await page.close()}
}

;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
 try{for(const w of [320,390,1366])await verify(browser,w)}
 finally{
  await browser.close()
  fs.writeFileSync(file,JSON.stringify(rows,null,2),{flag:'wx'})
 }
 console.log('Verified 25 named destinations at three widths, including 100 photo card controls')
})().catch(error=>{console.error(error);process.exitCode=1})
