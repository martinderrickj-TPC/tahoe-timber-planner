# Room for ADU beds: data build

Builds `adu-room.json` (one entry per lot) and `adu-heat.webp` (the heat map) for the map's "Room for ADU beds" switch.
The data comes from TRPA's public parcel service. It needs Python with numpy, scipy and Pillow.

Run these from this folder, in order:

1. `python -I pull_attrs.py`: coverage fields for every parcel inside the TRPA boundary, saved as `attrs.json`.
2. `python -I pull_geom.py`: a center point for each lot that counts, saved as `centroids.json`.
3. `python -I build_heat.py`: writes `adu-room.json` and `adu-heat.webp`.

Then copy `adu-room.json` and `adu-heat.webp` to the repository root.

**What counts.** A privately owned single-family or multi-family lot where TRPA's estimate of coverage allowed (`ESTIMATED_COVERAGE_ALLOWED`) minus its mapped impervious surface (`IMPERVIOUS_SURFACE_SQFT`) leaves at least 320 ft², room for the planner's smallest studio.
720 ft² or more counts as a two-bedroom ADU (2 beds). Anything less counts as 1 bed.
Only these fields are requested, never owner names, mailing addresses or assessed values.
