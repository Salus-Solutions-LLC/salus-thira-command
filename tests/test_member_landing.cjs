'use strict';
// Check the actual initialization path with fictional sessions and no network.
const fs=require('node:fs'), assert=require('node:assert/strict'), vm=require('node:vm');
const js=fs.readFileSync('static/app.js','utf8');
const start=js.indexOf('async function initialize(){');
const end=js.indexOf('  renderIdentity();',start);
assert(start>=0 && end>start);
const memberFunction=js.match(/function isProtectedMember\(\)\{[^}]+\}/)[0];
const init=memberFunction+'\n'+js.slice(start,end)+'  return currentView; } initialize();';
(async()=>{
 for(const member of [true,false])for(const signIn of [true,false])for(const draft of [true,false])for(const purchase of [true,false])for(const entry of ['level1a','overview']){
 const mode={auth_mode:'oidc',customer_signin_available:signIn,level1a_draft_available:draft,level1a_purchase_available:purchase};
 const mock={URLSearchParams,currentView:'overview',window:{location:{search:'?view='+entry}},fetch:async path=>({ok:true,json:async()=>path==='/api/system/mode'?mode:{role:member?'Client Executive':'System Administrator'}}),api:async path=>{assert.equal(path,'/api/salcapa/workspace');return {experience:member?'Protected Member':'Staff'}},applyWorkspaceNavigation:()=>{}};
 const expected=member && signIn && !draft && !purchase?'overview':entry;
 assert.equal(await vm.runInNewContext(init,mock),expected);
 }
 console.log('32 landing combinations passed');
})().catch(e=>{console.error(e);process.exitCode=1});
