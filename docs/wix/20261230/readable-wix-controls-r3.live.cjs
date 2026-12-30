// Public-page regression checks. Install Playwright and axe-core 4.14.1.
// Use an empty SALUS_CHECK_OUT path. No credentials, submissions or checkout actions.
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const base='https://www.salus.solutions'
const src=fs.readFileSync(process.env.SALUS_AXE_SOURCE||require.resolve('axe-core/axe.min.js'),'utf8')
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c')
const file=process.env.SALUS_CHECK_OUT
assert(file&&!fs.existsSync(file),'Choose a new local evidence file')
const candidate=fs.readFileSync(__dirname+'/readable-wix-controls-r3.html','utf8').trim().replace(/\r/g,'')
const order=[
 "/discoverylibrary-old",
 "/salops",
 "/apply-now",
 "/observationreport",
 "/",
 "/home",
 "/members",
 "/services",
 "/groups",
 "/group/discovery-library-all-topics/discussion",
 "/category-page",
 "/team",
 "/team/bridget-lee-young-cpa",
 "/industries",
 "/protection-advisor",
 "/level-1a-assessment",
 "/salcapa",
 "/cart-page",
 "/services/search-and-rescue",
 "/contact",
 "/about",
 "/payments",
 "/how-salus-works",
 "/opportunites/commissioned-security-officers-in-austin"
]
const jobs=order.flatMap(path=>[1366,390].map(w=>({path,w})))
let total=0
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
const ctx={}
for(const w of [390,1366])ctx[w]=await b.newContext({...(w===390?devices['iPhone 13']:{}),viewport:{width:w,height:850},screen:{width:w,height:850},deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
let infra=0
async function run(){while(jobs.length){
 const j=jobs.shift(),p=await ctx[j.w].newPage();p.setDefaultTimeout(20000)
 try{
  const res=await p.goto(base+j.path,{waitUntil:'domcontentloaded',timeout:36000});j.status=res.status()
  if(j.status===429){jobs.length=0;process.exitCode=1;return}
  if(!res.ok()||new URL(p.url()).origin!==base)continue
  j.exact=(await res.text()).replace(/\r/g,'').split(candidate).length===2
  await p.waitForTimeout(5150)
  if(j.path==='/discoverylibrary-old'){
   await p.locator('#salus-discovery').waitFor({state:'attached',timeout:15500})
   await p.evaluate(()=>{const n=document.getElementById('comp-lf1h0mjc');if(n&&!document.getElementById('salus-discovery')?.shadowRoot?.querySelector('[data-library-check]'))n.scrollIntoView({block:'center',behavior:'instant'})})
   await p.waitForTimeout(1450)
  }
  if(new URL(p.url()).origin!==base){j.redirect=true;continue}
  j.dest=new URL(p.url()).pathname
  await p.evaluate(async()=>{const wait=ms=>new Promise(r=>setTimeout(r,ms));for(let y=0;y<Math.min(65000,document.documentElement.scrollHeight);y+=755){window.scrollTo({top:y,behavior:'instant'});await wait(70)}window.scrollTo({top:0,behavior:'instant'});await wait(520)})
  await p.waitForTimeout(1500)
  if(j.path==='/discoverylibrary-old')await p.waitForFunction(()=>!!document.getElementById('salus-discovery')?.shadowRoot?.querySelector('[data-library-check]'),null,{timeout:18500})
  if(j.path==='/apply-now')j.fieldProof=await p.evaluate(()=>{
   const referral=document.querySelector('main label[for="input_comp-lfk96qqz"]')
   const f=[...document.querySelectorAll('main input[placeholder="State and license number"]')]
   return Boolean(referral?.control&&referral.textContent.trim()==='Referred by'&&f.length===3&&f.every(e=>e.labels?.length&&e.offsetWidth>210&&getComputedStyle(e,'::placeholder').color==='rgb(69, 75, 82)'))
  })
  if(j.path==='/observationreport')await p.waitForFunction(()=>document.querySelector('main .sr66-heading')?.offsetHeight>0,null,{timeout:12500})
  if(j.path==='/apply-now')await p.waitForFunction(()=>document.querySelectorAll('main [data-testid=file-name]').length>0,null,{timeout:12000})
  await p.waitForTimeout(650)
  await p.evaluate(src)
  Object.assign(j,await p.evaluate(async()=>{
   const roots=[document,...[...document.querySelectorAll('#ss31,#salus-public-site,#salusPeople,#salus-discovery')].map(n=>n.shadowRoot).filter(Boolean)]
   const get=s=>roots.flatMap(root=>[...root.querySelectorAll(s)].filter(e=>e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})&&e.offsetHeight))
   const result=await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']},reporter:'v2',resultTypes:['violations','incomplete'],iframes:false})
   const safe=n=>String(n).replace(/[0-9a-fA-F]{12,}|[\w.+-]+@[\w.-]+/g,'[id]').slice(0,220)
   const brief=f=>({id:f.id,impact:f.impact,n:f.nodes.length,targets:f.nodes.slice(0,4).map(n=>safe(n.target.join(' '))),criteria:f.tags.filter(t=>/^wcag\d{3,4}$/.test(t))})
   return {heading:get('h1:not([role=presentation]):not([aria-level="2"]),[aria-level="1"]:is(h2,[role=heading])').length,nodes:get('[data-salus-action],[data-salus-accent]').length,nav:get('header').length,footer:get('footer').length,main:get('main:not([role=presentation]),[role=main]').length,actions:get('a[href],button,input,select').length,member:get('a[href*="salcapa.salus.solutions"]').length,answer:get('textarea').length,engine:result.testEngine.version,violations:result.violations.map(brief),manual:result.incomplete.map(k=>k.id),framed:document.querySelectorAll('iframe').length,view:innerWidth,wide:document.documentElement.scrollWidth-innerWidth}
  }))
  assert(j.status===200&&j.exact&&(j.dest===j.path||(j.path==='/home'&&j.dest==='/'))&&j.engine==='4.14.1')
  assert(j.wide===0&&j.heading===1&&j.fieldProof!==false)
  // Preserve the native Wix cart and report its existing nested main landmarks.
  const knownCart=new Set(['landmark-main-is-top-level','landmark-unique','landmark-no-duplicate-main'])
  if(j.path==='/cart-page'){
   assert(j.violations.every(x=>knownCart.has(x.id)&&x.n<=(x.id==='landmark-main-is-top-level'?2:1)))
   if(j.violations.length)console.warn('Unresolved native cart landmarks at width',j.w)
  }else assert(j.main===1&&j.violations.length===0)
  total++
 }catch(e){j.err=e.message.match(/net::ERR_[A-Z_]+|Timeout|interrupted by another navigation/)?.[0]||e.name;if(++infra>=5){jobs.length=0;console.log('Inspect incomplete views',j.err)}}
 finally{j.at=new Date().toISOString();fs.appendFileSync(file,JSON.stringify(j)+'\n');await p.close()}
}}
try{await Promise.all(Array.from({length:3},()=>run()));assert.equal(total,order.length*2)}finally{await b.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1})