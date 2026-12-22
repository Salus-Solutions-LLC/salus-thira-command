// Synthetic DOM and transport only. No browser, accounts, credentials or network.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync('static/app.js','utf8');
const script=new vm.Script(
  source.slice(source.indexOf('function researchLoadMessage('),source.indexOf('function applyWorkspaceNavigation()'))+
  source.slice(source.indexOf('const researchDisciplines=')));
class Element{
  constructor(tag){this.tag=tag;this.children=[];this.style={};this.isConnected=true}
  setAttribute(k,v){this[k]=v}
  append(...children){this.children.push(...children)}
  add(child){this.append(child)}
  disconnect(){this.isConnected=false;this.children.forEach(c=>c.disconnect())}
  replaceChildren(){this.children.forEach(c=>c.disconnect());this.children=[];this.text='';this.html=''}
  set textContent(v){this.replaceChildren();this.text=v}
  set innerHTML(v){
    this.replaceChildren();this.html=v;
    for(const [,tag] of v.matchAll(/<(div|nav|article|button|select|h2|h3)\b/g))this.append(new Element(tag));
  }
  insertAdjacentHTML(_,s){this.html+=s}
  querySelector(tag){return this.children.find(c=>c.tag===tag)}
  set value(v){this.val=v}
  get value(){return this.val??this.children[0]?.value}
  focus(){}
}
const all=e=>[e,...e.children.flatMap(all)];
const keys=['work','public','library','advance','review'];
const routes=['ROLLOUT','OSINT','LIBRARY','ADVON'];
const titles=['SalCAPA Level 1A Roll-out','Salus Intelligence & Research Library','Knowledge Library Build','ADVON Planning'];
const chats=Object.fromEntries(routes.map((key,i)=>[key,(i===3?'https://chatgpt.com/c/':'codex://threads/')+'00000000-0000-0000-0000-00000000000'+i]));
const reference=Object.fromEntries(keys.map(k=>[k,Object.fromEntries(
  ['start','check','gaps','example','handoff'].map(q=>[q,k+' '+q+' <b>text</b>']))]));
