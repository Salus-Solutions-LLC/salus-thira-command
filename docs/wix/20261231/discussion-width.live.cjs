// Read-only public layout test. Never request membership.
const fs=require('node:fs'), assert=require('node:assert/strict'), path=require('node:path')
const {chromium,devices}=require('playwright')
const source=fs.readFileSync(path.join(__dirname,'discussion-width.html'),'utf8').trim().replace(/\r/g,'')
const preview=process.argv.includes('--preview')
const routes=['/group/discovery-library-all-topics/discussion','/group/airport-violence-and-recovery/about','/group/airport-violence-and-recovery/discussion']
const queue=routes.flatMap(route=>[390,600,683,768,979,1366].map(w=>({route,w})))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 let failures=0
 async function work(){
  while(queue.length){
   const {route,w}=queue.shift()
   const page=await b.newPage({...(w===390?devices['iPhone 13']:{}),viewport:{width:w,height:640},deviceScaleFactor:1,serviceWorkers:'block'})
   try{
    const res=await page.goto('https://www.salus.solutions'+route,{waitUntil:'domcontentloaded',timeout:45000})
    if([429,503].includes(res.status()))queue.length=0
    assert.equal(res.status(),200)
    if(preview)await page.addStyleTag({content:source.slice(7,-8)})
    else assert.ok((await res.text()).replace(/\r/g,'').includes(source),'updated page required')
    await page.waitForTimeout(6000)
    const group=page.locator('[data-hook=group-page]:visible')
    await group.waitFor({timeout:8000})
    const links=group.locator('a[data-salus-request=all]:visible,button[data-is-pending=false]:visible').filter({hasText:/^(join|request to join|request access to all topics)$/i})
    assert.equal(await links.count(),1)
    await links.focus()
    const ok=await links.evaluate(el=>{
      const box=el.getBoundingClientRect()
      return el.matches(':focus')&&box.width>=44&&box.height>=44&&box.left>=-1&&box.right<=innerWidth+1&&el.scrollWidth<=el.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth+1
    })
    assert.ok(ok,'focus, fit or label')
    console.log(w,route,'pass')
   }catch(e){failures++;console.error(w,route,e.message.slice(0,92))}
   finally{await page.close()}
  }
 }
 try{await Promise.all([work(),work()])}finally{await b.close()}
 if(failures)process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})