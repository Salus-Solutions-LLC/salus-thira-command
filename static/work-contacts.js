/* Work contacts use the current staff session only. No browser persistence. */
(() => {
  'use strict';
  const endpoint='/api/salcapa/work-contacts';
  const labels={name:'Full name',company:'Organization',title:'Position',email:'Work email',
    phone:'Work telephone',mobile:'Work mobile',website:'Website',street:'Business address',
    city:'City',region:'State or region',postal:'Postal code',country:'Country',
    relationship:'Relationship or introduction',event:'Event',location:'Where we met',
    met:'Date met',followup:'Follow up',source:'Source or reference'};
  let launch,dialog,body,notice,book,epoch=0,queue=[],timer;
  function el(tag,text,props={}){
    const n=Object.assign(document.createElement(tag),props);
    if(text!==undefined)n.textContent=text;
    return n;
  }
  const button=(text,fn,style='')=>{
    const b=el('button',text,{type:'button',className:style});
    b.onclick=async()=>{b.disabled=true;try{await fn()}catch(e){say(e.message)}finally{b.disabled=false}};
    return b;
  };
  function say(message){if(notice)notice.textContent=message}
  function close(){
    epoch++;
    clearInterval(timer);
    dialog?.remove(); dialog=null; body=null; notice=null;book=null;queue=[];
    launch?.focus();
  }
  function clear(){close();launch?.remove();launch=null}
  async function request(suffix='',payload=null,mime='application/json'){
    const token=epoch;
    const opts={cache:'no-store',redirect:'error',credentials:'same-origin'};
    if(payload!==null)Object.assign(opts,{method:'POST',body:mime==='application/json'?JSON.stringify(payload):payload,
      headers:{'Content-Type':mime,'X-Salus-Contact':'review'}});
    const response=await fetch(endpoint+suffix,opts);
    const result=await response.json().catch(()=>({}));
    if(token!==epoch)throw Error('Session changed.');
    if([401,403].includes(response.status))clear();
    if(!response.ok){
      const d=result.detail;
      throw Object.assign(Error(typeof d==='string'?d:d?.message||'Unable to complete this request.'),{matches:d?.matches});
    }
    return result;
  }
  async function start(){
    clear();
    let status;
    try{status=await request('?capability=true')}catch{return}
    launch=button(status.due?'Contacts · '+status.due+' due':'Contacts',open);
    launch.id='work-contact-launch';
    launch.setAttribute('aria-haspopup','dialog');
    document.querySelector('.topbar')?.append(launch);
  }
  async function open(){
    if(dialog)return;
    dialog=el('dialog',undefined,{id:'work-contacts'});
    dialog.setAttribute('aria-label','Business contacts');
    const head=el('header');
    head.append(el('h2','Business contacts'),button('Close',close));
    body=el('section');notice=el('p','Loading contacts…');notice.setAttribute('role','status');
    dialog.append(head,notice,body);
    dialog.oncancel=e=>{e.preventDefault();close()};
    document.body.append(dialog);dialog.showModal();
    timer=setInterval(()=>request('?capability=true').catch(clear),60000);
    await refresh();
  }
  const name=f=>[f.name,f.company].filter(Boolean).join(' · ')||f.email||'Review contact';
  const today=()=>new Date(Date.now()-new Date().getTimezoneOffset()*60000).toISOString().slice(0,10);
  const due=f=>f.followup&&f.followup<=today();
  async function refresh(){
    book=await request();say('');list();
  }
  async function apply(data){
    await request('',{...data,revision:book.revision});
    await refresh();
  }
  function list(){
    body.replaceChildren();dialog.scrollTop=0;
    const actions=el('div',undefined,{className:'wc-actions'});
    actions.append(button('Scan contact',()=>capture(true),'primary'),button('Import photos',()=>capture(false)),
      button('Paste text or QR data',()=>paste()),button('New contact',()=>edit()),button('Refresh',refresh));
    const state=el('details');
    state.append(el('summary',book.sync?'Phone sync on':'Phone sync off'),
      el('p',book.configured?'Use only the assigned work account. Only selected business fields sync. Turning this off stops future transfers and leaves previous copies in place.':'A work-only Microsoft 365 account must be assigned before syncing.'),
      el('p',[book.status,book.last?'Last recorded change '+new Date(book.last).toLocaleString('en-GB'):''].filter(Boolean).join(' · ')));
    state.append(el('p','iPhone and iPad users should use Contacts with the approved Exchange work account. Keep work cards out of iCloud. Do not also enable Outlook Save Contacts. On Android, use Outlook in the managed work profile.'));
    if(book.configured||book.sync)state.append(button(book.sync?'Stop syncing':'Enable work sync',async()=>{
      if(book.sync||confirm('Use the assigned business-only account and review new phone contacts here?'))
        await apply({action:'sync',enable:!book.sync,confirmed:true});
    }));
    body.append(actions,state);
    const rows=Object.entries(book.cards);
    const filter=el('input',undefined,{type:'search',placeholder:'Find a contact'});
    filter.setAttribute('aria-label','Search business contacts');
    const follow=el('div',undefined,{className:'wc-follow'}), index=el('div');
    const groups=new Map();
    for(const [id,c] of rows){
      const org=c.fields.company.trim().toLowerCase();
      if(org)groups.set(org,(groups.get(org)||0)+1);
    }
    const tasks=rows.filter(([,c])=>due(c.fields));
    if(launch)launch.textContent=tasks.length?'Contacts · '+tasks.length+' due':'Contacts';
    if(tasks.length){
      follow.append(el('h3','Follow-ups due ('+tasks.length+')'));
      for(const [id,c] of tasks)follow.append(button(name(c.fields)+' · '+new Date(c.fields.followup+'T12:00:00').toLocaleDateString('en-GB',{day:'2-digit',month:'short',year:'numeric'}),()=>edit(id)));
    }
    const incoming=Object.entries(book.inbox), leads=Object.entries(book.leads);
    const review=el('details');
    review.append(el('summary','Review new suggestions ('+(incoming.length+leads.length)+')'),
      el('p','Confirm the source and intended business use. A listing does not grant marketing permission.'));
    const suggestions=el('div');
    review.append(suggestions);
    const all=[...rows.map(([id,c])=>({id,...c})),...book.shared];
    let limit=40;
    function render(){
      const match=f=>Object.values(f).join(' ').toLowerCase().includes(filter.value.trim().toLowerCase());
      index.replaceChildren();suggestions.replaceChildren();
      const pending=[...incoming.map(([k,f])=>[k,f,'Work phone',false]),
        ...leads.map(([k,x])=>[k,x.fields,x.source,true])].filter(x=>match(x[1]));
      for(const [k,f,source,lead] of pending.slice(0,limit)){
        const row=el('article');row.append(el('strong',name(f)),el('p',source),
          button('Review',()=>edit('',{...f,source},lead?'':k,lead?k:'')),
          button('Dismiss',()=>apply(lead?{action:'ignore',lead:k}:{action:'dismiss',incoming:k})));
        suggestions.append(row);
      }
      const found=all.filter(c=>match(c.fields));
      index.append(el('h3','Contacts ('+found.length+')'));
      for(const c of found.slice(0,limit)){
        const f=c.fields,row=el('article');
        row.append(el('strong',name(f)),el('p',[f.title,f.email,f.phone,f.mobile].filter(Boolean).join(' · ')));
        if(c.owner)row.append(el('small','Shared by '+c.owner),el('p',[f.website,f.street,f.city,f.region,f.postal,f.country].filter(Boolean).join(' · ')));
        else{
          const old=Date.now()-Date.parse(c.updated)>180*86400000;
          const flags=[old?'Check details':null,c.pending?'Write pending review':null,c.blocked?'Mailbox review needed':null,
            c.deleted?'Removed on phone':null,c.conflict?'Compare changes':null,c.restricted?'Private':null,
            c.linked?'Linked to phone':c.publish?'Selected for sync':null].filter(Boolean);
          if(flags.length)row.append(el('p',flags.join(' · ')));
          row.append(button('Open',()=>edit(c.id)));
          if(groups.get(f.company.trim().toLowerCase())>1)row.append(button('Same organization',()=>{filter.value=f.company;render()}));
        }
        index.append(row);
      }
      if(Math.max(found.length,pending.length)>limit)index.append(button('Show more',()=>{limit+=40;render()}));
    }
    filter.oninput=()=>{limit=40;render()};
    body.append(follow,filter,review,index);render();
  }
  function capture(camera){
    const input=el('input',undefined,{type:'file',accept:'image/jpeg,image/png,image/heic,image/heif,.heic,.heif',multiple:!camera});
    if(camera)input.setAttribute('capture','environment');
    const session=epoch;
    input.onchange=()=>{
      if(session!==epoch || !input.files.length)return;
      queue=Array.from(input.files);
      next();
    };
    input.click();
  }
  async function scanPhoto(file){
    if(!/^image\/hei[cf]$/i.test(file.type) && !/\.hei[cf]$/i.test(file.name))return file;
    // Decode locally. Never send the HEIF original or its embedded metadata.
    const image=new Image(),url=URL.createObjectURL(file);
    try{
      image.src=url;
      await image.decode();
      const w=image.naturalWidth,h=image.naturalHeight;
      if(!w || !h || w*h>50000000)throw Error();
      const scale=Math.min(1,2560/Math.max(w,h)),canvas=document.createElement('canvas');
      canvas.width=Math.max(1,Math.round(w*scale));
      canvas.height=Math.max(1,Math.round(h*scale));
      const ctx=canvas.getContext('2d',{alpha:false});
      ctx.fillStyle='white';
      ctx.fillRect(0,0,canvas.width,canvas.height);
      ctx.drawImage(image,0,0,canvas.width,canvas.height);
      const jpeg=await new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',0.92));
      canvas.width=canvas.height=0;
      if(!jpeg || jpeg.type!=='image/jpeg' || jpeg.size>8*1024*1024)throw Error();
      return new File([jpeg],'contact.jpg',{type:'image/jpeg'});
    }catch{
      throw Error('This photo could not be converted. Choose a JPEG or PNG, or paste the contact details from Live Text.');
    }finally{URL.revokeObjectURL(url)}
  }
  async function next(){
    if(!queue.length){say('');list();return}
    const original=queue.shift(),token=epoch;
    try{
      if(original.size>8*1024*1024)throw Error('Choose an image under 8 MB.');
      say('Reading image…');body.replaceChildren();
      const f=await scanPhoto(original);
      if(epoch!==token)return;
      let raw='';
      if('BarcodeDetector' in window){
        try{
          const codes=await new BarcodeDetector({formats:['qr_code']}).detect(f);
          raw=codes.find(c=>/^BEGIN:VCARD/i.test(c.rawValue))?.rawValue||'';
        }catch{}
      }
      if(epoch!==token)return;
      const result=await request('/scan',raw||f,raw?'text/plain':f.type||'image/jpeg');
      edit('',{...result.fields,source:raw?'QR business card':'Photograph'},'','',result.text);
    }catch(e){if(epoch===token){paste();say(e.message)}}
  }
  function paste(){
    const input=el('textarea',undefined,{rows:8,maxLength:24000,placeholder:'Paste one business card, email signature or vCard'});
    input.setAttribute('aria-label','Contact text');
    body.replaceChildren(input,button('Read text',async()=>{
      const result=await request('/scan',input.value,'text/plain');
      edit('',{...result.fields,source:'Pasted text'},'','',result.text);
    }),button('Back',next));
  }
  function edit(id='',seed=null,incoming='',lead='',raw=''){
    const c=book.cards[id],fields=seed||c?.fields||{source:'Manual entry'};
    say('');body.replaceChildren();dialog.scrollTop=0;
    const form=el('form',undefined,{autocomplete:'off'}),grid=el('div',undefined,{className:'wc-grid'});
    const inputs={}, options=el('div'),duplicates=el('div');
    function check(label,checked=false){
      const n=el('input',undefined,{type:'checkbox',checked});
      const line=el('label');line.append(n,document.createTextNode(' '+label));options.append(line);return n;
    }
    body.append(button(queue.length?'Skip to next':'Back to list',next),el('h3',id?'Review contact':'Confirm business details'));
    if(raw)body.append(el('pre',raw));
    if(c)body.append(el('p','Original source · '+c.origin+' · '+new Date(c.created).toLocaleDateString('en-GB')));
    for(const [key,title] of Object.entries(labels)){
      const field=el('label',title),input=el('input',undefined,{value:fields[key]||'',maxLength:320,
        type:['followup','met'].includes(key)?'date':key==='email'?'email':'text',name:key});
      inputs[key]=input;field.append(input);grid.append(field);
      if(c?.conflict&&key in c.conflict&&c.conflict[key]!==input.value){
        field.append(button('Use phone value · '+(c.conflict[key]||'blank'),()=>{input.value=c.conflict[key]}));
      }
    }
    if(lead||incoming)inputs.source.readOnly=true;
    const restricted=check('Private to me. Exclude from phone and sharing.',c?c.restricted:!incoming);
    const publish=check('Sync business details with my assigned work phone',!!(incoming||c?.publish));
    const peers=Object.entries(book.peers).map(([key,title])=>[key,check('Share business details with '+title,c?.share.includes(key))]);
    function privacy(){
      for(const n of [publish,...peers.map(p=>p[1])]){
        n.disabled=restricted.checked||!!lead||(!!incoming&&n!==publish);
        if(n.disabled)n.checked=false;
      }
    }
    restricted.onchange=privacy;privacy();
    if(lead)options.append(el('p','Save the source privately first. Only distribute after a separate review.'));
    const verified=check('I verified the business details, source and permission to use them.');
    const resolved=c?.conflict?check('I compared both versions and approve the fields shown.'):null;
    const distinct=check('Keep a separate person despite a possible match.');
    const save=button('Save contact',async()=>{
      if(!verified.checked)throw Error('Verify these details before saving.');
      const values=Object.fromEntries(Object.entries(inputs).map(([k,n])=>[k,n.value]));
      try{
        await apply({id,incoming,lead,action:'save',fields:values,restricted:restricted.checked,publish:publish.checked,
          confirmed:true,verified:true,resolved:!!resolved?.checked,distinct:distinct.checked,
          share:peers.filter(p=>p[1].checked).map(p=>p[0])});
        if(queue.length)await next();else say('Saved.');
      }catch(e){
        if(e.matches){
          duplicates.replaceChildren(el('h3','Compare with existing contacts'));
          for(const key of e.matches){
            const existing=book.cards[key].fields;
            duplicates.append(button('Review update · '+name(existing),()=>{
              const merged={...existing};
              for(const [k,v] of Object.entries(values))if(v&&(!existing[k]||k==='source'))merged[k]=v;
              edit(key,merged,incoming,lead,'Suggested details · '+Object.values(values).filter(Boolean).join(' · '));
            }));
          }
          duplicates.scrollIntoView();
        }
        throw e;
      }
    },'primary');
    form.onsubmit=e=>e.preventDefault();form.append(grid,options,duplicates,save);
    if(c)form.append(button(c.linked?'Disconnect phone':'Archive',async()=>{
      if(confirm(c.linked?'Stop synchronization? Existing copies remain on devices.':'Archive and revoke sharing?'))
        await apply({id,action:c.linked?'disconnect':'archive'});
    }));
    body.append(form);
  }
  window.SalusContacts={start,clear};
  window.addEventListener('pagehide',clear);
})();
