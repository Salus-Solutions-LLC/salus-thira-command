"""Private publisher-to-worker handoff. Never accept browser data or expose a send route."""
from dataclasses import dataclass
from datetime import date
import json
import re

from salcapa_library_mail import (NAMES, digest, require, reviewed_publication,
                                  reviewed_newsletter, topic_destination)
from salcapa_newsletter import Issue, render
from salcapa_programs import preference_page
from salcapa_preference_projection import approved_profiles


@dataclass(frozen=True)
class Delivery:
    scope: str
    organization: str
    entry: str
    item: str
    kinds: tuple
    interval: str
    topic: str = ""
    edition: str = ""


def publication_release(db, profiles, catalog, org, scope, version, kinds, interval, approve):
    """Publisher only. Do not forward public article bodies, reviewer IDs or source records."""
    tenant, profile = profiles["tenant"], profiles["profiles"][org]
    entry = preference_page(tenant, profile)
    require(org in NAMES and entry and approved_profiles(db, tenant) == profiles)
    key = reviewed_publication(db, tenant, org, catalog, scope, version, kinds)
    labels = tuple(sorted(set(kinds)))
    assignment = f"{tenant}:{profile}"
    if approve(assignment, version, labels, interval) is not True:
        return None
    return Delivery(assignment, org, entry, version, labels, interval, topic=key)


def newsletter_release(db, profiles, org, key, revision, approve):
    """Publisher only. Export the approved edition without program history or subscribers."""
    from salcapa_programs import state
    tenant, profile = profiles["tenant"], profiles["profiles"][org]
    entry = preference_page(tenant, profile)
    require(org in NAMES and entry and approved_profiles(db, tenant) == profiles)
    row = reviewed_newsletter(state(db, tenant)[0], tenant, profile, entry, key, revision)
    assignment = f"{tenant}:{profile}"
    if approve(assignment, key, revision) is not True:
        return None
    edition = json.dumps([row["title"], row.get("planned"), Issue.model_validate(row["issue"]).model_dump(mode="json")])
    return Delivery(assignment, org, entry, digest([assignment, key, row["issue"]]),
                    ("newsletter",), "weekly", edition=edition)


def deliver(gateway, org, account, lookup):
    """Worker only. Use a private, authenticated, fresh publisher lookup for one approved item.

    Never pass account or recipient information to the publisher. Recheck after token acquisition.
    """
    require(org in NAMES and callable(lookup))
    mail = gateway.programs[org]
    gateway._check(mail)
    item = lookup()
    if item is None:
        return "blocked"
    require(type(item) is Delivery and (item.scope, item.organization, item.entry) ==
            (mail.scope, org, mail.entry) and re.fullmatch("[0-9a-f]{64}", item.item))
    require(type(item.kinds) is tuple and item.kinds and item.interval in ("immediate", "daily", "weekly"))
    newsletter = item.kinds == ("newsletter",)
    if newsletter:
        require(not item.topic and item.interval == "weekly")
        subject, planned, issue = json.loads(item.edition)
        html, plain = render(subject, Issue.model_validate(issue),
                             date.fromisoformat(planned) if planned else None, preferences=mail.entry)
        require(plain and mail.entry in html)
        body, topics = html, []
    else:
        require(not item.edition and set(item.kinds) <= {"materials", "alerts", "news"}
                and item.topic in mail.store.topics and re.fullmatch("[a-z0-9-]{1,80}", item.topic))
        name = NAMES[org]
        subject = name + " Discovery Library update"
        body = (f"A new {name} item is available in the Discovery Library.\n\n"
                + topic_destination(org, item.topic)
                + "\n\nManage preferences or unsubscribe\n" + mail.entry)
        topics = [item.topic]
    if not mail.sender.allows(mail.scope, account):
        return "blocked"
    recipient = gateway.directory.resolve(mail.scope, account)

    def claim():
        gateway._check(mail)
        if lookup() != item or gateway.directory.matches(mail.scope, account, recipient) is not True:
            return False
        return mail.store.claim(account, item.item, item.kinds, topics, item.interval,
                                approved=True, sender_allows=mail.sender.allows)

    return mail.sender._post(mail.scope, recipient, subject, body, claim, newsletter=newsletter)
