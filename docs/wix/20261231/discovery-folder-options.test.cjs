// Public UI fixtures only. All browser requests intercepted. No user or member data.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),{chromium}=require('playwright')
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8').replace(/\r/g,'').trim()
const script=read('existing-wix-file-controls-on-topic-cards-r4.html')
const prior=read(fs.existsSync(path.join(__dirname,'existing-wix-file-controls-on-topic-cards-r3.html'))?'existing-wix-file-controls-on-topic-cards-r3.html':'../20261230/existing-wix-file-controls-on-topic-cards-r3.html')
assert.equal(script.replace(/\/\/ Keep the native file menu[\s\S]*?(?=let last,watch,frame)/,'').replace('\n nameFolderMenu()',''),prior)
assert(Buffer.byteLength(script)<15000)
new vm.Script(script.slice(8,-9))
const folders=[...prior.matchAll(/'([a-f0-9-]{36})'/g)].map(m=>m[1])
assert.equal(folders.length,3)
const base='https://www.salus.solutions/discoverylibrary-old'
const icon='<svg viewBox="0 0 24 24"><path d="M12.5,17 Z M12.5,11 Z M12.5,5 Z"/></svg>'
const button='<button type="button" tabindex="0">'+icon+'</button>'
const box=x=>'<div data-hook="tpa-components-provider">'+x+'</div>'
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath()})
 try{
 const p=await browser.newPage({viewport:{width:390,height:850},serviceWorkers:'block'})
 const trouble=[]
 p.on('pageerror',e=>trouble.push(e.name))
 await p.route('**/*',r=>{
  if(r.request().url()!==base||r.request().method()!=='GET'){
   trouble.push('unexpected request');return r.abort()
  }
  return r.fulfill({contentType:'text/html',body:'<!doctype html><body><main></main>'+script+'</body>'})
 })
 await p.goto(base)
 const update=async (html,subpath)=>p.evaluate(async({html,subpath})=>{
  if(subpath!==null){history.pushState({},'',subpath);window.dispatchEvent(new Event('popstate'))}
  if(html!==null)document.querySelector('main').innerHTML=html
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
 },{html,subpath})
 const labeled=p.getByRole('button',{name:'File options',exact:true})
 const first=p.locator('button').first()
 await update(box(button),null)
 assert.equal(await labeled.count(),0)
 for(const folder of folders){
  await update(null,base+'/'+folder)
  assert.equal(await labeled.count(),1)
  assert.equal(await labeled.getAttribute('aria-haspopup'),'menu')
  await labeled.focus()
  await update(null,base+'/'+folder+'/')
  assert(await labeled.evaluate(b=>document.activeElement===b))
  await update(null,base)
  assert.equal(await first.getAttribute('aria-label'),null)
  assert.equal(await first.getAttribute('aria-haspopup'),null)
 }
 await update(null,base+'/unrelated')
 assert.equal(await labeled.count(),0)
 await update('',base+'/'+folders[0])
 const cases=[button,box(button+button),box('<form>'+button+'</form>'),box(button.replace('tabindex','disabled tabindex')),box(button.replace('12.5,17','13,20')),box(button.replace('<svg','Named <svg')),box('<div hidden>'+button+'</div>'),box('<div aria-hidden="true">'+button+'</div>'),box(button.replace('tabindex','title="Existing" tabindex')),box(button.replace('tabindex','aria-label="Existing" tabindex')),box(button.replace('tabindex','aria-labelledby="external" tabindex')),box(button.replace('tabindex','aria-disabled="true" tabindex'))]
 for(const html of cases){
  await update(html,null)
  assert.equal(await p.locator('[aria-label="File options"]').count(),0)
 }
 await update(box(button.replace('tabindex','aria-haspopup="true" tabindex')),null)
 assert.equal(await labeled.count(),1)
 assert.equal(await labeled.getAttribute('aria-haspopup'),'true')
 await first.evaluate(b=>b.setAttribute('aria-label','Native replacement'))
 await update(null,base)
 assert.equal(await first.getAttribute('aria-label'),'Native replacement')
 assert.equal(await first.getAttribute('aria-haspopup'),'true')
 assert.deepEqual(trouble,[])
 console.log('Passed three folder routes, twelve exclusions, focus, native replacement and cleanup.')
 }finally{await browser.close()}
})().catch(e=>{console.error(e.name,e.stack?.match(/\.cjs:(\d+):/)?.[1]);process.exitCode=1})
