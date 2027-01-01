"""One-way issue to the assigned site publisher. Delivery requires independent readback."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode

import httpx

from salcapa_flywheel import digest
from salcapa_flywheel_media import fixed, gate


def public_url(bound):
    return "https://www.salus.solutions/discoverylibrary-old?"+urlencode(
        {"topic":bound[2],"org":bound[1]})+"#salus-discovery"


class Outlets:
    """Private, per-organization issue folder and separate read-only proof folder.

    The website publisher owns publication and signs off only after observing
    the actual rendered card or private board. A staged item is never proof.
    No mailbox, membership, group creation or notification capability.
    """
    def __init__(self,core,catalog):
        self.core, self.catalog = core,catalog

    def folder(self,bound,label):
        value = os.getenv(f"SALUS_FLY_{label}_{bound[0]}_{bound[1].upper()}","")
        path = Path(value)
        gate(path.is_absolute() and path.resolve()==path and path.is_dir() and not path.is_symlink(),"setup")
        return path

    def board(self,bound):
        topic = self.catalog[bound[2]]
        gate(topic.get("organization")==bound[1] and digest(topic["content"])==bound[7])
        return topic["board"]

    def ready(self, bound, route, release, version):
        inbox,outbox = self.folder(bound,"PROOFS"),self.folder(bound,"ISSUE")
        gate(inbox!=outbox and inbox not in outbox.parents and outbox not in inbox.parents,"setup")
        try:
            registered = fixed(inbox,"destinations.json",65536,"setup")
            data = json.loads(registered.read_bytes())
            checked = datetime.fromisoformat(data["verified"])
            now = datetime.now(timezone.utc)
            gate(checked<=now<checked+timedelta(hours=24) and data["tenant"]==bound[0]
                 and data["organization"]==bound[1],"setup")
            card = data["topics"][bound[2]]
            gate(card["url"]==public_url(bound) and card["board"]==self.board(bound)
                 and card["readback"] is True and card["private_board"] is True,"setup")
            gate(release["destination"]==(card["board"] if "discussion" in route else card["url"]))
            if "youtube" in route:
                gate(card["channel"]==route["youtube"]["channel"] and card["video_ready"] is True,"setup")
            if bound[5] in ("paper","after_action"):
                gate(re.fullmatch("[a-f0-9]{64}",release["document_sha256"]))
        except (KeyError,ValueError,TypeError,OverflowError):
            gate(False,"setup")

    def verify_document(self, record):
        # Only a signed-off, public document. No caller URLs, redirects or authentication.
        h = sha256()
        n = 0
        with httpx.stream("GET",record["document_url"],timeout=25,
                          trust_env=False,follow_redirects=False) as r:
            gate(r.status_code==200,"evidence")
            for chunk in r.iter_bytes():
                n+=len(chunk)
                gate(n<=32*1024*1024,"evidence")
                h.update(chunk)
        gate(n>0 and h.hexdigest()==record["document_sha256"],"evidence")

    def video_token(self, bound):
        from secret_provider import secret
        alias = f"SALUS_FLY_UPLOADER_{bound[0]}_{bound[1].upper()}"
        gate(os.getenv("SALUS_SECRET_BACKEND","").lower() in ("azure","azure_keyvault","keyvault")
             and alias not in os.environ and not os.getenv(alias+"_KEYVAULT_NAME"),"setup")
        token = secret(alias).strip()
        gate(token and not re.search(r"\s",token),"setup")
        return token

    def envelope(self,bound,text,version,video):
        gate(re.fullmatch("[a-f0-9]{64}",version) and bound[6]=="step" and bool(text))
        is_board = bound[5]=="board"
        if is_board:
            gate(not video)
        board = self.board(bound)
        target = board if is_board else public_url(bound)
        return {"topic":bound[2],"organization":bound[1],"cycle":bound[4],"step":bound[5],
                "title":self.catalog[bound[2]]["content"]["title"],"text":text,"video":video,
                "destination":target,"version":version,"private_board":is_board}

    def send(self,bound,text,video,version):
        data = self.envelope(bound,text,version,video)
        folder = self.folder(bound,"ISSUE")
        dst = folder/(version+".json")
        # Deliver only once. A ready marker follows a flushed exact file.
        with dst.open("xb") as f:
            f.write(json.dumps(data,ensure_ascii=False,sort_keys=True).encode())
            f.flush()
            os.fsync(f.fileno())
        with (folder/(version+".ready")).open("xb") as f:
            f.write(digest(data).encode("ascii"))
        return version if data["private_board"] else data["destination"]

    def readback(self,bound,text,video,version):
        data = self.envelope(bound,text,version,video)
        folder = self.folder(bound,"PROOFS")
        name = version+".json"
        p = fixed(folder,name,16384)
        info = json.loads(p.read_bytes())
        checked = datetime.fromisoformat(info["verified"])
        created = fixed(self.folder(bound,"ISSUE"),name,200000)
        gate(json.loads(created.read_bytes())==data)
        gate(datetime.fromtimestamp(created.stat().st_mtime,timezone.utc)-timedelta(seconds=2)
             <=checked<=datetime.now(timezone.utc))
        gate(info["version"]==version and info["observed"]==digest(data)
             and info["destination"]==data["destination"] and info["rendered"] is True
             and info["topic"]==bound[2] and info["organization"]==bound[1]
             and info["private_board"] is data["private_board"]
             and info["occurrences"]==1 and type(info["occurrences"]) is int)
        if data["private_board"]:
            gate(info["private"] is True and re.fullmatch(r"[a-zA-Z0-9_-]{8,128}",info["post_id"]))
        return info

    def publish_library(self,bound,text,video,version):
        gate(bound[5]!="board")
        return self.send(bound,text,video,version)

    def verify_library(self,bound,url,version,text,video):
        return (url==public_url(bound) and bound[5]!="board" and
                self.readback(bound,text,video,version)["rendered"] is True)

    def post_board(self,bound,text,version):
        gate(bound[5]=="board")
        return self.send(bound,text,None,version)

    def verify_board(self,bound,post,version,text):
        return (post==version and bound[5]=="board" and
                self.readback(bound,text,None,version)["private"] is True)
