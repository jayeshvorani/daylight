"""Shapes for the city skylines, in skyline units: x 0 to 1600, h up from the horizon.

A shape is (rings, rule). A ring is a list of (x, h) points.
"""

import math
import random  # noqa: F401  (re-exported for the city files)

# A shape is (rings, rule). A ring is a list of (x, h) points.


def shape(*rings, rule="nonzero"):
    return (list(rings), rule)


def R(x0, x1, h, b=0):
    return shape([(x0, b), (x0, h), (x1, h), (x1, b)])


def P(*pts):
    return shape(list(pts))


def taper(xc, wb, wt, h, b=0):
    return P((xc - wb / 2, b), (xc - wt / 2, h), (xc + wt / 2, h), (xc + wb / 2, b))


def spire(xc, w, h0, h1):
    return P((xc - w / 2, h0), (xc, h1), (xc + w / 2, h0))


def mast(xc, w, h0, h1):
    return R(xc - w / 2, xc + w / 2, h1, h0)


def circle_pts(cx, ch, r, n=56, a0=0, a1=2 * math.pi):
    return [
        (
            cx + r * math.cos(a0 + (a1 - a0) * i / n),
            ch + r * math.sin(a0 + (a1 - a0) * i / n),
        )
        for i in range(n + 1)
    ]


def circle(cx, ch, r, n=40):
    return shape(circle_pts(cx, ch, r, n))


def ring(cx, ch, ro, ri, n=72):
    return shape(
        circle_pts(cx, ch, ro, n), circle_pts(cx, ch, ri, n)[::-1], rule="evenodd"
    )


def dome(xc, r, base, squash=1.0, n=24):
    pts = [
        (
            xc + r * math.cos(math.pi * i / n),
            base + squash * r * math.sin(math.pi * i / n),
        )
        for i in range(n + 1)
    ]
    return shape(pts)


def seg(x1, h1, x2, h2, w):
    dx, dy = x2 - x1, h2 - h1
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    return P(
        (x1 + nx, h1 + ny), (x2 + nx, h2 + ny), (x2 - nx, h2 - ny), (x1 - nx, h1 - ny)
    )


def profile(xc, h, b, radius_at, n=40):
    """A round tower: radius_at(t) gives the half width at height fraction t."""
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        r = radius_at(t)
        y = b + t * (h - b)
        left.append((xc - r, y))
        right.append((xc + r, y))
    return shape(left + right[::-1])


def arch_band(x0, x1, base, top, thick, n=40):
    """A parabolic arch from (x0, base) to (x1, base) peaking at top, as a band."""
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        k = 4 * t * (1 - t)
        outer.append((x, base + (top - base) * k))
        inner.append((x, base + (top - base - thick) * k))
    return shape(outer + inner[::-1])


def tree(xc, r, b=0, rnd=None):
    """A rounded tree crown on a short trunk."""
    pts = []
    n = 18
    for i in range(n + 1):
        a = math.pi * i / n
        wob = 1 + (rnd.uniform(-0.12, 0.12) if rnd else 0)
        pts.append((xc + r * math.cos(a) * wob, b + r * 0.6 + r * math.sin(a) * wob))
    return shape([(xc + r, b)] + pts + [(xc - r, b)])


def filler(rnd, x0, x1, lo, hi, wmin=7, wmax=22, gap=0.0, roofs=True):
    """Ordinary buildings across x0..x1, heights between lo and hi."""
    out = []
    x = x0
    while x < x1:
        w = rnd.uniform(wmin, wmax)
        if rnd.random() < gap:
            x += w * 0.6
            continue
        xe = min(x1, x + w)
        h = rnd.uniform(lo, hi)
        out.append(R(x, xe, h))
        if roofs and xe - x > 9:
            k = rnd.random()
            if k < 0.18:  # pitched roof
                out.append(
                    P((x, h), ((x + xe) / 2, h + min(7, (xe - x) * 0.35)), (xe, h))
                )
            elif k < 0.32:  # stepped top
                out.append(
                    R(
                        x + (xe - x) * 0.25,
                        xe - (xe - x) * 0.25,
                        h + rnd.uniform(3, 7),
                        h,
                    )
                )
            elif k < 0.38:  # aerial
                out.append(
                    mast(
                        x + (xe - x) * rnd.uniform(0.3, 0.7),
                        0.8,
                        h,
                        h + rnd.uniform(6, 12),
                    )
                )
        if xe >= x1:
            break
        x = xe - 0.5
    return out




