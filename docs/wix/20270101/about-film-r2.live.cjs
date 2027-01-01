const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const read=n=>fs.readFileSync(require('node:path').join(__dirname,n),'utf8').replace(/\r/g,'').trim()
const script=read('about-film-r2.html'),preview=process.argv.includes('--preview'),base='https://www.salus.solutions/about'
const widths=process.argv.includes('--fast')?[390,1366]:[320,390,768,1024,1366,1920]
const name=(preview?'p2':'f2')
assert(script.length<15000)
const out=[]
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{
 async function run(){
 while(widths.length){
 const width=widths.shift()
 const row={width,name,time:new Date().toISOString()}
 const page=await b.newPage({...(width<=390?devices['iPhone 13']:{}),viewport:{width,height:900},screen:{width,height:900},deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 const shot=async key=>{if(process.env.SALUS_PUBLIC_SCREENSHOTS==='1')await page.screenshot({path:__dirname+'/'+name+width+key+'.jpg',quality:85})}
 try{
 if(preview)await page.route(base,async route=>{
  const response=await route.fetch(),body=await response.text()
  const original=read('about-film.html')
  const cleaned=body.replace(/\r/g,'')
  if(response.status()!==200||cleaned.split(original).length!==2)return route.fulfill({response})
  await route.fulfill({response,body:cleaned.replace(original,()=>script)})
 })
 const resp=await page.goto(base,{waitUntil:'domcontentloaded',timeout:45000})
 row.status=resp.status()
 if([429,503].includes(row.status))widths.length=0
 assert.equal(row.status,200)
 assert.equal((await resp.text()).replace(/\r/g,'').split(script).length,2,'exact source')
 await page.waitForTimeout(2600)
 await page.evaluate(()=>scrollTo(0,740))
 const v=page.locator('#comp-mtj588i51 video')
 await v.waitFor({timeout:22000})
 await page.waitForTimeout(2500)
 const access=page.locator('#salus-film-access')
 if(!await access.count())row.diagnostics=await page.evaluate(()=>[document.querySelector('#ss31')?.shadowRoot.querySelector('.title')?.parentElement?.outerHTML.slice(0,185),document.querySelector('main video')?.currentSrc?.slice(0,110),document.querySelector('#ss31')?.shadowRoot.querySelector('#ssRoute .title')?.textContent])
 await access.waitFor({timeout:5000})
 await access.evaluate(e=>window.scrollTo(0,e.getBoundingClientRect().top+window.scrollY-116))
 await page.waitForTimeout(500)
 await shot('start')
 const cc=access.getByRole('button',{name:'English captions'})
 const play=page.locator('#salus-film-play')
 const state=()=>v.evaluate(e=>[e.paused,e.loop,e.textTracks.length,e.textTracks[0]?.mode,e.textTracks[0]?.cues?.length,e.currentTime])
 row.initial=await state()
 const expected=await v.evaluate(e=>Array.from(e.textTracks[0]?.cues||[]).map(c=>[c.startTime,c.endTime,c.text]))
 assert.equal(expected.length,44)
 assert(expected.every(([a,b,t],i)=>a<b && t.trim().length && (!i||expected[i-1][1]===a) && b<=148.7),'caption order')
 assert(await page.locator('#salus-film-play').evaluate(e=>{const b=e.getBoundingClientRect();return b.width>250 && b.height>120 && b.x>=-1 && b.right<=innerWidth+1}),'play button fit')
 row.view=await page.evaluate(()=>[innerWidth,screen.width,Math.round(visualViewport.width)])
 row.h1=await page.getByRole('heading',{level:1}).count()
 row.layout=await page.evaluate(()=>{
  const r=s=>document.querySelector(s).getBoundingClientRect()
  return [document.documentElement.scrollWidth<=innerWidth+1,r('#salus-film-access').bottom<=r('#comp-mtj588i51').top+1,r('#comp-mtj588i51').bottom<=r('#comp-mtuj4j8g').top+1,document.querySelectorAll('#salus-film-play').length===1,document.querySelector('#ss31').shadowRoot.querySelectorAll('audio').length===1]
 })
 assert.equal(row.h1,1)
 assert.ok(row.layout.every(Boolean),'layout')
 assert.deepEqual(row.initial.slice(0,5),[true,false,1,'showing',44])
 assert.equal((await cc.innerText()).trim(),'English captions')
 assert.equal(await cc.getAttribute('aria-pressed'),'true')
 assert.equal(await cc.getAttribute('aria-label'),null)
 await cc.press('Enter',{timeout:3000})
 assert.equal((await state())[3],'disabled')
 assert.equal(await cc.getAttribute('aria-pressed'),'false')
 assert.equal((await cc.innerText()).trim(),'English captions')
 await cc.press('Space')
 assert.equal(await cc.getAttribute('aria-pressed'),'true')
 assert.equal((await state())[3],'showing')
 if(process.env.SALUS_AXE_LOCAL){
  await page.addScriptTag({path:process.env.SALUS_AXE_LOCAL})
  row.axes=await page.evaluate(async()=>[...(await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']},iframes:false,resultTypes:['violations']})).violations].map(x=>x.id))
  assert.deepEqual(row.axes,[])
 }
 const disclosure=access.locator('summary')
 await disclosure.press('Enter')
 await page.waitForTimeout(400)
 const transcript=await access.locator('.ss-copy').innerText()
 assert(transcript.includes('+1-888-496-6668')&&transcript.includes('www.Salus.Solutions'))
 assert(await access.evaluate(e=>e.getBoundingClientRect().bottom<=document.querySelector('#comp-mtj588i51').getBoundingClientRect().top+1&&document.documentElement.scrollWidth<=innerWidth+1),'expanded layout')
 await shot('text')
 await disclosure.press('Enter')
 await play.scrollIntoViewIfNeeded()
 if(width<=390)await play.tap({timeout:4000})
 else await play.press('Enter',{timeout:4000})
 await page.waitForTimeout(900)
 await v.evaluate(e=>{e.currentTime=24.7})
 await page.waitForTimeout(1000)
 row.playing=await state()
 await shot('play')
 assert.equal(row.playing[0],false,'playback')
 row.volume=await v.evaluate(e=>[e.muted,e.volume,[...e.closest('[data-testid=playable]').querySelectorAll('button')].map(b=>b.ariaLabel).slice(0,5)])
 assert.equal(await v.evaluate(e=>e.muted),false,'unmute on user action')
 assert(row.playing[5]>24.7)
 assert.equal(row.playing[3],'showing')
 assert.equal(await v.evaluate(e=>e.textTracks[0].activeCues.length),1)
 await v.evaluate(e=>{e.pause();e.currentTime=144})
 await page.waitForTimeout(420)
 assert(await v.evaluate(e=>e.textTracks[0].activeCues[0].text.includes('+1-888-496-6668')))
 assert.equal(await play.count(),0)
 const tip=page.locator('#ss31 .researchScope')
 assert((await tip.innerText()).endsWith('Our Knowledge Library contains over 24,000 documents, and over 18,000 live OSINT sources.'))
 row.headings=await page.getByRole('heading',{level:1}).allTextContents()
 assert.deepEqual(row.headings.map(t=>t.trim()),['About Salus Solutions'])
 row.passed=true
 }catch(e){row.error=e.message.slice(0,185);await shot('error').catch(()=>{})}
 finally{out.push(row);console.log(JSON.stringify(row));await page.close()}
 }
 }
 await Promise.all([run(),run()])
 }finally{await b.close()}
 if(out.some(r=>!r.passed)||!out.length)process.exitCode=1
})()
