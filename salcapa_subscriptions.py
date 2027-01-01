"""Isolated subscription portal. No sender, hosting or profile is enabled by import."""
from contextlib import closing
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import re
import secrets
from salcapa_mail_store import open_store
from typing import Literal
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

Kind = Literal["newsletter", "news", "alerts", "materials"]
PAGES = Path(__file__).parent / "templates"


class Options(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    kinds: list[Kind] = Field(default_factory=list, max_length=4)
    topics: list[str] = Field(default_factory=list, max_length=500)
    paused: bool = False
    frequency: Literal["weekly", "daily", "immediate"] = "weekly"
    revision: int = Field(default=0, ge=0)


class Link(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    email: str = Field(max_length=254, pattern=r"^[^\s@\x00-\x1f]+@[^\s@\x00-\x1f]+\.[^\s@\x00-\x1f]+$")


class Verify(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    token: str = Field(pattern=r"^[A-Za-z0-9_-]{32,192}$")


def page(name, topics, application, help_page, preview=False):
    html = (PAGES / "subscription.html").read_text(encoding="utf8")
    if not preview:
        html = html.replace(" · Preview", "").replace(" &nbsp; / &nbsp; Preview", "")
        html = re.sub(r"<p style=\"margin-top:8px\"><small>Example verified.*?</small></p>", "", html)
        html = re.sub(r'<div id="demo">.*?</div>', '<p><a href="'+escape(help_page)+'">Contact us for help</a></p>', html)
        html = html.replace("Salus Solutions", escape(name)).replace("all Salus updates", "all "+escape(name)+" updates")
        public = {"Salus":"salus", "HFTP":"hftp", "InfraGard":"infragard"}
        if name in public:
            address = "https://www.salus.solutions/discoverylibrary-old?org=" + public[name] + "#salus-discovery"
            nav = '<a class="link" href="' + address + '">← Back to the ' + escape(name) + ' Discovery Library</a>'
            html = html.replace("<main>", "<main>" + nav, 1)
            html = html.replace("<h1>Discovery Library</h1>", "<h1>" + escape(name) + " email updates</h1>")
            html = html.replace("This link lets you choose or stop updates without a password.",
                                "The private link works once and expires in 15 minutes.")
        if not application:
            html = html.replace("<article>", "<article hidden>", 1)
            html = html.replace("Request access to discussions or sign up for email updates. You can do either one separately.",
                                "Choose email updates or manage your existing preferences.")
        if not topics:
            html = html.replace("Choose any combination.", "No topic list is available yet.")
    data = json.dumps(dict(preview=preview, topics=sorted(topics.items(), key=lambda x:x[1].casefold()),
                           application=application)).replace("<", r"\u003c")
    script = (PAGES / "subscription.js").read_text(encoding="utf8").replace("__CONFIG__", data)
    nonce = secrets.token_urlsafe(24)
    return html + '<script nonce="'+nonce+'">'+script+"</script></html>", nonce


def library_button(index, verified_pages):
    """Build the Wix index from reviewed public entry points. Retain the board link until ready."""
    if not verified_pages:
        return index
    anchor = "link(bar,'Request access to all topics','/group/discovery-library-all-topics/about')"
    show = "function show(){"
    if index.count(anchor) != 1 or index.count(show) != 1 or "const pagesByOrganization=" in index:
        raise ValueError("Reconcile the current Wix source before building")
    if (set(verified_pages) - {"Salus", "HFTP", "InfraGard"}
            or not all(isinstance(url, str) for url in verified_pages.values())
            or len({url.rstrip("/") for url in verified_pages.values()}) != len(verified_pages)):
        raise ValueError("Distinct, recognized organization destinations required")
    for target in verified_pages.values():
        if not re.fullmatch(r"https://(?:[a-z0-9-]+\.)+[a-z]{2,63}(?:/[a-z0-9_-]+)+", target):
            raise ValueError("Public program URL required")
    # Keep the common board application independent of email enrollment.
    # The unfiltered index must never silently enroll or route someone to Salus.
    button = anchor + """
const pagesByOrganization=""" + json.dumps(verified_pages) + """
const preferences=document.createElement('a')
const guidance=document.createElement('p')
guidance.textContent='Choose an organization to manage its email updates.'
function setAccess(name){
 const destination=Object.hasOwn(pagesByOrganization,name)&&pagesByOrganization[name]
 if(!name){if(!guidance.isConnected)bar.after(guidance)}else guidance.remove()
 if(!destination){preferences.remove();preferences.removeAttribute('href');return}
 preferences.textContent=name+' email preferences'
 preferences.href=destination
 if(!preferences.isConnected)bar.append(preferences)
}
if(active)setAccess(active.organization||'Salus')"""
    return index.replace(anchor, button).replace(show, show+"\nsetAccess(org.selectedIndex?org.value:'')")


class VerifiedMailbox:
    """Use a managed provider for address custody, rate limits and private link delivery."""
    def __init__(self, database, allow_request, issue, clock, confirm=None):
        self.confirm = confirm
        self.database, self.allow, self.issue, self.clock = database, allow_request, issue, clock
        with closing(open_store(database)) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS library_proof(
                scope TEXT, kind TEXT, proof TEXT, subject TEXT, expiry INTEGER,
                PRIMARY KEY(scope, kind, proof))""")

    @staticmethod
    def ref(secret):
        from hashlib import sha256
        return sha256(secret.encode()).hexdigest()

    def put(self, db, scope, kind, token, account):
        db.execute("DELETE FROM library_proof WHERE expiry<=?", (self.clock(),))
        db.execute("INSERT INTO library_proof VALUES(?,?,?,?,?)",
                   (scope, kind, self.ref(token), account, int(self.clock())+900))

    def request_link(self, scope, email, entry, host):
        # Issue only verification messages. Never enroll on a link request.
        if self.allow(scope, email, host) is not True:
            return
        token = secrets.token_urlsafe(32)
        account = self.issue(scope, email, entry+"#"+token)
        if isinstance(account, str) and re.fullmatch(r"[A-Za-z0-9_-]{12,160}", account):
            with closing(open_store(self.database)) as db, db:
                self.put(db, scope, "link", token, account)

    def redeem_once(self, scope, token):
        with closing(open_store(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            proof = self.ref(token)
            row = db.execute("SELECT subject FROM library_proof WHERE scope=? AND kind='link' AND proof=? AND expiry>?",
                             (scope, proof, self.clock())).fetchone()
            if not row:
                return None, None
            if self.confirm is not None and self.confirm(db, scope, row[0]) is not True:
                return None, None
            db.execute("DELETE FROM library_proof WHERE scope=? AND kind='link' AND proof=?", (scope, proof))
            session = secrets.token_urlsafe(32)
            self.put(db, scope, "session", session, row[0])
            return row[0], session

    def session_subject(self, scope, session):
        with closing(open_store(self.database)) as db:
            row = db.execute("SELECT subject FROM library_proof WHERE scope=? AND kind='session' AND proof=? AND expiry>?",
                             (scope, self.ref(session), self.clock())).fetchone()
            return row[0] if row else None


class Preferences:
    """Store opaque, provider-scoped subscriber references. Retain a versioned consent history."""
    def __init__(self, database, scope, topics):
        self.database, self.scope, self.topics = database, scope, dict(topics)
        with closing(open_store(database)) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS library_consent(
                  scope TEXT, account TEXT, rev INTEGER, stamp TEXT, choices TEXT,
                  PRIMARY KEY(scope,account,rev));
                CREATE TABLE IF NOT EXISTS library_claim(
                  scope TEXT, account TEXT, item TEXT, rev INTEGER, stamp TEXT,
                  PRIMARY KEY(scope,account,item));""")

    def read(self, account, db):
        if not isinstance(account, str) or not re.fullmatch(r"[A-Za-z0-9_-]{12,160}", account):
            raise HTTPException(403)
        row = db.execute("SELECT choices FROM library_consent WHERE scope=? AND account=? ORDER BY rev DESC LIMIT 1",
                         (self.scope, account)).fetchone()
        return Options.model_validate_json(row[0]) if row else Options()

    def change(self, account, value=None):
        with closing(open_store(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            current = self.read(account, db)
            if value is None:
                return current
            if current.revision != value.revision:
                raise HTTPException(409)
            if (set(value.topics) - self.topics.keys() or len(set(value.topics)) != len(value.topics)
                    or len(set(value.kinds)) != len(value.kinds)
                    or bool(value.topics) != bool(set(value.kinds) & {"alerts", "materials"})):
                raise HTTPException(422)
            updated = value.model_copy(update={"revision":current.revision + 1})
            db.execute("INSERT INTO library_consent VALUES(?,?,?,?,?)",
                       (self.scope, account, updated.revision, datetime.now(timezone.utc).isoformat(),
                        updated.model_dump_json()))
            return updated

    def claim(self, account, item, kinds, topics, interval, *, approved, sender_allows):
        """Final check for one reviewed public item. A claim never establishes delivery."""
        if approved is not True or not re.fullmatch(r"[a-zA-Z0-9_-]{1,120}", item):
            return False
        with closing(open_store(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            value = self.read(account, db)
            matches = set(kinds).intersection(value.kinds)
            if not set(topics).intersection(value.topics, self.topics):
                matches -= {"alerts", "materials"}
            timing = {"alerts":"immediate", "news":"immediate", "newsletter":"weekly", "materials":value.frequency}
            if value.paused or not any(timing[k] == interval for k in matches):
                return False
            if sender_allows(self.scope, account) is not True:
                return False
            return db.execute("INSERT OR IGNORE INTO library_claim VALUES(?,?,?,?,?)",
                              (self.scope, account, item, value.revision, datetime.now(timezone.utc).isoformat())).rowcount == 1


def create_portal(store, name, entry, application, help_page, provider):
    """Mount one profile on its verified HTTPS path behind the approved rate-limited gateway.
    The provider owns addresses, link delivery, suppression and single-use expiring challenges.
    """
    from salcapa_programs import preference_page
    tid, profile = store.scope.split(":")
    if not entry or preference_page(int(tid), profile) != entry or not provider:
        raise ValueError("Missing verified program page or subscription provider")
    for url in [entry, help_page] + ([application] if application else []):
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.hostname or parts.username or parts.query or parts.fragment:
            raise ValueError("Use approved public HTTPS links only")
    url = urlsplit(entry)
    origin, path = "https://"+url.netloc, url.path.rstrip("/")
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    cookie = "__Host-salus-library-" + profile

    @app.middleware("http")
    async def protect(request: Request, call_next):
        if request.method != "GET":
            if (request.method != "POST" or request.headers.get("origin") != origin or
                    request.headers.get("content-type") != "application/json"):
                return Response(status_code=403)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get(path)
    def public():
        html, nonce = page(name, store.topics, application, help_page)
        return HTMLResponse(html, headers={"Content-Security-Policy":
            f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; "
            "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"})

    @app.post(path+"/link")
    def link(data: Link, request: Request):
        provider.request_link(store.scope, data.email, entry.rstrip("/"), request.client.host)
        return {"requested":True}

    @app.post(path+"/verify")
    def verify(data: Verify, response: Response):
        account, session = provider.redeem_once(store.scope, data.token)
        if not account or not session:
            raise HTTPException(403)
        value = store.change(account)
        response.set_cookie(cookie, session, max_age=900, secure=True, httponly=True, samesite="strict")
        return dict(value.model_dump(), proof=VerifiedMailbox.ref(session))

    @app.post(path+"/save")
    def save(data: Options, request: Request):
        session = request.cookies.get(cookie, "")
        if not session or request.headers.get("x-library-proof") != VerifiedMailbox.ref(session):
            raise HTTPException(403)
        account = provider.session_subject(store.scope, session)
        return store.change(account, data)

    return app
