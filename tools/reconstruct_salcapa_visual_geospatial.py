#!/usr/bin/env python3
"""Reconstruct reviewed Issue #236 visual and geospatial sources."""

import gzip
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = (
    (
        ROOT / "source_archives/development/salcapa_visual_geospatial.py.gz",
        ROOT / "salcapa_visual_geospatial.py",
        "f4f3ec4f67ef8397a0ba1dbcaa31f5134a192f4acc74f4f6ce4267221ea792b8",
        "dae5416d401403b4f77bf4428428b811205a04bbbc8ac34b6691f5b866048a71",
        44110,
    ),
    (
        ROOT / "source_archives/development/salcapa_visual_geospatial_worker.py.gz",
        ROOT / "tools/salcapa_visual_geospatial_worker.py",
        "6323ab797d23ca3755ef337836b650ab96dd0317b60d40fa59ca06e388010ffe",
        "40f7215472c2f0e24021ccb67d0e4e47425d432ce0e00c462aad7af2eb1ac0b3",
        14053,
    ),
    (
        ROOT / "source_archives/development/ci_salcapa_visual_geospatial_smoke.py.gz",
        ROOT / "tools/ci_salcapa_visual_geospatial_smoke.py",
        "4cacf3778fc7fb43963b95cef1060b2a039f567450648796dd099314171b4468",
        "5a4c1b0344906ed74e31ee8b8db8f0fbec1712437ddbb7a4eca400ec79209506",
        11829,
    ),
    (
        ROOT / "source_archives/development/salcapa-visual-geospatial.js.gz",
        ROOT / "static/salcapa-visual-geospatial.js",
        "4804d8e0125c3d6e2311da615caa3ddc7c964916b2e8ed52c33891d22623fe84",
        "1cb2f024b4f7b9f7b9bf0438e4c2a956445693dbb96f5b8ea16b9967664bb051",
        10463,
    ),
    (
        ROOT / "source_archives/development/salcapa-visual-geospatial.css.gz",
        ROOT / "static/salcapa-visual-geospatial.css",
        "4a478e0c7712e1cbb3a68658bff40f38fd53c451e04fd03d18a2593c16a58ed7",
        "529a793278ef4d23adfe00611bb7b61e04a638b993a90aeb2f88bb81b1bfcc16",
        574,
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
print("SALCAPA_VISUAL_GEOSPATIAL_RECONSTRUCTION_PASS")
