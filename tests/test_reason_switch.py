"""Exercise the release guard without cloud access or real accounts."""
import copy
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "tools"), *sys.path]):
    import verify_reason_switch as switch
    import restricted_signin327 as restricted
    import verify_v3295_alert_settings as design


class ReasonSwitch(unittest.TestCase):
    def setUp(self):
        self.suffix = switch.MARK + "101"
        self.owner = switch.APP + "--" + self.suffix
        self.app = {"name": switch.APP, "identity": {"type": "UserAssigned"},
                    "properties": {"latestRevisionName": switch.PRIOR, "configuration": {"test": True},
                                   "managedEnvironmentId": "sample", "template": {
                                       "revisionSuffix": "old", "scale": {"minReplicas": 0},
                                       "containers": [{"env": [{"name": "SALUS_BOARD_MODE", "value": "review"}],
                                                       "image": switch.BASE}]}}}
        self.after = copy.deepcopy(self.app)
        p = self.after["properties"]
        p["latestRevisionName"] = self.owner
        p["template"]["revisionSuffix"] = self.suffix
        p["template"]["containers"][0]["image"] = switch.IMAGE
        self.baseline = {"app": switch.controls(self.app, switch.PRIOR, switch.BASE),
                         "review_and_jobs": "stable"}

    def test_only_image_and_suffix_change(self):
        with patch.object(switch.practice, "snapshot", return_value="stable") as inspect:
            self.assertEqual(switch.snapshot(self.after, self.owner, switch.IMAGE), self.baseline)
            self.assertEqual(inspect.call_args.args[1:], (self.owner, switch.practice.IMAGE))
            self.assertEqual(self.after["properties"]["template"]["containers"][0]["image"], switch.IMAGE)
        with self.assertRaises(ValueError):
            switch.controls(self.after, self.owner, switch.BASE)

    def test_exact_switch_and_owned_reversal(self):
        with patch.object(switch, "read_azure", side_effect=[self.app, self.after]), \
                patch.object(switch.practice, "snapshot", return_value="stable"), \
                patch.object(switch.previous, "command") as command:
            switch.change(self.suffix, self.baseline)
            switch.change(self.suffix, self.baseline, True)
            self.assertEqual(command.call_count, 2)
            for call, image, label in zip(command.call_args_list, (switch.IMAGE, switch.BASE),
                                          (self.suffix, self.suffix + "off")):
                self.assertEqual(call.args, ("az", "containerapp", "update", "--resource-group",
                                              switch.RESOURCE_GROUP, "--name", switch.APP, "--image", image,
                                              "--revision-suffix", label, "--only-show-errors", "--output", "none"))

    def test_reject_drift_or_other_owner(self):
        for key in ("identity", "managedEnvironmentId", "configuration", "scale", "env",
                    "latestRevisionName", "image"):
            row = copy.deepcopy(self.after)
            p = row["properties"]
            template = p["template"]
            for item in (row, p, template, template["containers"][0]):
                if key in item:
                    item[key] = "unexpected"
                    break
            with self.subTest(key=key), patch.object(switch, "read_azure", return_value=row), \
                    patch.object(switch.previous, "command") as command:
                with self.assertRaises(ValueError):
                    switch.change(self.suffix, self.baseline, True)
                command.assert_not_called()

    def test_changed_job_stops_before_switch(self):
        with patch.object(switch, "read_azure", return_value=self.app), \
                patch.object(switch.practice, "snapshot", return_value="drift"), \
                patch.object(switch.previous, "command") as command:
            with self.assertRaises(ValueError):
                switch.change(self.suffix, self.baseline)
            command.assert_not_called()

    def test_no_replay_or_unowned_rollback(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"RUNNER_TEMP": folder}), \
                patch.object(switch, "identities", return_value=self.suffix), \
                patch.object(switch, "prior_evidence") as evidence, patch.object(switch, "change") as update:
            switch.main("rollback")
            Path(folder, "v3324-first-switch.closed" if switch.MAP_SWITCH else "v3323-first-switch.closed" if switch.TRIAGE_SWITCH else "v3318-first-switch.closed").touch()
            for phase in ("promote", "verify", "rollback"):
                with self.assertRaises(ValueError):
                    switch.main(phase)
            evidence.assert_not_called()
            update.assert_not_called()

    def test_wrong_attempt_stops(self):
        with patch.dict(os.environ, {"GITHUB_RUN_ID": "101", "GITHUB_RUN_ATTEMPT": "2"}):
            with self.assertRaises(ValueError):
                switch.identities()


