"""Skylines for Europe (and Moscow and Istanbul).

Each city: ordinary buildings from lib.town(), which keeps the stretch under the
low noon sun low, then the city's landmarks. Tall landmarks stand between x 645
and 1145, either side of the noon gap printed by lib.gap(city).
"""

from lib import *


def done(far, near, mark):
    return dict(far=far, near=near, mark=mark)


def edinburgh():
    # Gap about 774 to 909.
    rnd = random.Random(101)
    far, near = town(
        "edinburgh", rnd, left=(8, 24), mid=(18, 34), right=(6, 20), pitched=True
    )
    mark = []
    # The Forth Bridge, far off on the left: three cantilever diamonds
    for cx in (220, 330, 440):
        far += [
            P(
                (cx - 48, 10),
                (cx - 6, 34),
                (cx + 6, 34),
                (cx + 48, 10),
                (cx + 40, 10),
                (cx, 28),
                (cx - 40, 10),
            )
        ]
        far += [R(cx - 5, cx + 5, 36, 10)]
    far += [R(150, 510, 11, 9)]
    # Castle Rock and the castle on it
    far += [
        ridge(
            rnd,
            650,
            790,
            [(650, 4), (670, 34), (720, 42), (760, 36), (790, 6)],
            jag=1.2, city="edinburgh")
    ]
    mark += [R(675, 745, 54, 38), R(690, 712, 62, 54), R(725, 742, 60, 54)]
    for k in range(676, 744, 5):
        mark += [R(k, k + 2.5, 57, 54)]
    mark += [R(700, 706, 70, 62), spire(703, 7, 70, 76)]
    # The Scott Monument: a Gothic spire
    sx = 940
    mark += [
        taper(sx, 12, 8, 30),
        taper(sx, 8, 5, 52, 30),
        taper(sx, 5, 2.4, 70, 52),
        spire(sx, 2.4, 70, 80),
    ]
    for d in (-5, 5):
        mark += [spire(sx + d, 1.8, 30, 40), spire(sx + d * 0.7, 1.4, 52, 59)]
    # The Balmoral Hotel's clock tower
    mark += [
        R(965, 1010, 34),
        R(980, 994, 58),
        dome(987, 7, 58, 0.8, 12),
        spire(987, 1.6, 63.5, 70),
    ]
    # St Giles' crown spire on the Royal Mile
    mark += [
        R(1030, 1046, 40),
        R(1034, 1042, 50, 40),
        dome(1038, 5, 50, 1.2, 10),
        spire(1038, 1.4, 56, 64),
    ]
    # Arthur's Seat beyond, low on the right
    far += [
        ridge(
            rnd,
            1060,
            1600,
            [(1060, 10), (1180, 26), (1250, 40), (1290, 33), (1400, 18), (1600, 8)],
            jag=0.8, city="edinburgh")
    ]
    return done(far, near, mark)


def manchester():
    rnd = random.Random(102)
    far, near = town(
        "manchester", rnd, left=(10, 26), mid=(22, 46), right=(8, 22), far_mid=(30, 60)
    )
    mark = []
    # Mill chimneys and terraces on the left
    near += houses(rnd, 0, 640, 8, 16)
    for cx in (140, 330, 520):
        mark += [taper(cx, 6, 3.6, 50), R(cx - 2.4, cx + 2.4, 51, 48)]
    near += [R(300, 420, 26), R(470, 600, 24)]  # the mills themselves, which light up at night
    # Town Hall: Gothic clock tower
    tx = 700
    mark += [
        R(tx - 40, tx + 40, 34),
        R(tx - 7, tx + 7, 78),
        R(tx - 8, tx + 8, 86, 78),
        spire(tx, 15, 86, 108),
        mast(tx, 0.8, 108, 114),
    ]
    # Deansgate Square: four slim towers, the tallest with a cut top
    for x, h in ((935, 96), (952, 108), (970, 92), (987, 80)):
        mark += [P((x - 6, 0), (x - 6, h), (x + 6, h - 6), (x + 6, 0))]
    # Beetham Tower: a slab with its glass blade overhanging
    mark += [
        R(1010, 1022, 92),
        P((1022, 52), (1025, 52), (1025, 102), (1019, 102), (1019, 92), (1022, 92)),
    ]
    mark += [R(1040, 1072, 46), R(1090, 1110, 62)]
    return done(far, near, mark)


def dublin():
    rnd = random.Random(103)
    far, near = town(
        "dublin", rnd, left=(8, 22), mid=(16, 34), right=(6, 18), pitched=True
    )
    mark = []
    # The Custom House on the Liffey: long front with a green dome
    cx = 700
    mark += [R(cx - 50, cx + 50, 24), R(cx - 14, cx + 14, 32, 24)] + drum_dome(
        cx, 9, 32, drum=8, lantern=6
    )
    mark += [R(cx - 1, cx + 1, 66, 60)]
    # The Spire of Dublin: a steel needle
    mark += [taper(940, 3.2, 0.4, 124)]
    # The Samuel Beckett Bridge: a harp on its side
    bx = 1040
    mark += [R(980, 1100, 7, 5), seg(bx, 5, bx - 10, 46, 2.4)]
    for i in range(1, 9):
        mark += [
            seg(bx - 10 + i * 1.1, 46 - i * 4.4, 980 + i * 6, 7, 0.4),
            seg(bx - 10 + i * 1.1, 46 - i * 4.4, bx + 6 + i * 6, 7, 0.4),
        ]
    # Poolbeg chimneys at the mouth of the bay
    for cx2 in (1300, 1322):
        mark += [taper(cx2, 4.4, 3, 44)]
    return done(far, near, mark)


