"""Private timed draft from a screened, consented English recording.

The original stays unchanged. Never send audio or transcript text to a model,
event, site, email worker or another organization.
"""
import hashlib
import re
import shutil
import tempfile
import textwrap
from pathlib import Path

from salcapa_flywheel_media import (
    MAX_CAPTIONS, MAX_MOVIE, command, fingerprint, fixed, gate, inspect_movie, segment,
    validate_captions,
)
from salcapa_flywheel_run import WaitFor


def stamp(ms):
    hours,rem=divmod(ms,3600000)
    minutes,rem=divmod(rem,60000)
    seconds,frac=divmod(rem,1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{frac:03d}"


def cues(text,offset,length):
    last=0
    found=[]
    for line in text.splitlines():
        if line=="[Processing limitations]":
            break
        row=re.fullmatch(r"\[([0-9]{1,4})\.([0-9]{3})–([0-9]{1,4})\.([0-9]{3}) seconds\] (.+)",line)
        if not row:
            gate(not line.strip() or line=="[English spoken-word transcript — Derived — Unverified]","evidence")
            continue
        start=int(row[1])*1000+int(row[2])
        end=int(row[3])*1000+int(row[4])
        # A draft cannot silently repair an overlap, omit an utterance or invent a time.
        gate(last<=start<end<=length and not re.search(r"[<>\x00-\x1f\u202a-\u202e\u2066-\u2069]",row[5]),"evidence")
        words=textwrap.wrap(row[5],width=72,break_long_words=False,break_on_hyphens=False)
        gate(1<=len(words)<=4 and all(len(w)<=130 for w in words),"evidence")
        found.append((offset+start,offset+end,"\n".join(words)))
        last=end
    gate(found,"evidence")
    return found


def speech(wav):
    # Reuse the deployed worker's asset integrity, environment, file and CPU limits.
    try:
        from salcapa_audio_video_processing import _decode_media
        text,method,truncated,_,_=_decode_media(wav.read_bytes(),"approved.wav","audio/wav")
    except Exception:
        raise WaitFor("evidence") from None
    gate(not truncated,"evidence")
    return text,hashlib.sha256(method.encode()).hexdigest()


def prepare(source_dir,output_dir,step,entry,current):
    gate(step in {"interview","panel"} and entry.get("step")==step
         and entry.get("language")=="en" and all(entry.get(k) is True for k in
         ("rights","privacy","reuse","participant_permissions","screened","editing_rights","transcribe")))
    first,end=segment(entry)
    source=fixed(source_dir,step+".mp4",MAX_MOVIE,"recording")
    gate(current() and fingerprint(source)==entry["movie"])
    gate(output_dir.resolve()==output_dir and output_dir.is_dir() and not output_dir.is_symlink()
         and source_dir!=output_dir,"setup")
    times=[]
    provenance=[]
    with tempfile.TemporaryDirectory(prefix="speech-",dir=output_dir) as temp:
        folder=Path(temp)
        shutil.copyfile(source,folder/"screened.mp4")
        gate(fingerprint(folder/"screened.mp4")==entry["movie"])
        length,_=inspect_movie(folder,"screened.mp4")
        gate(end<=length+40,"evidence")
        # Cap each mono PCM buffer at about 39 MB even for a long panel.
        for pos in range(first,end,1200000):
            length=min(1200000,end-pos)
            gate(current())
            with tempfile.TemporaryDirectory(prefix="part-",dir=folder) as part:
                target=Path(part)/"clip.wav"
                command("ffmpeg",["-nostdin","-n","-threads","1","-ss",f"{pos/1000:.3f}",
                    "-protocol_whitelist","file","-f","mov","-i","screened.mp4",
                    "-t",f"{length/1000:.3f}","-vn","-map","0:a:0","-map_metadata","-1",
                    "-map_chapters","-1","-ac","1","-ar","16000","-c:a","pcm_s16le",
                    "-fs","39000000",str(target)],folder,140)
                text,method=speech(fixed(Path(part),"clip.wav",39000000,"evidence"))
                times.extend(cues(text,pos-first,length))
                provenance.append(method)
        body="\n\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{words}" for i,(a,b,words) in enumerate(times,1))+"\n"
        validate_captions(body,end-first)
        raw=body.encode()
        gate(0<len(raw)<=MAX_CAPTIONS,"evidence")
        sha=hashlib.sha256(raw).hexdigest()
        target=output_dir/(sha+".draft.srt")
        gate(current() and fingerprint(source)==entry["movie"])
        if not target.exists():
            with target.open("xb") as f:
                f.write(raw)
        gate(fingerprint(fixed(output_dir,target.name,MAX_CAPTIONS))==sha)
        return {"draft":sha,"recording":entry["movie"],"cue_count":len(times),
                "source_start":first,"source_end":end,"worker":provenance}
