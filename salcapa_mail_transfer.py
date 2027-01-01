"""Single-item messages for an authenticated, private publisher connection.

The exchange must authenticate both services and authorize the selected release.
Correlation prevents accidental replay. It does not authenticate either service.
No subscriber identifier or network destination is an argument to the publisher.
"""
import json
import re
import secrets
from datetime import date

from salcapa_library_mail import NAMES, require
from salcapa_mail_release import Delivery
from salcapa_newsletter import Issue
from salcapa_programs import preference_page


_LIMIT = 1024 * 1024
_FIELDS = ("scope", "organization", "entry", "item", "kinds", "interval", "topic", "edition")


def _unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def _check(item):
    require(type(item) is Delivery and all(type(getattr(item, key)) is str
                                           for key in _FIELDS if key != "kinds"))
    require(item.organization in NAMES and re.fullmatch("[1-9][0-9]*:[a-f0-9]{24}", item.scope))
    tenant, profile = item.scope.split(":")
    require(item.entry and item.entry == preference_page(int(tenant), profile))
    require(re.fullmatch("[a-f0-9]{64}", item.item))
    require(type(item.kinds) is tuple and 1 <= len(item.kinds) <= 3 and
            all(type(k) is str for k in item.kinds) and item.kinds == tuple(sorted(set(item.kinds))))
    if item.kinds == ("newsletter",):
        require(not item.topic and item.interval == "weekly" and len(item.edition) <= _LIMIT)
        edition = json.loads(item.edition, object_pairs_hook=_unique)
        require(type(edition) is list and len(edition) == 3)
        title, planned, issue = edition
        require(type(title) is str and 2 <= len(title) <= 160 and title.isprintable())
        require(planned is None or (type(planned) is str and date.fromisoformat(planned).isoformat() == planned))
        Issue.model_validate(issue, strict=True)
    else:
        require(not item.edition and set(item.kinds) <= {"news", "materials", "alerts"})
        require(item.interval in ("immediate", "daily", "weekly") and
                re.fullmatch("[a-z0-9-]{1,80}", item.topic))


def publisher_reply(correlation, read_approved):
    """Serialize only an approved release. The publisher must rerun its checks on each call."""
    require(type(correlation) is str and re.fullmatch("[0-9a-f]{32}", correlation))
    item = read_approved()
    if item is None:
        return None
    _check(item)
    body = {key: getattr(item, key) for key in _FIELDS}
    data = json.dumps({"correlation": correlation, "release": body},
                      ensure_ascii=False, separators=(",", ":")).encode("utf8")
    require(0 < len(data) <= _LIMIT)
    return data


def private_lookup(program, expected_item, exchange):
    """Create the paired lookup used by deliver, with a new request for each check."""
    require(type(expected_item) is str and re.fullmatch("[0-9a-f]{64}", expected_item) and callable(exchange))

    def lookup():
        correlation = secrets.token_hex(16)
        try:
            data = exchange(correlation)
        except (ConnectionError, TimeoutError):
            return None
        if data is None:
            return None
        try:
            require(type(data) is bytes and 0 < len(data) <= _LIMIT)
            payload = json.loads(data.decode("utf8"), object_pairs_hook=_unique)
            require(type(payload) is dict and set(payload) == {"correlation", "release"})
            require(payload["correlation"] == correlation)
            row = payload["release"]
            require(type(row) is dict and set(row) == set(_FIELDS) and type(row["kinds"]) is list)
            row["kinds"] = tuple(row["kinds"])
            item = Delivery(**row)
            _check(item)
            require((item.scope, item.organization, item.entry, item.item) ==
                    (program.scope, program.organization, program.entry, expected_item))
            require(not item.topic or item.topic in program.store.topics)
            return item
        except (ValueError, TypeError, RecursionError, OverflowError):
            # The response and the validation errors may contain restricted values.
            raise ValueError("Publisher response failed validation.") from None

    return lookup
