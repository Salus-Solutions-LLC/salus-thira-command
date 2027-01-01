"""A Teams meeting belongs to one organizer. No mail, chat or directory endpoints."""
from datetime import datetime, timedelta, timezone
import re
from urllib.parse import quote, urlsplit

import httpx


class CalendarHold(Exception):
    """Only fixed, non-sensitive status codes leave this integration."""


def ensure(ok, code="verify"):
    if not ok:
        raise CalendarHold(code)


def teams_link(value):
    try:
        u = urlsplit(value)
        return bool(type(value) is str and len(value)<=3500 and value.isascii()
                    and u.scheme=="https" and u.netloc in {"teams.microsoft.com","teams.cloud.microsoft"}
                    and not u.fragment and not re.search(r"[\x00-\x20\\<>'\"]", value)
                    and re.fullmatch(r"/(?:l/meetup-join/[a-zA-Z0-9_%+./=-]+|meet/[0-9]+)",u.path))
    except (ValueError,TypeError,AttributeError):
        return False


def stamp(value):
    return {"dateTime":value.removesuffix("Z"),"timeZone":"UTC"}


def iso(when):
    return when.astimezone(timezone.utc).replace(tzinfo=None,microsecond=0).isoformat()+"Z"


def local_utc(moment):
    ensure(moment.get("timeZone") in ("UTC","Etc/UTC"))
    dt=datetime.fromisoformat(moment["dateTime"])
    ensure(not dt.tzinfo or dt.utcoffset()==timedelta(0))
    return iso(dt.replace(tzinfo=timezone.utc))


def mail(person):
    return person.get("emailAddress",{}).get("address","").lower()


def attendees(addresses):
    return [{"type":"required","emailAddress":{"address":address}} for address in addresses]


def responses(event):
    report={}
    for guest in event["attendees"]:
        result=guest.get("status",{}).get("response")
        report[mail(guest)]={"accepted":"Accepted","declined":"Declined",
                             "tentativelyAccepted":"Tentative"}.get(result,"Awaiting reply")
    return report


def when(plan):
    return {"start":stamp(plan["start"]), "end":stamp(plan["end"])}


