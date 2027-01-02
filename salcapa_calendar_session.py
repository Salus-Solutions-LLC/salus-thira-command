"""Short-lived delegated Graph access. Never persist or forward bearer credentials."""
from threading import RLock
from time import monotonic
from hashlib import sha256
import os
import re
from fastapi import HTTPException

_guard=RLock()
_cache={}
SCOPE="https://graph.microsoft.com/Calendars.ReadWrite"


def binding(ctx):
    return str(ctx["tenant_id"])+"_"+str(ctx["user_id"])


def enabled(ctx):
    return bool(re.fullmatch("[a-f0-9]{64}",os.getenv("SALUS_FLY_CALENDAR_PIN_"+binding(ctx),"")))


def _read(key, value=None, ttl=0, consume=False):
    with _guard:
        now=monotonic()
        for k in list(_cache):
            if _cache[k][0]<=now:
                del _cache[k]
        if value is not None:
            if len(_cache)>=256:
                raise HTTPException(503,"Reconnect later.")
            _cache[key]=(now+ttl,value)
        item=_cache.pop(key,None) if consume else _cache.get(key)
        return item[1] if item else None


def begin(ctx,session,state):
    if not session or not enabled(ctx) or ctx.get("auth_mode")!="oidc":
        raise HTTPException(403,"Organizer unavailable.")
    with _guard:
        discard(session)
        _read(("pending",state),(binding(ctx),session,os.getenv("SALUS_FLY_CALENDAR_PIN_"+binding(ctx),"")),300)
        _read(("attempt",session),state,300)


def complete(state,claims,tokens):
    pending=_read(("pending",state),consume=True)
    if not pending:
        raise HTTPException(403,"Restart calendar connection.")
    actor,session,started_pin=pending
    pin=os.getenv("SALUS_FLY_CALENDAR_PIN_"+actor,"")
    oid=claims.get("oid","")
    scopes={s.removeprefix("https://graph.microsoft.com/") for s in tokens.get("scope","").split()}
    duration=tokens.get("expires_in")
    if (pin!=started_pin or not isinstance(oid,str) or not oid or sha256(oid.encode()).hexdigest()!=pin or
        "Calendars.ReadWrite" not in scopes or
        scopes-{"Calendars.ReadWrite","User.Read","openid","profile","email"} or
        type(duration)!=int or duration<=120 or not tokens.get("access_token") or
        tokens.get("token_type","").lower()!="bearer"):
        raise HTTPException(403,"Use your own authorized work calendar.")
    verify_calendar(actor,tokens["access_token"])
    with _guard:
        if _read(("attempt",session))!=state or os.getenv("SALUS_FLY_CALENDAR_PIN_"+actor,"")!=pin:
            raise HTTPException(403,"Restart calendar connection.")
        _read(("attempt",session),consume=True)
        _read(("calendar",session),(actor,pin,tokens["access_token"]),min(3600,duration-90))


def credential(ctx,session):
    if not session or ctx.get("auth_mode")!="oidc":
        return ""
    with _guard:
        value=_read(("calendar",session))
        if not value or value[0]!=binding(ctx):
            return ""
        if value[1]!=os.getenv("SALUS_FLY_CALENDAR_PIN_"+binding(ctx),""):
            discard(session)
            return ""
        return value[2]


def discard(session):
    with _guard:
        state=_read(("attempt",session),consume=True)
        if state:
            _read(("pending",state),consume=True)
        _read(("calendar",session),consume=True)

def verify_calendar(actor,token):
    from salcapa_flywheel_calendar import Outlook,CalendarHold
    hosts={os.getenv("SALUS_FLY_ORGANIZER_"+actor+"_"+org,"").lower()
           for org in ("SALUS","HFTP","INFRAGARD")}
    if len(hosts)!=1 or not next(iter(hosts)).endswith("@salus.solutions"):
        raise HTTPException(403,"Organizer configuration incomplete.")
    try:
        Outlook(hosts.pop(),lambda:token).ready()
    except (CalendarHold,KeyError,AttributeError,TypeError):
        raise HTTPException(403,"Calendar ownership or Teams availability could not be verified.") from None
