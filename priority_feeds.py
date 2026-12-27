"""Fixed public sources for internal review. No arbitrary URL, member input or publication."""
from datetime import date, datetime, timezone
import hashlib
import json
import time
from typing import NamedTuple
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from defusedxml import ElementTree
from location_references import ADVICE, AIRPORTS, COMMUNITIES, COUNTRIES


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
# Fixed Priority 2 research sources. No query is derived from a user or case.
GOV = "https://www.gov.uk/government/organisations/"
GOV_FEEDS = {
    "diplomacy": ("foreign-commonwealth-development-office", "Foreign, Commonwealth & Development Office"),
    "labor": ("central-arbitration-committee", "Central Arbitration Committee"),
    "company": ("companies-house", "Companies House"),
    "health": ("uk-health-security-agency", "UK Health Security Agency"),
    "building": ("building-safety-regulator", "Building Safety Regulator"),
    "history": ("rail-accident-investigation-branch", "Rail Accident Investigation Branch"),
}
REGISTER = "https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10"
REGISTER_FILTERS = {
    "protect": ("", "protective security"),
    "events": ("coast-guard", "special local regulations"),
    "media": ("", "deepfake"),
    "fatigue": ("", "fatigue risk management"),
    "continuity": ("", "business continuity"),
    "technology": ("national-institute-of-standards-and-technology", "artificial intelligence"),
    "finance": ("foreign-assets-control-office", ""),
    "marine": ("coast-guard", ""),
    "comms": ("federal-communications-commission", ""),
    "supply": ("", "supply chain"),
    "reputation": ("federal-trade-commission", "deceptive"),
    "rules": ("", ""),
    "community": ("census-bureau", "American Community Survey"),
    "flood": ("federal-emergency-management-agency", "flood"),
}


def register_url(key):
    agency, term = REGISTER_FILTERS[key]
    if key == "rules":
        return (REGISTER + "&conditions%5Btype%5D%5B%5D=RULE"
                "&fields%5B%5D=title&fields%5B%5D=type&fields%5B%5D=document_number"
                "&fields%5B%5D=publication_date&fields%5B%5D=effective_on")
    return REGISTER + ("&conditions%5Bagencies%5D%5B%5D=" + agency if agency else "") + (
        "&conditions%5Bterm%5D=%22" + term.replace(" ", "%20") + "%22" if term else "")


def uk_feed(key, discipline, limit):
    slug, office = GOV_FEEDS[key]
    return Feed(discipline, office + " (UK)", limit + " GOV.UK · OGL v3.0.", 360, GOV + slug + ".atom")


