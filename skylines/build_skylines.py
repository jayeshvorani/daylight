"""Builds the city skylines for the Sun wallpaper.

Each city is composed here from simple shapes in skyline units: x from 0 to 1600
across the whole screen (midnight to midnight on the sky's time axis), h upwards
from the horizon. The page scales the units by screen width / 1600.

Writes:
  skylines/<id>.svg   one file per city, the source the native app will draw
  shared/skylines.js  the same paths for the HTML mockup (works from file://)
  skylines/skylines.json  the same bundle as JSON, for the native app

Layers:
  far   distant buildings, drawn hazier and with sparse lit windows
  near  ordinary buildings, which get lit windows after dusk
  mark  landmarks and trees, never given windows

Layout rules (from measuring the mockup at 1280 x 832 with three places):
  - check_zones(): left zone, x < 640, sits under the place tiles: nothing above
    52; right zone, x > 1150, sits under the globe's ring: nothing above 44.
    The middle may rise to about 130.
  - check_noon(): on every day the noon sun is 12 degrees or more up, the
    skyline under it stays a disc's height below it (3 units per degree, less
    16), so the midday sun is never hidden. lib.gap() gives each city the
    stretch to keep low, and lib.town() fills it with low buildings.
"""

import datetime
import json
import math
import os
import re
import sys
import zoneinfo

W, H = 1600, 160
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cities_europe  # noqa: E402
import cities_samples  # noqa: E402
import cities_americas  # noqa: E402
import cities_asia  # noqa: E402
import cities_africa  # noqa: E402
import cities_generic  # noqa: E402

REGIONS = [cities_samples, cities_europe, cities_americas, cities_asia, cities_africa, cities_generic]


# ---------------------------------------------------------------- output


def ring_d(pts):
    return "M" + " L".join(f"{x:.1f} {H - h:.1f}" for x, h in pts) + " Z"


def to_paths(shapes):
    return [
        {"d": " ".join(ring_d(r) for r in rings), "rule": rule}
        for rings, rule in shapes
    ]


def svg(city, layers):
    fills = {"far": "#5b6478", "near": "#262c3c", "mark": "#151926"}
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f"  <!-- {city}: skyline units, x 0 to {W} across the day, ground at y = {H}. Layers: far, near, mark. -->",
    ]
    for name in ("far", "near", "mark"):
        out.append(f'  <g id="{name}" fill="{fills[name]}">')
        for p in layers[name]:
            out.append(f'    <path fill-rule="{p["rule"]}" d="{p["d"]}"/>')
        out.append("  </g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


# Zones, in skyline units: anything taller than these limits must stay in the middle
LEFT_END, RIGHT_START = 640, 1150
LEFT_MAX, RIGHT_MAX = 52, 44


def check_zones(city, shapes):
    bad = []
    for layer, items in shapes.items():
        for rings, _ in items:
            for x, h in (pt for r in rings for pt in r):
                if (x < LEFT_END and h > LEFT_MAX) or (x > RIGHT_START and h > RIGHT_MAX):
                    bad.append(f"{city} {layer}: ({x:.0f}, {h:.0f})")
                    break
    for b in bad:
        print("ZONE WARNING", b)
    return not bad


def load_places():
    """id -> (lat, lon, tz) from the mockup's city list."""
    src = open(os.path.join(HERE, "..", "shared", "cities.js")).read()
    body = src[src.index("[") : src.index("].map(") + 1]
    body = re.sub(r",(\s*[\]}])", r"\1", body)  # trailing commas
    return {c[0]: (c[3], c[4], c[5]) for c in json.loads(body)}


def top_profile(shapes):
    """Height of the skyline's top edge at each whole x."""
    top = [0.0] * (W + 1)
    for items in shapes.values():
        for rings, _ in items:
            for r in rings:
                for (x0, h0), (x1, h1) in zip(r, r[1:] + r[:1]):
                    if x1 < x0:
                        x0, h0, x1, h1 = x1, h1, x0, h0
                    for xi in range(max(0, math.ceil(x0)), min(W, math.floor(x1)) + 1):
                        t = 0 if x1 == x0 else (xi - x0) / (x1 - x0)
                        top[xi] = max(top[xi], h0 + (h1 - h0) * t)
    return top


# The noon gap: on any day when the sun is 12 degrees or more up at noon, the
# skyline under the noon sun stays at least a disc's height below it. 3 units per
# degree is the flattest sky the mockup draws (1280 x 832 with three places).
UNITS_PER_DEG = 3.0


def check_noon(city, shapes, place):
    lat, lon, tz = place
    zone = zoneinfo.ZoneInfo(tz)
    top = top_profile(shapes)
    worst = None
    for d in range(1, 366, 3):
        b = 2 * math.pi * (d - 81) / 364
        eot = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
        dt = datetime.datetime(2026, 1, 1, 12, tzinfo=datetime.timezone.utc) + datetime.timedelta(days=d - 1)
        off = dt.astimezone(zone).utcoffset().total_seconds() / 60
        x = ((720 - 4 * lon - eot + off) % 1440) / 1440 * W
        decl = 23.44 * math.sin(2 * math.pi * (284 + d) / 365)
        alt = 90 - abs(lat - decl)
        if alt < 12:  # a sun this low sits behind rooftops and hills there too
            continue
        limit = UNITS_PER_DEG * alt - 16
        h = max(top[max(0, int(x) - 15) : min(W, int(x) + 16)])
        if h > limit and (worst is None or h - limit > worst[2] - worst[3]):
            worst = (d, x, h, limit)
    if worst:
        d, x, h, limit = worst
        print(f"NOON WARNING {city}: day {d}, noon at x {x:.0f}, skyline {h:.0f} > {limit:.0f}")
    return worst is None


def main():
    places = load_places()
    CITIES = {}
    for region in REGIONS:
        CITIES.update(region.CITIES)
    bundle = {}
    ok = True
    for city, fn in CITIES.items():
        shapes = fn()
        ok = check_zones(city, shapes) and ok
        if city == "generic":
            # It may stand anywhere, so it stays low everywhere rather than keeping a gap
            top = max((h for items in shapes.values() for rings, _ in items for r in rings for _, h in r), default=0)
            if top > cities_generic.GENERIC_MAX:
                print(f"NOON WARNING generic: {top:.0f} > {cities_generic.GENERIC_MAX}")
                ok = False
        else:
            ok = check_noon(city, shapes, places[city]) and ok
        layers = {k: to_paths(v) for k, v in shapes.items()}
        with open(os.path.join(HERE, f"{city}.svg"), "w") as f:
            f.write(svg(city, layers))
        bundle[city] = {"w": W, "h": H, **layers}
    js = (
        "/* City skylines, generated by skylines/build_skylines.py. Do not edit by hand. */\n"
        "window.SKYLINES = " + json.dumps(bundle, separators=(",", ":")) + ";\n"
    )
    with open(os.path.join(HERE, "..", "shared", "skylines.js"), "w") as f:
        f.write(js)
    # The same bundle as plain JSON, for the native app (~/Developer/DayLight)
    with open(os.path.join(HERE, "skylines.json"), "w") as f:
        json.dump(bundle, f, separators=(",", ":"))
    missing = [c for c in places if c not in CITIES]
    print(f"wrote {len(CITIES)} skylines ({len(js) // 1024} KB)" + ("" if ok else ", with warnings"))
    if missing:
        print(f"{len(missing)} cities still on hills:", ", ".join(missing))


if __name__ == "__main__":
    main()
