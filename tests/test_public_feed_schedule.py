"""Synthetic tests only. No Azure calls or live collection."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch, Mock, call

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "tools"), *sys.path]):
    import activate_public_feed_schedule as s


class Timer(unittest.TestCase):
    def setUp(self):
        self.ctx = dict(identity="id", environment="dev", tag="trial", suffix="test")
        self.env = {s.FLAG: "1", "SALUS_FEED_TENANT": "7", "SALUS_PUBLIC_FEEDS": s.FEED_KEYS}

    def test_job_and_scope(self):
        job = s.spec(self.ctx, self.env)
        job["name"] = s.JOB
        config = job["properties"]["configuration"]
        self.assertEqual(config["triggerType"], "Schedule")
        self.assertEqual(config["scheduleTriggerConfig"], dict(cronExpression="*/5 * * * *",
                                                               parallelism=1, replicaCompletionCount=1))
        self.assertEqual(config["replicaRetryLimit"], 0)
        self.assertLess(config["replicaTimeout"], 300)
        with patch.object(s, "rest") as read:
            read.return_value = json.dumps(job)
            s.owned(self.ctx, self.env)
            with self.assertRaises(ValueError):
                s.owned(self.ctx, dict(self.env, SALUS_FEED_TENANT="8"))
            with self.assertRaises(ValueError):
                s.owned(dict(self.ctx, tag="other"), self.env)
            job["properties"]["template"]["containers"][0]["image"] = s.WORKER
            read.return_value = json.dumps(job)
            with self.assertRaises(ValueError):
                s.owned(self.ctx, self.env)

    def test_only_success_counts(self):
        with patch.object(s, "rest") as read:
            for status in ("Running", "Succeeded", "Failed"):
                read.return_value = json.dumps(dict(value=[dict(name=s.JOB + "-trial",
                                                                properties=dict(status=status))]))
                if status == "Failed":
                    with self.assertRaises(ValueError):
                        s.execution(self.ctx)
                else:
                    self.assertEqual(bool(s.execution(self.ctx)), status == "Succeeded")

    def test_worker_requires_all_keys(self):
        mock = SimpleNamespace(dashboard=Mock(), run_due=Mock())
        with patch.dict(sys.modules, {"app": Mock(), "salcapa_feeds": mock}), patch.dict("os.environ", self.env):
            mock.dashboard.return_value = {"rows": []}
            with self.assertRaises(SystemExit):
                exec(s.TASK, {})
            mock.run_due.assert_not_called()
            mock.dashboard.return_value = {"rows": [dict(key=k, allowed=True, revision=2)
                                                    for k in s.FEED_KEYS.split(",")]}
            exec(s.TASK, {})
            mock.run_due.assert_called_once()

    def test_no_switch_before_first_success(self):
        expected = ("original", self.env)
        for failed in (True, False):
            with patch.object(s, "context", return_value=self.ctx), patch.object(s, "state", return_value=expected), \
                    patch.object(s, "runtime"), patch.object(s, "check_jobs"), patch.object(s, "owned"), \
                    patch.object(s, "rest") as rest, patch.object(s, "verify_schedule") as wait, \
                    patch.object(s, "switch") as switch, patch.object(s, "ready") as ready, \
                    patch.object(s.time, "sleep"), patch.object(s, "command", return_value=b"[]"):
                if failed:
                    wait.side_effect = ValueError("failed")
                    with self.assertRaises(ValueError):
                        s.activate()
                    switch.assert_not_called()
                    self.assertEqual(rest.call_args, call(self.ctx, "", "delete"))
                else:
                    s.activate()
                    switch.assert_called_once_with(self.ctx, True)
                    self.assertEqual(rest.call_count, 1)
                ready.assert_called_once_with(self.ctx, expected, not failed)
