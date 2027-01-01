"""Separate profile eligibility from subscription storage. No general program DB for the worker."""
import json
import re
from salcapa_library_mail import NAMES, require
from salcapa_programs import state


def approved_profiles(application_db, tenant):
    """Publisher side only. Called within the authenticated program service."""
    require(type(tenant) is int and tenant > 0)
    rows = state(application_db, tenant)[0]
    result = {}
    for org, title in NAMES.items():
        matches = [key for key, item in rows.items() if item["kind"] == "profile"
                   and item["status"] == "Active" and item["title"] == title]
        require(len(matches) == 1 and re.fullmatch("[a-f0-9]{24}", matches[0]))
        result[org] = matches[0]
    return {"tenant": tenant, "profiles": result}


def published_topics(profiles, catalog):
    """Publisher only. Use the governed public release, never a draft or request."""
    groups = {org: {} for org in NAMES}
    for key, row in catalog.items():
        org = row.get("organization")
        if row.get("status") != "public" or org is None:
            continue
        require(org in groups and key == row.get("key"))
        groups[org][key] = row["content"]["title"]
    projection = {"tenant": profiles["tenant"], "profiles": dict(profiles["profiles"]),
                  "topics": groups}
    subscription_catalog(projection, profiles)
    return projection


def subscription_catalog(projection, profiles):
    """Validate a trusted release projection before worker startup and key access."""
    require(type(projection) is dict and set(projection) == {"tenant", "profiles", "topics"})
    require(type(projection["tenant"]) is int and projection["tenant"] == profiles["tenant"])
    require(type(projection["profiles"]) is dict and projection["profiles"] == profiles["profiles"])
    groups = projection["topics"]
    require(type(groups) is dict and set(groups) == set(NAMES))
    catalog = {}
    for org, titles in groups.items():
        require(type(titles) is dict)
        for key, title in titles.items():
            require(type(key) is str and re.fullmatch("[a-z0-9-]{1,80}", key) and key not in catalog)
            require(type(title) is str and 2 <= len(title) <= 120 and title.strip() == title
                    and title.isprintable())
            catalog[key] = dict(key=key, organization=org, status="public", content={"title": title})
    return catalog


class PreferenceProfiles:
    """Worker side. A fresh trusted lookup can supply only active profile references.

    Does not support distribution queries, discovery_work, issue data or general SQL.
    The caller supplies a protected read of the approved projection, never request data.
    """
    def __init__(self, tenant, assigned, lookup):
        require(type(tenant) is int and tenant > 0 and set(assigned) == set(NAMES))
        require(len(set(assigned.values())) == len(NAMES))
        require(all(re.fullmatch("[a-f0-9]{24}", v) for v in assigned.values()))
        self.expected = {"tenant":tenant, "profiles":dict(assigned)}
        self.lookup = lookup

    def execute(self, query, params):
        require(query == "SELECT * FROM program_events WHERE tenant_id=? ORDER BY seq"
                and params == (self.expected["tenant"],) and self.lookup is not None)
        observed = self.lookup()
        require(observed == self.expected and type(observed["tenant"]) is int)
        return [dict(item=self.expected["profiles"][org], seq=i, kind="profile",
                     payload=json.dumps({"title":title, "status":"Active"}), stamp="", actor_id=None)
                for i,(org,title) in enumerate(NAMES.items(),1)]

    def close(self):
        self.lookup = None
