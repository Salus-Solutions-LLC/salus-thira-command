"""Dedicated subscription connection. Only protected operator configuration is accepted."""
from ipaddress import IPv4Address, IPv4Network
import os
import re
import socket
from uuid import UUID

from azure.identity import ManagedIdentityCredential
import psycopg

from salcapa_mail_store import MailDatabase

ROLE = "salcapa-library-send"
DATABASE = "salcapa_library_mail"
SCOPE = "https://ossrdbms-aad.database.windows.net/.default"
NETWORKS = tuple(map(IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))


def subscription_database(host, client_id, verify_assignment, *, worker_role=ROLE):
    """Pin the existing server and worker identity. Never take values from a request.

    verify_assignment must independently confirm the approved server, identity
    and role binding for this workload before every connection. No application
    credentials, local SQLite, public endpoint or default identity fallback.
    """
    if type(worker_role) is not str or worker_role not in (ROLE, ROLE+"-02"):
        raise PermissionError("Unapproved delivery identity")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]\.postgres\.database\.azure\.com", host):
        raise ValueError("Expected a single Azure PostgreSQL server")
    if str(UUID(client_id)) != client_id or not callable(verify_assignment):
        raise ValueError("Expected a verified managed identity")

    def connect():
        if verify_assignment(host, DATABASE, worker_role, client_id) is not True:
            raise PermissionError("Subscription binding is not verified")
        # A worker must not inherit the main application's libpq configuration.
        if any(key.upper().startswith("PG") for key in os.environ):
            raise PermissionError("Unexpected PostgreSQL environment override")
        endpoints = socket.getaddrinfo(host, 5432, type=socket.SOCK_STREAM)
        addresses = {item[4][0] for item in endpoints}
        if len(addresses) != 1:
            raise PermissionError("Expected one private server address")
        ip = IPv4Address(addresses.pop())
        if not any(ip in network for network in NETWORKS):
            raise PermissionError("Expected private database routing")
        # Pin the resolved address while retaining the host for TLS verification.
        with ManagedIdentityCredential(client_id=client_id) as credential:
            token = credential.get_token(SCOPE)
            if not token.token:
                raise PermissionError("Missing subscription identity")
            return psycopg.connect(
                host=host, hostaddr=str(ip), port=5432, dbname=DATABASE, user=worker_role,
                password=token.token, sslmode="verify-full", sslrootcert="system",
                gssencmode="disable", connect_timeout=5, autocommit=False,
            )

    return MailDatabase(connect, worker_role)
