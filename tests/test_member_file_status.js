// Local browser exercise with synthetic files only. No sign-in or external requests.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {chromium} = require('playwright');
const js = fs.readFileSync('static/app.js','utf8');
const panel = js.slice(js.indexOf('const intakePanel='),js.indexOf('}catch(error){intakePanel.innerHTML='));
// Retain the original error handler.
const body = panel + js.slice(js.indexOf('}catch(error){intakePanel.innerHTML=')).split('\n')[0];
const css = fs.readFileSync('static/index.html','utf8').match(/href="\/static\/[^"]+\.css[^"]*"/g)
  .map(ref=>fs.readFileSync(ref.split('"')[1].slice(1).split('?')[0],'utf8')).join('\n');
async function verify(browser,width){
  const p=await browser.newPage({viewport:{width,height:880}});
  p.setDefaultTimeout(3000);
  const errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  await p.route('**/*',r=>r.abort());
  await p.setContent('<main id="content"></main>');
  await p.addStyleTag({content:css});
  await p.addScriptTag({content:[
    js.split('\n').find(l=>l.startsWith('function esc(')),
    "const $=s=>document.querySelector(s), authHeaders=()=>({});let activeAssessmentId=4;",
    "window.data={quote_id:9,items:[{id:5,status:'Requested',title:'Test file',decision_use:'Review',requested_form:'PDF',acceptable_equivalent:'Text'}],uploads:[],pending_uploads:[]};",
    "const api=async path=>{if(path!=='/api/assessments/4/package-intake'||window.offline) throw Error('offline');return data;};",
    "window.calls=0;window.fetch=async(path,opts)=>{calls++;if(path!=='/api/assessments/4/package-intake/5/files'||opts.method!=='POST')throw Error('Unexpected call');const pending={id:15,status:'Pending',intake_request_id:5,original_name:opts.body.get('file').name};data.pending_uploads=[pending];return {ok:true,json:async()=>({...pending,scan_status:'Pending'})}};",
    "window.showPanel=async()=>{document.querySelector('#content').replaceChildren();",body,"};"
  ].join('\n')});
  await p.evaluate(()=>showPanel());
  const send=p.getByRole('button',{name:'Upload file'}),check=p.getByRole('button',{name:'Check file status'});
  const links=p.locator('#content a');
  await p.locator('input[type=file]').setInputFiles({name:'test.pdf',mimeType:'application/pdf',buffer:Buffer.from('test')});
  await send.click();
  await p.waitForFunction(()=>!document.querySelector('form button').disabled);
  assert.equal(await links.count(),0);
  assert.equal(await p.locator('#intake-status-5').innerText(),'Requested');
  assert.match(await p.locator('#content').innerText(),/test.pdf — security scan pending/);
  await p.evaluate(()=>{data.pending_uploads.push({id:77,intake_request_id:6,status:'Pending',original_name:'unrelated.pdf'});return showPanel()});
  assert.doesNotMatch(await p.locator('#content').innerText(),/unrelated/);
  await p.evaluate(()=>{data.pending_uploads[0].status='Held';data.pending_uploads[0].original_name='<img onerror=alert(1)>.pdf';});
  await check.click();
  assert.match(await p.locator('#content').innerText(),/on hold/);
  assert.equal(await p.locator('#content img, #content a').count(),0);
  await p.evaluate(()=>{data.pending_uploads=[];data.uploads=[{id:51,intake_request_id:5,original_name:'test.pdf'}]});
  await check.click();
  assert.equal(await links.count(),0);
  await p.evaluate(()=>{data.uploads[0].scan_status='Clean';data.items[0].status='Provided'});
  await check.click();
  assert.equal(await links.getAttribute('href'),'/api/package-intake-files/51/download');
  assert.equal(await p.locator('#intake-status-5').innerText(),'Provided');
  await p.evaluate(()=>{window.offline=true;});
  await check.click();
  assert.match(await p.locator('[role=status]').innerText(),/unavailable/);
  assert.equal(await links.count(),0);
  assert.equal(await p.evaluate(()=>calls),1);
  assert.deepEqual(errors,[]);
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'horizontal overflow '+width);
  console.log(width,'pending, reload, scope, held, unknown, clearance, outage, single POST and fit passed');
  await p.close();
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME_BIN});try{
  for(const width of [320,390,768,1440])await verify(b,width);
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
