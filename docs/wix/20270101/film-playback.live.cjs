// Run from this directory with Playwright installed. New, anonymous contexts only.
// node /path/to/film-playback.live.cjs chromium live current 1366,390
// Set a new run label each time. Output stays in the current directory. Use a clean output directory outside source control.
'use strict'
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const pw=require('playwright')
const [engine,stage,tag,windows='1366,390',places='012345']=process.argv.slice(2)
assert(['chromium','firefox','webkit'].includes(engine) && stage==='live')
assert(/^[a-z0-9-]{1,42}$/.test(tag) && /^[012345]{1,6}$/.test(places) && new Set(places).size===places.length)
const widths=windows.split(',').map(Number)
assert(widths.length<=7 && new Set(widths).size===widths.length && widths.every(v=>Number.isInteger(v)&&v>=320&&v<=2200))
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8').replace(/\r/g,'').trim()
const prev=read('film-players-04.html'),catalog=read('film-catalog-01.html'),player=read('film-players-05.html')
assert([player,catalog].every(v=>Buffer.byteLength(v)<15000))
const titles=['Who Is Salus?','How Prepared Are You, Really?','What Would You Do?','What Happens When You Hire Salus?']
const pages=['/about','/services/executive-protection','/services/investigations','/contact','/','/services']
const expected=JSON.parse(catalog.split('window.salusPublicFilms01 = ')[1].split('\n  window.dispatchEvent')[0])
assert.deepEqual(expected.map(v=>v.path),pages.slice(0,4))
assert.deepEqual(expected.map(v=>v.title),titles)
assert.deepEqual(expected.map(v=>v.cues.length),[42,34,20,37])
const seconds=[136,112,52,125]
const listing=JSON.parse(read('film-search-01.json'))
assert.deepEqual(Object.keys(listing).sort(),pages.slice(0,4).sort())
assert(!JSON.stringify(listing).includes('<'))
const base='https://www.salus.solutions'
const out=path.join(process.cwd(),'index-video-'+stage+'-'+engine+'-'+tag+'.ndjson')
assert(!fs.existsSync(out))
let count=0,fail=0,rate=false
async function check(b,i,w) {
 const row={i,w,engine,stage,tag},url=base+pages[i],small=w<=520
 const viewport={width:w,height:886}
 const context=await b.newContext({...(small?pw.devices['iPhone 13']:{}),viewport,screen:viewport,deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 try{
  const p=await context.newPage()
  row.delivery=[]
  p.on('response',res=>{
    const r=res.request()
    if(r.resourceType()!=='media'&&!/\.mp4/i.test(r.url()))return
    const h=res.headers(),source=new URL(r.url())
    row.delivery.push([source.host,r.headers().range,res.status(),h['content-range'],h['content-length'],h['accept-ranges'],h['content-type']])
  })
  p.on('requestfailed',r=>{if(r.resourceType()==='media'||/\.mp4/i.test(r.url()))row.delivery.push(['cancelled',r.headers().range,r.failure()?.errorText])})
  p.on('download',d=>d.cancel())
  await p.addInitScript(()=>document.addEventListener('submit',e=>{e.stopImmediatePropagation();e.preventDefault()},true))
  p.setDefaultTimeout(13000)
  const response=await p.goto(url,{waitUntil:'domcontentloaded',timeout:49000})
  row.http=response.status()
  if([429,503].includes(row.http)) rate=true
  assert.equal(row.http,200)
  const raw=(await response.text()).replace(/\r/g,'')
  row.code=[prev,catalog,player].map(t=>raw.split(t).length-1)
  assert.deepEqual(row.code,[0,1,1])
  const host=p.locator('[data-salus-cinema01]')
  await p.locator('.head button.more:visible').first().waitFor()
  const videoFacts=()=>p.evaluate(()=>{
    const result=[]
    function scan(o){
      if(o&&typeof o==='object'){
        if(o['@type']==='VideoObject')result.push(o)
        Object.values(o).forEach(scan)
      }
    }
    for(const s of document.querySelectorAll('script[type="application/ld+json"]')){
      try{scan(JSON.parse(s.textContent))}catch{if(s.textContent.includes('VideoObject'))throw Error('Malformed film description')}
    }
    return result
  })
  if(i>=4){
    await p.waitForTimeout(4200)
    assert.equal(await host.count(),0,'unrelated route')
    assert.deepEqual(await videoFacts(),[])
    row.absent=true
  }else{
    const film=expected[i]
    await p.evaluate(()=>scrollBy(0,document.querySelector('#ss31,#salus-public-site')?.offsetHeight||450))
    await host.first().waitFor({state:'visible',timeout:26000})
    await p.waitForTimeout(2700)
    await host.first().waitFor({state:'visible',timeout:12000})
    assert.equal(await host.count(),1)
    assert.equal(await host.getAttribute('data-salus-cinema01'),film.path)
    const times=["02:09:06","09:35:48","09:36:54","09:37:57"]
    const ids=["onWZPwur-1w","JhDIhz4O3Ao","0gVzo9uie9g","0h_W3gcvS9Y"]
    const data=[{
      '@context':'https://schema.org','@type':'VideoObject',
      name:titles[i],description:film.copy,contentUrl:film.video,thumbnailUrl:film.poster,
      uploadDate:(i===0?'2027-01-02T':'2027-01-01T')+times[i]+'Z',duration:'PT'+seconds[i]+'S',inLanguage:'en',
      publisher:{'@type':'Organization',name:'Salus Solutions LLC'},sameAs:'https://www.youtube.com/watch?v='+ids[i]
    }]
    assert.deepEqual(listing[pages[i]],data[0])
    assert.deepEqual(await videoFacts(),data)
    row.search=true
    const find=s=>host.locator(s)
    const movie=find('video'),play=find('button.first'),cc=find('.controls button')
    assert.equal(await find('h2').textContent(),titles[i])
    assert.equal(await find('.info p').textContent(),film.copy)
    assert.equal(await find('.label bdi').textContent(),film.clock)
    assert.equal(await movie.getAttribute('src'),film.video)
    assert.equal(await find('.first img').getAttribute('src'),film.poster)
    await play.scrollIntoViewIfNeeded()
    await p.waitForFunction(()=>{
      const root=document.querySelector('#ss31,#salus-public-site')?.shadowRoot
      const s='[data-salus-cinema01]'
      const e=document.querySelector(s)||root?.querySelector(s)
      return e?.shadowRoot?.querySelector('.first img')?.naturalWidth>0
    })
    row.layout=await host.evaluate(el=>{
      const q=s=>el.shadowRoot.querySelector(s)
      const rect=e=>e?.getBoundingClientRect()
      const v=q('video'),b=rect(el),poster=rect(q('.first img')),btn=rect(q('.first')),style=getComputedStyle(el)
      const form=rect(document.querySelector('#comp-lf15xkyv1'))
      const earlier=document.querySelector('#comp-mtj588i51')
      const content=rect(document.querySelector('#comp-mtuj4j8g'))
      const foot=rect(document.querySelector('#SITE_FOOTER > [data-salus-footer]'))
      const box=rect(document.querySelector('#PAGES_CONTAINER'))
      const targets=[...el.shadowRoot.querySelectorAll('button,summary,a')]
      return {
        paused:v.paused&&!v.autoplay&&v.controls&&v.hasAttribute("playsinline"),
        full:getComputedStyle(v).objectFit==='contain',fit:b.left>=-1&&b.right<=innerWidth+1&&b.height>220&&b.width>=260,
        over:document.documentElement.scrollWidth-innerWidth,
        art:poster.width>235&&poster.left>=btn.left-1&&poster.right<=btn.right+1&&poster.top>=btn.top-1&&poster.bottom<=btn.bottom+1,
        labels:targets.every(t=>rect(t).height>=42&&t.scrollWidth<=t.clientWidth+3&&rect(t).right<=b.right+2&&rect(t).left>=b.left-2),
        bg:style.backgroundColor,align:getComputedStyle(q('.info p')).textAlign,
        priorOff:earlier?.offsetHeight===0&&earlier?.querySelector('video')?.paused,
        company:!!content&&content.top>=b.bottom-2,
        afterForm:!!form?.height&&form.bottom<=b.top&&!!foot?.height&&foot.top>=b.bottom-1,
        service:!!box?.height&&box.top>=b.bottom-1
      }
    })
    const a=row.layout
    assert(a.paused&&a.full&&a.fit&&a.over<=1&&a.art&&a.labels,'paused full-frame poster, targets or page overflow')
    assert.equal(a.align,'left')
    assert.equal(a.bg,i===0?'rgb(255, 255, 255)':'rgb(242, 246, 248)')
    assert(i===0?(a.priorOff&&a.company):i===3?a.afterForm:a.service,'placement')
    assert.equal(await cc.getAttribute('aria-pressed'),'true')
    await cc.click()
    assert.equal(await cc.getAttribute('aria-pressed'),'false')
    await cc.press('Enter')
    assert.equal(await cc.getAttribute('aria-pressed'),'true')
    const sum=find('summary')
    await sum.click()
    const plain=t=>t.replace(/\s+/g,' ').trim()
    assert.equal(plain((await find('details p').allTextContents()).join(' ')),plain(film.cues.map(t=>t[2]).join(' ')))
    assert(await find('details p').last().isVisible())
    await sum.press('Enter')
    assert.equal(await find('details p').last().isVisible(),false)
    row.transcript=true
    const cues=await movie.evaluate(v=>{
      const t=v.textTracks[0]
      return [t.kind,t.language,t.mode,...Array.from(t.cues,c=>[Math.round(c.startTime*1000),Math.round(c.endTime*1000),c.text])]
    })
    assert.deepEqual(cues.slice(0,3),['captions','en','showing'])
    assert.deepEqual(cues.slice(3),film.cues)
    row.cues=cues.length-3
    const contact=find('a[rel=help]')
    assert.equal(await contact.textContent(),film.contact)
    assert.equal(await contact.getAttribute('href'),i===3?'/contact#comp-lf15xkyv1':'/contact')
    assert.equal(await find('.caption a').first().getAttribute('href'),base+'/')
    assert.equal(await find('.caption a').last().getAttribute('href'),'tel:+18884966668')
    assert.equal(await find('.caption a').last().textContent(),'+1-888-496-6668')
    await movie.evaluate(v=>{
      v.muted=true
      const t=v.textTracks[0], seen=new Set(), events=[]
      v.watched={seen,events,started:performance.now()}
      const mark=()=>{for (const c of t.activeCues||[])seen.add(c.startTime)}
      t.addEventListener("cuechange",mark)
      v.addEventListener("timeupdate",mark)
      for(const what of ['seeking','error','pause','waiting','stalled','playing','ended'])v.addEventListener(what,()=>events.push([what,Math.round(1000*v.currentTime)]))
    })
    await play.scrollIntoViewIfNeeded()
    if(w<=520)await play.tap()
    else {await play.focus();await play.press('Enter')}
    await movie.waitFor({state:'visible'})
    await movie.evaluate(async v=>{
      const end=performance.now()+18000
      while(v.currentTime<0.76&&!v.error&&performance.now()<end)await new Promise(resolve=>setTimeout(resolve,100))
    })
    row.media=await movie.evaluate(v=>({
      width:v.videoWidth,height:v.videoHeight,client:[v.clientWidth,v.clientHeight],duration:v.duration,at:v.currentTime,error:v.error?.code||0,
      cue:v.textTracks[0]?.activeCues?.length||0,controls:v.controls,ratio:v.clientWidth/v.clientHeight
    }))
    const m=row.media
    assert(!m.error&&m.controls&&m.at>=0.7&&m.cue>0&&Math.abs(m.duration-seconds[i])<0.6,'playback and captions')
    const sourceSize=i===2?[720,1280]:[1280,720]
    const ratio=sourceSize[0]/sourceSize[1]
    // Some builds of WebKit report the size of the rendered picture.
    // In both cases its proportions must match the source and the player.
    const output=engine==='webkit'&&m.width===m.client[0]&&m.height===m.client[1]
    if(!output)assert.deepEqual([m.width,m.height],sourceSize)
    assert(Math.abs(m.width/m.height-ratio)<.02&&Math.abs(m.ratio-ratio)<.02,'framing')
    row.watch=await movie.evaluate(async v=>{
      const {seen,events,started}=v.watched
      const t=v.textTracks[0]
      while(!v.ended&&!v.error&&performance.now()-started<(v.duration+48)*1000)await new Promise(resolve=>setTimeout(resolve,95))
      return {seconds:(performance.now()-started)/1000,rate:v.playbackRate,at:v.currentTime,done:v.ended,error:v.error?.code||0,
        shown:seen.size,missing:Array.from(t.cues).map((item,k)=>seen.has(item.startTime)?null:k+1).filter(Boolean),
        captions:t.mode,events}
    })
    const full=row.watch
    assert.equal(full.rate,1);assert.equal(full.error,0)
    assert(full.done&&full.at>=m.duration-0.1&&full.seconds>=m.duration-1,'natural end')
    assert(!full.events.some(x=>['error','seeking'].includes(x[0])))
    assert.deepEqual(full.missing,[]);assert.equal(full.shown,row.cues)
    assert.equal(full.captions,'showing')
    row.ending=true
    assert.deepEqual(await videoFacts(),data)
    if(i===0||i===2){
      const link=p.locator('a[href="/"],a[href="https://www.salus.solutions/"]').filter({visible:true}).first()
      await Promise.all([p.waitForURL(base+'/',{waitUntil:'domcontentloaded',timeout:31000}),link.click()])
      await p.locator('.head button.more:visible').first().waitFor()
      await p.waitForTimeout(1500)
      assert.equal(await host.count(),0)
      assert.deepEqual(await videoFacts(),[])
      await p.goBack({waitUntil:'domcontentloaded',timeout:31000})
      await p.waitForURL(url)
      await p.locator('.head button.more:visible').first().waitFor()
      await p.evaluate(()=>scrollBy(0,document.querySelector('#ss31,#salus-public-site')?.offsetHeight||450))
      await host.first().waitFor({state:'visible',timeout:25000})
      await p.waitForTimeout(1500)
      assert.equal(await host.count(),1)
      assert.deepEqual(await videoFacts(),data)
      row.remount=true
    }
    if(i===3){
      await contact.click()
      assert(await p.evaluate(()=>document.activeElement?.matches('#comp-lf15xkyv1 input:not([type=hidden])')))
      row.form=true
    }else if(i===1){
      await Promise.all([p.waitForURL(base+'/contact',{waitUntil:'domcontentloaded',timeout:29000}),contact.click()])
      const form=p.locator('#comp-lf15xkyv1')
      await form.waitFor({state:'visible',timeout:24000})
      row.form=await form.locator('input:visible').count()>=4
      assert(row.form)
    }
  }
  row.pass=true
 }catch(error){
  row.failure=String(error.message).split('\n')[0].slice(0,135)
  row.line=String(error.stack).split('\n').find(l=>l.includes('film-playback.live.cjs:'))?.split('.cjs:').at(-1)
  fail++
 }finally{
  count++
  await context.close()
  row.when=new Date().toISOString()
  fs.appendFileSync(out,JSON.stringify(row)+'\n')
  console.log(engine,i,w,row.pass?'ok':[row.failure,row.line].join(' '))
 }
}
;(async()=>{
 const browser=await pw[engine].launch(engine==='chromium'&&process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']}:{})
 try{
  for(const i of [...places].map(Number))for(const w of widths){
    if(rate)throw Error('Stop after site limit')
    await check(browser,i,w)
  }
 }finally{await browser.close()}
 assert.equal(count,places.length*widths.length)
 assert.equal(fail,0)
})().catch(e=>{console.log(e.message.slice(0,120));process.exitCode=1})