const assistant={instructions:'Instructions',questions:Object.fromEntries(keys.map(k=>[k,{start:'Question'}]))};
function fixture(status=403,role='System Administrator',member=false){
  const host=new Element('host'),calls=[],questions=[];
  const state={internal:async()=>({reference,chats,assistant:null}),
    answer:async()=>({ok:true,json:async()=>({answer:'Draft'})})};
  const ctx={currentRole:role,currentView:'research_planning',activeAssessmentId:11,
    document:{createElement:t=>new Element(t),querySelector:()=>null},
    Option:class extends Element{constructor(t,v){super('option');this.value=v}},
    $:()=>host,isProtectedMember:()=>member,esc:s=>s,fmtPackageDate:()=>'',
    api:async(url,opts)=>{
      calls.push([url,opts.method,opts.body]);
      if(url==='/api/staff/internal-work')return state.internal();
      if(status!==200)throw {status};
      if(JSON.parse(opts.body).assessment_id&&state.denyCase)throw {status:403};
      return {assignments:[{id:11,name:'Assigned fixture',status:'Active'}],assistant,chats};
    },
    fetch:async(url,opts)=>{
      questions.push([url,opts.method,opts.headers['X-Salus-Guidance'],JSON.parse(opts.body)]);
      return state.answer();
    }};
  script.runInNewContext(ctx);
  const find=text=>all(host).find(c=>c.text===text);
  return {ctx,state,host,calls,questions,find,open:()=>find('Salus internal work').onclick(),
    root:()=>host.children[0],body:()=>host.children[0].querySelector('article'),
    nav:()=>host.children[0].querySelector('nav'),links:()=>all(host).filter(c=>c.tag==='a')};
}
(async()=>{
  for(const [role,member] of [['Auditor',false],['System Administrator',true]]){
    const f=fixture(403,role,member);
    await f.ctx.staffResearch();
    assert.equal(f.calls.length,0);assert.equal(f.host.children.length,0);
  }
  for(const status of [401,404,500,503]){
    const f=fixture(status);await f.ctx.staffResearch();
    assert.equal(f.calls.length,1);assert.equal(f.find('Salus internal work'),undefined);
  }
  const denied=fixture(200);denied.state.denyCase=true;
  await denied.ctx.staffResearch();
  assert.equal(denied.find('Salus internal work'),undefined);
  assert.equal(denied.calls.length,2);
  for(const status of [401,403,500]){
    const f=fixture();
    f.state.internal=async()=>{throw {status}};
    await f.ctx.staffResearch();await f.open();
    assert.match(f.body().text,status===403?/active internal assignment/:status===401?/Sign in again/:/could not load/);
    assert.equal(f.nav().children.length,0);assert.equal(f.links().length,0);
  }
  for(const [status,role] of [[403,'System Administrator'],[200,'Assessment Director']]){
    const f=fixture(status,role);
    await f.ctx.staffResearch();
    if(status===200){
      await f.find('Ask staff assistant').onclick();
      assert.deepEqual(f.questions.pop()[3],{assessment_id:11,area:'work',question:'start'});
    }
    const count=f.calls.length;
    assert.equal(count,status===200?2:1);
    await f.open();
    assert.equal(f.nav().children.length,5);
    assert.equal(f.find('Draft'),undefined);
    for(let i=0;i<keys.length;i++){
      if(i)await f.nav().children[i].onclick();
      assert.equal(f.nav().children[i]['aria-pressed'],'true');
      assert.equal(f.body().children.filter(c=>c.tag==='details').length,5);
      assert.ok(f.find(keys[i]+' start <b>text</b>'));
      assert.doesNotMatch(f.body().html,/Assigned fixture|<b>text|Search register/);
      assert.equal(f.find('Ask staff assistant'),undefined);
      assert.equal(f.links().length,i===4?0:1);
      if(i<4){
        assert.equal(f.links()[0].href,chats[routes[i]]);
        assert.equal(f.links()[0].text,'Open '+titles[i]+' in '+(i===3?'ChatGPT':'Codex'));
        assert.equal(f.links()[0].rel,'noreferrer noopener');
      }
    }
    assert.equal(f.questions.length,0);
    assert.deepEqual(f.calls.slice(count),keys.map(()=>['/api/staff/internal-work','POST','{}']));
    assert.equal(f.ctx.activeAssessmentId,11);
    await f.root().querySelector('button').onclick();
    assert.ok(f.find('Salus internal work'));
  }
  const offline=fixture();
  offline.state.internal=async()=>({reference,chats:{},assistant:null});
  await offline.ctx.staffResearch();
  await offline.open();
  for(let i=0;i<keys.length;i++){
    if(i)await offline.nav().children[i].onclick();
    assert.equal(offline.links().length,0);
    const hints=all(offline.body()).filter(e=>e.text?.startsWith('No private shortcut configured.'));
    assert.equal(hints.length,i===4?0:1);
    if(i<4)assert.equal(hints[0].text,'No private shortcut configured. In '+(i===3?'ChatGPT':'Codex')+', select '+titles[i]+'.');
  }
  const f=fixture();
  f.state.internal=async()=>({reference,chats:{...chats,ROLLOUT:chats.ROLLOUT+'?data=x',ADVON:chats.ROLLOUT},assistant});
  await f.ctx.staffResearch();await f.open();
  assert.equal(f.links().length,0);
  await f.nav().children[3].onclick();assert.equal(f.links().length,0);
  let finish;
  f.state.answer=()=>new Promise(resolve=>{finish=resolve});
  const pending=f.find('Ask staff assistant').onclick();
  assert.deepEqual(f.questions,[['/api/staff/assistant','POST','1',{internal:true,area:'advance',question:'start'}]]);
  await f.nav().children[2].onclick();
  finish({ok:true,json:async()=>({answer:'Late answer'})});await pending;
  assert.equal(f.find('Late answer'),undefined);
  const revoked=f.find('Ask staff assistant').onclick();
  f.find('Clear answers').onclick();
  finish({ok:false,status:403});await revoked;
  assert.match(f.body().text,/active internal assignment/);
  assert.equal(f.links().length,0);assert.equal(f.nav().children.length,0);
  const stale=fixture();await stale.ctx.staffResearch();await stale.open();
  stale.state.internal=()=>new Promise(resolve=>{finish=resolve});
  const old=stale.nav().children[1].onclick();
  assert.equal(stale.links().length,0);
  stale.state.internal=async()=>{throw {status:403}};
  await stale.nav().children[2].onclick();
  finish({chats,reference,assistant});await old;
  assert.equal(stale.links().length,0);assert.equal(stale.nav().children.length,0);
  console.log('Passed explicit internal work, case separation, five guides, private routing, optional guidance, revocation and stale response checks.');
})().catch(error=>{console.error(error);process.exitCode=1});
