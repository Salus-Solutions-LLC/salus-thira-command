window.SalusDiscovery = (function(){
  "use strict";
  let generation=0;
  const labels={public:"Wix reference",suggestion:"Suggestion",draft:"Draft",review:"In review",ready:"Ready for Wix",archived:"Archived draft"};
  const kinds=["Video","Photo","Document","Map","Audio","Article","Other"];
  function allowed(){return !isProtectedMember()&&currentRole==="System Administrator"&&accessState?.role===currentRole&&accessState?.auth_mode==="oidc"&&accessState?.clearance==="Highly Sensitive"}
  function navigation(){
    const item=document.querySelector('#nav [data-view="discovery"]');
    if(!allowed()&&currentView==="discovery"){generation++;document.getElementById('content')?.replaceChildren()}
    if(!item)return;
    item.hidden=!allowed();
    item.style.display=item.hidden?"none":"";
  }
  async function open(){
    const root=document.getElementById('content'),token=++generation,session=accessState;
    const active=()=>generation===token&&currentView==="discovery"&&session===accessState&&allowed();
    root.replaceChildren();
    if(!active()){root.textContent="Discovery Library management is restricted.";return}
    const endpoint="/api/admin/discovery";
    const fmt=iso=>iso?new Intl.DateTimeFormat("en-GB",{day:"2-digit",month:"short",year:"numeric",hour:"2-digit",minute:"2-digit",hourCycle:"h23",timeZone:"UTC"}).format(new Date(iso))+" UTC":"";
    const link=(href,title)=>`<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(title)} <span aria-hidden="true">↗</span></a>`;
    const button=(a,title,primary=false)=>`<button type="button" data-dl="${esc(a)}" class="${primary?"dlPrimary":""}">${a==="new"||a==="add"?'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M12 5v14" fill="none" stroke="currentColor" stroke-width="2"/></svg>':""}${esc(title)}</button>`;
    const mark=s=>`<span class="dlTag dl-${s}">${labels[s]}</span>`;
    let rows=[],row,mode="read",history=[],filter="",query="",busy=false,dirty=false,newIdea=false;
    const get=id=>root.querySelector("#dl-"+id);
    const note=(msg,warn=false)=>{if(!active())return;const n=get("msg");if(n){n.textContent=msg;n.classList.toggle("dlWarning",warn);if(warn)n.scrollIntoView({block:"nearest"})}};
    function error(e){
      if(!active())return;
      if([401,403].includes(e.status)){generation++;root.replaceChildren();root.textContent="Access ended. Sign in again to continue.";return}
      let msg="Unable to confirm the change. Reload before trying again.";
      try{const d=JSON.parse(e.message).detail;if(typeof d==="string")msg=d;else if(e.status===422)msg="Check the required fields and public HTTPS links."}catch{}
      if(get("msg")){note(msg,true);return}
      root.textContent=msg;
    }
    function cards(){
      const visible=rows.filter(r=>(!filter||r.status===filter)&&[r.content.title,r.content.category,r.content.summary,...r.content.resources.map(m=>m.label)].join(' ').toLowerCase().includes(query.toLowerCase()));
      return visible.map(r=>`<button data-dl="pick:${r.key}" type="button" aria-pressed="${r.key===row?.key}"><strong>${esc(r.content.title)}</strong><small>${esc(r.content.category)}${r.status==="public"?"":" · "+labels[r.status]}</small></button>`).join("")||'<p>No matching topics. Change the filter or search.</p>';
    }
    const resources=items=>items.map(m=>`<li><small>${esc(m.kind)}</small><div>${link(m.url,m.label)}${m.description?`<p>${esc(m.description)}</p>`:""}</div></li>`).join("")||'<li>No resources yet.</li>';
    function read(r,preview=false){
      const t=r.content;
      const act=r.status==="archived"?button("draft","Reopen draft",true):button("edit",r.status==="public"?"Create revision":r.status==="suggestion"?"Develop suggestion":"Edit draft",true);
      return `<div class="dlOverview"><div class="dlTopicLine"><small>${esc(t.category)} ·</small>${mark(r.status)}<small>${r.revision?" · Version "+r.revision+" · "+fmt(r.recorded_at):""}</small></div>
        <h2 tabindex="-1" id="dl-title">${esc(t.title)}</h2><p class="dlIntro">${esc(t.summary||"Summary needed")}</p>
        <p class="dlQuestion"><strong>Discussion</strong> · ${esc(t.question||"Question needed")}</p>
        ${preview?"":`<div class="dlActions">${act}
          ${r.status==="draft"?button("review","Submit for review"):""}
          ${r.status==="review"?button("ready","Mark ready for Wix")+button("draft","Return to draft"):""}
          ${r.status==="ready"?button("draft","Return to draft"):""}
          ${r.revision?button("history","Version history"):""}
          ${r.revision&&r.status!=="archived"?button("archived","Archive draft"):""}</div>
          ${r.revision?`<p class="dlFine">Checks complete · ${["rights","accessible","privacy"].filter(k=>t[k]).length} of 3${r.status==="ready"?" · Awaiting separate publication approval.":""}</p>`:""}
          ${r.live?`<div class="dlLinks">${link(r.live,"View public topic")} ${link(r.board,"Open private board")}</div>`:"<p class='dlFine'>No Wix page or private board has been created.</p>"}`}
        </div><div class="dlSubhead"><h3>Media and resources <span>${t.resources.length}</span></h3></div><ul class="dlResources">${resources(t.resources)}</ul>`;
    }
    const field=(name,title,value,max,required=false,area=false)=>`<label>${title}${area?`<textarea name="${name}" maxlength="${max}" rows="3" ${required?"required":""}>${esc(value)}</textarea>`:`<input name="${name}" value="${esc(value)}" maxlength="${max}" ${required?"required":""}>`}</label>`;
    function media(m){
      return `<fieldset><legend>Resource</legend><div class="dlPair"><label>Format<select name="kind">${kinds.map(k=>`<option ${k===m.kind?"selected":""}>${k}</option>`).join("")}</select></label>
        ${field("label","Resource title",m.label,135,true)}</div><label>Public HTTPS address<input name="url" type="url" required pattern="https://.+" value="${esc(m.url)}" maxlength="1200"></label>
        ${field("description","Description, alt text or transcript link",m.description,320)}
        <div class="dlLine">${button("up","Move up")}${button("down","Move down")}${button("remove","Remove resource")}</div></fieldset>`;
    }
    function editor(){
      const t=row?.content||{title:"",category:"",summary:"",question:"",resources:[]};
      return `<form id="dl-form"><h2 id="dl-title" tabindex="-1">${newIdea?"Record a suggestion":row?"Edit a private revision":"Add topic"}</h2>
        <p>Use public information only. Keep member details and operational information out of this library.</p>
        ${field("title","Topic title",t.title,120,true)}${field("category","Category",t.category,65,true)}
        ${field("summary","Short summary",t.summary,400,false,true)}${field("question","Discussion question",t.question,260,newIdea,true)}
        ${newIdea?"":`<div class="dlLine"><h3>Media and resources</h3>${button("add","Add resource")}</div><div id="dl-media">${t.resources.map(media).join("")}</div>
          <fieldset class="dlChecks"><legend>Before review</legend>${[["rights","Rights and sources verified"],["accessible","Captions and accessible alternatives checked"],["privacy","Public content and privacy reviewed"]].map(([k,v])=>`<label><input name="${k}" type="checkbox" ${t[k]?"checked":""}> ${v}</label>`).join("")}</fieldset>`}
        <div class="dlLine dlSave"><button type="submit" class="dlPrimary">${newIdea?"Save suggestion":"Save draft"}</button>${button("cancel","Cancel")}</div></form>`;
    }
    function draw(message="",focus=false){
      if(!active())return;
      root.innerHTML=`<div class="dlDesk"><div class="dlHeader"><div><h1>Discovery Library</h1><p>Flywheel · SalCAPA™ staff view</p></div>
        <div class="dlLine">${button("suggest","Record suggestion")}${button("new","Add topic",true)}</div></div>
        <div class="dlNotice"><div><strong>Private workspace</strong> · ${window.discoveryPreview?"Test with public examples only. Saves stay on this computer.":"Drafts stay in SalCAPA™."} Wix and board access stay unchanged.</div>${button("reload","Reload")}</div>
        <div id="dl-msg" role="status" aria-live="polite">${esc(message)}</div>
        <div class="dlGrid"><div class="dlRail"><h2>Library topics</h2><label>Search<input id="dl-search" type="search" placeholder="Topics or resources" value="${esc(query)}"></label>
        <label>Stage<select id="dl-filter"><option value="">All topics (${rows.length})</option>${Object.entries(labels).map(([v,l])=>`<option value="${v}" ${v===filter?"selected":""}>${l} (${rows.filter(t=>t.status===v).length})</option>`).join("")}</select></label>
        <div id="dl-list">${cards()}</div></div><section class="dlDetail">${mode==="edit"?editor():mode==="history"?`<div class="dlHistory"><h2 id="dl-title" tabindex="-1">Version history</h2>${button("cancel","Back to topic")} ${history.map((r,i)=>`<details><summary>${r.revision?"Version "+r.revision+" · "+fmt(r.recorded_at):"Original Wix reference"} · ${labels[r.status]}</summary>${i?button("restore:"+r.revision,"Restore as a draft"):""}${read(r,true).replace('id="dl-title"','')}</details>`).join("")}</div>`:read(row)}</section></div></div>`;
      get("search").oninput=e=>{query=e.target.value;get("list").innerHTML=cards()};
      get("filter").onchange=e=>{filter=e.target.value;get("list").innerHTML=cards()};
      const selected=get("list").querySelector('button[aria-pressed="true"]');if(selected&&get("list").scrollWidth>get("list").clientWidth)get("list").scrollLeft=selected.offsetLeft-get("list").offsetLeft;
      if(mode==="edit"){
        get("form").oninput=e=>{dirty=true;if(e.target.type!=="checkbox")clearChecks()};
        get("form").onsubmit=submit;
      }
      root.querySelector(".dlDesk").onclick=act;
      if(focus){get("title").focus({preventScroll:true});if(innerWidth<800)get("title").scrollIntoView({block:"start"})}
    }
    function clearChecks(){root.querySelectorAll(".dlChecks input").forEach(x=>x.checked=false)}
    async function refresh(key,message){
      const result=await api(endpoint);
      if(!active())return;
      rows=result.topics;
      row=rows.find(r=>r.key===key)||rows[0];
      mode="read";dirty=false;newIdea=false;history=[];
      draw(message,!!key);
    }
    async function save(action,extra={}){
      if(!active()||busy)return;
      busy=true;
      const buttons=[...root.querySelectorAll("button, input, select, textarea")];buttons.forEach(x=>x.disabled=true);
      try{
        const result=await api(endpoint,{method:"POST",body:JSON.stringify({key:row?.key||"",revision:row?.revision||0,action,...extra})});
        if(!active())return;
        filter="";query="";
        await refresh(result.key,labels[result.status]+" saved · Version "+result.revision+". Wix is unchanged.");
      }catch(e){error(e)}finally{buttons.forEach(x=>x.disabled=false);busy=false}
    }
    async function submit(e){
      e.preventDefault();
      const f=new FormData(e.target);
      const content=Object.fromEntries(["title","category","summary","question"].map(k=>[k,f.get(k).trim()]));
      for(const k of ["rights","accessible","privacy"])content[k]=f.has(k);
      content.resources=[...e.target.querySelectorAll("#dl-media fieldset")].map(el=>Object.fromEntries(["kind","label","url","description"].map(k=>[k,el.querySelector(`[name="${k}"]`).value.trim()])));
      await save(newIdea?"suggestion":"save",{content});
    }
    async function act(e){
      const b=e.target.closest("[data-dl]");if(!b||busy||!active())return;
      const [a,k]=b.dataset.dl.split(":");
      if(["up","down","remove","add"].includes(a)){
        const fs=b.closest("fieldset");
        if(a==="add"){get("media").insertAdjacentHTML("afterbegin",media({kind:"Video",url:"",label:"",description:""}));get("media").querySelector("select").focus()}
        if(a==="up"&&fs.previousElementSibling)fs.previousElementSibling.before(fs);
        if(a==="down"&&fs.nextElementSibling)fs.nextElementSibling.after(fs);
        if(a==="remove")fs.remove();
        clearChecks();dirty=true;return;
      }
      if(dirty&&!confirm("Discard unsaved edits?"))return;
      dirty=false;
      try{
        if(a==="reload")return await refresh(row?.key,"Library refreshed.");
        if(a==="pick"){row=rows.find(r=>r.key===k);mode="read"}
        else if(["edit","new","suggest"].includes(a)){if(a!=="edit")row=null;newIdea=a==="suggest";mode="edit"}
        else if(a==="cancel"){mode="read";row=row||rows[0]}
        else if(a==="history"){const requested=row.key;const r=await api(endpoint+"?key="+encodeURIComponent(requested));if(!active()||requested!==row?.key||mode!=="read")return;history=r.history;mode="history"}
        else if(a==="restore")return await save(a,{previous:Number(k)});
        else if(["draft","review","ready","archived"].includes(a))return await save(a);
        draw("",true);
      }catch(err){error(err)}
    }
    try{await refresh()}catch(e){error(e)}
  }
  return {open,navigation,allowed};
})();
