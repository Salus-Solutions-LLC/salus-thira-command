"""Offline scope, rollback and asset checks for the FAA application and job switch."""
import ast
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "tools"), *sys.path]):
    import verify_faa_switch as switch


def app(active=False):
    env = {"SALUS_OBSERVATION_URGENT": "enabled", "SALUS_OBSERVATION_TENANT_ID": "91",
           "SALUS_STAFF_INTERNAL_ENABLED": "1", "SALUS_DISCOVERY_CAMPAIGN_ENABLED": "1"}
    env.update(SALUS_OBSERVATION_REVIEWER_IDS="27", SALUS_BOARD_MODE="read",
               SALUS_BOARD_TENANT_ID="91", SALUS_BOARD_REVIEWER_ID="27")
    env.update(SALUS_FEED_WORKER="1", SALUS_FEED_TENANT="91", SALUS_PUBLIC_FEEDS=switch.FEED_KEYS)
    return {"properties": {"latestRevisionName": switch.APP + "--faa101", "template": {"containers": [
        {"image": "candidate" if active else switch.BASE,
         "env": [{"name": k, "value": v} for k, v in env.items()]}]}}}


class FAAImageSwitch(unittest.TestCase):
    def test_sources_and_scope(self):
        tree = ast.parse(Path("priority_feeds.py").read_text(encoding="utf8"))
        feeds, = [n.value for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "FEEDS"]
        keys = [k.value for k in feeds.keys]
        self.assertEqual(len(keys), 11)
        self.assertEqual(keys, switch.FEED_KEYS.split(","))
        old, new = app(), app(True)
        def settings(resource, active):
            return switch.guarded(resource)["properties"]["template"]["containers"][0]["env"]
        self.assertEqual(settings(old, False), settings(new, True))
        incomplete = app()
        incomplete["properties"]["template"]["containers"][0]["env"].pop()
        with self.assertRaises(ValueError):
            settings(incomplete, False)
        for name in ("SALUS_BOARD_MODE", "SALUS_CONTACT_ACCOUNTS", "SALUS_CONTACTS_ENABLED",
                     "SALUS_DISCOVERY_CAMPAIGN_ENABLED",
                     "SALUS_FEED_WORKER", "SALUS_PUBLIC_FEEDS", "SALUS_FEED_TENANT"):
            trial = app(True)
            trial["properties"]["template"]["containers"][0]["env"].append({"name":name, "value":"1"})
            with self.assertRaises(ValueError):
                settings(trial, True)
        trial = app(True)
        trial["properties"]["template"]["containers"][0]["env"][-2]["value"] = "92"
        with self.assertRaises(ValueError):
            settings(trial, True)

    @patch.dict("os.environ", GITHUB_RUN_ID="101")
    @patch.object(switch, "check_reader")
    def test_exact_switch_and_rollback(self, reader):
        with patch.object(switch,"command") as invoke, patch.object(switch,"read_azure",return_value=app()) as read, \
                patch.object(switch,"application_settings",return_value=([],{"SALUS_OBSERVATION_TENANT_ID":"91"})):
            switch.set_image("candidate",switch.BASE)
            args = invoke.call_args.args
            self.assertNotIn("--set-env-vars", args)
            self.assertIn("faa101", args)
            with self.assertRaises(ValueError):
                switch.set_image(switch.BASE,"candidate")
            wrong = app(True)
            wrong["properties"]["latestRevisionName"] = switch.APP + "--other"
            read.return_value = wrong
            with self.assertRaises(ValueError):
                switch.set_image(switch.BASE,"candidate")
            read.return_value = app(True)
            switch.set_image(switch.BASE,"candidate")
            self.assertNotIn("--remove-env-vars",invoke.call_args.args)
            self.assertEqual(invoke.call_count,2)

    def test_unsigned_boundaries(self):
        for promoted in (True,False):
            requests=[]
            def fetch(path,status=200):
                requests.append((path,status))
                if path=="/protection-advisor/embed":
                    return b'id="privateDecisionCheck" id="decisionAfterReview"'
                return b'"' + path.encode() + b'"'
            def from_disk(path,status=200):
                if path == "/":
                    return b" ".join(b'"'+p.encode()+b'"' for p in urls)
                if path.startswith("/static/"):
                    return b"asset"
                return fetch(path,status)
            urls = ["/static/"+a+"?v="+v for a,v in [
                ("app.js","3.307"), ("observation-alert.js","3"),
                ("observation-alert.css","2"), ("discovery-manager.css","3.308"),
                ("discovery-manager.js","3.308"), ("level1a-member.js","3.305"),
                ("level1a-staff.js","3.305"), ("role-home.js","3.307"), ("public-feeds.js","3.307"),
                ("public-feeds.css","3.307"), ("work-contacts.js","3.309"), ("work-contacts.css","3.306")]]
            with patch.object(switch,"check_jobs"), patch.object(switch,"runtime"), patch.object(switch,"get",side_effect=from_disk), \
                    patch.object(Path,"read_bytes",return_value=b"asset"):
                switch.public_checks(promoted)
            self.assertIn(("/api/admin/public-feeds",401), requests)
            self.assertIn(("/api/salcapa/work-contacts",405), requests)

    def test_release_and_recovery(self):
        import os
        from tempfile import TemporaryDirectory
        from unittest.mock import call
        for rollback in (False, True):
            with TemporaryDirectory() as folder, patch.dict(os.environ, RUNNER_TEMP=folder, GITHUB_RUN_ID="trial"), \
                    patch.object(switch,"identities",return_value="candidate"), \
                    patch.object(switch,"check_jobs"), patch.object(switch,"runtime"), patch.object(switch,"public_checks") as public, \
                    patch.object(switch,"snapshot",return_value="baseline"), \
                    patch.object(switch,"wait_for_web"), patch.object(switch,"move_reader") as job, patch.object(switch,"command",return_value=b"candidate"), patch.object(switch,"set_image") as write, patch.object(switch,"read_azure",return_value=app(True)):
                switch.main("rollback")
                write.assert_not_called()
                switch.main("promote")
                if rollback:
                    public.side_effect = ValueError("asset mismatch")
                    with self.assertRaises(ValueError):
                        switch.main("verify")
                    public.side_effect = None
                    switch.main("rollback")
                    self.assertEqual(write.call_args_list,[call("candidate",switch.BASE),call(switch.BASE,"candidate")])
                else:
                    switch.main("verify")
                    write.assert_called_once_with("candidate",switch.BASE)
                moves = [call(switch.feeds.IMAGE, "candidate")]
                if rollback:
                    moves.append(call("candidate", switch.feeds.IMAGE))
                self.assertEqual(job.call_args_list, moves)
                for action in ("promote","rollback","verify"):
                    with self.assertRaises(ValueError):
                        switch.main(action)

    def test_other_image_blocks_switch(self):
        with patch.object(switch,"command") as write, patch.object(switch,"read_azure",return_value=app(True)):
            with self.assertRaises(ValueError):
                switch.set_image("candidate",switch.BASE)
            write.assert_not_called()

    def test_job_inventory(self):
        import json
        rows = [{"name": switch.APP + suffix, "keys": []} for suffix in switch.SCHEDULES]
        rows.append({"name": switch.feeds.JOB, "keys": ["SALUS_FEED_WORKER"]})
        with patch.object(switch, "command") as listing:
            listing.return_value = json.dumps(rows)
            switch.check_jobs()
            for bad in [rows[:-1], rows + [rows[-1]], rows + [{"name": "other", "keys": ["SALUS_FEED_WORKER"]}]]:
                listing.return_value = json.dumps(bad)
                with self.assertRaises(ValueError):
                    switch.check_jobs()

    def test_worker_permission_required(self):
        for value in ("0", None):
            resource = app()
            entries = resource["properties"]["template"]["containers"][0]["env"]
            flag = next(e for e in entries if e["name"] == switch.feeds.FLAG)
            if value is None:
                entries.remove(flag)
            else:
                flag["value"] = value
            with self.assertRaises(ValueError):
                switch.guarded(resource)

    @patch.dict("os.environ", AZURE_SUBSCRIPTION_ID="test")
    def test_exact_reader(self):
        import json
        feeds = switch.feeds
        with patch.object(feeds, "job_settings", return_value={"sample": "1"}), patch.object(feeds, "rest") as read:
            def fixture(ctx):
                job = feeds.spec(ctx, {"sample": "1"})
                job["name"] = feeds.JOB
                job["properties"]["provisioningState"] = "Succeeded"
                self.assertEqual(ctx["tag"], "feeds-50583079700")
                return job
            read.side_effect = lambda ctx: json.dumps(fixture(ctx))
            scope = {"SALUS_OBSERVATION_TENANT_ID": "91"}
            switch.check_reader(app(), scope, feeds.IMAGE)
            for field in ("owner", "image", "trigger", "retry"):
                def changed(ctx):
                    job = fixture(ctx)
                    props = job["properties"]
                    if field == "owner":
                        job["tags"]["salusRun"] = "other"
                    elif field == "image":
                        props["template"]["containers"][0]["image"] = "other"
                    elif field == "trigger":
                        props["configuration"]["scheduleTriggerConfig"] = {}
                    else:
                        props["configuration"]["replicaRetryLimit"] = 1
                    return json.dumps(job)
                read.side_effect = changed
                with self.assertRaises(ValueError):
                    switch.check_reader(app(), scope, feeds.IMAGE)

    @patch.dict("os.environ", GITHUB_RUN_ID="101", IMAGE_DIGEST="candidate")
    def test_change_only_reader_image(self):
        old = switch.feeds.IMAGE
        with patch.object(switch, "application_settings", return_value=([], {})), patch.object(
                switch, "read_azure", return_value=app(True)), patch.object(
                switch, "check_reader") as check, patch.object(switch, "command") as write:
            for a,b in [(old,"candidate"),("candidate",old)]:
                switch.move_reader(a,b)
                self.assertEqual(check.call_args_list[-2].args[-1], a)
                self.assertEqual(check.call_args_list[-1].args[-1], b)
                self.assertIn(switch.feeds.JOB, write.call_args.args)
                self.assertEqual(write.call_args.args[write.call_args.args.index("--image")+1], b)
            with self.assertRaises(ValueError):
                switch.move_reader(old, "other")
            self.assertEqual(write.call_count, 2)

    @patch.dict("os.environ", GITHUB_RUN_ID="101")
    def test_wait_for_own_ready_revision(self):
        old, new = app(True), app(True)
        for row in [old, new]:
            row["properties"].update(provisioningState="Succeeded", latestReadyRevisionName="prior")
        new["properties"]["latestReadyRevisionName"] = new["properties"]["latestRevisionName"]
        with patch.object(switch, "runtime") as verify, patch.object(switch.time, "sleep") as wait, patch.object(
                switch, "read_azure", side_effect=[old, new, app(False)]):
            switch.wait_for_web("candidate")
            wait.assert_called_once_with(5)
            verify.assert_called_once_with("3.310")
            with self.assertRaises(ValueError):
                switch.wait_for_web("candidate")

    def test_read_only_board_preserved(self):
        for key, value in [("SALUS_BOARD_MODE", "write"), ("SALUS_BOARD_TENANT_ID", "92"),
                           ("SALUS_BOARD_REVIEWER_ID", "28")]:
            trial = app()
            env = trial["properties"]["template"]["containers"][0]["env"]
            next(e for e in env if e["name"] == key)["value"] = value
            with self.assertRaises(ValueError):
                switch.guarded(trial)
