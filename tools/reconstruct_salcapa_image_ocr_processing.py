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
        "a9f1b789fcc90c413020060d71c130a2f19062dce7612f8cf8b96edb1bfb6597",
        "90dd9279f4fd523529bab6be3e1189f281525fb3fb0c740b67f2ebf67addc9ca",
        7294,
    ),
    (
        ROOT / "source_archives/development/salcapa_image_ocr_worker.py.gz",
        ROOT / "tools/salcapa_image_ocr_worker.py",
        "4aa4959326f79e5ab769d7a4f7a322ec13f42e6f0a8a415cdeafa4aadef4ba2b",
        "ee001907f6d01db3a4d67808c7886417e8d296f78fdb71d486a2167a75a1f5cf",
        11582,
    ),
    (
        ROOT / "source_archives/development/ci_salcapa_image_ocr_processing_smoke.py.gz",
        ROOT / "tools/ci_salcapa_image_ocr_processing_smoke.py",
        "272282bcde167a3fc32601ed0e00e9b11afb7666eaefa04e385375ec6d1f56d0",
        "4f0b483a4409dd842fa852b9cb25d719c78ca69ecde61c40ec6874822819b970",
        5470,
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
