// Public, read-only checks. Never fill the form or press Send.
const {chromium,devices}=require('playwright')
const fs=require('node:fs'),assert=require('node:assert/strict')
process.chdir(__dirname)
const mode=process.argv[2]||'live'
const live=mode.startsWith('live')
const source=fs.readFileSync('contact-layout-r4.html','utf8').replace(/\r/g,'').trim()
const url='https://www.salus.solutions/contact'
const screens=process.argv.slice(3).map(Number)
if(!screens.length)screens.push(320,390,430,768,1024,1335,1440,1920)
;(async()=>{
 const browser=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
 const results=[]
 async function run(){
 while(screens.length){
  const width=screens.shift()
  const page=await browser.newPage({...(width<550?devices['iPhone 13']:{}),viewport:{width,height:950},screen:{width,height:950},deviceScaleFactor:1,serviceWorkers:'block'})
  try{
   const response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:35000})
   assert.equal(response.status(),200)
   const old=live?'':fs.readFileSync('contact-layout-r3.html','utf8').replace(/\r/g,'').trim()
   assert.equal((await response.text()).replace(/\r/g,'').split(live?source:old).length,2,'Wix version')
   await page.locator('form#comp-lf15xkyv1 textarea').waitFor({state:'visible',timeout:14000})
   await page.waitForTimeout(3200)
   if(!live)await page.addStyleTag({content:source.slice(old.indexOf('</style>'),-8)})
   const form=page.locator('form#comp-lf15xkyv1')
   await form.scrollIntoViewIfNeeded()
   await page.waitForTimeout(450)
   const report=await form.evaluate(f=>{
    const rect=e=>{const {left,right,width,top,bottom}=e.getBoundingClientRect();return {left,right,width,top,bottom}}
    const fields=[...f.querySelectorAll('input[type=email],input[type=text],textarea')].map(rect)
    const button=rect(f.querySelector('button'))
    const view=document.documentElement.clientWidth
    return {view,fields,button,overflow:document.documentElement.scrollWidth>view+1}
   })
   const {view,fields,button,overflow}=report
   assert.equal(fields.length,3)
   assert.equal(overflow,false,'page overflow')
   for(const [i,f] of fields.entries()){
    assert.ok(Math.abs(f.width-Math.min(640,view-32))<1.1,'width '+f.width+' for '+view)
    assert.ok(Math.abs(f.left+f.right-view)<=2,'center')
    assert.ok(f.left>=15 && f.right<=view-15,'side margins')
    assert.ok(f.bottom<=(fields[i+1]||button).top,'overlap')
   }
   assert.ok(Math.abs(button.left+button.right-view)<=2,'button center')
   assert.equal(await form.locator('button').count(),1)
   assert.equal(await form.locator('button').isEnabled(),true)
   if(process.env.SALUS_CAPTURE==='1'&&(width===390||width===1335)){
    await page.screenshot({path:mode+'-contact-'+width+'.png'})
   }
   const inputs=form.locator('input[type=email],input[type=text],textarea')
   for(let i=0;i<3;i++){
    await inputs.nth(i).focus()
    assert.ok(await inputs.nth(i).evaluate(e=>document.activeElement===e))
   }
   console.log(width,view,fields[0].width,'passed')
   results.push({width,view,fieldWidth:fields[0].width,ok:true})
  }catch(e){console.log(width,e.message.slice(0,105));results.push({width,ok:false});process.exitCode=1}
  finally{await page.close()}
 }
 }
 try{await Promise.all([run(),run(),run()])}finally{await browser.close()}
 if(process.env.SALUS_CAPTURE==='1')fs.writeFileSync(mode+'-contact.json',JSON.stringify({at:new Date().toISOString(),results},null,2),{flag:'wx'})
})().catch(e=>{console.error(e.message);process.exitCode=1})
