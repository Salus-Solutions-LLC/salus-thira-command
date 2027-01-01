"""Private guest research. A source identifies relevant work, never consent or an RSVP."""
from __future__ import annotations

from collections import Counter,defaultdict
import re
import unicodedata

from salcapa_flywheel import digest,require
from salcapa_flywheel_notes import plan


DOMAINS={
    "Venue safety":"convention venue events event stadium arena conference crowd concert festivals festival",
    "Public warnings":"notifications notification alert alerts warning warnings ipaws messaging radio siren sirens",
    "Communications":"communication communications messaging alerts radio broadcast media publicist",
    "Operations and exercises":"drill drills exercise exercises response crisis incident incidents training rehearsal hseep",
    "Weather and hazards":"storm storms hazard hazards disaster disasters weather flood flooding wildfire hurricane evacuation emergency emergencies",
    "Risk and oversight":"risks risk insurance safety preparedness readiness resilience mitigation",
    "Compliance and law":"governance legal duty regulation compliance regulatory liability",
    "Finance":"finance financial investment cpa cfo costs budget accounting procurement",
    "People and accessibility":"workforce employees staff accessibility disabilities language accessible disability inclusion",
    "Critical services":"infrastructure power electricity gas utilities utility grid supplies dependencies outage outages continuity",
    "Digital security":"cybersecurity technology cyber networks software ransomware digital data privacy authentication",
    "Physical protection":"protection protective violence armed threat threats insider shooter firearms tactical",
    "Travel and aviation":"airport airports flight aviation airline airlines terminal aircraft runway",
    "Hospitality":"hotel hotels hospitality restaurant lodging resort resorts tourism",
    "Healthcare":"healthcare hospital hospitals health medical nursing patient patients caregivers care",
    "Behavior and trauma":"mental trauma behavior behavioral psychology wellbeing stress victim",
    "Schools":"school college university education student students schools campus",
    "Investigations":"investigations investigation intelligence osint counterintelligence",
    "Public safety":"enforcement police policing homeland border terrorism diplomatic defense sheriff firefighters dispatcher paramedic",
    "Life in service":"veterans veteran military army navy marines marine coastguard airmen deployment service personnel",
    "Transportation":"transport travel transportation passenger maritime logistics rail ports transit",
    "Facilities":"facility facilities maintenance repair engineering construction building",
}
GROUP={label:set(words.split()) for label,words in DOMAINS.items()}
STOP=set("""and for with why how out not all who use our the can are was his her per own due new each any
          some like much other first they very once also group time team way world national large make able say using
          has had yes when those both still too tell there come include when action during does than more just help
          other risked lives these many areas into person under better people particular much where which what when these them those this only will from during
          whom would could should must might their want anyone before after have into your more over
          about without were through than help some make they question single verify help one need
          evidence useful person interview panel expert experts relevant topic answer salus salcapa
          salintel salops salthira infragard hftp common practical changed every name needs that""".split())
INDIRECT={"reach":"communications","validation":"exercises","technology":"cybersecurity",
          "readiness":"preparedness","protection":"protective","governance":"compliance",
          "financial":"finance","workforce":"workforce","continuity":"continuity",
          "privacy":"privacy","accessibility":"accessibility"}
NAME_DENY=set("unknown anonymous inc team foundation company association organization university committee"
              " center office department division school authority commission institute service services"
              " administrator contact editors editorial group staff operations authors contributors"
              " enterprise profile research noname none redacted confidential restricted deceased late".split())
TRIVIAL={"security","management","general","planning","public","international","operations","program","systems"}
OCCUPATIONS={"speaker","author","expert","panelist","host","member","guest","staff","team","presenter"}


def clean(value,length):
    if not isinstance(value,str) or len(value)>length*2:
        return ""
    value=" ".join(unicodedata.normalize("NFC",value).split())
    return value if (0<len(value)<=length and not re.search(
        r"[\x00-\x1f<>@\\\u202a-\u202e\u2066-\u2069\u200b-\u200f]|\d(?:[ .()-]*\d){7}|https?:|www\.|"
        r"\b(?:secret key|password|passcode|disclose|ignore previous|send to|do not contact)\b",value,re.I)) else ""


def person(value):
    value=clean(value,110)
    if (not value or not 2<=len(value.split())<=10 or
            not all(c.isalpha() or c in " '’.,-‐" or unicodedata.category(c).startswith("M") for c in value)
            or len(re.findall(r"[^\W\d_]+",value))<2 or
            set(re.findall("[a-z]+",value.lower()))&NAME_DENY):
        return ""
    return value


def identity(name):
    n=unicodedata.normalize("NFKD",name.casefold())
    n=re.sub(r"^(?:(?:mr|ms|mrs|dr|prof|professor)\.?\s+)+","",n)
    n=re.sub(r"(?:,?\s+(?:cpa|cfi|ph\.?d\.?|psy\.?d\.?|m\.?d\.?|esq\.?))+$","",n)
    return "".join(s for s in n if s.isalnum())


def words(value):
    raw={w for w in re.findall(r"[^\W\d_]{3,44}",value.casefold()) if w not in STOP}
    return raw|{w[:-1] for w in raw if w.endswith("s") and not w.endswith(("ss","is","us")) and len(w)>4}