# ---------------------------------------------------------------- places and the noon gap

import datetime
import json
import os
import re
import zoneinfo

_HERE = os.path.dirname(os.path.abspath(__file__))


def load_places():
    """id -> (lat, lon, tz) from the mockup's city list."""
    src = open(os.path.join(_HERE, "..", "shared", "cities.js")).read()
    body = src[src.index("[") : src.index("].map(") + 1]
    body = re.sub(r",(\s*[\]}])", r"\1", body)  # trailing commas
    return {c[0]: (c[3], c[4], c[5]) for c in json.loads(body)}


PLACES = load_places()


def noon_x(city, day):
    """Where the sun stands at solar noon on a day of 2026, in skyline x, and its altitude."""
    lat, lon, tz = PLACES[city]
    b = 2 * math.pi * (day - 81) / 364
    eot = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    dt = datetime.datetime(2026, 1, 1, 12, tzinfo=datetime.timezone.utc) + datetime.timedelta(days=day - 1)
    off = dt.astimezone(zoneinfo.ZoneInfo(tz)).utcoffset().total_seconds() / 60
    x = ((720 - 4 * lon - eot + off) % 1440) / 1440 * 1600
    decl = 23.44 * math.sin(2 * math.pi * (284 + day) / 365)
    return x, 90 - abs(lat - decl)


def gap(city, margin=22):
    """The stretch of skyline under the noon sun on days when it is low (under 40 degrees)."""
    xs = [noon_x(city, d)[0] for d in range(1, 366, 3) if noon_x(city, d)[1] < 40]
    if not xs:
        return (800, 800)
    return (min(xs) - margin, max(xs) + margin)


def gap_cap(city):
    """How high anything may stand under the noon sun: 3 units per degree of the lowest
    noon sun that still counts (12 degrees or more), less 16 for the disc, less 2 spare."""
    alts = [noon_x(city, d)[1] for d in range(1, 366, 3)]
    amin = min([a for a in alts if a >= 12] or [40])
    return max(6.0, 3.0 * amin - 18)


def capped(city, x, h, reach=110):
    """h, lowered where needed under the city's noon sun, easing back over reach units
    either side so a hill dips gently rather than in a notch."""
    ga, gb = gap(city)
    cap = gap_cap(city)
    if h <= cap:
        return h
    d = max(ga - x, 0, x - gb)
    if d >= reach:
        return h
    t = d / reach
    return cap + (h - cap) * t * t * (3 - 2 * t)


def zone_soft(x, h):
    """Ease a ridge under the tiles (left of 640, 52 high) and the globe ring (right of
    1150, 44 high), so far hills never break the zones. The limit rises at a mountain's
    slope beyond each edge, and heights near it are compressed rather than sliced flat."""
    lim = min(52 + max(0.0, x - 640) * 1.3, 44 + max(0.0, 1150 - x) * 1.3) - 2
    knee = 10.0
    if h <= lim - knee:
        return h
    return lim - knee + knee * math.tanh((h - lim + knee) / knee)


# ---------------------------------------------------------------- more shapes

def ridge(rnd, x0, x1, peaks, base=0, jag=0.0, step=5, city=None):
    """A mountain or hill line through control points (x, h), eased between them.
    With city, it dips under the noon sun (see capped())."""
    pts = [(x0, base)]
    peaks = sorted(peaks)
    x = x0
    while x <= x1:
        h = peaks[0][1] if x <= peaks[0][0] else peaks[-1][1]
        for (a, ha), (b2, hb) in zip(peaks, peaks[1:]):
            if a <= x <= b2:
                t = (x - a) / (b2 - a) if b2 > a else 0
                h = ha + (hb - ha) * (1 - math.cos(math.pi * t)) / 2
                break
        if jag:
            h += rnd.uniform(-jag, jag)
        if city:
            h = capped(city, x, h, reach=200)
        h = zone_soft(x, h)
        pts.append((x, max(base, h)))
        x += step
    pts.append((x1, base))
    return shape(pts)


