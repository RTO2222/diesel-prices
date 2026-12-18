#!/usr/bin/env python3
"""Build m60.geojson: the area inside the M60 ring road.

The ring is traced clockwise along the M60 with the public OSRM routing
service, one junction-to-junction leg at a time, with the same clean-up as
build_area.py. Each leg prints how much of it was on the M60, as a check.
Run it by hand (Actions > Build search area) only if the ring needs redoing.
"""

import json
import urllib.request
from pathlib import Path

from build_area import OSRM, one_way

ROOT = Path(__file__).resolve().parent.parent

# Waypoints on the M60, clockwise from Stockport (lat, lng).
RING = [
    ("J1 Stockport", (53.4105, -2.1612)),
    ("J4 M56", (53.3985, -2.2284)),
    ("J5 Northenden", (53.4135, -2.2602)),
    ("J6 Sale", (53.4233, -2.2916)),
    ("J7 Stretford", (53.4357, -2.3135)),
    ("J10 Trafford Centre", (53.4690, -2.3560)),
    ("J12 Eccles", (53.4870, -2.3690)),
    ("J13 Worsley", (53.5030, -2.3810)),
    ("J16 Pendlebury", (53.5240, -2.3420)),
    ("J17 Whitefield", (53.5410, -2.2990)),
    ("J18 Simister", (53.5480, -2.2620)),
    ("J20 Blackley", (53.5330, -2.2000)),
    ("J22 Hollinwood", (53.5180, -2.1490)),
    ("J23 Ashton", (53.4870, -2.1140)),
    ("J24 Denton", (53.4620, -2.1180)),
    ("J25 Bredbury", (53.4229, -2.1220)),
    ("J27 Portwood", (53.4150, -2.1440)),
]


def leg(a, b):
    coords = f"{a[1]},{a[0]};{b[1]},{b[0]}"
    url = f"{OSRM}{coords}?overview=full&geometries=geojson&steps=true"
    req = urllib.request.Request(url, headers={"User-Agent": "diesel-prices area builder"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    if data.get("code") != "Ok":
        raise SystemExit(f"OSRM error: {data}")
    r = data["routes"][0]
    steps = [s for l in r["legs"] for s in l["steps"]]
    on_m60 = sum(s["distance"] for s in steps if "M60" in (s.get("ref") or "") + (s.get("name") or ""))
    return r["geometry"]["coordinates"], r["distance"], on_m60


def main():
    ring, total, total_m60 = [], 0.0, 0.0
    points = RING + [RING[0]]
    for (na, a), (nb, b) in zip(points, points[1:]):
        coords, dist, on_m60 = leg(a, b)
        total += dist
        total_m60 += on_m60
        print(f"{na} -> {nb}: {dist/1609.34:.1f} miles, {100*on_m60/max(dist,1):.0f}% on the M60")
        ring += one_way(coords, [a, b])
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    print(f"Whole ring: {total/1609.34:.1f} miles, {100*total_m60/max(total,1):.0f}% on the M60")
    geo = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {"name": "Inside the M60"},
            "geometry": {"type": "Polygon", "coordinates": [[[round(x, 6), round(y, 6)] for x, y in ring]]},
        }],
    }
    (ROOT / "m60.geojson").write_text(json.dumps(geo), encoding="utf-8")
    print(f"Wrote m60.geojson with {len(ring)} points")


if __name__ == "__main__":
    main()
