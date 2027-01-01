/* Topic staff work is distinct from the owner's private review and release tools. */
window.SalusPodcastTeam=(()=>{
  "use strict";
  const mine="/api/staff/flywheel",team="/api/admin/discovery/campaign/team";
  const roles={lead:"Work lead",interview:"Interviewer · first podcast",panel:"Interviewer · panel"};
  const steps={intro:"Topic introduction",interview:"Interview",paper:"White paper",board:"Discussion",panel:"Panel",after_action:"After-action report"};
  const el=(tag,text="",cls="")=>{const node=document.createElement(tag);node.textContent=text;if(cls)node.className=cls;return node};
  function button(parent,title,onclick,primary=false){
    const b=el("button",title,primary?"spPrimary":"");b.type="button";b.onclick=onclick;parent.append(b);return b
  }
  const post=(url,body)=>api(url,{method:"POST",cache:"no-store",body:JSON.stringify(body)});
  const context=r=>({key:r.key,revision:r.revision,turn:r.turn,organization:r.organization});
  let modal=null,scope,prior,trigger,session;
  function clear(){
    if(modal?.isConnected){globalThis.SalusEpisode?.clear();modal.close();modal.remove()}
    modal=null
  }
  function view(name,title,active){
    clear();
    const root=modal=el("dialog","","salPodcast spMeeting"),head=el("div","","spTop");
    const body=el("div","","spMeetMain"),controls=el("div","","spButtons"),state=el("p","Loading…","spUpdate");
    const valid=()=>root.isConnected&&active();let dirty=false,busy=false;
    function exit(){
      if(!busy&&(!dirty||confirm("Discard unsaved changes?")))clear()
    }
    head.append(el("span",name));button(head,"Close",exit);
    root.setAttribute("aria-label",title);
    root.oncancel=e=>{e.preventDefault();exit()};
    root.oninput=()=>dirty=true;state.setAttribute("role","status");
    root.append(head,el("h2",title),state,body,controls);document.body.append(root);root.showModal();
    const run=async(fn,render)=>{
      if(busy||!valid())return;
      busy=true;root.setAttribute("aria-busy","true");
      const locked=[...root.querySelectorAll("button,select,textarea")];locked.forEach(n=>n.disabled=true);
      try{
        const value=await fn();
        if(!valid())return;
        dirty=false;body.replaceChildren();controls.replaceChildren();render(value);root.scrollTop=0;
      }catch(e){
        if(!valid())return;
        if([401,403].includes(e.status)){clear();return}
        state.textContent=e.status===409?"Reload this assignment. To change interviewers, the original host must first resolve any meeting and release the guest list.":e.status===422?"Check each note and leave out contact details.":"Could not verify the change. Close this panel and reopen the assignment to check.";
      }finally{
        busy=false;locked.forEach(n=>n.disabled=false);root.removeAttribute("aria-busy")
      }
    };
    return {body,state,controls,run,valid,leave:()=>!busy&&(!dirty||confirm("Discard unsaved notes?")),saved:()=>!dirty&&!busy}
  }
  function assign(topic,active,updated){
    const ui=view(topic.label+" · Assign roles",topic.title,active);
    function render(data,saved=false){
      const b=ui.body,controls={};
      ui.state.textContent=saved?"Assignments saved for this topic and cycle. No invitation was sent.":
        "Choose one person for all three roles or split the work. Only eligible staff are listed.";
      for(const [key,title] of Object.entries(roles)){
        const label=el("label",title),select=el("select");
        const people=data.people.filter(p=>p.roles.includes(key));
        for(const p of people)select.append(new Option(p.name,String(p.user)));
        if(!people.some(p=>p.user===data.roles[key]))select.prepend(new Option("Choose an eligible person",""));
        select.value=people.some(p=>p.user===data.roles[key])?String(data.roles[key]):"";
        controls[key]=select;label.append(select);b.append(label);
      }
      b.append(el("p","The work lead coordinates the six steps. Each interviewer can review guests and schedule only the assigned interview. Administration and final approval stay with the owner.","spQuiet"));
      if(data.people.length===1)b.append(el("p","No other staff account is currently authorized here.","spHint"));
      button(ui.controls,"Save assignments",()=>{
        if(Object.values(controls).some(v=>!v.value)){ui.state.textContent="Choose someone for each role.";return}
        const values=Object.fromEntries(Object.entries(controls).map(([k,v])=>[k,Number(v.value)]));
        ui.run(()=>post(team,{...context(topic),...values,action:"save",checkpoint:data.checkpoint}),v=>{
          updated(v);render(v,true);prior=null;if(!window.SalusPodcastPractice)navigation()
        })
      },true)
    }
    ui.run(()=>post(team,{...context(topic),action:"read"}),v=>{updated(v);render(v)})
  }
  function assigned(){
    const here=session;
    const ui=view("SalCAPA™ · Staff","My Flywheel work",()=>here===session&&visible());
    function show(data,chosen,desired,saved=false){
      const tasks=data.assignments||[];
      if(!tasks.length){ui.state.textContent="You have no active Flywheel assignments.";return}
      const ids=t=>JSON.stringify([t.organization,t.key,t.turn]);
      const item=tasks.find(t=>chosen&&ids(t)===ids(chosen))||tasks[0];
      ui.state.textContent=(saved?"Notes saved. ":"")+item.roles.map(k=>roles[k]).join(" · ");
      const label=el("label","Channel and topic"),select=el("select");
      for(const t of tasks)select.append(new Option(t.label+" · "+t.title,ids(t)));
      select.value=ids(item);label.append(select);ui.body.append(label);
      select.oninput=e=>e.stopPropagation();
      select.onchange=()=>{
        if(!ui.leave()){select.value=ids(item);return}
        ui.run(()=>api(mine,{cache:"no-store"}),x=>show(x,tasks.find(t=>ids(t)===select.value)))
      };
      ui.body.append(el("p",item.summary));
      const area=el("section","","spButtons"),keys=Object.keys(item.fields),step=keys.includes(desired)?desired:keys[0];
      const titles=item.style==="experience"?{...steps,interview:"Personal interview",panel:"Panel discussion"}:steps;
      for(const k of keys){
        const b=button(area,titles[k],()=>{
          if(ui.leave())ui.run(()=>api(mine,{cache:"no-store"}),x=>show(x,item,k));
        },step===k);
        b.setAttribute("aria-pressed",String(k===step))
      }
      ui.body.append(area,el("h3",titles[step]));
      if(item.roles.includes(step)){
        const host=el("div","","spButtons");
        button(host,item.planning?"Find guests":"Find guests and plan podcast",()=>{
          if(!ui.saved()){ui.state.textContent="Save your notes first.";return}
          globalThis.SalusEpisode.open({title:item.title,step,organization:item.label,perspective:item.style,
            active:ui.valid,practice:window.SalusPodcastPractice===true,
            updated:d=>{if(ui.valid()&&d?.status==="released")ui.state.textContent="Guest list archived. The owner can assign another interviewer."},
            request:params=>post(mine+"/episode",{...params,...context(item),step})})
        },true);
        if(!item.planning&&!window.SalusPodcastPractice){
          const a=el("a","Download recording room");
          a.href=mine+"/episode/room?"+new URLSearchParams({key:item.key,turn:item.turn,revision:item.revision,step});
          a.download="Salus-"+step+"-recording-room.html";host.append(a)
        }
        ui.body.append(host)
      }
      ui.body.append(el("p","Share non-identifying notes with this topic’s assigned team. Put contacts only in the private guest list.","spQuiet"));
      const values={};
      for(const [k,text] of Object.entries(item.fields[step])){
        const labelText=item.style==="experience"?({expert:"Experience to look for · no names",experts:"Perspectives to include · no names",question:"What would you like to ask the guest?"})[k]:null;
        const title=el("label",labelText||text),field=el("textarea");field.rows=3;field.maxLength=420;field.value=item.notes?.[step]?.[k]||"";
        title.append(field);ui.body.append(title);values[k]=field
      }
      button(ui.controls,"Save team notes",()=>{
        const fields=Object.fromEntries(Object.entries(values).map(([k,v])=>[k,v.value]));
        ui.run(async()=>{
          await post(mine+"/notes",{...context(item),checkpoint:item.checkpoint,step,fields});
          return api(mine,{cache:"no-store"})
        },x=>show(x,item,step,true))
      },true)
    }
    ui.run(()=>api(mine,{cache:"no-store"}),x=>show(x))
  }
  function visible(){
    return Boolean(accessState?.authenticated&&accessState?.auth_mode==="oidc"&&
      ["System Administrator","Assessment Director","Program Owner"].includes(accessState.role)&&
      !isProtectedMember()&&!window.discoveryPreview)
  }
  function navigation(){
    const current=typeof accessState==="object"?accessState:null;
    if(session!==current||!current||!visible()){
      clear();trigger?.remove();trigger=null;prior=null;session=current;scope=null
    }
    const nav=document.getElementById("nav");
    if(!nav||!current||!visible()||window.SalusPodcastPractice)return;
    if(prior===current){
      if(trigger&&!nav.contains(trigger)){
        nav.append(trigger);nav.querySelector('[data-view="discovery"]')?.after(trigger)
      }
      return
    }
    prior=current;const stamp=scope={};
    api(mine,{cache:"no-store"}).then(data=>{
      if(session!==current||scope!==stamp||!visible())return;
      trigger?.remove();trigger=null;
      const currentNav=document.getElementById("nav");
      if(data.assignments?.length&&currentNav){
        trigger=button(currentNav,"My Flywheel work",assigned);trigger.id="sal-podcast-work";
        currentNav.querySelector('[data-view="discovery"]')?.after(trigger)
      }
    }).catch(()=>{if(scope===stamp){trigger?.remove();trigger=null;prior=null}})
  }
  return {assign,assigned,clear,navigation,enabled:campaign=>campaign?.staffing===true};
})();
