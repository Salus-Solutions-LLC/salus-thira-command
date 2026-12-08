import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest

PATH = Path(__file__).resolve().parents[1] / "tools/summarize_m365_acceptance.py"
spec = importlib.util.spec_from_file_location("receipt", PATH)
receipt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(receipt)
CONTEXT = dict(
    execution="salcapa-m365-acceptance-b48224-fictional",
    image="salcapadevb48224acr.azurecr.io/salcapa@sha256:" + "a" * 64,
    source_commit="b" * 40, run_id="36268799092", run_attempt="1",
)
CURRENT = (
    "M365_LIVE_GOVERNED_EXTRACTION_PASS drive_type=business source_subtree=pending "
    "file_count=7 nested=true max_file_bytes=104857600 live_families=text "
    "fixture_families=word,excel,powerpoint,pdf,image sample_bytes=137 sample_sha256="
    + "c" * 64
)
LEGACY = (
    "M365_LIVE_GOVERNED_EXTRACTION_PASS drive_type=business file_count=2 nested=true "
    "max_file_bytes=104857600 families=pdf sample_bytes=137 sample_sha256=" + "c" * 64
)


class ReceiptTests(unittest.TestCase):
    def valid(self, text=CURRENT, **changes):
        return receipt.summarize(text.encode(), **(CONTEXT | changes))

    def invalid(self, text=CURRENT, **changes):
        with self.assertRaises(receipt.InvalidReceipt):
            self.valid(text, **changes)

    def test_current_marker_and_context(self):
        result = self.valid()
        self.assertEqual(result["run_id"], 36268799092)
        self.assertEqual(result["reported_fixture_families"], sorted(receipt.FIXTURES))

    def test_azure_timestamp_prefix(self):
        self.assertEqual(self.valid("2026-09-26T20:22:15.123Z stdout F " + CURRENT)["result"], "pass")

    def test_legacy_does_not_invent_fixture_proof(self):
        self.assertIsNone(self.valid(LEGACY)["reported_fixture_families"])

    def test_missing_or_command_echo_is_not_a_result(self):
        for text in ("", "echo " + CURRENT, CURRENT[:-10]):
            self.invalid(text)

    def test_duplicate_markers_fail_even_if_identical(self):
        self.invalid(CURRENT + "\n" + CURRENT)

    def test_duplicate_or_unknown_fields_fail(self):
        for suffix in (" file_count=9", " secret=do-not-emit"):
            self.invalid(CURRENT + suffix)

    def test_numeric_and_boolean_tampering_fail(self):
        for before, after in (("file_count=7", "file_count=-1"), ("nested=true", "nested=false"),
                              ("sample_bytes=137", "sample_bytes=104857601")):
            self.invalid(CURRENT.replace(before, after))

    def test_incomplete_fixture_coverage_fails(self):
        self.invalid(CURRENT.replace("word,excel,powerpoint,pdf,image", "pdf"))

    def test_unknown_or_duplicate_family_fails(self):
        for value in ("payload", "pdf,pdf"):
            self.invalid(CURRENT.replace("live_families=text", "live_families=" + value))

    def test_no_live_family_remains_explicit(self):
        self.assertEqual(self.valid(CURRENT.replace("live_families=text", "live_families=none"))
                         ["reported_live_families"], [])

    def test_private_zone_or_digest_never_reflected(self):
        self.invalid(CURRENT.replace("source_subtree=pending", "source_subtree=private-client"))
        self.invalid(CURRENT.replace("c" * 64, "not-a-digest"))

    def test_binding_injection_fails(self):
        for changes in ({"execution": "unrelated"}, {"image": "latest"}, {"source_commit": "HEAD"},
                        {"run_attempt": "1\nINJECTED"}, {"run_id": "0"}):
            self.invalid(**changes)

    def test_input_bound_and_encoding(self):
        with self.assertRaises(receipt.InvalidReceipt):
            receipt.summarize(b"x" * (receipt.MAX_INPUT + 1), **CONTEXT)
        with self.assertRaises(receipt.InvalidReceipt):
            receipt.summarize(b"\xff", **CONTEXT)

    def test_summary_excludes_raw_noise_and_sample_hash(self):
        result = str(self.valid("password=PRIVATE_CONTENT\n" + CURRENT))
        for private in ("PRIVATE_CONTENT", "password", "c" * 64, "sample_sha256"):
            self.assertNotIn(private, result)

    def test_cli_reports_fixed_error_without_values(self):
        args = [sys.executable, "-B", str(PATH)]
        for name, value in CONTEXT.items():
            args.extend(["--" + name.replace("_", "-"), value])
        result = subprocess.run(args, input=(CURRENT + " secret=PRIVATE_CONTENT").encode(),
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr.strip(), b"M365_ACCEPTANCE_RESULT_MISSING_OR_INVALID")


if __name__ == "__main__":
    unittest.main()
