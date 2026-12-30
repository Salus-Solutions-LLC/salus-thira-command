// Use isolated HTML and generated text. No live requests or stored customer data.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{chromium}=require('playwright')
const read=(file)=>fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\r/g,'').trim()
const previous=read(fs.existsSync(path.join(__dirname,'service-gallery-r7b.html'))?'service-gallery-r7b.html':'../20261229/service-gallery-r7b.html')
const next=read('discovery-introduction-r8.html')
const parse=src=>JSON.parse(src.split('const pages=')[1].split('\n')[0])
const meta=parse(previous)
assert.deepEqual(parse(next),meta)
async function sample(browser,src,width) {
 const p=await browser.newPage({viewport:{width,height:850},serviceWorkers:'block'})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.name))
 await p.route('**/*',r=>r.fulfill({contentType:'text/html',body:'<!doctype html><div id="ss31"></div><main><h1>Discovery Library</h1></main>'}))
 await p.goto('https://www.salus.solutions/')
 await p.evaluate(()=>document.querySelector('#ss31').attachShadow({mode:'open'}))
 await p.addScriptTag({content:src.slice(8,-9)})
 const result=await p.evaluate(async keys=>{
  const root=document.querySelector('#ss31').shadowRoot
  const cases={}
  for(const key of keys){
    history.replaceState(null,'','/'+key)
    root.innerHTML='<section id="ssRoute"><h2>Original question</h2><p>Original paragraph.</p></section>'
    dispatchEvent(new Event('pageshow'))
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))
    const node=root.getElementById('ssRoute')
    const tip=node.querySelector('details')
    const record={summary:tip?.querySelector('summary')?.textContent,head:node.querySelector('h2')?.textContent,
      copies:Array.from(node.querySelectorAll('p'),e=>e.textContent),details:node.querySelectorAll('details').length,
      overflow:document.documentElement.scrollWidth-innerWidth}
    if(tip){
     tip.open=true
     dispatchEvent(new Event('resize'))
     await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
     record.stable=tip.isConnected&&tip.open&&node.querySelectorAll('details').length===1
    }
    cases[key]=record
  }
  return cases
 },Object.keys(meta))
 assert.deepEqual(errors,[]);await p.close()
 return result
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try {
 for(const width of [390,1366]){
 const before=await sample(b,previous,width),after=await sample(b,next,width)
 for(const [key,val]of Object.entries(before)){
   const fresh=after[key]
   assert.equal(fresh.overflow,0,key)
   assert(fresh.stable,key)
   if(key!=='discoverylibrary-old')assert.deepEqual(fresh,val,key)
   else{
     assert.deepEqual(fresh.copies,val.copies)
     assert.equal(fresh.head,undefined)
     assert.equal(fresh.summary,'How to use this library')
     assert.equal(fresh.details,1)
   }
 }
 console.log(width,Object.keys(before).length,'introduction comparisons passed')
 }
 } finally {await b.close()}
})().catch(e=>{console.log(e.message.slice(0,172));process.exitCode=1})