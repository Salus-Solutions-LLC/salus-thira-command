// Local page fixture. No catalog or account access is needed.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium}=require('playwright')
const input=name=>fs.readFileSync(path.join(__dirname,name),'utf8').trim().replace(/\r/g,'')
const code=input('catalog-choices-r2.html')
assert(Buffer.byteLength(code)<15000)
assert(!/fetch\(|localStorage|document\.cookie|\.submit\(|innerHTML|location\s*=|\.click\(/.test(code))
const site='https://www.salus.solutions'
const attr=s=>' data-hook="'+s+'"'
const hook=(s,t,tag='div')=>'<'+tag+attr(s)+'>'+t+'</'+tag+'>'
const intro='<section class="inner ssPanel"><h2>Looking for a Salus service?</h2><div class="ssPath"><a href="/services">Explore services →</a><a href="/level-1a-assessment">Level 1A assessment →</a></div></section>'
const title=hook('HeroDataHook.CategoryName','All Products','h1')
const crumb=hook('extended-gallery-breadcrumbs','Home / All Products')
const option=hook('category-option-0','All Products')
const aside=hook('extended-gallery-side-filters-container','Browse by'+option)
const empty=hook('EmptyCategoryDataHook.Root',hook('EmptyCategoryDataHook.Title','No products here yet...','h2')+hook('EmptyCategoryDataHook.Body','In the meantime, you can choose a different category to continue shopping.','p'),'header')
const count=hook('counter-sort-container',hook('ProductsCounterDataHook.Counter','0 products'))
const list=hook('product-list-container',count+empty)
const frame=hook('extended-gallery-app-root',hook('extended-gallery-app-container',title+list))
const base='<main>'+crumb+aside+frame+'</main>'
const settle=p=>p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(1))))))
const start='/category-page'
const cases=[[start,base,intro,true],[start+'/',base.replace(aside,''),intro,true],
 ...['/services','/contact','/cart-page','/checkout','/','/category-page?filter=one','/category-page?sort=price','/category-page/other'].map(route=>[route,base,intro]),
 [start,base,''],[start,base,intro.replace('/level-1a-assessment','/contact')],[start,base,intro.replace('/services','/')],
 [start,base.replace('0 products','1 product'),intro],[start,base.replace(title,title.replace('All Products','Training')),intro],
 [start,base.replace(option,option+hook('category-option-1','Another service')),intro],
 [start,base.replace(empty,'<p>Loading</p>'),intro],[start,base.replace(empty,empty+'<form></form>'),intro],
 [start,base.replace(empty,empty+hook('product-card','Training')),intro],
 [start,base.replace(empty,empty+hook('add-to-cart-button','Add to cart','button')),intro],
 [start,base.replace(list,list+list),intro],[start,base.replace('No products here yet...','Select a size'),intro],
 [start,base.replace('No products here yet...','<a href="/products">No products here yet...</a>'),intro],
 [start,base.replace(count,count.replace('0 products','0 products<input type="checkbox">')),intro]]
;(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.SALUS_TEST_CHROME})
 try{
  const p=await browser.newPage({serviceWorkers:'block'})
  let html=''
  await p.route('**/*',r=>r.request().url().startsWith(site+'/')?r.fulfill({contentType:'text/html',body:html}):r.abort())
  for(const [route,page,bar,ok=false] of cases){
   html='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Catalog</title></head><body><div id="ss31"></div>'+page+code+'</body></html>'
   await p.goto(site+route)
   if(ok){await settle(p);await settle(p)}
   await p.locator('#ss31').evaluate((el,markup)=>{el.attachShadow({mode:'open'}).innerHTML=markup},bar)
   await settle(p)
   const board=p.locator('#ss-catalog-choices')
   assert.equal(await board.count(),Number(ok),route)
   if(!ok){
    assert.equal(await p.locator('[data-ss-catalog]').count(),0)
    continue
   }
   assert.equal(await board.locator('a').count(),2)
   assert.equal(await p.locator('h1').textContent(),'Find a Salus service')
   assert.equal(await p.title(),'Catalog')
   const status=p.locator('[data-hook="ProductsCounterDataHook.Counter"]')
   await status.evaluate(n=>{n.firstChild.data='2 products'})
   await settle(p)
   assert.equal(await board.count(),0)
   assert.equal(await p.locator('h1').textContent(),'All Products')
   assert.equal(await p.locator('[data-ss-catalog]').count(),0)
   assert(await p.locator('.ssPath a').first().isVisible())
   await status.evaluate(n=>{n.firstChild.data='0 products'})
   await settle(p)
   assert.equal(await board.count(),1)
   await p.evaluate(()=>{history.replaceState(null,'','/category-page?filter=x');dispatchEvent(new PopStateEvent('popstate'))})
   await settle(p)
   assert.equal(await board.count(),0)
   assert.equal(await p.locator('h1').textContent(),'All Products')
   await p.evaluate(()=>{history.replaceState(null,'','/category-page');dispatchEvent(new PopStateEvent('popstate'))})
   await settle(p)
   assert.equal(await board.count(),1)
   await p.locator('.ssPath').evaluate(n=>n.remove())
   await settle(p)
   assert.equal(await board.count(),0)
  }
  console.log(cases.length,'layout, navigation and restoration cases passed')
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message,e.stack?.split('\n')[1]);process.exitCode=1})