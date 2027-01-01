"""Per-action production with a locked shared allowance. No scheduled jobs."""
from datetime import datetime, timedelta, timezone
import json
import os
import re

from salcapa_flywheel import digest
from salcapa_flywheel_editor import SEARCH, WRITE, payload, read_response, request_copy
from salcapa_flywheel_run import WaitFor, phase_for, scoped
from salus_staff_assistant import configuration
from salus_staff_internal import internal_ai_enabled


def kind(phase):
    if phase in SEARCH:
        return "research"
    if phase in WRITE:
        return "author"
    return {"cut":"video", "release":"delivery"}.get(phase)


def utc():
    return datetime.now(timezone.utc)


def budget(ok):
    if not ok:
        raise WaitFor("budget")


def allocation(ctx, now, work):
    """Daily amount reserved for this feature after other costs and holds.

    The operator's protected balance check supplies upper bounds for this model,
    web calls, rendering and delivery. These amounts are allocations, not prices.
    No unposted charges, retry or rejected content restore allowance automatically.
    """
    name = "SALUS_FLY_ALLOCATION_%d_%s" % (ctx["tenant_id"], now.strftime("%Y%m%d"))
    try:
        info = json.loads(os.getenv(name,""))
        checked = datetime.fromisoformat(info["verified"])
        expires = datetime.fromisoformat(info["expires"])
        budget(checked.date() == now.date() and checked.utcoffset() == timedelta(0)
               and checked <= now < expires <= checked + timedelta(hours=1))
        budget(info["currency"] == "USD" and info["tenant"] == ctx["tenant_id"]
               and info["date"] == now.date().isoformat())
        amount = info["max_cents"][work]
        day, month = info["day_cents"], info["month_cents"]
        budget(all(type(x) is int for x in (day,month,amount)))
        # A balance estimate cannot raise the independently approved ceilings.
        # Both are scoped to a single day so a temporary exception cannot carry over.
        ceilings=json.loads(os.getenv(name.replace("_ALLOCATION_","_CEILING_"),""))
        day_limit,month_limit=ceilings["day_cents"],ceilings["month_cents"]
        budget(type(day_limit) is int and type(month_limit) is int)
        budget(0 < amount <= day <= month <= month_limit <= 10000 and day <= day_limit <= 1000)
        budget(type(info["tenant"]) is int and expires.utcoffset()==timedelta(0))
        info["approved_limits"]=digest([day_limit,month_limit])
        budget(isinstance(info["model"], str) and bool(info["model"]))
        return info, amount
    except (ValueError, KeyError, TypeError, OverflowError):
        raise WaitFor("budget") from None


def spend(conn, ctx, job, work, settings, now):
    tid = ctx["tenant_id"]
    info, maximum = allocation(ctx, now, work)
    stamp = now.isoformat(timespec="seconds")
    month, date = stamp[:7], stamp[:10]
    entries = conn.execute("""SELECT * FROM discovery_work
        WHERE tenant_id=? AND state='fly_reserve' AND created>=?""", (tid,month)).fetchall()
    monthly = daily = uses = 0
    for entry in entries:
        amount = json.loads(entry["content"])
        budget(entry["fingerprint"] == digest([entry["scope"],amount]) and
               type(amount["cents"]) is int and amount["cents"] > 0)
        monthly += amount["cents"]
        if entry["created"].startswith(date):
            daily += amount["cents"]
            uses += int(amount["work"] in {"research","author"})
    budget(daily+maximum <= info["day_cents"] and monthly+maximum <= info["month_cents"])
    if work in {"research","author"}:
        budget(settings and settings[1]==info["model"])
        limit = os.getenv(f"SALUS_FLY_RUNS_{tid}_{now.strftime('%Y%m%d')}", "")
        budget(re.fullmatch("[1-9][0-9]{0,3}", limit))
        total = conn.execute("""SELECT count(*) AS n FROM audit_log
            WHERE tenant_id=? AND action=? AND ts>=?""", (tid,"STAFF_AI_REQUEST",date)).fetchone()["n"]
        legacy = conn.execute("""SELECT count(*) AS n FROM discovery_work
            WHERE tenant_id=? AND created>=? AND scope LIKE ?""",
                              (tid,date,"["+str(tid)+",%")).fetchone()["n"]
        budget(total < settings[2] and uses+legacy < int(limit))
    sequence = scoped(tid,job["organization"],job["topic"],job["turn"])
    scope = json.dumps(["guided-cost-v1",digest(sequence),job["index"],job["serial"]],separators=(",",":"))
    cost = dict(work=work, cents=maximum, allocation=digest(info), date=date)
    version = digest([scope,cost])
    inserted = conn.execute("""INSERT INTO discovery_work
            (tenant_id,scope,state,fingerprint,content,route,author,reviewer,receipt,created)
            VALUES (?,?,'fly_reserve',?,?,'{}',?,NULL,'{}',?) ON CONFLICT(tenant_id,scope) DO NOTHING""",
                            (tid,scope,version,json.dumps(cost),ctx["user_id"],stamp))
    budget(inserted.rowcount == 1)
    job["reserves"][str(job["index"])] = dict(cost, version=version)


