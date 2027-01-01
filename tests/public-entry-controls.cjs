// Read-only browser check of the actual sign-in and Protection Advisor templates.
// Requirements: repository Python packages, Node.js and Playwright with Chromium.
// Set SALUS_TEST_CHROME and SALUS_TEST_PYTHON to use a specific installed browser or Python.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const { execFileSync } = require('node:child_process')
const { chromium } = require('playwright')
const root = path.resolve(__dirname, '..')
const origin = 'https://example.invalid'
const mode = {auth_mode:'oidc', version:'3', customer_signin_available:true, level1a_draft_available:false, level1a_purchase_available:false, restore_enabled:false}
const script = String.raw`
import ast, types, json
from pathlib import Path
import public_protection_advisor as a
tree=ast.parse(Path("salcapa_runtime.py").read_text(encoding="utf8"))
index=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="_preparedness_index")
scope={"Path":Path,"core":types.SimpleNamespace(BASE_DIR=Path.cwd())}
exec(compile(ast.Module(body=[index],type_ignores=[]),"index","exec"),scope)
print(json.dumps({"dashboard":scope["_preparedness_index"](),"advisor":a._page(False),
    "catalog":a._service_catalog_page(),"verify":a._verification_page(),"shell":a._page(True)}))
`
const generated = JSON.parse(execFileSync(process.env.SALUS_TEST_PYTHON || 'python',['-B','-c',script],
  {cwd:root, encoding:'utf8',env:{...process.env,SALUS_ENV:'development',SALUS_DB_BACKEND:'sqlite',SALUS_DB_PATH:':memory:'}}))
const local = {
 guide:'<!doctype html><html lang="en"><title>Help</title><link rel="stylesheet" href="/static/guidance.css"><div class="topbar"></div><nav id="nav"></nav><h1 id="page-title">Overview</h1><main class="main"><div id="content"></div></main><script src="/static/guidance.js"></script></html>',
 frame:'<!doctype html><html lang="en"><title>Inline review</title><iframe src="/advisor" title="Review" style="width:100%;height:800px;border:none"></iframe></html>'
}
const pages={...generated,...local}
const config=process.env.SALUS_ENTRY_OUTPUT
const axe=process.env.SALUS_AXE_LOCAL
const variants=process.env.SALUS_ENTRY_EXTENDED ?
  [[320,'none'],[390,'none'],[768,'none'],[1366,'none'],[1920,'none'],[390,'active'],[1366,'active']] :
  [[320,'none'],[390,'none'],[1366,'none'],[390,'active']]
