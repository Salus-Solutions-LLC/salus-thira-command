'use strict'
// Run from an empty evidence directory. Use "preview" for a local response substitution,
// then "live" to check what Wix actually serves. No logins, submissions or playback.
const {chromium,devices}=require('playwright')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const sha=v=>require('node:crypto').createHash('sha256').update(v).digest('hex')
const read=name=>fs.readFileSync(path.resolve(__dirname,name),'utf8').replace(/\r/g,'').trim()
const prior=read('../20261230/semonia-salus-narration-r3.html')
const transcript=read('../20261230/narration-r4.html')
const current=read('semonia-salus-narration-r4.html')
const unpack=s=>JSON.parse(require('node:zlib').gunzipSync(Buffer.from(s.split("atob('")[1].split("'")[0],'base64')))
const catalog=s=>JSON.parse(s.match(/const catalog=(\{[\s\S]*?\n?\})\s*let texts/)[1])
const records=JSON.parse(transcript.split('const recordings=')[1].split('\n')[0]).concat(unpack(prior))
assert.deepEqual(unpack(prior),unpack(current))
assert.deepEqual(catalog(prior),catalog(current))
assert.equal(records.length,11)
assert.equal(new Set(records.map(row=>row[0])).size,11)
for(const [route,id,title,copy] of records){
 const item=catalog(prior)[route]
 assert.deepEqual(item.slice(1),[id+'.mp3',title.replace(/™$/,'')])
 assert(copy.trim().length)
}
const [mode,tag,...only]=process.argv.slice(2)
assert(['preview','live'].includes(mode)&&/^[a-z0-9-]+$/.test(tag))
const file='narration-'+tag+'.ndjson'
assert(!fs.existsSync(file))
const clean=s=>s.replace(/[\s•\u200b]+/g,'')
const jobs=records.flatMap(row=>[false,true].flatMap(fail=>[390,1366].map(w=>({row,w,fail,code:[row[0].slice(1)||'home',w,fail?'offline':'normal'].join('-')}))))
assert(only.every(code=>jobs.some(j=>j.code===code)))
const queue=jobs.filter(j=>!only.length||only.includes(j.code))
const planned=queue.length
let passed=0
async function check(app,{row,w,fail,code}){
 const [route,id,title,copy]=row
 const url='https://www.salus.solutions'+route
 const src='https://music.wixstatic.com/mp3/'+id+'.mp3'
 const viewport={width:w,height:w===390?844:850}
 const p=await app.newPage({...(w===390?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,
  reducedMotion:'reduce',acceptDownloads:false,serviceWorkers:'block'})
 p.setDefaultTimeout(8000)
 const q={code,w,route,fail,mode,at:new Date().toISOString(),ok:false,mediaBlocks:0}
 try{
  await p.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.formAttempt=true},true))
  if(fail)await p.route('**/*',async r=>{
   if(r.request().resourceType()==='media'||r.request().url().startsWith('https://music.wixstatic.com/')){
    if(r.request().url().startsWith(src))q.mediaBlocks++
    return r.abort()
   }
   return r.continue()
  })
  if(mode==='preview')await p.route(url,async r=>{
   const response=await r.fetch({maxRedirects:0})
   if(response.status()!==200)return r.fulfill({response})
   const raw=(await response.text()).replace(/\r/g,'')
   q.before=raw.split(prior).length-1
   if(q.before!==1)return r.fulfill({response})
   await r.fulfill({response,body:raw.replace(prior,()=>current)})
  })
  const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:38000})
  q.status=res.status()
  if([403,429,503].includes(q.status))queue.length=0
  assert.equal(q.status,200)
  assert.equal(p.url(),url)
  const html=(await res.text()).replace(/\r/g,'')
  q.scripts=[prior,current,transcript].map(s=>html.split(s).length-1)
  assert.deepEqual(q.scripts,[0,1,1])
  await p.waitForTimeout(3350)
  // Mobile Protection Advisor uses the Wix player with its own button.
  q.native=route==='/protection-advisor'&&w===390
  const button=q.native?p.getByRole('button',{name:'Read transcript',exact:true}):p.getByRole('button',{name:'Read transcript for '+title,exact:true})
  await button.first().waitFor({timeout:6200})
  const rowBox=p.locator('[data-salus-voice="'+route+'"]')
  if(q.native){
   const control=p.locator('#comp-mu2rk1ux1')
   await control.waitFor()
   q.oneButton=await button.count()===1
   q.nativePlayer=await control.locator('[data-hook=trackName]').innerText()===title&&
    await control.locator('[data-hook=artistName]').innerText()==='Semonia Salus'&&
    await control.locator('[data-hook=play]:visible').count()===1&&await rowBox.locator('audio:visible').count()===0
   q.source=html.includes(id)
  }else{
   await rowBox.first().waitFor()
   const player=rowBox.locator('audio[controls]')
   await player.first().waitFor({state:'attached'})
   await player.first().evaluate(e=>e.scrollIntoView({block:'center'}))
   if(fail)await rowBox.getByText('Audio unavailable.',{exact:true}).first().waitFor({timeout:5200})
   else await player.first().evaluate(e=>new Promise(done=>{
    if(e.error||e.readyState>=1)return done()
    e.addEventListener('loadedmetadata',()=>done(),{once:true})
    setTimeout(done,4500)
   }))
   await p.waitForTimeout(400)
   q.oneButton=await button.count()===1
   q.oneRow=await rowBox.count()===1
   q.source=await player.first().getAttribute('src')===src
   q.correctLabel=await player.first().getAttribute('aria-label')==='Listen to '+catalog(current)[route][2]+' by Semonia Salus'
   q.statusText=await rowBox.getByText('Audio unavailable.',{exact:true}).count()
   q.audio=await player.first().evaluate(e=>({visible:!!e.offsetHeight,error:!!e.error,metadata:e.readyState>=1,paused:e.paused}))
   q.visiblePlayers=await p.locator('audio[controls][src="'+src+'"]:visible').count()
  }
  q.choices=await p.getByRole('button',{name:/^Read transcript\b/}).count()
  q.fit=await button.first().evaluate(b=>{const r=b.getBoundingClientRect();return r.width>0&&r.height>0&&r.left>=-1&&r.right<=innerWidth+1&&document.documentElement.scrollWidth<=innerWidth+1})
  if(!q.oneButton)throw Error('ambiguous transcript')
  await button.focus()
  await button.press('Enter')
  const dialog=p.getByRole('dialog',{name:title}),text=dialog.getByRole('region',{name:'Transcript'})
  await text.waitFor({timeout:4200})
  const body=clean(await text.innerText())
  q.restored=body===clean(copy+(route==='/protection-advisor'?'[Recording ends here.]':''))
  q.bodyHash=sha(body)
  q.readable=await text.evaluate(n=>{const b=n.getBoundingClientRect()
   return n.scrollWidth<=n.clientWidth+1&&b.left>=-1&&b.right<=innerWidth+1&&b.top>=-1&&b.bottom<=innerHeight+1&&n===n.getRootNode().activeElement})
  await p.keyboard.press('Escape')
  await dialog.waitFor({state:'hidden',timeout:2800})
  q.focus=await button.evaluate(n=>n===n.getRootNode().activeElement)
  q.clean=await p.evaluate(()=>!window.formAttempt)
  q.ok=q.oneButton&&q.source&&q.choices===1&&q.fit&&q.restored&&q.readable&&q.focus&&q.clean&&
    (q.native?q.nativePlayer&&(!fail||q.mediaBlocks>0):q.oneRow&&q.correctLabel&&q.audio.paused&&q.audio.visible===!fail&&q.audio.error===fail&&q.visiblePlayers===Number(!fail)&&
    q.statusText===Number(fail)&&(fail?q.mediaBlocks>0:q.audio.metadata))
  if(q.ok)passed++
 }catch(e){q.error=e.name+' '+e.message.split('\n')[0].slice(0,78)}
 finally{
  q.end=new Date().toISOString()
  fs.appendFileSync(file,JSON.stringify(q)+'\n')
  if(!q.ok)console.log(code,'review',q.error||'check results')
  await p.close()
 }
}
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{
  const worker=async()=>{while(queue.length)await check(browser,queue.shift())}
  await Promise.all([worker(),worker()])
 }finally{await browser.close()}
 console.log(mode,passed,'of',planned)
 assert.equal(passed,planned)
})().catch(e=>{console.error(e.name,e.message.slice(0,90));process.exitCode=1})