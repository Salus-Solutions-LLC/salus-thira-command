/* Read-only aggregate display. This renderer receives no evidence text, prompts or URLs. */
window.SalusReviewPanel = (() => {
  'use strict';
  const sections = ['Executive overview','Security & CounterShift','LLM program','Evidence & compliance'];
  const controls = [
    ['internet','Public sources','Research lead','Confirm the selected passages and any changes to the source.'],
    ['osint','Research indexes','Research lead','Reconcile the current indexes and qualify each source before use.'],
    ['knowledge','Knowledge Library','Knowledge administrator','Check for an existing receipt. Reconcile each source version and verify the saved result.'],
    ['operations','Operating records','Operations lead','Verify authorized use, denial after access ends and recovery of normal service.'],
    ['requirements','Charter requirements','Program owner','Match unresolved requirements to evidence and document each decision.']
  ];
  const levels = {green:'Green · On track',yellow:'Yellow · Watch',orange:'Orange · Action needed',red:'Red · Urgent',unknown:'Status unverified'};
  const decisions = {held:'On hold',unverified:'Unverified',approved:'Review approved'};
  const colors = {passed:'green',open:'yellow',failed:'red'};
  const count = n => Number.isSafeInteger(n) && n >= 0;
  const num = n => count(n) ? n.toLocaleString('en-US') : 'Unknown';
  const stamp = v => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(v) &&
    Number.isFinite(Date.parse(v)) && new Date(v).toISOString().replace('.000Z','Z') === v;
  const when = v => stamp(v) ? new Intl.DateTimeFormat('en-GB',{day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit',hourCycle:'h23',timeZone:'UTC'}).format(new Date(v)) + ' UTC' : 'Unavailable';
  const pill = (tone,label) => '<span class="sr-tag sr-'+tone+'">'+label+'</span>';
  const metric = (label,value,explanation) => '<div class="sr-stat"><dt>'+label+'</dt><dd>'+value+'</dd><dd class="sr-note">'+explanation+'</dd></div>';
  const grid = (...values) => '<dl class="sr-grid">'+values.join('')+'</dl>';
  const link = (section,label) => '<button type="button" data-review-go="'+section+'">'+label+' <span aria-hidden="true">→</span></button>';
  const action = (title,owner,body,nav='') => '<div class="sr-row"><div><h3>'+title+'</h3><span>'+owner+'</span></div><p>'+body+'</p>'+nav+'</div>';
  const heading = title => '<h2 tabindex="-1">'+title+'</h2>';
  const validSnapshot = data => stamp(data?.as_of) && count(data.security?.events_today) &&
    count(data.security?.alerts_today) && data.security.alerts_today <= data.security.events_today &&
    typeof data.llm?.enabled === 'boolean' && ['requests_today','answers_today','unavailable_today','withheld_today'].every(k=>count(data.llm[k])) &&
    (data.llm.daily_limit === null || count(data.llm.daily_limit));
  function acceptedRecord(r,now) {
    if (!r || !stamp(r.reviewed_at) || !stamp(now)) return null;
    const age = Date.parse(now)-Date.parse(r.reviewed_at);
    if (age<0 || age>=604800000 || !['green','yellow','orange','red'].includes(r.status) ||
        !Object.hasOwn(decisions,r.readiness) || !controls.every(([k])=>['passed','open','failed'].includes(r.checks?.[k])) ||
        ![r.pending,r.tests_passed,r.tests_run].every(count) || r.tests_passed>r.tests_run ||
        ![r.findings,r.overdue,r.corrective_actions,r.accuracy_percent,r.cost_usd_cents].every(x=>x===null||count(x)) ||
        r.accuracy_percent>100) return null;
    const unresolved = controls.some(([k])=>r.checks[k]!=='passed') || r.pending || r.findings || r.overdue || r.corrective_actions ||
      !r.tests_run || r.tests_passed!==r.tests_run;
    if (r.pending && r.checks.requirements==='passed') return null;
    if (r.status==='green' && r.readiness!=='approved') return null;
    if (r.readiness==='approved' && (unresolved || [r.findings,r.overdue,r.corrective_actions,r.accuracy_percent,r.cost_usd_cents].includes(null))) return null;
    return r;
  }
  function mount(host,data,{page=0,practice=false,refresh,stillAllowed}) {
    if (!validSnapshot(data)) throw new Error('Aggregate snapshot unavailable');
    const r=acceptedRecord(data.review,data.as_of), llm=data.llm, sec=data.security;
    const passed=controls.filter(([key])=>r?.checks[key]==='passed').length;
    const failed=controls.filter(([key])=>r?.checks[key]==='failed').length;
    const pending=r?5-passed:null;
    const ready=r ? decisions[r.readiness] : 'Unverified';
    const tone=r?.status || 'unknown';
    const cases=r && r.tests_run ? num(r.tests_passed)+' / '+num(r.tests_run) : 'Unknown';
    const active=llm.enabled?'Enabled':'Off';
    const overdue=r?.overdue;
    const mode=practice?'Practice data · No live connection':'Restricted · Read only';
    const pct = count(r?.accuracy_percent) ? num(r.accuracy_percent)+'%' : 'Unknown';
    const cost = count(r?.cost_usd_cents) ? new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'}).format(r.cost_usd_cents/100) : 'Unknown';
    function view(n){
      if(n===0) return heading('What needs a decision')+
        grid(metric('Evidence checks',r?passed+' / 5':'Unknown',r?num(pending)+' unresolved · '+num(failed)+' failed':'No current review'),
          metric('Paid guidance',ready,'Feature switch · '+active),
          metric('High or critical events',num(sec.alerts_today),'Since 00:00 UTC'),
          metric('Overdue reviews',num(overdue),'Latest review'))+
        '<div class="sr-list">'+action(!r?'Obtain a current review':pending?'Resolve evidence gaps':'Review the evidence','Program owner',
          !r?'Verify the protected review record and its date. Refresh after the source is restored.':
          pending?'Check the responsible roles and next steps for each unresolved item.':'Confirm whether the results cover the intended work before accepting risk.',link(3,'Review evidence'))+
        action('Paid staff guidance','Application owner',r?.readiness==='approved'?'Confirm the release decision and operating limits. Approval here cannot change the live setting.':
          (llm.enabled?'The switch is on without verified approval. Escalate for immediate review.':'Keep paid guidance off until usage, cost and recovery checks are approved.'),link(2,'Review LLM'))+
        action('Security follow-up','Security lead',sec.alerts_today?'Check high or critical events in the restricted log. Verify that essential work can continue.':'Check open findings and verify that safeguards preserve normal service.',link(1,'Review security'))+'</div>';
      if(n===1) return heading('Security & CounterShift')+
        grid(metric('Security events',num(sec.events_today),'Since 00:00 UTC'),metric('High or critical',num(sec.alerts_today),'Included in security events'),
          metric('Open findings',num(r?.findings),'Latest review'),metric('Corrective actions',num(r?.corrective_actions),'Still open'))+
        '<div class="sr-list">'+action('Confirm the exposure','Security lead','Review vulnerabilities and findings in the restricted source. Apply CounterShift where a cyber event could materially affect the work.')+
        action('Test the safeguard','Control owner','Verify that an unauthorized action is blocked. Keep the result with the source record.')+
        action('Test service continuity','Operations lead','Confirm that authorized work still succeeds. After an interruption, verify recovery without a duplicate.',link(3,'See evidence'))+'</div>';
      if(n===2) return heading('LLM program')+
        grid(metric('Paid staff guidance',active,'Feature switch only'),metric('Requests today',num(llm.requests_today),'Daily limit · '+num(llm.daily_limit)),
          metric('Answers today',num(llm.answers_today),'Unavailable · '+num(llm.unavailable_today)+' · Withheld · '+num(llm.withheld_today)),metric('Production readiness',ready,'Latest review'))+
        heading('Quality and cost')+
        grid(metric('Tests passed',cases,'Reviewed tests'),metric('Verified accuracy',pct,'Evaluated responses'),metric('Reported spend',cost,'Review period'))+
        '<div class="sr-list">'+action('Access and data use','Application owner','Withheld replies were blocked after an access or configuration change. Check the audit record before repeating a request. Verify assignments, permitted sources, retention and the approved model.')+
        action('Release decision','Program owner','Check the budget and tenant limit. Require authorized live verification of quality, denial, recovery and rollback. Test results alone do not establish accuracy.',link(3,'See evidence'))+'</div>';
      return heading('Evidence & compliance')+
        grid(metric('Checks passed',r?passed+' / 5':'Unknown','Current review'),metric('Overdue reviews',num(overdue),'Owner follow-up'),
          metric('Pending requirements',num(r?.pending),'Awaiting evidence or disposition'))+
        '<div class="sr-list">'+controls.map(([k,title,owner,step])=>{
          const state=r?.checks[k];
          return action(title,owner,state==='passed'?'Recheck when the source or scope changes.':step,
           pill(colors[state]||'unknown',state?state[0].toUpperCase()+state.slice(1):'Unverified'));
        }).join('')+'</div>';
    }
    function draw(n,focus) {
      if (!stillAllowed()) {host.replaceChildren();return;}
      const warning=[
        llm.enabled && r?.readiness!=='approved' ? 'Paid guidance is enabled without verified approval. Escalate to the program owner.' : '',
        !r ? 'No current review is available. Check the source and refresh. Reviews expire after seven days.' : ''
      ].filter(Boolean).join(' ');
      host.innerHTML='<section class="sr-board" aria-label="Security and LLM review">'+
        '<div class="sr-top"><div><span class="sr-kicker">'+mode+'</span><div class="sr-state">'+pill(tone,levels[tone])+
        '<span>Last review · '+when(r?.reviewed_at)+'</span></div></div>'+
        (refresh?'<button type="button" data-review-refresh>Refresh status</button>':'')+'</div>'+
        (warning?'<p class="sr-warning" role="status">'+warning+'</p>':'')+
        '<div role="group" class="sr-nav" aria-label="Review sections">'+sections.map((t,i)=>'<button type="button" data-review-go="'+i+'" aria-pressed="'+(n===i)+'">'+t+'</button>').join('')+
        '</div><div class="sr-body">'+view(n)+'</div><p class="sr-foot">'+(practice?'Practice snapshot':'Status checked')+' · '+when(data.as_of)+' · Unknown means no verified value is available.</p></section>';
      host.querySelectorAll('[data-review-go]').forEach(b=>b.addEventListener('click',()=>draw(Number(b.dataset.reviewGo),true)));
      host.querySelector('[data-review-refresh]')?.addEventListener('click',()=>refresh(n));
      if (focus) host.querySelector('.sr-body h2').focus();
    }
    draw(page,false);
  }
  return Object.freeze({mount});
})();

// Never attach protected results to a replacement account, tab restoration or late reply.
window.SalusReview = (() => {
  'use strict';
  let ticket = 0, pending = null, expiry = null;
  const id = n => Number.isSafeInteger(n) && n>0;
  const allowed = () => systemMode.auth_mode==='oidc' &&
    currentRole==='System Administrator' && accessState?.role===currentRole &&
    accessState.user===currentUser && id(accessState.tenant_id) && id(accessState.user_id) &&
    workspaceState?.security_review_available===true && SalusHome.valid(workspaceState,accessState);
  function nav() {
    const b=document.querySelector('#nav button[data-view="security_review"]');
    const enabled=allowed();
    if (b) {b.hidden=!enabled;b.style.display=enabled?'':'none';}
    if(!enabled && document.getElementById('security-review-host')) {
      clear();
      if(currentView==='security_review')notice(document.getElementById('content'),'This review is unavailable for this sign-in.',false);
    }
  }
  function clear() {
    ticket++;
    pending?.abort();
    pending=null;
    clearTimeout(expiry);
    document.getElementById('security-review-host')?.remove();
  }
  function reset() {
    clear();
    const b=document.querySelector('#nav button[data-view="security_review"]');
    if(b){b.hidden=true;b.style.display='none';}
  }
  function notice(host,text,retry){
    host.replaceChildren();
    const p=document.createElement('p');
    p.className='home-message';p.setAttribute('role','status');p.textContent=text;
    host.append(p);
    if(retry){
      const button=document.createElement('button');
      button.type='button';button.className='home-text';button.textContent='Try again';
      button.onclick=()=>open();host.append(button);
    }
  }
  async function open(page=0) {
    if (currentView!=='security_review') return;
    clear();
    const host=document.createElement('div');
    host.id='security-review-host';
    document.getElementById('content').replaceChildren(host);
    const deny=()=>{
      if(workspaceState) delete workspaceState.security_review_available;
      nav();
    };
    if (!allowed()) {deny();return;}
    const seq=ticket, session=accessState, w=workspaceState, tenant=session.tenant_id, user=session.user_id;
    const same=()=>seq===ticket && host.isConnected && currentView==='security_review' &&
      session===accessState && w===workspaceState && session.tenant_id===tenant && session.user_id===user && allowed();
    const controller=new AbortController();
    pending=controller;
    const timer=setTimeout(()=>controller.abort(),15000);
    notice(host,'Checking access and loading the review…',false);
    try {
      const data=await api('/api/staff/security-review',{
        method:'GET',cache:'no-store',redirect:'error',credentials:'same-origin',signal:controller.signal,
        headers:{'X-Salus-Review':'1'}
      });
      if(!same())return;
      if(data?.tenant_id!==tenant || data?.user_id!==user){deny();return;}
      SalusReviewPanel.mount(host,data,{page,refresh:open,stillAllowed:same});
      expiry=setTimeout(()=>{if(same()) conceal();},300000);
    } catch (err) {
      if(!same())return;
      if(err?.status===401){accessState=null;workspaceState=null;showLogin('Please sign in again.');return;}
      if(err?.status===403){deny();return;}
      notice(host,'Status is unavailable. No previous values are displayed.',true);
    } finally {
      clearTimeout(timer);
      if(ticket===seq)pending=null;
    }
  }
  function conceal(){
    const host=document.getElementById('security-review-host');
    if(currentView!=='security_review'||!host) return;
    const parent=host.parentNode;
    clear();parent.replaceChildren(host);
    notice(host,'The review was cleared. Check access again to see the latest status.',allowed());
  }
  document.addEventListener('visibilitychange',()=>{if(document.hidden)conceal();});
  window.addEventListener('pagehide',conceal);
  return Object.freeze({nav,open,clear,reset});
})();
