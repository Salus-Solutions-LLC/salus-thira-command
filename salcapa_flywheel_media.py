"""Make one bounded derivative from screened local MP4 and approved closed captions."""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from salcapa_flywheel_run import WaitFor

MAX_MOVIE = 256*1024*1024
MAX_CAPTIONS = 1024*1024
MAX_MS = 90*60*1000


def gate(condition, state="clearance"):
    if not condition:
        raise WaitFor(state)


def fixed(parent, name, limit, pending="clearance"):
    directory = Path(parent)
    p = directory / name
    gate(directory.is_absolute() and directory.resolve() == directory
         and directory.is_dir() and not directory.is_symlink(), "setup")
    gate(p.parent == directory and p.resolve().parent==directory and not p.is_symlink()
         and p.is_file() and p.stat().st_nlink==1 and 0 < p.stat().st_size <= limit, pending)
    return p


def fingerprint(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def command(tool, args, folder, seconds, want_json=False):
    program = shutil.which(tool)
    gate(program is not None, "setup")
    # No auth headers, service configuration, private transcripts or tokens in
    # child environment, command arguments or logs.
    environment = {k:v for k,v in os.environ.items()
                   if k.upper() in {"SYSTEMROOT","WINDIR","TEMP","TMP","PATH","LD_LIBRARY_PATH"}}
    try:
        run = subprocess.run([program,"-hide_banner","-v","error",*args], cwd=folder,
                             env=environment, shell=False, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE if want_json else subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, timeout=seconds, check=True)
        if want_json:
            return json.loads(run.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        raise WaitFor("evidence") from None


def inspect_movie(folder, name):
    d = command("ffprobe",["-protocol_whitelist","file","-f","mov",
        "-show_entries","format=duration:stream=codec_type,width,height,codec_name",
        "-of","json",name],folder,15,True)
    streams = d.get("streams", [])
    videos = [s for s in streams if s["codec_type"]=="video"]
    audio = [s for s in streams if s["codec_type"]=="audio"]
    gate(len(videos)==len(audio)==1 and len(streams)<=3, "evidence")
    gate(0 < videos[0]["width"] <= 3840 and 0 < videos[0]["height"] <= 3840, "evidence")
    length = float(d["format"]["duration"])*1000
    gate(math.isfinite(length) and 0 < length <= MAX_MS, "evidence")
    return int(round(length)),streams


def segment(manifest):
    start,end = manifest["start_ms"], manifest["end_ms"]
    gate(type(start) is int and type(end) is int and 0 <= start < end <= MAX_MS
         and end-start>=1000)
    return start,end


def validate_captions(raw, duration):
    # The transcript is timed to the approved cut. Never silently shift it.
    pattern = r"([0-9]{2}):([0-5][0-9]):([0-5][0-9]),([0-9]{3})"
    last = 0
    for number,block in enumerate(re.split(r"\n\s*\n",raw.replace("\r\n","\n").strip()),1):
        lines = block.splitlines()
        gate(3<=len(lines)<=6 and lines[0]==str(number) and all(0 < len(l) <= 130 for l in lines[2:]))
        match = re.fullmatch(pattern+" --> "+pattern,lines[1])
        gate(match)
        times = [int(v) for v in match.groups()]
        a,b = [h*3600000+m*60000+s*1000+ms for h,m,s,ms in (times[:4], times[4:])]
        gate(last <= a < b <= duration)
        last = b
    gate(last>0)


def inputs(folder, step, record):
    gate(step in {"interview","panel"})
    source = fixed(folder,step+".mp4",MAX_MOVIE,"recording")
    caps = fixed(folder,step+".srt",MAX_CAPTIONS,"recording")
    gate(fingerprint(source)==record["movie"] and fingerprint(caps)==record["captions"])
    start,end = segment(record)
    validate_captions(caps.read_text("utf-8-sig"),end-start)
    return source,caps


def export(source_dir, output_dir, step, record, current):
    source,caps = inputs(source_dir,step,record)
    start,end = segment(record)
    gate(output_dir.resolve()==output_dir and output_dir.is_dir() and not output_dir.is_symlink()
         and source_dir != output_dir, "setup")
    gate(current())
    with tempfile.TemporaryDirectory(prefix="edit-",dir=output_dir) as tmp:
        work = Path(tmp)
        for p, target, key in ((source,"source.mp4","movie"),(caps,"captions.srt","captions")):
            shutil.copyfile(p,work/target)
            gate(fingerprint(work/target)==record[key])
        duration,_ = inspect_movie(work,"source.mp4")
        gate(end <= duration+40, "evidence")
        # Use only the authorized continuous selection. Retain speech order.
        # Normalize the spoken track, correct captions to MP4 timed text,
        # remove source metadata and make the file seekable on the web.
        gate(current())
        command("ffmpeg",["-nostdin","-n","-threads","2","-ss",f"{start/1000:.3f}",
            "-protocol_whitelist","file","-f","mov","-i","source.mp4",
            "-protocol_whitelist","file","-f","srt","-i","captions.srt",
            "-map","0:v:0","-map","0:a:0","-map","1:s:0","-map_metadata","-1","-map_chapters","-1",
            "-t",f"{(end-start)/1000:.3f}","-vf","scale=w='min(1920,iw)':h=-2:flags=lanczos,setsar=1",
            "-c:v","libx264","-crf","20","-preset","fast","-pix_fmt","yuv420p","-threads","2",
            "-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar","48000","-c:a","aac","-b:a","160k",
            "-c:s","mov_text","-metadata:s:s:0","language=eng","-movflags","+faststart",
            "-fs",str(MAX_MOVIE),"edited.mp4"],work,1800)
        new = fixed(work,"edited.mp4",MAX_MOVIE,"evidence")
        observed,streams = inspect_movie(work,"edited.mp4")
        gate(abs(observed-(end-start)) <= 175 and
             {s["codec_name"] for s in streams} == {"h264","aac","mov_text"},"evidence")
        gate(current() and fingerprint(source)==record["movie"] and fingerprint(caps)==record["captions"])
        sha = fingerprint(new)
        final = output_dir / (sha+".mp4")
        if not final.exists():
            with new.open("rb") as a, final.open("xb") as b:
                shutil.copyfileobj(a,b)
        gate(fingerprint(fixed(output_dir,sha+".mp4",MAX_MOVIE))==sha)
        # Companion audio stays in private staging. Sharing the video does not
        # grant audio distribution rights or grant access to the editor's copy.
        gate(current())
        command("ffmpeg",["-nostdin","-n","-threads","2","-protocol_whitelist","file",
            "-f","mov","-i","edited.mp4","-map","0:a:0","-vn","-map_metadata","-1",
            "-map_chapters","-1","-c:a","libmp3lame","-b:a","128k",
            "-ar","48000","-id3v2_version","0","-fs",str(MAX_MOVIE),"audio.mp3"],work,600)
        track = fixed(work,"audio.mp3",MAX_MOVIE,"evidence")
        info = command("ffprobe",["-protocol_whitelist","file","-f","mp3",
            "-show_entries","format=duration:stream=codec_name","-of","json","audio.mp3"],work,20,True)
        gate([s["codec_name"] for s in info.get("streams",[])] == ["mp3"]
             and abs(float(info["format"]["duration"])*1000-observed) <= 260, "evidence")
        sound = fingerprint(track)
        target = output_dir / (sound+".mp3")
        gate(current() and fingerprint(source)==record["movie"] and fingerprint(caps)==record["captions"])
        if not target.exists():
            with track.open("rb") as a, target.open("xb") as b:
                shutil.copyfileobj(a,b)
        gate(fingerprint(fixed(output_dir,sound+".mp3",MAX_MOVIE))==sound)
        return {"sha256":sha,"duration_ms":observed,"original":record["movie"],"audio":sound,
                "caption_sha256":record["captions"],"bytes":new.stat().st_size}
