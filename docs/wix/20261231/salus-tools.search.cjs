'use strict'
// Run in an empty directory with Playwright available. The public response is checked
// separately from the page a visitor sees. Does not change any search settings.
// node salus-tools.search.cjs previous chromium before 1366
// node salus-tools.search.cjs current chromium after 390
const fs = require('node:fs')
const assert = require('node:assert/strict')
const records = require('./salus-tools-search.json')
const titles = records.map(row=>row.current.title)
const metas = records.map(row=>row.current.description)
const paths = ['/how-salus-works','/salcapa','/salintel','/salthira','/salops']
const names = ['SalCAPA™','SalINTEL™','SalTHIRA™','SalOPS™']
assert.deepEqual(records.map(r=>r.path),paths)
assert.equal(new Set(titles).size,5)
assert.equal(new Set(metas).size,5)
assert(metas.every(s=>s.includes('Salus Solutions')&&s.length<=160))
assert(names.every((n,i)=>metas[0].includes(n)&&metas[i+1].includes(n)))
assert.match(metas[0],/standalone product/)
assert.match(titles[1],/SalCAPA™ Physical Security Consulting/)
assert.match(metas[1],/SalCAPA™ physical security consulting/)
assert.match(metas[2],/protective intelligence/)
assert.match(metas[3],/six steps/)
assert.match(metas[4],/protective operations/)
assert(records.slice(2).every(s=>s.previous.title===s.current.title))
const [mode,browser,tag,widthString,...requested] = process.argv.slice(2)
if(mode==='check'){
  console.log('All five page descriptions have distinct, service-specific wording.')
  process.exit(0)
}
const pw = require('playwright')
const width = Number(widthString)
const origin = 'https://www.salus.solutions'
assert(['previous','current'].includes(mode)&&['chromium','webkit','firefox'].includes(browser))
assert([320,390,1366].includes(width)&&/^[a-z0-9]+$/.test(tag))
const ids = requested.length?requested.map(Number):[0,1,2,3,4]
assert(ids.every(i=>Number.isInteger(i)&&i>=0&&i<=4)&&new Set(ids).size===ids.length)
const prefix='lookup-'+mode+'-'+browser+'-'+tag+'-'+width
const output=prefix+'.ndjson'
assert(!fs.existsSync(output))
async function visit(b,i){
  const url = origin+paths[i]
  const viewport={width,height:868}
  const context=await b.newContext({...(width<500?pw.devices['iPhone 13']:{}),viewport,screen:viewport,
    deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce',acceptDownloads:false})
  const p=await context.newPage()
  p.setDefaultTimeout(18500)
  const result={id:i,width,at:new Date().toISOString(),url,ok:false,errors:[],blocked:0}
  try{
    p.on('pageerror',e=>result.errors.push(e.name))
    await context.addInitScript(()=>{
      window.attempts=0
      document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.attempts++},true)
      document.addEventListener('play',e=>{e.target.pause();window.attempts++},true)
    })
    await context.route('**/*',r=>{
      const q=r.request()
      if(q.isNavigationRequest()&&(q.method()!=='GET'||q.frame()===p.mainFrame()&&q.url()!==url)){
        result.blocked++
        return r.abort()
      }
      return r.continue()
    })
    const response=await p.goto(url,{waitUntil:'domcontentloaded',timeout:44500})
    result.status=response.status()
    assert.equal(result.status,200)
    const meta=async html=>p.evaluate(raw=>{
      const doc=raw?new DOMParser().parseFromString(raw,'text/html'):document
      const collect=selector=>Array.from(doc.querySelectorAll(selector),n=>n.content||n.getAttribute('href')||n.textContent.trim())
      return {
        titles:collect('head title'), descriptions:collect('meta[name="description"]'),
        canonical:collect('link[rel="canonical"]'),robots:collect('meta[name="robots"]'),
        socialTitle:collect('meta[property="og:title"]'),socialDescription:collect('meta[property="og:description"]')
      }
    },html)
    result.source=await meta(await response.text())
    await p.waitForLoadState('load')
    await p.waitForFunction(()=>performance.now()>=8050)
    const root=p.locator('#ss31,#salus-public-site')
    const bar=root.locator('nav.ssTrack')
    await bar.waitFor({state:'visible',timeout:11000})
    assert.equal(await bar.count(),1)
    await bar.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}))
    await p.waitForTimeout(970)
    result.menu=await bar.evaluate(el=>Array.from(el.children,x=>{
      const b=x.getBoundingClientRect()
      const y=b.top+b.height/2
      const target=el.getRootNode().elementFromPoint(b.left+b.width/2,y)
      return [x.firstChild.textContent.trim(),x.querySelector('small')?.textContent,
        x.href||null,x.getAttribute('aria-current'),
        b.width>=44&&b.height>=44&&b.left>=-1&&b.right<=innerWidth+1&&y>0&&y<innerHeight,
        !!target&&x.contains(target)]
    }))
    await p.screenshot({path:prefix+'-'+i+'.jpg',quality:87,animations:'disabled'})
    result.rendered=await meta('')
    result.activity=await p.evaluate(()=>window.attempts)
    for(const source of [result.source,result.rendered]){
      assert.deepEqual(source.titles,[records[i][mode].title])
      assert.deepEqual(source.descriptions,[records[i][mode].description])
      assert.deepEqual(source.canonical,[url])
      assert(!source.robots.some(v=>/noindex/i.test(v)))
    }
    assert.equal(result.menu.length,4)
    for(const [k,[name,description,href,active,inside,hit]]of result.menu.entries()){
      assert.equal(name,names[k])
      assert(description&&description.trim())
      assert.equal(href,k+1===i?null:origin+paths[k+1])
      assert.equal(active,k+1===i?'page':null)
      assert(inside&&hit)
    }
    assert(!result.blocked&&!result.activity&&!result.errors.length)
    result.ok=true
  }catch(e){
    result.error=e.message.split('\n')[0].slice(0,95)
    result.line=e.stack.match(/\.cjs:(\d+)/)?.[1]
  }finally{await context.close()}
  result.end = new Date().toISOString()
  fs.appendFileSync(output,JSON.stringify(result)+'\n')
  console.log(i,result.ok,result.status,result.line||'')
  return result
}
;(async()=>{
  const opts={headless:true}
  if(browser==='chromium'){
    opts.args=['--mute-audio']
    if(process.env.SALUS_TEST_CHROME)opts.executablePath=process.env.SALUS_TEST_CHROME
  }
  const b=await pw[browser].launch(opts)
  let passed=0
  try{for(const id of ids){
    const r=await visit(b,id)
    if(r.ok)passed++
    if([403,429,503].includes(r.status))break
  }}finally{await b.close()}
  assert.equal(passed,ids.length)
})().catch(e=>{console.error(e.message.slice(0,115));process.exitCode=1})
