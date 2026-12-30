// Check focus handling in isolated pages. Every network request is intercepted.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium}=require('playwright')
const source=fs.readFileSync(path.join(__dirname,fs.existsSync(path.join(__dirname,'keyboard-entry-b.html'))?'keyboard-entry-b.html':'keyboard-entry.html'),'utf8').trim().replace(/\r/g,'')
const code=source.replace(/^<script>/,'').replace(/<\/script>$/,'')
const hash=require('node:crypto').createHash('sha256').update(source).digest('hex')
const site='https://www.salus.solutions'
const fixture='<!doctype html><html><head><title>Practice</title></head><body><div id="ss31"></div><button id="SCROLL_TO_TOP" tabindex="-1">Page</button><div id="comp-lf15xkyv1"><label id="comp-my94rn1h">Name <input value="Practice"></label></div></body></html>'
const header='<header><a href="/">Home</a><button data-menu>Menu</button></header>'
const list='<section id="ssRoute"><div class="title" role="heading" aria-level="1">Service list</div><details class="ssPick"><summary>Browse</summary><input type="search" value="example"></details></section>'
const view=header+list
let units=0,escapes=0
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 const p=await browser.newPage({viewport:{width:320,height:568},serviceWorkers:'block'})
 const problems=[]
 p.on('pageerror',e=>problems.push(e.name))
 await p.route('**/*',r=>{
  if(r.request().resourceType()==='document')return r.fulfill({status:200,body:fixture,contentType:'text/html'})
  escapes++;return r.abort()
 })
 const size=()=>p.locator('#salusBypass').count()
 const active=()=>p.evaluate(()=>{const b=document.activeElement;return (b?.shadowRoot?.activeElement||b).innerText||b.localName})
 const draw=async(url,content)=>{
  await p.goto(url)
  await p.evaluate(content=>{document.getElementById('ss31').attachShadow({mode:'open'}).innerHTML=content},content)
  await p.addScriptTag({content:code})
  await p.waitForTimeout(105)
 }
 try{
  for(const u of ['/member','/level-1a-paid-intake','/checkout','/challenge-payment','/groups','/services/xyz/nested','/signup','/cart-page','/protection-advisor','/login']){
   await draw(site+u,view)
   assert.equal(await size(),0)
   units++
  }
  await draw('https://example.org/services',view)
  assert.equal(await size(),0)
  units++
  await draw(site+'/services',header)
  assert.equal(await size(),0)
  await p.evaluate(c=>document.querySelector('#ss31').shadowRoot.querySelector('header').insertAdjacentHTML('afterend',c),list)
  await p.waitForTimeout(150)
  assert.equal(await size(),1)
  for(let i=0;i<6;i++){
   await p.evaluate(v=>document.getElementById('ss31').shadowRoot.innerHTML=v,view)
   await p.waitForTimeout(80)
   assert.equal(await size(),1)
   units++
  }
  const toggle=async(opts={})=>p.evaluate(opts=>{
   const a=document.querySelector('#SCROLL_TO_TOP')
   a.focus()
   const e=new KeyboardEvent('keydown',{key:'Tab',cancelable:true,bubbles:true,...opts})
   a.dispatchEvent(e)
   return e.defaultPrevented
  },opts)
  for(const o of ['altKey','ctrlKey','metaKey','shiftKey','repeat']){
   assert.equal(await toggle({[o]:true}),false)
   units++
  }
  await p.evaluate(()=>{const d=document.createElement('dialog');d.open=true;d.textContent='Practice';document.body.prepend(d)})
  assert.equal(await toggle(),false)
  await p.evaluate(()=>document.querySelector('dialog').remove())
  units++
  assert.equal(await toggle(),true)
  assert.equal(await active(),'Skip to main content')
  await p.keyboard.press('Tab')
  assert.equal(await active(),'Search services by name')
  await p.keyboard.press('Tab')
  assert.equal(await active(),'Home')
  await p.keyboard.press('Shift+Tab')
  assert.equal(await active(),'Search services by name')
  await p.keyboard.press('Enter')
  assert.equal(await p.locator('.ssPick input:focus').inputValue(),'example')
  assert(await p.locator('.ssPick').evaluate(d=>d.open))
  units++
  await p.evaluate(()=>{history.pushState({},'','/groups');window.dispatchEvent(new Event('popstate'))})
  await p.waitForTimeout(100)
  assert.equal(await size(),0)
  units++
  await draw(site+'/contact',header+'<h1 id="askHeading">Contact</h1>')
  await p.locator('#salusBypass button').last().focus()
  await p.keyboard.press('Enter')
  assert.equal(await p.locator('#comp-my94rn1h input:focus').inputValue(),'Practice')
  assert.equal(p.url(),site+'/contact')
  units++
  assert.equal(escapes,0)
  assert.deepEqual(problems,[])
  console.log(JSON.stringify({units,hash,escapes}))
 }finally{await browser.close()}
})().catch(e=>{console.log(e.stack.slice(0,220));process.exitCode=1})
