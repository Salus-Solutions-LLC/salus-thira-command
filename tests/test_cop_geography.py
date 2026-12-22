"""Release invariant for the geographic COP and its public reference desk."""
from pathlib import Path
import json
import unittest
from priority_feeds import parse, public_geometry

ROOT = Path(__file__).resolve().parents[1]


class GeographicPicture(unittest.TestCase):
    def test_release_surface(self):
        static = ROOT / "static"
        html = (static / "index.html").read_text(encoding="utf8")
        for name in ("cop-public-maps.js", "cop-geography.js", "cop-geography.css"):
            self.assertIn("/static/" + name + "?", html)
            self.assertTrue((static / name).is_file())
        self.assertTrue((static / "cop-land.svg").is_file())
        app = (static / "app.js").read_text(encoding="utf8")
        for text in ("SalusGeography.mount(", "SalusGeography?.clear()", "configurePublicMaps($('#content')"):
            self.assertIn(text, app)
        refs = (static / "cop-public-maps.js").read_text(encoding="utf8")
        for link in ("https://www.google.com/maps/", "https://earth.google.com/", "https://www.arcgis.com/"):
            self.assertIn(link, refs)
        self.assertIn("SalusGeography?.feeds(usable)", (static / "public-feeds.js").read_text(encoding="utf8"))

    def test_quake_location_changes_revision_without_changing_identity(self):
        def quake(x):
            feature = dict(id="sample", properties=dict(time=1000, title="Test event"),
                           geometry=dict(type="Point", coordinates=[x, 32, 12]))
            return parse("usgs", json.dumps(dict(type="FeatureCollection", features=[feature])).encode())[0]
        a, b = quake(-98), quake(-99)
        self.assertEqual(a["public_geometry"]["coordinates"], [-98, 32])
        self.assertEqual(a["id"], b["id"])
        self.assertNotEqual(a["revision"], b["revision"])
        self.assertNotIn("public_geometry", quake(450))

    def test_missing_or_ambiguous_geometry(self):
        for p in (None, "unknown", {}, [0], [181, 0], [0, 91], [True, 0], [0, float("nan")]):
            self.assertIsNone(public_geometry(dict(type="Point", coordinates=p)))
        self.assertIsNone(public_geometry(dict(type="Polygon", coordinates=[[[1, 2], [1, 3], [2, 4], [2, 1]]])))
        self.assertIsNone(public_geometry(dict(type="LineString", coordinates=[[179, 0], [-179, 1]])))
        self.assertIsNotNone(public_geometry(dict(type="LineString", coordinates=[[1, 2], [2, 3]])))


if __name__ == "__main__":
    unittest.main()
