const fs=require("fs"),vm=require("vm"),assert=require("assert/strict");
let x=fs.readFileSync(require('path').join(__dirname,'labels28-resources-r6.html'),'utf8').trim().slice(8,-9);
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
check(p,a,"Existing",{"aria-label":"Existing"});check(p,a,undefined,{"aria-labelledby":"title"});check(p,b,undefined,{title:"Title"});check(p,a,undefined,{},"visible");check(p,b,undefined,{},"",true);check(p,a+"other");check(p,b+"?other");check("/members",a);check("/services/example/extra",b);

const resources=[
 'https://www.nami.org/About-Mental-Illness/Mental-Health-by-the-Numbers/Infographics-Fact-Sheets',
 'https://suicidepreventionlifeline.org/','https://cssrs.columbia.edu/','https://www.mentalhealthfirstaid.org/',
 'http://www.redcross.org/take-a-class/coronavirus-information/psychological-first-aid-online-course',
 'http://www.ready.gov/sites/default/files/documents/files/LPC_Booklet.pdf'
];
function pairTest(i,expected,bad=''){
 const href=resources[i],dest=i===1?'https://988lifeline.org/':href;
 let writes=0,refresh;const attrs={};if(bad==='label')attrs['aria-label']='Existing';
 const v={href:bad==='different'?'https://example.org/':dest,textContent:bad==='blank'?'':'visible resource',tabIndex:bad==='skip'?-1:0,getBoundingClientRect:()=>({width:bad==='hidden'?0:100}),closest:()=>bad==='parent'?{}:null};
 const l={href,children:bad==='child'?[{}]:[],textContent:bad==='text'?'Existing':'',getBoundingClientRect:()=>({width:bad==='size'?7:0}),hasAttribute:k=>k in attrs,setAttribute(k,t){attrs[k]=t;writes++},closest:()=>({querySelectorAll:()=>bad==='single'?[l]:bad==='reverse'?[v,l]:[l,v]})};
 const observer=class{constructor(f){refresh=f} observe(){}};
 vm.runInNewContext(x,{document:{readyState:"complete",body:{},querySelectorAll:q=>q==='p a[href]'?[l]:[]},window:{addEventListener(){}},MutationObserver:observer,location:{pathname:bad==='route'?'/services/mental-health-trauma':'/mental-health-trauma'},requestAnimationFrame:f=>{f();return 0},getComputedStyle:()=>({visibility:bad==='css'?'hidden':'visible'})});
 refresh();assert.equal('inert' in attrs,expected,bad);assert.equal(writes,3*Number(expected));assert.equal(attrs['aria-hidden'],expected?'true':undefined);assert.equal(attrs.tabindex,expected?'-1':undefined);assert.equal(l.href,href);assert.equal(v.href,bad==='different'?'https://example.org/':dest);n++;
}
for(let i=0;i<6;i++)pairTest(i,true);
for(const bad of ['different','blank','skip','hidden','parent','text','label','child','size','single','reverse','route','css'])pairTest(1,false,bad);
for(let path of ['/salops-recovery-and-sustainment','/salops-readiness-and-preparedness','/salops-protective-operations','/salops-incident-and-crisis-support','/home','/mental-health-trauma','/observation-report','/groups']){
 check(path,a+'?s=salus+solutions','Compliance Podcast Network',{},'COMPLIANCE PODCAST NETWORK',false,true);check(path,b,'Salus Solutions on LinkedIn',{},'in',false,true);check(path,b,undefined,{},'Salus on LinkedIn');check(path,a,'Existing',{'aria-label':'Existing'});
}
check('/groups/other',b,undefined);console.log(n,'fixture cases passed');
