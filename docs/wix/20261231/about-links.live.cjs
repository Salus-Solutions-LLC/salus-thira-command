'use strict'
// Compare the three original links at the end of the article with the preceding links.
// "preview" adds only the proposed CSS to a signed-out browser. "live" uses the public response.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium,devices}=require('playwright')
const css=fs.readFileSync(path.resolve(__dirname,'about-links-r1.html'),'utf8').replace(/\r/g,'').trim()
const [mode,tag,...subset]=process.argv.slice(2)
assert(['live','preview'].includes(mode)&&/^[a-z0-9-]+$/.test(tag))
assert(/^<style>[^<]*<\/style>$/.test(css))
assert(!/@import|url\(|expression\(|javascript:|data:|pointer-events|display:\s*none|visibility:|opacity:|content:/.test(css))
const file='about-links-'+tag+'.ndjson'
assert(!fs.existsSync(file))
const origin='https://www.salus.solutions',base=origin+'/about'
const widths=[320,360,390,412,601,683,768,900,980,1000,1001,1024,1366,1920,3433]
const list=widths.map(w=>'p'+w).concat(['P320','P390','P601','P683','q390','q1001','q1366'])
assert(subset.every(j=>list.includes(j)))
const jobs=subset.length?subset:list
const planned=jobs.length
let passed=0
const links=['#comp-mtm5j8kn','#comp-mtqvrtf8','#comp-mvmn8x3t']
const paths=['/team','/apply-now','/deepdiveintosalus']
async function run(app,code){
 const w=+code.slice(1),direct=code.startsWith('q'),mobile=code[0]!=='P'&&w<715
 const viewport={width:w,height:w>=2000?805:w<500?844:920}
 const p=await app.newPage({...(mobile?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,
  reducedMotion:'reduce',serviceWorkers:'block',acceptDownloads:false})
 const r={code,w,mobile,direct,mode,at:new Date().toISOString(),ok:false,errors:[]}
 p.on('pageerror',e=>r.errors.push(e.name))
 p.setDefaultTimeout(10000)
 try{
  await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.formAttempt=true},true))
  const res=await p.goto(base+(direct?'#customer-comments':''),{waitUntil:'domcontentloaded',timeout:38000})
  r.status=res.status()
  if([403,429,503].includes(r.status))jobs.length=0
  assert.equal(r.status,200)
  const raw=(await res.text()).replace(/\r/g,'')
  r.styleCount=raw.split(css).length-1
  assert.equal(r.styleCount,Number(mode==='live'))
  if(mode==='preview')await p.addStyleTag({content:css.slice(7,-8)})
  await p.waitForTimeout(direct?8200:3300)
  const article=p.locator('main #comp-mtuj4j8g')
  const header=article.locator('> h3:last-of-type')
  // Wix can defer an entire mobile section until the visitor reaches it.
  if(!direct){
   for(let i=0;i<65;i++){
    const ready=await p.evaluate(()=>{
     const h=document.querySelector('main #comp-mtuj4j8g > h3:last-of-type')
     if(h&&h.getBoundingClientRect().top<.77*innerHeight)return true
     scrollBy({top:.65*innerHeight,behavior:'instant'})
     return false
    })
    if(ready)break
    await p.waitForTimeout(125)
   }
  }
  await header.waitFor()
  if(direct){
   r.landing=await header.evaluate(h=>[Math.round(h.getBoundingClientRect().top),h===document.activeElement])
   assert(r.landing[0]>=80&&r.landing[0]<=190&&r.landing[1])
   await p.keyboard.press('End')
  }else await article.evaluate(a=>a.scrollIntoView({block:'end'}))
  await p.waitForTimeout(1500)
  assert.equal(await article.locator('> h3:last-of-type ~ p').count(),18)
  assert.equal(await p.locator('#comp-mtj588im').count(),0)
  const first=p.locator(links[0]+' a')
  await first.evaluate(e=>e.scrollIntoView({block:'center'}))
  await p.waitForTimeout(600)
  r.display=await p.evaluate(ids=>{
   const rect=e=>e.getBoundingClientRect()
   const head=document.querySelector('main #comp-mtuj4j8g > h3:last-of-type')
   const previous=head.previousElementSibling
   const last=head.parentElement.lastElementChild
   const anchor=previous.querySelector('a')
   const items=ids.map(id=>document.querySelector('main '+id+' a'))
   const metrics=e=>{
    const s=getComputedStyle(e),b=rect(e)
    return [s.fontFamily,s.fontSize,s.fontWeight,s.color,s.textDecorationLine,Math.round(b.left)]
   }
   return {match:metrics(anchor),before:Math.round(rect(head).top-rect(previous).bottom),
    after:Math.round(rect(items[0]).top-rect(last).bottom),items:items.map((el,i)=>{
     const b=rect(el)
     return {style:metrics(el),href:el.href,height:b.height,width:b.width,inside:b.left>=-1&&b.right<=innerWidth+1,
      gap:i===0?0:Math.round(b.top-rect(items[i-1]).bottom),onTop:el.contains(document.elementFromPoint(b.left+5,b.top+b.height/2))}
    })}
  },links)
  const a=r.display
  assert.equal(a.before,28)
  assert(a.after>=12&&a.after<=56)
  assert.deepEqual(a.match.slice(1,5),['17px','400','rgb(36, 91, 128)','none'])
  for(const [i,item] of a.items.entries()){
   assert.deepEqual(item.style,a.match)
   assert.equal(item.href,origin+paths[i])
   assert(item.inside&&item.width>=44&&item.height>=44&&item.gap>=0&&item.gap<=16&&item.onTop)
  }
  // Exercise through the last article link. Never activate a contact or submit button.
  await header.evaluate(e=>e.previousElementSibling.querySelector('a').focus())
  r.keyboard=[]
  for(const id of links){
   await p.keyboard.press('Tab')
   const a=p.locator(id+' a')
   const check=await a.evaluate(e=>{
    const s=getComputedStyle(e)
    return e===document.activeElement&&e.matches(':focus-visible')&&s.outlineStyle==='solid'&&parseFloat(s.outlineWidth)>=2&&s.textDecorationLine==='none'
   })
   r.keyboard.push(check)
   assert(check)
  }
  await p.evaluate(()=>scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}))
  await p.waitForTimeout(1000)
  r.footer=await p.getByRole('group',{name:'Salus Solutions',exact:true}).locator('a[href]').count()
  assert.equal(r.footer,26)
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1&&!window.formAttempt))
  assert.equal(r.errors.length,0)
  r.ok=true;passed++
 }catch(e){r.error=e.name+' '+e.message.split('\n')[0].slice(0,92)}
 finally{
  r.end=new Date().toISOString()
  fs.appendFileSync(file,JSON.stringify(r)+'\n')
  if(!r.ok)console.log(code,r.error)
  await p.close()
 }
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{
  const worker=async()=>{while(jobs.length)await run(b,jobs.shift())}
  await Promise.all([worker(),worker()])
 }finally{await b.close()}
 console.log(mode,passed,'of',planned)
 assert.equal(passed,planned)
})().catch(e=>{console.error(e.name,e.message.slice(0,90));process.exitCode=1})