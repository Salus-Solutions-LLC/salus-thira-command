"""Check the frozen reference survives native newline handling."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def test_reconstructed_snapshot_keeps_exact_bytes(tmp_path):
    root = Path(__file__).resolve().parents[1]
    archive = root / "source_archives" / "v3.43"
    manifest = json.loads((archive / "manifest.json").read_bytes())
    snapshot = json.loads((archive / "snapshot.json").read_bytes())
    dest = tmp_path / "reference"
    subprocess.run(
        [sys.executable, str(root / "tools" / "reconstruct_v343_source.py"),
         "--target", str(dest)],
        cwd=root, capture_output=True, check=True,
    )
    assert set(snapshot["files"]) == set(manifest["files"])
    for relative, meta in manifest["files"].items():
        actual = (dest / relative).read_bytes()
        assert actual == snapshot["files"][relative].encode("utf-8"), relative
        assert len(actual) == meta["target_size_bytes"], relative
        assert hashlib.sha256(actual).hexdigest() == meta["target_sha256"], relative
