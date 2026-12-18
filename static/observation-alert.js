// This is an in-app notice only. The collector and the review endpoint own all writes.
window.SalusObservationAlert = (() => {
  'use strict';
  const staff=new Set(['System Administrator','Assessment Director','Lead Assessor',
    'SME Assessor','Program Owner','Auditor']);
  const host=document.getElementById('observation-alert');
  let session=null, timer, controller, rendered='', generation=0;
  function eligible(){
    return host && session && session===accessState && session.authenticated===true &&
      ['oidc','session'].includes(session.auth_mode) && session.auth_mode===systemMode.auth_mode &&
      staff.has(currentRole) && currentRole===session.role && currentUser===session.user &&
      workspaceState?.experience==='Salus Personnel' && workspaceState.user===currentUser &&
      workspaceState.role===currentRole;
  }
  function clear(){
    ++generation;
    clearTimeout(timer);
    controller?.abort();
    controller=null;
    rendered='';
    host?.replaceChildren();
  }
  function stop(){session=null;clear()}
  function loseAccess(){
    // A role or reviewer assignment can change while the list or a dialog is open.
    if(currentView!=='salintel')return;
    const items=document.querySelectorAll('#content [data-review-observation][aria-label*="OBS-WX-"]');
    if(items.length){
      dismissObservationReview();
      for(const item of items)item.closest('tr')?.remove();
      for(const id of ['pending-wix-title','wix-follow-up-title'])
        document.getElementById(id)?.closest('section')?.remove();
    }
  }
  function display(key,title,note,label,action){
    if(key===rendered)return;
    rendered=key;
    const panel=document.createElement('section'), text=document.createElement('div');
    panel.className='card staff-observation-notice';
    const summary=document.createElement('strong'), sub=document.createElement('div');
    summary.textContent=title;
    sub.textContent=note;
    sub.className='subtle';
    text.append(summary,sub);
    panel.append(text);
    if(action){
      const button=document.createElement('button');
      button.className='btn';
      button.type='button';
      button.textContent=label;
      if(label==='Open SalOPS™ COP')button.dataset.destination='cop';
      button.onclick=()=>{if(eligible() && button.isConnected && !document.hidden)action()};
      panel.append(button);
    }
    host.replaceChildren(panel);
  }
  async function openQueue(){
    const account=session;
    // Open the existing list. Report details still need their own authorized request.
    try{
      await setView('salintel');
      if(account!==session || !eligible() || currentView!=='salintel')return;
      const heading=document.getElementById('pending-wix-title');
      if(heading){heading.tabIndex=-1;heading.focus();heading.scrollIntoView({block:'center'})}
      refresh();
    }catch{
      if(account===session && eligible())unavailable();
    }
  }
  function unavailable(){
    display('offline','Observation alerts unavailable','Checking again in one minute.','Check now',refresh);
  }
  async function refresh(){
    if(!eligible()){stop();return}
    if(document.hidden){clear();return}
    clearTimeout(timer);
    controller?.abort();
    const check=++generation, request=new AbortController();
    controller=request;
    const limit=setTimeout(()=>request.abort(),10000);
    try{
      const response=await fetch('/api/salcapa/observation-alert',{
        credentials:'same-origin',cache:'no-store',redirect:'error',signal:request.signal
      });
      if(check!==generation)return;
      if([401,403].includes(response.status)){loseAccess();stop();return}
      if(!response.ok)throw Error();
      const data=await response.json();
      if(check!==generation || document.hidden)return;
      if(!eligible()){stop();return}
      if(data?.pending===false){rendered='';host.replaceChildren();return}
      if(data?.pending!==true || typeof data.review!=='boolean' ||
          typeof data.revision!=='string' || !/^[a-f0-9]{24}$/.test(data.revision))throw Error();
      const review=data.review && workspaceState.can_coordinate===true &&
        currentRole!=='Auditor' && ['Restricted','Sensitive','Highly Sensitive'].includes(session.clearance);
      if(!review)loseAccess();
      display(data.revision+String(review),'Observation report received',
        'Unverified · Awaiting restricted review',review?'Open review queue':'Open SalOPS™ COP',
        review?openQueue:()=>setView('common_operating_picture'));
    }catch{
      if(check===generation && eligible() && !document.hidden)unavailable();
    }finally{
      clearTimeout(limit);
      if(check===generation && eligible() && !document.hidden){
        controller=null;
        timer=setTimeout(refresh,60000);
      }
    }
  }
  function start(){stop();session=accessState;refresh()}
  document.addEventListener('visibilitychange',()=>{if(document.hidden)clear();else if(session)refresh()});
  window.addEventListener('pagehide',clear);
  window.addEventListener('pageshow',e=>{if(e.persisted && session)refresh()});
  return {start,stop,refresh};
})();
