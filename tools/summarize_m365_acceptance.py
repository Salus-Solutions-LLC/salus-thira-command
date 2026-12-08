"""Validate one bounded success marker; disclose only an allowlisted summary.

This does not replace restricted source/custody or qualified acceptance records.
No cloud calls, source contents, source identifiers or source hashes are emitted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys

MAX_INPUT = 1024 * 1024
MARKER = "M365_LIVE_GOVERNED_EXTRACTION_PASS"
PREFIX = re.compile(
    r"^(?:\ufeff)?(?:(?:\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d"
    r"(?:\.\d{1,9})?Z)\s+(?:stdout F\s+)?)?"
    + MARKER + r" (?P<fields>[^\r\n]+)$"
)
FAMILIES = {"word", "excel", "powerpoint", "pdf", "image", "text"}
FIXTURES = FAMILIES - {"text"}
COMMON = {
    "drive_type", "file_count", "nested", "max_file_bytes",
    "sample_bytes", "sample_sha256",
}
LEGACY = COMMON | {"families"}
CURRENT = COMMON | {"source_subtree", "live_families", "fixture_families"}


class InvalidReceipt(ValueError):
    pass


def _integer(value: str, lower: int, upper: int) -> int:
    if not re.fullmatch(r"0|[1-9][0-9]{0,12}", value):
        raise InvalidReceipt("invalid numeric field")
    number = int(value)
    if not lower <= number <= upper:
        raise InvalidReceipt("numeric field out of range")
    return number


def _families(value: str, *, allow_none: bool = False) -> list[str]:
    if allow_none and value == "none":
        return []
    parts = value.split(",")
    if len(parts) != len(set(parts)) or not set(parts) <= FAMILIES:
        raise InvalidReceipt("invalid family field")
    return sorted(parts)


def summarize(
    data: bytes, *, execution: str, image: str, source_commit: str,
    run_id: str, run_attempt: str,
) -> dict:
    if len(data) > MAX_INPUT:
        raise InvalidReceipt("log bound exceeded")
    if not re.fullmatch(r"salcapa-m365-acceptance-b48224-[a-z0-9-]{1,80}", execution):
        raise InvalidReceipt("invalid execution binding")
    if not re.fullmatch(
        r"salcapadevb48224acr\.azurecr\.io/salcapa@sha256:[0-9a-f]{64}", image
    ) or not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise InvalidReceipt("invalid immutable identity")
    run = _integer(run_id, 1, 9_999_999_999_999)
    attempt = _integer(run_attempt, 1, 999)
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise InvalidReceipt("invalid log encoding") from None
    matches = [m for line in text.splitlines() if (m := PREFIX.fullmatch(line))]
    if len(matches) != 1:
        raise InvalidReceipt("one success marker required")
    fields = {}
    for word in matches[0]["fields"].split(" "):
        key, sep, value = word.partition("=")
        if not sep or not value or key in fields:
            raise InvalidReceipt("invalid or duplicate field")
        fields[key] = value
    if set(fields) not in (LEGACY, CURRENT):
        raise InvalidReceipt("unsupported marker schema")
    if fields["drive_type"] not in {"business", "documentLibrary", "personal"}:
        raise InvalidReceipt("invalid drive type")
    if fields["nested"] != "true":
        raise InvalidReceipt("nested check not established")
    count = _integer(fields["file_count"], 1, 1_000_000)
    maximum = _integer(fields["max_file_bytes"], 1, 1024 * 1024 * 1024)
    if maximum != 104857600:
        raise InvalidReceipt("unexpected file limit")
    _integer(fields["sample_bytes"], 0, maximum)
    if not re.fullmatch(r"[0-9a-f]{64}", fields["sample_sha256"]):
        raise InvalidReceipt("invalid sample digest")
    current = set(fields) == CURRENT
    if current:
        if fields["source_subtree"] not in {"pending", "processed"}:
            raise InvalidReceipt("invalid source zone")
        live = _families(fields["live_families"], allow_none=True)
        fixtures = _families(fields["fixture_families"])
        if set(fixtures) != FIXTURES:
            raise InvalidReceipt("fixture coverage incomplete")
    else:
        live = _families(fields["families"])
        fixtures = None
    canonical = json.dumps(fields, sort_keys=True, separators=(",", ":")).encode()
    return {
        "schema_version": 1,
        "scope": "historical-format-compatible isolated M365 test marker",
        "result": "pass",
        "run_id": run,
        "run_attempt": attempt,
        "execution": execution,
        "image": image,
        "source_commit": source_commit,
        "reported_file_count": count,
        "reported_nested": True,
        "reported_live_families": live,
        "reported_fixture_families": fixtures,
        "marker_format": "current" if current else "legacy",
        "extraction_outcomes_by_family": "not_reported_by_marker",
        "marker_fingerprint_sha256": hashlib.sha256(canonical).hexdigest(),
        "limit": "Reported marker only; no source custody, live reviewer or release acceptance.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    for key in ("execution", "image", "source-commit", "run-id", "run-attempt"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    try:
        result = summarize(
            sys.stdin.buffer.read(MAX_INPUT + 1),
            execution=args.execution, image=args.image,
            source_commit=args.source_commit, run_id=args.run_id,
            run_attempt=args.run_attempt,
        )
    except InvalidReceipt:
        # Do not reflect raw log lines, source hashes or invalid values.
        print("M365_ACCEPTANCE_RESULT_MISSING_OR_INVALID", file=sys.stderr)
        return 1
    print("M365_ACCEPTANCE_RESULT=" + json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
