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
    const steps={"intro": [0, 0, {"audience": "Who needs to know and what decision do they face?", "signal": "What changed, and why does it matter now?", "source": "Source, confidence and limits", "question": "What question should the first expert address?"}], "interview": [1, 1, {"expert": "One subject matter expert and the perspective needed", "questions": "Questions, assumptions and limits", "claims": "Claims to verify independently for the white paper", "permission": "Consent, attribution and recording rights reference", "access": "Reviewed recording and accessible transcript reference", "reviewed": "Podcast review"}], "paper": [2, 2, {"thesis": "What decision should this white paper inform?", "evidence": "Two research passes and independent primary sources", "counter": "Contrary evidence and corrections to the interview", "action": "Operational recommendations and how to test them", "basis": "Reviewed white paper and supporting references"}], "board": [3, 3, {"discussion": "Question for this topic\u2019s discussion board", "feedback": "Non-identifying objections and practical experience", "gaps": "Which claims need challenge by the panel?", "reuse": "Permission and attribution limits"}], "panel": [4, 4, {"experts": "Complementary subject matter experts and independent perspectives", "challenge": "Which claims and objections should the panel test?", "findings": "Agreement, dissent and unresolved questions", "permission": "Each participant\u2019s consent and release reference", "access": "Reviewed recording and accessible transcript reference", "reviewed": "Podcast review"}], "after_action": [5, 5, {"intent": "What did we expect?", "result": "What happened and what evidence supports it?", "limits": "What remains untested or disputed?", "change": "What will change, including any white paper corrections?", "review": "Responsible role, due date and verification method", "reuse": "Approved lessons and limits on reuse", "comprehension_count": "Correct answers / responses to the comprehension check", "voluntary_count": "Voluntary next steps / people offered a choice", "question": "What should the next cycle investigate?"}]}
    const plan={fields:{"intro": {"audience": "Practice draft for intro audience [1].", "signal": "Practice draft for intro signal [1].", "source": "Practice draft for intro source [1].", "question": "Practice draft for intro question [1]."}, "interview": {"expert": "Practice draft for interview expert [1].", "questions": "Practice draft for interview questions [1].", "claims": "Practice draft for interview claims [1].", "permission": "Pending \u2022 Obtain the guest\u2019s recording and attribution consent and link the signed release.", "access": "Pending \u2022 Check the recording and accessible transcript, then link the reviewed files.", "reviewed": "Review incomplete"}, "paper": {"thesis": "Practice draft for paper thesis [1].", "evidence": "Practice draft for paper evidence [1].", "counter": "Practice draft for paper counter [1].", "action": "Practice draft for paper action [1].", "basis": "Practice draft for paper basis [1]."}, "board": {"discussion": "Practice draft for board discussion [1].", "feedback": "Pending \u2022 Compare actual objections and practical examples once the discussion has been reviewed.", "gaps": "Practice draft for board gaps [1].", "reuse": "Pending \u2022 Confirm reuse rights and remove identifying details before using any comment."}, "panel": {"experts": "Practice draft for panel experts [1].", "challenge": "Practice draft for panel challenge [1].", "findings": "Pending \u2022 Check the panel transcript for agreement, disagreement and unanswered questions.", "permission": "Pending \u2022 Verify each panelist\u2019s recording and release terms separately.", "access": "Pending \u2022 Review the panel recording, speaker labels and transcript before linking them.", "reviewed": "Review incomplete"}, "after_action": {"intent": "Practice draft for after_action intent [1].", "result": "Pending \u2022 Compare observed outcomes against the intended result using reviewed records.", "limits": "Practice draft for after_action limits [1].", "change": "Practice draft for after_action change [1].", "review": "Practice draft for after_action review [1].", "reuse": "Pending \u2022 Confirm which lessons may be shared, with whom and under what conditions.", "comprehension_count": "Pending \u2022 Check correct answers against the total responses received.", "voluntary_count": "Pending \u2022 Check voluntary next steps against the number of people offered a choice.", "question": "Practice draft for after_action question [1]."}},count:21,total:34,coverage:[{name:'Knowledge Library',state:'checked',checked:2,matched:1}],sources:['https://example.org/one']}
    review.notes.intro={audience:"Saved private audience"}
    window.api=async(url,opt)=>{
      if(!opt?.method)return structuredClone(url.includes("/campaign?")?
        {production:true,review,steps,options:{reviewed:['Review incomplete','Approved']},views:{Flywheel:Object.values(names)},prior:[],work_enabled:true,stage_notes_enabled:true}:
        {topics:[topic],campaign_enabled:true})
      const q=JSON.parse(opt.body);calls.push(q)
      if(q.key!==topic.key||q.organization!==org||JSON.stringify(q).includes('Saved private'))throw Error("Wrong scope")
      const r=window.record??={n:0,state:"idle",step:"intro",finished:[],drafts:{},checkpoint:""}
      if(q.action==="start"&&q.fill_all===true)Object.assign(r,{state:"paused",field_plan:plan,checkpoint:"check"})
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
      await page.waitForFunction(()=>record?.state==="paused")
      await page.waitForFunction(()=>document.getElementById("dl-auto-status").textContent.includes("research draft"))
      let count=0
      for(const k of Object.keys(names)){
        await press(find("li [data-dl='stage:"+k+"']"))
        const entries=await find("#dl-fields fieldset [name]").evaluateAll(all=>all.filter(x=>['TEXTAREA','SELECT','INPUT'].includes(x.tagName)).map(x=>[x.name,x.value]))
        const expected=await page.evaluate(k=>({...record.field_plan.fields[k]}),k)
        if(k==="intro")expected.audience="Saved private audience"
        for(const [key,value] of Object.entries(expected)){
          assert(value&&entries.some(([n,v])=>n===key&&v===value),k+" "+key+" unavailable")
          count++
        }
        assert(await fits())
        choices++
      }
      assert.equal(count,34)
      assert.deepEqual(await page.evaluate(()=>calls.map(x=>x.action)),org==='salus'?['read','start']:['start'])
      await page.evaluate(()=>{currentRole="Client Executive";SalusDiscovery.navigation()})
      assert.equal(await find(".dlCampaign").count(),0)
      await page.close();flows++
    }
    assert.deepEqual(errors,[]);assert.deepEqual(external,[])
    console.log(browserName,"passed",choices,"step selections and",flows,"automatic topic flows without external requests.")
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
