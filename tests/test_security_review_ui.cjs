'use strict';
// Run with node tests/test_security_review_ui.cjs. No browser, network or stored session.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const window = {addEventListener(){}};
const document = {addEventListener(){}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../static/security-review.js'),'utf8'), {window,document});
let allowed = true;
const controls = [0,1,2,3].map(i=>({dataset:{reviewGo:String(i)},addEventListener(_,fn){this.click=fn;}}));
const host = {
  querySelectorAll(){return controls;},
  querySelector(s){return s==='[data-review-refresh]' ? null : {focus(){}};},
  replaceChildren(){this.innerHTML='';}
};
const base = {
  as_of:'2026-11-07T20:00:00Z',
  security:{events_today:3,alerts_today:1},
  llm:{enabled:false,requests_today:2,answers_today:1,unavailable_today:1,withheld_today:2,daily_limit:10},
  review:{
    reviewed_at:'2026-11-07T19:00:00Z',pending:2,findings:null,overdue:null,corrective_actions:null,
    tests_run:5,tests_passed:5,accuracy_percent:null,cost_usd_cents:null,readiness:'held',status:'orange',
    checks:{internet:'passed',osint:'passed',knowledge:'open',operations:'open',requirements:'open'}
  }
};
function mount(r,enabled=false){
  window.SalusReviewPanel.mount(host,{...base,review:r,llm:{...base.llm,enabled}},{stillAllowed:()=>allowed});
  return host.innerHTML;
}
assert.match(mount(base.review),/2 \/ 5/);
assert.match(host.innerHTML,/On hold/);
controls[1].click();
assert.match(host.innerHTML,/Test service continuity/);
controls[2].click();
assert.match(host.innerHTML,/5 \/ 5/);
assert.match(host.innerHTML,/Unavailable · 1 · Withheld · 2/);
assert.match(host.innerHTML,/Verified accuracy<\/dt><dd>Unknown/);
assert.match(host.innerHTML,/Reported spend<\/dt><dd>Unknown/);
controls[3].click();
assert.match(host.innerHTML,/Knowledge Library/);
allowed=false;
controls[0].click();
assert.equal(host.innerHTML,'');
allowed=true;
assert.match(mount(base.review,true),/without verified approval/);
assert.match(mount(null),/No current review/);
mount(null,true);
for (const control of controls) {
  control.click();
  assert.match(host.innerHTML,/Paid guidance is enabled without verified approval/);
  assert.match(host.innerHTML,/No current review/);
}
for(const fields of [
  {reviewed_at:'2026-10-31T20:00:00Z'}, {reviewed_at:'2026-11-08T00:00:00Z'},
  {status:'green'}, {readiness:'approved'}, {pending:-1}, {tests_passed:6},
  {findings:'<img src=x>'},{status:'<script>'},{checks:{}}
]){
  assert.match(mount({...base.review,...fields}),/No current review/);
  assert.doesNotMatch(host.innerHTML,/<img|<script|Review approved|On track/);
}
const complete={...base.review,readiness:'approved',status:'green',pending:0,
  findings:0,overdue:0,corrective_actions:0,cost_usd_cents:185,accuracy_percent:96,
  checks:Object.fromEntries(Object.keys(base.review.checks).map(k=>[k,'passed']))};
assert.match(mount(complete),/Review approved/);
assert.match(host.innerHTML,/5 \/ 5/);
controls[2].click();
assert.match(host.innerHTML,/\$1\.85/);
assert.match(host.innerHTML,/96%/);
base.llm.withheld_today=0;
mount(null);
controls[2].click();
assert.match(host.innerHTML,/Unavailable · 1 · Withheld · 0/);
for (const value of [undefined,null,-1,0.5,'2']) {
  const llm={...base.llm,withheld_today:value};
  if (value===undefined) delete llm.withheld_today;
  assert.throws(()=>window.SalusReviewPanel.mount(host,{...base,llm},{stillAllowed:()=>true}));
}
assert.throws(()=>window.SalusReviewPanel.mount(host,{...base,security:null},{stillAllowed:()=>true}));
console.log('Review display, expiry, status integrity and access withdrawal passed.');
