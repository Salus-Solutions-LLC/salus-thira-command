"""Discovery Library and Flywheel editorial records. Publication is a separate, authenticated Wix action."""
from datetime import datetime, timezone
from pathlib import Path
import json, os, re, secrets, unicodedata
from typing import Literal
from urllib.parse import urlsplit

from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator

from salcapa_flywheel_organizations import DISPLAY,channel_list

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

def reserve_name(conn,tid,key,data,catalog,workspace=""):
    """Only separately reviewed, separately routed channel records may share a title."""
    name=normalize(data["title"])
    same={k:v for k,v in catalog.items() if normalize(v["content"]["title"])==name}
    def conflict():
        raise HTTPException(409,"This title is already in use. Reload the library.")
    if name.startswith("~flywheel/"):
        conflict()
    if workspace:
        if workspace not in DISPLAY or not key.startswith("plan-") or key in catalog or any(
                item.get("organization")==workspace for item in same.values()):
            conflict()
        name="~flywheel/draft/"+workspace+"/"+name
    elif any(k!=key for k in same):
        if (key not in same or not all(v.get("organization") in DISPLAY and v.get("board")
                and v.get("status")=="public" for v in same.values())
                or len({v["organization"] for v in same.values()})!=len(same)
                or len({v["board"] for v in same.values()})!=len(same)):
            conflict()
        # Preserve pre-existing reservations. A public title cannot be claimed
        # by an unreviewed draft or a duplicate within one channel.
        original=conn.execute("SELECT topic_key FROM discovery_library_names WHERE tenant_id=? AND name_key=?",
                              (tid,name)).fetchone()
        first=original[0] if original else next(iter(same))
        if first not in same:
            conflict()
        conn.execute("""INSERT INTO discovery_library_names (tenant_id,name_key,topic_key) VALUES (?,?,?)
                     ON CONFLICT(tenant_id,name_key) DO NOTHING""",(tid,name,first))
        if conn.execute("SELECT topic_key FROM discovery_library_names WHERE tenant_id=? AND name_key=?",
                        (tid,name)).fetchone()[0]!=first:
            conflict()
        if key!=first:
            name="~flywheel/"+same[key]["organization"]+"/"+name
    conn.execute("""INSERT INTO discovery_library_names (tenant_id,name_key,topic_key) VALUES (?,?,?)
                 ON CONFLICT(tenant_id,name_key) DO NOTHING""",(tid,name,key))
    if conn.execute("SELECT topic_key FROM discovery_library_names WHERE tenant_id=? AND name_key=?",
                    (tid,name)).fetchone()[0]!=key:
        conflict()
    return name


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

