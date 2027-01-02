"""Synthetic sessions only. Intercept HTTP before any network access."""
import base64
import hashlib
import os
import unittest
from unittest.mock import patch

import httpx
import salcapa_calendar_session as session
import salcapa_flywheel_episode as episode
import salcapa_flywheel_team as team
from salcapa_flywheel_calendar import CalendarHold

ORG = ("SALUS", "HFTP", "INFRAGARD")


class CalendarMatrix(unittest.TestCase):
    def setUp(self):
        self.addCleanup(session._cache.clear)
        self.hosts = {}
        self.people = []
        cfg = {}
        for i in (11, 12):
            actor = f"1_{i}"
            ctx = dict(tenant_id=1, user_id=i, auth_mode="oidc", _calendar_session=f"session-{i}")
            self.people.append(ctx)
            host = f"example{i}@salus.solutions"
            self.hosts["Bearer "+str(i)*20] = host
            cfg["SALUS_FLY_CALENDAR_PIN_"+actor] = hashlib.sha256(str(i).encode()).hexdigest()
            for org in ORG:
                suffix = actor+"_"+org
                cfg["SALUS_FLY_ORGANIZER_"+suffix] = host
                cfg["SALUS_FLY_ASSIGN_"+suffix] = "lead-host"
        self.enterContext(patch.dict(os.environ, cfg))
        self.enterContext(patch.object(episode, "protected", side_effect=self.key))
        self.enterContext(patch.object(httpx.Client, "send", side_effect=self.fake))

    def fake(self, req, **kwargs):
        self.assertEqual(req.method, "GET")
        self.assertEqual(str(req.url).split("?")[0], "https://graph.microsoft.com/v1.0/me/calendar")
        host = self.hosts[req.headers["Authorization"]]
        return httpx.Response(200, request=req, json={"owner":{"address":host},"canEdit":True,
                                                    "allowedOnlineMeetingProviders":["teamsForBusiness"]})

    def key(self, name):
        self.assertTrue(name.startswith("SALUS_FLY_INVITATION_KEY_"))
        return base64.b64encode(hashlib.sha256(name.encode()).digest())

    def connect(self, ctx):
        who = str(ctx["user_id"])
        session.begin(ctx, ctx["_calendar_session"], who)
        session.complete(who, {"oid":who}, dict(scope="Calendars.ReadWrite", expires_in=3600,
                                                access_token=who*20, token_type="Bearer"))

    def test_two_organizers_three_channels(self):
        for ctx in self.people:
            self.connect(ctx)
        for ctx, other in (self.people, self.people[::-1]):
            for org in ORG:
                self.assertEqual(team.allowed(1,ctx["user_id"],org), {"lead","interview","panel"})
                host, _, client = episode.settings(ctx,org)
                self.assertEqual(host, f"example{ctx['user_id']}@salus.solutions")
                client.ready()
                cross = dict(ctx, _calendar_session=other["_calendar_session"])
                self.assertIsNone(episode.settings(cross,org)[2])

    def test_signout_revokes_existing_client(self):
        ctx = self.people[0]
        self.connect(ctx)
        client = episode.settings(ctx,"HFTP")[2]
        session.discard(ctx["_calendar_session"])
        self.assertRaises(CalendarHold, client.ready)

    def test_inconsistent_organizer_denied(self):
        for org in ORG:
            with self.subTest(org=org), patch.dict(os.environ,{"SALUS_FLY_ORGANIZER_1_11_"+org:"example12@salus.solutions"}):
                self.assertRaises(session.HTTPException, self.connect, self.people[0])

    def test_wrong_provider_owner_denied(self):
        self.hosts["Bearer "+"11"*20] = "example12@salus.solutions"
        self.assertRaises(session.HTTPException, self.connect, self.people[0])