RESEARCH = {
    "labor": uk_feed("labor", "Civil unrest and labor disruption",
                     "UK labor decisions and updates. Confirm any strike and its timing locally."),
    "company": uk_feed("company", "Corporate intelligence",
                       "Registry updates only. Verify individual filings and amendments separately."),
    "investigate": Feed("Investigative research", "USAspending agency directory",
                        "US agency codes and fiscal periods for follow-up. No recipient or award matching.", 1440,
                        "https://api.usaspending.gov/api/v2/references/toptier_agencies/"),
    "finance": Feed("Financial intelligence", "OFAC publications",
                    "US Federal Register notices only. Verify current listings and removals. No identity matches.",
                    360, register_url("finance")),
    "marine": Feed("Maritime intelligence", "US Coast Guard publications",
                   "Federal Register updates. Confirm restrictions, dates and cancellations with local authorities.",
                   180, register_url("marine")),
    "rail": Feed("Rail transportation", "TfL Elizabeth line and Overground",
                 "London line status. Confirm trips and restoration with the operator. Powered by TfL Open Data.",
                 15, "https://api.tfl.gov.uk/Line/Mode/elizabeth-line,overground/Status"),
    "health": uk_feed("health", "Public health intelligence",
                      "Health publications. Check local health advice and receiving capacity independently."),
    "comms": Feed("Internet and communications", "FCC publications",
                  "US Federal Register updates. Carrier coverage and outages require separate confirmation.",
                  360, register_url("comms")),
    "supply": Feed("Supply chain intelligence", "US supply chain references",
                   "Federal Register phrase search. Verify any actual shipment or port impact.", 360,
                   register_url("supply")),
    "building": uk_feed("building", "Facility intelligence",
                        "Building safety guidance and news. Verify conditions at each site."),
    "reputation": Feed("Reputation intelligence", "FTC references to deceptive practices",
                       "Federal Register keyword leads only. Verify context and outcome before drawing conclusions.",
                       360, register_url("reputation")),
    "rules": Feed("Legal and regulatory intelligence", "US Federal Register rules",
                  "Latest rule documents. Check the official edition, amendments and effective dates.",
                  360, register_url("rules")),
    "community": Feed("Community intelligence", "American Community Survey references",
                      "US Census Bureau publications in the Federal Register. No neighborhood estimates.",
                      1440, register_url("community")),
    "flood": Feed("Insurance and loss intelligence", "FEMA flood references",
                  "Federal Register flood notices can include proposals. Verify maps separately. No claims totals.",
                  720, register_url("flood")),
    "history": uk_feed("history", "Historical incident intelligence",
                       "Rail investigation updates. Check report status and corrections. Historical context only."),
}
# Analyst-led disciplines. Only discovery metadata and aggregate statistics
# enter the existing unvetted panels. No subject queries or automatic decisions.
ANALYST = {
    "protect": Feed("Protective intelligence", "US protective security references",
                    "Analyst review required. Federal Register phrase matches. Verify issuer and date. No threat scoring.",
                    720, register_url("protect")),
    "crime": Feed("Criminal intelligence", "UNODC historical homicide rates",
                  "Analyst review required. World Bank · UNODC · CC BY 4.0. Years vary. No current local risk inference.",
                  1440, "https://api.worldbank.org/v2/country/all/indicator/VC.IHR.PSRC.P5?format=json&mrnev=1&per_page=400"),
    "diplomacy": uk_feed("diplomacy", "Diplomatic intelligence",
                         "Analyst review required. Verify mission and host ministry notices independently."),
    "events": Feed("Event intelligence", "US Coast Guard special local regulations",
                   "Analyst review required. Marine event leads. Check location, timing, changes and cancellation.",
                   360, register_url("events")),
    "media": Feed("Media verification", "US deepfake policy references",
                  "Analyst review required. Federal Register leads. Verify original media independently. No authenticity verdict.",
                  720, register_url("media")),
    "fatigue": Feed("Human factors", "US fatigue risk management references",
                    "Analyst review required. Check local rules with a specialist. No individual or staffing judgments.",
                    720, register_url("fatigue")),
    "continuity": Feed("Business continuity", "US business continuity references",
                       "Analyst review required. Check dependencies privately. Owner approval required before action.",
                       720, register_url("continuity")),
    "technology": Feed("Emerging technology", "NIST artificial intelligence publications",
                       "Analyst review required. Verify standard, version and relevance. No alerts or system changes.",
                       720, register_url("technology")),
}
RESEARCH.update(ANALYST)
FEEDS.update(RESEARCH)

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