def reykjavik():
    rnd = random.Random(104)
    far, near = town(
        "reykjavik", rnd, left=(6, 14), mid=(8, 20), right=(5, 12), pitched=True
    )
    mark = []
    # Mount Esja across the bay: a long, flat-topped ridge
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 10),
                (200, 26),
                (420, 34),
                (640, 40),
                (900, 44),
                (1150, 40),
                (1400, 30),
                (1600, 14),
            ],
            jag=1.2, city="reykjavik")
    ]
    # Hallgrimskirkja: stepped wings rising to the tower
    hx = 700
    for i, (w, h) in enumerate([(52, 22), (40, 34), (30, 46), (20, 58), (12, 74)]):
        mark += [
            P(
                (hx - w / 2, 0),
                (hx - w / 2, h - 4),
                (hx, h),
                (hx + w / 2, h - 4),
                (hx + w / 2, 0),
            )
        ]
    mark += [R(hx - 5, hx + 5, 82, 74), spire(hx, 10, 82, 98), mast(hx, 0.6, 98, 102)]
    # Harpa: the faceted glass hall by the harbour
    mark += [P((990, 0), (990, 22), (1010, 30), (1060, 30), (1080, 18), (1080, 0))]
    return done(far, near, mark)


def lisbon():
    rnd = random.Random(105)
    far, near = town(
        "lisbon", rnd, left=(8, 24), mid=(14, 32), right=(6, 18), pitched=True
    )
    mark = []
    # The hills the city climbs
    far += [
        ridge(
            rnd,
            0,
            1600,
            [(0, 12), (300, 24), (650, 34), (900, 22), (1150, 18), (1600, 8)],
            jag=0.8, city="lisbon")
    ]
    # The Castle of Sao Jorge on its hill
    mark += [ridge(rnd, 645, 785, [(645, 10), (668, 42), (762, 42), (785, 12)])]
    mark += [R(670, 760, 54, 42)]
    for k in range(670, 760, 6):
        mark += [R(k, k + 3, 57, 54)]
    mark += [R(690, 702, 62, 42), R(730, 742, 60, 42)]
    # The 25 de Abril Bridge, its towers like the Golden Gate's
    mark += suspension(930, 1150, (960, 1120), 74, 18, tw=3.4)
    # Cristo Rei across the river: a figure with open arms on a tall pedestal
    cx = 1210
    mark += [
        taper(cx, 10, 7, 30),
        R(cx - 2, cx + 2, 40, 30),
        R(cx - 7, cx + 7, 37, 36),
        circle(cx, 41.5, 1.6, 10),
    ]
    # Belem Tower on the left, by the water
    mark += [R(420, 440, 20), R(424, 436, 30, 20), dome(430, 3, 30, 1, 8)]
    return done(far, near, mark)


def madrid():
    rnd = random.Random(106)
    far, near = town("madrid", rnd, left=(10, 26), mid=(20, 40), right=(8, 22))
    mark = []
    # The Royal Palace and the Almudena Cathedral beside it
    mark += [R(645, 735, 30)]
    for k in range(648, 735, 7):
        mark += [R(k, k + 2, 33, 30)]
    mark += [R(748, 790, 34), R(760, 778, 44, 34)] + drum_dome(
        769, 9, 44, drum=6, lantern=6
    )
    mark += [R(748, 756, 48), R(782, 790, 48)]
    # The Metropolis building: a round corner with a dome and a winged figure
    mx = 1000
    mark += (
        [R(mx - 12, mx + 12, 36)]
        + drum_dome(mx, 9, 36, drum=4, squash=1.1)
        + [R(mx - 1, mx + 1, 54, 49), P((mx - 4, 53), (mx, 51), (mx + 4, 53), (mx, 52))]
    )
    # The Cuatro Torres
    mark += [R(1035, 1049, 108), R(1037, 1047, 112, 108)]  # Torre de Cristal
    mark += [
        R(1060, 1074, 104),
        R(1058, 1076, 110, 104),
        R(1062, 1072, 106, 104),
    ]  # Torre Cepsa's open frame
    mark += [profile(1090, 100, 0, lambda t: 7 - 1.2 * t)]  # Torre PwC
    mark += [P((1104, 0), (1104, 98), (1118, 104), (1118, 0))]  # Torre Emperador
    return done(far, near, mark)