class Outlook:
    """Uses an existing protected, delegated calendar credential for this host only.

    No token in a user request, database row, query string or operation log.
    The resource owner is checked independently on every call. No redirects.
    """
    def __init__(self, owner, credential, transport=None):
        self.owner=owner.lower()
        self.credential=credential
        self.transport=transport

    def request(self, method, path, *, data=None, etag=None, params=None, allow_missing=False):
        token=self.credential()
        ensure(token and re.fullmatch(r"[A-Za-z0-9._~+/=-]{28,16000}",token),"setup")
        headers={"Authorization":"Bearer "+token, "Accept":"application/json",
                 "Prefer":'IdType="ImmutableId", outlook.timezone="UTC"'}
        if etag:
            ensure(re.fullmatch(r'(?:W/)?"[A-Za-z0-9_+.=/:-]{1,320}"',etag))
            headers["If-Match"]=etag
        try:
            with httpx.Client(transport=self.transport,timeout=18,trust_env=False,
                              follow_redirects=False) as client:
                r=client.request(method,"https://graph.microsoft.com/v1.0/me/"+path,
                                 params=params,headers=headers,json=data)
            if method=="GET" and allow_missing and r.status_code==404:
                return None
            if method=="GET" and r.status_code in {401,403}:
                raise CalendarHold("setup")
            if method=="POST" and path=="calendar/getSchedule":
                ensure(r.status_code==200)
            else:
                ensure(r.status_code in ({"GET":{200},"POST":{201,202},"PATCH":{200}}[method]))
            ensure(len(r.content)<=300000)
            return r.json() if r.content else {}
        except (httpx.HTTPError,ValueError,TypeError):
            raise CalendarHold("verify") from None

    def ready(self):
        calendar=self.request("GET","calendar",params={"$select":"owner,canEdit,allowedOnlineMeetingProviders"})
        ensure(calendar["owner"]["address"].lower()==self.owner and calendar["canEdit"] is True
               and "teamsForBusiness" in calendar["allowedOnlineMeetingProviders"],"setup")

    @staticmethod
    def path(event_id):
        ensure(isinstance(event_id,str) and re.fullmatch("[A-Za-z0-9_+=/-]{5,1300}",event_id))
        return "events/"+quote(event_id,safe="")

    def fetch(self, event_id, unique):
        event=self.request("GET",self.path(event_id),params={"$select":
            "id,subject,organizer,attendees,start,end,isOnlineMeeting,onlineMeetingProvider,"
            "onlineMeeting,transactionId,hideAttendees,isCancelled,isOrganizer,sensitivity,body"})
        ensure(event["id"]==event_id and event.get("transactionId")==unique and
               event.get("isOrganizer") is True and mail(event["organizer"])==self.owner)
        ensure(event.get("isCancelled") is False and event.get("isOnlineMeeting") is True and
               event.get("sensitivity")=="private" and event.get("hideAttendees") is True
               and event.get("onlineMeetingProvider")=="teamsForBusiness")
        ensure(teams_link((event.get("onlineMeeting") or {}).get("joinUrl")))
        return event

    def hold(self, plan, unique):
        # Make a private appointment first, with no attendees. Check for a valid
        # Teams link before the separately confirmed action can invite anyone.
        event=self.request("POST","events",data={"transactionId":unique,
           "subject":plan["subject"],"body":{"contentType":"text","content":plan["brief"]},
           "attendees":[],"hideAttendees":True,"responseRequested":True,"allowNewTimeProposals":True,
           "sensitivity":"private","isOnlineMeeting":True,"onlineMeetingProvider":"teamsForBusiness",
           "isReminderOn":True,"reminderMinutesBeforeStart":15,**when(plan)})
        return event["id"]

    def confirm(self,event,plan,invited):
        ensure(event["subject"]==plan["subject"] and local_utc(event["start"])==plan["start"]
               and local_utc(event["end"])==plan["end"])
        expected=sorted(plan["people"]) if invited else []
        ensure(sorted(mail(x) for x in event["attendees"]) == expected)
        return event["onlineMeeting"]["joinUrl"]

    def invite(self,event,plan):
        self.confirm(event,plan,False)
        # Only attendees and reminder responses change here. Preserve the Teams
        # meeting body and joining information created by Microsoft.
        self.request("PATCH",self.path(event["id"]),data={"attendees":attendees(plan["people"])},
                     etag=event["@odata.etag"])

    def move(self,event,plan):
        self.request("PATCH",self.path(event["id"]),data=when(plan),etag=event["@odata.etag"])

    def cancelled(self,event_id,unique):
        # Only after an exact cancellation request. A missing active appointment
        # is never treated as proof that a guest received a message.
        event=self.request("GET",self.path(event_id),params={"$select":
            "id,transactionId,isCancelled,organizer"},allow_missing=True)
        if event is None:
            return True
        ensure(event["id"]==event_id and event["transactionId"]==unique and
               mail(event["organizer"])==self.owner)
        return event["isCancelled"] is True

    def cancel(self,event):
        self.request("POST",self.path(event["id"])+"/cancel",
                     data={"comment":"This podcast session has been cancelled. Please remove it from your calendar."},
                     etag=event["@odata.etag"])

    def shared_openings(self,guests,start,minutes,count=1,include_host=True):
        """Return only aggregate free / busy / unknown, never event information."""
        participants=([self.owner] if include_host else [])+list(guests)
        ensure(1<=len(participants)<=11 and len(set(participants))==len(participants))
        ensure(1<=count<=4 and minutes in (20,30,45,60,75,90))
        t=datetime.fromisoformat(start.replace("Z","+00:00"))
        ensure(t.tzinfo and iso(t)==start)
        delta=timedelta(minutes=minutes)
        slots=[dict(start=iso(t+i*delta),end=iso(t+(i+1)*delta),minutes=minutes,status="unknown")
               for i in range(count)]
        payload={"schedules":participants,"startTime":stamp(start),
                 "endTime":stamp(slots[-1]["end"]),"availabilityViewInterval":5}
        found=self.request("POST","calendar/getSchedule",data=payload)
        rows=found.get("value")
        if not isinstance(rows,list) or found.get("@odata.nextLink"):
            return slots
        by_user={}
        for row in rows:
            code=row.get("scheduleId","").strip().lower()
            if code not in participants or code in by_user:
                return slots
            by_user[code]=row
        for i,slot in enumerate(slots):
            unavailable=False
            certain=True
            for p in participants:
                row=by_user.get(p,{})
                view=row.get("availabilityView")
                entries=row.get("scheduleItems")
                if (row.get("error") or not isinstance(view,str) or len(view)!=minutes*count//5
                        or not isinstance(entries,list)):
                    certain=False
                    continue
                window=view[i*minutes//5:(i+1)*minutes//5]
                if re.search("[123]",window):
                    unavailable=True
                if window.strip("0"):
                    certain=False
                for event in entries:
                    if (local_utc(event["start"])<slot["end"] and local_utc(event["end"])>slot["start"]):
                        if event.get("status") in ("tentative","busy","oof"):
                            unavailable=True
                        elif event.get("status")!="free":
                            # A zero may mean working elsewhere. Do not infer consent or availability.
                            certain=False
            slot["status"]="busy" if unavailable else ("free" if certain else "unknown")
        return slots
