// Automatic topic work uses only the selected organization and reviewed topic. Offline fixture.
const assert=require("node:assert/strict"),path=require("node:path")
const browserName=process.argv[2]||"chromium"
assert(["chromium","firefox","webkit"].includes(browserName))
const engine=require("playwright")[browserName]
const names={intro:"Introduction or alert",interview:"Single-expert podcast",paper:"White paper",
  board:"Topic discussion",panel:"Expert panel podcast",after_action:"After-action report"}
async function localPage(page,org){
  await page.setContent('<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>*{box-sizing:border-box}body{margin:0}</style><main id="content"></main>')
  await page.evaluate(({org,names})=>{
    Object.assign(window,{currentView:"discovery",currentRole:"System Administrator",isProtectedMember:()=>false,
      accessState:{role:"System Administrator",auth_mode:"oidc",clearance:"Highly Sensitive"},calls:[],
      esc:x=>String(x??"").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll('"',"&quot;")})
    const topic={production:true,key:org+"-exercise",organization:org,revision:0,status:"public",
      content:{title:"Fictional exercise",question:"Who received the message?",category:"Practice",resources:[]}}
    const review={turn:1,step:"intro",sequence:"editorial",notes:{}}
    const steps=Object.fromEntries(Object.keys(names).map((k,i)=>[k,[i,i,{note:"Evidence for "+k}]]))
    window.api=async(url,opt)=>{
      if(!opt?.method)return structuredClone(url.includes("/campaign?")?
        {production:true,review,steps,options:{},views:{Flywheel:Object.values(names)},prior:[],work_enabled:true,stage_notes_enabled:true}:
        {topics:[topic],campaign_enabled:true})
      const q=JSON.parse(opt.body);calls.push(q)
      if(q.key!==topic.key||q.organization!==org||q.turn!==1||q.revision!==0||
          !url.endsWith("/campaign/production")||(q.action==="start"&&q.fill_all!==true)||
          Object.keys(q).sort().join(",")!==(q.action==="start"?"action,checkpoint,fill_all,key,organization,revision,turn":"action,checkpoint,key,organization,revision,turn"))throw Error("Wrong scope")
      const step=Object.keys(names),r=window.record??={n:0,state:"idle",step:"intro",finished:[],drafts:{},checkpoint:""}
      if(q.action==="start"&&r.state==="idle")r.state="ready"
      else if(q.action==="continue"&&r.state==="ready"){
        if(r.checkpoint!==q.checkpoint)throw Error("Stale checkpoint")
        await new Promise(done=>setTimeout(done,35))
        const k=step[r.n]
        r.drafts[k]={body:"Exercise only [1]. <img src=x onerror=alert(1)>",fields:{note:"Practice field for "+k},
          sources:["https://example.org/evidence","javascript:fake","https://example:private@example.org/"]}
        if((k==="interview"||k==="panel")&&!r.received)r.state="recording"
        else{
          r.received=false;r.finished.push(k);r.step=step[++r.n]||step[5]
          if(r.n===step.length)r.state="complete"
        }
      }else if(q.action==="resume"&&r.state==="recording"){
        r.received=true;r.state="ready"
      }
      r.checkpoint=r.state==="idle"?"":r.n+"_"+r.state
      return structuredClone(r)
    }
  },{org,names})
  const file=path.join(__dirname,"..","static","discovery-manager")
  await page.addStyleTag({path:file+".css"})
  await page.addScriptTag({path:file+".js"})
  await page.evaluate(()=>SalusDiscovery.open())
}
;(async()=>{
  const browser=await engine.launch(browserName==="chromium"&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
  const errors=[],external=[]
  let choices=0,flows=0
  try{
    for(const width of [1280,760,390,320])for(const org of ["salus","hftp","infragard"]){
      const page=await browser.newPage({viewport:{width,height:840},hasTouch:width<500,isMobile:browserName!=="firefox"&&width<500,offline:true,serviceWorkers:"block"})
      page.setDefaultTimeout(5500)
      page.on("pageerror",e=>errors.push(e.message))
      await page.route("**/*",r=>{external.push(r.request().method());return r.abort()})
      await localPage(page,org)
      const find=s=>page.locator(s),control=s=>find('[data-dl="'+s+'"]'),op=s=>find('[name=operation][value='+s+']')
      const press=async el=>width<500?el.tap():el.click()
      const fits=()=>page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)
      const wait=async n=>page.waitForFunction(n=>record.n===n&&record.state===(n===6?"complete":"recording"),n)
      assert(await fits())
      if(org==="salus"){
        await press(control("campaign"))
        await page.waitForFunction(()=>document.getElementById("dl-auto-status").textContent.includes("Ready to check"))
        assert.deepEqual(await page.evaluate(()=>calls.map(x=>x.action)),["read"])
        await press(control("produce:start"))
      }else await press(control("topic-start"))
      for(const n of [1,4]){
        await wait(n)
        await find("#dl-auto-results details[open]").waitFor()
        const k=Object.keys(names)[n]
        assert.match(await find("#dl-auto-status").innerText(),n===1?/single-expert/:/expert panel/)
        assert.equal(await find("li [aria-pressed=true]").getAttribute("data-dl"),"stage:"+k)
        assert.equal(await find("svg [aria-pressed=true]").getAttribute("data-dl"),"stage:"+k)
        assert.equal(await find("#dl-auto-results details[open] img").count(),0)
        assert.equal(await find("#dl-auto-results details[open] .dlDraftText a").getAttribute("href"),"https://example.org/evidence")
        assert.equal(await find("#dl-auto-results details[open] a").count(),2)
        assert.equal(await find("#dl-fields textarea[name=note]").inputValue(),"Practice field for "+k)
        assert.equal(await find("#dl-fields [data-dl^=work-]").count(),0)
        assert(await fits())
        await press(control("produce:resume"))
      }
      await wait(6)
      await find("#dl-auto-results details:nth-child(6)").waitFor()
      assert.match(await find("#dl-auto-status").innerText(),/6 of 6 published/)
      assert.equal(await find("li button small").allTextContents().then(x=>x.filter(y=>y==="Published").length),6)
      for(const k of Object.keys(names)){
        await press(find("li [data-dl='stage:"+k+"']"))
        assert.equal(await find("#dl-fields textarea[name=note]").inputValue(),"Practice field for "+k)
        assert(await fits())
        choices++
      }
      await control("cancel").first().click()
      await control("topic-start").click()
      await find("#dl-auto-results details:nth-child(6)").waitFor()
      assert.equal(await page.evaluate(()=>calls.filter(q=>q.action==="continue").length),8)
      assert(await page.evaluate(()=>calls.every(q=>q.key===q.organization+"-exercise")))
      await page.evaluate(()=>{currentRole="Client Executive";SalusDiscovery.navigation()})
      assert.equal(await find(".dlCampaign").count(),0)
      await page.close();flows++
    }
    assert.deepEqual(errors,[]);assert.deepEqual(external,[])
    console.log(browserName,"passed",choices,"step selections and",flows,"automatic topic flows without external requests.")
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
