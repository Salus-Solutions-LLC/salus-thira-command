// Exercise the screen styles with fictional content. No account, mail, download or external request.
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path'),{chromium}=require('playwright')
const root=path.resolve(__dirname,'..')
const get=name=>fs.readFileSync(path.join(root,name),'utf8')
const names=[...get('static/index.html').matchAll(/href="\/static\/([-\w.]+\.css)(?:\?[^"]*)?"/g)].map(m=>m[1])
assert(names.includes('role-home.css')&&names.includes('discovery-manager.css')&&names[0]==='styles.css')
assert(get('static/index.html').includes('href="/static/styles.css?v=links1"'))
const fixture=String.raw`<main id="content">
<section class="role-home">
<h2>Your next step</h2>
<p>Read the <a href="#example">exercise record</a> to check what changed.</p>
<a class="home-primary" href="#example">Open briefing <span aria-hidden="true">↗</span></a>
<button class="home-text">Review actions</button>
<button class="home-tool">See updates</button>
<button class="home-refresh">Refresh</button>
<details open><summary>Work chats</summary>
<div class="home-chat-list"><a href="#example"><strong>Example topic</strong><span aria-hidden="true">↗</span></a></div></details>
</section>
<section class="dlDesk">
<h2>Discovery Library</h2>
<div class="dlLinks"><a href="#example">Browse topics <span aria-hidden="true">↗</span></a></div>
<div class="dlOrgs"><button aria-pressed="true">Salus</button><button aria-pressed="false">HFTP</button></div>
<button class="dlPrimary">Run with ChatGPT</button>
<button disabled>Publish</button>
</section>
<details class="workflow-help"><summary>How the process works</summary></details>
<div class="guidance-process"><a href="#example"><span>Read more about this step</span></a></div>
<p class="knowledge-item">Review <a href="#example">the original source</a> before use.</p>
<button class="action-link">Open details</button>
<a class="btn secondary" href="#example">Download sample</a>
<p><a href="#example">Illustrative-decision-log-and-follow-up-with-a-detailed-name.pdf</a></p>
<div id="example">Illustration</div>
</main>`
async function check(p,selector){
 const nodes=p.locator(selector)
 const n=await nodes.count()
 assert(n>0)
 for(let i=0;i<n;i++){
   const x=nodes.nth(i)
   const inspect=()=>x.evaluate(e=>{
     const s=getComputedStyle(e)
     const lines=[e,...e.querySelectorAll('span,strong,u')].some(y=>getComputedStyle(y).textDecorationLine.includes('underline'))
     return {lines,ring:s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2,focus:document.activeElement===e}
   })
   assert(!(await inspect()).lines,'resting link')
   await p.keyboard.press('Tab')
   await x.focus()
   const focus=await inspect()
   assert(focus.focus&&focus.ring&&!focus.lines,'visible focus on '+await x.textContent())
   await x.hover()
   assert(!(await inspect()).lines,'hover')
 }
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0,'overflow')
 return n
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 let checks=0,views=0
 try{
 for(const width of [320,390,683,1366]){
  for(const mode of ['none','active']){
   const p=await b.newPage({viewport:{width,height:870},forcedColors:mode,offline:true,serviceWorkers:'block',reducedMotion:'reduce'})
   const external=[],errors=[]
   p.setDefaultTimeout(4500)
   p.on('pageerror',e=>errors.push(e.name))
   await p.route('**/*',r=>{external.push(r.request().method());return r.abort()})
   await p.setContent('<!doctype html><meta charset="utf-8"><body data-shell="staff">'+fixture+'</body>')
   for(const n of names)await p.addStyleTag({content:get('static/'+n)})
   await p.addStyleTag({content:'main#content{padding:12px;max-width:1000px;margin:auto}main>section{margin-block:18px}'})
   for(const type of ['staff','member']){
    await p.evaluate(x=>{document.body.dataset.shell=x;document.querySelector('.dlDesk').hidden=x!=='staff';document.querySelector('.home-chat-list').hidden=x!=='staff'},type)
    const sel='a:visible,button:enabled:visible,summary:visible'
    assert(await p.locator('.dlDesk button[disabled]').isDisabled())
    const links=async()=>p.locator('a').evaluateAll(a=>a.map(e=>[e.getAttribute('href'),e.innerText]))
    const before=await links()
    if(process.argv.includes('--visual')&&mode==='none'&&(width===390||width===1366))await p.screenshot({path:'screen-links-'+type+'-'+width+'.jpg',quality:90,fullPage:true})
    checks+=await check(p,sel)
    assert.deepEqual(await links(),before)
    assert(await p.locator('.dlDesk button[disabled]').isDisabled())
    assert.equal(await p.locator('.dlOrgs button[aria-pressed=true]').textContent(),'Salus')
    if(mode==='none'){
     const hero=await p.locator('.home-primary').evaluate(e=>[getComputedStyle(e).color,getComputedStyle(e).backgroundColor])
     assert.equal(hero[0],'rgb(255, 255, 255)')
     assert.notEqual(hero[1],'rgb(255, 255, 255)')
     const weight=await p.locator('.knowledge-item a').evaluate(e=>parseInt(getComputedStyle(e).fontWeight))
     assert(weight>=600)
    }
    views++
   }
   await p.setContent(get('templates/subscription.html'))
   await p.evaluate(()=>{document.querySelector('#panel').hidden=false;document.querySelector('#actions').hidden=false})
   const stop=p.locator('#stop')
   assert.equal(await stop.textContent(),'Unsubscribe from all Salus updates')
   assert(await stop.isVisible())
   checks+=await check(p,'#stop')
   assert.equal(await p.locator('#apply').count(),1)
   if(process.argv.includes('--visual')&&mode==='none'&&(width===390||width===1366))await p.locator('#actions').screenshot({path:'screen-preferences-'+width+'.jpg',quality:90})
   assert.deepEqual(external,[]);assert.deepEqual(errors,[])
   views++
   await p.close()
  }
 }
 console.log(views,'layout cases,',checks,'visible controls at rest, focused and hovered')
 }finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,170),e.stack.match(/\.cjs:(\d+):/)?.[1]);process.exitCode=1})