/* The home reads the existing permission-filtered operating picture. It never
   submits a decision, submits a form, starts a purchase or opens a file for the user. */
window.SalusHome = (() => {
  'use strict';
  const members = new Set(['Client Executive', 'Contributor']);
  const staff = new Set(['System Administrator','Assessment Director','Lead Assessor',
    'SME Assessor','Program Owner','Auditor']);
  const reports = new Set(['System Administrator','Assessment Director','Lead Assessor']);
  const list = a => Array.isArray(a) ? a : [];
  const id = x => Number.isSafeInteger(x) && x > 0;
  const nav = view => document.querySelector('#nav button[data-view="' + view + '"]');
  const valid = (w, s) => !!w && !!s && w.user === s.user && !!s.user &&
    w.role === s.role && (members.has(w.role) ? w.experience === 'Protected Member' :
      staff.has(w.role) && w.experience === 'Salus Personnel');
  let focusTarget = null;
  let ticket = 0;

  function shell(view) {
    const body = document.body;
    body.dataset.page = view;
    const w = workspaceState;
    const loggedIn = valid(w, accessState) && currentRole === w.role && currentUser === w.user;
    if (!loggedIn) return;
    const member = members.has(w.role);
    body.dataset.shell = member ? 'member' : 'staff';
    const primary = document.querySelector('#nav .nav-primary');
    const others = document.querySelector('#nav .nav-work-area-list');
    if (!primary || !others) return;
    // Move the real controls, keeping their individual visibility rules and event handlers.
    const home = nav('overview');
    home.textContent = member ? 'My assessment' : 'My work';
    const panels = member ? ['overview','level1a','dashboard','common_operating_picture'] :
      ['overview','salthira','research_planning','salops','level1a_staff','reports','dashboard'];
    if (body.dataset.navRole !== w.role) {
      const extras = document.createElement('div');
      extras.className = 'home-extra';
      others.prepend(extras);
      for (const b of primary.querySelectorAll('button[data-view]')) {
        if (!panels.includes(b.dataset.view)) extras.append(b);
      }
      for (const key of panels) {
        const b = nav(key);
        if (!b) continue;
        if (key === 'research_planning') b.dataset.homeStaff = 'true';
        primary.append(b);
      }
      for (const node of others.querySelectorAll('.home-extra:empty')) node.remove();
      body.dataset.navRole = w.role;
    }
    const level = nav('level1a_staff');
    if (level) level.hidden = member || !reports.has(w.role);
    const command = nav('dashboard');
    command.textContent = member ? 'Messages and decisions' : 'Command Center';
    command.removeAttribute('aria-label');
    command.removeAttribute('title');
    const picture = nav('common_operating_picture');
    picture.textContent = member ? 'Situation and updates' : 'Common Operating Picture';
    picture.removeAttribute('aria-label');
    picture.removeAttribute('title');
    for (const b of document.querySelectorAll('#nav button[data-view]')) {
      if (b.dataset.view === view) b.setAttribute('aria-current','page');
      else b.removeAttribute('aria-current');
    }
    if (view === 'overview') {
      document.getElementById('page-title').textContent = home.textContent;
      document.querySelector('#nav .nav-work-areas').open = false;
    } else if (member && (view === 'dashboard' || view === 'common_operating_picture')) {
      document.getElementById('page-title').textContent = nav(view).textContent;
    }
  }

  function reset(){
    ticket++;
    focusTarget = null;
    document.body.dataset.shell = 'signedout';
    document.body.dataset.page = 'signin';
    document.getElementById('identity-box')?.remove();
    document.querySelectorAll('#nav [data-salus-only="true"],#nav [data-admin-only="true"]').forEach(b=>b.hidden=true);
    document.getElementById('page-title').textContent = 'SalCAPA™';
    document.getElementById('page-subtitle').textContent = '';
  }

  function shortcuts(defaults, rows) {
    const unique = new Map();
    for (const row of [...list(defaults),...list(rows)]) {
      if (typeof row?.url !== 'string' || typeof row.description !== 'string') continue;
      let url;
      try { url = new URL(row.url); } catch { continue; }
      if (url.protocol !== 'https:' || url.username || url.password || url.search || url.hash ||
          /(^|\.)(chatgpt\.com|chat\.openai\.com)$/.test(url.hostname) ||
          (/(^|\.)sharepoint\.com$/.test(url.hostname) &&
           !/^\/(?:(?:sites|teams)\/[\w.-]+\/?)?$/i.test(url.pathname))) continue;
      const label = row.description.trim().replace(/\s+/g,' ');
      if (label && !unique.has(url.href)) unique.set(url.href, {label, href:url.href, host:url.host});
    }
    return [...unique.values()].slice(0,6);
  }

  function workload(data, role) {
    const executive = role === 'Client Executive';
    const member = members.has(role);
    const decisions = list(data.act?.decision_requests).filter(x=>id(x.id) && x.status === 'Awaiting Decision');
    const threads = list(data.coordinate?.threads).filter(x=>id(x.id) && x.status === 'Open');
    const alerts = list(data.see?.alerts).filter(x=>id(x.id));
    const released = list(data.see?.deliverables).filter(x=>id(x.assessment_id) && x.status === 'Released');
    const tasks = [];
    const waiting = [];
    const item = (row,kind,title,description,action) => ({
      kind, key:row.id, assessment:row.assessment_id, title, description, action
    });
    for (const x of decisions) {
      (executive ? tasks : waiting).push(item(x,'decision',x.title,
        executive ? 'Your decision is requested.' : 'Waiting for the Protected Member’s decision.',
        executive ? 'Review decision' : 'View request'));
    }
    for (const x of alerts) tasks.push(item(x,'alert',x.title,
      [x.priority,x.status].filter(Boolean).join(' · ') || 'Review this change.', 'Review update'));
    for (const t of threads) tasks.push(item(t,'thread',t.subject,
      t.assigned_contact_summary || 'Open conversation', 'View conversation'));
    if (member && released.length && !tasks.length && !waiting.length) {
      const report = released[0];
      tasks.push(item(report,'briefing','Executive briefing','The latest released briefing is available.', 'Open briefing'));
    }
    return {tasks,waiting,released};
  }

  function prepareTables(host) {
    for (const table of host.querySelectorAll('.page-section table')) {
      const headings = [...table.querySelectorAll('thead th')];
      if (!headings.length) continue;
      table.classList.add('home-records');
      table.setAttribute('role','table');
      for (const group of table.querySelectorAll('thead,tbody')) group.setAttribute('role','rowgroup');
      for (const row of table.rows) row.setAttribute('role','row');
      for (const h of headings) h.setAttribute('role','columnheader');
      for (const row of table.querySelectorAll('tbody tr')) {
        [...row.cells].forEach((cell,i)=>{
          cell.setAttribute('role','cell');
          if (cell.colSpan>1 || !cell.textContent.trim()) return;
          const label = document.createElement('span');
          label.className = 'home-field';
          label.setAttribute('aria-hidden','true');
          label.textContent = headings[i]?.textContent || '';
          cell.prepend(label);
        });
      }
    }
  }
  function anchor(view) {
    const target = focusTarget;
    focusTarget = null;
    if (!target || target.view !== view) return;
    const node = document.getElementById(target.key);
    if (node) {
      const box = node.closest('tr,article,section,details') || node;
      if (box.tagName === 'DETAILS') box.open = true;
      box.tabIndex = -1;
      box.classList.add('home-destination');
      box.focus({preventScroll:true});
      box.scrollIntoView({block:'center',inline:'nearest'});
    } else {
      const message = document.createElement('p');
      message.setAttribute('role','status');
      message.textContent = 'This item has changed. Return home to refresh your work.';
      document.getElementById('content').prepend(message);
    }
  }

  function move(view, key) {
    const b = nav(view);
    if (!b || b.closest('[hidden]') || b.disabled) return;
    focusTarget = key ? {view,key} : null;
    setView(view);
  }
  function changed(view) {
    ticket++;
    if (focusTarget?.view !== view) focusTarget = null;
    shell(view);
    const title = document.getElementById('page-title');
    title.tabIndex = -1;
    title.focus({preventScroll:true});
    window.scrollTo(0,0);
  }
  const button = (name, route, css='home-text') =>
    `<button type="button" class="${css}" data-home-go="${route}">${esc(name)}<span aria-hidden="true"> →</span></button>`;
  const canGo = route => {
    const b = nav(route);
    return b && !b.closest('[hidden]') && !b.disabled;
  };

  // Never reuse a previous page's assessment labels. One authorized response
  // supplies both the selector and the home cards, including an empty scope.
  function applyMemberAssessments(data, preferred) {
    const rows = data.see.member_assessments;
    if (!Array.isArray(rows) || rows.some(row=>!id(row?.id) ||
        typeof row.name !== 'string' || typeof row.organization !== 'string' ||
        typeof row.status !== 'string')) throw Error();
    const allowed = new Set(rows.map(row=>row.id));
    const items = [...data.act.decision_requests, ...data.coordinate.threads,
      ...data.see.alerts, ...data.see.deliverables];
    if (allowed.size !== rows.length ||
        items.some(x=>x.assessment_id != null && !allowed.has(x.assessment_id))) throw Error();
    applyAssessmentOptions(rows, preferred);
  }

  async function renderHome(help) {
    const host = document.getElementById('content');
    const session = accessState, role = currentRole, user = currentUser, turn = ++ticket;
    const current = () => currentView === 'overview' && turn === ticket && session === accessState &&
      user === currentUser && role === currentRole;
    host.innerHTML = '<p role="status" class="home-message">Checking your work…</p>';
    const member = members.has(role);
    const preferred = member ? activeAssessmentId : null;
    try {
      if (member) clearMemberAssessment();
      const d = await api('/api/salcapa/common-operating-picture', {cache:'no-store'});
      if (!current()) return;
      const w = d.workspace;
      if (!valid(w,session) || w.role !== role || w.user !== user ||
          !Array.isArray(d.act?.decision_requests) || !Array.isArray(d.coordinate?.threads) ||
          !Array.isArray(d.see?.alerts) || !Array.isArray(d.see?.deliverables)) throw Error();
      if (member) applyMemberAssessments(d, preferred);
      workspaceState = w;
      applyWorkspaceNavigation();
      shell('overview');
      const {tasks,waiting,released} = workload(d,role);
      const picker = document.getElementById('assessment-select');
      const options = [...(picker?.options || [])].filter(o=>id(Number(o.value)));
      const names = new Map(options.map(o=>[Number(o.value),o.textContent]));
      const assessment = names.get(activeAssessmentId);
      const name = x => names.get(x.assessment) || (member ? 'My assessment' : 'Salus work');
      const actions = [];
      function open(x, css) {
        if (x.kind === 'briefing') return `<a class="${css}" href="/api/report/${x.assessment}/executive.html" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer">Open briefing <span aria-label="in a new tab">↗</span></a>`;
        const i = actions.push(x) - 1;
        return button(x.action,'item-'+i,css);
      }
      const route = member ? (canGo('level1a') && role==='Client Executive' ? 'level1a' : 'common_operating_picture') :
        (canGo('research_planning') ? 'research_planning' : 'dashboard');
      const empty = member ? 'No new requests' : 'No items need review';
      const waitingOnly = !tasks.length && waiting.length > 0;
      const next = tasks.shift() || waiting.shift();
      const sub = next ? next.description : (member ? 'You can check your assessment and see recent updates.' :
        'Use the menu to open an assessment, review reports or coordinate work.');
      const hero = `<section class="home-next" aria-labelledby="home-title">
        <div class="home-kicker">${waitingOnly ? 'Waiting for a decision' : next ? 'Next for you' : member ? 'Your status' : 'Work status'}</div>
        <h2 id="home-title">${esc(next ? next.title : empty)}</h2>
        <p>${esc(sub)}</p>
        ${next ? open(next,'home-primary') : button(({level1a:'Open Level 1A',common_operating_picture:'View updates',research_planning:'Open research and planning',dashboard:'Open Command Center'})[route],route,'home-primary')}
        </section>`;
      const row = x => `<li><div><strong>${esc(x.title)}</strong><small>${esc(name(x))} · ${esc(x.description)}</small></div>${open(x,'home-text')}</li>`;
      const group = (label,items) => items.length ? `<section class="home-panel"><h2>${label}</h2><ul>${items.slice(0,3).map(row).join('')}</ul>
        ${items.length>3 ? `<details><summary>Show ${items.length-3} more</summary><ul>${items.slice(3).map(row).join('')}</ul></details>` : ''}</section>` : '';
      const context = next ? names.get(next.assessment) : assessment;
      const status = options.find(o=>Number(o.value)===activeAssessmentId)?.dataset.status;
      const briefings = [...new Set(released.map(x=>x.assessment_id))].filter(n=>next?.kind!=='briefing'||n!==next.assessment);
      const memberPanel = () => `<section class="home-panel"><h2>Assessment status</h2>
        ${assessment ? `<p><strong>${esc(assessment)}</strong></p>${status?`<p>${esc(status)}</p>`:''}` :
          `<p>${picker?'No assessment is linked to this account yet.':'Assessment details are unavailable.'}</p>`}
        ${canGo('level1a') && role==='Client Executive' && (next || route!=='level1a') ? button('Open Level 1A','level1a') : ''}
        </section>${briefings.length ? `<section class="home-panel"><h2>Released briefings</h2><ul>${briefings.map(n=>
          `<li><a class="home-text" href="/api/report/${n}/executive.html" target="_blank" rel="noopener noreferrer">${esc(names.get(n)||'Assessment '+n)} ↗</a></li>`).join('')}</ul></section>` :
          next?.kind==='briefing' ? '' : '<section class="home-panel"><h2>Briefings</h2><p>No executive briefings have been released here.</p></section>'}`;
      const homeTitle = member ? 'My assessment' : 'My work';
      host.innerHTML = `<div class="role-home">
        <div class="home-heading"><div><span class="home-kicker">${member?'Protected Member':'Salus personnel'}</span> <span class="home-user">· ${esc(user)}</span>
          <h1 tabindex="-1">${homeTitle}</h1></div>${button('Refresh','overview','home-refresh')}</div>
        <div class="home-layout"><div class="home-stack">
          ${hero}
          ${group('Also ready',tasks)}
          ${group('Waiting',waiting)}
        </div><aside class="home-stack" aria-label="Quick access">
          ${member ? memberPanel() : '<div id="staff-links" hidden></div>'}
        </aside></div>
        <details class="home-help"><summary>How this works</summary>${help}</details></div>`;
      if(document.activeElement===document.body)host.querySelector('.home-heading h1').focus({preventScroll:true});
      const box = host.querySelector('.home-next');
      if(context) {
        const line=document.createElement('div');
        line.className='home-context';
        line.textContent=context;
        box.querySelector('h2').before(line);
      }
      host.querySelector('.role-home').addEventListener('click',event=>{
        const b=event.target.closest('button[data-home-go]');
        if(!b||!current())return;
        const route=b.dataset.homeGo;
        if(route.startsWith('item-')){
          const x=actions[Number(route.slice(5))];
          if(!x)return;
          move(x.kind==='alert'?'common_operating_picture':'dashboard','home-'+x.kind+'-'+x.key);
        } else move(route);
      });
      if(member || !['oidc','session'].includes(systemMode.auth_mode))return;
      const staffLinks=host.querySelector('#staff-links');
      let rows=[];
      try {rows=await api('/api/salcapa/shared-web-links');}
      catch(error){if([401,403].includes(error?.status))return;}
      if(!current() || w!==workspaceState || !staffLinks.isConnected || !valid(w,session))return;
      const sites=shortcuts(w.workspace_links,rows);
      staffLinks.innerHTML=`<section class="home-panel"><div class="home-link-head"><h2>Workspaces</h2>
        ${button('All web links','shared_web_links')}</div><div class="home-sites">${sites.map(x=>
        `<a target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer" href="${esc(x.href)}">
        <strong>${esc(x.label)}</strong><span aria-label="Opens in a new tab">↗</span><small>${esc(x.host)}</small></a>`).join('')}</div></section>`;
      staffLinks.hidden=false;
    } catch(error) {
      if (!current()) return;
      if (member) clearMemberAssessment();
      if(error?.status===401){accessState=null;workspaceState=null;showLogin('Please sign in again.');return;}
      host.innerHTML='<div role="alert" class="home-message">Your work could not be loaded. <button type="button" class="home-text">Try again</button></div>';
      host.querySelector('button').onclick=()=>setView('overview');
    }
  }
  return {renderHome,changed,shell,reset,anchor,prepareTables,workload,shortcuts,valid};
})();
