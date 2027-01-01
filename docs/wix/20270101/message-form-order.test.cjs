// Test the actual navigation enhancement against synthetic forms. No request leaves the browser.
const pw=require('playwright'), assert=require('node:assert/strict'),fs=require('node:fs')
const patch=fs.readFileSync(__dirname+'/mobile-actions-r2.html','utf8')
const tag=process.argv[2]||'chromium'
assert(['chromium','firefox','webkit'].includes(tag))
const origin='https://www.salus.solutions', target='#comp-lf15xkyv1'
const keys=['my94rn1h','lf15xkz8','my94r4q2','lf15xkzq1','lf15xkzu']
function fixture(extra=false){
 let controls=[1,3,4,2,0].map(i=>{
  const t=i===4?'textarea':'input'
  const f=t+'_comp-'+keys[i]
  return '<div id="comp-'+keys[i]+'" data-caption29 style="order:'+(i-4)+'"><label for="'+f+'">Test '+i+'</label><'+t+' id="'+f+'" name="test'+i+'" '+(i===1?'type="email" required':'')+'></'+t+'></div>'
 }).join('')
 return '<form id="comp-lf15xkyv1" style="visibility:hidden"><div style="display:flex;flex-direction:column" data-mesh-id="comp-lf15xkyv1inlineContent-gridContainer"><h2 style="order:-5">Message</h2>'+controls+(extra?'<div><input name="extra"></div>':'')+'<div><button type="submit">Send</button></div></div></form>'
}
const make=(f,delay=0)=>'<!doctype html><html><head><meta charset="utf-8">'+patch+'</head><body style="margin:0"><button id="lead">Before</button><div style="height:780px"></div><div id="slot"></div><button id="end">After</button><div style="height:1600px"></div><script>'+
 'window.posts=0;window.heard=0;document.addEventListener("submit",e=>{posts++;e.preventDefault()});function render(){document.getElementById("slot").innerHTML='+JSON.stringify(f)+';let form=document.forms[0];window.ref=[...form.querySelectorAll("input,textarea")];'+
 'ref.forEach(x=>{x.value=x.type==="email"?"test@example.invalid":"training";x.addEventListener("change",()=>heard++)});window.saved=JSON.stringify([...new FormData(form)].sort());'+
 'setTimeout(()=>{form.style.visibility="visible"},530)};setTimeout(render,'+delay+');</script></body></html>'
async function run(b,key,route,extra=false){
 const html=make(fixture(extra),key==='late'?500:10)
 const c=await b.newContext({viewport:{width:375,height:670},serviceWorkers:'block',reducedMotion:'reduce'})
 const p=await c.newPage(),errors=[]
 let seen=0
 p.on('pageerror',e=>errors.push(e.message))
 await p.route('**/*',r=>{
  if(r.request().url()===origin+route.split('#')[0]&&r.request().method()==='GET'&&!seen++){return r.fulfill({contentType:'text/html',body:html})}
  return r.abort()
 })
 try{
 await p.goto(origin+route,{waitUntil:'load'})
 await p.waitForTimeout(key==='late'?1240:840)
 const snap=()=>p.evaluate(()=>{
  const f=document.forms[0]
  return {order:[...f.querySelectorAll('input,textarea')].map(x=>x.name),identity:ref.every(x=>x.isConnected&&x.form===f),
   valid:f.checkValidity(),same:saved===JSON.stringify([...new FormData(f)].sort()),top:Math.round(f.getBoundingClientRect().top),position:scrollY,
   sent:posts,changed:heard,fields:f.elements.length,active:document.activeElement?.id||'',hash:location.hash}
 })
 let s=await snap()
 assert(s.identity&&s.valid&&s.same&&!s.sent&&!s.changed)
 const exact=['test0','test1','test2','test3','test4']
 assert.deepEqual(s.order,key==='other'||extra?['test1','test3','test4','test2','test0',...(extra?['extra']:[])]:exact)
 if(['late','untouched','focus','replacement'].includes(key))assert(s.top>=12&&s.top<=34,'scroll position')
 if(['untouched','late'].includes(key))assert(!s.active,'no forced keyboard')
 if(key==='focus'){
   await p.locator('[name=test2]').focus()
   await p.evaluate(()=>document.body.firstElementChild.style.height='450px')
   await p.waitForTimeout(960)
   assert.equal((await snap()).active,'input_comp-my94r4q2')
 }else if(key==='replacement'){
   await p.evaluate(()=>window.render())
   await p.waitForTimeout(900)
   let later=await snap()
   assert(later.identity&&later.same&&!later.sent&&later.valid&&!later.changed)
   assert.deepEqual(later.order,exact)
 }else if(['ordinary','service','other'].includes(key)){
   assert.equal(s.position,0)
   assert.equal(s.hash,route.includes('#')?route.slice(route.indexOf('#')):'')
 }else if(key==='untouched'){
   await p.locator('#lead').focus()
   let entered=[]
   for(let i=0;i<7;i++){await p.keyboard.press('Tab');entered.push(await p.evaluate(()=>document.activeElement?.name||document.activeElement?.id||document.activeElement?.tagName))}
   assert.deepEqual(entered,[...exact,'BUTTON','end'])
   for(let i=0;i<7;i++)await p.keyboard.press('Shift+Tab')
   assert.equal((await snap()).active,'lead')
 }
 const f=await snap()
 assert(!f.sent&&!f.changed&&f.identity&&f.same)
 assert.deepEqual(errors,[])
 console.log(tag,key,'OK')
 }finally{await c.close()}
}
;(async()=>{
 const b=await pw[tag].launch(tag==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']}:{});try{
 for(const k of ['untouched','late','replacement','focus','ordinary','service','other','extra']){
  const url=k==='ordinary'?'/contact':k==='other'?'/about':k==='service'?'/contact#hire-investigations':'/contact'+target
  await run(b,k,url,k==='extra')
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e.stack.slice(0,520));process.exitCode=1})
