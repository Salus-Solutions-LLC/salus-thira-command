// Browser verification only. Do not type in or submit the contact form.
const { chromium, devices } = require('playwright')
const fs = require('node:fs')
const assert = require('node:assert/strict')
const path = require('node:path')
const preview = process.argv.includes('--preview')
const source = n => fs.readFileSync(path.join(__dirname, 'contact-layout-r'+n+'.html'), 'utf8').replace(/\r/g,'').trim()
const checks = []
function light(color){
  const nums = color.match(/[0-9.]+/g).map(Number)
  assert.ok(nums.length===3 || nums[3]===1)
  return nums.slice(0,3).reduce((a,v,i)=>{
    const c=v/255
    return a+[0.2126,0.7152,0.0722][i]*(c<=0.04045 ? c/12.92 : ((c+0.055)/1.055)**2.4)
  },0)
}
function contrast(x,y){
  const a=light(x), b=light(y)
  return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)
}
async function review(browser,width){
  const context = width<550 ? devices['iPhone 13'] : {}
  const size = {width,height:940}
  const p=await browser.newPage({...context,viewport:size,screen:size,deviceScaleFactor:1,serviceWorkers:'block'})
  try {
    const r=await p.goto('https://www.salus.solutions/contact',{waitUntil:'domcontentloaded',timeout:35000})
    assert.equal(r.status(),200)
    const raw=(await r.text()).replace(/\r/g,'')
    assert.equal(raw.split(source(preview?5:6)).length,2,'Published source version')
    const form=p.locator('form#comp-lf15xkyv1')
    const inp=form.locator('input[type="email"],input[type="text"],textarea')
    await inp.last().waitFor({state:'visible'})
    await p.waitForTimeout(3100)
    if(preview) {
      const old=source(5).slice(0,-8)
      assert.ok(source(6).startsWith(old))
      await p.addStyleTag({content:source(6).slice(old.length,-8)})
    }
    await p.waitForTimeout(400)
    const layout=await p.evaluate(()=>{
      const rect=s=>document.querySelector(s).getBoundingClientRect()
      const bits=['#comp-mtj80md1','#comp-it00pe5y','#comp-it00ssvs','#comp-it00ssvh'].map(rect)
      return {center:bits.every(b=>Math.abs(b.left+b.right-document.documentElement.clientWidth)<=4),overlap:bits.some((b,i)=>i&&b.top<bits[i-1].bottom-1),
        height:rect('#comp-ldnqgb95').height,top:rect('form#comp-lf15xkyv1').top+scrollY,
        title:document.title,desc:document.querySelector('meta[name="description"]').content}
    })
    assert.ok(layout.center&&!layout.overlap&&layout.height<440&&layout.top<1170&&layout.title.includes('Contact')&&layout.desc.includes('888'),JSON.stringify(layout))
    await form.scrollIntoViewIfNeeded()
    await p.waitForTimeout(600)
    const stats=await form.evaluate(f=>{
      const rect=e=>{const {left,right,top,bottom,height,width}=e.getBoundingClientRect();return {left,right,top,bottom,height,width}}
      const items=[...f.querySelectorAll('input[type="email"],input[type="text"],textarea')]
      const title=f.querySelector('#comp-lf15xkyy')
      const button=f.querySelector('button')
      return {
        client:document.documentElement.clientWidth,overflow:document.documentElement.scrollWidth>innerWidth+1,
        title:rect(title),form:rect(f),button:rect(button),canonical:document.querySelector('link[rel="canonical"]')?.href,
        fields:items.map(e=>({rect:rect(e),required:e.required,bg:getComputedStyle(e).backgroundColor,ink:getComputedStyle(e).color,
          prompt:getComputedStyle(e,'::placeholder').color,opacity:getComputedStyle(e,'::placeholder').opacity}))
      }
    })
    assert.equal(stats.canonical,'https://www.salus.solutions/contact')
    assert.ok(!stats.overflow)
    assert.equal(stats.fields.length,3)
    assert.ok(stats.title.bottom+10<=stats.fields[0].rect.top)
    assert.ok(stats.button.height>=44 && Math.abs(stats.button.left+stats.button.right-stats.client)<=2)
    assert.ok(stats.form.bottom>=stats.button.bottom)
    for(const [i,f] of stats.fields.entries()){
      const next=stats.fields[i+1]?.rect||stats.button
      assert.ok(f.required && f.opacity==='1')
      assert.ok(contrast(f.ink,f.bg)>=4.5 && contrast(f.prompt,f.bg)>=4.5)
      assert.ok(f.rect.height>=(i===2?110:44) && f.rect.bottom+7<=next.top,'Control separation')
      assert.ok(Math.abs(f.rect.width-Math.min(640,stats.client-32))<=2,'Width')
      assert.ok(f.rect.left>=15 && f.rect.right<=stats.client-15)
    }
    const button=form.locator('button')
    assert.equal(await button.count(),1)
    assert.equal(await button.isEnabled(),true)
    const buttonRatio=()=>button.evaluate(e=>[getComputedStyle(e).backgroundColor,getComputedStyle(e.querySelector('.wixui-button__label')).color]).then(pair=>contrast(...pair))
    const normal=await buttonRatio()
    assert.ok(normal>=4.5)
    if(process.env.SALUS_CAPTURE==='1')await form.screenshot({path:(preview?'pre':'live')+'-contact1239-'+width+'.png'})
    const ax=await p.context().newCDPSession(p)
    const names=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>n.role?.value==='textbox'&&!n.ignored).map(n=>n.name?.value)
    for(const label of ['Your email','Subject','Your message'])assert.ok(names.includes(label))
    await inp.first().focus()
    for(const type of ['email','text','textarea','submit']){
      if(type!=='email')await p.keyboard.press('Tab')
      await p.waitForTimeout(160)
      assert.ok(await form.evaluate((f,t)=>{
        const el=document.activeElement,box=el.getBoundingClientRect()
        return f.contains(el)&&el.type===t&&el.matches(':focus-visible')&&box.top>=0&&box.bottom<=innerHeight+1&&el.contains(document.elementFromPoint(box.left+box.width/2,box.top+box.height/2))
      },type),'Keyboard focus at '+type)
    }
    await button.hover()
    await p.waitForTimeout(440)
    const hover=await buttonRatio()
    assert.ok(hover>=4.5)
    checks.push({width,client:stats.client,field:stats.fields[0].rect.width,prompt:contrast(stats.fields[0].prompt,stats.fields[0].bg),normal,hover})
  }finally{await p.close()}
}
;(async()=>{
  const b=await chromium.launch(process.env.SALUS_TEST_CHROME?{executablePath:process.env.SALUS_TEST_CHROME}:{})
  try{
    const widths=[320,390,430,768,1024,1335,1440,1920]
    const errors=[]
    async function worker(){
      while(widths.length){
        const width=widths.shift()
        try{await review(b,width)}catch(e){errors.push([width,e.message.slice(0,132),e.stack.split('\n').find(s=>s.includes('at review'))])}
      }
    }
    await Promise.all([worker(),worker(),worker()])
    console.log(JSON.stringify({checks,errors}))
    if(process.env.SALUS_CHECK_OUT)fs.writeFileSync(process.env.SALUS_CHECK_OUT,JSON.stringify({at:new Date().toISOString(),preview,checks,errors},null,2),{flag:'wx'})
    assert.equal(errors.length,0)
    assert.equal(checks.length,8)
  }finally{await b.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
