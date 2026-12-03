# Heat image + lot list for the planner's "ADU room" map layer.
import json, math, datetime
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
OV_X0, OV_Y0, OV_W, OV_H = 736669, 4287193, 35284, 71110
OV_Y1 = OV_Y0 + OV_H
PX = 40.0                      # meters per heat pixel
SIGMA_M = 300.0                # smoothing radius
rows = {r["OBJECTID"]: r for r in json.load(open("attrs.json"))}
cent = json.load(open("centroids.json"))
JUR = {"CSLT": "City of South Lake Tahoe", "EL": "El Dorado County", "PL": "Placer County", "WA": "Washoe County", "DG": "Douglas County", "CC": "Carson City"}
pts, apns, by = [], [], {}
for oid, (e, n) in cent.items():
    r = rows[int(oid)]
    rem = r["ESTIMATED_COVERAGE_ALLOWED"] - r["IMPERVIOUS_SURFACE_SQFT"]
    beds = 2 if rem >= 720 else 1          # 2-bedroom (720 ft2) or a studio / 1-bedroom
    x, y = round(e - OV_X0), round(OV_Y1 - n)
    if not (0 <= x < OV_W and 0 <= y < OV_H): continue
    pts += [x, y, beds, int(min(rem, 99990) // 10)]
    apns.append(r["APN"])
    j = JUR.get(r["JURISDICTION"], r["JURISDICTION"])
    k = by.setdefault(j, [0, 0, 0]); k[0] += 1; k[1] += beds; k[2] += 1 if r["EXISTING_LANDUSE"].startswith("Multi") else 0
W, H = math.ceil(OV_W / PX), math.ceil(OV_H / PX)
grid = np.zeros((H, W))
for i in range(0, len(pts), 4):
    grid[min(H - 1, int(pts[i + 1] / PX)), min(W - 1, int(pts[i] / PX))] += pts[i + 2]
dens = gaussian_filter(grid, SIGMA_M / PX, mode="constant") * (2589988.0 / (PX * PX))   # beds per square mile
pos = dens[dens > 0.5]
cap = float(np.percentile(pos, 97))
nice = [50, 75, 100, 150, 200, 250, 300, 400, 500, 600, 800, 1000]
cap = min(nice, key=lambda v: abs(v - cap))
t = np.clip(dens / cap, 0, 1)
# one orange hue, light to dark (blue would read as water here), interpolated in OKLab
def to_lin(c): c = c / 255.0; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def to_srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255
M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
def oklab(hexs):
    rgb = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in hexs], float)
    return (M2 @ np.cbrt(M1 @ to_lin(rgb).T)).T
def from_oklab(lab):
    lms = (np.linalg.inv(M2) @ lab.T) ** 3
    return to_srgb((np.linalg.inv(M1) @ lms).T)
STOPS = ["#fdd9bd", "#f9a066", "#f47230", "#c8500f", "#8f3207"]
L = oklab(STOPS)
pos_t = t * (len(STOPS) - 1); i0 = np.clip(np.floor(pos_t).astype(int), 0, len(STOPS) - 2); f = (pos_t - i0)[..., None]
lab = L[i0] * (1 - f) + L[i0 + 1] * f
rgb = from_oklab(lab.reshape(-1, 3)).reshape(H, W, 3)
alpha = np.where(dens < 0.04 * cap, 0, np.clip(0.22 + 0.68 * t ** 0.7, 0, 0.9)) * np.clip(dens / (0.04 * cap), 0, 1) * 255
img = np.dstack([rgb, alpha]).round().clip(0, 255).astype(np.uint8)
Image.fromarray(img, "RGBA").save("adu-heat.webp", "WEBP", quality=82, method=6)
total_beds = sum(pts[i + 2] for i in range(0, len(pts), 4))
out = {
    "date": datetime.date.today().isoformat(),
    "source": "TRPA parcel layer: Estimate of Coverage Allowed (Bailey) minus Impervious Surface (remote sensing)",
    "lots": len(apns), "beds": total_beds, "multiLots": sum(v[2] for v in by.values()),
    "byJuris": sorted([[k, v[0], v[1]] for k, v in by.items()], key=lambda r: -r[2]),
    "cap": cap, "px": PX, "w": W * PX, "h": H * PX,
    "pts": pts, "apn": apns,
}
json.dump(out, open("adu-room.json", "w"), separators=(",", ":"))
print("lots", len(apns), "beds", total_beds, "cap beds/sq mi", cap, "grid", W, H, "max", round(dens.max()))
print(out["byJuris"], "multi lots", out["multiLots"])
