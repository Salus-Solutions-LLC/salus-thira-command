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
    if(document.querySelector('#observation-review[data-wix-observation="true"]'))
      dismissObservationReview();
    for(const item of items)item.closest('tr')?.remove();
    for(const id of ['pending-wix-title','wix-follow-up-title'])
      document.getElementById(id)?.closest('section')?.remove();
  }
  function display(key,title,note,label,action,urgent=false,destination=null){
    if(key===rendered)return;
    rendered=key;
    host.setAttribute('aria-live',urgent?'assertive':'polite');
    const panel=document.createElement('section'), text=document.createElement('div');
    panel.className='card staff-observation-notice';
    if(urgent)panel.dataset.urgent='true';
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
      if(destination)button.dataset.destination=destination;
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
    loseAccess();
    display('offline','Observation alerts unavailable','Checking again in one minute.','Check now',refresh);
  }
  let retryAfter=0;
  async function refresh(state){
    if(!eligible()){loseAccess();stop();return}
    if(document.hidden){clear();return}
    clearTimeout(timer);
    controller?.abort();
    const check=++generation, request=new AbortController();
    controller=request;
    const follow=typeof state==='string' && /^[a-f0-9]{64}$/.test(state);
    let next='';
    const limit=setTimeout(()=>request.abort(),follow?32000:10000);
    try{
      const headers=currentView==='salintel'?{'X-Salus-Review-Check':'1'}:{};
      if(follow)headers['X-Salus-State']=state;
      const response=await fetch(follow?'/api/salcapa/observation-wait':'/api/salcapa/observation-alert',{
        headers,
        credentials:'same-origin',cache:'no-store',redirect:'error',signal:request.signal
      });
      if(check!==generation)return;
      if([401,403].includes(response.status)){loseAccess();stop();return}
      if(!response.ok)throw Error();
      const data=await response.json();
      if(check!==generation || document.hidden)return;
      if(!eligible()){loseAccess();stop();return}
      const review=data?.review===true && workspaceState.can_coordinate===true &&
        currentRole!=='Auditor' && ['Restricted','Sensitive','Highly Sensitive'].includes(session.clearance);
      if(!review)loseAccess();
      else for(const item of document.querySelectorAll('#content [data-wix-paused]')){
        item.style.removeProperty('display');
        item.removeAttribute('data-wix-paused');
      }
      const signal=response.headers?.get?.('X-Salus-State');
      if(signal && /^[a-f0-9]{64}$/.test(signal) && Date.now()>=retryAfter)next=signal;
      if(data?.pending===false){rendered='';host.replaceChildren();return}
      if(data?.pending!==true || typeof data.review!=='boolean' ||
          typeof data.revision!=='string' || !/^[a-f0-9]{24}$/.test(data.revision))throw Error();
      const urgent=data.urgent===true;
      display(data.revision+String(review)+String(urgent),
        urgent?'Urgent observation report received':'Observation report received',
        'Unverified · Awaiting restricted review',review?'Open review queue':'Open Common Operating Picture (COP)',
        review?openQueue:()=>setView('common_operating_picture'),urgent,review?null:'cop');
    }catch{
      next='';
      if(check===generation && eligible() && !document.hidden){
        unavailable();
        if(follow){retryAfter=Date.now()+60000;next='recover'}
      }
    }finally{
      clearTimeout(limit);
      if(check===generation && eligible() && !document.hidden){
        controller=null;
        timer=next?setTimeout(()=>refresh(next),250):setTimeout(refresh,60000);
      }
    }
  }
  function start(){stop();session=accessState;refresh()}
  document.addEventListener('visibilitychange',()=>{
    if(!document.hidden){if(session)refresh();return}
    clear();
    // Keep unfinished work out of view until the returning tab has confirmed access.
    if(currentView!=='salintel')return;
    for(const node of document.querySelectorAll(
      '#observation-review[data-wix-observation="true"],#pending-wix-title,#wix-follow-up-title,'+
      '#content [data-review-observation][aria-label*="OBS-WX-"]')){
      const item=node.closest('dialog,tr,section');
      if(!item || item.style.display)continue;
      item.setAttribute('data-wix-paused','');
      item.style.display='none';
    }
  });
  window.addEventListener('pagehide',clear);
  window.addEventListener('pageshow',e=>{if(e.persisted && session)refresh()});
  return {start,stop,refresh};
})();
