import json, sys, urllib.request, urllib.parse
B = "https://maps.trpa.org/server/rest/services/Parcels/MapServer/0/query"
F = "OBJECTID,APN,JURISDICTION,EXISTING_LANDUSE,ESTIMATED_COVERAGE_ALLOWED,IMPERVIOUS_SURFACE_SQFT,PARCEL_SQFT,IPES_SCORE,UNITS,OWNERSHIP_TYPE,STATUS,ZONING_ID,REGIONAL_LANDUSE"
rows, off = [], 0
while True:
    q = urllib.parse.urlencode({"where": "WITHIN_TRPA_BNDY=1", "outFields": F, "returnGeometry": "false", "orderByFields": "OBJECTID", "resultOffset": off, "resultRecordCount": 10000, "f": "json"})
    d = json.load(urllib.request.urlopen(B + "?" + q, timeout=180))
    fs = d.get("features", [])
    rows += [f["attributes"] for f in fs]
    print(off, len(fs), d.get("exceededTransferLimit"), file=sys.stderr)
    if not fs or not d.get("exceededTransferLimit") and len(fs) < 10000: break
    off += len(fs)
json.dump(rows, open("attrs.json", "w"))
print(len(rows))
