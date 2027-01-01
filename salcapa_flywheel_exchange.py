"""Bind reviewed inputs and publisher receipts to one exact topic, turn and version."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
from types import SimpleNamespace
from urllib.parse import urlsplit

from salcapa_flywheel import digest, destinations
from salcapa_flywheel_delivery import deliver
from salcapa_flywheel_editor import clean
from salcapa_flywheel_media import MAX_MOVIE, export, fingerprint, fixed, gate, inputs, segment
from salcapa_flywheel_run import MEDIA, WaitFor, scoped

LABELS = {"intro":"Topic introduction", "paper":"White paper", "board":"Discussion",
          "interview":"Expert interview", "panel":"Expert panel", "after_action":"After-action report"}


def binding(job):
    return [job[k] for k in ("tenant","organization","topic","revision","turn")]


def packet_key(job):
    return digest(scoped(job["tenant"],job["organization"],job["topic"],job["turn"]))


def media_summary(job,step):
    return job["recording"][step]["summary"]


def publishable(job, step):
    # Never release private fields, interview guides or editorial instructions.
    if step in MEDIA:
        return media_summary(job, step)
    m = job["materials"][step]
    sources = []
    for i,url in enumerate(m["sources"],1):
        if "["+str(i)+"]" in m["body"]:
            sources.append(f"[{i}] {url}")
    gate(sources,"evidence")
    return m["body"]+"\n\nSources\n"+"\n".join(sources)


def evidence_id(job, step, kind):
    basis = [binding(job),job["source"],step,kind,job["materials"][step]["basis"]]
    if kind == "themes":
        basis.append(job["receipts"]["board"]["version"])
    if kind == "release":
        basis.extend([publishable(job, step),job["cut"].get(step),job["receipts"]])
    return digest(basis)


def reviewed(ok):
    gate(ok, "clearance")


class Exchange:
    """Intake is an operator-owned, read-only mount. Output has separate write access.

    Results can wait for external verification. A browser, recording, generated
    document, prompt or form value cannot supply an approval or a channel.
    """
    def __init__(self, core, catalog):
        self.core, self.catalog = core,catalog
        from salcapa_flywheel_outlets import Outlets
        self.outlets = Outlets(core,catalog)

    def location(self,job,label="INPUT"):
        name = f"SALUS_FLY_{label}_{job['tenant']}_{job['organization'].upper()}"
        base = Path(os.getenv(name,""))
        gate(base.is_absolute() and base.is_dir() and not base.is_symlink()
             and base.resolve()==base, "setup")
        folder = base / packet_key(job)
        gate(not folder.is_symlink() and folder.resolve()==folder,"setup")
        return folder

    def record(self, job, step, kind):
        pending = kind if kind in {"recording","themes"} else "clearance"
        folder = self.location(job)
        gate(folder.is_dir(),pending)
        path = fixed(folder,step+"-"+kind+".json",32768,pending)
        try:
            d = json.loads(path.read_bytes())
            reviewed(d["bind"]==binding(job) and d["scope"]==evidence_id(job,step,kind)
                     and d["owner"]==job["owner"] and type(d["owner"]) is int
                     and d["kind"]==kind and d["step"]==step)
            created = datetime.fromisoformat(d["reviewed_at"])
            end = datetime.fromisoformat(d["expires"])
            now = datetime.now(timezone.utc)
            reviewed(datetime.fromisoformat(job["created"])<=created<=now<end<=created+timedelta(days=31))
            reviewed(d["privacy"] is True and d["reuse"] is True and d["rights"] is True)
            reviewed(re.fullmatch("[a-f0-9]{64}",d["decision"]))
            if kind=="session":
                reviewed(step in MEDIA and d["screened"] is True and d["participant_permissions"] is True
                         and d["editing_rights"] is True and d["transcribe"] is True and d["language"]=="en")
                segment(d)
                reviewed(fingerprint(fixed(folder,step+".mp4",MAX_MOVIE))==d["movie"])
            elif kind in {"recording","themes"}:
                reviewed(d["deidentified"] is True and d["for_editor"] is True)
                clean(d["summary"],1600)
                if kind == "recording":
                    reviewed(d["screened"] is True and d["participant_permissions"] is True
                             and d["transcript_checked"] is True and d["editing_rights"] is True)
                    inputs(folder,step,d)
                    draft=job.get("caption_drafts",{}).get(step)
                    if draft:
                        reviewed(d["reviewed_draft"]==draft["draft"] and d["movie"]==draft["recording"]
                                 and (d["start_ms"],d["end_ms"])==(draft["source_start"],draft["source_end"]))
                else:
                    reviewed(d["board"]==self.catalog[job["topic"]]["board"])
            else:
                reviewed(d["release"] is True and d["sources_checked"] is True
                         and d["accessible"] is True and d["accuracy_checked"] is True)
                if step in MEDIA:
                    reviewed(d["recording"] == job["recording"][step]["decision"]
                             and d["cut"] == job["cut"][step]["sha256"])
                if step in ("paper","after_action"):
                    reviewed(d["layout_checked"] is True and d["render_checked"] is True
                             and d["approved_template"] is True and d["lessons_recorded"] is True
                             and re.fullmatch("[a-f0-9]{64}",d["document_sha256"]))
                    link = urlsplit(d["document_url"])
                    reviewed(link.scheme=="https" and link.netloc in {"www.salus.solutions","static.wixstatic.com"}
                             and not link.query and not link.fragment and link.path.lower().endswith((".docx",".pdf")))
            return d
        except (ValueError, TypeError, KeyError, OverflowError):
            raise WaitFor("clearance") from None

    def route(self,job,step,record):
        base = binding(job)
        bound = base+[step,"step",job["source"]]
        scope = json.dumps(bound,separators=(",",":"))
        route = destinations(base[0],SimpleNamespace(field="step",step=step,organization=base[1]),scope)
        if step in MEDIA:
            video = route.get("youtube")
            reviewed(video and video["sha256"] == job["cut"][step]["sha256"]
                     and video["privacy"]=="public" and "library" in route)
        elif step == "board":
            reviewed(set(route)=={"discussion"} and record["board"]==self.catalog[job["topic"]]["board"])
        else:
            reviewed(set(route)=={"library"})
        content = publishable(job, step)
        if step in {"paper","after_action"}:
            content += "\n\n"+record["document_url"]
        version = digest([scope,content,route])
        reviewed(record["version"]==version)
        return bound,scope,route,content,version

    def checked_recording(self,job,step):
        # An annotation can require a new release review but cannot rewrite
        # the interview that already took place or transfer its permissions.
        saved=job["recording"][step]
        revision=saved.get("source_revision",job["revision"])
        reviewed(type(revision) is int and 0<=revision<=job["revision"])
        original=self.record({**job,"revision":revision},step,"recording")
        reviewed(digest(original)==saved["evidence"] and original["decision"]==saved["decision"])
        return original

    def ready(self,job,step,op):
        if op=="transcribe":
            folder=self.location(job,"OUTPUT")
            gate(folder.is_dir() and folder.parent!=self.location(job).parent,"setup")
            return self.record(job,step,"session")
        if op=="recording":
            area=self.location(job)
            if not (area/(step+"-recording.json")).exists():
                if job.get("caption_drafts",{}).get(step):
                    raise WaitFor("captions")
                if (area/(step+"-session.json")).exists():
                    return self.ready(job,step,"transcribe")
            return self.record(job,step,op)
        if op=="themes":
            return self.record(job,step,op)
        if op=="cut":
            entry = self.checked_recording(job,step)
            folder = self.location(job,"OUTPUT")
            gate(folder.is_dir() and folder.parent!=self.location(job).parent,"setup")
            return entry
        if op=="release":
            entry = self.record(job,step,"release")
            if step in MEDIA:
                self.checked_recording(job,step)
                target = job["cut"][step]["sha256"]
                path = fixed(self.location(job,"OUTPUT"),target+".mp4",MAX_MOVIE)
                reviewed(fingerprint(path)==target)
            bound,_,route,_,version = self.route(job,step,entry)
            self.outlets.ready(bound,route,entry,version)
            return entry
        raise WaitFor("setup")

    def execute(self,job,step,op,current):
        record = self.ready(job,step,op)
        reviewed(current())
        if op=="transcribe":
            from salcapa_flywheel_transcript import prepare
            reviewed(digest(record)==job.get("transcript_approval"))
            info=prepare(self.location(job),self.location(job,"OUTPUT"),step,record,current)
            reviewed(record==self.ready(job,step,"transcribe"))
            return {"draft_caption":info}
        if op in {"recording","themes"}:
            reviewed(record["kind"]==op)
            return {"summary":record["summary"],"evidence":digest(record),"decision":record["decision"],
                    "source_revision":job["revision"]}
        if op=="cut":
            return export(self.location(job),self.location(job,"OUTPUT"),step,record,current)
        if step in {"paper","after_action"}:
            self.outlets.verify_document(record)
        return self.dispatch(job,step,record,current)

    def dispatch(self,job,step,record,current):
        tid,uid = job["tenant"],job["owner"]
        bound,scope,route,content,version = self.route(job,step,record)
        def authorize(b,owner,plan,tag):
            return (b==bound and owner==uid and plan==route and tag==version and current() and
                    self.ready(job,step,"release")==record)
        def video(b,sha):
            reviewed(b==bound and sha==job["cut"][step]["sha256"])
            path = fixed(self.location(job,"OUTPUT"),sha+".mp4",MAX_MOVIE)
            return self.outlets.video_token(bound),path.read_bytes()
        conn = self.core.db()
        try:
            reviewed(authorize(bound,uid,route,version))
            # Use the existing delivery claim and receipt, including its no-repeat
            # rule if a video, library or board acknowledgement is lost.
            inserted = conn.execute("""INSERT INTO discovery_work
                (tenant_id,scope,state,fingerprint,content,route,author,reviewer,receipt,created)
                VALUES (?,?,'queued',?,?,?,?,?,'{}',?) ON CONFLICT(tenant_id,scope) DO NOTHING""",
                (tid,scope,version,content,json.dumps(route),uid,uid,datetime.now(timezone.utc).isoformat()))
            if inserted.rowcount!=1:
                raise RuntimeError("Reconcile prior delivery")
            conn.commit()
            deliver(conn,tid,scope,authorize,self.outlets.publish_library,self.outlets.verify_library,
                    video,self.outlets.post_board,self.outlets.verify_board)
            row = conn.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?",(tid,scope)).fetchone()
            if not row or row["state"]!="published" or row["fingerprint"]!=version or row["reviewer"]!=uid:
                raise RuntimeError("Unconfirmed publication")
            receipt = json.loads(row["receipt"])
            if (not receipt.get("discussion" if step=="board" else "library")
                    or (step in MEDIA and not receipt.get("youtube"))):
                raise RuntimeError("Missing destination receipt")
            return {"step":step,"version":version,"verified":True,"receipt":digest(receipt)}
        finally:
            conn.close()

    def reconcile(self,conn,job,step):
        """Only read the same issue and its proof. No second attempt."""
        record = self.ready(job,step,"release")
        bound,scope,route,content,version = self.route(job,step,record)
        tid,uid = job["tenant"],job["owner"]
        row = conn.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?",
                           (tid,scope)).fetchone()
        if not row or row["state"] not in ("uncertain","published"):
            return
        reviewed(row["author"]==uid==row["reviewer"] and
                 row["fingerprint"]==version and row["content"]==content and json.loads(row["route"])==route)
        receipt = json.loads(row["receipt"])
        if step in MEDIA:
            reviewed(re.fullmatch(r"[\w-]{11}",receipt["video_id"]) and
                     receipt["youtube"]=="https://www.youtube.com/watch?v="+receipt["video_id"])
        else:
            reviewed("video_id" not in receipt and "youtube" not in receipt)
        proof = self.outlets.readback(bound,content,receipt.get("youtube"),version)
        if step=="board":
            receipt["discussion"] = proof["post_id"]
        else:
            receipt["library"] = proof["destination"]
        if row["state"]=="uncertain":
            result = conn.execute("""UPDATE discovery_work SET state='published', receipt=?
                 WHERE tenant_id=? AND scope=? AND fingerprint=? AND state='uncertain'
                 AND reviewer=? AND author=? AND receipt=?""",
                 (json.dumps(receipt),tid,scope,version,uid,uid,row["receipt"]))
            reviewed(result.rowcount==1)
        return {"step":step,"version":version,"verified":True,"receipt":digest(receipt)}
