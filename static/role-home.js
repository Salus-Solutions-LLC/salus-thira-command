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

  // Numbered destinations guide navigation. They never certify a completed step.
  function navigation(role, levelAvailable) {
    if (members.has(role)) return {
      audience: 'Protected Member',
      steps: [
        ['overview','My assessment','Start here · Check status'],
        ...(levelAvailable ? [['level1a','Level 1A Assessment','Review your intake']] : []),
        ['dashboard','Messages and decisions',role === 'Client Executive' ? 'Review requests' : 'Coordinate with Salus'],
        ['common_operating_picture','Updates and results','Finish here · See released work']
      ],
      shortcuts: [['salintel','Observations'],['salops','Support requests']],
      groups: [
        ['Assessment details',['salthira','mission_map','reports','prove']],
        ['Operations and plans',['salops_preparedness','analytical_actions']]
      ]
    };
    if (!staff.has(role)) return null;
    return {
      audience: 'Salus personnel', home: ['overview','My work'],
      steps: [
        ['salintel','See · SalINTEL™','Intelligence Overview'],
        ['salthira','Decide · SalTHIRA™','Risk Assessments'],
        ['dashboard','Coordinate','Command Center'],
        ['salops','Act · SalOPS™','Operations & Requests'],
        ['prove','Prove','Assurance & Results']
      ],
      shortcuts: [['common_operating_picture','Common Operating Picture (COP)'],['reports','Reports'],
                  ['level1a_staff','Level 1A report work'],['research_planning','Research & Planning'],
                  ['shared_web_links','Web Links']],
      groups: [
        ['Research and evidence',['material_review','salintel_domains',
          'personnel_assessments','facility_assessments','mission_map']],
        ['Operations and plans',['salops_preparedness','salops_plan_assembly','analytical_actions']],
        ['Administration',['security','discovery',...(role==='System Administrator'?['programs','public_feeds','quality']:[]),'knowledge_status','demo_environments']]
      ]
    };
  }

  function buildNavigation(root, role, levelAvailable) {
    const plan = navigation(role, levelAvailable);
    const controls = new Map([...root.querySelectorAll('button[data-view]')].map(b=>[b.dataset.view,b]));
    const help = root.querySelector('.guidance-nav-help');
    const make = (tag, cls, text) => {
      const el = document.createElement(tag);
      if (cls) el.className = cls;
      if (text) el.textContent = text;
      return el;
    };
    // Reuse the bound controls, including those inserted by the runtime. Restore
    // original labels on role changes and retain the staff gate on Web Links.
    const take = (view, label) => {
      const b = controls.get(view);
      if (!b) return null;
      controls.delete(view);
      if (view === 'shared_web_links') b.dataset.salusOnly = 'true';
      if (!b.dataset.originalLabel) b.dataset.originalLabel = b.textContent;
      b.textContent = label || b.dataset.originalLabel;
      b.dataset.navLabel = b.textContent;
      b.removeAttribute('title');
      b.removeAttribute('aria-label');
      return b;
    };
    const identity = make('div','nav-audience');
    identity.append(make('strong','',plan.audience),make('span','',role === 'Auditor' ? 'Auditor · Read only' : role));
    const primary = make('ol','nav-primary');
    const heading = members.has(role) ? 'Assessment steps' : 'Salus workflow';
    primary.setAttribute('aria-label',heading);
    for (const [view, label, hint] of plan.steps) {
      const b = take(view, label);
      if (!b) continue;
      const item = make('li');
      const number = make('span','nav-number',String(primary.children.length + 1));
      number.setAttribute('aria-hidden','true');
      const copy = make('span','nav-copy',label);
      copy.append(make('span','nav-hint',hint));
      b.replaceChildren(number, copy);
      // Let the visible step and its hint provide the accessible name.
      item.append(b);
      primary.append(item);
    }
    const quick = make('div','nav-shortcuts');
    quick.append(make('div','nav-divider',members.has(role) ? 'Member tools' : 'Staff shortcuts'));
    for (const [view, label] of plan.shortcuts) {
      const b = take(view, label);
      if (b) quick.append(b);
    }
    const tools = make('div','nav-tools');
    for (const [name, views] of plan.groups) {
      const section = make('details','nav-work-areas');
      const links = make('div','nav-work-area-list');
      for (const view of views) {
        const b = take(view);
        if (b) links.append(b);
      }
      section.append(make('summary','',name),links);
      tools.append(section);
    }
    // An unknown or out-of-scope control cannot become a visible shortcut.
    const home = plan.home ? take(...plan.home) : null;
    const parked = make('div','nav-inactive');
    parked.hidden = true;
    parked.append(...controls.values());
    root.setAttribute('aria-label',plan.audience + ' navigation');
    root.replaceChildren(identity,...(home ? [home] : []),make('div','nav-divider',heading),primary,quick,tools,parked);
    if (help) root.append(help);
  }

  function shell(view) {
    const body = document.body;
    body.dataset.page = view;
    const w = workspaceState;
    if (!valid(w, accessState) || currentRole !== w.role || currentUser !== w.user) {
      body.dataset.shell = 'signedout';
      return;
    }
    const member = members.has(w.role);
    body.dataset.shell = member ? 'member' : 'staff';
    const level = nav('level1a_staff');
    if (level) level.hidden = member || !reports.has(w.role);
    const entry = nav('level1a');
    const enabled = member && entry?.hidden === false && entry.style.display !== 'none';
    const root = document.getElementById('nav');
    if (!root) return;
    if (body.dataset.navRole !== w.role || body.dataset.navIntake !== String(enabled)) {
      buildNavigation(root,w.role,enabled);
      body.dataset.navRole = w.role;
      body.dataset.navIntake = String(enabled);
    }
    for (const b of document.querySelectorAll('#nav button[data-view]')) {
      const selected = b.dataset.view === view && !b.closest('[hidden]');
      b.classList.toggle('active',selected);
      if (selected) b.setAttribute('aria-current','page');
      else b.removeAttribute('aria-current');
    }
    for (const section of document.querySelectorAll('#nav .nav-work-areas')) {
      if (view === 'overview') section.open = false;
      else if (section.querySelector('[aria-current="page"]')) section.open = true;
    }
    if (view === 'overview' || (member && ['dashboard','common_operating_picture','salintel','salops'].includes(view))) {
      const b = nav(view);
      if (b) document.getElementById('page-title').textContent = b.dataset?.navLabel || b.textContent;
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

  // Only open a private list on request. The server checks the current assignment
  // before and after looking up destinations. No assessment data goes to the chats.
  const chatAreas = [
    ['ADVON','ADVON'], ['WHITE_PAPERS','White Papers'],
    ['CRISIS_COMMUNICATIONS','Crisis Communications Planning'],
    ['OSINT','Intelligence & Research'], ['LIBRARY','Knowledge Library'],
    ['ROLLOUT','Level 1A Roll-out']
  ];
  function projectChatLinks(chats) {
    if (!chats || typeof chats !== 'object' || Array.isArray(chats) ||
        Object.keys(chats).length !== chatAreas.length) return [];
    const route = /^https:\/\/chatgpt\.com\/g\/(g-p-[0-9a-f]{32})\/c\/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;
    let project;
    const links = [];
    for (const [key,label] of chatAreas) {
      const url = chats[key];
      const match = typeof url === 'string' && route.exec(url);
      if (!match || match[0] !== url || (project && project !== match[1]) ||
          links.some(item => item.url === url)) return [];
      project = match[1];
      links.push({url,label,web:true});
    }
    return links;
  }
  function workChatLinks(result, session) {
    if (!result || !id(session?.tenant_id) || !id(session?.user_id) ||
        result.tenant_id !== session.tenant_id || result.user_id !== session.user_id) return [];
    if (session.role === 'Program Owner') return projectChatLinks(result.chats);
    const links = [];
    for (const [key,label] of chatAreas) {
      const web = key === 'ADVON';
      const prefix = web ? 'https://chatgpt.com/c/' : 'codex://threads/';
      const url = result.chats?.[key];
      if (typeof url !== 'string' || !url.startsWith(prefix) || url.length !== prefix.length + 36 ||
          !/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(url.slice(prefix.length))) continue;
      links.push({url,label,web});
    }
    return links.filter(x=>links.filter(y=>y.url===x.url).length===1);
  }
  function mountWorkChats(host, w, session, current) {
    if (w.work_chats_available !== true || systemMode.auth_mode !== 'oidc' ||
        !['Assessment Director','System Administrator','Program Owner'].includes(session.role) ||
        !id(session.tenant_id) || !id(session.user_id)) return;
    const panel = document.createElement('details');
    panel.className = 'home-panel home-chats';
    panel.innerHTML = '<summary>Work chats</summary><div role="status"></div><div class="home-chat-list"></div>';
    const status = panel.querySelector('[role="status"]');
    const list = panel.querySelector('.home-chat-list');
    let generation = 0;
    const ready = () => current() && w===workspaceState && valid(w,session) && panel.open && panel.isConnected;
    const clear = () => {
      generation++;
      list.replaceChildren();
      status.textContent = '';
    };
    panel.addEventListener('toggle', async () => {
      clear();
      if (!ready()) return;
      const request = generation;
      status.textContent = 'Checking your access…';
      try {
        const data = await api('/api/staff/internal-work', {
          method:'POST', body:'{}', cache:'no-store', redirect:'error',
          headers:{'Content-Type':'application/json', 'X-Salus-Work-Chats':'1'}
        });
        if (!ready() || request!==generation) return;
        const links = workChatLinks(data,session);
        if (session.role === 'Program Owner') {
          status.textContent = links.length ? 'Open a shared chat with your Salus ChatGPT account.' :
            'Shared chats are unavailable. Check your invitation or contact your Salus administrator.';
        } else {
          status.textContent = links.length ? 'Only your shortcuts appear here. Use your own sign-in.' :
            'No private chats are linked to this account.';
        }
        for (const {url,label,web} of links) {
          const link = document.createElement('a');
          link.href = url;
          link.rel = 'noopener noreferrer';
          link.referrerPolicy = 'no-referrer';
          if (web) link.target = '_blank';
          const name = document.createElement('strong'), app = document.createElement('span');
          name.textContent = label;
          app.textContent = web ? 'ChatGPT ↗' : 'Codex ↗';
          link.append(name,app);
          link.addEventListener('click', event=>{
            if (!ready() || request!==generation) event.preventDefault();
          });
          list.append(link);
        }
      } catch (error) {
        if (!ready() || request!==generation) return;
        if (error?.status===401) {
          accessState=null;workspaceState=null;showLogin('Please sign in again.');return;
        }
        status.textContent = error?.status===403 ? 'Work chats are unavailable for this sign-in.' :
          'Could not load work chats. Close and reopen this section to try again.';
      }
    });
    host.prepend(panel);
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
      const unassigned = member && !assessment && !tasks.length && !waiting.length && !released.length;
      const empty = unassigned ? 'No assessment assigned' : member ? 'No new requests' : 'No items need review';
      const waitingOnly = !tasks.length && waiting.length > 0;
      const next = tasks.shift() || waiting.shift();
      const sub = unassigned ? 'When Salus links your assessment, its status and next steps will appear here.' : next ? next.description : (member ? 'Check your assessment status and review any released work.' :
        'Use the menu to open an assessment, review reports or coordinate work.');
      const hero = `<section class="home-next" aria-labelledby="home-title">
        <div class="home-kicker">${waitingOnly ? 'Waiting for a decision' : next ? 'Next for you' : member ? 'Your status' : 'Work status'}</div>
        <h2 id="home-title">${esc(next ? next.title : empty)}</h2>
        <p>${esc(sub)}</p>
        ${unassigned && route !== 'level1a' ? '' : next ? open(next,'home-primary') : button(({level1a:'Open Level 1A',common_operating_picture:'Updates and results',research_planning:'Open research and planning',dashboard:'Open Command Center'})[route],route,'home-primary')}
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
      mountWorkChats(staffLinks,w,session,current);
      staffLinks.hidden=false;
    } catch(error) {
      if (!current()) return;
      if (member) clearMemberAssessment();
      if(error?.status===401){accessState=null;workspaceState=null;showLogin('Please sign in again.');return;}
      host.innerHTML='<div role="alert" class="home-message">Your work could not be loaded. <button type="button" class="home-text">Try again</button></div>';
      host.querySelector('button').onclick=()=>setView('overview');
    }
  }
  return {navigation,renderHome,changed,shell,reset,anchor,prepareTables,workload,shortcuts,valid,workChatLinks};
})();
