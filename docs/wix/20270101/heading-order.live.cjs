// Browser review of public pages only. Never submit a form. Use a local axe-core 4.14.1 file.
// node heading-order.live.cjs preview chromium run-1 390,1366
const {readFileSync,existsSync,appendFileSync} = require('node:fs')
const {join} = require('node:path')
const assert = require('node:assert/strict')
const engines = require('playwright')
const [phase,browser,tag,widths,selection='all']=process.argv.slice(2)
assert(['preview','live'].includes(phase)&&/^[a-z0-9-]+$/.test(tag))
assert(['chromium','firefox','webkit'].includes(browser)&&/^\d+(,\d+)*$/.test(widths))
const axe=readFileSync(process.env.SALUS_AXE_PATH||require.resolve('axe-core/axe.min.js'),'utf8')
assert(axe.includes('axe v4.14.1'))
const original=readFileSync(join(__dirname,'../20261231/service-industry-navigation-r8.html'),'utf8').trim()
const current=readFileSync(join(__dirname,'service-industry-navigation-r9.html'),'utf8').trim()
const out=join(process.cwd(),'heading-order-'+phase+'-'+browser+'-'+tag+'.ndjson')
assert(!existsSync(out))
const origin='https://www.salus.solutions'
const pages=['salcapa','salintel','salthira','salops','industries','services','healthcare-ems','hospitality-events',
 'aviation-transportation-logistics','education-community','critical-infrastructure-energy','government-public-saftey']
const indexes=selection==='all'?pages.map((_,i)=>i):selection.split(',').map(Number)
assert(indexes.length>0&&indexes.every(i=>Number.isInteger(i)&&pages[i]))
const queue=widths.split(',').flatMap(s=>indexes.map(i=>({slug:pages[i],i,width:Number(s),phase,browser})))
let stopped=false,failures=0
async function visit(b){
  while(queue.length&&!stopped){
    const row=queue.shift(),{width,slug}=row,viewport={width,height:886}
    assert(width>=320&&width<=1700)
    const url=origin+'/'+slug
    const mobile=width<=430&&browser!=='firefox'
    const c=await b.newContext({...(mobile?engines.devices['iPhone 13']:{}),viewport,screen:viewport,
      deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce',acceptDownloads:false})
    try{
      await c.addInitScript(()=>document.addEventListener('submit',e=>{e.stopImmediatePropagation();e.preventDefault()},true))
      const p=await c.newPage()
      if(phase==='preview')await p.route(url,async route=>{
        const prior=await route.fetch({maxRedirects:0,timeout:45000})
        const html=await prior.text()
        if(prior.status()!==200||html.split(original).length!==2||html.includes(current))return route.fulfill({response:prior})
        const body=html.replace(original,()=>current)
        row.substituted=true
        await route.fulfill({response:prior,body})
      })
      const response=await p.goto(url,{waitUntil:'domcontentloaded',timeout:52000})
      row.status=response.status()
      if(row.status===429||row.status===503)stopped=true
      assert.equal(row.status,200)
      assert.equal(new URL(p.url()).origin,origin)
      row.path=new URL(p.url()).pathname
      assert.equal(row.path,'/'+slug)
      const html=await response.text()
      row.code=[html.split(original).length-1,html.split(current).length-1]
      assert.deepEqual(row.code,[0,1])
      assert.equal(!!row.substituted,phase==='preview')
      await p.getByRole('heading').first().waitFor({state:'visible',timeout:12000})
      await p.addScriptTag({content:axe})
      row.states=[]
      for(const after of [false,true]){
        if(after){
          await p.setViewportSize({width:width+10,height:848})
          await p.evaluate(()=>scrollTo(0,Math.min(560,document.body.scrollHeight)))
          await p.setViewportSize(viewport)
          await p.evaluate(()=>scrollTo(0,0))
        }
        await p.waitForTimeout(after?1150:3800)
        // Preserve the locator's native-rank count for diagnosis. Compare the declared
        // levels on visible headings with the ranks in Chromium's accessibility tree.
        const native=await p.getByRole('heading',{level:1}).count()
        const ranks=await p.getByRole('heading').evaluateAll(nodes=>nodes.map(n=>[
          n.tagName,Number(n.getAttribute('aria-level')||n.tagName.match(/^H([1-6])$/)?.[1]||2),
          (n.getAttribute('aria-label')||n.textContent).trim().slice(0,60)
        ]))
        const headings=ranks.filter(x=>x[1]===1).length
        let spoken=null
        if(browser==='chromium'){
          const ax=await c.newCDPSession(p)
          const {nodes}=await ax.send('Accessibility.getFullAXTree')
          await ax.detach()
          spoken=nodes.filter(n=>!n.ignored&&n.role?.value==='heading'&&n.properties.some(k=>k.name==='level'&&k.value.value===1)).length
        }
        const result=await p.evaluate(async()=>{
          const x=await axe.run(document,{runOnly:{type:'rule',values:['aria-allowed-attr','aria-required-attr','aria-prohibited-attr','aria-roles','heading-order','page-has-heading-one']},iframes:false,resultTypes:['violations']})
          const root=document.querySelector('#salus-public-site,#ss31')?.shadowRoot
          const flat=[...document.querySelectorAll('main h1[role="presentation"][aria-level], main h1[role="none"][aria-level]')]
          const hasSubheading=[...document.querySelectorAll('main h1 > [data-ss-sub]')].length
          const heading=root?.querySelector('#ssRoute .title,[aria-label="Practice scenario"] h2,#ssRoute h2')
          return {labels:x.violations.map(v=>[v.id,v.impact,v.nodes.length]),stale:flat.length,sub:hasSubheading,
            title:heading?.textContent.trim().slice(0,100),wide:document.documentElement.scrollWidth-innerWidth}
        })
        row.states.push({headings,native,spoken,ranks:ranks.slice(0,6),...result})
      }
      assert(row.states.every(s=>s.headings===1&&(browser!=='chromium'||s.spoken===1)&&s.wide<=1&&s.stale===0&&s.labels.length===0),'heading and layout')
      row.ok=true
    }catch(e){
      failures++
      row.ok=false
      row.error=String(e.message).split('\n')[0].slice(0,112)
      console.log(row.i,width,row.status,row.code,row.error,JSON.stringify(row.states?.map(x=>[x.headings,x.labels,x.stale,x.wide])))
    }finally{
      row.at=new Date().toISOString()
      appendFileSync(out,JSON.stringify(row)+'\n')
      await c.close()
    }
  }
}
;(async()=>{
 const b=await engines[browser].launch({headless:true,...browser==='chromium'?{executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']}: {}})
 try{await Promise.all(browser==='chromium'?[visit(b),visit(b)]:[visit(b)])}finally{await b.close()}
 console.log(phase,browser,tag,'pending',queue.length,'failed',failures)
 if(failures||stopped)process.exitCode=1
})()
