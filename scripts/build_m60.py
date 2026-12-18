#!/usr/bin/env python3
"""Build m60.geojson: the area inside the M60 ring road.

Takes the M60's main carriageways from OpenStreetMap (Overpass API) and chains
the one-way pieces of one carriageway end to end until they close into a loop.
That loop is the boundary. Run it by hand (Actions > Build M60 area) only if
the ring needs redoing.
"""

import json
import math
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

    # Join one-way pieces end to start into longer chains.
    by_start = defaultdict(list)
    for w in ways:
        by_start[w["nodes"][0]].append(w)
    used, chains = set(), []
    for w in ways:
        if w["id"] in used:
            continue
        # walk back to the beginning of this run of pieces
        first, seen = w, {w["id"]}
        while True:
            prev = [p for p in ways if p["nodes"][-1] == first["nodes"][0] and p["id"] not in used and p["id"] not in seen]
            if len(prev) != 1:
                break
            first = prev[0]
            seen.add(first["id"])
        chain, cur = [], first
        while cur and cur["id"] not in used:
            used.add(cur["id"])
            chain.extend(cur["nodes"] if not chain else cur["nodes"][1:])
            nxt = [c for c in by_start.get(cur["nodes"][-1], []) if c["id"] not in used]
            cur = nxt[0] if len(nxt) == 1 else None
        chains.append([nodes[n] for n in chain if n in nodes])

    # Keep the pieces that run clockwise round the middle of the ring, in order.
    allpts = list(nodes.values())
    cx = sum(p[0] for p in allpts) / len(allpts)
    cy = sum(p[1] for p in allpts) / len(allpts)
    def ang(p):
        return math.atan2(p[1] - cy, (p[0] - cx) * 0.6)
    def turn(ch):
        t = 0.0
        for a, b in zip(ch, ch[1:]):
            d = ang(b) - ang(a)
            d = (d + math.pi) % (2 * math.pi) - math.pi
            t += d
        return t
    cw = [c for c in chains if len(c) > 1 and turn(c) < 0]
    total = sum(-turn(c) for c in cw)
    print(f"{len(chains)} chains; {len(cw)} run clockwise, covering {math.degrees(total):.0f} degrees of the ring")
    cw.sort(key=lambda c: -ang(c[len(c) // 2]))
    best = [pt for c in cw for pt in c]
    if math.degrees(total) < 330:
        raise SystemExit("The clockwise pieces don't go most of the way round; check the data.")

    ring = [list(p) for p in best]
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
