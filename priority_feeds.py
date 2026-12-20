"""Fixed public sources for internal review. No arbitrary URL, member input or publication."""
from datetime import datetime, timezone
import hashlib
import json
import time
from typing import NamedTuple
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from defusedxml import ElementTree


class Feed(NamedTuple):
    discipline: str
    name: str
    scope: str
    minutes: int
    url: str


FEEDS = {
    "mo": Feed("Infrastructure resilience", "Missouri DOT work zones",
               "Missouri road works and reported impacts. Verify closures locally.", 30,
               "https://traveler.modot.org/timconfig/feed/desktop/mo_wzdx.json"),
    "mn": Feed("Infrastructure resilience", "Minnesota work zones",
               "Minnesota road works and reported impacts. Verify closures locally.", 30,
               "https://mn.carsprogram.org/carsapi_v1/api/wzdx"),
    "water": Feed("Food and water security", "Boil water advisories",
                  "Newfoundland and Labrador. Confirm current orders with the utility.", 60,
                  "https://maps.gov.nl.ca/gsdw/rest/services/water/BoilAdvisories/MapServer/0/query?where=1%3D1&outFields=OBJECTID,COMMUNITY_NAME,SUPPLY_NAME,BOIL_ADVISORY_ISSUE_DATE,BOIL_ADVISORY_REASON&returnGeometry=false&f=json"),
    "fcdo": Feed("Geopolitical intelligence", "FCDO country advice",
                 "Country advisory changes, not a conflict assessment", 60,
                 "https://www.gov.uk/foreign-travel-advice.atom"),
    "faa": Feed("Travel intelligence", "FAA airport status",
                 "US delays and closures, not NOTAMs", 10,
                 "https://nasstatus.faa.gov/api/airport-status-information"),
    "tube": Feed("Infrastructure resilience", "TfL Underground",
                 "London Underground line status", 10,
                 "https://api.tfl.gov.uk/Line/Mode/tube/Status"),
    "usgs": Feed("Environmental intelligence", "USGS earthquakes",
                 "Worldwide earthquakes in the past hour", 10,
                 "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson"),
    "gdacs": Feed("Emergency management", "GDACS disaster alerts",
                 "Global alerts, not local evacuation orders", 30,
                 "https://www.gdacs.org/xml/rss.xml"),
    "fda": Feed("Food and water security", "FDA food recalls",
                 "Latest 25 US food enforcement records, not water advisories", 360,
                 "https://api.fda.gov/food/enforcement.json?sort=report_date:desc&limit=25"),
    "nhc": Feed("Weather and climate", "NHC Atlantic",
                 "Atlantic bulletins, not local warnings", 30,
                 "https://www.nhc.noaa.gov/index-at.xml"),
    "roads": Feed("Infrastructure resilience", "TfL road corridors",
                 "London road status, not worldwide closures", 15,
                 "https://api.tfl.gov.uk/Road"),
}
AGENT = "SalusLibraryReadiness/1.0 (+https://salus.solutions/)"
LIMIT = 3_000_000


class Held(Exception):
    """A fixed reason code without response bodies or request details."""


def download(url, rules=False):
    size = 500_000 if rules else LIMIT
    headers = {"User-Agent": AGENT, "Accept-Encoding": "identity"}
    with httpx.stream("GET", url, headers=headers, follow_redirects=False,
                      trust_env=False, timeout=10) as response:
        if rules and response.status_code == 404:
            return b""
        if response.status_code != 200:
            raise Held("Rules unavailable" if rules else f"HTTP {response.status_code}")
        if response.headers.get("content-encoding", "identity").lower() != "identity":
            raise Held("Unexpected compression")
        data = bytearray()
        end = time.monotonic() + 15
        for chunk in response.iter_raw():
            if len(data) + len(chunk) > size or time.monotonic() > end:
                raise Held("Transfer limit")
            data.extend(chunk)
        return bytes(data)


def collect(key):
    url = FEEDS[key].url
    policy = RobotFileParser()
    raw = download("https://" + urlsplit(url).netloc + "/robots.txt", rules=True)
    rules = raw.decode("utf-8-sig")
    if rules.lstrip().startswith("<"):
        raise Held("Rules unavailable")
    policy.parse(rules.splitlines())
    delay = policy.crawl_delay(AGENT) or 0
    rate = policy.request_rate(AGENT)
    if rate:
        delay = max(delay, rate.seconds + 1)
    if not policy.can_fetch(AGENT, url) or delay > 65:
        raise Held("Publisher restriction")
    time.sleep(delay)
    return parse(key, download(url))


def clean(value):
    return " ".join(str(value or "").split())[:220]


def public_geometry(shape):
    """Retain bounded public source geometry only. GeoJSON uses longitude first."""
    if not isinstance(shape, dict):
        return None
    kind, points = shape.get("type"), shape.get("coordinates")
    if kind == "Point":
        points = [points]
    elif kind == "Polygon":
        if not isinstance(points, list) or len(points) != 1:
            return None
        points = points[0]
    elif kind != "LineString":
        return None
    if not isinstance(points, list) or not {"Point": 1, "LineString": 2, "Polygon": 4}[kind] <= len(points) <= 512:
        return None
    result = []
    for point in points:
        if not isinstance(point, list) or len(point) not in (2, 3):
            return None
        lon, lat = point[:2]
        if type(lon) not in (int, float) or type(lat) not in (int, float):
            return None
        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            return None
        if result and abs(result[-1][0] - lon) > 180:
            return None
        result.append([lon, lat])
    if kind == "Polygon" and result[0] != result[-1]:
        return None
    return {"type": kind, "coordinates": result[0] if kind == "Point" else [result] if kind == "Polygon" else result}


