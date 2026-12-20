"""Skylines for the Americas and Greenland.

Each city: ordinary buildings from lib.town(), which keeps the stretch under the
low noon sun low, then the city's landmarks. Tall landmarks stand between x 645
and 1145, either side of the noon gap printed by lib.gap(city).
"""

from lib import *


def done(far, near, mark):
    return dict(far=far, near=near, mark=mark)


def honolulu():
    rnd = random.Random(201)
    far, near = town("honolulu", rnd, left=(6, 16), mid=(20, 48), right=(6, 14))
    mark = []
    # Diamond Head: the crater's long rim rising to its seaward point
    far += [
        P(
            (1150, 0),
            (1170, 12),
            (1230, 26),
            (1300, 34),
            (1360, 40),
            (1400, 44),
            (1425, 36),
            (1460, 18),
            (1500, 4),
            (1500, 0),
        )
    ]
    # Waikiki's hotel towers
    for x in range(900, 1130, 18):
        near += [R(x, x + 13, rnd.uniform(40, 62))]
    # The Aloha Tower: a clock tower with a pyramid roof
    mark += [
        R(694, 706, 50),
        R(692, 708, 54, 50),
        pyramid(700, 14, 10, 54),
        mast(700, 0.6, 64, 70),
    ]
    # Palms along the shore
    for x in list(range(40, 600, 46)) + list(range(1180, 1600, 52)):
        mark += palm(x, rnd.uniform(18, 26), rnd)
    return done(far, near, mark)


def anchorage():
    rnd = random.Random(202)
    far, near = town(
        "anchorage", rnd, left=(5, 14), mid=(8, 22), right=(5, 12), pitched=True
    )
    mark = []
    # The Chugach Mountains behind the city
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 26),
                (160, 44),
                (300, 36),
                (460, 42),
                (640, 56),
                (760, 70),
                (900, 64),
                (1040, 72),
                (1150, 42),
                (1260, 40),
                (1400, 30),
                (1600, 22),
            ],
            jag=2.4,
            step=4,
            city="anchorage",
        )
    ]
    # Downtown's few towers
    mark += [
        R(690, 708, 50),
        R(712, 724, 42),
        P((1000, 0), (1000, 46), (1016, 52), (1016, 0)),
        R(1022, 1036, 40),
    ]
    # Spruce along the shore
    for x in range(40, 640, 14):
        mark += spruce(x, rnd.uniform(12, 20), rnd.uniform(6, 9))
    for x in range(1160, 1600, 16):
        mark += spruce(x, rnd.uniform(10, 18), rnd.uniform(6, 9))
    return done(far, near, mark)


def vancouver():
    rnd = random.Random(203)
    far, near = town(
        "vancouver", rnd, left=(6, 18), mid=(30, 60), right=(6, 18), far_mid=(40, 70)
    )
    mark = []
    # The North Shore mountains, with the Lions' twin peaks
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 20),
                (200, 34),
                (420, 38),
                (640, 56),
                (800, 70),
                (980, 74),
                (1100, 60),
                (1250, 40),
                (1400, 34),
                (1600, 24),
            ],
            jag=1.6,
            step=4,
            city="vancouver",
        )
    ]
    far += [P((1040, 60), (1052, 84), (1062, 66), (1072, 86), (1086, 60))]
    # The Lions Gate Bridge, left
    mark += suspension(200, 600, (300, 500), 46, 18)
    # Harbour Centre: a tower with a disc on top
    mark += [
        R(690, 704, 66),
        P((684, 66), (682, 70), (684, 74), (710, 74), (712, 70), (710, 66)),
        mast(697, 0.8, 74, 82),
    ]
    # Canada Place's sails, low on the water
    for i in range(5):
        x = 730 + i * 9
        mark += [P((x, 6), (x + 3, 18), (x + 6, 6))]
    # Vancouver House: a tower that widens as it rises
    mark += [P((940, 0), (944, 0), (944, 20), (956, 92), (938, 92), (938, 20))]
    # The Living Shangri-La
    mark += [R(980, 992, 102), R(992, 998, 96)]
    return done(far, near, mark)