def research_rows(key, raw):
    """Return only issuer metadata and small text fields for administrator review."""
    if key in GOV_FEEDS:
        root = ElementTree.fromstring(raw, forbid_dtd=True)
        ns = "{http://www.w3.org/2005/Atom}"
        if root.tag != ns + "feed" or root.findtext(ns + "title") != GOV_FEEDS[key][1] + " - Activity on GOV.UK":
            raise ValueError("Unexpected GOV.UK feed")
        for entry in root.findall(ns + "entry"):
            stamp = entry.findtext(ns + "updated")
            if datetime.fromisoformat(stamp.replace("Z", "+00:00")).tzinfo is None:
                raise ValueError("Missing publication timezone")
            yield entry.findtext(ns + "id"), entry.findtext(ns + "title"), stamp, "GOV.UK update"
        return

    data = json.loads(raw)
    if key == "crime":
        if not isinstance(data, list) or len(data) != 2 or not isinstance(data[0], dict):
            raise ValueError("Expected statistical response")
        meta, observations = data
        if (meta["page"] != 1 or meta["pages"] != 1 or not isinstance(observations, list)
                or meta["total"] != len(observations) or len(observations) > 400):
            raise ValueError("Incomplete statistical series")
        updated = date.fromisoformat(meta["lastupdated"])
        seen = set()
        for row in observations:
            area = row["country"]
            code, name = area["id"], area["value"]
            year, value = row["date"], row["value"]
            if (row["indicator"]["id"] != "VC.IHR.PSRC.P5" or not isinstance(code, str)
                    or not code.isalnum() or code in seen or not isinstance(name, str) or not name.strip()
                    or not isinstance(year, str) or not year.isdecimal() or len(year) != 4
                    or not 1900 <= int(year) <= updated.year
                    or type(value) not in (float, int) or not 0 <= value <= 100000):
                raise ValueError("Invalid aggregate observation")
            seen.add(code)
            yield (code + "|" + year, f"{year} · {name} · {value} intentional homicides per 100,000",
                   updated.isoformat(), "Historical rate · dataset update date · UNODC via World Bank",
                   reference(COUNTRIES.get(row.get("countryiso3code")), "statistic"))
        return
    if key == "rail":
        modes = set()
        for line in data:
            modes.add(line["modeName"])
            statuses = [clean(s["statusSeverityDescription"]) for s in line["lineStatuses"]]
            if not statuses or not all(statuses):
                raise ValueError("Missing rail status")
            yield line["id"], line["name"], "", ", ".join(statuses)
        if modes != {"elizabeth-line", "overground"}:
            raise ValueError("Unexpected rail coverage")
        return

    rows = data["results"]
    if not isinstance(rows, list):
        raise ValueError("Unexpected result set")
    if key == "investigate":
        for row in rows:
            code = clean(row["toptier_code"])
            if not code or not str(row["active_fy"]).isdigit() or str(row["active_fq"]) not in {"1", "2", "3", "4"}:
                raise ValueError("Invalid fiscal period or agency")
            yield code, row["agency_name"], "", f"Agency {code} · FY {row['active_fy']} Q{row['active_fq']}"
        return

    agency, _ = REGISTER_FILTERS[key]
    if len(rows) != min(10, data["count"]):
        raise ValueError("Incomplete publication sample")
    for row in rows:
        if agency and not any(a.get("slug") == agency for a in row["agencies"]):
            raise ValueError("Unexpected publisher")
        number, kind = clean(row["document_number"]), clean(row["type"])
        if not kind or not number:
            raise ValueError("Missing publication metadata")
        detail = f"{kind} · {number}"
        if key == "rules":
            if kind != "Rule":
                raise ValueError("Expected rule")
            effective = row["effective_on"]
            detail += " · " + ("Effective " + date.fromisoformat(effective).strftime("%d-%m-%Y")
                               if effective else "Check effective date")
        publication = date.fromisoformat(row["publication_date"])
        if publication > datetime.now(timezone.utc).date():
            detail = "Scheduled publication · " + detail
        if key in ANALYST:
            detail = "US Federal Register · search lead · " + detail
        yield number, row["title"], publication.isoformat(), detail


def reference(coords, label):
    return {"type": "Point", "coordinates": coords, "reference": label} if coords else None


def alert_point(entry):
    # Both publisher formats use latitude first. Conflicting values require review.
    try:
        points = []
        for point in entry.findall("{http://www.georss.org/georss}point"):
            lat, lon = map(float, (point.text or "").split())
            points.append([lon, lat])
        ns = "{http://www.w3.org/2003/01/geo/wgs84_pos#}"
        for point in entry.findall(ns + "Point"):
            points.append([float(point.findtext(ns + "long")), float(point.findtext(ns + "lat"))])
        if points and points[0] != [0, 0] and all(p == points[0] for p in points):
            return {"type": "Point", "coordinates": points[0]}
    except (ValueError, TypeError, OverflowError):
        pass
    return None


