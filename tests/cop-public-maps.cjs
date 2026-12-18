// Run with Node and Playwright Chromium. Every navigation is fulfilled in memory or blocked.
const assert=require('node:assert/strict')
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto')
const {chromium}=require('playwright')
const code=fs.readFileSync(path.join(__dirname,'../static/cop-public-maps.js'),'utf8')
const cities=JSON.parse(code.match(/^const aoPlaces=(\[.*\]);$/m)[1])
assert.equal(cities.length,7342)
const pairs=cities.map(p=>[p[5],p[4]])
assert.equal(crypto.createHash('sha256').update(JSON.stringify(pairs)).digest('hex'),
 '4993cc649825358ffedb2b5cd3b6eed509870c0db7b79395ee99a079bb58a934')
const app='https://salcapa.salus.solutions',viewer='https://public-map.invalid'
const fixture='<main id="desk"></main><aside id="other"></aside>'
const mock='<script>window.received=[];addEventListener("message",e=>{received.push(e.data)});'+
 'parent.postMessage({channel:"Salus.PublicMap.1",type:"ready"},"'+app+'")</script>'

async function run(browser,width){
 const ctx=await browser.newContext({offline:true,serviceWorkers:'block',acceptDownloads:true,viewport:{width,height:815}})
 const errors=[],p=await ctx.newPage()
 let viewerLoads=0
 try{
  await ctx.route('**/*',r=>{
   const url=r.request().url()
   if(url===app+'/')return r.fulfill({contentType:'text/html',body:fixture})
   if(url===viewer+'/'){viewerLoads++;return r.fulfill({contentType:'text/html',body:mock})}
   errors.push('Unexpected request');return r.abort()
  })
  p.setDefaultTimeout(4000)
  p.on('popup',tab=>{errors.push('Unexpected window');tab.close()})
  p.on('websocket',()=>errors.push('Unexpected WebSocket'))
  p.on('pageerror',e=>errors.push(e.message))
  await p.goto(app+'/')
  await p.addScriptTag({content:code})
  await p.evaluate(()=>{
   window.allow=false
   window.start=viewerOrigin=>window.maps=window.SalusCopPublicMaps.mount(document.querySelector('#desk'),
    {authorized:()=>window.allow,viewerOrigin})
   start()
  })
  const search=p.locator('#geo12Search'),links=p.locator('a[data-geo12]'),launch=p.locator('#geo12Start')
  assert.equal(await search.count(),0)
  await p.evaluate(()=>{window.allow=true;start();maps.focus()})
  assert.ok(await search.evaluate(el=>el.matches(':focus')))
  await search.fill('Paris')
  await search.press('ArrowDown')
  assert.match(await p.locator('#geo12Results button:focus').innerText(),/Paris.*France/)
  await p.keyboard.press('Enter')
  assert.equal(await launch.count(),0)
  assert.equal(await links.count(),6)
  await p.keyboard.press('Tab')
  assert.equal(await p.locator('a:focus').getAttribute('data-geo12'),'earth')
  const info=await links.evaluateAll(items=>items.map(a=>[a.dataset.geo12,a.href,a.target,a.rel,a.referrerPolicy]))
  for(const [key,href,target,rel,ref] of info){
   const u=new URL(href)
   assert.equal(target,'_blank');assert.equal(ref,'no-referrer')
   assert.match(rel,/noopener/);assert.match(rel,/noreferrer/)
   if(key==='earth')assert.equal(decodeURIComponent(href),'https://earth.google.com/web/search/48.86,2.35')
   else if(key==='esri')assert.equal(href,'https://www.arcgis.com/apps/mapviewer/index.html?center=2.35,48.86&level=13&marker=2.35,48.86')
   else{
    assert.equal(u.origin,'https://www.google.com')
    assert.equal(u.searchParams.get(key==='street'?'viewpoint':'center'),'48.86,2.35')
    assert.equal(u.searchParams.get('map_action'),key==='street'?'pano':'map')
    if(key==='satellite')assert.equal(u.searchParams.get('basemap'),'satellite')
    if(key==='traffic')assert.equal(u.searchParams.get('layer'),'traffic')
   }
  }
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
  const [dl]=await Promise.all([p.waitForEvent('download'),p.locator('#geo12Kml').press('Enter')])
  const xml=fs.readFileSync(await dl.path(),'utf8')
  await dl.delete()
  assert.match(xml,/<coordinates>2\.35000000,48\.86000000,0<\/coordinates>/)
  assert.doesNotMatch(xml,/Paris|NetworkLink|<href|<ExtendedData/i)

  // No pin, provider link or export until a person chooses between namesakes.
  const results=p.locator('#geo12Results button'),pin=p.locator('.sgPin')
  for(const name of ['London','Bandar Lampung','San Antonio']){
   await search.fill(name)
   await search.focus()
   await p.keyboard.down('Enter')
   await p.keyboard.down('Enter')
   await p.keyboard.up('Enter')
   assert.ok(await results.count()>1)
   assert.ok(await results.first().evaluate(el=>el.matches(':focus')))
   assert.equal(await pin.count(),0)
   assert.equal(await links.count(),0)
   assert.equal(await p.locator('#geo12Kml').count(),0)
   if(name==='Bandar Lampung'){
    const choices=await results.allInnerTexts()
    assert.equal(choices.length,2)
    assert.ok(choices.some(t=>t.includes('-5.45, 105.30')))
    assert.ok(choices.some(t=>t.includes('-5.43, 105.27')))
   }
   if(name!=='San Antonio'){
    await p.keyboard.press('Escape')
    assert.ok(await search.evaluate(el=>el.matches(':focus')))
    assert.equal(await results.count(),0)
   }
  }
  assert.match(await results.first().innerText(),/San Antonio.*Chile/)
  await p.keyboard.press('ArrowDown')
  assert.match(await p.locator('#geo12Results button:focus').innerText(),/San Antonio.*Texas/)
  await p.keyboard.press('Enter')
  assert.match(await pin.innerText(),/San Antonio.*Texas/)
  assert.equal(new URL(await links.first().getAttribute('href')).pathname.split('/').pop(),'29.42%2C-98.49')
  const [texas]=await Promise.all([p.waitForEvent('download'),p.locator('#geo12Kml').press('Enter')])
  assert.match(fs.readFileSync(await texas.path(),'utf8'),/<coordinates>-98\.49000000,29\.42000000,0<\/coordinates>/)
  await texas.delete()
  for(const [name,coords] of [['Washington DC','38.9, -77.01'],['Washington, D.C.','38.9, -77.01'],
    ['New York City','40.72, -74'],['NYC','40.72, -74'],['San Antonio Texas','29.42, -98.49']]){
   await search.fill(name)
   await search.press('Enter')
   assert.equal(await pin.locator('span').innerText(),coords)
  }
  assert.equal(viewerLoads,0)
  await p.evaluate(()=>{maps.destroy();maps.destroy()})
  assert.equal(await search.count(),0)
  for(const invalid of [app,viewer+'/path','http://public-map.invalid']){
   await p.evaluate(v=>{start(v)},invalid)
   await p.getByRole('button',{name:'Austin, Texas',exact:true}).click()
   assert.equal(await launch.count(),0)
  }
  await p.evaluate(v=>{start(v)},viewer)
  assert.equal(await search.count(),1)
  await search.fill('sao paulo')
  await search.press('Enter')
  assert.match(await p.locator('.sgPin').innerText(),/São Paulo/)
  assert.equal(viewerLoads,0)
  await launch.press('Enter')
  const frame=p.frameLocator('iframe')
  const msg=await frame.locator('body').evaluate(async()=>{
   for(let i=0;i<40&&!window.received.length;i++)await new Promise(r=>setTimeout(r,40))
   return window.received[0]
  })
  assert.deepEqual(msg,{channel:'Salus.PublicMap.1',type:'open',lat:-23.56,lon:-46.63})
  assert.equal(viewerLoads,1)
  await p.evaluate(()=>{window.allow=false})
  await search.waitFor({state:'detached'})
  assert.equal(await p.locator('iframe').count(),0)
  await p.evaluate(()=>{window.allow=true;start()})
  await p.getByRole('button',{name:'San Antonio, Texas',exact:true}).click()
  await links.first().evaluate(a=>{window.allow=false;a.click()})
  assert.equal(await links.count(),0)
  assert.equal(viewerLoads,1)
  assert.deepEqual(errors,[])
  console.log('PASS',width,'catalog, keyboard, disambiguation, aliases, URLs, KML, remount, isolated viewer and revoked access')
 }finally{await ctx.close()}
}
;(async()=>{
 const exe=process.env.CHROME_BIN
 const browser=await chromium.launch(exe?{executablePath:exe}:{})
 try{for(const w of [320,768,1366])await run(browser,w)}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
