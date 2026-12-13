const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync('static/app.js','utf8');
new vm.Script(src);
const functions=src.slice(src.indexOf('function isProtectedMember()'),src.indexOf('function applyWorkspaceNavigation()'));
const btn={style:{}},label={};
const ctx={document:{querySelector:s=>s.includes('research_planning')?btn:label},workspaceState:{experience:'Salus'},systemMode:{auth_mode:'oidc'}};
vm.runInNewContext(functions,ctx);
for(const role of ['System Administrator','Assessment Director','Auditor','Client Executive','Contributor']){
 ctx.currentRole=role;ctx.accessState={role};
 for(const experience of ['Salus Personnel','Protected Member','Unknown']){
  ctx.workspaceState={experience,role};ctx.syncStaffResearchNavigation();
  if(experience==='Protected Member')assert.equal(label.textContent,'Protected Member workspace');
  if(experience==='Salus Personnel')assert.equal(label.textContent,'Salus staff workspace');
  assert.equal(!btn.hidden,experience==='Salus Personnel'&&['System Administrator','Assessment Director'].includes(role));
 }
}
ctx.workspaceState={role:'Auditor',experience:'Salus Personnel'};
ctx.accessState={role:'System Administrator'};ctx.currentRole='System Administrator';
ctx.syncStaffResearchNavigation();assert.equal(btn.hidden,true);
ctx.workspaceState=null;ctx.syncStaffResearchNavigation();assert.equal(btn.hidden,true);
assert.ok(src.includes('async function render(){syncStaffResearchNavigation();'));
assert.ok(fs.readFileSync('static/index.html','utf8').includes('/static/app.js?v='));
console.log('Staff navigation, member exclusion, absent workspace and asset version passed');

const apiLine=src.split('\n').find(line=>line.startsWith('async function api('));
ctx.authHeaders=()=>({});
vm.runInNewContext(apiLine,ctx);
(async()=>{
 for(const [status,message] of [[401,/Sign in again/],[403,/No assigned work/],[500,/could not load/],[503,/could not load/]]){
  ctx.fetch=async()=>({ok:false,status,text:async()=>'private failure detail'});
  await assert.rejects(ctx.api('/synthetic'),error=>{
   assert.equal(error.status,status);
   assert.match(ctx.researchLoadMessage(error),message);
   assert.doesNotMatch(ctx.researchLoadMessage(error),/private failure detail/);
   return true;
  });
 }
 assert.match(ctx.researchLoadMessage(new TypeError('offline')),/could not load/);
 assert.ok(src.includes('if(valid(0))root.textContent=researchLoadMessage(error)'));
 console.log('Assignment access, expired session and service failures differentiated');
})().catch(error=>{console.error(error);process.exitCode=1;});
