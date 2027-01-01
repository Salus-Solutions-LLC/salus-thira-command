const $ = s => document.querySelector(s);
let currentView='overview';
let currentRole=localStorage.getItem('salus_role')||'Assessment Director';
let currentUser=localStorage.getItem('salus_user')||'Local Operator';
let activeAssessmentId=Number(localStorage.getItem('salus_assessment_id')||0);
let validatingImprovementId=null;
let overridingThreatId=null;
let editingRecord=null;
let editingSharedWebLinkId=null;
let systemMode={auth_mode:'prototype',version:'2.2.0',restore_enabled:false};
let accessState=null;
let workspaceState=null;
let copDecisionRequests=[];
let copDecisionSources=[];
const PRODUCT_TERMS=window.SalusProductTerms||{salcapa:{name:'SalCAPA™'},salintel:{name:'SalINTEL™'},salthira:{name:'SalTHIRA™'},salops:{name:'SalOPS™'}};
const viewTitles={quality:'Quality and Continuous Improvement',public_feeds:'Public connections',programs:'Programs & newsletters',discovery:'Discovery Library',research_planning:'Research & Planning',overview:`${PRODUCT_TERMS.salcapa.name} Overview`,dashboard:`${PRODUCT_TERMS.salcapa.name} Command Center`,common_operating_picture:`${PRODUCT_TERMS.salcapa.name} Common Operating Picture`,salintel:`${PRODUCT_TERMS.salintel.name} Intelligence Overview`,salintel_domains:`${PRODUCT_TERMS.salintel.name} Type of Investigation`,assessments:`${PRODUCT_TERMS.salthira.name} Risk Assessments`,salthira:`${PRODUCT_TERMS.salthira.name} Risk Assessments`,salops:`${PRODUCT_TERMS.salops.name} Operations & Requests`,reports:`${PRODUCT_TERMS.salcapa.name} Reports`,level1a_staff:'Level 1A report work',shared_web_links:'Shared Web Links'};
const subtitles={quality:'Track findings, evidence and retests across Salus.',programs:'Plan events, review ideas and prepare unsent editions.',discovery:'Prepare public topics and manage private revisions.',overview:'See the situation, coordinate the work, and know what happens next.',dashboard:'Coordinate decisions, assignments, approvals, and action.',common_operating_picture:'See what is happening, what matters, and what has changed.',risk:'Calculated risk remains intact while accountable professional judgment is recorded separately.',priorities:'Transparent improvement ranking across consequence reduction, mission benefit, feasibility, sustainability, compliance, staffing, cost, and time.',reassessment:'Event-driven reassessment triggers from intelligence, incidents, exercises, changes, and completed improvements.',assessments:'Controlled workspaces for each THIRA engagement.',threats:'Evidence-based threats and hazards, screened and traceable.',scenarios:'Credible operating conditions, consequences, assumptions, and decisions.',capabilities:'Required outcomes measured against demonstrated performance.',evidence:'Controlled evidence with verification, validity, lifecycle review, and stale-evidence reassessment.',gaps:'Required capability versus demonstrated capability.',improvements:'Competing improvement alternatives, costs, and expected benefit.',decisions:'Approve, defer, reject, transfer, monitor, or accept risk.',accepted_risks:'Accepted risk remains active, owned, reviewable, and traceable until formally closed or superseded.',implementation:'Track approved actions through completion, evidence-based validation, and closure.',reports:'Executive reports preserved from authoritative assessment records.',trace:'Trace each finding from mission through decision.',attachments:'Controlled evidence attachments with file integrity hashes.',governance:'Workflow transitions, scope-change approvals, assessment versions, and revision history.',audit:'Governed activity and version history.',backups:'Integrity-verified backup packages, recovery controls, and restore safeguards.',security:'Operational readiness, security events, identity, storage, and protection controls.',shared_web_links:'Shared website addresses and descriptions for Salus personnel.',salintel_domains:'Investigate, qualify, and govern knowledge across SalINTEL domains.',configuration:'Industry profiles, assessment weighting, and role-aware access.'};

function authHeaders(){return ['session','oidc'].includes(systemMode.auth_mode)?{}:{'X-Salus-Role':currentRole,'X-Salus-User':currentUser,'X-Salus-Tenant':'1'}}
async function api(url,opts={}){const r=await fetch(url,{headers:{'Content-Type':'application/json',...authHeaders(),...(opts.headers||{})},...opts}); if(!r.ok) throw Object.assign(new Error(await r.text()),{status:r.status}); return r.json();}
async function getActiveAssessment(){const rows=await api('/api/assessments'); if(!rows.length)return null; let a=rows.find(x=>x.id===activeAssessmentId); if(!a){a=rows[0];activeAssessmentId=a.id;localStorage.setItem('salus_assessment_id',String(a.id));} return a;}
function scopedUrl(key){return key==='assessments'||!activeAssessmentId?'/api/'+key:`/api/${key}?assessment_id=${activeAssessmentId}`;}
function esc(v){return String(v??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));}
function fmtMoney(v){return new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(Number(v||0))}
function fmtPackageDate(value){if(!value)return 'set in the written scope';const match=/^(\d{4})-(\d{2})-(\d{2})$/.exec(value);if(!match)return String(value);return new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(Date.UTC(Number(match[1]),Number(match[2])-1,Number(match[3]))));}
function badge(v){return `<span class="badge ${String(v||'').toLowerCase()}">${esc(v)}</span>`}
function setView(v){
  cancelDashboardLoad();
  window.SalusQuality?.clear();
  window.SalusPrograms?.clear();window.SalusFeeds?.clear();
  dismissObservationReview();
  closePublicMaps();
  currentView=v;
  globalThis.SalusBoardAlert?.view(v);
  if(v!=='overview')$('#content').innerHTML='<p class="home-message" role="status">Loading…</p>';
  const buttons=[...document.querySelectorAll('#nav button')];
  buttons.forEach(b=>b.classList.toggle('active',b.dataset.view===v));
  const activeButton=buttons.find(b=>b.dataset.view===v);
  const workAreaDisclosure=activeButton?.closest('details.nav-work-areas');
  if(workAreaDisclosure) workAreaDisclosure.open=true;
  $('#page-title').textContent=viewTitles[v]||v.replace(/\b\w/g,c=>c.toUpperCase());
  $('#page-subtitle').textContent=subtitles[v]||'';
  SalusHome.changed(v);
  return render();
}
[...document.querySelectorAll('#nav button')].forEach(b=>b.onclick=()=>setView(b.dataset.view));
function isProtectedMember(){return workspaceState?.experience==='Protected Member';}
function syncStaffResearchNavigation(){
  const rp=document.querySelector('#nav [data-view="research_planning"]');
  if(!rp)return;
  const staff=workspaceState?.experience==='Salus Personnel' && workspaceState.role===currentRole;
  const label=document.querySelector('#workspace-kind');
  if(label)label.textContent=staff?'Salus staff workspace':isProtectedMember()?'Protected Member workspace':'Private workspace';
  const show=Boolean(staff && ['System Administrator','Assessment Director'].includes(currentRole)
    && ['oidc','session'].includes(systemMode.auth_mode) && accessState?.role===currentRole);
  rp.hidden=!show;
  rp.style.display=show?'':'none';
}
function researchLoadMessage(error){
  if(error?.status===401)return 'Your session has ended. Sign in again to see assigned work.';
  if(error?.status===403)return 'No assigned work is available for this sign-in. Salus internal work requires separate staff access.';
  return 'SalCAPA could not load assigned work. Reopen Research & Planning to try again.';
}
function applyWorkspaceNavigation(){
  syncStaffResearchNavigation();
  const protectedMember=isProtectedMember();
  document.querySelectorAll('#nav [data-salus-only="true"]').forEach(item=>{ item.hidden=protectedMember; });
  const adminOnly= !protectedMember && currentRole==='System Administrator';
  document.querySelectorAll('#nav [data-admin-only="true"]').forEach(item=>{ item.hidden=!adminOnly; item.style.display=adminOnly?'':'none'; });
  window.SalusDiscovery?.navigation();
  window.SalusPrograms?.navigation();
  const qualityButton=document.querySelector('#nav [data-view="quality"]');
  if(!window.SalusQuality?.allowed()){
    window.SalusQuality?.clear();
    if(qualityButton){qualityButton.hidden=true;qualityButton.style.display='none';}
  }
  window.SalusFeeds?.navigation();
  const level1aButton=document.querySelector('#nav [data-view="level1a"]');
  if(level1aButton){
    const available=protectedMember&&(systemMode.level1a_draft_available||systemMode.level1a_purchase_available);
    level1aButton.hidden=!available;
    level1aButton.style.display=available?'':'none';
  }
}

async function render(){syncStaffResearchNavigation();if(currentView==='quality')return window.SalusQuality?.allowed()?SalusQuality.open():setView('overview');if(currentView==='public_feeds')return window.SalusFeeds?.allowed()?SalusFeeds.open():setView('overview');if(currentView==='programs')return window.SalusPrograms?.allowed()?SalusPrograms.open():setView('overview');if(currentView==='discovery')return SalusDiscovery.open();if(currentView==='research_planning')return staffResearch();if(currentView==='level1a')return level1aView();try{if(currentView==='level1a_staff') return level1aStaffView(); if(currentView==='overview') return overview(); if(currentView==='dashboard'||currentView==='common_operating_picture') return dashboard(); if(currentView==='salintel') return salintel(); if(currentView==='salintel_domains') return salintelDomains(); if(currentView==='salops') return salops(); if(currentView==='salthira') return entityView('assessments'); if(currentView==='risk') return riskAnalytics(); if(currentView==='priorities') return prioritization(); if(currentView==='reassessment') return entityView('reassessment_triggers'); if(currentView==='trace') return trace(); if(currentView==='attachments') return attachments(); if(currentView==='governance') return governance(); if(currentView==='audit') return audit(); if(currentView==='backups') return backups(); if(currentView==='security') return securityReadiness(); if(currentView==='shared_web_links') return sharedWebLinks(); if(currentView==='implementation') return implementation(); if(currentView==='reports') return reports(); if(currentView==='configuration') return configuration(); return entityView(currentView);}catch(e){$('#content').innerHTML=`<div class="notice"><strong>Error</strong><br>${esc(e.message)}</div>`}}

async function overview(){
  return SalusHome.renderHome(`<p><strong>Recommended next step:</strong> Open the item shown above. Review the details before taking action.</p>
    <p><strong>Understand the Situation</strong> shows updates and the evidence behind them.</p>
    <p><strong>Coordinate the Work</strong> brings conversations and decisions together. Authorized people retain decision, approval, and operational authority.</p>`);
}

// Public references are optional. The external SDK runs only on a separate,
// approved viewer origin. Empty until the governed deployment supplies one.
const copViewerOrigin = '';
let disposePublicMaps = null;
let publicMapsModule = null;

function closePublicMaps(){
  window.SalusGeography?.clear();
  const dispose = disposePublicMaps;
  disposePublicMaps = null;
  if(dispose) dispose();
}

function configurePublicMaps(content, workspace, session){
  const permitted = () => Boolean(
    currentView === 'common_operating_picture' &&
    workspaceState === workspace && session && accessState === session &&
    workspace.experience === 'Salus Personnel' && currentRole !== 'Auditor' &&
    workspace.role === currentRole && session.role === currentRole &&
    workspace.user === currentUser && session.user === currentUser &&
    session.auth_mode === systemMode.auth_mode &&
    ['oidc','session'].includes(systemMode.auth_mode)
  );
  if(!permitted()) return;
  const hero = content.querySelector('.cop-hero');
  if(!hero) return;
  const panel = document.createElement('details');
  panel.className = 'card progressive-panel';
  panel.innerHTML = '<summary>Public city maps · Google Maps, Google Earth, Street View and Esri ArcGIS</summary><p class="subtle">Use Geographic picture for COP records. Use these links for public city centers only. Keep private locations, routes and Protected Member details out of external maps.</p><div role="status"></div><div class="cop-public-map"></div>';
  panel.setAttribute('aria-label','Public city maps');
  hero.after(panel);
  const message = panel.querySelector('[role=status]');
  const host = panel.querySelector('.cop-public-map');
  let desk, check, request = 0;
  function allowed(){return permitted() && panel.isConnected && panel.open}
  function reset(){
    ++request;
    clearInterval(check);
    if(desk) desk.destroy();
    desk = null;
    message.textContent = '';
  }
  disposePublicMaps = () => {reset();panel.remove()};
  panel.ontoggle = async () => {
    reset();
    if(!allowed()) return;
    const opening = request;
    message.textContent = 'Opening public maps…';
    try{
      if(window.SalusCopPublicMaps) publicMapsModule=Promise.resolve(window.SalusCopPublicMaps);
      if(!publicMapsModule) publicMapsModule = new Promise((resolve,reject)=>{
        const library = document.createElement('script');
        library.src = '/static/cop-public-maps.js';
        library.onload = () => window.SalusCopPublicMaps ? resolve(window.SalusCopPublicMaps) : reject();
        library.onerror = () => reject();
        document.head.append(library);
      }).catch(error=>{publicMapsModule=null;throw error});
      const maps = await publicMapsModule;
      if(opening !== request || !allowed()) return;
      message.textContent = copViewerOrigin
        ? 'Select a public city and choose Open interactive map here.'
        : 'Embedded Google Maps is offline. Select a public city to access the external map links.';
      desk = maps.mount(host,{authorized:allowed,viewerOrigin:copViewerOrigin});
      check = setInterval(()=>{
        if(!allowed()){reset();panel.remove()}
      },1000);
    }catch{
      if(opening === request && allowed())
        message.textContent = 'Public maps are unavailable. Close and reopen this section to retry.';
    }
  };
  // Open the local window automatically. The separate viewer requires an explicit choice.
  panel.open = true;
}
window.addEventListener('pagehide',closePublicMaps);

function renderDashboardData(d,session){
  const m=d.metrics,w=d.workspace,readiness=d.protective_readiness,see=d.see,threads=d.coordinate.threads,requests=d.act.decision_requests;copDecisionRequests=requests;
  copDecisionSources=[...see.intelligence.map(x=>({source_type:'intel_finding',source_id:x.id,title:x.title,member_summary:x.operational_significance||'',allowed_actions:['Set Priority','Request Action']})),...see.alerts.map(x=>({source_type:'reassessment_trigger',source_id:x.id,title:x.title,member_summary:'',allowed_actions:['Set Priority','Request Action']})),...see.accepted_risks.map(x=>({source_type:'accepted_risk',source_id:x.id,title:x.title,member_summary:x.residual_exposure||'',allowed_actions:['Risk Decision']})),...see.operations.map(x=>({source_type:'ops_request',source_id:x.id,title:x.title,member_summary:x.result_summary||'',allowed_actions:['Set Priority']}))];
  workspaceState=w;applyWorkspaceNavigation();SalusHome.shell(currentView);
  const isCop=currentView==='common_operating_picture';
  const canWrite=w.can_coordinate===true,memberAuthority=w.role==='Client Executive',salus=!isProtectedMember()&&w.role!=='Auditor';
  const intelligence=see.intelligence.map(x=>[esc(x.title),badge(x.credibility),esc(x.operational_significance),badge(x.status),salus?`<button class="btn secondary" onclick="createCopDecisionRequest('intel_finding',${x.id})">Prepare decision</button>`:'']);
  const alerts=see.alerts.map(x=>[`<span id="home-alert-${Number(x.id)}">${esc(x.title)}</span>`,badge(x.priority),badge(x.status),esc(x.due_at),salus?`<button class="btn secondary" onclick="createCopDecisionRequest('reassessment_trigger',${x.id})">Prepare decision</button>`:'']);
  const operations=[...see.operations.map(x=>[esc(x.title),badge(x.priority),badge(x.status),esc(x.result_summary),salus?`<button class="btn secondary" onclick="createCopDecisionRequest('ops_request',${x.id})">Prepare decision</button>`:'']),...see.engagements.map(x=>[esc(x.title),badge(x.service_type),badge(x.status),esc(x.member_status_summary),''])];
  const risks=see.accepted_risks.map(x=>[esc(x.title),esc(x.residual_exposure),badge(x.status),esc(x.review_date),salus?`<button class="btn secondary" onclick="createCopDecisionRequest('accepted_risk',${x.id})">Prepare decision</button>`:'']);
  const threadCards=threads.map(t=>`<article class="card coordination-thread" id="home-thread-${Number(t.id)}"><div class="section-title"><div><h3>${esc(t.subject)}</h3><span class="subtle">${badge(t.status)} ${t.assigned_contact?`· ${esc(t.assigned_contact_summary||t.assigned_contact)}`:'· Awaiting Salus assignment'}</span></div><div class="row-actions">${t.status==='Open'&&canWrite?`<button class="btn secondary" onclick="addCopMessage(${t.id})">Reply</button>`:''}${t.status==='Open'&&salus?`<button class="btn secondary" onclick="assignCopThread(${t.id})">Assign</button><button class="btn secondary" onclick="closeCopThread(${t.id})">Close</button>`:''}</div></div><div class="message-list">${t.messages.map(msg=>`<div class="message ${msg.author_role==='Client Executive'||msg.author_role==='Contributor'?'member':'salus'}"><strong>${esc(msg.author)}</strong><span>${esc(msg.author_role)} · ${esc(msg.created_at)}</span><p>${esc(msg.body)}</p>${msg.audience==='Internal'?'<em>Internal</em>':''}</div>`).join('')}</div></article>`).join('');
  const readinessCards=(readiness?.stages||[]).map((stage,index)=>`<article class="readiness-stage ${esc(stage.key)}"><span>${index+1}</span><div><h3>${esc(stage.label)}</h3><p>${esc(stage.description)}</p></div><strong>${stage.count}</strong></article>`).join('');
  const actionRows=requests.map(x=>[`<span id="home-decision-${Number(x.id)}">${esc(x.action_type)}</span>`,esc(x.title),esc(x.member_summary),esc(x.due_at),badge(x.status),x.status==='Awaiting Decision'&&memberAuthority?`<button class="btn" onclick="decideCopRequest(${x.id})">Decide</button>`:x.status==='Awaiting Decision'&&salus?`<button class="btn secondary" onclick="withdrawCopRequest(${x.id})">Withdraw</button>`:esc(x.decision||'Awaiting authority')]);

  const situation=`
    <div class="card cop-hero"><span>Common Operating Picture (COP) · See and understand</span><h2>What is happening now</h2><p>${esc(readiness?.promise||"See what matters, what has changed, and what may need attention.")}</p></div>
    <section class="readiness-overview"><div class="section-title"><div><h2>Protective work at a glance</h2><p class="subtle">This view reflects saved work and evidence. It is not a self-reported score.</p></div></div><div class="readiness-path">${readinessCards}</div></section>
    <div class="grid stats cop-stats">${metric('Qualified Intelligence',m.qualified_intelligence)}${metric('Needs Attention',m.priority_actions)}${metric('Decisions Waiting',m.pending_member_decisions)}${metric('Active Operations',m.active_operations)}</div>
    <section class="page-section"><div class="stage-heading"><span>1</span><div><h2>Needs Your Attention</h2><p>Assessment lifecycle items that may require review or follow-up.</p></div></div>${table(['Condition','Priority','Status','Due','Next step'],alerts)}</section>
    <section class="page-section"><div class="stage-heading"><span>2</span><div><h2>Intelligence and protective work</h2><p>Review qualified intelligence and active protection measures.</p></div></div>
      <div class="two-col grid"><div><div class="section-title"><h3>Intelligence</h3><span class="component intel">SalINTEL</span></div>${table(['Finding','Credibility','Why it matters','Status','Next step'],intelligence)}</div><div><div class="section-title"><h3>Operations and requests</h3><span class="component ops">SalOPS</span></div>${table(['Work','Priority or service','Status','Member summary','Next step'],operations)}</div></div>
    </section>
    <details class="card progressive-panel"><summary>Accepted risk, released work, and observations</summary><p class="subtle">Supporting records remain available for review without crowding the current picture.</p>
      <div class="section-title"><h3>Accepted risk</h3><span class="subtle">Protected Member review</span></div>${table(['Risk','What remains','Status','Review','Next step'],risks)}
      <div class="section-title"><h3 id="member-results">Released work and observations</h3></div>${table(['Type','Reference','Status','Updated'],[...see.deliverables.map(x=>[esc(x.report_type),`Assessment #${x.assessment_id}`,badge(x.status),esc(x.released_at)]),...see.observations.map(x=>['Observation',esc(x.record_key),badge(x.status),esc(x.updated_at)])])}
    </details>
    <div class="notice" style="margin-top:16px"><strong>What happens next:</strong> This picture presents saved information and evidence. Authorized people decide priorities, approvals, and operational action.</div>
    <section class="workspace-handoff"><div><h2>Does something need action?</h2><p>${isProtectedMember()?'Open Messages and decisions to see requests and conversations.':'Move to the Command Center to coordinate decisions, assignments, and approvals.'}</p></div><button class="action-link" onclick="setView('dashboard')">Coordinate action &gt;</button></section>`;

  const primaryAction=salus?'<p class="stage-guidance">Prepare a decision from its governed source in the Common Operating Picture.</p>':'';
  const activeAssessmentReference=`<input type="hidden" name="assessment_id" value="${activeAssessmentId||''}"><p class="subtle">${activeAssessmentId?'The active assessment is linked automatically. Change the active assessment above before starting this thread if the context should be different.':'No assessment is currently selected, so this thread will remain at the Protected Member workspace level.'}</p>`;
  const coordinateForm=canWrite?`<details class="card progressive-panel"><summary>Start a new coordination thread</summary><form id="cop-thread-form">${activeAssessmentReference}<label>Subject<input name="subject" maxlength="500" required></label><label>Message<textarea name="message" maxlength="12000" required></textarea></label><div class="form-actions"><button class="btn">Start coordination</button></div></form></details>`:'';
  const command=`
    <div class="card cop-hero"><span>Command Center · Coordinate and act</span><h2>Work that needs attention</h2><p>See what needs a decision, who owns the work, and what happens next.</p></div>
    <div class="grid stats command-stats">${metric('Needs Attention',m.priority_actions)}${metric('Decisions Waiting',m.pending_member_decisions)}${metric('Active Operations',m.active_operations)}</div>
    <section class="page-section"><div class="stage-heading"><span>1</span><div><h2>Needs Your Attention</h2><p>Decisions and requests that need an authorized person.</p></div></div>${primaryAction}${table(['Decision type','Subject','Why it matters','Due','Status','Next step'],actionRows)}</section>
    <section class="page-section"><div class="stage-heading"><span>2</span><div><h2>Current Work</h2><p>Open coordination, ownership, messages, and next steps.</p></div></div>${coordinateForm}<div class="thread-grid">${threadCards||'<div class="card subtle">No coordination work is open.</div>'}</div></section>
    <section class="workspace-handoff"><div><h2>Need the facts behind the work?</h2><p>${isProtectedMember()?'Open Updates and results for the latest assessment details.':'Return to the Common Operating Picture to see what is happening and why it matters.'}</p></div><button class="action-link" onclick="setView('common_operating_picture')">View the situation &gt;</button></section>`;

  closePublicMaps();
  $('#content').innerHTML=isCop?situation:command;
  if(isCop && salus) configurePublicMaps($('#content'),w,session);
  if(isCop) {
    const permitted=()=>currentView==='common_operating_picture' && session && session===accessState &&
      workspaceState===w && w.role===currentRole && session.role===currentRole &&
      w.user===currentUser && session.user===currentUser && SalusHome.valid(w,session);
    if(window.SalusGeography) SalusGeography.mount($('#content .cop-hero'),d,salus,permitted);
    else $('#content .cop-hero')?.insertAdjacentHTML('afterend','<p role="alert">Map unavailable. Use the record list below.</p>');
    if(window.SalusFeeds?.allowed()) void window.SalusFeeds.cop();
  }
  if (isCop && isProtectedMember()) {
    // Keep the final destination useful before and after a release. No issue action.
    const released = see.deliverables.filter(x=>x.status==='Released');
    const results = document.createElement('section');
    results.className = 'card';
    results.innerHTML = '<h2>Assessment results</h2>';
    if (released.length) {
      const link = document.createElement('button');
      link.className = 'btn secondary';
      link.type = 'button';
      link.textContent = 'View released work';
      link.onclick = () => {
        const panel = document.getElementById('member-results');
        if (!panel) return;
        panel.closest('details').open = true;
        panel.tabIndex = -1;
        panel.focus();
        panel.scrollIntoView({block:'center'});
      };
      results.append(link);
    } else {
      const message = document.createElement('p');
      message.textContent = 'No work has been released yet.';
      results.append(message);
    }
    $('#content').prepend(results);
  }
  SalusHome.prepareTables($('#content'));
  SalusHome.anchor(currentView);
  const form=$('#cop-thread-form');if(form)form.onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target),assessment=fd.get('assessment_id');await api('/api/salcapa/coordination/threads',{method:'POST',body:JSON.stringify({subject:fd.get('subject'),message:fd.get('message'),assessment_id:assessment?Number(assessment):null})});render();};
}
let dashboardLoad=null;
function cancelDashboardLoad(){
  const active=dashboardLoad;
  dashboardLoad=null;
  active?.abort();
}

async function dashboard(){
  cancelDashboardLoad();
  const view=currentView, session=accessState, user=currentUser, role=currentRole;
  const controller=new AbortController();
  dashboardLoad=controller;
  const current=()=>dashboardLoad===controller && view===currentView &&
    session===accessState && user===currentUser && role===currentRole;
  const host=$('#content');
  const slow=setTimeout(()=>{
    if(!current())return;
    const message=host.querySelector(':scope > .home-message[role="status"]');
    if(message)message.textContent='Still connecting. Current information is not yet available.';
  },8000);
  const timeout=setTimeout(()=>controller.abort(),45000);
  try{
    const d=await api('/api/salcapa/common-operating-picture',{signal:controller.signal});
    if(!current())return;
    if(controller.signal.aborted)throw new Error('Timeout');
    if(!session || session.user!==user || session.role!==role || !SalusHome.valid(d.workspace,session)){
      throw Object.assign(new Error('Workspace unavailable'),{status:403});
    }
    renderDashboardData(d,session);
  }catch(error){
    if(!current())return;
    closePublicMaps();
    copDecisionRequests=[];
    copDecisionSources=[];
    const box=document.createElement('section');
    box.className='card';
    const message=document.createElement('p');
    message.setAttribute('role','alert');
    const blocked=error?.status===401 || error?.status===403 || !session;
    message.textContent=blocked
      ? 'Access could not be verified. Check your sign-in and assigned workspace.'
      : 'Current information is unavailable. If the matter is urgent, use your backup communication plan.';
    box.append(message);
    if(!blocked){
      const retry=document.createElement('button');
      retry.className='btn secondary';
      retry.type='button';
      retry.textContent='Try again';
      retry.addEventListener('click',()=>{
        if(!current() || !box.isConnected || retry.disabled)return;
        retry.disabled=true;
        setView(view);
      });
      box.append(retry);
    }
    host.replaceChildren(box);
  }finally{
    clearTimeout(slow);
    clearTimeout(timeout);
  }
}
function metric(label,value){return `<div class="card metric"><span>${label}</span><strong>${value}</strong></div>`}
function table(headers,rows){return `<table><thead><tr>${headers.map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.length?rows.map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join('')}</tr>`).join(''):`<tr><td colspan="${headers.length}" class="subtle">No records yet.</td></tr>`}</tbody></table>`}
function chooseGovernedRecord(label,records,describe){if(!records.length){alert(`No eligible ${label.toLowerCase()} is available.`);return null;}const choice=prompt(`${label}:\n${records.map((item,index)=>`${index+1} — ${describe(item)}`).join('\n')}`,'1');if(choice===null)return null;const index=Number(choice)-1;if(!Number.isInteger(index)||index<0||index>=records.length){alert('Choose one of the listed records.');return null;}return records[index];}
async function addCopMessage(id){const body=prompt('Shared message:');if(!body)return;await api(`/api/salcapa/coordination/threads/${id}/messages`,{method:'POST',body:JSON.stringify({body,audience:'Shared'})});render();}
async function assignCopThread(id){const assigned_contact=prompt('Assigned Salus contact:');if(!assigned_contact)return;const member_contact_summary=prompt('Member-facing contact information:');if(!member_contact_summary)return;await api(`/api/salcapa/coordination/threads/${id}/assign`,{method:'POST',body:JSON.stringify({assigned_contact,member_contact_summary})});render();}
async function closeCopThread(id){const reason=prompt('Closure basis:');if(!reason)return;await api(`/api/salcapa/coordination/threads/${id}/close`,{method:'POST',body:JSON.stringify({reason})});render();}
async function createCopDecisionRequest(source_type,source_id){const source=copDecisionSources.find(x=>x.source_type===source_type&&x.source_id===source_id);if(!source){alert('Open the Common Operating Picture and choose a governed source before preparing a decision.');return;}const action_type=source.allowed_actions.length===1?source.allowed_actions[0]:prompt(`Decision type: ${source.allowed_actions.join(' or ')}`,source.allowed_actions[0]);if(!source.allowed_actions.includes(action_type))return;const member_summary=prompt('Member-facing decision context:',source.member_summary||'');if(!member_summary)return;const due_at=prompt('Due time (ISO 8601, optional):')||'';await api('/api/salcapa/decision-requests',{method:'POST',body:JSON.stringify({source_type:source.source_type,source_id:source.source_id,action_type,title:source.title,member_summary,due_at})});render();}
async function decideCopRequest(id){const item=copDecisionRequests.find(x=>x.id===id);if(!item)return;const decision=prompt(`Choose one: ${item.allowed_choices.join(', ')}`);if(!decision)return;const rationale=prompt('Decision rationale:');if(!rationale)return;const conditions=decision.includes('Conditions')?(prompt('Decision conditions:')||''):'';const authorized_amount=item.action_type==='Authorize Resources'&&decision.startsWith('Authorize')?Number(prompt('Authorized amount (USD):','0')||0):0;await api(`/api/salcapa/decision-requests/${item.id}/decide`,{method:'POST',body:JSON.stringify({decision,rationale,conditions,authorized_amount})});render();}
async function withdrawCopRequest(id){const reason=prompt('Withdrawal reason:');if(!reason)return;await api(`/api/salcapa/decision-requests/${id}/withdraw`,{method:'POST',body:JSON.stringify({reason})});render();}