def barcelona():
    rnd = random.Random(107)
    far, near = town("barcelona", rnd, left=(10, 26), mid=(18, 36), right=(8, 22))
    mark = []
    # Montjuic on the left and Tibidabo's temple on the hills
    far += [
        ridge(
            rnd, 0, 640, [(0, 10), (180, 30), (300, 38), (420, 24), (640, 12)], jag=0.6, city="barcelona")
    ]
    mark += [R(290, 310, 44, 36), spire(300, 6, 44, 52)]
    # The Sagrada Familia: clustered spires, the central ones tallest
    sx = 715
    for dx, h, w in (
        (-34, 66, 6),
        (-26, 76, 6),
        (-18, 82, 6),
        (-10, 90, 6),
        (10, 90, 6),
        (18, 82, 6),
        (26, 76, 6),
        (34, 66, 6),
        (0, 122, 10),
        (-4, 104, 6),
        (4, 104, 6),
    ):
        mark += [
            profile(sx + dx, h, 0, lambda t, w=w: w / 2 * (1 - t**3) + 0.4),
            circle(sx + dx, h, w * 0.3, 10),
        ]
    mark += [R(sx - 40, sx + 40, 40)]
    # Torre Glories: a rounded bullet
    mark += [
        profile(
            965,
            76,
            0,
            lambda t: (
                9 * math.sqrt(max(0.0, 1 - max(0.0, (t - 0.55) / 0.45) ** 2)) + 0.3
            ),
        )
    ]
    # The Columbus monument
    mark += [R(1050, 1058, 16), taper(1054, 3, 2, 52, 16), circle(1054, 54, 2, 8)]
    # The W Hotel's sail at the end of the beach
    mark += [P((1230, 0), (1240, 42), (1246, 40), (1252, 0))]
    return done(far, near, mark)


def paris():
    rnd = random.Random(108)
    far, near = town(
        "paris", rnd, left=(10, 24), mid=(18, 30), right=(8, 22), pitched=False
    )
    mark = []
    # La Defense far on the left, the Grande Arche among towers
    far += filler(rnd, 160, 420, 20, 46, wmin=8, wmax=14, roofs=False)
    mark += [
        shape(
            [(250, 0), (250, 30), (282, 30), (282, 0)],
            [(255, 0), (277, 0), (277, 25), (255, 25)][::-1],
            rule="evenodd",
        )
    ]
    # The Arc de Triomphe
    mark += [
        shape(
            [(470, 0), (470, 30), (500, 30), (500, 0)],
            [(479, 0), (491, 0), (491, 16), (485, 20), (479, 16)][::-1],
            rule="evenodd",
        )
    ]
    # The Eiffel Tower
    mark += lattice_tower(715, 56, 128)
    # Montparnasse Tower
    mark += [R(650, 668, 74)]
    # Notre-Dame: two square towers on the island
    mark += [R(960, 1000, 26), R(960, 970, 46), R(990, 1000, 46), spire(985, 3, 26, 58)]
    # Sacre-Coeur on Montmartre
    far += [ridge(rnd, 1030, 1150, [(1030, 8), (1080, 30), (1120, 32), (1150, 10)], city="paris")]
    mark += [R(1070, 1110, 42, 30)] + drum_dome(
        1090, 9, 42, drum=6, lantern=7, squash=1.2
    )
    mark += drum_dome(1076, 4, 42, drum=3, squash=1.3) + drum_dome(
        1104, 4, 42, drum=3, squash=1.3
    )
    return done(far, near, mark)


def amsterdam():
    rnd = random.Random(109)
    far, near = town(
        "amsterdam", rnd, left=(12, 22), mid=(14, 26), right=(10, 18), pitched=True
    )
    mark = []
    # Canal houses with stepped and bell gables
    for x in range(0, 640, 9):
        h = rnd.uniform(14, 24)
        near += [
            R(x, x + 8, h),
            P(
                (x, h),
                (x + 1.5, h + 2),
                (x + 1.5, h + 4),
                (x + 3, h + 4),
                (x + 3, h + 6),
                (x + 5, h + 6),
                (x + 5, h + 4),
                (x + 6.5, h + 4),
                (x + 6.5, h + 2),
                (x + 8, h),
            ),
        ]
    # A windmill
    wx = 560
    mark += [taper(wx, 12, 7, 24), P((wx - 4, 24), (wx, 30), (wx + 4, 24))]
    for a in (25, 115, 205, 295):
        r = math.radians(a)
        mark += [seg(wx, 27, wx + 18 * math.cos(r), 27 + 18 * math.sin(r), 2.2)]
    # The Westerkerk tower
    tx = 700
    mark += church(tx + 26, 40, 22, 0, 0, 0) + [
        R(tx - 6, tx + 6, 48),
        R(tx - 4.5, tx + 4.5, 62, 48),
        R(tx - 3, tx + 3, 72, 62),
        dome(tx, 3, 72, 1.4, 8),
        spire(tx, 1.4, 76, 92),
    ]
    # Centraal Station's two towers
    mark += [
        R(940, 1010, 24),
        R(956, 964, 42),
        R(986, 994, 42),
        spire(960, 8, 42, 48),
        spire(990, 8, 42, 48),
    ]
    # The A'DAM Tower across the IJ, and the Rijksmuseum's towers
    mark += [R(1040, 1060, 58), R(1036, 1064, 46, 42)]
    mark += [
        R(1090, 1140, 30),
        R(1096, 1104, 48),
        R(1126, 1134, 48),
        spire(1100, 8, 48, 56),
        spire(1130, 8, 48, 56),
    ]
    return done(far, near, mark)


