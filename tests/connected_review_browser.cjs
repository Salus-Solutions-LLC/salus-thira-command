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
  // An interrupted first attempt, a new revision and a new reviewer do not
  // move the original review target. The separate task may have started earlier.
  await p.evaluate(()=>{
    const prior=window.api;
    window.api=async (url,options)=>{
      const data=await prior(url,options);
      if(!url.endsWith("/read"))return data;
      return {...data,stage:window.testStage,sequence:2,history:[
        {at:"2026-12-28T04:30:00Z",due:"2026-12-29T04:30:00Z",action:"research",revision:1,owner:5},
        {at:"2026-12-30T10:15:00Z",due:"2026-12-31T10:15:00Z",action:"research",revision:2,owner:8}
      ]};
    };
  });
  for(const [destination,stage] of [["Knowledge Library","interrupted"],["OSINT Library","research"],
      ["Discovery Library","revision changed"],["Flywheel","suspended"]]){
    await p.evaluate(([d,s])=>{
      window.testStage=s;
      const root=document.getElementById("content");
      root.replaceChildren();
      SalusConnectedReview(root,{key:"power",revision:2},()=>true,iso=>iso,d);
    },[destination,stage]);
    await p.getByText("Review permitted evidence",{exact:true}).click();
    await p.locator(".dlEvidence h4").waitFor({timeout:2500});
    const reviewText=await p.locator(".dlEvidence").innerText();
    assert.match(reviewText,/Original review target · 2026-12-29T04:30:00Z/);
    assert.match(reviewText,/Latest action by reviewer #8/);
    assert.match(reviewText,/task deadline/i);
    assert.doesNotMatch(reviewText,/2026-12-31/);
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  }
  for(const [stage,receipts,time,phrase] of [
    ["qualify",1,0,"Still to verify · OSINT Library, Discovery Library, Flywheel"],
    ["qualify",4,0,"Use Flywheel to record the next drill"],
    ["exercise",2,45,"Still to verify · Discovery Library, Flywheel"],
    ["exercise",4,81,"29 seconds slower"],
    ["exercise",4,53,"1 second slower"],
    ["exercise",4,52,"Time unchanged"],
    ["exercise",4,51,"1 second faster"],
    ["exercise",4,45,"7 seconds faster"],
    ["exercise",4,null,"Check the original exercise record"],
    ["suspended",0,22,"Reuse stopped"]
  ]){
    await p.evaluate(([s,count,after])=>{
      window.testStage=s;
      if(!window.originalApi)window.originalApi=window.api;
      window.api=async(url,options)=>{
        const data=await window.originalApi(url,options);
        if(!url.endsWith("/read"))throw Error("Unexpected submission");
        data.confirmed=data.destinations.slice(0,count);
        data.returned_topics=s==="exercise" && count===4?["Roster <img src=x>"]:[];
        data.history.push({action:"exercise",revision:1,before:85,after:15,owner:9,at:"2026-12-28T08:00:00Z"});
        if(after!==null)data.history.push({action:"exercise",revision:2,before:52,after,owner:9,at:"2026-12-28T10:00:00Z"});
        return data
      };
      const root=document.getElementById("content");
      root.replaceChildren();
      SalusConnectedReview(root,{key:"power",revision:2},()=>true,iso=>iso,"Knowledge Library");
    },[stage,receipts,time]);
    await p.getByText("Review permitted evidence",{exact:true}).click();
    await p.locator(".dlEvidence h4").first().waitFor({timeout:2500});
    const text=await p.locator(".dlEvidence").innerText();
    assert.ok(text.includes(phrase),phrase);
    const returned=p.locator(".dlReturned");
    assert.equal(await returned.count(),stage==="exercise" && receipts===4?1:0);
    if(await returned.count()){
      await returned.locator("summary").click();
      assert.equal(await returned.locator("li").innerText(),"Roster <img src=x>");
      assert.equal(await returned.locator("img").count(),0);
    }
    if(stage==="exercise" && time!==null)assert.ok(text.includes(time<52?"Check missed contacts":"record a retest"));
    if(stage!=="exercise")assert.ok(!text.includes("Latest drill"));
    if(stage==="exercise" && receipts===4)assert.ok(text.includes("Check whether the change worked"));
    assert.equal(await p.locator('.dlEvidence [data-operation="confirm"]').count(),0);
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  }
  for(const stage of ["qualify","exercise"]){
    for(const dest of ["Knowledge Library","OSINT Library","Discovery Library","Flywheel"]){
      await p.evaluate(([state,place])=>{
        window.testStage=state;
        window.lastReceipt=null;
        window.api=async(url,options)=>{
          if(!url.endsWith("/read")){
            if(window.lastReceipt)throw Error("Duplicate confirmation");
            window.lastReceipt=JSON.parse(options.body);
            return {};
          }
          const data=await window.originalApi(url,options);
          data.confirmed=data.destinations.filter(x=>window.lastReceipt || x!==place);
          return data;
        };
        const root=document.getElementById("content");
        root.replaceChildren();
        SalusConnectedReview(root,{key:"power",revision:2},()=>true,iso=>iso,place);
      },[stage,dest]);
      await p.getByText("Review permitted evidence",{exact:true}).click();
      const receipt=p.locator('[data-operation="confirm"]');
      const label=stage==="exercise"?"Confirm drill result":"Confirm decision";
      assert.deepEqual(await receipt.locator("option").allTextContents(),["Choose a record",dest]);
      assert.ok((await receipt.innerText()).includes(stage==="exercise"?"result and its limitations":"use of this decision"));
      await receipt.locator("select").selectOption(dest);
      await receipt.locator("textarea").fill("Fictional receipt");
      await receipt.getByRole("button",{name:label,exact:true}).click();
      await receipt.waitFor({state:"detached",timeout:2500});
      assert.deepEqual(await p.evaluate(()=>window.lastReceipt),{key:"power",revision:2,
        permitted:true,action:"confirm",sequence:2,destination:dest,evidence:"Fictional receipt"});
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    }
  }
  await p.evaluate(()=>{window.api=window.originalApi});
  await p.evaluate(()=>{window.testStage="research"});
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