const configs={
assessments:{title:'Assessment',fields:[['name','Name','text',1],['organization','Organization','text',1],['industry_profile_id','Selected industry profile','relation',{source:'industry-profiles',label:'name',required:false,createOnly:true}],['assessment_type','Type','select',['Enterprise','Facility','Program','Event','Executive','Regional']],['status','Status','select',['Draft','Scope Approved','Evidence Collection','Analysis','SME Review','Salus QA','Client Validation','Findings Finalized','Executive Decisions','Implementation','Validation','Active Monitoring','Reassessment']],['purpose','Purpose','textarea',1],['mission','Mission','textarea',1],['scope','Scope','textarea',1],['covered_operation','Covered operation or function','text',0],['requested_package_level','Requested evidence level (1 baseline, 2 validation, 3 specialist)','select',[0,1,2,3]],['requested_scope_band','Requested scope (A one unit, B compare units, C group priorities)','select',['','A','B','C']],['requested_access_variant','Requested Level 1A Assessment option (eligibility requires Salus review)','select',['','Access','Standard']],['exclusions','Exclusions','textarea',0],['executive_sponsor','Executive Sponsor','text',0],['assessment_director','Salus Assessment Director','text',0],['lead_assessor','Lead Assessor','text',0],['target_completion','Target Completion','date',0],['reassessment_date','Reassessment Date','date',0],['classification','Who can see this?','select',['Standard','Restricted','Sensitive','Highly Sensitive']]],cols:['id','name','organization','industry_profile_name_snapshot','assessment_type','requested_package_path','status','reassessment_date','reassessment_lifecycle_status','scope_locked','version']},
threats:{title:'Threat / Hazard',fields:[['name','Name','text',1],['category','Category','select',['Natural','Public Health','Technological','Cyber','Physical Security','Human Threat','Insider','Terrorism','Civil Disturbance','Supply Chain','Utility','Transportation','Financial','Personnel','Executive Threat','Geopolitical','Operational']],['description','Description','textarea',0],['likelihood','Likelihood (1-5)','number',1],['vulnerability','Vulnerability (1-5)','number',1],['consequence','Consequence (1-5)','number',1],['confidence','Confidence','select',['Low','Medium','High']],['trend','Trend','select',['Increasing','Stable','Decreasing','Unknown']],['inclusion_status','Inclusion','select',['Included - Scenario Required','Included - Monitor Only','Screened Out','Deferred Pending Evidence']],['basis','Basis / Evidence','textarea',0]],cols:['id','assessment_id','name','category','likelihood','vulnerability','consequence','confidence','trend','inclusion_status']},
scenarios:{title:'Scenario',fields:[['threat_id','Threat / Hazard','relation',{source:'threats',label:'name',required:true}],['title','Title','text',1],['narrative','Narrative','textarea',1],['initiating_event','Initiating Event','text',0],['location','Location','text',0],['duration','Duration','text',0],['operating_conditions','Operating Conditions','textarea',0],['dependencies','Dependencies','textarea',0],['decision_points','Decision Points','textarea',0],['assumptions','Assumptions','textarea',0],['uncertainties','Uncertainties','textarea',0],['life_safety','Life Safety (1-5)','number',1],['mission','Mission (1-5)','number',1],['operations','Operations (1-5)','number',1],['financial','Financial (1-5)','number',1],['legal_regulatory','Legal/Regulatory (1-5)','number',1],['reputation','Reputation (1-5)','number',1],['recovery','Recovery (1-5)','number',1],['evidence_confidence','Evidence Confidence','select',['Low','Medium','High']],['professional_override','Professional Override','text',0],['override_reason','Override Reason','textarea',0]],cols:['id','assessment_id','threat_id','title','duration','evidence_confidence','professional_override']},
capabilities:{title:'Capability',fields:[['scenario_id','Scenario','relation',{source:'scenarios',label:'title',required:false}],['name','Capability Name','text',1],['mission_area','Mission Area','text',0],['capability_family','Capability Family','text',0],['required_outcome','Required Outcome','textarea',1],['operating_conditions','Operating Conditions','textarea',0],['performance_metric','Performance Metric','text',0],['measurement_type','Measurement Type','select',['Percentage','Time','Count','Rate','Binary','Currency','Qualitative Rubric']],['measurement_unit','Unit','text',0],['comparator','Target Comparator','select',['>=','<=','=']],['required_standard','Required Standard','number',1],['current_performance','Current Performance','number',1],['responsible_function','Responsible Function','text',0],['owner','Owner','text',0],['dependencies','Dependencies','textarea',0],['evidence_required','Evidence Required','textarea',0],['confidence','Confidence','select',['Low','Medium','High']],['last_validated','Last Validated','date',0],['next_validation','Next Validation','date',0]],cols:['id','name','measurement_type','comparator','required_standard','current_performance','measurement_unit','attainment_percent','target_status','confidence']},
evidence:{title:'Evidence',fields:[['capability_id','Capability','relation',{source:'capabilities',label:'name',required:false}],['scenario_id','Scenario','relation',{source:'scenarios',label:'title',required:false}],['title','Title','text',1],['evidence_type','Type','select',['Policy','Plan','SOP','Contract','Training Record','Exercise Result','Interview','Observation','Inspection','System Record','Performance Data','Incident History','Photograph','Video','Financial Record','External Study','Regulatory Requirement','Intelligence','SME Judgment']],['source','Source','text',0],['owner','Owner','text',0],['evidence_date','Evidence Date','date',0],['valid_until','Valid Until','date',0],['reliability','Reliability','select',['Low','Medium','High']],['verification_status','Verification','select',['Pending','Verified','Conflicting']],['sensitivity','Who can see this?','select',['Standard','Restricted','Sensitive','Highly Sensitive']],['notes','Notes','textarea',0]],cols:['id','assessment_id','title','evidence_type','reliability','verification_status','lifecycle_status','valid_until','sensitivity']},
gaps:{title:'Gap',fields:[['capability_id','Capability','relation',{source:'capabilities',label:'name',required:true}],['gap_type','Gap Type','select',['People','Plans/Procedures','Policy/Governance','Training','Equipment','Technology','Facilities','Communications','Intelligence/Information','Logistics','Staffing','Contracts','Partnerships','Finance','Authority','Compliance','Continuity','Leadership/Decision Authority','Other']],['description','Description','textarea',1],['severity','Severity','select',['Low','Moderate','High','Critical']],['root_cause','Root Cause','textarea',0],['owner','Owner','text',0]],cols:['id','assessment_id','capability_id','gap_type','severity','owner','status','description']},
improvements:{title:'Improvement',fields:[['gap_id','Gap','relation',{source:'gaps',format:'gap',required:true}],['title','Title','text',1],['description','Description','textarea',0],['initial_cost','Initial Cost','number',0],['recurring_cost','Recurring Cost','number',0],['implementation_days','Implementation Days','number',0],['feasibility','Feasibility (1-5)','number',1],['consequence_reduction','Consequence Reduction (1-5)','number',1],['mission_benefit','Mission Benefit (1-5)','number',1],['sustainability','Sustainability (1-5)','number',1],['compliance_impact','Compliance Impact (1-5)','number',1],['staffing_impact','Staffing Impact (1-5)','number',1],['expected_capability_gain','Expected Capability Gain (points)','number',0],['dependencies','Dependencies','textarea',0],['owner','Owner','text',0]],cols:['id','assessment_id','gap_id','title','initial_cost','priority_score','status','validation_status']},
reassessment_triggers:{title:'Reassessment Trigger',fields:[['source','Source','select',['Manual','ThreatHub','Incident','Exercise','Leadership Change','Facility Change','Technology Change','Regulatory Change','Completed Improvement']],['trigger_type','Trigger Type','text',1],['description','Description','textarea',1],['severity','Severity','select',['Low','Moderate','High','Critical']],['affected_record_type','Affected Record Type','text',0],['affected_record_id','Affected Record ID','number',0],['status','Status','select',['Open','In Review','Resolved']],['assigned_to','Assigned To','text',0],['due_date','Due Date','date',0],['resolution','Resolution','textarea',0]],cols:['id','assessment_id','source','trigger_type','severity','status','assigned_to','due_date']},
decisions:{title:'Executive Decision',fields:[['improvement_id','Improvement','relation',{source:'improvements',label:'title',required:false}],['decision_type','Decision','select',['Approve','Approve with Conditions','Modify','Defer','Reject','Transfer Risk','Accept Risk','Continue Monitoring']],['rationale','Rationale','textarea',1],['funding_authorized','Funding Authorized','number',0],['conditions','Conditions / Reconsideration Trigger','textarea',0],['implementation_owner','Implementation / Risk Owner','text',0],['target_completion','Target Completion','date',0],['expected_residual_risk','Expected Residual Risk / Exposure','text',0],['review_date','Review Date','date',0]],cols:['id','assessment_id','improvement_id','decision_type','authority','funding_authorized','review_date','review_lifecycle_status']},
accepted_risks:{title:'Accepted Risk',allowCreate:false,allowDelete:false,fields:[['title','Risk Title','text',1],['risk_statement','Risk Statement','textarea',1],['residual_exposure','Residual Exposure','textarea',1],['owner','Risk Owner','text',1],['reconsideration_trigger','Reconsideration Trigger','textarea',1]],cols:['id','decision_id','title','authority','residual_exposure','owner','review_date','review_lifecycle_status','status']}
};

