"""Skylines for Africa and the polar stations.

Tall landmarks stand between x 645 and 1145, clear of the noon gap printed by
lib.gap(city). In Svalbard and Antarctica the sun at noon is low for months, so
almost everything there stays low.
"""

from lib import *


def done(far, near, mark):
    return dict(far=far, near=near, mark=mark)


def cairo():
    rnd = random.Random(401)
    far, near = town(
        "cairo",
        rnd,
        left=(8, 20),
        mid=(24, 50),
        right=(8, 20),
        far_mid=(30, 56),
        roofs=False,
    )
    mark = []
    # The pyramids of Giza, on the desert edge to the west
    far += [pyramid(250, 92, 46), pyramid(370, 86, 43), pyramid(462, 48, 26)]
    # The Cairo Tower: a lattice shaft opening like a lotus at the top
    mark += [
        taper(700, 8, 5, 80),
        P((695, 80), (691, 88), (709, 88), (705, 80)),
        R(694, 706, 92, 88),
        mast(700, 0.9, 92, 104),
    ]
    # The Muhammad Ali Mosque on the Citadel: a cascade of domes and two pencil minarets
    mark += [R(924, 1000, 24), R(924, 1000, 30, 24)] + [
        dome(962, 16, 30, 0.95, 28),
        R(960, 964, 50, 44),
    ]
    mark += [dome(x, 6, 30, 0.9, 12) for x in (938, 986)]
    mark += [
        taper(920, 4, 3, 84),
        spire(920, 3.4, 84, 92),
        taper(1004, 4, 3, 84),
        spire(1004, 3.4, 84, 92),
    ]
    for x in range(1170, 1600, 56):
        mark += palm(x, rnd.uniform(16, 22), rnd)
    return done(far, near, mark)


def lagos():
    rnd = random.Random(402)
    far, near = town(
        "lagos",
        rnd,
        left=(8, 20),
        mid=(26, 54),
        right=(8, 18),
        far_mid=(30, 58),
        roofs=False,
    )
    mark = []
    # The National Theatre: shaped like a general's cap
    mark += [R(660, 740, 10), P((664, 10), (678, 24), (722, 24), (736, 10))]
    # The towers of the Marina, on Lagos Island
    for x, h in ((900, 74), (916, 92), (934, 66), (950, 84), (968, 98), (986, 70)):
        mark += [R(x, x + 14, h)]
    # The Lekki-Ikoyi Link Bridge
    mark += cable_stayed(1080, 54, 56, 10)
    for x in list(range(30, 640, 40)) + list(range(1170, 1600, 42)):
        mark += palm(x, rnd.uniform(18, 26), rnd)
    return done(far, near, mark)


def nairobi():
    rnd = random.Random(403)
    far, near = town(
        "nairobi", rnd, left=(6, 16), mid=(22, 46), right=(6, 16), roofs=False
    )
    mark = []
    # The Ngong Hills, low on the horizon
    far += [
        ridge(
            rnd,
            0,
            640,
            [
                (0, 10),
                (140, 26),
                (200, 32),
                (250, 28),
                (310, 34),
                (370, 26),
                (460, 30),
                (640, 12),
            ],
            jag=1.0,
            step=4,
        )
    ]
    # The Kenyatta International Convention Centre: a ribbed cylinder, its saucer, and the cone beside it
    mark += [
        R(694, 706, 70),
        R(691, 709, 72, 70),
        P((689, 72), (687, 75), (713, 75), (711, 72)),
        P((720, 0), (735, 18), (750, 0)),
    ]
    # The Times Tower and the Britam Tower
    mark += [R(948, 962, 80), taper(1000, 18, 4, 100), spire(1000, 2, 100, 104)]
    # Acacias on the plains
    for x in list(range(20, 640, 52)) + list(range(1170, 1600, 56)):
        mark += acacia(x + rnd.uniform(-8, 8), rnd.uniform(14, 20), rnd.uniform(18, 26))
    return done(far, near, mark)


def johannesburg():
    rnd = random.Random(404)
    far, near = town(
        "johannesburg",
        rnd,
        left=(8, 20),
        mid=(26, 54),
        right=(6, 18),
        far_mid=(32, 60),
        roofs=False,
    )
    mark = []
    # Old mine dumps: flat-topped hills of pale sand to the south
    far += [
        P((1180, 0), (1200, 18), (1260, 20), (1280, 0)),
        P((1330, 0), (1350, 14), (1420, 16), (1440, 0)),
        P((1480, 0), (1500, 22), (1550, 22), (1570, 0)),
    ]
    # The Hillbrow Tower
    mark += tv_tower(700, 112, shaft=3.4, pod_at=0.74, pod_w=10, pod_h=12)
    # Ponte City: a round tower with its crown band
    mark += [R(744, 764, 80), R(743, 765, 86, 82)]
    # The Carlton Centre
    mark += [R(940, 958, 100)]
    # The Sentech Tower
    mark += tv_tower(1060, 104, shaft=3, pod_at=0.68, pod_w=9, pod_h=8)
    return done(far, near, mark)


