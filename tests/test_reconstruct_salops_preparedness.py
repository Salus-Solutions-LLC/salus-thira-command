import gzip
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path("tools/reconstruct_salops_preparedness.py")
ARCHIVES = Path("source_archives/development")


class SalOPSReconstructionTests(unittest.TestCase):
    def test_verified_fallback_does_not_replace_checked_out_backend(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            for relative in (SCRIPT, ARCHIVES / "salops_preparedness.py.gz",
                             ARCHIVES / "ci_salops_preparedness_smoke.py.gz"):
                (fixture / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, fixture / relative)

            def reconstruct():
                return subprocess.run([sys.executable, str(fixture / SCRIPT)],
                                      check=True, capture_output=True, text=True)

            # A compact checkout must still be able to recover a missing backend.
            backend = fixture / "salops_preparedness.py"
            reconstruct()
            self.assertEqual(backend.read_bytes(), gzip.decompress(
                (fixture / ARCHIVES / "salops_preparedness.py.gz").read_bytes()))

            # Both cold and cached builds must preserve current checkout bytes.
            checked_out = (ROOT / "salops_preparedness.py").read_bytes()
            self.assertIn(b"def record_protection_check", checked_out)
            backend.write_bytes(checked_out)
            for _ in range(2):
                self.assertIn("preserved checked-out salops_preparedness.py", reconstruct().stdout)
                self.assertEqual(backend.read_bytes(), checked_out)

            smoke = fixture / "tools/ci_salops_preparedness_smoke.py"
            self.assertEqual(smoke.read_bytes(), gzip.decompress(
                (fixture / ARCHIVES / "ci_salops_preparedness_smoke.py.gz").read_bytes()))