def brussels():
    rnd = random.Random(110)
    far, near = town(
        "brussels", rnd, left=(10, 24), mid=(16, 34), right=(8, 20), pitched=True
    )
    mark = []
    # The Atomium: nine spheres on a cube's diagonal, with tubes
    ax, ay = 712, 52
    pts = [
        (ax, ay + 40),
        (ax - 22, ay + 20),
        (ax + 22, ay + 20),
        (ax, ay),
        (ax - 22, ay - 20),
        (ax + 22, ay - 20),
        (ax, ay - 40),
    ]
    for x1, y1 in pts:
        for x2, y2 in pts:
            if (x1, y1) < (x2, y2) and math.hypot(x2 - x1, y2 - y1) < 32:
                mark += [seg(x1, y1, x2, y2, 2.2)]
    for x, y in pts:
        mark += [circle(x, y, 7, 22)]
    mark += [seg(ax - 22, ay - 20, ax - 30, 0, 2), seg(ax + 22, ay - 20, ax + 30, 0, 2)]
    # The Town Hall's openwork spire
    tx = 955
    mark += [
        R(tx - 32, tx + 32, 34),
        R(tx - 6, tx + 6, 62),
        taper(tx, 8, 4, 86, 62),
        spire(tx, 4, 86, 104),
    ]
    # The Palace of Justice: a huge dome
    mark += [R(1030, 1110, 34), R(1050, 1090, 48, 34)] + drum_dome(
        1070, 16, 48, drum=8, lantern=8, squash=1.2
    )
    return done(far, near, mark)


def berlin():
    rnd = random.Random(111)
    far, near = town("berlin", rnd, left=(10, 24), mid=(18, 34), right=(8, 22))
    mark = []
    # The Fernsehturm: a ball on a tall shaft
    mark += tv_tower(712, 130, shaft=5, pod_at=0.6, pod_w=18, ball=True)
    # The Brandenburg Gate on the left
    gx = 560
    mark += [
        R(gx - 30, gx + 30, 26, 22),
        R(gx - 12, gx + 12, 30, 26),
        P((gx - 5, 30), (gx, 37), (gx + 5, 30)),
    ]
    for k in range(6):
        mark += [R(gx - 28 + k * 11, gx - 25 + k * 11, 22)]
    # The Reichstag with its glass dome
    mark += [R(930, 1000, 30), R(930, 942, 36), R(988, 1000, 36)] + [
        dome(965, 11, 30, 1.0, 20)
    ]
    # Berlin Cathedral's green dome
    mark += [R(1020, 1066, 36), R(1020, 1028, 46), R(1058, 1066, 46)] + drum_dome(
        1043, 11, 36, drum=10, lantern=8, squash=1.15
    )
    # Potsdamer Platz
    mark += [
        P((1085, 0), (1085, 62), (1096, 66), (1096, 0)),
        R(1100, 1112, 58),
        P((1116, 0), (1116, 56), (1128, 52), (1128, 0)),
    ]
    return done(far, near, mark)


def walldorf():
    rnd = random.Random(112)
    far, near = town(
        "walldorf", rnd, left=(6, 14), mid=(8, 18), right=(6, 14), pitched=True
    )
    mark = []
    # The Odenwald hills beyond the Rhine plain
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 10),
                (250, 18),
                (520, 26),
                (800, 30),
                (1100, 24),
                (1350, 20),
                (1600, 12),
            ],
            jag=0.6, city="walldorf")
    ]
    # The water tower
    mark += [
        R(696, 704, 42),
        P((690, 42), (690, 50), (700, 56), (710, 50), (710, 42)),
        spire(700, 3, 56, 62),
    ]
    # The parish church of St Peter: a tall spire over the town
    mark += church(965, 36, 18, 8, 42, 26, side=-1)
    # The software campus: long, low glass office blocks among trees
    for x0, x1, h in (
        (1000, 1060, 22),
        (1066, 1110, 26),
        (1114, 1145, 20),
        (1150, 1230, 18),
        (1240, 1300, 16),
    ):
        near += [R(x0, x1, h), R(x0 + 3, x1 - 3, h + 3, h)]  # offices light up at night
    for x in range(1305, 1600, 11):
        mark += [tree(x, rnd.uniform(4, 6.5), 0, rnd)]
    for x in range(740, 960, 9):
        mark += [tree(x, rnd.uniform(4, 6), 0, rnd)]
    return done(far, near, mark)


def munich():
    rnd = random.Random(113)
    far, near = town(
        "munich", rnd, left=(10, 24), mid=(16, 32), right=(8, 20), pitched=True
    )
    mark = []
    # The Alps on a clear day, beyond the city to the right
    far += [
        ridge(
            rnd,
            1100,
            1600,
            [
                (1100, 12),
                (1180, 30),
                (1240, 38),
                (1300, 32),
                (1360, 39),
                (1420, 36),
                (1500, 36),
                (1600, 20),
            ],
            jag=2.5,
            step=4, city="munich")
    ]
    # The Frauenkirche: twin towers with domed caps
    for tx in (690, 714):
        mark += [R(tx - 7, tx + 7, 76), onion(tx, 7, 76, 16)]
    mark += [gable_house(660, 744, 44, 18)]
    # The Neues Rathaus clock tower
    mark += [
        R(920, 990, 34),
        R(950, 962, 74),
        taper(956, 10, 4, 88, 74),
        spire(956, 3, 88, 96),
    ]
    # BMW's four cylinders and the Olympic tower
    for cx in (1030, 1050):
        mark += [R(cx - 8, cx + 8, 84)]
    mark += [R(1024, 1056, 34, 30)]
    mark += tv_tower(1100, 120, shaft=4, pod_at=0.72, pod_w=14, pod_h=9)
    return done(far, near, mark)


