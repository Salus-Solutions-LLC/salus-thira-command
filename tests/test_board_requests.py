"""Offline end-to-end API tests. No authorization header or live requests."""
import json
import os
from contextlib import closing
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

import salcapa_board_requests as queue
from tools.init_board_review import initialize

try:
    from .test_discovery_manager import Example, HEADERS
except ImportError:
    from test_discovery_manager import Example, HEADERS

PATH = queue.PATH
MID = 'aabbccdd-1234-4567-8abc-111111111111'
OTHER = 'cccccccc-1234-4567-8abc-111111111111'


class MockGroups:
    def __init__(self):
        root = Path(queue.__file__).parent
        ids = json.loads((root / "discovery_boards.json").read_text("utf8"))
        self.groups = {x["key"]: {"id": ids[x["key"]], "slug": x["board"].split("/")[-2],
                       "privacyStatus": "PRIVATE", "accessRestriction": {"type": "ADMIN_APPROVAL"}}
                       for x in json.loads((root / "discovery_catalog.json").read_text("utf8"))}
        self.rows = {g["id"]: [] for g in self.groups.values()}
        self.writes = []
        self.mode = "normal"

    def group(self, data):
        return dict(data, pendingMembersCount=sum(r["status"] == "PENDING" for r in self.rows[data["id"]]))

    def add(self, topic, member=MID):
        self.rows[self.groups[topic]["id"]].append(dict(siteMemberId=member, status="PENDING",
                                                       contactId=OTHER, requestDetails={"ignored": "Private"}))

    def handle(self, request):
        assert str(request.url).startswith(queue.BASE + "/")
        path = request.url.path.split("/")
        if path[-1] == "query":
            if self.mode == "outage":
                return httpx.Response(503)
            return httpx.Response(200, json=dict(groups=list(map(self.group, self.groups.values())),
                                                 metadata={"total": len(self.groups)}))
        if path[2] == "groups":
            group = next(g for g in self.groups.values() if g["id"] == path[-1])
            return httpx.Response(200, json={"group": self.group(group)})
        gid = path[5]
        rows = self.rows[gid]
        if request.method == "GET":
            offset = int(request.url.params["offset"])
            subset = rows[offset:offset + 100]
            return httpx.Response(200, json=dict(joinGroupRequests=subset, metadata={
                "total": len(rows) + int(self.mode == "wrongcount"), "count": len(subset), "offset": offset}))
        action, data = path[-1], json.loads(request.content)
        self.writes.append((action, gid, data))
        if self.mode == "timeout":
            raise httpx.ReadTimeout("indeterminate")
        member = data["memberIds"][0] if action == "approve" else data["rejections"][0]["memberId"]
        row = next(r for r in rows if r["siteMemberId"] == member and r["status"] == "PENDING")
        state = "APPROVED" if action == "approve" else "REJECTED"
        if self.mode != "unchanged":
            row["status"] = state
        # Simulate a plausible success response that a second Wix read cannot confirm.
        if self.mode == "missing":
            rows.remove(row)
        elif self.mode == "withdrawn":
            row["status"] = "CANCELED"
        elif self.mode == "different":
            row["status"] = "REJECTED" if state == "APPROVED" else "APPROVED"
        return httpx.Response(200, json={"joinGroupRequests": [
            dict(siteMemberId=member if self.mode != "wrongid" else OTHER, status=state)]})