def seattle():
    rnd = random.Random(204)
    far, near = town(
        "seattle", rnd, left=(6, 18), mid=(24, 50), right=(6, 18), far_mid=(30, 60)
    )
    mark = []
    # Mount Rainier, far off on the right
    far += [
        P(
            (1160, 0),
            (1260, 24),
            (1330, 40),
            (1350, 44),
            (1372, 42),
            (1440, 26),
            (1560, 0),
        )
    ]
    # The Space Needle
    sx = 700
    mark += [
        seg(sx - 6, 0, sx - 1.2, 70, 1.6),
        seg(sx + 6, 0, sx + 1.2, 70, 1.6),
        seg(sx - 1, 0, sx, 70, 1.4),
    ]
    mark += [
        P(
            (sx - 4, 70),
            (sx - 14, 78),
            (sx - 12, 82),
            (sx + 12, 82),
            (sx + 14, 78),
            (sx + 4, 70),
        ),
        P((sx - 8, 82), (sx, 88), (sx + 8, 82)),
    ]
    mark += [mast(sx, 0.8, 88, 100)]
    # Smith Tower and the Columbia Center
    mark += [R(930, 940, 40), pyramid(935, 10, 12, 40)]
    mark += [P((1000, 0), (1000, 100), (1006, 104), (1014, 104), (1020, 98), (1020, 0))]
    mark += [R(1040, 1056, 88), R(1060, 1074, 80)]
    return done(far, near, mark)


def sanfrancisco():
    rnd = random.Random(205)
    far, near = town(
        "sanfrancisco",
        rnd,
        left=(8, 20),
        mid=(20, 44),
        right=(6, 18),
        far_mid=(26, 54),
        pitched=False,
    )
    mark = []
    # The Golden Gate Bridge, left, with the Marin Headlands behind
    far += [ridge(rnd, 0, 620, [(0, 18), (120, 32), (260, 26), (420, 14), (620, 8)])]
    gx0, gx1 = 240, 560
    mark += [R(140, 640, 16, 13.5)]
    for tx in (gx0, gx1):
        mark += [
            R(tx - 2.6, tx + 2.6, 50),
            R(tx - 3.2, tx + 3.2, 50, 47),
            R(tx - 3.2, tx + 3.2, 38, 36),
            R(tx - 3.2, tx + 3.2, 27, 25),
        ]
    for a, b2, h0, h1 in ((140, gx0, 16, 50), (gx1, 640, 50, 16)):
        mark += [seg(a, h0, b2, h1, 0.7)]
    pts = [
        (gx0 + (gx1 - gx0) * i / 30, 17 + 33 * (2 * i / 30 - 1) ** 2) for i in range(31)
    ]
    mark += [shape(pts + [(x, y - 0.7) for x, y in pts[::-1]])]
    # Coit Tower on Telegraph Hill
    mark += [
        ridge(rnd, 660, 760, [(660, 4), (700, 20), (720, 22), (760, 4)]),
        R(706, 714, 46, 20),
        R(705, 715, 48, 46),
    ]
    # The Transamerica Pyramid and the Salesforce Tower
    mark += [
        P(
            (948, 0),
            (948, 30),
            (950, 30),
            (954, 100),
            (956, 100),
            (960, 30),
            (962, 30),
            (962, 0),
        ),
        mast(955, 0.6, 100, 110),
    ]
    mark += [
        profile(
            1010,
            118,
            0,
            lambda t: (
                9
                * (1 - 0.15 * t)
                * (math.sqrt(max(0.0, 1 - ((t - 0.88) / 0.12) ** 2)) if t > 0.88 else 1)
                + 0.2
            ),
        )
    ]
    # The Bay Bridge, right
    mark += suspension(1160, 1600, (1260, 1380, 1500), 42, 14, tw=2.6)
    return done(far, near, mark)