# Private campaign review lives beside (never inside) the publishable Topic.
# Both staff views project one server-controlled sequence on the same revision.
CAMPAIGN_VIEWS = {
    "Products & services": ["Salus Insight / White Paper", "Discovery Conversation",
                            "Selective Deep Dive", "Salus Product or Service",
                            "Knowledge & Lessons", "Next Salus Insight / White Paper"],
    "Discovery & podcast": ["Insight", "Discovery Conversation", "Podcast", "More Perspectives",
                             "Research", "Knowledge", "Next Insight"],
}
GATES = {
    "change": "What new information changes the question?",
    "interest": "What shows that the audience is interested?",
    "value": "What practical value would the next step add?",
    "need": "What demonstrates a legitimate Protected Member need?",
    "distinct": "What would this contribute beyond existing material?",
    "confirmed": "Review of the five reasons",
}
CAMPAIGN_STEPS = {
    # Index in each view, followed by that step's private inputs.
    "brief": (0, 0, {
        "audience": "Audience and decision they face",
        "strength": "What may already work?",
        "check": "Practical check and the evidence it would produce",
        "limits": "What would challenge the problem or the proposed response?",
        "basis": "Reference for two research passes, rights review and internal draft",
    }),
    "conversation": (1, 1, {"perspective": "Perspective, permission limits and dissent", **GATES}),
    "format": (2, 2, {
        "format": "Select one optional deeper treatment",
        "reason": "Why this choice, including any review or rights limits?",
    }),
    "podcast": (2, 2, {
        "permission": "Reference for guest consent, recording rights and attribution limits",
        "access": "Reference for reviewed edit, transcript and accessible alternatives",
        "reviewed": "Podcast review",
    }),
    "perspectives": (2, 3, {"views": "Additional perspectives, disagreements and limits on quoting"}),
    "research": (2, 4, {"evidence": "Original evidence rechecked, contrary evidence and what changed"}),
    "service": (3, 4, {
        "service": "One relevant option, if any",
        "scope": "Reason, exclusions and separate authority needed, or why no service is appropriate",
    }),
    "lessons": (4, 5, {
        "outcome": "Observed outcome",
        "result": "Practical result, effort and limits of the evidence",
        "counter": "Negative evidence, unintended effects or remaining uncertainty",
        "reuse": "Source reference, confidence, steward role and limits on reuse",
        "comprehension_count": "Correct answers / responses to the comprehension check",
        "voluntary_count": "Voluntary next steps / people offered a choice",
    }),
    "next": (5, 6, {
        "question": "Distinct next question",
        "review": "Responsible role and review date",
        **GATES,
    }),
}
CAMPAIGN_AGGREGATE_COUNTS = {"comprehension_count", "voluntary_count"}
PODCAST = "Podcast / expert interview"
CAMPAIGN_OPTIONS = {
    "confirmed": ["All five reasons supported", "Evidence incomplete"],
    "format": ["No deep dive", PODCAST, "Executive briefing", "Tabletop / decision exercise",
               "Training / masterclass", "Specialized professional paper"],
    "reviewed": ["Rights and accessibility confirmed", "Review incomplete"],
    "service": ["No service proposed", "Protection Advisor", "Assessment", "SalINTEL™", "SalTHIRA™",
                "SalCAPA™", "SalOPS™", "Investigation", "Protective service", "Training", "Consulting"],
    "outcome": ["Improved", "Unchanged", "Worse", "Mixed", "Unmeasured"],
}


class CampaignEdit(Strict):
    step: str = Field(min_length=1, max_length=20)
    operation: Literal["save", "advance", "park", "resume", "new_turn", "prepare", "revise", "annotate"]
    checkpoint: str = Field(default="",pattern=r"^(?:[a-f0-9]{64})?$")
    fields: dict[str, str] = Field(default_factory=dict, max_length=10)
    reason: str = Field(default="", max_length=260)


# Release the new sequence only for new turns. Existing records retain their original order.
EDITORIAL_STEPS = {
    "intro": (0,0,{"audience":"Who needs to know and what decision do they face?",
                   "signal":"What changed, and why does it matter now?",
                   "source":"Source, confidence and limits",
                   "question":"What question should the first expert address?"}),
    "interview": (1,1,{"expert":"One subject matter expert and the perspective needed",
                       "questions":"Questions, assumptions and limits",
                       "claims":"Claims to verify independently for the white paper",
                       "permission":"Consent, attribution and recording rights reference",
                       "access":"Reviewed recording and accessible transcript reference",
                       "reviewed":"Podcast review"}),
    "paper": (2,2,{"thesis":"What decision should this white paper inform?",
                   "evidence":"Two research passes and independent primary sources",
                   "counter":"Contrary evidence and corrections to the interview",
                   "action":"Operational recommendations and how to test them",
                   "basis":"Reviewed white paper and supporting references"}),
    "board": (3,3,{"discussion":"Question for this topic’s discussion board",
                   "feedback":"Non-identifying objections and practical experience",
                   "gaps":"Which claims need challenge by the panel?",
                   "reuse":"Permission and attribution limits"}),
    "panel": (4,4,{"experts":"Complementary subject matter experts and independent perspectives",
                   "challenge":"Which claims and objections should the panel test?",
                   "findings":"Agreement, dissent and unresolved questions",
                   "permission":"Each participant’s consent and release reference",
                   "access":"Reviewed recording and accessible transcript reference",
                   "reviewed":"Podcast review"}),
    "after_action": (5,5,{"intent":"What did we expect?",
                          "result":"What happened and what evidence supports it?",
                          "limits":"What remains untested or disputed?",
                          "change":"What will change, including any white paper corrections?",
                          "review":"Responsible role, due date and verification method",
                          "reuse":"Approved lessons and limits on reuse",
                          "comprehension_count":"Correct answers / responses to the comprehension check",
                          "voluntary_count":"Voluntary next steps / people offered a choice",
                          "question":"What should the next cycle investigate?"}),
}
EDITORIAL_LABELS = ["Topic introduction or alert", "Podcast with one subject matter expert",
                    "White paper", "Topic board discussion", "Expert panel podcast",
                    "After-action report"]


