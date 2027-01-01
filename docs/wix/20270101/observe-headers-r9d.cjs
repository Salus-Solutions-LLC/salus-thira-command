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
const output=path.join(dir,'observe-'+mode+'-'+engine+'-'+tag+'.ndjson');
assert(!fs.existsSync(output));
const q=routes.flatMap((route,i)=>widths.map(w=>({route,i,w}))).filter(x=>[0,5].includes(x.i));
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
  await p.addInitScript(()=>{
   if(window.top!==window)return;
   const ids=new WeakMap();let counter=0,last='',raf=0;
   const version=e=> {if(!e)return 0;if(!ids.has(e))ids.set(e,++counter);return ids.get(e)};
   const timeline=[];window.__reviewPublicTrace=timeline;
   const measure=()=>{
    const s=document.getElementById('ss31'),a=document.getElementById('salus-public-site'),root=(s||a)?.shadowRoot;
    const box=document.querySelector('#comp-mxs6uurc [data-hook="group-not-found"]');
    const panel=root?.querySelector('section[aria-label="Find a discussion by topic"] .ssPath');
    const footer=document.querySelector('footer#SITE_FOOTER')||root?.querySelector('footer.foot');
    const obj=[s,a,document.getElementById('SITE_CONTAINER'),document.getElementById('SITE_HEADER'),panel,panel?.querySelector('a[href="/groups"]'),box,box?.querySelector('[data-hook="action"] a'),footer,footer?.querySelector('[data-salus-footer]')].map(version);
    obj.push(+(!!box?.hasAttribute('data-salus-group-index')),+!!footer?.getClientRects().length);
    const code=obj.join();if(last!==code&&timeline.length<110)timeline.push([Math.round(performance.now()),...obj]);last=code;
    if(performance.now()<30000)requestAnimationFrame(measure);
   };requestAnimationFrame(measure);
  });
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
  const measure=()=>p.evaluate(()=>{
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
    const shell=document.querySelector('#ss31,#salus-public-site');
    const info=(e)=>e?{y:Math.round(e.getBoundingClientRect().y),h:Math.round(e.getBoundingClientRect().height),show:shown(e),vis:getComputedStyle(e).visibility,display:getComputedStyle(e).display,opacity:getComputedStyle(e).opacity}:null;
    return {frame:Math.round(performance.now()),path:location.pathname,ready:document.readyState,scroll:Math.round(scrollY),height:document.documentElement.scrollHeight,native:info(document.querySelector('footer#SITE_FOOTER')),second:info(root?.querySelector('footer.foot')),shell:info(shell),helpbox:info(group),connected:!!root?.host.isConnected,
      overflow:document.documentElement.scrollWidth-innerWidth,feet:feet.length,dated:fg.every(f=>f?.querySelector('.end')?.textContent.includes('© 2026–2027 Salus Solutions LLC')),form:!!document.querySelector('#comp-lf15xkxo form'),
     group:links(group),error:shown(document.querySelector('[data-hook="group-not-found"]')),help:links(help),empty:!!help?.textContent.includes('cannot confirm'),welcome:shown(document.querySelector('main[data-hook="thank-you-page"]')),
     rows:rows.length,clear:rows.every(x=>x.getBoundingClientRect().bottom<=bottom+1),tip:shown(tip),gap:rows.length?Math.round(bottom-Math.max(...rows.map(e=>e.getBoundingClientRect().bottom))):0,
     heading:root?.querySelector('section[aria-label="Check your enrollment"] h2')?.getAttribute('aria-level')};
  });

 row.samples=[];row.unique=[];const start=Date.now();
 const snap=async(at)=>{
   const v=await measure();const pass=v.feet===1&&v.dated&&v.overflow<=1&&(i===5||!v.error&&v.group.join()==='/discoverylibrary-old,/groups')
   const idx=row.samples.length
   row.samples.push({time:Date.now()-start,at,pass,...v})
   if(!idx||row.samples[idx-1].pass!==pass||at!==row.samples[idx-1].at){
     row.unique.push([idx,Date.now()-start,pass,at])
     if(!pass&&idx&&row.samples[idx-1].pass)await p.screenshot({path:path.join(dir,'case-'+engine+'-'+tag+'-'+i+'-'+w+'-'+idx+'.jpg'),quality:76});
   }
 }
 const follow=async(ms,what)=>{let started=Date.now();do{await snap(what);await p.waitForTimeout(175)}while(Date.now()-started<ms)};
 await follow(7900,'load');
 await p.evaluate(()=>scrollTo(0,document.body.scrollHeight));
 await follow(1100,'scroll');
 await p.evaluate(()=>scrollTo(0,document.body.scrollHeight));await follow(1300,'again')
 await p.evaluate(()=>scrollTo(0,0));await follow(1500,'top');
 await p.evaluate(()=>scrollTo(0,document.body.scrollHeight));await follow(1600,'end');
 await p.screenshot({path:path.join(dir,'case-'+engine+'-'+tag+'-'+i+'-'+w+'-end.jpg'),quality:80})
 row.events=await p.evaluate(()=>window.__reviewPublicTrace);const hasSecond=row.events.filter(e=>e[5]&&e[6]).map(e=>e[6]);
 row.shellIds=[...new Set(row.events.map(e=>e[1]).filter(Boolean))];
 row.linkIds=[...new Set(hasSecond)];
 row.ok=row.samples.slice(-6).every(a=>a.pass)&&row.shellIds.length===1&&(i===5||row.linkIds.length===1);row.loss=row.unique.filter((t,id)=>id&&!t[2]&&row.unique[id-1][2]).length;
 row.ok=row.ok&&row.loss===0;console.log(i,w,row.samples.length,row.ok,row.loss);
 if(!row.ok) failures++;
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
 assert.equal(total,2*widths.length);assert.equal(failures,0);
})().catch(e=>{console.error(e.message.slice(0,102));process.exitCode=1});
