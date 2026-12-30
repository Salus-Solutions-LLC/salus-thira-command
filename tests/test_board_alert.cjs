// Node-only contract test, no real sign-ins, secrets, memberships or network.
const assert = require("node:assert/strict");
const fs = require("node:fs"), vm = require("node:vm");
const source = fs.readFileSync("static/board-alert.js", "utf8");
const role = "System Administrator";
function rig(options={}) {
  const listeners={}, requests=[], timers=new Map();
  let last=0, opened=0;
  function element() {
    return {
      nodes:[], append(...nodes){this.nodes.push(...nodes)},
      replaceChildren(...nodes){this.nodes=nodes},
      isConnected:true,
      get text(){return [this.textContent,...this.nodes.map(n=>n.text)].join(" ")}
    };
  }
  const host=element(), session={user:"Test",role,authenticated:true,auth_mode:"oidc",clearance:"Highly Sensitive"};
  const ctx={
    AbortController,
    accessState:session, currentRole:role, currentUser:session.user, currentView:"overview",
    systemMode:{auth_mode:"oidc"}, workspaceState:{user:session.user,role,experience:"Salus Personnel"},
    document:{getElementById:id=>id==="board-alert"?host:null,hidden:false,createElement:element,
      addEventListener:(name,fn)=>listeners[name]=fn},
    addEventListener:(name,fn)=>listeners[name]=fn,
    clearTimeout:id=>timers.delete(id),
    setTimeout(fn,ms){timers.set(++last,{fn,ms});return last},
    fetch(url,opts){
      assert.equal(url,"/api/admin/discovery/board-requests/alert");
      assert.equal(opts.cache,"no-store");
      assert.equal(opts.body,undefined);
      assert.equal(opts.method??"GET","GET");
      return new Promise(resolve=>requests.push({resolve,opts}));
    },
    setView(name){opened++;ctx.currentView=name;ctx.SalusBoardAlert.view(name)},
    ...options
  };
  ctx.window=ctx;
  vm.runInNewContext(source,ctx);
  const alert=ctx.SalusBoardAlert;
  alert.start();
  const flush=()=>new Promise(r=>setImmediate(r));
  return {ctx,host,alert,requests,timers,listeners,opened:()=>opened,
    async reply(data,status=200,n=requests.length-1){
      requests[n].resolve({ok:status===200,status,json:async()=>data});
      await flush();
    },
    tick(){
      assert.equal(timers.size,1);
      const [id,{fn,ms}]=[...timers][0];
      assert.equal(ms,60000);
      timers.delete(id);fn();
    }};
}
(async()=>{
  for(const options of [{currentUser:"Other"},{currentRole:"Auditor"},{discoveryPreview:true},
      {workspaceState:{experience:"Protected Member"}},{systemMode:{auth_mode:"prototype"}},
      {accessState:null},{accessState:{role,user:"Test",clearance:"Sensitive",authenticated:true,auth_mode:"oidc"}}]){
    const r=rig(options);assert.equal(r.requests.length,0);
  }
  const growth=rig();
  await growth.reply({expected:52,checked:52,pending:1});
  assert.match(growth.host.text,/1 pending access request/);
  growth.tick();await growth.reply({expected:2,checked:3,pending:1});
  assert.equal(growth.host.nodes.length,0);
  growth.tick();await growth.reply({checked:2,pending:1});
  assert.equal(growth.host.nodes.length,0);
  const r=rig();
  await r.reply({expected:17,checked:17,pending:0});
  assert.equal(r.host.nodes.length,0);
  r.tick();await r.reply({expected:17,checked:17,pending:1,member:"do not render"});
  assert.match(r.host.text,/1 pending access request /);
  assert.match(r.host.text,/Discussion Board Access Requests/);
  assert.doesNotMatch(r.host.text,/do not render/);
  const original=r.host.nodes[0];
  r.tick();await r.reply({expected:17,checked:17,pending:1});
  assert.equal(r.host.nodes[0],original);
  r.tick();await r.reply({expected:17,checked:16,pending:2});
  assert.match(r.host.text,/At least 2 pending access requests/);assert.match(r.host.text,/16 of 17/);
  r.tick();await r.reply({expected:17,checked:0,pending:null});
  assert.match(r.host.text,/incomplete/);
  r.tick();await r.reply({expected:17,checked:17,pending:0});
  assert.equal(r.host.nodes.length,0);
  r.tick();await r.reply({expected:17,checked:17,pending:-1});assert.equal(r.host.nodes.length,0);
  r.tick();await r.reply({expected:17,checked:17,pending:4});
  r.host.nodes[0].nodes[1].onclick();
  assert.equal(r.opened(),1);assert.equal(r.timers.size,0);
  r.alert.queue({expected:17,checked:17,pending:2});assert.match(r.host.text,/2 pending access requests/);
  r.alert.queue({expected:17,checked:17,pending:0});assert.equal(r.host.nodes.length,0);
  for(const status of [401,403,503]){
    const t=rig(); await t.reply({expected:17,checked:17,pending:3}); t.tick();
    await t.reply(null,status);
    assert.equal(t.host.nodes.length,0);
    assert.equal(t.timers.size,status===503?1:0);
  }
  for(const reason of ["hidden","logout","account","library","pagehide"]){
    const t=rig();
    if(reason==="hidden"){t.ctx.document.hidden=true;t.listeners.visibilitychange()}
    if(reason==="pagehide")t.listeners.pagehide();
    if(reason==="logout")t.alert.stop();
    if(reason==="account")t.ctx.accessState={...t.ctx.accessState};
    if(reason==="library")t.alert.view("discovery");
    await t.reply({expected:17,checked:17,pending:1});
    assert.equal(t.host.nodes.length,0);assert.equal(t.timers.size,0);
    if(reason==="hidden"){
      t.ctx.document.hidden=false;t.listeners.visibilitychange();
      assert.equal(t.requests.length,2);await t.reply({expected:17,checked:17,pending:3});
      assert.match(t.host.text,/3 pending access requests/);
    }
  }
  const mail = rig();
  assert.equal(mail.alert.openFromEmail(),true);
  assert.equal(mail.opened(),1);
  assert.equal(mail.alert.openFromEmail(),false);
  assert.equal(mail.requests.length,1);
  for (const variant of ["session","hidden","preview","role","view","cleared"]) {
    const t=rig();
    if(variant==="session")t.ctx.accessState={...t.ctx.accessState};
    if(variant==="hidden")t.ctx.document.hidden=true;
    if(variant==="preview")t.ctx.discoveryPreview=true;
    if(variant==="role")t.ctx.currentRole="Client Executive";
    if(variant==="view")t.ctx.currentView="level1a";
    if(variant==="cleared")t.alert.stop();
    assert.equal(t.alert.openFromEmail(),false);
    assert.equal(t.opened(),0);
  }
  console.log("Board alert eligibility, refresh, navigation, redaction and late-response checks passed");
})().catch(e=>{console.error(e);process.exitCode=1});
