#!/usr/bin/env python3
"""Reconstruct reviewed Issue #131 image-metadata and OCR processing sources."""

import gzip
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = (
    (
        ROOT / "source_archives/development/salcapa_image_ocr_processing.py.gz",
        ROOT / "salcapa_image_ocr_processing.py",
        "3e5afe86249155737f04774a9c3a87fb10e1920378a1401f82b6c88b8fb0ad03",
        "edebf2fb62f8698966ee067f7cb6d0314f5bd6f4cc0a1364be1b0a1bd40d5ded",
        7133,
    ),
    (
        ROOT / "source_archives/development/salcapa_image_ocr_worker.py.gz",
        ROOT / "tools/salcapa_image_ocr_worker.py",
        "e9620a40d3abaff4a8136333607dbe702cf3ce1eca7f5cd084635a3a0ae6c308",
        "29949689d6954a8fbaee9376d60ff6ed3d1d84fec5a65b8a960139dd5e534ea5",
        11468,
    ),
    (
        ROOT / "source_archives/development/ci_salcapa_image_ocr_processing_smoke.py.gz",
        ROOT / "tools/ci_salcapa_image_ocr_processing_smoke.py",
        "472f5a701439fc5e4639f445b3ce6da15ed238622bc42dbed6af9e5fa535998d",
        "c50a25892c5b6b738a6b5ee07138b65327df2dfca8ff3f0d80cbcd86eb6d9c67",
        5192,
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
print("SALCAPA_IMAGE_OCR_PROCESSING_RECONSTRUCTION_PASS")
