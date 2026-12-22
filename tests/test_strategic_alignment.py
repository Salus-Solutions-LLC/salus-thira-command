'''Local checks of portfolio coverage, never evidence of operational acceptance.'''
import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def table(section):
    lines = [line for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.split("|")[1:-1]] for line in lines[2:]]


class StrategicAlignment(unittest.TestCase):
    def setUp(self):
        body = read("SALUS_DECISION_TO_PROOF_IMPLEMENTATION_CROSSWALK.md")
        first, rest = body.split("### Portfolio coverage and corrective work", 1)
        self.themes = table(first.split("### Countershift baseline", 1)[1].split("### Evidence already", 1)[0])
        self.rows = table(rest.split("### First internal application", 1)[0])

    def test_primary_product_lines_have_named_coverage(self):
        module = ast.parse(read("salcapa_commercial.py"))
        lines = next(ast.literal_eval(n.value) for n in module.body
                     if isinstance(n, ast.Assign) and any(
                         getattr(t, "id", None) == "PRODUCT_LINES" for t in n.targets))
        names = [row[0] for row in self.rows]
        self.assertTrue(lines)
        self.assertEqual(len(names), len(set(names)))
        self.assertFalse(set(lines) - set(names), "Review new commercial lines in the portfolio crosswalk")
        for row in self.rows:
            self.assertEqual(len(row), 4)
            self.assertTrue(all(row))

    def test_internal_and_customer_work_remain_visible(self):
        for term in ("Protection Advisor", "SalCAPA™", "Training", "Salus Insights",
                     "Marketing", "Wix", "Personnel", "Finance", "Microsoft 365",
                     "Azure", "AI,", "Backup", "Governance"):
            self.assertTrue(any(row[0].startswith(term) for row in self.rows), term)

    def test_six_themes_and_two_outcomes(self):
        self.assertEqual([row[0].split()[0] for row in self.themes], list("123456"))
        for row in self.themes:
            self.assertEqual(len(row), 3)
            self.assertTrue(all(row))
        form = read("SALUS_DECISION_RECORD_WORKSHEET.md")
        for term in ("Cyber themes only", "protection verified", "ordinary task repeated",
                     "Protection target", "Essential task target", "residual risk"):
            self.assertIn(term, form)

    def test_governance_links(self):
        for name in ("AGENTS", "SALUS_PROGRAM_CHARTER", "SALUS_DECISION_REGISTER",
                     "APPROVED_ARTIFACTS", "SALUS_CHAT_STARTUP_PROTOCOL", "CURRENT_HANDOFF",
                     "SALUS_RESEARCH_COVERAGE_AND_GAP_CLOSURE_STANDARD",
                     "SALUS_THREE_LEVEL_SERVICE_FRAMEWORK", "SALUS_DECISION_RECORD_WORKSHEET",
                     "SALUS_DECISION_TO_PROOF_IMPLEMENTATION_CROSSWALK"):
            self.assertIn("SALUS-ALIGN-001", read(name + ".md"), name)

    def test_countershift_scope(self):
        charter = read("SALUS_PROGRAM_CHARTER.md")
        self.assertIn("only to a material cyber exposure", charter)
        self.assertIn("without a Countershift checklist", charter)
        form = read("SALUS_DECISION_RECORD_WORKSHEET.md")
        self.assertIn("skip the cyber row", form)
        self.assertIn("Separate the noncyber portion", form)
        for name in ("SALUS_CHAT_STARTUP_PROTOCOL", "SALUS_THREE_LEVEL_SERVICE_FRAMEWORK"):
            self.assertNotIn("all six Countershift themes", read(name + ".md"))
        for row in self.rows:
            self.assertFalse(row[1][0].isdigit(), row[0])

    def test_coverage_boundaries(self):
        crosswalk = read("SALUS_DECISION_TO_PROOF_IMPLEMENTATION_CROSSWALK.md")
        self.assertIn("applicable cyber cases only", crosswalk)
        self.assertIn("no applicable cases without a percentage", crosswalk)
        self.assertIn("Do not infer a cyber incident", crosswalk)
