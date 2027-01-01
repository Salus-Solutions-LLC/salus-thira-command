// Use a synthetic page only. This test does not sign in, enroll, open a document or send any request to Salus.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const patch=fs.readFileSync(path.join(__dirname,'course-and-discovery-guidance-r4.html'),'utf8');
const site='https://www.salus.solutions';
const help='<section aria-label="Check your enrollment"><h2>Check your enrollment</h2><p>Use the program link in your confirmation email. A blank program or a zero step count here does not confirm enrollment.</p><a href="/courses">View courses</a><a href="/contact">Ask about your program</a></section>';
const opt='<main id="PAGES_CONTAINER"><main data-hook="thank-you-page"><h1 data-hook="thank-you-page-title">Thanks for Joining</h1><h2 data-hook="thank-you-page-content-title"></h2><p data-hook="thank-you-page-text-summary"> · 0 Steps</p><button data-hook="thank-you-page-cta">Get Started</button></main></main>';
const html=(body,advice)=>'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Course fixture</title><div id="ss31"></div><script>document.querySelector("#ss31").attachShadow({mode:"open"}).innerHTML='+JSON.stringify(advice)+'</script>'+body+patch;
const root='main[data-hook="thank-you-page"]';
const slug='/challenge-thanks';
const trials=[
 ['Missing program', slug,opt,help,true],
 ['Application context',slug+'?id=exercise',opt,help,false],
 ['Hash',slug+'#exercise',opt,help,false],
 ['One step',slug,opt.replace('0 Steps','1 Step'),help,false],
 ['Valid program',slug,opt.replace('</h2>','Training</h2>').replace('0 Steps','8 Steps'),help,false],
 ['Named program',slug,opt.replace('</h2>','Training</h2>'),help,false],
 ['Progress',slug,opt.replace('</button>','</button><span role="status">Loading</span>'),help,false],
 ['Error',slug,opt.replace('</button>','</button><span role="alert">Please sign in</span>'),help,false],
 ['Other control',slug,opt.replace('</button>','</button><a href="/help">Help</a>'),help,false],
 ['Other copy',slug,opt.replace('Get Started','Continue'),help,false],
 ['Help unavailable',slug,opt,'',false],
 ['Contact missing',slug,opt,help.replace('/contact','/other'),false],
 ['Cart','/cart-page',opt,help,false],
 ['Order','/thank-you-page-1',opt,help,false],
 ['Payment','/challenge-payment',opt,help,false],
 ['Courses','/courses',opt,help,false]
];
(async()=>{
 const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{});
 let checks=0;
 try{
 for(const width of [320,390,768,1366]){
  const p=await b.newPage({viewport:{width,height:830},serviceWorkers:'block'});
  let payload='';
  await p.route('**/*',r=>r.request().isNavigationRequest()&&r.request().method()==='GET'&&new URL(r.request().url()).origin===site?r.fulfill({contentType:'text/html',body:payload}):r.abort());
  for(const [name,route,body,advice,hide]of trials){
    payload=html(body,advice);
    await p.goto(site+route);
    await p.waitForTimeout(80);
    assert.equal(await p.locator(root).isHidden(),hide,name);
    assert.equal(await p.locator('a[href="/contact"]').isVisible(),advice.includes('href="/contact"'));
    if(hide){
      const axs=await p.context().newCDPSession(p)
      const h=(await axs.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.role.value==='heading').map(x=>[x.name.value,x.properties.find(t=>t.name==='level')?.value.value])
      await axs.detach()
      assert.deepEqual(h,[['Check your enrollment',1]]);
      assert.match(await p.locator('#ss31 p').innerText(),/cannot confirm/);
      // Simulate Wix replacing its program view before a new animation frame.
      const changes=await p.evaluate(async ({root,opt})=>{
        const frame=window.requestAnimationFrame, app=()=>document.querySelector(root);
        const state=()=>[app()?.hidden,document.querySelector('#ss31').shadowRoot.querySelector('h2').getAttribute('aria-level')];
        try {
          window.requestAnimationFrame=()=>0;
          const events=[];
          const html=new DOMParser().parseFromString(opt,'text/html').querySelector(root).outerHTML;
          app().outerHTML=html;
          await Promise.resolve();events.push(state());
          app().querySelector('h2').textContent='A confirmed course';
          await Promise.resolve();events.push(state());
          app().outerHTML=html;
          await Promise.resolve();events.push(state());
          app().insertAdjacentHTML('beforeend','<p role="alert">Retry</p>');
          await Promise.resolve();events.push(state());
          app().querySelector('[role=alert]').remove();
          await Promise.resolve();events.push(state());
          return events;
        } finally {window.requestAnimationFrame=frame}
      },{root,opt});
      assert.deepEqual(changes,[[true,'1'],[false,null],[true,'1'],[false,null],[true,'1']]);
      checks++;
      await p.locator(root+' h2').evaluate(e=>e.textContent='Training');
      await p.locator(root).waitFor({state:'visible',timeout:900});
      assert.equal(await p.locator(root+' button').isEnabled(),true);
      assert.match(await p.locator('#ss31 p').innerText(),/^Use the program/);
      await p.locator(root+' h2').evaluate(e=>e.textContent='');
      await p.locator(root).waitFor({state:'hidden',timeout:900});
      await p.evaluate(()=>{history.pushState({},'', '/courses');dispatchEvent(new Event('popstate'))});
      await p.locator(root).waitFor({state:'visible',timeout:900});
      assert.equal(await p.locator('#ss31 h2').getAttribute('aria-level'),null);
    }
    checks++;
  }
  // This is the literal unpopulated provider demonstration. An actual record, however similar, must remain intact.
  const receiptRoute='/thank-you-page-1';
  const receiptApp='main[data-hook="ThankYouPageAppDataHook.root"]';
  const retail='<section aria-label="Verify your order"><h2>Verify your order</h2><p>Check your confirmation email for your order number and next steps. A page showing “Customer Name” or “Product Name” is a sample and does not confirm a purchase.</p><a href="/contact">Get order support</a><a href="/level-1a-assessment">Review Level 1A coverage</a></section>';
  const sample='<main id="PAGES_CONTAINER"><main data-hook="ThankYouPageAppDataHook.root"><h1 data-hook="HeaderDataHook.titleHtmlTag">Thank you, Customer Name</h1>'+"You'llreceiveaconfirmationemailsoon.Ordernumber:10000<a href=\"https://example.invalid/\" data-hook=\"ProductLineItemDataHook.Link\">Product Name</a>$0.00Productoption1Productoption2Productoption3Qty:1NoteYourcustomer'snotewillshowhere.Subtotal$0.00DeliveryFreeTotal:$10.00DeliveryaddressCustomerNameCity,NYZip,CountryPhonenumber3-5BusinessDaysBillingaddressCustomerNamePhonenumber"+'<a data-hook="ContinueBrowsingDataHook.link" href="/">Continue Browsing</a></main></main>';
  const receipts=[
    [sample,retail,receiptRoute,true],
    [sample,retail,receiptRoute+'?id=example',false],
    [sample,retail,receiptRoute+'#order',false],
    [sample,retail,'/checkout',false],
    [sample,retail,'/cart-page',false],
    [sample,retail,'/pricing-plans',false],
    [sample,'',receiptRoute,false],
    [sample,retail.replace('/contact','/help'),receiptRoute,false],
    [sample,retail.replace('/level-1a-assessment','/other'),receiptRoute,false],
    ...[['Customer Name','Buyer'],['10000','10001'],['Product Name','Product'],['$10.00','$12.00'],['Qty:1','Qty:2'],['10000','10000Pending'],['https://example.invalid/','/'],['href="/"','href="/orders"'],['<h1','<form></form><h1'],['<h1','<div role="alert"></div><h1'],['<h1','<a href="/help"></a><h1'],['<h1','<input><h1'],['<h1','<button></button><h1'],['<h1','<p aria-live="polite"></p><h1'],['<h1','<div aria-busy="true"></div><h1']].map(([a,b])=>[sample.replace(a,b),retail,receiptRoute,false])
  ];
  for(const [markup,tip,route,blank]of receipts){
    payload=html(markup,tip);
    await p.goto(site+route);
    await p.waitForTimeout(90);
    const app=p.locator(receiptApp);
    assert.equal(await app.isHidden(),blank,'receipt case '+checks);
    assert.equal(await p.locator('#ss31 a[href="/contact"]').isVisible(),tip.includes('href="/contact"'));
    if(blank){
      const h=p.locator('#ss31 h2');
      assert.equal(await h.getAttribute('aria-level'),'1');
      assert.match(await p.locator('#ss31 p').innerText(),/before paying again/);
      const product=app.locator('a').first();
      await product.evaluate(e=>e.setAttribute('href','/'));
      await app.waitFor({state:'visible',timeout:1100});
      assert.equal(await h.getAttribute('aria-level'),null);
      await product.evaluate(e=>e.setAttribute('href','https://example.invalid/'));
      await app.waitFor({state:'hidden',timeout:1100});
      await app.locator('h1').evaluate(e=>e.textContent='Order updated');
      await app.waitFor({state:'visible',timeout:1100});
      assert.match(await p.locator('#ss31 p').innerText(),/^Check your confirmation email/);
      assert.equal(await h.getAttribute('aria-level'),null);
      await app.locator('h1').evaluate(e=>e.textContent='Thank you, Customer Name');
      await app.waitFor({state:'hidden',timeout:1100});
      await p.evaluate(()=>{history.pushState({},'', '/checkout');dispatchEvent(new Event('popstate'))});
      await app.waitFor({state:'visible',timeout:1100});
      assert.equal(await h.getAttribute('aria-level'),null);
    }
    checks++;
  }
  // Wix unmounts the exact sample during hydration, then inserts a
  // replacement. A new order, error, or controls must take precedence.
  for(const [stub,url,alone]of [
    ['',receiptRoute,true],
    ['',receiptRoute+'?id=new',false],
    ['',receiptRoute+'#checkout',false],
    ['<h1>Your order</h1>',receiptRoute,false],
    ['<p>Order received</p>',receiptRoute,false],
    ['<div role="alert">Sign in</div>',receiptRoute,false],
    ['<div role="status"></div>',receiptRoute,false],
    ['<div aria-busy="true"></div>',receiptRoute,false],
    ['<form></form>',receiptRoute,false],
    ['<input>',receiptRoute,false],
    ['<button>Refresh</button>',receiptRoute,false],
    ['<main></main>',receiptRoute,false],
    ['<iframe title="placeholder"></iframe>',receiptRoute,false],
    ['<div aria-live="polite"></div>',receiptRoute,false],
    ['<div role="dialog"></div>',receiptRoute,false]
  ]){
    payload=html('<main id="PAGES_CONTAINER">'+stub+'</main>',retail);
    await p.goto(site+url);await p.waitForTimeout(115);
    const h=p.locator('#ss31 h2'),copy=p.locator('#ss31 p');
    assert.equal(await h.getAttribute('aria-level'),alone?'1':null,'bare help '+checks);
    assert.equal((await copy.innerText()).includes('before paying again'),alone);
    if(alone){
      const sampleHTML=sample.slice(sample.indexOf('<main data-'),-7);
      const mount=markup=>p.locator('#PAGES_CONTAINER').evaluate((e,s)=>{e.innerHTML=s},markup);
      // Capture the state between a DOM change and the next paint, including when the
      // browser does not give the page a new animation frame.
      const changed=await p.locator('#PAGES_CONTAINER').evaluate(async(e,s)=>{
        const list=[], panel=document.querySelector('#ss31').shadowRoot;
        const frame=window.requestAnimationFrame;
        window.requestAnimationFrame=()=>123;
        try{
          for(const html of [s,'',s,s.replace('Customer Name','Fictional buyer'),'<form><button>Retry</button></form>','']){
            e.innerHTML=html;
            await Promise.resolve();
            await Promise.resolve();
            const heading=panel.querySelector('h2'),text=panel.querySelector('p').innerText;
            list.push([heading.getAttribute('aria-level'),text.includes('before paying again'),!!e.querySelector('[hidden]')]);
          }
        } finally {window.requestAnimationFrame=frame}
        return list;
      },sampleHTML);
      assert.deepEqual(changed,[['1',true,true],['1',true,false],['1',true,true],[null,false,false],[null,false,false],['1',true,false]]);
      await mount(sampleHTML);await p.waitForTimeout(110);
      assert.equal(await p.locator(receiptApp).isHidden(),true);
      assert.equal(await h.getAttribute('aria-level'),'1');
      await mount('');await p.waitForTimeout(500);
      assert.equal(await h.getAttribute('aria-level'),'1');
      assert.match(await copy.innerText(),/before paying again/);
      await mount(sampleHTML.replace('Customer Name','Fictional buyer'));
      await p.locator(receiptApp).waitFor({state:'visible'});
      await p.waitForTimeout(100);
      assert.equal(await h.getAttribute('aria-level'),null);
      assert.match(await copy.innerText(),/^Check your confirmation email/);
      await mount('');await p.waitForTimeout(110);
      await mount('<p role="alert">Check your confirmation.</p>');await p.waitForTimeout(110);
      assert.equal(await p.locator('[role=alert]').isVisible(),true);
      assert.equal(await h.getAttribute('aria-level'),null);
    }
    checks++;
  }
  const missing='<main id="PAGES_CONTAINER"><section id="comp-mxs6uurc"><div data-hook="group-page"><div data-hook="group-not-found"><div data-hook="title">This group can\'t be found.</div><div data-hook="subtitle">Head back to the Group List and try again.</div><div data-hook="action"><a href="/groups">Go to Group List</a></div></div></div></section></main>';
  const index='<section aria-label="Find a discussion by topic"><div class="ssPath"><a href="/discoverylibrary-old">Browse topics</a></div></section>';
  for(const [route,screen,change]of [['/group',missing,true],['/group/',missing,true],['/group?group=example',missing,false],['/group/one/about',missing,false],['/group/one/discussion',missing,false],['/group',missing.replace('Go to Group List','Sign in'),false],['/group',missing.replace('data-hook="group-page">','data-hook="group-page"><h2>Membership needed</h2>'),false],['/group',missing.replace('/groups','/auth'),false]]){
    payload=html(screen,index);await p.goto(site+route);await p.waitForTimeout(100);
    assert.equal(await p.locator('[data-hook=group-not-found]').isHidden(),change);
    assert.equal(await p.locator('#ss31 a[href="/groups"]').count(),Number(change));
    if(change){
      const list = p.locator('#ss31 a[href="/groups"]');
      await list.focus();
      const page=p.locator('[data-hook=group-page]');
      const body=await page.innerHTML();
      await page.evaluate(e=>e.replaceChildren());
      await p.waitForTimeout(145);
      assert(await list.evaluate(e=>e.matches(':focus')));
      assert.equal(await p.locator('[data-salus-group-index]').count(),0);
      await page.evaluate((e,s)=>e.innerHTML=s,body);
      await p.locator('[data-salus-group-index]').waitFor({state:'attached',timeout:1100});
      assert(await list.evaluate(e=>e.matches(':focus')));
      await page.evaluate(e=>e.innerHTML='<button>Sign in</button>');
      await list.waitFor({state:'detached',timeout:1100});
      assert.equal(await p.locator('[data-salus-group-index]').count(),0);
      assert(await page.locator('button').isVisible());
      await page.evaluate((e,s)=>e.innerHTML=s,body);
      await list.waitFor({state:'visible',timeout:1100});
      await p.evaluate(()=>{history.pushState({},'','/group/example/about');dispatchEvent(new Event('popstate'))});
      await p.locator('[data-hook=group-not-found]').waitFor({state:'visible',timeout:1200});
      assert.equal(await p.locator('#ss31 a[href="/groups"]').count(),0);
    }
    checks++;
  }
  // Deliver the real timer callback in the fixture after the initial mount.
  await p.clock.install();
  const ids=[...patch.matchAll(/\['([a-f0-9-]{36})','([a-z-]+)'\]/g)].map(x=>x.slice(1));
  assert.equal(ids.length,3);
  for(const [id,topic]of ids){
    const route='/discoverylibrary-old/'+id;
    for(const msg of ['', '<p role="alert">Sign in to see this folder</p>', '<section id="TPASection_lf1h0grk"><p>Example file</p></section>', '<form><input type="text"></form>']){
      payload=html('<main id="PAGES_CONTAINER"><div>'+msg+'</div></main>','');
      await p.goto(site+route);await p.clock.runFor(110);await p.clock.fastForward(10000);await p.clock.runFor(160);
      const tip=p.locator('section[aria-label="Folder help"]');
      assert.equal(await tip.count(),msg?0:1);
      if(!msg){
        assert.equal(await tip.locator('a').first().getAttribute('href'),route+'?view=full');
        assert.equal(await tip.locator('a').last().getAttribute('href'),'/discoverylibrary-old?topic='+topic);
        assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
        await tip.locator('a').first().focus();
        await p.evaluate(()=>{document.querySelector('main div').textContent='Folder now available'});
        await p.clock.runFor(100);
        assert.equal(await tip.count(),1);
        await p.evaluate(()=>document.activeElement.blur());
        await p.clock.runFor(100);
        assert.equal(await tip.count(),0);
      }
      checks++;
    }
  }
  await p.close();
 }
 }finally{await b.close()}
 console.log(checks+' scenarios passed');
})().catch(e=>{console.error(e.stack?.slice(0,360));process.exitCode=1});
