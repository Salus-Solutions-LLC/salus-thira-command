window.SalusFeeds = (() => {
  'use strict';
  const allowed = () => window.SalusDiscovery?.allowed() === true;
  const endpoint = '/api/admin/public-feeds';
  let epoch = 0;
  function clear() {
    epoch++;
    document.querySelector('#content > .feeds')?.remove();
  }
  function navigation() {
    const button = document.querySelector('#nav [data-view="public_feeds"]');
    if (button) {
      button.hidden = !allowed();
      button.style.display = button.hidden ? 'none' : '';
    }
    if (!allowed()) clear();
  }
  const stamp = seconds => {
    if (!seconds) return 'No record';
    const iso = new Date(seconds * 1000).toISOString();
    return iso.slice(0,10).split('-').reverse().join('-') + ' ' + iso.slice(11,16) + ' UTC';
  };
  const publisherDate = value => {
    if (!value) return 'Not supplied';
    if (/^\d{4}-\d{2}-\d{2}$/.test(value)) return value.split('-').reverse().join('-');
    const date = Date.parse(value);
    return Number.isFinite(date) ? stamp(date / 1000) : 'Check original source';
  };
  async function open() {
    clear();
    if (!allowed()) return;
    const session = accessState, token = epoch;
    const active = () => token === epoch && session === accessState && allowed() && currentView === 'public_feeds';
    const box = document.createElement('section');
    box.className = 'feeds';
    document.querySelector('#content').replaceChildren(box);
    box.innerHTML = `
      <div class="feed-top"><div><div class="feed-label">Salus Intelligence &amp; Research Library</div>
      <h2>Public connections</h2></div><button data-action="reload">Refresh status</button></div>
      <p>For analyst review only. Retrieval does not confirm current conditions or publish an alert to the COP.</p>
      <div class="feed-summary"></div><p class="feed-clock"></p>
      <div class="feed-tools"><label>Find a source <input type="search" placeholder="Source or discipline"></label>
      <label>Show <select><option>All sources</option><option>Needs attention</option><option>Retrieved</option><option>Paused</option><option>Disabled</option></select></label></div>
      <p role="status"></p><div class="feed-grid"></div>
      <p>Powered by TfL Open Data. Contains public sector information licensed under the Open Government Licence v3.0.</p>`;
    const get = s => box.querySelector(s);
    let data, busy = false;
    function draw() {
      if (!active() || !data) return;
      const q = get('input').value.toLowerCase().trim(), filter = get('select').value;
      const attention = r => ['Failed','Interrupted','Overdue','Never checked'].includes(r.status);
      const stats = [[new Set(data.rows.map(r=>r.discipline)).size,'Disciplines'],
        [data.rows.length,'Sources'],[data.rows.filter(r=>r.status==='Retrieved').length,'Retrieved'],
        [data.rows.filter(attention).length,'For review']];
      get('.feed-summary').innerHTML = stats.map(([n,t])=>`<div><b>${n}</b> ${t}</div>`).join('');
      get('.feed-clock').textContent = 'Snapshot ' + stamp(data.as_of) + ' · ' +
        (data.worker_permitted ? 'Worker permitted. Verify execution in run history.' : 'Scheduled checks disabled');
      const rows = data.rows.filter(r => (r.discipline+' '+r.name+' '+r.scope).toLowerCase().includes(q) &&
        (filter==='All sources' || (filter==='Needs attention' ? attention(r) : filter===r.status)));
      get('.feed-grid').innerHTML = rows.map(r => {
        const button = (cmd, label) => `<button data-action="${cmd}" data-key="${esc(r.key)}">${label}</button>`;
        const samples = r.samples.map(s=>`<li>${esc(s.title)}<br><small>${esc(s.detail)} ${esc(publisherDate(s.published))}</small></li>`).join('');
        const history = r.history.map(h=>`<li>${stamp(h.when)} · ${esc(h.error || h.count+(h.count===1?' record':' records'))}</li>`).join('');
        return `<article>
          <div class="feed-label">${esc(r.discipline)}</div>
          <h3>${esc(r.name)}</h3>
          <strong class="${attention(r)?'attention':''}">${esc(r.status)}</strong>
          <p>${esc(r.scope)}</p>
          <dl><dt>Last attempt</dt><dd>${stamp(r.attempt)}</dd>
          <dt>Last success</dt><dd>${stamp(r.success)}</dd>
          <dt>First item date</dt><dd>${esc(publisherDate(r.samples[0]?.published))}</dd>
          <dt>Interval</dt><dd>${r.minutes} min</dd></dl>
          ${r.error?`<p class="attention">${esc(r.error)}. Prior results may be outdated.</p>`:''}
          ${r.success?`<details><summary>Last snapshot · ${r.count} record${r.count===1?"":"s"}</summary><p>Unvetted · up to 20 examples. Dates without a time use the publisher’s calendar.</p><ul>${samples}</ul></details>`:''}
          ${history?`<details><summary>Recent checks</summary><ul>${history}</ul></details>`:''}
          <div class="feed-tools"><a target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer" href="${esc(r.url)}">Publisher feed ↗</a>
          ${r.due?button('check','Check now'):''}
          ${r.allowed?button(r.paused?'resume':'pause',r.paused?'Resume':'Pause'):''}</div></article>`;
      }).join('') || '<p>No sources match these filters.</p>';
    }
    async function request(action='reload', key) {
      if (busy || !active()) return;
      busy = true;
      const status = get('[role=status]');
      status.textContent = action==='check' ? 'Checking the publisher. Some feeds require a one-minute wait.' : 'Loading status…';
      box.querySelectorAll('button,input,select').forEach(el=>el.disabled=true);
      try {
        const row = data?.rows.find(r=>r.key===key);
        data = action==='reload' ? await api(endpoint) :
          await api(endpoint+'/'+key,{method:'POST',body:JSON.stringify({action,revision:row.revision})});
        if (!active()) return;
        draw();
        status.textContent = key ? data.rows.find(r=>r.key===key).name+' · '+data.rows.find(r=>r.key===key).status : '';
      } catch(e) {
        if (!active()) return;
        data = null;
        for(const area of ['.feed-summary','.feed-clock','.feed-grid']) get(area).replaceChildren();
        status.textContent = e.status===409 ? 'Status changed. Refresh before retrying.' : 'Status unavailable. Refresh or verify your access.';
      } finally {
        busy=false;
        if(active()) box.querySelectorAll('button,input,select').forEach(el=>el.disabled=false);
      }
    }
    get('input').oninput = get('select').onchange = draw;
    box.onclick = e => {
      const b=e.target.closest('button[data-action]');
      if(b) request(b.dataset.action,b.dataset.key);
    };
    await request();
  }
  return {allowed,navigation,open,clear};
})();
