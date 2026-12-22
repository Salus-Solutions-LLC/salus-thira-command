// No browser, credentials or real HTTP. Exercise the actual staff view and event handlers.
'use strict';
const vm = require('node:vm'), fs = require('node:fs'), path = require('node:path');
const assert = require('node:assert/strict');
const source = fs.readFileSync(path.join(__dirname,'..','static','app.js'),'utf8');
const slice = (first,last) => {
  const start=source.indexOf(first), end=source.indexOf(last,start+1);
  assert.ok(start>=0 && end>start,first);
  return source.slice(start,end);
};
const script = [
  slice('function esc(v)','function fmtMoney'),
  slice('function isProtectedMember()', 'function syncStaffResearchNavigation'),
  slice('function mayReadObservation()', 'async function qualifyIntel(')
].join('\n');
const visible = ['Submitted','Acknowledged','Triaged','Routed','Closed'].map((status,i)=>({
  id:i+1,record_key:'OBS-'+(i+1),status,title:'Fixture '+(i+1),
  reported_urgency:'Routine',source_protection:'Salus Restricted'
}));
const secret='Restricted narrative <b>must stay text</b>';
const detail={...visible[0], narrative:secret, context:'Test\ncontext',
              observed_at:'2026-12-14T07:20:00-06:00',created_at:'2026-12-14T14:03:00Z',
              reporter_contact:'never show reporter',triage_notes:'never show notes'};