def gable_house(x0, x1, h, roof):
    return P((x0, 0), (x0, h), ((x0 + x1) / 2, h + roof), (x1, h), (x1, 0))


def houses(rnd, x0, x1, lo, hi, wmin=8, wmax=20, gapp=0.0):
    """Low houses of mixed kinds: gables, hipped roofs, flat roofs with a chimney,
    and short terraces, so a row never reads as a fence."""
    out = []
    x = x0
    while x < x1:
        k = rnd.random()
        w = rnd.uniform(wmin, wmax) * (2.2 if k > 0.82 else 1)
        xe = min(x1, x + w)
        h = rnd.uniform(lo, hi)
        if rnd.random() >= gapp and xe - x > 3:
            if k < 0.4:  # gable
                out.append(gable_house(x, xe, h, min(7.0, (xe - x) * rnd.uniform(0.15, 0.32))))
            elif k < 0.6:  # hipped roof
                rh = min(5.0, (xe - x) * 0.2)
                out.append(P((x, 0), (x, h), (x + rh * 1.2, h + rh), (xe - rh * 1.2, h + rh), (xe, h), (xe, 0)))
            elif k < 0.82:  # flat roof, maybe a chimney
                out.append(R(x, xe, h))
                if rnd.random() < 0.5:
                    cx = x + (xe - x) * rnd.uniform(0.2, 0.8)
                    out.append(R(cx - 0.9, cx + 0.9, h + 3, h))
            else:  # a terrace: one long roofline with small gables
                out.append(R(x, xe, h))
                n = max(2, int((xe - x) // 9))
                for i2 in range(n):
                    a = x + (xe - x) * i2 / n
                    b2 = x + (xe - x) * (i2 + 1) / n
                    out.append(P((a, h), ((a + b2) / 2, h + 2.5), (b2, h)))
        if xe >= x1:
            break
        x = xe + (rnd.uniform(0.5, 4) if rnd.random() < 0.35 else 0)
    return out


def church(xc, nave_w, nave_h, tw, th, sh, side=-1, b=0):
    """A nave with a pitched roof, its tower at one end (side -1 left, 1 right) and a spire."""
    out = [gable_house(xc - nave_w / 2, xc + nave_w / 2, nave_h + b, nave_w * 0.22)] if nave_w else []
    tx = xc + side * nave_w / 2
    out += [R(tx - tw / 2, tx + tw / 2, b + th, b), spire(tx, tw * 1.05, b + th, b + th + sh)]
    return out


def onion(xc, r, base, height=None):
    """An onion dome: a narrow neck, a full bulb, a drawn-out tip."""
    hgt = height or 2.4 * r

    def rad(t):
        if t < 0.38:
            return r * (0.55 + 0.45 * math.sin((t / 0.38) * math.pi / 2))
        return r * math.cos(((t - 0.38) / 0.62) * math.pi / 2) ** 1.5

    return profile(xc, base + hgt, base, rad)


def minaret(xc, w, h, b=0):
    """A slender minaret: shaft, one balcony and a pointed cap."""
    return [
        taper(xc, w, w * 0.8, b + h * 0.84, b),
        R(xc - w * 0.85, xc + w * 0.85, b + h * 0.66, b + h * 0.63),
        spire(xc, w * 0.85, b + h * 0.84, b + h),
    ]


def drum_dome(xc, r, base, drum=0.0, lantern=0.0, squash=1.0):
    out = []
    if drum:
        out.append(R(xc - r * 0.95, xc + r * 0.95, base + drum, base))
    out.append(dome(xc, r, base + drum, squash))
    top = base + drum + r * squash
    if lantern:
        out += [R(xc - r * 0.18, xc + r * 0.18, top + lantern, top - 1), spire(xc, r * 0.2, top + lantern, top + lantern * 1.6)]
    return out


def tv_tower(xc, h, shaft=3.2, pod_at=0.72, pod_w=12, pod_h=7, ball=False, mast_h=0.18):
    """A concrete television tower: tapering shaft, a pod or ball, and an aerial."""
    ph = h * pod_at
    out = [taper(xc, shaft * 1.5, shaft, ph + pod_h, 0)]
    if ball:
        out.append(circle(xc, ph + pod_w / 2, pod_w / 2, 28))
        top = ph + pod_w
    else:
        out.append(P((xc - pod_w * 0.35, ph - pod_h * 0.3), (xc - pod_w / 2, ph + pod_h * 0.4), (xc - pod_w / 2, ph + pod_h * 0.7),
                     (xc + pod_w / 2, ph + pod_h * 0.7), (xc + pod_w / 2, ph + pod_h * 0.4), (xc + pod_w * 0.35, ph - pod_h * 0.3)))
        top = ph + pod_h * 0.7
    out += [taper(xc, shaft * 0.8, shaft * 0.45, top + (h - top) * 0.45, top), mast(xc, 0.8, top + (h - top) * 0.45, h)]
    return out


def lattice_tower(xc, wb, h, arch_h=None):
    """A wrought-iron tower on four splayed legs, with an arch between them (side view)."""
    def rad(t):
        return wb / 2 * (1 - t) ** 2.6 + 0.9

    body = profile(xc, h, 0, rad, 48)
    ah = arch_h or h * 0.12
    hole = [(xc - wb * 0.3 + wb * 0.6 * i / 20, ah * math.sin(math.pi * i / 20) * 0.95) for i in range(21)]
    hole = [(x, max(0.0, y)) for x, y in hole]
    return [shape(body[0][0], hole[::-1], rule="evenodd"), mast(xc, 0.7, h - 2, h + 6)]


def suspension(x0, x1, towers, tower_h, deck_h, tw=3.0, cable=0.8):
    """A suspension bridge: deck, towers, and main cables sagging between them."""
    out = [R(x0, x1, deck_h, deck_h - 2)]
    for tx in towers:
        out += [R(tx - tw / 2, tx + tw / 2, tower_h), R(tx - tw * 0.8, tx + tw * 0.8, tower_h * 0.62, tower_h * 0.58)]
    pts = [x0] + list(towers) + [x1]
    for a, b2 in zip(pts, pts[1:]):
        ha = tower_h if a in towers else deck_h
        hb = tower_h if b2 in towers else deck_h
        top = []
        for i in range(21):
            t = i / 20
            x = a + (b2 - a) * t
            if a in towers and b2 in towers:
                y = deck_h + 1.5 + (tower_h - deck_h - 1.5) * (2 * t - 1) ** 2
            else:
                y = ha + (hb - ha) * t
            top.append((x, y))
        out.append(shape(top + [(x, y - cable) for x, y in top[::-1]]))
    return out


def cable_stayed(xc, pylon_h, half, deck_h, n=6, pw=2.6):
    out = [R(xc - half, xc + half, deck_h, deck_h - 2), taper(xc, pw * 1.3, pw * 0.7, pylon_h, 0)]
    for i in range(1, n + 1):
        d = half * i / (n + 0.5)
        hgt = pylon_h - (pylon_h - deck_h) * 0.45 * (1 - i / (n + 1)) - 2
        out += [seg(xc, hgt, xc - d, deck_h, 0.5), seg(xc, hgt, xc + d, deck_h, 0.5)]
    return out


def palm(xc, h, rnd, lean=None):
    lean = rnd.uniform(-4, 4) if lean is None else lean
    tx, th = xc + lean, h
    out = [seg(xc, 0, xc + lean * 0.5, h * 0.55, 1.3), seg(xc + lean * 0.5, h * 0.55, tx, th, 1.1)]
    for a in (-160, -130, -100, -70, -40, -15, 15, 40, 70, 100, 130, 160):
        r = math.radians(a + 90)
        L = rnd.uniform(5, 7.5)
        ex, ey = tx + L * math.cos(r), th + L * math.sin(r) * 0.55 - (L * 0.35 if abs(a) > 60 else 0)
        out.append(P((tx, th + 0.6), (ex, ey), (tx, th - 0.6)))
    return out


def spruce(xc, h, w):
    out = [R(xc - 0.5, xc + 0.5, h * 0.2)]
    for k in range(3):
        b = h * (0.12 + 0.26 * k)
        ww = w * (1 - 0.25 * k)
        out.append(P((xc - ww / 2, b), (xc, b + h * 0.45), (xc + ww / 2, b)))
    return out


def acacia(xc, h, w):
    return [seg(xc, 0, xc - 1, h * 0.75, 1.0), seg(xc - 1, h * 0.6, xc + w * 0.25, h * 0.85, 0.7),
            shape([(xc - w / 2 + 2 * math.cos(math.pi * i / 16) * 0 + (w * i / 16), h * 0.8 + 3.2 * math.sin(math.pi * i / 16)) for i in range(17)]
                  + [(xc + w / 2 - w * i / 16, h * 0.8 - 0.8 * math.sin(math.pi * i / 16)) for i in range(17)])]


def stone_pine(xc, h, w):
    return [seg(xc, 0, xc + 1, h * 0.75, 1.1),
            shape([(xc - w / 2 + w * i / 18, h * 0.72 + h * 0.3 * math.sin(math.pi * i / 18)) for i in range(19)])]


def saguaro(xc, h, w=2.4):
    out = [R(xc - w / 2, xc + w / 2, h - w / 2), dome(xc, w / 2, h - w / 2, 1, 8)]
    for side, ah in ((-1, 0.45), (1, 0.6)):
        ax = xc + side * w * 1.6
        out += [R(min(xc, ax) - 0.4, max(xc, ax) + 0.4, h * ah, h * ah - w * 0.8),
                R(ax - w * 0.4, ax + w * 0.4, h * (ah + 0.25), h * ah - w * 0.8), dome(ax, w * 0.4, h * (ah + 0.25), 1, 6)]
    return out


def ferris(xc, r, hub, n=16):
    out = [ring(xc, hub, r, r - 1.6)]
    for i in range(n):
        a = 2 * math.pi * i / n
        out += [seg(xc, hub, xc + (r - 1) * math.cos(a), hub + (r - 1) * math.sin(a), 0.5),
                circle(xc + (r + 1.2) * math.cos(a), hub + (r + 1.2) * math.sin(a), 1.4, 8)]
    out += [circle(xc, hub, 2.2, 12), seg(xc, hub, xc - r * 0.45, 0, 1.6), seg(xc, hub, xc + r * 0.45, 0, 1.6)]
    return out


def pyramid(xc, w, h, b=0):
    return P((xc - w / 2, b), (xc, b + h), (xc + w / 2, b))


def crane(x, h, jib, side=1):
    return [R(x - 0.8, x + 0.8, h), seg(x - side * jib * 0.25, h, x + side * jib, h, 1.0), spire(x, 2, h, h + 4),
            mast(x + side * jib * 0.8, 0.3, h - 10, h)]


def town(city, rnd, left=(6, 22), mid=(20, 50), right=(6, 20), far_mid=None, roofs=True, pitched=False,
         gap_h=(6, 22), mid_span=(645, 1145)):
    """Ordinary buildings across the screen, low under the noon sun.

    Returns (far, near) lists. Landmarks go on top of these in each city's function.
    """
    ga, gb = gap(city)
    far, near = [], []
    fill = (lambda a, b, lo, hi: houses(rnd, a, b, lo, hi)) if pitched else (lambda a, b, lo, hi: filler(rnd, a, b, lo, hi, roofs=roofs))
    near += fill(0, mid_span[0], *left)
    near += fill(mid_span[1], 1600, *right)
    for a, b in ((mid_span[0], ga), (gb, mid_span[1])):
        if b - a > 4:
            near += fill(a, b, *mid)
            if far_mid:
                far += filler(rnd, a, b, *far_mid, wmin=8, wmax=16, roofs=False)
    cap = gap_cap(city) - (8 if (pitched or roofs) else 0)
    lo, hi = gap_h
    hi = max(4.0, min(hi, cap))
    near += fill(max(ga, mid_span[0]), min(gb, mid_span[1]), min(lo, hi * 0.6), hi)
    return far, near
