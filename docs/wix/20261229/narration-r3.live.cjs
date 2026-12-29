const { chromium, devices } = require('playwright')
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict')
const read = n => fs.readFileSync(path.join(__dirname,n),'utf8').replace(/\r/g,'').trim()
const old = read('narration-r2.html'), source = read('narration-r3.html')
assert.equal(source, old.replace("root.querySelector('#wix .audio audio[controls]", "root.querySelector((route==='/salops'?'':'#wix .audio ')+'audio[controls]"))
assert(Buffer.byteLength(source) <= 15000)
const records = JSON.parse(source.split('const recordings=')[1].split('\nconst make')[0])
const results = []
async function check(b,w,route) {
 const row={w,route}
 const url='https://www.salus.solutions'+route
 const p=await b.newPage({...(w<600?devices['iPhone 13']:{}),viewport:{width:w,height:912},screen:{width:w,height:912},deviceScaleFactor:1,serviceWorkers:'block'})
 p.setDefaultTimeout(6200)
 try {
  const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:35000})
  assert.equal(r.status(),200)
  const html=(await r.text()).replace(/\r/g,'')
  row.source=html.includes(source)?'current':html.includes(old)?'old':'different'
  assert.equal(row.source,'current')
  const [,id,title,body]=records.find(t=>t[0]===route)
  const audio=p.locator('audio[controls][src="https://music.wixstatic.com/mp3/'+id+'.mp3"]')
  const button=p.locator('.salusReadButton')
  await button.waitFor({state:'attached'})
  await p.waitForTimeout(3500)
  if(!await button.isVisible()&&route==='/')await p.locator('summary').filter({hasText:'How Salus works'}).first().click()
  await p.waitForTimeout(1500)
  await button.waitFor({state:'visible'})
  assert.equal(await button.count(),1)
  assert.equal(await audio.count(),1)
  assert.equal(await button.getAttribute('data-track'),id)
  assert.equal(await button.getAttribute('aria-label'),'Read transcript for '+title)
  await audio.scrollIntoViewIfNeeded()
  await p.waitForTimeout(400)
  const rect=await audio.boundingBox(),btn=await button.boundingBox()
  assert(rect&&btn&&btn.height>=44&&btn.x>=0&&btn.x+btn.width<=w+1)
  assert(btn.y>=rect.y+rect.height-1||btn.x>=rect.x+rect.width-1)
  if(route==='/salops'){
   row.seconds=await audio.evaluate(a=>a.duration)
   assert(Math.abs(row.seconds-135)<1)
   await p.evaluate(()=>scrollBy(0,200))
   await p.waitForTimeout(300)
   row.played=await audio.evaluate(async a=>{
    const start=a.currentTime
    await a.play()
    for(let i=0;i<30 && a.currentTime<start+.22 && a.isConnected;i++)await new Promise(r=>setTimeout(r,100))
    a.pause()
    return {start,end:a.currentTime,connected:a.isConnected,paused:a.paused}
   })
   assert(row.played.connected&&row.played.paused&&row.played.end>row.played.start,JSON.stringify(row.played))
  }
  await button.focus();await button.press('Enter')
  const dialog=p.locator('dialog.salusReading[open]')
  await dialog.waitFor({state:'visible'})
  assert.equal((await dialog.locator('h2').innerText()).trim(),title)
  const transcript=await dialog.getByRole('region',{name:'Transcript'}).innerText()
  const normal=t=>t.replace(/[•\s]/g,'')
  assert(normal(transcript).includes(normal(body)))
  assert(await dialog.evaluate(el=>el.scrollWidth<=el.clientWidth+1))
  await p.keyboard.press('Escape')
  await dialog.waitFor({state:'detached'})
  assert(await button.evaluate(e=>e.matches(':focus')))
  await button.click()
  await dialog.getByRole('button',{name:'Close transcript'}).click()
  await dialog.waitFor({state:'detached'})
  assert(await button.evaluate(e=>e.matches(':focus')))
  const meta=await p.evaluate(()=>[document.documentElement.scrollWidth<=innerWidth+1,document.title===document.querySelector('meta[property="og:title"]')?.content,document.querySelector('link[rel=canonical]')?.href,!!document.querySelector('meta[name=description]')?.content])
  assert.deepEqual(meta,[true,true,url,true])
  row.pass=true
 }catch(e){row.error=e.message.slice(0,160)}
 finally {results.push(row);await p.close()}
}
;(async()=>{
 const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 try{
  for(const pair of [[390,1366],[320,768],[375,430]])await Promise.all(pair.map(w=>check(b,w,'/salops')))
  await Promise.all([390,1366].map(w=>check(b,w,'/')))
  await check(b,1366,'/protection-advisor')
  console.log(results.map(x=>[x.route,x.w,x.source,x.pass||x.error]))
  assert(results.every(x=>x.pass))
 }finally{await b.close()}
})()
