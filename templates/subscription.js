const config=__CONFIG__,get=id=>document.getElementById(id);
const types=['newsletter','news','alerts','materials'];
const topics=get('topics'),list=get('list'),notice=get('notice');
let revision=0,busy=false,proof='';
const boxes=config.topics.map(([k,t])=>{
 const label=document.createElement('label'),box=document.createElement('input');
 box.type='checkbox';box.value=k;label.append(box,document.createTextNode(t));list.append(label);return box
});
const checked=()=>boxes.filter(b=>b.checked).map(b=>b.value);
const current=()=>({kinds:types.filter(t=>get(t).checked),topics:checked(),frequency:get('frequency').value,paused:get('paused').checked,revision});
function update(){
 const n=checked().length;get('counter').textContent='Choose topics · '+n+' selected';
 get('frequency').disabled=!get('materials').checked;
 get('match').textContent=get('paused').checked?'Updates are paused.':n&&get('alerts').checked&&get('news').checked?'When the same item matches news and topic alerts, you receive it once.':'';
 notice.textContent=''
}
function show(v){
 for(const t of types)get(t).checked=v.kinds.includes(t);
 for(const b of boxes)b.checked=v.topics.includes(b.value);
 const remaining=checked().length;
 const retired=get('retired');
 retired.hidden=remaining===v.topics.length;
 if(!retired.hidden){
  if(!remaining){
   get('alerts').checked=false;
   get('materials').checked=false;
  }
  retired.textContent=remaining
   ?'Some of your topics are no longer available. Saving will keep only the topics you select here.'
   :'Your previous topics are no longer available. Saving will remove those selections. You can still choose newsletters and news alerts.';
 }else retired.textContent='';
 get('frequency').value=v.frequency;get('paused').checked=v.paused;revision=v.revision;update()
}
async function call(action,data){
 const r=await fetch(location.pathname.replace(/\/$/,'')+'/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Library-Proof':proof},body:JSON.stringify(data),cache:'no-store',redirect:'error'});
 if(!r.ok)throw Error('Reopen your preferences and try again.');return r.json()
}
get('panel').onchange=e=>{if(e.target.id==='filter')return;update();if(['alerts','materials'].includes(e.target.id)&&e.target.checked&&!checked().length)topics.open=true};
get('filter').oninput=()=>{let n=0;for(const b of boxes){b.parentNode.hidden=!b.parentNode.textContent.toLowerCase().includes(get('filter').value.trim().toLowerCase());if(!b.parentNode.hidden)n++}get('empty').hidden=!!n};
get('open').onclick=()=>{let p=get('panel');p.hidden=!p.hidden;get('intro').hidden=!p.hidden;get('open').setAttribute('aria-expanded',String(!p.hidden));notice.textContent=''};
get('request').onclick=()=>{
 if(!config.preview){if(config.application)location.assign(config.application);return}
 get('request').hidden=true;get('pending').hidden=false;notice.textContent='Preview · Board request pending. Email choices are unchanged.'
};
async function save(stop){
 if(busy)return;
 const v=stop?{revision,kinds:[],topics:[],frequency:'weekly',paused:false}:current();
 if(v.kinds.some(k=>['alerts','materials'].includes(k))&&!v.topics.length){
 topics.open=true;get('filter').focus();notice.textContent='Choose at least one topic or turn off topic alerts and new materials.';return}
 if(!v.kinds.some(k=>['alerts','materials'].includes(k)))v.topics=[];
 busy=true;
 try{
 const result=config.preview?v:await call('save',v);
 show(result);topics.open=false;
 notice.textContent=(config.preview?'Preview · ':'')+(!result.kinds.length?'All updates are off.':result.paused?'Updates paused.':'Email choices saved.')+(config.application||config.preview?' Board access is unchanged.':'')
 }catch{notice.textContent='Changes unconfirmed. Reopen your preferences and try again.'}
 finally{busy=false}
}
get('stop').onclick=()=>save(true);get('apply').onclick=()=>save(false);
update();
if(!config.topics.length){
 for(const k of ['alerts','materials','frequency'])get(k).closest('label').hidden=true;
 topics.hidden=true;
}
if(!config.preview){
 get('open').hidden=true;
 get('panel').hidden=false;
 get('intro').hidden=true;
 get('settings').hidden=true;
 get('actions').hidden=true;
 get('signin').hidden=false;
 if(!config.application)get('request').closest('article').remove();
 get('signin').onsubmit=async e=>{
 e.preventDefault();if(busy)return;busy=true;
 try{await call('link',{email:get('email').value.trim()});get('email').value='';notice.textContent='Check your email for a private link to sign up or manage your preferences.'}
 catch{notice.textContent='Unable to request a link. Please try again later.'}finally{busy=false}
 };
 const token=location.hash.slice(1);
 history.replaceState(null,'',location.pathname);
 if(token){
 call('verify',{token}).then(v=>{proof=v.proof;show(v);get('signin').hidden=true;get('settings').hidden=false;get('actions').hidden=false;get('settings').scrollIntoView()}).catch(()=>{notice.textContent='Please request a fresh link.'})
 }
}