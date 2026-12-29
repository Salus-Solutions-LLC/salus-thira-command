// The two editorial views share the same private topic ledger.
window.SalusConnectedReview = function (container, row, active, fmt, destination) {
  const path="/api/admin/discovery/evidence";
  const panel=document.createElement("section");
  panel.className="dlEvidence";
  panel.setAttribute("aria-label","Connected review");
  container.append(panel);
  let pending=false;
  const current=()=>panel.isConnected && active();
  const escape=value=>String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const message=text=>{panel.querySelector("[role=status]").textContent=text};
  const options=list=>list.map(x=>'<option value="'+escape(x.id)+'">'+escape(x.label)+'</option>').join("");
  const choice=(id,label,list)=>'<label>'+label+'<select required name="'+id+'"><option value="">Choose a record</option>'+options(list)+'</select></label>';
  const input=(id,label)=>'<label>'+label+'<textarea required name="'+id+'" maxlength="500"></textarea></label>';
  const action=(id,label,fields="")=>'<form data-operation="'+id+'">'+fields+'<button type="submit">'+label+'</button></form>';
  const evidence=input("evidence","Dated evidence, rights, limits and contrary findings");
  const decision=input("decision","What decision changes, and why?");
  const number=(id,label)=>'<label>'+label+'<input type="number" name="'+id+'" min="0" max="86400" required></label>';
  const header='<h3>'+escape(destination)+' · Connected review</h3><p>Use only material cleared for internal assessment. Check contributor permission and source rights each time. Keep identifying details out of notes.</p>';
  const status='<p role="status" aria-live="polite"></p>';
  panel.innerHTML=header+status+'<button type="button">Review permitted evidence</button>';
  panel.querySelector("button").onclick=()=>run(null,0);
  const issue=()=>{if(panel.isConnected)panel.innerHTML=header+status+'<button type="button">Reload review</button>';
    panel.querySelector("button").onclick=()=>run(null,0);
    message("Review unavailable or changed. Check access and reload before retrying.")};
  async function send(suffix,values){
    return api(path+suffix,{method:"POST",cache:"no-store",body:JSON.stringify({
      key:row.key,revision:row.revision,permitted:true,...values})});
  }
  async function run(form,sequence){
    if(!current()||pending)return;
    pending=true;
    message("Checking evidence and permissions…");
    try{
      if(form){
        const values=Object.fromEntries(new FormData(form));
        for(const key of ["before","after"])if(key in values)values[key]=Number(values[key]);
        await send("",{action:form.dataset.operation,sequence,...values});
      }
      if(!current())return;
      const data=await send("/read",{action:"research",sequence});
      if(current())draw(data);
    }catch(_){if(current())issue()}
    finally{pending=false}
  }
  function draw(data){
    const stage=data.stage;
    const available=data.destinations.filter(s=>s===destination&&!data.confirmed.includes(s));
    const log=data.history.map(x=>'<li>'+escape(fmt(x.at))+' · '+escape(x.action)+' · v'+Number(x.revision)+
      (x.destination?' · '+escape(x.destination):'')+
      (x.decision?'<p>'+escape(x.decision)+'</p>':'')+
      (x.evidence?'<p>'+escape(x.evidence)+'</p>':'')+
      (x.before!=null?'<p>'+Number(x.before)+' s → '+Number(x.after)+' s · '+(x.after===x.before?"unchanged":Math.abs(x.after-x.before)+(x.after<x.before?" s faster":" s slower"))+'</p>':'')+'</li>').join("");
    const first=data.history[0], last=data.history.at(-1);
    let html=header+status+'<h4>'+escape(data.question)+'</h4><p>Review status · <strong>'+escape(stage)+'</strong></p>';
    // Events are in ledger order. A later event's follow-up time cannot extend the task.
    if(first)html+='<p>Original review target · '+escape(fmt(first.due))+
      '<br>Latest action by reviewer #'+Number(last.owner)+'</p>'+
      '<p>Use the task deadline recorded at acceptance. It may be earlier.</p>';
    if(stage==="interrupted")html+='<p>Check library coverage and access, then run research again.</p>';
    if(["conflict","suspended","revision changed","withdraw"].includes(stage))
      html+='<p>Reuse stopped. Check affected decisions and correct or withdraw the guidance before a fresh review.</p>';
    if(data.source)html+='<p>'+escape(data.reference)+' · <a target="_blank" rel="noopener noreferrer" href="'+escape(data.source)+'">Check registered public source ↗</a></p><p>Linked topics · '+data.uses.map(escape).join(", ")+'</p>';
    if(log)html+='<details open><summary>Decision history</summary><ol>'+log+'</ol></details>';
    if(data.returned)html+='<p>Earlier exercise · '+escape(data.returned)+' · Review again before reuse.</p>';
    if(stage==="research"){
      if(data.sources.length && data.library.length){
        html+=action("propose","Send for independent review",
          choice("library_source","Knowledge Library",data.library)+choice("public_source","OSINT Library",data.sources)+
          '<a data-source target="_blank" rel="noopener noreferrer" hidden>Read selected public source ↗</a>'+evidence+decision);
      }else html+='<p>No eligible pair. Resolve missing evidence or permissions before proposing a change.</p>';
    }
    if(stage==="propose")html+=action("qualify","Record independent review",input("evidence","Independent corroboration, source dates and permission checks"));
    if(["qualify","exercise"].includes(stage)){
      const remaining=data.destinations.filter(name=>!data.confirmed.includes(name));
      const returned=stage==="exercise";
      html+='<h4>'+(returned?"Return the drill result":"Verify the decision")+'</h4>';
      if(remaining.length){
        html+='<p>Still to verify · '+remaining.map(escape).join(", ")+'</p>';
        if(!available.length)html+='<p>Open this topic in each remaining function. Check the dated record there before confirming.</p>';
      }else if(!returned){
        html+='<p>All four functions recorded the decision. Use Flywheel to record the next drill and its limitations.</p>';
      }else{
        html+='<p>All four functions recorded the result. Check whether the change worked before closing the task.</p>';
      }
      if(returned){
        const drill=data.history.slice().reverse().find(x=>x.action==="exercise" && x.revision===row.revision);
        if(drill && Number.isFinite(drill.before) && Number.isFinite(drill.after)){
          const change=drill.after-drill.before;
          const outcome=change===0?"Time unchanged":Math.abs(change)+(Math.abs(change)===1?" second":" seconds")+(change>0?" slower":" faster");
          html+='<p>Latest drill · '+outcome+'. '+(change>=0?"Review the cause and record a retest in the task.":"Check missed contacts and coverage before claiming improvement.")+'</p>';
        }else html+='<p>Check the original exercise record before drawing a conclusion.</p>';
      }
      html+='<p>Confirmed · '+(data.confirmed.map(escape).join(", ")||"None")+'</p>';
      if(available.length)html+=action("confirm",returned?"Confirm drill result":"Confirm decision",choice("destination","Function",available.map(id=>({id,label:id})))+input("evidence",returned?"Where did you verify the drill result and its limitations?":"Where did you verify use of this decision?"));
      else if(stage==="qualify" && data.confirmed.length===data.destinations.length && destination==="Flywheel")html+=action("exercise","Record subsequent drill",number("before","Earlier time in seconds")+number("after","Later time in seconds")+input("evidence","Drill reference, missed contacts and limitations")+decision);
    }
    if(data.source)html+='<details><summary>Report a problem</summary>'+action("conflict","Suspend for conflicting evidence",input("evidence","Reason for review"))+action("withdraw","Withdraw this source edition across linked topics",input("evidence","Authority and reason for withdrawal"))+'</details>';
    html+='<details><summary>Research queue</summary><ul>'+data.queue.map(item=>'<li>'+escape(item.title)+' · '+escape(item.status)+'</li>').join("")+'</ul></details>';
    if(data.returned_topics?.length){
      html+='<details class="dlReturned"><summary>Drill results shared with all four functions</summary>'+
        '<p>Open a topic to check the result. Record coverage, missed contacts and any retest in the original task.</p><ul>'+
        data.returned_topics.map(title=>'<li>'+escape(title)+'</li>').join("")+'</ul></details>';
    }
    if(row.status!=="archived")html+=action("research",data.sequence?"Restart research and suspend prior reuse":"Check Knowledge and OSINT libraries");
    panel.innerHTML=html;
    const select=panel.querySelector('[name="public_source"]');
    if(select)select.onchange=()=>{
      const a=panel.querySelector("[data-source]"), s=data.sources.find(x=>x.id===select.value);
      a.hidden=!s;
      if(s)a.href=s.url;else a.removeAttribute("href");
    };
    panel.querySelectorAll("form").forEach(f=>f.onsubmit=e=>{e.preventDefault();run(f,data.sequence)});
    message("Private review · No public changes");
  }
};