def zurich():
    rnd = random.Random(114)
    far, near = town(
        "zurich", rnd, left=(10, 22), mid=(14, 30), right=(8, 18), pitched=True
    )
    mark = []
    # The Uetliberg on the left, the Alps on the right
    far += [
        ridge(
            rnd, 0, 640, [(0, 14), (200, 36), (360, 44), (520, 30), (640, 14)], jag=0.8, city="zurich")
    ]
    mark += [R(358, 362, 52, 44)]
    far += [
        ridge(
            rnd,
            1120,
            1600,
            [
                (1120, 10),
                (1200, 34),
                (1260, 38),
                (1320, 30),
                (1400, 39),
                (1480, 38),
                (1600, 18),
            ],
            jag=2.5,
            step=4, city="zurich")
    ]
    # The Grossmunster's twin towers and the Fraumunster's spire
    for tx in (686, 708):
        mark += [R(tx - 6, tx + 6, 62), dome(tx, 6, 62, 1.6, 10)]
    mark += [gable_house(660, 734, 30, 12)]
    mark += [R(750, 760, 54), spire(755, 10, 54, 78)]
    # The Prime Tower
    mark += [P((1000, 0), (1000, 86), (1022, 90), (1022, 0))]
    return done(far, near, mark)


def rome():
    rnd = random.Random(115)
    far, near = town(
        "rome", rnd, left=(10, 22), mid=(14, 28), right=(8, 18), pitched=True
    )
    mark = []
    # St Peter's Basilica: the great dome and its lantern
    sx = 705
    mark += [R(sx - 50, sx + 50, 34), R(sx - 20, sx + 20, 44, 34)] + drum_dome(
        sx, 19, 44, drum=14, lantern=10, squash=1.15
    )
    mark += drum_dome(sx - 36, 5, 34, drum=4, lantern=4) + drum_dome(
        sx + 36, 5, 34, drum=4, lantern=4
    )
    # Stone pines
    for x in (470, 520, 600, 760, 905, 1160, 1230):
        mark += stone_pine(x, rnd.uniform(22, 30), rnd.uniform(22, 30))
    # The Colosseum: tiers of arches
    cx0, cx1 = 925, 1010
    outline = [(cx0, 0), (cx0, 30), (cx1 - 20, 34), (cx1, 22), (cx1, 0)]
    holes = []
    for row, (b0, b1) in enumerate(((3, 10), (12, 19), (21, 27))):
        for k in range(8):
            ax = cx0 + 4 + k * 9.6
            if row == 2 and ax > cx1 - 22:
                continue
            holes.append([(ax, b0), (ax + 5, b0), (ax + 5, b1 - 2), (ax + 2.5, b1), (ax, b1 - 2)][::-1])
    mark += [shape(outline, *holes, rule="evenodd")]
    # The Vittoriano: a long colonnade with quadrigas
    vx = 1080
    mark += [
        R(vx - 55, vx + 55, 28),
        R(vx - 45, vx + 45, 40, 28),
        R(vx - 50, vx - 40, 48, 40),
        R(vx + 40, vx + 50, 48, 40),
    ]
    mark += [
        P((vx - 49, 48), (vx - 45, 54), (vx - 41, 48)),
        P((vx + 41, 48), (vx + 45, 54), (vx + 49, 48)),
    ]
    return done(far, near, mark)


def vienna():
    rnd = random.Random(116)
    far, near = town(
        "vienna", rnd, left=(10, 24), mid=(16, 30), right=(8, 20), pitched=True
    )
    mark = []
    # The Kahlenberg hills on the left
    far += [ridge(rnd, 0, 640, [(0, 10), (220, 28), (420, 36), (640, 16)], jag=0.8, city="vienna")]
    # St Stephen's Cathedral: the steep roof and the great south spire
    mark += [P((655, 0), (655, 34), (668, 50), (725, 50), (738, 34), (738, 0))]
    mark += [taper(700, 16, 8, 80), taper(700, 8, 0.6, 126, 80)]
    # The Riesenrad in the Prater
    mark += ferris(910, 26, 32)
    # The DC Tower: a pleated slab
    mark += [
        P(
            (1060, 0),
            (1060, 108),
            (1063, 106),
            (1066, 108),
            (1069, 106),
            (1072, 108),
            (1075, 106),
            (1078, 108),
            (1078, 0),
        )
    ]
    # The Danube Tower
    mark += tv_tower(1120, 112, shaft=3.6, pod_at=0.78, pod_w=13, pod_h=8)
    return done(far, near, mark)


