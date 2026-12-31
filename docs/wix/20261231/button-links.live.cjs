const {chromium,devices}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
(async()=>{let browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
try{for(let path of ['/contact','/about','/services','/level-1a-assessment','/opportunities','/team','/salcapa'])await Promise.all([1366,390].map(async w=>{
const p=await browser.newPage({...(w===390?devices['iPhone 13']:{}),viewport:{width:w,height:860},deviceScaleFactor:1,serviceWorkers:'block'})
try{const res=await p.goto('https://www.salus.solutions'+path,{waitUntil:'domcontentloaded',timeout:45000});assert.equal(res.status(),200)
await p.waitForTimeout(4200);await p.evaluate(()=>scrollTo(0,document.body.scrollHeight));await p.waitForTimeout(1200)
const before=await p.evaluate(()=>[...document.querySelectorAll('main a,#SITE_PAGES a,#comp-lf15xl091 button')].map(e=>[e,e.href,e.onclick,e.form,e.disabled]).filter(([e])=>/(^<\s+|>$)/.test(e.textContent.trim())&&e.getClientRects().length).map((r,i)=>{(window.original??=[]).push(r);return r[0].textContent.trim().slice(0,75)}))

await p.waitForTimeout(1000)
const result=await p.evaluate(()=>{let changed=[...document.querySelectorAll('[data-salus-direction]')].filter(e=>e.getClientRects().length)
let report={same:(window.original||[]).every(([e,h,c,f,d])=>e.isConnected&&e.href===h&&e.onclick===c&&e.form===f&&e.disabled===d),count:changed.length,legacy:[...document.querySelectorAll('main a,#SITE_PAGES a,#comp-lf15xl091 button')].filter(e=>e.getClientRects().length&&/(^<\s+|>$)/.test(e.textContent.trim())).map(e=>e.textContent.slice(0,50)),overflow:document.documentElement.scrollWidth-innerWidth,bad:changed.filter(e=>e.querySelectorAll('svg.salus-path').length!==1||e.getBoundingClientRect().right>innerWidth+1||e.getBoundingClientRect().left< -1||e.scrollWidth>e.clientWidth+2&&e.clientWidth>0).map(e=>e.textContent.slice(0,45))}
let b=document.querySelector('#comp-lf15xl091 button')
if(b?.offsetWidth){b.focus();let s=b.getBoundingClientRect();report.send=[b.textContent,b.getAttribute('aria-label'),s.width,s.height,s.left,document.activeElement===b,getComputedStyle(b).backgroundColor]}
return report})
assert(result.same&&!result.legacy.length&&!result.bad.length&&result.overflow<=1,path)
if(path==='/contact')assert(result.send?.[0]==='Send message'&&result.send[1]==='Send message'&&result.send[5])
console.log(path,w,result.count)
}finally{await p.context().close()}
}))}finally{await browser.close()}})()