class Producer:
    def __init__(self, core, catalog, exchange=None):
        from salcapa_flywheel_exchange import Exchange
        self.exchange = exchange if exchange is not None else Exchange(core, catalog)
        self.catalog = catalog

    def available(self, ctx, job):
        base = f"{ctx['tenant_id']}_{ctx['user_id']}_{job['organization'].upper()}"
        return (os.getenv("SALUS_FLY_PRODUCE_" + base)=="1"
                and os.getenv("SALUS_FLY_" + base)=="owner"
                and internal_ai_enabled(ctx) is True and job["owner"]==ctx["user_id"]
                and job["tenant"]==ctx["tenant_id"])

    def reserve(self, conn, ctx, job, phase):
        if phase != phase_for(job) or not self.available(ctx,job):
            raise WaitFor("setup")
        step, op = phase
        work = kind(op)
        if op not in SEARCH | WRITE:
            # Check inputs before taking any budget. No per-click polling charge.
            record=self.exchange.ready(job, step, op)
            if op=="recording" and record and record.get("kind")=="session":
                work="video"
                job["transcript_approval"]=digest(record)
            elif op=="recording":
                job.pop("transcript_approval",None)
        if not work:
            return None
        now = utc()
        info, _ = allocation(ctx, now, work)
        settings = None
        if job.get("fill_all") and op in {"explore", "recheck"}:
            from salcapa_flywheel_research import collect
            job["local_research"] = collect(conn, job, self.catalog)
        if op in SEARCH | WRITE:
            payload(job, self.catalog[job["topic"]]["content"], step, op, info["model"])
            settings = configuration(ctx)
            if not settings:
                raise WaitFor("setup")
        spend(conn,ctx,job,work,settings,now)
        return work

    def execute(self, ctx, job, topic, current):
        step, op = phase_for(job)
        work = kind(op)
        if op=="recording" and job.get("transcript_approval"):
            op,work="transcribe","video"
        if not self.available(ctx,job) or not current() or digest(topic)!=job["source"]:
            raise WaitFor("clearance")
        if work:
            info, maximum = allocation(ctx, utc(), work)
            reserve = job["reserves"][str(job["index"])]
            budget(reserve["allocation"]==digest(info) and reserve["work"]==work and reserve["cents"]==maximum)
        if op in SEARCH | WRITE:
            settings = configuration(ctx)
            if not settings or settings[1]!=info["model"]:
                raise WaitFor("setup")
            spec = payload(job,topic,step,op,settings[1])
            data = request_copy(settings[0], spec, current)
            return read_response(job,step,op,data)
        return self.exchange.execute(job,step,op,current)
