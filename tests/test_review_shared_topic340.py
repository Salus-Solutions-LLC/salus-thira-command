"""No network, Azure changes, live identifiers, permissions or membership events."""
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch, call

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import review_shared_topic340 as subject

SHARED = "d12065ee-2b14-4dc8-9300-99818e6eb550"
OTHER = "d12065ee-2b14-4dc8-9300-99818e6eb551"
SUFFIX = "topic3401234"


def fake_page(**change):
    group = dict(id=SHARED, slug=subject.SLUG, privacyStatus="PRIVATE", accessRestriction={"type": "ADMIN_APPROVAL"})
    group.update(change)
    return json.dumps({"group": group})


class LinkReview(unittest.TestCase):
    def setUp(self):
        self.safe = ExitStack()
        self.addCleanup(self.safe.close)
        self.safe.enter_context(patch.object(subject, "PIN", sha256(SHARED.encode("ascii")).hexdigest()))
        self.safe.enter_context(patch.object(subject.owner, "anchor", return_value=("tenant", "owner")))
        self.safe.enter_context(patch.object(subject.release, "IMAGE", "example@" + subject.APPROVED_IMAGE))
        self.safe.enter_context(patch.object(subject.time, "sleep"))
        self.command = self.safe.enter_context(patch.object(subject.owner, "command"))
        self.safe.enter_context(patch.object(subject.release, "snapshot", return_value="schedules"))
        self.reader = self.safe.enter_context(patch.object(subject, "current"))
        self.site = self.safe.enter_context(patch.object(subject.release, "public_checks"))
        h = subject.owner.digest
        iss = h("https://login.microsoftonline.com/tenant/v2.0")
        pin = h("|".join(("salus-internal-v1", "10", "5", iss, h("owner"))))
        self.fields = dict(SALUS_OIDC_TENANT_ID="tenant", SALUS_OIDC_PROVIDER_NAME="entra",
                           SALUS_AUTH_MODE="oidc", SALUS_STAFF_INTERNAL_ENABLED="1",
                           SALUS_DISCOVERY_CAMPAIGN_ENABLED="1", SALUS_STAFF_INTERNAL_10_5=pin,
                           SALUS_BOARD_TENANT_ID="10", SALUS_BOARD_REVIEWER_ID="5",
                           SALUS_BOARD_MODE="review")
        self.fields.update({"SALUS_FLY_10_5_" + org: "owner" for org in subject.owner.ORGS})

    def state(self, linked=False, revert=False, edits=None):
        suffix = SUFFIX + ("off" if revert else "")
        rev = subject.release.APP + "--" + suffix if linked or revert else subject.PREVIOUS
        env = dict(self.fields)
        if linked:
            env[subject.FLAG] = SHARED
        env.update(edits or {})
        box = dict(image=subject.release.IMAGE, resources={"cpu": 0.25, "memory": "0.5Gi"},
                   env=[{"name": k, "value": v} for k, v in env.items()])
        conf = dict(activeRevisionsMode="Single", ingress={"traffic": [{"latestRevision": True, "weight": 100}]})
        template = dict(revisionSuffix=suffix, containers=[box], scale={"minReplicas": 0, "maxReplicas": 1})
        return dict(name=subject.release.APP, identity={"kind": "fixture"},
                    properties=dict(configuration=conf, template=template, provisioningState="Succeeded",
                                    latestRevisionName=rev, latestReadyRevisionName=rev))

    def check(self, app, linked=False):
        rev = subject.release.APP + "--" + SUFFIX if linked else subject.PREVIOUS
        return subject.operational_state(app, rev, SHARED, linked)

    def test_public_record(self):
        self.assertEqual(subject.public_identifier(fake_page() + fake_page()), SHARED)
        self.assertEqual(subject.public_identifier(fake_page(slug="other") + fake_page()), SHARED)
        self.command.assert_not_called()

    def test_no_alternate_request(self):
        for bad in (fake_page(id=OTHER), fake_page(slug="other"), fake_page(privacyStatus="PUBLIC"),
                    fake_page(accessRestriction={"type": "ANYONE"}), fake_page(accessRestriction={}),
                    fake_page(id=""), fake_page(id=None), fake_page() + fake_page(id=OTHER),
                    fake_page().replace('"slug":', '"slug":"x", "slug":'),
                    fake_page() + '"group":{', "", "{}"):
            with self.subTest(case=bad[:30]), self.assertRaises((ValueError, TypeError)):
                subject.public_identifier(bad)
        with self.assertRaises(ValueError):
            subject.NoRedirect().redirect_request()

    def test_no_new_owner_or_scope(self):
        for name, val in (("SALUS_BOARD_MODE", "read"), ("SALUS_BOARD_TENANT_ID", "11"),
                          ("SALUS_BOARD_REVIEWER_ID", "6"), ("SALUS_FLY_10_5_HFTP", "reviewer"),
                          ("SALUS_FLY_10_5_OTHER", "owner"), ("SALUS_FLY_10_4_SALUS", "owner"),
                          ("SALUS_STAFF_INTERNAL_10_5", "different"), ("SALUS_AUTH_MODE", "local"),
                          ("SALUS_STAFF_ASSISTANT_ENABLED", "1"), ("SALUS_WIX_BOARD_KEY", "fictional"),
                          ("SALUS_WIX_BOARD_KEY_KEYVAULT_NAME", "other")):
            with self.subTest(field=name), self.assertRaises(ValueError):
                self.check(self.state(edits={name: val}))

    def test_flywheel_promotion_keeps_the_same_owner_and_review(self):
        before = self.state(linked=True)
        subject.release.verify_team_scope(before)
        self.assertEqual(before, self.state(linked=True))
        for name, value in ((subject.FLAG, OTHER), ("SALUS_BOARD_MODE", "read"),
                            ("SALUS_FLY_10_5_HFTP", "editor"), ("SALUS_FLY_10_6_SALUS", "owner"),
                            ("SALUS_FLY_ASSIGN_10_9_HFTP", "host"), ("SALUS_STAFF_INTERNAL_10_5", "changed")):
            with self.subTest(name=name), self.assertRaises(ValueError):
                subject.release.verify_team_scope(self.state(linked=True, edits={name:value}))
        with self.assertRaises(ValueError):
            subject.release.verify_team_scope(self.state())
        before["properties"]["configuration"]["ingress"]["traffic"][0]["weight"] = 50
        with self.assertRaises(ValueError):
            subject.release.verify_team_scope(before)

    def test_exact_group(self):
        for state, active in ((self.state(edits={subject.FLAG: SHARED}), False),
                              (self.state(True, edits={subject.FLAG: OTHER}), True),
                              (self.state(True, edits={subject.FLAG: ""}), True)):
            with self.assertRaises(ValueError):
                self.check(state, active)

    def test_only_setting_and_suffix_can_change(self):
        before, after = self.state(), self.state(True)
        original = deepcopy(after)
        self.assertEqual(self.check(before), self.check(after, True))
        self.assertEqual(after, original)
        drift = self.state(True, edits={"OTHER": "changed"})
        self.assertNotEqual(self.check(before), self.check(drift, True))
        drift = self.state(True)
        drift["identity"]["kind"] = "other"
        self.assertNotEqual(self.check(before), self.check(drift, True))

    def test_no_duplicate_fields(self):
        app = self.state(True)
        env = app["properties"]["template"]["containers"][0]["env"]
        env.append(env[0].copy())
        with self.assertRaises(ValueError):
            self.check(app, True)

    def test_no_resource_or_release_changes(self):
        for attr in ("image", "scale", "traffic", "readiness", "revision", "size", "multiple"):
            app = self.state()
            p = app["properties"]
            t = p["template"]
            if attr == "image":
                t["containers"][0]["image"] = "other"
            elif attr == "scale":
                t["scale"]["maxReplicas"] = 2
            elif attr == "traffic":
                p["configuration"]["ingress"]["traffic"][0]["weight"] = 50
            elif attr == "readiness":
                p["provisioningState"] = "Failed"
            elif attr == "revision":
                p["latestRevisionName"] = "unknown"
            elif attr == "size":
                t["containers"][0]["resources"]["cpu"] = 1
            else:
                p["configuration"]["activeRevisionsMode"] = "Multiple"
            with self.subTest(test=attr), self.assertRaises(ValueError):
                self.check(app)

    def test_argument_boundaries(self):
        for label, id_, active in [(SUFFIX, OTHER, True), ("x", SHARED, True),
                                   (SUFFIX + "off", SHARED, True), (SUFFIX, SHARED, False)]:
            with self.assertRaises(ValueError):
                subject.change(label, id_, active)
        self.command.assert_not_called()
        subject.change(SUFFIX, SHARED, True)
        subject.change(SUFFIX + "off", SHARED, False)
        self.assertEqual(self.command.call_count, 2)
        for args, mode, value in zip(self.command.call_args_list, ("--set-env-vars", "--remove-env-vars"),
                                     (subject.FLAG + "=" + SHARED, subject.FLAG)):
            self.assertEqual(args.args[:3], ("az", "containerapp", "update"))
            self.assertEqual(args.args[-5:], (mode, value, "--only-show-errors", "--output", "none"))

    def prepare(self):
        for name, result in (("approved_branch", None), ("evidence", None), ("match_request", SHARED),
                             ("release_window", SUFFIX)):
            self.safe.enter_context(patch.object(subject, name, return_value=result))

    def test_succeeds_once(self):
        self.prepare()
        self.reader.side_effect = [self.state(), self.state(), self.state(True), self.state(True)]
        subject.main()
        self.assertEqual(self.command.call_count, 1)
        self.assertEqual(self.site.call_args_list, [call(True), call(True)])

    def test_hold_if_other_work_changes(self):
        self.prepare()
        self.reader.side_effect = [self.state(), self.state(edits={"OTHER":"changed"})]
        with self.assertRaises(ValueError):
            subject.main()
        self.command.assert_not_called()

    def test_no_write_if_site_fails(self):
        self.prepare()
        self.reader.return_value = self.state()
        self.site.side_effect = ValueError
        with self.assertRaises(ValueError):
            subject.main()
        self.command.assert_not_called()

    def test_revert_only_own_change(self):
        self.prepare()
        self.site.side_effect = [None, ValueError(), None]
        self.reader.side_effect = [self.state(), self.state(), self.state(True), self.state(True),
                                   self.state(revert=True), self.state(revert=True)]
        with self.assertRaises(ValueError):
            subject.main()
        self.assertEqual(self.command.call_count, 2)
        self.assertIn("--remove-env-vars", self.command.call_args.args)
        self.assertNotIn("--set-env-vars", self.command.call_args.args)

    def test_no_unknown_replay(self):
        self.prepare()
        self.reader.return_value = self.state()
        self.command.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            subject.main()
        self.assertEqual(self.command.call_count, 1)

    def test_leave_unrelated_revision_alone(self):
        self.prepare()
        latest = self.state(True)
        latest["properties"]["latestRevisionName"] = "other"
        self.reader.side_effect = [self.state(), self.state(), latest]
        self.command.side_effect = TimeoutError()
        with self.assertRaises(ValueError):
            subject.main()
        self.assertEqual(self.command.call_count, 1)

    def test_bad_backup(self):
        with patch.object(subject.recovery, "database"), patch.object(subject.recovery, "resource"), \
                patch.dict(subject.os.environ, {"AZURE_SUBSCRIPTION_ID": "fixture"}), \
                patch.object(subject.recovery, "read") as read:
            def point(stamp):
                return {"properties": {"backupType": "Full", "completedTime": stamp}}
            for value in ([], [point("2001-01-01T00:00:00Z")], [point("2999-01-01T00:00:00Z")]):
                read.return_value = {"value": value}
                with self.assertRaises(ValueError):
                    subject.restore_point()
            read.return_value = {"value": [point(datetime.now(timezone.utc).isoformat())]}
            subject.restore_point()
            read.return_value["nextLink"] = "more"
            with self.assertRaises(ValueError):
                subject.restore_point()

    def test_exact_development_and_frozen_refs(self):
        current = "a" * 40
        def check(live, frozen):
            self.command.side_effect = [json.dumps({"object": {"sha": s}}) for s in (live, frozen)]
            with patch.dict(subject.os.environ, {"GITHUB_SHA": current}, clear=True):
                subject.approved_branch()
        check(current, subject.SOURCE)
        self.assertTrue(self.command.call_args.args[-1].endswith("/heads/release/v3.340"))
        for pair in (("b" * 40, subject.SOURCE), (current, "b" * 40)):
            with self.assertRaises(ValueError):
                check(*pair)

    def test_release_scope_expiry_and_replay(self):
        current = "c" * 40
        env = dict(GITHUB_SHA=current, GITHUB_EVENT_PATH="fictional.json", AZURE_SUBSCRIPTION_ID="test",
                   AZURE_TENANT_ID="tenant", AZURE_RESOURCE_GROUP=subject.release.RESOURCE_GROUP,
                   GITHUB_REPOSITORY="Salus-Solutions-LLC/salus-thira-command", GITHUB_RUN_ID="1234",
                   GITHUB_RUN_ATTEMPT="1", GITHUB_REF="refs/heads/" + subject.BRANCH)
        event = json.dumps({"before": subject.BASE, "after": current}).encode()
        self.safe.enter_context(patch.object(subject.Path, "read_bytes", return_value=event))
        clock = self.safe.enter_context(patch.object(subject, "datetime", wraps=datetime))

        def run(hour=15, subscription="test", **edits):
            clock.now.return_value = datetime(2027, 1, 1, hour, tzinfo=timezone.utc)
            self.command.side_effect = (subject.BASE, current, json.dumps([subscription, "tenant"]))
            with patch.dict(subject.os.environ, {**env, **edits}, clear=True):
                return subject.release_window()
        self.assertEqual(run(), SUFFIX)
        for change in (dict(hour=13), dict(hour=22), dict(subscription="elsewhere"),
                       dict(GITHUB_REF="refs/heads/elsewhere"), dict(GITHUB_RUN_ATTEMPT="2"),
                       dict(GITHUB_RUN_ID="1/2"), dict(GITHUB_REPOSITORY="other/repo"),
                       dict(GITHUB_SHA="b" * 40), dict(AZURE_TENANT_ID="elsewhere"),
                       dict(AZURE_RESOURCE_GROUP="elsewhere")):
            with self.assertRaises(ValueError):
                run(**change)
        self.reader.assert_not_called()
        self.site.assert_not_called()

    def test_no_link_after_approval_drift(self):
        self.prepare()
        self.reader.return_value = self.state()
        with patch.object(subject, "approved_branch", side_effect=(None, ValueError())):
            with self.assertRaises(ValueError):
                subject.main()
        self.command.assert_not_called()

    def test_no_link_when_request_changes_during_preflight(self):
        self.prepare()
        self.reader.return_value = self.state()
        with patch.object(subject, "match_request", side_effect=(SHARED, OTHER)):
            with self.assertRaises(ValueError):
                subject.main()
        self.command.assert_not_called()
