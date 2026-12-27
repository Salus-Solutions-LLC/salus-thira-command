import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
import public_feed_map326 as m


class Collector(unittest.TestCase):
    def setUp(self):
        self.record = dict(name=m.schedule.JOB, identity={}, tags={}, properties=dict(
            provisioningState="Succeeded", environmentId="fixture", configuration={"cron": "*/5 * * * *"},
            template={"containers": [dict(image=m.OLD, command=["python", "-c", m.analyst.TASK],
                                          env=[dict(name="SALUS_PUBLIC_FEEDS", value=m.analyst.KEYS)])]}))
        self.key = m.invariant(self.record, m.OLD)

    def test_activation(self):
        path = Path("deploy/azure/activations/public-feed-map326.json")
        self.assertTrue(m.web.LOCATION_SWITCH)
        self.assertEqual(json.loads(path.read_text()), dict(parent=m.BASE, source=m.web.SOURCE,
                         image=m.NEW, rollback=m.OLD, prior_run=52125838430))
        self.assertEqual(len(set(m.analyst.KEYS.split(","))), 34)
        self.assertEqual(m.analyst.ACTIVE_FEED_IMAGE, m.OLD)

    def test_round_trip(self):
        original = copy.deepcopy(self.record)
        update = m.replacement(self.record, m.OLD, m.NEW, self.key)
        self.assertEqual(self.record, original)
        self.assertEqual(list(update["properties"]), ["template"])
        self.record["properties"].update(update["properties"])
        self.assertEqual(self.key, m.invariant(self.record, m.NEW))
        self.record["properties"].update(m.replacement(self.record, m.NEW, m.OLD, self.key)["properties"])
        self.assertEqual(self.record, original)

    def test_drift(self):
        for field in ("identity", "tags"):
            changed = copy.deepcopy(self.record)
            changed[field]["drift"] = True
            with self.assertRaises(ValueError):
                m.replacement(changed, m.OLD, m.NEW, self.key)
        for field in ("command", "image", "env", "args"):
            changed = copy.deepcopy(self.record)
            changed["properties"]["template"]["containers"][0][field] = ["drift"]
            with self.assertRaises(ValueError):
                m.replacement(changed, m.OLD, m.NEW, self.key)
        with self.assertRaises(ValueError):
            m.replacement(self.record, m.OLD, "unreviewed", self.key)

    def simulate(self, status):
        state = copy.deepcopy(self.record)
        changes = []
        def write(ctx, suffix, method, *opts):
            self.assertEqual(method, "patch")
            state["properties"].update(json.loads(opts[-1])["properties"])
            changes.append(state["properties"]["template"]["containers"][0]["image"])
        def inspect(image):
            return (m.invariant(state, image), "scope"), state
        with patch("builtins.print"), patch.object(m, "lineage"), patch.object(m, "inspect", inspect), patch.object(m, "job", lambda: state), \
             patch.object(m.analyst, "job_context", return_value={}), patch.object(m.schedule, "rest", write), \
             patch.object(m.time, "sleep"), patch.object(m, "executions", side_effect=[{"old": "Succeeded"}, {"new": status}]):
            if status == "Succeeded":
                m.main()
            else:
                with self.assertRaises(ValueError):
                    m.main()
        return changes

    def test_scope_restored_even_on_failure(self):
        app = {"properties": {"latestReadyRevisionName": m.OWNER}}
        self.record["properties"]["template"]["containers"][0]["image"] = m.NEW
        def reject(*args):
            self.assertEqual(m.analyst.ACTIVE_FEED_IMAGE, m.NEW)
            self.assertEqual(m.analyst.IMAGE, "salcapadevb48224acr.azurecr.io/salcapa@sha256:717a8185dbd5e858734fc2bb3caa8caf1c502188a4b609d56bf8a8c92abb1625")
            raise ValueError("settings changed")
        with patch.object(m.web, "read_azure", return_value=app), patch.object(m, "job", return_value=self.record), \
             patch.object(m.web, "snapshot", reject):
            with self.assertRaisesRegex(ValueError, "settings changed"):
                m.inspect(m.NEW)
            self.assertEqual(m.analyst.ACTIVE_FEED_IMAGE, m.OLD)

    def test_stale_owner(self):
        with patch.object(m.web, "read_azure", return_value={"properties": {"latestReadyRevisionName": "other"}}), \
             patch.object(m.schedule, "rest") as rest:
            with self.assertRaises(ValueError):
                m.change(m.OLD, m.NEW, ())
            rest.assert_not_called()

    def test_success(self):
        self.assertEqual(self.simulate("Succeeded"), [m.NEW])

    def test_rollback(self):
        self.assertEqual(self.simulate("Failed"), [m.NEW, m.OLD])


if __name__ == "__main__":
    unittest.main()
