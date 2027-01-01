"""Read-only professional evidence. Nothing here performs outreach or membership changes."""
from __future__ import annotations

from dataclasses import dataclass,field
from datetime import datetime,timezone
from functools import lru_cache
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from threading import Lock
from time import monotonic
from urllib.parse import quote
import json
import os
import re

import httpx

from salcapa_flywheel import digest
from salcapa_flywheel_guests import candidate,clean,fit,identity,person,rank,topic
from salcapa_flywheel_organizations import DISPLAY

TEAM="https://www.salus.solutions/team"
PAPERS="https://api.crossref.org/works"
WEB_LOCK=Lock()
# These collections are eligible when their own owner releases the professional record.
SOURCES=("Knowledge Library","OSINT","SalINTEL","Discovery Library","Flywheel","SalTHIRA",
         "SalOPS","SharePoint","Teams","Shared web links","Speaking proposals","Outlook",
         "SalCAPA","Training","White papers","Podcasts","Research","Business development")
MISSING="Unavailable"
NO_SCOPE="No approved connection"
CHECKED="Checked"
PROFILE=re.compile(r"https://www\.salus\.solutions/team/(?=[a-z0-9.'-]*[a-z])[a-z0-9.'-]{2,96}")


@dataclass
class Collection:
    name:str
    status:str=CHECKED
    examined:int=0
    rows:list=field(default_factory=list)

    def add(self,*args,**kwargs):
        entry=candidate(*args,**kwargs)
        if entry:
            self.rows.append(entry)


class Profiles(HTMLParser):
    """Pair an actual directory heading and specialty with that entry's public profile."""
    def __init__(self):
        super().__init__()
        self.capture=""
        self.name=""
        self.role=""
        self.link=""
        self.text=[]
        self.people={}
        self.hidden=0

    def handle_starttag(self,tag,attrs):
        if tag in ("script","style","template","noscript"):
            self.hidden+=1
        if self.hidden:
            return
        if tag in ("h1","h2","h3","h4"):
            if tag!="h4":
                self.name=""
                self.role=""
            self.capture=tag
            self.text=[]
        if tag=="a":
            url=dict(attrs).get("href") or ""
            if PROFILE.fullmatch(url):
                if self.name and self.role and url==self.link:
                    self.people[url]=(self.name,self.role)
                self.name=self.role=""
                self.link=url
            else:
                self.link=""

    def handle_endtag(self,tag):
        if tag in ("script","style","template","noscript"):
            self.hidden=max(0,self.hidden-1)
        if self.hidden or not self.capture or tag!=self.capture:
            return
        value=" ".join("".join(self.text).split())
        if tag=="h2":
            self.name=person(value)
        if tag=="h4" and self.name:
            self.role=clean(value,240)
        self.capture=""

    def handle_data(self,value):
        if self.capture and not self.hidden:
            self.text.append(value)


def public_get(url,params=None,limit=5200000):
    # Fixed providers only. No pasted links, search history, authentication or redirects.
    if url not in {TEAM,PAPERS}:
        raise ValueError()
    result=bytearray()
    start=monotonic()
    with httpx.Client(timeout=5,trust_env=False,follow_redirects=False,
                      headers={"User-Agent":"SalusSolutions-PublicResearch/1.0","Accept-Encoding":"identity"}) as client:
        with client.stream("GET",url,params=params) as reply:
            if (reply.status_code!=200 or
                    ("text/html" if url==TEAM else "application/json") not in reply.headers.get("content-type","").lower()):
                raise ValueError()
            for data in reply.iter_bytes(chunk_size=16384):
                if len(result)+len(data)>limit or monotonic()-start>10:
                    raise ValueError()
                result.extend(data)
    return result.decode("utf-8-sig")


@lru_cache(maxsize=2)
def profiles(epoch):
    parser=Profiles()
    parser.feed(public_get(TEAM))
    parser.close()
    if not parser.people:
        raise ValueError()
    return parser.people


