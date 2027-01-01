// Independent public navigation checks. No identity, enrollments or message delivery.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const {devices}=require('playwright');
const root='https://www.salus.solutions', dir=__dirname+'/';
const [engine,mode,tag]=process.argv.slice(2);
assert(['chromium','webkit','firefox'].includes(engine)&&['preview','live'].includes(mode)&&/^[a-z][a-z0-9]{0,12}$/.test(tag));
const read=n=>fs.readFileSync(path.join(dir,n),'utf8').trim().replace(/\r/g,'');
const old=read('course-and-discovery-guidance-r3b.html'), shell=read('../20261230/layouts-free-r6.html'), fresh=read('navigation-31-r3.html');
const oldControl=read('../20261231/navigation-fit.html'),control=read('return-navigation-r2.html');
const oldFoot=read('site-footer-r8.html'),cur=read('site-footer-r9.html'),fix=read('course-and-discovery-guidance-r4.html');
const files=[...fix.matchAll(/\['([a-f0-9-]{36})','([a-z-]+)'\]/g)].map(k=>'/discoverylibrary-old/'+k[1]);
assert.equal(files.length,3);assert([cur,fix].every(s=>Buffer.byteLength(s)<=15000));
const routes=['/group','/challenge-thanks',...files,'/groups','/group/airport-violence-and-recovery/about','/contact','/cart-page','/thank-you-page-1','/'];
const widths=engine==='webkit'?[375]:engine==='firefox'?[1440]:[390,1366];
const output=path.join(dir,'verify-'+mode+'-'+engine+'-'+tag+'.ndjson');
assert(!fs.existsSync(output));
const q=routes.flatMap((route,i)=>widths.map(w=>({route,i,w})));
const pw=require('playwright')[engine];
(async()=>{
 const b=await pw.launch(engine==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{});
 let failures=0,total=0;
 async function run(){
 while(q.length){
 const row=q.shift(),{route,i,w}=row,viewport={width:w,height:860},url=new URL(route,root).href;
 const p=await b.newPage({...(w<600?devices['iPhone 13']:{}),viewport,screen:viewport,acceptDownloads:false,serviceWorkers:'block',deviceScaleFactor:1,reducedMotion:'reduce'});
 try{
  let original;
  await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true));
  p.on('download',d=>d.cancel());
  if(mode==='preview')await p.route(url,async h=>{
    if(h.request().method()!=='GET')return h.abort();
    const source=await h.fetch(),doc=(await source.text()).replace(/\r/g,'');
    original=!doc.includes(control)&&doc.split(oldControl).length===2&&doc.split(oldFoot).length===2&&doc.split(shell).length===2&&!doc.includes(fresh)&&doc.split(old).length===2&&!doc.includes(fix)&&!doc.includes(cur);
    if(!original)return h.fulfill({response:source});
    return h.fulfill({response:source,body:doc.replace(oldControl,()=>control).replace(oldFoot,()=>cur).replace(old,()=>fix).replace(shell,()=>fresh)});
  });
  let r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:47000});
  row.status=r.status();if([429,503].includes(row.status))q.length=0;
  assert.equal(row.status,200);
  const versions=async response=>{
    const html=(await response.text()).replace(/\r/g,'');
    // The new return links include the original rules unchanged.
    assert(control.startsWith(oldControl)&&html.split(oldControl).length===2&&html.split(control).length===2&&!html.includes(oldFoot)&&!html.includes(shell)&&html.split(fresh).length===2,'header did not update');return [old,cur,fix].map(t=>html.split(t).length-1);
  };
  row.initial=await versions(r);
  if(mode==='live'&&row.initial.join()!=='0,1,1'){
    await p.waitForTimeout(1500);
    r=await p.reload({waitUntil:'domcontentloaded',timeout:47000});
    assert.equal(r.status(),200);
  }
  row.versions=await versions(r);
  assert.deepEqual(row.versions,[0,1,1]);
  if(mode==='preview')assert(original);
  const baseline=Date.now();
  await p.waitForTimeout(i===6?12900:4900);
  const marker={
    0:'[data-hook="group-not-found"]',1:'main[data-hook="thank-you-page"]',7:'#comp-lf15xkxo form',9:'main[data-hook="ThankYouPageAppDataHook.root"]'
  }[i];
  if(marker)await p.locator(marker).first().waitFor({state:'attached',timeout:13500}).catch(()=>{});
  await p.locator('[data-salus-footer] .end').first().waitFor({state:'attached',timeout:6500}).catch(()=>{});
  // Allow the native application to finish mounting. Preserve elapsed times and failures.
  const ready=async()=>p.evaluate(i=>{
    const root=(document.querySelector('#ss31')||document.querySelector('#salus-public-site'))?.shadowRoot;
    const shown=e=>!!(e?.getClientRects().length&&e.getBoundingClientRect().height>0&&getComputedStyle(e).visibility!=='hidden');
    const feet=[document.querySelector('footer#SITE_FOOTER'),root?.querySelector('footer.foot')].filter(shown);
    if(feet.length!==1||!feet[0].querySelector('[data-salus-footer]')?.shadowRoot?.querySelector('.end'))return false;
    if(i===0)return !!root?.querySelector('section[aria-label="Find a discussion by topic"] a[href="/groups"]');
    if(i===1)return !!root?.querySelector('section[aria-label="Check your enrollment"] h2[aria-level="1"]');
    if(i===7)return shown(document.querySelector('#comp-lf15xkxo form'));
    if(i===9)return !!root?.querySelector('section[aria-label="Verify your order"] h2[aria-level="1"]');
    return true;
  },i);
  row.firstReady=await ready();
  let consecutive=0;
  for(let n=0;n<40&&consecutive<3;n++){
    await p.waitForTimeout(300);
    consecutive=(await ready())?consecutive+1:0;
  }
  row.readyMs=Date.now()-baseline;row.stable=consecutive===3;
  assert(row.stable,'footer or public help not stable');
  if(i>=2&&i<=4)await p.locator('#TPASection_lf1h0grk [role=row] [role=cell] [title],#TPASection_lf1h0grk [data-hook^="item-wrapper-bottom-divider-"]').first().waitFor({state:'visible',timeout:12000}).catch(()=>{});
  await p.evaluate(()=>scrollTo(0,document.body.scrollHeight));await p.waitForTimeout(750);
  // The enrollment screen can remount after scrolling. Require the links and
  // the footer to settle again and check for an exposed false confirmation.
  if(i===1){
    const started=Date.now();
    row.reloads=0;row.falseConfirmations=0;let n=0;
    while(Date.now()-started<26000){
      const result=await p.evaluate(()=>{
        const app=document.querySelector('main#PAGES_CONTAINER main[data-hook="thank-you-page"]');
        if(!app)return 'loading';
        const isExample=/^ThanksforJoining·?0StepsGetStarted$/.test(app.textContent.replace(/\s+/g,''));
        return isExample&&app.getBoundingClientRect().height>0?'wrong':'ok';
      });
      if(result==='wrong')row.falseConfirmations++;
      const shown=result==='ok'&&await ready();
      if(!shown)row.reloads++;
      n=shown?n+1:0;
      if(n>=6&&Date.now()-baseline>15900)break;
      await p.waitForTimeout(250);
    }
    assert(n>=6,'enrollment view did not settle');
    assert.equal(row.falseConfirmations,0,'incorrect enrollment confirmation');
    row.settledAt=Date.now()-baseline;
  }
  row.layout=await p.evaluate(()=>{
    const root=(document.querySelector('#ss31')||document.querySelector('#salus-public-site'))?.shadowRoot;
    const shown=e=>!!(e?.getClientRects().length&&e.getBoundingClientRect().height>0&&getComputedStyle(e).visibility!=='hidden');
    const feet=[document.querySelector('footer#SITE_FOOTER'),root?.querySelector('footer.foot')].filter(shown);
    const fg=feet.map(e=>e.querySelector('[data-salus-footer]')?.shadowRoot);
    const group=root?.querySelector('section[aria-label="Find a discussion by topic"]');
    const help=root?.querySelector('section[aria-label="Check your enrollment"]');
    const links=e=>[...e?.querySelectorAll('a')||[]].filter(shown).map(t=>t.pathname).sort();
    const rows=[...document.querySelectorAll('#TPASection_lf1h0grk [data-hook^="item-wrapper-bottom-divider-"],#TPASection_lf1h0grk [role=row] [role=cell] [title]')].filter(shown);
    const bottom=feet[0]?.getBoundingClientRect().top;
    const tip=document.querySelector('[aria-label="Folder help"]');
    return {overflow:document.documentElement.scrollWidth-innerWidth,feet:feet.length,dated:fg.every(f=>f?.querySelector('.end')?.textContent.includes('© 2026–2027 Salus Solutions LLC')),form:!!document.querySelector('#comp-lf15xkxo form'),
     group:links(group),error:shown(document.querySelector('[data-hook="group-not-found"]')),help:links(help),empty:!!help?.textContent.includes('cannot confirm'),welcome:shown(document.querySelector('main[data-hook="thank-you-page"]')),
     rows:rows.length,clear:rows.every(x=>x.getBoundingClientRect().bottom<=bottom+1),tip:shown(tip),gap:rows.length?Math.round(bottom-Math.max(...rows.map(e=>e.getBoundingClientRect().bottom))):0,
     heading:root?.querySelector('section[aria-label="Check your enrollment"] h2')?.getAttribute('aria-level')};
  });
  const m=row.layout;
  assert.equal(m.feet,1,'footer');assert(m.dated,'current footer');assert(m.overflow<=1,'overflow');
  if(i===0){assert(!m.error);assert.deepEqual(m.group,['/discoverylibrary-old','/groups']);}
  else assert.deepEqual(m.group,[]);
  if(i===1){assert(!m.welcome&&m.empty&&m.heading==='1');assert.deepEqual(m.help,['/contact','/courses']);}
  else assert(!m.empty);
  if(i>=2&&i<=4)assert(m.rows>0&&m.clear&&!m.tip,'folder contents');
  if(i===7)assert(m.form,'contact form');
  if(i===9){
    const observe=()=>p.evaluate(()=>{
      const app=document.querySelector('main#PAGES_CONTAINER main[data-hook="ThankYouPageAppDataHook.root"]');
      const panel=(document.querySelector('#ss31')||document.querySelector('#salus-public-site'))?.shadowRoot.querySelector('section[aria-label="Verify your order"]');
      const page=document.querySelector('main#PAGES_CONTAINER');
      const empty=!!page&&!app&&!page.innerText.trim()&&!page.querySelector('main,h1,[aria-level="1"],form,input,button,select,textarea,[aria-live],[role=alert],[role=status],[aria-busy=true],[role=dialog],iframe');
      return {empty,sample:!!app&&app.querySelector('h1')?.textContent.trim()==='Thank you, Customer Name',
        shown:!!app?.getBoundingClientRect().height,primary:panel?.querySelector('h2')?.getAttribute('aria-level'),
        links:[...panel?.querySelectorAll('a')||[]].filter(t=>t.getClientRects().length).map(t=>t.pathname).sort(),
        safe:!!panel?.querySelector('p')?.textContent.includes('contact Salus before paying again'),
        outside:!!app?.querySelector('a[data-hook="ProductLineItemDataHook.Link"]')?.getClientRects().length}
    });
    row.states=[];
    for (const pause of [0,160,300,660,1100,2700,3900]){
      if(pause)await p.waitForTimeout(pause);
      const receipt=await observe();
      row.receipt=receipt;
      const state=receipt.empty?'empty':receipt.sample?'demo':'other';
      row.states.push(state);
      assert((receipt.empty||receipt.sample)&&!receipt.shown&&!receipt.outside&&receipt.safe&&receipt.primary==='1','unpopulated order guidance');
      assert.deepEqual(receipt.links,['/contact','/level-1a-assessment']);
    }
  }
  row.ok=true;
 }catch(e){row.error=e.name+' '+e.message.split('\n')[0].slice(0,85);failures++;}
 finally{
  row.at=new Date().toISOString();total++;
  fs.appendFileSync(output,JSON.stringify(row)+'\n');
  if(!row.ok)console.log(i,w,row.error);
  await p.close();
 }
 }
 }
 try{await Promise.all([run(),run()]);}finally{await b.close();}
 console.log(engine,mode,total-failures,'of',total);
 assert.equal(total,routes.length*widths.length);assert.equal(failures,0);
})().catch(e=>{console.error(e.message.slice(0,102));process.exitCode=1});
