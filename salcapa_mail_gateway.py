"""One protected ASGI entry point for three isolated program preference pages.

Run behind the approved HTTPS rate limiter. Only the six subscription tables and
the restricted program projection are required. No sender actions are exposed.
"""
from contextlib import closing
from urllib.parse import urlsplit
from starlette.responses import Response

from salcapa_library_mail import NAMES, ProgramMail, require
from salcapa_graph_sender import GraphSender
from salcapa_sender_directory import Directory
from salcapa_preference_projection import PreferenceProfiles


class PreferenceGateway:
    @classmethod
    def managed(cls, bindings, lookup_profiles, topic_projection, verify, application, help_page, *,
                host, verify_database, key_versions, load_keys, worker_role=None):
        """Protected startup only. Do not register this constructor as an HTTP endpoint."""
        from salcapa_mail_connection import subscription_database, ROLE, DATABASE
        from salcapa_programs import preference_page
        import time

        entries = tuple(bindings)
        require(len(entries) == len(NAMES) and {a.organization for a in entries} == set(NAMES))
        require(len({(a.sender, a.tenant, a.client_id) for a in entries}) == 1)
        require(len({a.profile for a in entries}) == len(NAMES))
        tenant, client = entries[0].tenant, entries[0].client_id
        profile_ids = {a.organization: a.profile for a in entries}
        role = ROLE if worker_role is None else worker_role
        database = subscription_database(host, client, verify_database, worker_role=role)
        require(verify_database(host, DATABASE, role, client) is True)
        for binding in entries:
            require(binding.expires > time.time() and binding.entry
                    and preference_page(tenant, binding.profile) == binding.entry
                    and verify(binding) is True)
        with closing(PreferenceProfiles(tenant, profile_ids, lookup_profiles)) as source:
            from salcapa_programs import state
            state(source, tenant)
            from salcapa_preference_projection import subscription_catalog
            catalog = subscription_catalog(topic_projection, source.expected)
        encryption_key, index_key = load_keys(client, key_versions)
        return cls(entries, lookup_profiles, database, catalog, verify, encryption_key,
                   index_key, application, help_page)

    def __init__(self, bindings, lookup_profiles, database, catalog, verify, encryption_key,
                 index_key, application, help_page):
        entries = list(bindings)
        require(len(entries) == len(NAMES) and {a.organization for a in entries} == set(NAMES))
        require(len({(a.sender, a.tenant, a.client_id) for a in entries}) == 1)
        require(len({a.scope for a in entries}) == len(NAMES))
        # The worker receives a metadata lookup only. Never accept an application DB
        # connection as the source used by ProgramMail or the request handlers.
        require(callable(lookup_profiles))
        tenant = entries[0].tenant
        assigned = {entry.organization: entry.profile for entry in entries}

        def connect():
            return PreferenceProfiles(tenant, assigned, lookup_profiles)

        self.connect = connect
        self.routes, self.programs = {}, {}
        self.directory = Directory(database, encryption_key, index_key)
        with closing(self.connect()) as db:
            for binding in entries:
                sender = GraphSender(binding, self.directory, verify)
                program = ProgramMail(db, database, binding.tenant, binding.organization,
                                      binding.profile, catalog, sender)
                url = urlsplit(program.entry)
                require(url.scheme == "https" and not url.query and not url.fragment)
                # A Salus board request cannot stand in for a partner's board.
                board = application if binding.organization == "salus" else None
                portal = program.portal(board, help_page, self.connect)
                for suffix in ("", "/link", "/verify", "/save"):
                    route = url.netloc, url.path.rstrip("/") + suffix
                    require(route not in self.routes)
                    self.routes[route] = program, portal
                self.programs[binding.organization] = program
        self.directory.purge_expired()

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan":
            msg = await receive()
            if msg["type"] == "lifespan.startup":
                await send({"type":"lifespan.startup.complete"})
                await receive()
            await send({"type":"lifespan.shutdown.complete"})
            return
        if scope["type"] != "http":
            await send({"type":"websocket.close","code":1008})
            return
        hosts = [v.decode("latin1").lower() for k,v in scope["headers"] if k.lower() == b"host"]
        path = scope["path"]
        if scope["method"] == "GET" and path.endswith("/") and not path.endswith("//"):
            canonical = path[:-1]
            if any(urlsplit(p.entry).path.rstrip("/") == canonical for p in self.programs.values()):
                path = canonical
                scope = {**scope, "path": path, "raw_path": path.encode("ascii")}
        key = (hosts[0], path) if len(hosts) == 1 else None
        status = 404
        if scope["scheme"] == "https" and not scope.get("query_string") and key in self.routes:
            program, portal = self.routes[key]
            try:
                from starlette.concurrency import run_in_threadpool
                await run_in_threadpool(self._check, program)
            except Exception:
                status = 503
            else:
                return await portal(scope, receive, send)
        await Response(status_code=status, headers={"Cache-Control":"no-store"})(scope, receive, send)

    def _check(self, program):
        with closing(self.connect()) as db:
            program.check(db)
        self.directory.purge_expired()
