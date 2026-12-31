// Run against the exact Wix scripts with the network blocked. Do not open a board or submit data.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium}=require('playwright'),{createHash}=require('node:crypto')
const source=file=>fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\r/g,'').trim()
const digest=text=>createHash('sha256').update(text).digest('hex')
const index=source('discovery-library-topic-index-r19.html')
const org=source('discovery-organization-links-r5.html')
const before=source('discovery-library-topic-index-r18.html')
const files=source('../20261230/existing-wix-file-controls-on-topic-cards-r3.html')
assert.equal(digest(before),'ee8ca9f7982621ad61999decc0806121349b7f8b3b2802aa6603266e52ec7c2d')
assert.equal(digest(files),'9d6919cb65c4daccd968d8637b2f6f156c3351f69106edd5b438535e6bc8bee3')
for(const str of [index,org,files]){
 assert(Buffer.byteLength(str,'utf8')<=15000)
 new (require('node:vm').Script)(str.slice(8,-9))
}
// Expanding the common filename prefix must leave all published data unchanged.
function catalog(text){
 const line=text.split('\n').find(s=>s.startsWith("const path='/discoverylibrary-old',topics="))
 const pdf=text.split('\n').find(s=>s.startsWith('const pdf='))
 assert(line&&pdf)
 const read=text=>text.replace(/"([0-9a-f]{32})"/g,'"9d89df_$1.pdf"')
 const encoded=pdf.endsWith("/ugd/9d89df_'+u+'.pdf'")
 assert(encoded||pdf.endsWith("/ugd/'+u"))
 const docs=encoded?read(line):line
 const head=docs.split('topics=')[1].split('].map(t=>')[0]+']'
 const tail=docs.split('.concat(')[1].split('].map(([key,')[0]+']'
 return [JSON.parse(head),JSON.parse(tail)]
}
assert.deepEqual(catalog(index),catalog(before))
const url='https://www.salus.solutions/discoverylibrary-old'
async function check(b,width){
 const p=await b.newPage({viewport:{width,height:840},serviceWorkers:'block',reducedMotion:'reduce'})
 const external=[],errors=[]
 p.setDefaultTimeout(5000)
 p.on('pageerror',e=>errors.push(e.message))
 await p.route('**/*',r=>{
  if(r.request().isNavigationRequest()&&r.request().url()===url)
   return r.fulfill({contentType:'text/html',body:'<!doctype html><style>body{margin:0}</style><button id=leave>Other control</button><main id=xwa8g><div id=comp-mtj6nmgz></div><div id=comp-lf1h0mjc></div></main>'})
  external.push(r.request().method())
  return r.abort()
 })
 await p.goto(url)
 for(const s of [org,index,files])await p.addScriptTag({content:s.slice(8,-9)})
 const box=p.locator('#salus-discovery'),input=box.locator('input[type=search]'),format=box.locator('[aria-label="Filter by format"]')
 const frame=()=>p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))))
 const act=()=>box.evaluate(e=>[e.shadowRoot.activeElement?.localName||'',document.activeElement?.id||''])
 const detach=async()=>{
  await p.evaluate(()=>document.getElementById('comp-mtj6nmgz').remove())
  await frame()
  assert.equal(await box.count(),1)
  assert.equal(await box.evaluate(e=>e.parentElement.id),'xwa8g')
  assert(await box.isVisible())
 }
 const mount=async()=>{
  await p.evaluate(()=>{
   const intro=document.createElement('div')
   intro.id='comp-mtj6nmgz'
   document.querySelector('#xwa8g').prepend(intro)
  })
  await frame()
  assert.equal(await box.count(),1)
  assert.equal(await box.evaluate(e=>e.parentElement.id),"comp-mtj6nmgz")
 }
 async function page(orgName){
  const address=url+(orgName==='all'?'':'?org='+orgName)+'#salus-discovery'
  await p.evaluate(address=>{history.pushState(null,'',address);dispatchEvent(new PopStateEvent('popstate'))},address)
  await frame()
  await box.locator('[data-org="'+orgName+'"][aria-current=page]').waitFor()
  assert.equal(await box.locator('.orgNav29 [aria-current]').count(),1)
  assert.equal(await input.inputValue(),'')
  assert.equal(await format.inputValue(),'All formats')
  return address
 }
 let cases=0
 for(const orgName of ['hftp','infragard','salus','all']){
  const address=await page(orgName),partner=['hftp','infragard'].includes(orgName)
  await input.fill('protection')
  await format.selectOption({label:'PDF'})
  await input.focus()
  const count=await box.locator('.index .card').count()
  assert.equal(count===0,partner)
  await detach()
  await mount()
  assert.equal(await input.inputValue(),'protection')
  assert.equal(await format.inputValue(),'PDF')
  assert.deepEqual(await act(),['input','salus-discovery'])
  assert.equal(await box.locator('.index .card').count(),count)
  if(partner){
   assert.equal(await p.locator('#comp-lf1h0mjc').isVisible(),false)
   assert.equal(await box.locator('.index a[href$=".pdf" i]').count(),0)
  }
  await p.keyboard.press('End')
  await p.keyboard.type(' test')
  assert.equal(await input.inputValue(),'protection test')
  await box.getByRole('button',{name:'Clear filters'}).click()
  await frame()
  await detach()
  await mount()
  assert.equal(await input.inputValue(),'')
  assert.equal(await format.inputValue(),'All formats')
  assert.equal(await box.locator('.orgNav29 [aria-current]').getAttribute('data-org'),orgName)
  await format.focus()
  await detach()
  await mount()
  assert.deepEqual(await act(),['select','salus-discovery'])
  await input.fill('not a real topic')
  await detach()
  await p.locator('#leave').focus()
  await mount()
  assert.deepEqual(await act(),['','leave'])
  await input.focus()
  await detach()
  await p.evaluate(()=>{const d=document.createElement('div');d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.textContent='Test dialog';document.body.append(d)})
  await mount()
  assert.equal((await act())[0],'')
  await p.locator('[role=dialog]').evaluate(d=>d.remove())
  assert.equal(p.url(),address)
  assert.equal(await p.evaluate(()=>sessionStorage.length+localStorage.length),0)
  cases++
 }
 // A direct link follows a changing introduction. User navigation always wins.
 await p.evaluate(()=>{
  document.documentElement.style.overflowAnchor='none'
  document.getElementById('comp-mtj6nmgz').style.paddingTop='380px'
  document.getElementById('xwa8g').style.paddingBottom='1500px'
 })
 const position=()=>box.evaluate(e=>Math.round(e.getBoundingClientRect().top))
 for(const [i,action] of ['wheel','touchmove','keydown','pointerdown','focus'].entries()){
  await page(i%2?'hftp':'infragard')
  await frame()
  const top=await position()
  assert(Math.abs(top-12)<=3,'Initial position '+top)
  await p.evaluate(()=>{document.getElementById('comp-mtj6nmgz').style.paddingTop='610px'})
  await frame()
  assert(Math.abs(await position()-12)<=3,'Changed position')
  await p.evaluate(action=>{
   if(action==='focus')document.getElementById('leave').focus({preventScroll:true})
   else if(action==='keydown')document.dispatchEvent(new KeyboardEvent(action,{key:'PageDown',bubbles:true}))
   else document.body.dispatchEvent(new Event(action,{bubbles:true}))
   scrollBy({top:180,behavior:'instant'})
  },action)
  await frame()
  const y=await p.evaluate(()=>scrollY)
  await p.evaluate(()=>document.getElementById('comp-mtj6nmgz').style.paddingTop='380px')
  await frame()
  assert.equal(await p.evaluate(()=>scrollY),y,'Unexpected movement after '+action)
  if(action==='focus')await p.locator('#leave').blur()
 }
 await p.evaluate(()=>{scrollTo(0,0);history.pushState(null,'','?org=hftp');dispatchEvent(new PopStateEvent('popstate'))})
 await frame()
 assert.equal(await p.evaluate(()=>scrollY),0)
 await p.evaluate(()=>{history.pushState(null,'','?view=full');dispatchEvent(new PopStateEvent('popstate'))})
 await frame()
 assert.equal(await box.count(),0)
 assert.equal(await p.evaluate(()=>!!document.querySelector('#comp-lf1h0mjc')),true)
 assert.deepEqual(errors,[])
 assert.deepEqual(external,[])
 console.log(width,cases,'organization views, inputs, continued typing, keyboard, external focus, dialog and isolation passed')
 // Compare every original file and board address in the rendered view, before synthetic data.
 const [videos,papers]=catalog(before)
 const original=videos.concat(papers.map(([key,title,category,file,question])=>({key,board:'/group/'+key+'/about',docs:[[title,file]]})))
 const prefix=before.split('\n').find(s=>s.startsWith('const pdf=')).match(/'(https:\/\/[^']+\/ugd\/)'/)[1]
 const openLocal=href=>p.evaluate(href=>{history.pushState(null,'',href);dispatchEvent(new PopStateEvent('popstate'))},href)
 let checked=0
 for(const item of original){
  await openLocal(url+'?topic='+item.key+'&org=salus#salus-discovery')
  await frame()
  assert.equal(await box.locator('article h2').count(),1)
  const links=await box.locator('a.doc').evaluateAll(all=>all.map(el=>el.href))
  assert.deepEqual(links,item.docs.map(t=>prefix+t[1]))
  assert.equal(await box.getByRole('link',{name:'Open this discussion'}).getAttribute('href'),item.board.replace('/about','/discussion'))
  assert.equal(await box.locator('.library>.bar>a').first().evaluate(e=>e.href),url+'?org=salus#salus-discovery')
  checked+=links.length
 }
 assert(checked>0)
 console.log(width,checked,'existing PDF destinations and all board links retained')
 // Test a future populated view using only local fixtures. No example goes to Wix.
 await p.goto(url)
 const orgs=[['hftp','HFTP'],['infragard','InfraGard'],['salus','Salus']]
 const examples=orgs.flatMap(([key,organization])=>Array.from({length:20},(_,i)=>({
   organization,key:'sample-'+key+'-'+i,title:organization+' example '+i,category:'Exercise',
   summary:'Fictional training topic',question:'Is every team included?',
   docs:[[organization+' document '+i,'https://example.invalid/'+key+'-'+i+'.pdf']],
   video:i%2?'https://example.invalid/'+key+'/video/'+i:null,board:'/group/sample-'+key+'-'+i+'/about'
 })))
 const marker='let host,last,frame'
 assert.equal(index.split(marker).length,2)
 const populated=index.replace(marker,'topics.splice(0,topics.length,...'+JSON.stringify(examples)+');\n'+marker)
 assert.notEqual(populated,index)
 for(const s of [org,populated,files])await p.addScriptTag({content:s.slice(8,-9)})
 const cards=box.locator('.index .card')
 for(const [key,label] of [...orgs,['all','All organizations']]){
   const link=await page(key),total=key==='all'?60:20
   assert.equal(await cards.count(),total)
   assert.equal(await box.getByRole('link',{name:'Request access to all topics'}).count(),1)
   const h=await cards.locator('h3').allTextContents()
   if(key!=='all')assert(h.every(t=>t.startsWith(label+' example ')))
   assert.equal(await p.locator('#comp-lf1h0mjc').isVisible(),false)
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false)
   await format.selectOption({label:'Video'});await frame()
   assert.equal(await cards.count(),total/2)
   await format.selectOption({label:'PDF'})
   await input.fill(key==='hftp'?'InfraGard document':'HFTP document')
   await detach();await mount()
   assert.equal(await cards.count(),key==='all'?20:0)
   await input.fill('')
   await frame()
   const pick=key==='all'?'HFTP':label
   for(const i of [0,1]){
     const topic=await box.locator('.index .card').evaluateAll((nodes,params)=>{
       const found=nodes.find(e=>e.querySelector('h3')?.textContent.replace(/\s+→$/,'')===params)
       return found?(found.href||found.querySelector('h3 a').href):null
     },pick+' example '+i)
     assert(topic)
     const dest=new URL(topic)
     assert.equal(dest.searchParams.get('org'),key==='all'?null:key)
     assert.equal(dest.searchParams.get('topic'),'sample-'+pick.toLowerCase()+'-'+i)
     await p.evaluate(href=>{history.pushState(null,'',href);dispatchEvent(new PopStateEvent('popstate'))},topic)
     await frame()
     assert.equal(await box.locator('article h2').textContent(),pick+' example '+i)
     assert.equal(await box.locator('.doc').count(),1)
     assert.equal(await box.getByRole('link',{name:'Open this discussion'}).count(),1)
     assert.equal(await box.locator('.library>.bar>a').first().evaluate(e=>e.href),link)
     await page(key)
   }
 }
 // A copied topic link must never identify a different organization as its owner.
 for(const [key,label] of orgs){
  for(const [foreign] of orgs.filter(([code])=>code!==key)){
   for(const i of [0,1]){
    const href=url+'?topic=sample-'+foreign+'-'+i+'&org='+key+'#salus-discovery'
    await p.evaluate(href=>{history.pushState(null,'',href);dispatchEvent(new PopStateEvent('popstate'))},href)
    await frame()
    assert.equal(await box.locator('article,.spread,.doc').count(),0)
    assert.equal(await box.getByText('That topic is unavailable in this view.',{exact:false}).count(),1)
    assert.equal(await box.locator('.orgNav29 [aria-current]').getAttribute('data-org'),key)
    assert.equal(await cards.count(),20)
    assert.equal(await box.locator('.tools [role=status]').textContent(),'Topics')
    assert((await cards.locator('h3').allTextContents()).every(h=>h.startsWith(label+' example ')))
    const links=await cards.locator('a').evaluateAll(anchors=>anchors.map(a=>a.href))
    assert(!links.some(href=>href.includes('sample-'+foreign+'-')||href.includes('/'+foreign+'-')))
   }
  }
 }
 console.log(width,'all twelve mismatched organization links stayed on the selected index')
 assert.deepEqual(errors,[])
 assert.deepEqual(external,[])
 console.log(width,'four populated views with 60 fictional topics and scoped links passed')
 await p.close()
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{for(const w of [320,390,768,1366])await check(b,w)}finally{await b.close()}
})().catch(e=>{console.error(e.message,e.stack?.split('\n').filter(l=>/\.cjs:/.test(l)).slice(-2));process.exitCode=1})