def losangeles():
    rnd = random.Random(206)
    far, near = town(
        "losangeles", rnd, left=(6, 16), mid=(14, 30), right=(6, 16), far_mid=None
    )
    mark = []
    # The San Gabriel Mountains beyond
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 18),
                (300, 30),
                (560, 40),
                (760, 44),
                (980, 52),
                (1150, 40),
                (1350, 34),
                (1600, 22),
            ],
            jag=1.4,
            step=4,
            city="losangeles",
        )
    ]
    # The Griffith Observatory on its hill
    mark += (
        [
            ridge(rnd, 645, 735, [(645, 4), (680, 26), (700, 28), (735, 4)]),
            R(676, 704, 34, 26),
        ]
        + drum_dome(690, 8, 34, drum=2)
        + drum_dome(678, 3.5, 34, drum=1)
        + drum_dome(702, 3.5, 34, drum=1)
    )
    # Downtown: the Wilshire Grand's sail, the US Bank Tower's crown
    mark += [
        P((860, 0), (860, 96), (874, 102), (874, 116), (876, 102), (888, 98), (888, 0))
    ]
    mark += [
        profile(
            920, 104, 0, lambda t: 8 - (2.5 * (t - 0.85) / 0.15 if t > 0.85 else 0)
        ),
        R(918, 922, 108, 104),
    ]
    mark += [
        R(946, 962, 82),
        R(966, 980, 74),
        R(990, 1004, 70),
        P((1010, 0), (1010, 64), (1022, 70), (1022, 0)),
    ]
    # Palms all along
    for x in list(range(30, 640, 38)) + list(range(1160, 1600, 42)):
        mark += palm(x, rnd.uniform(26, 38), rnd, lean=rnd.uniform(-2, 2))
    return done(far, near, mark)


def denver():
    rnd = random.Random(207)
    far, near = town("denver", rnd, left=(6, 16), mid=(20, 40), right=(6, 16))
    mark = []
    # The Front Range of the Rockies, all along
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 26),
                (140, 40),
                (260, 34),
                (380, 48),
                (560, 42),
                (720, 56),
                (900, 52),
                (1060, 62),
                (1150, 42),
                (1300, 38),
                (1420, 37),
                (1600, 28),
            ],
            jag=2.4,
            step=4,
            city="denver",
        )
    ]
    # The State Capitol's gold dome
    mark += [R(675, 725, 26), R(686, 714, 34, 26)] + drum_dome(
        700, 9, 34, drum=8, lantern=6, squash=1.2
    )
    # Downtown: Republic Plaza and the Wells Fargo Center's arched top
    mark += [R(900, 918, 92), R(926, 940, 78)]
    mark += [R(950, 970, 70)] + [dome(960, 10, 70, 0.9, 18)]
    mark += [R(990, 1004, 74), R(1010, 1022, 64)]
    return done(far, near, mark)


def phoenix():
    rnd = random.Random(208)
    far, near = town(
        "phoenix", rnd, left=(5, 12), mid=(14, 30), right=(5, 12), roofs=False
    )
    mark = []
    # Camelback Mountain and the desert ranges
    far += [
        P(
            (60, 0),
            (120, 20),
            (170, 34),
            (200, 30),
            (240, 26),
            (290, 40),
            (330, 36),
            (400, 18),
            (460, 0),
        )
    ]
    far += [
        ridge(
            rnd,
            1150,
            1600,
            [(1150, 8), (1260, 30), (1340, 24), (1440, 38), (1520, 26), (1600, 14)],
            jag=1.6,
            step=4,
        )
    ]
    # Downtown towers
    mark += [
        R(900, 916, 76),
        R(922, 934, 64),
        P((940, 0), (940, 56), (950, 60), (950, 0)),
        R(960, 972, 52),
    ]
    mark += [R(690, 704, 44), R(708, 718, 36)]
    # Saguaro cacti across the desert edges
    for x in list(range(20, 640, 40)) + list(range(1170, 1600, 44)):
        mark += saguaro(x + rnd.uniform(-8, 8), rnd.uniform(14, 24))
    return done(far, near, mark)


