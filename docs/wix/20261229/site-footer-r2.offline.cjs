// Synthetic navigation only. Intercept every request and disable network access.
const assert=require('node:assert/strict'),fs=require('node:fs'),{chromium}=require('playwright')
const html=fs.readFileSync(__dirname+'/site-footer-r2.html','utf8')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME})
 try{
 const p=await b.newPage({offline:true,serviceWorkers:'block'})
 await p.route('**/*',route=>route.request().isNavigationRequest()?route.fulfill({status:200,contentType:'text/html; charset=utf-8',body:'<!doctype html><style>#SITE_FOOTER{display:none}</style><main>Public fixture</main><footer id="SITE_FOOTER"><span id="old">old</span></footer>'+html}):route.abort())
 await p.goto('https://www.salus.solutions/group/example/posts')
 const tests=[['/group/example/posts',false],['/group/example/about',true],['/group/example/about/',true],['/group/example/members',false],['/group/example/about/edit',false],['/group/example/about?view=public',true],['/group/example/discussion',false],['/contact',false],['/pricing-plans/plans-pricing',false],['/',false]]
 for(const [url,expected] of tests){
 await p.evaluate(u=>{history.replaceState({},'',u);dispatchEvent(new Event('popstate'))},url)
 await p.waitForTimeout(150)
 const result=await p.evaluate(()=>{const f=document.getElementById('SITE_FOOTER');return [f.offsetHeight>0,f.hasAttribute('data-salus-public-intro'),document.getElementById('old').offsetHeight>0,document.querySelectorAll('[data-salus-footer]').length]})
 assert.deepEqual(result.slice(0,3),[expected,expected,false])
 assert(result[3]<=1)
 }
 console.log(tests.length,'isolated navigation checks passed')
 } finally {await b.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