function screen(){
  const content={innerHTML:'', append(el){el.isConnected=true;}};
  let panel;
  const internal = {calls:[], buttons:[], reply:async()=>detail};
  function element(tag){
    const callbacks={};
    const el={tag, children:[], textContent:'', style:{}, isConnected:false, open:false,
      focus(){this.focused=true;},
      setAttribute(k,v){this[k]=v;}, append(...values){this.children.push(...values);},
      replaceChildren(...values){this.children=values;this.textContent='';},
      addEventListener(name,fn){callbacks[name]=fn;},
      remove(){this.isConnected=false;}, showModal(){this.open=true;},
      close(){if(this.open){this.open=false;callbacks.close?.();}}};
    if(tag==='dialog'){
      el.body=element('div');el.button=element('button');
      el.querySelector=(selector)=>selector==='button'?el.button:el.body;
      panel=el;
    }
    if(tag==='form'){
      const nodes={fieldset:element('fieldset'),button:element('button'),'[role="status"]':element('p')};
      const inputs={decision:element('select'),reason:element('textarea'),staff_reviewed:element('input'),
        category:element('select'),priority:element('select'),assigned_to:element('input'),notes:element('textarea')};
      inputs.decision.value=inputs.reason.value='';
      // Simulate history restoration. The review checkbox must always be reset.
      inputs.staff_reviewed.checked=true;
      el.elements={namedItem:name=>inputs[name]};
      el.querySelector=selector=>nodes[selector];
    }
    return el;
  }
  const window=new EventTarget();
  const document={
    getElementById:()=>panel?.isConnected?panel:null,
    createElement:element,
    querySelectorAll(selector){
      if(selector==='#content [data-wix-follow-up]'){
        internal.followUp=[...content.innerHTML.matchAll(/data-wix-follow-up="([0-9]+)"/g)]
          .map(m=>({dataset:{wixFollowUp:m[1]}}));
        return internal.followUp;
      }
      assert.equal(selector,'#content [data-review-observation]');
      internal.buttons=[...content.innerHTML.matchAll(/data-review-observation="([0-9]+)"/g)]
        .map(m=>({dataset:{reviewObservation:m[1]}}));
      return internal.buttons;
    }};
  const ctx={currentView:'salintel',currentUser:'Test',currentRole:'Assessment Director',
    systemMode:{auth_mode:'oidc'},window,document,
    $:s=>s==='#content'?content:{},getActiveAssessment:async()=>({id:11}),
    table:(headers,rows)=>rows.map(r=>r.join(' ')).join(' '),badge:s=>String(s),
    api:async(url,opts)=>{
      internal.calls.push([url,opts]);
      assert.equal(opts?.method,undefined);
      if(url==='/api/salintel/findings')return [];
      if(url==='/api/observations')return visible;
      assert.equal(url,'/api/observations/1/detail');
      assert.equal(opts?.cache,'no-store');
      return internal.reply();
    }
  };
  function identity(role,level='Restricted',mode='oidc'){
    ctx.currentRole=role;
    ctx.systemMode.auth_mode=mode;
    ctx.workspaceState={user:'Test',role,experience:['Client Executive','Contributor'].includes(role)?
      'Protected Member':'Salus Personnel',can_coordinate:!['Auditor','Client Executive'].includes(role)};
    ctx.accessState={role,user:'Test',clearance:level,auth_mode:mode};
  }
  identity(ctx.currentRole);
  vm.runInNewContext(script,ctx);
  return {ctx,internal,content,identity,panel:()=>panel,window};
}
const wix={...detail,record_key:'OBS-WX-123',status:'Awaiting review'};
async function reviewScene(raw=wix){
  const t=screen();
  const posts=[];
  t.ctx.api=async(url,opts)=>{
    if(url==='/api/observations/1/detail'){
      assert.equal(opts.cache,'no-store');
      assert.equal(opts.method,undefined);
      return raw;
    }
    posts.push([url,opts]);
    return t.internal.reply();
  };
  await t.ctx.readObservation(raw);
  return {...t,posts};
}
function controls(t){
  const form=t.panel().children.find(el=>el.tag==='form');
  assert.ok(form);
  const decision=form.elements.namedItem('decision'), reason=form.elements.namedItem('reason');
  const reviewed=form.elements.namedItem('staff_reviewed');
  const button=form.querySelector('button'), message=form.querySelector('[role="status"]');
  const enter=async(submitter=button)=>{
    let prevented=false;
    const pending=form.onsubmit({preventDefault(){prevented=true;},submitter});
    assert.ok(prevented);
    return pending;
  };
  return {form,decision,reason,reviewed,button,message,enter};
}
function validReview(t,decision='Acknowledge',reason='Read this synthetic record.'){
  const c=controls(t);
  c.decision.value=decision;
  c.reason.value=reason;
  c.reviewed.checked=true;
  return c;
}
async function reviewTests(){
  for(const raw of [detail,{...wix,record_key:'OBS-123'},{...wix,record_key:'OBS-WX'},
     ...visible.map(row=>({...wix,status:row.status}))]){
    const t=await reviewScene(raw);
    assert.equal(t.panel().children.length,0);
    assert.equal(t.posts.length,0);
  }
  const t=await reviewScene(),c=controls(t);
  assert.equal(t.panel().button.textContent,'Dismiss');
  assert.equal(c.reviewed.checked,false);
  assert.ok(c.form.innerHTML.includes('I reviewed the emergency notice and confirmed my authority'));
  assert.ok(c.form.innerHTML.includes('Choose a decision'));
  assert.ok(!c.form.innerHTML.includes(secret));
  assert.equal(t.posts.length,0);
  for(const invalid of ['','Accepted','Close ','Route']){
    c.decision.value=invalid;
    await c.enter();
    assert.ok(c.decision.focused);
  }
  c.decision.value='Acknowledge';
  for(const invalid of ['','    ',' 123456789 ', 'a'.repeat(1501),'💡'.repeat(9)]){
    c.reason.value=invalid;
    await c.enter();
    assert.match(c.message.textContent,/1,500/);
    assert.ok(c.reason.focused);
  }
  c.reason.value='A valid synthetic reason';
  await c.enter();
  assert.ok(c.reviewed.focused);
  c.reviewed.checked=true;
  await c.enter(null);
  await c.enter(t.panel().button);
  assert.equal(t.posts.length,0);
  for(const [decision,status,reason] of [
    ['Acknowledge','Acknowledged','  1234567890   '],['Close','Closed','\n'+'x'.repeat(1500)+' ']]){
    const u=await reviewScene(),a=validReview(u,decision,reason);
    let done;
    u.internal.reply=()=>new Promise(resolve=>{done=resolve;});
    const save=a.enter();
    assert.ok(a.form.querySelector('fieldset').disabled);
    await a.enter();
    assert.equal(u.posts.length,1);
    const [url,opts]=u.posts[0];
    assert.equal(url,'/api/observations/1/wix-review');
    assert.equal(opts.method,'POST');
    assert.deepEqual(JSON.parse(opts.body),{decision,reason:reason.trim(),staff_reviewed:true});
    done({id:1,record_key:wix.record_key,status});
    await save;
    assert.match(a.message.textContent,decision==='Close'?/closed without triage/:/acknowledged for triage/);
    assert.ok(a.message.focused);
    await a.enter();
    assert.equal(u.posts.length,1);
  }
  for(const change of ['dismiss','member','logout','clearance','navigate','session']){
    const s=await reviewScene(),a=validReview(s);
    if(change==='dismiss')s.panel().button.onclick();
    if(change==='member')s.identity('Client Executive','Highly Sensitive');
    if(change==='logout')s.ctx.accessState=null;
    if(change==='clearance')s.ctx.accessState.clearance='Standard';
    if(change==='navigate')s.ctx.currentView='dashboard';
    if(change==='session')s.ctx.accessState={...s.ctx.accessState};
    await a.enter();
    assert.equal(s.posts.length,0,change);
  }
  for(const result of [null,{id:2,record_key:wix.record_key,status:'Acknowledged'},
    {id:1,record_key:'OBS-WX-456',status:'Acknowledged'},{...wix,status:'Closed'},new Error(secret)]){
    const s=await reviewScene(),a=validReview(s);
    s.internal.reply=async()=>{if(result instanceof Error)throw result;return result;};
    await a.enter();
    assert.match(a.message.textContent,/could not be confirmed/);
    assert.ok(!a.message.textContent.includes(secret));
    await a.enter();
    assert.equal(s.posts.length,1);
  }
  const v=await reviewScene(),b=validReview(v);
  let finish;
  v.internal.reply=()=>new Promise(resolve=>{finish=resolve;});
  const waiting=b.enter();
  v.panel().button.onclick();
  await v.ctx.readObservation(wix);
  const follow=validReview(v);
  await follow.enter();
  assert.match(follow.message.textContent,/already being recorded/);
  assert.equal(v.posts.length,1);
  finish({...wix,status:'Acknowledged'});
  await waiting;
  assert.ok(!b.message.textContent.includes('acknowledged for triage'));
  console.log('Wix-only review, staff acknowledgment, trimmed lengths, both decisions, duplicate suppression, session changes and uncertain results passed.');
}
async function followUpTests(){
  const t=screen(),items=['Acknowledged','Triaged','Routed'].map((status,i)=>({
    ...wix,id:41+i,record_key:'OBS-WX-FIXTURE-'+i,intake_type:'Wix',status
  }));
  const actions=[];
  t.ctx.api=async url=>url==='/api/observations'?items:[];
  t.ctx.readObservation=(item,triage)=>{assert.equal(triage,true);actions.push(['triage',item.id]);};
  t.ctx.closeObservation=id=>actions.push(['close',id]);
  await t.ctx.salintel();
  assert.match(t.content.innerHTML,/Forwarding requires separate qualification and assignment/);
  assert.doesNotMatch(t.content.innerHTML,/routeObservation|>Route<|onclick=|PRIVATE FIXTURE/);
  assert.equal(t.internal.followUp.length,3);
  for(const btn of t.internal.followUp)btn.onclick();
  assert.deepEqual(actions,[['triage',41],['close',42],['close',43]]);
  t.ctx.accessState=null;
  t.internal.followUp[1].onclick();
  assert.equal(actions.length,3);
  t.identity('Assessment Director','Standard');
  await t.ctx.salintel();
  assert.doesNotMatch(t.content.innerHTML,/data-wix-follow-up|OBS-WX-|routeObservation/);
  // Simulate a response containing restricted open and closed rows alongside normal rows.
  const mixed=[...visible,...items,{...items[0],id:50,status:'Closed'},
    {...items[0],id:51,status:'Closed',record_key:'SOURCE-TYPE-ONLY'},
    {...items[0],id:52,status:'Submitted',intake_type:undefined}];
  t.ctx.api=async url=>url==='/api/observations'?mixed:[];
  for(const [role,clearance] of [['Client Executive','Highly Sensitive'],['Contributor','Restricted'],
      ['Assessment Director','Standard'],['Auditor','Highly Sensitive'],['Unknown','Highly Sensitive']]){
    t.identity(role,clearance);
    await t.ctx.salintel();
    assert.doesNotMatch(t.content.innerHTML,/OBS-WX-|SOURCE-TYPE-ONLY|data-wix-follow-up|Wix observations awaiting/);
    assert.match(t.content.innerHTML,/OBS-1/);
    assert.match(t.content.innerHTML,/OBS-5/);
  }
  t.identity('Assessment Director','Restricted');
  await t.ctx.salintel();
  assert.match(t.content.innerHTML,/OBS-WX-FIXTURE-0/);
  console.log('Wix triage and closure, no forwarding, lost authority and session changes passed.');
}
(async()=>{
  await reviewTests();
  await followUpTests();
  const acknowledged={...wix,intake_type:'Wix',status:'Acknowledged'};
  const trial=await reviewScene(acknowledged);
  await trial.ctx.readObservation(acknowledged,true);
  const form=trial.panel().children.find(el=>el.tag==='form');
  const payload={category:'Information',priority:'Routine',assigned_to:'Fixture reviewer',notes:'Pending clarification.'};
  for(const [key,value] of Object.entries(payload))form.elements.namedItem(key).value=value;
  trial.internal.reply=async()=>({...acknowledged,status:'Triaged',triage_category:payload.category,triage_priority:payload.priority,assigned_to:payload.assigned_to});
  await form.onsubmit({preventDefault(){}});
  await form.onsubmit({preventDefault(){}});
  assert.equal(trial.posts.length,1);
  assert.equal(trial.posts[0][0],'/api/observations/1/triage');
  assert.deepEqual(JSON.parse(trial.posts[0][1].body),payload);
  assert.match(form.children[0].textContent,/remains open/);
  const s=screen();
  await s.ctx.salintel();
  assert.equal(s.internal.buttons.length,5);
  for(const action of ['acknowledgeObservation','triageObservation','routeObservation','closeObservation']){
    assert.ok(s.content.innerHTML.includes(action));
  }
  assert.equal(s.internal.calls.length,2);
  assert.ok(!s.content.innerHTML.includes(secret));
  s.internal.buttons[0].onclick();
  await new Promise(resolve=>setImmediate(resolve));
  const panel=s.panel();
  assert.ok(panel.open && panel.isConnected);
  assert.equal(s.internal.calls.length,3);
  const values=panel.body.children[0].children.map(el=>el.textContent);
  assert.ok(values.includes(secret));
  assert.ok(values.includes('Test\ncontext'));
  assert.ok(values.some(text=>/14 Dec 2026.*13:20 UTC/.test(text)));
  assert.ok(!values.some(text=>text.includes('never show')));
  assert.ok(!panel.innerHTML.includes(secret));
  assert.equal((panel.innerHTML.match(/<button/g)||[]).length,1);
  panel.button.onclick();
  assert.ok(!panel.isConnected && !panel.open);
  for(const role of ['Client Executive','Contributor','Auditor']){
    s.identity(role,'Highly Sensitive');
    await s.ctx.salintel();
    assert.ok(!s.content.innerHTML.includes('data-review-observation'));
    const n=s.internal.calls.length;
    await s.ctx.readObservation(visible[0]);
    assert.equal(s.internal.calls.length,n);
  }
  for(const [level,mode] of [['Standard','oidc'],['Unknown','session'],['Sensitive','prototype']]){
    s.identity('Assessment Director',level,mode);
    await s.ctx.salintel();
    assert.equal(s.internal.buttons.length,0);
    const n=s.internal.calls.length;
    await s.ctx.readObservation(visible[0]);
    assert.equal(s.internal.calls.length,n);
  }
  for(const role of ['System Administrator','Assessment Director','Lead Assessor','SME Assessor','Program Owner']){
    s.identity(role,'Sensitive','session');
    await s.ctx.salintel();
    assert.equal(s.internal.buttons.length,5);
  }
  for(const bad of [{id:999},{record_key:'OBS-DIFFERENT'},{status:'Closed'}]){
    s.internal.reply=async()=>({...detail,...bad});
    await s.ctx.readObservation(visible[0]);
    assert.match(s.panel().body.textContent,/changed/);
    assert.equal(s.panel().body.children.length,0);
  }
  s.internal.reply=async()=>{throw new Error(secret);};
  await s.ctx.readObservation(visible[0]);
  assert.match(s.panel().body.textContent,/unavailable/);
  assert.ok(!s.panel().body.textContent.includes(secret));
  for (const change of ['close','navigate','logout','role','reviewer','space','clearance','pagehide']){
    const t=screen();
    let finish;
    t.internal.reply=()=>new Promise(resolve=>{finish=resolve;});
    const pending=t.ctx.readObservation(visible[0]);
    const old=t.panel();
    if(change==='close') old.button.onclick();
    if(change==='navigate') t.ctx.currentView='overview';
    if(change==='logout') t.ctx.accessState=null;
    if(change==='role') t.ctx.currentRole='Contributor';
    if(change==='reviewer') t.ctx.accessState={...t.ctx.accessState};
    if(change==='space') t.ctx.workspaceState={...t.ctx.workspaceState};
    if(change==='clearance') t.ctx.accessState.clearance='Standard';
    if(change==='pagehide') t.window.dispatchEvent(new Event('pagehide'));
    finish(detail);
    await pending;
    assert.ok(!old.open && !old.isConnected,change);
    assert.ok(!old.body.children.length,change);
  }
  console.log('Staff buttons and actions, hidden detail for members and auditors, text-only UTC output, stale responses and eight interruption cases passed.');
})().catch(err=>{console.error(err);process.exitCode=1;});
