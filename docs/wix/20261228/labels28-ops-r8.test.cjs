const fs=require("fs"),vm=require("vm"),assert=require("assert/strict");
let x=fs.readFileSync(require('path').join(__dirname,'labels28-ops-r8.html'),'utf8').trim().slice(8,-9);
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
check('/groups/other',b,undefined);

const opsPaths=['/salops-recovery-and-sustainment','/salops-readiness-and-preparedness','/salops-protective-operations','/salops-incident-and-crisis-support'];
function outline(path,tagName,content,expected,options={}){
 const attrs={...options.attrs};const original=JSON.stringify(attrs);
 const link=options.link?{textContent:options.link}:null;
 const h={tagName,textContent:content,querySelector:q=>q==='a[href]'?link:options.child||link,querySelectorAll:()=>link?[link]:[],
  hasAttribute:k=>k in attrs,getAttribute:k=>attrs[k]??null,setAttribute(k,v){attrs[k]=v},removeAttribute(k){delete attrs[k]}};
 let current=null;
 const originalText={nodeType:3};
 Object.defineProperties(h,{childNodes:{get:()=>options.child?[{},{}]:[current||originalText]},firstChild:{get:()=>current||originalText}});
 const query=h.querySelector;
 h.querySelector=q=>q==='span[data-salus-section]'?current:query(q);
 h.append=el=>{current=el};
 const build=tag=>{assert.equal(tag,'span');return {attrs:{},nodeType:1,childNodes:[],setAttribute(k,v){this.attrs[k]=v},append(node){assert.equal(node,originalText);this.childNodes=[node]},replaceWith(node){assert.equal(node,originalText);current=null}}};
 let refresh,observer=class{constructor(f){refresh=f}observe(){}};
 vm.runInNewContext(x,{document:{createElement:build,readyState:"complete",body:{},querySelectorAll:q=>q.startsWith('main h1,')?[h]:[]},window:{addEventListener(){}},MutationObserver:observer,location:{pathname:path},requestAnimationFrame:f=>{f();return 0}});
 const after=JSON.stringify(attrs);refresh();assert.equal(JSON.stringify(attrs),after);
 if(expected){assert.equal(attrs.role,'presentation');if(expected==='heading'){assert.equal(current.attrs.role,'heading');assert.equal(current.attrs['aria-level'],'2');assert.equal(current.childNodes[0],originalText)}else assert.equal(current,null)}
 else assert.equal(after,original);
 assert.equal(h.textContent,content);if(link)assert.equal(link.textContent,options.link);
 h.textContent='New useful heading';refresh();assert.equal(JSON.stringify(attrs),original);assert.equal(current,null);n++;
}
for(const path of opsPaths){
 for(let level of ['H1','H2','H3','H4'])outline(path,level,' \u200B \uFEFF ','presentation');
 outline(path,'H1','SalOPS™ Operations',null);
 outline(path,'H3','The Bottom Line','heading');outline(path,'H3','The Bottom Line',null,{child:true});
 outline(path,'H3','Special Operations Command',null);
 outline(path,'H4','Meet the Salus Team >','presentation',{link:'Meet the Salus Team >'});
 outline(path,'H4','Other text and link >',null,{link:'link >'});
 outline(path,'H4','',null,{child:true});
 for(let k of ['role','aria-label','aria-level','title','tabindex','aria-labelledby'])outline(path,'H1','',null,{attrs:{[k]:'preserved'}});
}
outline('/salops-other','H1','',null);
outline('/services/incident-response','H3','The Bottom Line',null);
console.log(n,'fixture cases passed');
