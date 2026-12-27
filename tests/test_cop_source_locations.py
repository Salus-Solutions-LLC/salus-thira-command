"""Safety checks for source positions and reference-only labels."""
import json
import unittest

from priority_feeds import corridor, parse, public_geometry


class SourceLocations(unittest.TestCase):
    def test_alert_axes_and_conflict(self):
        def alert(tags):
            raw = ('<rss xmlns:g="http://www.georss.org/georss" '
                   'xmlns:w="http://www.w3.org/2003/01/geo/wgs84_pos#"><channel><item>'
                   '<guid>x</guid><title>Example</title>' + tags + '</item></channel></rss>')
            return parse("gdacs", raw.encode())[0]

        geo = "<g:point>32 -98</g:point>"
        point = "<w:Point><w:lat>32</w:lat><w:long>-98</w:long></w:Point>"
        for tags in (geo, point, geo + point):
            self.assertEqual(alert(tags)["public_geometry"], dict(type="Point", coordinates=[-98, 32]))
        for tags in ("", geo + point.replace("32", "33"), geo.replace("32", "91"),
                     geo.replace("32", "nan"), "<g:point>0 0</g:point>"):
            self.assertNotIn("public_geometry", alert(tags))

    def test_geometry_limits(self):
        point = [-98, 32]
        self.assertEqual(public_geometry(dict(type="MultiPoint", coordinates=[point])),
                         dict(type="Point", coordinates=point))
        self.assertIsNone(public_geometry(dict(type="MultiPoint", coordinates=[point, point])))
        line = [[-98, 32 + i / 10000] for i in range(1024)]
        self.assertEqual(len(public_geometry(dict(type="LineString", coordinates=line))["coordinates"]), 1024)
        self.assertIsNone(public_geometry(dict(type="LineString", coordinates=line + [point])))
        self.assertIsNone(public_geometry(dict(type="Polygon", coordinates=[line + [point]])))

    def test_reference_extent(self):
        ring = [[0, 51], [0, 51.5], [0.1, 51.5], [0.1, 51], [0, 51]]
        self.assertEqual(corridor(dict(envelope=json.dumps(ring)))["reference"], "corridor")
        for bad in (ring[:-1], ring[:2] + [[2, 55]] + ring[3:], ring[::-1][:1] * 5):
            self.assertIsNone(corridor(dict(envelope=json.dumps(bad))))

    def test_airport_and_flow(self):
        data = b"""<AIRPORT_STATUS_INFORMATION><Update_Time>now</Update_Time>
        <Delay_type><Name>Ground Delay Programs</Name><Ground_Delay><ARPT>SFO</ARPT></Ground_Delay></Delay_type>
        <Delay_type><Name>Airspace Flow Programs</Name><Airspace_Flow_List>
        <Airspace_Flow><CTL_Element>SFO</CTL_Element></Airspace_Flow>
        </Airspace_Flow_List></Delay_type></AIRPORT_STATUS_INFORMATION>"""
        airport, flow = parse("faa", data)
        self.assertEqual(airport["public_geometry"]["reference"], "airport")
        self.assertNotIn("public_geometry", flow)

    def test_community(self):
        rows = [dict(attributes=dict(OBJECTID=i, COMMUNITY_NAME=name, BOIL_ADVISORY_ISSUE_DATE=None,
                                     BOIL_ADVISORY_REASON="Example"))
                for i, name in enumerate(("Flat Bay", "Freshwater", "Unknown near Flat Bay"))]
        first, ambiguous, unknown = parse("water", json.dumps(dict(fields=[], features=rows)).encode())
        self.assertEqual(first["public_geometry"]["reference"], "community")
        self.assertNotIn("type", first["public_geometry"])
        self.assertEqual(first["public_geometry"]["reference_type"], "Point")
        for item in (ambiguous, unknown):
            self.assertNotIn("public_geometry", item)

    def test_statistical_scope(self):
        rows = [dict(country=dict(id=code, value=name), countryiso3code=iso,
                     indicator=dict(id="VC.IHR.PSRC.P5"), date="2023", value=1.0)
                for code, name, iso in (("CA", "Canada", "CAN"), ("1W", "World", "WLD"))]
        data = [dict(page=1, pages=1, total=2, lastupdated="2025-01-01"), rows]
        country, aggregate = parse("crime", json.dumps(data).encode())
        self.assertEqual(country["public_geometry"]["reference"], "statistic")
        self.assertNotIn("public_geometry", aggregate)
        advice = parse("fcdo", b"<feed><entry><title>Canada</title><id>a</id></entry></feed>")[0]
        self.assertEqual(advice["public_geometry"]["reference"], "country")