def corridor(row):
    # TfL supplies a bounding envelope, not a precise road or closure.
    try:
        ring = json.loads(row["envelope"])
        if not isinstance(ring, list) or len(ring) != 5 or ring[0] != ring[-1]:
            return None
        if any(not isinstance(p, list) or len(p) != 2 or
               any(type(n) not in (int, float) for n in p) or
               not (-1 <= p[0] <= 1 and 51 <= p[1] <= 52) for p in ring):
            return None
        if len(set(map(tuple, ring))) != 4 or any(
                a[0] != b[0] and a[1] != b[1] for a, b in zip(ring, ring[1:])):
            return None
        return {"type": "Polygon", "coordinates": [ring], "reference": "corridor"}
    except (KeyError, TypeError, ValueError, RecursionError):
        return None


def public_geometry(shape):
    """Retain bounded public source geometry only. GeoJSON uses longitude first."""
    if not isinstance(shape, dict):
        return None
    kind, points = shape.get("type"), shape.get("coordinates")
    if kind == "MultiPoint" and isinstance(points, list) and len(points) == 1:
        kind, points = "Point", points[0]
    if kind == "Point":
        points = [points]
    elif kind == "Polygon":
        if not isinstance(points, list) or len(points) != 1:
            return None
        points = points[0]
    elif kind != "LineString":
        return None
    limit = 1024 if kind == "LineString" else 512
    if not isinstance(points, list) or not {"Point": 1, "LineString": 2, "Polygon": 4}[kind] <= len(points) <= limit:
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
            tag = geometry.get("reference")
            if (key, tag) in (("water", "community"), ("crime", "statistic"), ("fcdo", "country"),
                              ("faa", "airport"), ("roads", "corridor")):
                # Older viewers must never mistake a reference for source geometry.
                shape["reference_type"] = shape.pop("type")
                shape["reference"] = tag
            record["public_geometry"] = shape
        digest = hashlib.sha256((key + "|" + identity).encode()).hexdigest()
        record["id"] = digest
        record["revision"] = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
        items[digest] = record

    if key in RESEARCH:
        for entry in research_rows(key, raw):
            identity, title, stamp, detail = entry[:4]
            if not isinstance(identity, str) or not isinstance(title, str):
                raise ValueError("Invalid research identity or title")
            before = len(items)
            add(identity, title, stamp, detail, entry[4] if len(entry) == 5 else None)
            if len(items) == before:
                raise ValueError("Duplicate research identity")
        if not items:
            raise ValueError("Empty research response")
    elif key in ("mo", "mn", "water"):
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
                    stamp, fields["BOIL_ADVISORY_REASON"],
                    reference(COMMUNITIES.get(clean(fields["COMMUNITY_NAME"]).casefold()), "community"))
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
                add(row["id"], row["displayName"], status=row["statusSeverityDescription"], geometry=corridor(row))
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
        locations = {e: alert_point(e) for e in root.findall("./channel/item")} if key in ("gdacs", "nhc") else {}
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
                        " ".join(event.findtext(k) or "" for k in ("Reason", "Start", "Reopen")),
                        reference(AIRPORTS.get(code), "airport"))
        elif key == "fcdo" and root.tag == "feed":
            for entry in root.findall("entry"):
                name = clean(entry.findtext("title"))
                add(entry.findtext("id"), name, entry.findtext("updated"),
                    geometry=reference(COUNTRIES.get(ADVICE.get(name.casefold())), "country"))
        elif key in ("gdacs", "nhc") and root.tag == "rss":
            for entry in root.findall("./channel/item"):
                add(entry.findtext("guid") or entry.findtext("link"), entry.findtext("title"),
                    entry.findtext("pubDate"), entry.findtext("alertlevel"), locations.get(entry))
        else:
            raise ValueError("Unexpected document")
        if not items and key != "faa":
            raise ValueError("Empty bulletin")
    result = list(items.values())
    if key == "water":
        result.sort(key=lambda r: r["published"], reverse=True)
    return result
