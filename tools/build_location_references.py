"""Build public-only reference positions from downloaded, pinned datasets."""
import csv, hashlib, io, json, pathlib, re, sys, zipfile
from collections import defaultdict
DIGESTS = {"cgn.zip":"2003b1c080958f663a935e590ab00e550748cc1f126fe45ffb58c55ddb61303a",
    "airports.csv":"ee6189b7f993f706271d5b12b9b8fd867c5676bb1d9d33b992a04985a71e909a",
    "world.json":"239eec57ac17f100a11e2536cffc56752c318b50ae765b0918ff7aab4ce8f255"}
def read(src, name):
    data = (src / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Unexpected input digest for {name}")
    return data

def unique(entries):
    grouped = defaultdict(list)
    for key, x, y in entries:
        if key:
            assert -180 <= x <= 180 and -90 <= y <= 90
            grouped[key].append([round(x, 4), round(y, 4)])
    return {key: pts[0] for key, pts in sorted(grouped.items()) if len(pts) == 1}


def build(src, target):
    places = zipfile.ZipFile(io.BytesIO(read(src, "cgn.zip")))
    nl = csv.DictReader(io.StringIO(places.read("cgn_nl_csv_eng.csv").decode("utf-8-sig")))
    towns = unique((" ".join(r["Geographical Name"].split()).casefold(), float(r["Longitude"]), float(r["Latitude"]))
                   for r in nl if r["Generic Category"] in ("Populated Place", "Administrative Area"))
    air = csv.DictReader(io.StringIO(read(src, "airports.csv").decode("utf-8-sig")))
    airports = unique((r["local_code"], float(r["longitude_deg"]), float(r["latitude_deg"]))
                      for r in air if r["iso_country"] == "US" and r["type"] in ("large_airport", "medium_airport", "small_airport")
                      and re.fullmatch("[A-Z]{3}", r["local_code"]) and r["iata_code"] == r["local_code"])
    areas = [r["properties"] for r in json.loads(read(src, "world.json"))["features"]]
    def code(r):
        special = {"FRA":"FRA", "NOR":"NOR", "KOS":"XKX"}
        return special.get(r["ADM0_A3"], r["ISO_A3"] if r["ISO_A3"] != "-99" else "")
    countries = unique((code(r), r["LABEL_X"], r["LABEL_Y"]) for r in areas)
    names = {}
    for r in areas:
        if code(r) in countries:
            for field in ("NAME", "NAME_LONG", "ADMIN", "NAME_EN"):
                if r.get(field):
                    names.setdefault(r[field].casefold(), set()).add(code(r))
    advice = {n: next(iter(c)) for n,c in sorted(names.items()) if len(c)==1}
    out = ['"""Generated public reference labels only. See docs/cop-location-references.md."""']
    for key, data in (("COMMUNITIES", towns), ("AIRPORTS", airports), ("COUNTRIES", countries), ("ADVICE", advice)):
        print(key, len(data))
        out.append(key + " = " + json.dumps(data, indent=2, ensure_ascii=True))
    target.write_text(re.sub(r"\[\n    ([-.\d]+),\n    ([-.\d]+)\n  \]", r"[\1, \2]", "\n\n".join(out))+"\n", encoding="ascii", newline="\n")


if __name__ == "__main__":
    build(*map(pathlib.Path, sys.argv[1:]))