def mexicocity():
    rnd = random.Random(209)
    far, near = town("mexicocity", rnd, left=(8, 20), mid=(20, 44), right=(8, 18))
    mark = []
    # Popocatepetl and Iztaccihuatl, the volcanoes to the south-east
    far += [
        P(
            (1150, 0),
            (1200, 18),
            (1250, 30),
            (1290, 40),
            (1340, 36),
            (1380, 34),
            (1420, 24),
            (1450, 26),
            (1480, 34),
            (1506, 44),
            (1514, 44),
            (1540, 34),
            (1600, 18),
            (1600, 0),
        )
    ]
    # The Metropolitan Cathedral's twin bell towers
    mark += [
        R(560, 620, 30),
        R(562, 574, 44),
        R(606, 618, 44),
        dome(568, 5, 44, 1.2, 10),
        dome(612, 5, 44, 1.2, 10),
    ]
    # The Torre Latinoamericana and the Angel of Independence
    mark += [R(688, 704, 78), R(690, 702, 84, 78), mast(696, 0.8, 84, 96)]
    mark += [
        R(748, 756, 8),
        taper(752, 3.6, 2.8, 56, 8),
        P((748, 56), (752, 64), (756, 56)),
    ]
    # Torre Reforma and Torre BBVA
    mark += [P((900, 0), (900, 108), (914, 104), (914, 0))]
    mark += [R(940, 960, 98), R(946, 954, 102, 98)]
    mark += [R(980, 996, 82), R(1006, 1020, 70)]
    return done(far, near, mark)


def chicago():
    rnd = random.Random(210)
    far, near = town(
        "chicago", rnd, left=(8, 22), mid=(30, 60), right=(6, 18), far_mid=(40, 70)
    )
    mark = []
    # The John Hancock Center: tapered, with two masts
    mark += [taper(700, 24, 16, 108), mast(696, 1, 108, 128), mast(704, 1, 108, 124)]
    # Marina City's corncobs
    for cx in (930, 942):
        mark += [R(cx - 5, cx + 5, 54), dome(cx, 5, 54, 0.4, 8)]
    # The Willis Tower: bundled tubes stepping back, two antennas
    wx = 1000
    mark += [
        R(wx - 15, wx + 15, 70),
        R(wx - 15, wx + 5, 98),
        R(wx - 5, wx + 15, 108),
        R(wx - 5, wx + 5, 124),
        mast(wx - 3, 1, 124, 136),
        mast(wx + 3, 1, 124, 134),
    ]
    # The Aon Center
    mark += [R(1050, 1068, 112)]
    # Navy Pier's wheel, out on the lake to the right
    mark += ferris(1240, 17, 20, n=14)
    return done(far, near, mark)


def houston():
    rnd = random.Random(211)
    far, near = town(
        "houston", rnd, left=(6, 16), mid=(24, 50), right=(6, 16), far_mid=(30, 60)
    )
    mark = []
    # The Williams Tower, alone in the Galleria to the west
    mark += [R(690, 706, 96), pyramid(698, 16, 10, 96), mast(698, 0.8, 106, 112)]
    # Downtown: the JPMorgan Chase Tower, Wells Fargo Plaza, and the Bank of America Center's gables
    mark += [P((880, 0), (880, 102), (890, 108), (900, 102), (900, 0))]
    mark += [profile(930, 100, 0, lambda t: 9 - 2 * t)]
    for i, h in enumerate((70, 78, 86)):
        x = 960 + i * 8
        mark += [R(x, x + 8, h), P((x, h), (x + 4, h + 8), (x + 8, h))]
    # The San Jacinto Monument: a tall column with a star
    mark += [
        taper(1060, 9, 5, 86),
        pyramid(1060, 6, 6, 86),
        P((1056, 93), (1060, 97), (1064, 93), (1060, 95)),
    ]
    return done(far, near, mark)


def toronto():
    rnd = random.Random(212)
    far, near = town(
        "toronto", rnd, left=(8, 22), mid=(28, 56), right=(6, 18), far_mid=(36, 66)
    )
    mark = []
    # The CN Tower
    tx = 700
    mark += [
        taper(tx, 12, 4, 92),
        P(
            (tx - 9, 92),
            (tx - 10, 96),
            (tx - 8, 101),
            (tx + 8, 101),
            (tx + 10, 96),
            (tx + 9, 92),
        ),
        R(tx - 3, tx + 3, 108, 101),
        R(tx - 4, tx + 4, 112, 108),
        taper(tx, 2.4, 0.6, 136, 112),
    ]
    # The Rogers Centre's dome beside it
    mark += [dome(752, 20, 0, 0.6, 24)]
    # The financial district
    mark += [
        R(910, 928, 104),
        R(934, 950, 92),
        R(956, 970, 84),
        R(978, 994, 98),
        R(1000, 1012, 76),
    ]
    return done(far, near, mark)


