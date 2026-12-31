// Run with Playwright and Chrome. Local fixture only.
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright')
const source=fs.readFileSync(__dirname+'/process-graphic-r4.html','utf8')
const script=source.split('// Keep the four-step method')[1].split(';(()=>{')[1].split('</script>')[0]
const paragraph=source.match(/SalCAPA™ stands for Collect [^']+/)[0]
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
 try{
 for(const width of [390,1366])for(const text of [paragraph,'See, Decide, Coordinate, Act, Prove.','Unrelated copy']){
 const page=await b.newPage({viewport:{width,height:800}})
 await page.route('**/*',r=>r.fulfill({contentType:'text/html; charset=utf-8',body:`<div id="ss31"></div>
 <main><div id="comp-mtluevgc1"><h1 role="heading" aria-level="2">SalCAPA™</h1></div>
 <div id="comp-mtn6mthp"><p>The Salus Methodology, Process &amp; Secure Coordination System</p></div>
 <div id="comp-mtt1o5kj"><h2>Secure Coordination From Information to Action</h2><p>${text}</p></div></main>`}))
 await page.goto('https://www.salus.solutions/salcapa')
 await page.evaluate(()=>document.getElementById('ss31').attachShadow({mode:'open'}).innerHTML='<div id="ssRoute"><div role="heading" aria-level="1" class="title">SalCAPA™</div></div>')
 await page.addScriptTag({content:';(()=>{'+script})
 const wait=()=>page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))))
 await wait()
 const match=text!=='Unrelated copy'
 assert.equal(await page.locator('h1').innerText(),match?'Your priorities':'SalCAPA™')
 assert.equal(await page.locator('h2').innerText(),match?'How to track a decision':'Secure Coordination From Information to Action')
 assert.equal(await page.locator('#comp-mtt1o5kj p').innerText(),match?paragraph:text)
 await page.evaluate(()=>{history.pushState({},'','/about');dispatchEvent(new PopStateEvent('popstate'))})
 await wait()
 assert.equal(await page.locator('h1').innerText(),'SalCAPA™')
 assert.equal(await page.locator('#comp-mtt1o5kj p').innerText(),text)
 await page.close()
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
