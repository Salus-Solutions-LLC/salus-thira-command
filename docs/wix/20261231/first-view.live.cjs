// Read-only homepage check. Run next to the dated sources with Playwright.
// No credentials, form entry, new orders, or customer data.
'use strict'
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const crypto=require('node:crypto'),vm=require('node:vm')
const origin='https://www.salus.solutions'
const load=name=>fs.readFileSync(path.resolve(__dirname,name),'utf8').replace(/\r/g,'')
const prior='Salus provides armed security, executive protection, investigations and emergency management.'
const first=prior.slice(0,-1)+' for government agencies and private organizations.'
const rest=' We use intelligence to assess risks, identify operational and security gaps and turn compliance requirements into practical operations and emergency plans. We train the people who will use those plans, test them in exercises and document what worked, what fell short and what changed.'
const tablet="css.textContent+='@media(min-width:601px) and (max-width:1500px){.ssOpening:has(.ssSummary30){padding-block:0!important}.ssOpening .lead:has(.ssSummary30){font-size:clamp(18px,1.51vw,22px)!important;line-height:1.5!important}}@media(min-width:601px) and (max-width:740px){.ssOpening:has(.ssSummary30) .heroPic{height:clamp(208px,35vw,250px)!important;min-height:0!important;aspect-ratio:auto!important}.ssOpening .heroPic img{height:100%!important;object-fit:cover!important;object-position:50% 41%!important}}.ssOpening .ssSummary30{text-wrap:pretty}'\n"
const assets=[
 ['../20261229/home-content-r14.html','home-content-r15.html','45ecadc9a13fae617f4d2bd73d66b46552eae92939c19aee32ce5e4a367e4c3c'],
 ['../20261229/homepage-exercise-r9.html','homepage-exercise-r10.html','12b880c1367bed7020411fe95b2682d18b4c97d0537174b8560c667044ae1f41'],
 ['../20261230/visitor-minimal-r7-30.html','visitor-minimal-r8.html','7d2824b45a973482b7fbcc8b016c00b143345903b5cd1633f692a88bbe9724d6']
].map(([old,now,sha],index)=>{
 const from=load(old),to=load(now)
 assert.equal(crypto.createHash('sha256').update(from).digest('hex'),sha)
 assert.equal(from.split(prior+rest).length,2)
 assert.equal(to.split(first+rest).length,2)
 assert(!to.includes(prior+rest)&&Buffer.byteLength(to)<=15000)
 assert(to.startsWith('<script>')&&to.endsWith('</script>'))
 new vm.Script(to.slice(8,-9))
 if(index===1)assert.equal(to.split(tablet).length,2)
 const proof=index===1?to.replace(tablet,''):index===2?to.replace('const D=document,groups=[','const groups=[').replaceAll('D.','document.'):to
 assert.equal(proof.replace(first,prior),from)
 return {from,to}
})
const mode=process.argv[2]||'source'
assert(['source','preview','live'].includes(mode))
if(mode==='source'){console.log('3 approved originals and 3 new versions verified. Verified the audience, responsive opening and local shorthand against the originals.');process.exit(0)}
const {chromium,devices}=require('playwright')
const out=process.env.SALUS_CHECK_OUT
if(out)assert(/^[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const requested=process.argv.slice(3),allowImages=process.env.SALUS_PUBLIC_SCREENSHOTS==='1'
const items=['/','/home'].flatMap(u=>[390,1366,320,768,683,1024,601,740,741,780,900,1100,1280,1440,701,360].map(w=>({u,w}))).filter(x=>!requested.length||requested.includes(x.u+'@'+x.w))
assert(items.length)
async function visit(b,r){
 const {u,w}=r,phone=w<=390,height=w===390?844:w===320?720:w===1366?768:w===1280?720:w===360?740:890
 const ctx=await b.newContext({...(phone?devices['iPhone 13']:{}),viewport:{width:w,height},screen:{width:w,height},reducedMotion:'reduce',deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false})
 const p=await ctx.newPage()
 const url=origin+u
 r.at=new Date().toISOString()
 r.mode=mode;r.height=height
 try{
 p.setDefaultTimeout(14000)
 await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true))
 if(mode==='preview')await p.route(url,async route=>{
  const response=await route.fetch({maxRedirects:0})
  let body=(await response.text()).replace(/\r/g,'')
  r.prior=assets.map(({from})=>body.split(from).length-1)
  // Wix includes a serialized page configuration as well as the executing scripts.
  if(r.prior.every(n=>n===1))for(const {from,to} of assets){
    body=body.replace(from,()=>to)
    // The platform escapes JSON inside an inert copy. Update only an exact serialized match.
    const quoted=s=>JSON.stringify(s).slice(1,-1)
    const variants=[quoted, s=>quoted(s).replaceAll('</','<\\/'),s=>quoted(s).replaceAll('</script>','<\\/script>'),s=>quoted(s).replaceAll('/','\\/')]
    for(const encode of variants)if(body.includes(encode(from))){body=body.replaceAll(encode(from),()=>encode(to));break}
  }
  return route.fulfill({response,body})
 })
 const began=Date.now()
 const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:41000})
 r.status=res.status()
 if([429,503].includes(r.status))items.length=0
 assert.equal(r.status,200)
 const html=(await res.text()).replace(/\r/g,'')
 r.assets=assets.map(({from,to})=>[html.split(from).length-1,html.split(to).length-1])
 assert(r.assets.every(([a,z])=>a===0&&z===1),'source versions')
 r.otherCopies=html.split(prior+rest).length-1
 assert.equal(r.otherCopies,0,'old introduction in public source')
 const inspect=async()=>p.evaluate(({first,rest})=>{
 const root=document.querySelector('#salus-public-site,#ss31')?.shadowRoot
 const opening=root?.querySelector('.ssOpening')
 const intro=opening?.querySelector('.lead'),summary=intro?.querySelector('.ssSummary30')||intro
 const heading=opening?.querySelector('h1,.title')
 const cta=opening?.querySelector('a[href="/protection-advisor"]')
 const history=root?.querySelector('#ssHistory')
 const radio=opening?.querySelector('.stormPic img')
 const titleText='Protect your people. Prepare your team.'
 function pos(e){if(!e)return null;const b=e.getBoundingClientRect();return [b.top,b.bottom,b.left,b.right].map(Math.round)}
 const copy=summary?.textContent||''
 const show=element=>{const q=pos(element);return !!q&&q[0]>=0&&q[1]>q[0]&&q[1]<=innerHeight+1&&q[2]>=-1&&q[3]<=innerWidth+1}
 const visible=e=>e?.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden'
 const top=[...root?.querySelectorAll('.ssOpening .lead')||[]]
 const roots=[document]
 for(const scope of roots)for(const el of scope.querySelectorAll('*'))if(el.shadowRoot)roots.push(el.shadowRoot)
 const footer=roots.flatMap(e=>[...e.querySelectorAll('[data-salus-footer]')]).find(e=>e.offsetHeight)
 const labels=[...root?.querySelectorAll('a[href]')||[]].filter(visible)
 const underlined=labels.filter(x=>getComputedStyle(x).textDecorationLine.includes('underline')).length
 return {width:innerWidth,overflow:document.documentElement.scrollWidth-innerWidth,
  exact:top.length===1&&intro?.textContent.trim()===first+rest,first:copy.includes(first),title:heading?.textContent.trim()===titleText,
  fits:show(summary),titleFits:show(heading),buttonFits:show(cta),action:/Start a free review/i.test(cta?.textContent||''),coords:[pos(heading),pos(summary),pos(cta)],
  radio:!!(radio?.alt?.includes('radio')&&radio?.src?.includes('9ffddf61e21f4fea8805da156536cb21')&&radio.complete&&radio.naturalWidth),
  year:history?.textContent.includes('Serving government agencies and private organizations since 2017.')===true,
  comments:history?.querySelector('a')?.getAttribute('href')==='/about#customer-comments',
  oneHistory:root?.querySelectorAll('#ssHistory')?.length===1,
  exercise:!!root?.querySelector('#ssExercise[data-choice]')&&!!root?.querySelector('.ssSample'),
  spoken:!!root?.querySelector('audio[controls][src]'),transcript:[...root?.querySelectorAll('button,a')||[]].some(x=>/read transcript/i.test(x.textContent)),
  duplicate:!!root?.textContent.match(/Salus celebrates (9|10) years/i),
  footer:!!(footer?.offsetHeight&&(footer.shadowRoot||footer)?.textContent.includes('Salus Solutions')),underlined,
  noDialog:!root?.querySelector('dialog[open]'),canonical:document.querySelector('link[rel=canonical]')?.href||'',
  pageTitle:document.title,meta:!!document.querySelector('meta[name=description]')?.content}
 },{first,rest})
 await p.locator('#ssHistory:visible').first().waitFor()
 r.firstMs=Date.now()-began;r.early=await inspect()
 await p.waitForTimeout(Math.max(0,5000-(Date.now()-began)))
 r.sampleMs=Date.now()-began;r.stable=await inspect()
 assert(await p.locator('.ssOpening .lead').evaluateAll((els,s)=>els.every(e=>!e.textContent.includes(s)),prior+rest))
 r.h1Count=await p.getByRole('heading',{level:1}).count()
 if(allowImages)await p.screenshot({path:mode+'-opening-'+w+(u==='/'?'':'-home')+'.png'})
 const v=r.stable
 assert(v.exact&&v.first&&v.title&&v.action&&v.year&&v.comments&&v.oneHistory&&!v.duplicate,'introduction and history')
 assert(v.spoken&&v.transcript&&v.radio&&v.exercise&&v.noDialog,'image, audio, transcript and exercise')
 assert(v.footer&&v.underlined===0&&v.overflow<=1&&v.meta&&v.pageTitle&&v.canonical.startsWith(origin+'/'),'footer, links and search')
 assert.equal(r.h1Count,1)
 assert(v.fits&&v.buttonFits&&v.titleFits,'primary view')
 await p.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight))
 await p.waitForTimeout(490)
 r.bottom=await inspect()
 assert(r.bottom.exact&&r.bottom.oneHistory&&r.bottom.comments&&r.bottom.overflow<=1)
 if([390,1366].includes(w)){
  const link=p.locator('#ssHistory a:visible').first()
  await link.scrollIntoViewIfNeeded()
  if(phone)await link.tap()
  else{await link.focus();await link.press('Enter')}
  await p.waitForURL(origin+'/about#customer-comments',{waitUntil:'domcontentloaded'})
  await p.waitForFunction(()=>document.activeElement===document.querySelector('#comp-mtj588il h3'))
  r.commentsReached=true
  await p.goBack({waitUntil:'domcontentloaded',timeout:29000})
  await p.waitForURL(url,{waitUntil:'domcontentloaded'})
  await p.locator('#ssHistory:visible').first().waitFor()
  await p.waitForTimeout(650)
  const back=await inspect()
  assert(back.oneHistory&&back.exact&&back.comments&&back.overflow<=1,'return')
  r.back=true
 }
 r.ok=true
 }catch(e){r.ok=false;r.line=e.stack.match(/\.cjs:(\d+):/)?.[1];r.reason=e.message.split('\n')[0].slice(0,110)}
 finally{if(out)fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(u,w,!!r.ok,r.line||'',r.reason||'');await ctx.close()}
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 let failed=0
 const go=async()=>{while(items.length&&failed<3){const r=items.shift();await visit(b,r);if(!r.ok)failed++}}
 try{await Promise.all([go(),go()])}finally{await b.close()}
 if(failed)process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})
