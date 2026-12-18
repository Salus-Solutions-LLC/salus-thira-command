"""Offline transfer, revision, and privacy regressions for the release guard."""
import hashlib
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import verify_v3295_alert_settings as guard


def sample():
    return [{"identity": "fixture"}, "environment",
            {"ingress": {"external": True}, "mode": "Single"},
            {"containers": [{"env": [{"name": "fixture", "value": "private-example"}], "cpu": 1}],
             "scale": {"minReplicas": 0}}, ["collector"], ["scanner"]]


class SafetyTests(unittest.TestCase):
    def test_original_fingerprint_and_extra_localization(self):
        baseline = guard.fingerprints(sample())
        self.assertEqual(baseline["complete"], hashlib.sha256(json.dumps(sample(), sort_keys=True).encode()).hexdigest())
        guard.compare_settings(baseline, guard.fingerprints(sample()))
        for group, path in (("app identity", [0, "identity"]), ("app identity", [1]),
                            ("routing", [2, "ingress", "external"]), ("app policy", [2, "mode"]),
                            ("app template", [3, "scale"]), ("app container", [3, "containers", 0, "cpu"]),
                            ("app settings", [3, "containers", 0, "env", 0, "value"]),
                            ("Wix intake", [4, 0]), ("scanner", [5, 0])):
            item = target = sample()
            for k in path[:-1]:
                target = target[k]
            target[path[-1]] = "do-not-log"
            with redirect_stdout(io.StringIO()) as out, self.assertRaisesRegex(ValueError, 'configuration changed'):
                guard.compare_settings(baseline, guard.fingerprints(item))
            self.assertEqual(out.getvalue().strip(), "Configuration change in " + group + ".")

    def test_no_partial_acceptance(self):
        baseline = guard.fingerprints(sample())
        for bad in ({},dict(baseline,complete='0'*64),dict(baseline,unknown='x')):
            with redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
                guard.compare_settings(bad,baseline)

    @staticmethod
    def observation(image, active, state="Succeeded"):
        return {"properties": {"latestRevisionName": "new", "latestReadyRevisionName": active,
                 "provisioningState": state, "template": {"containers": [{"image": image}]}}}

    def test_bounded_reads_during_rollback_only(self):
        old = self.observation(guard.ROLLBACK,"old")
        ready = self.observation(guard.ROLLBACK,"new")
        with patch.object(guard.time, 'sleep') as sleep, patch.object(guard,'az',side_effect=[old, ready]) as show:
            self.assertEqual(guard.observed_application("rollback"),ready)
            self.assertEqual(show.call_count,2)
            self.assertTrue(all(c.args == ("show", "-n", guard.APP) for c in show.call_args_list))
            sleep.assert_called_once_with(5)
        for app, calls in ((old,13),(self.observation("unexpected","new"),1),
                           (self.observation(guard.ROLLBACK,"old","Failed"),1)):
            with patch.object(guard.time,'sleep'), patch.object(guard,'az',return_value=app) as show:
                with self.assertRaisesRegex(ValueError, "active application revision"):
                    guard.observed_application("rollback")
                self.assertEqual(show.call_count,calls)
        for phase in ("preview","verify"):
            with patch.object(guard.time,'sleep') as sleep, patch.object(guard,'az',return_value=old):
                self.assertEqual(guard.observed_application(phase),old)
                sleep.assert_not_called()


if __name__ == '__main__':
    unittest.main()
