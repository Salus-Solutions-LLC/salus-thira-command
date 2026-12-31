const {chromium,devices}=require('playwright');
const assert=require('node:assert/strict');
const source=require('node:fs').readFileSync(__dirname+'/commerce-landmarks-r1.html','utf8').trim();
const preview=process.argv.includes('--preview');
const site='https://www.salus.solutions';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']});
 try {
 for(const path of ['/cart-page','/challenge-thanks','/thank-you-page-1','/services']){
 await Promise.all([390,1366].map(async width=>{
 const p=await browser.newPage({...(width===390?devices['iPhone 13']:{}),viewport:{width,height:860},deviceScaleFactor:1,acceptDownloads:false,serviceWorkers:'block'});
 try {
 await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true));
 const res=await p.goto(site+path,{waitUntil:'domcontentloaded',timeout:65000});
 assert.equal(res.status(),200);
 if(!preview)assert.ok((await res.text()).replace(/\r/g,'').includes(source));
 const root=p.locator('main#PAGES_CONTAINER');
 await root.waitFor({state:'attached'});
 if(path!=='/services')await root.locator('main[data-hook]').first().waitFor({state:'attached',timeout:45000});
 await p.waitForTimeout(2500);
 const state=()=>root.evaluate(e=>[...e.querySelectorAll('main,a,button,input,select,textarea,[tabindex]')].map(n=>[n.tagName,n.tabIndex,n.getAttribute('aria-label'),n.getAttribute('href'),n.disabled,n.offsetWidth,n.offsetHeight]));
 const before=await state();
 if(preview)await p.addScriptTag({content:source.slice(8,-9)});
 await p.waitForTimeout(500);
 assert.equal(await p.getByRole('main').count(),1);
 assert.equal(await root.evaluate(e=>e.getAttribute('role')),null);
 const groups=await root.locator('main[role=group]').count();
 assert.equal(groups,path==='/services'?0:path==='/cart-page'?2:1);
 if(preview)assert.deepEqual(await state(),before);
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
 console.log(JSON.stringify({path,width,groups,preview,at:new Date().toISOString()}));
 }finally{await p.close()}
 }));
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e.name,e.message.slice(0,140),e.stack.split('\n').filter(x=>x.includes('.cjs:')).slice(0,1));process.exitCode=1});
