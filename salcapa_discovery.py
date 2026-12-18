"""Discovery Library and Flywheel editorial records. Publication is a separate, authenticated Wix action."""
from datetime import datetime, timezone
from pathlib import Path
import json, re, secrets, unicodedata
from typing import Literal
from urllib.parse import urlsplit

from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator

ROOT = Path(__file__).resolve().parent
KINDS = Literal["Video", "Photo", "Document", "Map", "Audio", "Article", "Other"]
STAGES = {"suggestion": {"draft", "archived"}, "draft": {"review", "archived"},
          "review": {"draft", "ready", "archived"}, "ready": {"draft", "archived"}, "archived": {"draft"}}
SCHEMA = """CREATE TABLE IF NOT EXISTS discovery_library_revisions (
    tenant_id INTEGER NOT NULL, topic_key TEXT NOT NULL, revision INTEGER NOT NULL,
    name_key TEXT NOT NULL, data_json TEXT NOT NULL, author_id INTEGER NOT NULL,
    recorded_at TEXT NOT NULL, PRIMARY KEY (tenant_id,topic_key,revision)
)"""
# A title remains bound to its original topic even when an earlier version is restored.
NAMES = """CREATE TABLE IF NOT EXISTS discovery_library_names (
    tenant_id INTEGER NOT NULL, name_key TEXT NOT NULL, topic_key TEXT NOT NULL,
    PRIMARY KEY (tenant_id,name_key)
)"""

def normalize(s):
    return " ".join(unicodedata.normalize("NFKC",s).split()).casefold()

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)

class Resource(Strict):
    kind: KINDS
    label: str = Field(min_length=1,max_length=135)
    url: str = Field(min_length=8,max_length=1200)
    description: str = Field(default="",max_length=320)
    @field_validator("url")
    @classmethod
    def web_only(cls,value):
        # No server fetch, inline frame, script schemes, authentication parameters or local destinations.
        parts = urlsplit(value)
        host = parts.hostname or ""
        if (parts.scheme!="https" or not re.fullmatch(r"[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",host)
                or parts.netloc.lower()!=host or host.endswith((".local",".internal",".localhost"))
                or re.search(r'[\s\\<>"\x00-\x1f]',value) or re.search(r"(?:[?&])(?:sig|token|access_token|key|code|password|auth|x-amz-signature)=",value,re.I)):
            raise ValueError("Provide a public HTTPS link with no access tokens.")
        return value

class Topic(Strict):
    title: str = Field(min_length=2,max_length=120)
    category: str = Field(min_length=1,max_length=65)
    summary: str = Field(default="",max_length=400)
    question: str = Field(default="",max_length=260)
    resources: list[Resource] = Field(default_factory=list,max_length=60)
    rights: bool = False
    accessible: bool = False
    privacy: bool = False

class Change(Strict):
    key: str = Field(default="",max_length=80,pattern=r"^[a-z0-9-]*$")
    revision: int = Field(ge=0)
    action: Literal["suggestion","save","review","ready","draft","archived","restore"]
    content: Topic | None = None
    previous: int | None = Field(default=None,ge=0)

def load_catalog():
    catalog = {}
    for t in json.loads((ROOT/"discovery_catalog.json").read_text("utf-8")):
        key=t["key"]
        assert key not in catalog and re.fullmatch(r"[a-z0-9-]+",key)
        assert re.fullmatch(r"https://www\.salus\.solutions/group/[a-z0-9-]+/about",t["board"])
        resources=[dict(kind="Video",label=t["title"],url=t["video"])] if t["video"] else []
        resources.extend(dict(kind="Document",label=label,url=url) for label,url in t["docs"])
        data=Topic(**{k:t[k] for k in ("title","category","summary","question")},resources=resources)
        catalog[key]=dict(key=key,revision=0,status="public",board=t["board"],
          live="https://www.salus.solutions/discoverylibrary-old?topic="+key+"#salus-discovery",
          content=data.model_dump(),recorded_at="")
    return catalog

