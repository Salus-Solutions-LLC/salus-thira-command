// Wix placement HEAD. Verify the organization before the first library paint.
// Run against the public page, or use --preview to compare the previous and proposed versions locally.
const fs=require('node:fs'),{chromium,devices}=require('playwright'),assert=require('node:assert/strict')
const base='https://www.salus.solutions/discoverylibrary-old'
const out=process.env.SALUS_CHECK_OUT
function relocate(html,previous,next) {
  const cut=html.split(previous)
  if(cut.length!==2)return html
  const empty=cut.join('')
  const head=empty.toLowerCase().indexOf('</head>')
  return head<0?html:empty.slice(0,head)+next+empty.slice(head)
}
const preview=process.argv.includes('--preview')
async function test(b,w,k){
 const phone=w<500,opt=phone?devices['Pixel 7']:{},s={width:w,height:810}
 const p=await b.newPage({...opt,screen:s,viewport:s,deviceScaleFactor:1,reducedMotion:'reduce',serviceWorkers:'block'})
 p.setDefaultTimeout(10000)
 const r={w,k,preview,at:new Date().toISOString()}
 try{
 const prev='/discovery-organization-links-r2.html'
 const prior=fs.readFileSync(__dirname+(fs.existsSync(__dirname+prev)?'':'/../20261229/published')+prev,'utf8').replace(/\r/g,'').trim()
 const next=fs.readFileSync(__dirname+'/discovery-organization-links-r3.html','utf8').replace(/\r/g,'').trim()
 if(preview)await p.route(base+'*',async route=>{
  if(!route.request().isNavigationRequest()||route.request().method()!=='GET')return route.continue()
  const resp=await route.fetch(),s=(await resp.text()).replace(/\r/g,'')
  return route.fulfill({response:resp,body:relocate(s,prior,next)})
 })
 await p.addInitScript(()=>{
   const m={paints:0,wrong:0,onceVisible:0,fileList:0,jump:0,fromStart:0}
   function tick(){
    const display=e=>e&&e.offsetHeight>0&&getComputedStyle(e).visibility==='visible'
    const a=document.querySelector('#xwa8g #comp-lf1h0mjc'),l=document.querySelector('#salus-discovery')?.shadowRoot
    if(display(a)&&a.querySelector('span')&&a.getBoundingClientRect().top<innerHeight)m.fromStart++
    if(l&&display(l.querySelector('.library'))){
      m.paints++
      const selected=l.querySelector('[aria-label="Filter by organization"]')?.value?.toLowerCase()
      if(l.querySelector('.index .card')&&selected!==new URLSearchParams(location.search).get('org'))m.wrong++
      if(display(a))m.onceVisible++
      if(display(a)&&a.querySelector('span'))m.fileList++
      if(display(l.querySelector('.library>.bar>button')))m.jump++
    }
    if(m.paints<920)requestAnimationFrame(tick)
   }
   window.visibleReport=m;requestAnimationFrame(tick)
 })
 const res=await p.goto(base+'?org='+k,{waitUntil:'domcontentloaded',timeout:35000})
 r.status=res.status()
 assert.equal(r.status,200)
 const text=(await res.text()).replace(/\r/g,'')
 assert.equal(text.split(next).length,2,'Organization version')
 assert(text.indexOf(next)<text.toLowerCase().indexOf('</head>'),'Load the filter in HEAD')
 const lib=p.locator('#salus-discovery')
 await lib.locator('.orgNav29 [data-org="'+k+'"][aria-current]').waitFor()
 await p.waitForLoadState('load')
 await lib.evaluate(h=>h.scrollIntoView({block:'start',behavior:'instant'}))
 await p.waitForTimeout(700)
 await lib.getByRole('searchbox').fill('no-organization-results-test-xyz')
 await lib.locator('select[aria-label="Filter by format"]').selectOption({label:'PDF'})
 await lib.getByRole('button',{name:'Clear filters'}).click()
 await p.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
 await p.waitForTimeout(2550)
 await lib.evaluate(h=>h.scrollIntoView({block:'start',behavior:'instant'}))
 await p.waitForTimeout(900)
 Object.assign(r,await p.evaluate(()=>window.visibleReport))
 assert(r.paints>8&&r.wrong===0&&!r.fileList&&!r.jump&&!r.fromStart)
 r.ok=true
 }catch(e){r.err=e.message.split('\n')[0].slice(0,90);process.exitCode=1}
 finally{if(out)fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(w,k,r.paints,r.wrong,r.fileList,r.jump,r.fromStart,r.ok||r.err);await p.close()}
}
;(async()=>{if(out)assert(/^[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out));const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
try{for(const k of ['hftp','infragard'])await Promise.all([test(b,412,k),test(b,1280,k)])}finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,100));process.exitCode=1})
