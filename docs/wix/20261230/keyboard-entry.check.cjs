// Anonymous public service path. Keep account, order and form submissions out of scope.
const {chromium,devices}=require('playwright')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const mode=process.argv[2],tag=process.argv[3],selection=process.argv[4]||'all'
assert(['preview','live'].includes(mode)&&/^[a-z0-9-]+$/.test(tag))
const dest='key-check-'+tag+'.ndjson'
assert(!fs.existsSync(dest))
const read=(n,f)=>fs.readFileSync(path.join(__dirname,fs.existsSync(path.join(__dirname,n))?n:f),'utf8').replace(/\r/g,'').trim()
const before=read('source-head4.html','../20261228/header.html')
const after=before+'\n'+read('keyboard-entry-b.html','keyboard-entry.html')
const hash=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
assert(hash(before)==='b0c8635e8c30649eafaa46b68d7c2e9bcc3c8c14fe65ed078d346d2055075c13'&&Buffer.byteLength(after)<15000)
const site='https://www.salus.solutions',detail='/services/incident-response'
const form=site+'/contact#hire=incident-response'
const checks={short:[683,384],desktop:[1366,768],phone:[390,844],compact:[320,568],home:[1280,720],directory:[1024,768],detail:[667,375],contact:[683,384]}
const main={home:'/home',directory:'/services',detail,contact:'/contact'}
async function inspect(b,key){
 const [width,height]=checks[key],viewport={width,height}
 const ctx=await b.newContext({...(width<=400?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,reducedMotion:'reduce',serviceWorkers:'block'})
 const r={key,at:new Date().toISOString(),mode,width,height,sha:hash(after),sites:[],tabs:0,route:[],submitted:false}
 ctx.setDefaultTimeout(18000)
 let p=await ctx.newPage()
 await ctx.exposeBinding('guardSubmission',()=>r.submitted=true)
 await ctx.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.guardSubmission()},true))
 await ctx.route('**/*',async route=>{
  const req=route.request(),u=req.url()
  if(req.isNavigationRequest()&&req.resourceType()==='document'&&!req.frame().parentFrame()){
   if(!['/','/home','/services',detail,'/contact'].some(v=>u===site+v)||req.method()!=='GET'||r.sites.length>=7){r.unexpected=true;return route.abort()}
   const s={path:new URL(u).pathname}
   r.sites.push(s)
   const response=await route.fetch({maxRedirects:0,timeout:35000})
   s.status=response.status()
   if(s.status!==200)return route.fulfill({response})
   const body=(await response.text()).replace(/\r/g,'')
   s.exact=body.split(mode==='preview'?before:after).length===2
   if(!s.exact)return route.abort()
   if(mode==='preview')return route.fulfill({response,body:body.replace(before,()=>after)})
   return route.fulfill({response})
  }
  return route.continue().catch(()=>{})
 })
 const press=async key=>{if(key==='Tab')r.tabs++;await p.keyboard.press(key);await p.waitForTimeout(180)}
 const focus=()=>p.evaluate(()=>{
  let e=document.activeElement
  while(e.shadowRoot?.activeElement)e=e.shadowRoot.activeElement
  const q=e.getBoundingClientRect()
  const x=q.x+q.width/2,y=q.y+q.height/2,top=document.elementFromPoint(x,y)
  const owner=e.getRootNode()
  return {name:(e.id||e.getAttribute('aria-label')||e.innerText||e.tagName).slice(0,45),by:e.closest('#salusBypass')!==null,see:q.top>=0&&q.bottom<=innerHeight+1&&q.left>=0&&q.right<=innerWidth+1&&top===(owner.host||e)&&owner.elementFromPoint(x,y)===e,tag:e.tagName,focus:e.matches(':focus-visible'),y:Math.round(q.top)}
 })
 const wait=async(url)=>{
  await p.waitForURL(url,{waitUntil:'commit',timeout:29000})
  // Some mobile visits consume an older, prefetched document outside the preview.
  // Check the actual destination first. Only previews may refresh the exact URL.
  if(mode==='preview'&&r.sites.at(-1)?.path!==new URL(url).pathname){
   assert.equal(p.url(),url)
   ;(r.previewRefetch??=[]).push(new URL(url).pathname)
   await p.reload({waitUntil:'domcontentloaded',timeout:33000})
   assert.equal(r.sites.at(-1).path,new URL(url).pathname)
   assert.equal(p.url(),url)
  }
  await p.locator('#salusBypass>button').first().waitFor({state:'attached'})
  await p.waitForTimeout(4200)
  await p.locator('#salusBypass>button').first().waitFor({state:'attached',timeout:7500})
  assert.equal(await p.locator('#salusBypass').count(),1)
  const limit=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
  assert(limit<=1)
  const styles=await p.locator('#salusBypass :is(a,button)').evaluateAll(xs=>xs.map(e=>[getComputedStyle(e).clipPath,getComputedStyle(e).pointerEvents]))
  assert(styles.length===2&&styles.every(x=>x[0]!=='none'&&x[1]==='none'))
  r.step='entry '+new URL(url).pathname
  await press('Tab')
  const first=await focus()
  r.route.push(first)
  assert(first.name==='Skip to main content'&&first.by&&first.see&&first.focus)
 }
 const shortcut=async text=>{
  r.step=text
  await press('Tab')
  const next=await focus()
  r.route.push(next)
  assert(next.name===text&&next.by&&next.see&&next.focus)
  if(process.argv.includes('--visual'))await p.screenshot({path:'key-'+tag+'-'+key+'-'+r.tabs+'.jpg',quality:77})
 }
 try{
  const target=site+(main[key]||'/')
  r.step='load'
  await p.goto(target,{waitUntil:'domcontentloaded',timeout:42000})
  await wait(target)
  if(key in main){
   r.step='skip main'
   await press('Enter')
   const item=await focus();r.route.push(item)
   assert(await p.locator('[data-salus-entry]:focus').count()===1&&!item.by&&item.focus)
   await press('Tab')
   assert.equal(await p.locator('[data-salus-entry]').count(),0)
   assert(!(await focus()).by)
   assert.equal(p.url(),target)
  }else{
   await shortcut('Find a service')
   await p.keyboard.press('Enter')
   await wait(site+'/services')
   await shortcut('Search services by name')
   await press('Enter')
   assert.equal(await p.locator('.ssPick input[type=search]:focus').count(),1)
   await p.keyboard.type('Incident')
   await p.waitForTimeout(340)
   const specific=p.locator('.ssPick a[href="'+detail+'"]:visible')
   for(let i=0;i<4&&!await specific.evaluate(z=>z===z.getRootNode().activeElement);i++)await press('Tab')
   const item=await focus();r.route.push(item)
   assert.equal(await specific.evaluate(z=>z===z.getRootNode().activeElement),true)
   assert(item.focus&&item.see)
   await p.keyboard.press('Enter')
   await wait(site+detail)
   await shortcut('Skip to service options')
   await press('Enter')
   const hire=p.locator('#ssRoute a[data-hire]:focus')
   assert.equal(await hire.count(),1)
   const action=await focus();r.route.push(action)
   assert(action.focus&&action.see&&await hire.evaluate(z=>z.href)===form)
   const next=await hire.evaluate(z=>z.target==='_blank')
   const [q]=await Promise.all([next?ctx.waitForEvent('page'):Promise.resolve(p),p.keyboard.press('Enter')])
   p=q;await wait(form)
   await shortcut('Skip to message form')
   await press('Enter')
   const atName=await focus();r.route.push(atName)
   assert.equal(await p.locator('#comp-my94rn1h input:focus').count(),1)
   assert(atName.see&&atName.focus)
   const fields=await p.locator('form#comp-lf15xkyv1 :is(input,textarea):visible').evaluateAll(xs=>xs.map(q=>q.value))
   assert.equal(fields.length,5)
   assert(fields.includes('Request: Incident Response')&&fields.filter(x=>!x).length===4)
   assert(r.tabs<=12)
   r.prefill=true
  }
  assert(!r.submitted&&!r.unexpected&&r.sites.every(t=>t.exact&&t.status===200))
  r.ok=true
 }catch(e){
  r.bypass=await p.locator('#salusBypass').count().catch(()=>-1)
  r.error=e.message.split('\n')[0].slice(0,112)
  r.line=e.stack?.split('\n').find(v=>v.includes('.cjs:'))?.match(/\.cjs:(\d+)/)?.[1]
  await p.screenshot({path:'key-'+tag+'-'+key+'-fail.jpg',quality:78,timeout:3800}).catch(()=>{})
  r.ok=false
 }finally{await ctx.close()}
 return r
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 const q=selection==='all'?Object.keys(checks):selection.split(',')
 assert(q.every(k=>Object.hasOwn(checks,k)))
 const run=async()=>{while(q.length){
  const r=await inspect(b,q.shift())
  fs.appendFileSync(dest,JSON.stringify(r)+'\n')
  console.log(r.key,r.ok,r.tabs,r.step,r.error,r.line)
  if(!r.ok)process.exitCode=1
  if(r.sites.some(v=>[429,503].includes(v.status)))q.length=0
 }}
 try{await Promise.all([run(),run()])}finally{await b.close()}
})().catch(e=>{console.log(e.message.slice(0,100));process.exitCode=1})