async function relationOptions(fields){
  const result={};
  const defs=fields.filter(f=>f[2]==='relation');
  await Promise.all(defs.map(async f=>{const cfg=f[3]||{}; result[f[0]]=await api(`/api/${cfg.source}?assessment_id=${activeAssessmentId}`);}));
  return result;
}
function relationLabel(row,cfg){
  if(cfg.format==='gap') return `#${row.id} · ${row.severity||''} · ${row.description||''}`;
  const text=row[cfg.label]||`#${row.id}`;
  return `#${row.id} · ${text}`;
}
async function entityView(key){
  const c=configs[key];
  if(key!=='assessments'&&!activeAssessmentId){const a=await getActiveAssessment();if(!a){$('#content').innerHTML='<div class="notice">Create an assessment first.</div>';return;}}
  const rows=await api(scopedUrl(key));
  const edit=editingRecord&&editingRecord.key===key?rows.find(r=>r.id===editingRecord.id):null;
  const displayFields=edit?c.fields.filter(f=>!(f[3]?.createOnly)):c.fields;
  const relations=await relationOptions(displayFields);
  const immutable=key==='decisions';
  const defaults=edit||{};
  const canCreate=c.allowCreate!==false;
  const integrityNotice=key!=='assessments'?'<div class="subtle" style="margin-bottom:10px">Assessment ownership is controlled by the active assessment. Related records are limited to this assessment and cannot be reassigned across assessments.</div>':'';
  const evidenceNotice=key==='evidence'?'<div class="subtle" style="margin-bottom:10px">Verification and lifecycle are separate controls. Validity is set when evidence is created; once stale, restoring Current status requires the governed Lifecycle Review action.</div>':'';
  const editor=(!canCreate&&!edit)?`<div class="notice"><strong>Accountable acceptance only.</strong><br>Accepted-risk records are created automatically from an authorized Executive Decision of <em>Accept Risk</em>. They cannot be deleted; close or supersede them with a documented basis.</div>`:`<div class="section-title"><h2>${edit?'Edit':'New'} ${c.title}</h2>${edit?'<button class="btn secondary" type="button" onclick="cancelEdit()">Cancel</button>':''}</div>${integrityNotice}${evidenceNotice}${immutable?'<div class="subtle" style="margin-bottom:10px">Executive decisions are append-only records. An Accept Risk decision requires a named authority, explicit residual exposure, and review date; it automatically creates an accountable Accepted Risk record.</div>':''}<form id="entity-form">${formHtml(displayFields,defaults,relations)}<div class="form-actions"><button class="btn">${edit?'Update':'Save'} ${c.title}</button></div></form>`;
  if(key==='assessments'){
    const assessmentAttention=rows.filter(r=>['Due','Overdue','Stale'].some(term=>String(r.reassessment_lifecycle_status||'').includes(term)));
    $('#content').innerHTML=`<div class="card"><span class="subtle">SalTHIRA™ · Identify risk and establish priorities</span><h2>Risk assessment workspaces</h2><p>Review current assessment work, see when reassessment needs attention, or start a governed assessment. Authorized people decide priorities and actions.</p></div><div class="section-title"><h2>Needs Your Attention</h2><span class="subtle">Reassessment records shown only when their lifecycle is due, overdue, or stale</span></div>${assessmentAttention.length?entityTable(key,c,assessmentAttention):'<div class="notice">No assessment reassessment lifecycle currently needs attention.</div>'}<div class="section-title"><h2>Current Work</h2><span class="subtle">${rows.length} assessment workspaces</span></div>${entityTable(key,c,rows)}<details ${edit?'open':''}><summary>${edit?'Update selected assessment':'Start a new risk assessment'}</summary><div class="card">${editor}</div></details><div class="notice" style="margin-top:16px"><strong>What happens next:</strong> SalTHIRA records evidence-based risk and priorities. Authorized people retain assessment, decision, approval, and operational authority.</div>`;
    if(systemMode.package_handoff_candidate_available && currentRole==='Client Executive' && rows.some(r=>r.id===activeAssessmentId)){
      const panel=document.createElement('div'); panel.className='card'; panel.style.marginTop='16px'; panel.innerHTML=`<h2>Connect a Protection Advisor receipt</h2><p>Use the one-time code shared by the prospect for this selected assessment. This sends the receipt to Salus for identity, authority and scope review. It does not approve a package or a price.</p><form id="advisor-handoff-claim"><label data-guidance-enhanced="true">One-time code<input name="claim_code" type="text" required autocomplete="off" maxlength="120"></label><label class="advisor-confirm" data-guidance-enhanced="true"><input name="confirm_requested_boundary" type="checkbox" required> I have selected the assessment whose requested operation and exclusions should be compared with this receipt.</label><div class="form-actions"><button class="btn">Send for Salus review</button></div></form><div id="advisor-handoff-result" role="status" aria-live="polite"></div>`;
      $('#content').appendChild(panel);
      panel.querySelector('form').onsubmit=async event=>{
        event.preventDefault(); const form=event.currentTarget, button=form.querySelector('button'), status=panel.querySelector('#advisor-handoff-result');
        const claimCode=String(new FormData(form).get('claim_code')||'').trim(); if(!claimCode)return;
        button.disabled=true; status.textContent='Checking the one-time code…';
        try{
          const result=await api(`/api/assessments/${activeAssessmentId}/advisor-package-handoff`,{method:'POST',body:JSON.stringify({claim_code:claimCode,confirm_requested_boundary:true})});
          form.reset(); status.textContent=result.status||'Sent to Salus for review.';
        }catch(error){status.textContent='The code could not be used for this assessment. Check that it is current and contact Salus if you need help.';}
        finally{button.disabled=false;}
      };
      const quotePanel=document.createElement('div'); quotePanel.className='card'; quotePanel.style.marginTop='16px';
      quotePanel.innerHTML='<h2>Your package quote</h2><p>Loading the current quote for this assessment…</p>';
      $('#content').appendChild(quotePanel);
      try{
        const quote=await api(`/api/assessments/${activeAssessmentId}/package-quote`);
        if(quote.status==='Awaiting Salus signer review'){
          quotePanel.innerHTML='<h2>Your package quote</h2><p>Your fixed-price Level 1A Assessment order must show one covered site or function, included work, exclusions, agreement and exact total before you pay. You may correct the selected unit. No purchase or work has started.</p>';
        }else{
        const fee=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'}).format(Number(quote.fee_cents)/100);
        const currentQuote=quote.status==='Quoted' || quote.status==='Authorized';
        const quoteHeading=currentQuote?'Your package quote':'Previous package quote — no current offer';
        const statusNotice=currentQuote?'':'<p class="notice">This quote is historical. Salus must review the changed scope or issue a new written quote before a new decision.</p>';
        quotePanel.innerHTML=`<h2>${quoteHeading}</h2>${statusNotice}<p><strong>${esc(quote.status)}</strong> · Level ${Number(quote.level)}${esc(quote.band)} ${esc(quote.variant||'')} · ${fee}</p><p><strong>Covered work:</strong> ${esc(quote.covered_operation)}<br><strong>Excluded:</strong> ${esc(quote.exclusions)}<br><strong>Included:</strong> ${esc(quote.included_work)}<br><strong>Reports:</strong> ${esc(quote.report_deliverables)}</p><p><strong>Your inputs:</strong> ${esc(quote.member_inputs)}<br><strong>Evidence and clarification:</strong> ${esc(quote.evidence_allowance)}; ${esc(quote.clarification_allowance)}</p><p><strong>Valid through:</strong> ${esc(fmtPackageDate(quote.valid_until))}<br><strong>Start and delivery:</strong> ${esc(fmtPackageDate(quote.start_date))} / ${esc(fmtPackageDate(quote.delivery_date))}<br><strong>Changes:</strong> ${esc(quote.change_triggers)}</p><p>Separate SalOPS services require their own quote. Read the exact agreement before making any decision.</p><a href="/api/package-agreements/${Number(quote.agreement_artifact_id)}/download" target="_blank" rel="noopener">Download the ${currentQuote?'written':'historical'} agreement</a>`;
        if(quote.status==='Quoted'){
          const approvalPanel=document.createElement('section');
          approvalPanel.className='card';
          approvalPanel.style.marginTop='16px';
          approvalPanel.innerHTML='<h3>Approve your agreement online</h3><p>First open and save the agreement above. Check that the covered work, exclusions and amount are correct. By approving, you attest that you can enter this agreement for the covered organization.</p><form id="package-agreement-approval"><label><input type="checkbox" name="reviewed" required> I have read the agreement and this exact quote.</label><label><input type="checkbox" name="authority" required> I am authorized to approve for the organization and agree to use this electronic record.</label><div class="form-actions"><button class="btn" type="submit">Approve agreement</button></div><p role="status" aria-live="polite"></p></form>';
          quotePanel.appendChild(approvalPanel);
          const approvalForm=approvalPanel.querySelector('form');
          const idempotencyKey=window.crypto.randomUUID().replace(/-/g,'');
          approvalForm.onsubmit=async event=>{
            event.preventDefault();
            if(!approvalForm.reportValidity())return;
            const button=approvalForm.querySelector('button');
            const status=approvalForm.querySelector('[role="status"]');
            button.disabled=true;
            status.textContent='Recording your approval…';
            try{
              await api('/api/assessments/'+activeAssessmentId+'/package-acceptance',{
                method:'POST',
                body:JSON.stringify({
                  quote_id:Number(quote.id),
                  quote_sha256:String(quote.content_sha256),
                  agreement_sha256:String(quote.agreement_sha256),
                  member_authority_basis:'I confirm I am authorized to approve this agreement for the covered organization.',
                  idempotency_key:idempotencyKey,
                  accept_quote_and_agreement:true
                })
              });
              status.textContent='Agreement approved. Checking the next step…';
              await render();
            }catch(error){
              const detail=String(error.message||'');
              status.textContent=detail.includes('Download the exact agreement')
                ?'Open and save the agreement above, then try again.'
                :detail.includes('superseded')||detail.includes('version does not match')
                  ?'The agreement or scope changed. Refresh this page and review the current quote.'
                  :'Approval could not be recorded. No payment was taken. Please try again or contact Salus.';
              button.disabled=false;
            }
          };
        }
        if(quote.status==='Authorized'){
          const paymentPanel=document.createElement('div');paymentPanel.className='card';paymentPanel.style.marginTop='16px';
          paymentPanel.innerHTML='<h2>Secure package payment</h2><p>Checking the payment for this exact accepted quote…</p>';
          $('#content').appendChild(paymentPanel);
          let verifiedPaid=false;
          try{
            const payment=await api(`/api/assessments/${activeAssessmentId}/package-checkout`);
            verifiedPaid=payment.status==='Paid';
            if(verifiedPaid){
              paymentPanel.innerHTML=`<h2>Payment verified</h2><p>Your payment matches this accepted Level ${Number(quote.level)}${esc(quote.band)} package and ${fee} quote.</p><p><a href="${esc(payment.receipt_url)}" target="_blank" rel="noopener">View and print your confidential payment receipt</a></p>`;
            }else{
              paymentPanel.innerHTML=`<h2>Complete your package payment</h2><p>Your accepted Level ${Number(quote.level)}${esc(quote.band)} package is ${fee}. Payment is handled by Stripe for this exact quote. The records request opens after Salus verifies payment.</p><button class="btn" type="button" id="start-package-checkout">Continue to secure checkout</button><p id="package-checkout-message" role="status" aria-live="polite"></p>`;
              paymentPanel.querySelector('#start-package-checkout').onclick=async event=>{
                const button=event.currentTarget,status=paymentPanel.querySelector('#package-checkout-message');
                button.disabled=true;status.textContent='Preparing the secure checkout…';
                try{
                  const result=await api(`/api/assessments/${activeAssessmentId}/package-checkout`,{method:'POST'});
                  if(result.status==='Paid'){render();return;}
                  const destination=new URL(result.checkout_url);
                  if(destination.protocol!=='https:'||destination.hostname!=='checkout.stripe.com')
                    throw new Error('Unexpected checkout destination');
                  window.location.assign(destination.href);
                }catch(error){
                  status.textContent='Secure checkout is unavailable. No payment was taken here. Contact Salus for help.';
                  button.disabled=false;
                }
              };
            }
          }catch(error){
            paymentPanel.innerHTML='<h2>Secure package payment</h2><p>Payment status is temporarily unavailable. The records request remains closed. Please contact Salus for help.</p>';
          }
          if(verifiedPaid){
          const intakePanel=document.createElement('div'); intakePanel.className='card'; intakePanel.style.marginTop='16px';
          $('#content').appendChild(intakePanel);
          try{
            const requestAssessment=activeAssessmentId;
            const intakePath=`/api/assessments/${requestAssessment}/package-intake`;
            const intake=await api(intakePath);
            if(requestAssessment!==activeAssessmentId||!intakePanel.isConnected)return;
            intakePanel.innerHTML=`<h2>Your Level 1 records request</h2><p>Salus has selected only the items needed for your agreed scope. An existing equivalent or short description is fine. If you do not have an item, tell us below. Do not enter personal directories, passwords, medical records or sensitive plans here.</p>${intake.items.length?intake.items.map(item=>`<section class="notice" style="margin-bottom:12px"><h3>${esc(item.title)}</h3><p><strong>Why:</strong> ${esc(item.decision_use)}<br><strong>Requested:</strong> ${esc(item.requested_form)}<br><strong>Equivalent:</strong> ${esc(item.acceptable_equivalent)}<br><strong>Status:</strong> <span id="intake-status-${Number(item.id)}">${esc(item.status)}</span></p><div class="row-actions">${['Not held','Not known','Prefer to discuss'].map(status=>`<button class="btn secondary" type="button" data-intake-id="${Number(item.id)}" data-intake-status="${esc(status)}">${esc(status)}</button>`).join('')}</div></section>`).join(''):'<p>Salus has not selected any records for this scope yet.</p>'}<p class="subtle">For sensitive records or annexes, ask Salus for a separate protected handling route.</p>`;
            intake.items.forEach(item=>{
              const section=intakePanel.querySelector(`#intake-status-${Number(item.id)}`)?.closest('section');
              if(!section)return;
              const forItem=file=>file.intake_request_id===item.id;
              const form=document.createElement('form');
              form.innerHTML=`<label>Send this requested record (PDF, Office document, CSV, text or image; up to 25 MB each, five per item)<input type="file" name="file" accept=".pdf,.docx,.xlsx,.csv,.txt,.png,.jpg,.jpeg" required></label><button class="btn secondary" type="submit">Upload file</button><div role="status" aria-live="polite"></div>`;
              const list=document.createElement('div');
              list.style.overflowWrap='anywhere';
              const refresh=document.createElement('button');
              refresh.type='button';refresh.className='btn secondary';
              refresh.textContent='Check file status';
              const status=form.querySelector('[role="status"]'),button=form.querySelector('button');
              const current=()=>requestAssessment===activeAssessmentId&&section.isConnected;
              function displayFiles(data){
                const row=data.items.find(entry=>entry.id===item.id);
                if(!row||data.quote_id!==intake.quote_id)throw new Error('Records request changed');
                const files=data.uploads.filter(forItem);
                const waiting=data.pending_uploads.filter(forItem);
                list.replaceChildren();
                function addFile(file,cleared){
                  const line=document.createElement('p');
                  if(cleared&&file.scan_status==='Clean'&&Number.isSafeInteger(file.id)&&file.id>0){
                    const link=document.createElement('a');
                    link.href=`/api/package-intake-files/${file.id}/download`;
                    link.textContent=file.original_name;
                    line.append(link,' — security scan cleared');
                  }else{
                    line.textContent=file.original_name+(file.status==='Pending'?' — security scan pending. Do not resend.':' — on hold. Contact Salus before sending again.');
                  }
                  list.append(line);
                }
                files.forEach(file=>addFile(file,true));
                waiting.forEach(file=>addFile(file,false));
                section.querySelector(`#intake-status-${Number(item.id)}`).textContent=row.status;
              }
              section.append(form,list,refresh);
              displayFiles(intake);
              async function checkFiles(){
                list.replaceChildren();
                const data=await api(intakePath);
                if(current())displayFiles(data);
              }
              refresh.onclick=async()=>{
                if(!current()||button.disabled)return;
                button.disabled=refresh.disabled=true;
                try{await checkFiles();status.textContent='File status updated.';}
                catch{status.textContent='Status unavailable. Check with Salus before sending again.';}
                finally{button.disabled=refresh.disabled=false;}
              };
              form.onsubmit=async event=>{
                event.preventDefault();
                if(!current()||button.disabled)return;
                const selected=form.elements.namedItem('file').files?.[0];if(!selected)return;
                button.disabled=refresh.disabled=true;
                status.textContent='Sending file for screening…';
                try{
                  const body=new FormData();body.append('file',selected);
                  const response=await fetch(`${intakePath}/${Number(item.id)}/files`,{method:'POST',headers:authHeaders(),body});
                  if(!response.ok)throw new Error('Upload unconfirmed');
                  // Pending scan IDs and saved file IDs belong to separate tables.
                  // Only the refreshed records request can supply a download link.
                  form.reset();
                  await checkFiles();
                  status.textContent='File received. Check its screening status below.';
                }catch(error){list.replaceChildren();status.textContent='Transfer status uncertain. Check file status or contact Salus before sending again.';}
                finally{button.disabled=refresh.disabled=false;}
              };
            });
            intakePanel.querySelectorAll('button[data-intake-id]').forEach(button=>button.onclick=async()=>{
              button.disabled=true;
              try{
                const result=await api(`/api/assessments/${activeAssessmentId}/package-intake/${Number(button.dataset.intakeId)}`,{method:'PATCH',body:JSON.stringify({status:button.dataset.intakeStatus})});
                intakePanel.querySelector(`#intake-status-${Number(result.item_id)}`).textContent=result.status;
              }catch(error){button.closest('section').insertAdjacentHTML('beforeend','<p role="alert">This response was not saved. Please try again or contact Salus.</p>');}
              finally{button.disabled=false;}
            });
          }catch(error){intakePanel.innerHTML='<h2>Your Level 1 records request</h2><p>The records list is temporarily unavailable. Please contact Salus before sending files.</p>';}
          }
        }
        }
      }catch(error){quotePanel.innerHTML='<h2>Your package quote</h2><p>No current approved quote is available for this selected assessment. Salus must confirm the scope and capacity before offering one.</p>';}
    }
    if(systemMode.package_handoff_candidate_available && ['Assessment Director','System Administrator'].includes(currentRole) && rows.some(r=>r.id===activeAssessmentId)){
      const releasePanel=document.createElement('div'); releasePanel.className='card'; releasePanel.style.marginTop='16px';
      releasePanel.innerHTML='<h2>Integrated report release check</h2><p>Checking the current analytical records and open approval steps…</p>';
      $('#content').appendChild(releasePanel);
      try{
        const readiness=await api(`/api/assessments/${activeAssessmentId}/package-release-readiness`);
        releasePanel.innerHTML=`<h2>Integrated report release check</h2><p><strong>${esc(readiness.status)}</strong> — These checks show what Salus still needs before the integrated client report can be issued. A saved draft or comparison is not approval.</p><p>${readiness.reports.length?readiness.reports.map(item=>`${esc(item.product)} version ${Number(item.version_no)} (${esc(item.status)})`).join(' · '):'No working analytical records are registered yet.'}</p><ul>${readiness.blockers.map(item=>`<li>${esc(item)}</li>`).join('')}</ul>`;
      }catch(error){releasePanel.innerHTML='<h2>Integrated report release check</h2><p>Release status is unavailable for this selected assessment. No report should be treated as issued from this screen.</p>';}
      const reviewPanel=document.createElement('div'); reviewPanel.className='card'; reviewPanel.style.marginTop='16px';
      reviewPanel.innerHTML='<h2>Protection Advisor receipts awaiting Salus review</h2><p>Compare the prospect receipt with the Member request. Record three separate reasons for a match. This review only prepares a quote; it does not approve a purchase.</p><div id="advisor-review-list">Loading claimed receipts…</div><div id="advisor-review-detail"></div>';
      $('#content').appendChild(reviewPanel);
      try{
        const claimed=await api(`/api/assessments/${activeAssessmentId}/advisor-package-handoffs`);
        const list=reviewPanel.querySelector('#advisor-review-list');
        list.innerHTML=claimed.handoffs.length?claimed.handoffs.map((h,i)=>`<div class="row-actions"><span>${esc(h.receipt_id)} · revision ${Number(h.revision_no)} · ${esc(h.status)}</span><button class="btn secondary" type="button" data-handoff-index="${i}">Compare</button></div>`).join(''):'<p>No claimed receipts for this assessment.</p>';
        list.querySelectorAll('button[data-handoff-index]').forEach(button=>button.onclick=()=>showAdvisorHandoffReview(activeAssessmentId,claimed.handoffs[Number(button.dataset.handoffIndex)],reviewPanel));
      }catch(error){reviewPanel.querySelector('#advisor-review-list').textContent='Claimed receipts are unavailable. Please contact Salus support.';}
      const intakeReview=document.createElement('div'); intakeReview.className='card'; intakeReview.style.marginTop='16px';
      $('#content').appendChild(intakeReview);
      try{
        const intake=await api(`/api/assessments/${activeAssessmentId}/package-intake`);
        const requested=new Set(intake.items.map(item=>item.item_key));
        intakeReview.innerHTML=`<h2>Tailor the Level 1 records request</h2><p>Select only records that could change this Member's agreed decision. The Member can identify missing records or upload a requested non-sensitive file after authorization. Existing requests will not be duplicated.</p><form id="package-intake-select">${intake.catalog.map(item=>`<label class="advisor-confirm" data-guidance-enhanced="true"><input type="checkbox" name="item_key" value="${esc(item.key)}" ${requested.has(item.key)?'disabled':''}><span><strong>${esc(item.title)}</strong> — ${esc(item.decision_use)}${requested.has(item.key)?' (already requested)':''}</span></label>`).join('')}<label data-guidance-enhanced="true">Why these items matter for this agreed boundary<textarea name="request_reason" minlength="12" maxlength="1000" required></textarea></label><div class="form-actions"><button class="btn">Send selected request</button></div></form><div id="package-intake-result" role="status" aria-live="polite"></div>`;
        intakeReview.querySelector('form').onsubmit=async event=>{
          event.preventDefault();const form=event.currentTarget,selected=[...form.querySelectorAll('input[name="item_key"]:checked')].map(input=>input.value),status=intakeReview.querySelector('#package-intake-result');
          if(!selected.length){status.textContent='Select at least one new item.';return;}
          const button=form.querySelector('button');button.disabled=true;
          try{await api(`/api/assessments/${activeAssessmentId}/package-intake`,{method:'POST',body:JSON.stringify({item_keys:selected,request_reason:form.elements.namedItem('request_reason').value.trim()})});status.textContent='Selected records requested for this authorized package.';selected.forEach(key=>{const input=[...form.querySelectorAll('input[name="item_key"]')].find(item=>item.value===key);if(input)input.disabled=true;});form.reset();}
          catch(error){status.textContent='The request was not saved. Check the selected scope and try again.';}
          finally{button.disabled=false;}
        };
      }catch(error){intakeReview.innerHTML='<h2>Level 1 records request</h2><p>Records may be requested after the Member has authorized this package and its scope is current.</p>';}
    }
  }else{
  $('#content').innerHTML=`<div class="split"><div class="card">${editor}</div><div><div class="section-title"><h2>${c.title} Register</h2><span class="subtle">${rows.length} records</span></div>${entityTable(key,c,rows)}</div></div>`;
  }
  const form=$('#entity-form');
  if(form&&key==='capabilities'){const mt=form.elements.measurement_type,cmp=form.elements.comparator;if(mt&&cmp){const sync=()=>{if(mt.value==='Binary')cmp.value='=';};mt.onchange=sync;sync();}}
  if(form) form.onsubmit=async e=>{e.preventDefault(); const data={}; new FormData(e.target).forEach((v,k)=>{const field=c.fields.find(f=>f[0]===k); const type=field?.[2]; if(v===''){if(type==='relation')data[k]=null;return;} data[k]=(type==='number'||type==='relation'||k==='requested_package_level')?Number(v):v}); if(!edit&&key!=='assessments')data.assessment_id=activeAssessmentId; if(!edit&&key==='decisions')data.authority=currentUser; if(edit) await api(`/api/${key}/${edit.id}`,{method:'PUT',body:JSON.stringify(data)}); else {const created=await api('/api/'+key,{method:'POST',body:JSON.stringify(data)}); if(key==='assessments'){activeAssessmentId=created.id;localStorage.setItem('salus_assessment_id',String(created.id));await renderAssessmentSelector();}} editingRecord=null; render();};
}
async function showAdvisorHandoffReview(assessmentId,handoff,panel){
  const detail=panel.querySelector('#advisor-review-detail'),base=`/api/assessments/${assessmentId}/advisor-package-handoff/${encodeURIComponent(handoff.handoff_key)}`;
  detail.textContent='Loading the comparison…';
  try{
    const packet=await api(`${base}/review-packet`),prospect=packet.prospect_receipt,member=packet.member_request;
    detail.innerHTML=`<h3>Compare receipt ${esc(prospect.id)} · revision ${Number(prospect.revision)}</h3><p><a href="${base}/receipt.pdf" target="_blank" rel="noopener">Download and inspect the saved receipt PDF</a> and confirm its revision and content before recording a review.</p><div class="split"><div><h4>Prospect stated</h4><p>Organization: ${esc(prospect.organization)}<br>Boundary: ${esc(prospect.requested_boundary)}<br>Location: ${esc(prospect.requested_location)}<br>Possible path: ${esc(prospect.possible_path)}</p></div><div><h4>Member requested</h4><p>Organization: ${esc(member.organization)}<br>Covered operation: ${esc(member.covered_operation)}<br>Exclusions: ${esc(member.exclusions)}<br>Level and band: ${esc(member.level)}${esc(member.band)}</p></div></div><p>${esc(packet.review_limit)}</p>${handoff.status==='Claimed'?`<form id="advisor-handoff-review"><label data-guidance-enhanced="true">How did you verify the organization match?<textarea name="organization_match_basis" minlength="12" maxlength="1000" required></textarea></label><label data-guidance-enhanced="true">How did you verify the covered boundary and exclusions?<textarea name="covered_boundary_basis" minlength="12" maxlength="1000" required></textarea></label><label data-guidance-enhanced="true">How did you verify the Member decision role?<textarea name="decision_role_basis" minlength="12" maxlength="1000" required></textarea></label><label class="advisor-confirm" data-guidance-enhanced="true"><input name="confirm_exact_receipt" type="checkbox" required> I downloaded and inspected the saved PDF and compared this exact receipt revision.</label><div class="form-actions"><button class="btn">Record review for quote preparation</button></div></form>`:'<p>This receipt has already been reviewed for quote preparation.</p>'}<div id="advisor-review-result" role="status" aria-live="polite"></div>`;
    const form=detail.querySelector('#advisor-handoff-review');
    if(form)form.onsubmit=async event=>{
      event.preventDefault(); const button=form.querySelector('button'),status=detail.querySelector('#advisor-review-result'); button.disabled=true;
      try{
        const values=Object.fromEntries(new FormData(form));
        const result=await api(`${base}/review`,{method:'POST',body:JSON.stringify({assessment_version:Number(member.assessment_version),organization_match_basis:values.organization_match_basis,covered_boundary_basis:values.covered_boundary_basis,decision_role_basis:values.decision_role_basis,confirm_exact_receipt:true})});
        form.remove(); status.textContent=result.status;
      }catch(error){status.textContent='Review could not be recorded. Reopen the current receipt and assessment, then try again.';button.disabled=false;}
    };
  }catch(error){detail.textContent='The comparison is unavailable or has changed. Refresh the assessment and contact Salus support if needed.';}
}
function formHtml(fields,record={},relations={}){return `<div class="form-grid">${fields.map(f=>{const [name,label,type,opt]=f; const wide=type==='textarea'?'wide':''; const val=record[name]??''; if(type==='select'){const accessField=['classification','sensitivity'].includes(name);return `<label class="${wide}">${label}<select name="${name}">${opt.map(o=>`<option value="${esc(o)}" ${String(o)===String(val)?'selected':''}>${esc(accessField&&o==='Restricted'?'Limited Access — Only people working this matter':o)}</option>`).join('')}</select>${accessField?'<span class="field-help">Standard uses normal access. Sensitive is need-to-know. Highly Sensitive is named people only. Sharing with a Protected Member is a separate decision.</span>':''}</label>`;} if(type==='relation'){const cfg=opt||{};const rows=relations[name]||[];const empty=cfg.required?'':`<option value="">None / Not linked</option>`;const options=rows.map(r=>`<option value="${r.id}" ${String(r.id)===String(val)?'selected':''}>${esc(relationLabel(r,cfg))}</option>`).join('');return `<label>${label}<select name="${name}" ${cfg.required?'required':''}>${empty}${options||'<option value="">No eligible records available</option>'}</select></label>`;} if(type==='textarea') return `<label class="${wide}">${label}<textarea name="${name}" ${opt===1?'required':''}>${esc(val)}</textarea></label>`; return `<label class="${wide}">${label}<input name="${name}" type="${type}" ${type==='number'?'step="any"':''} value="${esc(val)}" ${opt===1?'required':''}></label>`}).join('')}</div>`}
function entityTable(key,c,rows){
  let headers=c.cols.map(x=>x.replaceAll('_',' ')); headers.push('');
  return table(headers,rows.map(r=>[...c.cols.map(col=>{let v=r[col]; if(col==='requested_package_path'){const n=Number(r.requested_package_level||0),b=r.requested_scope_band||'',x=r.requested_access_variant||'';return esc(n&&b?'Requested Level '+n+b+(x?' '+x:''):'Not scoped yet')}; if(col==='status'||col==='severity'||col==='confidence'||col==='verification_status'||col==='lifecycle_status'||col==='review_lifecycle_status'||col==='reassessment_lifecycle_status'||col==='decision_type') return badge(v); if(col.includes('cost')||col==='funding_authorized') return fmtMoney(v); if(col==='priority_score') return Number(v||0).toFixed(1); if(col==='attainment_percent') return Number(v||0).toFixed(1)+'%'; if(col==='target_status') return badge(v); if(col==='scope_locked') return v?'Locked':'Open'; return esc(v)}),
    key==='decisions'?`<div class="row-actions"><span class="subtle">Immutable</span><button class="btn secondary" onclick="reviewExecutiveDecision(${r.id},'${esc(r.review_date||'')}')">Controlled Review</button></div>`:
    key==='assessments'?`<div class="row-actions"><button class="btn secondary" onclick="editEntity('assessments',${r.id})">Edit</button><button class="btn secondary" onclick="reviewAssessmentReassessment(${r.id},'${esc(r.reassessment_date||'')}')">Reassessment Review</button></div>`:
    key==='evidence'?`<div class="row-actions"><button class="btn secondary" onclick="editEntity('evidence',${r.id})">Edit</button><button class="btn secondary" onclick="reviewEvidenceLifecycle(${r.id},'${esc(r.valid_until||'')}')">Lifecycle Review</button><button class="btn secondary" onclick="del('evidence',${r.id})">Delete</button></div>`:
    key==='gaps'?`<div class="row-actions"><button class="btn secondary" onclick="editEntity('gaps',${r.id})">Edit</button><button class="btn secondary" onclick="transitionGap(${r.id},'${esc(r.status)}')">Change State</button></div>`:
    key==='improvements'?`<div class="row-actions"><button class="btn secondary" onclick="editEntity('improvements',${r.id})">Edit</button><button class="btn secondary" onclick="transitionImprovement(${r.id},'${esc(r.status)}')">Change State</button></div>`:
    key==='accepted_risks'?`<div class="row-actions"><button class="btn secondary" onclick="editEntity('accepted_risks',${r.id})">Update Record</button>${r.status==='Active'||r.status==='Under Review'?`<button class="btn secondary" onclick="transitionAcceptedRisk(${r.id},'${esc(r.status)}')">Change State</button><button class="btn secondary" onclick="reviewAcceptedRisk(${r.id},'${esc(r.review_date||'')}')">Controlled Review</button>`:'<span class="subtle">Terminal record</span>'}</div>`:
    c.allowDelete===false?`<div class="row-actions"><button class="btn secondary" onclick="editEntity('${key}',${r.id})">Review / Update</button></div>`:`<div class="row-actions"><button class="btn secondary" onclick="editEntity('${key}',${r.id})">Edit</button><button class="btn secondary" onclick="del('${key}',${r.id})">Delete</button></div>`]));
}
function editEntity(key,id){editingRecord={key,id}; entityView(key)}
function cancelEdit(){editingRecord=null; render()}
async function del(k,id){if(!confirm('Delete this record? This action is audit logged.')) return; await api(`/api/${k}/${id}`,{method:'DELETE'}); editingRecord=null; render();}
async function reviewEvidenceLifecycle(id,currentValidUntil=''){const validUntil=prompt('New valid-until date (YYYY-MM-DD). This controlled review restores lifecycle status to Current.',currentValidUntil||'');if(!validUntil)return;const note=prompt('Document the lifecycle review basis / validation performed:','');if(!note)return;await api(`/api/evidence/${id}/lifecycle-review`,{method:'POST',body:JSON.stringify({valid_until:validUntil,review_note:note})});render();}
async function transitionGap(id,current){const status=prompt('New gap state: Open, Under Review, Mitigating, or Closed.',current||'Open');if(!status||status===current)return;const reason=prompt('Document the reason for this governed gap transition:','');if(!reason)return;await api(`/api/gaps/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason})});render();}
async function transitionImprovement(id,current){const status=prompt('New improvement state: Proposed, Under Review, Approved, In Progress, Complete, Deferred, or Rejected.',current||'Proposed');if(!status||status===current)return;const reason=prompt('Document the reason for this governed improvement transition:','');if(!reason)return;await api(`/api/improvements/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason})});render();}
async function reviewAcceptedRisk(id,currentReviewDate=''){const nextReview=prompt('Next review date (YYYY-MM-DD). It must be in the future.',currentReviewDate||'');if(!nextReview)return;const outcome=prompt('Document the accepted-risk review outcome and continued acceptance basis:','');if(!outcome)return;await api(`/api/accepted-risks/${id}/review`,{method:'POST',body:JSON.stringify({next_review_date:nextReview,review_outcome:outcome})});render();}
async function transitionAcceptedRisk(id,current){const status=prompt('New accepted-risk state: Under Review, Closed, or Superseded. Use Controlled Review to return an Under Review record to Active.',current==='Active'?'Under Review':'');if(!status||status===current)return;const reason=prompt('Document the authority basis for this accepted-risk transition:','');if(!reason)return;await api(`/api/accepted-risks/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason})});render();}
async function reviewAssessmentReassessment(id,currentDate=''){const nextDate=prompt('Next assessment reassessment date (YYYY-MM-DD). It must be in the future.',currentDate||'');if(!nextDate)return;const outcome=prompt('Document the reassessment review outcome and basis:','');if(!outcome)return;await api(`/api/assessments/${id}/reassessment-review`,{method:'POST',body:JSON.stringify({next_reassessment_date:nextDate,review_outcome:outcome})});render();}
async function reviewExecutiveDecision(id,currentDate=''){const nextDate=prompt('Next executive decision review date (YYYY-MM-DD). It must be in the future.',currentDate||'');if(!nextDate)return;const outcome=prompt('Document the decision review outcome and continued governance basis:','');if(!outcome)return;await api(`/api/decisions/${id}/review`,{method:'POST',body:JSON.stringify({next_review_date:nextDate,review_outcome:outcome})});render();}

async function trace(){const a=await getActiveAssessment(); if(!a){$('#content').innerHTML='<div class="notice">Create an assessment first.</div>';return} const id=a.id; const d=await api('/api/trace/'+id); let html=`<div class="notice"><strong>${esc(d.assessment.name)}</strong><br>${esc(d.assessment.mission)}</div><div class="card tree"><ul>`; for(const t of d.threats){const ov=t.active_risk_override;html+=`<li><span class="trace-node"><strong>Threat:</strong> ${esc(t.name)} · Raw risk ${t.risk_raw}${ov?` · Professional ${esc(ov.assigned_band)} ${ov.assigned_score} by ${esc(ov.authority)}`:''}</span>${t.risk_overrides?.length?`<ul><li><span class="trace-node"><strong>Professional Override History:</strong> ${t.risk_overrides.length} record(s); calculated risk remains separately preserved</span></li></ul>`:''}<ul>`; for(const s of t.scenarios){html+=`<li><span class="trace-node"><strong>Scenario:</strong> ${esc(s.title)}</span><ul>`; for(const c of s.capabilities){html+=`<li><span class="trace-node"><strong>Capability:</strong> ${esc(c.name)} · ${esc(c.comparator)} ${esc(c.required_standard)} ${esc(c.measurement_unit)} · Current ${esc(c.current_performance)} ${esc(c.measurement_unit)} · Attainment ${Number(c.attainment_percent||0).toFixed(1)}%</span><ul>`; for(const g of c.gaps){html+=`<li><span class="trace-node"><strong>Gap:</strong> ${esc(g.description)} · ${esc(g.severity)}</span><ul>`; for(const i of g.improvements){html+=`<li><span class="trace-node"><strong>Improvement:</strong> ${esc(i.title)} · ${fmtMoney(i.initial_cost)} · ${esc(i.status)} · Validation ${esc(i.validation_status||'Pending')}</span><ul>`; for(const dec of i.decisions){html+=`<li><span class="trace-node"><strong>Decision:</strong> ${esc(dec.decision_type)} by ${esc(dec.authority)}</span>${dec.accepted_risk?`<ul><li><span class="trace-node"><strong>Accepted Risk:</strong> ${esc(dec.accepted_risk.title)} · ${esc(dec.accepted_risk.status)} · Review ${esc(dec.accepted_risk.review_date)}</span></li></ul>`:''}</li>`} html+='</ul></li>'} html+='</ul></li>'} html+='</ul></li>'} html+='</ul></li>'} html+='</ul></li>'} html+='</ul></div>'; $('#content').innerHTML=html;}

async function implementation(){
  const a=await getActiveAssessment(); if(!a){$('#content').innerHTML='<div class="notice">Create an assessment first.</div>';return}
  const [items,decisions,evidence]=await Promise.all([api('/api/improvements?assessment_id='+a.id),api('/api/decisions?assessment_id='+a.id),api('/api/evidence?assessment_id='+a.id)]);
  const decisionByImprovement={}; decisions.forEach(d=>{if(d.improvement_id) decisionByImprovement[d.improvement_id]=d});
  const rows=items.map(i=>{const d=decisionByImprovement[i.id]; const action=i.status==='Complete'?`<button class="btn secondary" onclick="beginImprovementValidation(${i.id})">${i.validation_status==='Pending'?'Validate':'Revalidate'}</button>`:'<span class="subtle">Complete first</span>'; return [i.id,esc(i.title),badge(i.status),badge(i.validation_status||'Pending'),esc(i.owner||''),fmtMoney(i.initial_cost),`<strong>${Number(i.priority_score).toFixed(1)}</strong>`,d?badge(d.decision_type):'<span class="subtle">Pending</span>',action]});
  let panel='';
  if(validatingImprovementId){
    const imp=items.find(x=>x.id===validatingImprovementId); const verified=evidence.filter(x=>x.verification_status==='Verified'&&x.lifecycle_status==='Current');
    panel=`<div class="card" style="margin-bottom:16px"><div class="section-title"><h2>Validate Improvement — ${esc(imp?.title||'')}</h2><button class="btn secondary" onclick="cancelImprovementValidation()">Cancel</button></div><p class="subtle">Validation is a governed action. It requires Verified evidence whose lifecycle is Current. Completion or approval alone never earns validated residual-risk credit.</p>${verified.length?`<form id="validation-form"><label>Verified Evidence<select name="evidence_id" required>${verified.map(e=>`<option value="${e.id}">#${e.id} — ${esc(e.title)}</option>`).join('')}</select></label><label>Validation Status<select name="validation_status"><option>Validated</option><option>Partially Validated</option><option>Failed</option></select></label><label>Validated Effectiveness (%)<input type="number" min="0" max="100" step="0.1" name="validated_effectiveness_percent" value="100" required></label><label>Validation Outcome<textarea name="validation_outcome" required></textarea></label><div class="form-actions"><button class="btn">Record Validation</button></div></form>`:'<div class="notice"><strong>No Verified evidence is available.</strong><br>Verify a Current evidence record before validating this improvement.</div>'}</div>`;
  }
  $('#content').innerHTML=`${panel}<div class="notice"><strong>Implementation discipline:</strong> marking an improvement Complete does not reduce validated risk. Completion opens a reassessment trigger; validated residual risk changes only after a controlled validation cites Verified evidence.</div>${table(['ID','Improvement','Status','Validation','Owner','Initial Cost','Priority','Decision','Validation Action'],rows)}`;
  const form=$('#validation-form'); if(form) form.onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target);const status=fd.get('validation_status');let effect=Number(fd.get('validated_effectiveness_percent'));if(status==='Failed')effect=0;await api(`/api/improvements/${validatingImprovementId}/validate`,{method:'POST',body:JSON.stringify({evidence_id:Number(fd.get('evidence_id')),validation_status:status,validated_effectiveness_percent:effect,validation_outcome:fd.get('validation_outcome')})});validatingImprovementId=null;render();};
}
function beginImprovementValidation(id){validatingImprovementId=id;render();}
function cancelImprovementValidation(){validatingImprovementId=null;render();}