def register_discovery(core):
    app=core.app
    catalog=load_catalog()
    def authorized(req,write=False):
        core.require(req,"admin")
        core.require_sensitivity(req,"Highly Sensitive")
        c=core.auth_context(req)
        if (c.get("role")!="System Administrator" or c.get("auth_mode")!="oidc" or
            c.get("clearance")!="Highly Sensitive" or not c.get("user_id") or not c.get("tenant_id")):
            raise HTTPException(403,"This workspace requires an authorized Salus administrator.")
        if write and (req.headers.get("sec-fetch-site")!="same-origin" or
                      req.headers.get("content-type","").split(";")[0].lower()!="application/json"):
            raise HTTPException(403,"Save changes directly from SalCAPA.")
        return c
    def read(conn,tid,key=None):
        rows=conn.execute("""SELECT r.topic_key,r.revision,r.data_json,r.recorded_at FROM discovery_library_revisions r
            WHERE r.tenant_id=? """+("AND r.topic_key=? " if key else """AND r.revision=(SELECT MAX(b.revision)
            FROM discovery_library_revisions b WHERE b.tenant_id=r.tenant_id AND b.topic_key=r.topic_key) """)+
            "ORDER BY r.revision DESC", (tid,key) if key else (tid,))
        out=[]
        for row in rows:
            k=row["topic_key"]
            out.append({**catalog.get(k,{}),**json.loads(row["data_json"]),"key":k,
                        "recorded_at":row["recorded_at"],"revision":row["revision"]})
        return out
    def history(conn,tid,key):
        return read(conn,tid,key)+([catalog[key]] if key in catalog else [])
    def conflict():
        raise HTTPException(409,"This record changed or its title is already in use. Reload the library.")
    @app.get("/api/admin/discovery")
    def view(request:Request,response:Response,key:str=""):
        response.headers["Cache-Control"]="private, no-store"
        ctx=authorized(request)
        conn=core.db()
        try:
            if key:
                revisions=history(conn,ctx["tenant_id"],key)
                if not revisions: raise HTTPException(404,"Unknown topic.")
                return {"history":revisions}
            records=dict(catalog)
            for row in read(conn,ctx["tenant_id"]):records[row["key"]]=row
            return {"topics":list(records.values())}
        finally:conn.close()
    @app.post("/api/admin/discovery")
    def change(p:Change,request:Request,response:Response):
        response.headers["Cache-Control"]="private, no-store"
        ctx=authorized(request,True)
        tid=ctx["tenant_id"]
        conn=core.db()
        try:
            if getattr(conn,"backend","")!="postgres":conn.execute("BEGIN IMMEDIATE")
            key=p.key or ("topic-"+secrets.token_hex(12))
            versions=history(conn,tid,key)
            latest=versions[0] if versions else None
            if (p.key and not latest) or p.revision!=(latest["revision"] if latest else 0):conflict()
            status=latest["status"] if latest else ""
            if p.action in ("save","suggestion"):
                if not p.content or p.previous is not None or (p.action=="suggestion" and latest) or status=="archived":
                    raise HTTPException(422,"Save an editable topic or record a new suggestion.")
                data=p.content.model_dump()
                status="suggestion" if p.action=="suggestion" else "draft"
                links=[x["url"] for x in data["resources"]]
                if len(set(links))!=len(links):raise HTTPException(422,"That resource already exists.")
                if latest and data==latest["content"] and status==latest["status"]:
                    raise HTTPException(422,"No change to save.")
            elif p.action=="restore":
                previous=next((x for x in versions[1:] if x["revision"]==p.previous),None)
                if p.content or not previous:raise HTTPException(422,"Select a saved revision.")
                data=dict(previous["content"])
                status="draft"
                data.update(rights=False,accessible=False,privacy=False)
            else:
                if p.content or p.previous is not None or p.action not in STAGES.get(status,set()):
                    raise HTTPException(409,"Refresh the topic before changing its review stage.")
                data=latest["content"]
                status=p.action
                if status in ("review","ready") and (not data["summary"] or not data["question"] or
                        not all(data.get(k) for k in ("rights","accessible","privacy")) or
                        any(not item["description"] for item in data["resources"] if item["kind"] in ("Photo","Map","Audio"))):
                    raise HTTPException(422,"Complete the summary, discussion question, media descriptions and all three checks first.")
            name=normalize(data["title"])
            if any(k!=key and normalize(v["content"]["title"])==name for k,v in catalog.items()):conflict()
            conn.execute("""INSERT INTO discovery_library_names (tenant_id,name_key,topic_key) VALUES (?,?,?)
                       ON CONFLICT(tenant_id,name_key) DO NOTHING""",(tid,name,key))
            if conn.execute("SELECT topic_key FROM discovery_library_names WHERE tenant_id=? AND name_key=?",(tid,name)).fetchone()[0]!=key:conflict()
            rev=p.revision+1
            now=datetime.now(timezone.utc).isoformat(timespec="seconds")
            result=conn.execute("""INSERT INTO discovery_library_revisions
                (tenant_id,topic_key,revision,name_key,data_json,author_id,recorded_at) VALUES (?,?,?,?,?,?,?)
                ON CONFLICT(tenant_id,topic_key,revision) DO NOTHING""",
                (tid,key,rev,name,json.dumps(dict(content=data,status=status),ensure_ascii=False),ctx["user_id"],now))
            if result.rowcount!=1:conflict()
            core.audit(conn,"DISCOVERY_"+p.action.upper(),"discovery_topic",None,
                "topic="+key+" revision="+str(rev),core.actor(request),tenant_override=tid)
            conn.commit()
            return {"key":key,"revision":rev,"status":status}
        except Exception:
            conn.rollback()
            raise
        finally:conn.close()