def miami():
    rnd = random.Random(213)
    far, near = town("miami", rnd, left=(8, 20), mid=(30, 60), right=(6, 16))
    mark = []
    # The Freedom Tower: Mediterranean, with a cupola
    mark += [
        R(690, 710, 46),
        R(694, 706, 56, 46),
        dome(700, 6, 56, 1.1, 12),
        mast(700, 0.6, 62, 68),
    ]
    # Brickell's towers
    for x, h in (
        (900, 90),
        (918, 98),
        (934, 84),
        (950, 104),
        (968, 92),
        (986, 80),
        (1002, 96),
        (1020, 76),
    ):
        mark += [R(x, x + 13, h)]
    # Art Deco hotels on the left, with their stepped parapets
    for x in range(40, 600, 34):
        h = rnd.uniform(16, 24)
        near += [R(x, x + 26, h), R(x + 10, x + 16, h + 6, h)]
    # Palms
    for x in list(range(20, 640, 34)) + list(range(1160, 1600, 40)):
        mark += palm(x, rnd.uniform(22, 32), rnd)
    return done(far, near, mark)


def bogota():
    rnd = random.Random(214)
    far, near = town("bogota", rnd, left=(8, 20), mid=(20, 44), right=(8, 18))
    mark = []
    # The Eastern Hills, with Monserrate and its church on top
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 28),
                (300, 40),
                (560, 44),
                (760, 66),
                (860, 84),
                (960, 70),
                (1150, 44),
                (1350, 40),
                (1600, 30),
            ],
            jag=1.4,
            step=4,
        )
    ]
    mark += [R(852, 868, 92, 84), R(856, 864, 100, 92), spire(860, 6, 100, 104)]
    # The Torres del Parque's curved brick towers
    for cx in (690, 706, 722):
        mark += [profile(cx, rnd.uniform(40, 50), 0, lambda t: 6.5 - 1.5 * t)]
    # The Colpatria Tower and BD Bacata
    mark += [R(940, 958, 92)]
    mark += [R(980, 994, 100), R(996, 1006, 86), mast(987, 0.8, 100, 108)]
    return done(far, near, mark)


def lima():
    rnd = random.Random(215)
    far, near = town(
        "lima", rnd, left=(6, 16), mid=(20, 46), right=(6, 16), roofs=False
    )
    mark = []
    # The foothills of the Andes behind
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 16),
                (300, 26),
                (640, 36),
                (900, 40),
                (1150, 30),
                (1400, 24),
                (1600, 18),
            ],
            jag=1.2,
            step=4,
        )
    ]
    # A huaca: the stepped adobe pyramid
    mark += [R(380, 470, 8), R(390, 460, 15, 8), R(400, 450, 22, 15)]
    # The Cathedral of Lima's twin towers
    mark += [
        R(670, 730, 26),
        R(672, 684, 44),
        R(716, 728, 44),
        *drum_dome(678, 5, 44, drum=3, lantern=3),
        *drum_dome(722, 5, 44, drum=3, lantern=3),
    ]
    # Miraflores, high on its cliffs above the Pacific
    # (towers only: a cliff edge reads as a black bar at this size)
    for x in range(905, 1100, 20):
        near += [R(x, x + 14, rnd.uniform(40, 64))]
    return done(far, near, mark)