def parse(key, raw):
    """Keep small plain-text samples and stable source references, never HTML or arbitrary links."""
    items = {}

    def add(identity, title, stamp="", status="", geometry=None):
        identity, title = clean(identity), clean(title)
        if not identity or not title:
            raise ValueError("Missing item")
        record = dict(title=title, published=clean(stamp), detail=clean(status))
        shape = public_geometry(geometry)
        if shape:
            record["public_geometry"] = shape
        digest = hashlib.sha256((key + "|" + identity).encode()).hexdigest()
        record["id"] = digest
        record["revision"] = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
        items[digest] = record

    if key in ("mo", "mn", "water"):
        obj = json.loads(raw)
        if obj.get("exceededTransferLimit") or not isinstance(obj["features"], list):
            raise ValueError("Incomplete response")
        if key == "water" and "fields" not in obj:
            raise ValueError("Water layer")
        if key != "water" and obj["type"] != "FeatureCollection":
            raise ValueError("Work zone collection")
        for row in obj["features"]:
            if key == "water":
                fields = row["attributes"]
                issued = fields["BOIL_ADVISORY_ISSUE_DATE"]
                stamp = datetime.fromtimestamp(issued / 1000, timezone.utc).date().isoformat() if issued else ""
                add(str(fields["OBJECTID"]) + "|" + stamp,
                    fields["COMMUNITY_NAME"] + " - " + (fields.get("SUPPLY_NAME") or "Water supply"),
                    stamp, fields["BOIL_ADVISORY_REASON"])
            else:
                prop = row["properties"]
                core = prop["core_details"]
                add(row["id"], ", ".join(core["road_names"]) + " " + core["direction"],
                    core.get("update_date"), " ".join([prop.get("vehicle_impact") or "Impact unknown",
                    prop.get("start_date") or "Start unknown", prop.get("end_date") or "End unknown"]), row.get("geometry"))
    elif key in ("roads", "tube", "usgs", "fda"):
        obj = json.loads(raw)
        if key == "usgs":
            if obj["type"] != "FeatureCollection":
                raise ValueError("Collection")
            obj = obj["features"]
        elif key == "fda":
            obj = obj["results"]
        if not isinstance(obj, list) or (not obj and key != "usgs"):
            raise ValueError("List")
        for row in obj:
            if key == "roads":
                add(row["id"], row["displayName"], status=row["statusSeverityDescription"])
            elif key == "tube":
                statuses = row["lineStatuses"]
                if not statuses:
                    raise ValueError("No line status")
                add(row["id"], row["name"], status=", ".join(s["statusSeverityDescription"] for s in statuses))
            elif key == "usgs":
                p = row["properties"]
                stamp = datetime.fromtimestamp(p["time"] / 1000, timezone.utc).isoformat()
                add(row["id"], p["title"], stamp, p.get("status"), row.get("geometry"))
            else:
                stamp = datetime.strptime(row["report_date"], "%Y%m%d").date().isoformat()
                identity = row.get("recall_number") or "event-" + str(row["event_id"]) + "-" + hashlib.sha256(
                    (row["product_description"] + row.get("code_info", "")).encode()).hexdigest()
                add(identity, row["product_description"], stamp,
                    (row.get("recall_number") or "Number pending") + " · " + row["status"])
    else:
        root = ElementTree.fromstring(raw, forbid_dtd=True)
        for element in root.iter():
            element.tag = element.tag.split("}")[-1]
        if key == "faa" and root.tag == "AIRPORT_STATUS_INFORMATION" and root.findtext("Update_Time"):
            for group in root.findall("Delay_type"):
                label = group.findtext("Name")
                if label == "Airspace Flow Programs":
                    # An FAA control element is not an airport. Keep this program separate.
                    flows = group.findall("./Airspace_Flow_List/Airspace_Flow")
                    if not flows or group.find(".//ARPT") is not None:
                        raise ValueError("Unexpected airspace program format")
                    for flow in flows:
                        control = clean(flow.findtext("CTL_Element"))
                        if not control:
                            raise ValueError("Missing FAA control element")
                        start = clean(flow.findtext("FCA_StartDateTime"))
                        detail = " ".join(clean(flow.findtext(k)) for k in ("Reason", "Avg"))
                        add("flow|" + control + "|" + start, "Airspace flow · " + control,
                            root.findtext("Update_Time"), detail)
                    continue
                if not label or group.find(".//ARPT") is None:
                    raise ValueError("Unknown airport format")
                for event in group.findall(".//ARPT/.."):
                    code = event.findtext("ARPT")
                    identity = code + "|" + label
                    if label == "Airport Closures":
                        # Multiple restrictions at one airport may have the same start.
                        fields = [event.findtext(k) or "" for k in ("Reason", "Start", "Reopen")]
                        identity += "|" + hashlib.sha256(json.dumps(fields).encode()).hexdigest()
                    add(identity, code + " · " + label, root.findtext("Update_Time"),
                        " ".join(event.findtext(k) or "" for k in ("Reason", "Start", "Reopen")))
        elif key == "fcdo" and root.tag == "feed":
            for entry in root.findall("entry"):
                add(entry.findtext("id"), entry.findtext("title"), entry.findtext("updated"))
        elif key in ("gdacs", "nhc") and root.tag == "rss":
            for entry in root.findall("./channel/item"):
                add(entry.findtext("guid") or entry.findtext("link"), entry.findtext("title"),
                    entry.findtext("pubDate"), entry.findtext("alertlevel"))
        else:
            raise ValueError("Unexpected document")
        if not items and key != "faa":
            raise ValueError("Empty bulletin")
    result = list(items.values())
    if key == "water":
        result.sort(key=lambda r: r["published"], reverse=True)
    return result
