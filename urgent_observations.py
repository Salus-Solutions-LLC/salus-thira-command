"""Optional, signed, bodyless wake-up for the existing restricted Wix inbox."""
import asyncio
import hashlib
import hmac
import os
import re
import threading
import time
from contextlib import closing
from datetime import datetime, timezone

import httpx
from fastapi import HTTPException
from fastapi.responses import Response
import salus_wix_observations as inbox

SIGNER = "SALUS_WIX_OBSERVATION_WAKE_KEY"
READER = "SALUS_WIX_OBSERVATION_READ_KEY"
_PRIVATE = {"Cache-Control": "private, no-store", "Vary": "Cookie"}
_lock = threading.Lock()
_cache = {}
_seen = {}
_slots = threading.BoundedSemaphore(2)
_wait = None


def enabled():
    return (os.environ.get("SALUS_OBSERVATION_URGENT") == "enabled"
            and os.environ.get("SALUS_AUTH_MODE") == "oidc"
            and os.environ.get("SALUS_DB_BACKEND") == "postgres"
            and os.environ.get("SALUS_SECRET_BACKEND") in ("azure", "azure_keyvault", "keyvault")
            and not any(k in os.environ for n in (SIGNER, READER)
                        for k in (n, n + "_KEYVAULT_NAME")))


def _key(name):
    from secret_provider import secret
    with _lock:
        now = time.monotonic()
        until, value = _cache.get(name, (0, None))
        if until <= now:
            _cache[name] = (now + 15, None)
            value = secret(name)
            if not value or value.strip() != value:
                raise ValueError()
            if name == SIGNER and not re.fullmatch("[0-9a-f]{64}", value):
                raise ValueError()
            _cache[name] = (now + 180, value)
        if not value:
            raise ValueError()
        return value


def _signed(request):
    h = request.headers
    names = ("x-salus-time", "x-salus-nonce", "x-salus-signature")
    if (request.url.query or h.get("content-length", "0") != "0"
            or any(k in h for k in ("transfer-encoding", "cookie", "authorization"))
            or any(len(h.getlist(k)) != 1 for k in names)):
        return False
    stamp, nonce, sig = (h[k] for k in names)
    if (not re.fullmatch("[0-9]{10}", stamp) or abs(time.time() - int(stamp)) > 90
            or not re.fullmatch("[0-9a-f]{32}", nonce)
            or not re.fullmatch("[0-9a-f]{64}", sig)):
        return False
    packet = f"salus-urgent-v1\n{stamp}\n{nonce}".encode("ascii")
    expected = hmac.new(_key(SIGNER).encode("ascii"), packet, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):
        return False
    # Coalesce retries here. The unique source key protects writes across instances.
    with _lock:
        now = time.monotonic()
        for old in [k for k, until in _seen.items() if until <= now]:
            del _seen[old]
        if nonce in _seen or len(_seen) >= 2048:
            return False
        _seen[nonce] = now + 185
    return True


def _page():
    fields = list(inbox.FIELDS) + ["_createdDate"]
    query = {"fields": fields, "paging": {"offset": 0, "limit": 50},
             "sort": [{"fieldName": k, "order": "DESC"} for k in ("_createdDate", "_id")]}
    with httpx.Client(follow_redirects=False, trust_env=False, timeout=4) as client:
        r = client.post(inbox.URL, headers={"Authorization": _key(READER),
                        "wix-site-id": inbox.SITE}, json={"dataCollectionId": inbox.COLLECTION,
                        "query": query, "consistentRead": True})
        if r.status_code != 200 or len(r.content) > 4_000_000:
            raise inbox.IntakeError("Reader unavailable")
        page = r.json()
    items, meta = page.get("dataItems"), page.get("pagingMetadata", {})
    if (not isinstance(items, list) or len(items) > 50 or meta.get("offset", 0) != 0
            or type(meta.get("count")) is not int or meta["count"] != len(items)):
        raise inbox.IntakeError("Unverified page")
    return items


def _eligible(item):
    try:
        key, details, _, _ = inbox.project(item)
        if (key == "OBS-WX-B805F9E5D10EBC3EF63B444F"
                or not details.startswith("[URGENT] ") or not details[9:].strip()):
            return False
        created = item["data"].get("_createdDate")
        if isinstance(created, dict):
            created = created.get("$date")
        if not isinstance(created, str):
            return False
        ts = datetime.fromisoformat(created.replace("Z", "+00:00"))
        return -30 <= (datetime.now(timezone.utc) - ts).total_seconds() <= 180
    except (inbox.IntakeError, TypeError, ValueError, OverflowError):
        return False


def receive(request, core):
    if not enabled():
        raise HTTPException(404, "Unavailable")
    if not _slots.acquire(blocking=False):
        raise HTTPException(429, "Unavailable")
    try:
        if not _signed(request):
            raise HTTPException(403, "Unavailable")
        with closing(core.db()) as conn:
            tenant = inbox.active_tenant(conn)
            for delay in (0, 0.6, 1.4):
                if delay:
                    time.sleep(delay)
                inserted = False
                for item in _page():
                    if _eligible(item):
                        if inbox.active_tenant(conn) != tenant:
                            raise inbox.IntakeError("Scope changed")
                        result = inbox.persist(conn, tenant, item, core, urgent=True)
                        inserted |= result == "received"
                if inserted:
                    break
        return Response(status_code=202, headers=_PRIVATE)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503, "Unavailable") from None
    finally:
        _slots.release()


def _listen(core, loop, ready):
    # One LISTEN connection per active service worker. No report content on the channel.
    with closing(core.db()) as conn:
        conn.raw.autocommit = True
        conn.raw.execute("LISTEN salus_urgent")
        loop.call_soon_threadsafe(ready.set)
        events = conn.raw.notifies(timeout=22, stop_after=1)
        try:
            next(events, None)
        finally:
            events.close()


async def _listen_once(core, ready):
    try:
        await asyncio.to_thread(_listen, core, asyncio.get_running_loop(), ready)
        return True
    except Exception:
        return False
    finally:
        ready.set()


async def wait(request, core):
    global _wait
    if not enabled():
        raise HTTPException(404, "Unavailable")
    # Revalidate before joining the shared listener, after LISTEN and after wake.
    await asyncio.to_thread(core.observation_alert, request)
    if _wait is None or _wait[0].done():
        ready = asyncio.Event()
        _wait = (asyncio.create_task(_listen_once(core, ready)), ready)
    task, ready = _wait
    try:
        await asyncio.wait_for(ready.wait(), timeout=6)
    except asyncio.TimeoutError:
        raise HTTPException(503, "Unavailable") from None
    if task.done() and not task.result():
        raise HTTPException(503, "Unavailable")
    current = await asyncio.to_thread(core.observation_alert, request)
    if request.headers.get("X-Salus-State") == hashlib.sha256(current.body).hexdigest():
        if not await asyncio.shield(task):
            raise HTTPException(503, "Unavailable")
        request.state.salus_auth = None
        current = await asyncio.to_thread(core.observation_alert, request)
    return current
