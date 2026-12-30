'use strict'
const {assert,fs,path,chromium,devices,site,read,sha,preview,baseline,flag,output,cases,pairs,prepare}=require('./wix-navigation-browser.cjs')
const source=read('service-heading-r11.html')
const labels=JSON.parse(source.split('],services=')[1].split('\n')[0]).map(row=>row[0])
assert.equal(new Set(labels).size,25)
const targets=cases.length?cases:labels.flatMap(s=>[s+'@390',s+'@1366'])
const inspect=()=>{
 const data=['comp-lhqmsd5v','comp-leklbrrc'].map(id=>{
  const box=document.getElementById(id),a=box.querySelector('a'),span=a.querySelector('.wixui-button__label')
  const v=n=>n.getBoundingClientRect(),b=v(box),r=v(a),txt=v(span),range=document.createRange()
  range.selectNodeContents(span)
  const lines=Array.from(range.getClientRects()).filter(i=>i.width>1&&i.height>1)
  const ok=x=>x.left>=Math.max(-1,r.left-1,b.left-1,txt.left-1)&&x.right<=Math.min(r.right+1,b.right+1,txt.right+1,innerWidth+1)&&x.top>=r.top-2&&x.bottom<=r.bottom+2
  return {label:a.innerText.trim().replace(/\s+/g,' '),href:a.getAttribute('href'),anchor:a.getAttribute('data-anchor'),
    left:r.left,right:r.right,top:r.top,bottom:r.bottom,height:r.height,lines:lines.length,
    fits:lines.length>0&&lines.every(ok)&&span.scrollWidth<=span.clientWidth+1&&r.height>=43.9&&r.width>=43.9&&r.left>=-1&&r.right<=innerWidth+1,
    spacing:[getComputedStyle(span).letterSpacing,getComputedStyle(span).wordSpacing,getComputedStyle(span).lineHeight]}
 })
 const [a,b]=data,ordered=a.right<=b.left+.5||a.bottom<=b.top+.5||b.bottom<=a.top+.5
 return {w:innerWidth,overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth,ordered,data}
}
async function visit(browser,spec){
 const [slug,ws]=spec.split('@'),width=Number(ws),phone=width<=480
 assert(labels.includes(slug)&&[320,390,430,683,720,1024,1366].includes(width))
 const url=site+'/services/'+slug,viewport={width,height:phone?844:860}
 const p=await browser.newPage({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,serviceWorkers:'block',reducedMotion:'reduce',deviceScaleFactor:1})
 p.setDefaultTimeout(16000)
 const entry={at:new Date().toISOString(),slug,width,preview,baseline,expected:pairs.map(pair=>sha(pair[baseline?0:1]))}
 try{
  const {status,exact,text:code}=await prepare(p,url)
  entry.status=status;entry.exact=exact
  assert.equal(status,200);assert.equal(p.url(),url);assert(exact,'Different Wix revision')
  await p.waitForLoadState('load',{timeout:24000})
  const hire=p.locator('#ssRoute a[data-hire]:visible').first()
  const back=p.locator('main #comp-lhqmsd5v a')
  const next=p.locator('main #comp-leklbrrc a')
  await next.waitFor({state:'visible'});await hire.waitFor({state:'visible'})
  await back.waitFor({state:'visible'})
  await p.evaluate(()=>document.fonts.ready.then(()=>true))
  await p.waitForTimeout(2600)
  if(!baseline)assert.equal((await p.evaluate(()=>window.salusCheckFinder)).length,0,'Unexpected page menu')
  assert.equal(await hire.getAttribute('href'),'/contact#hire='+slug)
  assert.equal(await hire.innerText(),'Ready to hire')
  assert(await p.locator('#ssRoute a[href="/contact"]:visible').count()>0)
  await next.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}))
  await p.waitForTimeout(260)
  const meta=await p.evaluate(source=>{
    const inspect=doc=>{
      const content=selector=>Array.from(doc.querySelectorAll(selector),x=>x.content||x.getAttribute('href'))
      return {title:[doc.title],desc:content('meta[name="description"]'),canonical:content('link[rel="canonical"]'),
       og:content('meta[property="og:title"]'),twitter:content('meta[name="twitter:title"],meta[property="twitter:title"]'),
       robots:content('meta[name="robots"]'),pic:content('meta[property="og:image"]').length}
    }
    return {original:inspect(new DOMParser().parseFromString(source,'text/html')),rendered:inspect(document)}
  },code)
  entry.meta=meta
  assert.deepEqual(meta.rendered,meta.original,'Search fields changed when rendered')
  const m=meta.rendered
  assert.deepEqual(m.canonical,[url]);assert.equal(m.desc.length,1)
  assert(m.title[0]&&m.desc[0]&&m.pic&&!m.robots.some(s=>/noindex/i.test(s)))
  assert.deepEqual(m.og,m.title);assert.deepEqual(m.twitter,m.title)
  const measure=async phase=>{
    const metric=await p.evaluate(inspect);entry[phase]=metric
    const [left,right]=metric.data
    assert.equal(left.href,site+'/services')
    assert.equal(right.href,url);assert.equal(right.anchor,'SCROLL_TO_BOTTOM')
    assert.deepEqual([left.label,right.label],['< Back to Services','Take the Next Step >'])
    if(process.argv.includes('--visual'))await p.screenshot({path:'link-fit-'+path.basename(output||'visual','.ndjson')+'-'+slug+'-'+width+'-'+phase+'.jpg',quality:88})
    if(!baseline){
      assert(metric.ordered&&metric.overflow<=1&&left.fits&&right.fits,'Link bounds '+phase)
      for(const a of [back,next]){
        await a.focus();assert(await a.evaluate(e=>document.activeElement===e))
        await a.click({trial:true,timeout:5500})
      }
    }
  }
  await measure('normal')
  await p.evaluate(()=>{
    for(const span of document.querySelectorAll('main :is(#comp-lhqmsd5v,#comp-leklbrrc) a .wixui-button__label')){
     for(const [k,v]of [['letter-spacing','.12em'],['word-spacing','.16em'],['line-height','1.5']])span.style.setProperty(k,v,'important')
    }
  })
  await p.waitForTimeout(350)
  await measure('spaced')
  if(process.argv.includes('--navigate')){
    // Exercise only the original, same-page footer anchor.
    await next.focus()
    const start=await p.evaluate(()=>scrollY)
    if(phone)await next.tap();else await next.press('Enter')
    await p.waitForTimeout(1700)
    entry.navigation=await p.evaluate(y=>{
      const links=[...document.querySelectorAll('[data-salus-footer]')].flatMap(n=>[...n.shadowRoot.querySelectorAll('a[href]')]).filter(n=>n.checkVisibility()&&n.getBoundingClientRect().bottom>0&&n.getBoundingClientRect().top<innerHeight)
      return {moved:scrollY>y+5,contact:links.some(n=>n.pathname==='/contact'||/^tel:|^mailto:/.test(n.href)),remaining:Math.round(document.documentElement.scrollHeight-innerHeight-scrollY)}
    },start)
    assert.equal(p.url(),url)
    assert(entry.navigation.contact,'No contact route after action')
  }
  entry.ok=true
 }catch(e){entry.ok=false;entry.error=e.message.split('\n')[0].slice(0,122)}
 finally{
  if(output)fs.appendFileSync(output,JSON.stringify(entry)+'\n')
  console.log(spec,entry.ok?'PASS':entry.error,entry.spaced?.data.map(x=>x.lines).join(',')||'')
  await p.close()
 }
 return entry
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||undefined,args:['--mute-audio']})
 try{
  for(let i=0;i<targets.length;i+=2){
   const r=await Promise.all(targets.slice(i,i+2).map(c=>visit(b,c)))
   if(r.some(x=>!x.ok))process.exitCode=1
   if(r.some(x=>[429,503].includes(x.status)))break
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e.name,e.message.slice(0,125));process.exitCode=1})
