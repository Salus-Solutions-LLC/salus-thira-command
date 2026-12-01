"""Fictional metadata tests for fail-closed intake diagnosis."""

import contextlib
import io
import unittest

from salcapa_m365_intake import GovernedM365Intake, M365IntakeConsistencyError
from tools.live_m365_intake_acceptance import _read_for_acceptance


ITEM_ID = "FICTIONAL_ITEM_123"
PARENT_ID = "FICTIONAL_FOLDER_123"


class _Response:
    status_code = 200

    def __init__(self, metadata):
        self.metadata = metadata

    def json(self):
        return self.metadata


class _Client:
    def __init__(self, metadata):
        self.metadata = metadata

    def get(self, *_args, **_kwargs):
        return _Response(self.metadata)


class IntakeConsistencyReasonsTest(unittest.TestCase):
    def setUp(self):
        self.item = {
            "id": ITEM_ID, "name": "fictional.docx", "etag": "fictional-etag",
            "size": 12, "relative_path": "pending/fictional.docx",
            "mime_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "ctag": "", "last_modified": "2026-12-01T00:00:00Z",
            "source_owner": "", "source_owner_id": "", "last_modified_by": "",
            "web_url": "https://example.sharepoint.com/fictional",
        }
        self.current = {
            "id": ITEM_ID, "name": self.item["name"],
            "eTag": self.item["etag"], "size": self.item["size"],
            "parentReference": {"id": PARENT_ID},
        }

    def intake(self, current, *, snapshot=None, folder_ids=None):
        intake = object.__new__(GovernedM365Intake)
        intake.config = type("Config", (), {"drive_id": "FICTIONAL_DRIVE_123"})()
        intake.client = _Client(current)
        intake._headers = lambda: {}
        intake._listed_folder_ids = {PARENT_ID} if folder_ids is None else folder_ids
        intake._listed_items = {ITEM_ID: self.item.copy()} if snapshot is None else snapshot
        intake._read_allowed_item = lambda _item: self.fail("Rejected source content was read")
        return intake

    def test_each_mismatch_is_fixed_and_rejected_before_content(self):
        cases = {
            "id": {"id": "DIFFERENT_ITEM_123"},
            "name": {"name": "private-name.docx"},
            "etag": {"eTag": "private-etag"},
            "size": {"size": 13},
            "parent_boundary": {"parentReference": {"id": "DIFFERENT_FOLDER_123"}},
        }
        for expected, update in cases.items():
            with self.subTest(expected=expected):
                current = {**self.current, **update}
                with self.assertRaises(M365IntakeConsistencyError) as caught:
                    self.intake(current).read_listed_document(
                        self.item, access_classification="Salus Internal"
                    )
                self.assertEqual(caught.exception.failed_fields, (expected,))
                self.assertEqual(
                    str(caught.exception),
                    "Governed Microsoft 365 item changed after listing",
                )

    def test_changed_saved_snapshot_is_rejected(self):
        changed = self.item.copy()
        changed["etag"] = "another-private-etag"
        with self.assertRaises(M365IntakeConsistencyError) as caught:
            self.intake(self.current, snapshot={ITEM_ID: changed}).read_listed_document(
                self.item, access_classification="Salus Internal"
            )
        self.assertEqual(caught.exception.failed_fields, ("listed_snapshot",))

    def test_stable_source_keeps_the_existing_read_path(self):
        intake = self.intake(self.current)
        intake._read_allowed_item = lambda _item: b"fictional123"
        document = intake.read_listed_document(
            self.item, access_classification="Salus Internal"
        )
        self.assertEqual(document.content, b"fictional123")
        self.assertEqual(document.item_id, ITEM_ID)

    def test_simultaneous_mismatches_are_retained_without_values(self):
        current = {**self.current, "name": "private-name.docx", "eTag": "private-etag"}
        intake = self.intake(current)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            with self.assertRaisesRegex(RuntimeError, "^M365_INTAKE_CONSISTENCY_MISMATCH$"):
                _read_for_acceptance(intake, self.item)
        self.assertEqual(
            output.getvalue().strip(),
            "M365_INTAKE_CONSISTENCY_MISMATCH fields=name,etag",
        )
        self.assertNotIn("private", output.getvalue())
        self.assertNotIn(ITEM_ID, output.getvalue())


if __name__ == "__main__":
    unittest.main()
