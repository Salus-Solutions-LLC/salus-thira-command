// Public, read-only regression test. Run with Playwright and a local copy of axe-core.
const {chromium,devices}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const site='https://www.salus.solutions',d=__dirname+'/'
const axe=fs.readFileSync(process.env.SALUS_AXE_LOCAL,'utf8')
const label=process.env.SALUS_RUN_LABEL||'bio-run'
assert(/^[a-z0-9-]{1,25}$/.test(label))
const file=d+label+'.ndjson'
assert(!fs.existsSync(file))
const candidate=fs.readFileSync(d+'readable-wix-controls-r7.html','utf8').trim()
const prior=candidate.replace('/^<?\\s*Back to Team$/i','/^<\\s*Back to Team$/i')
assert(candidate!==prior)
const preview=process.argv.includes('--preview')
const paths=process.argv.slice(2).filter(x=>x.startsWith('/team/'))
if(!paths.length)paths.push('/team/marc-duncan','/team/bradley-amstutz')
assert(paths.every(x=>/^\/team\/[a-z0-9.,%'-]+$/i.test(x)))
const items=paths.flatMap(path=>[390,1366].map(width=>({path,width})))
let stop=false
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 async function verify(){
 while(items.length&&!stop){
 const item=items.shift(),{path,width}=item
 const viewport={width,height:840}
 const p=await b.newPage({...(width===390?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false})
 try{
 await p.route('**/*',r=>{const v=r.request()
 if(v.isNavigationRequest()&&v.frame()===p.mainFrame()&&(v.method()!=='GET'||new URL(v.url()).origin!==site))return r.abort()
 return r.continue()})
 if(preview)await p.route(site+path,async r=>{
 const res=await r.fetch(),s=(await res.text()).replace(/\r/g,'')
 item.prior=s.split(prior).length-1
 return r.fulfill({response:res,body:item.prior===1?s.replace(prior,()=>candidate):s})
 })
 const res=await p.goto(site+path,{waitUntil:'domcontentloaded',timeout:38000})
 item.status=res.status()
 if([429,503].includes(item.status)){stop=true;throw Error('Pause on network backoff')}
 assert.equal(item.status,200)
 const html=(await res.text()).replace(/\r/g,'')
 item.source=html.split(candidate).length-1
 await p.waitForTimeout(3900)
 await p.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight))
 const a=p.locator('#comp-leyl0abo a')
 await a.waitFor({state:'visible',timeout:16000});await p.waitForTimeout(1500);await a.scrollIntoViewIfNeeded({timeout:5000});await p.waitForTimeout(700)
 item.back=await a.evaluate(e=>[e.innerText.trim(),e.ariaLabel,e.origin===location.origin&&e.pathname==='/team',e.querySelectorAll('.salus-path').length,getComputedStyle(e).textDecorationLine,document.documentElement.scrollWidth-innerWidth])
 item.match=await p.getByRole('link',{name:/^Back to Team$/i}).count()
 await p.addScriptTag({content:axe})
 item.issues=await p.evaluate(async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']},iframes:false,resultTypes:['violations']});return r.violations.map(v=>v.id)})
 assert.equal(item.source,1,'release source')
 assert.equal(item.match,1,'spoken name')
 const [text,aria,target,arrows,style,overflow]=item.back
 assert(/^Back to Team$/i.test(text)&&(!aria||aria===text)&&target&&arrows===1&&style==='none'&&overflow<=1)
 assert.deepEqual(item.issues,[])
 item.ok=true
 }catch(e){process.exitCode=1;item.error=e.message.split('\n')[0].slice(0,80)}
 finally{item.at=new Date().toISOString();fs.appendFileSync(file,JSON.stringify(item)+'\n');await p.close();if(!item.ok||items.length%8===0)console.log(item)}
 }
 }
 try{await Promise.all([verify(),verify()])}finally{await b.close()}
})()