def new_sequence():
    # Applies only when an authorized campaign starts a new cycle.
    # Stored reviews still select their own sequence via review_steps.
    return os.getenv("SALUS_FLYWHEEL_EDITORIAL", "1") == "1"


def review_steps(review):
    return EDITORIAL_STEPS if review.get("sequence") == "editorial" else CAMPAIGN_STEPS


def initial_review(turn=1, question=""):
    if new_sequence():
        return dict(turn=turn, question=question, step="intro", sequence="editorial",
                    notes={}, parked="", closed=False)
    return dict(turn=turn, question=question, step="brief", notes={}, parked="", closed=False)


def campaign_update(previous, edit):
    state = previous or initial_review()
    step, action = state["step"], edit.operation
    # Selecting a sector is local. A private edit never skips a required review.
    # Keep the older, branching sequence and immutable closed turns intact.
    if action == "annotate":
        from salcapa_flywheel_notes import LOCAL
        if (not edit.checkpoint or not edit.fields or edit.reason or state.get("sequence")!="editorial"
                or edit.step not in EDITORIAL_STEPS or state["closed"] or state["parked"]
                or any(k in LOCAL for k in edit.fields)):
            raise HTTPException(422,"Keep notes separate from recorded permissions and results.")
        draft = campaign_update(dict(state,step=edit.step),
                                CampaignEdit(step=edit.step,operation="save",fields=edit.fields))
        return dict(draft,step=step)
    if edit.checkpoint:
        raise HTTPException(422,"This operation does not use a production checkpoint.")
    if action in ("prepare", "revise"):
        order = list(EDITORIAL_STEPS)
        if (state.get("sequence") != "editorial" or state["closed"] or state["parked"]
                or edit.step not in order or step not in order or edit.step == step
                or (action == "prepare") != (order.index(edit.step) > order.index(step))):
            raise HTTPException(409, "Return to the open Flywheel and select a different step.")
        if edit.reason or not edit.fields:
            raise HTTPException(422, "Edit a field before saving this step.")
        # Reuse the current-step validator, including contact, count and choice checks.
        # Planning cannot pre-certify a recording or carry a later review across a revision.
        if edit.fields.get("reviewed", "").strip() == CAMPAIGN_OPTIONS["reviewed"][0]:
            raise HTTPException(422, "Confirm the recording and transcript at the active podcast step.")
        draft = campaign_update(dict(state, step=edit.step),
                                CampaignEdit(step=edit.step, operation="save", fields=edit.fields))
        if action == "prepare":
            return dict(draft, step=step)
        for key in order[order.index(edit.step):]:
            if "reviewed" in draft["notes"].get(key, {}):
                draft["notes"][key] = {**draft["notes"][key], "reviewed": ""}
        return draft
    if edit.step != step or state["closed"] != (action == "new_turn") or bool(state["parked"]) != (action == "resume"):
        raise HTTPException(409, "Reopen the campaign and use the current review step.")
    if (action in ("resume", "new_turn") and edit.fields) or (action == "park") != bool(edit.reason):
        raise HTTPException(422, "Include a reason only when parking the topic.")
    sequence = review_steps(state)
    final = next(reversed(sequence))
    if action == "new_turn":
        return initial_review(state["turn"] + 1, state["notes"][final]["question"])
    if action == "resume":
        return dict(state, parked="")
    labels = sequence[step][2]
    original = state["notes"].get(step, {})
    recorded_counts = state.get("outcome_counts", {})
    fields = {**original, **(recorded_counts if step in ("lessons","after_action") else {}),
              **{k: v.strip() for k, v in edit.fields.items()}}
    for key, value in fields.items():
        if (key not in labels or len(value) > 420 or
                (key in CAMPAIGN_OPTIONS and value and value not in CAMPAIGN_OPTIONS[key])):
            raise HTTPException(422, "Use the fields and options for this step only.")
        if re.search(r"[^\s@]+@[^\s@]+\.[^\s@]+|\x00", value):
            raise HTTPException(422, "Keep contact details out of the campaign review.")
        if key in CAMPAIGN_AGGREGATE_COUNTS and value and value != "Unmeasured":
            counts = re.fullmatch(r"([0-9]{1,7})\s*/\s*([0-9]{1,7})", value)
            if not counts or not 0 <= int(counts[1]) <= int(counts[2]) or int(counts[2]) == 0:
                raise HTTPException(422, "Use aggregate counts as numerator / denominator, or enter Unmeasured.")
            fields[key] = f"{int(counts[1])} / {int(counts[2])}"
    if re.search(r"@|\x00", edit.reason):
        raise HTTPException(422, "Use a non-identifying reason.")
    if action == "save" and not any(fields.values()) and not state["notes"].get(step):
        raise HTTPException(422, "Add an observation before saving progress.")
    notes = {**state["notes"], step: {k: v for k, v in fields.items() if k not in CAMPAIGN_AGGREGATE_COUNTS}}
    new = dict(state, notes=notes, parked=edit.reason)
    if step in ("lessons", "after_action"):
        counts = {k: v for k, v in fields.items() if k in CAMPAIGN_AGGREGATE_COUNTS and v}
        if counts or recorded_counts:
            new["outcome_counts"] = counts
    if action == "advance":
        if any(not fields.get(k) for k in labels if k not in CAMPAIGN_AGGREGATE_COUNTS):
            raise HTTPException(422, "Complete the required fields before advancing, or park this topic.")
        for key in ("confirmed", "reviewed"):
            if key in labels and fields[key] != CAMPAIGN_OPTIONS[key][0]:
                raise HTTPException(422, "Review is incomplete. Save the evidence or park the topic.")
        if step == final:
            if state["question"] and normalize(fields["question"]) == normalize(state["question"]):
                raise HTTPException(422, "Identify a distinct next question.")
            new["closed"] = True
        elif step == "format" and fields["format"] != PODCAST:
            new["step"] = "perspectives"
        else:
            order = list(sequence)
            new["step"] = order[order.index(step) + 1]
    if new == state:
        raise HTTPException(422, "No campaign changes to save.")
    return new


