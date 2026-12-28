// Synthetic browser fixture. Fail if the review contacts an external service.
const assert=require('node:assert/strict'), {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{});
 try{
 for(const width of [320,390,1366]){
  const p=await browser.newPage({viewport:{width,height:850}});
  const issues=[];
  p.on('pageerror',e=>issues.push(e.message));
  await p.route('**/*',route=>{issues.push('unexpected network');return route.abort()});
  await p.setContent('<main id="content"></main>');
  await p.addStyleTag({path:'static/discovery-manager.css'});
  await p.evaluate(()=>{
    window.esc=x=>String(x??"");window.currentRole="System Administrator";
    window.currentView="discovery";
    window.isProtectedMember=()=>false;
    window.accessState={role:currentRole,auth_mode:"oidc",clearance:"Highly Sensitive"};
    const topic={key:"power",status:"suggestion",revision:1,content:{title:"Power drill",summary:"Contact exercise",question:"Who calls?",category:"Continuity",resources:[]}};
    window.calls=[];
    window.api=async (url,options={})=>{
      if(url==="/api/admin/discovery")return {topics:[topic],campaign_enabled:true};
      const payload=JSON.parse(options.body);
      calls.push(payload);
      if(!url.endsWith("/read"))return {};
      return {stage:"research",sequence:1,question:'Power failure <img onerror=throw>',history:[],
       destinations:["Knowledge Library","OSINT Library","Discovery Library","Flywheel"],confirmed:[],
       library:[{id:"one",label:"Approved record #1"}],sources:[{id:"two",label:"Fictional exercise manual",url:"https://example.invalid/"}],
       queue:[{title:"Power drill",status:"research"}]};
    };
  });
  for(const f of ["connected-review","discovery-manager"]) await p.addScriptTag({path:"static/"+f+".js"});
  await p.evaluate(()=>SalusDiscovery.open());
  assert.ok(await p.locator(".dlEvidence").count(),await p.locator("body").innerText());
  const review=async()=>{
   await p.getByText("Review permitted evidence",{exact:true}).click({timeout:2500});
   await p.locator("[name=library_source]").selectOption("one",{timeout:2500});
   await p.locator("[name=public_source]").selectOption("two");
   assert.equal(await p.locator(".dlEvidence img").count(),0);
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  };
  await review();
  await p.locator("[name=evidence]").fill("Dated synthetic evidence");
  await p.locator("[name=decision]").fill("Test an alternate contact plan");
  await p.getByText("Send for independent review",{exact:true}).click();
  assert.equal(await p.evaluate(()=>calls.filter(c=>c.action==="propose").length),1);
  for(const destination of ["Knowledge Library","OSINT Library"]){
    await p.evaluate(d=>{const root=document.getElementById("content");root.replaceChildren();SalusReviewTopics(root,d)},destination);
    await p.locator(".dlSource button").click();
    await p.locator(".dlSource select").first().selectOption("power");
    await review();
  }
  await p.evaluate(()=>{window.accessState=null;window.currentRole="Client Executive";SalusDiscovery.navigation()});
  assert.equal(await p.locator(".dlEvidence").count(),0);
  assert.deepEqual(issues,[]);
  await p.close();
  console.log("Private topic controls passed at "+width+"px");
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
