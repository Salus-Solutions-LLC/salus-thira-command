// Signed-out Wix checks. Preview replaces exact approved snippets in a local browser response.
// No sign-in, form submissions, messages, orders or saved site edits.
'use strict'
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const {chromium,devices}=require('playwright')
const site='https://www.salus.solutions'
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8').replace(/\r/g,'').trim()
const sha=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const file=(here,there)=>read(fs.existsSync(path.join(__dirname,here))?here:there)
const origLayout=file('layouts-original-30.html','../20261228/layouts.html')
const origType=file('typography-original-30.html','../20261229/published/typography-and-layout-r1.html')
const layout=read('layouts-free-r6.html'),type=read('link-presentation-r2.html')
assert.equal(sha(origLayout),'c52e12da0f37c7d5f9c980baac14d024766a28ac003ef7be0368f969a76b231a')
assert.equal(sha(origType),'d6064e2a450626c10cacf3c505673fdde5c789f0b32c91d8e1d8b0fabb102717')
assert(!layout.includes("const sel=el('select')")&&layout.includes("el('nav','inner finder')"))
assert(layout.includes('← All industries')&&layout.includes("services:['All services','/services']"))
assert(!layout.includes('sel.selectedIndex')&&type.includes('@layer salusLinks'))
for(const text of [layout,type]){
 assert(Buffer.byteLength(text)<=15000)
 new (require('node:vm').Script)(text.slice(8,-9))
}
const preview=process.argv.includes('--preview'),baseline=process.argv.includes('--baseline')
assert(!(preview&&baseline))
const output=process.env.SALUS_CHECK_OUT
if(output)assert(/^[a-z0-9-]+\.ndjson$/.test(output)&&!fs.existsSync(output))
const flag=x=>process.argv.includes('--'+x)
const cases=process.argv.slice(2).filter(x=>!x.startsWith('--'))
const pairs=[[origLayout,layout],[origType,type]]
async function prepare(p,url){
 await p.addInitScript(()=>{
   document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation()},true)
   const history=[]
   window.salusCheckFinder=history
   const tick=()=>{
     const q=document.querySelector('#ss31')?.shadowRoot?.querySelector('.finder select')
     if(q&&history.length<5)history.push([Math.round(performance.now()),q.options.length,!!q.offsetHeight])
     if(performance.now()<32000)requestAnimationFrame(tick)
   }
   requestAnimationFrame(tick)
 })
 let changed=false
 if(preview)await p.route(url,async r=>{
  const response=await r.fetch({maxRedirects:0})
  let text=(await response.text()).replace(/\r/g,'')
  if(!pairs.every(([before,after])=>text.split(before).length===2&&!text.includes(after)))return r.fulfill({response})
  for(const [before,after] of pairs)text=text.replace(before,()=>after)
  changed=true
  await r.fulfill({response,body:text})
 })
 const response=await p.goto(url,{waitUntil:'domcontentloaded',timeout:42000})
 const status=response.status()
 if(status!==200)return {status}
 const text=(await response.text()).replace(/\r/g,'')
 const exact=(!preview||changed)&&pairs.every(([before,after])=>text.split(baseline?before:after).length===2&&!text.includes(baseline?after:before))
 return {status,exact,text}
}
module.exports={assert,fs,path,chromium,devices,site,read,sha,preview,baseline,flag,output,cases,pairs,prepare}
