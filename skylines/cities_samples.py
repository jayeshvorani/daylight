"""London, New York and Sydney: the style sample approved on 17 December."""

from lib import *  # noqa: F401,F403


# ---------------------------------------------------------------- London
# Seen from the South Bank looking north: west on the left, east on the right.
# Solar noon runs from 11:44 GMT to 13:14 BST over the year (x about 782 to 874).
# The low-sun part of that is kept low; build_skylines.check_noon() checks it.


def london():
    rnd = random.Random(11)
    far, near, mark = [], [], []

    # Left: Battersea Power Station among low terraces
    near += filler(rnd, 0, 620, 8, 26, gap=0.05)
    bx = 300
    mark += [R(bx - 34, bx + 34, 26), R(bx - 28, bx + 28, 32)]
    for cx in (bx - 30, bx - 18, bx + 18, bx + 30):
        mark += [taper(cx, 5.4, 4.2, 50, 26)]

    # Westminster: the Elizabeth Tower and the Palace beside it
    ex = 652
    mark += [R(ex - 30, ex - 5, 30), R(ex + 5, ex + 18, 26)]
    for k in range(-28, -5, 5):
        mark += [spire(ex + k + 2.5, 2.6, 30, 35)]
    mark += [R(ex - 5, ex + 5, 74)]  # shaft
    mark += [R(ex - 6.5, ex + 6.5, 84, 72)]  # clock stage
    mark += [R(ex - 5.5, ex + 5.5, 90, 84)]  # belfry
    mark += [spire(ex, 11, 90, 108), mast(ex, 0.9, 107, 113)]
    mark += [mast(ex - 5.5, 1.4, 90, 95), mast(ex + 5.5, 1.4, 90, 95)]

    # The London Eye, on the river
    lx, lr, lh = 712, 44, 52
    mark += [ring(lx, lh, lr, lr - 2.4)]
    for i in range(16):
        a = 2 * math.pi * i / 16
        mark += [
            seg(
                lx,
                lh,
                lx + (lr - 1.5) * math.cos(a),
                lh + (lr - 1.5) * math.sin(a),
                0.7,
            )
        ]
        mark += [
            circle(
                lx + (lr + 1.6) * math.cos(a), lh + (lr + 1.6) * math.sin(a), 1.8, 10
            )
        ]
    mark += [
        circle(lx, lh, 3.2, 14),
        seg(lx, lh, lx - 16, 0, 2.2),
        seg(lx, lh, lx - 7, 0, 1.6),
    ]

    # The river and its bridges: low, so the midday sun shows
    near += [R(756, 760, 10), R(760, 852, 7, 4.5), R(852, 856, 10)]
    for k in range(6):
        near += [R(764 + k * 15, 766 + k * 15, 4.5)]
    near += filler(rnd, 600, 690, 18, 38)

    # St Paul's Cathedral
    sx = 878
    mark += [R(sx - 26, sx + 26, 26), R(sx - 14, sx + 14, 36)]
    mark += [R(sx - 30, sx - 22, 42, 26), R(sx + 22, sx + 30, 42, 26)]  # west towers
    mark += [dome(sx - 26, 4, 42, 1.3, 10), dome(sx + 26, 4, 42, 1.3, 10)]
    mark += [R(sx - 13, sx + 13, 50, 36)]  # drum
    mark += [dome(sx, 13.5, 50, 1.15)]  # dome
    mark += [R(sx - 3, sx + 3, 70, 64), spire(sx, 3, 70, 76), mast(sx, 1, 76, 80)]
    near += filler(rnd, 856, 905, 14, 30)

    # The City cluster
    # 20 Fenchurch Street, the "Walkie-Talkie": wider at the top
    mark += [P((918, 0), (914, 60), (916, 70), (938, 76), (946, 74), (944, 0))]
    # The Leadenhall Building, the "Cheesegrater": sloping face to the west
    mark += [P((952, 0), (952, 22), (972, 104), (984, 104), (984, 0))]
    mark += [mast(980, 0.8, 104, 109)]
    # 30 St Mary Axe, the "Gherkin"
    mark += [
        profile(
            1006,
            92,
            0,
            lambda t: (
                11 * math.sqrt(max(0.0, 1 - ((t - 0.38) / 0.62) ** 2))
                + (0.6 if t < 0.97 else 0)
            ),
        )
    ]
    # 22 Bishopsgate behind, and the Scalpel's angled top
    far += [R(988, 1026, 110)]
    mark += [P((1024, 0), (1024, 86), (1040, 96), (1040, 0))]
    far += filler(rnd, 905, 1060, 40, 80, wmin=10, wmax=20, roofs=False)
    near += filler(rnd, 905, 1060, 20, 44)

    # The Shard, south of the river
    shx = 1092
    mark += [
        P(
            (shx - 24, 0),
            (shx - 3.5, 124),
            (shx - 2, 131),
            (shx - 0.5, 126),
            (shx + 1, 133),
            (shx + 2.5, 125),
            (shx + 4.5, 122),
            (shx + 24, 0),
        )
    ]
    near += filler(rnd, 1060, 1150, 12, 30)

    # Tower Bridge
    tb = 1205
    for cx in (tb - 22, tb + 22):
        mark += [R(cx - 6, cx + 6, 30, 6), R(cx - 4, cx + 4, 34, 30)]
        mark += [
            spire(cx - 4.5, 3, 30, 38),
            spire(cx + 4.5, 3, 30, 38),
            spire(cx, 4, 34, 42),
        ]
    mark += [R(tb - 16, tb + 16, 26, 23)]  # high walkways
    mark += [R(tb - 60, tb + 60, 9, 6.5)]  # road deck
    mark += [seg(tb - 28, 26, tb - 58, 9, 1.2), seg(tb + 28, 26, tb + 58, 9, 1.2)]

    # Right: Canary Wharf in the distance, then low rooftops
    near += filler(rnd, 1150, 1600, 6, 22, gap=0.08)
    far += [
        R(1390, 1404, 30),
        spire(1397, 14, 30, 36),
        R(1372, 1386, 24),
        R(1408, 1420, 26),
        R(1360, 1370, 18),
        R(1424, 1434, 21),
    ]
    return dict(far=far, near=near, mark=mark)