def copenhagen():
    rnd = random.Random(117)
    far, near = town(
        "copenhagen", rnd, left=(10, 22), mid=(14, 28), right=(6, 18), pitched=True
    )
    mark = []
    # Nyhavn's tall narrow houses on the left
    near += houses(rnd, 380, 640, 16, 24, 6, 9)
    # The Church of Our Saviour: a corkscrew spire
    sx = 700
    mark += [R(sx - 7, sx + 7, 58)]
    for i in range(10):
        b = 58 + i * 4
        w = 10 - i * 0.9
        mark += [
            P(
                (sx - w / 2, b),
                (sx + w / 2, b + 2),
                (sx + w / 2 - 0.6, b + 4.2),
                (sx - w / 2 + 0.6, b + 2.2),
            )
        ]
    mark += [mast(sx, 0.8, 98, 104), circle(sx, 104, 1.5, 8)]
    # City Hall's slender tower
    mark += [R(930, 990, 32), R(950, 960, 78), taper(955, 10, 2, 96, 78)]
    # CopenHill: the power plant with a ski slope on its roof
    mark += [P((1020, 0), (1020, 18), (1120, 46), (1130, 46), (1130, 0))]
    # The Oresund Bridge, far on the right
    far += [R(1180, 1600, 9, 7)] + [R(c - 1.5, c + 1.5, 40) for c in (1330, 1450)]
    for c in (1330, 1450):
        for i in range(1, 7):
            far += [
                seg(c, 40 - i * 3, c - i * 9, 9, 0.4),
                seg(c, 40 - i * 3, c + i * 9, 9, 0.4),
            ]
    return done(far, near, mark)


def oslo():
    rnd = random.Random(118)
    far, near = town(
        "oslo", rnd, left=(8, 20), mid=(14, 30), right=(6, 16), pitched=True
    )
    mark = []
    # Wooded hills all round, with the Holmenkollen ski jump on the right
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 18),
                (300, 30),
                (640, 36),
                (900, 28),
                (1150, 32),
                (1300, 40),
                (1600, 22),
            ],
            jag=1.0, city="oslo")
    ]
    mark += [P((1270, 24), (1300, 44), (1304, 44), (1280, 24))]
    # City Hall's two brick towers
    mark += [
        R(660, 740, 26),
        R(668, 690, 72),
        R(710, 732, 66),
        R(674, 684, 76, 72),
        R(716, 726, 70, 66),
    ]
    # The Opera House: white planes sloping into the fjord
    mark += [P((800, 0), (830, 12), (880, 14), (890, 20), (905, 20), (910, 0))]
    # The Barcode row
    for i, h in enumerate((54, 64, 50, 70, 58, 62, 48)):
        x = 935 + i * 22
        mark += [R(x, x + 14, h)]
    return done(far, near, mark)


def tromso():
    rnd = random.Random(119)
    far, near = town(
        "tromso", rnd, left=(5, 14), mid=(6, 16), right=(5, 12), pitched=True
    )
    mark = []
    # Mountains on both sides of the sound: Storsteinen behind, Tromsdalstinden's point
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 22),
                (300, 38),
                (560, 42),
                (640, 46),
                (700, 64),
                (880, 60),
                (1000, 52),
                (1150, 34),
                (1300, 42),
                (1380, 30),
                (1600, 24),
            ],
            jag=1.6,
            step=4, city="tromso")
    ]
    far += [P((1240, 20), (1300, 44), (1360, 20))]
    # The Arctic Cathedral: a tall triangle stepping down in tiers on each side
    cx = 1000
    pts = [(cx - 26, 0)]
    for i in range(7):
        pts += [(cx - 26 + i * 3.4, 8 + i * 7), (cx - 26 + (i + 1) * 3.4, 8 + i * 7)]
    pts += [(cx, 62)]
    pts += [(2 * cx - x, h) for x, h in pts[::-1][1:]]
    mark += [P(*pts), mast(cx, 0.8, 62, 70), R(cx - 0.6, cx + 0.6, 69, 66), R(cx - 2, cx + 2, 68, 67.4)]
    # The Tromso Bridge: a long arch over the sound
    mark += [R(640, 940, 12, 10)] + [arch_band(645, 738, 12, 36, 3)]
    for x in range(640, 941, 20):
        mark += [R(x - 1.5, x + 1.5, 10)]
    return done(far, near, mark)


def stockholm():
    rnd = random.Random(120)
    far, near = town(
        "stockholm", rnd, left=(10, 22), mid=(14, 28), right=(8, 18), pitched=True
    )
    mark = []
    # City Hall: the brick tower with three crowns
    tx = 700
    mark += [
        R(tx - 46, tx + 20, 30),
        R(tx - 9, tx + 9, 82),
        R(tx - 6, tx + 6, 90, 82),
        spire(tx, 9, 90, 98),
        mast(tx, 0.6, 98, 104),
    ]
    mark += [
        circle(tx - 3, 105, 1.4, 8),
        circle(tx + 3, 105, 1.4, 8),
        circle(tx, 108, 1.4, 8),
    ]
    # Riddarholmen Church's openwork spire
    mark += church(905, 0, 0, 10, 40, 40)
    # The Kaknas TV tower
    mark += [R(1080, 1092, 112), R(1077, 1095, 112, 100), mast(1086, 1, 112, 122)]
    # The Ericsson Globe, low on the right
    mark += [dome(1240, 22, 0, 0.95, 28)]
    return done(far, near, mark)


