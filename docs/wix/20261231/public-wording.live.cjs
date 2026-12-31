'use strict'
// Public rendering checks. Do not sign in, submit forms, open external links or start an order.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),vm=require('node:vm')
const read=loc=>fs.readFileSync(path.resolve(__dirname,loc),'utf8').replace(/\r/g,'').trim()
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const pairs=[
 ['home-content-r15','home-content-r16','1c197c0669be59e43cdf9dd301a824dc79fe07b98648ed2c73708a00ef049403','0434bf998740fc95d78c49aacb91f0613a71fda610f1f5faf89d5fafc4c5160f'],
 ['accessible-headings-r18','accessible-headings-r19','4fc1e97349e1f6d081b52a15f36d1691d1d81fe6fa1dd8e1ba318a7286d41d5f','4d0560449ef4b43e8c32fba695f26d7746735e89760866ac774c2ab72d396d3e']
].map(([old,next,prev,expected])=>{
 const a=read(old+'.html'),b=read(next+'.html')
 assert.equal(hash(a),prev)
 assert.equal(hash(b),expected)
 assert(b.startsWith('<script>')&&b.endsWith('</script>')&&Buffer.byteLength(b)<=15000)
 new vm.Script(b.slice(8,-9))
 return [a,b]
})
const [first,after]=pairs[0]
const quote=after.slice(after.indexOf('function q(){'),after.lastIndexOf('})();'))
const style=after.match(/<style>\.platform11[^<]+<\/style>/)[0]
assert.equal(after.replace(quote,'').replace(style,''),first)
assert(!/innerHTML|\.href\b|localStorage|sessionStorage|XMLHttpRequest|document\.cookie|fetch\(|sendBeacon|\.click\(|postMessage|\.submit\(/.test(quote))
const text="\"The best active shooter program in the country. Clearly your experience with practical application and research combines with your experience in crazy environments and operations all over, it's made your program the best there is.\"",old=text.replace('and operations all over','from around the world').replace('best there','bests there')
const selector='main #comp-mtj588io18__item1 p'
function guard(url,start,newValue,split=false){
 let seen=0,watch
 const n={data:split?start?.slice(0,9):start}
 const paragraph=start===null?null:{get textContent(){return split?start:n.data}}
 const document={
  querySelector(s){assert.equal(s,selector);seen++;return paragraph},
  createTreeWalker(e,r){assert.equal(e,paragraph);assert.equal(r,4);return {nextNode:()=>n}}
 }
 class MutationObserver{constructor(f){watch=f}observe(t,c){assert.equal(t,document);assert(c.childList&&c.subtree&&c.characterData)}}
 vm.runInNewContext(quote,{document,MutationObserver,location:{pathname:url}})
 watch()
 assert.equal(n.data,split?start.slice(0,9):newValue)
 if(!['/about','/about/'].includes(url))assert.equal(seen,0)
 return {watch,n}
}
guard('/about',old,text)
guard('/about/',old,text)
for(const url of ['/','/about-us','/members/about','/services','/contact'])guard(url,old,old)
for(const v of [null,'',text,old+' ',old.replace('crazy','different'),old.replace('bests there','best there')])guard('/about',v,v)
guard('/about',old,old,true)
const late=guard('/about','pending','pending')
late.n.data=old
late.watch()
assert.equal(late.n.data,text)
late.n.data='Updated at source'
late.watch()
assert.equal(late.n.data,'Updated at source')
const mode=process.argv[2]||'source',out=process.argv[3],only=process.argv.slice(4)
if(mode==='source'){console.log('Public content and 16 wording checks passed');process.exit(0)}
const {chromium,devices}=require('playwright')
assert(['preview','live'].includes(mode)&&/^wording-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const site='https://www.salus.solutions'
const widths=[320,360,390,412,768,1024,1366,1440]
const jobs=['/about','/','/home','/services','/salops-protective-operations','/salcapa'].flatMap(url=>
 (url==='/about'?widths:['/','/services'].includes(url)?[390,412,1024,1366]:[390,1366]).map(w=>({url,w}))).filter(r=>!only.length||only.includes(r.url+'@'+r.w))
assert(jobs.length)
const results=[]
async function test(b,r){
 const {url,w}=r,screen={width:w,height:w===412?892:844}
 const device=w===412?devices['Pixel 7']:w<=390?devices['iPhone 13']:{}
 const c=await b.newContext({...device,viewport:screen,screen,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 await c.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.blockedSubmit=true},true))
 const p=await c.newPage()
 p.setDefaultTimeout(15000)
 r.at=new Date().toISOString();r.mode=mode;r.scriptErrors=[]
 p.on('pageerror',e=>r.scriptErrors.push(e.name))
 try{
  if(mode==='preview')await p.route(site+url,async h=>{
   assert.equal(h.request().method(),'GET')
   const response=await h.fetch({maxRedirects:0,timeout:34000})
   let body=(await response.text()).replace(/\r/g,'')
   for(const [prev,next]of pairs){
    if(body.split(prev).length===2)body=body.replace(prev,()=>next)
   }
   return h.fulfill({response,body})
  })
  const res=await p.goto(site+url,{waitUntil:'domcontentloaded',timeout:41000})
  r.status=res.status()
  if([403,429,503].includes(r.status))jobs.length=0
  assert.equal(r.status,200)
  assert.equal(new URL(p.url()).pathname,url)
  const body=(await res.text()).replace(/\r/g,'')
  r.current=pairs.every(([prev,next])=>body.split(next).length===2&&!body.includes(prev))
  assert(r.current,'Wix source')
  await p.waitForTimeout(3600)
  for(const k of [.18,.55,.86,1]){
   await p.evaluate(y=>scrollTo({top:(document.documentElement.scrollHeight-innerHeight)*y,behavior:'instant'}),k)
   await p.waitForTimeout(340)
  }
  const footer=p.getByRole('group',{name:'Salus Solutions',exact:true})
  await footer.first().waitFor()
  assert.equal(await footer.count(),1)
  assert.equal(await footer.locator('a[href]').count(),26)
  if(url==='/about'){
   const q=p.locator(selector)
   await q.waitFor()
   await q.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}))
   // Wix can replace the repeater during scrolling. Observe the final text on a connected node.
   await p.waitForFunction(({selector,text})=>document.querySelector(selector)?.textContent===text,{selector,text})
   await p.waitForTimeout(900)
   await q.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}))
   r.comment=await q.evaluate((x,{body,selector,old,text})=>{
    const src=new DOMParser().parseFromString(body,'text/html')
    const items='main [id^="comp-mtj588io18__"] p'
    const from=src.querySelector(selector)?.textContent
    const exact=x.textContent===text&&x.innerText===text
    const list=doc=>Array.from(doc.querySelectorAll(items),e=>e.textContent)
    const before=list(src),after=list(document)
    const l=x.getBoundingClientRect()
    const b=document.body.innerText
    const style=x.firstElementChild
    const lines=document.createRange()
    lines.selectNodeContents(x)
    const boxes=[...lines.getClientRects()].filter(v=>v.width&&v.height)
    return {source:from===old?'earlier':from===text?'updated':'other',exact,count:after.length,
     preserved:before.length===after.length&&before.every((v,i)=>after[i]===(v===old?text:v)),
     unique:b.split(text).length===2&&!b.includes(old)&&document.querySelectorAll(selector).length===1,
     visible:style.checkVisibility({opacityProperty:true,visibilityProperty:true})&&l.top>=-1&&l.bottom<=innerHeight+1&&l.width>0&&boxes.length>0&&boxes.every(b=>b.left>=-1&&b.right<=innerWidth+1&&b.top>=l.top-4&&b.bottom<=l.bottom+4)}
   },{body,selector,old,text})
   const t=r.comment
   assert(t.source!=='other'&&t.exact&&t.unique&&t.preserved&&t.count===17&&t.visible,'Exact public wording, adjacent comments and layout')
  }
  if(url==='/'||url==='/home'){
   const summary=p.locator('summary:visible').filter({hasText:/^How Salus works/i}).first()
   await summary.scrollIntoViewIfNeeded()
   await p.waitForTimeout(400)
   if(!await summary.evaluate(e=>e.parentElement.open)){
    if(w<=412)await summary.tap()
    else await summary.press('Enter')
   }
   await p.waitForTimeout(890)
   assert(await summary.evaluate(e=>e.parentElement.open))
   const a=p.locator('.platform11 a.primary:visible')
   const size=await a.count()
   r.login={size}
   assert(size<=1&&((w<1024)||size===1),'Member sign-in link in the wide layout')
   if(size){
    await a.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}))
    await p.mouse.move(0,0)
    await p.waitForTimeout(440)
    const color=()=>a.evaluate(e=>{
     const s=getComputedStyle(e)
     return [s.color,s.backgroundColor,s.fontSize,s.fontWeight,s.textDecorationLine,e.href,e.innerText.trim(),e.getBoundingClientRect().height]
    })
    const base=await color()
    r.login.base=base.slice(0,5)
    assert.deepEqual(base.slice(0,6),['rgb(255, 255, 255)','rgb(24, 78, 112)','16px','500','none','https://salcapa.salus.solutions/'])
    assert(/Protected Member login/i.test(base[6])&&base[7]>=44)
    await a.hover()
    await p.waitForTimeout(540)
    const hover=await color()
    r.login.hover=hover.slice(0,2)
    assert.deepEqual(hover.slice(0,2),['rgb(255, 255, 255)','rgb(17, 57, 84)'])
    assert.equal(hover[4],'none')
    await p.mouse.move(0,0)
    await p.keyboard.press('Tab')
    await a.focus()
    assert(await a.evaluate(e=>e.matches(':focus-visible')&&getComputedStyle(e).outlineStyle!=='none'),'Keyboard focus')
   }
  }
  if(url==='/services'){
   const stale=await p.evaluate(()=>Array.from(document.querySelectorAll('main #comp-lpvtsh7c h4'),e=>[e.innerText.replace(/[\u200b\ufeff]/g,'').trim(),e.getAttribute('role')]))
   assert(stale.every(([value,role])=>value?role!=='presentation':role==='presentation'))
   r.spacers=stale.length
  }
  await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}))
  await p.waitForTimeout(810)
  if(url==='/about')assert.equal(await p.locator(selector).textContent(),text)
  const ax=await c.newCDPSession(p)
  const {nodes}=await ax.send('Accessibility.getFullAXTree')
  const heads=nodes.filter(n=>!n.ignored&&n.role.value==='heading')
  const h1=heads.filter(n=>n.properties.some(q=>q.name==='level'&&q.value.value===1))
  r.title=h1.map(n=>n.name.value)
  assert(h1.length===1&&heads.every(n=>n.name.value.replace(/[\u200b\ufeff]/g,'').trim()),'One main title and no empty headings')
  assert(await p.evaluate(()=>!window.blockedSubmit&&document.documentElement.scrollWidth<=innerWidth+1),'Viewport and form state')
  assert.equal(r.scriptErrors.length,0)
  r.ok=true
 }catch(e){r.ok=false;r.error=e.name+' '+e.message.split('\n')[0].slice(0,100)}
 finally{r.end=new Date().toISOString();results.push(r);fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(url,w,r.ok,r.error||'');await c.close()}
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{const worker=async()=>{while(jobs.length&&results.filter(x=>!x.ok).length<4)await test(b,jobs.shift())}
 await Promise.all([worker(),worker()])}finally{await b.close()}
 if(results.some(v=>!v.ok))process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})
