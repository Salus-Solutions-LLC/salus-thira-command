// Read only. Verify the public service route apart from its search listing.
// A successful configuration read alone is insufficient to claim that the page changed.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium,devices}=require('playwright');
const d=JSON.parse(fs.readFileSync(path.join(__dirname,'store-category-description.json'),'utf8'));
assert.equal(d.slug,'all-products');
const site='https://www.salus.solutions';
const pages=['/category-page','/category/'+d.slug,'/product-page'];
(async()=>{
 const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{});
 const result=[];
 try{
  for(const url of pages)for(const width of [390,1366]){
   const viewport={width,height:870};
   const p=await b.newPage({...(width<600?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false});
   try{
    await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true));
    const resp=await p.goto(site+url,{waitUntil:'domcontentloaded',timeout:45000});
    assert.equal(resp.status(),200);
    await p.locator('.head .more:visible').first().waitFor({timeout:13000});
    await p.waitForTimeout(5800);
    const v=await p.evaluate(({raw,desc,preferred})=>{
      const read=doc=>{
       const m=key=>doc.querySelector('meta[name="'+key+'"]')?.content||'';
       const canonical=doc.querySelector('link[rel="canonical"]')?.getAttribute('href')||'';
       return {title:doc.title===preferred.title,description:m('description')===desc,canonical:canonical===preferred.canonical,robots:m('robots').split(/[, ]+/).includes(preferred.robots)};
      };
      const visible=e=>e.getClientRects().length&&e.getBoundingClientRect().height>0&&getComputedStyle(e).visibility!=='hidden';
      const sh=document.querySelector('#ss31,#salus-public-site')?.shadowRoot;
      const links=[...document.querySelectorAll('a[href]'),...sh?.querySelectorAll('a[href]')||[]];
      const route=links.some(n=>visible(n)&&n.origin===location.origin&&n.pathname==='/services');
      const empty=/this is your category description|no products here yet/i.test(document.body.innerText);
      const controls=[...document.querySelectorAll('button')].some(n=>visible(n)&&/add to cart|buy now/i.test(n.innerText));
      return {route,empty,controls,overflow:document.documentElement.scrollWidth-innerWidth,source:read(new DOMParser().parseFromString(raw,'text/html')),view:read(document)};
    },{raw:await resp.text(),desc:d.description,preferred:d.preferred});
    const content=v.route&&!v.empty&&!v.controls&&v.overflow<=1;
    const metadata=[v.source,v.view].every(x=>Object.values(x).every(Boolean));
    result.push({url,width,content,metadata,...v});
   }finally{await p.close()}
  }
 }finally{await b.close()}
 console.log(JSON.stringify(result));
 assert.equal(result.length,6);
 assert(result.every(r=>r.content),'Check the public service links, offer visibility and layout.');
 assert(result.every(r=>r.metadata),'Wix has not yet returned the configured search listing in both the response and rendered page.');
})().catch(e=>{console.error(e.message.slice(0,160));process.exitCode=1});