def helsinki():
    rnd = random.Random(121)
    far, near = town("helsinki", rnd, left=(10, 22), mid=(14, 28), right=(8, 18))
    mark = []
    # Helsinki Cathedral: on its steps, a big green dome and four small ones
    hx = 710
    mark += [R(hx - 50, hx + 50, 14), R(hx - 36, hx + 36, 40, 14)] + drum_dome(
        hx, 14, 40, drum=14, lantern=10, squash=1.2
    )
    for d in (-30, 30):
        mark += drum_dome(hx + d, 5, 40, drum=6, lantern=4, squash=1.2)
    # Uspenski Cathedral: red brick with gold onion domes
    ux = 960
    mark += [R(ux - 28, ux + 28, 34), R(ux - 8, ux + 8, 48, 34), onion(ux, 7, 48, 20)]
    for d in (-20, 20):
        mark += [R(ux + d - 4, ux + d + 4, 42, 34), onion(ux + d, 4.5, 42, 12)]
    # The Olympic Stadium tower and the SkyWheel
    mark += [R(1050, 1056, 88), R(1048, 1058, 92, 88)]
    mark += ferris(1110, 18, 22, n=12)
    return done(far, near, mark)


def warsaw():
    rnd = random.Random(122)
    far, near = town(
        "warsaw", rnd, left=(10, 26), mid=(18, 38), right=(8, 22), far_mid=(30, 60)
    )
    mark = []
    # The Palace of Culture and Science: stepped, with corner turrets and a spire
    px = 690
    for w, h in ((66, 40), (46, 60), (32, 80), (22, 96), (14, 108)):
        mark += [R(px - w / 2, px + w / 2, h)]
    mark += [taper(px, 8, 2, 118, 108), mast(px, 0.8, 118, 128)]
    # The Old Town's Royal Castle clock tower
    mark += [R(520, 600, 26), R(552, 564, 44), spire(558, 9, 44, 52)]
    # Varso Tower with its spire, the Zlota 44 sail, and the Warsaw Spire
    mark += [R(880, 898, 100), taper(889, 6, 0.6, 130, 100)]
    mark += [P((930, 0), (930, 80), (946, 84), (952, 70), (952, 0))]
    mark += [P((990, 0), (990, 96), (1008, 104), (1008, 0)), mast(999, 0.8, 100, 112)]
    return done(far, near, mark)


def prague():
    rnd = random.Random(123)
    far, near = town(
        "prague", rnd, left=(10, 22), mid=(14, 28), right=(8, 18), pitched=True
    )
    mark = []
    # The castle hill: the palace's long front and St Vitus Cathedral's spires
    far += [
        ridge(rnd, 560, 790, [(560, 10), (620, 30), (700, 34), (760, 30), (790, 12)], city="prague")
    ]
    mark += [R(630, 760, 44, 30)]
    mark += [
        gable_house(686, 740, 48, 10),
        R(694, 704, 80, 44),
        spire(699, 10, 80, 92),
        R(722, 728, 70, 44),
        spire(725, 6, 70, 84),
        R(732, 738, 70, 44),
        spire(735, 6, 70, 84),
    ]
    # Petrin's lookout tower on its hill
    far += [ridge(rnd, 470, 600, [(470, 10), (530, 30), (600, 12)], city="prague")]
    mark += lattice_tower(535, 9, 44)
    # Charles Bridge with its gate tower
    mark += [R(770, 900, 10, 7), R(890, 902, 30), spire(896, 13, 30, 40)]
    # The Tyn Church's spiky towers
    for tx in (940, 960):
        mark += [R(tx - 5, tx + 5, 52), spire(tx, 10, 52, 76)]
        mark += [spire(tx - 4, 2.4, 60, 68), spire(tx + 4, 2.4, 60, 68)]
    # The Zizkov TV tower: three legs with pods
    zx = 1080
    for d in (-3, 0, 3):
        mark += [R(zx + d - 1.4, zx + d + 1.4, 110)]
    mark += [
        R(zx - 9, zx + 9, 74, 66),
        R(zx - 8, zx + 8, 90, 84),
        mast(zx, 0.8, 110, 118),
    ]
    return done(far, near, mark)


def athens():
    rnd = random.Random(124)
    far, near = town(
        "athens", rnd, left=(8, 18), mid=(10, 22), right=(6, 16), roofs=False
    )
    mark = []
    # Mount Hymettus beyond
    far += [
        ridge(
            rnd,
            900,
            1600,
            [(900, 10), (1100, 26), (1300, 34), (1450, 28), (1600, 14)],
            jag=0.8, city="athens")
    ]
    # The Acropolis: the rock, its walls, and the Parthenon
    far += [
        ridge(
            rnd,
            630,
            790,
            [(630, 6), (660, 34), (700, 38), (760, 36), (790, 8)],
            jag=0.6, city="athens")
    ]
    mark += [R(660, 770, 40, 30)]
    px = 715
    mark += [
        R(px - 30, px + 30, 44, 40),
        R(px - 30, px + 30, 58, 55),
        P((px - 31, 58), (px, 64), (px + 31, 58)),
    ]
    for k in range(9):
        mark += [R(px - 29 + k * 7, px - 26 + k * 7, 55, 44)]
    # Lycabettus with its chapel
    far += [P((900, 0), (950, 46), (960, 50), (970, 46), (1030, 0))]
    mark += [R(955, 965, 54, 48), dome(960, 3, 54, 1, 8)]
    # The Temple of Olympian Zeus
    for k in range(6):
        mark += [R(1060 + k * 8, 1063 + k * 8, 26)]
    mark += [R(1058, 1105, 29, 26)]
    return done(far, near, mark)


