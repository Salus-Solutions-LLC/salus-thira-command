#!/usr/bin/env python3
"""Reconstruct reviewed Issue #236 facility review-profile sources."""

import gzip
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = (
    (
        ROOT / "source_archives" / "development" / "salcapa_facility_review_profiles.py.gz",
        ROOT / "salcapa_facility_review_profiles.py",
        "6a85a6c8cc33901df8cb93ea7ec0a64ab2727f62310974dcdef2d780e09d1e73",
        "349b6a698c399a4ca3a734e58b7ac872606563be60d12449407c043109f58999",
        20880,
    ),
    (
        ROOT / "source_archives" / "development" / "ci_salcapa_facility_review_profiles_smoke.py.gz",
        ROOT / "tools" / "ci_salcapa_facility_review_profiles_smoke.py",
        "bda7d1ed798e6c1e236dfd9b057038f44a27c2a784fe7aec50e6adcc81ecc924",
        "9a28f873e3c44a705d08e214fa54bf083c456e5b7c656411cb177197ee6f5458",
        7754,
    ),
)

for archive, target, archive_sha, target_sha, target_size in ARTIFACTS:
    compressed = archive.read_bytes()
    if hashlib.sha256(compressed).hexdigest() != archive_sha:
        raise SystemExit(f"Invalid source artifact digest: {archive.name}")
    content = gzip.decompress(compressed)
    if len(content) != target_size or hashlib.sha256(content).hexdigest() != target_sha:
        raise SystemExit(f"Invalid reconstructed source: {target.name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)

print("SALCAPA_FACILITY_REVIEW_PROFILES_RECONSTRUCTION_PASS")