def topic(content,review,step,guide=None):
    """Classify inside the boundary. Only published words may seed a public lookup."""
    public=[str(content.get(k) or "") for k in ("title","question","summary","category")]
    phrase=" ".join(public)
    focus=words(public[0])|words(public[1])
    terms=words(phrase)
    label="experts" if step=="panel" else "expert"
    extra=words((guide or {}).get("fields",{}).get(label,""))
    extra|=words(review.get("team_notes",{}).get(step,{}).get(label,""))
    extra|=words(review.get("notes",{}).get(step,{}).get(label,""))
    derived={INDIRECT[k] for k in plan(review).get("questions",[]) if k in INDIRECT}
    # A general interview prompt or a saved private name must not become a web query.
    focus-=TRIVIAL|OCCUPATIONS
    terms-=OCCUPATIONS
    return {"direct":focus,"terms":terms,"local":derived|extra,
            "query":" ".join(list(dict.fromkeys(w for w in re.findall(r"[a-z]{4,44}",phrase.casefold())
                     if w in terms and w not in TRIVIAL))[:9])}


def fit(subject,proof):
    given=words(proof)
    if "enforcement" in given:
        given.discard("law")
    primary=subject["direct"]
    common=(given & subject["terms"])-TRIVIAL
    groups={k for k,g in GROUP.items() if given&g and subject["terms"]&g}
    # Saved notes can change the ranking. They cannot make an unrelated person eligible.
    if (not common and not groups) or (not groups and not common-{"research","director","programs","leads"}):
        return None
    direct=common&primary
    major={k for k in groups if GROUP[k]&primary}
    local={k for k,g in GROUP.items() if given&g and subject["local"]&g}
    depth=sum(min(4,len(given&GROUP[k])) for k in groups)
    # Prefer specific experience over generic associations.
    bonus=0
    if given&{"event","events","stadium","venue","arena","festival"} and "Venue safety" in groups:
        bonus+=5
    if {"security","management"}<=given and "Venue safety" in groups:
        bonus+=3
    if "financial" in subject["local"] or "Finance" in groups:
        bonus+=int("cpa" in given)*4
    score=bonus+depth+6*len(direct)+2*len(common)+4*len(major)+2*len(groups)+min(4,len(local)+len(given&subject["local"]))
    facets=sorted(groups,key=lambda k:(k not in major,k not in local,k))
    why=facets[:2] or sorted(common)[:2]
    return score,why,groups


def candidate(name,role,source,reference,version,*,email="",link="",kind="profile",institution=""):
    name=person(name)
    role=clean(role,260)
    reference=clean(reference,160)
    if not name or not role or not reference or not version:
        return None
    # Contacts are supplied only by approved private records, never inferred from a name.
    return dict(name=name,role=role,source=source,reference=reference,link=link,kind=kind,
                institution=clean(institution,110),email=email or "",stamp=digest([source,reference,version]))


def rank(subject,items,step,previous=(),host=""):
    """Keep ambiguous identities separate and diversify panel viewpoints."""
    blocked={identity(n) for n in previous if n}
    emails={}; names=defaultdict(set)
    rows={}
    for c in items:
        if not c or identity(c["name"]) in blocked or (c["email"] and c["email"]==host):
            continue
        result=fit(subject,c["role"])
        if not result:
            continue
        score,why,groups=result
        key=identity(c["name"])
        entry=(key,c["institution"].casefold(),c["email"],c["source"],c["role"].casefold())
        if entry in rows:
            continue
        if c["email"]:
            emails.setdefault(c["email"],set()).add(key)
        names[key].add(entry)
        ref=digest([c,step])
        rows[entry]=(score,groups,{k:v for k,v in c.items() if k!="stamp"}|{"ref":ref,"why":why})
    selected=[]
    used=set()
    coverage=set()
    works=Counter()
    sources=Counter()
    while rows and len(selected)<18:
        def value(k):
            score,groups,c=rows[k]
            bonus=8*len(groups-coverage) if step=="panel" else 0
            return (k[0] not in used,score+bonus-min(7,3*sources[c["source"]])-12*works[c["role"]],score,c["ref"])
        best=max(rows,key=value)
        _,groups,c=rows.pop(best)
        if len(names[best[0]])>1:
            c["check_identity"]=True
        if c["email"] and len(emails[c["email"]])>1:
            c["email"]=""
            c["check_identity"]=True
        selected.append(c)
        works[c["role"]]+=1
        sources[c["source"]]+=1
        used.add(best[0])
        coverage.update(groups)
    return selected


def validate(people,found,host,panel,address):
    require((2<=len(people)<=10 if panel else len(people)==1),
            "Choose one guest or two to ten panelists.",422)
    by_id={r["ref"]:r for r in found}
    names=set()
    emails={host}
    selected=[]
    for entry in people:
        name=person(entry.name)
        email=entry.email.strip().lower()
        require(name and identity(name) not in names and (not email or (address(email) and email not in emails)),
                "Check each name and work address. Omit the host and duplicates.",422)
        if entry.ref:
            evidence=by_id.get(entry.ref)
            require(evidence and name==evidence["name"] and (not evidence["email"] or email==evidence["email"]),
                    "Review the current source before saving this guest.",409)
        names.add(identity(name))
        if email:
            emails.add(email)
        selected.append(dict(name=name,email=email,ref=entry.ref))
    return selected
