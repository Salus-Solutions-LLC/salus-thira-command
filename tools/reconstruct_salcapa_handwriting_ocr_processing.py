#!/usr/bin/env python3
"""Reconstruct reviewed v3.109 handwriting and difficult-text recognition sources."""

import gzip
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = (
    ("salcapa_handwriting_ocr_processing.py.gz", "salcapa_handwriting_ocr_processing.py", "542a09966da1afe2e4cabf339929364ddcf6746f526987c31e52d3525bc3c81d", "b02ae95886586035fb2014ece7c4ed741dceaafc815f7418fab4fd5b02b6369d", 33802),
    ("salcapa_handwriting_ocr_worker.py.gz", "tools/salcapa_handwriting_ocr_worker.py", "f14f6292ccdf304f38c4164e49accdd85f3c92dbcaeda714c93e77f2b0c99d96", "93ef4891c3a08d1fdf00ee44e8b7ea13340f7b211df5360ae7b6cc906917ae43", 9365),
    ("ci_salcapa_handwriting_ocr_processing_smoke.py.gz", "tools/ci_salcapa_handwriting_ocr_processing_smoke.py", "1d7abc37fae0727ee7395aabbfef0af8212bef2c86ae715235647130ef931dc6", "a403348ad4afda7a78ae9edda062ad24bd92abadfa42a72fa03d886e24a00e27", 10411),
    ("salcapa-handwriting-ocr.js.gz", "static/salcapa-handwriting-ocr.js", "32058912bad07caa5d24b21db65cf63b6598a83494e0ca4a44301e75cd564bd1", "34a5da49ccd3d5f8b56acc42556d012718bc423e39830013f92f31cc1f927cf5", 7340),
)

for archive_name, target_name, archive_sha, target_sha, target_size in ARTIFACTS:
    compressed = (ROOT / "source_archives/development" / archive_name).read_bytes()
    if hashlib.sha256(compressed).hexdigest() != archive_sha:
        raise SystemExit(f"Invalid source artifact digest: {archive_name}")
    content = gzip.decompress(compressed)
    if len(content) != target_size or hashlib.sha256(content).hexdigest() != target_sha:
        raise SystemExit(f"Invalid reconstructed source: {target_name}")
    target = ROOT / target_name; target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(content)

print("SALCAPA_HANDWRITING_OCR_PROCESSING_RECONSTRUCTION_PASS")
