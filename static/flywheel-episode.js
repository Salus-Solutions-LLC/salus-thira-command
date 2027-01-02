/* Staff only. No party receives the host's private notes or a SalCAPA login. */
window.SalusEpisode=(()=>{
  "use strict";
  let remove;
  const pad=n=>String(n).padStart(2,"0");
  const dateInput=d=>[d.getFullYear(),pad(d.getMonth()+1),pad(d.getDate())].join("-")+"T"+pad(d.getHours())+":"+pad(d.getMinutes());
  const fmt=v=>new Intl.DateTimeFormat("en-GB",{day:"2-digit",month:"short",year:"numeric",hour:"2-digit",minute:"2-digit",hourCycle:"h23",timeZoneName:"short"}).format(new Date(v));
  const linkOK=text=>{
    try{
      const u=new URL(text);
      return u.protocol==="https:"&&!u.port&&!u.username&&!u.password&&!u.hash&&
        ["teams.microsoft.com","teams.cloud.microsoft"].includes(u.hostname)&&
        /^\/(?:l\/meetup-join\/[A-Za-z0-9_%+./=-]+|meet\/[0-9]+)$/.test(u.pathname);
    }catch{return false}
  };
  const make=(tag,text="",cls="")=>{
    const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e
  };
  function open({step,organization,title,request,active,practice=false,perspective="expert",updated=()=>{}}){
    if(!["interview","panel"].includes(step)||!active()||remove)return;
    const panel=step==="panel",dialog=make("dialog","","salPodcast spMeeting");
    const top=make("div","","spTop"),close=make("button","Close");
    close.type="button";top.append(make("span",organization+" · "+(practice?"Practice only":"Podcast")),close);
    const heading=make("h2",title);heading.id="sp-meeting-title";
    const sub=make("p",panel?"Step 5 · Panel discussion":perspective==="experience"?"Step 2 · Personal interview":"Step 2 · Single-expert interview","spType");
    const main=make("div","","spMeetMain"),status=make("p","Checking the saved meeting…","spUpdate");
    status.setAttribute("role","status");status.setAttribute("tabindex","-1");
    const controls=make("div","","spButtons");
    dialog.setAttribute("aria-labelledby",heading.id);
    dialog.append(top,sub,heading);
    if(practice)dialog.append(make("p","Fictional exercise. Use sample addresses only. No invitations leave this page.","spHint"));
    dialog.append(status,main,controls);document.body.append(dialog);
    let busy=false,tag="",last,dirty=false,prior=null;
    const live=()=>dialog.isConnected&&active();
    function exit(force=false){
      if(!force&&(busy||dirty&&!confirm("Discard your unsaved meeting details?")))return;
      dialog.close();dialog.remove();remove=null;
    }
    remove=()=>exit(true);
    dialog.oncancel=e=>{e.preventDefault();exit()};
    close.onclick=()=>exit();
    dialog.oninput=()=>{
      dirty=true;
      if(status.textContent.startsWith("Use fictional addresses")||status.textContent.startsWith("Check addresses")||
         status.textContent.startsWith("Use two to six")||status.textContent.startsWith("Enter one valid")||
         status.textContent.startsWith("Add two to ten"))status.textContent="Check the guest list and talking points before continuing.";
    };
    dialog.showModal();
    const line=(name,value)=>{const p=make("p");p.append(make("strong",name+"  "),document.createTextNode(value));main.append(p)};
    function button(label,handler,primary=false){
      const b=make("button",label,primary?"spPrimary":"");b.type="button";b.onclick=()=>{if(!busy&&live())handler()};
      controls.append(b);
    }
    function input(parent,label,tag,value,type){
      const el=make(tag);
      if(type)el.type=type;
      el.autocomplete="off";el.spellcheck=false;el.value=value;
      const wrapper=make("label",label);wrapper.append(el);parent.append(wrapper);return el;
    }
    function dateFields(data){
      const d=new Date();d.setDate(d.getDate()+7);d.setHours(10,0,0,0);
      const section=make("div","","spMeetTime");main.append(section);
      const start=input(section,"Start in your time zone","input",dateInput(data?.start?new Date(data.start):d),"datetime-local");
      const mins=input(section,"Duration","select","");
      for(const n of [20,30,45,60,75,90])mins.append(new Option(n+" min",String(n)));
      mins.value=String(data?.minutes||(panel?60:45));
      const preview=make("p","","spQuiet");main.append(preview);
      const check=()=>{
        const date=new Date(start.value);
        const choice=Number(mins.value);
        if(!Number.isFinite(date.valueOf())||dateInput(date)!==start.value||date<=new Date()){
          preview.textContent="Choose a valid future time.";
          return;
        }
        const end=new Date(+date+choice*60000);
        preview.textContent=fmt(date)+" – "+fmt(end)+" · Guests see local time.";
        return {start:date.toISOString().replace(".000Z","Z"),minutes:choice};
      };
      start.oninput=mins.onchange=check;check();
      return ()=>{const v=check();if(!v)start.focus();return v};
    }
    function copy(plan){
      const box=make("section","","spBrief");
      box.append(make("h3",plan.subject),make("p",plan.brief));main.append(box)
    }
    let prospect=[],details,sourceData,guestDraft=[],suggestionsOpen=false,pointDraft=null;
    function action(parent,text,fn,primary=false){
      const b=make("button",text,primary?"spPrimary":"");b.type="button";
      b.onclick=()=>{if(!busy&&live())fn()};parent.append(b);return b;
    }
    function reposition(el){
      el.tabIndex=-1;el.focus({preventScroll:true});el.scrollIntoView({block:"nearest"});
    }
    function safeReference(item,box){
      const p=make("p","","spRef");
      p.append(make("span",item.source+" · "));
      let valid=false;
      try{
        const u=new URL(item.link);
        valid=u.protocol==="https:"&&!u.username&&!u.password&&!u.port&&!u.search&&!u.hash&&
              ((u.hostname==="www.salus.solutions"&&/^\/team\/[a-z0-9.'-]{2,96}$/.test(u.pathname))||
               (u.hostname==="doi.org"&&/^\/10\.[0-9]{4,9}\//.test(u.pathname)))
      }catch{}
      const ref=make(valid?"a":"span",item.reference+(valid?" ↗":""));
      if(valid){
        ref.href=item.link;ref.target="_blank";ref.rel="noreferrer noopener";
        ref.setAttribute("aria-label",item.reference+" for "+item.name+" in a new tab")
      }
      p.append(ref);box.append(p)
    }
    function shortlist(data){
      sourceData=data;prospect=data.candidates||[];
      main.replaceChildren();controls.replaceChildren();
      status.textContent=perspective==="experience"?"Find a guest who can speak from experience. The guest chooses what to share.":
        panel?"Choose two to ten guests with different perspectives.":"Choose a guest or suggest someone else.";
      const picked=make("section","","spReview");
      const checked=make("details","","spCoverage");
      const groups=data.coverage||[];
      const heading=make("div","","spSplit");
      heading.append(make("h3","Suggested guests"));
      const count=groups.filter(r=>r.status==="Checked"||r.status.startsWith("Index checked")).length;
      const toggle=make("summary","Sources checked · "+count+" of "+groups.length);
      checked.append(toggle);
      for(const b of groups){
        const label=b.status==="Checked"?b.examined+" reviewed · "+b.relevant+" relevant records":b.status;
        checked.append(make("p",b.source+" — "+label))
      }
      checked.append(make("p","Only authorized professional evidence is considered. A name in a publication does not confirm current duties, interest or availability.","spQuiet"));
      main.append(heading,checked);
      if(!prospect.length)main.append(make("p","No supported match yet. Check the source coverage or enter a guest you know.","spHint"));
      if(data.earlier?.length)main.append(make("p","The first guest is left off this list to make room for other perspectives. You can still add that guest.","spQuiet"));
      const cards=make("div","","spSuggestions");
      main.append(cards);
      function list(){
        cards.replaceChildren();
        for(const person of prospect.slice(0,suggestionsOpen?18:3)){
          const card=make("article","","spCandidate"),copy=make("div"),aside=make("div","","spChoice");
          const already=guestDraft.some(x=>x.ref===person.ref);
          copy.append(make("h4",person.name));
          if(person.institution)copy.append(make("p",person.institution,"spOrg"));
          const relevance=person.kind==="author"?"Author · ":person.kind==="credit"?"Credited in · ":"";
          copy.append(make("p",relevance+person.role));
          safeReference(person,copy);
          if(person.check_identity)copy.append(make("p","Check the identity against the source. Another record may refer to this person.","spQuiet"));
          aside.append(make("span",person.why.join(" · "),"spMatch"));
          const btn=action(aside,already?"Selected":panel?"Add to panel":"Choose",()=>{
            if(panel&&guestDraft.length>=10){status.textContent="A panel can include up to ten guests.";return}
            const value={name:person.name,email:person.email||"",ref:person.ref};
            if(panel)guestDraft.push(value);else guestDraft=[value];
            dirty=true;renderSelected();list();reposition(picked)
          });
          btn.setAttribute("aria-label",(already?"Selected ":panel?"Add to panel · ":"Choose ")+person.name);
          btn.setAttribute("aria-pressed",String(already));
          if(already)btn.disabled=true;
          card.append(copy,aside);cards.append(card)
        }
        if(prospect.length>3)action(cards,suggestionsOpen?"Show fewer suggestions":"See more suggestions",()=>{
          suggestionsOpen=!suggestionsOpen;list();reposition(cards)
        })
      }
      const nameBox=make("div","","spNominate");
      const yourName=input(nameBox,panel?"Add another guest":"Suggest another guest","input","","text");
      yourName.autocapitalize="words";yourName.maxLength=110;yourName.placeholder="Full name";
      action(nameBox,panel?"Add guest":"Use this name",()=>{
        const name=yourName.value.trim();
        if(!name||!/\S\s+\S/u.test(name)||/@|[<>]/.test(name)){
          status.textContent="Enter the guest’s name here. Add a work address in the next step.";yourName.focus();return
        }
        if(guestDraft.some(p=>p.name.toLowerCase()===name.toLowerCase())){
          status.textContent="That name is already selected. Check the list before adding another.";return
        }
        if(panel&&guestDraft.length>=10){status.textContent="A panel can include up to ten guests.";return}
        const value={name,email:"",ref:""};
        if(panel)guestDraft.push(value);else guestDraft=[value];
        yourName.value="";dirty=true;renderSelected();list();reposition(picked)
      });
      yourName.onkeydown=e=>{if(e.key==="Enter"){e.preventDefault();nameBox.querySelector("button").click()}};
      main.append(nameBox,picked);
      if(data.related?.length){
        const overlap=make("details","","spCoverage");
        overlap.append(make("summary","Related public topics"));
        for(const r of data.related)overlap.append(make("p",r.organization+" · "+r.title));
        overlap.append(make("p","Compare the public work. Guest lists, approvals and invitations stay separate.","spQuiet"));
        main.append(overlap);
      }
      function renderSelected(){
        picked.replaceChildren();controls.replaceChildren();
        picked.hidden=!guestDraft.length;
        if(guestDraft.length){
          picked.append(make("h3",panel?"Your panel":"Your selection"));
          for(const [i,g] of guestDraft.entries()){
            const row=make("div","","spSplit");row.append(make("strong",g.name));
            const remove=action(row,"Remove",()=>{
              guestDraft.splice(i,1);dirty=true;renderSelected();list();reposition(guestDraft.length?picked:nameBox)
            });
            remove.setAttribute("aria-label","Remove "+g.name);picked.append(row)
          }
        }
        if(details.can_save===false){
          main.querySelector(".spSetup")?.remove();
          const p=make("p","You can review suggestions here. Private guest storage is not connected for this channel. No names or invitations have been saved.","spHint spSetup");main.append(p);
          button("Check connection",()=>run("read"));
        }else if(panel?guestDraft.length>=2:guestDraft.length===1){
          button("Review selection",()=>{confirmList();dialog.scrollTop=0;status.focus({preventScroll:true})},true);
        }else if(panel&&guestDraft.length)picked.append(make("p","Choose at least one more guest."));
      }
      if(details.selected?.length){
        action(heading,"See saved guests",()=>render(details))
      }
      renderSelected();list();
    }
    function confirmList(){
      main.replaceChildren();controls.replaceChildren();
      status.textContent="Confirm each person and work address. Saving checks calendars. It does not send an invitation.";
      main.append(make("h3",panel?"Review your panel":"Review your guest"));
      const entries=[];
      for(const guest of guestDraft){
        const box=make("section","","spReview");
        const known=prospect.find(x=>x.ref&&x.ref===guest.ref);
        box.append(make("h4",guest.name));
        if(known)safeReference(known,box);
        const email=input(box,"Verified work email","input",guest.email||"","email");
        email.maxLength=254;email.placeholder=practice?"guest@example.org":"Leave blank if unknown";
        email.readOnly=Boolean(known?.email);
        email.oninput=()=>{guest.email=email.value.trim()};
        entries.push(email);main.append(box)
      }
      if(details.planning){
        status.textContent="Choose people to consider for this private plan. Calendars and invitations are off.";
        button("Change guests",()=>{if(sourceData)shortlist(sourceData);else run("suggest");dialog.scrollTop=0});
        button("Save guest list",()=>{
          if(entries.some(el=>!el.checkValidity())){status.textContent="Check each work address or leave it blank.";return}
          run("select",{guests:guestDraft,confirm:true})
        },true);
        return
      }
      main.append(make("p","Check professional contact details at the source. With a name alone, the guest can be saved but their calendar cannot be checked.","spQuiet"));
      main.append(make("h3","When would you like to record?"));
      const getTime=dateFields(details.preferred?.start?details.preferred:undefined);
      const windows=input(main,"Times to check","select","");
      for(const [key,label] of [[1,"This time only"],[2,"This time and the next session"],[3,"Three consecutive times"],[4,"Four consecutive times"]])
        windows.append(new Option(label,String(key)));
      windows.value=String(details.preferred?.windows||3);
      const range=make("p","","spQuiet");main.append(range);
      function rangeText(){
        const time=getTime();
        if(!time){range.textContent="";return}
        range.textContent="Latest finish · "+fmt(new Date(+new Date(time.start)+time.minutes*Number(windows.value)*60000));
      }
      windows.onchange=rangeText;rangeText();
      main.querySelectorAll(".spMeetTime input,.spMeetTime select").forEach(e=>e.addEventListener("change",rangeText));
      button("Change guests",()=>{if(sourceData)shortlist(sourceData);else run("suggest");dialog.scrollTop=0});
      button("Approve and check availability",()=>{
        const when=getTime();if(!when)return;
        const seen=new Set();
        for(const [i,el] of entries.entries()){
          const v=el.value.toLowerCase().trim();guestDraft[i].email=v;
          if(!v)continue;
          if(!el.checkValidity()||seen.has(v)||practice&&!/@example\.org$/i.test(v)){
            status.textContent=practice?"Use different fictional addresses ending in @example.org.":"Use a different valid work address for each guest.";el.focus();return
          }seen.add(v)
        }
        run("select",{...when,windows:Number(windows.value),guests:guestDraft,confirm:true})
      },true);
    }
    function release(){
      if(confirm("Archive this private guest list? The next interviewer starts with a new list. No invitation will be sent."))run("release",{confirm:true})
    }
    function times(data,chosen){
      main.replaceChildren();controls.replaceChildren();
      const avail=data.availability||{},slots=avail.slots||[];
      const free=slots.filter(t=>t.status==="free");
      const messages={
        address:"Names saved. Add verified work addresses to check calendars.",
        setup:"Guests saved. The organizer’s calendar is not connected.",
        unavailable:"Guests saved. Calendar availability could not be verified. Check again before inviting anyone.",
        pending:"Names saved. Check the calendars again to verify the result.",
        time:"Guests saved. Choose a recording time to check calendars."
      };
      status.textContent=data.review_again?"The topic has changed. Review the guests and briefing again.":
        messages[avail.status]||(free.length?"Shared openings found. Guests have not been invited.":
          slots.some(s=>s.status==="unknown")?"At least one calendar is unavailable. You can propose a time, but it is not confirmed.":
          "No shared opening in this window. Choose another time.");
      const head=make("div","","spSplit");
      head.append(make("h3",panel?"Approved panelists":"Approved guest"));
      action(head,"Change guests",()=>run("suggest"));main.append(head);
      for(const person of data.selected)line(person.name,person.email||"Work address needed");
      if(data.planning){
        status.textContent="Private guest list saved. No calendars were checked or invitations sent.";
        button("Edit guest list",()=>{confirmList();dialog.scrollTop=0});
        button("Release guest list",release);return
      }
      if(avail.as_of)line("Checked",fmt(avail.as_of));
      if(slots.length){
        const list=make("fieldset","","spTimes");list.append(make("legend","Recording time"));
        for(const t of slots){
          const row=make("label","","spSlot");
          const radio=make("input");radio.type="radio";radio.name="sp-slot";radio.value=t.start;
          radio.disabled=t.status==="busy";radio.checked=t.start===(chosen?.start||free[0]?.start);
          const info=make("span",fmt(t.start)+" · "+t.minutes+" min");
          const state=make("strong",t.status==="free"?"All calendars free":t.status==="busy"?"Conflict":"Availability unknown");
          row.append(radio,info,state);list.append(row)
        }
        main.append(list)
      }
      button("Edit guests or time",()=>{confirmList();dialog.scrollTop=0});
      button("Release guest list",release);
      if(!data.review_again&&slots.some(t=>t.status!=="busy")){
        line("Topic summary",data.summary);
        const text=input(main,"Talking points · one per line","textarea",(pointDraft||data.points).join("\n"));
        text.rows=6;text.maxLength=3010;
        main.append(make("p","Use public material only. The invitation includes joining instructions and recording permissions.","spQuiet"));
        button("Preview invitation",()=>{
          const value=main.querySelector('.spTimes input:checked')?.value;
          const t=slots.find(s=>s.start===value&&s.status!=="busy");
          if(!t){status.textContent="Select a recording time.";reposition(main.querySelector(".spTimes"));return}
          const ps=text.value.split(/\n/).map(v=>v.trim()).filter(Boolean);
          if(ps.length<2||ps.length>6||ps.some(x=>x.length>500)){
            status.textContent="Use two to six talking points, each on its own line.";text.focus();return
          }
          pointDraft=ps;
          prior={start:t.start,minutes:t.minutes,people:data.selected.map(x=>x.email),points:ps};run("preview",prior)
        },true)
      }
    }
    function render(data){
      main.replaceChildren();controls.replaceChildren();
      tag=data.checkpoint||"";
      const plan=data.plan;
      dirty=false;
      if(data.status==="released"){updated(data);exit(true);return}
      if(data.status==="suggestions")return shortlist(data);
      if(data.status==="selected"){
        details=last=data;guestDraft=data.selected.map(x=>({...x}));updated(data);
        return times(data)
      }
      if(["held","invited","cancelled","cancelling","pending","unconfirmed"].includes(data.status))updated(data);
      if(!plan)return;
      const message={preview:"Review before creating a private Teams meeting. No guests will be contacted yet.",
        held:"Private meeting created. The link is ready. No invitations have been sent.",
        invited:"Invitation recorded in Outlook. Replies are separate from permission to record.",
        cancelling:"Outlook accepted the cancellation request. Check the calendar to confirm.",
        cancelled:"The meeting is no longer active on the organizer’s calendar.",
        unconfirmed:"The meeting status is unconfirmed. Check the organizer’s calendar before any further action.",
        pending:"The calendar is processing this request. Check the existing meeting before taking any other action."};
      status.textContent=data.confirmed?"All guests accepted. Check recording permission separately.":message[data.status]||"Check the organizer’s calendar.";
      if(data.review_again)main.append(make("p","This topic changed after the briefing was prepared. Check whether the talking points still apply. No changes have been shared.","spHint"));
      if(data.organizer)line("Organizer",data.organizer);
      line("Time",fmt(plan.start)+" – "+fmt(plan.end));
      for(const address of plan.people)line(data.selected?.find(p=>p.email===address)?.name||(panel?"Panelist":"Guest"),address+(data.replies?.[address]?" · "+data.replies[address]:""));
      if(data.last)line("Last checked",fmt(data.last));
      if(data.status==="preview"){
        dirty=true;
        button("Edit",()=>{times(last,prior);dirty=true;dialog.scrollTop=0});
        if(data.can_book){
          button("Book and invite",()=>{
            if(confirm("Recheck availability, create one private Teams meeting and send the displayed invitation to the listed guests?"))run("book",{...prior,proof:data.proof,confirm:true})
          },true);
        }else{
          status.textContent="Review the proposed time and invitation. Creating the private meeting does not contact guests.";
          button("Create private Teams meeting",()=>run("hold",{...prior,proof:data.proof,confirm:true}),true)
        }
      }
      if(data.may_release){
        status.textContent="The scheduled time has passed. You can archive this guest list. Attendance and recording permissions require separate verification."
      }
      if(["held","invited"].includes(data.status)&&!data.may_release){
        if(linkOK(data.join)){
          const join=make("a","Join in Teams ↗");join.href=data.join;join.target="_blank";join.rel="noreferrer noopener";
          if(!practice)controls.append(join);
        }
        if(data.status==="held"&&data.proposal)main.append(make("p","Availability is unknown. A proposal asks guests to confirm. It does not confirm the interview.","spHint"));
        if(data.status==="held")button(data.proposal?"Propose this time":"Send calendar invitation",()=>{
          if(confirm((data.review_again?"The topic changed. Have you reviewed the saved briefing again? ":"")+"Invite the listed guests and share this briefing and meeting link?"))run("invite",{confirm:true})
        },true);
        if(data.status==="invited")button("Check replies",()=>run("check"),true);
        else button("Check meeting",()=>run("check"));
        button("Reschedule",()=>{
          main.replaceChildren();controls.replaceChildren();
          const slot=dateFields(plan);status.textContent="Change the time on this meeting. The guest list stays the same.";
          button("Back",()=>render(data));button("Update meeting",()=>{
            const value=slot();if(value&&confirm("Change the time and update everyone already invited?"))run("move",{...value,confirm:true});
          },true)
        });
        button("Cancel meeting",()=>{if(confirm("Cancel this meeting for everyone?"))run("cancel",{confirm:true})})
      }
      if(data.status==="cancelled"||data.may_release)button("Release guest list",release);
      if(data.status==="cancelling")button("Check cancellation",()=>run("check"));
      if(["unconfirmed","pending"].includes(data.status))button("Check existing meeting",()=>run("check"));
      copy(plan)
    }
    async function run(action,params={}){
      if(busy||!live())return;
      busy=true;dialog.setAttribute("aria-busy","true");
      const elements=[...dialog.querySelectorAll("button,textarea,select,input")].map(e=>[e,e.disabled]);
      elements.forEach(([e])=>e.disabled=true);
      status.textContent=action==="suggest"?"Checking sources for this topic…":action==="book"?"Rechecking calendars before sending…":"Checking the calendar…";
      try{
        let result=await request({action,step,checkpoint:tag,...params});
        if(live()&&!practice&&action==="read"){
          dialog.querySelector(".spConnectCalendar")?.remove();
          if(result.connect_calendar===true){
            const connect=make("a","Connect my Outlook calendar","spConnectCalendar");
            connect.href="/api/auth/oidc/start?calendar_connect=true";
            connect.target="_blank";connect.rel="noopener noreferrer";
            status.after(connect);
          }
        }
        if(live()&&action==="read"&&["idle","setup"].includes(result.status)){
          details=result;tag=result.checkpoint||"";
          status.textContent="Finding guests for this topic…";
          result=await request({action:"suggest",step,checkpoint:tag})
        }
        if(live()){render(result);dialog.scrollTop=0;status.focus({preventScroll:true})}
      }catch(e){
        if(!live())return;
        if(e.status===422){
          status.textContent="Check addresses, time and public talking points. Keep links and private details out of the briefing.";
        }else if(e.status===403||e.status===401){
          exit(true)
        }else{
          status.textContent=["move","invite"].includes(action)?"Check the meeting again. A calendar conflict or a change to the guest list may need attention.":action==="book"?"Check the saved meeting. Availability may have changed. No invitation will be repeated automatically.":"Reload the saved guests and meeting before proceeding.";
          main.replaceChildren();controls.replaceChildren();
          button("Reload meeting",()=>run("read"))
        }
      }finally{
        busy=false;elements.forEach(([e,disabled])=>e.disabled=disabled);dialog.removeAttribute("aria-busy")
      }
    }
    run("read")
  }
  return {open,clear:()=>remove?.()};
})();
