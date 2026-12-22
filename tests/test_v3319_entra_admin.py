"""Offline ARM responses for the synthetic Entra administrator handoff."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from tools.v3319_entra_admin import ARM, HandoffError, Response, admin_target, complete_admin


SUB = "01234567-0000-0000-0000-0123456789ab"
SCOPE = f"/subscriptions/{SUB}/resourceGroups/rg-salcapa-dev"
SERVER = "salcapa-pitr319-12345678-s"
IDENTITY = "salcapa-pitr319-12345678-id"
PRINCIPAL = "01234567-0000-0000-0000-0123456789ac"
TENANT = "01234567-0000-0000-0000-0123456789ad"
REQUEST_ID = "01234567-0000-0000-0000-0123456789ae"
ARGS = SCOPE, SERVER, PRINCIPAL, IDENTITY, TENANT
GRANT = admin_target(*ARGS)[1]
PREFIX = f"/subscriptions/{SUB}/providers/Microsoft.DBforPostgreSQL/locations/southcentralus"
ASYNC = f"{ARM}{PREFIX}/azureAsyncOperation/mock-id?api-version=2025-06-01-preview"
LOCATION = f"{PREFIX}/operationResults/mock-id?api-version=2025-06-01-preview"


def reply(status, body=None, **headers):
    return Response(status, {"x-ms-request-id": REQUEST_ID, **headers}, body or {})


def grant_response(**overrides):
    return reply(200, {
        "id": GRANT.removeprefix(ARM).split("?")[0],
        "properties": {"objectId": PRINCIPAL, "tenantId": TENANT, "principalName": IDENTITY,
                       "principalType": "ServicePrincipal", **overrides},
    })


class FakeARM:
    def __init__(self, responses, default=None):
        self.responses = iter(responses)
        self.default = default
        self.calls = []
        self.now = 0
        self.output = StringIO()

    def send(self, method, url, payload, timeout):
        self.calls.append((self.now, method, url, payload, timeout))
        response = next(self.responses, self.default)
        if response is None:
            raise AssertionError("Unexpected extra ARM request")
        return response

    def sleep(self, seconds):
        self.now += seconds

    def complete(self):
        with redirect_stdout(self.output):
            complete_admin(self.send, *ARGS, clock=lambda: self.now, sleep=self.sleep)


class AdministratorHandoffTests(unittest.TestCase):
    def test_accepted_write_waits_for_terminal_success_before_reading_grant(self):
        mock = FakeARM([
            reply(202, **{"azure-asyncoperation": ASYNC, "location": LOCATION, "retry-after": "50"}),
            reply(200, {"status": "InProgress"}, **{"retry-after": "11"}),
            reply(200, {"status": "Succeeded"}),
            grant_response(),
        ])
        mock.complete()
        self.assertEqual([c[:3] for c in mock.calls], [
            (0, "PUT", GRANT), (50, "GET", ASYNC), (61, "GET", ASYNC), (61, "GET", GRANT),
        ])
        self.assertEqual(json.loads(mock.calls[0][3])["properties"]["principalType"], "ServicePrincipal")
        self.assertIn("Administrator operation GET: HTTP 200", mock.output.getvalue())
        self.assertIn(REQUEST_ID, mock.output.getvalue())

    def test_location_fallback_and_grant_convergence(self):
        mock = FakeARM([
            reply(202, location=LOCATION),
            reply(202),
            reply(204),
            reply(404, {"error": {"code": "AdministratorNotFound"}}),
            grant_response(),
        ])
        mock.complete()
        self.assertEqual([c[2] for c in mock.calls], [GRANT, ARM + LOCATION, ARM + LOCATION, GRANT, GRANT])
        self.assertIn("AdministratorNotFound", mock.output.getvalue())

    def test_throttled_poll_and_transient_readback_are_bounded(self):
        mock = FakeARM([
            reply(202, **{"azure-asyncoperation": ASYNC}),
            reply(429, {"error": {"code": "TooManyRequests"}}, **{"retry-after": "23"}),
            reply(200, {"status": "Succeeded"}),
            reply(503),
            grant_response(),
        ])
        mock.complete()
        self.assertEqual([c[0] for c in mock.calls], [0, 5, 28, 28, 33])

    def test_overlong_retry_after_stops_without_poll_or_second_write(self):
        mock = FakeARM([reply(202, **{"azure-asyncoperation": ASYNC, "retry-after": "181"})])
        with self.assertRaisesRegex(HandoffError, "deadline"):
            mock.complete()
        self.assertEqual([c[1] for c in mock.calls], ["PUT"])

    def test_elapsed_poll_timeout_does_not_read_grant(self):
        mock = FakeARM([reply(202, **{"azure-asyncoperation": ASYNC})],
                       default=reply(200, {"status": "InProgress"}))
        with self.assertRaisesRegex(HandoffError, "deadline"):
            mock.complete()
        self.assertEqual([c[2] for c in mock.calls].count(GRANT), 1)
        self.assertEqual(mock.now, 175)

    def test_permission_denial_stops_and_logs_sanitized_metadata(self):
        for during in ("write", "poll", "readback"):
            with self.subTest(during=during):
                responses = [reply(403, {"error": {"code": "AuthorizationFailed", "message": "private detail"}})]
                if during != "write":
                    responses.insert(0, reply(202, **{"azure-asyncoperation": ASYNC}))
                if during == "readback":
                    responses.insert(1, reply(200, {"status": "Succeeded"}))
                mock = FakeARM(responses)
                with self.assertRaises(HandoffError):
                    mock.complete()
                self.assertEqual(sum(c[1] == "PUT" for c in mock.calls), 1)
                self.assertIn("HTTP 403; provider code AuthorizationFailed", mock.output.getvalue())
                self.assertNotIn("private detail", mock.output.getvalue())

    def test_untrusted_or_missing_operation_reference_never_gets_a_request(self):
        for url in ("https://untrusted.example" + LOCATION,
                    ASYNC.replace(SUB, PRINCIPAL), ASYNC.replace("southcentralus", "eastus"),
                    ASYNC.replace("management.azure.com", "management.azure.com@untrusted.example"),
                    ASYNC.replace("https://", "http://"), ""):
            with self.subTest(url=url):
                mock = FakeARM([reply(202, **{"azure-asyncoperation": url})])
                with self.assertRaises(HandoffError):
                    mock.complete()
                self.assertEqual(len(mock.calls), 1)

    def test_failed_and_unrecognized_operation_states_stop(self):
        for state in ("Failed", "Canceled", "Unexpected", None):
            with self.subTest(state=state):
                mock = FakeARM([reply(202, **{"azure-asyncoperation": ASYNC}), reply(200, {"status": state})])
                with self.assertRaisesRegex(HandoffError, "did not succeed"):
                    mock.complete()
                self.assertEqual([c[2] for c in mock.calls], [GRANT, ASYNC])

    def test_exact_administrator_mismatch_stops_after_async_success(self):
        mock = FakeARM([reply(202, **{"azure-asyncoperation": ASYNC}),
                        reply(200, {"status": "Succeeded"}), grant_response(objectId=TENANT)])
        with self.assertRaisesRegex(HandoffError, "exact expected grant"):
            mock.complete()
        self.assertEqual(len(mock.calls), 3)

    def test_uncertain_write_is_never_replayed(self):
        for status in (0, 429, 502):
            with self.subTest(status=status):
                mock = FakeARM([reply(status)])
                with self.assertRaisesRegex(HandoffError, "No second write"):
                    mock.complete()
                self.assertEqual([c[1] for c in mock.calls], ["PUT"])


if __name__ == "__main__":
    unittest.main()
