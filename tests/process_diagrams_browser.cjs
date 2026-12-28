const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict'),path=require('path')
const root=path.resolve(__dirname,'../static')
const archived=require('node:zlib').gunzipSync(fs.readFileSync(path.resolve(root,'../source_archives/development/salcapa-contextual-guidance.js.gz')))
assert.equal(archived.toString(),fs.readFileSync(path.join(root,'salcapa-contextual-guidance.js'),'utf8').replace(/\r\n/g,'\n'))
;(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'})
 try{
 for(const w of [390,1366]){
  for(const mode of ['base','member','staff']){
   const p=await b.newPage({viewport:{width:w,height:825}})
   const errors=[]
   p.on('pageerror',e=>errors.push(e.message))
   await p.route('**/*',route=>{
    const url=new URL(route.request().url())
    if(url.origin!=='https://fixture.invalid')return route.abort()
    if(url.pathname==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="/static/guidance.css"><div class="topbar"></div><nav id="nav">'+(mode==='staff'?'<span data-salus-only="true"></span>':'')+'</nav><h1 id="page-title">Command Center</h1><div class="main"><div id="content"></div></div><script src="/static/guidance.js"></script>'+(mode==='base'?'':'<script src="/static/salcapa-contextual-guidance.js"></script>')})
    if(/^\/static\/(assets\/how-sal[a-z]+-works\.svg|guidance\.css|guidance\.js|salcapa-contextual-guidance\.js)$/.test(url.pathname))return route.fulfill({path:root+url.pathname.slice(7)})
    return route.abort()
   })
   p.setDefaultTimeout(3000)
   await p.goto('https://fixture.invalid/')
   await p.locator('#guidance-trigger').click()
   await p.waitForTimeout(500)
   const select=p.locator('#guidance-process-select')
   assert.equal(await select.count(),1)
   if(mode!=='base')assert(await p.locator('.salcapa-role-guidance').count()>0)
   for(const key of ['salcapa','salintel','salthira','salops']){
    await select.selectOption(key)
    const match=await p.locator('.guidance-graphic').evaluate(async img=>{
     await img.decode()
     const r=img.getBoundingClientRect()
     return [new URL(img.src).pathname,img.src===img.parentElement.href,!!img.naturalWidth,r.width>0&&r.left>=0&&r.right<=innerWidth+1,img.alt.length>25]
    })
    assert.deepEqual(match,['/static/assets/how-'+key+'-works.svg',true,true,true,true])
   }
   await p.keyboard.press('Escape')
   assert.equal(await p.locator('#guidance-drawer').getAttribute('aria-hidden'),'true')
   assert.deepEqual(errors,[])
   console.log(w,mode,'4 diagrams, link, alt text, exit passed')
   await p.close()
  }
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
