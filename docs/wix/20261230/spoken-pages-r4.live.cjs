// Only replace exact copies of the previous embeds when --preview is requested.
// Runs in empty, signed-out browser contexts. Does not submit forms or navigate to other domains.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const z=require('node:zlib'),{chromium,devices}=require('playwright')
const read=(n,alt)=>fs.readFileSync(path.join(__dirname,fs.existsSync(path.join(__dirname,n))?n:alt||n),'utf8').replace(/\r/g,'').trim()
const old=[read('semonia-r2-source.html','../20261229/published/semonia-salus-page-narration-r2.html'),read('narration-r3-source.html','../20261229/narration-r3.html')]
const updated=[read('semonia-salus-narration-r3.html'),read('narration-r4.html')]
const hashes=['66cb98f1848a113138f3ad617049f90939fe03a3983b5344698d276724d35133','ea52445c3d8f687b162aa667ceb0dac569fc17a1287a5cbc15affda6eaa51d8e','b785a859af125da72f4308a1777bbdfc8bccd208da77444a06babcd101b5b30a','cd72686efd5318b2cb2acb1cb70b0065945c801b33ba9b922bb69ac306c6d69b']
const sha=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
for(const [i,s]of [...old,...updated].entries()){
 assert.equal(sha(s),hashes[i]);assert(Buffer.byteLength(s)<=15000);new Function(s.slice(8,-9))
}
const catalog=s=>JSON.parse(s.split('const catalog=')[1].split('\nlet texts')[0].split('\nconst css=')[0])
const tracks=catalog(old[0])
assert.deepEqual(catalog(updated[0]),tracks)
const three=s=>JSON.parse(s.split('const recordings=')[1].split('\nconst make=')[0])
assert.deepEqual(three(old[1]),three(updated[1]))
const extra=JSON.parse(z.gunzipSync(Buffer.from(updated[0].split("atob('")[1].split("')")[0],'base64')))
const all=[...three(updated[1]),...extra]
assert.equal(all.length,11)
assert.deepEqual(all.map(a=>a[0]).sort(),Object.keys(tracks).sort())
for(const [u,id,label,words]of all){
 assert.equal(id+'.mp3',tracks[u][1]);assert.equal(label,tracks[u][2]+(u==='/salops'?'™':''))
 assert(words.length>1200&&!/prioritize, prioritize|hazards, hazards|and planned activities, and planned|South IRA|SALTHYRA|practice plan\./i.test(words))
 assert(words.split('\n\n').every(x=>x.length>0))
}
assert(extra.find(a=>a[0]==='/industries')[3].includes('threats, hazards, risks, consequences'))
assert.equal(extra.find(a=>a[0]==='/salthira')[3].split('\n\n').filter(x=>/^(First|Second|Third|Fourth|Fifth|And sixth),/.test(x)).length,6)
if(process.argv.includes('--static')){console.log('11 transcripts, 11 audio IDs, original players and prior text verified');process.exit(0)}
const cases=[...all.map(a=>a[0]),'/home'].flatMap(u=>[390,1366].map(w=>[u,w])).concat([['/salthira',320],['/salintel',768],['/protection-advisor',320],['/services',412]])
const preview=process.argv.includes('--preview'),url='https://www.salus.solutions'
const choose=process.env.SALUS_CHECK_CASES?JSON.parse(process.env.SALUS_CHECK_CASES):null
const out=process.env.SALUS_CHECK_OUT
if(out)assert(/^[a-z0-9-]+\.ndjson$/.test(out)&&!fs.existsSync(out))
let bad=0,stop=false
const check=async(b,u,w)=>{
 const route=u==='/home'?'/':u
 const [_,id,label,body]=all.find(x=>x[0]===route)
 const j={u,w,at:new Date().toISOString(),preview,version:hashes.slice(-2)}
 const ctx=await b.newContext({...(w<600?w===412?devices['Pixel 7']:devices['iPhone 13']:{}),screen:{width:w,height:880},viewport:{width:w,height:880},deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
 const page=await ctx.newPage()
 page.setDefaultTimeout(9500)
 try{
 if(preview)await page.route(url+u,async h=>{
 const r=await h.fetch({maxRedirects:0})
 let s=(await r.text()).replace(/\r/g,'')
 for(let i=0;i<2;i++)if(s.split(old[i]).length===2)s=s.replace(old[i],()=>updated[i])
 return h.fulfill({response:r,body:s})
 })
 const res=await page.goto(url+u,{waitUntil:'domcontentloaded',timeout:35000})
 j.status=res.status()
 if([429,503].includes(j.status))stop=true
 assert.equal(j.status,200)
 const html=(await res.text()).replace(/\r/g,'')
 j.match=updated.map(s=>html.split(s).length===2)
 assert(j.match.every(Boolean),'Earlier or unknown component')
 const button=page.getByRole('button',{name:/^Read transcript/})
 await button.first().waitFor()
 await page.waitForTimeout(2800)
 assert.equal(await button.count(),1,'Duplicate or missing transcript link')
 const a=page.locator('audio[controls][src="https://music.wixstatic.com/mp3/'+id+'.mp3"]:visible')
 j.player=await a.count()
 if(j.player){
  assert.equal(j.player,1)
  assert.equal(await button.getAttribute('data-track'),id)
  assert.equal(await button.getAttribute('aria-label'),'Read transcript for '+label)
  await a.scrollIntoViewIfNeeded()
  await a.evaluate(async e=>{if(!e.readyState)await Promise.race([new Promise(r=>e.addEventListener('loadedmetadata',r,{once:true})),new Promise(r=>setTimeout(r,4000))])})
  const metrics=await a.evaluate(e=>[e.duration,e.paused,!!e.error])
  assert(metrics[0]>10&&metrics[1]&&!metrics[2],'Recording unavailable or autoplayed')
  j.seconds=metrics[0]
 }else{
  assert.equal(u,'/protection-advisor')
  const box=page.locator('#comp-mu2rk1ux1:visible')
  assert.equal(await box.locator('[data-hook=artistName]').textContent(),'Semonia Salus')
  assert.equal(await box.locator('[data-hook=trackName]').textContent(),label)
  j.native=true
 }
 await button.scrollIntoViewIfNeeded()
 const d=await button.boundingBox()
 assert(d&&d.height>=43.9&&d.x>=-1&&d.x+d.width<=w+1,'Button area')
 if(j.player){const r=await a.boundingBox();assert(d.y>=r.y+r.height-1||d.x>=r.x+r.width-1,'Button covers player')}
 await button.focus();await button.press('Enter')
 const dialog=page.locator('dialog.salusReading[open]')
 await dialog.waitFor()
 assert.equal(await dialog.locator('h2').innerText(),label)
 const content=dialog.getByRole('region',{name:'Transcript'})
 const norm=t=>t.replace(/[•\s]/g,'')
 const displayed=norm(await content.innerText())
 assert.equal(displayed, norm(body+(route==='/protection-advisor'?'[Recording ends here.]':'')),'Transcript differs')
 j.readback=sha(displayed)
 assert(await content.evaluate(el=>el.matches(':focus')&&el.scrollWidth<=el.clientWidth+1),'Text flow or focus')
 assert(await dialog.evaluate(e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().height<=innerHeight),'Dialog clipped')
 if(process.env.SALUS_VISUAL==='yes'&&['/salthira','/services','/protection-advisor'].includes(u)&&out)await page.screenshot({path:out.slice(0,-7)+u.replace('/','-')+'-'+w+'.jpg',quality:87})
 await content.press('End')
 await page.waitForTimeout(280)
 assert(await content.evaluate(el=>Math.ceil(el.scrollTop+el.clientHeight)+2>=el.scrollHeight),'Cannot reach end')
 await page.keyboard.press('Escape')
 await dialog.waitFor({state:'detached'})
 assert(await button.evaluate(el=>el.matches(':focus')),'Return focus')
 if(w<600)await button.tap();else await button.click()
 await dialog.waitFor()
 const close=dialog.getByRole('button',{name:'Close transcript'})
 if(w<600)await close.tap();else await close.click()
 await dialog.waitFor({state:'detached'})
 assert(await button.evaluate(el=>el.matches(':focus')),'Close focus')
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 if(j.player)assert(await a.evaluate(e=>e.paused&&e.isConnected&&!e.error))
 j.ok=true
 }catch(e){bad++;j.err=e.message.split('\n')[0].slice(0,140);console.log(u,w,j.err)}
 finally{await ctx.close();if(out)fs.appendFileSync(out,JSON.stringify(j)+'\n')}
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 try{
  for(const [u,w]of cases){if(choose&&!choose.includes(u+'@'+w))continue
  if(stop||bad>=4&&preview)break
  await check(b,u,w)
  }
 }finally{await b.close()}
 console.log('Failed checks',bad);if(bad||stop)process.exitCode=1
})().catch(e=>{console.log(e.name,e.message.slice(0,140));process.exitCode=1})