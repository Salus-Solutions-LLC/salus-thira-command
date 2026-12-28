const fs=require("fs"),vm=require("vm"),assert=require("assert/strict");
let x=fs.readFileSync(require('path').join(__dirname,'labels28-directory-r15.html'),'utf8').trim().slice(8,-9);
let n=0;
function check(path,href,expected,attr={},text='',hasAlt=false,svg=false){
 let writes=0,refresh; const e={href,textContent:text,getAttribute:k=>attr[k]||null,querySelector:q=>q==='svg'?svg:hasAlt,setAttribute(k,v){attr[k]=v;writes++}};
 let observer=class{constructor(f){refresh=f} observe(){}};
 vm.runInNewContext(x,{document:{readyState:"complete",body:{},querySelector:()=>null,querySelectorAll:q=>q==='footer a[href]'?[e]:[]},window:{addEventListener(){}},MutationObserver:observer,location:{pathname:path},requestAnimationFrame:f=>{f();return 0}});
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
 vm.runInNewContext(x,{document:{readyState:"complete",body:{},querySelector:()=>null,querySelectorAll:q=>q==='p a[href]'?[l]:[]},window:{addEventListener(){}},MutationObserver:observer,location:{pathname:bad==='route'?'/services/mental-health-trauma':'/mental-health-trauma'},requestAnimationFrame:f=>{f();return 0},getComputedStyle:()=>({visibility:bad==='css'?'hidden':'visible'})});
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
 vm.runInNewContext(x,{document:{createElement:build,readyState:"complete",body:{},querySelector:()=>null,querySelectorAll:q=>q.startsWith('main h1,')?[h]:[]},window:{addEventListener(){}},MutationObserver:observer,location:{pathname:path},requestAnimationFrame:f=>{f();return 0}});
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

function secureResource(original,label,expected,path='/mental-health-trauma',attrs={},children=[],visible=label){
 let writes=0,refresh;const rel=new Set(['external']);
 const anchor={children,hasAttribute:k=>k in attrs,textContent:label,relList:{add(...tokens){for(const token of tokens)rel.add(token)}},get href(){return original},set href(value){original=value;writes++}};
 let observer=class{constructor(f){refresh=f}observe(){}};
 const initial=original;
 vm.runInNewContext(x,{document:{readyState:'complete',body:{},querySelector:()=>null,querySelectorAll:q=>q==='main p a.wixui-rich-text__text[href][target="_blank"]'?[anchor]:[]},window:{addEventListener(){}},MutationObserver:observer,location:{pathname:path},requestAnimationFrame:f=>{f();return 0}});
 refresh();assert.equal(anchor.href,expected||initial);assert.equal(writes,Number(!!expected));assert.equal(anchor.textContent,visible);
 assert.deepEqual([...rel],expected?['external','noreferrer','noopener']:['external']);n++;
}
const therapy='http://psychologytoday.com/',name='Psychologytoday.com';
const advisory='https://www.apa.org/topics/social-media-internet/health-advisory-adolescent-social-media-use';
secureResource(therapy,name,'https://www.psychologytoday.com/');
secureResource(advisory+'%C2%A0',advisory+'\u00a0',advisory);
secureResource(resources[4],resources[4].slice(7),'https://www.redcross.org/take-a-class',undefined,{},[],'Red Cross training catalog (course availability unconfirmed)');
secureResource(resources[5],resources[5].slice(7),'https://'+resources[5].slice(7),'/mental-health-trauma/');
for (const attr of ['role','download','onclick','ping','aria-label','aria-labelledby','title','inert','hidden','aria-hidden'])secureResource(therapy,name,null,undefined,{[attr]:'present'});
for (const route of ['/','/groups','/mental-health-trauma/edit','/services/mental-health-trauma'])secureResource(therapy,name,null,route);
secureResource(therapy,name,null,undefined,{},[{}]);
secureResource(therapy,'different',null);
secureResource(therapy+'?other',name,null);
secureResource(resources[4],'',null);
secureResource(resources[5],'',null);
secureResource('https://988lifeline.org/','https://988lifeline.org/',null);

// Wix can reconstruct the empty wrapper after the visible destination has changed.
for (const [i,next] of [[4,'https://www.redcross.org/take-a-class'],[5,'https://'+resources[5].slice(7)]]){
 for(const changed of [false,true]){
  let refresh,attrs={};
  const link={textContent:'resource',href:next+(changed?'?different':''),tabIndex:0,getBoundingClientRect:()=>({width:20}),closest:()=>null};
  const empty={href:resources[i],children:[],textContent:'',hasAttribute:k=>k in attrs,setAttribute:(k,v)=>{attrs[k]=v},
   getBoundingClientRect:()=>({width:0}),closest:()=>({querySelectorAll:()=>[empty,link]})};
  const observer=class{constructor(f){refresh=f}observe(){}};
  vm.runInNewContext(x,{document:{readyState:'complete',body:{},querySelector:()=>null,querySelectorAll:q=>q==='p a[href]'?[empty]:[]},
   window:{addEventListener(){}},MutationObserver:observer,location:{pathname:'/mental-health-trauma'},
   requestAnimationFrame:f=>{f();return 0},getComputedStyle:()=>({visibility:'visible'})});
  refresh();assert.equal(attrs['aria-hidden'],changed?undefined:'true');assert.equal(link.tabIndex,0);n++;
 }
}

function backTest(bad=''){
 const origin='https://www.salus.solutions',path='/mental-health-trauma',service=origin+'/services'+path;
 let writes=0,refresh,current=origin+path+(bad==='query'?'?from=a':bad==='anchor'?'#section':'');
 const a={href:bad==='other'?origin+'/other':service,textContent:'< Back to Mental Health'};
 const b={textContent:bad==='text'?'New label':a.textContent,hasAttribute:k=>bad===k,get href(){return current},set href(v){writes++;current=v}};
 const old=current;
 const items=bad==='missing'?[b]:bad==='extra'?[a,a,b]:bad==='reversed'?[b,a]:[a,b];
 const observer=class{constructor(f){refresh=f}observe(){}};
 vm.runInNewContext(x,{document:{readyState:'complete',body:{},querySelector:()=>null,querySelectorAll:q=>q==='a[data-testid="linkElement"][href][target="_self"]'?items:[]},
   window:{addEventListener(){}},MutationObserver:observer,location:{origin,pathname:bad==='route'?'/services'+path:path},requestAnimationFrame:f=>{f();return 0}});
 refresh();assert.equal(current,bad?old:service,bad);assert.equal(writes,bad?0:1,bad);n++;
}
for(const v of ['','missing','extra','other','reversed','route','text','query','anchor','download','onclick','role','aria-disabled','data-anchor','inert','hidden'])backTest(v);


function pageHeading(kind,issue=''){
 const legal=kind==='legal';
 const make=(textContent,tagName='H1')=>{
  const attr={};
  return {textContent,tagName,attr,hasAttribute:k=>k in attr,getAttribute:k=>attr[k]??null,
   setAttribute:(k,v)=>{attr[k]=v},removeAttribute:k=>{delete attr[k]},querySelector:()=>null};
 };
 const a=make(legal?'Legal':'Search Results');
 const b=make(legal?'Privacy, Terms, and Trademark Notice':'Search this site');
 const span=make(b.textContent,'SPAN');
 if(legal)b.firstElementChild=span;else b.setAttribute('data-hook','search-results-heading');
 let hs=[a,b],refresh;
 if(issue==='extra')hs.push(make('Third'));
 if(issue==='missing')hs.pop();
 if(issue==='first')a.textContent='Alternate';
 if(issue==='child')b.querySelector=()=>({});
 if(issue==='role')a.setAttribute('role','heading');
 if(issue==='aria')b.setAttribute('aria-label','Existing');
 if(issue==='hidden')b.setAttribute('hidden','');
 if(issue==='span')span.setAttribute('aria-level','4');
 if(issue==='text')span.textContent='Other';
 if(issue==='hook')b.removeAttribute('data-hook');
 if(issue==='empty')b.textContent='';
 const attrs=()=>JSON.stringify([a.attr,b.attr,span.attr]);
 const start=attrs();
 const observer=class{constructor(f){refresh=f}observe(){}};
 vm.runInNewContext(x,{document:{readyState:'complete',body:{},querySelector:()=>null,querySelectorAll:q=>q==='main h1'?hs:[]},
  window:{addEventListener(){}},MutationObserver:observer,location:{pathname:issue==='route'?'/misc':'/'+kind},requestAnimationFrame:f=>{f();return 0}});
 const after=attrs();refresh();assert.equal(attrs(),after);
 if(issue)assert.equal(after,start,issue);
 else if(legal){
  assert.equal(b.attr.role,'presentation');assert.equal(span.attr.role,'heading');assert.equal(span.attr['aria-level'],'2');assert.deepEqual(a.attr,{});
 }else{
  assert.equal(a.attr.role,'presentation');assert.equal(b.attr.role,undefined);
  hs=[a];refresh();assert.equal(attrs(),start);
  hs=[a,b];refresh();assert.equal(attrs(),after);
 }
 n++;
}
for(const path of ['legal','search']){
 for(const key of ['','extra','missing','first','child','role','aria','hidden','route','empty'])pageHeading(path,key);
 check('/'+path,a,'Compliance Podcast Network',{},'COMPLIANCE PODCAST NETWORK',false,true);
 check('/'+path,b,'Salus Solutions on LinkedIn',{},'in',false,true);
 check('/'+path,b,undefined,{},'Salus on LinkedIn');
}
pageHeading('legal','span');pageHeading('legal','text');pageHeading('search','hook');

for(const path of ['/opportunities', '/deepdiveintosalus', '/aviation-transportation-logistics', '/critical-infrastructure-energy', '/education-community', '/government-public-saftey', '/healthcare-ems', '/hospitality-events']){
 check(path,a,'Compliance Podcast Network',{},'COMPLIANCE PODCAST NETWORK',false,true);
 check(path+'/',b,'Salus Solutions on LinkedIn',{},'in',false,true);
 check(path,b,'Existing',{'aria-label':'Existing'},'in',false,true);
 check(path,a,undefined,{},'Salus on CPN');
 check(path,b,undefined,{},'in',true,true);
 check(path+'/account',b,undefined,{},'in',false,true);
}
function deepCase(mode) {
 let attributes={},trigger;
 const span={textContent:'\u200b',tagName:'SPAN',children:[],hasAttribute:()=>false};
 const h={get textContent(){return mode==='changed'?'other':span.textContent},getBoundingClientRect:()=>({width:mode==='narrow'?99:320}),hasAttribute:()=>false,setAttribute(k,v){attributes[k]=v}};
 const a={firstElementChild:span,children:[span],closest:q=>q==='h4'?h:mode==='hidden'?{}:null,getBoundingClientRect:()=>({width:mode==='existing'?1:0}),hasAttribute:k=>mode==='named'&&k==='aria-label'};
 const observer=class{constructor(f){trigger=f}observe(){}};
 vm.runInNewContext(x,{document:{readyState:'complete',body:{},querySelector:()=>null,querySelectorAll:q=>q.includes('main h4 a[')?mode==='duplicate'?[a,a]:[a]:[]},window:{addEventListener(){}},MutationObserver:observer,location:{pathname:'/deepdiveintosalus'},requestAnimationFrame:f=>{f();return 0}});
 trigger();assert.equal(span.textContent,mode?'\u200b':'How Salus works');assert.equal(attributes.role,mode?undefined:'presentation');n++;
}
for(let mode of ['','changed','existing','hidden','narrow','named','duplicate'])deepCase(mode);
function serviceCase(mode){
 let attrs={'aria-level':mode==='other'?'3':'2'},trigger;
 let tm={tagName:'SPAN',textContent:'TM'},known=null,lead={textContent:'What needs to work when conditions change?',getBoundingClientRect:()=>({width:mode==='hidden'?0:330})};
 let h={textContent:mode==='otherHeading'?'Different':'SalOPSTM\u00a0 Services',children:[tm],childNodes:[tm],firstElementChild:tm,querySelector:()=>known,getAttribute:k=>attrs[k],hasAttribute:k=>k in attrs||mode==='named'&&k==='aria-label',setAttribute(k,v){attrs[k]=v},removeAttribute(k){delete attrs[k]},append(e){known=e}};
 let root={shadowRoot:{querySelector:()=>mode==='missing'?null:lead}};
 let doc={readyState:'complete',body:{},querySelector:()=>null,querySelectorAll:q=>q==='main h1'?mode==='duplicate'?[h,h]:[h]:[],querySelector:()=>root,createElement:()=>({childNodes:[],append(...items){this.childNodes=items},setAttribute(k,v){this[k]=v},replaceWith(){known=null}})};
 vm.runInNewContext(x,{document:doc,window:{addEventListener(){}},MutationObserver:class{constructor(f){trigger=f}observe(){}},location:{pathname:'/services'},requestAnimationFrame:f=>{f();return 0}});
 trigger();assert.equal(attrs.role,mode?undefined:'presentation');
 if(!mode){assert.equal(known['aria-level'],'2');assert.equal(known.role,'heading');lead.textContent='other';trigger();assert.equal(attrs.role,undefined);assert.equal(known,null)}
 n++;
}
for(let mode of ['','other','otherHeading','hidden','missing','duplicate','named'])serviceCase(mode);
for(const p of ['/salcapa','/salintel','/about','/apply-now']){
 check(p,a,'Compliance Podcast Network',{},'COMPLIANCE PODCAST NETWORK',false,true);
 check(p,b,'Salus Solutions on LinkedIn',{},'in',false,true);
 check(p,b,'Existing',{'aria-label':'Existing'},'in',false,true);
 check(p,b,undefined,{},'Normal link');
}
for(const title of ['SalTHIRA™','SalINTEL™','SalCAPA™','Join Salus','Industries']){
 for(const mode of ['ok','unrelated','named','interactive','hidden']){
  let join=title==='Join Salus',trigger;
  let path=join?'/apply-now':'/'+title.replace(/™$/,'').toLowerCase();
  let heads=(join?['Join Salus','Important to use your correct name','Work History','Armed Security, Personal Protection']: [title]).map(text=>{
   let attrs=mode==='named'?{'aria-label':'Keep me'}:{};
   return {textContent:mode==='unrelated'?'Other':text,childNodes:[{}],attrs,hasAttribute:k=>k in attrs,getAttribute:k=>attrs[k],setAttribute:(k,v)=>attrs[k]=v,removeAttribute:k=>delete attrs[k],querySelector(q){return q.startsWith(':scope')?this.wrap:mode==='interactive'?{}:null},append(el){this.wrap=el;el.replaceWith=()=>{this.wrap=null}}}
  });
  let lead={getAttribute:()=>title+' — Example',getBoundingClientRect:()=>({width:mode==='hidden'?0:400})};
  if(join&&mode==='hidden')heads.pop();
  const doc={readyState:'complete',body:{},querySelectorAll:q=>q==='main h1'?heads:[],querySelector:()=>({shadowRoot:{querySelector:()=>lead}}),createElement:()=>({childNodes:[],append(...ns){this.childNodes=ns},setAttribute(k,v){this[k]=v}})};
  vm.runInNewContext(x,{document:doc,window:{addEventListener(){}},MutationObserver:class{constructor(f){trigger=f}observe(){}},location:{pathname:path},requestAnimationFrame:f=>{f();return 0}});
  trigger();
  assert.equal(heads.filter(h=>h.wrap?.['aria-level']==='2').length,mode==='ok'?(join?3:1):0);
  if(join)assert.equal(heads[0].attrs.role,undefined);
  lead=null;heads[0].textContent='Other';trigger();assert(heads.every(h=>!h.wrap&&!h.attrs.role));n++;
 }
}
for(const path of ['/team/example','/opportunites/role/','/industries','/level-1a-assessment','/discoverylibrary-old']){
 check(path,a,'Compliance Podcast Network',{},'COMPLIANCE PODCAST NETWORK',false,true);
 check(path,b,'Salus Solutions on LinkedIn',{},'in',false,true);
 check(path,b,'Existing',{'aria-label':'Existing'},'in',false,true);
 check(path,a,undefined,{},'Visible');
 check(path,b,undefined,{},'in',true,true);
}
for(const path of ['/team/extra/path','/opportunites/extra/path','/account','/profile','/members','/level-1a-paid-intake']) check(path,a,undefined);
console.log(n,'fixture cases passed');
