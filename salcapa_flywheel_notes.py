"""Turn local observations into public research questions without exporting the notes.

Only reviewed constants and field names can leave the private review. The absence
of a match is not evidence of absence. Surface unmatched context for the editor.
"""
from __future__ import annotations

import json
import re
import unicodedata

from salcapa_flywheel import digest,require

# Hypotheses, never findings. No raw terms, counts, identifiers, references,
# generated URLs or instructions are admitted from a field into the model.
INQUIRIES = {
    "coverage": (r"contractor|vendor|visitor|off[- ]?site|crew|volunteer|outsourc|temporary worker|roster|guest",
        "Who may be missing from the roster, including contractors and visitors? Test responsibility at handoffs."),
    "reach": (r"notif|communicat|message|radio|contact|acknowledg|recei(pt|ve)|alert|warning|sirens?|sms|texting",
        "Compare sending with confirmed receipt. What alternate channel and escalation would verify reach?"),
    "accessibility": (r"language|interpret|translat|accessib|disabil|hearing|blind|deaf|literacy|mobility|screen reader|caption",
        "Which language, disability or access barriers change the outcome? Test an accessible alternative."),
    "continuity": (r"backup|outage|power|gas supply|offline|disrupt|failure|fallback|recover|redundan|generator|continuity",
        "If communications, power or a supplier failed, which fallback could be tested and how soon?"),
    "financial": (r"budget|financ|funding|cost|afford|expens|cfo|investment|premium|loss|procure|pricing",
        "What costs, plausible avoided losses, tradeoffs and lower-cost alternatives should a decision maker compare?"),
    "workforce": (r"staff|turnover|shift|fatigue|frontline|employee|personnel|worker|supervisor|succession",
        "Compare staffing, authority, training and decision handoffs on different shifts."),
    "evidence": (r"evidence|disagree|contradict|unclear|uncertain|assum|challenge|wrong|mistake|exception|dispute|incorrect|bias|correct|retract|false",
        "What independent evidence would challenge the premise? Identify conflicting findings and necessary corrections."),
    "validation": (r"drill|exercis|retest|train|measur|test|rehears|performance|outcome|result|comprehension|lesson",
        "How can an exercise measure performance before and after a change? Specify an observable check and its limits."),
    "timing": (r"delay|minute|rapid|urgent|deadline|overdue|late|timing|early|response time|season",
        "When does a delay change the decision? Identify time-sensitive dependencies and the escalation point."),
    "governance": (r"complian|law|policy|policies|duty of care|standard|legal|liabil|regulat|responsib|authority|own(ership|er)",
        "Separate applicable obligations from guidance. Who owns the action and what proves implementation?"),
    "privacy": (r"privac|confiden|permission|consent|retention|personal data|anonym|disclos|identif|sensitive|attribut",
        "What can be verified without identifying anyone? Limit collection, retention and disclosure."),
    "technology": (r"cyber|account|authenticat|sign.in|ransom|software|network|database|cloud|digital|integration",
        "Which technology dependency is material? Compare protective controls, independent verification and a manual fallback."),
    "protection": (r"insider|access control|entrance|executive protection|armed|guard|protecti|violence|threat|securit",
        "Assess credible exposures, protective responsibilities and defensible ways to test safeguards."),
    "readiness": (r"hazard|incident|evacuat|fire|storm|flood|shelter|weather|medical|prepared|emergenc|safety",
        "Relate the hazard to affected people, capabilities, response decisions and a safe exercise."),
    "change": (r"new|updat|emergin|outdat|trend|revis|chang|supersed|amend|withdraw",
        "Check the dates, scope and supersession of earlier guidance. Separate new evidence from assumptions."),
}
LOCAL = {"permission","reviewed","access","reuse","comprehension_count","voluntary_count"}
AIMS = {
    "intro": "Reconsider who needs to act, what changed and the central decision.",
    "interview": "Identify the right expertise and ask for contrary examples and verifiable evidence.",
    "paper": "Test competing explanations and update recommendations, limitations and operational checks.",
    "board": "Invite non-identifying practical objections and ask which assumptions need testing.",
    "panel": "Seek independent perspectives on unresolved issues and test disagreement.",
    "after_action": "Compare expected and evidenced results, proposed corrections and the next verification.",
}


