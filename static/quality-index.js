/* Read-only local review. Keep task evidence in the authorized repository. */
window.SalusQuality=(()=>{
'use strict';
const lenses=[
 [
  "First-time visitor",
  "Identify who Salus serves and why within five seconds.",
  "3"
 ],
 [
  "Chief executive",
  "Explain the exposure reduced and the investment decision.",
  "4"
 ],
 [
  "Risk and compliance manager",
  "Trace a requirement to a named operational control and test.",
  "1"
 ],
 [
  "Operations manager",
  "Follow a plan through training, exercise and corrective action.",
  "1"
 ],
 [
  "Procurement",
  "Locate scope, qualifications, price, exclusions and deliverables.",
  "2"
 ],
 [
  "Competitive positioning",
  "Identify a substantiated distinction from alternatives.",
  "3"
 ],
 [
  "Behavioral psychology",
  "Recognize urgency without fear, coercion or purchase pressure.",
  "4"
 ],
 [
  "Premium professional branding",
  "Compare type, color, spacing and tone to approved masters.",
  "3"
 ],
 [
  "Cognitive ergonomics",
  "Find the next action unaided within five seconds.",
  "5"
 ],
 [
  "Storytelling",
  "Connect the threat, consequence, Salus intervention and outcome.",
  "4"
 ],
 [
  "Visual communication",
  "Check that authorized imagery, diagrams and maps clarify the decision.",
  "5"
 ],
 [
  "Accessibility and inclusion",
  "Test keyboard, focus, assistive technology, contrast, zoom and media alternatives.",
  "5"
 ],
 [
  "Mobile and field usability",
  "Complete the task one-handed with glare and limited connectivity.",
  "1"
 ],
 [
  "Emergency management",
  "Locate an urgent incident in ten seconds and identify the next safe action.",
  "1"
 ],
 [
  "Protected Member experience",
  "Find status, owner, outstanding work and next step.",
  "4"
 ],
 [
  "Human factors",
  "Recover from an interrupted or mistaken action without duplication.",
  "6"
 ],
 [
  "Security and privacy",
  "Verify least privilege, isolation and confidential handling across transfers.",
  "0"
 ],
 [
  "Evidence and defensibility",
  "Trace a finding to source, judgment, action, test and issue authority.",
  "2"
 ],
 [
  "Business efficiency",
  "Count avoidable re-entry, transfers, delays and manual work.",
  "8"
 ],
 [
  "Continuous improvement",
  "Demonstrate reuse of a qualified lesson in a later task.",
  "7"
 ],
 [
  "Customer skepticism",
  "Resolve a realistic objection with evidence and clear limitations.",
  "3"
 ],
 [
  "Competitor perspective",
  "Protect original work and customer-specific methods from unauthorized reuse.",
  "0"
 ],
 [
  "Industry leadership",
  "Test a relevant emerging development against actual exposure and scope.",
  "7"
 ],
 [
  "Board oversight",
  "Demonstrate accountability, residual risk and duty-of-care oversight.",
  "2"
 ],
 [
  "Insurance and underwriting",
  "Show documented mitigation without promising coverage or savings.",
  "2"
 ],
 [
  "Litigation and investigation",
  "Reconstruct decisions from dated records and preserve uncertainty.",
  "2"
 ],
 [
  "Frontline employee",
  "Demonstrate an assigned action without specialist assistance.",
  "1"
 ],
 [
  "Crisis conditions",
  "Test conflicting information, time pressure, fatigue and escalation.",
  "1"
 ],
 [
  "Organizational maturity",
  "Adapt delivery to a small organization and a mature program.",
  "8"
 ],
 [
  "Business continuity",
  "Demonstrate fallback and reconciliation after an outage.",
  "6"
 ],
 [
  "Institutional knowledge",
  "Verify that a qualified successor can retrieve and resume work.",
  "6"
 ],
 [
  "Customer independence",
  "Have a Protected Member sustain and test a control after handoff.",
  "8"
 ],
 [
  "AI discoverability",
  "Compare search and AI descriptions against public evidence and canonical pages.",
  "3"
 ],
 [
  "AI assurance",
  "Verify provenance, factual accuracy, confidentiality and human review.",
  "0"
 ],
 [
  "Scalability",
  "Test capacity, isolation and customer specificity as volume grows.",
  "6"
 ]
];
const weights=[15,15,15,10,10,5,10,5,15];
const categories=['Security and privacy','Operations','Accuracy and defensibility','Credibility','Customer acquisition','Accessibility','Reliability and recovery','Innovation','Customer experience'];
const allowed=()=>currentRole==='System Administrator'&&!isProtectedMember()&&
 workspaceState?.experience==='Salus Personnel'&&workspaceState.role===currentRole&&
 accessState?.auth_mode==='oidc'&&accessState.role===currentRole&&
 accessState.clearance==='Highly Sensitive'&&window.SalusDiscovery?.allowed()===true;
let dispose;
function clear(){dispose?.();dispose=null}
function readiness(mode,report){
 if(!mode||mode.auth_mode!=='oidc'||typeof mode.version!=='string'||!/^3\.\d{3}$/.test(mode.version)||
    !report||report.auth_mode!=='oidc'||report.release_version!==mode.version||typeof report.ready!=='boolean')return null;
 return {version:mode.version,ready:report.ready};
}
function evaluate(data){
 if(!data||data.standard!=='SALUS-QUALITY-001'||!Array.isArray(data.rows)||data.rows.length!==35)throw Error();
 const counts=weights.map(()=>({total:0,passed:0}));
 let verified=0,block=false,failed=0;
 const rows=lenses.map(([lens,check,k],i)=>{
  const r=data.rows[i];
  if(!r||r.id!==i+1||!['open','failed','passed','excluded'].includes(r.status)||typeof r.critical!=='boolean')throw Error();
  const field=n=>typeof r[n]==='string'&&r[n].trim().length>0&&r[n].length<=200;
  if(!['owner','due','version'].every(field)||!/^\d{4}-\d{2}-\d{2}$/.test(r.due)||new Date(r.due).toISOString().slice(0,10)!==r.due)throw Error();
  if(r.critical)block=true;
  if(r.status==='failed')failed++;
  if(r.status!=='open'&&!field('evidence'))throw Error();
  if(['passed','excluded'].includes(r.status)&&(!field('reviewer')||r.reviewer.trim().toLowerCase()===r.owner.trim().toLowerCase()||!field('verification')||r.critical))throw Error();
  if(r.status==='excluded'&&!field('reason'))throw Error();
  if(r.status!=='excluded'){counts[k].total++;if(r.status==='passed')counts[k].passed++}
  if(r.status!=='open')verified++;
  return {lens,check,k,status:r.status,owner:r.owner,due:r.due,critical:r.critical,version:r.version,
   detail:['evidence','cause','correction','verification','reviewer','reason','recurrence'].filter(field).map(n=>n+' · '+r[n])};
 });
 const score=verified===35&&counts.every(c=>c.total)?weights.reduce((s,w,i)=>s+w*counts[i].passed/counts[i].total,0):null;
 return {rows,score,verified,block,failed,counts,release:data.release};
}
function template(){
 const d=new Date(Date.now()+86400000).toISOString().slice(0,10);
 return {standard:'SALUS-QUALITY-001',rows:lenses.map((_,i)=>({id:i+1,status:'open',owner:'Unassigned',version:'Unspecified',due:d,critical:false}))};
}
function open(){
 clear();
 const host=document.getElementById('content');host.replaceChildren();
 if(!allowed())return;
 const session=accessState,space=workspaceState;
 const panel=document.createElement('section');panel.className='quality35';host.append(panel);
 const same=()=>panel.isConnected&&currentView==='quality'&&session===accessState&&space===workspaceState&&allowed();
 const el=(p,t,v)=>{const n=document.createElement(t);n.textContent=v;p.append(n);return n};
 el(panel,'h2','Salus Quality Index');
 el(panel,'p','Check service readiness and review the 35 lenses. Only independent review can close a finding. A score cannot authorize release.');
 const health=el(panel,'p','Checking the current release…');
 health.setAttribute('role','status');
 const retry=el(panel,'button','Check service again');retry.type='button';
 el(panel,'p','Use a private summary from the authorized task record. Its contents stay in this tab. Service checks never mark a lens as passed.');
 const label=el(panel,'label','Open a review summary '),input=el(label,'input','');input.type='file';input.accept='.json';
 const message=el(panel,'p','No review loaded. Due dates and results are unknown.');message.setAttribute('role','status');
 const body=el(panel,'div','');let seq=0,probe=0,linked=null,operational=null,review=null;
 const link=el(panel,'button','Follow a local review file');
 link.type='button';link.hidden=typeof window.showOpenFilePicker!=='function';
 link.onclick=async()=>{
  if(!same())return;
  try{
   const [file]=await window.showOpenFilePicker({multiple:false,types:[{description:'Review summary',accept:{'application/json':['.json']}}]});
   if(!same()||!file)return;
   input.value='';linked=file;await loadReview(file);
  }catch(e){if(same()&&e.name!=='AbortError')message.textContent='Use Open a review summary to load a single copy.'}
 };
 function reset(){
  linked=null;review=null;seq++;probe++;input.value='';
  panel.remove();window.removeEventListener('focus',refresh);window.removeEventListener('pagehide',clear);
 }
 dispose=reset;
 async function refresh(){
  if(!same()){reset();return}
  const id=++probe;operational=null;retry.disabled=true;
  health.textContent='Checking the current release…';
  if(review)show(review,true);
  try{
   const [mode,report]=await Promise.all([api('/api/system/mode',{cache:'no-store'}),api('/api/admin/readiness',{cache:'no-store'})]);
   if(!same()||id!==probe)return;
   operational=readiness(mode,report);
  }catch(e){
   if(!same()||id!==probe)return;
   if(e.status===401||e.status===403){reset();return}
  }
  if(!same()||id!==probe)return;
  retry.disabled=false;
  health.textContent=operational?'SalCAPA™ v'+operational.version+(operational.ready?' · Service ready':' · Service unavailable. Hold release and review readiness.')+' · '+new Date().toLocaleString('en-GB',{timeZone:'UTC',hour12:false})+' UTC':'Service status unknown. Check the session and release version before relying on this review.';
  if(linked)await loadReview(linked);
  else if(review)show(review,true);
 }
 retry.onclick=refresh;
 window.addEventListener('focus',refresh);window.addEventListener('pagehide',clear);
 function show(d,loaded){
  body.replaceChildren();
  const metrics=el(body,'div','');metrics.className='qiMetrics';
  const mismatch=loaded&&operational&&d.release!==operational.version;
  const withheld=d.block||!operational?.ready||mismatch||d.score===null;
  if(mismatch)el(body,'p','The summary does not identify this release. The index stays pending until a matching review is available.');
  for(const [name,value] of [['Index',withheld?'Pending':d.score.toFixed(1)+' / 100'],['Reviewed',d.verified+' of 35'],['Failed',d.failed],['Critical finding',d.block?'Blocked':loaded?'None reported':'Unknown']]){
   const item=el(metrics,'div','');el(item,'span',name);el(item,'strong',value);
  }
  const group=el(body,'details','');el(group,'summary','View category weights and coverage');
  d.counts.forEach((c,i)=>el(group,'p',categories[i]+' · '+weights[i]+'% weight · '+c.passed+' passed of '+c.total+' applicable'));
  const l=el(body,'label','Show '),pick=el(l,'select','');
  for(const v of ['All lenses','Open','Failed','Critical','Overdue','Passed','Excluded'])el(pick,'option',v);
  const list=el(body,'div','');
  function redraw(){
   list.replaceChildren();
   d.rows.forEach((r,i)=>{
    const late=loaded&&['open','failed'].includes(r.status)&&r.due<new Date().toISOString().slice(0,10);
    if(!['All lenses',r.status[0].toUpperCase()+r.status.slice(1),r.critical?'Critical':'',late?'Overdue':''].includes(pick.value))return;
    const row=el(list,'details','');const summary=el(row,'summary',(i+1)+'. '+r.lens);
    el(summary,'span',r.critical?'Critical':late?'Overdue · '+r.status:r.status);
    el(row,'p',r.check);
    if(loaded){
     const [y,m,day]=r.due.split('-');
     el(row,'p',r.owner+' · '+r.version+' · Due '+day+' '+['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][+m-1]+' '+y+' UTC');
     r.detail.forEach(v=>el(row,'p',v));
    }
   });
   if(!list.children.length)el(list,'p',loaded?'No matching findings.':'Open a review to see results.');
  }
  pick.onchange=redraw;redraw();
 }
 show(evaluate(template()),false);
 async function loadReview(source){
  const id=++seq;if(!same())return;
  review=null;
  show(evaluate(template()),false);message.textContent='Checking summary…';
  try{
   const f=source?.getFile?await source.getFile():source;
   if(!f||f.size>150000)throw Error();
   const d=evaluate(JSON.parse(await f.text()));
   if(id!==seq||!same())return;
   review=d;show(d,true);message.textContent=linked?'Linked for this visit. The summary refreshes when you return to this window.':'Local copy. Reopen the file to pick up later changes.';
  }catch{if(id===seq&&same())message.textContent='Unable to verify the summary format. Check the 35 rows, dates and review references.'}
 }
 input.onchange=()=>{linked=null;return loadReview(input.files[0])};
 refresh();
}
return {evaluate,open,allowed,clear,readiness};
})();
