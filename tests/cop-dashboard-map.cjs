const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
const code=fs.readFileSync('static/app.js','utf8')
const data=code.slice(code.indexOf('const copViewerOrigin'),code.indexOf('\n}',code.indexOf('async function dashboard(){'))+2)
;(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN})
try{
for(const width of [390,1366]){
const p=await browser.newPage({viewport:{width,height:890}})
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.route('**/*',r=>{
 const u=new URL(r.request().url())
 if(u.host!=='cop.invalid')return r.abort()
 if(u.pathname==='/')return r.fulfill({contentType:'text/html',body:'<main id="content"></main>'})
 if(u.pathname==='/static/cop-land.svg')return r.fulfill({contentType:'image/svg+xml',body:fs.readFileSync('static/cop-land.svg')})
 return r.abort()
})
await p.goto('https://cop.invalid/')
for(const f of ['styles','role-home','public-feeds','cop-geography'])await p.addStyleTag({path:'static/'+f+'.css'})
for(const f of ['cop-public-maps','cop-geography'])await p.addScriptTag({path:'static/'+f+'.js'})
await p.addScriptTag({content:`
let currentView='common_operating_picture',currentRole='System Administrator',currentUser='test',accessState={user:currentUser,role:currentRole,auth_mode:'oidc'},systemMode={auth_mode:'oidc'},workspaceState,copDecisionRequests,copDecisionSources,activeAssessmentId=0;
const $=s=>document.querySelector(s),isProtectedMember=()=>false,applyWorkspaceNavigation=()=>{},SalusHome={valid:()=>true,anchor:()=>{},prepareTables:()=>{},shell:()=>{}},badge=String,metric=()=>'',table=()=>'',esc=String;
const api=async()=>({workspace:{...accessState,experience:'Salus Personnel'},metrics:{},see:{intelligence:[],alerts:[],accepted_risks:[],operations:[],engagements:[{title:'Field exercise',location:'San Antonio, Texas'},{title:'Training session',location:'Madrid, Spain'},{title:'Coordination call',location:''}],observations:[],deliverables:[]},act:{decision_requests:[]},coordinate:{threads:[]}})
`+data})
await p.evaluate(()=>dashboard())
assert.equal(await p.locator('.geo-row').count(),3)
assert.equal(await p.locator('.geo-pins button').count(),2)
assert.equal(await p.locator('details[aria-label=\"Salus Google Maps\"]').evaluate(e=>e.open),true)
await p.waitForFunction(()=>!!document.querySelector('.cop-public-map').firstChild,null,{timeout:3500})
assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
if(process.env.COP_QA)await p.screenshot({path:require('node:path').join(process.env.COP_QA,'cop-shell-'+width+'.png'),fullPage:true})
await p.evaluate(()=>closePublicMaps())
assert.equal(await p.locator('.cop-geo').count(),0)
assert.deepEqual(errors,[])
console.log('dashboard PASS',width)
await p.close()
}
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})