# ---------------------------------------------------------------- New York
# Seen from Jersey City looking east: Midtown on the left, Lower Manhattan on the
# right, the Statue of Liberty in front of it on the harbour.
# Solar noon runs from about 11:40 EST to 13:06 EDT (x about 777 to 874).
# The low-sun part of that is kept low; build_skylines.check_noon() checks it.


def new_york():
    rnd = random.Random(23)
    far, near, mark = [], [], []

    # Left: the Palisades and the George Washington Bridge, far off
    near += filler(rnd, 0, 200, 4, 14, gap=0.2)
    gx = 300
    for cx in (gx - 60, gx + 60):
        far += [
            R(cx - 3, cx + 3, 38),
            R(cx - 4, cx + 4, 16, 13),
            R(cx - 4, cx + 4, 30, 27),
        ]
    far += [R(gx - 140, gx + 140, 13, 11)]
    for k in range(-1, 2, 2):
        pts = []
        for i in range(21):
            t = i / 20
            x = gx - 60 + 120 * t
            pts.append((x, 13 + 25 * (2 * t - 1) ** 2))
        far += [shape(pts + [(p[0], p[1] - 0.8) for p in pts[::-1]])]
    near += filler(rnd, 200, 620, 6, 24, gap=0.06)

    # Midtown
    far += filler(rnd, 645, 760, 40, 80, wmin=8, wmax=16, roofs=False)
    near += filler(rnd, 645, 760, 24, 58, wmin=7, wmax=15)
    near += filler(rnd, 620, 645, 10, 30)
    # 432 Park Avenue: a thin slab
    mark += [R(666, 672, 122)]
    # Central Park Tower
    mark += [R(648, 662, 118), R(650, 660, 124, 118)]
    # The Empire State Building
    ex = 690
    mark += [
        R(ex - 16, ex + 16, 40),
        R(ex - 12, ex + 12, 92),
        R(ex - 9, ex + 9, 100),
        R(ex - 6, ex + 6, 105),
        R(ex - 3.5, ex + 3.5, 110),
        taper(ex, 3, 1.6, 120, 110),
        mast(ex, 0.9, 120, 132),
    ]
    # The Chrysler Building: stacked arches and a needle
    cx = 740
    mark += [R(cx - 12, cx + 12, 72), R(cx - 9, cx + 9, 84)]
    for i, (w, h) in enumerate([(9, 84), (7.5, 90), (6, 95), (4.6, 99), (3.4, 102)]):
        mark += [dome(cx, w, h, 0.9, 16)]
    mark += [spire(cx, 2.6, 104, 122)]
    # One Vanderbilt
    mark += [
        P((710, 0), (710, 96), (716, 112), (720, 114), (724, 102), (724, 0)),
        mast(718, 0.8, 112, 124),
    ]

    # The Village: low, so the midday sun shows
    near += filler(rnd, 760, 880, 8, 26, wmin=6, wmax=14)

    # Lower Manhattan
    far += filler(rnd, 880, 1060, 36, 70, wmin=8, wmax=16, roofs=False)
    near += filler(rnd, 880, 1060, 20, 52, wmin=7, wmax=15)
    # One World Trade Center: a tapered obelisk with its spire
    wx = 968
    mark += [
        R(wx - 13, wx + 13, 18),
        P((wx - 13, 18), (wx - 6, 112), (wx + 6, 112), (wx + 13, 18)),
        R(wx - 5, wx + 5, 114, 111),
        mast(wx, 1.2, 114, 136),
    ]
    # 3 World Trade Center and 4 World Trade Center
    mark += [R(990, 1006, 88), mast(994, 0.7, 88, 96), mast(1002, 0.7, 88, 96)]
    mark += [P((936, 0), (936, 76), (950, 80), (950, 0))]
    # 70 Pine Street's spire and 40 Wall Street's pyramid
    mark += [R(1022, 1032, 72), spire(1027, 10, 72, 84)]
    mark += [
        R(1040, 1050, 66),
        P((1040, 66), (1045, 74), (1050, 66)),
        mast(1045, 0.7, 74, 80),
    ]

    # The harbour, and the Statue of Liberty on Liberty Island
    sx = 1112
    mark += [R(sx - 30, sx + 30, 3)]
    mark += [
        P(
            (sx - 18, 3),
            (sx - 14, 9),
            (sx - 10, 7),
            (sx - 6, 12),
            (sx + 6, 12),
            (sx + 10, 7),
            (sx + 14, 9),
            (sx + 18, 3),
        )
    ]  # star fort
    mark += [taper(sx, 13, 10, 36, 12), R(sx - 6.5, sx + 6.5, 39, 36)]  # pedestal
    # The figure: robe, raised right arm with the torch, crown, tablet
    mark += [
        P(
            (sx - 5.5, 39),
            (sx - 4.5, 54),
            (sx - 3.6, 64),
            (sx - 2.2, 68),
            (sx - 1.8, 71.5),
            (sx + 1.8, 71.5),
            (sx + 2.2, 68),
            (sx + 3.4, 63),
            (sx + 4.8, 56),
            (sx + 5.5, 39),
        )
    ]
    mark += [circle(sx, 73.4, 2.3, 14)]  # head
    for a in range(-60, 61, 20):  # crown rays
        r = math.radians(90 + a)
        mark += [
            seg(
                sx + 1.6 * math.cos(r),
                73.4 + 1.6 * math.sin(r),
                sx + 5 * math.cos(r),
                73.4 + 5 * math.sin(r),
                0.8,
            )
        ]
    mark += [
        seg(sx - 2.6, 66, sx - 4.4, 86, 2.0)
    ]  # raised arm (the figure's right, on our left)
    mark += [
        taper(sx - 4.6, 1.8, 3.2, 89.5, 86),
        P((sx - 6, 89.5), (sx - 4.6, 94), (sx - 3.2, 89.5)),
    ]  # torch and flame
    mark += [
        P((sx + 3.4, 58), (sx + 6.8, 60), (sx + 6.4, 65), (sx + 3.4, 63))
    ]  # tablet

    # Right: Brooklyn and the Verrazzano-Narrows Bridge, far off
    near += filler(rnd, 1150, 1600, 4, 18, gap=0.12)
    vx = 1430
    for cx in (vx - 70, vx + 70):
        far += [R(cx - 2.5, cx + 2.5, 32), R(cx - 3.5, cx + 3.5, 25, 23)]
    far += [R(vx - 150, vx + 150, 10, 8)]
    pts = [(vx - 70 + 140 * i / 24, 10 + 22 * (2 * i / 24 - 1) ** 2) for i in range(25)]
    far += [shape(pts + [(p[0], p[1] - 0.8) for p in pts[::-1]])]
    return dict(far=far, near=near, mark=mark)


