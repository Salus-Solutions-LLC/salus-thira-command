const {chromium,devices}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict')
const source=fs.readFileSync(require('node:path').join(__dirname,'navigation-fit.html'),'utf8').trim().replace(/\r/g,'')
const preview=process.argv.includes('--preview')
const site='https://www.salus.solutions'
const widths=[390,1366,683,320,768,979,980,1000,1001,1024,1920]
async function assessment(){
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 let failures=0
 async function run(){
 while(widths.length){
 const w=widths.shift()
 const p=await b.newPage({...(w<600?devices['iPhone 13']:{}),viewport:{width:w,height:800},deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'})
 try{
 const res=await p.goto(site+'/level-1a-assessment',{waitUntil:'domcontentloaded',timeout:40000})
 if([429,503].includes(res.status()))widths.length=0
 assert.equal(res.status(),200)
 if(preview)await p.addStyleTag({content:source.split('</style>')[0].slice(7)})
 else assert.ok((await res.text()).replace(/\r/g,'').includes(source),'source')
 const a=p.getByRole('link',{name:/Return to Protection Advisor/i})
 for(let i=0;i<5;i++){
 await p.waitForTimeout(1800)
 await p.evaluate(()=>scrollBy(0,630))
 }
 await p.locator('#comp-mw9k4k04 a[data-salus-direction=back]').waitFor({timeout:18000})
 await a.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}))
 await p.locator('#comp-mw45zs6g p:visible').last().waitFor({timeout:15000})
 await p.waitForTimeout(2000)
 const result=await a.evaluate(e=>{
 const t=[...e.querySelectorAll('span')].at(-1),svg=e.querySelector('svg'),b=e.getBoundingClientRect()
 const text=[...document.querySelectorAll('p')].find(x=>x.textContent.includes('Do not submit passwords')&&x.offsetHeight).getBoundingClientRect()
 const s=getComputedStyle(t)
 return [Math.round(b.left-text.left),s.color,getComputedStyle(svg).color,s.fontSize,s.fontWeight,s.textDecorationLine,Math.round(b.height),Math.round(b.top-text.bottom),document.documentElement.scrollWidth-innerWidth,e.href]
 })
 console.log(w,result.slice(0,1),result.slice(3,9),result[1]===result[2])
 if(process.env.SALUS_PUBLIC_SCREENSHOTS==='1')await p.screenshot({path:'fit31-'+(preview?'preview':'live')+w+'.jpg'})
 const [dx,color,arrow,size,weight,line,h,gap,overflow,url]=result
 assert.ok(Math.abs(dx)<=3&&color===arrow&&color==='rgb(36, 91, 128)'&&size==='17px'&&weight==='400'&&line==='none'&&h>=44&&gap>=0&&overflow<=1&&url===site+'/protection-advisor')
 await a.focus()
 assert.ok(await a.evaluate(e=>e.matches(':focus')))
 if([390,1366].includes(w)){
 if(w===390)await a.tap()
 else await a.press('Enter')
 await p.waitForURL(site+'/protection-advisor',{waitUntil:'domcontentloaded',timeout:20000})
 }
 }catch(e){console.error(w,e.message.slice(0,70));failures++}
 finally{await p.close()}
 }}
 try{await Promise.all([run(),run()])}finally{await b.close()}
 if(failures)process.exitCode=1
}
const paths=['members','mental-health-trauma','salops-protective-operations','salops-incident-and-crisis-support','salops-readiness-and-preparedness','salops-recovery-and-sustainment','legal','payments']
const jobs=paths.flatMap(path=>[390,1366].map(w=>({path,w})))
async function other(){
const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
let failures=0
async function task(){
while(jobs.length){
const {path,w}=jobs.shift()
const page=await b.newPage({...(w===390?devices['iPhone 13']:{}),viewport:{width:w,height:800},deviceScaleFactor:1,serviceWorkers:'block'})
try{
const r=await page.goto(site+'/'+path,{waitUntil:'domcontentloaded'})
if([429,503].includes(r.status()))jobs.length=0
assert.equal(r.status(),200)
if(preview){
 await page.addStyleTag({content:source.split('</style>')[0].slice(7)})
 await page.addScriptTag({content:source.split('<script>')[1].split('</script>')[0]})
}else assert.ok((await r.text()).replace(/\r/g,'').includes(source),'source')
await page.waitForTimeout(3700)
for(let i=0;i<4;i++){await page.evaluate(()=>scrollBy(0,innerHeight*.85));await page.waitForTimeout(950)}
await page.evaluate(()=>scrollTo(0,document.body.scrollHeight))
await page.waitForTimeout(1900)
const links=page.locator('a[data-salus-direction]:visible').filter({hasText:/^(Groups|Back to Mental Health|Meet the Salus Team|Back to SalOPS|Explore SalOPS|Privacy Notice|Make a Payment)/i})
let count=await links.count()
assert.ok(count>0,'missing link')
let clicked
for(let i=0;i<count;i++){
 const a=links.nth(i)
 const [name,dest,size,color,icon,h,fit]=await a.evaluate(e=>{
 const t=[...e.querySelectorAll('span')].filter(x=>x.innerText.trim()).at(-1)||e
 const box=e.getBoundingClientRect(),s=getComputedStyle(t)
 return [e.innerText.trim(),e.pathname,s.fontSize,s.color,getComputedStyle(e.querySelector('svg.salus-path')).color,Math.round(box.height),box.left>=-1&&box.right<=innerWidth+1&&e.scrollWidth<=e.clientWidth+2]
 })
 if(!name.startsWith('Meet'))assert.ok(size==='17px'&&color===icon&&(h>=44||(name==='Explore SalOPS Services'&&h>=22))&&fit,[name,size,color,icon,h,fit].join(' '))
 const expected=name==='Groups'?'/groups':name.startsWith('Back to Mental')?'/services/mental-health-trauma':name.startsWith('Meet')?'/team':name.startsWith('Privacy')?'/privacy-notice':name.startsWith('Back')?'/salops':name.startsWith('Explore')?'/services':null
 if(expected)assert.equal(dest,expected)
 if(['/groups','/services/mental-health-trauma','/team'].includes(expected))clicked={a,expected}
}
if(clicked){
 if(w===390)await clicked.a.tap({timeout:6000})
 else await clicked.a.press('Enter',{timeout:6000})
 await page.waitForURL(site+clicked.expected,{timeout:12000,waitUntil:'domcontentloaded'})
}
console.log(path,w,count,'pass')
}catch(e){failures++;console.error(path,w,e.message.slice(0,95))}
finally{await page.close()}
}}
try{await Promise.all([task(),task()])}finally{await b.close()}
if(failures)process.exitCode=1
}
assessment().then(other).catch(e=>{console.error(e.name);process.exitCode=1})