# Centroids (UTM 10N) for every parcel that has room for at least a studio ADU, from TRPA's parcel layer.
import json, sys, time, urllib.request, urllib.parse
B = "https://maps.trpa.org/server/rest/services/Parcels/FeatureServer/0/query"
rows = json.load(open("attrs.json"))
def rem(r):
    a, i = r["ESTIMATED_COVERAGE_ALLOWED"], r["IMPERVIOUS_SURFACE_SQFT"]
    return None if not a or i is None else a - i
keep = [r for r in rows if r["EXISTING_LANDUSE"] in ("Single Family Residential", "Multi-Family Residential")
        and r["OWNERSHIP_TYPE"] == "Private" and rem(r) is not None and rem(r) >= 320]
print("eligible", len(keep), file=sys.stderr)
def ring_centroid(rg):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(rg, rg[1:] + rg[:1]):
        f = x0 * y1 - x1 * y0; a += f; cx += (x0 + x1) * f; cy += (y0 + y1) * f
    if abs(a) < 1e-9: return sum(p[0] for p in rg) / len(rg), sum(p[1] for p in rg) / len(rg), 0
    return cx / (3 * a), cy / (3 * a), abs(a) / 2
cent = {}
ids = [r["OBJECTID"] for r in keep]
for k in range(0, len(ids), 400):
    batch = ids[k:k + 400]
    body = urllib.parse.urlencode({"objectIds": ",".join(map(str, batch)), "outFields": "OBJECTID", "returnGeometry": "true", "outSR": 26910, "maxAllowableOffset": 1, "f": "json"}).encode()
    for attempt in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(B, data=body), timeout=180)); break
        except Exception as e:
            print("retry", k, e, file=sys.stderr); time.sleep(3)
    for f in d.get("features", []):
        rings = (f.get("geometry") or {}).get("rings") or []
        best = max((ring_centroid(rg) for rg in rings), key=lambda t: t[2], default=None)
        if best: cent[f["attributes"]["OBJECTID"]] = [round(best[0], 1), round(best[1], 1)]
    print(k + len(batch), len(cent), file=sys.stderr)
json.dump(cent, open("centroids.json", "w"))
print("centroids", len(cent))
