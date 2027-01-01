// Test the two controls against one private exercise. No service requests.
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
    const topic={key:org+"-exercise",organization:org,revision:0,status:"public",
      content:{title:"Fictional exercise",question:"Who received the message?",category:"Practice",resources:[]}}
    const review={turn:1,step:"intro",sequence:"editorial",notes:{}}
    const steps=Object.fromEntries(Object.keys(names).map((k,i)=>[k,[i,i,{note:"Evidence for "+k}]]))
    window.api=async(url,opt)=>{
      if(!opt?.method)return structuredClone(url.includes("/campaign?")?
        {review,steps,options:{},views:{Flywheel:Object.values(names)},prior:[],work_enabled:true,stage_notes_enabled:true}:
        {topics:[topic],campaign_enabled:true})
      const q=JSON.parse(opt.body);calls.push(q)
      if(q.key!==topic.key||q.revision!==topic.revision||q.action!=="campaign")throw Error("Unexpected write")
      const {operation,step,fields}=q.campaign
      if(operation==="advance")review.step="interview"
      if(operation==="revise")review.step=step
      review.notes[step]=fields;topic.revision++
      return structuredClone(topic)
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
      const note=find('textarea[name=note]')
      assert.equal(await control("edit").count(),0)
      await control("campaign").click()
      const steps=Object.keys(names)
      for(const list of [false,true])for(const key of list?[...steps].reverse():steps){
        const target=find((list?"li button":"svg g")+'[data-dl="stage:'+key+'"]')
        if(list)await target.click()
        else if(width<500){
          await target.scrollIntoViewIfNeeded()
          const [x,y]=await target.locator("text").evaluate(t=>{const b=t.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})
          await page.touchscreen.tap(x,y)
        }else{
          await target.focus();await page.keyboard.press(width===1280?"Enter":"Space")
        }
        assert.equal(await find("#dl-stage-title").textContent(),names[key])
        assert.equal(await find('.dlChoose [aria-pressed=true][data-dl="stage:'+key+'"]').count(),2)
        assert.equal(await find(".dlWork").count(),key==="intro"?1:0)
        assert.equal(await page.getByLabel("Evidence for "+key,{exact:true}).count(),1)
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
        choices++
      }
      assert.equal(await page.evaluate(()=>calls.length),0)
      await control("notes").click()
      assert(await note.evaluate(x=>document.activeElement===x))
      const pick=k=>find('li button[data-dl="stage:'+k+'"]').click()
      await pick("paper");await note.fill("Keep these notes")
      await pick("panel");await control("stay").click()
      assert.equal(await note.inputValue(),"Keep these notes")
      await op("prepare").click()
      await pick("intro");await pick("paper")
      assert.equal(await note.inputValue(),"Keep these notes")
      await control("topic-edit").click();await control("cancel").click()
      assert.equal(await note.inputValue(),"Keep these notes")
      await pick("board");await note.fill("Discard this");await pick("intro")
      await control("drop").click()
      await note.fill("Fictional alert");await op("advance").click()
      await find('li[aria-current] button[data-dl="stage:interview"]').waitFor()
      await pick("intro");await note.fill("Corrected alert")
      page.once("dialog",d=>d.accept());await op("revise").click()
      await op("advance").waitFor()
      assert.equal(await note.inputValue(),"Corrected alert")
      const writes=await page.evaluate(()=>calls)
      assert.deepEqual(writes.map(q=>[q.campaign.step,q.campaign.operation]),[["paper","prepare"],["intro","advance"],["intro","revise"]])
      assert(writes.every(q=>q.key===org+"-exercise"))
      assert.equal(await find('li[aria-current] button[data-dl="stage:intro"]').count(),1)
      await page.evaluate(()=>{currentRole="Client Executive";SalusDiscovery.navigation()})
      assert.equal(await find(".dlCampaign").count(),0)
      await page.close();flows++
    }
    assert.deepEqual(errors,[]);assert.deepEqual(external,[])
    console.log(browserName,"passed",choices,"step selections and",flows,"editing flows without external requests.")
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
