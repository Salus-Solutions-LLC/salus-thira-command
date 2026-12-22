"""Offline public feed acceptance. No live endpoints or member data required."""
import json
import os
import sqlite3
import tempfile
import unittest
from xml.sax.saxutils import escape
from unittest.mock import patch

from defusedxml.common import DTDForbidden
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

import priority_feeds as pf
import salcapa_feeds as service


class Parsers(unittest.TestCase):
    def test_faa_airspace_and_airports(self):
        flow = ("<Delay_type><Name>Airspace Flow Programs</Name><Airspace_Flow_List>"
                "<Airspace_Flow><CTL_Element>FLOW1</CTL_Element><Reason>Volume</Reason>"
                "<FCA_StartDateTime>20261220110000</FCA_StartDateTime></Airspace_Flow>"
                "</Airspace_Flow_List></Delay_type>")
        closure = ("<Delay_type><Name>Airport Closures</Name><Airport_Closure_List>"
                   "<Airport><ARPT>ABC</ARPT></Airport></Airport_Closure_List></Delay_type>")

        def parse(groups):
            return pf.parse("faa", ("<AIRPORT_STATUS_INFORMATION><Update_Time>Now</Update_Time>"
                                    + groups + "</AIRPORT_STATUS_INFORMATION>").encode())

        mixed = parse(flow + closure)
        self.assertEqual(mixed, parse(flow) + parse(closure))
        self.assertEqual([r["title"] for r in mixed], ["Airspace flow · FLOW1", "ABC · Airport Closures"])
        self.assertEqual(len(parse(flow + flow + closure)), 2)
        other = closure.replace("</Airport>", "<Reason>Different restriction</Reason></Airport>")
        self.assertEqual(len(parse(closure + closure + other)), 2)
        self.assertEqual(len(parse(flow + flow.replace("110000", "130000"))), 2)
        for bad in (flow.replace("FLOW1", " "), flow.replace("CTL_Element", "Unknown"),
                    flow.replace("Airspace Flow Programs", "Unknown"), flow.replace("Airspace_Flow_List", "Other")):
            with self.assertRaises(ValueError):
                parse(closure + bad)

    def test_all_routes(self):
        examples = {
            "fcdo": '<feed xmlns="urn:atom"><entry><id>1</id><title>Advice</title></entry></feed>',
            "faa": '<AIRPORT_STATUS_INFORMATION><Update_Time>Now</Update_Time><Delay_type><Name>Closure</Name>'
                   '<Airport_Closure_List><Airport><ARPT>ABC</ARPT></Airport></Airport_Closure_List>'
                   '</Delay_type></AIRPORT_STATUS_INFORMATION>',
            "gdacs": '<rss><channel><item><title>Alert</title><guid>123</guid></item></channel></rss>',
            "nhc": '<rss><channel><item><title>Bulletin</title><link>urn:1</link></item></channel></rss>',
            "usgs": '{"type":"FeatureCollection","features":[{"id":"1","properties":{"time":1000,"title":"Test"}}]}',
            "roads": '[{"displayName":"A","id":"1","statusSeverityDescription":"Good"}]',
            "tube": '[{"id":"1","name":"T","lineStatuses":[{"statusSeverityDescription":"Closed"}]}]',
            "fda": '{"results":[{"event_id":"a","report_date":"20261201","status":"Pending","product_description":"Food"}]}'
        }
        examples["water"] = json.dumps(dict(fields=[{"name":"OBJECTID"}], features=[dict(attributes=dict(
            OBJECTID=1, COMMUNITY_NAME="Example", BOIL_ADVISORY_ISSUE_DATE=100000, BOIL_ADVISORY_REASON="Test"))]))
        examples["mo"] = examples["mn"] = json.dumps(dict(type="FeatureCollection", features=[
            dict(id="1", properties=dict(core_details=dict(road_names=["A"], direction="North")))]))
        self.assertEqual(set(examples), set(pf.FEEDS) - set(pf.RESEARCH))
        self.assertEqual(len({f.discipline for f in pf.FEEDS.values()}), 30)
        for key, src in examples.items():
            with self.subTest(key=key):
                records = pf.parse(key, src.encode())
                self.assertEqual(len(records), 1)
                self.assertEqual(records, pf.parse(key, src.encode()))
        raw = examples["roads"]
        a = pf.parse("roads", raw.encode())[0]
        b = pf.parse("roads", (raw[:-1] + "," + raw[1:]).replace("Good", "Bad").encode())
        self.assertEqual([a["id"]], [x["id"] for x in b])
        self.assertNotEqual(a["revision"], b[0]["revision"])

    def test_invalid(self):
        with self.assertRaises(DTDForbidden):
            pf.parse("nhc", b'<!DOCTYPE rss><rss/>')
        with self.assertRaises(ValueError):
            pf.parse("nhc", b"<html/>")
        with self.assertRaises(ValueError):
            pf.parse("tube", b"[]")
        self.assertFalse(pf.parse("usgs", b'{"type":"FeatureCollection","features":[]}'))

    def test_policy(self):
        with patch.object(pf, "download", return_value=b"User-agent: *\nDisallow: /") as get:
            with self.assertRaises(pf.Held):
                pf.collect("fcdo")
            self.assertEqual(get.call_count, 1)
        with patch.object(pf, "download", side_effect=[b"User-agent: *\nRequest-rate: 1/60",
                b"<rss><channel><item><guid>x</guid><title>y</title></item></channel></rss>"]), \
                patch.object(pf.time, "sleep") as sleep:
            pf.collect("gdacs")
            sleep.assert_called_once_with(61)

    def test_transfer_limits(self):
        with patch.object(pf.httpx, "stream") as client:
            res = client.return_value.__enter__.return_value
            res.status_code = 302
            with self.assertRaises(pf.Held):
                pf.download(pf.FEEDS["faa"].url)
            self.assertFalse(client.call_args.kwargs["follow_redirects"])
            res.status_code = 200
            res.headers = {}
            res.iter_raw.return_value = [b"X" * (pf.LIMIT + 1)]
            with self.assertRaises(pf.Held):
                pf.download(pf.FEEDS["faa"].url)


    def test_research_location_boundary(self):
        # Publisher metadata, place names and numbers in a title are not incident coordinates.
        with patch.object(pf, "research_rows", return_value=[
                ("notice-1", "London 51.5, -0.1", "2026-12-20", "Public consultation")]):
            for key in pf.RESEARCH:
                with self.subTest(key=key):
                    record, = pf.parse(key, b"")
                    self.assertEqual(record["title"], "London 51.5, -0.1")
                    self.assertNotIn("public_geometry", record)

    def test_research_sources(self):
        self.assertEqual(len(pf.RESEARCH), 23)
        self.assertEqual(len({v.url for v in pf.FEEDS.values()}), 34)
        self.assertEqual(set(pf.RESEARCH), set(pf.GOV_FEEDS) | set(pf.REGISTER_FILTERS) | {"rail", "investigate", "crime"})
        for key, (_, office) in pf.GOV_FEEDS.items():
            raw = (f'<feed xmlns="http://www.w3.org/2005/Atom"><title>{escape(office)} - Activity on GOV.UK</title>'
                   '<entry><id>1</id><title>Notice</title><updated>2026-12-01T00:00:00Z</updated></entry></feed>')
            self.assertEqual(pf.parse(key, raw.encode())[0]["title"], "Notice")
            with self.assertRaises(ValueError):
                pf.parse(key, raw.replace(escape(office), "Other").encode())
            with self.assertRaises(DTDForbidden):
                pf.parse(key, b'<!DOCTYPE feed>' + raw.encode())
        for key, (agency, _) in pf.REGISTER_FILTERS.items():
            row = dict(document_number="R-12", type="Rule", title="Draft", publication_date="2099-01-01",
                       effective_on="2099-02-01", agencies=[{"slug": agency}])
            def parse():
                return pf.parse(key, json.dumps(dict(count=1, results=[row])).encode())[0]
            first = parse()
            self.assertIn("Scheduled", first["detail"])
            if key == "rules":
                self.assertIn("01-02-2099", first["detail"])
            row["title"] = "Amendment"
            changed = parse()
            self.assertEqual(first["id"], changed["id"])
            self.assertNotEqual(first["revision"], changed["revision"])
            row.update(agencies=[], type="Proposed Rule", document_number="R-12" if agency or key == "rules" else "")
            with self.assertRaises(ValueError):
                parse()
        for key in pf.RESEARCH:
            with self.assertRaises((ValueError, KeyError, pf.ElementTree.ParseError)):
                pf.parse(key, b'{"results":[],"count":0}' if key != "rail" else b'[]')

    def test_analyst_boundaries(self):
        self.assertEqual(len(pf.ANALYST), 8)
        for key, feed in pf.ANALYST.items():
            self.assertIn("Analyst review required.", feed.scope)
            self.assertTrue(feed.url.startswith("https://"))
            self.assertGreaterEqual(feed.minutes, 360)
        self.assertEqual(len({f.discipline for f in pf.ANALYST.values()}), 8)

    def test_historical_rates_include_year_and_keep_only_aggregates(self):
        meta = dict(page=1, pages=1, total=1, lastupdated="2026-12-16")
        row = dict(indicator={"id": "VC.IHR.PSRC.P5"}, country=dict(id="1W", value="World"),
                   date="2023", value=0, ignored="discard me")
        def parse(m=meta, r=row):
            return pf.parse("crime", json.dumps([m, [r]]).encode())[0]
        first = parse()
        self.assertIn("2023 · World · 0 ", first["title"])
        self.assertNotIn("discard me", str(first))
        self.assertEqual(first["published"], "2026-12-16")
        revised = parse(r=dict(row, value=1.5))
        self.assertEqual(first["id"], revised["id"])
        self.assertNotEqual(first["revision"], revised["revision"])
        self.assertNotEqual(first["id"], parse(r=dict(row, date="2024"))["id"])
        for field in (dict(indicator={"id": "other"}), dict(value=-1), dict(value=None),
                      dict(value=True), dict(date="2099"), dict(country=dict(id="", value="unknown"))):
            with self.assertRaises(ValueError):
                parse(r=dict(row, **field))
        for field in (dict(pages=2), dict(total=2)):
            with self.assertRaises(ValueError):
                parse(m=dict(meta, **field))
        with self.assertRaises(ValueError):
            pf.parse("crime", json.dumps([dict(meta, total=2), [row, row]]).encode())

    def test_directory_and_rail_boundaries(self):
        agency = dict(toptier_code="001", agency_name="Department", active_fy=2026, active_fq=3)
        raw = json.dumps(dict(results=[agency])).encode()
        self.assertIn("001", pf.parse("investigate", raw)[0]["detail"])
        with self.assertRaises(ValueError):
            pf.parse("investigate", json.dumps(dict(results=[agency, agency])).encode())
        lines = [dict(id=x, name=x, modeName=x, lineStatuses=[dict(statusSeverityDescription="Suspended")])
                 for x in ("overground", "elizabeth-line")]
        raw = json.dumps(lines).encode()
        first = pf.parse("rail", raw)
        self.assertEqual(len(first), 2)
        restored = pf.parse("rail", raw.replace(b"Suspended", b"Good service"))
        self.assertEqual(first[0]["id"], restored[0]["id"])
        self.assertNotEqual(first[0]["revision"], restored[0]["revision"])
        with self.assertRaises(ValueError):
            pf.parse("rail", json.dumps(lines[:1]).encode())
        lines[0]["lineStatuses"] = []
        with self.assertRaises(ValueError):
            pf.parse("rail", json.dumps(lines).encode())


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = tmp.name + "/test.db"
        self.app = FastAPI()
        self.ctx = dict(tenant_id=7, user_id=2, role="System Administrator", clearance="Highly Sensitive", auth_mode="oidc")
        service.register_feeds(self)
        self.client = TestClient(self.app)
        env = patch.dict(os.environ, SALUS_FEED_TENANT="7", SALUS_PUBLIC_FEEDS="usgs", SALUS_FEED_WORKER="0")
        env.start()
        self.addCleanup(env.stop)
        self.log = []

    def db(self):
        db = sqlite3.connect(self.file)
        db.row_factory = sqlite3.Row
        return db

    def require(self, req, role):
        self.assertEqual(role, "admin")

    def require_sensitivity(self, req, level):
        self.assertEqual(level, "Highly Sensitive")

    def auth_context(self, request):
        return self.ctx

    def actor(self, request):
        return "tester"

    def audit(self, db, action, *args, tenant_override):
        self.log.append((action, tenant_override))

    def row(self, tid=7):
        return next(r for r in service.dashboard(self, tid)["rows"] if r["key"] == "usgs")

    def test_access(self):
        url = "/api/admin/public-feeds"
        r = self.client.get(url)
        self.assertIn("no-store", r.headers["Cache-Control"])
        for name in ("role", "auth_mode", "clearance", "tenant_id", "user_id"):
            with patch.dict(self.ctx, {name:None}):
                self.assertEqual(self.client.get(url).status_code, 403)
        cmd = {"action":"pause", "revision":0}
        self.assertEqual(self.client.post(url+"/usgs", json=cmd).status_code, 403)
        self.client.headers["sec-fetch-site"] = "same-origin"
        for key in ("faa", "unknown"):
            self.assertEqual(self.client.post(url+"/"+key, json=cmd).status_code, 403)
        self.assertEqual(self.client.post(url+"/usgs", json=dict(cmd,url="x")).status_code, 422)
        self.assertEqual(self.client.post(url+"/usgs", json=cmd).status_code, 200)
        self.assertEqual(self.client.post(url+"/usgs", json=cmd).status_code, 409)
        self.assertEqual(self.row()["status"], "Paused")
        self.assertEqual(self.row(8)["status"], "Disabled")
        self.assertEqual(self.log, [("FEED_PAUSE", 7)])

    def test_real_route_with_synthetic_publisher(self):
        self.client.headers["sec-fetch-site"] = "same-origin"
        url = "/api/admin/public-feeds/usgs"
        event = dict(id="test", properties=dict(title="Synthetic event", time=1000))
        payload = json.dumps(dict(type="FeatureCollection", features=[event])).encode()
        with patch.object(pf, "download", side_effect=[b"", payload]) as get:
            resp = self.client.post(url, json=dict(action="check", revision=0))
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(get.call_args.args, (pf.FEEDS["usgs"].url,))
            self.assertEqual(self.row()["samples"][0]["title"], "Synthetic event")
            self.assertEqual(self.row()["status"], "Retrieved")
            self.assertEqual(self.log, [("FEED_ATTEMPT", 7), ("FEED_RETRIEVED", 7)])
            self.assertEqual(self.client.post(url, json=dict(action="check", revision=2)).status_code, 409)
            self.assertEqual(get.call_count, 2)

    def test_map_continues_past_sample_and_withdraws_when_ineligible(self):
        items = [dict(title=str(i), detail="omit", public_geometry=dict(type="Point",
                 coordinates=[i, 30])) for i in range(25)]
        with patch.object(service.time, "time", return_value=10000):
            service.change(self,7,"a","usgs","check",0,lambda _: items)
            row = self.row()
            self.assertEqual(len(row["samples"]),20)
            self.assertEqual([x["title"] for x in row["map_remaining"]],list(map(str,range(20,25))))
            self.assertEqual(row["map_remaining"][-1]["public_geometry"]["coordinates"],[24,30])
            self.assertNotIn("detail",row["map_remaining"][0])
            self.assertFalse(self.row(8).get("map_remaining"))
            with patch.dict(os.environ, SALUS_PUBLIC_FEEDS=""):
                self.assertFalse(self.row().get("map_remaining"))
        with patch.object(service.time, "time", return_value=11801):
            self.assertFalse(self.row().get("map_remaining"))
            service.change(self,7,"a","usgs","check",2,lambda _: items[:2])
            self.assertFalse(self.row().get("map_remaining"))

    def test_failure_and_stale(self):
        with patch.object(service.time,"time", return_value=10000):
            service.change(self,7,"a","usgs","check",0,lambda _: [{"title":"Prior"}]*23)
            self.assertEqual(len(self.row()["samples"]),20)
            self.assertEqual(self.row()["count"],23)
            with self.assertRaises(HTTPException):
                service.change(self,7,"a","usgs","check",2,lambda _: [])
        with patch.object(service.time,"time",return_value=11801):
            self.assertEqual(self.row()["status"], "Overdue")
            service.change(self,7,"a","usgs","check",2,lambda _: 1/0)
            row = self.row()
            self.assertEqual(row["status"],"Failed")
            self.assertEqual(row["success"],10000)
            self.assertIsNone(row["history"][0]["count"])
            self.assertFalse(self.row(8)["history"])

    def test_research_rotation_and_isolation(self):
        # Exercise actual claims, persistence, failure isolation and per-source clocks offline.
        keys = ",".join(pf.RESEARCH)
        with patch.dict(os.environ, SALUS_FEED_WORKER="1", SALUS_PUBLIC_FEEDS=keys), \
                patch.object(service.time, "time", return_value=1797720000) as clock, \
                patch.object(pf, "download", return_value=b""), patch.object(pf, "parse") as parse:
            def sample(key, raw):
                if key == "labor":
                    raise ValueError("untrusted")
                return [{"title": key, "detail": "", "published": ""}]
            parse.side_effect = sample
            service.run_due(self, 8)
            parse.assert_not_called()
            for _ in range(36):
                service.run_due(self, 7)
                clock.return_value += 300
            calls = [call.args[0] for call in parse.call_args_list]
            self.assertEqual(set(calls), set(pf.RESEARCH))
            self.assertEqual(calls.count("rail"), 12)
            self.assertEqual(calls.count("labor"), 1)
            records = {r["key"]: r for r in service.dashboard(self, 7)["rows"]}
            self.assertEqual(records["labor"]["status"], "Failed")
            self.assertEqual(records["usgs"]["status"], "Disabled")
            self.assertEqual(sum(r["status"] == "Retrieved" for r in records.values()), 22)
            self.assertFalse(any(r["success"] for r in service.dashboard(self, 8)["rows"]))

    def test_worker_and_pause(self):
        service.run_due(self,7)
        self.assertFalse(self.log)
        with patch.dict(os.environ, SALUS_FEED_WORKER="1"), patch.object(service,"change") as run:
            service.run_due(self,8)
            run.assert_not_called()
            service.run_due(self,7)
            run.assert_called_once_with(self,7,"public-feed-worker","usgs","check",0)
        def pause(_):
            service.change(self,7,"a","usgs","pause",1)
            return []
        with self.assertRaises(HTTPException):
            service.change(self,7,"a","usgs","check",0,pause)
        self.assertEqual(self.row()["status"], "Paused")
        self.assertFalse(self.row()["success"])
