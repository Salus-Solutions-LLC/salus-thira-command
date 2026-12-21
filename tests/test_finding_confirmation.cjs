// Only the actual form fragment and submit handler run. All server outcomes are fictional.
const assert=require('node:assert/strict'), fs=require('node:fs'), {chromium}=require('playwright');
const code=fs.readFileSync('static/app.js','utf8');
const first=code.indexOf('<form id="intel-form">');
const html=code.slice(first,code.indexOf('</form>',first)+7).replace(/value="[^"]*"/,'value="11"');
const handler=code.slice(code.indexOf('function bindFindingSubmission('),code.indexOf('async function salintel(){'));
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN || undefined});
 try {
  for(const width of [320,390,768,1440]){
   const ctx=await browser.newContext({viewport:{width,height:900}});
   const p=await ctx.newPage();
   p.setDefaultTimeout(3000);
   await p.clock.install();
   await p.route('**/*',r=>r.request().url()==='https://test.invalid/' ?
     r.fulfill({contentType:'text/html',body:'<main></main>'}) : r.abort());
   await p.goto('https://test.invalid/');
   const keys=new Set();
   const errors=[];p.on('pageerror',e=>errors.push(e.message));
   await p.setContent('<!doctype html><html><body><main></main></body></html>');
   await p.addStyleTag({path:'static/styles.css'});
   await p.addScriptTag({content:handler});
   const begin=async()=>{
    // Independent fixtures. The explicit reload below keeps the pending flag.
    await p.evaluate(()=>sessionStorage.clear());
    await p.evaluate(markup=>{
      document.querySelector('main').innerHTML=markup;
      window.systemMode={auth_mode:'oidc'};window.activeAssessmentId=11;window.sent=[];window.valid=true;window.opens=0;
      window.render=()=>{opens++};
      window.api=(url,opts)=>new Promise((resolve,reject)=>{
        window.sent.push([url,opts.method,JSON.parse(opts.body)]);
        opts.signal.addEventListener('abort',()=>reject(new Error('timeout')),{once:true});
        window.done=resolve;window.fail=reject;
      });
      bindFindingSubmission(document.querySelector('form'),()=>valid,11);
    },html);
    await p.fill('[name=title]','Fictional');
    await p.fill('[name=source]','Practice');
    await p.click('button[type=submit], .form-actions button');
    await p.evaluate(()=>{document.querySelector('form').requestSubmit()});
    assert.equal(await p.evaluate(()=>sent.length),1);
    const key=await p.evaluate(()=>sent[0][2].request_key);
    assert.match(key,/^[a-f0-9]{32}$/);
    assert.equal(keys.has(key),false);
    keys.add(key);
    assert.equal(await p.locator('[name=title]').isDisabled(),true);
    assert.match(await p.locator('[role=status]').innerText(),/Submitting/);
   };
   await begin();
   await p.evaluate(()=>done({...sent[0][2],source_locator:'',details:'',id:27,status:'Collected'}));
   assert.match(await p.locator('[role=status]').innerText(),/Finding 27 submitted/);
   assert.equal(await p.evaluate(()=>sessionStorage.length),0);
   await p.evaluate(()=>document.querySelector('form').requestSubmit());
   assert.equal(await p.evaluate(()=>sent.length),1);
   assert(await p.locator('[name=title]').isDisabled());
   await p.click('[data-finding-next]');
   assert.equal(await p.evaluate(()=>opens),1);
   for(const status of [400,401,403,422,409,503]){
    await begin();await p.evaluate(status=>fail({status}),status);
    assert.equal(await p.locator('[name=title]').inputValue(),'Fictional');
    assert.equal(await p.locator('[name=source]').isDisabled(),[409,503].includes(status));
    assert.doesNotMatch(await p.locator('[role=status]').innerText(),/Finding 27 submitted|Submitting/);
    assert.equal(await p.evaluate(()=>sent.length),1);
   }
   await begin();
   await p.evaluate(()=>done({...sent[0][2],source_locator:'',details:'',assessment_id:99,id:27,status:'Collected'}));
   assert.match(await p.locator('[role=status]').innerText(),/could not confirm/);
   await begin();
   await p.clock.fastForward(31000);
   assert.match(await p.locator('[role=status]').innerText(),/could not confirm/);
   assert.equal(await p.evaluate(()=>sent.length),1);
   assert(await p.locator('[name=title]').isDisabled());
   assert.deepEqual(await p.evaluate(()=>Object.entries(sessionStorage)),[['salus.finding.unconfirmed','1']]);
   // A same-origin tab opened from a pending form inherits the review flag.
   // A fresh tab has no earlier form and must not submit anything on startup.
   const attach=async tab=>{
    await tab.waitForLoadState();
    await tab.addScriptTag({content:handler});
    await tab.evaluate(markup=>{
     document.querySelector('main').innerHTML=markup;
     window.activeAssessmentId=11;window.systemMode={auth_mode:'oidc'};window.calls=0;
     window.api=()=>{calls++};
     bindFindingSubmission(document.querySelector('form'),()=>true,11);
    },html);
   };
   const context=p.context();
   await context.route('**/*',r=>r.request().url()==='https://test.invalid/' ?
     r.fulfill({contentType:'text/html',body:'<main></main>'}) : r.abort());
   const popup=context.waitForEvent('page');
   await p.evaluate(()=>{window.open('https://test.invalid/','_blank')});
   const copy=await popup;
   await attach(copy);
   assert(await copy.locator('[name=title]').isDisabled());
   assert.equal(await copy.evaluate(()=>calls),0);
   await copy.click('[data-finding-next]');
   assert.equal(await copy.evaluate(()=>calls),0);
   assert.equal(await p.evaluate(()=>sessionStorage.length),1);
   await copy.close();
   const fresh=await context.newPage();
   await fresh.goto('https://test.invalid/');
   await attach(fresh);
   assert.equal(await fresh.evaluate(()=>calls),0);
   assert.equal(await fresh.evaluate(()=>sessionStorage.length),0);
   // Blocked storage and older clients must not submit without safeguards.
   for(const mode of ['read','write','uuid']){
    await fresh.reload();
    await fresh.evaluate(mode=>{
     if(mode==='uuid')Object.defineProperty(crypto,'randomUUID',{value:undefined});
     else Storage.prototype[mode==='read'?'getItem':'setItem']=()=>{throw Error('blocked')};
    },mode);
    await attach(fresh);
    await fresh.fill('[name=title]','Synthetic');
    await fresh.fill('[name=source]','Practice');
    await fresh.evaluate(()=>document.querySelector('form').requestSubmit());
    assert.equal(await fresh.evaluate(()=>calls),0);
    assert.match(await fresh.locator('[role=status]').innerText(),/temporary tab storage|secure browser/);
   }
   await fresh.close();
   await p.reload();
   await p.addScriptTag({content:handler});
   await p.evaluate(markup=>{
     document.querySelector('main').innerHTML=markup;
     window.activeAssessmentId=11;window.systemMode={auth_mode:'session'};window.calls=0;
     window.api=()=>{calls++};
     const form=document.querySelector('form');
     bindFindingSubmission(form,()=>true,11);
     form.requestSubmit();
   },html);
   assert.equal(await p.evaluate(()=>calls),0);
   assert(await p.locator('[name=title]').isDisabled());
   assert.match(await p.locator('[role=status]').innerText(),/Check the register/);
   await p.click('[data-finding-next]');
   assert.equal(await p.evaluate(()=>calls),0);
   assert.equal(await p.evaluate(()=>sessionStorage.length),0);
   assert(await p.locator('[name=title]').isEnabled());
   await begin();
   await p.evaluate(()=>{valid=false;done({...sent[0][2],source_locator:'',details:'',id:27,status:'Collected'})});
   assert.equal(await p.locator('[data-finding-next]').isVisible(),false);
   assert.doesNotMatch(await p.locator('[role=status]').innerText(),/submitted/);
   assert.deepEqual(errors,[]);
   console.log(width,'single send, confirmed receipt, failure, uncertain response and identity change passed');
   await ctx.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
