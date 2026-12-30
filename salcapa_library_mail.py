"""Connect a reviewed program to its own preference portal and public Flywheel results.

Use only in the protected sender process. Nothing in this module sends a campaign.
"""
import hashlib
import json
from urllib.parse import parse_qs, urlsplit

from salcapa_programs import preference_page, state, identity
from salcapa_subscriptions import Preferences, create_portal

NAMES = {"salus": "Salus", "hftp": "HFTP", "infragard": "InfraGard"}
STEPS = {"intro", "interview", "paper", "panel", "after_action"}


def require(test):
    if not test:
        raise ValueError("Verify program, sender, publication and scope before distribution.")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class ProgramMail:
    """Configuration comes from verified account assignments, never from a subscriber."""
    def __init__(self, db, database, tenant, organization, profile, catalog, sender):
        require(organization in NAMES and type(tenant) is int and tenant > 0)
        self.tenant, self.organization, self.profile = tenant, organization, profile
        self.entry = preference_page(tenant, profile)
        self.sender = sender
        self.scope = f"{tenant}:{profile}"
        self.check(db)
        self.catalog = {k: row for k, row in catalog.items()
                        if row.get("organization") == organization and row.get("status") == "public"
                        and row.get("key") == k}
        topics = {k: row["content"]["title"] for k, row in self.catalog.items()}
        self.store = Preferences(database, self.scope, topics)

    def check(self, db):
        rows = state(db, self.tenant)[0]
        active = [k for k, row in rows.items() if row["kind"] == "profile" and row["status"] == "Active"
                  and row["title"] == NAMES[self.organization]]
        require(active == [self.profile] and self.entry
                and preference_page(self.tenant, self.profile) == self.entry
                and self.sender.verified_for(self.scope, self.organization, self.entry) is True)
        return rows

    def portal(self, application, help_page, connect):
        from contextlib import closing
        from salcapa_subscriptions import VerifiedMailbox
        import time

        def allowed(scope, email, host):
            with closing(connect()) as db:
                self.check(db)
            return scope == self.scope and self.sender.allow_request(scope, email, host) is True

        mailbox = VerifiedMailbox(self.store.database, allowed, self.sender.issue_private_link, time.time)
        return create_portal(self.store, NAMES[self.organization], self.entry, application, help_page, mailbox)

    def claim_publication(self, db, account, scope, version, kinds, interval, approved_for_email):
        """Match one public publication immediately before a human-authorized distribution."""
        self.check(db)
        bound = json.loads(scope)
        require(isinstance(bound, list) and len(bound) == 8)
        tenant, org, key, revision, turn, step, field, source = bound
        require(tenant == self.tenant and org == self.organization and key in self.catalog
                and step in STEPS and field == "step" and source == digest(self.catalog[key]["content"]))
        require(kinds and set(kinds) <= {"materials", "alerts", "news"})
        row = db.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?",
                         (tenant, scope)).fetchone()
        require(row and row["state"] == "published" and row["reviewer"] and row["content"])
        route, receipt = json.loads(row["route"]), json.loads(row["receipt"])
        require("library" in route and set(route) <= {"library","youtube"} and
                version == row["fingerprint"] == digest([scope, row["content"], route]))
        if "youtube" in route:
            require(route["youtube"]["privacy"] == "public" and receipt.get("youtube"))
        url = urlsplit(receipt.get("library", ""))
        require(url.scheme == "https" and url.netloc == "www.salus.solutions" and
                url.path == "/discoverylibrary-old" and parse_qs(url.query, keep_blank_values=True) == {"topic":[key]})
        if approved_for_email(self.scope, version, tuple(sorted(set(kinds))), interval) is not True:
            return False
        return self.store.claim(account, version, kinds, [key], interval, approved=True,
                                sender_allows=self.sender.allows)

    def claim_newsletter(self, db, account, key, revision, approved_for_email):
        rows = self.check(db)
        issue = rows.get(key)
        require(issue and issue["kind"] == "idea" and issue["category"] == "Newsletter"
                and issue["profile"] == self.profile and issue["revision"] == revision
                and issue["status"] in ("Approved","Scheduled") and issue.get("issue")
                and issue.get("preference_ref") == identity(self.tenant, self.profile, self.entry))
        if approved_for_email(self.scope, key, revision) is not True:
            return False
        return self.store.claim(account, digest([self.scope, key, issue["issue"]]), ["newsletter"], [],
                                "weekly", approved=True, sender_allows=self.sender.allows)
