"""Complete one Azure Entra administrator write for an owned synthetic server."""
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from http.client import HTTPException
import json
import re
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from tools.check_v3319_server import verify_admin


ARM = "https://management.azure.com"
API_VERSION = "2024-08-01"
UUID = r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"
RETRYABLE_READ = {0, 408, 429, 500, 502, 503, 504}
PENDING = {"Accepted", "Creating", "InProgress", "Running", "Updating"}


@dataclass
class Response:
    status: int
    headers: dict
    body: dict


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class HandoffError(Exception):
    """An authentication, provider, transport, or contract failure."""


def admin_target(scope, server, principal, identity, tenant):
    scope_match = re.fullmatch(rf"/subscriptions/({UUID})/resourceGroups/rg-salcapa-dev", scope)
    run_match = re.fullmatch(r"salcapa-pitr319-([0-9]{6,16})-[sr]", server)
    if not scope_match or not run_match or not re.fullmatch(UUID, principal) or not re.fullmatch(UUID, tenant):
        raise HandoffError("Invalid exercise administrator scope.")
    if identity != f"salcapa-pitr319-{run_match[1]}-id":
        raise HandoffError("Invalid exercise identity.")
    path = f"{scope}/providers/Microsoft.DBforPostgreSQL/flexibleServers/{server}/administrators/{principal}"
    return scope_match[1], f"{ARM}{path}?api-version={API_VERSION}"


def operation_target(url, subscription):
    if url.startswith("/") and not url.startswith("//"):
        url = ARM + url
    try:
        parsed = urlsplit(url)
    except ValueError:
        raise HandoffError("Azure returned an invalid operation URL.") from None
    scope = rf"/subscriptions/{re.escape(subscription)}(?:/resourceGroups/rg-salcapa-dev)?"
    operation = r"/providers/Microsoft\.DBforPostgreSQL/locations/southcentralus/(?:azureAsyncOperation|operations|operationStatuses|operationResults)/[a-zA-Z0-9_-]+"
    if (
        parsed.scheme != "https" or parsed.netloc.lower() != "management.azure.com"
        or parsed.fragment or not re.fullmatch(scope + operation, parsed.path, re.IGNORECASE)
    ):
        raise HandoffError("Azure returned an operation URL outside the exercise scope.")
    return url


def arm_client(subscription):
    try:
        result = subprocess.run(
            ["az", "account", "get-access-token", "--subscription", subscription,
             "--resource", ARM + "/", "--query", "accessToken", "-o", "tsv"],
            capture_output=True, text=True, check=True, timeout=25,
        )
    except (OSError, subprocess.SubprocessError):
        raise HandoffError("Could not obtain an Azure Resource Manager access token.") from None
    token = result.stdout.strip()
    if not token or any(character.isspace() for character in token):
        raise HandoffError("Azure Resource Manager access token is unavailable.")
    opener = build_opener(NoRedirect())

    def send(method, url, payload, timeout):
        headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}
        if payload is not None:
            headers["Content-Type"] = "application/json"
        request = Request(url, data=payload, headers=headers, method=method)
        try:
            response = opener.open(request, timeout=timeout)
        except HTTPError as error:
            response = error
        except (OSError, HTTPException):
            return Response(0, {}, {})
        try:
            with response:
                try:
                    content = json.loads(response.read(1024 * 1024))
                except (ValueError, OSError, HTTPException):
                    content = {}
                return Response(response.status, {k.lower(): v for k, v in response.headers.items()},
                                content if isinstance(content, dict) else {})
        except (OSError, HTTPException):
            return Response(0, {}, {})

    return send


def log_response(stage, response):
    error = response.body.get("error")
    code = error.get("code") if isinstance(error, dict) else response.body.get("code")
    request = response.headers.get("x-ms-request-id", "")
    clean_code = code if isinstance(code, str) and re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}", code) else "-"
    clean_request = request if re.fullmatch(UUID, request) else "-"
    status = response.status if response.status else "transport failure"
    print(f"{stage}: HTTP {status}; provider code {clean_code}; request ID {clean_request}.", flush=True)


def retry_delay(response):
    value = response.headers.get("retry-after", "")
    if re.fullmatch(r"[0-9]{1,9}", value):
        return max(1, int(value))
    try:
        when = parsedate_to_datetime(value)
        return max(1, (when - datetime.now(timezone.utc)).total_seconds())
    except (ValueError, TypeError, OverflowError):
        return 5


def operation_state(response):
    props = response.body.get("properties")
    state = response.body.get("status") or (props.get("provisioningState") if isinstance(props, dict) else None)
    if state is not None and not isinstance(state, str):
        raise HandoffError("Azure returned an invalid administrator operation state.")
    return state


def complete_admin(send, scope, server, principal, identity, tenant, *, clock=time.monotonic, sleep=time.sleep):
    subscription, grant_url = admin_target(scope, server, principal, identity, tenant)
    deadline = clock() + 180

    def request(stage, method, url, payload=None):
        remaining = deadline - clock()
        if remaining <= 0:
            raise HandoffError(f"{stage} reached its deadline.")
        response = send(method, url, payload, min(25, remaining))
        log_response(stage, response)
        return response

    def wait(stage, response):
        delay = retry_delay(response)
        if clock() + delay >= deadline:
            raise HandoffError(f"{stage} reached its deadline.")
        sleep(delay)

    payload = json.dumps({"properties": {
        "principalName": identity, "principalType": "ServicePrincipal", "tenantId": tenant,
    }}).encode("utf-8")
    write = request("Administrator PUT", "PUT", grant_url, payload)
    if write.status not in (200, 201, 202, 204):
        raise HandoffError("Administrator write was not accepted. No second write was sent.")

    state = operation_state(write)
    if write.status == 202 or state in PENDING:
        async_url = write.headers.get("azure-asyncoperation")
        location_url = write.headers.get("location")
        if not (async_url or location_url):
            raise HandoffError("Accepted administrator write did not return a status URL.")
        poll_url = operation_target(async_url or location_url, subscription)
        prior = write
        while True:
            wait("Administrator operation", prior)
            prior = request("Administrator operation GET", "GET", poll_url)
            state = operation_state(prior)
            if prior.status in RETRYABLE_READ or (prior.status == 202 and (state is None or state in PENDING)):
                continue
            if prior.status in (200, 201, 204) and (
                state == "Succeeded" or (state is None and async_url is None and not prior.body.get("error"))
            ):
                break
            if prior.status == 200 and state in PENDING:
                continue
            raise HandoffError("Administrator operation did not succeed.")
    elif state not in (None, "Succeeded"):
        raise HandoffError("Administrator write returned an unsuccessful state.")

    while True:
        grant = request("Administrator readback GET", "GET", grant_url)
        if grant.status in RETRYABLE_READ or grant.status == 404:
            wait("Administrator readback", grant)
            continue
        if grant.status != 200:
            raise HandoffError("Administrator readback returned a terminal error.")
        try:
            matches = verify_admin(grant.body, scope, server, principal, identity, tenant)
        except (AttributeError, KeyError, TypeError):
            matches = False
        if not matches:
            raise HandoffError("Administrator readback did not match the exact expected grant.")
        print("Temporary Entra administrator operation complete and exact grant verified.", flush=True)
        return


if __name__ == "__main__":
    try:
        args = sys.argv[1:]
        subscription_id, _ = admin_target(*args)
        complete_admin(arm_client(subscription_id), *args)
    except (HandoffError, TypeError) as error:
        sys.exit(str(error))