def santiago():
    rnd = random.Random(216)
    far, near = town("santiago", rnd, left=(8, 18), mid=(18, 40), right=(6, 16))
    mark = []
    # The Andes: high snowy peaks behind the whole city
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 34),
                (160, 48),
                (320, 42),
                (480, 50),
                (640, 70), (700, 84), (760, 96), (820, 80), (880, 92), (950, 76), (1020, 98), (1090, 82),
                (1150, 44),
                (1280, 42),
                (1420, 44),
                (1600, 34),
            ],
            jag=2.6,
            step=4,
            city="santiago",
        )
    ]
    # The Gran Torre Costanera
    mark += [
        profile(700, 128, 0, lambda t: 9.5 * (1 - 0.35 * t)),
        R(694, 706, 132, 126),
    ]
    # The Torre Entel
    mark += [R(756, 764, 64), R(752, 768, 74, 64), mast(760, 1, 74, 86)]
    # San Cristobal Hill and its statue of the Virgin
    mark += [
        ridge(
            rnd, 940, 1120, [(940, 4), (1000, 36), (1040, 42), (1080, 34), (1120, 6)]
        ),
        R(1038, 1042, 48, 42),
        R(1039, 1041, 56, 48),
        circle(1040, 57, 1.4, 8),
    ]
    return done(far, near, mark)


def buenosaires():
    rnd = random.Random(217)
    far, near = town(
        "buenosaires", rnd, left=(8, 22), mid=(24, 50), right=(6, 18), far_mid=(30, 56)
    )
    mark = []
    # The Casa Rosada, low on the left
    mark += [R(480, 560, 22), R(512, 528, 30, 22)]
    # The Obelisco
    mark += [taper(700, 8, 5, 82), pyramid(700, 5, 6, 82)]
    # The Palacio Barolo: a tower with a lighthouse dome
    mark += [R(740, 760, 50), R(744, 756, 60, 50)] + drum_dome(
        750, 5, 60, drum=4, lantern=6
    )
    # The Puente de la Mujer: a leaning mast over the dock
    mark += [R(900, 980, 8, 6), seg(930, 8, 960, 46, 1.8)]
    for i in range(1, 8):
        mark += [seg(930 + i * 3.6, 8 + i * 4.6, 930 + i * 7, 8, 0.35)]
    # The Kavanagh building, stepped Art Deco, and the towers of Catalinas
    mark += [R(1000, 1024, 46), R(1004, 1020, 56, 46), R(1008, 1016, 64, 56)]
    mark += [R(1040, 1056, 82), R(1062, 1076, 74), R(1084, 1098, 90)]
    return done(far, near, mark)


def saopaulo():
    rnd = random.Random(218)
    far, near = town(
        "saopaulo",
        rnd,
        left=(16, 34),
        mid=(30, 56),
        right=(14, 30),
        far_mid=(36, 64),
        roofs=False,
    )
    mark = []
    # A sea of towers: more of them, near and far
    far += filler(rnd, 0, 640, 26, 50, wmin=8, wmax=14, roofs=False)
    far += filler(rnd, 1150, 1600, 24, 42, wmin=8, wmax=14, roofs=False)
    # The Edificio Italia and the Banespa tower
    mark += [R(690, 706, 92), mast(698, 1, 92, 100)]
    mark += [
        R(730, 754, 60),
        R(734, 750, 80, 60),
        R(738, 746, 92, 80),
        mast(742, 0.8, 92, 108),
    ]
    # The Copan building: a long wavy slab
    near += [
        P(
            *[(890 + i * 2, 52 + 2 * math.sin(i / 2)) for i in range(41)],
            (970, 0),
            (890, 0),
        )
    ]
    # The Octavio Frias de Oliveira Bridge: an X-shaped mast
    bx = 1060
    mark += [
        R(1000, 1120, 12, 10),
        seg(bx - 10, 0, bx + 4, 92, 2.2),
        seg(bx + 10, 0, bx - 4, 92, 2.2),
    ]
    for i in range(1, 8):
        mark += [
            seg(bx, 40 + i * 6, bx - 10 - i * 7, 12, 0.35),
            seg(bx, 40 + i * 6, bx + 10 + i * 7, 12, 0.35),
        ]
    return done(far, near, mark)


