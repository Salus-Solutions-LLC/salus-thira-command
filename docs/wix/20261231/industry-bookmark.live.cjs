'use strict'
// Check links and examples in a fresh public browser. No account, form or transaction.
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),vm=require('node:vm'),zlib=require('node:zlib')
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const read=f=>fs.readFileSync(__dirname+'/'+f+'.html','utf8').replace(/\r/g,'').trim()
const previous=read('../20261229/industry-links-r3'),src=read('industry-links-r4')
assert.equal(hash(previous),'5b0079f91b16bc9444338437c78503d8d1e19ff8e10ac9e3e269d9f7f2e57c31')
assert.equal(hash(src),'d7057477a3d8106478000660a8a8dc8918e35d702b6dcac6f4f1507c9c281c28')
assert.equal(src.replace(/\/\/ Wix can finish[\s\S]*?function layout\(\)\{/,'function layout(){').replace('if(jump&&!home)align(host)',"if(jump)requestAnimationFrame(()=>host.scrollIntoView({block:'start'}))"),previous)
assert(Buffer.byteLength(src)<15000)
assert(!/fetch\(|XMLHttpRequest|localStorage|document\.cookie|eval\(/.test(src))
new vm.Script(src.slice(8,-9))
const cases=JSON.parse(zlib.gunzipSync(Buffer.from(src.match(/atob\('([^']+)/)[1],'base64')))[0]
const services=JSON.parse(fs.readFileSync(__dirname+'/../20261228/service-descriptions.json','utf8')).descriptions
assert.equal(cases.length,6)
assert(cases.every(c=>Object.hasOwn(services,'/services/'+c[17])))
const mode=process.argv[2]||'source'
if(mode==='source'){console.log('Six unchanged examples and service destinations');process.exit(0)}
const {chromium,devices}=require('playwright')
const origin='https://www.salus.solutions',out=process.argv[3]
assert(['preview','live'].includes(mode)&&/^industries-[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
const selected=process.argv.slice(4),sizes=[390,1366,320,683]
const tasks=['link','control','ordinary',...cases.map(row=>row[0])].flatMap(k=>(['link','control','ordinary'].includes(k)?sizes:sizes.slice(0,2)).map(w=>({w,k,mode}))).filter(x=>!selected.length||selected.includes(x.k+'@'+x.w))
assert(tasks.length)
async function visit(browser,r){
 const {w,k}=r,phone=w<=390,viewport={width:w,height:w===320?684:w===390?844:880}
 const p=await browser.newPage({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 const index=cases.findIndex(c=>c[0]===k),path=index>=0?'/'+k:'/industries',fragment=k==='ordinary'?'':'#industry-exercise'
 p.setDefaultTimeout(6000)
 const press=async el=>{await el.scrollIntoViewIfNeeded();if(phone)await el.tap();else await el.press('Enter')}
 try{
  r.start=new Date().toISOString()
  await p.addInitScript(()=>document.addEventListener('submit',event=>{event.preventDefault();event.stopImmediatePropagation()},true))
  if(mode==='preview')await p.route(origin+path,async route=>{
   const response=await route.fetch({maxRedirects:0})
   let body=(await response.text()).replace(/\r/g,'')
   const q=s=>JSON.stringify(s).slice(1,-1)
   if(body.split(previous).length===2){
    body=body.replace(previous,()=>src)
    for(const esc of [q,s=>q(s).replaceAll('</','<\\/'),s=>q(s).replaceAll('</script>','<\\/script>'),s=>q(s).replaceAll('/','\\/')])body=body.replaceAll(esc(previous),()=>esc(src))
   }
   await route.fulfill({response,body})
  })
  const response=await p.goto(origin+path+fragment,{waitUntil:'domcontentloaded',timeout:39500})
  r.status=response.status()
  if([429,503].includes(r.status))tasks.length=0
  assert.equal(r.status,200)
  const html=(await response.text()).replace(/\r/g,'')
  r.raw=[html.split(previous).length-1,html.split(src).length-1]
  assert.deepEqual(r.raw,[0,1])
  const host=p.locator('[data-industry="'+path.slice(1)+'"]:visible')
  await host.first().waitFor()
  const picker=host.locator('select:visible')
  await picker.first().waitFor()
  assert.equal(await picker.count(),1)
  const pos=async()=>host.evaluate(el=>({y:Math.round(scrollY),top:Math.round(el.getBoundingClientRect().top),overflow:document.documentElement.scrollWidth-innerWidth,path:location.pathname+location.hash,title:!!document.title,canonical:document.querySelector('link[rel=canonical]')?.href===location.origin+location.pathname,description:!!document.querySelector('meta[name=description]')?.content}))
  if(k==='control'){
   await p.waitForTimeout(1780)
   await p.keyboard.press('Home')
   await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}))
   await p.waitForTimeout(2800)
  }else await p.waitForTimeout(4540)
  r.where=await pos()
  assert(r.where.overflow<=1&&r.where.path===path+fragment&&r.where.title&&r.where.canonical&&r.where.description,'route, search and width')
  if(k==='ordinary'||k==='control')assert(r.where.y<=1,'preserve normal or chosen start')
  else assert(Math.abs(r.where.top)<=24,'link should land at the start of the exercise')
  assert.equal(await picker.evaluate(e=>e.selectedIndex),Math.max(index,0))
  assert.deepEqual(await picker.locator('option').allTextContents(),cases.map(c=>c[1]))
  if(k==='link'&&process.env.SALUS_PUBLIC_SCREENSHOTS==='1')await p.screenshot({path:out.slice(0,-7)+'-'+w+'.png'})
  if(['control','ordinary'].includes(k)){r.ok=true;return}
  r.scenes=[]
  for(const i of index>=0?[index]:[0,1,2,3,4,5]){
   const c=cases[i]
   if(index<0)await picker.selectOption({index:i})
   const img=host.locator('img:visible').first()
   await img.scrollIntoViewIfNeeded()
   const picture=await img.evaluate(async e=>{await e.decode();return {alt:e.alt,w:e.naturalWidth,url:e.src}})
   assert(picture.alt===c[19]&&picture.w>0&&picture.url===c[18],'artwork')
   assert.equal((await host.locator('h2:visible').innerText()).trim(),c[3])
   const roles=host.locator('.roles button:visible')
   assert.deepEqual(await roles.allTextContents(),['Executive','Risk Manager','CFO','Operations','Frontline'])
   const row={i,roles:0,correct:0}
   r.scenes.push(row)
   for(let j=0;j<5;j++){
    const button=roles.nth(j)
    await press(button)
    assert.equal(await button.getAttribute('aria-pressed'),'true')
    assert.equal(await host.locator('.roles button[aria-pressed=true]').count(),1)
    assert.equal(await host.locator('.prompt').textContent(),c[12+j])
    row.roles++
   }
   const compare=host.locator('.reveal:visible')
   await press(compare)
   const link=host.locator('.verdict a:visible')
   await link.waitFor()
   assert.equal(await link.getAttribute('href'),origin+'/services/'+c[17])
   assert.equal(await link.evaluate(el=>getComputedStyle(el).textDecorationLine),'none')
   assert.deepEqual(await host.locator('#difference.verdict > h3,#difference.verdict > p').allTextContents(),c.slice(9,12))
   assert.equal(await host.locator('.fact.contrast > b').textContent(),c[8])
   row.correct++
   await press(host.locator('#difference.verdict > .again:visible'))
   assert.equal(await compare.getAttribute('aria-expanded'),'false')
   assert.equal(await link.count(),0)
   assert((await pos()).overflow<=1)
   row.restored=true
  }
  r.ok=true
 }catch(e){r.ok=false;r.error=e.message.split('\n')[0].slice(0,95);r.line=e.stack.match(/\.cjs:(\d+):/)?.[1]}
 finally{fs.appendFileSync(out,JSON.stringify(r)+'\n');console.log(k,w,r.ok,r.line||'',r.error||'');await p.close()}
}
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 let failures=0
 try{const task=async()=>{while(tasks.length&&failures<4){const r=tasks.shift();await visit(b,r);if(!r.ok)failures++}}
 await Promise.all([task(),task()])}finally{await b.close()}
 if(failures)process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})