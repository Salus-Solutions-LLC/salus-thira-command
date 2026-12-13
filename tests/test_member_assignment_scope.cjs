// Read-only account display. No browser, database, or network required.
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const js = fs.readFileSync(path.join(__dirname,'..','static','app.js'),'utf8');
const start = js.indexOf('async function securityReadiness(');
const end = js.indexOf('async function setPilotUserStatus(', start);
assert.ok(start >= 0 && end > start);
const users = [
  {assessment_scope:'none', assessment_ids:[]},
  {assessment_scope:'assigned', assessment_ids:[11,12]},
  {assessment_scope:'organization', assessment_ids:[]},
  {assessment_scope:'assigned', assessment_ids:['bad']},
  {}
];
const content = {};
const calls = [];
const ctx = {
  currentRole:'Contributor',
  $: id => id === '#content' ? content : {},
  api: async (url, options) => {
    assert.equal(options,undefined);
    calls.push(url);
    if (url==='/api/admin/readiness') return {issues:[]};
    if (url==='/api/admin/pilot/users') return users;
    return [];
  },
  esc: value => String(value), badge: value => String(value),
  table: (headers, rows) => {
    if (headers.includes('Assessments')) {
      const col = headers.indexOf('Assessments');
      assert.deepEqual(Array.from(rows, row => row[col]),
        ['None assigned','#11, #12','All in organization','Scope unavailable','Scope unavailable']);
      return 'scope readback';
    }
    if (headers.includes('Request ID')) return 'events readback';
    return '';
  }
};
vm.runInNewContext(js.slice(start,end),ctx);
(async () => {
  for (const role of ['Client Executive','Contributor','Assessment Director','Auditor']) {
    ctx.currentRole=role;
    await ctx.securityReadiness();
    assert.equal(calls.length,0);
    assert.doesNotMatch(content.innerHTML,/scope readback/);
  }
  ctx.currentRole='System Administrator';
  await ctx.securityReadiness();
  assert.equal(calls.length,4);
  assert.match(content.innerHTML,/scope readback/);
  for (const [label, text] of [
    ['Authorized users and assessment assignments', 'scope readback'],
    ['Security events', 'events readback']
  ]) {
    const region = '<div class="table-wrap" role="region" aria-label="' + label + '" tabindex="0">';
    assert.ok(content.innerHTML.includes(region));
    assert.equal(content.innerHTML.split(region)[1].split('</div>')[0].trim(), text);
  }
  console.log('Admin readback, fallback labels, and four non-admin roles passed.');
})().catch(error=>{console.error(error); process.exitCode=1;});
