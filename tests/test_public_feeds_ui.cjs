const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const inventory = JSON.parse(execFileSync(process.env.PYTHON || 'python', ['-c',
  'from priority_feeds import FEEDS;import json;print(json.dumps([dict(key=k,**v._asdict()) for k,v in FEEDS.items()]))']));
const rows = inventory.map((f,i)=>({...f,allowed:i!==2,status:['Retrieved','Failed','Disabled'][i]||'Retrieved',
  count:1,attempt:i===2?0:1797721200,success:i===2?0:1797721200,
  history:i===2?[]:[{when:1797721200,count:1}],due:f.key==='usgs',paused:false,revision:1,
  error:i===1?'Publisher restriction':'',samples:i===2?[]:[{title:'<img src=x>synthetic',detail:'Review',published:'2026-12-19T21:30:00Z'}]}));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
 for(const width of [1440,390]){
  const page=await browser.newPage({viewport:{width,height:960}});
  await page.route('**/*',route=>route.abort());
  await page.setContent('<html><meta charset="utf-8"><body><main id="content"></main></body></html>');
  for(const path of ['static/styles.css','static/public-feeds.css']) await page.addStyleTag({path});
  await page.evaluate(rows=>{
    window.SalusDiscovery={allowed:()=>true};
    window.currentView='public_feeds';window.accessState={};
    window.esc=v=>{let e=document.createElement('div');e.textContent=String(v);return e.innerHTML};
    window.api=async (url,opts)=>{
      if(opts){
        let cmd=JSON.parse(opts.body);
        let row=rows.find(r=>url.endsWith('/'+r.key));
        row.status=cmd.action==='pause'?'Paused':'Retrieved';row.paused=row.status==='Paused'
      }
      return {rows,as_of:1797721200,worker_permitted:false}
    }
  },rows);
  await page.addScriptTag({path:'static/public-feeds.js'});
  await page.evaluate(()=>SalusFeeds.open());
  assert.equal(await page.locator('article').count(),34);
  assert.equal(await page.locator('article img').count(),0);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('article')].every(e=>e.scrollWidth<=e.clientWidth+1)));
  assert.equal(await page.getByText('19-12-2026 21:30 UTC',{exact:true}).count(),33);
  if(process.env.PREVIEW_DIR){
    await page.evaluate(()=>{
      const banner=document.createElement('div');
      banner.textContent='Development preview · Simulated statuses and dates';
      banner.style.cssText='background:#254965;color:white;font:16px Arial;padding:12px;text-align:center';
      document.body.prepend(banner);
    });
    await page.screenshot({path:process.env.PREVIEW_DIR+'/public-feeds-'+width+'.png',fullPage:true});
    await page.screenshot({path:process.env.PREVIEW_DIR+'/top-'+width+'.png'});
  }
  await page.fill('input','Analyst review required');
  assert.equal(await page.locator('article').count(),8);
  await page.fill('input','USGS');
  assert.equal(await page.locator('article').count(),1);
  await page.click('button[data-action=pause]');
  await page.waitForSelector('button[data-action=resume]',{timeout:2500});
  await page.click('button[data-action=resume]');
  await page.fill('input','');
  await page.selectOption('select',{label:'Needs attention'});
  assert.equal(await page.locator('article').count(),1);
  await page.evaluate(()=>{SalusDiscovery.allowed=()=>false;SalusFeeds.navigation()});
  assert.equal(await page.locator('article').count(),0);
  await page.evaluate(async()=>{
    window.SalusDiscovery.allowed=()=>true;
    window.currentView='common_operating_picture';
    window.workspaceState={role:'System Administrator',experience:'Salus Personnel'};
    await SalusFeeds.cop();
  });
  assert.equal(await page.locator('.feed-cop article').count(),34);
  assert.equal(await page.locator('.feed-cop article').filter({hasText:'Analyst review required'}).count(),8);
  assert.equal(await page.locator('.feed-cop img').count(),0);
  assert.equal(await page.locator('.feed-cop article').filter({hasText:'synthetic'}).count(),32);
  assert.equal(await page.locator('.feed-cop button').count(),2);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  if(process.env.PREVIEW_DIR)
    await page.screenshot({path:process.env.PREVIEW_DIR+'/cop-preview-'+width+'.png'});
  await page.evaluate(async()=>{
    const original=window.api;
    window.api=async (...args)=>{
      const data=await original(...args);
      data.rows.forEach(r=>r.stale=true);
      return data;
    };
    await SalusFeeds.cop();
  });
  assert.equal(await page.locator('.feed-cop article').filter({hasText:'synthetic'}).count(),0);
  await page.evaluate(async()=>{
    window.api=async()=>{throw new Error('denied')};
    await SalusFeeds.cop();
  });
  assert.equal(await page.locator('.feed-cop article').count(),0);
  await page.evaluate(async()=>{
    window.SalusGeography={feeds:records=>window.shown=records.length};
    window.api=async()=>({as_of:1000,rows:[{allowed:true,name:'Sample',minutes:1,
      count:25,samples:[],success:881,status:'Retrieved'}]});
    await SalusFeeds.cop();
  });
  assert.equal(await page.evaluate(()=>shown),1);
  assert.match(await page.locator('.feed-cop [role=status]').innerText(),/25 reports lack/);
  await page.waitForFunction(()=>shown===0,null,{timeout:3500});
  assert.match(await page.locator('.feed-cop article').innerText(),/Overdue/);
  await page.evaluate(async()=>{
    window.api=()=>new Promise(resolve=>window.finishFeed=resolve);
    const pending=SalusFeeds.cop();
    SalusDiscovery.allowed=()=>false;
    SalusFeeds.navigation();
    window.finishFeed({rows:[]});
    await pending;
    window.workspaceState.experience='Protected Member';
    await SalusFeeds.cop();
  });
  assert.equal(await page.locator('.feed-cop').count(),0);
  console.log('passed',width);
  await page.close()
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