// Offer the same topic record from both source workspaces. Never cache selections across sessions.
window.SalusReviewTopics=function(container,destination){
  if(!window.SalusDiscovery?.allowed())return;
  const view=currentView,session=accessState;
  const host=document.createElement("section");
  host.className="dlDesk dlSource";
  const valid=()=>host.isConnected && currentView===view && session===accessState && window.SalusDiscovery.allowed();
  const btn=document.createElement("button");
  btn.type="button";
  btn.textContent=destination+" · Review topic evidence";
  host.append(btn);
  container.append(host);
  btn.onclick=async()=>{
    if(!valid())return;
    btn.disabled=true;
    try{
      const data=await api("/api/admin/discovery",{cache:"no-store"});
      if(!valid())return;
      if(!data.campaign_enabled)throw Error();
      const label=document.createElement("label"), select=document.createElement("select");
      label.textContent=destination+" · Choose a Discovery topic";
      label.append(select);
      const target=document.createElement("div");
      select.add(new Option("Select a topic",""));
      data.topics.forEach(r=>select.add(new Option(r.content.title,r.key)));
      select.onchange=()=>{
        target.replaceChildren();
        const r=data.topics.find(t=>t.key===select.value);
        if(valid() && r)window.SalusConnectedReview(target,r,valid,iso=>new Intl.DateTimeFormat("en-GB",
          {day:"2-digit",month:"short",year:"numeric",hour:"2-digit",minute:"2-digit",hourCycle:"h23",timeZone:"UTC"}).format(new Date(iso))+" UTC",destination);
      };
      host.replaceChildren(label,target);
      select.focus();
    }catch(_){if(valid()){btn.disabled=false;btn.textContent="Review unavailable · Try again"}}
  };
};