async function reports(){
  const a=await getActiveAssessment(); if(!a){$('#content').innerHTML='<div class="notice">No assessment available.</div>';return}
  const canCreateReport=!isProtectedMember()&&(accessState?.permissions||[]).includes('write');
  const canAdvanceReport=status=>{
    const next={Draft:'Reviewed',Reviewed:'Approved',Approved:'Released'}[status];
    const roles={Reviewed:['Assessment Director','Lead Assessor'],Approved:['System Administrator','Assessment Director','Client Executive'],Released:['System Administrator','Assessment Director']};
    return next&&(roles[next]||[]).includes(currentRole);
  };
  const id=a.id; const [d, gaps, improvements, decisions, accepted, overrides, risks, priorities, versions] = await Promise.all([api('/api/trace/'+id),api('/api/gaps?assessment_id='+id),api('/api/improvements?assessment_id='+id),api('/api/decisions?assessment_id='+id),api('/api/accepted_risks?assessment_id='+id),api('/api/risk_overrides?assessment_id='+id),api('/api/risk/'+id),api('/api/priorities/'+id),api('/api/reports/'+id)]);
  let threatCount=d.threats.length, scenarioCount=0, capabilityCount=0, capabilityGap=0, rawRisks=[];
  d.threats.forEach(t=>{rawRisks.push(t.risk_raw); scenarioCount+=t.scenarios.length; t.scenarios.forEach(s=>{capabilityCount+=s.capabilities.length; s.capabilities.forEach(c=>capabilityGap+=c.gap)})});
  const high=gaps.filter(g=>['High','Critical'].includes(g.severity)).length;
  const proposed=improvements.reduce((a,i)=>a+Number(i.initial_cost||0),0);
  const authorized=decisions.reduce((a,i)=>a+Number(i.funding_authorized||0),0);
  const avgGap=capabilityCount?capabilityGap/capabilityCount:0;
  const reportRows=versions.map(v=>[v.id,'v'+v.assessment_version,badge(v.status),`<code>${esc(v.snapshot_sha256.slice(0,16))}…</code>`,esc(v.created_at),esc(v.released_by||v.approved_by||v.reviewed_by||v.created_by),`<div class="row-actions"><button class="btn secondary" onclick="openReportSnapshot(${v.id})">Open Snapshot</button>${canAdvanceReport(v.status)?`<button class="btn" onclick="advanceReport(${v.id},'${v.status}')">Advance</button>`:''}</div>`]);
  const primaryAction=canCreateReport?`<button class="btn" onclick="createReportVersion(${id})">Prepare Governed Report</button>`:'';
  $('#content').innerHTML=`
  <div class="card cop-hero"><span>Reports · Review and release</span><h2>Prepare a report for authorized review</h2><p>Use the saved assessment record to prepare an immutable report version. Qualified people retain review, approval, and release authority.</p></div>
  <section class="page-section">
    <div class="stage-heading"><span>1</span><div><h2>Needs Your Attention</h2><p>Prepare a current version or advance only the report versions you are authorized to review.</p></div>${primaryAction}</div>
    ${table(['ID','Assessment Version','Status','SHA-256','Created','Authority','Next step'],reportRows)}
  </section>
  <section class="page-section">
    <div class="stage-heading"><span>2</span><div><h2>Current Work</h2><p>Confirm the assessment context and supporting measures before review or release.</p></div></div>
    <div class="card"><h3>${esc(d.assessment.name)}</h3><p class="subtle">${esc(d.assessment.organization)} · ${esc(d.assessment.assessment_type)} · Status: ${esc(d.assessment.status)} · Version ${d.assessment.version}</p><p><strong>Mission:</strong> ${esc(d.assessment.mission)}</p><p><strong>Purpose:</strong> ${esc(d.assessment.purpose)}</p></div>
    <div class="grid stats" style="margin-top:16px">${metric('Threats / Hazards',threatCount)}${metric('Scenarios',scenarioCount)}${metric('Capabilities',capabilityCount)}${metric('High / Critical Gaps',high)}${metric('Avg Capability Gap',avgGap.toFixed(1)+' pts')}${metric('Proposed Initial Cost',fmtMoney(proposed))}${metric('Authorized Funding',fmtMoney(authorized))}${metric('Highest Raw Risk',rawRisks.length?Math.max(...rawRisks):0)}</div>
  </section>
  <details class="card progressive-panel"><summary>Preview and export</summary><p class="subtle">Preview and export do not approve or release a governed report version.</p><div class="row-actions"><button class="btn secondary" onclick="openExecutiveReport(${id})">Live Preview</button><button class="btn secondary" onclick="downloadExecutiveCsv(${id})">Download Executive CSV</button><button class="btn secondary" onclick="downloadAssessmentExport(${id})">Download Assessment Package</button></div></details>
  <details class="card progressive-panel"><summary>Supporting assessment detail</summary>
    <div class="section-title"><h2>Risk Outlook</h2></div>${table(['Threat / Hazard','Inherent','Current','Professional Assigned','Predicted Residual','Validated Residual','Confidence'],risks.map(r=>[esc(r.name),`${badge(r.inherent_band)} ${r.inherent_score}`,`${badge(r.current_band)} ${r.current_score}`,r.professional_override?`${badge(r.assigned_risk_band)} ${r.assigned_risk_score}`:'—',`${badge(r.predicted_residual_band)} ${r.predicted_residual_score}`,`${badge(r.validated_residual_band)} ${r.validated_residual_score}`,badge(r.confidence)]))}
    <div class="section-title"><h2>Top Improvement Priorities</h2></div>${table(['Priority','Improvement','Gap Severity','Cost','Status'],priorities.slice(0,10).map(r=>[`<strong>${r.priority_score}</strong>`,esc(r.title),badge(r.gap_severity),fmtMoney(r.initial_cost),badge(r.status)]))}
    <div class="section-title"><h2>Executive Decisions</h2></div>${table(['Decision','Authority','Funding','Rationale','Review Date'],decisions.map(x=>[badge(x.decision_type),esc(x.authority),fmtMoney(x.funding_authorized),esc(x.rationale),esc(x.review_date)]))}
    <div class="section-title"><h2>Accepted Risk Register</h2></div>${table(['Status','Risk','Authority','Residual Exposure','Owner','Review Date'],accepted.map(x=>[badge(x.status),esc(x.title),esc(x.authority),esc(x.residual_exposure),esc(x.owner),esc(x.review_date)]))}
    <div class="section-title"><h2>Professional Risk Override Register</h2></div>${table(['Status','Threat','Calculated','Assigned','Authority','Reason','Review Date'],overrides.map(x=>[badge(x.status),x.threat_id,`${badge(x.calculated_band)} ${x.calculated_score}`,`${badge(x.assigned_band)} ${x.assigned_score}`,esc(x.authority),esc(x.reason),esc(x.review_date)]))}
    <div class="section-title"><h2>Priority Gaps</h2></div>${table(['Severity','Type','Description','Status'],gaps.filter(g=>['High','Critical'].includes(g.severity)).map(g=>[badge(g.severity),esc(g.gap_type),esc(g.description),badge(g.status)]))}
  </details>`;
}
async function createReportVersion(id){await api('/api/reports/'+id,{method:'POST'});render();}
async function advanceReport(id,current){const next={Draft:'Reviewed',Reviewed:'Approved',Approved:'Released'}[current];const reason=prompt(`Document the authority basis for ${next}:`);if(!reason)return;await api(`/api/reports/versions/${id}/transition`,{method:'POST',body:JSON.stringify({status:next,reason})});render();}
async function openReportSnapshot(id){window.open('/api/reports/versions/'+id+'/snapshot','_blank');}

async function configuration(){
  const a=await getActiveAssessment();
  const [profiles,industryConfigs,w]=await Promise.all([api('/api/industry-profiles'),api('/api/industry-configurations'),a?api('/api/weights/'+a.id):Promise.resolve(null)]);
  if(isProtectedMember()){
    $('#content').innerHTML=`<div class="section-title"><h2>Organization profiles</h2><span class="subtle">Published guidance selected for your organization</span></div>${table(['Industry','Profile','Version','Summary','Status'],industryConfigs.map(x=>[esc(x.industry_code_snapshot),esc(x.profile_name_snapshot),esc(x.profile_version_snapshot),esc(x.member_summary_snapshot),badge(x.status)]))}<div class="notice" style="margin-top:16px">Industry guidance is advisory context. It does not establish compliance, verified evidence, professional authority, or an operational decision.</div>`;return;
  }
  const canGovern=['System Administrator','Assessment Director','Program Owner'].includes(currentRole);
  const roles=[['System Administrator','Read, write, decide, administer'],['Assessment Director','Read, write, decide'],['Lead Assessor','Read, write'],['SME Assessor','Read, write'],['Client Executive','Read, decide'],['Program Owner','Read, write'],['Contributor','Read, write'],['Auditor','Read only']];
  const profileRows=profiles.map(p=>{const action={Draft:'Submit','In Review':'Review',Reviewed:'Approve',Approved:'Publish'}[p.status];const selected=industryConfigs.some(c=>c.profile_id===p.id&&c.status==='Active');return [esc(p.industry_code),`${esc(p.name)}<br><span class="subtle">${esc(p.profile_key)} · v${p.version_no}</span>`,esc(p.member_summary),badge(p.status),selected?badge('Selected'):(p.status==='Published'?'<span class="subtle">Available</span>':''),canGovern?`${action?`<button class="btn" onclick="transitionIndustryProfile(${p.id},'${action}')">${action}</button>`:''} ${p.status==='Published'&&!selected?`<button class="btn" onclick="selectIndustryProfile(${p.id})">Select</button>`:''} ${['Published','Retired','Superseded'].includes(p.status)?`<button class="btn secondary" onclick="reviseIndustryProfile(${p.id})">Revise</button>`:''} ${p.status==='Published'?`<button class="btn secondary" onclick="transitionIndustryProfile(${p.id},'Retire')">Retire</button>`:''}`:'']});
  const industryForm=canGovern?`<div class="card"><div class="section-title"><h2>Define industry profile</h2></div><p class="subtle">Reusable guidance remains advisory. Independent review, approval, publication, and tenant selection are required before it can be applied.</p><form id="industry-form"><label>Industry family<select name="industry_code"><option value="government-public-safety">Government / public safety</option><option value="critical-infrastructure-energy">Critical infrastructure / energy</option><option value="aviation-transportation-logistics">Aviation / transportation / logistics</option><option value="healthcare-ems-public-health">Healthcare / EMS / public health</option><option value="education-faith-community">Education / faith / community</option><option value="hospitality-events-complex-venues">Hospitality / events / complex venues</option></select></label><label>Profile name<input name="name" required></label><label>Member summary<textarea name="member_summary" required></textarea></label><label>Controlled rationale<textarea name="internal_rationale" required></textarea></label><label>Preferred terminology<input name="terminology" required></label><label>Capability guidance<input name="capability" required></label><label>Scenario guidance<input name="scenario" required></label><label>Regulatory reference label<input name="regulatory" required></label><label>SalOPS service default<input name="service_default" required></label><div class="form-actions"><button class="btn">Create draft profile</button></div></form></div>`:'';
  const weights=a?`<div class="card"><div class="section-title"><h2>Consequence weights</h2></div><p class="subtle">Weights influence scenario consequence. A value of 1.0 is neutral.</p><form id="weights-form">${['life_safety','mission','operations','financial','legal_regulatory','reputation','recovery'].map(k=>`<label>${k.replaceAll('_',' ')}<input type="number" step="0.1" min="0" max="10" name="${k}" value="${esc(w[k])}"></label>`).join('')}<div class="form-actions"><button class="btn">Save weights</button></div></form></div>`:'<div class="notice">Create an assessment to configure consequence weights.</div>';
  $('#content').innerHTML=`<div class="split">${industryForm}<div><div class="section-title"><h2>Industry profile governance</h2><span class="subtle">Versioned tenant configuration</span></div>${table(['Industry','Profile','Member summary','Status','Tenant use','Actions'],profileRows)}</div></div><div class="notice" style="margin:16px 0"><strong>Advisory boundary:</strong> Profile defaults never create verified evidence, intelligence, risk findings, qualifications, compliance conclusions, operational authority, or lifecycle state.</div><div class="two-col grid">${weights}<div><div class="section-title"><h2>Access roles</h2></div>${table(['Role','Permissions'],roles)}</div></div>`;
  const industryFormElement=$('#industry-form');if(industryFormElement)industryFormElement.onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target);const item=(item_type,item_key,field)=>({item_type,item_key,member_label:fd.get(field),member_guidance:fd.get(field),internal_definition:fd.get(field),reference_metadata:item_type==='Regulatory Reference'?'Reference metadata only; validation remains separate.':'',default_payload:item_type==='Service Default'?{advisory:fd.get(field)}:{},member_visible:true,sort_order:10});await api('/api/industry-profiles',{method:'POST',body:JSON.stringify({industry_code:fd.get('industry_code'),name:fd.get('name'),member_summary:fd.get('member_summary'),internal_rationale:fd.get('internal_rationale'),items:[item('Terminology','preferred-terminology','terminology'),item('Capability','capability-guidance','capability'),item('Scenario','scenario-guidance','scenario'),item('Regulatory Reference','regulatory-reference','regulatory'),item('Service Default','service-default','service_default')]})});render();};
  const weightsForm=$('#weights-form');if(weightsForm)weightsForm.onsubmit=async e=>{e.preventDefault();const d={};new FormData(e.target).forEach((v,k)=>d[k]=Number(v));await api('/api/weights/'+a.id,{method:'PUT',body:JSON.stringify(d)});render()};
}
async function transitionIndustryProfile(id,action){const reason=prompt(`Document the ${action.toLowerCase()} authority and basis:`);if(!reason)return;await api(`/api/industry-profiles/${id}/transition`,{method:'POST',body:JSON.stringify({action,reason})});render();}
async function selectIndustryProfile(id){if(!confirm('Select this exact published profile version for new tenant work? Existing records keep their snapshots.'))return;await api('/api/industry-configurations',{method:'POST',body:JSON.stringify({profile_id:id})});render();}
async function reviseIndustryProfile(id){const profiles=await api('/api/industry-profiles');const p=profiles.find(x=>x.id===id);if(!p)return;const name=prompt('Revised profile name:',p.name);if(!name)return;const member_summary=prompt('Revised member summary:',p.member_summary);if(!member_summary)return;const internal_rationale=prompt('Revised controlled rationale:',p.internal_rationale);if(!internal_rationale)return;const items=p.items.map(({item_type,item_key,member_label,member_guidance,internal_definition,reference_metadata,default_payload,member_visible,sort_order})=>({item_type,item_key,member_label,member_guidance,internal_definition,reference_metadata,default_payload:default_payload||{},member_visible:!!member_visible,sort_order}));await api(`/api/industry-profiles/${id}/revise`,{method:'POST',body:JSON.stringify({industry_code:p.industry_code,name,member_summary,internal_rationale,items})});render();}

function mayReadObservation(){
  return currentView==='salintel' && workspaceState?.experience==='Salus Personnel'
    && workspaceState.can_coordinate===true && workspaceState.role===currentRole
    && workspaceState.user===currentUser && accessState?.user===currentUser
    && accessState.role===currentRole && accessState.auth_mode===systemMode.auth_mode
    && ['oidc','session'].includes(systemMode.auth_mode)
    && ['Restricted','Sensitive','Highly Sensitive'].includes(accessState.clearance)
    && !['Contributor','Client Executive','Auditor'].includes(currentRole);
}
function observationReviewButton(item){
  if(!mayReadObservation() || !Number.isSafeInteger(item.id) || item.id<=0)return '';
  const action=isPendingWixObservation(item)?'Review observation':'Read observation';
  return '<button type="button" class="btn secondary" data-review-observation="'+item.id+
    '" aria-haspopup="dialog" aria-label="'+action+' '+esc(item.record_key)+'">'+action+'</button>';
}
function dismissObservationReview(){
  const panel=document.getElementById('observation-review');
  if(panel){panel.close();panel.replaceChildren();panel.remove();}
}
function observationTime(value){
  if(!value)return 'Not recorded';
  const date=new Date(value);
  if(!Number.isFinite(date.getTime()))return 'Time unavailable';
  return new Intl.DateTimeFormat('en-GB',{day:'2-digit',month:'short',year:'numeric',
    hour:'2-digit',minute:'2-digit',hourCycle:'h23',timeZone:'UTC'}).format(date)+' UTC';
}
const pendingWixReviews=new Set();
function isPendingWixObservation(row){
  return row?.status==='Awaiting review' && typeof row.record_key==='string' &&
    row.record_key.startsWith('OBS-WX-');
}
function wixObservationReview(modal,row,current){
  if(!current() || !isPendingWixObservation(row))return;
  const form=document.createElement('form');
  form.autocomplete='off';
  form.innerHTML='<fieldset><legend>Staff review before triage</legend>'+
    '<p class="notice">This form does not provide emergency response. For immediate danger, contact emergency services.</p>'+
    '<label>Decision<select name="decision" required><option value="">Choose a decision</option>'+
    '<option value="Acknowledge">Acknowledge for triage</option>'+
    '<option value="Close">Close without triage</option></select></label>'+
    '<label>Basis for this decision<textarea name="reason" required rows="4" aria-describedby="wix-review-guidance"></textarea></label>'+
    '<p id="wix-review-guidance">Enter 10 to 1,500 characters. Leave out personal contact information.</p>'+
    '<label><input type="checkbox" name="staff_reviewed" required> I reviewed the emergency notice and confirmed my authority to handle this report.</label>'+
    '<div class="form-actions"><button type="submit" class="btn">Record staff decision</button></div>'+
    '</fieldset><p role="status" aria-live="polite" tabindex="-1"></p>';
  modal.querySelector('button').textContent='Dismiss';
  const fields=form.querySelector('fieldset'), save=form.querySelector('button');
  const choice=form.elements.namedItem('decision'), basis=form.elements.namedItem('reason');
  const reviewed=form.elements.namedItem('staff_reviewed'), message=form.querySelector('[role="status"]');
  reviewed.checked=false;
  let attempted=false;
  const finish=text=>{
    if(!current())return;
    const refresh=document.createElement('button');
    refresh.type='button';
    refresh.className='btn secondary';
    refresh.textContent='Refresh observation list';
    refresh.onclick=()=>{if(current())salintel();};
    message.textContent=text;
    form.replaceChildren(message,refresh);
    message.focus();
  };
  form.onsubmit=async event=>{
    event.preventDefault();
    if(event.submitter!==save || attempted || !current() || !isPendingWixObservation(row))return;
    const decision=choice.value, reason=basis.value.trim();
    const length=Array.from(reason).length;
    if(!['Acknowledge','Close'].includes(decision)){
      message.textContent='Choose a decision.';choice.focus();return;
    }
    if(length<10 || length>1500){
      message.textContent='Enter a basis of 10 to 1,500 characters, excluding leading and trailing spaces.';
      basis.focus();return;
    }
    if(!reviewed.checked){
      message.textContent='Confirm that you reviewed the notice and your authority.';
      reviewed.focus();return;
    }
    if(pendingWixReviews.has(row.record_key)){
      message.textContent='This review is being saved. Refresh the list before trying again.';return;
    }
    attempted=true;
    pendingWixReviews.add(row.record_key);
    fields.disabled=true;
    message.textContent='Recording staff decision…';
    const unknown='The decision could not be confirmed. Refresh the list before taking further action.';
    try{
      const result=await api('/api/observations/'+row.id+'/wix-review',{method:'POST',
        body:JSON.stringify({decision,reason,staff_reviewed:true})});
      const expected=decision==='Acknowledge'?'Acknowledged':'Closed';
      const confirmed=result?.id===row.id && result.record_key===row.record_key && result.status===expected;
      finish(!confirmed?unknown:decision==='Acknowledge'?'Observation acknowledged for triage.':'Observation closed without triage.');
    }catch{finish(unknown);}
    finally{
      pendingWixReviews.delete(row.record_key);
      globalThis.SalusObservationAlert?.refresh();
    }
  };
  modal.append(form);
  if(pendingWixReviews.has(row.record_key)){
    attempted=true;
    finish('A staff decision is already being recorded. Refresh the list to confirm the result.');
  }
}
function wixObservationTriage(modal,row,current){
  const form=document.createElement('form');
  form.autocomplete='off';
  const options=values=>values.map(value=>'<option>'+value+'</option>').join('');
  form.innerHTML='<fieldset><legend>Restricted triage</legend>'+
    '<label>Category<select name="category" required><option value="">Choose a category</option>'+
    options(['Security Concern','Safety or Hazard','Behavioral Concern','Fraud or Misconduct','Operational','Information','Other'])+'</select></label>'+
    '<label>Priority<select name="priority" required><option value="">Choose a priority</option>'+
    options(['Routine','Priority','Urgent','Critical'])+'</select></label>'+
    '<label>Assigned to<input name="assigned_to" required maxlength="500"></label>'+
    '<label>Triage basis and handling notes<textarea name="notes" required maxlength="6000"></textarea></label>'+
    '<button type="submit" class="btn">Save triage and keep open</button></fieldset><p role="status"></p>';
  const fields=form.querySelector('fieldset'), message=form.querySelector('[role="status"]');
  form.onsubmit=async event=>{
    event.preventDefault();
    if(fields.disabled || !current() || pendingWixReviews.has(row.record_key))return;
    const data={};
    for(const key of ['category','priority','assigned_to','notes']){
      const input=form.elements.namedItem(key);
      data[key]=input.value.trim();
      if(!data[key]){message.textContent='Complete all four fields.';input.focus();return;}
    }
    fields.disabled=true;
    pendingWixReviews.add(row.record_key);
    message.textContent='Saving restricted triage…';
    try{
      const result=await api('/api/observations/'+row.id+'/triage',{method:'POST',body:JSON.stringify(data)});
      if(!current())return;
      if(result?.id!==row.id || result.record_key!==row.record_key || result.status!=='Triaged' ||
         result.assigned_to!==data.assigned_to || result.triage_category!==data.category || result.triage_priority!==data.priority)throw new Error();
      message.textContent='Triage saved. The observation remains open.';
    }catch{
      if(current())message.textContent='Save status is uncertain. Refresh the list before trying again.';
    }finally{
      pendingWixReviews.delete(row.record_key);
      if(current()){
        const refresh=document.createElement('button');
        refresh.type='button';refresh.className='btn secondary';refresh.textContent='Refresh observation list';
        refresh.onclick=()=>{if(current())salintel();};
        form.replaceChildren(message,refresh);
      }
    }
  };
  modal.append(form);
}
async function readObservation(item,triage=false){
  if(!mayReadObservation() || !Number.isSafeInteger(item.id) || item.id<=0)return;
  dismissObservationReview();
  const session=accessState, space=workspaceState;
  const modal=document.createElement('dialog');
  modal.id='observation-review';
  if(item.intake_type==='Wix' || item.record_key?.startsWith('OBS-WX-'))
    modal.setAttribute('data-wix-observation','true');
  modal.setAttribute('aria-labelledby','observation-review-title');
  modal.style.cssText='width:min(42rem,94vw);max-height:85vh;box-sizing:border-box;overflow:auto;overflow-wrap:anywhere;color:#123e60;background:white;border:1px solid #8ba9bc;border-radius:10px;padding:1.25rem;box-shadow:0 10px 40px #112e4450';
  modal.innerHTML='<div class="section-title"><h2 id="observation-review-title">Observation details</h2><button class="btn secondary" type="button" autofocus>Close</button></div>'+
    '<p class="notice">Unverified source information. Reading this observation does not acknowledge, qualify or route it.</p>'+
    '<div role="status" aria-live="polite">Loading observation…</div>';
  const body=modal.querySelector('[role="status"]');
  const close=()=>{modal.close();modal.replaceChildren();modal.remove();};
  modal.querySelector('button').onclick=close;
  modal.addEventListener('close',()=>{
    modal.replaceChildren();modal.remove();
    window.removeEventListener('pagehide',close);
  },{once:true});
  window.addEventListener('pagehide',close,{once:true});
  $('#content').append(modal);
  modal.showModal();
  const current=()=>modal.isConnected && modal.open && session===accessState &&
    space===workspaceState && mayReadObservation();
  try{
    const row=await api('/api/observations/'+item.id+'/detail',{cache:'no-store'});
    if(!current()){close();return;}
    if(row?.id!==item.id || row.record_key!==item.record_key || row.status!==item.status){
      body.textContent='The observation changed. Refresh the list before reviewing it.';
      return;
    }
    // Render submitted text as text only. The staff decision sits outside the source.
    const details=document.createElement('dl');
    for(const [label,value] of [
      ['Reference',row.record_key],['Title',row.title],['Status',row.status],
      ['Reported urgency',row.reported_urgency],['Observed',observationTime(row.observed_at)],
      ['Location',row.location],['What was reported',row.narrative],['Context',row.context],
      ['Received',observationTime(row.created_at)],['Handling',row.source_protection]
    ]){
      const term=document.createElement('dt'), description=document.createElement('dd');
      term.textContent=label;
      term.style.fontWeight='bold';
      description.textContent=value || 'Not provided';
      description.style.cssText='white-space:pre-wrap;margin:0 0 .85rem;line-height:1.5';
      details.append(term,description);
    }
    body.replaceChildren(details);
    if(triage && item.intake_type==='Wix' && row.status==='Acknowledged')wixObservationTriage(modal,row,current);
    else wixObservationReview(modal,row,current);
  }catch{
    if(!current()){close();return;}
    body.textContent='This observation is unavailable. Refresh the list to check your access.';
  }
}

function bindFindingSubmission(form, current, assessment) {
  if (!form?.isConnected || !current()) return;
  let locked = false;
  const scope = () => form.isConnected && current() &&
    (assessment == null ? !activeAssessmentId : Number(activeAssessmentId) === assessment);
  // A tab-only flag survives refresh. No account, key or report fields are stored.
  const marker = 'salus.finding.unconfirmed';
  const signed = ['session','oidc'].includes(systemMode.auth_mode);
  const notice = form.querySelector('[data-finding-status]');
  function requireReview() {
    locked = true;
    const review = form.querySelector('[data-finding-next]');
    const fields = Array.from(form.elements).filter(c=>!c.disabled && c!==review);
    fields.forEach(c=>{c.disabled=true;});
    notice.textContent = 'Check the register for a possible earlier submission before starting a new finding.';
    review.textContent = 'I checked the register. Start a new finding';
    review.hidden = false;
    review.onclick = () => {
      if (!scope() || review.hidden) return;
      try { sessionStorage.removeItem(marker); } catch { return; }
      review.hidden = true;
      review.textContent = 'Check register';
      review.onclick = null;
      notice.textContent = '';
      fields.forEach(c=>{c.disabled=false;});
      locked = false;
      form.querySelector('[name=title]').focus();
    };
  }
  function pending() {
    if (!signed) return false;
    try {
      if (!sessionStorage.getItem(marker)) return false;
      requireReview();
    } catch {
      notice.textContent = 'Allow temporary tab storage to check for unfinished submissions.';
    }
    return true;
  }
  pending();
  form.onsubmit = async event => {
    event.preventDefault();
    if (locked || !scope() || pending() || !form.reportValidity()) return;
    const status = form.querySelector('[data-finding-status]');
    const next = form.querySelector('[data-finding-next]');
    const controls = Array.from(form.elements).filter(c=>!c.disabled && c!==next);
    const payload = {};
    new FormData(form).forEach((value,name)=>{
      if (value !== '') payload[name] = name === 'assessment_id' ? Number(value) : value;
    });
    if ((payload.assessment_id ?? null) !== assessment) {
      status.textContent = 'The assessment changed. Reopen the register before you submit.';
      return;
    }
    if (signed) {
      if (!globalThis.crypto?.randomUUID) {
        status.textContent = 'Use a secure browser connection before submitting this finding.';
        return;
      }
      // One identifier per deliberate action. Keep it in this request only.
      payload.request_key = globalThis.crypto.randomUUID().replace(/-/g,'');
      try { sessionStorage.setItem(marker,'1'); } catch {
        status.textContent = 'Allow temporary tab storage before submitting this finding.';
        return;
      }
    }
    locked = true;
    controls.forEach(c=>{c.disabled=true;});
    form.setAttribute('aria-busy','true');
    status.textContent = 'Submitting finding…';
    function finish(message, review, confirmed=false) {
      if (!scope()) return;
      if (signed && (confirmed || !review)) {
        try { sessionStorage.removeItem(marker); } catch { /* keep the review prompt */ }
      }
      form.removeAttribute('aria-busy');
      status.textContent = message;
      if (review) {
        next.hidden = false;
        next.onclick = () => {
          if (!scope() || next.disabled) return;
          next.disabled = true;
          render();
        };
      } else {
        controls.forEach(c=>{c.disabled=false;});
        locked = false;
      }
      status.focus({preventScroll:true});
    }
    const unknown = 'We could not confirm this entry. Check the register before submitting again.';
    const controller = new AbortController();
    const timeout = setTimeout(()=>controller.abort(),30000);
    try {
      const row = await api('/api/salintel/findings',{method:'POST',body:JSON.stringify(payload),signal:controller.signal});
      if (!scope()) return;
      const saved = Number.isSafeInteger(row?.id) && row.id > 0 && row.status === 'Collected' &&
        Object.hasOwn(row,'assessment_id') && row.assessment_id === assessment &&
        row.title === payload.title && row.source === payload.source &&
        row.source_locator === (payload.source_locator || '') && row.details === (payload.details || '');
      finish(saved ? 'Finding '+row.id+' submitted. It still needs review.' : unknown, true, saved);
    } catch (error) {
      if (!scope()) return;
      const message = {
        400:'Check the finding and source, then submit again.',
        401:'Sign in again before submitting this finding.',
        403:'You do not have permission to submit this finding. Check your access.',
        409:'The record changed. Check the register before submitting again.',
        422:'Check the required fields and text lengths, then submit again.'
      }[error?.status];
      finish(message || unknown, !message || error?.status === 409);
    } finally {
      clearTimeout(timeout);
    }
  };
}

