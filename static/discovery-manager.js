window.SalusDiscovery = (function(){
  "use strict";
  let generation=0,cleanupBoards=()=>{};
  const labels={public:"Wix reference",suggestion:"Suggestion",draft:"Draft",review:"In review",ready:"Ready for Wix",archived:"Archived draft"};
  const kinds=["Video","Photo","Document","Map","Audio","Article","Other"];
  function allowed(){return !isProtectedMember()&&currentRole==="System Administrator"&&accessState?.role===currentRole&&accessState?.auth_mode==="oidc"&&accessState?.clearance==="Highly Sensitive"}
  function navigation(){
    globalThis.SalusPodcastTeam?.navigation();
    if(!allowed()||currentView!=="discovery"){cleanupBoards();globalThis.SalusEpisode?.clear()}
    if(!allowed())globalThis.SalusBoardAlert?.stop();
    const item=document.querySelector('#nav [data-view="discovery"]');
    if(!allowed()&&currentView==="discovery"){generation++;document.getElementById('content')?.replaceChildren()}
    if(!item)return;
    item.hidden=!allowed();
    item.style.display=item.hidden?"none":"";
  }
  async function open(){
    globalThis.SalusEpisode?.clear();
    cleanupBoards();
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
    let boardEnabled=false,queue=null,loading=false,expanded=false,deciding=false,timer=null,boardSeq=0,boardMessage="";
    const offline="Wix is unavailable. Request counts are unknown.";
    let campaign,campaignEnabled=false,intent=0,viewStep='',topicReturn='',switchPending='';
    // Re-selecting a topic can produce the same object and mode. Only the latest
    // navigation may replace the current view, and never after a new edit.
    async function currentRead(url){
      const sequence=++intent,selected=row,startedIn=mode;
      const current=()=>active()&&intent===sequence&&row===selected&&mode===startedIn&&!dirty;
      try{
        const result=await api(url);
        if(current())return result;
      }catch(err){
        if(current()||[401,403].includes(err.status))throw err;
      }
    }
    const get=id=>root.querySelector("#dl-"+id);
    const note=(msg,warn=false)=>{if(!active())return;const n=get("msg");if(n){n.textContent=msg;n.classList.toggle("dlWarning",warn);if(warn)n.scrollIntoView({block:"nearest"})}};
    function error(e){
      if(!active())return;
      if(timer&&[401,403].includes(e.status))stopBoards();
      if([401,403].includes(e.status)){generation++;root.replaceChildren();root.textContent="Access ended. Sign in again to continue.";return}
      let msg="Unable to confirm the change. Reload before trying again.";
      try{const d=JSON.parse(e.message).detail;if(typeof d==="string")msg=d;else if(e.status===422)msg="Check the required fields and public HTTPS links."}catch{}
      if(get("msg")){note(msg,true);return}
      root.textContent=msg;
    }
    const organizations=new Map([["all","All organizations"],["salus","Salus"],["hftp","HFTP"],["infragard","InfraGard"]]);
    const spaces=new Map(),savedGuests=new Map(),assignedPeople=new Map(),planningChannels=new Set();
    let channelsLoaded=false;
    function updateChannels(result){
      planningChannels.clear();
      if(!Array.isArray(result.channels)||!result.channels.length)return;
      const list=result.channels.filter(v=>v&&/^[a-z][a-z0-9]{1,11}$/.test(v.code)&&v.code!=="all"&&
        typeof v.label==="string"&&v.label.length<=68&&["channel","organization","both"].includes(v.kind));
      if(list.length!==result.channels.length||new Set(list.map(r=>r.code)).size!==list.length)return;
      spaces.clear();organizations.clear();organizations.set("all","All organizations and channels");
      for(const v of list){spaces.set(v.code,v);organizations.set(v.code,v.label)}
      if(!window.discoveryPreview&&Array.isArray(result.planning_channels)){
        for(const code of result.planning_channels)if(spaces.has(code))planningChannels.add(code);
      }
      if(!channelsLoaded&&params.get("view")==="discovery"&&organizations.has(params.get("org")))org=params.get("org");
      if(!organizations.has(org))org="all";
      channelsLoaded=true;
    }
    const params=new URLSearchParams(window.location?.search||"");
    let org=params.get("view")==="discovery"&&organizations.has(params.get("org"))?params.get("org"):"all";
    // Only reviewed catalog keys have a public attribution. Never classify drafts by text.
    const scoped=()=>rows.filter(r=>org==="all"||((r.live||r.planning)&&r.organization===org));
    function organizationBar(){
      const label=organizations.get(org);
      const current=spaces.get(org),parent=spaces.get(current?.parent);
      const branded=["all","salus","infragard","hftp"].includes(org);
      const buttons=[...organizations].map(([id,name])=>
        `<button type="button" data-dl="org:${id}" aria-pressed="${org===id}">${esc(name)}</button>`).join("");
      const publicUrl="https://www.salus.solutions/discovery-library"+(org==="all"?"":"?org="+org)+"#salus-discovery";
      return `<section class="dlOrgs" aria-label="Organizations and channels"><div role="group" aria-label="Choose an organization or channel">${buttons}</div>
        <div class="dlLinks">${branded?link(publicUrl,label+" · Public library"):parent?esc(parent.label+" · "+label):esc(label)}
        ${branded&&!window.discoveryPreview&&window.SalusPrograms?.allowed()?link("/?view=programs&org="+org,"Programs and newsletters"):""}</div>
        <p class="dlFine">Choose a topic to read its discussion or open the Flywheel. Switching a channel or organization does not change access.</p></section>`;
    }
    function cards(){
      const visible=scoped().filter(r=>(!filter||r.status===filter)&&[r.content.title,r.content.category,r.content.summary,...r.content.resources.map(m=>m.label)].join(' ').toLowerCase().includes(query.toLowerCase()));
      return visible.map(r=>`<button data-dl="pick:${r.key}" type="button" aria-pressed="${r.key===row?.key}"><strong>${esc(r.content.title)}</strong><small>${org==="all"&&r.organization?esc(organizations.get(r.organization))+" · ":""}${esc(r.content.category)}${r.status==="public"?"":" · "+labels[r.status]}</small></button>`).join("")||'<p>No matching topics. Change the filter or search.</p>';
    }
    const resources=items=>items.map(m=>`<li><small>${esc(m.kind)}</small><div>${link(m.url,m.label)}${m.description?`<p>${esc(m.description)}</p>`:""}</div></li>`).join("")||'<li>No resources yet.</li>';
    function read(r,preview=false){
      if(!r)return `<h2 tabindex="-1" id="dl-title">${esc(organizations.get(org))}</h2><p>${planningChannels.has(org)?"Choose Add topic to plan the first Flywheel here. It stays private until its public page and discussion board are approved.":"No topics are assigned here yet. Choose the full list to review unassigned drafts."}</p>`;
      const t=r.content;
      const act=r.status==="archived"?button("draft","Reopen draft",true):campaignEnabled?
        r.production&&!preview&&!window.discoveryPreview?button("topic-start","Research and fill all steps with ChatGPT",true)+button("campaign","Open Flywheel"):
        button("campaign","Open Flywheel",true):button("edit",r.status==="public"?"Edit topic and resources":r.status==="suggestion"?"Develop suggestion":"Edit draft",true);
      return `<div class="dlOverview"><div class="dlTopicLine"><small>${r.organization?esc(organizations.get(r.organization))+" · ":""}${esc(t.category)} ·</small>${mark(r.status)}<small>${r.revision?" · Version "+r.revision+" · "+fmt(r.recorded_at):""}</small></div>
        <h2 tabindex="-1" id="dl-title">${esc(t.title)}</h2><p class="dlIntro">${esc(t.summary||"Summary needed")}</p>
        <p class="dlQuestion"><strong>Discussion</strong> · ${esc(t.question||"Question needed")}</p>
        ${preview?"":`<div class="dlActions">${act}
          ${r.status==="draft"&&!r.planning?button("review","Submit for review"):""}
          ${r.status==="review"?button("ready","Mark ready for Wix")+button("draft","Return to draft"):""}
          ${r.status==="ready"?button("draft","Return to draft"):""}
          ${r.revision?button("history","Version history"):""}
          ${r.revision&&!["archived","public"].includes(r.status)?button("archived","Archive draft"):""}
          </div>
          ${r.revision&&r.status!=="public"?`<p class="dlFine">Checks complete · ${["rights","accessible","privacy"].filter(k=>t[k]).length} of 3${r.status==="ready"?" · Awaiting separate publication approval.":""}</p>`:""}
          ${r.planning?'<p class="dlFine">Private channel plan. Guest research and team notes stay here. Invitations and publication are off.</p>':r.live?`<div class="dlLinks">${link(r.live,"View public topic")} ${link(r.board,"Open private board")}</div>`:"<p class='dlFine'>No Wix page or private board has been created.</p>"}`}
        </div><div class="dlSubhead"><h3>Media and resources <span>${t.resources.length}</span></h3></div><ul class="dlResources">${resources(t.resources)}</ul>`;
    }
    const field=(name,title,value,max,required=false,area=false)=>`<label>${title}${area?`<textarea name="${name}" maxlength="${max}" rows="3" ${required?"required":""}>${esc(value)}</textarea>`:`<input name="${name}" value="${esc(value)}" maxlength="${max}" ${required?"required":""}>`}</label>`;
    function media(m){
      return `<fieldset><legend>Resource</legend><div class="dlPair"><label>Format<select name="kind">${kinds.map(k=>`<option ${k===m.kind?"selected":""}>${k}</option>`).join("")}</select></label>
        ${field("label","Resource title",m.label,135,true)}</div><label>Public HTTPS address<input name="url" type="url" required pattern="https://.+" value="${esc(m.url)}" maxlength="1200"></label>
        ${field("description","Description, alt text or transcript link",m.description,320)}
        <div class="dlLine">${button("up","Move up")}${button("down","Move down")}${button("remove","Remove resource")}</div></fieldset>`;
    }
    function chooseSpace(){
      if(row?.planning)return `<p><strong>${esc(organizations.get(row.organization))} · Private plan</strong></p>
        <p>Editing the title or resources starts a new review. Recheck assignments after saving.</p>`;
      if(row||newIdea||!planningChannels.size)return "";
      const opts=[...planningChannels].map(v=>`<option value="${esc(v)}" ${org===v?"selected":""}>${esc(organizations.get(v))}</option>`);
      return `<label>Channel or organization<select name="workspace"><option value="">Unassigned draft</option>${opts.join("")}</select></label>
        <p class="dlFine">Choose a channel to plan privately with its team. You can use a title that another channel covers. Only the title overlaps. A guest list, board and approvals stay with their own channel.</p>`
    }
    function editor(){
      const t=row?.content||{title:"",category:"",summary:"",question:"",resources:[]};
      return `<form id="dl-form"><h2 id="dl-title" tabindex="-1">${newIdea?"Record a suggestion":row?topicReturn?"Flywheel · Edit topic and resources":"Edit a private revision":"Add topic"}</h2>
        ${chooseSpace()}<p>Use public information only. Keep member details and operational information out of this library.</p>
        ${campaignEnabled&&row?'<p class="dlFine">Changing the topic or its resources starts a new Flywheel review. Earlier notes stay under Previous review. Your public page stays unchanged.</p>':""}
        ${field("title","Topic title",t.title,120,true)}${field("category","Category",t.category,65,true)}
        ${field("summary","Short summary",t.summary,400,false,true)}${field("question","Discussion question",t.question,260,newIdea,true)}
        ${newIdea?"":`<div class="dlLine"><h3>Media and resources</h3>${button("add","Add resource")}</div><div id="dl-media">${t.resources.map(media).join("")}</div>
          <fieldset class="dlChecks"><legend>Before review</legend>${[["rights","Rights and sources verified"],["accessible","Captions and accessible alternatives checked"],["privacy","Public content and privacy reviewed"]].map(([k,v])=>`<label><input name="${k}" type="checkbox" ${t[k]?"checked":""}> ${v}</label>`).join("")}</fieldset>`}
        <div class="dlLine dlSave"><button type="submit" class="dlPrimary">${newIdea?"Save suggestion":topicReturn?"Save private revision":"Save draft"}</button>${button("cancel",topicReturn?"Back to Flywheel":"Cancel")}</div></form>`;
    }
    let stageName,stepShort,stepGoal;
    const defaultNames={intro:"Topic introduction or alert",interview:"Podcast with one subject matter expert",
      paper:"White paper",board:"Topic board discussion",panel:"Expert panel podcast",after_action:"After-action report",brief:"Audience and decision",conversation:"Evidence for a deeper look",format:"One optional format",
      podcast:"Podcast review",perspectives:"Other perspectives",research:"Check the evidence",service:"Voluntary next step",
      lessons:"Results and contrary evidence",next:"Evidence for another turn"};
    const defaultGoals={
      intro:"Explain what changed, who needs to know and what you want to ask the expert.",
      interview:"Prepare one expert interview and record the permissions and transcript review.",
      paper:"Check the evidence and turn the findings into recommendations people can test.",
      board:"Invite discussion on the private board and collect questions for the panel.",
      panel:"Compare expert views and record what the panel could and could not resolve.",
      after_action:"Record what happened, who will make each correction and how to verify it."
    };
    const defaultShort={intro:"Introduction or alert",interview:"Single-expert podcast",paper:"White paper",
      board:"Topic discussion",panel:"Expert panel podcast",after_action:"After-action report"};
    const personal=()=>spaces.get(row?.organization)?.interview==="experience";
    function stepLabels(){
      const oral=personal();
      stageName={...defaultNames};stepShort={...defaultShort};stepGoal={...defaultGoals};
      if(!oral)return;
      stepShort.interview=stageName.interview="Personal interview";
      stepShort.panel=stageName.panel="Panel discussion";
      stepGoal.intro="Introduce the experience, its context and why it matters to listeners.";
      stepGoal.interview="Ask what the guest wants to share. Agree on attribution, topics to avoid and permission to record.";
      stepGoal.paper="Separate recollections from verified facts. Check the context without identifying others.";
      stepGoal.panel="Compare perspectives with permission and respect what each guest chooses to keep private.";
      for(const [step,key,value] of [["intro","question","What would you like to ask the guest?"],
        ["interview","expert","Experience or perspective to look for · no names"],
        ["panel","experts","Different perspectives to include · no names"]]){
        const fields=campaign.steps[step]?.[2];if(fields&&Object.hasOwn(fields,key))fields[key]=value;
      }
    }
    const selectedStep=()=>viewStep||campaign.review.step;
    const canPlan=()=>campaign.stage_notes_enabled===true&&campaign.review.sequence==="editorial"&&
      !campaign.review.closed&&!campaign.review.parked&&!window.discoveryPreview;
    function wheel(){
      const {review,steps}=campaign;
      if(review.sequence!=="editorial")return earlierWheel();
      const all=Object.keys(steps),selected=selectedStep(),auto=hasProduction();
      const activeIndex=auto?production.state==="complete"?all.length:all.indexOf(production.step):all.indexOf(review.step);
      const point=(a,r)=>[120+Math.sin(a)*r,120-Math.cos(a)*r].map(n=>Number(n.toFixed(2)));
      const describe=(k,i)=>auto?(production.finished?.includes(k)?"Published":i===activeIndex?
        production.state==="captions"?"Review captions":production.state==="recording"?"Record now":"In progress":production.drafts?.[k]||production.field_plan?.fields?.[k]?"Draft ready":""):
        review.closed||i<activeIndex?"Complete":i===activeIndex?review.parked?"Paused":"Current":
        Object.values(review.notes[k]||{}).some(Boolean)?"Notes saved":"";
      const sectors=all.map((k,i)=>{
        const portion=Math.PI*2/all.length,first=i*portion+.023,last=(i+1)*portion-.023;
        const [x,y]=point((i+.5)*portion,85);
        const status=describe(k,i);
        return `<g data-dl="stage:${esc(k)}" role="button" tabindex="0" aria-pressed="${k===selected}"
          aria-label="${esc(["Step "+(i+1),stepShort[k],status].filter(Boolean).join(" · "))}" aria-controls="dl-fields">
          <path d="M ${point(first,113)} A113 113 0 0 1 ${point(last,113)} L ${point(last,58)} A58 58 0 0 0 ${point(first,58)} Z"
            fill="${k===selected?"#15516f":i===activeIndex&&!review.closed?"#f4d9ca":["Complete","Published"].includes(status)?"#c0dce9":"#e5eff5"}"/>
          <text x="${x}" y="${y}" dy=".35em" text-anchor="middle" font-size="21" fill="${k===selected?"white":"#143f58"}">${i+1}</text></g>`;
      }).join("");
      const list=all.map((k,i)=>{
        const state=describe(k,i);
        return `<li${!review.closed&&i===activeIndex?' aria-current="step"':""}><button type="button" data-dl="stage:${esc(k)}"
          aria-controls="dl-fields" aria-pressed="${k===selected}"><span>${i+1}</span>${esc(stepShort[k])}${state?`<small>${state}</small>`:""}</button></li>`;
      }).join("");
      return `<nav class="dlCycle dlChoose" aria-label="Flywheel steps"><div class="dlMap">
        <svg viewBox="0 0 240 240" role="group" aria-label="Choose a step by number">${sectors}
          <g aria-hidden="true" text-anchor="middle" fill="#164661"><text x="120" y="115" font-size="14">Selected</text>
          <text x="120" y="139" font-size="21">${all.indexOf(selected)+1} of ${all.length}</text></g>
        </svg></div><div><h3>Choose a step</h3><ol aria-label="Flywheel progress">${list}</ol></div></nav>`;
    }
    function earlierWheel(){
      const {review}=campaign;
      const stagesByStep=[["brief"],["conversation"],["format","podcast"],["perspectives","research"],["service"],["lessons"],["next"]];
      const labels=["Identify the question","Discuss the topic","Choose a format","Check perspectives and evidence","Consider a service or product","Record results and lessons","Choose the next question"];
      const current=stagesByStep.findIndex(keys=>keys.includes(review.step)),count=labels.length;
      const size=100/count;
      const arcs=labels.map((label,i)=>`<circle cx="60" cy="60" r="49" pathLength="100" fill="none"
        stroke="${i===current?"#b1461b":i<current?"#427799":"#d2e2ec"}" stroke-width="15"
        stroke-dasharray="${size-1} ${101-size}" stroke-dashoffset="${-i*size}" transform="rotate(-90 60 60)"/>`).join("");
      const ring=`<svg aria-hidden="true" viewBox="0 0 120 120">${arcs}
        <text x="60" y="54" text-anchor="middle" font-size="12" fill="#325873">Stage</text>
        <text x="60" y="73" text-anchor="middle" font-size="15" fill="#143d60">${current+1} of ${count}</text></svg>`;
      const stages=labels.map((label,i)=>{
        const state=review.closed||i<current?" · complete":i===current?review.parked?" · parked":" · current":"";
        const choice=i===2&&review.notes?.format?.format;
        return `<li${!review.closed&&current===i?' aria-current="step"':""}>${esc(label)}${choice?" · "+esc(choice):""}${state}</li>`;
      }).join("");
      return `<div class="dlCycle">${ring}<ol aria-label="Flywheel progress">${stages}</ol></div>`;
    }
    function privateNotes(review,title){
      const notes=Object.entries(review.notes).map(([step,fields])=>{
        const saved=["lessons","after_action"].includes(step)?{...fields,...review.outcome_counts}:fields;
        const answers=Object.entries(saved).filter(([,answer])=>answer).map(([key,answer])=>
          `<dt>${esc(campaign.steps[step]?.[2]?.[key]||campaign.prior_labels?.[step]?.[key]||key)}</dt><dd>${esc(answer)}</dd>`).join("");
        return answers?`<h3>${esc(stageName[step])}</h3><dl>${answers}</dl>`:"";
      }).join("");
      return notes?`<details><summary>${esc(title)}</summary>${notes}</details>`:"";
    }
    function workActions(key,label){
      if(!campaign.work_enabled || !row.organization || window.discoveryPreview)return "";
      return `<section class="dlWork" data-field="${esc(key)}" aria-label="${esc(label)}">
        <div class="dlStepTools"><h4>Draft and review</h4>${button("notes","Go to my notes")}</div>
        <p class="dlFine">ChatGPT uses the public topic and general research questions from saved notes. Your exact notes stay private.</p>
        <label for="dl-work-target">Choose the whole step or one question</label>
        <select id="dl-work-target" data-work-target aria-describedby="dl-work-kind dl-work-subject">
          <option value="step">Whole step</option>${Object.entries(campaign.steps[campaign.review.step][2]).map(([k,v])=>`<option value="${esc(k)}">${esc(v)}</option>`).join("")}
        </select>
        <div class="dlWorkActions">
          <output for="dl-work-target" id="dl-work-scope" aria-live="polite" aria-atomic="true">
            <strong id="dl-work-kind">Whole step</strong><span id="dl-work-subject">${esc(label)}</span>
          </output>
          <div class="dlLine" role="group" aria-labelledby="dl-work-kind dl-work-subject">${button("work-run:"+key,"Draft with ChatGPT")}${button("work-read:"+key,"Review and approve")}<button type="button" data-dl="work-publish:step" disabled>Publish</button></div>
        </div>
        <div class="dlWorkStatus" role="status"></div></section>`;
    }
    async function workAction(b,op,key){
      const panel=b.closest(".dlWork"),source=row,review=campaign?.review;
      key=panel?.querySelector("[data-work-target]")?.value;
      if(!panel||!key||mode!=="campaign"||!campaign.work_enabled||selectedStep()!==review?.step||
        window.discoveryPreview||!review||review.parked||review.closed||panel.dataset.running)return;
      const out=panel.querySelector(".dlWorkStatus");
      if(dirty){out.textContent="Save your changes before using these actions.";return}
      if(key==="step"&&["approve","publish"].includes(op)&&["interview","panel","podcast"].includes(review.step)){
        const saved=review.notes?.[review.step]||{};
        if(!Object.keys(campaign.steps[review.step][2]).every(k=>saved[k]?.trim())||
          !saved.reviewed||saved.reviewed!==campaign.options.reviewed[0]){
          out.textContent="Save all podcast fields, including consent, recording rights and transcript review, before approval.";
          return;
        }
      }
      const q={organization:source.organization,key:source.key,revision:source.revision,turn:review.turn,step:review.step,field:key};
      const valid=()=>active()&&mode==="campaign"&&row===source&&campaign.review===review&&panel.isConnected;
      const send=action=>api(endpoint+"/campaign/work",{method:"POST",cache:"no-store",body:JSON.stringify({...q,action,
        fingerprint:panel.dataset.version||"",checked:action==="approve"})});
      if(op==="approve"&&!panel.querySelector("[data-check]")?.checked){out.querySelector("small").textContent="Check the work and destinations before approving.";return}
      if(op==="publish"&&!panel.dataset.version){out.textContent="Open Review and approve to check the exact version and destinations.";return}
      if(op==="publish"&&panel.dataset.state!=="approved"){out.textContent="Review and approve this version before publishing.";return}
      const publish=panel.querySelector('[data-dl="work-publish:step"]');
      publish.disabled=true;
      panel.dataset.running="yes";
      panel.querySelector("select").disabled=true;
      out.textContent=op==="run"?"Preparing draft…":"Checking this version…";
      try{
        const result=await send(op);
        if(!valid())return;
        panel.dataset.version=result.fingerprint;
        panel.dataset.state=result.state;
        publish.textContent=result.route?.staff?"File privately":"Publish";
        publish.disabled=!(result.owner&&result.state==="approved");
        const labels={empty:"No draft yet. Choose Draft with ChatGPT to begin.",running:"Work is in progress. Reopen review for status.",
          uncertain:"Check the earlier request before continuing.",draft:"Draft for review",approved:"Approved for the destinations below.",
          queued:"Queued for publication. Delivery is unverified.",filed:"Filed privately in the Flywheel.",published:"Publication verified."};
        const put=(tag,text)=>{const el=document.createElement(tag);el.textContent=text;out.append(el);return el};
        out.replaceChildren();
        put("strong",labels[result.state]||"Check delivery status.");
        put("p",[organizations.get(q.organization),row.content.title,stageName[q.step],key==="step"?"Full step":campaign.steps[q.step][2][key]].join(" · "));
        if(result.content)put("p",result.content).style.whiteSpace="pre-wrap";
        const plan=result.route;
        put("p","Destination · "+(plan.staff||plan.library||plan.discussion));
        if(plan.youtube)put("p",["YouTube",plan.youtube.channel,plan.youtube.privacy,plan.youtube.title,plan.youtube.description,
          plan.youtube.sha256,plan.youtube.madeForKids?"Made for kids":"General audience",plan.youtube.synthetic?"Synthetic media":"No synthetic media declared"].join(" · "));
        if(result.state==="draft"&&op==="read"&&result.owner){
          const label=put("label"," I checked evidence, rights, privacy, accessibility and destinations.");
          const check=document.createElement("input");check.type="checkbox";check.dataset.check="1";label.prepend(check);
          const approve=put("button","Approve this version");approve.type="button";approve.dataset.dl="work-approve:"+key;
          put("small","");
        }
       }catch(e){if(valid()){
        delete panel.dataset.version;delete panel.dataset.state;
        if(e.status===401)return error(e);
        out.textContent=e.status===403?"This action is unavailable for this account or topic. You can still work on private notes.":
          e.status===409?"The saved version changed. Reopen the Flywheel before continuing.":
          e.status===429?"The usage limit has been reached. Keep working in your private notes.":
          "This action could not be confirmed. Check the review status before trying again.";
      }}
      finally{delete panel.dataset.running;panel.querySelector("select").disabled=false}
    }
    let production=null,runningCycle=null;
    const meetingKey=step=>JSON.stringify([row?.organization,row?.key,campaign?.review?.turn,step]);
    function staffKey(){return meetingKey("staff")}
    function assignmentLabel(step){
      const data=assignedPeople.get(staffKey());
      if(!data)return "One person can lead and interview, or share the work.";
      const name=key=>data.people.find(s=>s.user===data.roles[key]&&(!s.roles||s.roles.includes(key)))?.name||"Check assignment";
      return "Work lead · "+name("lead")+(["interview","panel"].includes(step)?"   |   Interviewer · "+name(step):"");
    }
    function teamPanel(step){
      if(campaign?.assignments&&!assignedPeople.has(staffKey()))assignedPeople.set(staffKey(),campaign.assignments);
      if(!globalThis.SalusPodcastTeam?.enabled(campaign)||campaign.review.closed||campaign.review.parked||window.discoveryPreview)return "";
      const shared=campaign.review.team_notes?.[step]||{};
      return `<div class="dlLine dlAssignees"><span id="dl-assigned">${esc(assignmentLabel(step))}</span>${button("team:"+step,"Assign roles")}</div>
        ${Object.keys(shared).length?`<details class="dlTeamNotes"><summary>Shared team notes</summary>${Object.entries(shared).map(([k,v])=>`<p><strong>${esc(campaign.steps[step][2][k])}</strong> ${esc(v)}</p>`).join("")}</details>`:""}`
    }
    function assignRoles(step){
      if(!teamPanel(step)||mode!=="campaign"||!active()||step!==selectedStep()||busy||runningCycle)return;
      if(dirty){note("Save your notes first.",true);return}
      const item=row,basis=campaign.review;
      const here=()=>active()&&mode==="campaign"&&row===item&&campaign?.review===basis;
      globalThis.SalusPodcastTeam.assign({label:organizations.get(item.organization),title:item.content.title,
        key:item.key,revision:item.revision,organization:item.organization,turn:basis.turn},here,data=>{
        if(!here())return;
        assignedPeople.set(staffKey(),data);
        if(get("assigned"))get("assigned").textContent=assignmentLabel(step);
        if(get("host-block"))get("host-block").innerHTML=meetingActions(step);
      })
    }
    function meetingActions(step){
      if(!["interview","panel"].includes(step)||!(campaign?.production||campaign?.planning)||!globalThis.SalusEpisode||
         campaign.review.closed||campaign.review.parked||window.discoveryPreview)return "";
      const team=assignedPeople.get(staffKey());
      if(team&&team.roles[step]!==team.owner)return '<p class="dlFine">The assigned interviewer manages guests and this meeting.</p>';
      const saved=savedGuests.get(meetingKey(step))||(campaign.meetings?.[step]?"Guest details saved. Open the meeting to check the names and replies.":"");
      if(campaign.planning)return `<div class="dlEpisode"><div id="dl-guests" role="status">
        <strong>${step==="panel"?"Panel guests":"Interview guest"}</strong>
        <p class="dlFine" id="dl-picked">${esc(saved||"Review suggestions and nominate guests. This private plan cannot send invitations.")}</p></div>
        <div class="dlLine">${button("episode:"+step,saved?"Review guests":"Find guests",true)}</div></div>`;
      return `<div class="dlEpisode"><div id="dl-guests" role="status"><strong>${step==="panel"?"Panel guests":"Interview guest"}</strong>
        <p class="dlFine" id="dl-picked">${esc(saved||"Find suggested guests, review the sources or add a name. Private details stay out of topic notes.")}</p></div><div class="dlLine">
        ${button("episode:"+step,saved?"Manage podcast":"Find guests and plan podcast",true)}

        ${window.SalusPodcastPractice?"":button("room:"+step,"Download recording room")}
        </div><p class="dlFine">For remote guests, use the Teams meeting. For an in-person interview, open the recording room on this computer. Confirm everyone’s permission first.</p></div>`;
    }
    function meeting(action,step){
      const who=assignedPeople.get(staffKey());
      if((who&&who.roles[step]!==who.owner)||!meetingActions(step)||!active()||mode!=="campaign"||step!==selectedStep()||busy||runningCycle)return;
      if(dirty){note("Save notes before planning this interview.",true);return}
      const item=row,basis=campaign.review;
      const here=()=>active()&&mode==="campaign"&&row===item&&campaign?.review===basis;
      const params={key:item.key,turn:basis.turn,revision:item.revision};
      if(action==="room"){
        if(window.SalusPodcastPractice||campaign.planning)return;
        const a=document.createElement("a");a.download="Salus-"+step+"-recording-room.html";
        a.href=endpoint+"/campaign/episode/room?"+new URLSearchParams({...params,step});
        document.body.append(a);a.click();a.remove();return;
      }
      globalThis.SalusEpisode.open({title:item.content.title,step,organization:organizations.get(item.organization),
        active:here,practice:window.SalusPodcastPractice===true,perspective:spaces.get(item.organization)?.interview,
        updated:d=>{
          if(!here())return;
          if(d?.status==="released"){
            savedGuests.delete(meetingKey(step));
            if(campaign.meetings)delete campaign.meetings[step];
            if(get("host-block"))get("host-block").innerHTML=meetingActions(step);
            note("Guest list archived. You can assign another interviewer.");
            return
          }
          if(!d?.selected?.length)return;
          const guests=d.selected.map(x=>x.name).join(", ");
          const label=guests+" · "+(d.confirmed?"Everyone accepted":({selected:"Approved selection",held:"Meeting held",invited:"Invited",cancelled:"Cancelled"})[d.status]||"Check status");
          savedGuests.set(meetingKey(step),label);
          if(get("picked"))get("picked").textContent=label;
          const trigger=root.querySelector('[data-dl="episode:'+step+'"]');if(trigger)trigger.textContent=campaign.planning?"Review guests":"Manage podcast"
        },
        request:op=>api(endpoint+"/campaign/episode",{method:"POST",cache:"no-store",
            body:JSON.stringify({...op,...params,organization:item.organization,step})})});
    }
    function hasProduction(){return Boolean(campaign?.production&&production?.checkpoint)}
    function insertSources(entry,product){
      const source=(i,full)=>{
        try{
          const u=new URL(product.sources[i-1]);
          if(u.protocol!=="https:"||u.username||u.password||!u.hostname)return;
          const a=document.createElement("a");a.href=u.href;a.rel="noreferrer noopener";a.target="_blank";
          a.textContent="["+i+"]"+(full?" "+u.hostname+" ↗":"");
          a.setAttribute("aria-label","Source "+i+" · "+u.hostname+" · opens a new tab");return a;
        }catch{}
      };
      const text=document.createElement("p");text.className="dlDraftText";
      for(const part of (product.body||"").split(/(\[\d{1,3}\])/g)){
        const match=/^\[(\d{1,3})\]$/.exec(part);
        text.append((match&&source(Number(match[1]),false))||document.createTextNode(part));
      }
      entry.append(text);
      if(product.impactOnly)return;
      const list=document.createElement("div");list.className="dlSources";
      for(const [i] of (product.sources||[]).entries()){
        const link=source(i+1,true);if(link)list.append(link);
      }
      if(list.childNodes.length)entry.append(list);
    }
    const actionNames={explore:"Checking eligible library records and public sources",contrast:"Checking conflicting evidence",populate:"Drafting all six steps",recheck:"Researching implications of saved notes",amend:"Revising affected work",research:"Researching sources",challenge:"Checking contrary evidence",
      compose:"Writing the draft",edit:"Editing and checking sources",release:"Checking release and delivery",
      prepare:"Preparing interview questions",recording:"Waiting for the interview",cut:"Editing the recording",
      themes:"Waiting for discussion themes",done:"Publication verified"};
    function productionPanel(){
      if(!campaign.production||window.discoveryPreview||campaign.review.closed||campaign.review.parked)return "";
      return `<section class="dlAuto" id="dl-auto" aria-label="Produce this topic">
        <div class="dlAutoRow"><div><strong>Research this topic</strong>
        <p class="dlFine">Check the Knowledge Library, OSINT Library, approved Salus sources and the web. ChatGPT drafts all six steps and flags missing evidence. Your notes stay in place. Drafting stops before publication.</p></div>
        <div id="dl-auto-buttons">${button("produce:start","Research and fill all steps with ChatGPT",true)}</div></div>
        <div role="status" aria-live="polite" id="dl-auto-status"></div>
        <div id="dl-auto-results"></div></section>`;
    }
    function showProduction(job){
      const box=get("auto");
      if(!box||!job||!active())return;
      const topic=organizations.get(row.organization),phase=actionNames[job.phase]||"";
      const name=stepShort[job.step],finished=job.finished||[];
      const messages={
        idle:"Ready to check access and cost for this topic.",
        manual:"A step already has work in progress. Open the existing draft to avoid a second copy.",
        verifying:"The publisher is checking the delivery. You can check the result without resending anything.",
        ready:"Continue from the last saved step.",
        busy:"An action is already in progress. Check its result before continuing.",
        paused:job.field_plan?"The research draft is saved. Review each step before continuing production.":"Paused. The last completed action is saved.",
        setup:"Setup needed. The approved production service or account is unavailable. No additional work will start.",
        budget:"Paused at the spending limit. No further paid work will start.",
        captions:"Review the proposed captions against the recording. Correct names and omissions before continuing.",
        recording:personal()
          ?(job.step==="panel"?"Record the panel discussion. Use the questions below.":"Record the personal interview. Use the questions below.")
          :(job.step==="panel"?"Record the expert panel. Use the questions below.":"Record the single-expert interview. Use the questions below."),
        themes:"Waiting for discussion feedback cleared for reuse. Private comments stay on the board.",
        clearance:"The material needs verified rights, source checks or release authorization.",
        evidence:"The available evidence is incomplete. Resolve the missing evidence before continuing.",
        uncertain:"The last result is unconfirmed. Check the delivery record before trying anything again.",
        changed:"The source changed. Earlier work is preserved. Reconcile it before starting again.",
        complete:"All six steps have verified publication records."
      };
      const detail=job.state==="working"?phase:job.pending_updates&&job.state==="paused"?"Saved notes need a research check before work continues.":messages[job.state]||"Check the production record.";
      get("auto-status").textContent=[topic,name,detail,finished.length+" of 6 published"].filter(Boolean).join(" · ");
      const actions=get("auto-buttons");
      actions.innerHTML=job.state==="idle"?button("produce:start","Research and fill all steps with ChatGPT",true):
        job.state==="working"?button("produce:pause","Pause after this action"):
        job.state==="ready"?button("produce:continue","Continue with ChatGPT",true):
        job.state==="manual"?"":job.state==="setup"&&!job.checkpoint?button("produce:read","Check setup"):
        ["complete","changed","busy"].includes(job.state)?button("produce:read","Check status"):
        ["verifying","uncertain"].includes(job.state)?button("produce:verify","Check result"):
        button("produce:resume",job.state==="captions"?"Check reviewed captions":job.state==="recording"?"Check for recording":job.state==="paused"&&job.field_plan?"Continue to production":job.state==="paused"?"Resume with ChatGPT":"Check and continue",true);
      const results=get("auto-results");
      results.replaceChildren();
      const pack=job.field_plan;
      if(pack){
        const box=document.createElement("details"),title=document.createElement("summary");
        title.textContent="Research coverage · "+pack.count+" draft answers · "+(pack.total-pack.count)+" evidence checks";
        box.append(title);
        const explanation=document.createElement("p");
        explanation.textContent="Saved answers take priority. Pending items explain the evidence needed. The source index identifies leads, not verified facts.";
        box.append(explanation);
        const list=document.createElement("ul");
        for(const entry of pack.coverage){
          const line=document.createElement("li");
          const state=entry.state==="checked"?entry.matched+" relevant of "+entry.checked+" checked":
            entry.state==="restricted"?"outside this channel’s permissions":entry.state==="empty"?"no eligible records":"unavailable";
          line.textContent=entry.name+" · "+state;
          list.append(line);
        }
        box.append(list);
        insertSources(box,{body:"Web research · two passes. Numbered references apply to the initial draft.",sources:pack.sources});
        results.append(box);
      }
      for(const k of Object.keys(stepShort)){
        const product=job.drafts?.[k];
        if(!product)continue;
        const entry=document.createElement("details"),caption=document.createElement("summary");
        caption.textContent=stepShort[k]+" · "+(finished.includes(k)?"Published":k===job.step&&job.state==="recording"?"Interview guide":"Draft");
        entry.append(caption);
        if(job.state==="recording"&&job.step===k)entry.open=true;
        insertSources(entry,product);
        if(product.impact){
          const impact=document.createElement("div");impact.className="dlImpact";
          impact.append("How notes affected this step");insertSources(impact,{body:product.impact,sources:product.sources,impactOnly:true});
          entry.append(impact);
        }
        results.append(entry);
        const proposed=job.corrections?.[k];
        if(proposed){
          const box=document.createElement("details"),head=document.createElement("summary");
          head.textContent=stepShort[k]+" · Proposed correction · Original preserved";box.append(head);
          if(proposed.impact)insertSources(box,{body:proposed.impact,sources:proposed.sources,impactOnly:true});
          insertSources(box,proposed);results.append(box);
        }
      }
      if(hasProduction()){
        get("wheel").innerHTML=wheel();
        get("fields")?.querySelector(".dlWork")?.setAttribute("hidden","");
      }
      const fields=get("fields");
      if(!fields)return;
      // Show the proposal next to the question without overwriting human evidence.
      for(const label of fields.querySelectorAll("fieldset label")){
        label.querySelector(".dlProposed")?.remove();
        const input=label.querySelector("textarea,input");
        const proposed=input&&(job.drafts?.[selectedStep()]?.fields?.[input.name]||pack?.fields?.[selectedStep()]?.[input.name]);
        if(proposed?.startsWith("Pending •"))continue;
        if(!proposed)continue;
        const display=document.createElement("small");display.className="dlProposed";
        display.textContent=input.value===proposed?"Prepared by ChatGPT":"ChatGPT draft · "+proposed;
        label.append(display);
      }
    }
    async function produce(action){
      const panel=get("auto"),here=row,review=campaign?.review;
      if(!active()||mode!=="campaign"||!panel||!review||!campaign.production||window.discoveryPreview||(busy&&action!=="read"))return;
      if(get("campaign")?.querySelector?.(".dlWork[data-running]")?.dataset?.running)return;
      if(action==="pause"&&runningCycle){runningCycle.stop=true;get("auto-status").textContent="Pausing after this action…";return}
      if(runningCycle)return;
      if(dirty&&action!=="read"){note("Save your notes before starting production.",true);return}
      const task={stop:false};runningCycle=task;
      const before=hasProduction();
      const stillHere=()=>active()&&row===here&&mode==="campaign"&&campaign?.review===review&&panel.isConnected;
      const params={organization:here.organization,key:here.key,revision:here.revision,turn:review.turn};
      const send=op=>api(endpoint+"/campaign/production",{method:"POST",cache:"no-store",
        body:JSON.stringify({...params,action:op,...(op==="start"?{fill_all:true}:{}),checkpoint:production?.checkpoint||""})});
      try{
        get("auto-status").textContent="Checking this topic…";
        get("auto-buttons").querySelectorAll("button").forEach(el=>el.disabled=true);
        let job=await send(action);
        if(!stillHere())return;
        production=job;
        if(action!=="read"&&action!=="pause"&&action!=="verify"){
          for(let i=0;i<32&&job.state==="ready"&&stillHere()&&!dirty;i++){
            if(task.stop){job=await send("pause");break}
            showProduction({...job,state:"working"});
            const old=job.checkpoint;
            job=await send("continue");
            if(!stillHere())return;
            production=job;
            if(old===job.checkpoint)break;
          }
        }
        if(stillHere()){
          production=job;
          if(hasProduction()&&!dirty&&(!before||action!=="read")){
            if(action!=="read"||!viewStep)viewStep=job.step;
            draw();
          }else showProduction(job);
          if(active()&&mode==="campaign"&&action!=="read"&&get("auto")){
            get("auto-status").tabIndex=-1;
            get("auto-status").focus({preventScroll:true});
          }
        }
      }catch(err){
        if(!stillHere())return;
        if(err.status===401||err.status===403)return error(err);
        get("auto-status").textContent=err.status===409?"The topic changed. Reload it before continuing.":
          "Status unconfirmed. Check the saved record before retrying.";
        get("auto-buttons").innerHTML=button("produce:read","Check status");
      }finally{if(runningCycle===task)runningCycle=null}
    }
    function influence(step){
      const summary=production?.influence?.origins?production.influence:campaign?.influence;
      if(!summary?.origins?.length)return "";
      const count=summary.origins.length,lines=summary.questions||[];
      return `<details class="dlInfluence"><summary>How ${count===1?"one saved field informs":count+" saved fields inform"} this step</summary>
        <p>${esc(summary.aims?.[step]||"Review the evidence for this step.")}</p>
        ${lines.length?"<ul>"+lines.map(l=>"<li>"+esc(l)+"</li>").join("")+"</ul>":""}
        ${summary.unmatched?`<p>${summary.unmatched} field${summary.unmatched===1?" uses":"s use"} the general research question for the field. Review the specific wording privately.</p>`:""}
        <p class="dlFine">These are questions to investigate. The private wording, contacts, permissions and counts stay out of the research request.</p>
      </details>`;
    }
    function annotate(step,fields,answers){
      if(!hasProduction()||!canPlan()||["busy","changed","uncertain","verifying","working"].includes(production.state))return "";
      const choices=fields.filter(([key])=>!["permission","access","reviewed","reuse","comprehension_count","voluntary_count"].includes(key));
      if(!choices.length)return "";
      return `<details class="dlAmend"><summary>Add or revise private notes</summary>
        <p>Save your observations under the relevant question. ChatGPT checks their implications across the six steps within the available budget. Published work stays in place.</p>
        ${choices.map(([key,label])=>field("annotation_"+key,esc(label),answers[key]||"",420,false,true)).join("")}
        <button class="dlPrimary" type="submit" name="operation" value="annotate">Save notes and update drafts</button>
      </details>`;
    }
    function campaignPanel(){
      const {review,steps,options,prior}=campaign;
      const step=selectedStep(),list=Object.keys(steps),pos=list.indexOf(step),activeStep=review.step===step;
      const earlier=pos<list.indexOf(review.step),editorial=review.sequence==="editorial";
      const automatic=hasProduction(),proposal=automatic?{
        ...production.field_plan?.fields?.[step],...production.drafts?.[step]?.fields}:{};
      const readonly=review.closed||!!review.parked||automatic||(!activeStep&&!canPlan());
      const answers={...review.notes[step],...(["lessons","after_action"].includes(step)?review.outcome_counts:{})};
      const fields=Object.entries(steps[step][2]);
      const inputs=fields.map(([key,label])=>{
        const saved=answers[key],value=String(saved??"").trim()?saved:proposal?.[key]||"";
        if(automatic&&typeof value==="string"&&value.startsWith("Pending •"))return field(key,esc(label),value,420,false,true);
        if(["comprehension_count","voluntary_count"].includes(key))return field(key,esc(label)+" (optional)",value,24);
        if(!personal()&&meetingActions(step)&&["expert","experts"].includes(key))label=step==="panel"?"Perspectives needed · no names":"Expertise needed · no names";
        if(!options[key])return field(key,esc(label),value,420,false,true);
        const choices=options[key].map(o=>`<option${o===value?" selected":""}>${esc(o)}</option>`).join("");
        const locked=!activeStep&&key==="reviewed";
        return `<label>${esc(label)}<select name="${esc(key)}"${locked?" disabled":""}><option value="">Select an option</option>${choices}</select></label>${locked?"<small>Confirm rights and accessibility when this is the current step.</small>":""}`;
      }).join("");
      const action=(op,text,primary=false)=>`<button type="submit" name="operation" value="${op}" class="${primary?"dlPrimary":""}">${esc(text)}</button>`;
      const recorded=review.closed?`<p>Review complete. The saved record stays unchanged.</p>${action("new_turn","Start next review") }`:
        review.parked?`<p>Paused · ${esc(review.parked)}</p>${action("resume","Resume review")}`:"";
      const backToCurrent=automatic||activeStep?"":button("stage:"+review.step,"Return to "+(stepShort[review.step]||stageName[review.step]));
      const what=automatic?"Generated fields appear here. Private notes stay separate. Verified records supply rights and outcomes.":activeStep?"":readonly?"View saved notes here.":earlier?
        "Saving a correction reopens this step. Check this and later steps again. Their notes stay available.":
        "You can save notes here now. Finish the current step before moving ahead.";
      const advanceText=["next","after_action"].includes(step)?"Finish review":editorial?"Continue to "+stepShort[list[pos+1]]:"Advance review";
      const privacy=`<p class="dlFine">Your private notes inform research across this topic. Use no personal details. Saving starts a version. Work already published stays in place.</p>`;
      const notes=`<fieldset${readonly?" disabled":""}><legend>${automatic?"Step details":readonly?"Saved notes":"Your notes"}</legend>
          ${readonly?"":privacy}
          ${["conversation","next"].includes(step)?"<p>Give evidence for all five reasons. Pause the topic if any reason is missing.</p>":""}
          ${step==="format"?"<p>A podcast uses the single deeper treatment. You can also choose no deep dive.</p>":""}
          ${["lessons","after_action"].includes(step)?"<p>Enter optional counts as a fraction or Unmeasured. Use totals only.</p>":""}
          ${inputs}
          ${readonly?"":`<div class="dlLine dlSave">${activeStep?action("save","Save notes")+action("advance",advanceText,true):
            earlier?action("revise","Save and reopen this step",true):action("prepare","Save notes for later",true)}</div>`}
        </fieldset>`;
      const controls=`<section id="dl-fields" aria-labelledby="dl-stage-title">
        <div class="dlStepMeta">${editorial?"Step "+(pos+1)+" of "+list.length+" · ":""}${automatic?production.finished.includes(step)?"Published":production.step===step?"Current step":"Upcoming":review.closed?"Complete":review.parked?"Paused":activeStep?"Current step":earlier?"Earlier step":"Planning ahead"}</div>
        <h3 id="dl-stage-title" tabindex="-1">${esc(stepShort[step]||stageName[step])}</h3>
        ${stepGoal[step]?`<p class="dlGoal">${esc(stepGoal[step])}</p>`:""}
        ${teamPanel(step)}
        <div id="dl-host-block">${meetingActions(step)}</div>
        ${influence(step)}
        ${automatic?annotate(step,fields,answers):''}
        ${what?`<div class="dlHint">${esc(what)} ${backToCurrent}</div>`:""}${recorded}
        ${activeStep&&!readonly?workActions("step",stageName[step]):""}
        ${notes}
        ${activeStep&&!readonly?`<details><summary>Pause this topic</summary>${field("parkReason","Reason for pausing", "",260)}${action("park","Save and park")}</details>`:""}
        ${editorial?button("wheel","Back to steps"):""}
      </section>`;
      return `<form id="dl-campaign" class="dlCampaign">
        <div class="dlLine dlBread">${button("cancel","Back to topic")}<small>${esc(organizations.get(row.organization)||"Unassigned")} · Flywheel · Review ${review.turn} · ${row.revision?"Version "+row.revision:"Original topic"}</small>
          ${automatic?"":button("topic-edit","Edit topic and resources")}</div>
        <h2 id="dl-title" tabindex="-1">${esc(row.content.title)}</h2>
        ${review.question&&review.question!==row.content.title?`<p class="dlFocus">${esc(review.question)}</p>`:""}
        ${productionPanel()}
        <div id="dl-wheel">${wheel()}</div>
        <div class="dlHint" id="dl-switch" role="alert" hidden><span></span>
          ${button("stay","Keep editing")}${button("drop","Discard and switch")}</div>
        ${controls}${privateNotes(review,"All saved notes for this review")}
        ${prior.map(r=>privateNotes(r.review,"Previous review · version "+r.revision)).join("")}
      </form>`;
    }
    async function openCampaign(message="",requested="",start=false){
      if(!campaignEnabled||mode!=="read"||dirty||!row||row.status==="archived")return;
      const selected=row;
      const result=await currentRead(endpoint+"/campaign?key="+encodeURIComponent(selected.key)+"&revision="+selected.revision);
      if(!result||!active()||row!==selected||mode!=="read"||dirty)return;
      production=null;campaign=result;mode="campaign";dirty=false;topicReturn="";switchPending="";
      stepLabels();
      assignedPeople.delete(staffKey());
      if(!window.SalusPodcastPractice)for(const k of ["interview","panel"])savedGuests.delete(meetingKey(k));
      viewStep=result.review.sequence==="editorial"&&Object.hasOwn(result.steps,requested)?requested:result.review.step;
      draw(message,true);
      if(result.production&&get("auto"))await produce(start?"start":"read");
    }
    async function submitCampaign(e){
      e.preventDefault();
      if(!campaignEnabled||mode!=="campaign"||!e.submitter||!active()||busy)return;
      if(runningCycle){note("Pause production or wait for this action to finish before saving notes.",true);return}
      const operation=e.submitter.value,form=new FormData(e.target),reason=(form.get("parkReason")||"").trim();
      const step=selectedStep(),fields={},order=Object.keys(campaign.steps);
      if(get("campaign")!==e.target||get("campaign").querySelector?.(".dlWork[data-running]")?.dataset?.running)return;
      if(operation==="annotate"){
        if(!hasProduction()||!canPlan()||["busy","changed","uncertain","verifying","working"].includes(production.state))return;
        for(const key of Object.keys(campaign.steps[step][2])){
          const id="annotation_"+key;
          if(!form.has(id))continue;
          const value=form.get(id).trim();
          if(value!==(campaign.review.notes[step]?.[key]||""))fields[key]=value;
        }
        if(!Object.keys(fields).length){note("Change a note before saving.",true);return}
        const next=row.revision+1,topic=row.key;
        await save("campaign",{campaign:{operation,step,fields,reason:"",checkpoint:production.checkpoint}});
        if(active()&&row?.key===topic&&row.revision===next&&mode==="campaign"&&!dirty&&
           hasProduction()&&production.state==="paused")await produce("resume");
        return;
      }
      if(step!==campaign.review.step){
        const earlier=order.indexOf(step)<order.indexOf(campaign.review.step);
        if(!canPlan()||operation!==(earlier?"revise":"prepare"))return;
        if(earlier&&!confirm("Reopen this step and review the later steps again? Your saved notes will remain."))return;
      }
      if(get("campaign").querySelector?.(".dlWork[data-version]")?.dataset?.version&&
          !confirm("Saving starts a new version. Any draft or approval belongs to the previous version. Continue?"))return;
      if(operation==="park"&&!reason){note("Give a reason for parking the topic.",true);return}
      if(operation!=="park"&&reason){note("Clear the reason or choose Save and park.",true);return}
      if(!["resume","new_turn"].includes(operation)){
        for(const key of Object.keys(campaign.steps[step][2])){
          if(key==="reviewed"&&step!==campaign.review.step){fields[key]="";continue}
          fields[key]=form.get(key).trim();
        }
      }
      await save("campaign",{campaign:{operation,step,fields,reason}});
    }
let declineWindow;
    function declineReason(subject,practice,mailTest=false){
      if(declineWindow)return Promise.resolve(null);
      return new Promise(resolve=>{
        const dialog=document.createElement("dialog");
        declineWindow=dialog;
        dialog.setAttribute("aria-labelledby","decline-heading");
        dialog.style.cssText="box-sizing:border-box;width:min(94vw,500px);max-height:90dvh;overflow:auto;overflow-wrap:anywhere;border:1px solid #aac2d1;border-radius:12px;padding:18px;background:#fff;color:#18344d;font:16px/1.45 Arial,sans-serif";
        dialog.innerHTML='<strong style="color:#a13b12"></strong><h2 id="decline-heading" style="font:600 22px/1.2 Arial;margin:8px 0">Decline access?</h2><p></p>'+
          '<label for="decline-text">Reason (optional)</label><textarea id="decline-text" rows="4" maxlength="1000" autocomplete="off" aria-describedby="decline-help" style="display:block;box-sizing:border-box;width:100%;font:inherit;padding:8px;border:1px solid #51718a;border-radius:5px"></textarea>'+
          '<p id="decline-help" style="font-size:15px"></p><span role="alert"></span>'+
          '<footer style="display:flex;flex-wrap:wrap;gap:8px"><button type="button" autofocus>Cancel</button><button type="button">Confirm decline</button></footer>';
        dialog.querySelector("strong").textContent=practice?"SalCAPA™ · Practice only":"Discussion Board Access Requests";
        dialog.querySelector("p").textContent=subject;
        dialog.querySelector("#decline-help").textContent=(practice?"Practice only. Nothing goes to Wix.":"The applicant will see your reason. Leave out private details.")+" Leave blank to omit it. Up to 1,000 characters.";
        const field=dialog.querySelector("textarea"),[cancel,accept]=dialog.querySelectorAll("button");
        for(const b of [cancel,accept])b.style.cssText="min-height:44px;padding:8px 12px;border:1px solid #24597a;border-radius:6px;font:600 16px Arial;background:"+(b===accept?"#164d75;color:white":"white;color:#164d75");
        if(mailTest){
          dialog.querySelector("strong").textContent="TEST ONLY · Fictional applicant";
          dialog.querySelector("h2").textContent="Decline the test request?";
          dialog.querySelector("label").firstChild.textContent="Reason for this test";
          dialog.querySelector("#decline-help").textContent="Use a fictional reason only. This sends one email to your signed-in address. No Wix membership changes.";
          accept.textContent="Decline and email me";
        }
        let result=null;
        cancel.onclick=()=>dialog.close();
        accept.onclick=()=>{
          if(!dialog.open||document.hidden)return;
          const text=field.value.trim();
          if(mailTest&&!text){
            dialog.querySelector("[role=alert]").textContent="Enter a fictional reason for this email test.";
            field.focus();return;
          }
          if(/[<>\x00-\x09\x0b\x0c\x0e-\x1f\x7f]/.test(text)){
            dialog.querySelector("[role=alert]").textContent="Remove angle brackets and control characters.";
            field.focus();return;
          }
          result=text;
          dialog.close();
        };
        dialog.addEventListener("close",()=>{
          field.value="";
          dialog.remove();
          declineWindow=null;
          resolve(result);
        },{once:true});
        document.body.append(dialog);
        dialog.showModal();
      });
    }

    async function emailExercise(){
      if(!queue?.review||!queue.email_exercise||deciding||!active()||document.hidden)return;
      const reason=await declineReason("Practice board · Your own account",true,true);
      if(!reason||!active()||document.hidden||!queue?.review||!queue.email_exercise||deciding)return;
      deciding=true;
      queue.email_exercise=false;
      boardMessage="Submitting one test email…";
      boardPanel();
      try{
        const reply=await api(endpoint+"/board-requests/practice-email",{method:"POST",cache:"no-store",
          body:JSON.stringify({action:"decline-fictional-request",reason})});
        if(reply?.submitted!==true)throw Error();
        boardMessage="Practice decline submitted. Check your inbox for TEST ONLY. No Wix membership changed.";
      }catch{
        boardMessage="Test email unconfirmed. Check your inbox before taking any other action.";
      }finally{
        deciding=false;
        if(active()&&!document.hidden)boardPanel();
      }
    }
    function practiceRequests(){
      const modal=document.createElement("dialog");
      modal.setAttribute("aria-labelledby","practice-heading");
      modal.style.cssText="box-sizing:border-box;width:min(94vw,510px);max-height:90dvh;overflow:auto;border:1px solid #aac2d1;border-radius:12px;padding:18px;background:#fff;color:#18344d;font:16px/1.45 Arial,sans-serif";
      modal.innerHTML='<strong style="color:#a13b12">SalCAPA™ · Practice only</strong><h2 id="practice-heading" style="font:600 22px/1.18 Arial;margin:8px 0">Discussion Board Access Requests</h2><p>Approve one fictional request and decline the other. Nothing is sent to Wix. Closing this window clears your practice decisions.</p><div></div><p role="status"></p><footer></footer>';
      const cards=modal.querySelector("div"),status=modal.querySelector("p[role]"),foot=modal.querySelector("footer");
      function control(parent,label,action,primary=false){
        const b=document.createElement("button");
        b.type="button";
        b.textContent=label;
        b.style.cssText="min-height:44px;margin:5px 6px 0 0;padding:8px 12px;border:1px solid #24597a;border-radius:6px;font:600 16px Arial;background:"+(primary?"#164d75;color:white":"white;color:#164d75");
        b.onclick=action;
        parent.append(b);
      }
      function resetPractice(){
        cards.replaceChildren();
        status.textContent="2 practice requests pending";
        const results=[];
        for(const name of ["Test 01 · Alex Example","Test 02 · Jordan Example"]){
          const card=document.createElement("section"),title=document.createElement("strong"),actions=document.createElement("div");
          card.style.cssText="padding:12px 0;border-top:1px solid #d2e1eb";
          title.textContent=name;
          card.append(title,actions);
          cards.append(card);
          for(const choice of ["Approve","Decline"]){
            control(actions,choice,async()=>{
              if(!modal.open||!actions.isConnected||actions.dataset.done)return;
              if(choice==="Decline"){
                if(await declineReason(name,true)===null||!modal.open||!actions.isConnected||actions.dataset.done)return;
              }else if(!confirm("Practice only. "+choice+" "+name+"? No membership will change."))return;
              actions.dataset.done="true";
              actions.textContent=choice==="Approve"?"Approved in practice":"Declined in practice";
              results.push(choice);
              status.textContent=results.length===1?"1 practice request pending":
                results[0]===results[1]?"Both choices were the same. Reset to try both actions.":"Practice complete. One approved and one declined.";
            },choice==="Approve");
          }
        }
      }
      control(foot,"Reset practice",resetPractice);
      control(foot,"Close",()=>modal.close());
      modal.addEventListener("close",()=>modal.remove(),{once:true});
      resetPractice();
      document.body.append(modal);
      modal.showModal();
      return modal;
    }
    let practiceWindow;
    // Only the Salus catalog has an approved discussion board mapping.
    const boardView=()=>org==="all"||org==="salus";
    function boardPanel(){
      if(!boardEnabled || !boardView() || window.discoveryPreview || !active() || document.hidden)return;
      const box=get("boards");
      if(!box)return;
      const previous=box.contains(document.activeElement)?document.activeElement.dataset.dl:"";
      const shared=queue?.boards.some(item=>item.topic==="all-topics");
      let count=0,missing=0;
      const choices=[];
      const lines=(queue?.boards||[]).map(item=>{
        if(!Array.isArray(item.requests)){missing++;return '<li class="dlWarning">'+esc(item.title)+' · Unable to check Wix</li>'}
        count+=item.requests.length;
        return item.requests.map(request=>{
          const n=choices.push({item,request})-1;
          const all=item.topic==="all-topics";
          const actions=queue.review&&request.ticket
            ? '<div class="dlLine">'+button("allow:"+n,all?"Approve all topics":"Approve one topic",true)+button("deny:"+n,"Decline")+'</div>'
            : '<small>'+(queue.review?'Check the previous decision in Wix':'Review only')+'</small>';
          const name=all?"All current Salus discussion boards":item.title;
          return '<li><div><strong>'+esc(name)+'</strong><br><small>Wix member ID · '+esc(request.member)+'</small></div>'+actions+'</li>';
        }).join("");
      }).join("");
      const label=!queue?"Awaiting Wix":missing===queue.boards.length?"No boards verified":
        (missing?"At least ":"")+count+" pending · "+(missing?"Check incomplete":"All topics checked");
      const help=shared&&missing?"Refresh to check every topic before approving access to all Salus boards.":
        shared?"Check the member ID. Each request covers either all current Salus topics or the one board named below.":
        "Check the member ID. Each request covers only the named Salus board.";
      box.innerHTML='<div class="dlHeader"><h2>Salus discussion access</h2><div class="dlLine">'+button("queue",expanded?"Hide requests":"Review requests")+
        (queue?.review&&queue.email_exercise&&!deciding?button("mailtest","Decline a test request by email"):"")+
          button("sync","Refresh")+(queue?.review?button("practice","Practice with two requests"):"")+'</div></div><div class="dlFine" role="status">'+esc(label)+(queue?" · "+esc(fmt(queue.checked*1000)):"")+
        (loading?" · Checking…":"")+'</div><div class="dlWarning" role="status">'+esc(boardMessage)+'</div>'+
        (expanded&&queue&&lines?'<p class="dlFine">'+esc(help)+'</p><ul>'+lines+'</ul>':'');
      box.querySelectorAll("button").forEach(b=>{
        const [a,k]=b.dataset.dl.split(":");
        if(a==="queue")b.setAttribute("aria-expanded",String(expanded));
        b.disabled=deciding||loading&&a!=="queue";
        if(a==="allow"||a==="deny"){
          const choice=choices[Number(k)];
          const all=choice.item.topic==="all-topics";
          if(all&&missing&&a==="allow")b.disabled=true;
          const label=all?"all current Salus boards":choice.item.title;
          b.setAttribute("aria-label",b.textContent+" · "+label+" · "+choice.request.member);
          b.onclick=e=>{e.stopPropagation();decide(choice,a==="allow"?"approve":"reject")};
        }else b.onclick=e=>{
          e.stopPropagation();
          if(a==="mailtest"){emailExercise();return}
          if(a==="practice"&&active()&&queue?.review&&!document.hidden){practiceWindow=practiceRequests();return}
            if(a==="queue"){expanded=!expanded;boardPanel()}else pull();
        };
      });
      // Refreshing the list must never put keyboard focus on a different member's action.
      if(previous){
        const key=previous==="sync"&&!loading?"sync":"queue";
        box.querySelector('[data-dl="'+key+'"]:enabled')?.focus({preventScroll:true});
      }
    }
    function stopBoards(){
      declineWindow?.close();
      practiceWindow?.close();practiceWindow=null;
      clearInterval(timer);timer=null;boardSeq++;queue=null;loading=false;expanded=false;boardMessage="";
      document.removeEventListener("visibilitychange",visibility);
      window.removeEventListener("pagehide",hide);
      window.removeEventListener("pageshow",visibility);
      if(generation===token){
        get("boards")?.replaceChildren();
        globalThis.SalusBoardAlert?.queue(null);
      }
    }
    function hide(){
      declineWindow?.close();
      practiceWindow?.close();practiceWindow=null;
      boardSeq++;queue=null;loading=false;expanded=false;boardMessage="";
      get("boards")?.replaceChildren();
    }
    function visibility(){
      if(!active()||!boardEnabled)return stopBoards();
      if(document.hidden)hide();else pull();
    }
    async function pull(){
      if(!active()||!boardEnabled||!boardView()||document.hidden||deciding||loading||declineWindow?.open)return;
      loading=true;
      const seq=++boardSeq;
      boardPanel();
      try{
        const data=await api(endpoint+"/board-requests/sync",{method:"POST",body:"{}",cache:"no-store"});
        if(seq!==boardSeq||!active()||document.hidden)return;
        if(!Array.isArray(data?.boards)||data.boards.length!==data.expected)throw Error();
        const keys=data.boards.map(x=>x.topic);
        if(!keys.some(k=>k!=="all-topics")||keys.some(k=>typeof k!=="string"||!k)||
           new Set(keys).size!==keys.length)throw Error();
        queue=data;
        const checked=data.boards.filter(item=>Array.isArray(item.requests));
        globalThis.SalusBoardAlert?.queue(data.review===true?{
          expected:data.expected,checked:checked.length,
          pending:checked.length?checked.reduce((n,item)=>n+item.requests.length,0):null
        }:null);
        if(boardMessage===offline)boardMessage="";
      }catch(e){
        if(seq!==boardSeq||!active())return;
        queue=null;boardMessage=offline;
        globalThis.SalusBoardAlert?.queue(null);
        if([401,403].includes(e.status)){stopBoards();error(e)}
      }finally{
        if(seq===boardSeq){loading=false;boardPanel()}
      }
    }
    async function decide({item,request},decision){
      if(!active()||!boardView()||document.hidden||deciding||loading||!queue?.review||!request.ticket||
          !queue.boards.includes(item)||!item.requests.includes(request))return;
      const expectedTopics=queue.boards.filter(b=>b.topic!=="all-topics").length;
      const all=item.topic==="all-topics";
      if(all&&decision==="approve"&&queue.boards.some(b=>!Array.isArray(b.requests)))return;
      const subject=(all?"All current Salus discussion boards":item.title)+"\nWix member ID · "+request.member;
      const question=all?"Approve access to all current Salus discussion boards? Private profiles may receive invitations.":"Approve access to this Salus discussion board only?";
      const reason=decision==="reject"?await declineReason(subject,false):"";
      if(reason===null||(decision==="approve"&&!confirm(question+"\n\n"+subject))||!active()||document.hidden||
          !boardView()||deciding||loading||!queue?.review||!queue.boards.includes(item)||!item.requests.includes(request))return;
      deciding=true;boardMessage="Confirming with Wix…";boardPanel();
      try{
        const reply=await api(endpoint+"/board-requests/decide",{method:"POST",cache:"no-store",
          body:JSON.stringify({topic:item.topic,member:request.member,ticket:request.ticket,decision,...(item.topic==="all-topics"?{all_topics:true}:{}),...(reason?{reason}:{})})});
        if(reply.topic!==item.topic||reply.status!==(decision==="approve"?"APPROVED":"REJECTED"))throw Error();
        boardMessage=(decision==="approve"?"Approved":"Declined")+" · "+item.title+" · Verified in Wix";
        if(item.topic==="all-topics"&&decision==="approve"){
          const count=reply.coverage?.verified;
          const missing=reply.coverage?.unconfirmed;
          boardMessage=expectedTopics>0&&count===expectedTopics&&Array.isArray(missing)&&missing.length===0
            ?"Access verified for all topics.":"Access incomplete or unconfirmed. Check pending invitations and exceptions in Wix.";
        }
      }catch(e){
        if([401,403].includes(e.status)){stopBoards();error(e);return}
        boardMessage=e.status===409?"Request changed. Review the current queue.":"Decision unconfirmed. Check Wix before acting again.";
      }finally{
        queue=null;deciding=false;
        if(active()&&!document.hidden)await pull();
      }
    }
    function startBoards(){
      if(!boardEnabled||!boardView()||window.discoveryPreview||timer)return;
      document.addEventListener("visibilitychange",visibility);
      window.addEventListener("pagehide",hide);
      window.addEventListener("pageshow",visibility);
      timer=setInterval(()=>{if(!active())stopBoards();else pull()},60000);
      cleanupBoards=stopBoards;
      pull();
    }
    function draw(message="",focus=false){
      if(!active())return;
      root.innerHTML=`<div class="dlDesk"><div class="dlHeader"><div><h1>Discovery Library</h1><p>Flywheel · SalCAPA™ staff view</p></div>
        <div class="dlLine">${button("suggest","Record suggestion")}${button("new","Add topic",true)}</div></div>
        ${organizationBar()}
        <div class="dlNotice"><div><strong>Private workspace</strong> · ${window.discoveryPreview?"Test with public examples only. Saves stay on this computer.":"Drafts stay in SalCAPA™."} ${boardEnabled?"Editing a topic never grants discussion board access.":"Wix and board access stay unchanged."}</div>${button("reload","Reload")}</div>
        ${boardEnabled&&boardView()?'<section class="dlBoard" id="dl-boards" aria-label="Salus discussion access"></section>':""}
        <div id="dl-msg" role="status" aria-live="polite">${esc(message)}</div>
        <div class="dlGrid"><div class="dlRail"><h2>Library topics</h2><label>Search<input id="dl-search" type="search" placeholder="Topics or resources" value="${esc(query)}"></label>
        <label>Stage<select id="dl-filter"><option value="">All topics (${scoped().length})</option>${Object.entries(labels).map(([v,l])=>`<option value="${v}" ${v===filter?"selected":""}>${l} (${scoped().filter(t=>t.status===v).length})</option>`).join("")}</select></label>
        <div id="dl-list">${cards()}</div></div><section class="dlDetail">${mode==="edit"?editor():mode==="history"?`<div class="dlHistory"><h2 id="dl-title" tabindex="-1">Version history</h2>${button("cancel","Back to topic")} ${history.map((r,i)=>`<details><summary>${r.revision?"Version "+r.revision+" · "+fmt(r.recorded_at):"Original Wix reference"} · ${labels[r.status]}</summary>${i?button("restore:"+r.revision,"Restore as a draft"):""}${read(r,true).replace('id="dl-title"','')}</details>`).join("")}</div>`:read(row)}</section></div></div>`;
      if(mode==="campaign"){
        root.querySelector(".dlDetail").innerHTML=campaignPanel();
        if(production&&get("auto"))showProduction(production);
        const nav=get("wheel");
        if(nav)nav.onkeydown=e=>{
          if(e.target.tagName.toLowerCase()==="g"&&["Enter"," "].includes(e.key)){
            e.preventDefault();if(!e.repeat)act(e);
          }
        };
        get("campaign").oninput=e=>{if(!e?.target?.closest?.(".dlWork"))dirty=true};
        const target=get("campaign").querySelector?.("[data-work-target]");
        if(target)target.onchange=()=>{
          const panel=target.closest(".dlWork");delete panel.dataset.version;delete panel.dataset.state;
          const whole=target.value==="step", scope=panel.querySelector("#dl-work-scope");
          scope.querySelector("strong").textContent=whole?"Whole step":"One question · Private";
          scope.querySelector("span").textContent=whole?stageName[campaign.review.step]:target.selectedOptions[0].textContent;
          const publish=panel.querySelector('[data-dl="work-publish:step"]');
          publish.disabled=true;publish.textContent=whole?"Publish":"File privately";
          panel.querySelector(".dlWorkStatus").replaceChildren();
        };
        get("campaign").onsubmit=submitCampaign;
      }else campaign=null;
      if(campaignEnabled && row && !row.planning && ["read","campaign"].includes(mode) && !window.discoveryPreview){
        const selectedRow=row;
        window.SalusConnectedReview?.(root.querySelector(".dlDetail"),row,
          ()=>active()&&row===selectedRow&&!busy&&!dirty,fmt,mode==="campaign"?"Flywheel":"Discovery Library");
      }
      get("search").oninput=e=>{query=e.target.value;get("list").innerHTML=cards()};
      get("filter").onchange=e=>{filter=e.target.value;get("list").innerHTML=cards()};
      const selected=get("list").querySelector('button[aria-pressed="true"]');if(selected&&get("list").scrollWidth>get("list").clientWidth)get("list").scrollLeft=selected.offsetLeft-get("list").offsetLeft;
      if(mode==="edit"){
        get("form").oninput=e=>{dirty=true;if(e.target.type!=="checkbox")clearChecks()};
        get("form").onsubmit=submit;
      }
      root.querySelector(".dlDesk").onclick=act;
      boardPanel();
      if(focus&&get("title")){
        get("title").focus({preventScroll:true});
        if(mode==="campaign")(message&&get("msg")||get("campaign")?.parentElement)?.scrollIntoView?.({block:"start"});
        if(topicReturn||innerWidth<800&&mode!=="campaign")get("title").scrollIntoView?.({block:"start"});
      }
    }
    function clearChecks(){root.querySelectorAll(".dlChecks input").forEach(x=>x.checked=false)}
    async function refresh(key,message,keepCampaign=false){
      const result=await currentRead(endpoint);
      if(!result||!active()||dirty)return;
      updateChannels(result);
      rows=result.topics;
      // Old servers and disabled deployments omit the capability.
      campaignEnabled=result.campaign_enabled===true;
      boardEnabled=result.board_requests_enabled===true&&!window.discoveryPreview;
      if(!boardEnabled&&timer)stopBoards();
      if(key&&!scoped().some(t=>t.key===key)&&rows.some(t=>t.key===key))org="all";
      row=scoped().find(r=>r.key===key)||scoped()[0];
      mode="read";dirty=false;newIdea=false;history=[];
      if(campaignEnabled&&keepCampaign&&row?.key===key)return openCampaign(message,typeof keepCampaign==="string"?keepCampaign:"");
      draw(message,!!key);
      startBoards();
    }
    async function save(action,extra={}){
      if(!active()||busy)return;
      busy=true;
      ++intent;
      const buttons=[...root.querySelectorAll("button, input, select, textarea")];buttons.forEach(x=>x.disabled=true);
      let saved;
      try{
        const result=await api(endpoint,{method:"POST",body:JSON.stringify({key:row?.key||"",revision:row?.revision||0,action,...extra})});
        if(!active())return;
        saved=result;
        filter="";query="";dirty=false;
        const receipt=action==="campaign"?"Private review saved":labels[result.status]+" saved";
        const after=action==="campaign"?(["prepare","annotate"].includes(extra.campaign.operation)?extra.campaign.step:true):
          action==="save"&&(topicReturn||extra.workspace)?true:false;
        if(extra.workspace)org=extra.workspace;
        topicReturn="";
        await refresh(result.key,receipt+" · Version "+result.revision+". Wix is unchanged.",after);
      }catch(e){
        if(!saved||!active()||[401,403].includes(e.status))error(e);
        else{
          // A confirmed write followed by a failed read must never invite a second write.
          root.innerHTML=`<div class="dlDesk"><p role="status">Version ${esc(saved.revision)} saved. Reload to see the current review.</p>${button("retry","Reload")}</div>`;
          root.querySelector('[data-dl="retry"]').onclick=()=>{if(active())open()};
        }
      }finally{buttons.forEach(x=>x.disabled=false);busy=false}
    }
    async function submit(e){
      e.preventDefault();
      const f=new FormData(e.target);
      const content=Object.fromEntries(["title","category","summary","question"].map(k=>[k,f.get(k).trim()]));
      for(const k of ["rights","accessible","privacy"])content[k]=f.has(k);
      content.resources=[...e.target.querySelectorAll("#dl-media fieldset")].map(el=>Object.fromEntries(["kind","label","url","description"].map(k=>[k,el.querySelector(`[name="${k}"]`).value.trim()])));
      const workspace=f.get("workspace");
      if(!row&&!newIdea&&planningChannels.has(workspace))await save("save",{content,workspace});
      else await save(newIdea?"suggestion":"save",{content});
    }
    async function act(e){
      const b=e.target.closest("[data-dl]");if(!b||busy||deciding||!active())return;
      const [a,k]=b.dataset.dl.split(":");
      if(a==="produce")return produce(k);
      if(a==="team")return assignRoles(k);
      if(a==="episode"||a==="room")return meeting(a,k);
      if(runningCycle){note("Pause production or wait for this action to finish.",true);return}
      if(a.startsWith("work-"))return workAction(b,a.slice(5),k);
      if(["up","down","remove","add"].includes(a)){
        const fs=b.closest("fieldset");
        if(a==="add"){get("media").insertAdjacentHTML("afterbegin",media({kind:"Video",url:"",label:"",description:""}));get("media").querySelector("select").focus()}
        if(a==="up"&&fs.previousElementSibling)fs.previousElementSibling.before(fs);
        if(a==="down"&&fs.nextElementSibling)fs.nextElementSibling.after(fs);
        if(a==="remove")fs.remove();
        clearChecks();dirty=true;return;
      }
      if(mode==="campaign"){
        if(get("campaign").querySelector?.(".dlWork[data-running]")?.dataset?.running){
          note("Wait for the draft status before leaving this step.",true);return;
        }
        if(a==="notes"){
          get("fields")?.querySelector?.("fieldset :is(input,select,textarea):enabled")?.focus?.();return;
        }
        if(a==="wheel"){
          get("wheel")?.querySelector?.('li [aria-pressed="true"]')?.focus?.();
          get("wheel")?.scrollIntoView?.({block:"nearest"});return;
        }
        if(a==="stage"){
          if(campaign.review.sequence!=="editorial"||!Object.hasOwn(campaign.steps,k))return;
          if(k!==selectedStep()){
            if(dirty){
              const banner=get("switch");
              switchPending=k;
              banner.querySelector("span").textContent="Unsaved notes here. Save them before opening "+stepShort[k]+", or discard the edits.";
              banner.hidden=false;
              banner.querySelector("button").focus();return;
            }
            ++intent;viewStep=k;draw();
          }
          get("stage-title")?.focus?.({preventScroll:true});
          get("fields")?.scrollIntoView?.({block:"start"});return;
        }
        if(a==="stay"||a==="drop"){
          const pending=switchPending;switchPending="";
          if(!pending||!Object.hasOwn(campaign.steps,pending))return;
          if(a==="drop"){++intent;dirty=false;viewStep=pending;draw()}
          else get("switch").hidden=true;
          get("stage-title")?.focus?.();return;
        }
      }
      if(dirty&&!confirm("Discard unsaved edits?"))return;
      ++intent;dirty=false;
      const back=topicReturn;topicReturn="";switchPending="";
      if(a==="topic-edit"&&mode==="campaign"){
        topicReturn=selectedStep();mode="edit";newIdea=false;draw("",true);return;
      }
      try{
        if(a==="cancel"&&mode==="edit"&&back){
          mode="read";draw();return await openCampaign("",back);
        }
        if(a==="org"&&organizations.has(k)){
          if(deciding||declineWindow?.open)return;
          if(k!==org&&boardEnabled&&k!=="salus"&&k!=="all")stopBoards();
          org=k;filter=query="";mode="read";history=[];newIdea=false;
          row=scoped().find(t=>t.key===row?.key)||scoped()[0];
          draw("",false);
          startBoards();
          root.querySelector(".dlOrgs [aria-pressed=true]")?.focus({preventScroll:true});
          return;
        }
        if(a==="reload")return await refresh(row?.key,"Library refreshed.");
        if(a==="topic-start"&&row?.production)return await openCampaign("","",true);
        if(a==="campaign")return await openCampaign();
        if(a==="pick"){row=scoped().find(r=>r.key===k);mode="read"}
        else if(["edit","new","suggest"].includes(a)){if(a!=="edit")row=null;newIdea=a==="suggest";mode="edit"}
        else if(a==="cancel"){mode="read";row=row||scoped()[0]}
        else if(a==="history"){const requested=row.key;const r=await currentRead(endpoint+"?key="+encodeURIComponent(requested));if(!r||!active()||requested!==row?.key||mode!=="read"||dirty)return;history=r.history;mode="history"}
        else if(a==="restore")return await save(a,{previous:Number(k)});
        else if(["draft","review","ready","archived"].includes(a))return await save(a);
        draw("",true);
      }catch(err){error(err)}
    }
    try{await refresh()}catch(e){error(e)}
  }
  return {open,navigation,allowed};
})();
