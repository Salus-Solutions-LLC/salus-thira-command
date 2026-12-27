// Offline COP. No network geocoding, storage, external tiles or inferred locations.
window.SalusGeography = (() => {
  'use strict';
  const groups = {intelligence:'Intelligence', alerts:'Alerts', accepted_risks:'Risks',
    operations:'Operations', engagements:'Engagements', deliverables:'Reports',
    observations:'Observations', member_assessments:'Assessments', threads:'Messages',
    decision_requests:'Decisions'};
  const valid = (lon,lat) => Number.isFinite(lon) && Math.abs(lon)<=180 &&
    Number.isFinite(lat) && Math.abs(lat)<=90;
  const references = new Map([
    ['community','Approximate community reference · supply boundary unknown'],
    ['airport','Airport reference · exact disruption site unknown'],
    ['country','Country reference · travel advice'],
    ['statistic','Country or territory reference · historical rate'],
    ['corridor','Road corridor envelope · not a closure boundary']
  ]);
  function guidance(key) {
    if(key==='water')return 'Confirm the service area with the water authority.';
    if(key==='crime')return 'Review the statistical area. Regional and income groups have no single position.';
    if(key==='faa')return 'Check the airport or airspace program with the FAA.';
    if(['tube','rail','roads'].includes(key))return 'Check TfL for the affected line segment.';
    if(key==='fda')return 'Verify the affected distribution area in the recall notice.';
    if(key==='nhc')return 'Check the bulletin for an active advisory area.';
    if(key==='investigate')return 'Directory entry. Verify any operational location separately.';
    if(key)return 'Check the source for a stated location. Publisher addresses do not establish incident locations.';
    return 'Review the original record and confirm an authorized location with its owner.';
  }
  function locate(item, staff, external) {
    // Only explicitly authorized geometry or an already visible staff location.
    const raw = external ? item.public_geometry : item.cop_geometry;
    const g = external && raw?.reference ? {...raw,type:raw.reference_type} : raw;
    if (g != null) {
      if (!external && (g.visibility!=='released' && !(staff && g.visibility==='staff'))) return null;
      const points = g.type==='Point' ? [g.coordinates] : g.type==='LineString' ? g.coordinates :
        g.type==='Polygon' && g.coordinates?.length===1 ? g.coordinates[0] : null;
      if (!Array.isArray(points) || points.length>3000 ||
          points.length < ({Point:1,LineString:2,Polygon:4}[g.type] || Infinity) ||
          !points.every(p=>Array.isArray(p)&&p.length===2&&valid(...p))) return null;
      if (g.type==='Polygon' && points[0].join()!==points.at(-1).join()) return null;
      if (points.some((p,i)=>i && Math.abs(p[0]-points[i-1][0])>180)) return null;
      if(external && g.reference){
        if(!references.has(g.reference) || g.type!==(g.reference==='corridor'?'Polygon':'Point'))return null;
        return {points,kind:g.type,label:references.get(g.reference),reference:true};
      }
      return {points,kind:g.type,label:g.type==='Point'?'Source point':g.type==='Polygon'?'Reported area':'Reported route'};
    }
    if (!staff || external || typeof item.location!=='string') return null;
    const text=item.location.trim();
    const pair=/^([+-]?\d{1,2}(?:\.\d+)?)\s*,\s*([+-]?\d{1,3}(?:\.\d+)?)$/.exec(text);
    if (pair && valid(+pair[2],+pair[1]) && (+pair[1] || +pair[2]))
      return {points:[[+pair[2],+pair[1]]],kind:'Point',label:'Reported coordinates'};
    const city=window.SalusCopPublicMaps?.cityCenter(text);
    return city ? {points:[city],kind:'Point',reference:true,label:'Approximate city center'} : null;
  }
  let dispose,refresh;
  function clear(){dispose?.();dispose=refresh=null}
  function mount(host,data,staff,allowed) {
    clear();
    if(!allowed() || !host) return;
    const root=document.createElement('section');
    root.className='cop-geo card';
    root.setAttribute('aria-label','Geographic picture');
    root.innerHTML='<header><h2>Geographic picture</h2><div><button type="button" aria-label="Zoom out">−</button><button type="button" aria-label="Zoom in">+</button><button type="button">World</button></div></header>'+
      '<div class="geo-tools"><select aria-label="Information layer"><option value="">All layers</option></select><select aria-label="Location status"><option value="">All records</option><option value="mapped">On map</option><option value="reference">Reference locations</option><option value="missing">Location required</option></select><input type="search" aria-label="Find a record" placeholder="Find a record"></div>'+
      '<div class="geo-body"><div><div class="geo-frame"><svg viewBox="0 0 1080 540" role="img" aria-label="Geographic overview. Use the adjacent list to inspect each location."><image width="1080" height="540" href="/static/cop-land.svg"/><g></g></svg><div class="geo-pins"></div></div>'+
      '<small>Natural Earth · Overview only. Dashed markers show reference positions, not incident sites. Amber marks show unvetted public data. References use Natural Earth, OurAirports and Canadian Geographical Names under the Open Government Licence – Canada.</small></div>'+
      '<div><strong role="status"></strong><div class="geo-list"></div></div></div>';
    host.after(root);
    const q=s=>root.querySelector(s);
    const [layer,status]=root.querySelectorAll('select'), find=q('input'), list=q('.geo-list'),
      svg=q('svg'), pins=q('.geo-pins'), paths=q('g');
    const local=[];
    function make(item,group,external=false,key='') {
      return {title:String(item.title||item.subject||item.name||item.report_type||item.trigger_type||group+' '+(item.id||'')),
        group,external,key,where:locate(item,staff,external),state:String(item.status||item.priority||'')};
    }
    for(const section of [data.see,data.coordinate,data.act,data.map_remaining])
      for(const [key,items] of Object.entries(section||{}))
        if(Array.isArray(items)) for(const item of items) local.push(make(item,groups[key]||key));
    let rows=local,zoom=1,x=540,y=270,selected=null;
    const permitted=()=>root.isConnected && allowed();
    const project=([lon,lat])=>[(180+lon)*3,(90-lat)*3];
    function draw(){
      if(!permitted()) return clear();
      const w=1080/zoom,h=540/zoom;
      x=Math.max(w/2,Math.min(1080-w/2,x)); y=Math.max(h/2,Math.min(540-h/2,y));
      svg.setAttribute('viewBox',[x-w/2,y-h/2,w,h].join(' '));
      list.replaceChildren();pins.replaceChildren();paths.replaceChildren();
      const visible=rows.filter(r=>(!layer.value||layer.value===r.group)&&
        (!status.value||(status.value==='reference'?r.where?.reference:Boolean(r.where)===(status.value==='mapped')))&&
        r.title.toLowerCase().includes(find.value.trim().toLowerCase()));
      const n=visible.filter(r=>r.where).length;
      const refs=visible.filter(r=>r.where?.reference).length;
      q('[role=status]').textContent=n+' mapped · '+(visible.length-n)+' location required'+
        (refs?' · '+refs+' reference locations included':'');
      const stacks=new Map();
      for(const r of visible){
        const line=document.createElement(r.where?'button':'div');
        if(r.where)line.type='button';
        line.className='geo-row';
        line.textContent=r.title;
        const note=document.createElement('small');
        note.textContent=[r.group,r.state,r.where?.label||'Location required · '+guidance(r.key)].filter(Boolean).join(' · ');
        line.append(note);list.append(line);
        if(!r.where)continue;
        const coords=r.where.points.map(project);
        const [a,b]=coords[0];
        const focus=()=>{
          if(!permitted())return clear();
          selected=r;x=a;y=b;const xs=coords.map(t=>t[0]),ys=coords.map(t=>t[1]);
          if(coords.length===1)zoom=Math.max(zoom,4);
          else{
            x=(Math.min(...xs)+Math.max(...xs))/2;
            y=(Math.min(...ys)+Math.max(...ys))/2;
            zoom=Math.max(1,Math.min(32,850/(Math.max(...xs)-Math.min(...xs)),425/(Math.max(...ys)-Math.min(...ys))));
          }
          draw();
          q('.geo-row[aria-pressed=true]')?.focus({preventScroll:true});
          list.scrollTop=q('.geo-row[aria-pressed=true]')?.offsetTop||0;
        };
        line.onclick=focus;line.setAttribute('aria-pressed',String(selected===r));
        if(coords.length>1){
          const p=document.createElementNS('http://www.w3.org/2000/svg','path');
          p.setAttribute('d','M'+coords.map(t=>t.join(',')).join('L')+(r.where.kind==='Polygon'?'Z':''));
          p.setAttribute('fill',r.where.kind==='Polygon'?'#42779944':'none');
          p.setAttribute('stroke',selected===r?'#b1461b':'#255778');
          p.setAttribute('stroke-width',2/zoom);paths.append(p);
        }
        const left=(a-x)/w+0.5,top=(b-y)/h+0.5;
        if(left<0||left>1||top<0||top>1)continue;
        const k=a+','+b;
        if(!stacks.has(k))stacks.set(k,{left,top,items:[]});
        stacks.get(k).items.push(r);
      }
      for(const {left,top,items} of stacks.values()){
        const pin=document.createElement('button');
        pin.type='button';pin.style.left=(left*100)+'%';pin.style.top=(top*100)+'%';
        pin.className=(items.some(r=>r.external)?'public ':'')+(items.some(r=>r.where.reference||r.where.label.startsWith('Approximate'))?'approx ':'')+(items.includes(selected)?'picked':'');
        pin.title=items.map(r=>r.title+(r.where.reference?' · '+r.where.label:'')).join(' · ');pin.setAttribute('aria-label',pin.title);
        pin.textContent=items.length>1?String(items.length):'';
        pin.onclick=()=>{const r=items[(items.indexOf(selected)+1)%items.length];list.children[visible.indexOf(r)].click()};
        pins.append(pin);
      }
    }
    const rebuild=extra=>{
      rows=local.concat(extra);
      const old=layer.value;
      layer.replaceChildren(new Option('All layers',''));
      for(const label of new Set(rows.map(r=>r.group)))layer.add(new Option(label,label));
      if(rows.some(r=>r.group===old))layer.value=old;
      if(!rows.includes(selected))selected=null;
      draw();
    };
    refresh=feeds=>rebuild(feeds.flatMap(f=>[...(f.samples||[]),...(f.map_remaining||[])]
      .map(i=>make(i,'Unvetted · '+f.name,true,f.key))));
    const timer=setInterval(()=>{if(!permitted())clear()},750);
    dispose=()=>{clearInterval(timer);root.remove()};
    const [out,plus,world]=root.querySelectorAll('header button');
    out.onclick=()=>{zoom=Math.max(1,zoom/2);draw()};
    plus.onclick=()=>{zoom=Math.min(32,zoom*2);draw()};
    world.onclick=()=>{zoom=1;selected=null;draw()};
    for(const input of [layer,status,find])input.oninput=()=>{selected=null;zoom=1;draw()};
    let drag;
    svg.onpointerdown=e=>{drag=[e.clientX,e.clientY,x,y];svg.setPointerCapture(e.pointerId)};
    svg.onpointermove=e=>{if(drag){const scale=1080/zoom/svg.clientWidth;x=drag[2]+(drag[0]-e.clientX)*scale;y=drag[3]+(drag[1]-e.clientY)*scale;draw()}};
    svg.onlostpointercapture=()=>{drag=null};
    rebuild([]);
  }
  return Object.freeze({mount,clear,feeds:rows=>refresh?.(rows),locate});
})();
