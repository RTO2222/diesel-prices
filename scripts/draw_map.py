#!/usr/bin/env python3
"""Draw maps/diesel-map.jpg: the search area on an OpenStreetMap background,
each station numbered by price (1 = cheapest), with the ranked list beside it.

The background is stitched from OpenStreetMap tiles once and kept as
maps/basemap.png, so the daily redraw downloads nothing. Pass --refresh to
fetch the tiles again (for example after the search area changes).
Map data © OpenStreetMap contributors.
"""

import csv
import io
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

import cairocffi as cairo
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "maps"
BASEMAP = OUT / "basemap.png"
ZOOM = 13
TILE = 256
TILE_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
UA = "diesel-prices map (github.com/RTO2222/diesel-prices)"
PAD = 0.012  # degrees of margin round the area

MAP_W = 1400           # map panel width in pixels (the height follows the area)
PANEL_W = 640          # ranked list on the right
INK = (0.07, 0.07, 0.07)
PAPER = (0.98, 0.98, 0.98)
FONT = "DejaVu Sans"


# ---- Web Mercator -----------------------------------------------------------
def to_px(lat, lng, z=ZOOM):
    n = TILE * 2 ** z
    x = (lng + 180) / 360 * n
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n
    return x, y


def load_ring(name):
    return json.loads((ROOT / name).read_text())["features"][0]["geometry"]["coordinates"][0]


def frame():
    ring = load_ring("area.geojson")
    lngs, lats = [p[0] for p in ring], [p[1] for p in ring]
    x0, y0 = to_px(max(lats) + PAD, min(lngs) - PAD)
    x1, y1 = to_px(min(lats) - PAD, max(lngs) + PAD)
    return x0, y0, x1, y1


