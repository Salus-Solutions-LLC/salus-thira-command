const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/topic-access-r1.html','utf8').trim();
const preview=process.argv.includes('--preview');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME});
 try {
 for (const width of [1366,390,320,1024]){
 const p=await browser.newPage({...(width<600?devices['iPhone 13']:{}),viewport:{width,height:880},screen:{width,height:880},deviceScaleFactor:1});
 const response=await p.goto('https://www.salus.solutions/groups',{waitUntil:'domcontentloaded',timeout:60000});
 assert.equal(response.status(),200);
 if(preview)await p.addScriptTag({content:src.slice(8,-9)});
 else assert.ok((await response.text()).replace(/\r/g,'').includes(src));
 await p.waitForTimeout(7000);
 const link=p.locator('[data-topic-access]');
 if(process.env.SALUS_PREVIEW_DIR)await p.screenshot({path:process.env.SALUS_PREVIEW_DIR+'/topics-'+width+'.jpg'});
 await link.waitFor({state:'visible',timeout:5000});
 assert.equal(await link.getAttribute('href'),'/group/discovery-library-all-topics/about');
 await link.focus();
 assert.ok(await link.evaluate(e=>e.matches(':focus')&&e.scrollWidth<=e.clientWidth+1&&e.offsetHeight>=44));
 if(width<600)await p.getByText('Group List',{exact:true}).click();
 await p.locator('[data-hook=list-item-text-title]').first().waitFor({state:'visible',timeout:10000});
 await p.waitForTimeout(750);
 if(process.env.SALUS_PREVIEW_DIR)await p.screenshot({path:process.env.SALUS_PREVIEW_DIR+'/topics-list-'+width+'.jpg'});
 const counts=await p.evaluate(()=>[document.documentElement.scrollWidth-innerWidth,document.querySelectorAll('a[data-salus-request]').length,Array.from(document.querySelectorAll('[data-hook=group-list-item] a[data-salus-request],[data-hook=group-list-item] button[data-salus-all-link]')).filter(e=>e.offsetWidth).length]);
 console.log(width,counts);
 assert.ok(counts[0]<=1&&counts[1]>0);
 assert.equal(counts[2],0);
 const action=width<600?p.locator('[data-list-access]'):link;
 await action.waitFor({state:'visible',timeout:3000});
 assert.ok(await action.evaluate(e=>[e,...document.querySelectorAll('[data-salus-topics] [data-hook=list-item-text-title]')].every(n=>{const r=n.getBoundingClientRect();return r.left>=visualViewport.offsetLeft-1&&r.right<=visualViewport.offsetLeft+visualViewport.width+1&&n.scrollWidth<=n.clientWidth+1})));
 assert.equal(await action.getAttribute('href'),'/group/discovery-library-all-topics/about');
 await p.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message.slice(0,160));process.exitCode=1});
