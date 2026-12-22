#!/usr/bin/env python3
"""Reconstruct reviewed selected-page PDF rendering sources."""

import gzip
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = (
    ("salcapa_pdf_page_rendering.py.gz", "salcapa_pdf_page_rendering.py", "4c69ac803b254a06a89e8e4653215a43ab371b69588940f284ba1fc971ce7902", "e25a8bbe8775fc71c69e5605beea2ad9c683106c7ecae5c8e3e85893b52136dd", 42086),
    ("salcapa_pdf_render_worker.py.gz", "tools/salcapa_pdf_render_worker.py", "a0502c92a46e31d23c2b38543f74b12f4a5f7447ebfdb6c7a7993e8c4fc3aa85", "9ddb8315b379c83ac6b55ddabc45f4771894b8ebfbb45ae6b80a09499d5f0a66", 9579),
    ("ci_salcapa_pdf_page_rendering_smoke.py.gz", "tools/ci_salcapa_pdf_page_rendering_smoke.py", "11614fba85f821ede936e478dea6140f0e751c7f0d4828f8e22ed0f688258a76", "4eef8ae3e09f6ceb1c8849a9b17c69c01e8c1559c5ea56b806f3393b2c530e93", 16753),
)

for archive_name, target_name, archive_sha, target_sha, target_size in ARTIFACTS:
    compressed = (ROOT / "source_archives/development" / archive_name).read_bytes()
    if hashlib.sha256(compressed).hexdigest() != archive_sha:
        raise SystemExit(f"Invalid source artifact digest: {archive_name}")
    content = gzip.decompress(compressed)
    if len(content) != target_size or hashlib.sha256(content).hexdigest() != target_sha:
        raise SystemExit(f"Invalid reconstructed source: {target_name}")
    target = ROOT / target_name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)

print("SALCAPA_PDF_PAGE_RENDERING_RECONSTRUCTION_PASS")
