'use strict';

// Standalone test. No network, customer records, browser storage or third-party packages.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../static/role-home.js'), 'utf8');
const scope = {window: {}, URL};
vm.runInNewContext(source, scope, {filename: 'role-home.js'});
const home = scope.window.SalusHome;
const members = ['Client Executive', 'Contributor'];
const staff = ['System Administrator', 'Assessment Director', 'Lead Assessor',
  'SME Assessor', 'Program Owner', 'Auditor'];
const user = 'Test User';
const picture = {
  act: {decision_requests: [
    {id: 10, status: 'Awaiting Decision', title: 'Confirm scope', assessment_id: 8},
    {id: 11, status: 'Approved'}, {id: 0, status: 'Awaiting Decision'}
  ]},
  coordinate: {threads: [
    {id: 12, status: 'Open', subject: 'Confirm hours'},
    {id: 13, status: 'Closed'}, {id: '14', status: 'Open'}
  ]},
  see: {
    alerts: [{id: 15, title: 'Schedule changed'}, {id: -1}],
    deliverables: [
      {assessment_id: 7, status: 'Draft'}, {assessment_id: 8, status: 'Released'},
      {assessment_id: '9', status: 'Released'}
    ]
  }
};

function testRoles() {
  for (const role of [...members, ...staff]) {
    const member = members.includes(role);
    const experience = member ? 'Protected Member' : 'Salus Personnel';
    const w = {role, user, experience};
    assert.ok(home.valid(w, {role, user}), role);
    assert.ok(!home.valid(w, null));
    assert.ok(!home.valid(w, {role, user: 'Different User'}));
    assert.ok(!home.valid(w, {role: member ? 'Auditor' : 'Contributor', user}));
    assert.ok(!home.valid({...w, experience: member ? 'Salus Personnel' : 'Protected Member'}, w));
    const {tasks, waiting, released} = home.workload(picture, role);
    assert.deepEqual(Array.from(released, x => x.assessment_id), [8]);
    const executive = role === 'Client Executive';
    assert.deepEqual(Array.from(tasks, x => x.kind),
      executive ? ['decision', 'alert', 'thread'] : ['alert', 'thread'], role);
    assert.equal(waiting.length, executive ? 0 : 1);
    const request = executive ? tasks[0] : waiting[0];
    assert.equal(request.action, executive ? 'Review decision' : 'View request');
    assert.equal(request.assessment, 8);
    assert.equal(request.key, 10);
    assert.equal(tasks.at(-1).title, 'Confirm hours');
    const briefings = home.workload({see: {deliverables: picture.see.deliverables}}, role);
    assert.deepEqual(Array.from(briefings.tasks, x => x.kind), member ? ['briefing'] : []);
    assert.equal(home.workload({}, role).tasks.length, 0);
  }
  const unknown = {role: 'Unknown', user, experience: 'Salus Personnel'};
  assert.ok(!home.valid(unknown, unknown));
  assert.ok(!home.valid(null, null));
  const pending = home.workload({
    act: picture.act, see: {deliverables: picture.see.deliverables}
  }, 'Contributor');
  assert.equal(pending.waiting.length, 1);
  assert.equal(pending.released.length, 1);
  assert.equal(pending.tasks.length, 0);
}

function testLinks() {
  const entry = (url, description = 'Example') => ({url, description});
  const root = entry('https://demo.sharepoint.com/', '  Site   home  ');
  const rows = [
    entry('https://DEMO.sharepoint.com'), entry('https://demo.sharepoint.com/sites/Test'),
    entry('http://example.org/'), entry('/relative'), entry('javascript:void(0)'),
    entry('https://name@example.org/'), entry('https://example.org/?code=example'),
    entry('https://example.org/#private'), entry('https://demo.sharepoint.com/sites/Test/file'),
    entry('https://chatgpt.com/c/example'), entry('https://chat.openai.com/'),
    entry('https://example.org/', ' '), {}, null
  ];
  const sites = home.shortcuts([root], rows);
  assert.deepEqual(Array.from(sites, x => x.href), [root.url, rows[1].url]);
  assert.equal(sites[0].label, 'Site home');
  assert.equal(sites[1].host, 'demo.sharepoint.com');
  assert.equal(home.shortcuts(null, undefined).length, 0);
  assert.equal(home.shortcuts([root], Array.from({length: 9},
    (_, i) => entry('https://example.org/' + i))).length, 6);
}