def istanbul():
    rnd = random.Random(125)
    far, near = town("istanbul", rnd, left=(8, 22), mid=(14, 30), right=(6, 18))
    mark = []
    # Hagia Sophia: the great dome, half domes and four minarets
    hx = 684
    mark += [
        R(hx - 30, hx + 30, 26),
        dome(hx - 18, 10, 26, 0.6),
        dome(hx + 18, 10, 26, 0.6),
    ] + drum_dome(hx, 16, 30, drum=4, squash=0.8)
    for d in (-34, -26, 26, 34):
        mark += minaret(hx + d, 2.6, 66)
    # The Blue Mosque: cascading domes and six minarets
    bx = 770
    mark += (
        [R(bx - 26, bx + 26, 24)]
        + [dome(bx + d, 7, 24, 0.8) for d in (-16, 16)]
        + drum_dome(bx, 13, 28, drum=4, squash=0.85, lantern=3)
    )
    for d in (-40, -30, -20, 20, 30, 40):
        mark += minaret(bx + d, 2.4, 72)
    # The Galata Tower: a stone drum with a conical cap
    gx = 960
    mark += [R(gx - 7, gx + 7, 50), R(gx - 8, gx + 8, 54, 50), spire(gx, 16, 54, 70)]
    # The Suleymaniye on its hill
    sx = 1060
    mark += [R(sx - 24, sx + 24, 30)] + drum_dome(
        sx, 14, 30, drum=4, squash=0.8, lantern=3
    )
    for d in (-30, -24, 24, 30):
        mark += minaret(sx + d, 2.4, 70)
    # The Bosphorus Bridge on the right
    mark += suspension(1170, 1560, (1230, 1500), 44, 16)
    return done(far, near, mark)


def moscow():
    rnd = random.Random(126)
    far, near = town("moscow", rnd, left=(10, 24), mid=(16, 34), right=(8, 22))
    mark = []
    # The Kremlin wall and the Spasskaya Tower with its star
    mark += [R(560, 760, 18)]
    for k in range(560, 760, 5):
        mark += [P((k, 18), (k + 1, 21), (k + 2, 21), (k + 3, 18))]
    tx = 680
    mark += [
        R(tx - 7, tx + 7, 44),
        R(tx - 5, tx + 5, 56, 44),
        spire(tx, 10, 56, 72),
        P((tx - 3, 72), (tx, 77), (tx + 3, 72), (tx, 74)),
    ]
    # St Basil's: onion domes of every size
    bx = 735
    mark += [R(bx - 22, bx + 22, 26)]
    for d, base, r in (
        (0, 44, 6),
        (-14, 32, 4.5),
        (14, 32, 4.5),
        (-22, 28, 3.6),
        (22, 28, 3.6),
        (-7, 36, 4),
        (7, 36, 4),
    ):
        mark += [
            R(bx + d - r * 0.6, bx + d + r * 0.6, base, 24),
            onion(bx + d, r, base),
        ]
    mark += [R(bx - 2, bx + 2, 70, 58), spire(bx, 7, 58, 72)]
    # Moscow City's towers
    for x, h, top in (
        (900, 116, "spire"),
        (924, 104, "flat"),
        (946, 128, "cut"),
        (970, 96, "flat"),
        (992, 84, "flat"),
    ):
        if top == "cut":
            mark += [P((x - 9, 0), (x - 9, h - 10), (x + 9, h), (x + 9, 0))]
        else:
            mark += [R(x - 8, x + 8, h)]
            if top == "spire":
                mark += [mast(x, 1, h, h + 10)]
    # Moscow State University: a Stalinist tower with a spire
    ux = 1090
    mark += [
        R(ux - 40, ux + 40, 36),
        R(ux - 18, ux + 18, 60),
        R(ux - 10, ux + 10, 84),
        R(ux - 6, ux + 6, 96),
        taper(ux, 6, 0.6, 118, 96),
    ]
    return done(far, near, mark)


CITIES = {
    "edinburgh": edinburgh,
    "manchester": manchester,
    "dublin": dublin,
    "reykjavik": reykjavik,
    "lisbon": lisbon,
    "madrid": madrid,
    "barcelona": barcelona,
    "paris": paris,
    "amsterdam": amsterdam,
    "brussels": brussels,
    "berlin": berlin,
    "walldorf": walldorf,
    "munich": munich,
    "zurich": zurich,
    "rome": rome,
    "vienna": vienna,
    "copenhagen": copenhagen,
    "oslo": oslo,
    "tromso": tromso,
    "stockholm": stockholm,
    "helsinki": helsinki,
    "warsaw": warsaw,
    "prague": prague,
    "athens": athens,
    "istanbul": istanbul,
    "moscow": moscow,
}