async function salintel(){
  dismissObservationReview();
  const session=accessState, space=workspaceState, user=currentUser, account=currentRole;
  const current=()=>currentView==='salintel' && session===accessState && space===workspaceState &&
    user===currentUser && account===currentRole;
  const [rows,received]=await Promise.all([api('/api/salintel/findings'),api('/api/observations')]);
  if(!current())return;
  // The server checks the reviewer assignment. Also guard both history and active lists here.
  const showWix=mayReadObservation() && !isProtectedMember() &&
    ['System Administrator','Program Owner','Lead Assessor','SME Assessor','Assessment Director'].includes(currentRole);
  const observations=received.filter(x=>x && (showWix ||
    (x.intake_type!=='Wix' && !String(x.record_key||'').startsWith('OBS-WX-'))));
  if(isProtectedMember()){
    const canSubmit=(accessState?.permissions||[]).includes('write');
    const form=canSubmit?`<div class="card"><div class="section-title"><h2>Report an observation or concern</h2></div><div class="notice"><strong>Immediate danger?</strong> This form is not monitored as an emergency-response channel. Call emergency services or the appropriate emergency number now.</div><p class="subtle">A submission is unverified source information. It does not automatically become intelligence, evidence, a threat finding, or an operational order.</p><form id="observation-form"><div class="form-grid"><label>Title<input name="title" required maxlength="500"></label><label>Observed time<input name="observed_at" type="datetime-local" required></label><label>Location<input name="location" maxlength="1000"></label><label>Reported urgency<select name="reported_urgency"><option>Routine</option><option>Priority</option><option>Urgent</option><option>Critical</option></select></label><label>Contact choice<select name="reporter_choice"><option>Identified</option><option>Confidential Contact</option><option>Anonymous</option></select></label><label>Your name<input name="reporter_name" maxlength="500"></label><label>Contact information<input name="reporter_contact" maxlength="1000"></label><label>Reporting on behalf of<input name="report_on_behalf_of" maxlength="500"></label></div><label>Narrative<textarea name="narrative" required maxlength="12000"></textarea></label><label>Context<textarea name="context" maxlength="4000"></textarea></label><label>Optional attachment<input name="file" type="file"></label><label><input name="emergency_acknowledged" type="checkbox" required> I understand this is not an emergency-response channel.</label><div class="form-actions"><button class="btn">Submit governed observation</button></div></form></div>`:'';
    const memberOpenObservations=observations.filter(x=>x.status!=='Closed');
    const memberClosedObservations=observations.filter(x=>x.status==='Closed');
    $('#content').innerHTML=`${form}<div class="section-title"><h2>Current Work</h2><span class="subtle">Open observation records and acknowledgement status</span></div>${table(['Reference','Observation','Reported urgency','Status','Disposition'],memberOpenObservations.map(x=>[esc(x.record_key),esc(x.title),badge(x.reported_urgency),badge(x.status),esc(x.disposition)]))}<details><summary>Qualified intelligence</summary><p class="subtle">Qualified information released for your organization. Salus personnel preserve source protection and determine what may be disclosed.</p>${table(['Finding','Credibility','Validation','Significance','Status'],rows.map(x=>[esc(x.title),badge(x.credibility),badge(x.validation_status),esc(x.operational_significance),badge(x.status)]))}</details><details><summary>Closed observation history</summary><p class="subtle">Closed records remain available for traceability and review.</p>${table(['Reference','Observation','Reported urgency','Status','Disposition'],memberClosedObservations.map(x=>[esc(x.record_key),esc(x.title),badge(x.reported_urgency),badge(x.status),esc(x.disposition)]))}</details><div class="notice" style="margin-top:16px"><strong>What happens next:</strong> Salus personnel review submitted information before qualification or routing. A submission does not establish a finding, decision, or operational action.</div>`;
    const observationForm=$('#observation-form'); if(observationForm)observationForm.onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target);const file=fd.get('file');const d={};for(const [k,v] of fd.entries())if(k!=='file')d[k]=v;d.emergency_acknowledged=true;const created=await api('/api/observations',{method:'POST',body:JSON.stringify(d)});if(file&&file.size){const upload=new FormData();upload.append('file',file);await apiForm(`/api/observations/${created.id}/attachments`,upload);}render();};
    return;
  }
  const a=await getActiveAssessment();
  if(!current())return;
  const observationActions=x=>x.status==='Submitted'?`<button class="btn" onclick="acknowledgeObservation(${x.id})">Acknowledge</button>`:x.status==='Acknowledged'?`<button class="btn" onclick="triageObservation(${x.id})">Triage</button>`:x.status==='Triaged'?`<button class="btn" onclick="routeObservation(${x.id})">Route</button> <button class="btn secondary" onclick="closeObservation(${x.id})">Close</button>`:x.status==='Routed'?`<button class="btn secondary" onclick="closeObservation(${x.id})">Close</button>`:'';
  const attentionObservations=observations.filter(x=>x.status!=='Closed');
  const closedObservations=observations.filter(x=>x.status==='Closed');
  const wixCards=[], wixFollowUp=[], otherAttention=[];
  for(const item of attentionObservations){
    if(item.intake_type!=='Wix' && !item.record_key?.startsWith('OBS-WX-')){
      otherAttention.push(item);continue;
    }
    const review=observationReviewButton(item);
    if(!review || !item.record_key?.startsWith('OBS-WX-'))continue;
    const reference=item.record_key.match(/.{1,12}/gu).map(esc).join('<wbr>');
    const title=`<article class="card"><strong>${esc(item.title)}</strong><p>${reference}</p>`;
    if(isPendingWixObservation(item)){
      wixCards.push(title+`<p>${esc(item.source_protection)} · Reported urgency: ${esc(item.reported_urgency)}</p>${review}</article>`);
      continue;
    }
    const action=item.status==='Acknowledged'?'Triage':['Triaged','Routed'].includes(item.status)?'Close':'';
    const button=action?` <button type="button" class="btn" data-wix-follow-up="${item.id}">${action}</button>`:'';
    wixFollowUp.push(title+`<p>${esc(item.source_protection)} · ${esc(item.status)}</p>${review}${button}</article>`);
  }
  const wixQueue=(wixCards.length?`<section aria-labelledby="pending-wix-title">`+
    `<h3 id="pending-wix-title">Wix observations awaiting review</h3>${wixCards.join('')}</section>`:'')+
    (wixFollowUp.length?`<section aria-labelledby="wix-follow-up-title"><h3 id="wix-follow-up-title">Restricted Wix follow-up</h3>`+
      `<p>You can close an observation after triage. Forwarding requires separate qualification and assignment.</p>${wixFollowUp.join('')}</section>`:'');
  const otherQueue=otherAttention.length || !wixQueue?
    table(['Reference','Observation','Intake','Reported','Triage','Protection','Status','Assigned','Actions'],otherAttention.map(x=>[esc(x.record_key),esc(x.title),esc(x.intake_type),badge(x.reported_urgency),badge(x.triage_priority||'Pending'),esc(x.source_protection),badge(x.status),esc(x.assigned_to),observationReviewButton(x)+' '+observationActions(x)])):'';
  $('#content').innerHTML=`<div class="section-title"><h2>Needs Your Attention</h2><span class="subtle">${wixQueue?'Wix observations stay in restricted staff review.':'Review and route incoming information.'} Unverified intake remains separate from qualified intelligence.</span></div>${wixQueue}${otherQueue}<div class="section-title"><h2>Current Work</h2><span class="subtle">${rows.length} governed intelligence records</span></div><div class="split"><details><summary>Collect a new finding</summary><div class="card"><div class="section-title"><h2>Finding details</h2></div><p class="subtle">Collected information remains unqualified until an authorized Salus professional evaluates relevance, credibility, validation, and operational significance.</p><form id="intel-form"><input type="hidden" name="assessment_id" value="${a?.id||''}"><label>Finding title<input name="title" maxlength="500" required></label><label>Source<input name="source" maxlength="500" required></label><label>Source locator<input name="source_locator" maxlength="2000"></label><label>Details<textarea name="details" maxlength="12000"></textarea></label><div class="form-actions"><button class="btn">Collect finding</button></div><p class="subtle" role="status" aria-atomic="true" tabindex="-1" data-finding-status></p><button class="btn secondary" type="button" hidden data-finding-next>Check register</button></form></div></details><div><div class="section-title"><h2>Intelligence register</h2><span class="subtle">${rows.length} records</span></div>${table(['ID','Finding','Source','Credibility','Validation','Status','Actions'],rows.map(x=>[x.id,esc(x.title),esc(x.source),badge(x.credibility),badge(x.validation_status),badge(x.status),x.status==='Collected'?`<button class="btn secondary" onclick="qualifyIntel(${x.id})">Qualify</button>`:x.status==='Qualified'?`<button class="btn" onclick="sendIntelToThira(${x.id})">Send to SalTHIRA</button>`:'']))}</div></div><details><summary>Closed observation history</summary><p class="subtle">Closed records remain available for traceability and review.</p>${table(['Reference','Observation','Reported urgency','Status','Disposition'],closedObservations.map(x=>[esc(x.record_key),esc(x.title),badge(x.reported_urgency),badge(x.status),esc(x.disposition)+' '+observationReviewButton(x)]))}</details><div class="notice" style="margin-top:16px"><strong>What happens next:</strong> Authorized personnel qualify relevant information before it can support a SalTHIRA assessment. Routing does not make a human decision or establish operational authority.</div>`;
  for(const button of document.querySelectorAll('#content [data-review-observation]')){
    const item=observations.find(x=>x.id===Number(button.dataset.reviewObservation));
    if(item)button.onclick=()=>{if(current())readObservation(item);};
  }
  if(wixFollowUp.length)for(const button of document.querySelectorAll('#content [data-wix-follow-up]')){
    const item=observations.find(x=>x.id===Number(button.dataset.wixFollowUp));
    button.onclick=()=>{
      if(!current() || !mayReadObservation() || item?.intake_type!=='Wix')return;
      if(item.status==='Acknowledged')return readObservation(item,true);
      if(['Triaged','Routed'].includes(item.status))return closeObservation(item.id);
    };
  }
  bindFindingSubmission($('#intel-form'),current,a?.id ?? null);
}
async function qualifyIntel(id){const significance=prompt('Operational significance:');if(!significance)return;await api(`/api/salintel/findings/${id}/qualify`,{method:'POST',body:JSON.stringify({relevance:'Relevant',credibility:'High',validation_status:'Qualified',operational_significance:significance})});render();}
async function sendIntelToThira(id){await api(`/api/salintel/findings/${id}/send-to-salthira`,{method:'POST'});render();}
async function acknowledgeObservation(id){const reason=prompt('Acknowledgement note:');if(!reason)return;await api(`/api/observations/${id}/acknowledge`,{method:'POST',body:JSON.stringify({reason})});render();}
async function triageObservation(id){const category=prompt('Category: Security Concern, Safety or Hazard, Behavioral Concern, Fraud or Misconduct, Operational, Information, or Other','Security Concern');if(!category)return;const priority=prompt('Triage priority: Routine, Priority, Urgent, or Critical','Priority');if(!priority)return;const assigned_to=prompt('Assign to:');if(!assigned_to)return;const notes=prompt('Triage basis and handling notes:');if(!notes)return;await api(`/api/observations/${id}/triage`,{method:'POST',body:JSON.stringify({category,priority,assigned_to,notes})});render();}
async function routeObservation(id){const target=prompt('Route to: SalINTEL, SalTHIRA, SalOPS, or External Escalation','SalINTEL');if(!target)return;const assessmentRequired=['SalTHIRA','SalOPS'].includes(target);if(assessmentRequired&&!activeAssessmentId){alert('Select or create an assessment before routing this observation to SalTHIRA or SalOPS.');return;}const assessment_id=activeAssessmentId||null;const member_summary=prompt('Member-safe routing summary:');if(!member_summary)return;const reason=prompt('Routing authority and basis:');if(!reason)return;const external_reference=target==='External Escalation'?(prompt('Recorded external reference (SalCAPA will not transmit):')||''):'';if(target==='External Escalation'&&!external_reference)return;await api(`/api/observations/${id}/route`,{method:'POST',body:JSON.stringify({target,assessment_id,member_summary,reason,external_reference})});render();}
async function closeObservation(id){const disposition=prompt('Disposition: Information Only, Not Actionable, Duplicate, Resolved, or Referred','Resolved');if(!disposition)return;const reason=prompt('Closure basis:');if(!reason)return;await api(`/api/observations/${id}/close`,{method:'POST',body:JSON.stringify({disposition,reason})});render();}

