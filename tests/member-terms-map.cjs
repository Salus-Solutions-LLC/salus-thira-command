// Offline UI checks only. The public viewer stays disconnected.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const source = fs.readFileSync('static/app.js','utf8');
function section(a,b){
  assert(source.indexOf(b,source.indexOf(a))>source.indexOf(a) && source.includes(a));
  return source.slice(source.indexOf(a),source.indexOf(b,source.indexOf(a)));
}
const components=section('function memberTermDate','async function securityReadiness')+
  section('const copViewerOrigin','async function dashboard');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN});
 try{
  for(const width of [320,390,768,1366]){
    const p=await browser.newPage({viewport:{width,height:860},offline:true});
    const errors=[];
    p.setDefaultTimeout(2600);
    p.on('pageerror',e=>errors.push(e.message));
    p.on('dialog',d=>d.accept());
    await p.route('**/*',route=>{
      const url=new URL(route.request().url());
      if(url.origin==='https://example.invalid' && url.pathname==='/')return route.fulfill({contentType:'text/html',body:'<main id="content"><div class="cop-hero"></div><section id="member-term" class="card"></section></main>'});
      if(url.origin==='https://example.invalid' && url.pathname==='/static/cop-public-maps.js')return route.fulfill({path:'static/cop-public-maps.js',contentType:'application/javascript'});
      errors.push(url.origin);return route.abort();
    });
    await p.goto('https://example.invalid/');
    await p.addStyleTag({path:'static/styles.css'});
    await p.addScriptTag({content:section('function esc(v)','\n')+`
      const $=s=>document.querySelector(s);
      let currentRole='System Administrator', currentView='common_operating_picture', currentUser='Test';
      const systemMode={auth_mode:'session'},accessState={...systemMode,role:currentRole,user:currentUser};
      const workspaceState={...accessState,experience:'Salus Personnel'};
      const record={display_name:'Test',tenant_name:'Demo',id:8,role:'Contributor',assessment_ids:[7],term:{version:'a'.repeat(64)}};
      window.sends=[];
      function render(){window.checked=true}
      async function api(path,opt){
        const result={version:'b'.repeat(64),expires:1900000000,kind:'personnel'};
        if(opt){sends.push(JSON.parse(opt.body));return result}
        return [{id:8,term:result}]
      }
      ${components}
      openMemberTerm(record,$('#member-term'));
    `});
    const editor=p.locator('#member-term');
    await editor.locator('[name=kind]').selectOption('personnel');
    for(const name of ['assignment_end','agreement_end'])await editor.locator('[name='+name+']').fill('2030-01-01');
    await editor.locator('[name=confirmation]').fill('test_confirm');
    await editor.locator('button').first().click();
    assert.equal(await p.evaluate(()=>sends.length),0);
    await editor.locator('[name=verified]').check();
    await editor.locator('button').first().click();
    assert(await p.evaluate(()=>window.checked && sends.length===1 && sends[0].verified && !sends[0].minutes));
    await p.evaluate(()=>configurePublicMaps($('#content'),workspaceState,accessState));
    await p.locator('#geo12Search').fill('San Antonio Texas');
    await p.locator('#geo12Results button').first().click();
    assert(await p.locator('details[aria-label="Salus Google Maps"]').evaluate(e=>e.open));
    assert.equal(await p.locator('iframe').count(),0);
    assert(await p.locator('a[href^="https://www.google.com/maps/"]').count()>0);
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow '+width);
    await p.evaluate(()=>{currentRole='Auditor'});
    await p.locator('#geo12Search').waitFor({state:'detached'});
    assert.deepEqual(errors,[]);
    console.log('PASS',width,'confirmation, automatic map window, no outside requests and role removal');
    await p.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