async function audit(page,id,row){
  const visible=await page.evaluate(()=>{
    const list=s=>[...document.querySelectorAll(s)].filter(e=>e.getClientRects().length&&!e.closest('[inert],[hidden]')&&getComputedStyle(e).visibility!=='hidden')
    const links=list('a[href]')
    const buttons=list('a[href],button,[role=button]')
    return {h1:list('h1').length,main:list('main').length,over:document.documentElement.scrollWidth-innerWidth,
      underline:links.filter(e=>getComputedStyle(e).textDecorationLine.includes('underline')).length,
      old:buttons.filter(e=>/^(<\s|\S.*\s>$)/.test(e.innerText.trim())).length,
      overflow:buttons.filter(e=>e.clientWidth>12&&e.scrollWidth>e.clientWidth+3).length,
      active:buttons.filter(e=>!e.matches(':disabled')).length}
  })
  row.visible=visible
  if(config&&row.color==='none'&&[320,390,1366].includes(row.width))await page.screenshot({path:path.join(config,id+'-'+row.width+'.jpg'),quality:84,fullPage:true})
  if(axe&&row.color==='none'){
    await page.addScriptTag({path:axe})
    row.issues=await page.evaluate(async()=> {
      const a=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']},iframes:false,resultTypes:['violations']})
      return a.violations.map(v=>[v.id,v.nodes.length,String(v.nodes[0].target).slice(0,96),v.nodes[0].failureSummary?.slice(0,140)])
    })
    assert.deepEqual(row.issues,[])
  }
  assert.equal(visible.main,1)
  assert.equal(visible.h1,1)
  for(const name of ['over','underline','old','overflow'])assert.equal(visible[name],0,id+' '+name)
}
;(async()=>{
  const browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME || undefined, args:['--mute-audio']})
  const all=[]
  try{for(const [width,color] of variants){
    const viewport={width,height:860}
    const ctx=await browser.newContext({viewport,screen:viewport,serviceWorkers:'block',acceptDownloads:false,forcedColors:color,reducedMotion:'reduce',deviceScaleFactor:1})
    const errors=[]
    let sessionMode=mode
    await ctx.route('**/*',async route=>{
      const req=route.request(),url=new URL(req.url()),p=url.pathname
      if(url.origin===origin&&p==='/public/protection-advisor/performance'&&req.method()==='POST'){
        const keys=Object.keys(JSON.parse(req.postData())).sort().join(',')
        if(keys!=='duration_ms,navigation_type')errors.push('unexpected timing data')
        return route.fulfill({status:204})
      }
      if(url.origin!==origin||req.method()!=='GET'){errors.push('unexpected request '+req.method());return route.abort()}
      const k=p.slice(1)
      if(Object.hasOwn(pages,k))return route.fulfill({contentType:'text/html; charset=utf-8',body:pages[k]})
      if(p==='/api/system/mode')return route.fulfill({json:sessionMode})
      if(p==='/api/auth/session')return route.fulfill({status:401,json:{detail:'Sign in'}})
      if(p.startsWith('/static/')&&/^\/static\/[a-zA-Z0-9_./-]+$/.test(p)&&!p.includes('..')){
        const f=path.join(root,k)
        if(fs.existsSync(f)&&fs.statSync(f).isFile())return route.fulfill({path:f})
      }
      if(p!=='/favicon.ico')errors.push('unmatched local file '+p)
      return route.fulfill({status:404,body:''})
    })
    for(const id of ['dashboard','advisor','catalog','verify','shell','frame','guide','password']){
      const page=await ctx.newPage()
      const rec={width,id,color}
      const offset=errors.length
      page.on('pageerror',err=>errors.push(err.message.slice(0,100)))
      page.setDefaultTimeout(4800)
      try{
        sessionMode=id==='password'?{...mode,auth_mode:'session'}:mode
        await page.goto(origin+'/'+(id==='password'?'dashboard':id),{waitUntil:'load'})
        if(['password','dashboard'].includes(id)){
          await page.locator('.signin-panel').waitFor()
          assert.equal(await page.locator('#customer-oidc-login').count(),0)
          assert.equal(await page.locator('.signin-return').getAttribute('href'),'https://www.salus.solutions/')
          assert.equal(await page.locator('#guidance-drawer').getAttribute('inert'),'')
          await page.locator('#guidance-close').evaluate(e=>e.focus())
          assert.equal(await page.locator('#guidance-close:focus').count(),0)
          if(id==='dashboard'){
            assert.equal(await page.locator('#oidc-login').getAttribute('href'),'https://salcapa.salus.solutions/api/auth/oidc/start')
            await page.keyboard.press('Tab')
            assert.equal(await page.locator('#oidc-login:focus-visible').count(),1)
          }else{
            assert.equal(await page.locator('input[autocomplete=current-password]').count(),1)
          }
        }
        if(!['frame','guide'].includes(id))await audit(page,id,rec)
        if(['shell','catalog','verify'].includes(id)){
          const menu=page.getByText('Menu',{exact:true})
          const nav=page.locator('nav.salus-nav')
          assert.equal(await nav.isVisible(),false)
          await menu.focus()
          await page.keyboard.press('Enter')
          assert.equal(await nav.isVisible(),true)
          assert.equal(await nav.locator('a[href]').count(),14)
          assert.equal(await nav.getByText('Services',{exact:true}).getAttribute('href'),'https://www.salus.solutions/services')
          assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
          await page.keyboard.press('Tab')
          assert.equal(await page.locator('nav.salus-nav a:focus').innerText(),'Home')
          await page.keyboard.press('Shift+Tab')
          await page.keyboard.press('Space')
          assert.equal(await nav.isVisible(),false)
          if(id==='catalog'){
            const accessible=await page.locator('.service a').evaluateAll(a=>a.map(e=>e.getAttribute('aria-label')))
            assert.equal(new Set(accessible).size,11)
          }
        }
        if(id==='advisor'){
          assert.ok(await page.locator('.review-site-nav').isVisible())
          assert.equal(await page.locator('.review-site-nav a[rel="noopener noreferrer"]').count(),2)
          assert.equal(await page.locator('#primary:checked,#secondary:checked').count(),0)
          await page.locator('.review-intro summary').click()
          assert.match(await page.locator('.review-intro details').innerText(),/on Wix costs \$1,495/)
          assert.doesNotMatch(await page.locator('.review-intro').innerText(),/\$1,500/)
          await page.locator('#start>button').click()
          assert.equal(await page.locator('#orgType:focus').count(),1)
          assert.match(await page.locator('#startError').innerText(),/organization type/)
          await page.locator('#orgType').selectOption({index:1})
          await page.locator('#start>button').click()
          assert.equal(await page.locator('#primary:focus').count(),1)
          assert.match(await page.locator('#startError').innerText(),/consent/)
          assert.equal(await page.locator('#secondary:checked').count(),0)
          await page.locator('a[href="#accountAccess"]').click()
          assert.ok(await page.locator('#accountAccess').isVisible())
          assert.equal(await page.locator('#loginAccountPanel h3:focus').count(),1)
          assert.equal(await page.locator('#primary:checked,#secondary:checked').count(),0)
          assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
        }
        if(id==='frame'){
          const f=page.frameLocator('iframe')
          await f.locator('#start').waitFor()
          assert.equal(await f.locator('.review-site-nav').isVisible(),false)
        }
        if(id==='guide'){
          const t=page.locator('#guidance-trigger'),d=page.locator('#guidance-drawer'),x=page.locator('#guidance-close')
          await t.focus()
          await page.keyboard.press('Enter')
          assert.equal(await d.getAttribute('inert'),null)
          assert.equal(await x.evaluate(e=>e===document.activeElement),true)
          for(const key of ['Shift+Tab','Tab']){await page.keyboard.press(key);assert.ok(await d.evaluate(e=>e.contains(document.activeElement)))}
          await page.keyboard.press('Escape')
          assert.equal(await d.getAttribute('inert'),'')
          assert.ok(await t.evaluate(e=>e===document.activeElement))
        }
        assert.deepEqual(errors.slice(offset),[])
        rec.ok=true
      }catch(e){rec.error=e.message.slice(0,140);rec.exceptions=errors.slice(offset,offset+3);console.log(JSON.stringify(rec))}
      finally{all.push(rec);await page.close()}
    }
    await ctx.close()
  }}finally{await browser.close()}
  console.log('Visitor entry checks',all.filter(x=>x.ok).length,'of',all.length)
  if(config)fs.writeFileSync(path.join(config,'verification.json'),JSON.stringify(all,null,2))
  if(all.some(x=>!x.ok))process.exitCode=1
})().catch(err=>{console.error(err);process.exitCode=1})
