window.SalusDiscovery = (function(){
  "use strict";
  let generation=0,cleanupBoards=()=>{};
  const labels={public:"Wix reference",suggestion:"Suggestion",draft:"Draft",review:"In review",ready:"Ready for Wix",archived:"Archived draft"};
  const kinds=["Video","Photo","Document","Map","Audio","Article","Other"];
  function allowed(){return !isProtectedMember()&&currentRole==="System Administrator"&&accessState?.role===currentRole&&accessState?.auth_mode==="oidc"&&accessState?.clearance==="Highly Sensitive"}
  function navigation(){
    if(!allowed()||currentView!=="discovery")cleanupBoards();
    if(!allowed())globalThis.SalusBoardAlert?.stop();
    const item=document.querySelector('#nav [data-view="discovery"]');
    if(!allowed()&&currentView==="discovery"){generation++;document.getElementById('content')?.replaceChildren()}
    if(!item)return;
    item.hidden=!allowed();
    item.style.display=item.hidden?"none":"";
  }
  async function open(){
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
    let campaign,campaignEnabled=false,intent=0;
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
    const params=new URLSearchParams(window.location?.search||"");
    let org=params.get("view")==="discovery"&&organizations.has(params.get("org"))?params.get("org"):"all";
    // Only reviewed catalog keys have a public attribution. Never classify drafts by text.
    const scoped=()=>rows.filter(r=>org==="all"||(r.live&&r.organization===org));
    function organizationBar(){
      const label=organizations.get(org);
      const buttons=[...organizations].map(([id,name])=>
        `<button type="button" data-dl="org:${id}" aria-pressed="${org===id}">${name}</button>`).join("");
      const publicUrl="https://www.salus.solutions/discoverylibrary-old"+(org==="all"?"":"?org="+org)+"#salus-discovery";
      return `<section class="dlOrgs" aria-label="Organization"><div role="group" aria-label="Choose an organization">${buttons}</div>
        <div class="dlLinks">${link(publicUrl,label+" · Public library")}
        ${!window.discoveryPreview&&window.SalusPrograms?.allowed()?link("/?view=programs&org="+org,"Programs and newsletters"):""}</div>
        <p class="dlFine">Choose a topic to open its discussion or Campaign Flywheel when available. Organization filters do not change access.</p></section>`;
    }
    function cards(){
      const visible=scoped().filter(r=>(!filter||r.status===filter)&&[r.content.title,r.content.category,r.content.summary,...r.content.resources.map(m=>m.label)].join(' ').toLowerCase().includes(query.toLowerCase()));
      return visible.map(r=>`<button data-dl="pick:${r.key}" type="button" aria-pressed="${r.key===row?.key}"><strong>${esc(r.content.title)}</strong><small>${esc(r.content.category)}${r.status==="public"?"":" · "+labels[r.status]}</small></button>`).join("")||'<p>No matching topics. Change the filter or search.</p>';
    }
    const resources=items=>items.map(m=>`<li><small>${esc(m.kind)}</small><div>${link(m.url,m.label)}${m.description?`<p>${esc(m.description)}</p>`:""}</div></li>`).join("")||'<li>No resources yet.</li>';
    function read(r,preview=false){
      if(!r)return `<h2 tabindex="-1" id="dl-title">${organizations.get(org)}</h2><p>No topics are assigned here yet. A discussion and Campaign Flywheel need a topic. Use All organizations to review unassigned drafts.</p>`;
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
          ${r.revision&&!["archived","public"].includes(r.status)?button("archived","Archive draft"):""}
          ${campaignEnabled&&r.status!=="archived"?button("campaign","Campaign Flywheel"):""}</div>
          ${r.revision&&r.status!=="public"?`<p class="dlFine">Checks complete · ${["rights","accessible","privacy"].filter(k=>t[k]).length} of 3${r.status==="ready"?" · Awaiting separate publication approval.":""}</p>`:""}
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
        ${campaignEnabled&&row?'<p class="dlFine">Changing or restoring the source starts a fresh campaign review. Previous revisions remain on record.</p>':""}
        ${field("title","Topic title",t.title,120,true)}${field("category","Category",t.category,65,true)}
        ${field("summary","Short summary",t.summary,400,false,true)}${field("question","Discussion question",t.question,260,newIdea,true)}
        ${newIdea?"":`<div class="dlLine"><h3>Media and resources</h3>${button("add","Add resource")}</div><div id="dl-media">${t.resources.map(media).join("")}</div>
          <fieldset class="dlChecks"><legend>Before review</legend>${[["rights","Rights and sources verified"],["accessible","Captions and accessible alternatives checked"],["privacy","Public content and privacy reviewed"]].map(([k,v])=>`<label><input name="${k}" type="checkbox" ${t[k]?"checked":""}> ${v}</label>`).join("")}</fieldset>`}
        <div class="dlLine dlSave"><button type="submit" class="dlPrimary">${newIdea?"Save suggestion":"Save draft"}</button>${button("cancel","Cancel")}</div></form>`;
    }
    const stageName={intro:"Topic introduction or alert",interview:"Podcast with one subject matter expert",
      paper:"White paper",board:"Topic board discussion",panel:"Expert panel podcast",after_action:"After-action report",brief:"Audience and decision",conversation:"Evidence for a deeper look",format:"One optional format",
      podcast:"Podcast review",perspectives:"Other perspectives",research:"Check the evidence",service:"Voluntary next step",
      lessons:"Results and contrary evidence",next:"Evidence for another turn"};
    function wheel(){
      const {review}=campaign;
      const stagesByStep=review.sequence==="editorial"?Object.keys(campaign.steps).map(k=>[k]):[["brief"],["conversation"],["format","podcast"],["perspectives","research"],["service"],["lessons"],["next"]];
      const labels=review.sequence==="editorial"?campaign.views.Flywheel:["Identify the question","Discuss the topic","Choose a format","Check perspectives and evidence","Consider a service or product","Record results and lessons","Choose the next question"];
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
        <label for="dl-work-target">Choose the whole step or one question</label>
        <select id="dl-work-target" data-work-target aria-describedby="dl-work-kind dl-work-subject">
          <option value="step">Whole step</option>${Object.entries(campaign.steps[campaign.review.step][2]).map(([k,v])=>`<option value="${esc(k)}">${esc(v)}</option>`).join("")}
        </select>
        <div class="dlWorkActions">
          <output for="dl-work-target" id="dl-work-scope" aria-live="polite" aria-atomic="true">
            <strong id="dl-work-kind">Whole step</strong><span id="dl-work-subject">${esc(label)}</span>
          </output>
          <div class="dlLine" role="group" aria-labelledby="dl-work-kind dl-work-subject">${button("work-run:"+key,"Run with ChatGPT")}${button("work-read:"+key,"Review and approve")}<button type="button" data-dl="work-publish:step" disabled>Publish</button></div>
        </div>
        <div class="dlWorkStatus" role="status"></div></section>`;
    }
    async function workAction(b,op,key){
      const panel=b.closest(".dlWork"),source=row,review=campaign?.review;
      key=panel?.querySelector("[data-work-target]")?.value;
      if(!panel||!key||mode!=="campaign"||!campaign.work_enabled||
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
        const labels={empty:"No draft yet. Run with ChatGPT to begin.",running:"Work is in progress. Reopen review for status.",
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
      }catch(e){if(valid()){delete panel.dataset.version;out.textContent="This action could not be confirmed. Check the review status before trying again."}}
      finally{delete panel.dataset.running;panel.querySelector("select").disabled=false}
    }
    function campaignPanel(){
      const {review,steps,options,prior}=campaign;
      const step=review.step,answers={...review.notes[step],...(["lessons","after_action"].includes(review.step)?review.outcome_counts:{})};
      const inputs=Object.entries(steps[step][2]).map(([key,label])=>{
        const value=answers[key]||"";
        if(["comprehension_count","voluntary_count"].includes(key))return field(key,label,value,24);
        if(!options[key])return field(key,label,value,420,false,true);
        const choices=options[key].map(o=>`<option${o===value?" selected":""}>${esc(o)}</option>`).join("");
        return `<label>${esc(label)}<select name="${key}"><option value="">Select an option</option>${choices}</select></label>`;
      }).join("");
      const action=(op,text,primary=false)=>`<button type="submit" name="operation" value="${op}" class="${primary?"dlPrimary":""}">${text}</button>`;
      const controls=review.closed?`<p>Turn complete. The next question is saved for separate consideration.</p>${action("new_turn","Start next campaign review")}`
        :review.parked?`<p>Parked · ${esc(review.parked)}</p>${action("resume","Resume this review")}`
        :`<fieldset><legend>${esc(stageName[step])}</legend>
          ${["conversation","next"].includes(step)?"<p>Give evidence for all five reasons. Park the topic if any reason is missing.</p>":""}
          ${step==="format"?"<p>A podcast uses the single deeper treatment. You can also choose no deep dive.</p>":""}
          ${["lessons","after_action"].includes(step)?"<p>For the optional counts, enter a numerator / denominator or Unmeasured. Use only totals supplied for review. Keep responses and identities out of the Flywheel.</p>":""}
          ${campaign.work_enabled?'<p class="dlFine">'+esc(organizations.get(row.organization))+' · ChatGPT uses the public topic. Your private notes stay here. Only a reviewed step can go to the library.</p>':""}
          ${workActions("step",stageName[step])}${inputs}</fieldset><div class="dlLine">${action("save","Save progress")}${action("advance",["next","after_action"].includes(step)?"Complete this turn":"Advance review",true)}</div>
          <details><summary>Park this topic</summary>${field("parkReason","Reason for pausing", "",260)}${action("park","Save and park")}</details>`;
      return `<form id="dl-campaign" class="dlCampaign">
        <div class="dlLine"><small>${esc(organizations.get(row.organization)||"Unassigned")} · Turn ${review.turn} · ${row.revision?"Revision "+row.revision:"Original topic"}</small>${button("cancel","Back to topic")}</div>
        <h2 id="dl-title" tabindex="-1">${esc(row.content.title)}</h2>
        <p>${esc(review.question||"Campaign Flywheel")}</p>
        <div id="dl-wheel">${wheel()}</div>
        <p class="dlFine">Keep personal details out of this review. Saving progress does not publish your work.</p>
        ${controls}${privateNotes(review,"Saved evidence for this turn")}
        ${prior.map(r=>privateNotes(r.review,"Earlier turn · revision "+r.revision)).join("")}
      </form>`;
    }
    async function openCampaign(message=""){
      if(!campaignEnabled||mode!=="read"||dirty||!row||row.status==="archived")return;
      const selected=row;
      const result=await currentRead(endpoint+"/campaign?key="+encodeURIComponent(selected.key)+"&revision="+selected.revision);
      if(!result||!active()||row!==selected||mode!=="read"||dirty)return;
      campaign=result;mode="campaign";dirty=false;
      draw(message,true);
    }
    async function submitCampaign(e){
      e.preventDefault();
      if(!campaignEnabled||mode!=="campaign"||!e.submitter||!active()||busy)return;
      const operation=e.submitter.value,form=new FormData(e.target),reason=(form.get("parkReason")||"").trim();
      const step=campaign.review.step,fields={};
      if(operation==="park"&&!reason){note("Give a reason for parking the topic.",true);return}
      if(operation!=="park"&&reason){note("Clear the reason or choose Save and park.",true);return}
      if(!["resume","new_turn"].includes(operation)){
        for(const key of Object.keys(campaign.steps[step][2]))fields[key]=form.get(key).trim();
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
      if(campaignEnabled && row && ["read","campaign"].includes(mode) && !window.discoveryPreview){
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
      if(focus&&get("title")){get("title").focus({preventScroll:true});if(innerWidth<800)get("title").scrollIntoView({block:"start"})}
    }
    function clearChecks(){root.querySelectorAll(".dlChecks input").forEach(x=>x.checked=false)}
    async function refresh(key,message,keepCampaign=false){
      const result=await currentRead(endpoint);
      if(!result||!active()||dirty)return;
      rows=result.topics;
      // Old servers and disabled deployments omit the capability.
      campaignEnabled=result.campaign_enabled===true;
      boardEnabled=result.board_requests_enabled===true&&!window.discoveryPreview;
      if(!boardEnabled&&timer)stopBoards();
      if(key&&!scoped().some(t=>t.key===key)&&rows.some(t=>t.key===key))org="all";
      row=scoped().find(r=>r.key===key)||scoped()[0];
      mode="read";dirty=false;newIdea=false;history=[];
      if(campaignEnabled&&keepCampaign&&row?.key===key)return openCampaign(message);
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
        await refresh(result.key,receipt+" · Version "+result.revision+". Wix is unchanged.",action==="campaign");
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
      await save(newIdea?"suggestion":"save",{content});
    }
    async function act(e){
      const b=e.target.closest("[data-dl]");if(!b||busy||deciding||!active())return;
      const [a,k]=b.dataset.dl.split(":");
      if(a.startsWith("work-"))return workAction(b,a.slice(5),k);
      if(["up","down","remove","add"].includes(a)){
        const fs=b.closest("fieldset");
        if(a==="add"){get("media").insertAdjacentHTML("afterbegin",media({kind:"Video",url:"",label:"",description:""}));get("media").querySelector("select").focus()}
        if(a==="up"&&fs.previousElementSibling)fs.previousElementSibling.before(fs);
        if(a==="down"&&fs.nextElementSibling)fs.nextElementSibling.after(fs);
        if(a==="remove")fs.remove();
        clearChecks();dirty=true;return;
      }
      if(dirty&&!confirm("Discard unsaved edits?"))return;
      ++intent;dirty=false;
      try{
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