class TestBoardReview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.core = Example(Path(temp.name)/"board.db")
        conn = self.core.db()
        initialize(conn)
        initialize(conn)
        conn.close()
        self.api = TestClient(self.core.app, raise_server_exceptions=False)
        self.addCleanup(self.api.close)
        self.provider = MockGroups()
        self.one, self.two = list(self.provider.groups)[:2]
        self.provider.add(self.one)
        self.enterContext(patch.dict(os.environ, SALUS_BOARD_MODE="review",
                                      SALUS_BOARD_REVIEWER_ID="7", SALUS_BOARD_TENANT_ID="5"))
        self.transport = self.enterContext(patch.object(queue, "client",
            side_effect=lambda: httpx.Client(transport=httpx.MockTransport(self.provider.handle))))

    def sync(self):
        res = self.api.post(PATH + "/sync", headers=HEADERS, json={})
        self.assertEqual(res.status_code, 200, res.text[:100])
        self.assertIn("no-store", res.headers["Cache-Control"])
        self.assertNotIn(OTHER, res.text)
        self.assertNotIn("Private", res.text)
        return {i["topic"]: i["requests"] for i in res.json()["boards"]}

    def decision(self, action="approve"):
        return dict(topic=self.one, decision=action, **self.sync()[self.one][0])

    def post(self, value, code):
        r = self.api.post(PATH + "/decide", headers=HEADERS, json=value)
        self.assertEqual(r.status_code, code, r.text[:100])
        return r

    def alert(self, code=200):
        r = self.api.get(PATH + "/alert", headers={**HEADERS, "content-type": "application/json"})
        self.assertEqual(r.status_code, code)
        if code == 200:
            self.assertIn("no-store", r.headers["Cache-Control"])
            self.assertEqual(set(r.json()), {"pending", "checked", "expected"})
            self.assertEqual(r.json()["expected"], len(self.provider.groups))
            self.assertNotIn(MID, r.text)
            self.assertNotIn(OTHER, r.text)
            return r.json()

    def test_alert_checks_all_boards_without_member_reads_or_tickets(self):
        for key in list(self.provider.groups)[1:]:
            self.provider.add(key)
        self.provider.add(self.two, OTHER)
        with patch.object(self.provider, "handle", wraps=self.provider.handle) as calls:
            with patch.object(self.core, "db", side_effect=AssertionError):
                self.assertEqual(self.alert(), {"pending": 18, "checked": 17, "expected": len(self.provider.groups)})
            self.assertEqual(calls.call_count, 1)
            self.assertTrue(calls.call_args.args[0].url.path.endswith("/groups/query"))
        self.assertFalse(self.provider.writes)

    def test_alert_distinguishes_zero_partial_and_unavailable(self):
        with patch.dict(self.provider.groups[self.two], privacyStatus="PUBLIC"):
            self.assertEqual(self.alert(), {"pending": 1, "checked": 16, "expected": len(self.provider.groups)})
        with patch.dict(self.provider.groups[self.one], slug="wrong"):
            self.assertEqual(self.alert(), {"pending": 0, "checked": 16, "expected": len(self.provider.groups)})
        self.provider.rows[self.provider.groups[self.one]["id"]].clear()
        self.assertEqual(self.alert(), {"pending": 0, "checked": 17, "expected": len(self.provider.groups)})
        self.provider.mode = "outage"
        self.assertEqual(self.alert(), {"pending": None, "checked": 0, "expected": len(self.provider.groups)})

    def test_alert_requires_exact_account_mode_and_origin(self):
        self.assertEqual(self.api.get(PATH + "/alert").status_code, 403)
        for key, value in [("role", "Client Executive"), ("tenant_id", 9), ("user_id", 8),
                           ("auth_mode", "session"), ("clearance", "Sensitive")]:
            with patch.dict(self.core.ctx, {key: value}):
                self.alert(403)
        for mode in ("", "read"):
            with patch.dict(os.environ, SALUS_BOARD_MODE=mode):
                self.alert(403)
        self.transport.assert_not_called()

    def test_alert_rechecks_scope_after_the_network_read(self):
        original = self.provider.handle
        def revoked(request):
            response = original(request)
            self.core.ctx["user_id"] = 8
            return response
        with patch.object(self.provider, "handle", side_effect=revoked):
            self.alert(403)

    def test_matching_status_required_on_independent_readback(self):
        for action in ("approve", "reject"):
            for mode in ("different", "withdrawn", "missing"):
                with self.subTest(action=action, mode=mode):
                    self.provider.mode = mode
                    key = list(self.provider.groups)[len(self.provider.writes) + 1]
                    self.provider.add(key)
                    row = dict(topic=key, decision=action, **self.sync()[key][0])
                    n = len(self.provider.writes)
                    self.post(row, 503)
                    self.post(row, 409)
                    self.assertEqual(len(self.provider.writes), n+1)
        with closing(self.core.db()) as conn:
            self.assertEqual({r[0] for r in conn.execute("SELECT action FROM trial_log")}, {"BOARD_INTENT"})

    def test_all_boards_and_no_public_leak(self):
        for t in list(self.provider.groups)[1:]:
            self.provider.add(t)
        self.assertEqual(sum(map(len, self.sync().values())), 17)
        r = self.api.get("/api/admin/discovery")
        self.assertTrue(r.json()["board_requests_enabled"])
        self.assertNotIn(MID, r.text)
        self.assertNotIn("ticket", r.text)
        self.assertFalse(self.provider.writes)

    def test_optional_decline_reason(self):
        note = "This discussion is for exercise participants."
        d = dict(self.decision("reject"), reason="  " + note + "  ")
        r = self.post(d, 200)
        self.assertEqual(self.provider.writes[0][2], {"rejections": [{"memberId": MID, "reason": note}]})
        self.assertNotIn(note, r.text)
        with closing(self.core.db()) as c:
            for table in ("trial_log", "discovery_board_review"):
                self.assertNotIn(note, str([tuple(row) for row in c.execute("SELECT * FROM " + table)]))
        self.post(d, 409)
        self.assertEqual(len(self.provider.writes), 1)

    def test_blank_reason_and_invalid_input(self):
        d = self.decision("reject")
        self.post(dict(d, decision="approve", reason="No"), 400)
        self.post(dict(d, reason="<a>link</a>"), 400)
        self.post(dict(d, reason="x" * 1001), 422)
        self.post(dict(d, reason=123), 422)
        self.assertFalse(self.provider.writes)
        self.post(dict(d, reason="   "), 200)
        self.assertEqual(self.provider.writes[0][2]["rejections"][0]["reason"], " ")

    def test_separate_decisions_and_audit(self):
        self.provider.add(self.two)
        d = self.decision()
        self.assertEqual(self.post(d, 200).json()["status"], "APPROVED")
        r = self.sync()
        self.assertEqual(r[self.one], [])
        self.assertEqual(len(r[self.two]), 1)
        self.post(dict(topic=self.two, decision="reject", **r[self.two][0]), 200)
        self.assertEqual(self.provider.writes, [
            ("approve", self.provider.groups[self.one]["id"], {"memberIds": [MID]}),
            ("reject", self.provider.groups[self.two]["id"], {"rejections": [{"memberId": MID, "reason": " "}]})])
        with closing(self.core.db()) as c:
            logs = [tuple(x) for x in c.execute("SELECT * FROM trial_log")]
        self.assertEqual([i[1] for i in logs], ["BOARD_INTENT","BOARD_APPROVED","BOARD_INTENT","BOARD_REJECTED"])
        self.assertNotIn(MID, str(logs))
        self.assertNotIn(d["ticket"], str(logs))

    def test_forbidden_and_no_background_action(self):
        d = self.decision()
        for patching in (patch.dict(self.core.ctx, tenant_id=8), patch.dict(self.core.ctx, user_id=8),
                         patch.dict(self.core.ctx, role="Client Executive"), patch.dict(self.core.ctx, auth_mode="session"),
                         patch.dict(self.core.ctx, clearance="Standard"), patch.dict(os.environ, SALUS_BOARD_MODE="")):
            with patching:
                self.assertEqual(self.api.post(PATH+"/sync", headers=HEADERS, json={}).status_code, 403)
                self.post(d, 403)
        self.assertEqual(self.api.post(PATH+"/decide", json=d).status_code, 403)
        self.assertEqual(self.transport.call_count, 1)
        self.assertFalse(self.provider.writes)

    def test_read_only_and_disabled(self):
        d = self.decision()
        with patch.dict(os.environ, SALUS_BOARD_MODE="read"):
            self.assertIsNone(self.sync()[self.one][0]["ticket"])
            self.post(d, 403)
        with patch.dict(os.environ, SALUS_BOARD_MODE="off"):
            self.assertNotIn("board_requests_enabled", self.api.get("/api/admin/discovery").json())
        self.assertFalse(self.provider.writes)

    def test_wrong_board_member_and_extra_fields(self):
        self.provider.add(self.two)
        d = self.decision()
        for update, code in ((dict(topic=self.two),409),(dict(member=OTHER),409),(dict(topic="test"),404),
                             (dict(extra=True),422),(dict(decision="approveAll"),422),(dict(ticket="0"*48),409)):
            self.post({**d, **update}, code)
        self.assertFalse(self.provider.writes)

    def test_use_once_and_parallel(self):
        d = self.decision()
        with ThreadPoolExecutor(max_workers=2) as pool:
            status = list(pool.map(lambda _: self.api.post(PATH+"/decide",json=d,headers=HEADERS).status_code, range(2)))
        self.assertEqual(sorted(status), [200,409])
        self.post(d,409)
        self.assertEqual(len(self.provider.writes), 1)

    def test_disappeared_and_resubmitted(self):
        d = self.decision()
        self.provider.rows[self.provider.groups[self.one]["id"]].clear()
        self.assertFalse(self.sync()[self.one])
        self.provider.add(self.one)
        self.assertNotEqual(d["ticket"], self.decision()["ticket"])
        self.post(d,409)
        self.assertFalse(self.provider.writes)

    def test_expired_or_canceled(self):
        d = self.decision()
        now = queue.time.time()
        with patch.object(queue.time,"time",return_value=now+125):
            self.post(d,409)
        self.provider.rows[self.provider.groups[self.one]["id"]][0]["status"]="CANCELED"
        self.post(d,409)
        self.assertFalse(self.provider.writes)

    def test_drift(self):
        d = self.decision()
        for change in ({"privacyStatus":"PUBLIC"}, {"slug":"replacement"},
                       {"accessRestriction":{"type":"NONE"}}):
            with patch.dict(self.provider.groups[self.one],change):
                self.assertIsNone(self.sync()[self.one])
                self.post(d,503)
        self.assertFalse(self.provider.writes)

    def test_incomplete_or_outage_is_not_empty(self):
        self.provider.mode="wrongcount"
        self.assertIsNone(self.sync()[self.one])
        self.provider.mode="outage"
        self.assertEqual(self.api.post(PATH+"/sync",headers=HEADERS,json={}).status_code,503)

    def test_unknown_outcome_remains_held(self):
        d=self.decision()
        self.provider.mode="timeout"
        self.post(d,503)
        self.post(d,409)
        self.assertIsNone(self.sync()[self.one][0]["ticket"])
        self.assertEqual(len(self.provider.writes),1)

    def test_did_not_reconcile(self):
        d=self.decision()
        self.provider.mode="unchanged"
        self.post(d,503)
        self.assertIsNone(self.sync()[self.one][0]["ticket"])

    def test_wrong_receipt(self):
        self.provider.mode="wrongid"
        self.post(self.decision(),503)

    def test_duplicate_or_paginated(self):
        for i in range(103):
            self.provider.add(self.one, "12345678-0000-0000-0000-%012d" % i)
        self.assertEqual(len(self.sync()[self.one]),104)
        self.provider.add(self.one)
        self.assertIsNone(self.sync()[self.one])

    def test_audit_required(self):
        d=self.decision()
        self.core.fail=True
        self.post(d,503)
        self.assertEqual(self.provider.writes,[])

    def test_partial_status_missing_counts(self):
        with patch.object(self.provider, "group", side_effect=lambda data: dict(data)):
            self.assertTrue(all(value is None for value in self.sync().values()))
            self.assertFalse(self.provider.writes)

    def test_malformed_identity_has_no_effect(self):
        for member in ("../example", "not-a-member", None):
            self.provider.rows[self.provider.groups[self.one]["id"]][0]["siteMemberId"]=member
            self.assertIsNone(self.sync()[self.one])
        self.assertFalse(self.provider.writes)

    def test_scope_is_never_inferred(self):
        for settings in ({"SALUS_BOARD_TENANT_ID":"0"},{"SALUS_BOARD_REVIEWER_ID":"7,8"},
                         {"SALUS_BOARD_MODE":"enabled"}, {"SALUS_BOARD_REVIEWER_ID":""}):
            with patch.dict(os.environ, settings):
                self.assertNotIn("board_requests_enabled",self.api.get("/api/admin/discovery").json())
                self.assertEqual(self.api.post(PATH+"/sync",headers=HEADERS,json={}).status_code,403)
        self.assertFalse(self.transport.called)

    def exercise(self, reason="Fictional text", **extra):
        return self.api.post(PATH + "/practice-email", headers=HEADERS,
                             json=dict(action="decline-fictional-request", reason=reason, **extra))

    def configure_exercise(self):
        self.core.ctx["username"] = "Operator@example.invalid"
        self.enterContext(patch.object(queue, "PRACTICE_ADDRESS_SHA256",
                          queue.hashlib.sha256(b"operator@example.invalid").hexdigest()))
        return self.enterContext(patch.object(queue, "send_exercise", return_value=(True, "")))

    def test_exercise_is_single_use_and_separate_from_real_decisions(self):
        mail = self.configure_exercise()
        self.assertTrue(self.api.post(PATH + "/sync", headers=HEADERS, json={}).json()["email_exercise"])
        before = self.transport.call_count
        result = self.exercise("  Fictional text  ")
        self.assertEqual(result.json(), {"submitted": True})
        self.assertEqual(self.exercise().status_code, 409)
        self.assertEqual(self.transport.call_count, before)
        mail.assert_awaited_once_with("operator@example.invalid", "Fictional text")
        self.assertNotIn("email_exercise", self.api.post(PATH + "/sync", headers=HEADERS, json={}).json())
        self.assertFalse(self.provider.writes)
        with closing(self.core.db()) as c:
            rows = c.execute("SELECT * FROM discovery_board_review").fetchall()
            self.assertEqual(len(rows), 2)
            self.assertNotIn("Fictional text", str([tuple(r) for r in rows]))

    def test_exercise_blocks_recipient_overrides_and_bad_inputs(self):
        mail = self.configure_exercise()
        for key in ("address", "email", "topic", "ticket", "member", "decision"):
            self.assertEqual(self.exercise(**{key: "other"}).status_code, 422)
        for text in ("", "  ", "a" * 1001, "<a>", "x\x00y"):
            self.assertIn(self.exercise(text).status_code, (400, 422))
        mail.assert_not_called()

    def test_exercise_requires_exact_assigned_login_and_browser(self):
        mail = self.configure_exercise()
        self.assertEqual(self.api.post(PATH + "/practice-email",
            json={"action":"decline-fictional-request", "reason":"example"}).status_code, 403)
        for changes in ({"username":"elsewhere@example.invalid"}, {"user_id":9},
                        {"tenant_id":8}, {"auth_mode":"session"}, {"clearance":"Standard"}):
            with patch.dict(self.core.ctx, changes):
                self.assertEqual(self.exercise().status_code, 403)
        with patch.dict(os.environ, SALUS_BOARD_MODE="read"):
            self.assertEqual(self.exercise().status_code, 403)
        mail.assert_not_called()

    def test_exercise_ambiguous_delivery_never_retries(self):
        mail = self.configure_exercise()
        mail.side_effect = TimeoutError("test")
        self.assertEqual(self.exercise().status_code, 503)
        self.assertEqual(self.exercise().status_code, 409)
        self.assertEqual(mail.await_count, 1)
        self.transport.assert_not_called()

    def test_exercise_simultaneous_taps_send_once(self):
        mail = self.configure_exercise()
        with ThreadPoolExecutor(max_workers=2) as pool:
            codes = list(pool.map(lambda _: self.exercise().status_code, range(2)))
        self.assertEqual(sorted(codes), [200, 409])
        self.assertEqual(mail.await_count, 1)
        self.transport.assert_not_called()

    def test_exercise_cannot_send_without_audit(self):
        mail = self.configure_exercise()
        self.core.fail = True
        self.assertEqual(self.exercise().status_code, 500)
        mail.assert_not_called()
