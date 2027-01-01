"""Connect a reviewed program to its own preference portal and public Flywheel results.

Use only in the protected sender process. Nothing in this module sends a campaign.
"""
import hashlib
import json
import re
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


def topic_destination(organization, key):
    """Generate an organization-specific public link without subscriber data."""
    require(isinstance(organization, str) and organization in NAMES
            and isinstance(key, str) and re.fullmatch(r"[a-z0-9-]{1,80}", key))
    return ("https://www.salus.solutions/discovery-library?topic="
            + key + "&org=" + organization + "#salus-discovery")


def check_topic_receipt(value, organization, key):
    """Old publications have no org query. Their independently checked scope is required."""
    require(isinstance(value, str) and len(value) <= 384 and all(32 < ord(c) < 127 for c in value))
    url = urlsplit(value)
    target = urlsplit(topic_destination(organization, key))
    require(url.scheme == target.scheme and url.netloc == target.netloc and
            url.path in (target.path, "/discoverylibrary-old") and url.fragment in ("", target.fragment))
    query = parse_qs(url.query, keep_blank_values=True, strict_parsing=True, max_num_fields=2)
    require(query == {"topic": [key]} or query == {"topic": [key], "org": [organization]})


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

        confirm = getattr(type(self.sender), "confirm", None)
        mailbox = VerifiedMailbox(self.store.database, allowed, self.sender.issue_private_link, time.time,
                                  self.sender.confirm if confirm is not None else None)
        return create_portal(self.store, NAMES[self.organization], self.entry, application, help_page, mailbox)

    def claim_publication(self, db, account, scope, version, kinds, interval, approved_for_email):
        """Match one public publication immediately before a human-authorized distribution."""
        self.check(db)
        key = reviewed_publication(db, self.tenant, self.organization, self.catalog, scope, version, kinds)
        if approved_for_email(self.scope, version, tuple(sorted(set(kinds))), interval) is not True:
            return False
        return self.store.claim(account, version, kinds, [key], interval, approved=True,
                                sender_allows=self.sender.allows)

    def claim_newsletter(self, db, account, key, revision, approved_for_email):
        rows = self.check(db)
        issue = reviewed_newsletter(rows, self.tenant, self.profile, self.entry, key, revision)
        if approved_for_email(self.scope, key, revision) is not True:
            return False
        return self.store.claim(account, digest([self.scope, key, issue["issue"]]), ["newsletter"], [],
                                "weekly", approved=True, sender_allows=self.sender.allows)


def reviewed_publication(db, expected_tenant, organization, catalog, scope, version, kinds):
    bound = json.loads(scope)
    require(isinstance(bound, list) and len(bound) == 8)
    tenant, org, key, revision, turn, step, field, source = bound
    require(tenant == expected_tenant and org == organization and key in catalog
            and catalog[key].get("status") == "public" and catalog[key].get("organization") == org
            and catalog[key].get("key") == key and type(tenant) is int
            and type(revision) is int and revision >= 0 and type(turn) is int and turn > 0
            and step in STEPS and field == "step" and source == digest(catalog[key]["content"]))
    require(kinds and set(kinds) <= {"materials", "alerts", "news"})
    row = db.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?",
                     (tenant, scope)).fetchone()
    require(row and row["state"] == "published" and row["reviewer"] and row["content"])
    route, receipt = json.loads(row["route"]), json.loads(row["receipt"])
    require("library" in route and set(route) <= {"library","youtube"} and
            version == row["fingerprint"] == digest([scope, row["content"], route]))
    if "youtube" in route:
        require(route["youtube"]["privacy"] == "public" and receipt.get("youtube"))
    check_topic_receipt(receipt.get("library"), org, key)
    return key


def reviewed_newsletter(rows, tenant, profile, entry, key, revision):
    issue = rows.get(key)
    require(issue and issue["kind"] == "idea" and issue["category"] == "Newsletter"
            and issue["profile"] == profile and issue["revision"] == revision
            and issue["status"] in ("Approved","Scheduled") and issue.get("issue")
            and issue.get("preference_ref") == identity(tenant, profile, entry))
    return issue
