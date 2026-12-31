const {chromium,devices}=require('playwright'),fs=require('fs');
(async()=>{let browser=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
try{for(const w of [1366,1024,390,320]){
let p=await browser.newPage({...(w<=390?devices['iPhone 13']:{}),viewport:{width:w,height:860},deviceScaleFactor:1,serviceWorkers:'block'})
try{let res=await p.goto('https://www.salus.solutions/groups',{waitUntil:'domcontentloaded',timeout:45000});await p.waitForTimeout(6100)
const measure=()=>p.evaluate(()=>[...document.querySelectorAll('[data-hook="group-list-item"] :is([data-salus-request],button[data-is-pending=false])')].filter(e=>e.offsetWidth).map(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e),range=document.createRange();range.selectNodeContents(e);let bounds=range.getBoundingClientRect();return [e.tagName,e.textContent.trim().slice(0,35),r.width,r.height,s.backgroundColor,s.fontSize,bounds.left<r.left||bounds.right>r.right+1||bounds.bottom>r.bottom+1||bounds.top<r.top-1,e.getAttribute('href')]}))
let before=await measure()

await p.waitForTimeout(600)
let after=await measure()
if((w>=1024&&!after.length)||after.some(x=>x[6]||x[3]<44||x[4]!=='rgb(24, 78, 107)'||x[0]==='A'&&x[7]!=='/group/discovery-library-all-topics/about'))throw Error('Check group buttons')
console.log(w,after.length)
}finally{await p.context().close()}
}}finally{await browser.close()}})()