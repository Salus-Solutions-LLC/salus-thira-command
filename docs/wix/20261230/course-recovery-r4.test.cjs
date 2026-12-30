// Offline test for the access message on a bare program address.
// All URLs below are fulfilled with a local fixture. No requests reach a live site.
const {chromium,devices}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const read=n=>fs.readFileSync(path.resolve(__dirname,n),'utf8').replace(/\r/g,'').trim()
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const old=fs.existsSync(path.resolve(__dirname,'contact-and-member-r3.html'))?read('contact-and-member-r3.html'):read('../20261229/published/member-link-recovery-r2.html')+'\n'+read('contact-service-r3.html')
const code=read('course-recovery-r4.html')
const site='https://www.salus.solutions'
assert.equal(hash(old),'090ed42a4514362e7bef4ad3b8acb79995db3566b87063a4403f33f72575ac34')
assert.equal(hash(old+'\n'+code),'2c072f962abd7f5f90b7b471ce45856c6339745f46b0916dfe8c6761129c62b0')
assert(Buffer.byteLength(old+'\n'+code)<15000)
assert(!/fetch\s*\(|location\.(?:assign|replace)|\.click\(|cookie|localStorage|sessionStorage|submit\(|\.innerHTML\s*=/.test(code))
const message='You don’t have access to this page. Contact the site owner for more info.'
const panel='#salusCourseHelpTitle'
const host='<div id="ss31"></div><script>const host=document.getElementById("ss31");host.attachShadow({mode:"open"}).innerHTML='+"'"+'<style>#wix{width:100%}.inner{padding-inline:16px}</style><div id="wix"><div class="rail">Site tools</div></div>'+"'"+'</script>'
const base='<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+host
const locked='<p>'+message+'</p>'
const cases=[
 ['/challenge-page',locked,true],['/challenge-page/',locked.replace('’',"'"),true],
 ['/challenge-page','<form><button>Sign in</button></form>'+locked,false],
 ['/challenge-page','<h1>Mass Care</h1><button>Start</button>',false],
 ['/challenge-page',locked+'<input>',false],
 ['/challenge-page','<h1>Enrollment help</h1>'+locked,false],
 ['/challenge-page?programId=example',locked,false],['/challenge-page?view=full',locked,false],
 ['/challenge-page/masscareonboarding',locked,false],['/challenge-page#step',locked,false],
 ['/courses',locked,false],['/contact',locked,false],['/level-1a-paid-intake',locked,false],['/paywall',locked,false],
 ['/challenge-thanks',locked,false],['/challenge-page','<p>Loading your program</p>',false]]
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 let passed=0,changes=0
 try{
 for(const w of [320,390,768,1366]){
 const ctx=await b.newContext({...(w<600?devices['iPhone 13']:{}),viewport:{width:w,height:825},screen:{width:w,height:825},deviceScaleFactor:1,serviceWorkers:'block'})
 try{
 const pg=await ctx.newPage(),errors=[]
 pg.on('pageerror',e=>errors.push(e.name))
 pg.setDefaultTimeout(3300)
 let inner
 await ctx.route('**/*',r=>r.request().isNavigationRequest()&&r.request().url().startsWith(site+'/')?r.fulfill({contentType:'text/html',body:base+'<main id="PAGES_CONTAINER">'+inner+'</main>'+code}):r.abort())
 const settle=()=>pg.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(0)))) ))
 for(const [route,content,active]of cases){
 inner=content
 await pg.goto(site+route)
 if(route.includes('#'))await pg.reload()
 await settle()
 assert.equal(await pg.locator(panel).count(),Number(active),route+' '+w)
 assert.equal((await pg.getByRole('main').innerHTML()).replace('’',"'"),content.replace('’',"'"))
 if(active){
  const box=pg.getByRole('region',{name:'Find your program'})
  assert.equal(await box.count(),1)
  assert.equal(await pg.getByRole('heading',{level:1}).count(),1)
  for(const [name,href] of [['View courses','/courses'],['Ask about enrollment','/contact']]){
   const l=box.getByRole('link',{name,exact:true})
   assert.equal(await l.getAttribute('href'),href)
   const d=await l.boundingBox();assert(d&&d.height>=44&&d.x>=0&&d.x+d.width<=w+1)
   await pg.keyboard.press('Tab')
   assert(await l.evaluate(e=>e.matches(':focus')))
  }
  assert(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
  await pg.evaluate(()=>window.dispatchEvent(new Event('resize')));await settle()
  assert.equal(await pg.locator(panel).count(),1)
  await pg.locator('main').evaluate(m=>{m.replaceChildren(document.createElement('button'));m.firstChild.textContent='Start'})
  await settle()
  assert.equal(await pg.locator(panel).count(),0)
  assert(await pg.getByRole('button',{name:'Start'}).isVisible())
  await pg.locator('main').evaluate((m,msg)=>{m.replaceChildren(document.createElement('p'));m.firstChild.textContent=msg},message)
  await settle();assert.equal(await pg.locator(panel).count(),1)
  await pg.evaluate(()=>{history.replaceState(null,'','/courses');dispatchEvent(new PopStateEvent('popstate'))})
  await settle();assert.equal(await pg.locator(panel).count(),0)
  changes++
 }
 passed++
 }
 assert.deepEqual(errors,[])
 }finally{await ctx.close()}
 }
 }finally{await b.close()}
 console.log('Passed',passed,'route and width cases and',changes,'state transitions')
})().catch(e=>{console.error(e.stack.slice(0,385));process.exitCode=1})