function testSidebarPlan() {
  for (const role of [...members, ...staff]) for (const enabled of [true,false]) {
    const member = members.includes(role);
    const plan = home.navigation(role,enabled);
    const steps = Array.from(plan.steps, x=>x[0]);
    const expected = member
      ? ['overview',...(enabled ? ['level1a'] : []),'dashboard','common_operating_picture']
      : ['overview','salthira','dashboard','reports'];
    assert.deepEqual(steps,expected);
    assert.match(plan.steps[0][2],/^Start here/);
    assert.match(plan.steps.at(-1)[2],/^Finish here/);
    assert.equal(plan.audience, member?'Protected Member':'Salus personnel');
    const shortcuts = Array.from(plan.shortcuts,x=>x[0]);
    const all = [...steps,...shortcuts,...plan.groups.flatMap(x=>x[1])];
    assert.equal(new Set(all).size,all.length);
    assert.equal(shortcuts.includes('shared_web_links'),!member);
    assert.equal(shortcuts.includes('common_operating_picture'),!member);
    assert.equal(all.filter(v=>v==='common_operating_picture').length,1);
    if (!member) assert.equal(plan.shortcuts[0][1],'Common Operating Picture (COP)');
    if (member) {
      assert(!all.includes('programs'));
      const memberViews = ['overview','dashboard','salintel','common_operating_picture',
        'salthira','reports','salops','mission_map','prove','salops_preparedness','analytical_actions'];
      if (enabled) memberViews.push('level1a');
      assert.deepEqual(all.sort(),memberViews.sort());
    } else {
      const admin = role === 'System Administrator';
      assert.equal(all.length,admin ? 26 : 23);
      assert.equal(all.includes('security_review'),admin);
      assert.equal(all.includes('programs'),admin);
      assert.equal(all.filter(v=>v==='programs').length,admin?1:0);
      assert.equal(all.includes('public_feeds'),admin);
      const adminViews = plan.groups.find(([name]) => name === 'Administration')[1];
      assert.deepEqual(Array.from(adminViews),admin
        ? ['security','discovery','public_feeds','programs','security_review','knowledge_status','demo_environments']
        : ['security','discovery','knowledge_status','demo_environments']);
      assert(!steps.includes('discovery'));
      assert(!shortcuts.includes('discovery'));
      assert(!all.includes('level1a'));
      assert(shortcuts.includes('level1a_staff'));
      assert(shortcuts.includes('research_planning'));
    }
  }
  assert.equal(home.navigation('Unknown',true),null);
}
testSidebarPlan();

function testNavigation() {
  const reportingRoles = ['System Administrator', 'Assessment Director', 'Lead Assessor'];
  const staffButton = {hidden: false};
  const body = {dataset: {}};
  const mockNode = {removeAttribute() {}, remove() {}};
  scope.document = {
    body, getElementById: () => mockNode, querySelectorAll: () => [],
    querySelector: key => key.includes('level1a_staff') ? staffButton : mockNode
  };
  for (const role of [...staff, ...members]) {
    const member = members.includes(role);
    const experience = member ? 'Protected Member' : 'Salus Personnel';
    Object.assign(scope, {currentRole: role, currentUser: user,
      workspaceState: {role, user, experience}, accessState: {role, user}});
    body.dataset.navIntake = 'false';
    body.dataset.navRole = role; // Check an existing navigation after a new response.
    staffButton.hidden = false;
    home.shell('overview');
    assert.equal(body.dataset.shell, member ? 'member' : 'staff');
    assert.equal(staffButton.hidden, !reportingRoles.includes(role), role);
    home.reset();
    scope.accessState = null;
    home.shell('overview');
    assert.equal(body.dataset.shell, 'signedout');
  }
}

async function testStaleResponse() {
  // A late operating picture must never overwrite a different session or screen.
  const host = {innerHTML: ''};
  const role = 'Lead Assessor';
  const workspace = {role, user, experience: 'Salus Personnel'};
  let finish;
  Object.assign(scope, {
    currentUser: user, currentRole: role, currentView: 'overview', workspaceState: null,
    accessState: {role, user}, document: {getElementById: () => host},
    api: () => new Promise(resolve => { finish = resolve; })
  });
  for (const reason of ['navigation', 'signout', 'new login']) {
    scope.currentView = 'overview';
    scope.accessState = {role, user};
    const rendering = home.renderHome('');
    if (reason === 'navigation') scope.currentView = 'dashboard';
    else scope.accessState = reason === 'signout' ? null : {role, user};
    host.innerHTML = 'New screen';
    finish({...picture, workspace});
    await rendering;
    assert.equal(host.innerHTML, 'New screen', reason);
    assert.equal(scope.workspaceState, null, reason);
  }
}