def rio():
    rnd = random.Random(219)
    far, near = town("rio", rnd, left=(8, 20), mid=(14, 30), right=(6, 18))
    mark = []
    # Corcovado: the peak, and Christ the Redeemer with open arms
    far += [
        ridge(
            rnd,
            560,
            860,
            [
                (560, 10),
                (640, 40),
                (700, 84),
                (720, 96),
                (740, 86),
                (800, 40),
                (860, 10),
            ],
            jag=0.8,
        )
    ]
    cx = 718
    mark += [
        R(cx - 3, cx + 3, 106, 96),
        R(cx - 2.2, cx + 2.2, 118, 106),
        R(cx - 12, cx + 12, 116.5, 114.5),
        circle(cx, 120, 1.8, 10),
    ]
    # Sugarloaf Mountain: a rounded dome of rock
    mark += [
        profile(
            1000, 74, 0, lambda t: 34 * math.sqrt(max(0.0, 1 - t**1.6)) * (1 - 0.3 * t)
        )
    ]
    mark += [profile(940, 34, 0, lambda t: 20 * math.sqrt(max(0.0, 1 - t**1.6)))]
    mark += [seg(940, 34, 1000, 74, 0.4)]
    # The Dois Irmaos, far right
    far += [
        P(
            (1160, 0),
            (1220, 30),
            (1240, 40),
            (1260, 30),
            (1290, 34),
            (1310, 42),
            (1340, 26),
            (1400, 0),
        )
    ]
    # Palms along Copacabana
    for x in range(30, 560, 40):
        mark += palm(x, rnd.uniform(20, 28), rnd)
    return done(far, near, mark)


def ushuaia():
    rnd = random.Random(220)
    far, near = town(
        "ushuaia", rnd, left=(5, 12), mid=(6, 16), right=(5, 12), pitched=True
    )
    mark = []
    # The Martial Mountains, jagged and snowy, behind the town
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 30),
                (180, 44),
                (320, 38),
                (470, 50),
                (640, 68),
                (760, 82),
                (860, 70),
                (1000, 86),
                (1100, 74),
                (1150, 44),
                (1300, 40),
                (1450, 44),
                (1600, 30),
            ],
            jag=3.0,
            step=3,
            city="ushuaia",
        )
    ]
    # A ship at the pier, and the lighthouse on its rock
    mark += [
        P((700, 0), (700, 6), (760, 6), (764, 10), (700, 10)),
        R(720, 744, 16, 10),
        R(728, 734, 22, 16),
    ]
    mark += [
        R(1240, 1260, 4),
        taper(1250, 6, 4.4, 26, 4),
        R(1247, 1253, 30, 26),
        pyramid(1250, 7, 4, 30),
    ]
    return done(far, near, mark)


def nuuk():
    rnd = random.Random(221)
    far, near = town(
        "nuuk", rnd, left=(6, 14), mid=(8, 18), right=(5, 12), pitched=True
    )
    mark = []
    # Sermitsiaq: the great mountain across the fjord
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 14),
                (200, 22),
                (500, 28),
                (640, 34),
                (800, 30),
                (1000, 44),
                (1060, 74),
                (1090, 86),
                (1120, 60),
                (1150, 38),
                (1300, 26),
                (1600, 16),
            ],
            jag=1.8,
            step=4,
            city="nuuk",
        )
    ]
    # The Church of Our Saviour: red wood with a small spire
    mark += church(700, 30, 14, 6, 24, 16, side=1)
    # Apartment blocks on the rocks
    for x in (940, 968, 1000):
        near += [R(x, x + 22, rnd.uniform(18, 26))]
    return done(far, near, mark)


CITIES = {
    "honolulu": honolulu,
    "anchorage": anchorage,
    "vancouver": vancouver,
    "seattle": seattle,
    "sanfrancisco": sanfrancisco,
    "losangeles": losangeles,
    "denver": denver,
    "phoenix": phoenix,
    "mexicocity": mexicocity,
    "chicago": chicago,
    "houston": houston,
    "toronto": toronto,
    "miami": miami,
    "bogota": bogota,
    "lima": lima,
    "santiago": santiago,
    "buenosaires": buenosaires,
    "saopaulo": saopaulo,
    "rio": rio,
    "ushuaia": ushuaia,
    "nuuk": nuuk,
}