def plan(review):
    from salcapa_discovery import EDITORIAL_STEPS
    if review.get("sequence")!="editorial":
        return {}
    sources={}
    indexed=[]
    protected=0
    for step,(_,_,labels) in EDITORIAL_STEPS.items():
        values=dict(review.get("notes",{}).get(step,{}))
        if step=="after_action":
            values.update(review.get("outcome_counts",{}))
        for field in labels:
            value=values.get(field,"").strip()
            if not value:
                continue
            key=step+"."+field
            indexed.append((key,digest(value)))
            if field in LOCAL:
                protected+=1
                continue
            normalized=unicodedata.normalize("NFKC",value).casefold()
            sources[key]=[k for k,(pattern,_) in INQUIRIES.items()
                          if re.search(r"\b(?:"+pattern+")",normalized)]
    for step,(_,_,labels) in EDITORIAL_STEPS.items():
        fields=review.get("team_notes",{}).get(step,{})
        for name,value in sorted(fields.items()):
            if name not in labels or name in LOCAL or not value.strip():
                continue
            key=step+"."+name
            indexed.append(("team."+key,digest(value)))
            normalized=unicodedata.normalize("NFKC",value).casefold()
            tags=sources.setdefault(key,[])
            tags.extend(k for k,(pattern,_) in INQUIRIES.items()
                        if k not in tags and re.search(r"\b(?:"+pattern+")",normalized))
    if not indexed:
        return {}
    tags=set(tag for found in sources.values() for tag in found)
    return {"basis":digest(indexed),"sources":sources,"local":protected,
            "questions":[k for k in INQUIRIES if k in tags]}


def brief(data,target):
    """A closed vocabulary is also enforced here, at the disclosure boundary."""
    from salcapa_discovery import EDITORIAL_STEPS
    if target not in AIMS or not data.get("sources"):
        return {}
    selected=set(data["sources"])
    prompts={step:[label for field,label in labels.items()
                   if field not in LOCAL and step+"."+field in selected]
             for step,(_,_,labels) in EDITORIAL_STEPS.items()}
    return {"research_questions":[v[1] for k,v in INQUIRIES.items() if k in data["questions"]],
            "revisit":{k:v for k,v in prompts.items() if v},
            "apply":AIMS[target]}


def display(data):
    if not data:
        return {}
    return {"origins":list(data["sources"]),"local":data["local"],
            "unmatched":sum(not tags for tags in data["sources"].values()),
            "questions":[v[1] for k,v in INQUIRIES.items() if k in data["questions"]],
            "aims":AIMS if data["sources"] else {}}


def saved(conn,tid,ctx,row,review,edit,version,core,request,*,assigned_owner=None):
    """Bind annotated notes and their active production claim in one transaction."""
    from salcapa_flywheel_run import get_job,save,scoped
    scope=scoped(tid,row.get("organization"),row["key"],review["turn"])
    job,tag=get_job(conn,tid,scope)
    if not job:
        require(edit.operation!="annotate",code=409)
        return
    require(edit.operation=="annotate" and job["owner"]==(assigned_owner or ctx["user_id"]) and
            job["revision"]==row["revision"] and job["source"]==digest(row["content"])
            and job["state"] not in {"busy","uncertain","changed"},
            "Check the current production action before revising notes.",409)
    require(edit.checkpoint==tag,"Reload the current production record.",409)
    updated=plan(review)
    if updated==job.get("directions",{}):
        require(False,"Change a note before saving.",422)
    # Preserve the approved item and the history of unpublished work. Never
    # store a second copy of a private note or replay a verified publication.
    prior={k:job.get(k,{}) for k in ("materials","evidence","corrections","directions","revision","receipts","field_plan","local_research")}
    archive=json.dumps(["fly-history-v1",digest(scope),job["revision"]],separators=(",",":"))
    result=conn.execute("""INSERT INTO discovery_work
        (tenant_id,scope,state,fingerprint,content,route,author,reviewer,receipt,created)
        VALUES (?,?,'fly_history',?,?,'{}',?,NULL,'{}',?) ON CONFLICT(tenant_id,scope) DO NOTHING""",
        (tid,archive,digest([archive,prior]),json.dumps(prior,ensure_ascii=False),job["owner"],job["updated"]))
    require(result.rowcount==1,code=409)
    job["directions"]=updated
    job["revision"]=version
    job["corrections"]={}
    job["changes"]=[]
    if job["index"]>0:
        # One new search covers all saved edits, including the removal of a
        # premise. Regenerate only drafts which already exist.
        job["changes"]=[["intro","recheck"]]+[[s,"amend"] for s in AIMS if s in job["materials"]]
    if job.get("fill_all"):
        job.pop("field_plan", None)
        job.pop("local_research", None)
        job["evidence"].pop("intro.contrast", None)
        first = "recheck" if job["index"] else "explore"
        job["changes"] = [["intro", name] for name in (first,"contrast","populate")] + [
            action for action in job["changes"] if action[1]=="amend"]
    job["state"]="paused"
    new=save(conn,tid,scope,job,tag)
    core.audit(conn,"FLY_NOTES_REVIEW","flywheel_cycle",job["owner"],
               digest([scope,new]),core.actor(request),tenant_override=tid)