# ---------------------------------------------------------------- Sydney
# Seen from the harbour looking west: the Botanic Garden and the Opera House on the
# left, the city centre behind, the Harbour Bridge to the right.
# Solar noon runs from about 11:44 AEST to 13:14 AEDT (x about 781 to 877).
# The low-sun part of that is kept low; build_skylines.check_noon() checks it.


def sydney():
    rnd = random.Random(37)
    far, near, mark = [], [], []

    # Left: low suburbs and the trees of the Botanic Garden
    near += filler(rnd, 0, 420, 5, 18, gap=0.15)
    for k in range(26):
        x = 420 + k * 7.6 + rnd.uniform(-2, 2)
        mark += [tree(x, rnd.uniform(5, 8.5), 0, rnd)]

    # The city centre behind the Opera House
    far += filler(rnd, 645, 775, 40, 88, wmin=8, wmax=16, roofs=False)
    near += filler(rnd, 645, 775, 22, 60, wmin=7, wmax=15)
    # Sydney Tower: a slim shaft, its turret and spire
    tx = 708
    mark += [R(tx - 2.4, tx + 2.4, 100)]
    mark += [
        P(
            (tx - 9, 100),
            (tx - 10, 104),
            (tx - 10, 110),
            (tx - 8, 113),
            (tx + 8, 113),
            (tx + 10, 110),
            (tx + 10, 104),
            (tx + 9, 100),
        )
    ]
    mark += [taper(tx, 4, 1.2, 126, 113), mast(tx, 0.7, 126, 131)]
    for k in (-1, 1):
        mark += [seg(tx + k * 2.4, 2, tx + k * 9, 98, 0.6)]
    # Crown Sydney at Barangaroo: a tall curved tower
    mark += [
        profile(
            762,
            112,
            0,
            lambda t: (
                4.6
                + 1.4 * math.sin(math.pi * (t * 0.9 + 0.1))
                - (3 * (t - 0.9) if t > 0.9 else 0)
            ),
        )
    ]

    # The Opera House: shells in two rows on a podium, at the water's edge
    ox = 560
    mark += [R(ox - 48, ox + 58, 8), R(ox - 54, ox + 64, 4)]

    def shell(xt, top, depth, base=8):
        """One shell, its tip pointing left: a steep front edge, a long curved back."""
        h = top - base
        xf = xt + 0.16 * h
        pts = [(xf, base)]
        for i in range(1, 11):  # front edge, up to the tip
            v = i / 10
            pts.append((xf + (xt - xf) * v**1.4, base + h * v))
        for i in range(1, 17):  # back, curving down to the right
            u = i / 16
            pts.append((xt + depth * u, base + h * (1 - u**1.7)))
        return shape(pts)

    # The Concert Hall: three big shells, then the Joan Sutherland Theatre's smaller set
    for xt, top, depth in [(ox - 44, 42, 34), (ox - 24, 37, 30), (ox - 6, 30, 24)]:
        mark += [shell(xt, top, depth)]
    for xt, top, depth in [(ox + 18, 31, 26), (ox + 34, 26, 22), (ox + 48, 20, 14)]:
        mark += [shell(xt, top, depth)]

    # The harbour: open water through the noon gap
    near += [R(775, 880, 3)]

    # The Harbour Bridge: a steel arch with granite pylons at each end
    bx0, bx1 = 900, 1112
    for cx in (bx0 - 8, bx1 + 8):
        mark += [R(cx - 8, cx + 8, 34), R(cx - 6, cx + 6, 38, 34)]
    mark += [arch_band(bx0, bx1, 6, 64, 9)]
    mark += [R(bx0 - 40, bx1 + 40, 25, 22)]  # deck
    for i in range(1, 16):
        x = bx0 + (bx1 - bx0) * i / 16
        t = i / 16
        top = 6 + (64 - 9) * 4 * t * (1 - t)
        lo, hi = (25, top) if top > 25 else (top, 22)
        mark += [R(x - 0.6, x + 0.6, hi, lo)]
    near += filler(rnd, 880, 900, 6, 14)

    # Right: North Sydney and the north shore, low
    far += filler(rnd, 1150, 1260, 20, 34, wmin=8, wmax=14, roofs=False)
    near += filler(rnd, 1130, 1600, 5, 20, gap=0.1)
    for k in range(14):
        x = 1300 + k * 18 + rnd.uniform(-5, 5)
        mark += [tree(x, rnd.uniform(5, 8), 0, rnd)]
    return dict(far=far, near=near, mark=mark)



CITIES = {"london": london, "newyork": new_york, "sydney": sydney}
