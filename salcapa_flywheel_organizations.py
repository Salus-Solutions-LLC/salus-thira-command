"""One reviewed register for channel, organization and combined Flywheels.

The legacy organization key identifies an editorial workspace, not a legal
relationship or a grant. No account, agreement, mailing permission, approval,
calendar, topic or publishing destination is ever inherited from a parent.
"""
from dataclasses import dataclass
import re
from typing import Annotated

from pydantic import AfterValidator,Field


@dataclass(frozen=True)
class Workspace:
    label:str
    brand:str
    focus:str
    kind:str="both"
    parent:str=""
    interview:str="expert"


# Add a reviewed row here to support either an independent channel, multiple
# channels for one organization or an organization that is itself a channel.
PROFILES={
    "salus":Workspace("Salus","Salus Solutions","Address organizational protection and operational readiness."),
    "hftp":Workspace("HFTP","HFTP","Address hospitality finance and technology practitioners."),
    "infragard":Workspace("InfraGard","InfraGard","Address infrastructure resilience using public information only."),
}

EXPERIENCE=(
    "Focus on lived experience and personal reflections. Let the guest choose their public identity. "
    "Separate recollections from verified facts. Omit identifying details of others, protected operations, "
    "sensitive locations and current operational procedures. Ask before sharing any personal story."
)


def register(items):
    names={}
    full={}
    voice={}
    for code,record in items.items():
        label,brand,focus=record.label,record.brand,record.focus
        if (not re.fullmatch(r"[a-z][a-z0-9]{1,11}",code) or code in {"all","unassigned","constructor","prototype"}
                or not all(re.fullmatch(r"[\w &'’().,-]{2,68}",v) and v==v.strip() for v in (label,brand))
                or label.casefold() in {n.casefold() for n in names.values()}
                or brand.casefold() in {n.casefold() for n in full.values()}
                or not isinstance(focus,str) or not 1<=len(focus)<=300
                or record.kind not in {"both","channel","organization"}
                or record.interview not in {"experience","expert"}
                or (record.parent and (record.kind!="channel" or record.parent not in items or
                    items[record.parent].kind=="channel"))):
            raise ValueError("Check the reviewed organization and channel register")
        names[code]=label
        full[code]=brand
        voice[code]=brand+". "+focus+(" "+EXPERIENCE if record.interview=="experience" else "")
    return names,full,voice


DISPLAY,BRAND,VOICE=register(PROFILES)


# Field keys and the review sequence remain stable across interview formats.
STORY_LABELS={
    "intro":{"audience":"Who will hear this story and what do they want to understand?",
             "signal":"Why does this experience matter now?", "question":"What would you like to ask the guest?"},
    "interview":{"expert":"Experience or perspective to look for · no names",
                 "questions":"Open questions, sensitive subjects to avoid and when to pause",
                 "claims":"What context can we check without identifying others?"},
    "paper":{"thesis":"What should readers understand about this experience?",
             "counter":"What is remembered differently and what remains uncertain?",
             "action":"Which lessons might transfer, and what limits that comparison?"},
    "panel":{"experts":"Different perspectives to include · no names",
             "challenge":"Which recollections need context or a different perspective?"},
}
STORY_TASKS={
    "intro":"Introduce the lived experience and why listeners might care. End with one open question.",
    "interview":("Prepare an oral history interview guide. Ask about the guest's life, choices and reflections. "
                 "Discuss boundaries, attribution, permission to record and the option to pause or skip a question. "
                 "Offer follow-ups and a closing. Never script a guest's answers or ask for private operational detail."),
    "panel":("Prepare a panel discussion of different lived experiences. Invite each guest to set boundaries, "
             "choose attribution and approve recording. Include opening, open questions, follow-ups and closing. "
             "Respect differing memories. Never invent guest names, answers or conclusions."),
}
def personal(org):
    return org in PROFILES and PROFILES[org].interview=="experience"


def field_labels(org,step,labels):
    if not personal(org):
        return labels
    overrides=STORY_LABELS.get(step,{})
    return {key:overrides.get(key,label) for key,label in labels.items()}


def direction(org,step,default):
    return STORY_TASKS.get(step,default)+" "+EXPERIENCE if personal(org) else default


def channel_list():
    return [{"code":code,"label":profile.label,"kind":profile.kind,
             "parent":profile.parent,"interview":profile.interview}
            for code,profile in PROFILES.items()]


def valid(code):
    if code not in BRAND:
        raise ValueError("Choose a registered channel or organization")
    return code


Organization=Annotated[str,Field(min_length=2,max_length=12),AfterValidator(valid)]
