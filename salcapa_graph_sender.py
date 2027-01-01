"""Send-only transport for the protected program worker. Never mount as an HTTP send API."""
from dataclasses import dataclass
import json
import re
import time
from urllib.parse import quote
from uuid import UUID

import httpx
from azure.identity import ManagedIdentityCredential
from salcapa_library_mail import NAMES, require, topic_destination
from salcapa_programs import preference_page


def address(value):
    require(isinstance(value, str) and len(value) <= 254 and
            re.fullmatch(r"[A-Za-z0-9_+.-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}", value))
    return value


@dataclass(frozen=True)
class Assignment:
    """Supplied by the protected operator after independent permission readback."""
    tenant: int
    profile: str
    organization: str
    entry: str
    sender: str
    client_id: str
    expires: int

    @property
    def scope(self):
        return f"{self.tenant}:{self.profile}"


class GraphSender:
    """No recipient search, mailbox reads, attachments, caller-supplied URLs or automatic retries.

    The protected directory holds the address mapping, suppression list and atomic rate limits.
    The assignment verifier must independently check the exact mailbox, identity and program.
    """
    def __init__(self, binding, directory, verifier):
        require(binding.organization in NAMES and str(UUID(binding.client_id)) == binding.client_id)
        address(binding.sender)
        self.binding, self.directory, self.verifier = binding, directory, verifier
        self.endpoint = "https://graph.microsoft.com/v1.0/users/" + quote(binding.sender, safe="") + "/sendMail"

    def verified_for(self, scope, org, entry):
        b = self.binding
        return (scope == b.scope and org == b.organization and entry == b.entry
                and b.expires > time.time() and preference_page(b.tenant, b.profile) == b.entry
                and self.verifier(b) is True)

    def active(self, scope):
        return self.verified_for(scope, self.binding.organization, self.binding.entry)

    def allow_request(self, scope, email, host):
        try:
            address(email)
        except ValueError:
            return False
        return (self.active(scope) and bool(host) and self.directory.reserve(scope, email, host) is True)

    def confirm(self, db, scope, account):
        return self.active(scope) and self.directory.confirm(db, scope, account) is True

    def allows(self, scope, account):
        return self.active(scope) and self.directory.allowed(scope, account) is True

    def _post(self, scope, to, subject, body, guard, *, newsletter=False):
        address(to)
        require(self.active(scope))
        with ManagedIdentityCredential(client_id=self.binding.client_id) as credential:
            token = credential.get_token("https://graph.microsoft.com/.default").token
        if not self.active(scope) or guard() is not True:
            return "blocked"
        message = dict(subject=subject, body=dict(contentType="HTML" if newsletter else "Text", content=body))
        message["bccRecipients" if newsletter else "toRecipients"] = [dict(emailAddress=dict(address=to))]
        try:
            with httpx.Client(timeout=15, follow_redirects=False, trust_env=False) as client:
                reply = client.post(self.endpoint, headers={"Authorization": "Bearer " + token},
                                    json={"message": message, "saveToSentItems": False})
        except httpx.HTTPError:
            return "unknown"
        if reply.status_code == 202:
            return "accepted"
        return "rejected" if 400 <= reply.status_code < 500 else "unknown"

    def issue_private_link(self, scope, email, url):
        b = self.binding
        require(self.active(scope) and re.fullmatch(re.escape(b.entry.rstrip("/")) + r"#[A-Za-z0-9_-]{43}", url))
        ref = self.directory.consume_reservation(scope, address(email))
        if not ref:
            return None
        require(re.fullmatch(r"[A-Za-z0-9_-]{12,160}", ref))
        name = NAMES[b.organization]
        result = self._post(scope, email, name + " email preferences",
                            f"Manage your {name} email preferences using this private link within 15 minutes.\n\n"
                            + url + "\n\nIf you did not request this link, ignore this message. No subscription has changed.",
                            lambda: self.directory.matches(scope, ref, email))
        return ref if result == "accepted" else None

    def publication(self, mail, db, account, scope, version, kinds, interval, approve):
        require(mail.sender is self and mail.scope == self.binding.scope and self.active(mail.scope))
        recipient = self.directory.resolve(mail.scope, account)
        require(self.directory.matches(mail.scope, account, address(recipient)) is True)
        key = json.loads(scope)[2]
        require(isinstance(key, str) and re.fullmatch("[a-z0-9-]+", key) and key in mail.catalog)
        name = NAMES[self.binding.organization]
        body = (f"A new {name} item is available in the Discovery Library.\n\n"
                + topic_destination(self.binding.organization, key)
                + "\n\nManage preferences or unsubscribe\n" + mail.entry)

        def claim():
            return (self.directory.matches(mail.scope, account, recipient) is True and
                    mail.claim_publication(db, account, scope, version, kinds, interval, approve))

        return self._post(mail.scope, recipient, name + " Discovery Library update", body, claim)

    def newsletter(self, mail, db, account, key, revision, approve):
        from datetime import date
        from salcapa_newsletter import Issue, render
        require(mail.sender is self and mail.scope == self.binding.scope)
        row = mail.check(db).get(key)
        require(row and row["revision"] == revision and row["profile"] == mail.profile)
        recipient = self.directory.resolve(mail.scope, account)
        require(self.directory.matches(mail.scope, account, address(recipient)) is True)
        day = date.fromisoformat(row["planned"]) if row.get("planned") else None
        html, draft = render(row["title"], Issue.model_validate(row["issue"]), day, preferences=mail.entry)
        require(draft and mail.entry in html)

        def claim():
            return (self.directory.matches(mail.scope, account, recipient) is True and
                    mail.check(db).get(key) == row and
                    mail.claim_newsletter(db, account, key, revision, approve))

        return self._post(mail.scope, recipient, row["title"], html, claim, newsletter=True)
