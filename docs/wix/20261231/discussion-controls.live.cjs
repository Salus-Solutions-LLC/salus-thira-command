const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/discussion-controls.html','utf8').trim();
const preview=process.argv.includes('--preview');
const paths=['/group/discovery-library-all-topics/discussion','/group/airport-violence-and-recovery/discussion','/group/discovery-library-all-topics/about','/about'];
(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']});
 try{for(const path of paths)await Promise.all([390,1366].map(async width=>{
  const viewport={width,height:880};
  const p=await b.newPage({...(width===390?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block'});
  try{
   const res=await p.goto('https://www.salus.solutions'+path,{waitUntil:'domcontentloaded',timeout:60000});
   assert.equal(res.status(),200);
   if(preview)await p.addScriptTag({content:src.slice(8,-9)});
   else assert.ok((await res.text()).replace(/\r/g,'').includes(src));
   await p.waitForTimeout(6500);
   if(path==='/about'){
    assert.equal(await p.locator('[aria-label="Your Video Title Video Player"]:has(video)').count(),0);
    assert.equal(await p.locator('[aria-label="About Salus Solutions video"]:has(video)').count(),1);
   }else{
    const actions=p.locator('[data-hook=group-page] :is(a[data-salus-request=all],button[data-is-pending=false]):visible').filter({hasText:/^(join|request to join|request access to all topics)$/i});
    assert.equal(await actions.count(),1);
    if(path.includes('airport-'))assert.equal(await actions.getAttribute('href'),'/group/discovery-library-all-topics/about');
    await actions.focus();
    assert.ok(await actions.evaluate(n=>n.matches(':focus')&&n.clientWidth>=n.scrollWidth-1&&n.offsetHeight>=44));
   }
   console.log(path,width,'passed');
  }finally{await p.close()}
 }))}finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,155));process.exitCode=1});