# ---- background --------------------------------------------------------------
def build_basemap():
    x0, y0, x1, y1 = frame()
    tx0, ty0, tx1, ty1 = int(x0 // TILE), int(y0 // TILE), int(x1 // TILE), int(y1 // TILE)
    big = Image.new("RGB", ((tx1 - tx0 + 1) * TILE, (ty1 - ty0 + 1) * TILE), "white")
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            req = urllib.request.Request(TILE_URL.format(z=ZOOM, x=tx, y=ty), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as resp:
                tile = Image.open(io.BytesIO(resp.read())).convert("RGB")
            big.paste(tile, ((tx - tx0) * TILE, (ty - ty0) * TILE))
            time.sleep(0.2)  # be gentle with the tile servers
    crop = big.crop((int(x0 - tx0 * TILE), int(y0 - ty0 * TILE), int(x1 - tx0 * TILE), int(y1 - ty0 * TILE)))
    # Quiet, monochrome background so the price markers stand out.
    grey = ImageOps.grayscale(crop)
    grey = grey.point(lambda v: int(150 + v * 105 / 255))  # lift into a pale range
    OUT.mkdir(exist_ok=True)
    grey.convert("RGB").save(BASEMAP)
    print(f"Saved {BASEMAP.name}: {crop.size[0]}x{crop.size[1]} from {(tx1-tx0+1)*(ty1-ty0+1)} tiles")


# ---- data --------------------------------------------------------------------
def read_csv(name):
    path = ROOT / "prices" / name
    if not path.exists():
        return []
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    for r in rows:
        r["price"] = float(r["Diesel (p/litre)"])
    rows.sort(key=lambda r: (r["price"], r["Station"]))
    return rows


def price_colour(p, lo, hi):
    """Green (cheapest) through amber to red (dearest)."""
    t = 0 if hi == lo else (p - lo) / (hi - lo)
    stops = [(0.0, (0.10, 0.55, 0.30)), (0.5, (0.93, 0.62, 0.10)), (1.0, (0.80, 0.16, 0.13))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            return tuple(ca[i] + (cb[i] - ca[i]) * u for i in range(3))
    return stops[-1][1]


# ---- drawing -----------------------------------------------------------------
def text(ctx, s, x, y, size, bold=False, colour=INK, align="left"):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    if align == "center":
        x -= ext[2] / 2 + ext[0]
    elif align == "right":
        x -= ext[4]
    ctx.set_source_rgb(*colour)
    ctx.move_to(x, y)
    ctx.show_text(s)
    return ext[4]


def fit(ctx, s, size, max_w, bold=False):
    """Shorten s with an ellipsis until it fits max_w."""
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    if ctx.text_extents(s)[4] <= max_w:
        return s
    while s and ctx.text_extents(s + "…")[4] > max_w:
        s = s[:-1]
    return s.rstrip() + "…"


def draw():
    if not BASEMAP.exists():
        build_basemap()
    base = Image.open(BASEMAP).convert("RGB")
    x0, y0, x1, y1 = frame()
    scale = MAP_W / base.size[0]
    map_h = round(base.size[1] * scale)
    base = base.resize((MAP_W, map_h), Image.LANCZOS)

    rows = read_csv("latest.csv")
    m60 = read_csv("inside-m60.csv")
    if not rows:
        raise SystemExit("No prices to draw.")
    lo, hi = rows[0]["price"], rows[-1]["price"]
    checked = max(r["Price reported"] for r in rows)
    try:
        import datetime as dt
        checked = dt.date.fromisoformat(checked).strftime("%-d %b %Y")
    except ValueError:
        pass
    for r in rows + m60:
        r["Station"] = r["Station"].replace(" - Petrol Filling Station", "").replace(" Superstore", "")

    W, H = MAP_W + PANEL_W, max(map_h, 60 + 46 * len(rows) + 420)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*PAPER)
    ctx.paint()

    # background map (Pillow RGB -> cairo BGRX)
    buf = bytearray(base.convert("RGBA").tobytes("raw", "BGRA"))
    img = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_RGB24, MAP_W, map_h, MAP_W * 4)
    ctx.set_source_surface(img, 0, 0)
    ctx.paint()

    def P(lat, lng):
        x, y = to_px(lat, lng)
        return (x - x0) * scale, (y - y0) * scale

    # M60 ring (where it crosses the frame), dashed
    ctx.save()
    ctx.rectangle(0, 0, MAP_W, map_h)
    ctx.clip()
    ctx.new_path()
    for lng, lat in load_ring("m60.geojson"):
        ctx.line_to(*P(lat, lng))
    ctx.close_path()
    ctx.set_source_rgba(0.1, 0.1, 0.1, 0.06)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.1, 0.1, 0.1, 0.7)
    ctx.set_line_width(2.5)
    ctx.set_dash([10, 7])
    ctx.stroke()
    ctx.restore()

    # search area outline
    ctx.new_path()
    for lng, lat in load_ring("area.geojson"):
        ctx.line_to(*P(lat, lng))
    ctx.close_path()
    ctx.set_source_rgba(*INK, 0.05)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(3)
    ctx.set_dash([])
    ctx.stroke()

    # markers: dearest first so the cheapest end up on top
    ranked = list(enumerate(rows, 1))
    for rank, r in reversed(ranked):
        x, y = P(float(r["Lat"]), float(r["Lng"]))
        rad = 19 if r["price"] == lo else 15
        ctx.arc(x, y, rad + 2.5, 0, 2 * math.pi)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
        ctx.arc(x, y, rad, 0, 2 * math.pi)
        ctx.set_source_rgb(*price_colour(r["price"], lo, hi))
        ctx.fill()
        text(ctx, str(rank), x, y + (6 if rad > 15 else 5), 15 if rad > 15 else 13, bold=True,
             colour=(1, 1, 1), align="center")

    # M60 label + attribution on the map
    text(ctx, "- - -  M60 (stations inside it aren't in this list)", 24, map_h - 46, 16, colour=INK)
    ctx.set_source_rgba(1, 1, 1, 0.85)
    ctx.rectangle(MAP_W - 300, map_h - 30, 300, 30)
    ctx.fill()
    text(ctx, "Map data © OpenStreetMap contributors", MAP_W - 12, map_h - 10, 14, colour=INK, align="right")

    # ---- ranked list panel ----
    px = MAP_W + 40
    pw = PANEL_W - 80
    y = 70
    text(ctx, "DIESEL PRICES", px, y, 40, bold=True)
    y += 36
    text(ctx, f"Standard diesel (B7) · latest report {checked}", px, y, 17)
    y += 26
    best = [r for r in rows if r["price"] == lo]
    text(ctx, f"{len(rows)} stations, cheapest first", px, y, 17)
    y += 34

    ctx.rectangle(px, y, pw, 1.5)
    ctx.set_source_rgb(*INK)
    ctx.fill()
    y += 32
    for rank, r in ranked:
        cx, cy = px + 16, y - 6
        ctx.arc(cx, cy, 15, 0, 2 * math.pi)
        ctx.set_source_rgb(*price_colour(r["price"], lo, hi))
        ctx.fill()
        text(ctx, str(rank), cx, cy + 5, 13, bold=True, colour=(1, 1, 1), align="center")
        text(ctx, f"{r['price']:.1f}p", px + pw, y, 19, bold=True, align="right")
        name = fit(ctx, r["Station"], 17, pw - 160, bold=r["price"] == lo)
        text(ctx, name, px + 44, y - 2, 17, bold=r["price"] == lo)
        text(ctx, r["Postcode"], px + 44, y + 17, 13, colour=(0.35, 0.35, 0.35))
        y += 46

    if m60:
        y += 10
        ctx.rectangle(px, y, pw, 1.5)
        ctx.set_source_rgb(*INK)
        ctx.fill()
        y += 36
        mb = m60[0]
        text(ctx, "CHEAPEST INSIDE THE M60", px, y, 15, bold=True)
        y += 34
        text(ctx, f"{mb['price']:.1f}p", px, y, 30, bold=True)
        y += 28
        text(ctx, fit(ctx, f"{mb['Station']} · {mb['Postcode']}", 17, pw), px, y, 17)
        y += 22
        text(ctx, "Not on the map: shown for comparison", px, y, 14, colour=(0.35, 0.35, 0.35))

    # crop to the content height
    surf.flush()
    out = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    out = out.crop((0, 0, W, max(map_h, int(y) + 50)))
    OUT.mkdir(exist_ok=True)
    out.save(OUT / "diesel-map.jpg", quality=88)
    print(f"Saved maps/diesel-map.jpg ({out.size[0]}x{out.size[1]}), {len(rows)} stations")


if __name__ == "__main__":
    if "--refresh" in sys.argv and BASEMAP.exists():
        BASEMAP.unlink()
    draw()
