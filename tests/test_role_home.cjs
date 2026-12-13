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

testRoles();
testLinks();
testNavigation();
testStaleResponse().then(() => console.log('Role home browser contract passed.'))
  .catch(error => { console.error(error); process.exitCode = 1; });