async function salops(){
  const [rows,engagements,pillars,catalog,industryProfiles]=await Promise.all([api('/api/salops/requests'),api('/api/salops/engagements'),api('/api/salops/catalog/pillars'),api('/api/salops/catalog/services'),api('/api/industry-profiles')]);
  const a=await getActiveAssessment();
  if(isProtectedMember()){
    const canRequest=(accessState?.permissions||[]).includes('write');
    const requestCard=canRequest&&catalog.length?`<div class="card"><div class="section-title"><h2>Request operational support</h2></div><p class="subtle">Choose an approved service. The published definition and version are preserved with your request; authorization and Salus acceptance remain separate accountable actions.</p><form id="ops-form"><input type="hidden" name="assessment_id" value="${a?.id||''}"><label>Published service<select name="service_catalog_id" required>${catalog.map(s=>`<option value="${s.id}">${esc(s.pillar_name)} — ${esc(s.name)}</option>`).join('')}</select></label><label>Request title<input name="title" required></label><label>Priority<select name="priority"><option>Routine</option><option>Priority</option><option>Urgent</option><option>Critical</option></select></label><label>Description<textarea name="description"></textarea></label><div class="form-actions"><button class="btn">Submit request</button></div></form></div>`:canRequest?'<div class="notice">No published SalOPS services are currently available to request.</div>':'';
    const released=(await Promise.all(engagements.map(x=>api(`/api/salops/engagements/${x.id}/field-reports`)))).flat();
    const financials=await Promise.all(engagements.map(async x=>({engagement:x,data:await api(`/api/salops/engagements/${x.id}/financials`),statements:await api(`/api/salops/engagements/${x.id}/invoice-statements`)})));
    const memberExperts=(await Promise.all(engagements.map(async x=>({engagement:x,assignments:await api(`/api/salops/engagements/${x.id}/experts`)})))).flatMap(x=>x.assignments.map(a=>[esc(x.engagement.title),esc(a.member_display_name_snapshot),esc(a.member_role_title_snapshot),esc(a.member_biography_snapshot),esc(a.member_contact_summary_snapshot),badge(a.status)]));
    const estimateRows=financials.flatMap(({engagement,data})=>data.estimates.map(e=>[esc(engagement.title),esc(e.member_summary),`${esc(e.currency)} ${esc(e.total_amount)}`,badge(e.status),e.status==='Submitted'&&(accessState?.permissions||[]).includes('decide')?`<button class="btn" onclick="advanceEstimate(${e.id},'Approved')">Approve</button> <button class="btn secondary" onclick="advanceEstimate(${e.id},'Rejected')">Reject</button>`:'']));
    const attentionEstimateRows=estimateRows.filter(row=>Boolean(row[4]));
    const actualRows=financials.map(({engagement,data})=>[esc(engagement.title),`${esc(data.currency)} ${esc(data.approved_estimate_total)}`,`${esc(data.currency)} ${esc(data.approved_actual_total)}`,`${esc(data.currency)} ${esc(data.remaining_estimate)}`,data.approved_actual_count]);
    const statementRows=financials.flatMap(({engagement,statements})=>statements.map(s=>[esc(engagement.title),esc(s.statement_number),esc(s.service_summary),`${esc(s.currency)} ${esc(s.billable_total)}`,badge(s.status),`<button class="btn secondary" onclick="openInvoiceReady(${s.id})">View statement</button>`]));
    $('#content').innerHTML=`${requestCard}<div class="section-title"><h2>Needs Your Attention</h2><span class="subtle">Estimate decisions awaiting your authorized review</span></div>${table(['Engagement','Summary','Amount','Status','Actions'],attentionEstimateRows)}<div class="section-title"><h2>Current Work</h2><span class="subtle">${rows.length} governed records</span></div>${table(['Request','Service version','Priority','Status','Result'],rows.map(x=>[esc(x.title),x.service_key_snapshot?`${esc(x.service_name_snapshot)} · v${esc(x.service_version_snapshot)}`:esc(x.source_type),badge(x.priority),badge(x.status),esc(x.result_summary)]))}<div class="section-title"><h2>Active service engagements</h2><span class="subtle">Member-facing status</span></div>${table(['Service','Type','Operating period','Readiness','Status','Update'],engagements.map(x=>[esc(x.title),esc(x.service_type),`${esc(x.planned_start)} — ${esc(x.planned_end)}`,`${x.readiness_summary?.complete||0} complete · ${x.readiness_summary?.exceptions||0} exception · ${x.readiness_summary?.pending||0} pending`,badge(x.status),esc(x.member_status_summary)]))}<details><summary>Available services</summary><div class="section-title"><h2>Available SalOPS services</h2><span class="subtle">Published, member-safe definitions</span></div>${table(['Pillar','Service','Description','Deliverables','Authorization'],catalog.map(s=>[esc(s.pillar_name),esc(s.name),esc(s.member_description),esc(s.default_deliverables),esc(s.authorization_requirements)]))}</details><details><summary>People, financials, statements, and field updates</summary><div class="section-title"><h2>Your assigned experts</h2><span class="subtle">Accepted assignments and approved contact details only</span></div>${table(['Engagement','Expert','Role','Biography','Contact','Status'],memberExperts)}<div class="section-title"><h2>Estimate history</h2><span class="subtle">Member-facing scope and decision record</span></div>${table(['Engagement','Summary','Amount','Status','Actions'],estimateRows)}<div class="section-title"><h2>Financial position</h2><span class="subtle">Approved reimbursable actuals only</span></div>${table(['Engagement','Approved estimate','Approved actuals','Remaining','Approved records'],actualRows)}<div class="section-title"><h2>Released invoice-ready statements</h2><span class="subtle">Approved records; not accounting invoices</span></div>${table(['Engagement','Statement','Service summary','Billable','Status','Actions'],statementRows)}<div class="section-title"><h2>Released field updates</h2><span class="subtle">Approved operational reporting</span></div>${table(['Time','Type','Summary','Status'],released.map(x=>[esc(x.occurred_at),esc(x.report_type),esc(x.member_summary),badge(x.status)]))}</details><div class="notice" style="margin-top:16px"><strong>What happens next:</strong> Submitted requests and estimate decisions move only through authorized Salus and Protected Member review. Nothing on this page creates an invoice or operational authority by itself.</div>`;
  }else{
    const experts=await api('/api/salops/experts');
    const engagementDetails=await Promise.all(engagements.map(async x=>({engagement:x,readiness:await api(`/api/salops/engagements/${x.id}/readiness`),tasks:await api(`/api/salops/engagements/${x.id}/tasks`),reports:await api(`/api/salops/engagements/${x.id}/field-reports`),financials:await api(`/api/salops/engagements/${x.id}/financials`),statements:await api(`/api/salops/engagements/${x.id}/invoice-statements`),assignments:await api(`/api/salops/engagements/${x.id}/experts`),conflicts:await api(`/api/salops/engagements/${x.id}/conflicts`)})));
    const requestRows=rows.map(x=>{const engagement=engagements.find(e=>e.ops_request_id===x.id);const action=x.status==='Requested'?`<button class="btn" onclick="authorizeOps(${x.id})">Authorize</button>`:x.status==='Authorized'&&!engagement?`<button class="btn" onclick="createEngagement(${x.id})">Plan engagement</button>`:'';return [x.id,esc(x.title),esc(x.source_type),badge(x.priority),badge(x.status),esc(x.assigned_to),action]});
    const engagementRows=engagementDetails.map(({engagement:x,readiness,tasks,reports,statements})=>{const next={Planning:'Mobilizing',Mobilizing:'Active',Active:'Demobilizing',Demobilizing:'Closed'}[x.status];const actions=`${next?`<button class="btn" onclick="advanceEngagement(${x.id},'${next}')">${next}</button>`:''} ${['Planning','Mobilizing'].includes(x.status)?`<button class="btn secondary" onclick="createReadiness(${x.id})">Add readiness</button>`:''} ${!['Demobilizing','Closed'].includes(x.status)?`<button class="btn secondary" onclick="discloseExpertConflict(${x.id})">Disclose conflict</button> <button class="btn secondary" onclick="proposeExpertAssignment(${x.id})">Assign expert</button> <button class="btn secondary" onclick="createOpsTask(${x.id},null)">Add unassigned task</button> <button class="btn secondary" onclick="createEstimate(${x.id})">Add estimate</button>`:''} ${['Mobilizing','Active','Demobilizing'].includes(x.status)?`<button class="btn secondary" onclick="createExpense(${x.id})">Add expense</button>`:''} ${['Active','Demobilizing'].includes(x.status)?`<button class="btn secondary" onclick="createFieldReport(${x.id},null)">Field report</button>`:''} ${x.status==='Closed'&&!statements.length?`<button class="btn" onclick="createInvoiceReady(${x.id})">Create invoice-ready statement</button>`:''}`;return [x.id,esc(x.title),esc(x.service_type),badge(x.status),esc(x.operational_lead),`${readiness.filter(r=>r.status==='Pending').length} pending / ${tasks.filter(t=>!['Completed','Cancelled'].includes(t.status)).length} open tasks / ${reports.filter(r=>r.status==='Released').length} released`,actions]});
    const taskRows=engagementDetails.flatMap(({engagement,tasks})=>tasks.map(t=>{const taskActions=[];if(t.status==='Assigned')taskActions.push(`<button class="btn secondary" onclick="advanceOpsTask(${t.id},'In Progress')">Start</button> <button class="btn secondary" onclick="advanceOpsTask(${t.id},'Cancelled')">Cancel</button>`);else if(t.status==='In Progress')taskActions.push(`<button class="btn" onclick="advanceOpsTask(${t.id},'Completed')">Complete</button> <button class="btn secondary" onclick="advanceOpsTask(${t.id},'Cancelled')">Cancel</button>`);if(['Active','Demobilizing'].includes(engagement.status)&&t.status!=='Cancelled')taskActions.push(`<button class="btn secondary" onclick="createFieldReport(${engagement.id},${t.id})">Field report</button>`);return [engagement.id,esc(t.title),esc(t.assigned_to),badge(t.priority),badge(t.status),taskActions.join(' ')]}));
    const reportRows=engagementDetails.flatMap(({engagement,reports})=>reports.map(r=>[engagement.id,esc(r.occurred_at),esc(r.report_type),esc(r.submitted_by),badge(r.status),r.status==='Draft'?`<button class="btn" onclick="releaseFieldReport(${r.id})">Release summary</button>`:'']));
    const readinessRows=engagementDetails.flatMap(({engagement,readiness})=>readiness.map(r=>[engagement.id,esc(r.label),esc(r.member_summary),esc(r.internal_requirement),badge(r.status),r.status==='Pending'?`<button class="btn" onclick="advanceReadiness(${r.id},'Complete')">Complete</button> <button class="btn secondary" onclick="advanceReadiness(${r.id},'Exception')">Exception</button>`:'']));
    const estimateRows=engagementDetails.flatMap(({engagement,financials})=>financials.estimates.map(e=>[engagement.id,esc(e.member_summary),`${esc(e.currency)} ${esc(e.total_amount)}`,badge(e.status),e.lines.map(l=>`${esc(l.category)}: ${esc(l.quantity)} ${esc(l.unit)} × ${esc(l.unit_rate)} = ${esc(l.line_total)}`).join('<br>'),e.status==='Draft'?`<button class="btn" onclick="advanceEstimate(${e.id},'Submitted')">Submit</button>`:e.status==='Submitted'?`<button class="btn" onclick="advanceEstimate(${e.id},'Approved')">Approve</button> <button class="btn secondary" onclick="advanceEstimate(${e.id},'Rejected')">Reject</button>`:'']));
    const expenseRows=engagementDetails.flatMap(({engagement,financials})=>financials.expenses.map(e=>[engagement.id,esc(e.incurred_on),esc(e.category),esc(e.description),`${esc(e.currency)} ${esc(e.amount)}`,badge(e.status),e.status==='Draft'?`<button class="btn" onclick="advanceExpense(${e.id},'Submitted')">Submit</button>`:e.status==='Submitted'?`<button class="btn" onclick="advanceExpense(${e.id},'Approved')">Approve</button> <button class="btn secondary" onclick="advanceExpense(${e.id},'Rejected')">Reject</button>`:'']));
    const varianceRows=engagementDetails.map(({engagement,financials})=>[engagement.id,esc(engagement.title),`${esc(financials.currency)} ${esc(financials.approved_estimate_total)}`,`${esc(financials.currency)} ${esc(financials.approved_actual_total)}`,`${esc(financials.currency)} ${esc(financials.remaining_estimate)}`]);
    const statementRows=engagementDetails.flatMap(({engagement,statements})=>statements.map(s=>[engagement.id,esc(s.statement_number),esc(s.service_summary),`${esc(s.currency)} ${esc(s.billable_total)}`,badge(s.status),s.status==='Draft'?`<button class="btn" onclick="advanceInvoiceReady(${s.id},'Reviewed')">Review</button>`:s.status==='Reviewed'?`<button class="btn" onclick="advanceInvoiceReady(${s.id},'Approved')">Approve</button>`:s.status==='Approved'?`<button class="btn" onclick="advanceInvoiceReady(${s.id},'Released')">Release</button>`:`<button class="btn secondary" onclick="openInvoiceReady(${s.id})">View</button>`]));
    const profileRows=experts.map(p=>[esc(p.profile_key),esc(p.member_display_name),esc(p.expert_actor),esc(p.disciplines),esc(p.jurisdictions),esc(p.regions),badge(p.status),`<button class="btn secondary" onclick="addExpertCredential(${p.id})">Credential</button> <button class="btn secondary" onclick="addExpertAvailability(${p.id})">Availability</button> ${p.status==='Draft'?`<button class="btn" onclick="transitionExpertProfile(${p.id},'Activate')">Activate</button>`:p.status==='Active'?`<button class="btn secondary" onclick="transitionExpertProfile(${p.id},'Deactivate')">Deactivate</button>`:''}`]);
    const credentialRows=experts.flatMap(p=>p.credentials.map(c=>[esc(p.member_display_name),esc(c.credential_type),esc(c.issuer),esc(c.jurisdiction),`${esc(c.effective_on)} — ${esc(c.expires_on||'No expiry')}`,badge(c.status),c.status==='Unverified'?`<button class="btn" onclick="transitionExpertCredential(${c.id},'Verify')">Verify</button> <button class="btn secondary" onclick="transitionExpertCredential(${c.id},'Withdraw')">Withdraw</button>`:c.status==='Verified'?`<button class="btn secondary" onclick="transitionExpertCredential(${c.id},'Withdraw')">Withdraw</button>`:'']));
    const availabilityRows=experts.flatMap(p=>p.availability.map(a=>[esc(p.member_display_name),`${esc(a.available_from)} — ${esc(a.available_until)}`,esc(a.region),badge(a.status),esc(a.recorded_by)]));
    const conflictRows=engagementDetails.flatMap(({engagement,conflicts})=>conflicts.map(c=>{const p=experts.find(x=>x.id===c.profile_id);return [esc(engagement.title),esc(p?.member_display_name||c.profile_id),esc(c.disclosure),badge(c.status),esc(c.reviewed_by),c.status==='Pending'?`<button class="btn" onclick="reviewExpertConflict(${c.id},'Cleared')">Clear</button> <button class="btn secondary" onclick="reviewExpertConflict(${c.id},'Restricted')">Restrict</button>`:'']}));
    const assignmentRows=engagementDetails.flatMap(({engagement,assignments})=>assignments.map(a=>{const p=experts.find(x=>x.id===a.profile_id);const expertActor=p?.expert_actor||'';const taskAction=a.status==='Accepted'?`<button class="btn" onclick="createOpsTask(${engagement.id},${a.id})">Add task</button>`:'';const lifecycleAction=a.status==='Proposed'&&currentUser===expertActor?`<button class="btn" onclick="transitionExpertAssignment(${a.id},'Accept')">Accept</button>`:a.status!=='Released'?`<button class="btn secondary" onclick="transitionExpertAssignment(${a.id},'Release')">Release</button>`:'';return [esc(engagement.title),esc(a.member_display_name_snapshot),esc(a.assignment_role),badge(a.status),esc(a.proposed_by),esc(a.accepted_by),`${taskAction} ${lifecycleAction}`]}));
    const catalogRows=catalog.map(s=>{const action={Draft:'Submit','In Review':'Review',Reviewed:'Approve',Approved:'Publish'}[s.status];return [esc(s.pillar_name),`${esc(s.name)}<br><span class="subtle">${esc(s.service_key)} · v${s.version_no}</span>`,esc(s.member_description),esc(s.internal_scope),badge(s.status),`${action?`<button class="btn" onclick="transitionCatalog(${s.id},'${action}')">${action}</button>`:''} ${['Published','Retired','Superseded'].includes(s.status)?`<button class="btn secondary" onclick="reviseCatalog(${s.id})">Revise</button>`:''} ${s.status==='Published'?`<button class="btn secondary" onclick="transitionCatalog(${s.id},'Retire')">Retire</button>`:''}`]});
    $('#content').innerHTML=`<div class="split"><div class="card"><div class="section-title"><h2>Define SalOPS service</h2></div><p class="subtle">Drafts require independent review, approval, and publication before members can request them.</p><form id="catalog-form"><label>Pillar<select name="pillar_code">${pillars.map(p=>`<option value="${esc(p.pillar_code)}">${esc(p.name)}</option>`).join('')}</select></label><label>Selected industry profile<select name="industry_profile_id"><option value="">General service</option>${industryProfiles.filter(p=>p.status==='Published').map(p=>`<option value="${p.id}">${esc(p.name)} · v${p.version_no}</option>`).join('')}</select></label><label>Service name<input name="name" required></label><label>Member description<textarea name="member_description" required></textarea></label><label>Internal scope<textarea name="internal_scope" required></textarea></label><label>Default deliverables<textarea name="default_deliverables" required></textarea></label><label>Readiness inputs<textarea name="readiness_inputs" required></textarea></label><label>Authorization requirements<textarea name="authorization_requirements" required></textarea></label><label><input type="checkbox" name="member_visible" checked> Available to Protected Members when published</label><div class="form-actions"><button class="btn">Create draft</button></div></form></div><div><div class="section-title"><h2>Service catalog governance</h2><span class="subtle">Versioned lifecycle</span></div>${table(['Pillar','Service','Member scope','Internal scope','Status','Actions'],catalogRows)}</div></div><div class="split"><div class="card"><div class="section-title"><h2>Request operational support</h2></div><p class="subtle">Select a published service when applicable; legacy and governed internal handoffs remain supported.</p><form id="ops-form"><input type="hidden" name="assessment_id" value="${a?.id||''}"><label>Published service<select name="service_catalog_id"><option value="">Manual / governed handoff</option>${catalog.filter(s=>s.status==='Published').map(s=>`<option value="${s.id}">${esc(s.name)} · v${s.version_no}</option>`).join('')}</select></label><label>Request title<input name="title" required></label><label>Priority<select name="priority"><option>Routine</option><option>Priority</option><option>Urgent</option><option>Critical</option></select></label><label>Description<textarea name="description"></textarea></label><div class="form-actions"><button class="btn">Submit request</button></div></form></div><div><div class="section-title"><h2>SalOPS request register</h2><span class="subtle">${rows.length} records</span></div>${table(['ID','Request','Source','Priority','Status','Assigned','Actions'],requestRows)}</div></div><div class="section-title"><h2>Operational engagements</h2><span class="subtle">Governed execution from plan through closure</span></div>${table(['ID','Engagement','Service','Status','Lead','Readiness / task / report state','Actions'],engagementRows)}<div class="section-title"><h2>Engagement readiness</h2><span class="subtle">Controlled prerequisites must be resolved before activation</span></div>${table(['Engagement','Requirement','Member summary','Internal requirement','Status','Actions'],readinessRows)}<div class="section-title"><h2>Estimate and actual position</h2></div>${table(['ID','Engagement','Approved estimate','Approved actuals','Remaining'],varianceRows)}<div class="section-title"><h2>Operational estimates</h2></div>${table(['Engagement','Member summary','Amount','Status','Calculated lines','Actions'],estimateRows)}<div class="section-title"><h2>Actual expenses</h2></div>${table(['Engagement','Incurred','Category','Internal detail','Amount','Status','Actions'],expenseRows)}<div class="section-title"><h2>Invoice-ready statements</h2><span class="subtle">Immutable approval records; not accounting invoices</span></div>${table(['Engagement','Statement','Summary','Billable','Status','Actions'],statementRows)}<div class="section-title"><h2>Operational tasks</h2></div>${table(['Engagement','Task','Assigned','Priority','Status','Actions'],taskRows)}<div class="section-title"><h2>Field reports</h2></div>${table(['Engagement','Occurred','Type','Submitted by','Status','Actions'],reportRows)}`;
    const expertGovernanceHtml=`<div class="split"><div class="card"><div class="section-title"><h2>Register expert profile</h2></div><p class="subtle">Member identity is separated from controlled personnel history. Activation requires independent authority.</p><form id="expert-form"><label>Expert actor identity<input name="expert_actor" required></label><label>Member display name<input name="member_display_name" required></label><label>Member role title<input name="member_role_title" required></label><label>Member biography<textarea name="member_biography" required></textarea></label><label>Member contact summary<textarea name="member_contact_summary"></textarea></label><label>Controlled internal biography<textarea name="internal_biography" required></textarea></label><label>Disciplines<textarea name="disciplines" required></textarea></label><label>Jurisdictions<textarea name="jurisdictions" required></textarea></label><label>Regions<textarea name="regions" required></textarea></label><div class="form-actions"><button class="btn">Create draft profile</button></div></form></div><div><div class="section-title"><h2>Expert qualification register</h2><span class="subtle">Tenant-scoped, governed personnel records</span></div>${table(['Profile','Member identity','Actor','Disciplines','Jurisdictions','Regions','Status','Actions'],profileRows)}</div></div><div class="section-title"><h2>Credential verification</h2><span class="subtle">Independent verification and withdrawal</span></div>${table(['Expert','Credential','Issuer','Jurisdiction','Effective period','Status','Actions'],credentialRows)}<div class="section-title"><h2>Availability</h2><span class="subtle">Operating-period eligibility</span></div>${table(['Expert','Available period','Region','Status','Recorded by'],availabilityRows)}<div class="section-title"><h2>Engagement conflicts</h2><span class="subtle">Disclosure and independent disposition</span></div>${table(['Engagement','Expert','Disclosure','Status','Reviewed by','Actions'],conflictRows)}<div class="section-title"><h2>Expert assignments</h2><span class="subtle">Qualified, conflict-cleared, accepted assignments</span></div>${table(['Engagement','Expert','Role','Status','Proposed by','Accepted by','Actions'],assignmentRows)}`;
    $('#content').insertAdjacentHTML('afterbegin',expertGovernanceHtml);
    const expertForm=$('#expert-form');if(expertForm)expertForm.onsubmit=async e=>{e.preventDefault();const d={};new FormData(e.target).forEach((v,k)=>d[k]=v);await api('/api/salops/experts',{method:'POST',body:JSON.stringify(d)});render();};
    const catalogForm=$('#catalog-form');if(catalogForm)catalogForm.onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target);const d={};fd.forEach((v,k)=>{if(v!=='')d[k]=k==='industry_profile_id'?Number(v):v});d.member_visible=fd.has('member_visible');await api('/api/salops/catalog/services',{method:'POST',body:JSON.stringify(d)});render();};
  }
  const form=$('#ops-form');
  if(form)form.onsubmit=async e=>{e.preventDefault();const d={};new FormData(e.target).forEach((v,k)=>{if(v!=='')d[k]=['assessment_id','service_catalog_id'].includes(k)?Number(v):v});await api('/api/salops/requests',{method:'POST',body:JSON.stringify(d)});render();};
}
async function transitionCatalog(id,action){const reason=prompt(`Document the ${action.toLowerCase()} authority and basis:`);if(!reason)return;await api(`/api/salops/catalog/services/${id}/transition`,{method:'POST',body:JSON.stringify({action,reason})});render();}
async function reviseCatalog(id){const catalog=await api('/api/salops/catalog/services');const s=catalog.find(x=>x.id===id);if(!s)return;const name=prompt('Revised service name:',s.name);if(!name)return;const member_description=prompt('Revised member description:',s.member_description);if(!member_description)return;const internal_scope=prompt('Revised controlled internal scope:',s.internal_scope);if(!internal_scope)return;const default_deliverables=prompt('Revised default deliverables:',s.default_deliverables);if(!default_deliverables)return;const readiness_inputs=prompt('Revised readiness inputs:',s.readiness_inputs);if(!readiness_inputs)return;const authorization_requirements=prompt('Revised authorization requirements:',s.authorization_requirements);if(!authorization_requirements)return;await api(`/api/salops/catalog/services/${id}/revise`,{method:'POST',body:JSON.stringify({pillar_code:s.pillar_code,name,member_description,internal_scope,default_deliverables,readiness_inputs,authorization_requirements,industry_profile_id:s.industry_profile_id||null,member_visible:!!s.member_visible})});render();}
async function transitionExpertProfile(id,action){const reason=prompt(`Document the ${action.toLowerCase()} authority and basis:`);if(!reason)return;await api(`/api/salops/experts/${id}/transition`,{method:'POST',body:JSON.stringify({action,reason})});render();}
async function addExpertCredential(id){const credential_type=prompt('Credential or qualification:');if(!credential_type)return;const issuer=prompt('Issuer:');if(!issuer)return;const jurisdiction=prompt('Jurisdiction:')||'';const effective_on=prompt('Effective date (YYYY-MM-DD):');if(!effective_on)return;const expires_on=prompt('Expiry date (YYYY-MM-DD, optional):')||'';const evidenceRecords=(await api('/api/evidence')).filter(e=>e.verification_status==='Verified'&&e.lifecycle_status==='Current');const evidence=evidenceRecords.length?chooseGovernedRecord('Verified current evidence (Cancel to continue without evidence)',evidenceRecords,e=>`#${e.id} — ${e.title}`):null;await api(`/api/salops/experts/${id}/credentials`,{method:'POST',body:JSON.stringify({credential_type,issuer,jurisdiction,effective_on,expires_on,evidence_id:evidence?.id||null})});render();}
async function transitionExpertCredential(id,action){const reason=prompt(`Document the ${action.toLowerCase()} authority and basis:`);if(!reason)return;await api(`/api/salops/credentials/${id}/transition`,{method:'POST',body:JSON.stringify({action,reason})});render();}
async function addExpertAvailability(id){const available_from=prompt('Available from (ISO date/time):');if(!available_from)return;const available_until=prompt('Available until (ISO date/time):');if(!available_until)return;const region=prompt('Region:')||'';await api(`/api/salops/experts/${id}/availability`,{method:'POST',body:JSON.stringify({available_from,available_until,region})});render();}
async function discloseExpertConflict(engagementId){const experts=await api('/api/salops/experts');const selected=chooseGovernedRecord('Choose an expert profile',experts,p=>`${p.member_display_name} (${p.status})`);if(!selected)return;const disclosure=prompt('Conflict disclosure:');if(!disclosure)return;await api(`/api/salops/engagements/${engagementId}/conflicts`,{method:'POST',body:JSON.stringify({profile_id:selected.id,disclosure})});render();}
async function reviewExpertConflict(id,decision){const reason=prompt(`Document the independent ${decision.toLowerCase()} review basis:`);if(!reason)return;await api(`/api/salops/conflicts/${id}/review`,{method:'POST',body:JSON.stringify({decision,reason})});render();}
async function proposeExpertAssignment(engagementId){const [experts,conflicts]=await Promise.all([api('/api/salops/experts'),api(`/api/salops/engagements/${engagementId}/conflicts`)]);const expert=chooseGovernedRecord('Choose an active expert profile',experts.filter(p=>p.status==='Active'),p=>p.member_display_name);if(!expert)return;const conflict=chooseGovernedRecord('Choose the cleared conflict review',conflicts.filter(c=>c.profile_id===expert.id&&c.status==='Cleared'),c=>c.review_reason);if(!conflict)return;const assignment_role=prompt('Engagement assignment role:');if(!assignment_role)return;const member_visible=confirm('Show the accepted assignment to the Protected Member?');await api(`/api/salops/engagements/${engagementId}/experts`,{method:'POST',body:JSON.stringify({profile_id:expert.id,conflict_id:conflict.id,assignment_role,member_visible})});render();}
async function transitionExpertAssignment(id,action){const reason=prompt(`Document the ${action.toLowerCase()} basis:`);if(!reason)return;await api(`/api/salops/expert-assignments/${id}/transition`,{method:'POST',body:JSON.stringify({action,reason})});render();}
async function createReadiness(id){const label=prompt('Readiness requirement:');if(!label)return;const member_summary=prompt('Member-safe readiness summary:');if(!member_summary)return;const internal_requirement=prompt('Controlled internal requirement:');if(!internal_requirement)return;const due_at=prompt('Due time (ISO date/time, optional):')||'';const member_visible=confirm('Make this readiness status visible to the Protected Member?');await api(`/api/salops/engagements/${id}/readiness`,{method:'POST',body:JSON.stringify({label,member_summary,internal_requirement,due_at,member_visible})});render();}
async function advanceReadiness(id,status){const reason=prompt(`Document the ${status.toLowerCase()} basis:`);if(!reason)return;await api(`/api/salops/readiness/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason})});render();}
async function authorizeOps(id){const reason=prompt('Authorization basis:');if(!reason)return;const assigned=prompt('Assign to:')||'';await api(`/api/salops/requests/${id}/decision`,{method:'POST',body:JSON.stringify({decision:'Authorized',reason,assigned_to:assigned})});render();}
async function completeOps(id){const summary=prompt('Operational result summary:');if(!summary)return;await api(`/api/salops/requests/${id}/complete`,{method:'POST',body:JSON.stringify({result_summary:summary})});render();}
async function createEngagement(id){const source=(await api('/api/salops/requests')).find(r=>r.id===id&&r.status==='Authorized');if(!source){alert('This request is no longer authorized for engagement planning. Review the current request record before continuing.');return;}const service_type=source.service_name_snapshot||prompt('Confirm service type:',source.title);if(!service_type)return;const objective=prompt('Confirm operational objective:',source.description||source.title);if(!objective)return;const location=prompt('Operating location:')||'';const planned_start=prompt('Planned start (ISO date/time):');if(!planned_start)return;const planned_end=prompt('Planned end (ISO date/time):');if(!planned_end)return;const operational_lead=prompt('Operational lead:');if(!operational_lead)return;const communications_plan=prompt('Controlled communications plan:');if(!communications_plan)return;const member_status_summary=prompt('Member-facing planning summary:');if(!member_status_summary)return;await api(`/api/salops/requests/${id}/engagement`,{method:'POST',body:JSON.stringify({service_type,objective,location,planned_start,planned_end,operational_lead,communications_plan,member_status_summary})});render();}
async function advanceEngagement(id,status){const reason=prompt(`Document the authority basis for ${status}:`);if(!reason)return;const member_status_summary=prompt('Member-facing status summary:');if(!member_status_summary)return;await api(`/api/salops/engagements/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason,member_status_summary})});render();}
async function createOpsTask(id,assignmentId=null){const title=prompt('Task title:');if(!title)return;const instructions=prompt('Controlled task instructions:');if(!instructions)return;const assignments=(await api(`/api/salops/engagements/${id}/experts`)).filter(a=>a.status==='Accepted');const matched=assignmentId?assignments.find(a=>a.id===assignmentId):null;if(assignmentId&&!matched){alert('This expert assignment is no longer accepted for the selected engagement. Review the current assignment record before creating the task.');return;}const assignment_id=matched?matched.id:null;const assigned_to=matched?matched.member_display_name_snapshot:prompt('Assign to:');if(!assigned_to)return;const priority=prompt('Priority: Routine, Priority, Urgent, or Critical','Routine')||'Routine';await api(`/api/salops/engagements/${id}/tasks`,{method:'POST',body:JSON.stringify({title,instructions,assigned_to,priority,assignment_id})});render();}
async function advanceOpsTask(id,status){const reason=prompt(`Document the ${status.toLowerCase()} basis:`);if(!reason)return;const result_summary=status==='Completed'?(prompt('Task result summary:')||''):'';if(status==='Completed'&&!result_summary)return;await api(`/api/salops/tasks/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason,result_summary})});render();}
async function createFieldReport(id,taskId=null){const tasks=await api(`/api/salops/engagements/${id}/tasks`);const task=taskId?tasks.find(t=>t.id===taskId&&t.status!=='Cancelled'):null;if(taskId&&!task){alert('This task is no longer available for field reporting. Refresh and select a current task.');return;}const report_type=prompt('Field report type:',task?`Task Update - ${task.title}`:'Situation Update');if(!report_type)return;const occurred_at=prompt('Occurrence time (ISO date/time):',new Date().toISOString());if(!occurred_at)return;const member_summary=prompt('Member-facing summary:',task?.title||'');if(!member_summary)return;const internal_details=prompt('Controlled internal details:',task?.result_summary||'');if(!internal_details)return;await api(`/api/salops/engagements/${id}/field-reports`,{method:'POST',body:JSON.stringify({task_id:task?.id||null,report_type,occurred_at,member_summary,internal_details})});render();}
async function releaseFieldReport(id){const reason=prompt('Document the release authority and basis:');if(!reason)return;await api(`/api/salops/field-reports/${id}/release`,{method:'POST',body:JSON.stringify({reason})});render();}
async function createEstimate(id){const member_summary=prompt('Member-facing estimate summary:');if(!member_summary)return;const internal_basis=prompt('Controlled estimating basis:');if(!internal_basis)return;const category=prompt('Category: Labor, Travel, Lodging, Per Diem, Equipment, Subcontractor, or Other','Labor')||'Labor';const description=prompt('Line description:');if(!description)return;const quantity=prompt('Quantity:','1');if(!quantity)return;const unit=prompt('Unit:','hour')||'unit';const unit_rate=prompt('Unit rate (USD):');if(!unit_rate)return;await api(`/api/salops/engagements/${id}/estimates`,{method:'POST',body:JSON.stringify({currency:'USD',member_summary,internal_basis,lines:[{category,description,quantity,unit,unit_rate}]})});render();}
async function advanceEstimate(id,status){const reason=prompt(`Document the ${status.toLowerCase()} basis:`);if(!reason)return;await api(`/api/salops/estimates/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason})});render();}
async function createExpense(id){const category=prompt('Category: Labor, Travel, Lodging, Per Diem, Equipment, Subcontractor, or Other','Travel')||'Travel';const description=prompt('Controlled internal expense description:');if(!description)return;const member_description=prompt('Member-safe expense description:');if(!member_description)return;const incurred_on=prompt('Incurred date (YYYY-MM-DD):',new Date().toISOString().slice(0,10));if(!incurred_on)return;const amount=prompt('Amount (USD):');if(!amount)return;const vendor=prompt('Vendor (controlled, optional):')||'';await api(`/api/salops/engagements/${id}/expenses`,{method:'POST',body:JSON.stringify({category,description,member_description,incurred_on,amount,vendor,currency:'USD',reimbursable:true})});render();}
async function advanceExpense(id,status){const reason=prompt(`Document the ${status.toLowerCase()} basis:`);if(!reason)return;await api(`/api/salops/expenses/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason})});render();}
async function createInvoiceReady(id){const billing_period_start=prompt('Billing period start (YYYY-MM-DD):');if(!billing_period_start)return;const billing_period_end=prompt('Billing period end (YYYY-MM-DD):');if(!billing_period_end)return;const service_summary=prompt('Member-facing service summary:');if(!service_summary)return;await api(`/api/salops/engagements/${id}/invoice-statements`,{method:'POST',body:JSON.stringify({billing_period_start,billing_period_end,service_summary})});render();}
async function advanceInvoiceReady(id,status){const reason=prompt(`Document the ${status.toLowerCase()} authority basis:`);if(!reason)return;await api(`/api/salops/invoice-statements/${id}/transition`,{method:'POST',body:JSON.stringify({status,reason})});render();}
function openInvoiceReady(id){window.open(`/api/salops/invoice-statements/${id}/snapshot`,'_blank','noopener');}

async function audit(){const a=await getActiveAssessment();if(!a){$('#content').innerHTML='<div class="notice">No assessment available.</div>';return}const history=await api('/api/audit/assessments/'+a.id);$('#content').innerHTML=`<div class="section-title"><h2>Governed Activity</h2><span class="subtle">Tenant-isolated assessment history</span></div>${table(['Time','User','Action','Entity','ID','Detail'],history.audit.map(r=>[esc(r.ts),esc(r.user_name),badge(r.action),esc(r.entity_type),esc(r.entity_id),esc(r.detail)]))}<div class="section-title"><h2>Version History</h2><span class="subtle">${history.versions.length} snapshots</span></div>${table(['Time','Entity','ID','Version','Changed By','Reason'],history.versions.map(v=>[esc(v.created_at),esc(v.entity_type),v.entity_id,'v'+v.version_no,esc(v.changed_by),esc(v.change_reason)]))}`;}


async function riskAnalytics(){
  const a=await getActiveAssessment(); if(!a){$('#content').innerHTML='<div class="notice">Create an assessment first.</div>';return}
  const id=a.id; const [rows,evidence,overrides]=await Promise.all([api('/api/risk/'+id),api('/api/evidence?assessment_id='+id),api('/api/risk_overrides?assessment_id='+id)]);
  const verified=evidence.filter(e=>e.verification_status==='Verified'&&e.lifecycle_status==='Current');
  const effectiveEvidenceIds=new Set(verified.map(e=>e.id));
  const canDecide=!!(accessState?.permissions||[]).includes('decide');
  let panel='';
  if(overridingThreatId){
    const r=rows.find(x=>x.threat_id===overridingThreatId);
    panel=`<div class="card" style="margin-bottom:16px"><div class="section-title"><h2>Record Professional Risk Judgment — ${esc(r?.name||'')}</h2><button class="btn secondary" onclick="cancelRiskOverride()">Cancel</button></div><p class="subtle">This action does not alter calculated current, predicted residual, or validated residual risk. The authenticated actor is recorded as authority. A future review date is required; an overdue judgment stops supplying assigned risk until controlled review.</p><form id="risk-override-form"><div class="form-grid"><label>Calculated Current Risk<input value="${esc((r?.current_band||'')+' '+(r?.current_score??''))}" disabled></label><label>Assigned Risk Score (0–100)<input type="number" min="0" max="100" step="0.1" name="assigned_score" required></label><label>Review Date<input type="date" name="review_date" required></label><label>Supporting Verified Evidence<select name="evidence_id"><option value="">None</option>${verified.map(e=>`<option value="${e.id}">#${e.id} — ${esc(e.title)}</option>`).join('')}</select></label></div><label>Reason / Professional Basis<textarea name="reason" required></textarea></label><div class="form-actions"><button class="btn">Record Professional Judgment</button></div></form></div>`;
  }
  const riskRows=rows.map(r=>{
    const applicable=r.professional_override;
    const record=r.professional_override_record;
    const action=canDecide?(record?`<div class="row-actions"><button class="btn secondary" onclick="beginRiskOverride(${r.threat_id})">Supersede</button><button class="btn secondary" onclick="withdrawRiskOverride(${record.id})">Withdraw</button></div>`:`<button class="btn secondary" onclick="beginRiskOverride(${r.threat_id})">Record Override</button>`):'<span class="subtle">Decision authority required</span>';
    const assigned=applicable?`${badge(r.assigned_risk_band)} ${r.assigned_risk_score}<br><span class="subtle">${esc(applicable.authority)} · ${esc(applicable.created_at)}</span>${applicable.evidence_id?'<br><span class="subtle">Supporting evidence Current</span>':''}`:record?`<span class="badge stale">Not Current</span><br><span class="subtle">${esc(r.professional_override_unavailable_reason)}</span>`:'—';
    return [esc(r.name),`${badge(r.inherent_band)} ${r.inherent_score}`,`${r.capability_effectiveness}%`,`${badge(r.current_band)} ${r.current_score}`,assigned,r.approved_improvements,r.validated_improvements,`${badge(r.predicted_residual_band)} ${r.predicted_residual_score}`,`${badge(r.validated_residual_band)} ${r.validated_residual_score}`,esc(r.risk_methodology_version),badge(r.confidence),badge(r.trend),action];
  });
  $('#content').innerHTML=panel+`<div class="notice"><strong>Calculated risk and professional judgment are separate records.</strong> Current risk is calculated from threat/scenario/capability data. A professional override records an assigned risk for decision context but never overwrites the calculated value and never changes predicted or validated residual-risk mathematics.</div>`+
  table(['Threat / Hazard','Inherent','Capability Effectiveness','Calculated Current','Professional Assigned','Approved','Validated','Predicted Residual','Validated Residual','Method','Confidence','Trend','Professional Judgment'],riskRows)+
  `<div class="section-title"><h2>Professional Risk Override History</h2><span class="subtle">${overrides.length} records</span></div>`+
  table(['ID','Status','Review Lifecycle','Threat','Calculated','Assigned','Authority','Reason','Evidence','Review Date','Created','Actions'],overrides.map(o=>{const evidenceEligible=o.evidence_id==null||effectiveEvidenceIds.has(o.evidence_id);const actions=o.status==='Active'?`<div class="row-actions">${evidenceEligible?`<button class="btn secondary" onclick="reviewRiskOverride(${o.id},'${esc(o.review_date||'')}')">Controlled Review</button>`:'<span class="badge stale">Restore evidence before review</span>'}<button class="btn secondary" onclick="withdrawRiskOverride(${o.id})">Withdraw</button></div>`:esc(o.withdrawn_reason||'');return [o.id,badge(o.status),badge(o.review_lifecycle_status||'Current'),o.threat_id,`${badge(o.calculated_band)} ${o.calculated_score}`,`${badge(o.assigned_band)} ${o.assigned_score}`,esc(o.authority),esc(o.reason),o.evidence_id||'—',esc(o.review_date),esc(o.created_at),actions]}));
  const form=$('#risk-override-form'); if(form) form.onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target);const evidenceId=fd.get('evidence_id');await api('/api/risk-overrides',{method:'POST',body:JSON.stringify({assessment_id:id,threat_id:overridingThreatId,assigned_score:Number(fd.get('assigned_score')),reason:fd.get('reason'),authority:currentUser,evidence_id:evidenceId?Number(evidenceId):null,review_date:fd.get('review_date')||''})});overridingThreatId=null;render();};
}
function beginRiskOverride(threatId){overridingThreatId=threatId;render();}
function cancelRiskOverride(){overridingThreatId=null;render();}
async function withdrawRiskOverride(id){const reason=prompt('Document the reason for withdrawing this professional risk override:');if(!reason)return;await api(`/api/risk-overrides/${id}/withdraw`,{method:'POST',body:JSON.stringify({reason})});render();}
async function reviewRiskOverride(id,currentReviewDate=''){const nextReview=prompt('Next professional risk override review date (YYYY-MM-DD). It must be in the future.',currentReviewDate||'');if(!nextReview)return;const outcome=prompt('Document the professional review outcome and continued judgment basis:','');if(!outcome)return;await api(`/api/risk-overrides/${id}/review`,{method:'POST',body:JSON.stringify({next_review_date:nextReview,review_outcome:outcome})});render();}

async function prioritization(){
  const a=await getActiveAssessment(); if(!a){$('#content').innerHTML='<div class="notice">No assessment available.</div>';return}
  const id=a.id; const rows=await api('/api/priorities/'+id);
  $('#content').innerHTML=`<div class="notice"><strong>Priority score:</strong> 22% consequence reduction, 18% mission benefit, 12% feasibility, 10% sustainability, 10% compliance impact, 8% staffing impact, 10% cost efficiency, and 10% time to benefit. Every factor remains visible and editable in the underlying improvement record.</div>`+
  table(['Rank','Improvement','Gap Severity','Priority','Initial Cost','Days','Consequence','Mission','Feasibility','Compliance','Staffing','Status'],rows.map((r,i)=>[i+1,esc(r.title),badge(r.gap_severity),`<strong>${r.priority_score}</strong>`,fmtMoney(r.initial_cost),r.implementation_days,r.factors.consequence,r.factors.mission,r.factors.feasibility,r.factors.compliance,r.factors.staffing,badge(r.status)]));
}



async function apiForm(url,formData,opts={}){
  const r=await fetch(url,{method:opts.method||'POST',headers:{...authHeaders(),...(opts.headers||{})},body:formData});
  if(!r.ok) throw new Error(await r.text()); return r.json();
}

async function downloadExecutiveCsv(id){const r=await fetch('/api/report/'+id+'/executive.csv',{headers:authHeaders()});if(!r.ok)throw new Error(await r.text());const blob=await r.blob();const u=URL.createObjectURL(blob);const a=document.createElement('a');a.href=u;a.download=`salus-thira-executive-${id}.csv`;a.click();URL.revokeObjectURL(u);}
async function openExecutiveReport(id){window.open('/api/report/'+id+'/executive.html','_blank');}

async function downloadAssessmentExport(id){
  const r=await fetch('/api/export/'+id,{headers:authHeaders()});
  if(!r.ok) throw new Error(await r.text());
  const blob=await r.blob(); const url=URL.createObjectURL(blob); const a=document.createElement('a'); a.href=url; a.download=`salus-thira-assessment-${id}.json`; document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
}

async function downloadAttachment(id,name){
  const r=await fetch('/api/evidence-attachments/'+id+'/download',{headers:authHeaders()});
  if(!r.ok) throw new Error(await r.text()); const blob=await r.blob(); const url=URL.createObjectURL(blob); const a=document.createElement('a'); a.href=url; a.download=name||'attachment'; document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
}

async function attachments(){
  const a=await getActiveAssessment(); if(!a){$('#content').innerHTML='<div class="notice">No assessment available.</div>';return} const [evidence,files]=await Promise.all([api('/api/evidence?assessment_id='+a.id),api('/api/evidence_attachments?assessment_id='+a.id)]);
  $('#content').innerHTML=`<div class="split"><div class="card"><div class="section-title"><h2>Attach Evidence File</h2></div><p class="subtle">Files are hashed, scanned according to the configured malware policy, and assigned a retention date before promotion to evidence storage.</p><form id="attachment-form"><div class="form-grid"><label>Evidence Record<select name="evidence_id" required>${evidence.map(e=>`<option value="${e.id}">#${e.id} ${esc(e.title)}</option>`).join('')}</select></label><label>File<input name="file" type="file" required></label></div><div class="form-actions"><button class="btn">Upload Evidence File</button></div></form></div><div><div class="section-title"><h2>Evidence File Register</h2><span class="subtle">${files.length} files</span></div>${table(['ID','Evidence','File','Size','Scan','Retention','Legal Hold','SHA-256','Actions'],files.map(f=>[f.id,f.evidence_id,esc(f.original_name),formatBytes(f.size_bytes),badge(f.scan_status||'Unknown'),esc(f.retention_until||''),f.legal_hold?badge('Hold'):badge('No Hold'),`<code>${esc(f.sha256.slice(0,16))}…</code>`,`<div class="row-actions"><button class="btn secondary" onclick="downloadAttachment(${f.id},'${esc(f.original_name).replaceAll("'","\\'")}')">Download</button><button class="btn secondary" onclick="governAttachment(${f.id},${f.legal_hold?1:0},'${esc(f.retention_until||'')}')">Govern</button><button class="btn secondary" onclick="deleteAttachment(${f.id})">Delete</button></div>`]))}</div></div>`;
  const form=$('#attachment-form'); if(form) form.onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target);const id=fd.get('evidence_id');fd.delete('evidence_id');await apiForm(`/api/evidence/${id}/attachments`,fd);render();};
}
async function governAttachment(id,held,currentRetention){
  const retention=prompt('Retention-until date/time (ISO 8601). Leave unchanged by canceling.',currentRetention||''); if(retention===null)return;
  const hold=confirm(held?'OK = keep legal hold; Cancel = release legal hold':'OK = place legal hold; Cancel = leave without hold');
  await api(`/api/evidence-attachments/${id}/governance`,{method:'PATCH',body:JSON.stringify({retention_until:retention,legal_hold:held?hold:hold})}); render();
}
async function deleteAttachment(id){if(!confirm('Delete this evidence file? Retention and legal-hold rules will be enforced by the server.'))return;await api(`/api/evidence-attachments/${id}`,{method:'DELETE'});render();}
function formatBytes(v){const n=Number(v||0); if(n<1024)return n+' B'; if(n<1048576)return (n/1024).toFixed(1)+' KB'; return (n/1048576).toFixed(1)+' MB';}

async function governance(){
  const a=await getActiveAssessment(); if(!a){$('#content').innerHTML='<div class="notice">No assessment available.</div>';return}
  const id=a.id;
  const [scopeChanges,events,versions]=await Promise.all([api('/api/scope_changes?assessment_id='+id),api('/api/workflow_events?assessment_id='+id),api('/api/entity_versions?assessment_id='+id)]);
  const states=['Draft','Scope Approved','Evidence Collection','Analysis','SME Review','Salus QA','Client Validation','Findings Finalized','Executive Decisions','Implementation','Validation','Active Monitoring','Reassessment'];
  $('#content').innerHTML=`
    <div class="grid two-col">
      <div class="card"><div class="section-title"><h2>Controlled Workflow</h2></div><p><strong>Current:</strong> ${badge(a.status)} · Assessment v${a.version} · Scope ${a.scope_locked?'Locked':'Open'}</p><form id="transition-form"><label>Move To<select name="to_status">${states.map(x=>`<option ${x===a.status?'selected':''}>${esc(x)}</option>`).join('')}</select></label><label style="margin-top:10px">Reason<textarea name="reason" placeholder="Required for an Assessment Director/System Administrator override."></textarea></label><div class="form-actions"><button class="btn">Record Transition</button></div></form></div>
      <div class="card"><div class="section-title"><h2>Assessment Export</h2></div><p class="subtle">Exports the assessment record, risk analytics, priorities, decisions, reassessment triggers, scope history, workflow history, and revision index as a portable JSON package.</p><button class="btn" onclick="downloadAssessmentExport(${id})">Download Assessment Package</button></div>
    </div>
    <div class="card" style="margin-top:16px"><div class="section-title"><h2>Request Scope / Mission Change</h2></div><p class="subtle">Approved changes increment the assessment version and preserve the locked scope history.</p><form id="scope-form"><input type="hidden" name="assessment_id" value="${id}"><div class="form-grid"><label class="wide">Reason<textarea name="reason" required></textarea></label><label class="wide">New Purpose<textarea name="new_purpose"></textarea></label><label class="wide">New Mission<textarea name="new_mission"></textarea></label><label class="wide">New Scope<textarea name="new_scope"></textarea></label><label class="wide">New Exclusions<textarea name="new_exclusions"></textarea></label><label>Schedule Impact<input name="schedule_impact"></label><label>Cost Impact<input name="cost_impact" type="number" step="0.01" value="0"></label><label class="wide">Assessment Impact<textarea name="assessment_impact"></textarea></label></div><div class="form-actions"><button class="btn">Submit Scope Change</button></div></form></div>
    <div class="section-title"><h2>Scope Change Register</h2></div>${table(['ID','Decision','Reason','Requested By','Approved By','Cost Impact','Created','Actions'],scopeChanges.map(x=>[x.id,badge(x.decision),esc(x.reason),esc(x.requested_by),esc(x.approved_by),fmtMoney(x.cost_impact),esc(x.created_at),x.decision==='Pending'?`<div class="row-actions"><button class="btn" onclick="scopeDecision(${x.id},'Approved')">Approve</button><button class="btn secondary" onclick="scopeDecision(${x.id},'Rejected')">Reject</button></div>`:'']))}
    <div class="section-title"><h2>Workflow History</h2></div>${table(['Time','From','To','Changed By','Reason'],events.map(x=>[esc(x.created_at),badge(x.from_status),badge(x.to_status),esc(x.changed_by),esc(x.reason)]))}
    <div class="section-title"><h2>Revision History</h2></div>${table(['Time','Entity','Record','Revision','Changed By','Reason'],versions.slice(0,100).map(x=>[esc(x.created_at),esc(x.entity_type),x.entity_id,'v'+x.version_no,esc(x.changed_by),esc(x.change_reason)]))}`;
  $('#transition-form').onsubmit=async e=>{e.preventDefault();const d={};new FormData(e.target).forEach((v,k)=>d[k]=v);await api(`/api/assessments/${id}/transition`,{method:'POST',body:JSON.stringify(d)});render();};
  $('#scope-form').onsubmit=async e=>{e.preventDefault();const d={};new FormData(e.target).forEach((v,k)=>{if(v==='')return;d[k]=k==='assessment_id'?Number(v):k==='cost_impact'?Number(v):v});await api('/api/scope-changes',{method:'POST',body:JSON.stringify(d)});render();};
}
async function scopeDecision(id,decision){const reason=prompt(`${decision} scope change — optional decision note:`)||'';await api(`/api/scope-changes/${id}/decision`,{method:'POST',body:JSON.stringify({decision,reason})});render();}

async function renderAssessmentSelector(){
  if(!document.querySelector('.topbar'))return;
  const session=accessState, view=currentView, user=currentUser, role=currentRole;
  const rows=await api('/api/assessments');
  if(session!==accessState || view!==currentView || role!==currentRole || user!==currentUser)return;
  applyAssessmentOptions(rows);
}

function clearMemberAssessment(){
  const picker=document.getElementById('assessment-select');
  if(picker){
    picker.disabled=true;
    picker.innerHTML='';
    picker.onchange=null;
  }
  activeAssessmentId=null;
  localStorage.removeItem('salus_assessment_id');
}

function applyAssessmentOptions(rows, preferred=activeAssessmentId){
  let sel=document.querySelector('#assessment-select'); if(!sel){sel=document.createElement('select');sel.id='assessment-select';sel.setAttribute('aria-label','Active assessment'); const box=document.querySelector('#identity-box'); if(box)box.insertBefore(sel,box.firstChild);}
  activeAssessmentId=rows.some(x=>x.id===preferred)?preferred:(rows[0]?.id??null);
  if(activeAssessmentId!==null)localStorage.setItem('salus_assessment_id',String(activeAssessmentId));
  else localStorage.removeItem('salus_assessment_id');
  sel.innerHTML=rows.length?rows.map(a=>`<option value="${a.id}" data-status="${esc(a.status)}" ${a.id===activeAssessmentId?'selected':''}>${esc(a.organization)} — ${esc(a.name)}</option>`).join(''):'<option>No assessments</option>';
  sel.disabled=!rows.length; sel.onchange=e=>{activeAssessmentId=Number(e.target.value);localStorage.setItem('salus_assessment_id',String(activeAssessmentId));editingRecord=null;render();};
}

function renderIdentity(){
  const host=document.querySelector('.topbar'); if(!host)return; let old=document.querySelector('#identity-box'); if(old)old.remove();
  const box=document.createElement('div'); box.id='identity-box'; box.className='identity-box';
  if(['session','oidc'].includes(systemMode.auth_mode) && accessState){
    currentUser=accessState.user; currentRole=accessState.role;
    box.innerHTML=`<div class="status-pill">${esc(accessState.user)} · ${esc(accessState.role)} · ${esc(accessState.clearance||'Standard')}</div><button type="button" class="btn" id="logout-btn">Sign out</button>`;
    host.appendChild(box); $('#logout-btn').onclick=logoutSession;
  }else{
    box.innerHTML=`<input id="user-name" value="${esc(currentUser)}" aria-label="User name"/><select id="role-select" aria-label="Role">${['System Administrator','Assessment Director','Lead Assessor','SME Assessor','Client Executive','Program Owner','Contributor','Auditor'].map(r=>`<option ${r===currentRole?'selected':''}>${r}</option>`).join('')}</select><div class="status-pill">Private workspace</div>`;
    const oldPill=host.querySelector(':scope > .status-pill'); if(oldPill)oldPill.remove(); host.appendChild(box);
    $('#user-name').onchange=e=>{currentUser=e.target.value||'Local Operator';localStorage.setItem('salus_user',currentUser);initialize()};
    $('#role-select').onchange=e=>{currentRole=e.target.value;localStorage.setItem('salus_role',currentRole);currentView='overview';initialize()};
  }
  window.SalusIntakeCapture?.sync();
}

// The same fixed landing page is used for every Wix group. Ignore other URL input.
function boardReviewLink(){
  return window.location.pathname==='/' && window.location.search==='?view=board-requests';
}
function showLogin(message=''){
  window.SalusQuality?.clear();
  closePublicMaps();
  globalThis.SalusBoardAlert?.stop();
  window.SalusPrograms?.clear();window.SalusFeeds?.clear();
  globalThis.SalusContacts?.clear();
  globalThis.SalusObservationAlert?.stop();
  dismissObservationReview();
  SalusHome.reset();
  if(systemMode.auth_mode==='oidc'){
    const customerLogin=systemMode.customer_signin_available&&(systemMode.level1a_draft_available||systemMode.level1a_purchase_available)
      ? `<a class="btn secondary" id="customer-oidc-login" href="/api/auth/customer/start">${systemMode.level1a_purchase_available?'Buy Level 1A Assessment':'Review Level 1A Assessment pilot'}</a>` : '';
    $('#content').innerHTML=`<div class="card signin-panel"><h1>Sign in to SalCAPA™</h1><p class="subtle">Salus staff and Protected Members can sign in with the account registered with Salus.</p>${message?`<div class="notice">${esc(message)}</div>`:''}<div class="form-actions"><a class="btn" id="oidc-login" href="https://salcapa.salus.solutions/api/auth/oidc/start">Sign in with Microsoft <span aria-hidden="true">→</span></a>${customerLogin}</div><a class="signin-return" href="https://www.salus.solutions/" rel="noreferrer"><span aria-hidden="true">←</span> Return to Salus Solutions</a></div>`;
    if(boardReviewLink())$('#oidc-login').search='?next=%2F%3Fview%3Dboard-requests';
    return;
  }
  $('#content').innerHTML=`<div class="card signin-panel"><h1>Sign in to SalCAPA™</h1><p class="subtle">Use your assigned username and password.</p>${message?`<div class="notice">${esc(message)}</div>`:''}<form id="login-form"><label>Username<input name="username" autocomplete="username" required></label><label style="margin-top:12px">Password<input name="password" type="password" autocomplete="current-password" required></label><div class="form-actions"><button class="btn">Sign in</button></div></form><a class="signin-return" href="https://www.salus.solutions/" rel="noreferrer"><span aria-hidden="true">←</span> Return to Salus Solutions</a></div>`;
  $('#login-form').onsubmit=async e=>{e.preventDefault();const d={};new FormData(e.target).forEach((v,k)=>d[k]=v);const r=await fetch('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});if(!r.ok){showLogin('Invalid username or password.');return}await initialize();};
}
async function logoutSession(){
  cancelDashboardLoad();
  window.SalusQuality?.clear();
  closePublicMaps();
  globalThis.SalusBoardAlert?.stop();
  window.SalusPrograms?.clear();window.SalusFeeds?.clear();if(currentView==='discovery')$('#content').replaceChildren();globalThis.SalusObservationAlert?.stop();dismissObservationReview();await fetch('/api/auth/logout',{method:'POST'});accessState=null;window.SalusIntakeCapture?.sync();workspaceState=null;currentView='overview';copDecisionRequests=[];copDecisionSources=[];showLogin('Signed out.');}

async function sharedWebLinks(){
  if(isProtectedMember()){
    $('#content').innerHTML='<div class="notice">Shared web links are restricted to Salus personnel.</div>';
    return;
  }
  const rows=await api('/api/salcapa/shared-web-links');
  const canEdit=currentRole!=='Auditor';
  const editing=rows.find(row=>row.id===editingSharedWebLinkId)||null;
  if(editingSharedWebLinkId&&!editing)editingSharedWebLinkId=null;
  const form=canEdit?`<div class="card"><h2>${editing?'Edit web link':'Add a web link'}</h2><p class="subtle">Add a shared website address and a short description. Do not enter usernames, passwords, access tokens, or other credentials.</p><form id="shared-web-link-form"><label>Web link<input name="url" type="url" required maxlength="2048" pattern="https://.*" placeholder="https://example.com" value="${esc(editing?.url||'')}"></label><label>Description<textarea name="description" required maxlength="500">${esc(editing?.description||'')}</textarea></label>${editing?`<input type="hidden" name="version" value="${Number(editing.version)}">`:''}<div class="form-actions"><button class="btn">${editing?'Save changes':'Add link'}</button>${editing?'<button class="btn secondary" type="button" id="cancel-shared-web-link">Cancel</button>':''}</div><p id="shared-web-link-status" role="status" aria-live="polite"></p></form></div>`:'<div class="notice">Auditors can view this shared list but cannot change it.</div>';
  const linkRows=rows.map(row=>[
    `<a href="${esc(row.url)}" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer">${esc(row.url)}</a>`,
    esc(row.description),
    esc(row.updated_by),
    esc(row.updated_at),
    canEdit?`<button class="btn secondary" onclick="editSharedWebLink(${row.id})">Edit</button>`:''
  ]);
  $('#content').innerHTML=`${form}<div class="section-title"><h2>Shared web links</h2><span class="subtle">${rows.length} link${rows.length===1?'':'s'}</span></div>${rows.length?table(['Web link','Description','Updated by','Updated','Action'],linkRows):'<div class="card"><p>No shared web links have been added.</p></div>'}`;
  const editor=$('#shared-web-link-form');
  if(editor)editor.onsubmit=async event=>{
    event.preventDefault();
    const button=editor.querySelector('button[type="submit"],button:not([type])');
    const status=$('#shared-web-link-status');
    button.disabled=true;status.textContent='Saving…';
    const values=Object.fromEntries(new FormData(editor));
    const body={url:values.url,description:values.description};
    if(editing){body.version=Number(values.version);}
    try{
      await api(editing?`/api/salcapa/shared-web-links/${editing.id}`:'/api/salcapa/shared-web-links',{method:editing?'PATCH':'POST',body:JSON.stringify(body)});
      editingSharedWebLinkId=null;await sharedWebLinks();
    }catch(error){button.disabled=false;status.textContent='The link was not saved. '+error.message;}
  };
  const cancel=$('#cancel-shared-web-link');
  if(cancel)cancel.onclick=()=>{editingSharedWebLinkId=null;sharedWebLinks();};
}

