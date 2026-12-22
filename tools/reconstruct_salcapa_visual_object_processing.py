#!/usr/bin/env python3
"""Reconstruct reviewed v3.108 visual object-processing sources."""

import gzip
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = (
    ("salcapa_visual_object_processing.py.gz", "salcapa_visual_object_processing.py", "72ad3a3bdefd6639881829702dfd19ddbbb94bc58ebf6b4e94dc70440376ffb6", "a98e4152f817691f2899fe59cf738c95211ede92c70d2056de85d1c0fdc1e46d", 27039),
    ("salcapa_visual_object_worker.py.gz", "tools/salcapa_visual_object_worker.py", "b3ee4fbd2afeaba429b233187176b851a8237b0f73a2092cb604b9828404fc15", "0e242cffa7aad9bfb8aef6b14ad42f90af3e159453291aec77fc845a584896b3", 7226),
    ("ci_salcapa_visual_object_processing_smoke.py.gz", "tools/ci_salcapa_visual_object_processing_smoke.py", "da2a85569507a884fa2da54f52623697630a57ca262f156b8a451d7bb6426964", "4d7cd3bea6d5724ace813671e2a55d135ee121a72b24b8c43cf51ce2f53b2fa7", 8039),
    ("salcapa-visual-object-ui.js.gz", "static/salcapa-visual-geospatial.js", "451ca84d65963aaeb12ade8f256f554b7058e1a423a424cf355b0c483eac9bee", "1f63fc2cd0eee4668165e1c9ceb7070835efd00a77018763b9f5af0f5e7688ad", 14932),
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

print("SALCAPA_VISUAL_OBJECT_PROCESSING_RECONSTRUCTION_PASS")
