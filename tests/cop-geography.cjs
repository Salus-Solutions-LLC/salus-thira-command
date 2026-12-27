const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const read=f=>fs.readFileSync(path.resolve(__dirname,'../static',f))
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined})
 try{
  for(const width of [390,768,1366]){
   const p=await browser.newPage({viewport:{width,height:820},offline:true})
   const leaked=[],errors=[]
   p.on('pageerror',err=>errors.push(err.message))
   await p.route('**/*',route=>{
    const url=route.request().url()
    if(url==='https://cop.invalid/')return route.fulfill({contentType:'text/html',body:'<main id="hero"></main>'})
    if(url==='https://cop.invalid/static/cop-land.svg')return route.fulfill({contentType:'image/svg+xml',body:read('cop-land.svg')})
    leaked.push(url);return route.abort()
   })
   await p.goto('https://cop.invalid/')
   await p.addStyleTag({content:read('cop-geography.css').toString()})
   for(const f of ['cop-public-maps.js','cop-geography.js'])await p.addScriptTag({content:read(f).toString()})
   await p.evaluate(()=>{
    window.ok=true
    window.records={see:{alerts:[{title:'Road closure',location:'San Antonio, Texas'},{title:'Unconfirmed report',location:'Springfield'}],
     engagements:[{title:'Exercise',location:'39.75, -104.99'}], operations:[{title:'Site visit',location:'39.75, -104.99'}],
     observations:[{title:'<img src=x>',location:'99, 900'}]},act:{decision_requests:[{title:'Response zone',cop_geometry:{type:'Polygon',visibility:'staff',coordinates:[[[-90,30],[-92,29],[-90,28],[-90,30]]]}}]},
     coordinate:{threads:[{subject:'Travel route',cop_geometry:{type:'LineString',visibility:'released',coordinates:[[4,48],[10,52]]}}]}}
    SalusGeography.mount(document.querySelector('main'),records,true,()=>ok)
   })
   assert.equal(await p.locator('.geo-row').count(),7)
   assert.equal(await p.locator('.geo-pins button').count(),4)
   assert.equal(await p.locator('.geo-list img').count(),0)
   assert.equal(await p.locator('.geo-frame path').count(),2)
   assert.equal(await p.evaluate(()=>document.body.scrollWidth<=innerWidth),true)
   await p.locator('.geo-row').filter({hasText:'Exercise'}).click()
   assert.equal(await p.locator('.geo-row[aria-pressed=true]').count(),1)
   await p.getByRole('button',{name:'World'}).click()
   if(process.env.COP_QA)await p.screenshot({path:path.join(process.env.COP_QA,'cop-'+width+'.png'),fullPage:true})
   await p.getByLabel('Location status').selectOption('missing')
   assert.equal(await p.locator('.geo-row').count(),2)
   await p.getByLabel('Location status').selectOption('')
   await p.evaluate(()=>SalusGeography.feeds([{name:'Public source',samples:[{title:'Source report',public_geometry:{type:'Point',coordinates:[130,-35]}}]}]))
   assert.equal(await p.locator('.geo-pins .public').count(),1)
   await p.evaluate(()=>SalusGeography.feeds([{key:'water',name:'Water',samples:[
      {title:'Reference test',public_geometry:{reference_type:'Point',coordinates:[-56,48],reference:'community'}},
      {title:'Ambiguous place'},{title:'Unknown',public_geometry:{reference_type:'Point',coordinates:[-56,48],reference:'unsupported'}}]}]))
   await p.getByLabel('Location status').selectOption('reference')
   assert.equal(await p.locator('.geo-pins .public.approx').count(),1)
   assert.equal(await p.locator('.geo-row').filter({hasText:'Approximate community reference'}).count(),1)
   await p.getByLabel('Location status').selectOption('missing')
   assert.equal(await p.locator('.geo-row').filter({hasText:'Confirm the service area'}).count(),2)
   await p.getByLabel('Location status').selectOption('')
   await p.evaluate(()=>SalusGeography.feeds([]))
   assert.equal(await p.locator('.geo-pins .public').count(),0)
   await p.evaluate(()=>{
    const engagements=Array.from({length:20},(_,i)=>({title:'No location '+i}))
    const map_remaining={engagements:[{title:'Later assignment',location:'38, -77'}]}
    SalusGeography.mount(document.querySelector('main'),{see:{engagements},map_remaining},true,()=>ok)
    SalusGeography.feeds([{name:'Fixture',samples:engagements,map_remaining:[
      {title:'Later public point',public_geometry:{type:'Point',coordinates:[-97,31]}},
      {title:'Later public unknown'}]}])
   })
   assert.equal(await p.locator('.geo-row').count(),43)
   assert.equal(await p.locator('.geo-pins button').count(),2)
   await p.getByLabel('Location status').selectOption('missing')
   assert.equal(await p.locator('.geo-row').count(),41)
   await p.evaluate(()=>SalusGeography.feeds([]))
   assert.equal(await p.locator('.geo-row').count(),20)
   await p.getByLabel('Location status').selectOption('')
   assert.equal(await p.locator('.geo-row').count(),21)
   await p.evaluate(()=>SalusGeography.mount(document.querySelector('main'),records,false,()=>ok))
   assert.equal(await p.locator('.geo-pins button').count(),1)
   await p.evaluate(()=>{window.ok=false})
   await p.locator('.cop-geo').waitFor({state:'detached',timeout:3000})
   assert.deepEqual(errors,[]);assert.deepEqual(leaked,[])
   console.log('PASS',width,'placement, grouping, routes, zones, missing, refresh, isolation, scope removal')
   await p.close()
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})