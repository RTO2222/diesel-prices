#!/usr/bin/env python3
"""Build m60.geojson: the area inside the M60 ring road.

Takes the M60's main carriageways from OpenStreetMap (Overpass API) and chains
the one-way pieces of one carriageway end to end until they close into a loop.
That loop is the boundary. Run it by hand (Actions > Build M60 area) only if
the ring needs redoing.
"""

import json
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OVERPASS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
QUERY = """
[out:json][timeout:120];
way["highway"="motorway"]["ref"~"(^|;)M60($|;)"](53.35,-2.45,53.60,-2.05);
out body;
>;
out skel qt;
"""


def fetch():
    body = urllib.parse.urlencode({"data": QUERY}).encode()
    for url in OVERPASS:
        try:
            req = urllib.request.Request(url, data=body, headers={"User-Agent": "diesel-prices area builder"})
            with urllib.request.urlopen(req, timeout=180) as resp:
                print(f"Using {url}")
                return json.load(resp)
        except Exception as e:  # try the next mirror
            print(f"{url} failed: {e}")
    raise SystemExit("No Overpass server could be reached.")


def main():
    data = fetch()
    nodes = {e["id"]: (e["lon"], e["lat"]) for e in data["elements"] if e["type"] == "node"}
    ways = [e for e in data["elements"] if e["type"] == "way"]
    print(f"Overpass: {len(ways)} M60 motorway ways, {len(nodes)} nodes")

    starts = defaultdict(list)
    for w in ways:
        starts[w["nodes"][0]].append(w)

    best = []
    for first in ways:
        chain, used, w = [], set(), first
        while w and w["id"] not in used:
            used.add(w["id"])
            chain.extend(w["nodes"] if not chain else w["nodes"][1:])
            nxt = [c for c in starts.get(w["nodes"][-1], []) if c["id"] not in used or c["id"] == first["id"]]
            if any(c["id"] == first["id"] for c in nxt):
                if len(chain) > len(best):
                    best = chain
                break
            w = nxt[0] if nxt else None
    if not best:
        raise SystemExit("Could not join the M60 pieces into a closed loop.")

    ring = [list(nodes[n]) for n in best if n in nodes]
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    length = sum((((a[0] - b[0]) * 0.6 * 111.32) ** 2 + ((a[1] - b[1]) * 111.32) ** 2) ** 0.5 for a, b in zip(ring, ring[1:]))
    print(f"Closed loop: {len(ring)} points, about {length / 1.609:.1f} miles (the M60 is about 36 miles)")
    lngs, lats = [p[0] for p in ring], [p[1] for p in ring]
    print(f"Extent: lat {min(lats):.4f} to {max(lats):.4f}, lng {min(lngs):.4f} to {max(lngs):.4f}")

    geo = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {"name": "Inside the M60", "source": "OpenStreetMap contributors (ODbL)"},
            "geometry": {"type": "Polygon", "coordinates": [[[round(x, 6), round(y, 6)] for x, y in ring]]},
        }],
    }
    (ROOT / "m60.geojson").write_text(json.dumps(geo), encoding="utf-8")
    print("Wrote m60.geojson")


if __name__ == "__main__":
    main()
