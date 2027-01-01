"""Staff assignments are per topic, turn and channel, with independent interview hosts.

The directory is a list of already approved internal users. A staff assignment
never grants sign-in, research accounts, a mailbox, release or owner authority.
"""
from __future__ import annotations

import json
import os
import re
from typing import Literal

from fastapi import HTTPException,Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel,ConfigDict,Field

from salcapa_flywheel import digest,NO_STORE,require
from salcapa_flywheel_organizations import Organization,PROFILES,field_labels
from salcapa_flywheel_run import eligible,get_job,lock,moment,scoped
from salus_staff_internal import dashboard_assignment,internal_assignment

TEAM="/api/admin/discovery/campaign/team"
MINE="/api/staff/flywheel"
IDENTITY=("System Administrator","Assessment Director","Program Owner")
KEYS=("lead","interview","panel")


class Item(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    organization:Organization
    key:str=Field(min_length=1,max_length=128)
    revision:int=Field(ge=0)
    turn:int=Field(gt=0)


class Assign(Item):
    action:Literal["read","save"]
    checkpoint:str=Field(default="",pattern=r"^(?:[0-9a-f]{64})?$")
    lead:int=Field(default=0,ge=0)
    interview:int=Field(default=0,ge=0)
    panel:int=Field(default=0,ge=0)


class Notes(Item):
    checkpoint:str=Field(pattern=r"^[0-9a-f]{64}$")
    step:Literal["intro","interview","paper","board","panel","after_action"]
    fields:dict[str,str]=Field(min_length=1,max_length=10)


def space(tid,org,key,turn):
    return json.dumps(["fly-team-v1",tid,org,key,turn],separators=(",",":"))


def allowed(tid,uid,org):
    value=os.getenv(f"SALUS_FLY_ASSIGN_{tid}_{uid}_{org.upper()}","")
    return {"lead":{"lead"},"host":{"interview","panel"},"lead-host":set(KEYS)}.get(value,set())



def directory(conn,tid,org,owner,bindings=None):
    result={}
    rows=conn.execute("""SELECT u.id,u.role,u.external_subject FROM users u
        JOIN tenants t ON t.id=u.tenant_id WHERE u.tenant_id=? AND u.status='Active' AND
        u.identity_provider='entra' AND t.status='Active' ORDER BY u.id""",(tid,)).fetchall()
    for entry in rows:
        uid=entry["id"]
        roles=allowed(tid,uid,org)
        if entry["role"] not in IDENTITY or not entry["external_subject"]:
            continue
        prefix="SALUS_STAFF_CHAT_OWNER" if entry["role"]=="Program Owner" else "SALUS_STAFF_INTERNAL"
        pin=os.getenv(f"{prefix}_{tid}_{uid}","")
        if not re.fullmatch(r"[0-9a-f]{64}",pin):
            continue
        if uid==owner:
            if entry["role"]!="System Administrator":
                continue
            result[uid]={"user":uid,"name":"Me","roles":list(KEYS)}
        else:
            label=os.getenv(f"SALUS_FLY_PERSON_{tid}_{uid}","").strip()
            if not roles or not re.fullmatch(r"[\w'’ .,-]{2,80}",label) or label.casefold()=="me":
                continue
            result[uid]={"user":uid,"roles":sorted(roles),"name":label}
        if bindings is not None:
            bindings[str(uid)]=digest([tid,uid,entry["role"],entry["external_subject"],pin])
    # Two identical display labels cannot be safely distinguished by the owner.
    counts=[r["name"].casefold() for r in result.values()]
    return {k:v for k,v in result.items() if counts.count(v["name"].casefold())==1}


def stored(conn,tid,org,key,turn):
    scope=space(tid,org,key,turn)
    row=conn.execute("""SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?""",(tid,scope)).fetchone()
    if not row:
        return None,""
    data=json.loads(row["content"])
    require(row["state"]=="fly_assignment" and row["author"]==data["owner"]
            and digest([scope,data])==row["fingerprint"],code=409)
    return data,row["fingerprint"]


def restricted(core,request,write):
    core.require(request,"read")
    ctx=core.auth_context(request)
    require(ctx.get("role") in IDENTITY and ctx.get("auth_mode")=="oidc"
            and not core.protected_member_request(request)
            and getattr(request.state,"level1a_report_tenant_id",None) is None
            and all(type(ctx.get(k)) is int and ctx[k]>0 for k in ("tenant_id","user_id")))
    if write:
        require(request.headers.get("sec-fetch-site")=="same-origin" and
                request.headers.get("content-type","").split(";")[0].lower()=="application/json")
    return ctx


def verify(conn,core,ctx,request):
    try:
        if ctx.get("role")=="Program Owner":
            dashboard_assignment(conn,ctx,request,vars(core))
        else:
            internal_assignment(conn,ctx,request,vars(core))
    except PermissionError:
        raise HTTPException(403,"Verify the internal staff assignment.",headers=NO_STORE) from None


def owns(ctx,row,catalog):
    if "plan_owner" not in row:
        return eligible(ctx,row,catalog)
    tid,uid=ctx["tenant_id"],ctx["user_id"]
    org=row.get("organization")
    return (row["plan_owner"]==uid and org in PROFILES and row["key"].startswith("plan-")
            and row["key"] not in catalog and row["status"]=="draft"
            and os.getenv(f"SALUS_FLY_{tid}_{uid}_{org.upper()}")=="owner")


def protect_meetings(conn,tid,latest,record):
    """Never orphan a saved guest list or an outstanding invitation."""
    if latest["status"]!="public" and "plan_owner" not in latest:
        return
    current=latest.get("campaign",{})
    turn=current.get("turn",1)
    revised=record.get("campaign",{})
    if (record["status"]==latest["status"] and record["content"]==latest["content"]
            and revised.get("turn",1)==turn and not revised.get("closed") and not revised.get("parked")):
        return
    if getattr(conn,"backend","")!="postgres" and not conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='discovery_work'").fetchone():
        return
    for step in ("interview","panel"):
        scope=json.dumps(["episode-v1",tid,latest["organization"],latest["key"],turn,step],separators=(",",":"))
        record=conn.execute("SELECT state FROM discovery_work WHERE tenant_id=? AND scope=?",(tid,scope)).fetchone()
        require(not record,"Resolve the interview and release the guest list before changing this topic.",409)


def roles(conn,ctx,row,review,catalog):
    tid,uid=ctx["tenant_id"],ctx["user_id"]
    org=row.get("organization")
    if not org or not allowed(tid,uid,org):
        return set(),"",0
    record,tag=stored(conn,tid,org,row["key"],review["turn"])
    if (not record or record["source"]!=digest(row["content"])
            or not owns({"tenant_id":tid,"user_id":record["owner"]},row,catalog)
            or review.get("sequence")!="editorial" or review.get("parked") or review.get("closed")):
        return set(),"",0
    # Recheck eligibility on every use, including before calendar writes.
    bindings={}
    members=directory(conn,tid,org,record["owner"],bindings)
    if any(person not in members or bindings[str(person)]!=record.get("bindings",{}).get(str(person))
           for person in (uid,record["owner"])):
        return set(),"",0
    active={role for role in members.get(uid,{}).get("roles",[]) if record["roles"].get(role)==uid}
    return active,tag,record["owner"]


def can_host(conn,ctx,row,review,catalog,step,delegate):
    if delegate:
        return step in roles(conn,ctx,row,review,catalog)[0]
    if not owns(ctx,row,catalog):
        return False
    data,_=stored(conn,ctx["tenant_id"],row["organization"],row["key"],review["turn"])
    return not data or (data["source"]==digest(row["content"]) and
        data["roles"].get(step)==ctx["user_id"] and data["owner"]==ctx["user_id"])


def overview(conn,core,ctx,request,row,review):
    """Do not return the full staff directory, guest addresses or booking details here."""
    if (core.protected_member_request(request) or getattr(request.state,"level1a_report_tenant_id",None) is not None
            or review.get("closed") or review.get("parked")):
        return {}
    tid,uid=ctx["tenant_id"],ctx["user_id"]
    try:
        verify(conn,core,ctx,request)
    except HTTPException:
        return {}
    if (getattr(conn,"backend","")!="postgres" and not conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='discovery_work'").fetchone()):
        return {}
    org=row["organization"]
    prior,tag=stored(conn,tid,org,row["key"],review["turn"])
    if prior and (prior["owner"]!=uid or prior["source"]!=digest(row["content"])):
        return {}
    values=prior["roles"] if prior else dict.fromkeys(KEYS,uid)
    bindings={}
    staff=directory(conn,tid,org,uid,bindings) if prior else {uid:{"user":uid,"name":"Me","roles":list(KEYS)}}
    if prior:
        staff={k:v for k,v in staff.items() if bindings[str(k)]==prior.get("bindings",{}).get(str(k))}
    people=[{"user":k,"name":v["name"],"roles":[role for role in v["roles"] if values.get(role)==k]}
            for k,v in staff.items() if k in values.values()]
    private={}
    for step in ("interview","panel"):
        if values[step]!=uid:
            continue
        scope=json.dumps(["episode-v1",tid,org,row["key"],review["turn"],step],separators=(",",":"))
        entry=conn.execute("SELECT state FROM discovery_work WHERE tenant_id=? AND scope=? AND author=?",
                           (tid,scope,uid)).fetchone()
        if entry and entry["state"].startswith("episode_"):
            private[step]=True
    return {"staffing":True,"meetings":private,
            "assignments":{"people":people,"roles":values,"checkpoint":tag,"owner":uid}}


def validate_topic(row,q,initial):
    require(row and (row["status"]=="public" or ("plan_owner" in row and row["status"]=="draft"))
            and row.get("organization")==q.organization)
    review=row.get("campaign") or initial(question=row["content"]["question"])
    require(row["revision"]==q.revision and q.turn==review["turn"] and review.get("sequence")=="editorial"
            and not review.get("closed") and not review.get("parked"),"Reload this topic first.",409)
    return review


def register(core,catalog,authorized,enabled,history,initial):
    from salcapa_discovery import EDITORIAL_STEPS,CampaignEdit,campaign_update,reserve_name
    from salcapa_flywheel_notes import LOCAL,saved

    @core.app.post(TEAM)
    def team(q:Assign,request:Request):
        enabled()
        ctx=authorized(request,True)
        tid,uid=ctx["tenant_id"],ctx["user_id"]
        conn=core.db()
        try:
            lock(conn,tid)
            require(not core.protected_member_request(request)
                    and getattr(request.state,"level1a_report_tenant_id",None) is None)
            verify(conn,core,ctx,request)
            rows=history(conn,tid,q.key)
            require(rows and owns(ctx,rows[0],catalog))
            row=rows[0]
            validate_topic(row,q,initial)
            bindings={}
            members=directory(conn,tid,q.organization,uid,bindings)
            require(uid in members)
            key=space(tid,q.organization,q.key,q.turn)
            previous,tag=stored(conn,tid,q.organization,q.key,q.turn)
            require(not previous or (previous["owner"]==uid and previous["source"]==digest(row["content"])),code=409)
            values=previous["roles"] if previous else dict.fromkeys(KEYS,uid)
            if q.action=="save":
                require(tag==q.checkpoint,code=409)
                next_values={k:getattr(q,k) for k in KEYS}
                require(all(k in members.get(i,{}).get("roles",()) for k,i in next_values.items()))
                for step in ("interview","panel"):
                    if next_values[step]==values[step]:
                        continue
                    episode=json.dumps(["episode-v1",tid,q.organization,q.key,q.turn,step],separators=(",",":"))
                    hold=conn.execute("SELECT state FROM discovery_work WHERE tenant_id=? AND scope=?",(tid,episode)).fetchone()
                    require(not hold,"An existing guest list or meeting needs a separate host handoff.",409)
                data={"roles":next_values,"owner":uid,"source":digest(row["content"]),
                      "bindings":{str(k):bindings[str(k)] for k in {uid,*next_values.values()}},
                      "revision":row["revision"],"prior":tag,"recorded":moment()}
                val=json.dumps(data,separators=(",",":"))
                fresh=digest([key,data])
                if previous:
                    cur=conn.execute("""UPDATE discovery_work SET content=?,fingerprint=?
                        WHERE tenant_id=? AND scope=? AND author=? AND fingerprint=?""",
                        (val,fresh,tid,key,uid,tag))
                else:
                    cur=conn.execute("""INSERT INTO discovery_work(tenant_id,scope,state,fingerprint,content,
                          route,author,reviewer,receipt,created) VALUES (?,?,'fly_assignment',?,?,'{}',?,NULL,'{}',?)
                          ON CONFLICT(tenant_id,scope) DO NOTHING""",(tid,key,fresh,val,uid,moment()))
                require(cur.rowcount==1,code=409)
                core.audit(conn,"FLY_STAFF_ASSIGN","flywheel_team",uid,digest([key,fresh]),
                           core.actor(request),tenant_override=tid)
                values,tag=next_values,fresh
                conn.commit()
            return JSONResponse({"roles":values,"people":list(members.values()),"checkpoint":tag,
                                 "owner":uid},headers=NO_STORE)
        finally:
            conn.close()

    @core.app.get(MINE)
    def mine(request:Request):
        enabled()
        ctx=restricted(core,request,False)
        tid,uid=ctx["tenant_id"],ctx["user_id"]
        conn=core.db()
        try:
            verify(conn,core,ctx,request)
            tasks=[]
            workspaces={org for org in PROFILES if allowed(tid,uid,org)}
            if not workspaces:
                return JSONResponse({"assignments":[]},headers=NO_STORE)
            # Select assignment metadata first. Never load unrelated topic or guest histories.
            keys=set()
            for task in conn.execute("""SELECT scope,content FROM discovery_work
                WHERE tenant_id=? AND state='fly_assignment'""",(tid,)).fetchall():
                kind,tenant,org,key,turn=json.loads(task["scope"])
                if kind!="fly-team-v1" or tenant!=tid or org not in workspaces:
                    continue
                if uid in json.loads(task["content"])["roles"].values():
                    keys.add((org,key))
            for org,key in sorted(keys):
                rows=history(conn,tid,key)
                if not rows or rows[0].get("organization")!=org:
                    continue
                row=rows[0]
                review=row.get("campaign") or initial(question=row["content"]["question"])
                current,tag,_=roles(conn,ctx,row,review,catalog)
                if not current:
                    continue
                steps={k:{f:title for f,title in field_labels(org,k,labels).items() if f not in LOCAL}
                       for k,(_,_,labels) in EDITORIAL_STEPS.items() if "lead" in current or k in current}
                tasks.append({"organization":org,"label":PROFILES[org].label,"style":PROFILES[org].interview,
                    "key":key,"title":row["content"]["title"],"summary":row["content"]["summary"],
                    "revision":row["revision"],"turn":review["turn"],"roles":sorted(current),"planning":"plan_owner" in row,
                    "fields":steps,"checkpoint":tag,
                    "notes":{k:v for k,v in review.get("team_notes",{}).items() if k in steps}})
            return JSONResponse({"assignments":tasks},headers=NO_STORE)
        finally:
            conn.close()

    @core.app.post(MINE+"/notes")
    def note(q:Notes,request:Request):
        enabled()
        ctx=restricted(core,request,True)
        tid,uid=ctx["tenant_id"],ctx["user_id"]
        conn=core.db()
        try:
            lock(conn,tid)
            verify(conn,core,ctx,request)
            rows=history(conn,tid,q.key)
            require(rows)
            row=rows[0]
            review=validate_topic(row,q,initial)
            current,tag,owner=roles(conn,ctx,row,review,catalog)
            require("lead" in current or q.step in current)
            require(q.checkpoint==tag,"Refresh this assignment first.",409)
            require(not set(q.fields)&LOCAL and not any(re.search(r"https?://|\d(?:[ ()+.-]*\d){8}",v,re.I)
                        for v in q.fields.values()),"Keep contact details and approvals out of working notes.",422)
            # Use the same validation as owner notes. Only non-identifying team notes
            # are shared with the assigned staff. Private owner notes stay private.
            scratch={**initial(),"step":q.step,"notes":review.get("team_notes",{})}
            edit=CampaignEdit(step=q.step,operation="save",fields=q.fields)
            updated=campaign_update(scratch,edit)
            require(updated["notes"]!=review.get("team_notes",{}),"Change a field first.",422)
            next_review={**review,"team_notes":updated["notes"]}
            prior,stamp=get_job(conn,tid,scoped(tid,q.organization,q.key,q.turn))
            if prior:
                # Editing can pause work for new review. It cannot spend, advance,
                # run the producer, change an approval or make anything public.
                require(prior["owner"]==owner)
                change=CampaignEdit(step=q.step,operation="annotate",fields=q.fields,checkpoint=stamp)
                saved(conn,tid,ctx,row,next_review,change,q.revision+1,core,request,assigned_owner=owner)
            revision=q.revision+1
            data={"content":row["content"],"status":row["status"],"campaign":next_review}
            workspace=""
            if "plan_owner" in row:
                workspace=q.organization
                data.update(organization=workspace,plan_owner=owner)
            name=reserve_name(conn,tid,q.key,row["content"],catalog,workspace)
            cur=conn.execute("""INSERT INTO discovery_library_revisions
                (tenant_id,topic_key,revision,name_key,data_json,author_id,recorded_at)
                VALUES (?,?,?,?,?,?,?) ON CONFLICT(tenant_id,topic_key,revision) DO NOTHING""",
                (tid,q.key,revision,name,json.dumps(data,ensure_ascii=False),uid,moment()))
            require(cur.rowcount==1,code=409)
            core.audit(conn,"FLY_TEAM_NOTE","flywheel_team",uid,digest([q.key,q.step,revision,tag]),
                       core.actor(request),tenant_override=tid)
            conn.commit()
            return JSONResponse({"revision":revision},headers=NO_STORE)
        finally:
            conn.close()
