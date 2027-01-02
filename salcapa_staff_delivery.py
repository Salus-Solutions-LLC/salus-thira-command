"""Worker-side initiator binding. No HTTP entry point or caller-supplied From address."""
from dataclasses import dataclass
import re
from time import time
from uuid import UUID

from salcapa_graph_sender import Assignment, address
from salcapa_library_mail import NAMES, require
from salcapa_mail_release import Delivery, deliver


@dataclass(frozen=True)
class StaffRoute:
    tenant: int
    user: int
    subject_pin: str
    mailbox: str
    workload: str


def validate(routes):
    """Use only the protected directory. One identity per worker and person."""
    rows = tuple(routes)
    require(rows and all(type(r) is StaffRoute for r in rows))
    for row in rows:
        require(all(type(i) is int and i > 0 for i in (row.tenant, row.user)))
        require(re.fullmatch('[0-9a-f]{64}', row.subject_pin))
        require(address(row.mailbox).lower() == row.mailbox)
        require(str(UUID(row.workload)) == row.workload and UUID(row.workload).int)
    for field in ('subject_pin', 'mailbox', 'workload'):
        require(len({getattr(r, field) for r in rows}) == len(rows))
    require(len({(r.tenant, r.user) for r in rows}) == len(rows))
    return rows


def staff_delivery(gateway, organization, account, directory, approved_lookup):
    """One isolated worker. The private publisher must verify the original actor,
    active permissions and independent release on every read, including at claim.
    No subscriber details are forwarded to the publisher. Never try another worker.
    """
    require(organization in NAMES and callable(directory) and callable(approved_lookup))
    program = gateway.programs[organization]
    initial = None
    def lookup():
        nonlocal initial
        result = approved_lookup()
        if result is None:
            return None
        actor, item = result
        require(type(actor) is StaffRoute and type(item) is Delivery)
        require(actor in validate(directory()))
        if initial is None:
            initial = actor
        require(initial == actor)
        binding = program.sender.binding
        require(type(binding) is Assignment and binding.expires > time())
        require((actor.tenant, actor.mailbox, actor.workload) ==
                (binding.tenant, binding.sender.lower(), binding.client_id))
        require(item.organization == binding.organization == organization)
        require(item.scope == binding.scope == program.scope and item.entry == binding.entry)
        require(program.sender.verified_for(item.scope, organization, item.entry) is True)
        return item
    return deliver(gateway, organization, account, lookup)
