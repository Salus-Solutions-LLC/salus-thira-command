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
const preview=process.argv.includes('--preview')
const source=read('review-navigation-r4.html')
const old=read('review-navigation-r3.html')
const digest=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
assert.equal(digest(source),'0b427354187805991235ff278eb4a8e89ecae00821db73444376a1094ff87677')
assert.equal(digest(old),'f1b53cfaf0d9c63343762d89ecf6d22c48cae5cce4582e920809900b8428537c')

async function verify(browser,width){
 const box={width,height:910}
 const page=await browser.newPage({...(width<600?devices['iPhone 13']:{}),viewport:box,screen:box,deviceScaleFactor:1,serviceWorkers:'block'})
 try{
  if(preview)await page.route(site+'/services',async route=>{
   const res=await route.fetch({maxRedirects:0}),html=(await res.text()).replace(/\r/g,'')
   if(html.split(old).length!==2)return route.fulfill({response:res})
   await route.fulfill({response:res,body:html.replace(old,()=>source)})
  })
  const response=await page.goto(site+'/services',{waitUntil:'domcontentloaded',timeout:45000})
  assert.equal(response.status(),200)
  assert.equal((await response.text()).replace(/\r/g,'').split(source).length,2)
  const select=page.getByRole('combobox',{name:'Choose a service',exact:true})
  await select.waitFor({state:'visible'})
  await page.waitForTimeout(3000)
  const choices=await select.evaluate(e=>[...e.options].filter(o=>o.value).map(o=>[o.value,o.textContent.trim()]))
  assert.equal(choices.length,25)
  assert.deepEqual(new Map(choices),services)
  await page.evaluate(()=>window.scrollBy(0,650))
  await page.waitForTimeout(3000)
  await page.evaluate(()=>window.scrollBy(0,570))
  await page.locator('main #comp-leklbweh a.wixui-button').first().waitFor({state:'attached',timeout:21000})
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
  await page.evaluate(()=>document.getElementById("comp-leklbs6v")?.scrollIntoView())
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
  const gallery=await page.evaluate(()=>{
   const section=document.querySelector('main #comp-leklbweh')
   const images=[...section.querySelectorAll('a[href*="/services/"]:has(img)')].map(a=>{
    let box=a.parentElement
    while(box&&box.querySelectorAll('img').length===1&&!box.querySelector('h2'))box=box.parentElement
    const h=box?.querySelector('h2')
    return {path:a.pathname,alt:a.querySelector('img').alt,label:h?.innerText.trim(),visible:!!h?.offsetHeight,overflow:h?.scrollWidth>h?.clientWidth+1}
   })
   const player=section.querySelector('span[class*="TrackName"]')
   const artist=section.querySelector('span[class*="ArtistName"]')
   return {images,artist:artist?.innerText.trim(),artistClip:artist?.scrollWidth>artist?.clientWidth+1,audio:player?.innerText.trim(),clipped:player?.scrollWidth>player?.clientWidth+1,remnant:section.querySelector('#comp-lpvtsh7c h4')?.innerText.trim()||''}
  })
  const intro=await page.evaluate(()=>{
   const area=document.querySelector('main #comp-leklbweh')
   const h=area.querySelector('#comp-mtkneq9j h3')
   const ps=[...area.querySelectorAll('#comp-mtkngiht p')].filter(e=>e.offsetHeight>0)
   const rect=e=>e.getBoundingClientRect()
   const last=rect(ps.at(-1)),photo=rect(area.querySelector('a[href*="/services/"] img'))
   return {heading:h.textContent,lines:ps.map(e=>e.innerText.trim()),clip:ps.some(e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1),gap:Math.round(photo.top-last.bottom),overlap:ps.some((e,i)=>rect(e).top+1<rect(i?ps[i-1]:h).bottom)}
  })
  rows.push({intro,width,preview,gallery,at:new Date().toISOString(),choices:choices.length,groups:6,controls:expected,meta})
  console.log(width,gallery.images.length,gallery.audio,gallery.clipped,gallery.remnant)
  await page.locator('#comp-leklbs6v').first().evaluate(n=>n.scrollIntoView())
  await page.waitForTimeout(550)
  await page.screenshot({path:file+'-intro-'+width+'.png'})
  await page.locator('#comp-leklbweh a[href*="/services/"]:has(img)').first().evaluate(n=>n.scrollIntoView())
  await page.waitForTimeout(550)
  await page.screenshot({path:file+'-photos-'+width+'.png'})
  await page.locator('#comp-mtkneq9j').first().evaluate(n=>n.scrollIntoView())
  await page.waitForTimeout(450)
  await page.screenshot({path:file+'-start-'+width+'.png'})
  assert.equal(intro.heading,'Where to start')
  assert.equal(intro.lines.length,3)
  assert.ok(!intro.overlap&&!intro.clip&&intro.gap>=0)
  assert.ok(intro.lines[0].includes('risk and compliance'))
  assert.ok(intro.lines[1].includes('$1,495 fee covers one site or function')&&intro.lines[1].includes('one integrated SalCAPA™ report')&&intro.lines[1].includes('qualified review'))
  assert.ok(intro.lines[2].includes('in writing'))
  assert.equal(gallery.audio,'Services')
  assert.ok(gallery.artist && !gallery.artistClip)
  assert.ok(!gallery.remnant && !gallery.clipped)
  assert.equal(new Set(gallery.images.map(x=>x.path)).size,25)
  for(const x of gallery.images){
   assert.equal(x.label,services.get(x.path),x.path)
   assert.equal(x.alt,x.label,x.path)
   assert.ok(x.visible && !x.overflow,x.path)
  }

 }finally{await page.close()}
}

;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
 try{for(const w of (process.argv.slice(2).filter(x=>/^\d+$/.test(x)).length?process.argv.slice(2).filter(x=>/^\d+$/.test(x)).map(Number):[320,390,1366]))await verify(browser,w)}
 finally{
  await browser.close()
  fs.writeFileSync(file,JSON.stringify(rows,null,2),{flag:'wx'})
 }
 console.log('Verified service gallery, directory, audio name and link labels at selected widths')
})().catch(error=>{console.error(error);process.exitCode=1})
