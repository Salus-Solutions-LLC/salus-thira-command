const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const preview=process.argv[2]==='preview'
const host='https://www.salus.solutions',url=host+'/protection-advisor'
const prior=fs.readFileSync(require('node:path').join(__dirname,'review-navigation-r3.html'),'utf8').replace(/\r/g,'').trim()
const source=fs.readFileSync(require('node:path').join(__dirname,'review-navigation-r4.html'),'utf8').replace(/\r/g,'').trim()
new Function(source.slice(8,-9))
const outputs=[]
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
 try{
 const widths=process.argv.slice(3).length?process.argv.slice(3).map(Number):[390,1366,320,430]
 let stop=false
 async function check(){
 while(!stop&&widths.length){
 const width=widths.shift(),mobile=width<740,box={width,height:930}
 const p=await b.newPage({...(mobile?devices['iPhone 13']:{}),viewport:box,screen:box,deviceScaleFactor:1,serviceWorkers:'block'})
 p.setDefaultTimeout(14000)
 try{
 if(preview)await p.route(url,async route=>{
  const response=await route.fetch({maxRedirects:0}),html=(await response.text()).replace(/\r/g,'')
  if(html.split(prior).length!==2)return route.fulfill({response})
  await route.fulfill({response,body:html.replace(prior,()=>source)})
 })
 const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:35000})
 if(r.status()!==200){stop=true;throw Error('HTTP '+r.status())}
 assert.equal((await r.text()).replace(/\r/g,'').split(source).length,2,'Source not current')
 await p.locator(mobile?'#comp-mu2rk1uk6 h2':'.hero .primary').first().waitFor({state:'visible'})
 await p.waitForTimeout(4200)
 const main=p.locator('#comp-mu2rk1uk6')

 const info=await p.evaluate(()=>[document.title,document.querySelector('[rel=canonical]')?.href,document.querySelector('meta[name=description]')?.content,document.documentElement.scrollWidth<=innerWidth+1])
 assert.equal(info[1],url)
 assert.ok(info[2]&&info[3])
 assert.equal(await p.getByRole('heading',{level:1}).count(),1)
 const before=await p.getByRole('heading').allTextContents()
 if(mobile){
  const links=await main.locator('a:visible').evaluateAll(items=>items.map(a=>({label:a.innerText.trim(),path:a.href,lines:a.getClientRects().length,y:Math.floor(a.getBoundingClientRect().y),target:a.target,color:getComputedStyle(a).color})))
  const note=await main.innerText()
  assert.ok(note.includes("Level 1A covers one site or function")&&note.includes("qualified review and approval for release")&&note.includes("$1,495 Level 1A assessment requires a separate written agreement")&&note.includes("whether a Level 1A assessment fits")&&!note.includes("Level 1 package"))
  assert.ok(note.includes("Level 1 establishes an integrated initial baseline"))
  for(const k of ['one integrated','SalINTEL','SalTHIRA','SalOPS','Do not submit passwords','Important Notice','911'])assert.ok(note.includes(k),k)
  const checks=await main.evaluate(e=>[...e.querySelectorAll('h2,h3,h4,p')].filter(el=>el.innerText.trim().replace(/[\u200b\u00a0]/g,'')&&el.getBoundingClientRect().width>0).filter((el,i,all)=>i&&all[i-1].getBoundingClientRect().bottom>el.getBoundingClientRect().top+1).length)
  console.log(width,links.length,before.length,checks,links.map(a=>a.label).join('/'))
  if(process.env.SALUS_QA_DIR)await p.screenshot({path:process.env.SALUS_QA_DIR+'-'+width+'.png',fullPage:true})
  assert.equal(checks,0)
  assert.equal(links.length,7)
  assert.equal(links.filter(l=>l.label.startsWith('Start the free review')&&l.path==='https://salcapa.salus.solutions/protection-advisor/embed'&&l.target==='_blank').length,3)
  assert.equal(links.filter(l=>l.path===host+'/contact').length,2)
  assert.equal(links.filter(l=>l.path===host+'/services').length,1)
  assert.ok(links.every(l=>l.lines===1&&l.color==='rgb(20, 76, 105)'))
  assert.ok(before.every(h=>h.replace(/[\s\u200b]/g,'')&&!h.includes('Preview Advisor Results')))
  const paid=main.getByRole('link',{name:/See Level 1A for .*1,495/})
  assert.equal(await paid.evaluate(a=>a.href),host+'/level-1a-assessment')
  assert.ok(await p.locator('.start29:visible').count())
  assert.equal(await p.getByText('Read transcript',{exact:true}).count()>0,true)
  if(width===390){
   const start=main.getByRole('link',{name:/Start the free review/}).first()
   await start.click()
   const back=p.getByRole('button',{name:/Back to Salus website/}).first()
   await back.waitFor()
   await back.click()
   await back.waitFor({state:'hidden'})
   await paid.focus()
   await paid.press('Enter')
   await p.waitForURL(host+'/level-1a-assessment',{waitUntil:'domcontentloaded'})
   await p.getByRole('heading',{name:/Level 1A security assessment/i}).first().waitFor()
   assert.match(await p.locator('body').innerText(),/1,495/)
  }
 }else{
  assert.equal(await p.locator('.hero .primary').first().evaluate(a=>a.href),'https://salcapa.salus.solutions/protection-advisor/embed')
  assert.ok(await p.locator('a[href$="/level-1a-assessment"]:visible').count())
  assert.equal(await p.locator('[data-advisor-link]').count(),0)
 }
 outputs.push({width,ok:true,info})
 }catch(e){outputs.push({width,ok:false,error:e.message.slice(0,175)});process.exitCode=1}
 finally{await p.close()}
 }}
 await Promise.all([check(),check()])
 }finally{await b.close()}
 console.log(JSON.stringify(outputs))
 if(process.env.SALUS_QA_DIR)fs.writeFileSync(process.env.SALUS_QA_DIR+'.json',JSON.stringify({at:new Date().toISOString(),preview,outputs}),{flag:'wx'})
})().catch(e=>{console.error(e.message);process.exitCode=1})