def directory():
    b=Collection("Salus team")
    with WEB_LOCK:
        people=profiles(int(monotonic()//900))
    for link,(name,role) in people.items():
        b.examined+=1
        b.add(name,role,b.name,"Published biography",digest([role,link]),link=link,institution="Salus Solutions")
    return b


def doi(value):
    if not isinstance(value,str) or not re.fullmatch(r"10\.\d{4,9}/[-a-zA-Z0-9._;()/+:]{1,152}",value):
        return ""
    return "https://doi.org/"+quote(value,safe="/._-;():")


@lru_cache(maxsize=128)
def publications(query,epoch):
    data=json.loads(public_get(PAPERS,{"query.title":query,"rows":"18","filter":"type:journal-article",
                        "select":"title,DOI,author,published,update-to"},1200000))
    if data.get("status")!="ok":
        raise ValueError()
    return data["message"]["items"]


def bibliography(description):
    b=Collection("Public research articles")
    if not description["query"]:
        b.status="No public search terms"
        return b
    with WEB_LOCK:
        works=publications(description["query"],int(monotonic()//3600))
    if not isinstance(works,list):
        raise ValueError()
    for paper in works:
        b.examined+=1
        try:
            title=clean(paper["title"][0],240)
            year=paper["published"]["date-parts"][0][0]
            link=doi(paper["DOI"])
            if (not title or not link or not 1980<=year<=datetime.now(timezone.utc).year or
                    paper.get("update-to") or re.search(r"\b(?:retraction|withdrawn|erratum|retracted|obituary|correction)\b",title,re.I)):
                continue
            for a in paper["author"][:16]:
                name=a.get("given","")+" "+a.get("family","")
                if len(a.get("given","").strip(". "))<2:
                    continue
                b.add(name,title,b.name,f"Author · {year} · DOI",paper["DOI"],link=link,kind="author")
        except (IndexError,KeyError,TypeError,AttributeError):
            continue
    return b


@lru_cache(maxsize=1)
def osint_entries(stamps):
    # A register is a directory of potential references. A URL is not evidence of expertise.
    out={}
    for f,_ in stamps:
        for line in (Path(__file__).resolve().parent/f).read_text("utf8").splitlines():
            key=re.match(r"^\|\s*([A-Z][A-Z0-9-]+)\s*\|",line)
            if not key:
                continue
            for title,url in re.findall(r"\[([^\]]+)\]\((https://[^()\s]+)\)",line):
                out.setdefault(url,(key[1],title))
    return tuple(out.values())


def osint():
    b=Collection("OSINT source register")
    files=("SALUS_OSINT_GLOBAL_ENDPOINT_REGISTER.md","SALUS_OSINT_SOURCES_LIBRARY.md")
    rows=osint_entries(tuple((f,(Path(__file__).resolve().parent/f).stat().st_mtime_ns) for f in files))
    if not rows:
        raise ValueError()
    b.examined=len(rows)
    for key,label in rows:
        # Accept only named authors or speakers with a professional topic in the record.
        # Do not visit arbitrary indexed URLs or guess names from agency contacts.
        for name,title in bylines(label,""):
            b.add(name,title,b.name,key,digest(label),kind="author")
    if not b.rows:
        b.status="Index checked · no explicit bylines"
    return b


def bylines(text,title):
    for m in re.finditer(
        r"(?im)^[ \t]*(?:authors?|presenters?|speakers?|panelists?|researchers?|by|prepared by)"
        r"[ \t]*[:\-–—][ \t]*([^\r\n]{4,320})$",text):
        label,_,specialty=re.split(r"([|–—]|\s-\s)",m[1],maxsplit=1) if re.search(r"[|–—]|\s-\s",m[1]) else (m[1],"","")
        for n in re.split(r";|\s+and\s+|\s*&\s*",label):
            if person(n):
                yield person(n),specialty.strip() or title


def released(auth,source,org):
    return (auth.get("business_only") is True and
            source in auth.get("podcast_research",{}).get(org,{}).get("sources",()))


def load_permissions(conn,tid,uid):
    from salus_contacts import accounts,identity as work_identity
    return work_identity(conn,tid,uid,accounts())


def cards(conn,tid,uid,spec,org,address):
    from salus_contacts import read
    b=Collection("Work contacts")
    if not released(spec,b.name,org):
        b.status=NO_SCOPE
        return b
    _,book=read(conn,tid,uid)
    for key,c in book.get("cards",{}).items():
        if (c.get("restricted") is not False or any(c.get(k) for k in
             ("archived","blocked","conflict","held","pending","suppressed","personal","do_not_contact"))):
            continue
        b.examined+=1
        f=c["fields"]
        email=f.get("email","").lower().strip()
        b.add(f.get("name"),f.get("title"),b.name,"Professional role",digest([key,c.get("updated"),f]),
              institution=f.get("company"),email=email if address(email) else "",kind="contact")
    return b


def projections(conn,tid,uid,spec,org,address):
    """Use the contact adapter's tenant, recipient, expiry, consent and version checks.

    Include only source types explicitly cleared for speaker research in this
    organization. Refused, withdrawn, pending and private address-book entries
    are never a fallback for missing evidence.
    """
    from salus_contacts import read
    from salus_contact_sources import candidates
    groups=[]
    available=spec.get("sources",{})
    _,book=read(conn,tid,uid)
    for source in SOURCES:
        if not released(spec,source,org) or source not in available:
            continue
        fn=Path(available[source])
        if not fn.is_absolute() or not fn.is_file() or fn.is_symlink() or fn.stat().st_size>12000000:
            groups.append(Collection(source+" references",MISSING))
            continue
        batch=Collection(source+" references")
        for key,item in candidates({"sources":{source:str(fn)}},tid,uid,conn).items():
            if key in book.get("processed",{}):
                continue
            f=item["fields"]
            email=f.get("email","").strip().lower()
            batch.examined+=1
            batch.add(f["name"],f["title"],source,"Professional reference "+key[:12],key,
                      email=email if address(email) else "",institution=f.get("company"),kind="reference")
        groups.append(batch)
    return groups


def approved_works(conn,description,*,observe=None):
    """Scan all current approved editions, without sampling a first page of results.

    This single-tenant library is read only under its existing Salus feed boundary.
    File owners, editors and incidental mentions are not bylines. Only an explicit
    professional credit or an author confirmed on the page supports a suggestion.
    """
    batch=Collection("Knowledge Library")
    last=0
    while True:
        rows=conn.execute("""SELECT c.id,c.source_sha256,c.classification_json FROM m365_knowledge_candidates c
            WHERE c.id>? AND c.status IN ('Ingested and Verified','Promoted')
              AND c.reviewed_by<>'' AND c.reviewed_at<>'' AND c.destination_item_id<>''
              AND c.source_sha256<>'' AND c.source_etag<>'' AND c.destination_etag<>''
              AND NOT EXISTS (SELECT 1 FROM m365_knowledge_holds h WHERE h.source_item_id=c.source_item_id
                                AND h.status='Governed Hold')
              AND NOT EXISTS (SELECT 1 FROM m365_knowledge_candidates n WHERE n.source_item_id=c.source_item_id
                                AND n.id>c.id)
            ORDER BY c.id LIMIT 60""",(last,)).fetchall()
        if not rows:
            break
        for row in rows:
            last=row["id"]
            m=json.loads(row["classification_json"])
            if (m.get("sensitivity")!="Salus Internal" or m.get("decision")!="Approved" or
                    "SalCAPA" not in m.get("permit_products",[]) or
                    m.get("extraction",{}).get("status")!="Complete" or
                    any(m.get(k) for k in ("held","member_restricted","personal","confidential"))):
                continue
            citation=m.get("citation_metadata") or {}
            title=clean(citation.get("document_title"),230)
            if not title or citation.get("source_sha256")!=row["source_sha256"]:
                continue
            batch.examined+=1
            text=m["extraction"].get("text") or ""
            if observe is not None:
                if (isinstance(text, str) and text.strip() and not re.search(
                        r"(?i)\b(?:do not share|restricted|privileged|protected member|confidential|"
                        r"do not contact|retracted|withdrawn)\b", title+" "+text)):
                    observe(title, text)
                continue
            if (not fit(description,title) or not isinstance(text,str) or
                    re.search(r"(?i)\b(?:do not share|private and confidential|restricted|privileged|protected member|"
                              r"confidential|do not contact|retracted|withdrawn|in memoriam)\b",title+" "+text[:4000])):
                continue
            # A creator or a person who uploaded a file is never sufficient.
            credits={name for name,_ in bylines(text[:32000],title)}
            first={person(l.strip().split(", Ph.")[0]) for l in text[:4000].splitlines()[:100]
                   if not l.lower().lstrip().startswith(("creator:","owner:","lastmodifiedby:"))}
            for author in citation.get("authors",[]):
                if author in first and person(author) and author!=citation.get("source_owner"):
                    credits.add(author)
            for name in sorted(credits):
                batch.add(name,title,batch.name,"Reviewed work #"+str(last),row["source_sha256"],kind="credit")
    return batch


def indexed(conn,tid,description,*,observe=None):
    """Search only active, indexed, human-reviewed, standard material."""
    batch=Collection("SalINTEL and OSINT material")
    last=0
    while True:
        rows=conn.execute("""SELECT i.id,i.content_sha256,d.content_text,m.title FROM salintel_material_index i
           JOIN material_derivatives d ON d.id=i.derivative_id AND d.tenant_id=i.tenant_id
           JOIN materials m ON m.id=i.source_material_id AND m.id=d.source_material_id
           WHERE i.id>? AND i.tenant_id=? AND i.status='Active' AND i.sensitivity='Standard'
            AND i.evidence_status='Human Reviewed Source Aid' AND d.review_status='Human Reviewed'
            AND m.sensitivity='Standard' AND m.disposition_status='Active' AND m.immutable_original=1
           ORDER BY i.id LIMIT 50""",(last,tid)).fetchall()
        if not rows:
            break
        for row in rows:
            last=row["id"]
            text=row["content_text"] or ""
            if sha256(text.encode()).hexdigest()!=row["content_sha256"]:
                continue
            batch.examined+=1
            title=clean(row["title"],230)
            if observe is not None:
                if title and text and not re.search(
                        r"(?i)\b(?:do not share|restricted|privileged|protected member|confidential|"
                        r"do not contact|retracted|withdrawn)\b", title+" "+text):
                    observe(title, text)
                continue
            if not title or not fit(description,title):
                continue
            for name,role in bylines(text[:32000],title):
                batch.add(name,title,batch.name,"Reviewed source #"+str(last),row["content_sha256"],kind="credit")
    return batch


def prefetch(description,public_papers):
    found=[]
    for label,fetch in [("Salus team",directory),("OSINT source register",osint),
                         ("Public research articles",lambda:bibliography(description))]:
        if label=="Public research articles" and not public_papers:
            found.append(Collection(label,NO_SCOPE))
            continue
        try:
            found.append(fetch())
        except (OSError,ValueError,TypeError,KeyError,httpx.HTTPError,UnicodeError):
            found.append(Collection(label,MISSING))
    return found


def research(conn,tid,uid,org,description,step,public,address,previous=(),host="",*,delegate=False):
    found=list(public)
    boundary=os.getenv("SALUS_FEED_TENANT")==str(tid)
    spec={}
    def attempt(label,action,enabled=True):
        if not enabled:
            return Collection(label,NO_SCOPE)
        # One offline connector must not abort the full read-only search.
        try:
            conn.execute("SAVEPOINT guest_source")
            result=action()
            conn.execute("RELEASE SAVEPOINT guest_source")
            return result
        except Exception:
            conn.execute("ROLLBACK TO SAVEPOINT guest_source")
            conn.execute("RELEASE SAVEPOINT guest_source")
            return Collection(label,MISSING)
    auth=attempt("Work contacts",lambda:load_permissions(conn,tid,uid))
    if isinstance(auth,dict):
        spec=auth
    for source,reader in (("Knowledge Library",lambda:approved_works(conn,description)),
                          ("SalINTEL and OSINT material",lambda:indexed(conn,tid,description))):
        allowed=boundary and ((org=="salus" and not delegate) or released(spec,source,org))
        found.append(attempt(source,reader,allowed))
    found.append(attempt("Work contacts",lambda:cards(conn,tid,uid,spec,org,address),bool(spec)))
    projects=attempt("Other Salus sources",lambda:projections(conn,tid,uid,spec,org,address),bool(spec))
    if isinstance(projects,list):
        found.extend(projects or [Collection("Other Salus sources",NO_SCOPE)])
    else:
        found.append(projects)
    report=[dict(source=b.name,status=b.status,examined=b.examined,
                 relevant=sum(bool(fit(description,c["role"])) for c in b.rows)) for b in found]
    people=rank(description,(c for b in found for c in b.rows),step,previous,host)
    return {"candidates":people,"coverage":report}


def public_overlap(catalog,key,subject):
    """Only verified public topics are comparable across organizations."""
    links=[]
    for item in catalog.values():
        if (item["key"]==key or item.get("status")!="public" or item.get("organization") not in DISPLAY
                or not item.get("live")):
            continue
        t=topic(item["content"],{},"interview")
        same=t["direct"]&subject["direct"]
        if len(same)<2 or len(same)<0.4*min(len(t["direct"]),len(subject["direct"])):
            continue
        links.append((len(same),dict(organization=DISPLAY[item["organization"]],title=item["content"]["title"],
                                    key=item["key"])))
    return [link for _,link in sorted(links,key=lambda pair:-pair[0])[:5]]
