// Read-only browser test of public narration. No form, account or purchase interaction.
const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const site="https://www.salus.solutions/protection-advisor"
const read=f=>fs.readFileSync(require('node:path').join(__dirname,f),'utf8').replace(/\r/g,'').trim()
const src=read('narration-r2.html')
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'fbb493b91e252bee38cc59151c78f641bd41815f18a082d920cf48f10fe5727a')
assert(Buffer.byteLength(src)<=15000)
const id='9d89df_4ebc17ec6048483bbb749ba766b85b99'
;(async()=>{
const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
const results=[]
async function check(w){
 const p=await b.newPage({...(w<600?devices["iPhone 13"]:{}),viewport:{width:w,height:900},screen:{width:w,height:900},deviceScaleFactor:1,serviceWorkers:"block"})
 const d={w},mobile=w<600
 p.setDefaultTimeout(6300)
 try{
 const r=await p.goto(site,{waitUntil:"domcontentloaded",timeout:35000})
 d.status=r.status()
 assert.equal(r.status(),200)
 const html=(await r.text()).replace(/\r/g,'')
 d.source=html.includes(src)?'new':'other'
 assert.equal(d.source,'new')
 await p.waitForTimeout(3700)
 const note=p.getByRole('button',{name:/Read transcript/i})
 d.n=await note.count()
 const box=p.locator('#comp-mu2rk1ux1')
 d.show=await p.evaluate(()=>{
 let e=document.querySelector('#comp-mu2rk1ux1')
 let a=[...document.querySelectorAll('#comp-mu2rk1ux1 [data-hook]')].filter(x=>['titleLayout','trackName','artistName','play','timeStamp'].includes(x.dataset.hook))
 return {height:e?.offsetHeight,labels:a.map(x=>[x.dataset.hook,x.innerText,x.scrollWidth-x.clientWidth,x.scrollHeight-x.clientHeight,Math.round(x.getBoundingClientRect().top),x.offsetHeight]),width:document.documentElement.scrollWidth,canonical:document.querySelector('link[rel=canonical]')?.href,title:document.title===document.querySelector('meta[property="og:title"]')?.content}})
 assert.equal(d.n,1)
 await note.press('Enter')
 const region=p.getByRole('region',{name:'Transcript',exact:true})
 await region.waitFor({state:'visible'})
 d.words=(await region.innerText()).split(/\s+/).length
 assert(d.words===679)
 await p.keyboard.press('Escape')
 await region.waitFor({state:'detached'})
 assert(await note.evaluate(t=>t.matches(':focus')))
 await note.click()
 await p.getByRole('button',{name:'Close transcript'}).click()
 await region.waitFor({state:'detached'})
 if(mobile){
 const link=p.locator('.start29')
 assert.equal(await link.getAttribute('href'),'https://salcapa.salus.solutions/protection-advisor/embed')
 const requests=[]
 p.on('response',r=>{if(r.url().includes(id))requests.push(r.status())})
 await box.locator('[data-hook=play]').click()
 await p.waitForTimeout(4000)
 d.controls=await box.evaluate(z=>[...z.querySelectorAll('button,[data-hook=timeStamp]')].map(e=>[e.dataset.hook,e.getAttribute("aria-label"),e.innerText]))
 d.requests=requests
 await box.locator('button').first().click()
 await p.waitForTimeout(600)
 d.after=await box.locator('[data-hook=timeStamp]').innerText()
 await p.waitForTimeout(1250)
 assert.equal(await box.locator('[data-hook=timeStamp]').innerText(),d.after)
 assert(d.after!=='-05:58'&&requests.some(x=>x===200||x===206))
 assert(d.show.labels.every(t=>t[2]<=0&&t[3]<=0))
 const action=await link.boundingBox(),btn=await note.boundingBox(),audio=await box.boundingBox()
 const h2=await p.locator('#comp-mu2rk1uk6 h2').first().boundingBox()
 d.space=[audio.y-action.y-action.height,btn.y-audio.y-audio.height,h2.y-btn.y-btn.height]
 assert(d.space.every(x=>x>=-1),JSON.stringify(d.space))
 }else assert((await p.locator('.audio audio').first().getAttribute('src')).includes(id))
 assert.equal(d.show.canonical,site);assert(d.show.title&&d.show.width<=w+1)
 d.pass=true
 }catch(e){d.err=e.message.slice(0,160)}finally{results.push(d);await p.close()}
}
try{for(let pair of [[390,1366],[320,768],[375,430]])await Promise.all(pair.map(check))
console.log(results.map(t=>[t.w,t.n,t.source,t.words,t.controls,t.requests,t.pass||t.err]))
assert.equal(results.length,6);assert(results.every(t=>t.pass))
}finally{await b.close()}})()