// Keep one page open across assignment changes and delayed responses.
async function testMemberRefresh(role, mode) {
  const app = fs.readFileSync(path.join(__dirname, '../static/app.js'), 'utf8');
  const start = app.indexOf('async function renderAssessmentSelector(');
  const end = app.indexOf('function renderIdentity(', start);
  assert.ok(start > 0 && end > start);
  let click;
  const node = {removeAttribute() {}, closest() {return null;},
    addEventListener(_, fn) {click = fn;}, querySelector() {return {before() {}};}};
  const host = {innerHTML:'', querySelector:()=>node};
  const picker = {
    options:[],
    set innerHTML(value) {
      this.options = Array.from(value.matchAll(/<option value="(\d+)" data-status="([^"]*)"[^>]*>([^<]+)<\/option>/g),
        m=>({value:m[1], dataset:{status:m[2]}, textContent:m[3]}));
    }
  };
  const pending = [];
  const stored = new Map();
  const context = {
    window:{}, URL, currentView:'overview', currentUser:user, currentRole:role,
    accessState:{user,role}, workspaceState:null, activeAssessmentId:10,
    systemMode:{auth_mode:mode}, esc:String, applyWorkspaceNavigation() {},
    localStorage:{setItem:(k,v)=>stored.set(k,v),removeItem:k=>stored.delete(k)},
    document:{body:{dataset:{navRole:role,navIntake:'false'}},createElement:()=>({}),
      getElementById:key=>key==='content'?host:key==='assessment-select'?picker:node,
      querySelector:key=>key==='#assessment-select'?picker:node, querySelectorAll:()=>[]},
    api:(url, options)=>{
      assert.equal(url,'/api/salcapa/common-operating-picture');
      assert.equal(options.cache,'no-store');
      return new Promise((resolve,reject)=>pending.push({resolve,reject}));
    }
  };
  vm.createContext(context);
  vm.runInContext(app.slice(start,end),context);
  vm.runInContext(source,context);
  const refresh=()=>context.window.SalusHome.renderHome('');
  const rows = ids=>({
    workspace:{user,role,experience:'Protected Member'},
    act:{decision_requests:[]},coordinate:{threads:[]},
    see:{alerts:[],deliverables:ids.map(assessment_id=>({assessment_id,status:'Released'})),
      member_assessments:ids.map(id=>({id,name:'Case '+id,organization:'Example',status:'Phase '+id}))}
  });
  function cleared() {
    assert.equal(context.activeAssessmentId,null);
    assert.equal(stored.has('salus_assessment_id'),false);
    assert.equal(picker.disabled,true);
    assert.equal(picker.options.length,0);
    assert.doesNotMatch(host.innerHTML,/Case \d|Phase \d|\/api\/report\/|staff-links/);
  }
  function assigned(id) {
    assert.equal(context.activeAssessmentId,id);
    assert.equal(stored.get('salus_assessment_id'),String(id));
    assert.equal(picker.disabled,false);
    assert.match(host.innerHTML,new RegExp('Phase '+id));
  }
  const first=refresh();
  pending.shift().resolve(rows([11,10]));
  await first;
  assigned(10);
  let updated;
  context.setView=view=>{assert.equal(view,'overview');updated=refresh();};
  click({target:{closest:()=>({dataset:{homeGo:'overview'}})}});
  cleared();
  pending.shift().resolve(rows([]));
  await updated;
  cleared();
  assert.match(host.innerHTML,/No assessment is linked/);

  const old=refresh(), newer=refresh();
  const [slow,fast]=pending.splice(0);
  fast.resolve(rows([12]));
  await newer;
  slow.resolve(rows([10]));
  await old;
  assigned(12);
  assert.deepEqual(picker.options.map(o=>o.value),['12']);
  assert.doesNotMatch(host.innerHTML,/Case 10|Phase 10|\/api\/report\/10\//);

  const lateError=refresh(), latest=refresh();
  const [err,ok]=pending.splice(0);
  ok.resolve(rows([12]));
  await latest;
  err.reject(Error('Network failure'));
  await lateError;
  assigned(12);
  for (const bad of [null, rows([1,1]), rows(['10']), {...rows([10]),workspace:{user:'Other',role}},
      {...rows([]),see:{...rows([10]).see,member_assessments:[]}},
      {...rows([]),see:{alerts:[],deliverables:[]}}]) {
    const request=refresh();
    const p=pending.shift();
    if(bad)p.resolve(bad);
    else p.reject(Error('Network failure'));
    await request;
    cleared();
    assert.match(host.innerHTML,/Try again/);
  }
  const obsolete=refresh();
  context.accessState={role,user};
  pending.shift().resolve(rows([10]));
  await obsolete;
  cleared();
  assert.equal(pending.length,0);
}

