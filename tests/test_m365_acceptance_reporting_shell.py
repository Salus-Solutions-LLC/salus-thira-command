"""Run the actual changed workflow shell with inert producers, never Azure."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASH = os.environ.get("SALUS_TEST_BASH") or (
    shutil.which("bash") if os.name != "nt" else None
)
MARKER = (
    "M365_LIVE_GOVERNED_EXTRACTION_PASS drive_type=business source_subtree=pending "
    "file_count=7 nested=true max_file_bytes=104857600 live_families=text "
    "fixture_families=word,excel,powerpoint,pdf,image sample_bytes=137 sample_sha256="
    + "c" * 64
)


@unittest.skipUnless(BASH, "Bash is required for workflow-shell integration")
class ReportingShellTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.producer = Path(self.temp.name) / "producer.py"
        self.producer.write_text(
            "import sys\n"
            f"marker = {MARKER!r}\n"
            "mode = sys.argv[1]\n"
            "if mode == 'missing':\n print('PRIVATE_RAW')\n"
            "elif mode == 'duplicate':\n print(marker+'\\n'+marker)\n"
            "elif mode == 'oversized':\n print('x'*(1024*1024+100))\n"
            "else:\n print('PRIVATE_RAW'); print(marker)\n"
            "if mode == 'producer_failure':\n sys.exit(7)\n",
            encoding="utf-8",
        )
        workflow = (ROOT / ".github/workflows/azure-application-deploy.yml").read_text()
        start = workflow.index("          # A successful execution must also supply")
        end = workflow.index(
            '          {\n            echo "SALUS_M365_ACCEPTANCE_JOB=', start
        )
        self.block = "\n".join(line[10:] for line in workflow[start:end].splitlines())
        self.block = re.sub(r"\$\{\{[^\n]*?\}\}", "b"*40, self.block)
        self.workflow = workflow

    def run_shell(self, mode, block=None):
        script = (
            "set -euo pipefail\nset +o posix\n"
            'az() { "$TEST_PYTHON" "$MOCK_PRODUCER" "$MOCK_MODE"; }\n'
            'timeout() { shift; "$@"; }\n'
            'python() { "$TEST_PYTHON" "$@"; }\n'
        ) + (block if block is not None else self.block)
        # No tokens, Azure credentials or user cloud configuration are inherited.
        keep = {"PATH", "SYSTEMROOT", "SystemRoot", "WINDIR", "TEMP", "TMP", "HOME"}
        env = {key: value for key, value in os.environ.items() if key in keep}
        env.update({
            "TEST_PYTHON": str(Path(sys.executable)).replace("\\", "/"),
            "MOCK_PRODUCER": str(self.producer).replace("\\", "/"),
            "MOCK_MODE": mode, "RESOURCE_GROUP": "fictional-group",
            "JOB_NAME": "salcapa-m365-acceptance-b48224",
            "EXECUTION_NAME": "salcapa-m365-acceptance-b48224-fictional",
            "EXPECTED_IMAGE": "salcapadevb48224acr.azurecr.io/salcapa@sha256:" + "a"*64,
            "GITHUB_RUN_ID": "36268799092", "GITHUB_RUN_ATTEMPT": "1",
        })
        result = subprocess.run(
            [BASH, "--noprofile", "--norc", "-s"], input=script.encode(),
            capture_output=True, cwd=ROOT, env=env, timeout=15,
        )
        self.assertNotIn(b"PRIVATE_RAW", result.stdout + result.stderr)
        self.assertNotIn(b"c"*64, result.stdout + result.stderr)
        return result

    def test_valid_result_is_emitted(self):
        result = self.run_shell("valid")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.startswith(b"M365_ACCEPTANCE_RESULT="))

    def test_missing_result_fails_without_summary(self):
        result = self.run_shell("missing")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")

    def test_duplicate_results_fail_without_summary(self):
        result = self.run_shell("duplicate")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")

    def test_oversized_result_fails_without_summary(self):
        result = self.run_shell("oversized")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")

    def test_failed_producer_cannot_publish_a_pass(self):
        result = self.run_shell("producer_failure")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")

    def test_failure_branch_never_prints_raw_logs(self):
        start = self.workflow.index('            if [ "$STATUS" = "Failed" ]; then')
        end = self.workflow.index("            sleep 10", start)
        branch = "\n".join(line[10:] for line in self.workflow[start:end].splitlines())
        script = (
            "SUCCEEDED=false\nfor attempt in 1; do\nSTATUS=Failed\n"
            + branch + '\ndone\ntest "$SUCCEEDED" = "true"\n'
        )
        result = self.run_shell("valid", script)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(
            result.stderr.strip(),
            b"M365_ACCEPTANCE_EXECUTION_FAILED; inspect restricted execution logs.",
        )


if __name__ == "__main__":
    unittest.main()
