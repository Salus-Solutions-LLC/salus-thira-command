/* Capture is an explicit local action. No automatic camera use or recording transfer. */
window.SalusPodcast=(()=>{
  "use strict";
  let closeActive=null;
  const pad=n=>String(n).padStart(2,"0");
  const clock=n=>[Math.floor(n/3600),Math.floor(n/60)%60,n%60].map(pad).join(":");
  const html=`<div class="spTop"><span>Salus Solutions · Podcast</span><button type="button" data-act="close">Close</button></div>
    <p class="spType"></p><h2 id="sp-subject"></h2>
    <div class="spMode" role="group" aria-label="Interview location">
      <button type="button" data-act="remote" aria-pressed="true">Remote interview</button>
      <button type="button" data-act="room" aria-pressed="false">In the same room</button>
    </div>
    <div class="spColumns">
    <section data-box="remote">
      <h3>Record the meeting in Teams</h3>
      <p>Use the organizer’s meeting so everyone who joins can be included. This page can only record your own device.</p>
      <ol><li>Check the topic, guest list, recording permission and intended use with every participant.</li>
      <li>Test the sound and camera with each guest. If anyone declines recording, leave it off.</li>
      <li>After consent, use the meeting’s recording and transcription controls. Check that the recording indicator appears.</li>
      <li>Stop recording before the private conversation. Confirm the recording opens, then keep the original in the approved workspace.</li></ol>
      <p class="spNote">Recording permission and permission to publish are separate. Keep private information out of the interview.</p>
    </section>
    <section data-box="room" hidden>
      <h3>Use this camera and microphone</h3>
      <p>For people in this room. Remote voices and other apps are outside this recording.</p>
      <div class="spView"><video playsinline muted aria-label="Camera preview"></video><span>Camera off</span></div>
      <div class="spStatus"><strong role="status" aria-live="polite">Ready for a device check</strong><time>00:00:00</time></div>
      <label class="spMeter" hidden>Input level <meter min="0" max="1" value="0"></meter></label>
      <label class="spCheck"><input type="checkbox" data-field="consent">Everyone here agrees to this recording. I have documented the permissions.</label>
      <div class="spButtons">
        <button type="button" data-act="preview" class="spPrimary" disabled>Check camera and sound</button>
        <button type="button" data-act="start" class="spPrimary" hidden>Start recording</button>
        <button type="button" data-act="pause" hidden>Pause</button>
        <button type="button" data-act="stop" hidden>Stop</button>
        <a data-act="save" class="spPrimary" hidden>Save recording</a>
        <button type="button" data-act="reset" hidden>New recording</button>
      </div>
      <p data-warning role="alert"></p>
      <p class="spNote">Keep this window open while recording. Save the file to approved storage before closing. The recording stays on this device.</p>
    </section>
    <aside><h3>Interview guide</h3><p class="spBody"></p>
      <details><summary>Before you finish</summary>
        <p>Ask what the evidence supports, what remains uncertain and what the audience can test. Confirm any limits on names, quotations and publication.</p>
      </details>
    </aside></div>`;

  function open({title,step,guide,personal=false,mount=null}){
    if(closeActive&&!closeActive())return;
    if(!["interview","panel"].includes(step))return;
    const box=document.createElement(mount?"section":"dialog");
    box.className="salPodcast";box.setAttribute("aria-labelledby","sp-subject");box.innerHTML=html;
    (mount||document.body).append(box);
    const find=q=>box.querySelector(q),btn=id=>find('[data-act="'+id+'"]');
    const display=find(".spView"),video=find("video"),consent=find("[data-field=consent]");
    const status=find(".spStatus strong"),warn=find("[data-warning]"),duration=find("time");
    find("#sp-subject").textContent=title;
    find(".spType").textContent=step==="panel"
      ?(personal?"Step 5 · Panel discussion":"Step 5 · Expert panel podcast")
      :(personal?"Step 2 · Personal interview":"Step 2 · Single-expert podcast");
    find(".spBody").textContent=guide;
    let state="idle",stream=null,rec=null,chunks=[],blobUrl="",elapsed=0,since=0,interval=0;
    let bytes=0,closed=false,interrupt=false,pending=0,format="";
    const firstParty=()=>window.self===window.top&&window.isSecureContext;
    const ticking=()=>duration.textContent=clock(Math.floor((elapsed+(since?performance.now()-since:0))/1000));
    function stopTime(){if(since)elapsed+=performance.now()-since;since=0;clearInterval(interval);ticking()}
    function revoke(){if(blobUrl){URL.revokeObjectURL(blobUrl);blobUrl=""}btn("save").removeAttribute("href")}
    let audio=null,animation=0;
    function sound(s){
      const AC=window.AudioContext||window.webkitAudioContext;
      if(!AC)return;
      try{
        audio=new AC();const analyser=audio.createAnalyser(),level=find("meter");
        analyser.fftSize=1024;
        audio.createMediaStreamSource(s).connect(analyser);
        const data=new Uint8Array(analyser.fftSize);find(".spMeter").hidden=false;
        const measure=()=>{
          if(!audio||stream!==s)return;
          analyser.getByteTimeDomainData(data);
          let peak=0;for(const value of data)peak=Math.max(peak,Math.abs(value-128));
          level.value=Math.min(1,peak/92);animation=requestAnimationFrame(measure);
        };
        audio.resume().catch(()=>{});measure();
      }catch{find(".spMeter").hidden=true}
    }
    function release(){
      cancelAnimationFrame(animation);if(audio)audio.close().catch(()=>{});audio=null;find(".spMeter").hidden=true;
      if(stream){for(const t of stream.getTracks()){t.onended=null;t.stop()}}
      stream=null;video.srcObject=null;
    }
    function stateTo(next,label){
      state=next;box.dataset.state=next;status.textContent=label;
      const recording=["recording","paused"].includes(next);
      const saved=next==="review";
      for(const key of ["remote","room"])btn(key).disabled=!(saved||next==="idle");
      consent.disabled=next!=="idle";
      btn("preview").disabled=!consent.checked;btn("preview").hidden=next!=="idle";
      btn("start").hidden=next!=="preview";
      btn("pause").hidden=!recording;btn("pause").textContent=next==="paused"?"Resume":"Pause";
      btn("stop").hidden=!recording&&next!=="preview";
      btn("stop").textContent=next==="preview"?"Turn off devices":"Stop recording";
      btn("save").hidden=!saved;btn("reset").hidden=!saved;
      display.querySelector("span").hidden=Boolean(stream||blobUrl);
      display.dataset.live=String(next==="recording");
    }
    function reset(){
      ++pending;stopTime();release();video.pause();video.removeAttribute("src");video.load();
      video.controls=false;video.muted=true;revoke();chunks=[];rec=null;bytes=0;interrupt=false;
      elapsed=0;ticking();consent.checked=false;warn.textContent="";
      stateTo("idle","Ready for a device check");
    }
    const prevent=e=>{
      if(!["idle","preview"].includes(state)){e.preventDefault();e.returnValue=""}
    };
    function close(force=false){
      if(!force&&!["idle","preview","requesting"].includes(state)){
        if(["recording","paused","saving"].includes(state)){
          warn.textContent="Stop recording and save your file before closing.";return false
        }
        if(!confirm("Save the recording before closing. Close and clear this local copy?"))return false;
      }
      closed=true;reset();window.removeEventListener("beforeunload",prevent);
      window.removeEventListener("pagehide",leave);if(!mount)box.close();box.remove();closeActive=null;
      return true;
    }
    const leave=()=>close(true);
    closeActive=close;window.addEventListener("beforeunload",prevent);window.addEventListener("pagehide",leave);
    if(mount)btn("close").hidden=true;
    else{box.oncancel=e=>{e.preventDefault();close()};box.showModal()}
    const select=m=>{
      for(const name of ["remote","room"]){
        btn(name).setAttribute("aria-pressed",String(name===m));
        find('[data-box="'+name+'"]').hidden=name!==m;
      }
      if(m!=="room")video.pause()
    };
    consent.onchange=()=>{btn("preview").disabled=!consent.checked};
    function finish(){
      stopTime();
      if(state==="preview"||state==="requesting"){reset();return}
      if(!["recording","paused"].includes(state))return;
      stateTo("saving","Preparing your file");
      if(rec.state!=="inactive")rec.stop();
      release();
    }
    function fail(msg){reset();warn.textContent=msg}
    async function preview(){
      if(state!=="idle"||!consent.checked||closed)return;
      if(!firstParty()||!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder?.isTypeSupported){
        warn.textContent="This browser cannot record here. Use the approved meeting recorder instead.";return
      }
      format=['video/mp4;codecs=avc1.42E01E,mp4a.40.2','video/mp4','video/webm;codecs=vp8,opus','video/webm']
        .find(t=>MediaRecorder.isTypeSupported(t));
      if(!format){warn.textContent="This browser has no supported video recorder.";return}
      const token=++pending;warn.textContent="";stateTo("requesting","Waiting for device access");
      try{
        const s=await navigator.mediaDevices.getUserMedia({
          audio:{echoCancellation:true,noiseSuppression:true},
          video:{width:{ideal:1280},height:{ideal:720},frameRate:{ideal:24,max:30}}});
        if(closed||token!==pending){s.getTracks().forEach(t=>t.stop());return}
        stream=s;
        if(s.getAudioTracks().length!==1||s.getVideoTracks().length!==1)throw Error("Both tracks required");
        for(const track of s.getTracks())track.onended=()=>{
          interrupt=true;finish();warn.textContent="A device disconnected. Check the recording before continuing.";
        };
        video.srcObject=s;video.muted=true;await video.play();
        if(token===pending&&stream===s){sound(s);stateTo("preview","Preview only · Check sound and framing")}
      }catch{
        if(!closed&&token===pending)fail("Camera or microphone unavailable. Check browser permissions or use Teams.")
      }
    }
    function start(){
      if(closed||state!=="preview"||!consent.checked||!stream)return;
      try{
        rec=new MediaRecorder(stream,{mimeType:format,videoBitsPerSecond:1500000,audioBitsPerSecond:128000});
        const take=rec;
        take.ondataavailable=e=>{
          if(closed||take!==rec||!e.data.size)return;
          chunks.push(e.data);bytes+=e.data.size;
          if(bytes>=224*1024*1024&&state!=="saving"){
            finish();warn.textContent="Save this segment, then start a new recording."
          }
        };
        take.onerror=()=>{interrupt=true;finish()};
        take.onstop=()=>{
          if(closed||take!==rec)return;
          stopTime();release();
          if(!bytes){fail("No recording was captured. Check both devices before retrying.");return}
          const media=new Blob(chunks,{type:take.mimeType||format});
          chunks=[];blobUrl=URL.createObjectURL(media);
          video.muted=false;video.src=blobUrl;video.controls=true;
          const link=btn("save");link.href=blobUrl;
          const stamp=new Date().toISOString().slice(0,19).replace(/[-:]/g,"");
          link.download="Salus-"+step+"-"+stamp+"Z."+(media.type.includes("mp4")?"mp4":"webm");
          stateTo("review",interrupt?"Interrupted · Check your file":"Review and save your recording");
          if(interrupt)warn.textContent="The recording ended early. Check the file and recover any missing part.";
          link.focus();
        };
        take.start(2000);since=performance.now();interval=setInterval(ticking,500);
        stateTo("recording","Recording video and audio");
      }catch{fail("Recording could not start. Both devices have been turned off.")}
    }
    box.onclick=async e=>{
      const action=e.target.closest("[data-act]")?.dataset.act;if(!action)return;
      if(action==="remote"||action==="room")select(action);
      if(action==="preview")await preview();
      if(action==="close")close();
      if(action==="start")start();
      if(action==="stop")finish();
      if(action==="pause"&&state==="paused"&&rec.state==="paused"){
        stream.getTracks().forEach(t=>t.enabled=true);rec.resume();since=performance.now();
        interval=setInterval(ticking,500);stateTo("recording","Recording video and audio")
      }else if(action==="pause"&&state==="recording"&&rec.state==="recording"){
        rec.pause();stream.getTracks().forEach(t=>t.enabled=false);stopTime();stateTo("paused","Recording paused")
      }
      if(action==="reset"&&state==="review"&&confirm("Have you saved your recording? Starting over clears this local copy."))reset()
    };
    stateTo("idle","Ready for a device check");
  }
  return {open,clear:()=>closeActive?.(true)};
})();
