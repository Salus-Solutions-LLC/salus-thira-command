// Synthetic, offline replacements model the native widget loading late.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const code=fs.readFileSync(path.join(__dirname,'navigation-31-r3.html'),'utf8').trim();
const focus=fs.readFileSync(path.join(__dirname,'return-navigation-r2.html'),'utf8').trim();
assert([code,focus].every(s=>Buffer.byteLength(s)<15000));
const engine=process.argv[2]||'chromium';
assert(['chromium','webkit','firefox'].includes(engine));
const bname=require('playwright')[engine];
const panel='<header><a class="brand"><img alt="" src="%LOGO%">Salus</a><button type="button" class="more" aria-expanded="false">Menu</button><div class="menu" id="allnav" hidden><input aria-label="Search"><div class="menuLinks"><a href="/services">Services</a></div><div id="noresult" hidden>None</div></div></header>';
const data={head:panel,logo:'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"></svg>',css:'.brand{display:inline-block}.menu[hidden]{display:none}'};
const src='<!doctype html><html><head><script>window.SSPublic20261217a='+JSON.stringify(data)+'</script>'+focus+code+'</head><body><div id="SCROLL_TO_TOP" tabindex="-1"></div><div id="SITE_CONTAINER"><main id="masterPage"><header id="SITE_HEADER">Site tools</header><article id="PAGES_CONTAINER"><h2>Our team</h2><button id="contact">Contact</button></article></main></div></body></html>';
(async()=>{
 const b=await bname.launch(engine==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{});
 let total=0;
 try{
  for(const width of [320,390,768,1366]){
   const p=await b.newPage({viewport:{width,height:800},serviceWorkers:'block',acceptDownloads:false});
   const errors=[];p.on('pageerror',err=>errors.push(err.name));p.setDefaultTimeout(3500);
   await p.route('**/*',r=>r.request().isNavigationRequest()?r.fulfill({status:200,contentType:'text/html',body:src}):r.abort());
   const replace=async()=>{
    await p.evaluate(()=>{
     const bar=document.querySelector('#SITE_HEADER'),fresh=bar.cloneNode(true);
     fresh.removeAttribute('data-original');bar.replaceWith(fresh);
     const old=document.querySelector('#PAGES_CONTAINER');old.replaceWith(old.cloneNode(true));
    });
    await p.waitForTimeout(115);
   };
   for(const addr of ['/group','/about','/services','/salintel','/']){
    await p.goto('https://www.salus.solutions'+addr);
    const nav=p.locator('#ss31'),btn=nav.locator('button.more'),input=nav.locator('#allnav input');
    await btn.waitFor();await btn.focus();await btn.press('Enter');await input.fill('ser');
    const original=await input.elementHandle();
    await replace();
    await p.locator('#SCROLL_TO_TOP').focus();
    await p.waitForTimeout(130);
    assert(await original.evaluate(e=>e.isConnected&&e.matches(':focus')&&e.value==='ser'));
    assert.equal(await btn.getAttribute('aria-expanded'),'true');
    await input.press('Escape');await replace();
    assert.equal(await btn.getAttribute('aria-expanded'),'false');
    assert(await btn.evaluate(e=>e.matches(':focus')));
    const tools=nav.locator('[aria-controls="SITE_HEADER"]');
    await tools.click();await replace();assert(await p.locator('#SITE_HEADER').isVisible());
    await tools.click();assert(await p.locator('#SITE_HEADER').isHidden());
    if(await nav.locator('.toc button').count()){
     await nav.locator('.toc button').first().click();
     assert(await p.locator('#PAGES_CONTAINER h2').evaluate(e=>e.matches(':focus')));
    }
    await p.evaluate(()=>{history.pushState({},'',location.pathname+'?view=full');dispatchEvent(new Event('popstate'))});
    await nav.waitFor({state:'detached'});assert(await p.locator('#SITE_HEADER').isVisible());
    await p.evaluate(()=>{history.pushState({},'','/group/one');dispatchEvent(new Event('popstate'))});
    await nav.waitFor({state:'visible'});assert.equal(await nav.count(),1);assert.equal(await btn.getAttribute('aria-expanded'),'false');
    await p.evaluate(()=>document.querySelector('#SITE_HEADER').remove());
    await nav.waitFor({state:'detached'});assert(await p.locator('#contact').isVisible());
    assert.deepEqual(errors,[]);total++;
   }
   for(const mode of ['tab','pointer','wheel','different','dialog','hide','history','other','route','repeated']) {
    await p.goto('https://www.salus.solutions/about');
    const nav=p.locator('#ss31'),btn=nav.locator('button.more'),input=nav.locator('#allnav input');
    await btn.waitFor();await btn.focus();await btn.press('Enter');await input.fill('ser');
    if(mode==='repeated'){
     await p.locator('#SCROLL_TO_TOP').focus();
     await p.waitForTimeout(140);
     assert(await input.evaluate(e=>e.matches(':focus')));
    }
    await p.evaluate(mode=>{
     if(mode==='tab')document.dispatchEvent(new KeyboardEvent('keydown',{key:'Tab',bubbles:true}));
     if(mode==='pointer'||mode==='wheel')document.body.dispatchEvent(new Event(mode==='pointer'?'pointerdown':mode,{bubbles:true}));
     if(mode==='dialog'||mode==='hide'){
      const d=document.createElement('dialog');d.open=true;d.textContent='Review';d.hidden=mode==='hide';document.body.append(d);
     }
     if(mode==='history')history.pushState({},'','/another-page');
     if(mode==='route')window.dispatchEvent(new Event('popstate'));
     document.getElementById(mode==='different'?'contact':'SCROLL_TO_TOP').focus();
     if(mode==='other')document.getElementById('contact').focus();
    },mode);
    await p.waitForTimeout(155);
    const target=await p.evaluate(()=>document.activeElement.id);
    assert.equal(target,mode==='hide'?'ss31':mode==='other'||mode==='different'?'contact':'SCROLL_TO_TOP',mode);
    assert.deepEqual(errors,[]);total++;
   }
   await p.close();
  }
 }finally{await b.close()}
 assert.equal(total,60);console.log(engine,total,'late page mount cases passed');
})().catch(e=>{console.error(e.stack?.slice(0,600));process.exitCode=1});