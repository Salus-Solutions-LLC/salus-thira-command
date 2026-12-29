window.SalusPrograms = (() => {
  let epoch = 0;
  const allowed = () => window.SalusDiscovery?.allowed() === true;
  function clear(){
    epoch++;
    document.querySelector('#content > .pgm')?.remove();
  }
  function navigation(){
    const b = document.querySelector('#nav [data-view="programs"]');
    if(b){b.hidden=!allowed();b.style.display=b.hidden?'none':''}
    if(!allowed())clear();
  }
  async function open(){
    const token=++epoch, session=accessState, root=document.getElementById('content');
    const active=()=>token===epoch && currentView==='programs' && session===accessState && allowed();
    root.replaceChildren();
    if(!active())return;
    const url='/api/admin/programs', box=document.createElement('section');
    box.className='pgm';root.append(box);
    let db,tab='Ideas',filter='',stage='',query='',busy=false,editing=null,dirty=false;
    const tabs=['Ideas','Profiles','Calendar','Runs'];
    const date=s=>s?s.slice(0,10).split('-').reverse().join('-'):'Unscheduled';
    const stamp=s=>date(s)+' '+s.slice(11,16)+' UTC';
    const button=(a,t,k='')=>'<button type="button" data-act="'+esc(a)+'" data-key="'+esc(k)+'">'+esc(t)+'</button>';
    const opt=(v,t,sel)=>'<option value="'+esc(v)+'" '+(sel===v?'selected':'')+'>'+esc(t)+'</option>';
    const profiles=()=>db.rows.filter(r=>r.kind==='profile');
    const by=k=>db.rows.find(r=>r.key===k);
    function showError(e){
      if(!active())return;
      if([401,403].includes(e.status)){clear();root.textContent='Access ended. Sign in again.';return}
      let msg='Unable to refresh. Check the connection before retrying.';
      try{const d=JSON.parse(e.message).detail;msg=typeof d==='string'?d:'Check all required fields, dates and HTTPS links.'}catch{}
      let area=box.querySelector('[role=alert]');
      if(!area){area=document.createElement('p');area.role='alert';box.prepend(area)}
      area.textContent=msg;area.scrollIntoView({block:'nearest'});
    }
    const landing=new URLSearchParams(window.location?.search||"");
    let requested=landing.get('view')==='programs'?new Map([['salus','Salus'],['hftp','HFTP'],['infragard','InfraGard']]).get(landing.get('org')):null;
    async function load(msg=''){
      db=await api(url);
      if(active()&&requested){
        const matches=profiles().filter(p=>p.title===requested&&p.status!=='Archived');
        if(matches.length===1){
          filter=matches[0].key;
          msg='Showing the '+requested+' profile. Verify the profile before preparing an issue.';
        }else{
          tab='Profiles';query=requested;
          msg='Select and verify the '+requested+' profile. No unique active match was found.';
        }
        requested=null;
      }
      if(active()){editing=null;dirty=false;draw(msg)}
    }
    function draw(msg=''){
      const ideas=db.rows.filter(x=>x.kind==='idea');
      box.innerHTML='<div class="pg-head"><div><strong>Program manager</strong><p>Plan talks, newsletters and member activities.</p></div>'+
        button('newProfile','New profile')+button('newIdea','New idea')+button('reload','Refresh')+'</div>'+
        '<p class="pg-notice">'+(db.enabled?'Worker configured. Confirm execution in Runs.':'Automatic collection is off. Use Run now on an active profile.')+
        ' External schedules are separate. Nothing is sent or published.</p>'+
        '<div class="pg-bar">'+tabs.map(t=>button('tab',t,t)).join('')+'</div>'+
        '<p role="alert"></p><div role="status">'+esc(msg)+'</div>'+
        '<div class="pg-bar"><label>Search <input type="search" data-search value="'+esc(query)+'"></label>'+
        (tab!=='Profiles'?'<label>Profile <select data-profile>'+opt('','All profiles',filter)+profiles().map(p=>opt(p.key,p.title,filter)).join('')+'</select></label>':'')+
        (tab==='Ideas'?'<label>Stage <select data-stage>'+opt('','All stages',stage)+Object.keys(db.steps).map(s=>opt(s,s,stage)).join('')+'</select></label>':'')+
        '</div><div class="pg-list"></div>';
      box.querySelector('[data-key="'+tab+'"]').setAttribute('aria-pressed','true');
      list();
    }
    function signals(r){
      const x=db.lessons?.[r.key];
      if(!x)return '';
      if(!x.enabled)return '<p>Learning paused for this profile.</p>';
      const tips=[x.preferred&&'Suggested format — '+x.preferred,x.section&&'Feature earlier — '+x.section,
                  x.terms.length&&'Promising topics — '+x.terms.join(', ')].filter(Boolean);
      return '<p>Learning from '+x.count+' rated programs · '+esc(tips.join(' · ')||'Waiting for repeated evidence')+'</p>';
    }
    function list(){
      let rows=tab==='Runs'?db.runs:tab==='Profiles'?profiles():db.rows.filter(r=>r.kind==='idea');
      rows=rows.filter(r=>(!filter||tab==='Profiles'||r.profile===filter)&&
        (!stage||tab!=='Ideas'||r.status===stage)&&JSON.stringify(r).toLowerCase().includes(query.toLowerCase()));
      if(tab==='Calendar')rows=rows.filter(r=>r.planned&&r.status!=='Archived').sort((a,b)=>a.planned.localeCompare(b.planned));
      if(tab==='Ideas'){
        const rank={High:0,Normal:1,Low:2};
        rows.sort((a,b)=>rank[a.priority]-rank[b.priority]||b.revision-a.revision);
      }
      box.querySelector('.pg-list').innerHTML='<h3>'+tab+' · '+rows.length+'</h3>'+ (rows.map(r=>{
        if(r.kind==='run')return '<article><b>'+esc(by(r.profile)?.title)+'</b> · '+stamp(r.updated)+' · '+(r.slot?'Automatic':'Manual')+
           ' · '+r.count+' new<p>'+Object.entries(r.coverage).map(([k,v])=>esc(k+' — '+v)).join(' · ')+'</p></article>';
        const p=r.kind==='profile', k=r.key;
        const next=p?{Active:['Paused','Archived'],Paused:['Active','Archived'],Archived:['Paused']}[r.status]:db.steps[r.status];
        const detail=p?[r.owner,r.sources.join(', '),r.cadence,r.cadence!=='Manual'?
          (r.cadence==='Weekly'?['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][r.weekday]+' ':'')+r.clock+' CT':'',r.focus]:
          [by(r.profile)?.title,r.category,r.priority,r.owner,date(r.planned),r.speaker];
        return '<article><small>'+esc(r.status)+'</small><h3>'+esc(r.title)+'</h3><p>'+detail.filter(Boolean).map(esc).join(' · ')+'</p>'+
          (p?signals(r):'')+(r.delivery_evidence?'<p>Delivery record · '+esc(r.delivery_evidence)+'</p>':'')+(!p?'<p>'+esc(r.pitch||r.notes)+'</p><p>'+esc(r.benefit)+'</p>':'')+
          '<div class="pg-bar">'+(r.status!=='Archived'?button('edit',r.status==='Delivered'?'Record outcome':'Edit',k):'')+
          (p&&r.status==='Active'?button('scan','Run now',k):'')+button('history','History',k)+
          (r.issue&&r.status!=='Archived'?button('preview','Preview',k):'')+
          (r.issue&&['Approved','Scheduled'].includes(r.status)?button('eml','Export unsent email',k):'')+
          next.map(t=>button('to:'+t,({Active:'Activate',Paused:r.status==='Archived'?'Restore paused':'Pause',Archived:'Archive',Inbox:'Return to inbox',Review:'Send to review',Approved:'Approve',Scheduled:'Schedule',Delivered:'Mark delivered'})[t],k)).join('')+'</div></article>';
      }).join('')||'<p>No matching records. Start with a profile, then add an idea or run a scan.</p>');
    }
    const departments=[
  [
    "Chapter news and upcoming events",
    "What changed? Give the host, date, time zone, venue or online format, cost, eligibility, deadline and official link when confirmed. If no dates are confirmed, link the calendar."
  ],
  [
    "Training and credentials",
    "Name a course, webinar or recording, who benefits and one skill to practice. Verify fees, access and credit before claiming them."
  ],
  [
    "Member resource of the week",
    "Link an association benefit, library, guide or tool and explain one task it helps a member complete."
  ],
  [
    "In the field",
    "Open with a local decision, industry change or case. Explain what members can do differently. Label fictional exercises."
  ],
  [
    "Try it with your team",
    "Give a short exercise, a decision and a debrief. Include a useful map, video or checklist with a text alternative."
  ],
  [
    "From the chapter",
    "Invite a member question, speaker or volunteer. Ask for a direct reply and explain what to leave out."
  ],
  [
    "Member spotlight",
    "With permission, show a challenge, a member action and a result others can use."
  ],
  [
    "What we learned",
    "Recap a past session with one action, an approved recording or a follow-up answer."
  ],
  [
    "Career and mentoring opportunities",
    "Share a verified opening, mentoring invitation or scholarship with its deadline."
  ],
  [
    "Chapter business",
    "Include verified elections, nominations, renewal dates, committee openings or decisions."
  ],
  [
    "Member poll and next issue",
    "Ask one specific question, invite a private reply and report previous results only when verified."
  ]
];
    function sectionEditor(x={}){
      const hint=departments.find(([heading])=>heading===x.heading)?.[1];
      return '<fieldset data-section><legend>Story</legend>'+(hint?'<p>'+esc(hint)+'</p>':'')+['heading','body','link','label'].map(k=>
        '<label>'+({heading:'Heading',body:'Story text',link:'Source, map or video URL',label:'Link text'})[k]+
        (k==='body'?'<textarea data-part="body" maxlength="3000">'+esc(x.body)+'</textarea>':
        '<input data-part="'+k+'" value="'+esc(x[k])+'">')+'</label>').join('')+
        button('up','Move up')+button('remove','Remove')+'</fieldset>';
    }
    function starter(key){
      const list=departments.slice(0,6).map(([heading])=>({heading}));
      const focus=db.lessons?.[key]?.section;
      const i=list.findIndex(x=>x.heading===focus);
      if(i>0)list.unshift(...list.splice(i,1));
      return list;
    }
    function issueEditor(r){
      const x=r.issue||{};
      return '<fieldset data-issue '+(r.category==='Newsletter'?'':'hidden')+'><legend>Newsletter studio</legend>'+
        '<p>The title is the subject line. The program date is the issue date. Verify photo rights and test every link. Preview blocks remote images. Keep only useful sections. Remove unused stories. Up to 12 per issue.</p>'+
        ['masthead','preheader','photo','credit','origin'].map(k=>'<label>'+({masthead:'Publication and chapter',preheader:'Inbox preview',photo:'Public photo URL',credit:'Description and credit',origin:'Photo source URL'})[k]+
        '<input data-meta="'+k+'" value="'+esc(x[k])+'"></label>').join('')+
        '<div data-stories>'+(x.sections||starter(r.profile||filter||profiles().find(p=>p.status!=='Archived')?.key).map(({heading})=>heading==='In the field'?{heading,body:r.pitch,link:r.source}:{heading})).map(sectionEditor).join('')+'</div>'+
        '<label>Additional section<select data-choice><option value="">Custom story</option>'+departments.map(([heading])=>opt(heading,heading,'')).join('')+'</select></label>'+button('add','Add story')+'</fieldset>';
    }
    function form(r){
      editing=r;
      const profile=r.kind==='profile';
      const input=(k,t,type='text',required=false)=>'<label>'+t+'<input name="'+k+'" type="'+type+'" value="'+esc(r[k])+'" '+(required?'required ':'')+
        (type==='number'?'min="0"':'')+'></label>';
      const area=(k,t)=>'<label>'+t+'<textarea maxlength="1200" name="'+k+'">'+esc(r[k])+'</textarea></label>';
      const select=(k,t,values)=>'<label>'+t+'<select name="'+k+'">'+values.map(v=>opt(v,v,r[k])).join('')+'</select></label>';
      box.innerHTML='<h3>'+(r.key?'Edit ':'New ')+r.kind+'</h3><p role="alert"></p><form>'+
        input('title','Title','text',true)+input('owner','Responsible person or team','text',true)+
        (profile?'<label><input name="learn" type="checkbox" '+(r.learn===false?'':'checked')+'>Adapt suggestions using this profile’s feedback</label><p>Uses up to 24 recently rated, delivered items. A preference needs at least three useful ratings and at least three times as many positive as negative ratings. Existing drafts stay unchanged.</p>'+area('focus','Match any keyword or phrase, separated by commas')+
          '<fieldset><legend>Sources</legend>'+db.sources.map(s=>'<label><input name="sources" type="checkbox" value="'+s+'" '+(r.sources?.includes(s)?'checked':'')+'>'+s+'</label>').join('')+
          '<p>Discovery uses the public catalog. FTC uses press releases. CISA uses recent vulnerability notices. Add other research manually.</p></fieldset>'+
          select('cadence','Frequency',['Manual','Daily','Weekly'])+input('clock','Central time','time',true)+
          '<label>Weekly day<select name="weekday">'+['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'].map((d,i)=>opt(i,d,r.weekday)).join('')+'</select></label>':
          '<label>Profile<select name="profile" required>'+profiles().filter(p=>p.status!=='Archived'&&(!r.key||p.key===r.profile)).map(p=>opt(p.key,p.title,r.profile||filter)).join('')+'</select></label>'+
          select('category','Format',db.formats)+select('priority','Priority',['Normal','High','Low'])+
          area('pitch','Pitch or newsletter copy')+area('benefit','Member benefit and local relevance')+
          input('source','Public source (HTTPS)','url')+input('speaker','Speaker or partner')+area('activity','Activity or takeaway')+
          issueEditor(r)+input('planned','Program date','date')+input('attendance','Attendance or readership','number')+
          '<label><input type="checkbox" name="checked" '+(r.checked?'checked':'')+'>I verified the source and reviewed suitability and confidentiality.</label>'+
          (['Scheduled','Approved'].includes(r.status)?'<p>Saving sends this idea back to review.</p>':'')+
          (r.status==='Delivered'?select('response','Verified member feedback',['Unknown','Useful','Needs work'])+(r.issue?select('highlight','Section mentioned in feedback',['',...r.issue.sections.map(s=>s.heading)]):'')+'<p>Record aggregate evidence in notes. Omit addresses and personal details. Leave unknown if feedback is missing.</p>':''))+
        area('notes','Notes, next step or feedback')+'<div class="pg-bar"><button type="submit">Save</button>'+button('cancel','Back')+'</div></form>';
      box.querySelector('input').focus();
    }
    async function save(payload){
      if(busy||!active())return;
      busy=true;
      try{
        await api(url,{method:'POST',body:JSON.stringify({...payload,version:db.version})});
        if(payload.action==='scan')tab='Runs';
        if(['profile','idea'].includes(payload.action))tab=payload.action==='idea'?'Ideas':'Profiles';
        filter=stage=query='';
        await load('Saved.');
      }catch(e){showError(e)}finally{busy=false}
    }
    box.oninput=e=>{if(e.target.matches('[data-search]')){query=e.target.value;list()}else if(editing)dirty=true};
    box.onchange=e=>{
      if(e.target.name==='profile'&&!editing?.key){
        const area=box.querySelector('[data-stories]');
        if(![...area.querySelectorAll('[data-part]')].some(el=>el.dataset.part!=='heading'&&el.value)
           &&area.children.length===6&&departments.slice(0,6).every(([h])=>[...area.querySelectorAll('[data-part=heading]')].some(el=>el.value===h)))
          area.innerHTML=starter(e.target.value).map(sectionEditor).join('');
      }
      if(e.target.name==='category')box.querySelector('[data-issue]').hidden=e.target.value!=='Newsletter';
      if(e.target.matches('[data-profile]'))filter=e.target.value;else if(e.target.matches('[data-stage]'))stage=e.target.value;else return;list()};
    box.onsubmit=e=>{
      e.preventDefault();
      const f=new FormData(e.target), data=Object.fromEntries(f);
      if(editing.kind==='profile'){data.learn=f.has('learn');data.sources=f.getAll('sources');data.weekday=Number(data.weekday)}
      else{data.planned=data.planned||null;data.checked=f.has('checked');data.attendance=data.attendance===''?null:Number(data.attendance)}
      if(data.category==='Newsletter'){
        const fields=(root,attr)=>Object.fromEntries([...root.querySelectorAll('[data-'+attr+']')].map(x=>[x.dataset[attr],x.value]));
        data.issue={...fields(box,'meta'),sections:[...box.querySelectorAll('[data-section]')].map(x=>fields(x,'part'))};
      }
      save({action:editing.kind,key:editing.key||'',data});
    };
    box.onclick=async e=>{
      const b=e.target.closest('[data-act]');if(!b||busy||!active())return;
      const {act:a,key}=b.dataset;
      try{
        if(a==='add'){if(box.querySelectorAll('[data-section]').length>=12){box.querySelector('[role=alert]').textContent='Limit of 12 stories per issue.';return}box.querySelector('[data-stories]').insertAdjacentHTML('beforeend',sectionEditor({heading:box.querySelector('[data-choice]').value}));dirty=true}
        if(a==='remove'){b.closest('[data-section]').remove();dirty=true}
        if(a==='up'){const s=b.closest('[data-section]');s.previousElementSibling?.before(s);dirty=true}
        if(a==='preview'||a==='eml'){
          if(a==='eml'&&!confirm('Bcc only. This draft has no recipients. Put the chapter list only in Bcc. Leave To and Cc empty and verify the fields before sending. Continue?'))return;
          const r=by(key);
          const result=await fetch(url+'/issue?key='+encodeURIComponent(key)+'&revision='+r.revision+'&draft='+(a==='eml'),{headers:{...authHeaders(),'X-Program-Export':'1'},cache:'no-store'});
          if(!result.ok)throw Object.assign(new Error(await result.text()),{status:result.status});
          const data=await result.blob();
          if(!active())return;
          if(a==='eml'){
            const link=document.createElement('a');link.href=URL.createObjectURL(data);link.download='Issue-'+r.planned+'-'+r.key.slice(0,8)+'.eml';link.click();
            setTimeout(()=>URL.revokeObjectURL(link.href),30000);
          }else{
            const html=await data.text();
            if(!active())return;
            box.innerHTML=button('cancel','Back')+'<p>Text preview · External media blocked · No mail sent</p><iframe title="Issue" sandbox style="width:100%;height:75vh;border:0"></iframe>';
            box.querySelector('iframe').srcdoc='<meta http-equiv="Content-Security-Policy" content="default-src &apos;none&apos;;style-src &apos;unsafe-inline&apos;">'+html;
          }
        }
        if(a==='tab'){tab=key;query=stage=filter='';draw()}
        if(a==='cancel'&&(!dirty||confirm('Discard unsaved edits?'))){editing=null;dirty=false;draw()}
        if(a==='reload')await load();
        if(a==='newProfile')form({kind:'profile',clock:'10:00'});
        if(a==='newIdea'){
          if(!profiles().some(p=>p.status!=='Archived')){draw('Create or restore a profile first.');return}
          form({kind:'idea'});
        }
        if(a==='edit')form(by(key));
        if(a==='scan')await save({action:a,key});
        if(a.startsWith('to:')&&confirm(b.textContent+' — '+by(key).title+'?')){
          const target=a.slice(3);
          const evidence=target==='Delivered'?prompt('Enter the delivery date and evidence reference. Omit addresses and personal details.')?.trim():'';
          if(target==='Delivered'&&!evidence)return;
          await save({action:'transition',key,target,evidence});
        }
        if(a==='history'){
          const result=await api(url+'?history='+key);
          if(!active()||editing)return;
          box.innerHTML=button('cancel','Back')+'<h3>Revision history</h3>'+result.changes.map(r=>'<article><b>'+esc(r.title)+' · '+esc(r.status)+'</b><p>'+stamp(r.updated)+' · '+(r.actor?'Staff ID '+r.actor:'Worker')+' · Revision '+r.revision+'</p>'+
            Object.entries(r).filter(([k,v])=>v!==null&&v!==''&&!['key','profile','actor','updated','revision','kind','title','status'].includes(k)).map(([k,v])=>'<p>'+esc(k)+' — '+esc(k==='planned'?date(v):k==='issue'?[v.masthead,v.preheader,v.photo,v.credit,v.origin,...v.sections.map(s=>[s.heading,s.body,s.link,s.label].join(' · '))].join(' / '):String(v))+'</p>').join('')+'</article>').join('');
        }
      }catch(err){showError(err)}
    };
    try{await load()}catch(err){showError(err)}
  }
  return {allowed,clear,navigation,open};
})();
