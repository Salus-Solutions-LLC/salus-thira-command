// Private production planning, two different channels and one shared topic. No live calendar.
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
    window.topics=[]
    const channels=[{code:"salus",label:"Salus",kind:"both"},{code:"hftp",label:"HFTP",kind:"both"},
      {code:"infragard",label:"InfraGard",kind:"both"},{code:"voices",label:"Voices",kind:"channel",interview:"experience"}]
    const review={turn:1,step:"intro",sequence:"editorial",notes:{}}
    const steps=Object.fromEntries(Object.keys(names).map((k,i)=>[k,[i,i,{note:"Evidence for "+k}]]))
    const base="/api/admin/discovery"
    window.api=async(url,opt)=>{
      const q=opt?.body?JSON.parse(opt.body):{}
      if(!opt?.method&&url===base)return structuredClone({channels,topics,campaign_enabled:true,
        planning_channels:channels.slice(1).map(r=>r.code)})
      if(!opt?.method&&url.startsWith(base+"/campaign?")){
        const key=new URLSearchParams(url.split("?")[1]).get("key")
        if(!topics.some(x=>x.key===key))throw Error("Unknown item")
        return structuredClone({planning:true,staffing:true,review,steps,options:{},
          views:{Flywheel:Object.values(names)},prior:[],work_enabled:false,stage_notes_enabled:true})
      }
      calls.push(q)
      if(url===base&&q.action==="save"&&q.workspace&&q.revision===0&&q.key===""){
        const item={planning:true,key:"plan-"+q.workspace,organization:q.workspace,revision:1,status:"draft",content:q.content}
        topics.push(item)
        return structuredClone(item)
      }
      if(url===base+"/campaign/episode"&&q.key==="plan-"+q.organization&&q.revision===1&&q.turn===1&&q.step==="interview"){
        if(q.action==="read")return {status:"setup",can_save:true,planning:true}
        if(q.action==="suggest")return {status:"suggestions",candidates:[],coverage:[],planning:true}
        if(q.action==="select"&&q.confirm===true&&!q.preferred)return {status:"selected",selected:q.guests,planning:true,checkpoint:"reviewed"}
      }
      throw Error("Unexpected action "+url)
    }
  },{org,names})
  for(const file of ["flywheel-recorder","discovery-manager"])await page.addStyleTag({path:path.join(__dirname,"../static/"+file+".css")})
  for(const file of ["flywheel-team","flywheel-episode","discovery-manager"])await page.addScriptTag({path:path.join(__dirname,"../static/"+file+".js")})
  await page.evaluate(()=>SalusDiscovery.open())
}
;(async()=>{
  const browser=await engine.launch(browserName==="chromium"&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
  const errors=[],external=[]
  let flows=0
  try{
    for(const width of [1280,768,390,320]){
      const page=await browser.newPage({viewport:{width,height:840},hasTouch:width<500,isMobile:browserName!=="firefox"&&width<500,offline:true,serviceWorkers:"block"})
      page.setDefaultTimeout(5500)
      page.on("pageerror",e=>errors.push(e.message))
      await page.route("**/*",r=>{external.push(r.request().method());return r.abort()})
      await localPage(page,"all")
      const find=s=>page.locator(s),control=s=>find('[data-dl="'+s+'"]'),op=s=>find('[name=operation][value='+s+']')
      const press=async el=>width<500?el.tap():el.click()
      const fits=()=>page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)
      const button=name=>page.getByRole("button",{name,exact:true})
      const clean=async()=>assert(await fits(),"Overflow at "+width)
      for(const org of ["hftp","infragard","voices"]){
        await press(control("org:"+org));await press(control("new"))
        assert.equal(await find("[name=workspace]").inputValue(),org)
        await find("[name=title]").fill("Fictional service interruption")
        await find("[name=category]").fill("Practice")
        await find("[name=summary]").fill("A team learns to prepare for a service interruption.")
        await clean()
        await press(button("Save draft"))
        const step=find('li [data-dl="stage:interview"]')
        await step.waitFor()
        await press(step)
        await button("Find guests").waitFor()
        assert.equal(await button("Assign roles").count(),1)
        assert.equal(await find('[data-dl^="room:"],[data-dl^="produce:"],[data-dl="publish"]').count(),0)
        await clean()
        await press(button("Find guests"))
        await page.getByLabel("Suggest another guest").fill("Alex Example")
        await press(button("Use this name"));await press(button("Review selection"))
        assert.equal(await find('dialog input[type="datetime-local"]').count(),0)
        await press(button("Save guest list"))
        await page.getByText(/Private guest list saved/).waitFor()
        assert(await find("dialog").evaluate(d=>d.scrollWidth<=d.clientWidth+1))
        await press(find("dialog").getByRole("button",{name:"Close",exact:true}))
        assert.match(await find("#dl-picked").innerText(),/Alex Example/)
        await clean()
        const actions=await page.evaluate(()=>calls.slice(-4))
        assert.deepEqual(actions.map(v=>v.action),["save","read","suggest","select"])
        assert.equal(actions[0].workspace,org)
        assert(actions.slice(1).every(v=>v.organization===org&&v.key==="plan-"+org))
        assert.deepEqual(actions[3].guests.map(p=>p.name),["Alex Example"])
        assert.equal(await page.evaluate(()=>calls.length),4*((flows%3)+1))
        await press(control("cancel"))
        assert.equal(await control("review").count(),0)
        flows++
      }
      await page.close()
    }
    assert.deepEqual(errors,[]);assert.deepEqual(external,[])
    console.log(browserName,"verified",flows,"private plans with separate guest lists. No mail, calendar or publication requests.")
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
