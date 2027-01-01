// Offline regression for the subscription portal when a published topic disappears.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const source=file=>fs.readFileSync(path.join(__dirname,'../templates',file),'utf8');
async function check(browser,org,width,mode){
 const context=await browser.newContext({viewport:{width,height:850},serviceWorkers:'block'});
 const p=await context.newPage();
 const saved=[],unexpected=[];
 const url='https://example.test/'+org;
 const topics=mode==='empty'?[]:[['current','Current'],['other','Another topic']];
 const previous={kinds:['news','alerts','materials'],topics:mode==='some'?['retired','current']:mode==='unchanged'?['current']:['retired'],frequency:'daily',paused:false,revision:3};
 const config={preview:false,topics,application:null};
 const html=source('subscription.html')+'<script>'+source('subscription.js').replace('__CONFIG__',JSON.stringify(config))+'</script></html>';
 await context.route('**/*',async r=>{
  const req=r.request();
  if(req.url()===url&&req.method()==='GET')return r.fulfill({contentType:'text/html',body:html});
  if(req.url()===url+'/verify'&&req.method()==='POST')return r.fulfill({json:{...previous,proof:'fixture'}});
  if(req.url()===url+'/save'&&req.method()==='POST'&&req.headers()['x-library-proof']==='fixture'){
   const v=req.postDataJSON();saved.push(v);return r.fulfill({json:{...v,revision:v.revision+1}});
  }
  unexpected.push(req.url());return r.abort();
 });
 try{
  await p.goto(url+'#test');
  await p.locator('#apply').waitFor({timeout:4000});
  const keep=['some','unchanged'].includes(mode);
  assert.equal(saved.length,0);
  assert.equal(p.url(),url);
  assert.equal(await p.isChecked('#alerts'),keep,mode+' alert selection');
  assert.equal(await p.isChecked('#materials'),keep);
  assert.equal(await p.isVisible('#topics'),mode!=='empty');
  assert.equal(await p.isChecked('#news'),true);
  assert.equal(await p.locator('#newsletter').isChecked(),false);
  assert.equal(await p.locator('#list input:checked').count(),Number(keep));
  assert.equal(await p.isVisible('#retired'),mode!=='unchanged');
  await p.check('#newsletter');
  assert.equal(await p.isVisible('#retired'),mode!=='unchanged');
  assert.equal(saved.length,0);
  await p.click('#apply');
  await p.waitForFunction(()=>document.querySelector('#notice').textContent.includes('saved'),null,{timeout:3500});
  assert.deepEqual(saved,[{...previous,kinds:keep?['newsletter',...previous.kinds]:['newsletter','news'],topics:keep?['current']:[]}]);
  assert.equal(await p.isVisible('#retired'),false);
  await p.click('#stop');
  await p.waitForFunction(()=>document.querySelector('#notice').textContent.includes('off'),null,{timeout:3500});
  assert.deepEqual(saved[1],{revision:4,paused:false,kinds:[],topics:[],frequency:'weekly'});
  assert.deepEqual(unexpected,[]);
 }finally{await context.close()}
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME});
 let count=0;
 try{
  for(const org of ['salus','hftp','infragard'])for(const width of [390,1366])for(const mode of ['empty','some','all','unchanged']){
   await check(browser,org,width,mode);count++;
  }
  console.log(count,'offline cases passed');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
