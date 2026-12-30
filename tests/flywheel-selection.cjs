// Simulate all Flywheel scopes with fictional topics. Never send a request outside this browser.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path')
const {chromium}=require('playwright')
const root=path.resolve(__dirname,'..')
const names={intro:'Topic introduction or alert',interview:'Podcast with one subject matter expert',
  paper:'White paper',board:'Topic board discussion',panel:'Expert panel podcast',after_action:'After-action report'}
const fields={
 intro:{audience:'Who needs to know and what decision do they face?',signal:'What changed, and why does it matter now?',source:'Source, confidence and limits',question:'What question should the first expert address?'},
 interview:{expert:'One subject matter expert and the perspective needed'},
 paper:{thesis:'What decision should this white paper inform?'},
 board:{discussion:'Question for this topic’s discussion board'},
 panel:{challenge:'Which claims and objections should the panel test?'},
 after_action:{limits:'What remains untested or disputed?'}
}
const label='Choose the whole step or one question'
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
 let checks=0,selected=0
 try{
 for(const width of [1366,683,390,320]){
  const p=await b.newPage({viewport:{width,height:835},reducedMotion:'reduce'})
  const errors=[],external=[]
  p.setDefaultTimeout(5500)
  p.on('pageerror',e=>errors.push(e.message))
  await p.route('**/*',r=>{external.push(r.request().method());return r.abort()})
  await p.setContent('<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0}main{max-width:1100px;margin:auto}</style><main id="content"></main>')
  await p.evaluate(({fields,names})=>{
   Object.assign(window,{accessState:{role:'System Administrator',auth_mode:'oidc',clearance:'Highly Sensitive'},currentRole:'System Administrator',currentView:'discovery',isProtectedMember:()=>false,
     esc:x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;'),calls:[]})
   window.api=async(url,opt)=>{
    if(opt?.method){
      const q=JSON.parse(opt.body),staff=q.field!=='step';calls.push(q)
      return {state:{run:'draft',read:'draft',approve:'approved',publish:staff?'filed':'queued'}[q.action],fingerprint:'example',owner:true,
        route:staff?{staff:'Private Flywheel record'}:{library:'Discovery Library'},content:'Public example <b>exercise</b>'}
    }
    if(url.includes('/campaign?'))return {review:{step:window.step,notes:{},turn:1,sequence:'editorial',question:'Who received the alert?'},
      steps:Object.fromEntries(Object.keys(fields).map((k,i)=>[k,[i,i,fields[k]]])),views:{Flywheel:Object.values(names)},options:{},prior:[],work_enabled:true}
    return {topics:['salus','hftp','infragard'].map(organization=>({key:organization+'-sample',organization,content:{title:'Fictional alert',resources:[],category:'Exercise',summary:'Exercise',question:'Who received the alert?'},revision:0,status:'public',live:'https://example.test/sample',board:'https://example.test/board'})),campaign_enabled:true}
   }
  },{fields,names})
  for(const ext of ['css','js'])await p[ext==='css'?'addStyleTag':'addScriptTag']({path:path.join(root,'static','discovery-manager.'+ext)})
  const click=key=>p.locator('[data-dl="'+key+'"]').click()
  const choice=p.getByLabel(label,{exact:true}),box=p.locator('#dl-work-scope')
  const publish=p.locator('[data-dl="work-publish:step"]')
  for(const org of ['salus','hftp','infragard'])for(const [key,title] of Object.entries(names)){
    await p.evaluate(step=>{window.step=step;return SalusDiscovery.open()},key)
    await click('org:'+org);await click('campaign')
    await choice.waitFor()
    assert.equal(await p.getByRole('combobox',{name:label,exact:true}).count(),1)
    assert.equal(await choice.getAttribute('aria-describedby'),'dl-work-kind dl-work-subject')
    assert.equal(await box.getAttribute('aria-live'),'polite')
    assert.equal(await p.getByRole('group',{name:'Whole step '+title,exact:true}).count(),1)
    if(key==='intro'){
      await choice.focus()
      await p.keyboard.press('ArrowDown')
      assert.equal(await choice.inputValue(),'audience')
      assert.equal(await box.locator('span').textContent(),fields.intro.audience)
      assert.equal(await publish.isDisabled(),true)
      await p.keyboard.press('ArrowUp')
    }
    assert.equal(await choice.inputValue(),'step')
    assert.equal(await box.locator('strong').textContent(),'Whole step')
    assert.equal(await box.locator('span').textContent(),title)
    assert.equal(await p.locator('.dlCycle li').count(),6)
    assert.equal(await publish.isDisabled(),true)
    assert.equal(await p.locator('#dl-work-scope').count(),1)
    assert.equal(await p.locator('#dl-work-target').count(),1)
    for(const [field,question] of Object.entries(fields[key])){
      await choice.selectOption(field)
      assert.equal(await box.locator('span').textContent(),question)
      assert.equal(await box.locator('strong').textContent(),'One question · Private')
      assert.equal(await p.getByRole('group',{name:'One question · Private '+question,exact:true}).count(),1)
      assert.equal(await publish.textContent(),'File privately')
      assert(await publish.isDisabled())
      assert(await box.isVisible())
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
      if(key==='intro'&&org==='salus'&&field==='signal'&&process.env.SALUS_QA_DIR){
        await p.locator('.dlWork').screenshot({path:process.env.SALUS_QA_DIR+'-scope-'+width+'.png'})
      }
      selected++
    }
    assert.equal(await p.evaluate(()=>calls.length),0)
    if(key==='intro'){
      await click('work-run:step');await click('work-read:step')
      assert.equal(await p.locator('.dlWorkStatus b').count(),0)
      await p.locator('[data-check]').check();await click('work-approve:question')
      assert.equal(await publish.isDisabled(),false)
      await choice.selectOption('step')
      assert.equal(await publish.textContent(),'Publish')
      assert(await publish.isDisabled())
      assert.equal(await p.locator('.dlWorkStatus').innerText(),'')
      assert.equal(await box.locator('span').textContent(),title)
      await click('work-read:step')
      const sent=await p.evaluate(()=>calls.splice(0))
      assert.deepEqual(sent.map(q=>q.action),['run','read','approve','read'])
      assert.deepEqual(sent.map(q=>q.field),['question','question','question','step'])
      assert.equal(sent[3].fingerprint,'')
      assert(sent.every(q=>q.organization===org&&q.step===key&&q.key===org+'-sample'&&q.turn===1))
    }
    checks++
  }
  await p.evaluate(()=>{currentRole='Client Executive';SalusDiscovery.navigation()})
  assert.equal(await p.locator('.dlWork').count(),0)
  assert.deepEqual(errors,[]);assert.deepEqual(external,[])
  await p.close()
 }
 console.log('Passed',checks,'organization and stage layouts,',selected,'question selections. No network requests.')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
