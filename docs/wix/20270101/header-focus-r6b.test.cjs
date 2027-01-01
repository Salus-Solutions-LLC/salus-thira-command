// Exercise focus after a late page mount. Every response is a local fixture.
const fs=require('node:fs');
const assert=require('node:assert/strict');
const path=require('node:path');
const {chromium}=require('playwright');
const patch=fs.readFileSync(path.join(__dirname,'header-focus-r6b.html'),'utf8');
assert(Buffer.byteLength(patch)<15000);
const url='https://www.salus.solutions/layout-example';
const origin='<div id="SCROLL_TO_TOP" tabindex="-1"></div><button id="next">Next step</button><div id="host"></div>';
function setup(id){
 function install(open) {
  const host=document.createElement('div');
  host.id=id;
  document.querySelector('#host').replaceChildren(host);
  const r=host.attachShadow({mode:'open'});
  r.innerHTML='<header><button class="more">Menu</button><div id="allnav"><input aria-label="Find a page"></div></header>';
  const menu=r.querySelector('#allnav'),button=r.querySelector('button');
  menu.hidden=!open;
  button.setAttribute('aria-expanded',String(open));
  r.addEventListener('keydown',e=>{
   if(e.key!=='Escape')return;
   button.setAttribute('aria-expanded','false');
   menu.hidden=true;
   button.focus();
  });
  if(open)r.querySelector('input').focus();
 }
 install(true);
 window.replay=mode=>{
   if(mode==='new' || mode==='body')install(false);
   if(mode==='history')history.pushState({},'','/another-screen');
   if(mode==='dialog'){
    const dialog=document.createElement('dialog');
    dialog.setAttribute('open','');dialog.textContent='Please review';
    document.body.append(dialog);
   }
   if(mode==='pointer'||mode==='wheel')document.body.dispatchEvent(new Event(mode==='pointer'?'pointerdown':mode));
   if(mode==='tab')document.dispatchEvent(new KeyboardEvent('keydown',{key:'Tab'}));
   if(mode==='other')document.querySelector('#next').focus();
   else if(mode!=='body')document.querySelector('#SCROLL_TO_TOP').focus();
 };
}
(async()=>{
 const browser=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{});
 let count=0;
 try{
  for(const id of ['ss31','salus-public-site']){
    const p=await browser.newPage({serviceWorkers:'block',viewport:{width:id==='ss31'?390:1366,height:800}});
    const html='<!doctype html><title>Menu test</title><body>'+origin+patch+'<script>('+setup.toString()+')('+JSON.stringify(id)+')</script></body>';
    await p.route('**/*',r=>r.request().url()===url?r.fulfill({contentType:'text/html',body:html}):r.abort());
    for(const mode of ['marker','new','body','history','dialog','pointer','wheel','tab','other','outside']){
      await p.goto(url);
      if(mode!=='outside')await p.keyboard.press('Escape');
      await p.waitForTimeout(160);
      await p.evaluate(mode=>window.replay(mode),mode);
      await p.waitForTimeout(360);
      const focus=await p.evaluate(()=>document.activeElement.shadowRoot?.activeElement?.textContent||document.activeElement.id);
      const expected=['marker','new','body'].includes(mode)?'Menu':mode==='other'?'next':'SCROLL_TO_TOP';
      assert.equal(focus,expected,id+' '+mode);
      count++;
    }
    await p.close();
  }
 }finally{await browser.close()}
 console.log(count+' menu restoration and non-interference checks passed');
})().catch(e=>{console.error(e.message.slice(0,174));process.exitCode=1});