function editSharedWebLink(id){editingSharedWebLinkId=id;sharedWebLinks();}

function memberTermDate(seconds) {
  if (!Number.isSafeInteger(seconds)) return '';
  return new Date(seconds*1000).toUTCString().slice(5,22)+' UTC';
}
function memberTermButton(user) {
  if (!user.term || !Number.isSafeInteger(user.id)) return '';
  const term=user.term, expires=memberTermDate(term.expires);
  const label=term.kind==='personnel'?'Personnel':term.kind==='guest'?'Guest':'Access term';
  return `<div class="subtle">${label} · ${esc(term.state)} ${expires}</div>
    <button type="button" class="btn secondary" data-term="${user.id}">Review access</button>`;
}
function openMemberTerm(user, revision) {
  const host=$('#member-term');
  if(!host || currentRole!=='System Administrator' || revision!==host) return;
  const value=n=>Number.isSafeInteger(n)?new Date((n-1)*1000).toISOString().slice(0,10):'';
  const hasAssignments=user.assessment_ids.length>0;
  const personnel=user.term.kind==='personnel' && hasAssignments;
  host.hidden=false;
  host.innerHTML=`<h3 tabindex="-1">Review access · ${esc(user.display_name)}</h3>
    <p>${esc(user.tenant_name)} · ${esc(user.role)} · ${hasAssignments?'Assigned assessments '+user.assessment_ids.map(esc).join(', '):'No assessments assigned'}</p>
    <p class="subtle">Use Disable immediately when duties or employment end. A review closes existing sessions and never enables a disabled account.</p>
    <form><label>Relationship<select name="kind"><option value="guest">Temporary guest</option>
    <option value="personnel" ${personnel?'selected':''} ${hasAssignments?'':'disabled'}>Protected Member personnel</option></select></label>
    <fieldset data-guest><legend>Temporary access</legend><label>Access duration<select name="minutes">
    <option value="60">1 hour</option><option value="480" selected>8 hours</option><option value="1440">24 hours</option><option value="10080">7 days</option><option value="43200">30 days</option></select></label></fieldset>
    <fieldset data-personnel><legend>Until assignment or agreement ends</legend>
    <p>Access ends at the earlier date, inclusive through that day in UTC. The designated contact must reconfirm at least every 90 days. A missed review blocks access.</p>
    <label>Assignment ends<input type="date" name="assignment_end" required value="${value(user.term.assignment)}"></label>
    <label>Agreement ends<input type="date" name="agreement_end" required value="${value(user.term.agreement)}"></label>
    <label>Confirmation reference<input name="confirmation" minlength="8" maxlength="64" pattern="[A-Za-z0-9_\\-]{8,64}" required autocomplete="off"></label>
    <small>Use a private record ID. Omit names and correspondence.</small>
    <label><input type="checkbox" name="verified" required> I verified employment, assigned work and both dates with the designated contact.</label></fieldset>
    <div class="form-actions"><button class="btn">Confirm access term</button>
    <button class="btn secondary" type="button" data-cancel>Cancel</button></div>
    <p role="status" tabindex="-1"></p></form>`;
  const form=host.querySelector('form'),kind=form.elements.kind;
  function change(){
    for(const type of ['guest','personnel']){
      const group=form.querySelector('[data-'+type+']');
      group.hidden=group.disabled=kind.value!==type;
    }
    form.elements.verified.checked=false;
  }
  kind.onchange=change;change();
  form.querySelector('[data-cancel]').onclick=()=>{host.hidden=true;host.replaceChildren()};
  host.querySelector('h3').focus();
  form.onsubmit=async e=>{
    e.preventDefault();
    if(form.dataset.sent || currentRole!=='System Administrator' || !form.isConnected) return;
    const data=Object.fromEntries(new FormData(form));
    if(data.kind==='guest')data.minutes=Number(data.minutes);
    else data.verified=form.elements.verified.checked;
    data.version=user.term.version;
    if(!confirm('Record this term for '+user.display_name+' at '+user.tenant_name+' and close their current sessions?'))return;
    form.dataset.sent='1';
    for(const element of form.elements)element.disabled=true;
    const feedback=form.querySelector('[role=status]');
    feedback.textContent='Checking the saved term…';
    try {
      const result=await api('/api/admin/pilot/users/'+user.id+'/access-term',{method:'POST',body:JSON.stringify(data)});
      const checked=(await api('/api/admin/pilot/users')).find(u=>u.id===user.id);
      if(!checked?.term || checked.term.version===data.version || checked.term.expires!==result.expires ||
        checked.term.kind!==data.kind || checked.term.version!==result.version)throw Error();
      if(host.isConnected && currentRole==='System Administrator')render();
    } catch {
      feedback.textContent='Result unverified. Refresh the account and check its term before taking another action.';
      feedback.focus();
    }
  };
}

