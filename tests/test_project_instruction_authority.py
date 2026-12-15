from pathlib import Path
import unittest


class ProjectInstructionAuthority(unittest.TestCase):
    def test_registered_instruction_source_is_present(self):
        root = Path(__file__).resolve().parents[1]
        name = "SALUS_PROJECT_INSTRUCTIONS.md"
        self.assertIn(f"`{name}`", (root / "APPROVED_ARTIFACTS.md").read_text(encoding="utf-8"))
        text = (root / name).read_text(encoding="utf-8").strip()
        self.assertTrue(text.startswith("Salus Solutions"))
        for term in ("SALUS_PROGRAM_CHARTER.md", "SALUS_CHAT_STARTUP_PROTOCOL.md",
                     "Protected Members", "OPM"):
            self.assertIn(term, text)