class PublicReadTests(unittest.TestCase):
    def test_transient_read_rechecks_same_path_with_budget_shared_across_paths(self):
        err = switch.subprocess.CalledProcessError(28, "curl")
        with patch.object(switch.previous, "get", side_effect=[err, b"ok", err, b"ready", err]) as read, \
                patch.object(switch.time, "sleep") as pause:
            get = switch.public_reader()
            self.assertEqual(get("/api/system/mode"), b"ok")
            self.assertEqual(get("/health/ready"), b"ready")
            with self.assertRaises(switch.subprocess.CalledProcessError):
                get("/api/admin/discovery/board-requests/alert", 401)
            self.assertEqual(pause.call_count, 2)
            self.assertEqual([call.args for call in read.call_args_list],
                             [("/api/system/mode", 200)] * 2 + [("/health/ready", 200)] * 2 +
                             [("/api/admin/discovery/board-requests/alert", 401)])

    def test_certificate_and_boundary_failures_never_retry(self):
        for error in [switch.subprocess.CalledProcessError(60, "curl"), ValueError("status")]:
            with patch.object(switch.previous, "get", side_effect=error) as read:
                with self.assertRaises(type(error)):
                    switch.public_reader()("/health/ready")
                read.assert_called_once_with("/health/ready", 200)

    def test_runtime_drift_stops_before_change(self):
        import json
        safe = dict(version="3.323" if switch.MAP_SWITCH else "3.318" if switch.TRIAGE_SWITCH else "3.316", auth_mode="oidc", restore_enabled=False, level1a_purchase_available=False)
        for field, bad in (("version", "3.315"), ("auth_mode", "prototype"),
                           ("restore_enabled", True), ("level1a_purchase_available", True), ("ready", False)):
            mode = dict(safe)
            if field != "ready":
                mode[field] = bad
            data = [json.dumps(mode).encode(), json.dumps({"ready": field != "ready"}).encode()]
            with self.subTest(field=field), patch.object(switch.previous, "get", side_effect=data), \
                    patch.object(switch, "change") as change:
                with self.assertRaises(ValueError):
                    switch.public_checks(False)
                change.assert_not_called()


