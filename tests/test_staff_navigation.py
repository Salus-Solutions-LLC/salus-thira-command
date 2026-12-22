"""Private destinations and staff navigation are available only in the intended workspace."""
from pathlib import Path
import unittest
import shutil
import subprocess


class StaffNavigationTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node required for the dashboard harness")
    def test_navigation(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", str(root / "tests" / "staff_navigation.cjs")], cwd=root, check=True, timeout=15)
