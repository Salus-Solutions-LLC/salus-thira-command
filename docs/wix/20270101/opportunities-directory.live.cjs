'use strict'
// Compare the public Salus directory with the published role sitemap and check every filter.
// Run in an empty output folder with Playwright, e.g. node opportunities-directory.live.cjs chromium 390 1366
// Read-only public pages. Never submit a form, access an applicant record or use a signed-in session.
const fs = require('node:fs')
const assert = require('node:assert/strict')
const pw = require('playwright')
const [engine,...requested] = process.argv.slice(2)
const origin = 'https://www.salus.solutions'
const home = origin+'/opportunities'
const widths = requested.map(Number)
assert(['chromium','firefox','webkit'].includes(engine))
assert(widths.length && new Set(widths).size===widths.length)
assert(widths.every(w=>[320,375,390,412,768,1024,1280,1366,1440].includes(w)))
const record='directory-check-'+engine+'-'+widths.join('-')+'.json'
assert(!fs.existsSync(record),'Use an empty output directory')
const summary=[]
const job=/^\/opportunites\/[a-z0-9-]+$/
async function xmlLinks(ctx,tab,url){
  assert.equal(new URL(url).origin,origin)
  const r=await ctx.request.get(url,{maxRedirects:0,timeout:30000})
  assert.equal(r.status(),200,'Sitemap fetch failed')
  const text=await r.text()
  assert(text.length<2_000_000 && !text.includes('<!DOCTYPE'))
  return tab.evaluate(data=>{
    const doc=new DOMParser().parseFromString(data,'application/xml')
    return [...doc.querySelectorAll('loc')].map(x=>x.textContent.trim())
  },text)
}
async function run(){
  const b=await pw[engine].launch(engine==='chromium'&&process.env.SALUS_TEST_CHROME?
    {executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']}: {})
  try{
    const originContext=await b.newContext({acceptDownloads:false,serviceWorkers:'block'})
    const blank=await originContext.newPage()
    await blank.route('**/*',r=>r.abort())
    const site=await xmlLinks(originContext,blank,origin+'/sitemap.xml')
    const feeds=site.filter(s=>s.startsWith(origin+'/dynamic-opportunites_')&&s.endsWith('-sitemap.xml'))
    assert(feeds.length>0&&feeds.length<=4,'Check the current job sitemaps')
    const feed=[]
    for(const url of feeds)feed.push(...await xmlLinks(originContext,blank,url))
    assert(feed.length && new Set(feed).size===feed.length)
    const expected=feed.map(x=>{
      const u=new URL(x)
      assert(u.origin===origin && job.test(u.pathname) && !u.hash && !u.search)
      return u.pathname
    }).sort()
    await originContext.close()
    for(const width of widths){
      const screen={width,height:910}
      const ctx=await b.newContext({...(width<600?pw.devices['iPhone 13']:{}),viewport:screen,screen,
        deviceScaleFactor:1,acceptDownloads:false,serviceWorkers:'block',reducedMotion:'reduce'})
      try{
        let submitted=0
        await ctx.addInitScript(()=>document.addEventListener('submit',e=>{
          e.preventDefault();e.stopImmediatePropagation()
          document.documentElement.setAttribute('data-unexpected-submit','yes')
        },true))
        const p=await ctx.newPage()
        p.on('request',req=>{if(req.isNavigationRequest()&&req.method()!=='GET')submitted++})
        p.on('download',d=>d.cancel())
        const res=await p.goto(home,{waitUntil:'domcontentloaded',timeout:45000})
        assert.equal(res.status(),200);assert.equal(p.url(),home)
        const raw=await res.text()
        const native=await p.evaluate(html=>{
          const doc=new DOMParser().parseFromString(html,'text/html')
          return [...doc.querySelectorAll('a[href]')].map(a=>new URL(a.getAttribute('href'),location.href))
            .filter(u=>u.origin===location.origin&&u.pathname.startsWith('/opportunites/')).map(u=>u.pathname).sort()
        },raw)
        assert.deepEqual(native,expected,'Native links must match the public role sitemap')
        const main=p.locator('#sc31')
        await main.locator('a.card').first().waitFor({state:'visible',timeout:23000})
        await p.waitForTimeout(4000)
        const cards=main.locator('a.card')
        const items=await cards.evaluateAll(ls=>ls.map(a=>({
          path:a.pathname,valid:a.origin===location.origin&&!a.search&&!a.hash,
          title:a.querySelector('h3')?.innerText.trim(),place:a.querySelector('.where')?.innerText.trim(),
          fit:a.getBoundingClientRect().width>=44 && a.getBoundingClientRect().height>=44 &&
            [...a.querySelectorAll('*')].every(e=>e.scrollWidth<=e.clientWidth+2||!e.clientWidth),
          slim:getComputedStyle(a).textDecorationLine==='none'
        })))
        assert.deepEqual(items.map(x=>x.path).sort(),expected)
        assert(items.every(x=>x.valid&&x.title&&x.place&&x.fit&&x.slim),'Check card presentation')
        const search=main.locator('input[type=search]'),places=main.locator('select')
        const reset=main.getByRole('button',{name:'Reset',exact:true})
        const view=main.locator('a.card:visible')
        let count=0
        const check=async chosen=>{
          const paths=await view.evaluateAll(ls=>ls.map(a=>a.pathname).sort())
          assert.deepEqual(paths,chosen.map(x=>x.path).sort())
          assert.equal((await main.locator('output').innerText()).trim(),paths.length+' of '+items.length+' listings')
          count++
        }
        await check(items)
        const cities=[...new Set(items.map(x=>x.place))]
        for(const name of cities){
          await places.selectOption({label:name})
          await check(items.filter(x=>x.place===name))
        }
        await places.selectOption({value:''})
        for(const row of items){
          await search.fill(row.title)
          const terms=row.title.toLowerCase().split(/\s+/)
          const match=items.filter(x=>terms.every(t=>(x.title+' '+x.place).toLowerCase().includes(t)))
          await check(match)
        }
        await search.fill('qqz no matching role')
        await check([])
        assert(await main.getByText(/No matches/).isVisible())
        await reset.click()
        await check(items)
        assert(await search.evaluate(e=>e===document.activeElement))
        await search.press('Tab')
        assert(await places.evaluate(e=>e===document.activeElement))
        await cards.last().scrollIntoViewIfNeeded()
        const layout=await main.evaluate(el=>{
          const list=el.querySelector('.cards').getBoundingClientRect(),end=el.querySelector('details').getBoundingClientRect()
          return {wide:document.documentElement.scrollWidth>innerWidth+2,overlap:list.bottom>end.top+1,
            form:document.documentElement.hasAttribute('data-unexpected-submit')}
        })
        assert(!layout.wide&&!layout.overlap&&!layout.form&&!submitted)
        assert.equal(p.url(),home)
        const result={engine,width,native:native.length,links:items.length,cities:cities.length,filterChecks:count,at:new Date().toISOString()}
        console.log(JSON.stringify(result));summary.push(result)
      }finally{await ctx.close()}
    }
    fs.writeFileSync(record,JSON.stringify(summary,null,2)+'\n',{flag:'wx'})
  }finally{await b.close()}
}
run().catch(err=>{console.error(String(err.stack).slice(0,600));process.exitCode=1})