def capetown():
    rnd = random.Random(405)
    far, near = town(
        "capetown", rnd, left=(6, 18), mid=(14, 30), right=(6, 16), pitched=False
    )
    mark = []
    # Devil's Peak, the long flat top of Table Mountain, and Lion's Head
    far += [
        ridge(
            rnd,
            520,
            1600,
            [
                (520, 4),
                (600, 40),
                (650, 58),
                (680, 66),
                (710, 72),
                (740, 74),
                (1030, 74),
                (1060, 70),
                (1100, 52),
                (1140, 36),
                (1180, 34),
                (1214, 42),
                (1240, 32),
                (1290, 12),
                (1340, 6),
                (1600, 4),
            ],
            jag=0.8,
            step=3,
            city="capetown",
        )
    ]
    far += [ridge(rnd, 0, 520, [(0, 6), (200, 12), (400, 8), (520, 4)])]
    # The city bowl's towers
    for x, h in ((900, 40), (914, 48), (930, 36), (946, 44), (964, 34)):
        mark += [R(x, x + 12, h)]
    # Cape Town Stadium, low by the sea
    mark += [dome(1300, 28, 0, 0.5, 32), R(1272, 1328, 4)]
    return done(far, near, mark)


def casablanca():
    rnd = random.Random(406)
    far, near = town(
        "casablanca", rnd, left=(8, 20), mid=(22, 46), right=(8, 18), roofs=False
    )
    mark = []
    # The Hassan II Mosque: its hall on the sea and the great square minaret
    mark += [R(640, 690, 18), R(650, 680, 24, 18)]
    mark += [R(694, 708, 100), R(692, 710, 104, 100), R(696, 706, 112, 104)] + [
        dome(701, 4, 112, 1.1, 12),
        spire(701, 1, 116, 122),
    ]
    # The Twin Center
    mark += [
        R(990, 1004, 78),
        R(992, 1002, 82, 78),
        R(1010, 1024, 78),
        R(1012, 1022, 82, 78),
    ]
    for x in list(range(30, 620, 46)) + list(range(1170, 1600, 48)):
        mark += palm(x, rnd.uniform(18, 24), rnd)
    return done(far, near, mark)


def longyearbyen():
    rnd = random.Random(407)
    far, near = town(
        "longyearbyen", rnd, left=(5, 12), mid=(6, 14), right=(5, 12), pitched=True
    )
    mark = []
    # Flat-topped Arctic mountains on both sides of the valley
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 34),
                (120, 46),
                (300, 48),
                (440, 44),
                (600, 50),
                (680, 48),
                (760, 40),
                (900, 40),
                (1000, 52),
                (1140, 48),
                (1300, 44),
                (1460, 42),
                (1600, 34),
            ],
            jag=1.4,
            step=4,
            city="longyearbyen",
        )
    ]
    # Svalbard Church
    mark += church(680, 22, 9, 6, 16, 8, side=1)
    # The old coal cableway: trestle pylons marching up the valley
    for x, h in ((560, 26), (980, 22), (1060, 30)):
        mark += [
            seg(x - 4, 0, x, h, 1.0),
            seg(x + 4, 0, x, h, 1.0),
            R(x - 3, x + 3, h + 1, h - 1),
        ]
    mark += [seg(980, 22, 1060, 30, 0.4)]
    return done(far, near, mark)


def mcmurdo():
    rnd = random.Random(408)
    far, near = town(
        "mcmurdo", rnd, left=(4, 10), mid=(5, 12), right=(4, 10), roofs=False
    )
    mark = []
    # Mount Erebus: the volcano across the ice, smoking gently
    far += [
        ridge(
            rnd,
            600,
            1600,
            [
                (600, 4),
                (800, 12),
                (980, 26),
                (1020, 60),
                (1046, 74),
                (1072, 70),
                (1110, 56), (1150, 42),
                (1220, 32),
                (1340, 24),
                (1600, 8),
            ],
            jag=0.6,
            step=3,
            city="mcmurdo",
        )
    ]
    # Observation Hill and its cross
    mark += [
        ridge(rnd, 620, 760, [(620, 4), (680, 34), (700, 40), (720, 34), (760, 4)]),
        R(699.4, 700.6, 50, 40),
        R(696, 704, 47, 45.8),
    ]
    # The Chapel of the Snows
    mark += church(560, 22, 8, 5, 14, 6, side=1)
    # Fuel tanks on the hillside
    for x in (1200, 1224, 1248):
        mark += [R(x, x + 18, 10), dome(x + 9, 9, 10, 0.25, 12)]
    return done(far, near, mark)


CITIES = {
    "cairo": cairo,
    "lagos": lagos,
    "nairobi": nairobi,
    "johannesburg": johannesburg,
    "capetown": capetown,
    "casablanca": casablanca,
    "longyearbyen": longyearbyen,
    "mcmurdo": mcmurdo,
}
