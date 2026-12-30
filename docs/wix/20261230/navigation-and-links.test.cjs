'use strict'
const {assert,fs,path,chromium,devices,site,read,sha,preview,baseline,flag,output,cases,pairs,prepare}=require('./wix-navigation-browser.cjs')
function checkVisual(){
 const roots=[document], hosts=[],under=[],borders=[]
 const shown=n=>n.checkVisibility({contentVisibilityAuto:true,opacityProperty:true,visibilityProperty:true})&&n.getClientRects().length>0&&n.getBoundingClientRect().height>3
 let links=0,within=0,labels=0,textClipped=0,controls=0
 for(const r of roots){
   for(const e of r.querySelectorAll('*'))if(e.shadowRoot){
     roots.push(e.shadowRoot)
     hosts.push(e.id||e.tagName)
   }
   for(const a of r.querySelectorAll('a,[role="link"],summary,button,[role="button"]')){
     if(!shown(a))continue
     const txt=(a.innerText||a.textContent||'').trim().replace(/\s+/g,' ')
     if(!txt)continue
     if(a.matches('a,[role="link"]'))links++;else controls++
     const s=getComputedStyle(a)
     const family=[a,...a.querySelectorAll('span,u,strong,b,em,i,p,h1,h2,h3,h4,small')].filter(n=>n.textContent.trim()&&n.getClientRects().length>0)
     const marks=family.some(n=>getComputedStyle(n).textDecorationLine.includes('underline'))
     const issuer=r.host?.id||r.host?.tagName||'site'
     if(marks)under.push([issuer,a.tagName,a.className?.toString()?.slice(0,32),txt.slice(0,35)])
     if(a.matches('a,[role="link"]')&&s.borderBottomStyle==='solid'&&s.borderBottomColor!=='rgba(0, 0, 0, 0)'&&parseFloat(s.borderBottomWidth)>0&&s.borderTopStyle!=='solid')borders.push([issuer,txt.slice(0,32),s.borderBottomWidth])
     if(a.closest('p,li,td,dd,blockquote')&&a.getAttribute('role')!=='button'){
      within++
      if(parseFloat(s.fontWeight)>=600)labels++
     }
     if(a.offsetWidth>2&&a.scrollWidth>a.clientWidth+2&&a.clientWidth&&/clip|hidden/.test(s.overflowX))textClipped++
   }
 }
 const rt=document.querySelector('#ss31,#salus-public-site')?.shadowRoot
 return {history:window.salusCheckFinder,select:rt?.querySelectorAll('.finder select').length||0,
    returns:[...rt?.querySelectorAll('.finder a')||[]].filter(shown).map(e=>e.pathname),
    service:rt?.querySelector('.topnav a[href="/services"]')?.pathname,menu:!!rt?.querySelector('button.more'),
    siteTools:[...rt?.querySelectorAll('.tools a,.tools button')||[]].map(e=>e.innerText).filter(Boolean),
    hosts,links,controls,within,labels,under:under.slice(0,6),borders:borders.slice(0,6),textClipped,
    w:innerWidth,overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth}
}
async function one(b,spec){
 const [pathname,w]=spec.split('@'),width=Number(w)
 assert(/^\/[a-z0-9./'-]*$/.test(pathname)&&!pathname.includes('..')&&[320,390,430,683,768,1024,1366,1600].includes(width))
 const url=site+pathname,phone=width<500,viewport={width,height:890}
 const p=await b.newPage({...(phone?devices['iPhone 13']:{}),viewport,screen:viewport,serviceWorkers:'block',reducedMotion:'reduce',deviceScaleFactor:1})
 p.setDefaultTimeout(12000)
 const j={at:new Date().toISOString(),pathname,width,baseline,preview,hash:pairs.map(pair=>sha(pair[baseline?0:1]))}
 try{
   const {status,exact,text}=await prepare(p,url)
   j.status=status;j.exact=exact
   assert.equal(status,200);assert.equal(decodeURI(p.url()),decodeURI(url));assert(exact,'Different Wix revision')
   await p.waitForLoadState('load',{timeout:24000})
   await p.locator('#ss31 .more:visible,#salus-public-site .more:visible').first().waitFor()
   await p.evaluate(()=>document.fonts.ready.then(()=>true))
   await p.waitForTimeout(2400)
   j.screen=await p.evaluate(checkVisual)
   if(flag('visual'))await p.screenshot({path:'nav-'+path.basename(output||'visual','.ndjson')+'-'+pathname.replace(/\//g,'-')+'-'+width+'.jpg',quality:85})
   j.search=await p.evaluate(t=>{
     const meta=doc=>{
       const get=s=>Array.from(doc.querySelectorAll(s),x=>x.content||x.getAttribute('href'))
       return {title:doc.title,description:get('meta[name="description"]'),canonical:get('link[rel="canonical"]'),og:get('meta[property="og:title"]'),robots:get('meta[name="robots"]')}
     }
     const source=meta(new DOMParser().parseFromString(t,'text/html')),view=meta(document)
     return {original:source.title,canonical:source.canonical,description:source.description[0]?.length,og:source.og.length,robots:source.robots,equal:JSON.stringify(source)===JSON.stringify(view)}
   },text)
   if(!phone){
    j.interactions=[]
    // A native checkout page or modal can cover the Salus navigation.
    // Check the topmost controls without clicking them or dismissing any dialog.
    const layer=await p.evaluate(()=>{
      const rt=document.querySelector('#ss31,#salus-public-site')?.shadowRoot
      const btn=rt?.querySelector('button.more')
      if(!btn)return ''
      const r=btn.getBoundingClientRect()
      const front=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)
      if(front===rt.host||front===btn)return ''
      if(front?.closest('[data-hook="CheckoutAppDataHook.root"]'))return 'checkout'
      if(document.querySelector('[role="dialog"]:not([hidden])'))return 'dialog'
      return ''
    })
    j.layer=layer
    const native=layer==='checkout'?'[data-hook="HeaderDataHooks.ContinueShoppingButton"]':'[role="dialog"] a'
    const selectors=layer?[native]:
    ['#ssRoute summary','.topnav a[href="/services"]','.tools a[href="/cart-page"]','.finder a','a[data-hire]','.sf a[href="/contact"]','.sf a[href^="tel:"]']
    for(const selector of selectors){
     const el=p.locator(selector+':visible').first()
     if(!await el.count())continue
     if(!layer)await el.focus()
     const focused=layer?null:await el.evaluate(n=>n.getRootNode().activeElement===n&&getComputedStyle(n).outlineStyle!=='none')
     await el.hover({timeout:3200})
     const u=await el.evaluate(n=>[n,...n.querySelectorAll('span,em,u,strong,b')].some(e=>getComputedStyle(e).textDecorationLine.includes('underline')))
     j.interactions.push([selector,focused,u])
    }
   }
   if(!baseline){
    assert.equal(j.screen.history.length,0,'Old menu appeared at startup')
    assert.equal(j.screen.select,0)
    assert.equal(j.screen.under.length,0,'Underlined links or controls')
    assert(!j.interactions?.some(x=>x[2]),'Underlined on hover')
    assert(j.screen.links>0&&j.screen.overflow<=1)
    assert(!j.screen.returns.includes(pathname),'Return link targets this page')
    if(pathname.startsWith('/services/'))assert(j.screen.returns.includes('/services'))
   }
   if(flag('exercise')){
     const activate=async loc=>{
       assert(await loc.isVisible())
       if(phone)await loc.tap()
       else{await loc.focus();await loc.press('Enter')}
     }
     const menu=p.locator('button[aria-controls="allnav"]:visible').first()
     await activate(menu)
     const input=p.locator('#allnav input:visible').first()
     await input.waitFor()
     j.open=await p.evaluate(checkVisual)
     assert.equal(j.open.under.length,0,'Underlined menu items')
     assert.equal(await menu.getAttribute('aria-expanded'),'true')
     const searchTarget=p.locator('#allnav a[href$="/services"]:visible').first()
     assert.equal(await searchTarget.evaluate(x=>x.href),site+'/services')
     await p.keyboard.press('Escape')
     await input.waitFor({state:'hidden'})
     assert.equal(await menu.getAttribute('aria-expanded'),'false')
     j.focusReturn=await menu.evaluate(x=>x.getRootNode().activeElement===x)
     assert(j.focusReturn)
     let target
     if(pathname.startsWith('/services/'))target='/services'
     if(pathname==='/hospitality-events')target='/industries'
     if(pathname.startsWith('/salops-'))target='/salops'
     if(pathname==='/services'){
       const all=p.locator('.ssPick>summary:visible').filter({hasText:/Browse all .* services by name/}).first()
       if(!await all.evaluate(x=>x.closest('details').open))await activate(all)
       const links=await p.locator('.ssPick nav a[href^="/services/"]:visible').evaluateAll(ns=>ns.map(a=>[a.pathname,getComputedStyle(a).textDecorationLine]))
       assert.equal(new Set(links.map(x=>x[0])).size,25)
       assert(!links.some(x=>x[1].includes('underline')))
       j.directory=links.length
       target='/services/investigations'
     }
     if(target){
       const where=p.locator((pathname==='/services'?'.ssPick nav':'.finder')+' a[href="'+target+'"]:visible').first()
       assert.equal(await where.evaluate(x=>x.href),site+target)
       await activate(where)
       await p.waitForURL(site+target,{waitUntil:'domcontentloaded',timeout:22000})
       await p.locator('#ss31 .more:visible,#salus-public-site .more:visible').first().waitFor()
       j.destination=new URL(p.url()).pathname
       assert.equal(j.destination,target)
     }
   }
   j.ok=true
 }catch(e){j.error=e.message.split('\n')[0].slice(0,100);j.ok=false}
 finally{if(output)fs.appendFileSync(output,JSON.stringify(j)+'\n');console.log(spec,j.ok?'pass':j.error,j.screen?.links,j.screen?.under.length,j.screen?.history.length);await p.close()}
 return j
}
if(!cases.length)cases.push(...['/services','/services/armed-security','/hospitality-events','/salops','/salops-incident-and-crisis-support'].flatMap(s=>[s+'@390',s+'@1366']))
;(async()=>{const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME,args:['--mute-audio']})
 try{for(let i=0;i<cases.length;i+=2){const list=await Promise.all(cases.slice(i,i+2).map(c=>one(b,c)));if(list.some(x=>!x.ok))process.exitCode=1;if(list.some(x=>[429,503].includes(x.status)))break}}
 finally{await b.close()}
})().catch(e=>{console.error(e.name,e.message.slice(0,136));process.exitCode=1})
