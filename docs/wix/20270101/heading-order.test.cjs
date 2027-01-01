// Exercise the two published heading scripts in each load order. No external requests.
// Set SALUS_AXE_PATH to a local axe-core 4.14.1 file. Run with Node and Playwright.
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const path = require('node:path')
const { chromium } = require('playwright')
const src = (name) => readFileSync(path.join(__dirname, name),'utf8').trim()
const original = src('../20261231/service-industry-navigation-r8.html')
const revision = src('service-industry-navigation-r9.html')
const outline = src('../20261231/accessible-headings-r19.html')
const axe = readFileSync(process.env.SALUS_AXE_PATH || require.resolve('axe-core/axe.min.js'),'utf8')
assert(axe.includes('axe v4.14.1'))
assert(Buffer.byteLength(revision) < 15000)
assert.equal(original.split('function align(){')[0], revision.split('function align(){')[0])
assert.equal(original.split('function sync()')[1], revision.split('function sync()')[1])
const script = html => {
  assert(/^<script>[\s\S]+<\/script>$/.test(html))
  return html.slice(8, -9)
}
const tools = [['salcapa','SalCAPA™'],['salintel','SalINTEL™'],['salthira','SalTHIRA™']]
const headings = ['Who missed the warning?', 'Where did the report come from?', 'Which gap matters most?']

async function check(browser, [slug, name], order, version, width) {
  const context = await browser.newContext({viewport:{width,height:870},serviceWorkers:'block'})
  const p = await context.newPage()
  const errors = []
  p.on('pageerror',e=>errors.push(e.name+': '+e.message.slice(0,150)))
  try {
    const url = 'https://www.salus.solutions/'+slug
    const question = headings[tools.findIndex(a=>a[0]===slug)] || name
    const display = order==='plain' ? name : question
    const label = name===display ? name : name+' — '+display
    await context.route('**/*',r=>r.request().url()===url&&r.request().isNavigationRequest()
      ?r.fulfill({contentType:'text/html; charset=utf-8',status:200,body:'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Salus</title></head><body><main><div id="ss31"></div><h1>'+name+'</h1><p>Details</p></main></body></html>'})
      :r.abort())
    await p.goto(url)
    await p.evaluate(({label,display,slug})=>{
      const root=document.querySelector('#ss31').attachShadow({mode:'open'})
      root.innerHTML='<div id="wix"><div id="ssRoute"><div class="title" role="heading" aria-level="1"></div></div></div>'
      root.querySelector('#wix').dataset.flow=slug
      const title=root.querySelector('.title')
      title.textContent=display
      title.setAttribute('aria-label',label)
    },{label,display,slug})
    const title = p.locator('main h1')
    const wrapped = ['wrapped','stale','prior'].includes(order)
    const tick = () => p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))
    if(wrapped) {
      await p.addScriptTag({content:script(outline)})
      await tick()
      assert.deepEqual(errors,[])
      assert.equal(await title.textContent(),name)
      assert(await title.locator(':scope > [data-ss-sub]').isVisible(),slug+' '+order+' '+await title.innerHTML())
      assert.equal(await title.getAttribute('role'),'presentation')
      if(order==='stale')await title.evaluate(e=>e.setAttribute('aria-level','2'))
    }
    await p.addScriptTag({content:script(version)})
    await tick()
    if(!wrapped)await p.addScriptTag({content:script(outline)})
    await p.evaluate(()=>{document.querySelector('main p').append(' updated')})
    await p.setViewportSize({width:width+6,height:860})
    await tick()
    await p.addScriptTag({content:axe})
    const violations=await p.evaluate(async()=>{
      const a=await axe.run(document,{runOnly:{type:'rule',values:['aria-allowed-attr','aria-required-attr','aria-prohibited-attr']},iframes:false,resultTypes:['violations']})
      return a.violations.map(v=>[v.id,v.impact,v.nodes.map(n=>n.target.join(' '))])
    })
    assert.deepEqual(errors,[])
    assert.equal(await title.textContent(),name)
    assert.equal(await p.locator('#ss31').getByRole('heading',{level:1,name:label,exact:true}).count(),1)
    if(order==='prior'){
      assert.equal(await title.getAttribute('aria-level'),'2')
      assert(violations.some(([id,impact,targets])=>id==='aria-allowed-attr'&&impact==='critical'&&targets.includes('h1')))
      return
    }
    assert.deepEqual(violations,[])
    // Count both levels in Chromium’s accessibility tree. A DOM locator can give
    // a native h1 its default level even when aria-level changes its spoken rank.
    const ax=await context.newCDPSession(p)
    const tree=await ax.send('Accessibility.getFullAXTree')
    await ax.detach()
    const nodes=new Map(tree.nodes.map(n=>[n.nodeId,n])),titles=[]
    function walk(n){
      if(!n)return
      if(!n.ignored&&n.role?.value==='heading')titles.push([n.name.value,n.properties.find(k=>k.name==='level')?.value.value])
      for(const child of n.childIds||[])walk(nodes.get(child))
    }
    walk(tree.nodes.find(n=>n.role?.value==='RootWebArea'))
    assert.deepEqual(titles,[[label,1],[name,2]],slug+' '+order+' '+JSON.stringify(titles))
    assert.equal(await title.getAttribute('role'),wrapped?'presentation':'heading')
    assert.equal(await title.getAttribute('aria-level'),wrapped?null:'2')
    if(wrapped)assert.equal(await title.locator(':scope > [data-ss-sub]').getAttribute('aria-level'),'2')
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
  } finally {await context.close()}
}
;(async()=>{
  const b=await chromium.launch({headless:true,executablePath:process.env.SALUS_TEST_CHROME,args:['--disable-background-networking','--disable-sync']})
  let prior=0,current=0
  try{
    for(const width of [390,1366])for(const tool of tools){
      await check(b,tool,'prior',original,width);prior++
      for(const order of ['wrapped','stale','title-first','plain']){
        await check(b,tool,order,revision,width);current++
      }
    }
    console.log('Earlier defect reproduced',prior,'Corrected conditions passed',current)
    assert.equal(prior,6);assert.equal(current,24)
  }finally{await b.close()}
})()
