const fs=require("fs"),vm=require("vm"),assert=require("assert/strict");
let x=fs.readFileSync(require('path').join(__dirname,'labels28-services.html'),'utf8').trim().slice(8,-9);
let n=0;
function check(path,href,expected,attr={},text='',hasAlt=false,svg=false){
 let writes=0,refresh; const e={href,textContent:text,getAttribute:k=>attr[k]||null,querySelector:q=>q==='svg'?svg:hasAlt,setAttribute(k,v){attr[k]=v;writes++}};
 let observer=class{constructor(f){refresh=f} observe(){}};
 vm.runInNewContext(x,{document:{readyState:"complete",body:{},querySelectorAll:q=>q==='footer a[href]'?[e]:[]},window:{addEventListener(){}},MutationObserver:observer,location:{pathname:path},requestAnimationFrame:f=>{f();return 0}});
 refresh();assert.equal(attr['aria-label'],expected);assert.equal(writes,expected&&expected!=='Existing'?1:0);n++
}
const a="https://compliancepodcastnetwork.net/",b="https://www.linkedin.com/company/salus-solutions-emergency-management/",p='/services/transport-and-med-care';
check(p,a,'Compliance Podcast Network',{},'COMPLIANCE\n            PODCAST\n            NETWORK',false,true);
check('/services/search-and-rescue',b,'Salus Solutions on LinkedIn',{},'in',false,true);
check(p,b,undefined,{},'in',false,false);
check(p,b,undefined,{},'in',true,true);
check(p,b,undefined,{},'Other text',false,true);
check(p,a,undefined,{},'in',false,true);
check(p,a+'?s=salus+solutions','Compliance Podcast Network',{},'COMPLIANCE\nPODCAST\nNETWORK',false,true);
check(p,a+'?s=salus+solutions',undefined,{},'Salus on CPN');
check(p,a+'?s=other',undefined,{},'COMPLIANCE PODCAST NETWORK',false,true);
for(let path of [p,'/services/search-and-rescue','/services/business-continuity/']){check(path,a,"Compliance Podcast Network");check(path,b,"Salus Solutions on LinkedIn")}
check(p,a,"Existing",{"aria-label":"Existing"});check(p,a,undefined,{"aria-labelledby":"title"});check(p,b,undefined,{title:"Title"});check(p,a,undefined,{},"visible");check(p,b,undefined,{},"",true);check(p,a+"other");check(p,b+"?other");check("/members",a);check("/services/example/extra",b);console.log(n,"fixture cases passed")
