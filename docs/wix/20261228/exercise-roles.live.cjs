const {chromium,devices}=require("playwright")
const fs=require('node:fs'),assert=require('node:assert/strict')
process.chdir(__dirname)
const widths=['1366','390','1100','320','1024:home','768','1920','1280:home']
const source=fs.readFileSync('exercise-roles.html','utf8').trim().replace(/\r/g,'')
assert.ok(Buffer.byteLength(source)<=15000)
new (require("node:vm").Script)(source.slice(8,-9))
;(async()=>{let b=await chromium.launch()
try{
for(let width of widths){
 const [size,route='']=width.split(':'),w=Number(size)
 let p=await b.newPage({...(w<550?devices['iPhone 13']:{}),viewport:{width:w,height:1000},screen:{width:w,height:1000},deviceScaleFactor:1,serviceWorkers:'block'})
 p.setDefaultTimeout(11000)
 const check={w,route}
 try{
 let r=await p.goto('https://www.salus.solutions/'+route+'#who-got-the-message',{waitUntil:'domcontentloaded',timeout:30000})
 assert.equal(r.status(),200)
 assert.equal((await r.text()).replace(/\r/g,'').split(source).length,2,'check exact published exercise')
 const one=s=>p.locator('[data-salus-roles] '+s).first()
 const picker=one('#viewRole'),button=one('.action'),review=one('#review')
 await picker.waitFor({state:'visible'})
 await p.waitForTimeout(4900)
 assert.equal(await picker.getByRole('option').count(),5)
 assert.equal(await p.getByRole('combobox',{name:'View the drill as'}).count(),1)
 const quotes=new Set()
 for(let i of [0,1,2,3,4]){
  await picker.selectOption({index:i})
  quotes.add(await one('#quote').innerText())
  assert.equal(await review.isVisible(),false)
  assert.equal(await button.getAttribute('aria-expanded'),'false')
  assert.equal(await one('#decision').isVisible(),i===1||i===2)
  if(i===1||i===2){
  await one('#decision button').click()
  assert.ok((await one('#result').innerText()).length>10)
  }
  const drawn=await one('.side').evaluate(e=>[e.clientWidth,e.scrollWidth,document.documentElement.clientWidth,document.documentElement.scrollWidth])
  assert.ok(drawn[1]<=drawn[0]+1&&drawn[3]<=drawn[2]+1,JSON.stringify(drawn))
  assert.equal(await picker.evaluate(e=>e.selectedIndex),i)
  await button.click()
  assert.equal(await review.isVisible(),true)
  assert.equal(await button.innerText(),'Hide drill results')
  if(i===4){await button.click();assert.equal(await review.isVisible(),false)}
 }
 assert.equal(quotes.size,5)
 await picker.focus();await picker.press('ArrowUp')
 if(w>=550)assert.equal(await picker.evaluate(e=>e.selectedIndex),3)
 check.ok=true
 }catch(e){check.error=e.message.slice(0,240);process.exitCode=1}
 finally{console.log(check);await p.close()}
}}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1})
