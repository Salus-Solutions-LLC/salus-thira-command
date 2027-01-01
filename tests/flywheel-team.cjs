// Fictional assignments only. Runs with the browser offline.
const assert=require("node:assert/strict"),path=require("node:path")
const browserName=process.argv[2]||"chromium"
assert(["chromium","firefox","webkit"].includes(browserName))
const engine=require("playwright")[browserName]
;(async()=>{
  const browser=await engine.launch(browserName==="chromium"&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
  const external=[],errors=[]
  try{
    for(const width of [1280,390,320]){
      const page=await browser.newPage({viewport:{width,height:780},hasTouch:width<400,offline:true})
      page.on("pageerror",e=>errors.push(e.message))
      page.setDefaultTimeout(4800)
      await page.route("**/*",route=>{external.push(route.request().method());return route.abort()})
      await page.setContent('<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><nav id="nav"><button data-view="discovery">Library</button></nav><main></main>')
      await page.evaluate(()=>{
        window.accessState={authenticated:true,auth_mode:"oidc",role:"Assessment Director"}
        window.isProtectedMember=()=>false
        window.writes=[];window.calls=0
        const all={intro:{signal:"What changed?"},interview:{questions:"Questions"},paper:{thesis:"Decision"},
          board:{discussion:"Discussion"},panel:{experts:"Which perspectives?"},after_action:{intent:"Intended outcome"}}
        window.tasks=[{organization:"salus",label:"Salus",key:"sample-salus",turn:1,revision:0,checkpoint:"sample-1",
          title:"Fictional exercise",summary:"A site is preparing a readiness exercise.",
          roles:["lead"],fields:all,notes:{}},
          {organization:"hftp",label:"HFTP",key:"sample-hftp",turn:2,revision:3,checkpoint:"sample-2",
          title:"Fictional exercise",summary:"A hotel is preparing a readiness exercise.",roles:["panel"],fields:{panel:all.panel},notes:{}}]
        window.api=async(url,opt)=>{
          if(url==="/api/staff/flywheel"){calls++;return {assignments:structuredClone(tasks)}}
          if(opt?.method==="POST"&&url==="/api/staff/flywheel/notes"){
            const v=JSON.parse(opt.body);writes.push(v)
            const item=tasks.find(t=>t.organization===v.organization)
            if(v.key!==item.key||v.revision!==item.revision||v.checkpoint!==item.checkpoint||!item.fields[v.step])throw Error("scope")
            item.revision++;item.notes[v.step]=v.fields;return {revision:item.revision}
          }
          throw Error("Unexpected action")
        }
        window.SalusEpisode={clear(){},open:({step,organization,title})=>window.guide=[step,organization,title]}
      })
      await page.addStyleTag({path:path.join(__dirname,"../static/flywheel-recorder.css")})
      await page.addScriptTag({path:path.join(__dirname,"../static/flywheel-team.js")})
      const btn=name=>page.getByRole("button",{name,exact:true})
      const click=async element=>width<400?element.tap():element.click()
      await page.evaluate(()=>SalusPodcastTeam.navigation())
      await btn("My Flywheel work").waitFor()
      await page.evaluate(()=>{document.querySelector("nav").replaceChildren();SalusPodcastTeam.navigation()})
      await click(btn("My Flywheel work"))
      await btn("White paper").waitFor()
      assert.equal(await btn("Find guests and plan podcast").count(),0)
      await click(btn("White paper"))
      await page.getByLabel("Decision",{exact:true}).fill("Check the drill result against the roster.")
      page.once("dialog",x=>x.dismiss())
      await click(btn("Discussion"))
      assert.match(await page.locator("textarea").inputValue(),/roster/)
      await click(btn("Save team notes"))
      await page.getByText(/Notes saved/).waitFor()
      assert.deepEqual(await page.evaluate(()=>writes),[{organization:"salus",key:"sample-salus",turn:1,revision:0,
        checkpoint:"sample-1",step:"paper",fields:{thesis:"Check the drill result against the roster."}}])
      await page.locator("dialog select").selectOption({index:1})
      await page.getByText(/A hotel is preparing/).waitFor()
      assert.equal(await btn("White paper").count(),0)
      assert.equal(await page.locator("textarea").inputValue(),"")
      await click(btn("Find guests and plan podcast"))
      assert.deepEqual(await page.evaluate(()=>window.guide),["panel","HFTP","Fictional exercise"])
      assert.equal(await page.locator("dialog a").count(),1)
      assert.match(await page.locator("dialog a").getAttribute("href"),/key=sample-hftp.*step=panel/)
      assert.equal(await page.locator("dialog").evaluate(d=>d.scrollWidth<=d.clientWidth+1),true)
      await page.evaluate(()=>{accessState.role="Client Executive";SalusPodcastTeam.navigation()})
      assert.equal(await page.locator("dialog,#sal-podcast-work").count(),0)
      await page.evaluate(()=>{accessState={authenticated:true,auth_mode:"oidc",role:"Program Owner"};tasks=[];SalusPodcastTeam.navigation()})
      assert.equal(await btn("My Flywheel work").count(),0)
      await page.close()
    }
    assert.deepEqual(errors,[]);assert.deepEqual(external,[])
    console.log(browserName,"passed scoped notes, role switch, channel isolation and recording access at 3 widths.")
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
