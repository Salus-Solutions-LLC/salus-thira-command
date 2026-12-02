import unittest
from unittest.mock import Mock

from tools.private_task_metadata_inventory import TASK, TABLE_FIELDS, collect_inventory, read_database

RUN = {"task": TASK, "attempt": 1, "run": "123", "workflow_commit": "a" * 40}
SOURCE = "fictional-1234"
PHYSICAL = {SOURCE: ("etag", "time")}
REP = [[[SOURCE, *([None] * len(TABLE_FIELDS[0][1]))]], [], []]


class InventoryTests(unittest.TestCase):
    def reading(self, representations=REP, controls="same"):
        return {"representations": representations, "control_projection": controls}

    def run_census(self, first=None, second=None, physical=None, binding=RUN, clock=lambda: 0):
        read = Mock(side_effect=[first or self.reading(), second or self.reading()])
        census = Mock(side_effect=physical or [PHYSICAL, PHYSICAL])
        return collect_inventory(read, census, binding=binding, clock=clock)

    def test_exact_stable_scope(self):
        report = self.run_census()
        self.assertEqual(report["physical_files"], 1)
        self.assertEqual(report["represented_files"], 1)
        self.assertEqual(report["new_consideration_receipts"], 0)
        self.assertFalse(report["source_bodies_exported"])
        self.assertNotIn("source_name", str(report["metadata_columns"]))

    def test_stale_represented_version_remains_visible(self):
        self.assertEqual(self.run_census()["physical_versions_without_matching_representation"], [SOURCE])
        current = self.reading(representations=[[[SOURCE, None, "etag", *([None] * 5)]], [], []])
        self.assertEqual(self.run_census(first=current, second=current)
                         ["physical_versions_without_matching_representation"], [])

    def test_control_drift(self):
        with self.assertRaisesRegex(ValueError, "INVENTORY_CONTROL_DRIFT"):
            self.run_census(second=self.reading(controls="changed"))

    def test_metadata_drift(self):
        with self.assertRaisesRegex(ValueError, "INVENTORY_VERSION_DRIFT"):
            self.run_census(second=self.reading(representations=[[], [], []]))

    def test_graph_version_drift(self):
        with self.assertRaisesRegex(ValueError, "INVENTORY_VERSION_DRIFT"):
            self.run_census(physical=[PHYSICAL, {SOURCE: ("new", "time")}])

    def test_unrepresented_file_fails_closed(self):
        empty = self.reading(representations=[[], [], []])
        with self.assertRaisesRegex(ValueError, "INVENTORY_UNREPRESENTED_PHYSICAL"):
            self.run_census(first=empty, second=empty)

    def test_no_empty_or_malformed_census(self):
        for census in ({}, {SOURCE: ("", "time")}, {SOURCE: "not-a-version-pair"}):
            with self.assertRaisesRegex(ValueError, "INVENTORY_PHYSICAL_IDENTITY"):
                self.run_census(physical=[census, census])

    def test_scope_and_attempt(self):
        for changed in (dict(RUN, task="other"), dict(RUN, attempt=2), dict(RUN, attempt=True), dict(RUN, private_credential="unexpected")):
            read = Mock()
            with self.assertRaisesRegex(ValueError, "INVENTORY_RUN_SCOPE"):
                collect_inventory(read, Mock(), binding=changed, clock=lambda: 0)
            read.assert_not_called()

    def test_deadline_is_not_success(self):
        ticking = iter([0, 781])
        with self.assertRaisesRegex(ValueError, "INVENTORY_DEADLINE"):
            self.run_census(clock=lambda: next(ticking))

    def test_database_stays_read_only_and_omits_receipt_contents(self):
        from tools import private_source_hold_snapshot as snapshot
        class Result:
            def __init__(self, data): self.data = data
            def fetchone(self): return self.data
            def fetchall(self): return self.data
        connection = Mock(backend="postgres")
        def sql(statement, params=()):
            if statement == "SHOW transaction_read_only": return Result(["on"])
            if statement.startswith("SELECT COUNT(*)"): return Result({"count": 1})
            if statement in snapshot.METADATA_SQL:
                i = snapshot.METADATA_SQL.index(statement)
                key, columns = TABLE_FIELDS[i]
                return Result([{key: SOURCE, **dict.fromkeys(columns), "source_name": "never retained"}])
            if statement.startswith(("BEGIN ", "SET LOCAL ")): return Result(None)
            raise AssertionError("Unexpected SQL")
        connection.execute.side_effect = sql
        result = read_database(lambda: connection, lambda _: {"holds": "neutral hash"},
                               deadline=10, clock=lambda: 0)
        self.assertNotIn("never retained", str(result))
        self.assertEqual(len(result["representations"]), 3)
        connection.rollback.assert_called_once()
        connection.close.assert_called_once()
        connection.commit.assert_not_called()

    def test_bad_provider_read_only_status_rolls_back(self):
        connection = Mock(backend="postgres")
        connection.execute.return_value.fetchone.return_value = ["off"]
        with self.assertRaisesRegex(ValueError, "SNAPSHOT_NOT_READ_ONLY"):
            read_database(lambda: connection, Mock(), deadline=10, clock=lambda: 0)
        connection.rollback.assert_called_once()
        connection.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
