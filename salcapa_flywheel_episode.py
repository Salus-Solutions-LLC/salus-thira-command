"""Private production calendar. Guest addresses never enter research or topic records."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import base64
import json
import os
import re
from typing import Literal
from uuid import uuid4

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from salcapa_flywheel import digest, NO_STORE, require
from salcapa_flywheel_calendar import Outlook, CalendarHold, ensure, iso, responses, teams_link
from salcapa_flywheel_run import lock, moment, get_job, scoped
from salcapa_flywheel_guests import validate
from salcapa_flywheel_organizations import Organization,BRAND as ORGS,PROFILES
from salus_staff_internal import internal_assignment

PATH="/api/admin/discovery/campaign/episode"
SIGN_IN=(
    "Use Join the meeting in this invitation five minutes early. Open Microsoft Teams or use "
    "a supported browser. Use the invited address if asked to sign in or verify it. "
    "If guest access is offered, enter your display name and wait for the host. "
    "Check your camera and microphone. If you cannot join, reply to the organizer. "
    "You do not need a SalCAPA account. Never send a password or a sign-in code. "
    "Please keep your meeting link private."
)
RIGHTS=("We plan to record audio and video. Accepting the invitation is only an RSVP. "
        "The host will check recording permission before starting. Publication requires separate clearance. "
        "Use public examples only and leave out names and confidential details.")
QUESTIONS={
    "interview":("What has changed for the people making this decision?",
                 "Which evidence would you trust, and where could it mislead?",
                 "What would you try first, and how would you test the result?"),
    "panel":("Where do your perspectives differ on the proposed response?",
             "What objection or missing evidence would change your advice?",
             "Which action would settle the disagreement and how should it be checked?")}


EXPERIENCE_QUESTIONS={
    "interview":("What led you to this work, and how has it changed you?",
                 "What experience would you like to share in your own words?",
                 "What do you wish people understood about a life of service?"),
    "panel":("Which experiences shaped each of you differently?",
             "Where do your memories and perspectives differ?",
             "What would you like the next generation to understand?"),
}
EXPERIENCE_RIGHTS=("You choose the name you want listeners to hear. You may skip any question or pause. "
    "Leave out identifying details of others, protected operations, sensitive locations and current procedures. "
    "Before we record, we will confirm your permission. Accepting a meeting does not authorize recording or publication.")


class Choice(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    name:str=Field(min_length=1,max_length=110)
    email:str=Field(default="",max_length=254)
    ref:str=Field(default="",pattern=r"^(?:[0-9a-f]{64})?$")


class Episode(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    organization: Organization
    key: str=Field(min_length=1,max_length=128)
    turn: int=Field(gt=0)
    revision: int=Field(ge=0)
    step: Literal["interview","panel"]
    action: Literal["read","suggest","select","release","preview","hold","book","invite","check","move","cancel"]
    guests:list[Choice]=Field(default_factory=list,max_length=10)
    windows:int=Field(default=1,ge=1,le=4)
    checkpoint: str=Field(default="",pattern=r"^(?:[0-9a-f]{64})?$")
    proof: str=Field(default="",pattern=r"^(?:[0-9a-f]{64})?$")
    people: list[str]=Field(default_factory=list,max_length=10)
    points: list[str]=Field(default_factory=list,max_length=6)
    start: str=Field(default="",max_length=20)
    minutes: int=Field(default=0,ge=0,le=90)
    confirm: bool=False


def address(x):
    return (type(x) is str and 3<len(x)<=254 and ".." not in x and
            re.fullmatch(r"[a-z0-9][a-z0-9._+%-]{0,63}@(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,48}",x))


def slot(q):
    try:
        start=datetime.strptime(q.start,"%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        now=datetime.now(timezone.utc)
        require(iso(start)==q.start and not start.second and now<start<=now+timedelta(days=366)
                and q.minutes in {20,30,45,60,75,90}, "Choose a future time and session length.",422)
    except ValueError:
        raise HTTPException(422,"Check the session time.",headers=NO_STORE) from None
    return dict(start=q.start,end=iso(start+timedelta(minutes=q.minutes)),minutes=q.minutes)


def safe_copy(value,maximum):
    require(type(value) is str and 1<=len(value.strip())<=maximum
            and not re.search(r"@|[<>]|(?:https?:|www\.)|[\x00-\x1f\u202a-\u202e\u2066-\u2069]"
                              r"|\b(?:passcode|password|secret key)\b|\d(?:[. ()-]*\d){8}",value,re.I),
            "Use short public talking points without contacts, account information or links.",422)
    return value.strip()


def script(q,content,guide=None):
    name=ORGS[q.organization]
    personal=PROFILES[q.organization].interview=="experience"
    kind=("Guest interview" if q.step=="interview" else "Guest panel") if personal else (
        "Expert interview" if q.step=="interview" else "Expert panel")
    clean=lambda key,n:safe_copy(" ".join(content[key].split()),n)
    subject=f"{name} | {kind} | {clean('title',220)}"
    summary=clean("summary",2500)
    points=[clean("question",500),*(EXPERIENCE_QUESTIONS if personal else QUESTIONS)[q.step]]
    if guide:
        # Only the generated guide's public questions may be proposed for review.
        # Neither the staff analysis nor a private field is copied to an invite.
        field="challenge" if q.step=="panel" else "questions"
        value=guide.get("fields",{}).get(field,"")
        if value:
            try:
                text=safe_copy(" ".join(re.sub(r"\[\d{1,4}\]","",value).split()),420)
                if text not in points and text.endswith("?"):
                    points.insert(1,text)
            except HTTPException:
                pass
    return dict(subject=subject,summary=summary,points=points,sign_in=SIGN_IN,rights=EXPERIENCE_RIGHTS if personal else RIGHTS)


def prepare(q,content,owner):
    copy=script(q,content)
    people=[p.lower().strip() for p in q.people]
    require((len(people)==1 if q.step=="interview" else 2<=len(people)<=10)
            and all(address(p) and p!=owner for p in people) and len(set(people))==len(people),
            "Check the expert addresses. Omit the host and duplicates.",422)
    points=[safe_copy(p,500) for p in q.points] or copy["points"]
    require(2<=len(points)<=6 and len(set(points))==len(points),"Use two to six different talking points.",422)
    brief="\n\n".join((copy["summary"],"What we will discuss\n"+"\n".join(
        f"{i}. {p}" for i,p in enumerate(points,1)),SIGN_IN,copy["rights"]))
    return dict(subject=copy["subject"],brief=brief,people=people,**slot(q))


def protected(alias):
    """Only the approved vault, with no direct-value or secret-name override."""
    if (os.getenv("SALUS_SECRET_BACKEND","").lower() not in {"azure","azure_keyvault","keyvault"}
            or alias in os.environ or os.getenv(alias+"_KEYVAULT_NAME")):
        return ""
    try:
        from secret_provider import secret
        return secret(alias).strip()
    except Exception:
        return ""


import salcapa_calendar_session as delegated

def settings(ctx,org):
    # The credential is separately provisioned. Never reuse the send-only
    # subscription worker, an administrator's session or a browser-supplied token.
    suffix=f"{ctx['tenant_id']}_{ctx['user_id']}_{org.upper()}"
    host=os.getenv("SALUS_FLY_ORGANIZER_"+suffix,"").lower()
    if not address(host):
        return None
    try:
        key=base64.b64decode(protected("SALUS_FLY_INVITATION_KEY_"+suffix),validate=True)
    except ValueError:
        return None
    if len(key)!=32:
        return None
    if "SALUS_FLY_CALENDAR_PIN_"+delegated.binding(ctx) in os.environ:
        reader=lambda:delegated.credential(ctx,ctx.get("_calendar_session",""))
    else:
        reader=lambda:protected("SALUS_FLY_CALENDAR_CREDENTIAL_"+suffix)
    return host,AESGCM(key),Outlook(host,reader) if reader() else None


class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]

    def handle_data(self,data):
        self.parts.append(data)


def verify_body(event,plan):
    # Recheck the saved invitation before revealing the link or inviting guests.
    body=event["body"]
    text=body["content"]
    if body["contentType"].lower()=="html":
        parser=Visible()
        parser.feed(text)
        text=" ".join(parser.parts)
    ensure(" ".join(plan["brief"].split()) in " ".join(text.split()))


def seal(crypto,scope,value):
    nonce=os.urandom(12)
    raw=json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
    return base64.b64encode(nonce+crypto.encrypt(nonce,raw,scope.encode())).decode()


def unseal(crypto,scope,value):
    try:
        blob=base64.b64decode(value,validate=True)
        return json.loads(crypto.decrypt(blob[:12],blob[12:],scope.encode()))
    except (TypeError,ValueError,InvalidTag):
        raise HTTPException(409,"The private invitation cannot be verified.",headers=NO_STORE) from None


def recording_page(step,personal=False):
    from hashlib import sha256
    from pathlib import Path

    def integrity(raw):
        return base64.b64encode(sha256(raw.encode()).digest()).decode()
    folder=Path(__file__).resolve().parent/"static"
    script=(folder/"flywheel-recorder.js").read_text(encoding="utf-8")
    css=(folder/"flywheel-recorder.css").read_text(encoding="utf-8")
    require(step in QUESTIONS and "</script" not in script.lower() and "</style" not in css.lower())
    # Only built-in templates and script-safe constants belong in this download.
    kind="panel" if step=="panel" else "interview"
    guide=(EXPERIENCE_QUESTIONS if personal else QUESTIONS)[kind]
    config={"title":"Podcast recording room","step":kind,"personal":bool(personal),"guide":"\n\n".join(guide)}
    values=json.dumps(config,ensure_ascii=True).translate({60:r"\u003c",62:r"\u003e",38:r"\u0026"})
    script+="\nSalusPodcast.open({..."+values+",mount:document.getElementById('room')});"
    css+="\nbody{background:#f2f6f9;margin:0}section.salPodcast{margin:12px auto;max-height:none}"
    policy=("default-src 'none'; base-uri 'none'; form-action 'none'; media-src blob:; connect-src 'none'; "
            f"script-src 'sha256-{integrity(script)}'; style-src 'sha256-{integrity(css)}'")
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
            '<title>Salus Solutions | Podcast recording room</title>'
            f'<style>{css}</style></head><body><main id="room"></main><script>{script}</script></body></html>')


def register(core,catalog,authorized,enabled,history,initial):
    from salcapa_flywheel_team import MINE,can_host,restricted,verify
    @core.app.get(MINE+"/episode/room")
    def assigned_recorder(request:Request,key:str,step:Literal["interview","panel"],turn:int,revision:int):
        return room(request,key,step,turn,revision,True)

    @core.app.get(PATH+"/room")
    def recorder(request:Request,key:str,step:Literal["interview","panel"],turn:int,revision:int):
        return room(request,key,step,turn,revision,False)

    def room(request,key,step,turn,revision,delegate):
        from fastapi.responses import Response
        ctx=restricted(core,request,False) if delegate else authorized(request)
        enabled()
        conn=core.db()
        try:
            require(not core.protected_member_request(request)
                    and getattr(request.state,"level1a_report_tenant_id",None) is None)
            if delegate:
                verify(conn,core,ctx,request)
            else:
                internal_assignment(conn,ctx,request,vars(core))
            rows=history(conn,ctx["tenant_id"],key)
            require(rows and rows[0]["revision"]==revision)
            review=rows[0].get("campaign") or initial()
            require("plan_owner" not in rows[0] and can_host(conn,ctx,rows[0],review,catalog,step,delegate))
            require(review["turn"]==turn and review.get("sequence")=="editorial"
                    and not review.get("parked") and not review.get("closed"))
            # The dashboard continues to deny camera and microphone access.
            # This separate, opt-in download contains no meeting or guest data.
            # A request selects one of four fixed rooms. No request value is
            # interpolated into the HTML, script or attachment headers.
            story=PROFILES[rows[0]["organization"]].interview=="experience"
            if step=="panel":
                content=recording_page("panel",True) if story else recording_page("panel")
                filename='attachment; filename="Salus-panel-recording-room.html"'
            else:
                content=recording_page("interview",True) if story else recording_page("interview")
                filename='attachment; filename="Salus-interview-recording-room.html"'
            return Response(content,media_type="text/html",
                            headers={**NO_STORE,"X-Content-Type-Options":"nosniff","Content-Disposition":filename})
        except PermissionError:
            raise HTTPException(403,"Check host access.",headers=NO_STORE) from None
        finally:
            conn.close()

    @core.app.post(MINE+"/episode")
    def assigned_episode(q:Episode,request:Request):
        return handle(q,request,True)

    @core.app.post(PATH)
    def episode(q:Episode,request:Request):
        return handle(q,request,False)

    def handle(q,request,delegate):
        enabled()
        ctx=restricted(core,request,True) if delegate else authorized(request,True)
        if delegated.enabled(ctx):
            from hashlib import sha256
            ctx=dict(ctx,_calendar_session=sha256(request.cookies.get("salus_session","").encode()).hexdigest())
        tid,uid=ctx["tenant_id"],ctx["user_id"]
        scope=json.dumps(["episode-v1",tid,q.organization,q.key,q.turn,q.step],separators=(",",":"))
        conn=core.db()
        now=moment()

        review=None
        private=False

        def access():
            nonlocal review,private
            enabled()
            require(not core.protected_member_request(request)
                    and getattr(request.state,"level1a_report_tenant_id",None) is None)
            if delegate:
                verify(conn,core,ctx,request)
            else:
                internal_assignment(conn,ctx,request,vars(core))
            rows=history(conn,tid,q.key)
            require(rows and rows[0].get("organization")==q.organization)
            row=rows[0]
            private="plan_owner" in row
            review=row.get("campaign") or initial()
            require(can_host(conn,ctx,row,review,catalog,q.step,delegate))
            require(row["revision"]==q.revision and review.get("sequence")=="editorial"
                    and review.get("turn")==q.turn and not review.get("parked") and not review.get("closed"),
                    "Reload this topic before coordinating an interview.",409)
            return row["content"]

        def read():
            row=conn.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?",(tid,scope)).fetchone()
            if not row:
                return None,""
            require(row["author"]==uid and not row["reviewer"])
            state=unseal(crypto,scope,row["content"])
            require(state["owner"]==host and state["source"]==digest(content)
                    and row["state"]=="episode_"+state["status"]
                    and digest([scope,row["content"]])==row["fingerprint"],code=409)
            return state,row["fingerprint"]

        def save(state,version):
            payload=seal(crypto,scope,state)
            tag=digest([scope,payload])
            status="episode_"+state["status"]
            if version:
                result=conn.execute("""UPDATE discovery_work SET content=?,state=?,fingerprint=?
                    WHERE tenant_id=? AND scope=? AND fingerprint=? AND author=?""",
                    (payload,status,tag,tid,scope,version,uid))
            else:
                result=conn.execute("""INSERT INTO discovery_work
                    (tenant_id,scope,state,fingerprint,content,route,author,reviewer,receipt,created)
                    VALUES (?,?,?,?,?,'{}',?,NULL,'{}',?) ON CONFLICT(tenant_id,scope) DO NOTHING""",
                    (tid,scope,status,tag,payload,uid,now))
            require(result.rowcount==1,code=409)
            core.audit(conn,status.upper(),"flywheel_episode",uid,digest([scope,tag]),
                       core.actor(request),tenant_override=tid)
            conn.commit()
            return tag

        def after_meeting(state):
            # Require a calendar readback after the scheduled end. Passing the
            # start time alone is not proof of a meeting or recording.
            return bool(state and state["status"] in {"held","invited"} and state.get("last")
                    and state["plan"]["end"]<=state["last"][:19]+"Z"
                    and state["last"][:19]<=now[:19] and not state.get("pending"))

        def archive(state,tag):
            # Only the original verified interviewer can close their own guest
            # list. Never copy a guest, address or RSVP to the next interviewer.
            require(q.confirm and state and (state["status"] in {"selected","cancelled"} or after_meeting(state)) and
                    not (q.guests or q.start or q.minutes or q.points or q.people or q.proof),
                    "Resolve any live calendar event before releasing this assignment.",409)
            record=json.dumps(["episode-archive-v1",digest([scope,tag])],separators=(",",":"))
            sealed=seal(crypto,record,{"original":scope,"tag":tag,"prior":state,"closed":moment()})
            fresh=digest([record,sealed])
            updated=conn.execute("""UPDATE discovery_work SET scope=?,content=?,state='episode_archived',fingerprint=?
                         WHERE tenant_id=? AND scope=? AND fingerprint=? AND author=?""",
                         (record,sealed,fresh,tid,scope,tag,uid))
            require(updated.rowcount==1,code=409)
            core.audit(conn,"EPISODE_RELEASED","flywheel_episode",uid,digest([scope,tag,fresh]),
                       core.actor(request),tenant_override=tid)
            conn.commit()
            return answer("released",checkpoint="")

        def idle_organizer():
            # Serialize pending writes across this user's channels. Never disclose
            # the other channel, time, guest, notes or invitation to this workspace.
            other=conn.execute("""SELECT 1 FROM discovery_work WHERE tenant_id=? AND author=? AND scope<>?
                    AND state IN ('episode_pending','episode_unconfirmed','episode_cancelling') LIMIT 1""",
                    (tid,uid,scope)).fetchone()
            require(not other,"Resolve the organizer’s outstanding calendar change first.",409)

        def availability(plan,include_host=True):
            try:
                calendar.ready()
                values=calendar.shared_openings(plan["people"],plan["start"],plan["minutes"],include_host=include_host)
                return values[0]["status"] if len(values)==1 else "unavailable"
            except (CalendarHold,ValueError,KeyError,TypeError,AttributeError,OSError):
                return "unavailable"

        def guide_for_step():
            if private:
                return None
            job,_=get_job(conn,tid,scoped(tid,q.organization,q.key,q.turn))
            guide=None
            if (job and job["owner"]==uid and job["revision"]==q.revision
                    and job["source"]==digest(content) and not job.get("changes")):
                guide=job["materials"].get(q.step)
            return guide

        def briefing():
            if private:
                return {"subject":"","summary":"","points":[],"sign_in":"","rights":""}
            return script(q,content,guide_for_step())

        def answer(status,**fields):
            if q.action=="read" and not private and delegated.enabled(ctx) and crypto and not calendar:
                fields["connect_calendar"]=True
            return JSONResponse({"status":status,**fields},headers=NO_STORE)

        def report(state,tag):
            if not state or state["status"]=="selected":
                flags={"can_save":crypto is not None,"calendar":calendar is not None,"planning":private}
                if state:
                    flags.update(selected=state["selected"],availability=state["availability"],
                                 review_again=state["prepared"]!=q.revision,
                                 preferred=state.get("preferred",{}))
                return answer("selected" if state else ("idle" if calendar else "setup"),
                              checkpoint=tag,**flags,**briefing())
            result={"checkpoint":tag,"plan":state["plan"],"review_again":state.get("prepared")!=q.revision,
                    "replies":state.get("replies",{}),"selected":state.get("selected",[]),
                    "last":state.get("last"),"pending":state.get("pending",{}).get("operation",""),
                    "proposal":bool(state.get("proposal")),"may_release":after_meeting(state)}
            if state.get("status") in {"held","invited"} and teams_link(state.get("join")):
                result["join"]=state["join"]
            replies=result["replies"]
            result["confirmed"]=bool(state["status"]=="invited" and replies and
                set(replies)==set(state["plan"]["people"]) and set(replies.values())=={"Accepted"})
            return answer(state["status"],**result)

        def other_guests():
            if q.step!="panel" or not crypto:
                return []
            key=json.dumps(["episode-v1",tid,q.organization,q.key,q.turn,"interview"],separators=(",",":"))
            row=conn.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=? AND author=?",
                             (tid,key,uid)).fetchone()
            if not row or row["state"]=="episode_cancelled":
                return []
            require(row["fingerprint"]==digest([key,row["content"]]),code=409)
            old=unseal(crypto,key,row["content"])
            return [p["name"] for p in old.get("selected",[])]

        def search():
            from salcapa_flywheel_guest_sources import prefetch,research,topic,public_overlap
            # Only the public, catalog-bound topic goes into the optional article lookup.
            # No database write lock is held while fetching the fixed public directory.
            description=topic(content,({**review,"notes":{}} if delegate else review),q.step,guide_for_step())
            conn.rollback()
            allowed=not private and os.getenv(f"SALUS_FLY_ARTICLES_{tid}_{uid}_{q.organization.upper()}")=="1"
            public=prefetch(description,allowed)
            lock(conn,tid)
            require(access()==content and (not crypto or read()[1]==tag),code=409)
            prior=other_guests()
            results=research(conn,tid,uid,q.organization,description,q.step,public,address,prior,host,delegate=delegate)
            return {**results,"related":public_overlap(catalog,q.key,description),"earlier":prior}

        def openings(selected):
            if not all(p["email"] for p in selected):
                return {"status":"address"}
            if not calendar:
                return {"status":"setup"}
            if not q.start:
                return {"status":"time"}
            try:
                calendar.ready()
                slots=calendar.shared_openings([p["email"] for p in selected],q.start,q.minutes,q.windows)
                return {"status":"checked","slots":slots,"as_of":moment()}
            except (CalendarHold,ValueError,KeyError,TypeError,AttributeError,OSError):
                return {"status":"unavailable"}

        def recheck(previous):
            lock(conn,tid)
            require(access()==content and read()[1]==previous,code=409)

        try:
            lock(conn,tid)
            content=access()
            require(not private or q.action in {"read","suggest","select","release"},
                    "Only approved public topics can contact guests.",409)
            if private:
                require(not q.people and not q.points and not q.start and not q.minutes,code=422)
            creds=settings(ctx,q.organization)
            host,crypto,calendar=creds or ("",None,None)
            if private:
                calendar=None
            state,tag=read() if crypto else (None,"")
            if q.action=="read":
                return report(state,tag)
            require(q.checkpoint==tag,"Reload the latest invitation first.",409)
            if q.action=="release":
                return archive(state,tag)
            if q.action in {"suggest","select"}:
                require(not state or state["status"]=="selected",code=409)
                if q.action=="suggest":
                    require(not q.guests and not q.people and not q.confirm,code=422)
                    return answer("suggestions",checkpoint=tag,**search())
                require(q.confirm and crypto is not None and not q.people and not q.proof,code=409)
                if q.start:
                    slot(q)
                choices=search()["candidates"] if any(p.ref for p in q.guests) else []
                selected=validate(q.guests,choices,host,q.step=="panel",address)
                # Persist the exact approved names before asking the provider for any free/busy data.
                state={"status":"selected","owner":host,"source":digest(content),"prepared":q.revision,
                       "selected":selected,"availability":{"status":"pending"},"approved":now,
                       "preferred":{"start":q.start,"minutes":q.minutes,"windows":q.windows}}
                tag=save(state,tag)
                state["availability"]=openings(selected)
                recheck(tag)
                return report(state,save(state,tag))
            require(crypto is not None and calendar is not None,"The organizer calendar is unavailable.",409)
            require(not q.guests,code=422)
            if q.action in {"preview","hold","book"}:
                require(not state or state["status"]=="selected",code=409)
                plan=prepare(q,content,host)
                require(state and state.get("selected") and state["prepared"]==q.revision and
                        [p["email"] for p in state["selected"]]==plan["people"],
                        "Approve the guest list for this version first.",409)
                selected=state["selected"]
                available=state.get("availability",{})
                options=available.get("slots",[])
                preferred=next((item for item in options if item["status"]=="free"),None)
                requested=next((item for item in options if item["start"]==plan["start"]
                                and item["minutes"]==plan["minutes"]),None)
                can_book=bool(preferred and requested==preferred and selected)
                require(requested and requested["status"] in {"unknown","free"},
                        "Check this time against the approved guest list first.",409)
                proof=digest([scope,q.revision,host,tag,plan,can_book])
                if q.action=="preview":
                    return answer("preview",checkpoint=tag,proof=proof,plan=plan,organizer=host,
                                  selected=selected,can_book=can_book)
                require(q.confirm and proof==q.proof and (q.action!="book" or can_book),code=409)
                idle_organizer()
                conn.rollback()
                status=availability(plan)
                proposing=(q.action=="hold" and requested["status"]=="unknown" and status=="unknown")
                if proposing:
                    # A private hold for a proposed time still needs the host to be free.
                    require(availability({**plan,"people":[]})=="free","Check the organizer’s availability first.",409)
                require(status=="free" or proposing,"Availability changed. Check the guest list again.",409)
                recheck(tag)
                state={"status":"new","owner":host,"source":digest(content),"prepared":q.revision,
                       "unique":str(uuid4()),"plan":plan,"selected":selected,"approval":proof,
                       "automatic":q.action=="book","proposal":proposing}
            else:
                require(state and state["status"]!="selected" and not q.points and not q.people and not q.proof,code=409)
                if q.action!="check":
                    require(q.confirm and state["status"] in ("held","invited") and state["plan"]["end"]>now[:19]+"Z",code=409)
                if q.action=="invite":
                    require(state["status"]=="held" and state["plan"]["start"]>now[:19]+"Z" and
                            [v["email"] for v in state.get("selected",[])]==state["plan"]["people"],code=409)
                    conn.rollback()
                    status=availability(state["plan"],False)
                    require(status=="free" or (state.get("proposal") and status=="unknown"),
                            "Recheck availability before inviting the guests.",409)
                    recheck(tag)
                if q.action=="move":
                    require(q.start!=state["plan"]["start"],code=422)
                    future=slot(q)
                    conn.rollback()
                    require(availability({**state["plan"],**future})=="free",
                            "Choose a new time when everyone is available.",409)
                    recheck(tag)
                if q.action=="check":
                    require(state.get("event") and state["status"]!="cancelled",code=409)
            if q.action!="check":
                if q.action in {"hold","book","move","invite"}:
                    idle_organizer()
                state["prior"]=state["status"]
                state["pending"]={"operation":"hold" if q.action=="book" else q.action}
                if q.action=="move":
                    state["pending"]["when"]=slot(q)
                state["status"]="pending"
                tag=save(state,tag)
            else:
                conn.rollback()

            def current():
                # Repeat the policy and version check before every external write.
                try:
                    active=settings(ctx,q.organization)
                    ensure(access()==content and active and active[0]==host and active[2])
                    ensure(read()[1]==tag)
                finally:
                    conn.rollback()

            try:
                calendar.ready()
                if q.action in {"hold","book"}:
                    current()
                    # A competing request can finish in the gap between the first
                    # availability read and the durable reservation above.
                    fresh=availability(state["plan"])
                    if fresh!="free" and not (state.get("proposal") and fresh=="unknown" and
                            availability({**state["plan"],"people":[]})=="free"):
                        recheck(tag)
                        stopped={"status":"selected","owner":host,"source":digest(content),
                                 "selected":state["selected"],"prepared":q.revision,"approved":now,
                                 "availability":{"status":"unavailable"}}
                        return report(stopped,save(stopped,tag))
                    current()
                    state["event"]=calendar.hold(state["plan"],state["unique"])
                    lock(conn,tid)
                    tag=save(state,tag)
                if q.action=="check" and (state["status"]=="cancelling" or
                            state.get("pending",{}).get("operation")=="cancel"):
                    resolved=calendar.cancelled(state["event"],state["unique"])
                    state.update(status="cancelled" if resolved else "cancelling",last=moment(),replies={})
                    state.pop("join",None)
                    state.pop("pending",None)
                    conn.rollback()
                    lock(conn,tid)
                    require(access()==content,code=409)
                    return report(state,save(state,tag))
                value=calendar.fetch(state["event"],state["unique"])
                verify_body(value,state["plan"])
                body_hash=digest(value["body"])
                if "body" in state:
                    ensure(body_hash==state["body"] and state["join"]==value["onlineMeeting"]["joinUrl"])
                plan=state["plan"]
                if q.action=="book":
                    # Save and verify the host-only meeting first. A lost response permits
                    # reconciliation, never a second hold or a second invitation.
                    link=calendar.confirm(value,plan,False)
                    state.update(join=link,body=body_hash,replies={},prior="held",status="held",last=moment())
                    state.pop("pending",None)
                    conn.rollback()
                    recheck(tag)
                    tag=save(state,tag)
                    free=calendar.shared_openings(plan["people"],plan["start"],plan["minutes"],include_host=False)
                    if free[0]["status"]!="free":
                        return report(state,tag)
                    recheck(tag)
                    state.update(status="pending",pending={"operation":"invite"})
                    tag=save(state,tag)
                if q.action in {"invite","move","cancel","book"}:
                    calendar.confirm(value,plan,state["prior"]=="invited")
                    current()
                    if q.action in {"invite","book"}:
                        calendar.invite(value,plan)
                    elif q.action=="move":
                        future=state["pending"]["when"]
                        if state.get("selected"):
                            ensure(calendar.shared_openings(plan["people"],future["start"],future["minutes"])[0]["status"]=="free")
                        calendar.move(value,future)
                    else:
                        calendar.cancel(value)
                    if q.action!="cancel":
                        value=calendar.fetch(state["event"],state["unique"])
                        ensure(digest(value["body"])==body_hash and
                               state["join"]==value["onlineMeeting"]["joinUrl"])
                op=state.get("pending",{}).get("operation")
                if op=="cancel":
                    # Microsoft accepted cancellation. Do not infer receipt by invitees.
                    state.update(status="cancelling",replies={})
                    state.pop("join",None)
                else:
                    guests=op=="invite" or (state["prior"] if op else state["status"])=="invited"
                    if op=="move":
                        plan={**plan,**state["pending"]["when"]}
                    link=calendar.confirm(value,plan,guests)
                    state.update(status="invited" if guests else "held",join=link,body=body_hash,
                                 replies=responses(value),plan=plan)
                state.update(last=moment())
                state.pop("pending",None)
            except (CalendarHold,KeyError,ValueError,TypeError,AttributeError,OSError):
                # No blind retry. A lost response after a send only allows readback.
                if not state.get("pending"):
                    state["prior"]=state["status"]
                    state["pending"]={"operation":"cancel" if state["status"]=="cancelling" else "check"}
                state["status"]="unconfirmed"
            conn.rollback()
            lock(conn,tid)
            require(access()==content,code=409)
            return report(state,save(state,tag))
        except PermissionError:
            raise HTTPException(403,"Check host access.",headers=NO_STORE) from None
        finally:
            conn.close()
