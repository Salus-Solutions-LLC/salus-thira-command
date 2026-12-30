// Confirm future topics work in the shared renderer. Use only fictional data and no network.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium}=require('playwright')
const read=(name,old=false)=>fs.readFileSync(path.resolve(__dirname,old?'../20261229/published':'.',name),'utf8').replace(/\r/g,'').trim().slice(8,-9)
const shell=read('discovery-library-topic-index-r16.html',true)
const scoped=read('discovery-organization-links-r3.html')
const related=read('existing-wix-file-controls-on-topic-cards-r2.html',true)
const url='https://www.salus.solutions/discoverylibrary-old'
const markup='<!doctype html><div id="xwa8g"><div id="comp-mtj6nmgz"></div><div id="comp-lf1h0mjc"><span>Unassigned example.pdf</span><button>File options</button></div></div>'
async function run(b,w){
 const p=await b.newPage({viewport:{width:w,height:880},serviceWorkers:'block'})
 const errors=[],requests=[]
 p.setDefaultTimeout(4500)
 p.on('pageerror',e=>errors.push(e.name))
 await p.route('**/*',r=>{
  if(r.request().isNavigationRequest()&&r.request().url().split('?')[0]===url)return r.fulfill({contentType:'text/html',body:markup})
  requests.push(r.request().method());return r.abort()
 })
 const seed=['HFTP','InfraGard','Salus'].map(organization=>({
   organization,key:'example-'+organization.toLowerCase(),category:'Exercise',title:organization+' example',question:'What happened?',
   docs:[['Exercise notes','https://example.invalid/'+organization.toLowerCase()+'-exercise.pdf']],board:'/group/example-'+organization.toLowerCase()+'/about'
 }))
 const source=shell.replace('let host,last,frame','topics.splice(0,topics.length,...'+JSON.stringify(seed)+')\nlet host,last,frame')
 assert.notEqual(source,shell)
 const lib=p.locator('#salus-discovery'),archive=p.locator('#comp-lf1h0mjc')
 let count=0
 for(const late of [false,true]){
  await p.goto(url+'?org=hftp')
  for(const js of late?[source,related,scoped]:[scoped,related,source])await p.addScriptTag({content:js})
  const go=async to=>{await p.evaluate(v=>{history.pushState({},'',v);window.dispatchEvent(new PopStateEvent('popstate'))},to)}
  for(const o of ['HFTP','InfraGard','Salus','HFTP']){
   const k=o.toLowerCase(),href=url+'?org='+k+'#salus-discovery'
   await go(href)
   await lib.locator('[data-org="'+k+'"][aria-current]').waitFor()
   assert.equal(await lib.locator('.card').count(),1)
   assert.equal(await lib.locator('.card h3').textContent(),o+' example')
   const pdf=lib.locator('.card a[href$=".pdf"]')
   assert.equal(await pdf.getAttribute('href'),'https://example.invalid/'+k+'-exercise.pdf')
   const link=await lib.locator('.card h3 a').getAttribute('href')
   const u=new URL(link,url)
   assert.equal(u.searchParams.get('org'),k)
   assert.equal(u.searchParams.get('topic'),'example-'+k)
   if(k!=='salus'){
    assert(!await archive.isVisible())
    assert(!await lib.locator('.library>.bar>button').isVisible())
    await p.evaluate(()=>{const e=document.getElementById('comp-lf1h0mjc');e.replaceWith(e.cloneNode(true))})
    assert(!await archive.isVisible())
   }
   await go(u.href)
   await lib.getByRole('link',{name:'← '+o+' topics',exact:true}).waitFor()
   assert.equal(await lib.locator('.doc').count(),1)
   assert.equal(await lib.locator('.doc').getAttribute('href'),'https://example.invalid/'+k+'-exercise.pdf')
   assert.equal(await lib.getByRole('link',{name:'Open this discussion'}).getAttribute('href'),'/group/example-'+k+'/discussion')
   assert(!await archive.isVisible())
   await go(href)
   await lib.locator('[data-org="'+k+'"][aria-current]').waitFor()
   assert.equal(await lib.locator('.card').count(),1)
   count++
  }
  await go(url+'#salus-discovery')
  await lib.locator('[data-org="all"][aria-current]').waitFor()
  assert.equal(await lib.locator('.card').count(),3)
  await go(url+'?view=full')
  await lib.waitFor({state:'detached'})
  assert(await archive.isVisible())
  assert.equal(await archive.locator('span').textContent(),'Unassigned example.pdf')
 }
 assert.deepEqual(errors,[]);assert.deepEqual(requests,[])
 await p.close();return count
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{
 let n=0
 for(const w of [320,390,768,1366])n+=await run(b,w)
 console.log(n,'scoped card, document and board checks with two load orders. No external requests.')
 }finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,200),e.stack.match(/\.cjs:(\d+):/)?.[1]);process.exitCode=1})