class Change(Strict):
    key: str = Field(default="",max_length=80,pattern=r"^[a-z0-9-]*$")
    revision: int = Field(ge=0)
    action: Literal["suggestion","save","review","ready","draft","archived","restore","campaign"]
    content: Topic | None = None
    previous: int | None = Field(default=None,ge=0)
    campaign: CampaignEdit | None = None
    workspace: str = Field(default="",max_length=12,pattern=r"^[a-z0-9]*$")

def load_catalog():
    catalog = {}
    for t in json.loads((ROOT/"discovery_catalog.json").read_text("utf-8")):
        key=t["key"]
        assert key not in catalog and re.fullmatch(r"[a-z0-9-]+",key)
        assert re.fullmatch(r"https://www\.salus\.solutions/group/[a-z0-9-]+/about",t["board"])
        resources=[dict(kind="Video",label=t["title"],url=t["video"])] if t["video"] else []
        resources.extend(dict(kind="Document",label=label,url=url) for label,url in t["docs"])
        data=Topic(**{k:t[k] for k in ("title","category","summary","question")},resources=resources)
        organization=t.get("organization")
        if organization is not None and organization not in DISPLAY:
            raise ValueError("Unrecognized discovery organization")
        catalog[key]=dict(key=key,revision=0,status="public",board=t["board"],organization=organization,
          live="https://www.salus.solutions/discoverylibrary-old?topic="+key+"#salus-discovery",
          content=data.model_dump(),recorded_at="")
    return catalog

