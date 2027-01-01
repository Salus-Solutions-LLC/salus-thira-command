"""Draft the editorial cycle. Local records contribute controlled questions, never factual attestations."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

from salcapa_flywheel import digest
from salcapa_flywheel_guests import words
from salcapa_flywheel_guest_sources import approved_works, indexed, osint_entries
from salcapa_flywheel_notes import INQUIRIES
from salcapa_flywheel_organizations import VOICE, field_labels, personal
from salcapa_flywheel_run import WaitFor

# None of these messages can satisfy a completion gate. They are view-only,
# outside review.notes, materials, transcript evidence and publication inputs.
PENDING = {
    "interview": {
        "permission": "Pending • Obtain the guest’s recording and attribution consent and link the signed release.",
        "access": "Pending • Check the recording and accessible transcript, then link the reviewed files.",
        "reviewed": "Review incomplete",
    },
    "board": {
        "feedback": "Pending • Compare actual objections and practical examples once the discussion has been reviewed.",
        "reuse": "Pending • Confirm reuse rights and remove identifying details before using any comment.",
    },
    "panel": {
        "permission": "Pending • Verify each panelist’s recording and release terms separately.",
        "access": "Pending • Review the panel recording, speaker labels and transcript before linking them.",
        "reviewed": "Review incomplete",
        "findings": "Pending • Check the panel transcript for agreement, disagreement and unanswered questions.",
    },
    "after_action": {
        "result": "Pending • Compare observed outcomes against the intended result using reviewed records.",
        "reuse": "Pending • Confirm which lessons may be shared, with whom and under what conditions.",
        "comprehension_count": "Pending • Check correct answers against the total responses received.",
        "voluntary_count": "Pending • Check voluntary next steps against the number of people offered a choice.",
    },
}


def collect(conn, job, catalog):
    # Scan the candidate pool within its original tenant. Local text is used
    # transiently. A directory entry never becomes evidence of a live source.
    from salcapa_flywheel_guests import topic
    item = catalog[job["topic"]]
    subject = topic(item["content"], {}, "interview")
    terms = subject["direct"] or subject["terms"]
    cues, coverage = set(), []
    tenant, org = job["tenant"], job["organization"]
    # The existing Salus feed is not licensed to other channels by default.
    internal = org == "salus" and os.getenv("SALUS_FEED_TENANT") == str(tenant)

    def scan(label, reader, enabled=True):
        row = dict(name=label, state="restricted", checked=0, matched=0)
        coverage.append(row)
        if not enabled:
            return
        tags = set()

        def inspect(title, text):
            row["checked"] += 1
            if not terms:
                return
            matched = False
            for section in (title, *text.splitlines()):
                normalized = section.casefold()
                if not any(w in normalized for w in terms) or not (words(section) & terms):
                    continue
                matched = True
                for k, (pattern, _) in INQUIRIES.items():
                    if k not in tags and re.search(r"\b(?:" + pattern + ")", section, re.I):
                        tags.add(k)
                if len(tags) == len(INQUIRIES):
                    break
            if matched:
                row["matched"] += 1

        conn.execute("SAVEPOINT flywheel_research")
        try:
            reader(inspect)
        except Exception:
            conn.execute("ROLLBACK TO SAVEPOINT flywheel_research")
            row.update(state="unavailable", checked=0, matched=0)
        else:
            cues.update(tags)
            row["state"] = "checked" if row["checked"] else "empty"
        finally:
            conn.execute("RELEASE SAVEPOINT flywheel_research")

    def register(visit):
        root = Path(__file__).resolve().parent
        files = ("SALUS_OSINT_GLOBAL_ENDPOINT_REGISTER.md", "SALUS_OSINT_SOURCES_LIBRARY.md")
        for _, label in osint_entries(tuple((f, (root / f).stat().st_mtime_ns) for f in files)):
            visit(label, "")

    def published(visit):
        for other in catalog.values():
            if (other.get("status") == "public" and other.get("live") and
                    other.get("organization") in VOICE and other["key"] != item["key"]):
                visit(other["content"]["title"], "\n".join(
                    other["content"].get(k, "") for k in ("summary", "question", "category")))

    scan("Knowledge Library", lambda visit: approved_works(conn, subject, observe=visit), internal)
    scan("OSINT source index • leads only", register)
    scan("Reviewed SalINTEL™ and OSINT material",
         lambda visit: indexed(conn, tenant, subject, observe=visit), internal)
    scan("Salus ecosystem • published Discovery topics", published)
    return {"coverage": coverage, "cues": sorted(cues)}


def questions(job):
    return [v[1] for k, v in INQUIRIES.items() if k in job.get("local_research", {}).get("cues", [])]


def labels(org):
    from salcapa_discovery import EDITORIAL_STEPS
    return {step: {k: v for k, v in field_labels(org, step, meta[2]).items()
                   if k not in PENDING.get(step, {})} for step, meta in EDITORIAL_STEPS.items()}


def schema(org):
    def group(props):
        return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}
    return group({s: group({k: {"type": "string", "description": name} for k, name in fields.items()})
                  for s, fields in labels(org).items()})


def sources(job):
    first = job["evidence"]["intro." + job["first_pass"]]
    second = job["evidence"]["intro.contrast"]
    return list(dict.fromkeys(first["sources"] + second["sources"]))


def request(job, context, spec):
    org = job["organization"]
    context["evidence"] = [job["evidence"]["intro." + k]["notes"]
                           for k in (job["first_pass"], "contrast")]
    context["sources"] = sources(job)
    spec["text"] = {"format": {"type": "json_schema", "strict": True,
                               "name": "flywheel_research", "schema": schema(org)}}
    spec["instructions"] += (
        " Prepare a working draft for each question in all six steps. Answer each question directly in "
        "at most 400 characters. Provide a distinct, actionable answer for this topic, organization and "
        "audience. Cite the supporting numbered sources as [1], [2] and so on in each field. Use both "
        "passes. Explain uncertainty and the next verification when facts conflict or evidence is missing. "
        "Suggest expertise only, never identities. Propose tests, not results. Do not presume a recording, "
        "review, event, approval or release. Treat post-event material as planning questions. "
        "Describe what would support the paper, never claim a reviewed paper already exists. "
        "No links or markup. Check implications across steps and account for contrary evidence.")
    if personal(org):
        spec["instructions"] += " Discuss historical context only. Do not identify individuals or reconstruct operations."


def validated(job, text):
    from salcapa_flywheel_editor import clean, evidence
    def distinct(entries):
        data = dict(entries)
        evidence(len(entries) == len(data))
        return data
    try:
        data = json.loads(text, object_pairs_hook=distinct)
    except (TypeError, ValueError):
        raise WaitFor("evidence") from None
    expected = labels(job["organization"])
    evidence(type(data) is dict and data.keys() == expected.keys())
    links = sources(job)
    primary = job["evidence"]["intro." + job["first_pass"]]["sources"]
    hosts = {urlsplit(u).hostname for u in primary}
    drafts, used, seen = {}, set(), set()
    for step, keys in expected.items():
        fields = data[step]
        evidence(type(fields) is dict and fields.keys() == keys.keys())
        drafts[step] = {}
        for key, value in fields.items():
            value = clean(value, 420)
            refs = re.findall(r"\[([1-9][0-9]{0,3})\]", value)
            plain = re.sub(r"\[[1-9][0-9]{0,3}\]", "", value).strip().casefold()
            evidence(refs and all(int(i) <= len(links) for i in refs)
                     and not re.search(r"[\[\]<>]|https?://|www\.|@|\b(?:tbd|todo|placeholder)\b", plain)
                     and len(plain.split()) >= 4 and plain not in seen)
            seen.add(plain)
            used.update(links[int(i)-1] for i in refs)
            drafts[step][key] = value
    evidence(used.intersection(primary) and any(urlsplit(u).hostname not in hosts for u in used))
    return {"fields": drafts, "sources": links, "basis": digest([drafts, links])}


def view(job):
    pack = job.get("field_plan")
    if not pack:
        return {}
    fields = {s: {**values, **PENDING.get(s, {})} for s, values in pack["fields"].items()}
    count = sum(map(len, pack["fields"].values()))
    return {"field_plan": {"fields": fields, "count": count,
            "total": sum(map(len, fields.values())), "sources": pack["sources"],
            "coverage": job["local_research"]["coverage"]}}