async function securityReadiness(){
  if(currentRole!=='System Administrator'){ $('#content').innerHTML='<div class="notice">Security and readiness controls require the System Administrator role.</div>'; return; }
  const [ready,events,tenants,users]=await Promise.all([
    api('/api/admin/readiness'),api('/api/admin/security-events?limit=200'),
    api('/api/admin/pilot/tenants'),api('/api/admin/pilot/users')
  ]);
  const db=ready.managed_database_target||{}; const runtime=ready.runtime_database||{}; const secrets=ready.secret_provider||{}; const rate=ready.rate_limit||{}; const tel=ready.telemetry||{};
  const tenantOptions=tenants.filter(t=>t.status==='Active').map(t=>`<option value="${t.id}">${esc(t.name)}</option>`).join('');
  const assessmentScope = user => {
    if (user.assessment_scope === 'organization') return 'All in organization';
    if (user.assessment_scope === 'none') return 'None assigned';
    if (user.assessment_scope === 'assigned' && Array.isArray(user.assessment_ids) &&
        user.assessment_ids.length && user.assessment_ids.every(id => Number.isSafeInteger(id) && id > 0)) {
      return user.assessment_ids.map(id => '#' + id).join(', ');
    }
    return 'Scope unavailable';
  };
  const userRows=users.map(u=>[
    esc(u.display_name),esc(u.email),esc(u.tenant_name),esc(u.role),esc(assessmentScope(u)),esc(u.sensitivity_clearance),
    u.identity_bound?badge('Identity Bound'):badge('Invitation Pending'),badge(u.status),
    (u.term ? memberTermButton(u) : '') + `<button class="btn secondary" onclick="setPilotUserStatus(${u.id},'${u.status==='Active'?'Disabled':'Active'}')">${u.status==='Active'?'Disable':'Enable'}</button>`
  ]);
  $('#content').innerHTML=`
    <div class="grid two-col">
      <div class="card"><div class="section-title"><h2>Operational Readiness</h2></div><p><strong>Status:</strong> ${ready.ready?badge('Ready'):badge('Needs Attention')}</p><p><strong>Environment:</strong> ${esc(ready.environment)}<br><strong>Authentication:</strong> ${esc(ready.auth_mode)}<br><strong>Storage:</strong> ${esc(ready.storage_backend)}<br><strong>Malware scanning:</strong> ${esc(ready.av_mode)}</p>${ready.issues.length?`<div class="notice">${ready.issues.map(x=>esc(x)).join('<br>')}</div>`:'<div class="notice">No readiness issues detected for the current operating mode.</div>'}</div>
      <div class="card"><div class="section-title"><h2>Infrastructure Controls</h2></div><p><strong>Runtime DB:</strong> ${esc(runtime.provider||'')} · ${runtime.healthy?badge('Healthy'):badge('Attention')}<br><strong>Managed DB target:</strong> ${esc(db.target||'none')} · ${db.configured?(db.healthy?badge('Reachable'):badge('Unreachable')):badge('Not Configured')}<br><strong>Secrets:</strong> ${esc(secrets.backend||'')} · ${secrets.configured?badge('Available'):badge('Unavailable')}<br><strong>Rate limiting:</strong> ${esc(rate.backend||'')} · ${rate.healthy?badge('Healthy'):badge('Attention')}<br><strong>Telemetry:</strong> ${esc(tel.backend||'')} · ${tel.healthy?badge('Healthy'):badge('Attention')}</p><p class="subtle">The active runtime provider is shown above. Governed operation uses managed credentials, managed object storage, protected recovery controls, and sanitized telemetry.</p></div>
    </div>
    <div class="section-title"><h2>Early-Access Accounts</h2><span class="subtle">Administrator-controlled Microsoft Entra admission</span></div>
    <div class="notice"><strong>Invitation-only pilot.</strong> Creating a record authorizes only the named email, organization, role, and clearance. The immutable Microsoft Entra identity is bound on first successful sign-in. Disabling a user immediately revokes active SalCAPA sessions.</div>
    <div class="split" style="margin-top:16px">
      <div class="card">
        <h3>Add Protected Member organization</h3>
        <form id="pilot-tenant-form"><label>Organization name<input name="name" required maxlength="200"></label><label>Organization slug<input name="slug" required maxlength="100" pattern="[a-z0-9]+(?:-[a-z0-9]+)*" placeholder="example-organization"></label><div class="form-actions"><button class="btn">Add organization &gt;</button></div></form>
      </div>
      <div class="card">
        <h3>Preauthorize user</h3>
        <p class="subtle">Contributor and Client Executive accounts start with a 30-day guest limit. Assign work and choose Review access to verify personnel or shorten the guest term.</p>
        <form id="pilot-user-form"><label>Name<input name="display_name" required maxlength="200"></label><label>Email<input name="email" type="email" required maxlength="320" autocomplete="email"></label><label>Organization<select name="tenant_id" required>${tenantOptions}</select></label><label>Role<select name="role"><option>Contributor</option><option>Client Executive</option><option>Program Owner</option><option>Auditor</option><option>Assessment Director</option><option>Lead Assessor</option><option>SME Assessor</option><option>System Administrator</option></select></label><label>Information clearance<select name="sensitivity_clearance"><option>Standard</option><option>Restricted</option><option>Sensitive</option><option>Highly Sensitive</option></select></label><div class="form-actions"><button class="btn">Authorize account &gt;</button></div></form>
      </div>
    </div>
    <div class="section-title"><h2>Authorized users</h2><span class="subtle">${users.length} governed accounts</span></div>
    <p class="subtle">Protected Members see only assigned assessments. None assigned means no assessment access. Disabled accounts cannot sign in.</p>
    <section id="member-term" class="card" hidden></section>
    <p class="subtle">Users &amp; Access · Review assigned personnel with their designated contact every 90 days. Guests expire after 30 days at most. Existing accounts marked Unreviewed retain their current settings until reviewed.</p>
    <div class="table-wrap" role="region" aria-label="Authorized users and assessment assignments" tabindex="0">
      ${table(['Name','Email','Organization','Role','Assessments','Clearance','Entra identity','Status','Action'],userRows)}
    </div>
    <div class="section-title"><h2>Security Event Register</h2><span class="subtle">${events.length} recent events</span></div>
    <div class="table-wrap" role="region" aria-label="Security events" tabindex="0">
      ${table(['Time','Severity','Event','User','Source IP','Request ID','Detail'],events.map(e=>[esc(e.ts),badge(e.severity),esc(e.event_type),esc(e.user_name),esc(e.source_ip),`<code>${esc((e.request_id||'').slice(0,12))}</code>`,esc(e.detail)]))}
    </div>
  `;
  const editor=$('#member-term');
  for(const u of users.filter(x=>x.term && Number.isSafeInteger(x.id))){
    const b=$('[data-term="'+u.id+'"]');
    if(b)b.onclick=()=>openMemberTerm(u,editor);
  }
  $('#pilot-tenant-form').onsubmit=async e=>{e.preventDefault();const data={};new FormData(e.target).forEach((v,k)=>data[k]=v);await api('/api/admin/pilot/tenants',{method:'POST',body:JSON.stringify(data)});render();};
  $('#pilot-user-form').onsubmit=async e=>{e.preventDefault();const data={};new FormData(e.target).forEach((v,k)=>data[k]=k==='tenant_id'?Number(v):v);await api('/api/admin/pilot/users',{method:'POST',body:JSON.stringify(data)});render();};
}
async function setPilotUserStatus(id,status){
  const verb=status==='Disabled'?'disable':'enable';
  if(!confirm(`Confirm ${verb} for this SalCAPA account?`))return;
  await api(`/api/admin/pilot/users/${id}/status`,{method:'POST',body:JSON.stringify({status})});
  render();
}

async function backups(){
  if(currentRole!=='System Administrator'){ $('#content').innerHTML='<div class="notice">Backup and recovery controls require the System Administrator role.</div>'; return; }
  const [rows,dr,requests]=await Promise.all([api('/api/admin/backups'),api('/api/admin/dr-validations'),api('/api/admin/restore-requests')]);
  $('#content').innerHTML=`<div class="card"><div class="section-title"><h2>Backup & Recovery</h2><button class="btn" id="create-backup">Create Verified Backup</button></div><p class="subtle">Integrity verification and isolated recovery validation are non-destructive. A real restore remains unavailable until scope and reason are documented and an authorized restore request is recorded.</p></div><div class="section-title"><h2>Backup Register</h2><span class="subtle">${rows.length} backups</span></div>${table(['ID','Created','Created By','File','Size','SHA-256','Verified','Restore','Actions'],rows.map(x=>[x.id,esc(x.created_at),esc(x.created_by),esc(x.filename),formatBytes(x.size_bytes),`<code>${esc(x.sha256.slice(0,16))}…</code>`,x.verified_at?badge('Verified'):badge('Not Verified'),esc(x.restore_status||''),`<div class="row-actions"><button class="btn secondary" onclick="verifyBackup(${x.id})">Verify</button><button class="btn secondary" onclick="drValidateBackup(${x.id})">DR Validate</button><button class="btn secondary" onclick="downloadBackup(${x.id},'${esc(x.filename)}')">Download</button><button class="btn" onclick="requestRestore(${x.id})">Request Restore</button></div>`]))}<div class="section-title"><h2>Restore Authority Register</h2><span class="subtle">${requests.length} governed requests</span></div>${table(['ID','Backup','Scope','Status','Requested By','Authorized By','Actions'],requests.map(x=>[x.id,x.backup_id,esc(x.scope),badge(x.status),esc(x.requested_by),esc(x.authorized_by),x.status==='Pending'?`<div class="row-actions"><button class="btn" onclick="decideRestore(${x.id},'Authorized')">Authorize</button><button class="btn secondary" onclick="decideRestore(${x.id},'Rejected')">Reject</button></div>`:x.status==='Authorized'&&systemMode.restore_enabled?`<button class="btn" onclick="executeRestore(${x.backup_id},${x.id})">Execute Restore</button>`:'']))}<div class="section-title"><h2>DR Validation History</h2><span class="subtle">${dr.length} runs</span></div>${table(['Time','Backup','Status','DB Integrity','Assessments','Attachments','Validated By'],dr.map(x=>[esc(x.validated_at),esc(x.filename),badge(x.status),esc(x.database_integrity),x.assessment_count,x.attachment_count,esc(x.validated_by)]))}`;
  $('#create-backup').onclick=async()=>{await api('/api/admin/backups',{method:'POST'});render();};
}
async function verifyBackup(id){const r=await api(`/api/admin/backups/${id}/verify`,{method:'POST'});alert(r.ok?'Backup integrity verified.':'Backup verification failed: '+r.errors.join('; '));render();}
async function drValidateBackup(id){const r=await api(`/api/admin/backups/${id}/dr-validate`,{method:'POST'});alert(r.ok?`DR validation passed. Assessments: ${r.assessment_count}; attachments: ${r.attachment_count}`:'DR validation failed: '+r.errors.join('; '));render();}
async function downloadBackup(id,name){const r=await fetch(`/api/admin/backups/${id}/download`,{headers:authHeaders()});if(!r.ok)throw new Error(await r.text());const blob=await r.blob();const u=URL.createObjectURL(blob);const a=document.createElement('a');a.href=u;a.download=name;a.click();URL.revokeObjectURL(u);}
async function requestRestore(id){const scope=prompt('Exact restore scope:');if(!scope)return;const reason=prompt('Document the restore reason:');if(!reason)return;await api('/api/admin/restore-requests',{method:'POST',body:JSON.stringify({backup_id:id,scope,reason})});render();}
async function decideRestore(id,decision){const reason=prompt(`Document the ${decision.toLowerCase()} decision basis:`);if(!reason)return;await api(`/api/admin/restore-requests/${id}/decision`,{method:'POST',body:JSON.stringify({decision,reason})});render();}
async function executeRestore(backupId,requestId){if(!confirm('Execute this authorized restore? A pre-restore safety backup will be created first.'))return;await api(`/api/admin/backups/${backupId}/restore?restore_request_id=${requestId}`,{method:'POST'});alert('Authorized restore completed.');location.reload();}

async function initialize(){
  globalThis.SalusBoardAlert?.stop();
  globalThis.SalusObservationAlert?.stop();
  if(new URLSearchParams(window.location.search).get('view')==='level1a')currentView='level1a';
  try{systemMode=await fetch('/api/system/mode',{cache:'no-store'}).then(r=>r.json());}catch(e){systemMode={auth_mode:'prototype',restore_enabled:false};}
  if(['session','oidc'].includes(systemMode.auth_mode)){
    const r=await fetch('/api/auth/session'); if(!r.ok){showLogin();return;} accessState=await r.json(); currentUser=accessState.user; currentRole=accessState.role;
  }else{ try{accessState=await api('/api/system/access');}catch(e){} }
  workspaceState=null;
  try{workspaceState=await api('/api/salcapa/workspace');applyWorkspaceNavigation();}catch(e){}
  if(currentView==='level1a' && isProtectedMember() &&
     systemMode.customer_signin_available===true &&
     systemMode.level1a_draft_available===false && systemMode.level1a_purchase_available===false){
    currentView='overview';
  }
  renderIdentity();
  SalusHome.shell(currentView);
  globalThis.SalusContacts?.start();
  globalThis.SalusObservationAlert?.start();
  globalThis.SalusBoardAlert?.start();
  try { await renderAssessmentSelector(); }
  catch { activeAssessmentId=null; }
  if(boardReviewLink() && accessState?.authenticated && systemMode.auth_mode==='oidc'){
    history.replaceState(history.state,'','/');
    if(globalThis.SalusBoardAlert?.openFromEmail())return;
  }
  const libraryView=new URLSearchParams(window.location.search);
  if(accessState?.authenticated&&systemMode.auth_mode==='oidc'&&window.SalusDiscovery?.allowed()&&
     ['all','salus','infragard','hftp'].includes(libraryView.get('org'))){
    if(libraryView.get('view')==='discovery')return setView('discovery');
    if(libraryView.get('view')==='programs'&&window.SalusPrograms?.allowed())return setView('programs');
  }
  render();
}
initialize();

const researchDisciplines=[["Protective intelligence","Critical","OSINT-026"],["Geopolitical intelligence","Critical","OSINT-029"],["Civil unrest and labor disruption","Critical","OSINT-023"],["Criminal intelligence","Critical","OSINT-026"],["Corporate intelligence","High","OSINT-035"],["Investigative research","Critical","OSINT-034"],["Financial intelligence","High","OSINT-007"],["Diplomatic intelligence","Critical","OSINT-040"],["Travel intelligence","Critical","OSINT-040"],["Maritime intelligence","High","OSINT-027"],["Rail transportation","High","OSINT-011"],["Infrastructure resilience","Critical","OSINT-044"],["Environmental intelligence","Critical","OSINT-025"],["Public health intelligence","Critical","OSINT-024"],["Emergency management","Critical","OSINT-005"],["Internet and communications","Critical","OSINT-041"],["Supply chain intelligence","High","OSINT-023"],["Food and water security","High","OSINT-025"],["Facility intelligence","Critical","OSINT-036"],["Event intelligence","Critical","OSINT-005, OSINT-011"],["Reputation intelligence","High","OSINT-039"],["Media verification","Critical","OSINT-039"],["Legal and regulatory intelligence","Critical","OSINT-008"],["Community intelligence","High","OSINT-043"],["Weather and climate","Critical","OSINT-028"],["Insurance and loss intelligence","High","OSINT-045"],["Human factors","High","OSINT-024"],["Business continuity","Critical","OSINT-044"],["Historical incident intelligence","Critical","OSINT-027, OSINT-032"],["Emerging technology","High","OSINT-009"]];

async function staffResearch(){
  const host=$('#content');
  host.replaceChildren();
  if(isProtectedMember()||!['System Administrator','Assessment Director'].includes(currentRole)) return;
  const root=document.createElement('section');
  root.setAttribute('aria-label','Research & Planning');
  root.style.cssText='max-width:70rem;overflow-wrap:anywhere';
  host.append(root);
  let seq=0;
  const role=currentRole;
  const valid=n=>n===seq && root.isConnected && currentView==='research_planning' && currentRole===role && !isProtectedMember();
  const post=data=>api('/api/staff/research-planning',{method:'POST',body:JSON.stringify(data)});
  const areas=['My work','Public research','Knowledge Library','ADVON planning','Review queue'];
  const areaCodes=['work','public','library','advance','review'];
  const links=[['dashboard','salintel_domains'],['salintel','shared_web_links'],['salintel_domains'],[],['salthira','reports']];
  const guidance=[
    'Check the assignment, due date and next action in Command Center. Record the work type, neutral topic and scope changes.',
    'Search public sources by topic or jurisdiction. Check global through local authorities and comparable investigations. Keep inferred topics separate from member facts.',
    'Use the authorized internal record. Check original editions, rights, source history, restrictions and approved lessons. Record any gaps in access. No internal documents are returned here.',
    'Use authorized operations to record events, source, local time zone, status, effect, alternatives, owner and next verification. Explain any immaterial horizon.',
    'Compare historical decisions, outcomes and limits. Document contrary findings, source dependence, corrections, uncertainty and what would change the decision. Human qualification and report issue are separate.'
  ];
  function shortcut(body,result,i){
    const route=['ROLLOUT','OSINT','LIBRARY','ADVON'][i],url=result.chats?.[route];
    const title=['SalCAPA Level 1A Roll-out','Salus Intelligence & Research Library','Knowledge Library Build','ADVON Planning'][i];
    const provider=route==='ADVON'?'ChatGPT':'Codex';
    const prefix=route==='ADVON'?'https://chatgpt.com/c/':'codex://threads/';
    if(route && typeof url==='string' && url.startsWith(prefix) && url.length===prefix.length+36 &&
       /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(url.slice(prefix.length))){
      const link=document.createElement('a');
      link.href=url;link.rel='noreferrer noopener';
      if(route==='ADVON')link.target='_blank';
      link.textContent='Open '+title+' in '+provider;
      body.append(link);
      body.insertAdjacentHTML('beforeend','<p>No assignment data is sent.</p>');
    }else if(route){
      const fallback=document.createElement('p');
      fallback.textContent='No private shortcut configured. In '+provider+', select '+title+'.';
      body.append(fallback);
    }
  }
  function internalButton(container){
    const button=document.createElement('button');
    button.type='button';
    button.textContent='Salus internal work';
    container.append(button);
    button.onclick=async()=>{
      if(!valid(seq)||!button.isConnected)return;
      root.innerHTML='<button type="button">Back to assigned work</button><h2>Salus internal work</h2><nav aria-label="Internal work areas" style="display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0"></nav><article></article>';
      const nav=root.querySelector('nav'),body=root.querySelector('article');
      root.querySelector('button').onclick=()=>{if(valid(seq))return staffResearch()};
      function unavailable(status){
        ++seq;
        nav.replaceChildren();
        body.setAttribute('role','status');
        body.textContent=status===403?'Salus internal work is unavailable for this sign-in. An active internal assignment is required.':
          status===401?'Your session has ended. Sign in again.':'Salus internal work could not load. Reopen Research & Planning to try again.';
      }
      async function showInternal(i){
        if(!valid(seq)||!body.isConnected)return;
        const n=++seq;
        body.textContent='Checking internal work access…';
        try{
          const result=await api('/api/staff/internal-work',{method:'POST',body:'{}',cache:'no-store',redirect:'error'});
          if(!valid(n))return;
          const area=areaCodes[i],answers=result.reference?.[area];
          if(!answers)throw Error();
          if(!nav.children.length)areas.forEach((name,k)=>{
            const b=document.createElement('button');
            b.type='button';b.textContent=name;b.onclick=()=>showInternal(k);nav.append(b);
          });
          Array.from(nav.children).forEach((b,k)=>b.setAttribute('aria-pressed',String(i===k)));
          body.innerHTML='<h3 tabindex="-1">'+areas[i]+'</h3>';
          shortcut(body,result,i);
          body.insertAdjacentHTML('beforeend','<h4>Quick guide</h4><p>Open a topic for written guidance. This guide makes no AI request.</p>');
          for(const [key,label] of Object.entries({start:'First steps',check:'Assumptions to check',gaps:'Missing evidence',example:'Fictional example',handoff:'Handoff checklist'})){
            if(typeof answers[key]!=='string')continue;
            const detail=document.createElement('details'),summary=document.createElement('summary'),answer=document.createElement('p');
            summary.textContent=label;answer.textContent=answers[key];
            detail.append(summary,answer);body.append(detail);
          }
          staffGuidance(body,result.assistant,area,null,()=>valid(n),unavailable);
          body.querySelector('h3').focus();
        }catch(error){if(valid(n))unavailable(error?.status)}
      }
      await showInternal(0);
    };
  }
  try {
    const data=await post({});
    if(!valid(0))return;
    root.innerHTML='<div style="display:flex;flex-wrap:wrap;gap:.5rem"><label>Assigned work <select style="max-width:100%"></select></label></div><nav aria-label="Research areas" style="display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0"></nav><article></article>';
    internalButton(root.querySelector('div'));
    const select=root.querySelector('select'),body=root.querySelector('article'),nav=root.querySelector('nav');
    data.assignments.forEach(a=>select.add(new Option(a.name,a.id)));
    if(data.assignments.some(a=>a.id===activeAssessmentId))select.value=String(activeAssessmentId);
    async function show(i,term='',offset=0){
      const n=++seq,id=Number(select.value);
      body.textContent='Checking assignment…';
      try {
        const result=await post({assessment_id:id,term,offset,search:i===1});
        if(!valid(n))return;
        const a=result.assignments[0];
        if(a.id!==id)throw Error();
        Array.from(nav.children).forEach((b,k)=>b.setAttribute('aria-pressed',String(i===k)));
        body.innerHTML='<h2 tabindex="-1">'+areas[i]+'</h2><p>'+esc(a.name)+' · '+esc(a.status)+' · Target date '+esc(fmtPackageDate(a.target_completion))+'</p><p>'+guidance[i]+'</p>';
        staffGuidance(body,result.assistant,areaCodes[i],id,()=>valid(n));
        shortcut(body,result,i);
        if(i===3)body.insertAdjacentHTML('beforeend','<p>Review 24 hours, 72 hours, 7 days, 30 days, 90 days, 12 months and beyond 12 months.</p><p>Restricted SalOPS™ assignments stay in Operations &amp; Requests. No engagement data is shown here.</p>');
        if(i===1){
          const r=result.research;
          body.insertAdjacentHTML('beforeend','<details><summary>Screen all 30 disciplines and record each disposition in the assignment</summary><ol>'+researchDisciplines.map(row=>'<li>'+esc(row.join(' · '))+'</li>').join('')+'</ol></details><form><label>Topic or jurisdiction <input maxlength="100"></label><button>Search register</button></form><p role="status">'+r.total+' results · Unvetted Candidate</p><ol start="'+(offset+1)+'">'+r.items.map(x=>'<li><strong>'+esc(x.id+' · '+x.source)+'</strong><p>'+esc(x.reach)+'</p><p>'+esc(x.use)+'</p></li>').join('')+'</ol>');
          const input=body.querySelector('input');input.value=term;
          body.querySelector('form').onsubmit=e=>{e.preventDefault();show(i,input.value)};
          for(const delta of [-20,20])if(offset+delta>=0&&offset+delta<r.total){
            const b=document.createElement('button');b.textContent=delta<0?'Previous':'Next';b.onclick=()=>show(i,term,offset+delta);body.append(b);
          }
        }
        for(const view of links[i]){
          const dest=document.querySelector('#nav [data-view="'+view+'"]');
          if(!dest||dest.closest('[hidden]'))continue;
          const b=document.createElement('button');b.textContent=dest.textContent;
          b.onclick=async()=>{
            const ticket=++seq;
            try{
              const check=await post({assessment_id:id});
              if(valid(ticket)&&check.assignments[0].id===id&&!dest.closest('[hidden]')){
                activeAssessmentId=id;setView(view);
              }
            }catch{if(valid(ticket))body.textContent='Assignment unavailable.'}
          };
          body.append(b);
        }
        body.querySelector('h2').focus();
      }catch{if(valid(n))root.textContent='Assignment or research register unavailable.'}
    }
    areas.forEach((name,i)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>show(i);nav.append(b)});
    select.onchange=()=>show(0);await show(0);
  }catch(error){
    if(valid(0))root.textContent=researchLoadMessage(error);
    if(valid(0)&&error?.status===403)internalButton(root);
  }
}

function staffGuidance(body, catalog, area, id, valid, onDenied) {
  const choices=catalog?.questions?.[area];
  if(!choices)return;
  const add=(tag,parent,text)=>{
    const el=document.createElement(tag);
    if(text)el.textContent=text;
    parent.append(el);
    return el;
  };
  const panel=add('section',body);
  panel.setAttribute('aria-label','SalCAPA staff assistant');
  panel.style.cssText='border-left:4px solid #145481;padding:1rem;background:#f2f6fa;color:#122d48;margin:1rem 0';
  add('h3',panel,'Staff assistant');
  add('p',panel,'Choose a general question. Only the question and instructions below go to OpenAI. Your files, assignment details and private chats stay separate.');
  const label=add('label',panel,'Question ');
  const select=add('select',label);
  select.style.cssText='display:block;width:100%;max-width:100%';
  const detail=add('details',panel);
  add('summary',detail,'Review what will be sent');
  add('p',detail,catalog.instructions);
  const preview=add('p',detail);
  for(const [code,text] of Object.entries(choices)){
    add('option',select,text.split('answer this question. ').pop()).value=code;
  }
  select.onchange=()=>{preview.textContent=choices[select.value]};
  select.onchange();
  const ask=add('button',panel,'Ask staff assistant');
  ask.type='button';
  const clear=add('button',panel,'Clear answers');
  clear.type='button';
  const status=add('p',panel);
  status.setAttribute('role','status');
  const history=add('div',panel);
  let generation=0;
  clear.onclick=()=>{generation++;history.replaceChildren();status.textContent='Answers cleared.'};
  ask.onclick=async()=>{
    if(!valid()||ask.disabled)return;
    const ticket=++generation,question=select.value;
    ask.disabled=true;
    status.textContent='Checking access and preparing guidance…';
    try{
      const res=await fetch('/api/staff/assistant',{
        method:'POST',credentials:'same-origin',cache:'no-store',
        headers:{'Content-Type':'application/json','X-Salus-Guidance':'1'},
        body:JSON.stringify(id===null?{internal:true,area,question}:{assessment_id:id,area,question})
      });
      if(!valid())return;
      // Clearing a pending answer must not hide a loss of internal access.
      if(onDenied&&[401,403].includes(res.status))return onDenied(res.status);
      if(generation!==ticket)return;
      if(!res.ok){
        if([401,403].includes(res.status))history.replaceChildren();
        status.textContent=res.status===429?'Daily limit reached.':'Guidance unavailable. Check your assignment or try later.';
        return;
      }
      const data=await res.json();
      if(!valid()||generation!==ticket)return;
      const answer=add('article',history);
      add('h4',answer,choices[question]);
      const text=add('p',answer,data.answer);
      text.style.whiteSpace='pre-wrap';
      status.textContent='AI draft. Check sources and conclusions before use. Each question is independent.';
    }catch{
      if(valid()&&generation===ticket)status.textContent='No answer received. Check your connection.';
    }finally{ask.disabled=false}
  };
}
