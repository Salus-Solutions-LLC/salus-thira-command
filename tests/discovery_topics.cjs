const assert=require("node:assert/strict");
global.window=global;
global.currentView="discovery";
global.currentRole="System Administrator";
global.accessState={role:currentRole,auth_mode:"oidc",clearance:"Highly Sensitive"};
global.innerWidth=1024;
global.isProtectedMember=()=>false;
global.esc=s=>String(s).replaceAll('<','&lt;');
const nodes={};
const node=id=>nodes[id]??={querySelector:node,querySelectorAll:()=>[],replaceChildren(){},focus(){},innerHTML:""};
global.document={getElementById:node,querySelector:node};

const catalog=require('../discovery_catalog.json');
require('../static/discovery-manager.js');
(async()=>{
  assert.equal(catalog.length,17);
  for(const t of catalog){
    const topic={key:t.key,revision:1,status:'draft',board:t.board,
      live:'https://www.salus.solutions/discoverylibrary-old?topic='+t.key+'#salus-discovery',
      content:{...t,resources:t.docs.map(([label,url])=>({kind:'Document',label,url}))}};
    const review={review:{step:'brief',turn:1,notes:{conversation:{perspective:'<private-'+t.key}}},
      views:{staff:['Trial']},steps:{brief:[0,0,{audience:'Decision'}],conversation:[1,1,{perspective:'Perspective'}]},options:{},prior:[]};
    global.api=async url=>{
      if(url.endsWith('/discovery'))return {topics:[topic],campaign_enabled:true};
      assert(url.endsWith('/campaign?key='+t.key+'&revision=1'));
      return review;
    };
    await SalusDiscovery.open();
    assert(!node('content').innerHTML.includes('private-'+t.key));
    await node('.dlDesk').onclick({target:{closest:()=>({dataset:{dl:'campaign'}})}});
    const panel=node('.dlDetail').innerHTML;
    for(const s of [t.board,topic.live,t.question,'&lt;private-'+t.key,...t.docs.map(d=>d[1])])assert(panel.includes(s),t.key);
    assert(!panel.includes('<private-'));
  }
  console.log('17 topics matched, disclosure boundaries passed');
})().catch(e=>{console.error(e);process.exitCode=1});