async function testRefresh() {
  await testStaleResponse();
  for(const role of members)for(const mode of ['session','oidc'])await testMemberRefresh(role,mode);
}

function testWorkChats(){
  const session={tenant_id:3,user_id:5};
  const fixture='00000000-0000-4000-8000-000000000001';
  const web='https://chatgpt.com/c/'+fixture, desktop='codex://threads/'+fixture;
  const read=(values,who=session)=>home.workChatLinks({...who,chats:values},session);
  assert.equal(read({ADVON:web})[0].label,'ADVON');
  assert.equal(read({WHITE_PAPERS:desktop})[0].label,'White Papers');
  assert.equal(read({CRISIS_COMMUNICATIONS:desktop})[0].label,'Crisis Communications Planning');
  for(const other of [{tenant_id:4,user_id:5},{tenant_id:3,user_id:7},{}])
    assert.equal(read({ADVON:web},other).length,0);
  for(const bad of [desktop,web+'?a=b',web+'#copy',web+'\n',web.toUpperCase(),web+'/',null,
    'javascript:alert(1)','https://chatgpt.com.example.invalid/c/'+fixture])
    assert.equal(read({ADVON:bad}).length,0);
  assert.equal(read({OTHER:web,ROLLOUT:web}).length,0);
  assert.equal(read({OSINT:desktop,LIBRARY:desktop}).length,0);
  assert.equal(read({ADVON:web,LIBRARY:desktop}).length,2);
}
function testSharedProject() {
  const owner={user_id:5,tenant_id:3,role:'Program Owner'};
  const areas=['ADVON','WHITE_PAPERS','CRISIS_COMMUNICATIONS','OSINT','LIBRARY','ROLLOUT'];
  const base='https://chatgpt.com/g/g-p-'+'a'.repeat(32)+'/c/';
  const chats=Object.fromEntries(areas.map((k,i)=>[k,base+'00000000-0000-4000-8000-00000000000'+i]));
  const read=(values,who=owner)=>home.workChatLinks({...who,chats:values},owner);
  const links=read(chats);
  assert.equal(links.length,6);
  const promoted={...owner,role:'System Administrator',clearance:'Highly Sensitive'};
  const flagged={...owner,chats,project_only:true};
  assert.equal(home.workChatLinks(flagged,promoted).length,6);
  assert.equal(home.workChatLinks({...flagged,user_id:6},promoted).length,0);
  assert.equal(home.workChatLinks({...flagged,project_only:false},promoted).length,0);
  assert.equal(home.workChatLinks({...flagged,chats:{...chats,ADVON:'codex://threads/fake'}},promoted).length,0);
  links.forEach((row,i)=>{assert.equal(row.url,chats[areas[i]]);assert.equal(row.web,true);});
  for(const bad of [chats.ADVON,chats.OSINT+'?q',chats.OSINT+'\n',null,
    chats.OSINT.replace('a'.repeat(32),'b'.repeat(32)),chats.OSINT.replace(base,'codex://threads/'),
    chats.OSINT.replace(base,'https://chatgpt.com/c/'),chats.OSINT.replace('.com/','.com.example.invalid/')])
    assert.equal(read({...chats,OSINT:bad}).length,0);
  assert.equal(read({...chats,OTHER:chats.OSINT}).length,0);
  assert.equal(read(chats,{...owner,user_id:6}).length,0);
  assert.equal(read(chats,{...owner,tenant_id:2}).length,0);
  assert.equal(home.workChatLinks({...owner,chats},{...owner,role:'Assessment Director'}).length,0);
}
testSharedProject();
function testChatVisibility() {
  const ctx={window:{}, URL, systemMode:{auth_mode:'oidc'}, document:{
    createElement:()=>({querySelector:()=>({}),addEventListener:()=>{}})
  }};
  const marker='return {navigation,renderHome,';
  vm.runInNewContext(source.replace(marker,'return {mountWorkChats,navigation,renderHome,'),ctx);
  for(const role of [...members,...staff])for(const flag of [false,true]) {
    const session={user_id:5,tenant_id:3,role};
    let shown=false;
    ctx.window.SalusHome.mountWorkChats({prepend(){shown=true;}},{work_chats_available:flag},session,()=>true);
    assert.equal(shown,flag && ['Assessment Director','System Administrator','Program Owner'].includes(role));
  }
}
testChatVisibility();
testWorkChats();

testRoles();
testLinks();
testNavigation();
testRefresh().then(() => console.log('Role home browser contract passed.'))
  .catch(error => { console.error(error); process.exitCode = 1; });