class MappingAssets(unittest.TestCase):
    def test_map_cache_and_bytes_required_for_promotion_only(self):
        import json
        for promoted, fault in [(False, None), (True, None), (True, "missing"),
                                (True, "bytes"), (True, "land"), (True, "cache")]:
            version = "3.324" if promoted else "3.323"
            assets = {"app.js": version, "board-alert.js": "3", "observation-alert.js": "3",
                      "observation-alert.css": "2", "discovery-manager.css": "boards2",
                      "discovery-manager.js": "boards6" if promoted else "boards5",
                      "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
                      "public-feeds.js": "geo1" if promoted else "3.307",
                      "public-feeds.css": "3.307", "role-home.js": "3.307",
                      "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
            if promoted:
                assets.update({"cop-geography.js": "geo1", "cop-geography.css": "geo1",
                               "cop-public-maps.js": "geo1"})
            if fault == "missing":
                del assets["cop-public-maps.js"]
            if fault == "cache":
                assets["cop-geography.css"] = "old"
            root = "".join(f'"/static/{key}?v={value}"' for key, value in assets.items()).encode()

            def read(path, status=200):
                if path.startswith("/static/"):
                    if fault == "land" and path == "/static/cop-land.svg":
                        return b"wrong map"
                    if fault == "bytes" and path.startswith("/static/cop-geography.js?"):
                        return b"unexpected"
                    return b"expected"
                if path in ("/", "/?view=board-requests"):
                    return root
                if path == "/api/system/mode":
                    return json.dumps(dict(version=version, auth_mode="oidc", restore_enabled=False,
                                           level1a_purchase_available=False)).encode()
                if path == "/health/ready":
                    return b'{"ready":true}'
                if path == "/protection-advisor/embed":
                    return b'id="privateDecisionCheck" id="decisionAfterReview"'
                self.assertIn(status, (401, 404, 405))

            with self.subTest(promoted=promoted, fault=fault), patch.object(switch, "MAP_SWITCH", True), \
                    patch.object(switch, "TRIAGE_SWITCH", True), patch.object(switch, "public_reader", return_value=read), \
                    patch.object(Path, "read_bytes", return_value=b"expected"):
                if fault:
                    with self.assertRaises(ValueError):
                        switch.public_checks(promoted)
                else:
                    switch.public_checks(promoted)


class ShortcutAssets(unittest.TestCase):
    def test_shortcut_and_map_on_both_releases(self):
        import json
        for promoted, fault in [(False, None), (False, "cache"), (True, None), (True, "missing"),
                                (True, "bytes"), (True, "land"), (True, "cache")]:
            version = "3.325" if promoted else "3.324"
            assets = {"app.js": version, "board-alert.js": "3", "observation-alert.js": "3",
                      "observation-alert.css": "2", "discovery-manager.css": "boards2",
                      "discovery-manager.js": "boards6",
                      "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
                      "public-feeds.js": "geo1",
                      "public-feeds.css": "3.307", "role-home.js": "3.307-cop1" if promoted else "3.307",
                      "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
            assets.update({"cop-geography.js": "geo1", "cop-geography.css": "geo1",
                               "cop-public-maps.js": "geo1"})
            if fault == "missing":
                del assets["cop-public-maps.js"]
            if fault == "cache":
                assets["role-home.js"] = "old"
            root = "".join(f'"/static/{key}?v={value}"' for key, value in assets.items()).encode()

            def read(path, status=200):
                if path.startswith("/static/"):
                    if fault == "land" and path == "/static/cop-land.svg":
                        return b"wrong map"
                    if fault == "bytes" and path.startswith("/static/cop-geography.js?"):
                        return b"unexpected"
                    return b"expected"
                if path in ("/", "/?view=board-requests"):
                    return root
                if path == "/api/system/mode":
                    return json.dumps(dict(version=version, auth_mode="oidc", restore_enabled=False,
                                           level1a_purchase_available=False)).encode()
                if path == "/health/ready":
                    return b'{"ready":true}'
                if path == "/protection-advisor/embed":
                    return b'id="privateDecisionCheck" id="decisionAfterReview"'
                self.assertIn(status, (401, 404, 405))

            with self.subTest(promoted=promoted, fault=fault), patch.object(switch, "SHORTCUT_SWITCH", True), \
                    patch.object(switch, "MAP_SWITCH", True), \
                    patch.object(switch, "TRIAGE_SWITCH", True), patch.object(switch, "public_reader", return_value=read), \
                    patch.object(Path, "read_bytes", return_value=b"expected"):
                if fault:
                    with self.assertRaises(ValueError):
                        switch.public_checks(promoted)
                else:
                    switch.public_checks(promoted)


class LocationAssets(unittest.TestCase):
    def test_location_and_map_on_both_releases(self):
        import json
        for promoted, fault in [(False, None), (False, "cache"), (True, None), (True, "missing"),
                                (True, "bytes"), (True, "land"), (True, "cache")]:
            version = "3.326" if promoted else "3.325"
            assets = {"app.js": version, "board-alert.js": "3", "observation-alert.js": "3",
                      "observation-alert.css": "2", "discovery-manager.css": "boards2",
                      "discovery-manager.js": "boards6",
                      "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
                      "public-feeds.js": "geo1",
                      "public-feeds.css": "3.307", "role-home.js": "3.307-cop1",
                      "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
            assets.update({"cop-geography.js": "geo2" if promoted else "geo1", "cop-geography.css": "geo1",
                               "cop-public-maps.js": "geo1"})
            if fault == "missing":
                del assets["cop-public-maps.js"]
            if fault == "cache":
                assets["cop-geography.js"] = "old"
            root = "".join(f'"/static/{key}?v={value}"' for key, value in assets.items()).encode()

            def read(path, status=200):
                if path.startswith("/static/"):
                    if fault == "land" and path == "/static/cop-land.svg":
                        return b"wrong map"
                    if fault == "bytes" and path.startswith("/static/cop-geography.js?"):
                        return b"unexpected"
                    return b"expected"
                if path in ("/", "/?view=board-requests"):
                    return root
                if path == "/api/system/mode":
                    return json.dumps(dict(version=version, auth_mode="oidc", restore_enabled=False,
                                           level1a_purchase_available=False)).encode()
                if path == "/health/ready":
                    return b'{"ready":true}'
                if path == "/protection-advisor/embed":
                    return b'id="privateDecisionCheck" id="decisionAfterReview"'
                self.assertIn(status, (401, 404, 405))

            with self.subTest(promoted=promoted, fault=fault), patch.object(switch, "LOCATION_SWITCH", True), patch.object(switch, "SHORTCUT_SWITCH", True), \
                    patch.object(switch, "MAP_SWITCH", True), \
                    patch.object(switch, "TRIAGE_SWITCH", True), patch.object(switch, "public_reader", return_value=read), \
                    patch.object(Path, "read_bytes", return_value=b"expected"):
                if fault:
                    with self.assertRaises(ValueError):
                        switch.public_checks(promoted)
                else:
                    switch.public_checks(promoted)


class WorkflowAssets(unittest.TestCase):
    def test_workflow_and_map_on_both_releases(self):
        import json
        for promoted, fault in [(False, None), (False, "cache"), (True, None), (True, "missing"),
                                (True, "bytes"), (True, "land"), (True, "cache")]:
            version = "3.327" if promoted else "3.326"
            assets = {"app.js": version, "board-alert.js": "3", "observation-alert.js": "3",
                      "observation-alert.css": "2", "discovery-manager.css": "boards2",
                      "discovery-manager.js": "boards6",
                      "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
                      "public-feeds.js": "geo1",
                      "public-feeds.css": "3.307", "role-home.js": "3.307-cop1",
                      "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
            assets.update({"cop-geography.js": "geo2", "cop-geography.css": "geo1",
                               "cop-public-maps.js": "geo1"})
            assets["role-home.css"] = "3.292"
            if promoted:
                for asset in ("role-home.js", "role-home.css", "level1a-member.js", "observation-alert.js"):
                    assets[asset] = "3.327"
            if fault == "missing":
                del assets["cop-public-maps.js"]
            if fault == "cache":
                assets["role-home.js"] = "old"
            root = "".join(f'"/static/{key}?v={value}"' for key, value in assets.items()).encode() + b'"/static/guidance.js"'

            def read(path, status=200):
                if path.startswith("/static/"):
                    if fault == "land" and path == "/static/cop-land.svg":
                        return b"wrong map"
                    if fault == "bytes" and path.startswith("/static/cop-geography.js?"):
                        return b"unexpected"
                    return b"expected"
                if path in ("/", "/?view=board-requests"):
                    return root
                if path == "/api/system/mode":
                    return json.dumps(dict(version=version, auth_mode="oidc", restore_enabled=False,
                                           level1a_purchase_available=False)).encode()
                if path == "/health/ready":
                    return b'{"ready":true}'
                if path == "/protection-advisor/embed":
                    return b'id="privateDecisionCheck" id="decisionAfterReview"'
                self.assertIn(status, (401, 404, 405))

            with self.subTest(promoted=promoted, fault=fault), patch.object(switch, "WORKFLOW_SWITCH", True), patch.object(switch, "LOCATION_SWITCH", True), patch.object(switch, "SHORTCUT_SWITCH", True), \
                    patch.object(switch, "MAP_SWITCH", True), \
                    patch.object(switch, "TRIAGE_SWITCH", True), patch.object(switch, "public_reader", return_value=read), \
                    patch.object(Path, "read_bytes", return_value=b"expected"):
                if fault:
                    with self.assertRaises(ValueError):
                        switch.public_checks(promoted)
                else:
                    switch.public_checks(promoted)


class ConnectedAssets(unittest.TestCase):
    def test_connected_review_and_map_on_both_releases(self):
        import json
        for stage in range(14):
            timing, graphics, returning, results, recovery, library, scope, entry, menu, requests, flywheel, research, calendar = (stage >= i for i in range(1, 14))
            cases = [(False, None), (False, "cache"), (True, None), (True, "missing"),
                                    (True, "bytes"), (True, "land"), (True, "cache")]
            if graphics:
                cases.extend([(False, "salcapa"), (True, "salcapa"), (True, "salintel"),
                              (True, "salthira"), (True, "salops"), (True, "help")])
            if returning:
                cases.extend([(True, "nav"), (False, "salops"), (False, "help")])
            if recovery:
                cases.extend([(False, "app"), (True, "app"), (True, "script"), (False, "script")])
            if library:
                cases.extend([(True, "program"), (True, "library"), (True, "board")])
            if scope:
                cases.extend([(state, fault) for state in (True, False)
                              for fault in ("scope-style", "screen-links", "scope-file")])
            if entry:
                cases.extend([(state, fault) for state in (True, False)
                              for fault in ("entry-style", "entry-file", "guidance")])
                cases.extend([(True, "consent"), (True, "optional"), (True, "accessible")])
            if menu:
                cases.extend([(state, fault) for state in (True, False)
                              for fault in ("menu-js", "menu-css", "drawer-file", "menu-file", "role-file")])
            if requests:
                cases.extend([(state, fault) for state in (True, False)
                              for fault in ("request-alias", "request-css", "request-file", "double-link", "double-style")])
            if flywheel:
                cases.extend([(state, fault) for state in (True, False)
                              for fault in ("room-cache", "team-file", "duplicate-room", "guest-file")])
            for promoted, fault in cases:
                version = ("3.331" if promoted else "3.330") if timing else "3.330" if promoted else "3.328"
                if graphics:
                    version = "3.332" if promoted else "3.331"
                if returning:
                    version = "3.333" if promoted else "3.332"
                if results:
                    version = "3.334" if promoted else "3.333"
                if recovery:
                    version = "3.335" if promoted else "3.334"
                if library:
                    version = "3.336" if promoted else "3.335"
                if scope:
                    version = "3.337" if promoted else "3.336"
                if entry:
                    version = "3.338" if promoted else "3.337"
                if menu:
                    version = "3.339" if promoted else "3.338"
                if requests:
                    version = "3.340" if promoted else "3.339"
                if flywheel:
                    version = "3.341" if promoted else "3.340"
                if research:
                    version = "3.342" if promoted else "3.341"
                if calendar:
                    version = "3.343" if promoted else "3.342"
                assets = {"app.js": version, "board-alert.js": "3", "observation-alert.js": "3",
                          "observation-alert.css": "2", "discovery-manager.css": "boards2",
                          "discovery-manager.js": "boards6",
                          "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
                          "public-feeds.js": "geo1",
                          "public-feeds.css": "3.307", "role-home.js": "3.307-cop1",
                          "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
                assets.update({"cop-geography.js": "geo2", "cop-geography.css": "geo1",
                                   "cop-public-maps.js": "geo1"})
                assets["role-home.css"] = "3.292"
                for asset in ("role-home.js", "role-home.css", "level1a-member.js", "observation-alert.js"):
                    assets[asset] = version
                if promoted or timing:
                    assets.update({"app.js": "quality2", "role-home.js": "quality1", "role-home.css": "3.329",
                                   "level1a-member.js": "3.328", "observation-alert.js": "3.328",
                                   "quality-index.js": "quality2", "quality-index.css": "", "readability.css": "3.329",
                                   "discovery-manager.js": "3.330", "discovery-manager.css": "3.330",
                                   "public-feeds.js": "3.330", "connected-review.js": version,
                                   "salcapa-knowledge-status.js": "3.330"})
                if graphics:
                    assets.update({"connected-review.js": "3.334" if recovery or (results and promoted) else "3.331", "guidance.js": "", "guidance.css": "",
                                   "salcapa-contextual-guidance.js": ""})
                if recovery:
                    assets["app.js"] = "cop-recovery1" if promoted != (fault == "app") else "quality2"
                if library:
                    assets["app.js"] = "library30" if promoted != (fault == "app") else "cop-recovery1"
                    if promoted:
                        assets.update({"programs.js": "1-org1", "programs.css": "1", "board-alert.js": "library30",
                                       "discovery-manager.js": "library30", "discovery-manager.css": "library30"})
                        if fault == "program": del assets["programs.js"]
                        if fault == "library": assets["discovery-manager.js"] = "3.330"
                        if fault == "board": assets["board-alert.js"] = "3"
                if scope:
                    label = "scope1" if promoted else "library30"
                    assets.update({"app.js": "library30" if fault != "app" else "cop-recovery1",
                                   "programs.css": "1", "styles.css": "links1" if promoted else "",
                                   "discovery-manager.css": label})
                    if not promoted:
                        assets.update({"programs.js": "1-org1", "board-alert.js": "library30"})
                    if fault != "library":
                        assets["discovery-manager.js"] = label
                    if fault == "scope-style":
                        assets["discovery-manager.css"] = "old"
                    if fault == "screen-links":
                        assets["styles.css"] = "old"
                if entry:
                    assets["role-home.css"] = "entry1" if promoted else "3.329"
                    if fault == "entry-style":
                        assets["role-home.css"] = "stale"
                    if fault != "app":
                        assets["app.js"] = "entry1" if promoted else "library30"
                    if fault != "library":
                        assets["discovery-manager.js"] = "scope1"
                    if fault != "scope-style":
                        assets["discovery-manager.css"] = "scope1"
                    if fault != "screen-links":
                        assets["styles.css"] = "links1"
                if menu:
                    if fault != "entry-style":
                        assets["role-home.css"] = "menu1" if promoted else "entry1"
                    if fault != "app":
                        assets["app.js"] = "menu1" if promoted else "entry1"
                    assets["role-home.js"] = "labels1" if promoted else "quality1"
                    assets["mobile-shell.js"] = "menu1" if promoted else ""
                    assets["mobile-shell.css"] = "menu1" if promoted else ""
                    if fault == "menu-js":
                        assets["mobile-shell.js"] = "stale"
                    if fault == "menu-css":
                        assets["mobile-shell.css"] = "stale"
                if requests:
                    label = "requests1" if promoted else "scope1"
                    if flywheel:
                        label = "flywheel4" if promoted or research else "requests1"
                        if promoted or research:
                            assets.update({"flywheel-team.js": "1", "flywheel-episode.js": "2",
                                           "flywheel-recorder.css": "stale" if fault == "room-cache" else "2"})
                        elif fault in ("room-cache", "team-file", "guest-file"):
                            assets["flywheel-episode.js"] = "stale"
                    if fault != "library":
                        assets["discovery-manager.js"] = "stale" if fault == "request-alias" else ("research5" if calendar or (research and promoted) else label)
                    if fault != "scope-style":
                        assets["discovery-manager.css"] = "stale" if fault == "request-css" else label
                    if fault != "entry-style":
                        assets["role-home.css"] = "menu1"
                    if fault != "app":
                        assets["app.js"] = "menu1"
                    assets["role-home.js"] = "labels1"
                    if fault != "menu-js":
                        assets["mobile-shell.js"] = "menu1"
                    if fault != "menu-css":
                        assets["mobile-shell.css"] = "menu1"
                if fault == "missing":
                    del assets["connected-review.js"]
                if fault == "cache":
                    assets["role-home.js"] = "old"
                root = "".join(f'"/static/{key}?v={value}"' for key, value in assets.items()).replace('?v="', '"').encode() + b'"/static/guidance.js"'

                if fault in ("double-link", "double-style"):
                    ext = "js" if fault == "double-link" else "css"
                    root += f'"/static/discovery-manager.{ext}?v=old"'.encode()

                if fault == "duplicate-room":
                    root += b'"/static/flywheel-recorder.css?v=2"'

                def read(path, status=200):
                    if path.startswith("/static/"):
                        if graphics and (path == f"/static/assets/how-{fault}-works.svg" + ("?v=3.332" if promoted or returning else "")
                                         or (fault == "help" and path == "/static/salcapa-contextual-guidance.js")):
                            return b"wrong asset"
                        if graphics and not returning and not promoted and path == "/static/salcapa-contextual-guidance.js":
                            return b"expected\n"
                        if fault == "land" and path == "/static/cop-land.svg":
                            return b"wrong map"
                        if fault == "scope-file" and path.startswith("/static/discovery-manager.js?"):
                            return b"wrong selection"
                        if fault == "team-file" and path.startswith("/static/flywheel-team.js?"):
                            return b"stale staff script"
                        if fault == "guest-file" and path.startswith("/static/flywheel-episode.js?"):
                            return b"stale guest script"
                        if fault == "request-file" and path.startswith("/static/discovery-manager.css"):
                            return b"stale discussion style"
                        if fault == "drawer-file" and path.startswith("/static/mobile-shell.js"):
                            return b"stale mobile navigation"
                        if fault == "menu-file" and path.startswith("/static/mobile-shell.css"):
                            return b"stale menu style"
                        if fault == "role-file" and path.startswith("/static/role-home.js"):
                            return b"stale role control"
                        if fault == "entry-file" and path.startswith("/static/role-home.css?"):
                            return b"wrong stylesheet"
                        if fault == "guidance" and path == "/static/guidance.js":
                            return b"stale guidance"
                        if fault == "script" and path.startswith("/static/app.js?"):
                            return b"wrong script"
                        if fault == "bytes" and path.startswith("/static/connected-review.js?"):
                            return b"unexpected"
                        return b"expected"
                    if path in ("/", "/?view=board-requests"):
                        return root
                    if path == "/api/system/mode":
                        return json.dumps(dict(version=version, auth_mode="oidc", restore_enabled=False,
                                               level1a_purchase_available=False, customer_signin_available=True, level1a_draft_available=False, oidc_configured=True)).encode()
                    if path == "/health/ready":
                        return b'{"ready":true}'
                    if path == "/protection-advisor/embed":
                        if returning and fault != "nav":
                            controls = b''
                            if entry:
                                if fault != "consent":
                                    controls += b'id="primary" type="checkbox" required>'
                                if fault != "optional":
                                    controls += b'id="secondary" type="checkbox">'
                                if fault != "accessible":
                                    controls += (b'aria-label="Salus website home (opens in a new tab)" '
                                                 b'aria-label="Services (opens in a new tab)"')
                            return controls + (b'id="privateDecisionCheck" id="decisionAfterReview" class="review-site-nav" hidden '
                                    b'href="https://www.salus.solutions/" target="_blank" rel="noopener noreferrer" '
                                    b'href="https://www.salus.solutions/services" target="_blank" rel="noopener noreferrer"')
                        return b'id="privateDecisionCheck" id="decisionAfterReview"'
                    self.assertIn(status, (401, 404, 405))

                with self.subTest(promoted=promoted, fault=fault, timing=timing, graphics=graphics, returning=returning, results=results, recovery=recovery, library=library, scope=scope, entry=entry, menu=menu, requests=requests, flywheel=flywheel, research=research, calendar=calendar), patch.multiple(switch, CALENDAR_SWITCH=calendar, RESEARCH_SWITCH=research, FLYWHEEL_SWITCH=flywheel, REQUEST_SWITCH=requests, MENU_SWITCH=menu, ENTRY_SWITCH=entry, SCOPE_SWITCH=scope, LIBRARY_SWITCH=library), patch.object(switch, "RECOVERY_SWITCH", recovery), patch.object(switch, "RESULT_SWITCH", results), patch.object(switch, "RETURN_SWITCH", returning), patch.object(switch, "GRAPHICS_SWITCH", graphics), patch.object(switch, "TIMING_SWITCH", timing), patch.object(switch, "CONNECTED_SWITCH", True), patch.object(switch, "LANDING_SWITCH", True), patch.object(switch, "WORKFLOW_SWITCH", True), patch.object(switch, "LOCATION_SWITCH", True), patch.object(switch, "SHORTCUT_SWITCH", True), \
                        patch.object(switch, "MAP_SWITCH", True), \
                        patch.object(switch, "TRIAGE_SWITCH", True), patch.object(switch, "public_reader", return_value=read), \
                        patch.object(Path, "read_bytes", return_value=b"expected"):
                    if fault:
                        with self.assertRaises(ValueError):
                            switch.public_checks(promoted)
                    else:
                        switch.public_checks(promoted)


class LandingAssets(unittest.TestCase):
    def test_landing_and_map_on_both_releases(self):
        import json
        for promoted, fault in [(False, None), (False, "cache"), (True, None), (True, "missing"),
                                (True, "bytes"), (True, "land"), (True, "cache")]:
            version = "3.328" if promoted else "3.327"
            assets = {"app.js": version, "board-alert.js": "3", "observation-alert.js": "3",
                      "observation-alert.css": "2", "discovery-manager.css": "boards2",
                      "discovery-manager.js": "boards6",
                      "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
                      "public-feeds.js": "geo1",
                      "public-feeds.css": "3.307", "role-home.js": "3.307-cop1",
                      "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
            assets.update({"cop-geography.js": "geo2", "cop-geography.css": "geo1",
                               "cop-public-maps.js": "geo1"})
            assets["role-home.css"] = "3.292"
            for asset in ("role-home.js", "role-home.css", "level1a-member.js", "observation-alert.js"):
                assets[asset] = version
            if fault == "missing":
                del assets["cop-public-maps.js"]
            if fault == "cache":
                assets["role-home.js"] = "old"
            root = "".join(f'"/static/{key}?v={value}"' for key, value in assets.items()).encode() + b'"/static/guidance.js"'

            def read(path, status=200):
                if path.startswith("/static/"):
                    if fault == "land" and path == "/static/cop-land.svg":
                        return b"wrong map"
                    if fault == "bytes" and path.startswith("/static/cop-geography.js?"):
                        return b"unexpected"
                    return b"expected"
                if path in ("/", "/?view=board-requests"):
                    return root
                if path == "/api/system/mode":
                    return json.dumps(dict(version=version, auth_mode="oidc", restore_enabled=False,
                                           level1a_purchase_available=False, customer_signin_available=True, level1a_draft_available=False, oidc_configured=True)).encode()
                if path == "/health/ready":
                    return b'{"ready":true}'
                if path == "/protection-advisor/embed":
                    return b'id="privateDecisionCheck" id="decisionAfterReview"'
                self.assertIn(status, (401, 404, 405))

            with self.subTest(promoted=promoted, fault=fault), patch.object(switch, "LANDING_SWITCH", True), patch.object(switch, "WORKFLOW_SWITCH", True), patch.object(switch, "LOCATION_SWITCH", True), patch.object(switch, "SHORTCUT_SWITCH", True), \
                    patch.object(switch, "MAP_SWITCH", True), \
                    patch.object(switch, "TRIAGE_SWITCH", True), patch.object(switch, "public_reader", return_value=read), \
                    patch.object(Path, "read_bytes", return_value=b"expected"):
                if fault:
                    with self.assertRaises(ValueError):
                        switch.public_checks(promoted)
                else:
                    switch.public_checks(promoted)


class RestrictedLandingAccess(unittest.TestCase):
    def test_legacy_guard_matches_only_the_expected_restricted_releases(self):
        env = {
            "SALUS_ENV": "dev", "SALUS_AUTH_MODE": "oidc", "SALUS_OIDC_AUTO_PROVISION": "0",
            "SALUS_OIDC_CLIENT_AUTH_METHOD": "managed_identity", "SALUS_DB_BACKEND": "postgres",
            "SALUS_POSTGRES_AUTH": "entra", "SALUS_WIX_LEVEL1A_TRANSFER_ENABLED": "1",
            "SALUS_PACKAGE_SCAN_MODE": "defender", "SALUS_PACKAGE_SCANNER_ACCEPTED": "1",
            "SALUS_SCAN_QUARANTINE_URL": "https://salcapadevb48224scan.blob.core.windows.net/",
            "SALUS_LEVEL1A_CHECKOUT_ENABLED": "0", restricted.SWITCH: "0"
        }
        pinned = {restricted.SWITCH: "1", restricted.EMAIL: "member@example.invalid", restricted.OBJECT: "fictional"}
        with patch.dict(os.environ, SOURCE_COMMIT="prior"):
            design.check_access_controls(env)
            with self.assertRaises(ValueError):
                design.check_access_controls({**env, **pinned})
        import json
        current = json.loads((Path(__file__).resolve().parents[1] / "deploy/azure/activations/application-dev.json").read_text())
        self.assertEqual(current["source_commit"], switch.CALENDAR_SOURCE)
        for sha in (switch.LANDING_SOURCE, switch.CONNECTED_SOURCE, switch.TIMING_SOURCE, switch.GRAPHICS_SOURCE, switch.RETURN_SOURCE, switch.RESULT_SOURCE, switch.RECOVERY_SOURCE, switch.LIBRARY_SOURCE, switch.SCOPE_SOURCE, switch.ENTRY_SOURCE, switch.MENU_SOURCE, switch.REQUEST_SOURCE, switch.FLYWHEEL_SOURCE, switch.RESEARCH_SOURCE, current["source_commit"]):
            with self.subTest(source=sha), patch.dict(os.environ, SOURCE_COMMIT=sha), patch.object(
                    restricted, "controls", return_value=pinned):
                allowed = {**env, **pinned}
                design.check_access_controls(allowed)
                for key in [*pinned, *restricted.CLOSED, "SALUS_OIDC_AUTO_PROVISION", "SALUS_PACKAGE_SCAN_MODE", "SALUS_PACKAGE_SCANNER_ACCEPTED", "SALUS_LEVEL1A_PUBLIC_LIVE_ENABLED"]:
                    with self.subTest(key=key), self.assertRaises(ValueError):
                        design.check_access_controls({**allowed, key: "0" if key in pinned or key == "SALUS_PACKAGE_SCANNER_ACCEPTED" else "1"})
                with self.assertRaises(ValueError):
                    design.check_access_controls(env)