def register_discovery(core):
    app=core.app
    catalog=load_catalog()
    # The source release is independent of permission to operate the Flywheel.
    # Require an explicit deployment setting even for an already open browser.
    def campaign_enabled():
        return os.environ.get("SALUS_DISCOVERY_CAMPAIGN_ENABLED") == "1"
    def require_campaign():
        if not campaign_enabled():
            raise HTTPException(404, "Campaign review is unavailable. Reload the library.",
                                headers={"Cache-Control": "private, no-store"})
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
    from salcapa_board_requests import register_boards, scoped
    register_boards(core, authorized, catalog)

    def read(conn,tid,key=None,*,include_plans=False):
        rows=conn.execute("""SELECT r.topic_key,r.revision,r.data_json,r.recorded_at FROM discovery_library_revisions r
            WHERE r.tenant_id=? """+("AND r.topic_key=? " if key else """AND r.revision=(SELECT MAX(b.revision)
            FROM discovery_library_revisions b WHERE b.tenant_id=r.tenant_id AND b.topic_key=r.topic_key) """)+
            "ORDER BY r.revision DESC", (tid,key) if key else (tid,))
        out=[]
        for row in rows:
            k=row["topic_key"]
            item=json.loads(row["data_json"])
            if "plan_owner" in item and not include_plans:
                continue
            out.append({**catalog.get(k,{}),**item,"key":k,
                        "recorded_at":row["recorded_at"],"revision":row["revision"]})
        return out
    def history(conn,tid,key):
        return read(conn,tid,key)+([catalog[key]] if key in catalog else [])
    from salcapa_connected_review import register
    register(core, authorized, require_campaign, history, read, catalog)

    def planned(conn,tid,key):
        return read(conn,tid,key,include_plans=True)+([catalog[key]] if key in catalog else [])
    def channels(conn,ctx,request):
        if not campaign_enabled() or not new_sequence():
            return set()
        tid,uid=ctx["tenant_id"],ctx["user_id"]
        owned={code for code in DISPLAY if os.getenv(f"SALUS_FLY_{tid}_{uid}_{code.upper()}")=="owner"}
        if not owned or core.protected_member_request(request) or getattr(
                request.state,"level1a_report_tenant_id",None) is not None:
            return set()
        try:
            verify(conn,core,ctx,request)
        except HTTPException:
            return set()
        return owned
    def access_to(row,ctx,owned):
        return ("plan_owner" not in row or
                (row["plan_owner"]==ctx["user_id"] and row.get("organization") in owned
                 and row["key"].startswith("plan-") and row["key"] not in catalog))
    def visible_history(conn,ctx,request,key):
        rows=planned(conn,ctx["tenant_id"],key)
        if rows and any("plan_owner" in item for item in rows):
            owned=channels(conn,ctx,request)
            if not all("plan_owner" in item and access_to(item,ctx,owned) for item in rows):
                raise HTTPException(404,"Unknown topic.")
        return rows

    def conflict():
        raise HTTPException(409,"This record changed or its title is already in use. Reload the library.")
    def editorial(row):
        # The editorial list, history, catalog and public links never carry private notes.
        values={k:v for k,v in row.items() if k not in {"campaign","plan_owner"}}
        if "plan_owner" in row:
            values["planning"]=True
        return values
    from salcapa_flywheel import register as register_work
    register_work(core, catalog, authorized, require_campaign, history, initial_review, {**CAMPAIGN_STEPS, **EDITORIAL_STEPS})

    from salcapa_flywheel_run import eligible, register as register_production
    register_production(core, catalog, authorized, require_campaign, history, initial_review)
    from salcapa_flywheel_team import register as register_assignments,overview,verify,protect_meetings
    register_assignments(core,catalog,authorized,require_campaign,planned,initial_review)
    from salcapa_flywheel_episode import register as register_episode
    register_episode(core, catalog, authorized, require_campaign, planned, initial_review)

    @app.get("/api/admin/discovery/campaign")
    def campaign(request:Request,response:Response,key:str,revision:int):
        response.headers["Cache-Control"]="private, no-store"
        ctx=authorized(request)
        require_campaign()
        conn=core.db()
        try:
            versions=visible_history(conn,ctx,request,key) if key else []
            if not versions or versions[0]["revision"] != revision:
                conflict()
            latest=versions[0]
            # Show one final snapshot per prior turn, including an incomplete review
            # invalidated by an editorial change. Never merge prior checks into a new turn.
            prior=[]
            for newer, older in zip(versions, versions[1:]):
                review=older.get("campaign")
                replacement = newer.get("campaign")
                reopened = (review and replacement and review.get("sequence") == "editorial"
                            and replacement.get("sequence") == "editorial"
                            and EDITORIAL_STEPS[replacement["step"]][0] < EDITORIAL_STEPS[review["step"]][0])
                if review and (not replacement or replacement["turn"] != review["turn"] or reopened):
                    prior.append({"revision":older["revision"],"review":review})
            review = latest.get("campaign") or initial_review(question=latest["content"]["question"])
            editorial = review.get("sequence") == "editorial"
            from salcapa_flywheel_notes import display,plan
            impact=display(plan(review))
            production=editorial and eligible(ctx,latest,catalog)
            planning=editorial and "plan_owner" in latest and latest["status"]=="draft"
            staff=overview(conn,core,ctx,request,latest,review) if production or planning else {}
            from salcapa_flywheel_organizations import field_labels,personal
            org=latest.get("organization")
            labels=EDITORIAL_LABELS
            if personal(org):
                labels=list(EDITORIAL_LABELS)
                labels[1],labels[4]="Personal interview","Panel discussion"
            fields={k:(left,right,field_labels(org,k,v)) for k,(left,right,v) in review_steps(review).items()}
            return {**({"influence":impact} if impact else {}),
                    "review":review, "steps":fields, "stage_notes_enabled":editorial,
                    "prior_labels":{k:field_labels(org,k,v[2]) for k,v in {**CAMPAIGN_STEPS,**EDITORIAL_STEPS}.items()},
                    "views":{"Flywheel":labels} if editorial else CAMPAIGN_VIEWS,
                    "options":CAMPAIGN_OPTIONS,
                    "prior":prior, **staff, **({"production":True} if production else {}),
                    **({"planning":True} if planning else {}),
                    **({"work_enabled": True} if
                        latest.get("organization") and latest["content"] == catalog.get(key, {}).get("content") and
                        os.getenv(f"SALUS_FLY_{ctx['tenant_id']}_{ctx['user_id']}_{latest['organization'].upper()}") in
                        {"owner", "editor"} else {})}
        finally:conn.close()
    @app.get("/api/admin/discovery")
    def view(request:Request,response:Response,key:str=""):
        response.headers["Cache-Control"]="private, no-store"
        ctx=authorized(request)
        conn=core.db()
        try:
            if key:
                revisions=visible_history(conn,ctx,request,key)
                if not revisions: raise HTTPException(404,"Unknown topic.")
                return {"history":[editorial(row) for row in revisions]}
            records=dict(catalog)
            owned=channels(conn,ctx,request)
            for row in read(conn,ctx["tenant_id"],include_plans=True):
                if access_to(row,ctx,owned):
                    records[row["key"]]=row
            result={"topics":[editorial(row) for row in records.values()]}
            if scoped(ctx):
                result["board_requests_enabled"] = True
            if campaign_enabled():
                result["campaign_enabled"]=True
                result["channels"]=channel_list()
                if owned:
                    result["planning_channels"]=sorted(owned)
                for item in result["topics"]:
                    basis = records[item["key"]].get("campaign") or initial_review()
                    if (basis.get("sequence") == "editorial" and not basis["closed"] and not basis["parked"]
                            and eligible(ctx, item, catalog)):
                        item["production"] = True
            return result
        finally:conn.close()
    @app.post("/api/admin/discovery")
    def change(p:Change,request:Request,response:Response):
        response.headers["Cache-Control"]="private, no-store"
        ctx=authorized(request,True)
        if p.action=="campaign" or p.campaign is not None:
            require_campaign()
        tid=ctx["tenant_id"]
        conn=core.db()
        try:
            from salcapa_flywheel_run import lock
            lock(conn,tid)
            if p.workspace:
                if (p.key or p.action!="save" or p.previous is not None or p.workspace not in channels(conn,ctx,request)):
                    raise HTTPException(403,"Choose a channel where you can plan new topics.")
            key=p.key or (("plan-" if p.workspace else "topic-")+secrets.token_hex(12))
            versions=visible_history(conn,ctx,request,key)
            latest=versions[0] if versions else None
            if (p.key and not latest) or p.revision!=(latest["revision"] if latest else 0):conflict()
            status=latest["status"] if latest else ""
            workspace=p.workspace or (latest["organization"] if latest and "plan_owner" in latest else "")
            if workspace and p.action not in {"save","campaign","archived","draft","restore"}:
                raise HTTPException(409,"Plan privately until the channel has a reviewed public topic and board.")
            # While disabled, leave prior reviews only in their immutable revisions.
            campaign=latest.get("campaign") if latest and campaign_enabled() else None
            if (p.action=="campaign") != bool(p.campaign):
                raise HTTPException(422,"Keep the private campaign review separate from editorial work.")
            if p.action=="campaign":
                if not latest or status=="archived" or p.content or p.previous is not None:
                    raise HTTPException(422,"Select one existing, active topic for a private review.")
                data=latest["content"]
                campaign=campaign_update(campaign or initial_review(question=data["question"]), p.campaign)
                if p.campaign.operation=="annotate":
                    if not eligible(ctx,latest,catalog) or core.protected_member_request(request) or getattr(
                            request.state,"level1a_report_tenant_id",None) is not None:
                        raise HTTPException(403,"Only the assigned host may edit a running Flywheel.")
                    from salcapa_flywheel_run import internal_assignment
                    try:
                        internal_assignment(conn,ctx,request,vars(core))
                    except PermissionError:
                        raise HTTPException(403,"Verify your assignment.") from None
                if latest.get("organization") and latest["status"]=="public" and (
                        p.campaign.operation=="annotate" or getattr(conn,"backend","")=="postgres" or
                        conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='discovery_work'").fetchone()):
                    from salcapa_flywheel_notes import saved
                    saved(conn,tid,ctx,latest,campaign,p.campaign,p.revision+1,core,request)
            elif p.action in ("save","suggestion"):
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
            name=reserve_name(conn,tid,key,data,catalog,workspace)
            # A changed editorial basis invalidates any prior review. Never restore private
            # approval evidence into a different draft. Earlier revisions remain immutable.
            record=dict(content=data,status=status)
            if campaign and p.action!="restore" and latest["content"]==data:
                record["campaign"]=campaign
            if workspace:
                record.update(plan_owner=ctx["user_id"],organization=workspace)
                if "campaign" not in record:
                    turn=1 if not latest else latest.get("campaign",{}).get("turn",1)+1
                    record["campaign"]=initial_review(turn=turn,question=data["question"])
            if latest and latest.get("organization") and campaign_enabled():
                protect_meetings(conn,tid,latest,record)
            rev=p.revision+1
            now=datetime.now(timezone.utc).isoformat(timespec="seconds")
            result=conn.execute("""INSERT INTO discovery_library_revisions
                (tenant_id,topic_key,revision,name_key,data_json,author_id,recorded_at) VALUES (?,?,?,?,?,?,?)
                ON CONFLICT(tenant_id,topic_key,revision) DO NOTHING""",
                (tid,key,rev,name,json.dumps(record,ensure_ascii=False),ctx["user_id"],now))
            if result.rowcount!=1:conflict()
            audit_action=p.action+("_"+p.campaign.operation if p.campaign else "")
            core.audit(conn,"DISCOVERY_"+audit_action.upper(),"discovery_topic",None,
                "topic="+key+" revision="+str(rev),core.actor(request),tenant_override=tid)
            conn.commit()
            return {"key":key,"revision":rev,"status":status}
        except Exception:
            conn.rollback()
            raise
        finally:conn.close()
