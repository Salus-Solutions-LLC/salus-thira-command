'use strict'
// Old and new links must select only a listed service. Offline fixtures never use the network.
// Public checks never fill in personal information, send a request or buy a service.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto'),vm=require('node:vm')
const get=n=>fs.readFileSync(path.resolve(__dirname,n),'utf8').replace(/\r/g,'').trim()
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const revisions=[
 ['../20261229/published/accessible-control-names-and-headings-r17.html','accessible-headings-r18.html'],
 ['../20261230/site-footer-r6.html','site-footer-r7.html'],
 ['../20261229/published/service-industry-and-subpage-navigation-r7.html','service-industry-navigation-r8.html'],
 ['../20261230/service-heading-r11.html','service-heading-r12.html'],
 ['advisor-service-links-r7.html','advisor-service-links-r8.html'],
 ['../20261230/ready-to-hire-by-service-r6.html','ready-to-hire-by-service-r7.html']
].map(pair=>pair.map(get))
const [oldLinks,newLinks]=revisions[4],[initial,current]=revisions[5]
assert.equal(hash(oldLinks),'f5b79766bb2cc76a659255637dd2aec807865dab00caae736ec9d08684d49b04')
assert.equal(hash(newLinks),'9d2fabdecac7c988d94d28749f51d28709c5b5b7a670ad21395f8ff564d4faa3')
assert.equal(hash(initial),'f54c98e2723e9a3be5d7d297e35d232618200a32af043248f5cbdd5b7bc5babf')
assert.equal(hash(current),'93c542f1186bf3395ecc99f7c840269afbd045e5486ca5f4ee29fd4604b0f3c0')
const mapOf=s=>JSON.parse(s.match(/const services=(\{[^\n]+\})/)[1])
const items=mapOf(initial)
assert.deepEqual(mapOf(current),items)
const paths=Object.keys(items)
const key=v=>'#hire-'+v.slice(10).replace('.','')
assert.equal(paths.length,25)
assert.equal(new Set(paths.map(key)).size,25)
assert(paths.every(v=>/^#hire-[a-z-]+$/.test(key(v))))
for(const [,t]of revisions){
 assert(Buffer.byteLength(t)<=15000)
 new vm.Script(t.slice(8,-9))
}
const mode=process.argv[2]||'source'
if(mode==='source'){console.log('Checked all service names, link keys and script revisions.');process.exit(0)}
const {chromium,devices}=require('playwright')
const file=process.argv[3],pick=process.argv.slice(4)
assert(['preview','live','fixture'].includes(mode)&&/^service-bookmark-[a-z0-9-]+\.ndjson$/.test(file)&&!fs.existsSync(file))
const site='https://www.salus.solutions',contact=site+'/contact'
const jobs=[]
if(mode==='fixture'){
 for(const k of paths)for(const legacy of [true,false])jobs.push({k,legacy,w:390})
 jobs.push({k:'',w:390},{k:'',w:390,extra:'#hire-unknown-service'},{k:'',w:390,extra:'#hire=unknown-service'})
}else for(const w of [390,1366,320,768]){
 jobs.push({k:'/services/business-continuity',legacy:true,w},{k:'/services/eng.-maintenance',legacy:true,w},{k:'',w})
 if([390,1366].includes(w))jobs.push({k:'/services/eng.-maintenance',w})
}
for(const r of jobs)r.id=(r.legacy?'old-':'')+(r.k.slice(10)||'plain')+'@'+r.w
const work=jobs.filter(x=>!pick.length||pick.includes(x.id))
assert(work.length)
async function inspect(b,r){
 const {w,k,legacy}=r,viewport={width:w,height:w<500?844:850}
 const c=await b.newContext({...(w<500?devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 const p=await c.newPage()
 r.mode=mode;r.start=new Date().toISOString();r.errors=[];r.submissions=0
 p.on('pageerror',e=>{if(r.errors.length<4)r.errors.push(e.name)})
 await c.addInitScript(()=>document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.prevented=true},true))
 const q=k?(legacy?'#hire='+k.slice(10):key(k)):(r.extra||'')
 const expected=k?'Request: '+items[k]:''
 const url=contact+q
 try{
  await p.route('**/*',async h=>{
   const req=h.request()
   if(mode==='fixture'){
    if(req.method()!=='GET'||req.url()!==contact||!req.isNavigationRequest())return h.abort()
    return h.fulfill({contentType:'text/html',body:'<!doctype html><form id="comp-lf15xkyv1"><input id="input_comp-lf15xkzq1"></form><script>'+current.slice(8,-9)+'</script>'})
   }
   if(req.isNavigationRequest()&&req.frame()===p.mainFrame()){
    if(req.method()!=='GET'||req.url()!==contact){r.blocked=true;return h.abort()}
    if(mode==='preview'){
     const response=await h.fetch({maxRedirects:0,timeout:30000})
     let body=(await response.text()).replace(/\r/g,'')
     for(const [a,b]of revisions){
      if(body.split(a).length===2)body=body.replace(a,()=>b)
      const esc=s=>JSON.stringify(s).slice(1,-1)
      for(const f of [esc,s=>esc(s).replaceAll('</','<\\/'),s=>esc(s).replaceAll('</script>','<\\/script>'),s=>esc(s).replaceAll('/','\\/')])if(body.includes(f(a)))body=body.replaceAll(f(a),()=>f(b))
     }
     return h.fulfill({response,body})
    }
   }
   return h.continue()
  })
  const res=await p.goto(url,{waitUntil:'domcontentloaded',timeout:31000})
  r.status=res.status()
  if([403,429,503].includes(r.status))work.length=0
  assert.equal(r.status,200)
  if(mode!=='fixture'){
   const t=(await res.text()).replace(/\r/g,'')
   r.code=revisions.map(([,s])=>t.split(s).length-1)
   assert(r.code.every(n=>n===1),'current scripts')
  }
  const f=p.locator('#input_comp-lf15xkzq1')
  await f.waitFor({state:'visible',timeout:16500})
  await p.waitForFunction(e=>document.querySelector('#input_comp-lf15xkzq1')?.value===e&&!document.querySelector('#salusPreparingContact'),expected,{timeout:12000})
  await p.waitForTimeout(mode==='fixture'?50:2550)
  r.normal=p.url()===contact+(k?key(k):q)
  r.subject=(await f.inputValue())===expected
  assert(r.normal&&r.subject,'Known fragment and subject')
  if(mode==='fixture'){
   await f.fill('Edited locally')
   await p.evaluate(()=>window.dispatchEvent(new Event('resize')))
   await p.waitForTimeout(70)
   r.edit=(await f.inputValue())==='Edited locally'
   assert(r.edit)
  }else{
   r.check=await p.evaluate(()=>{
    const fields=Array.from(document.querySelectorAll('form#comp-lf15xkyv1 input,form#comp-lf15xkyv1 textarea')).filter(x=>x.offsetHeight)
    return [fields.length,fields.filter(x=>x.id!=='input_comp-lf15xkzq1'&&x.value).length,document.documentElement.scrollWidth-innerWidth,fields.every(x=>x.labels?.length||x.getAttribute('aria-label')||x.getAttribute('aria-labelledby'))]
   })
   assert(r.check[0]===5&&r.check[1]===0&&r.check[2]<=1&&r.check[3],'untouched contact fields')
  }
  r.submissions=await p.evaluate(()=>Number(!!window.prevented))
  assert(!r.blocked&&!r.submissions&&!r.errors.length,'Page state')
  r.ok=true
 }catch(e){r.error=e.message.split('\n')[0].slice(0,80);r.ok=false}
 finally{r.end=new Date().toISOString();fs.appendFileSync(file,JSON.stringify(r)+'\n');if(!r.ok)console.log(r.id,r.error,r.errors);await c.close()}
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 let failures=0
 try{const worker=async()=>{while(work.length&&failures<3){const r=work.shift();await inspect(b,r);if(!r.ok)failures++}}
 await Promise.all([worker(),worker()])}finally{await b.close()}
 console.log(mode,'Failures',failures)
 if(failures)process.exitCode=1
})().catch(e=>{console.error(e.name);process.exitCode=1})
