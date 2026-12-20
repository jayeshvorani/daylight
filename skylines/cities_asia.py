"""Skylines for the Middle East, Asia and Oceania.

Tall landmarks stand between x 645 and 1145, clear of the noon gap printed by
lib.gap(city). Tropical cities have no gap: their noon sun is always high.
"""

from lib import *


def done(far, near, mark):
    return dict(far=far, near=near, mark=mark)


def stack(xc, tiers, b=0):
    """Rectangles stacked upwards: tiers is [(width, top), ...]."""
    out = []
    for w, top in tiers:
        out.append(R(xc - w / 2, xc + w / 2, top, b))
        b = top
    return out


def eaves(xc, w, b, rh, flare=3.0):
    """One roof tier with upturned eaves."""
    return P(
        (xc - w / 2 - flare, b + 1.4),
        (xc - w / 2, b),
        (xc - w / 2 + rh * 0.9, b + rh),
        (xc + w / 2 - rh * 0.9, b + rh),
        (xc + w / 2, b),
        (xc + w / 2 + flare, b + 1.4),
    )


def pagoda(xc, w, n, tier_h, b=0, shrink=0.82, spire_h=8):
    """A tiered temple: a body under each roof, each tier narrower than the last."""
    out = []
    for i in range(n):
        out.append(R(xc - w * 0.36, xc + w * 0.36, b + tier_h * 0.55, b))
        out.append(eaves(xc, w, b + tier_h * 0.5, tier_h * 0.5))
        b += tier_h
        w *= shrink
    out.append(spire(xc, 2, b, b + spire_h))
    return out


def frame(x0, x1, h, t, b=0):
    """An open rectangular frame (a hole through the middle)."""
    return shape(
        [(x0, b), (x0, h), (x1, h), (x1, b)],
        [(x0 + t, b + t), (x1 - t, b + t), (x1 - t, h - t), (x0 + t, h - t)],
        rule="evenodd",
    )


def arch_gate(x0, x1, h, ax0, ax1, ah, b=0):
    """A solid gate with a round-headed archway through it."""
    r = (ax1 - ax0) / 2
    hole = [(ax0, b), (ax1, b)] + [
        (
            ax0 + r + r * math.cos(math.pi * i / 16),
            ah - r + r * math.sin(math.pi * i / 16),
        )
        for i in range(17)
    ]
    return shape([(x0, b), (x0, h), (x1, h), (x1, b)], hole, rule="evenodd")


def chedi(xc, w, h, b=0):
    """A bell-shaped stupa with a long tapering spire."""

    def rad(t):
        if t < 0.35:
            return w / 2 * (0.75 + 0.25 * math.sin(t / 0.35 * math.pi / 2))
        return w / 2 * max(0.04, (1 - (t - 0.35) / 0.65) ** 2.2)

    return profile(xc, b + h, b, rad)


def supertree(xc, h):
    return P(
        (xc - 0.9, 0),
        (xc - 0.9, h * 0.55),
        (xc - 6, h),
        (xc + 6, h),
        (xc + 0.9, h * 0.55),
        (xc + 0.9, 0),
    )


def dubai():
    rnd = random.Random(301)
    far, near = town(
        "dubai",
        rnd,
        left=(6, 16),
        mid=(16, 38),
        right=(6, 16),
        far_mid=(24, 48),
        roofs=False,
    )
    mark = [frame(690, 712, 42, 3.4)]
    # The Burj Khalifa: setbacks spiralling up to a long spire
    mark += stack(950, [(16, 36), (12.5, 66), (9, 92), (6, 110), (3.6, 120)]) + [
        spire(950, 2.4, 120, 130)
    ]
    # The Emirates Towers: two triangular tops
    mark += [
        R(1020, 1030, 78),
        P((1020, 78), (1030, 92), (1030, 78)),
        R(1036, 1045, 70),
        P((1036, 70), (1045, 82), (1045, 70)),
    ]
    # The Burj Al Arab: a sail on its island
    mark += [
        R(1086, 1132, 4),
        P(
            (1098, 4),
            (1098, 58),
            (1104, 64),
            (1112, 60),
            (1120, 44),
            (1126, 22),
            (1128, 4),
        ),
        mast(1100, 0.8, 58, 72),
    ]
    for x in list(range(30, 640, 44)) + list(range(1160, 1600, 46)):
        mark += palm(x, rnd.uniform(18, 26), rnd)
    return done(far, near, mark)


def riyadh():
    rnd = random.Random(302)
    far, near = town(
        "riyadh", rnd, left=(6, 14), mid=(20, 46), right=(6, 14), roofs=False
    )
    mark = []
    # The Masmak Fort: mud-brick walls and round towers
    mark += [R(470, 560, 20)] + [R(x - 5, x + 5, 28) for x in (474, 516, 556)]
    # The Kingdom Centre: a tower opening to a parabolic arch at the top
    outer = (
        [(688, 0), (688, 70)]
        + [(688 + 24 * i / 24, 70 + 52 * (1 - ((i - 12) / 12) ** 2)) for i in range(25)]
        + [(712, 70), (712, 0)]
    )
    hole = [
        (693 + 14 * i / 20, 76 + 34 * (1 - ((i - 10) / 10) ** 2)) for i in range(21)
    ]
    hole = [(x, min(h, 104)) for x, h in hole]
    mark += [shape(outer, hole[::-1], rule="evenodd")]
    # Al Faisaliah: a slim pyramid holding a golden ball
    mark += [taper(960, 18, 3, 96), circle(960, 74, 5.2, 28), spire(960, 1.6, 96, 108)]
    for x in range(1170, 1600, 70):
        mark += palm(x, rnd.uniform(16, 22), rnd)
    return done(far, near, mark)


def telaviv():
    rnd = random.Random(303)
    far, near = town(
        "telaviv", rnd, left=(8, 20), mid=(24, 50), right=(6, 18), roofs=False
    )
    mark = []
    # Old Jaffa: the clock tower and St Peter's church above the port
    mark += [R(556, 566, 36), pyramid(561, 12, 8, 36)] + church(
        604, 28, 18, 7, 36, 6, side=1
    )
    # The Azrieli towers: round, triangular and square
    mark += [R(894, 910, 74), taper(926, 14, 8, 70), R(944, 958, 66)]
    mark += [R(990, 1004, 82), R(1010, 1022, 76), R(1040, 1054, 90)]
    for x in list(range(20, 520, 42)) + list(range(1170, 1600, 44)):
        mark += palm(x, rnd.uniform(18, 26), rnd)
    return done(far, near, mark)


def karachi():
    rnd = random.Random(304)
    far, near = town(
        "karachi", rnd, left=(6, 18), mid=(24, 50), right=(6, 16), roofs=False
    )
    mark = []
    # The Mazar-e-Quaid: a white tomb, its dome on a square base
    mark += [
        R(666, 734, 6),
        R(680, 720, 28, 6),
        dome(700, 15, 28, 1.15, 28),
        spire(700, 1.6, 45, 50),
    ]
    # The MCB Tower and the Bahria Icon tower
    mark += [R(940, 956, 84)]
    mark += stack(1000, [(18, 92), (13, 106), (8, 114)]) + [mast(1000, 0.8, 114, 122)]
    for x in list(range(30, 640, 50)) + list(range(1170, 1600, 52)):
        mark += palm(x, rnd.uniform(16, 24), rnd)
    return done(far, near, mark)


def mumbai():
    rnd = random.Random(305)
    far, near = town(
        "mumbai",
        rnd,
        left=(8, 22),
        mid=(16, 38),
        right=(8, 20),
        far_mid=(26, 50),
        roofs=False,
    )
    mark = []
    # The Gateway of India: an arch with four turrets
    mark += [arch_gate(656, 696, 30, 670, 682, 22)]
    for x in (659, 667, 685, 693):
        mark += [R(x - 2.6, x + 2.6, 36, 30), dome(x, 2.6, 36, 1.2, 10)]
    # The Taj Mahal Palace hotel with its red dome
    mark += [R(702, 750, 28), R(718, 734, 34, 28), dome(726, 8, 34, 1.15, 20)] + [
        dome(x, 3, 28, 1.3, 10) for x in (706, 746)
    ]
    # A supertall on the skyline
    mark += [R(916, 934, 120), R(920, 930, 124, 120)]
    # The Bandra-Worli Sea Link, out on the water
    mark += cable_stayed(1050, 56, 74, 10)
    for x in list(range(20, 640, 40)) + list(range(1170, 1600, 46)):
        mark += palm(x, rnd.uniform(18, 28), rnd)
    return done(far, near, mark)


def delhi():
    rnd = random.Random(306)
    far, near = town(
        "delhi", rnd, left=(6, 18), mid=(18, 40), right=(6, 16), roofs=False
    )
    mark = []
    # The Qutub Minar: a fluted tower ringed with balconies
    mark += (
        [taper(694, 10, 4.4, 80)]
        + [
            R(694 - w, 694 + w, h + 1.6, h)
            for w, h in ((4.6, 24), (3.9, 44), (3.2, 60), (2.7, 72))
        ]
        + [dome(694, 2.2, 80, 1.2, 10)]
    )
    # India Gate
    mark += [
        arch_gate(890, 912, 50, 896, 906, 34),
        R(888, 914, 52, 50),
        R(896, 906, 56, 52),
        dome(901, 3, 56, 0.9, 12),
    ]
    # The Lotus Temple: petals rising in layers
    for k, h in ((-2, 16), (-1, 26), (0, 32), (1, 26), (2, 16)):
        cx = 980 + k * 9
        mark += [
            shape(
                [
                    (cx - 9 + 18 * i / 20, h * math.sin(math.pi * i / 20) ** 0.7)
                    for i in range(21)
                ]
            )
        ]
    # The Jama Masjid: three domes between two minarets
    mark += (
        [R(1050, 1110, 22)]
        + drum_dome(1080, 10, 22, drum=3)
        + drum_dome(1062, 6, 22, drum=2)
        + drum_dome(1098, 6, 22, drum=2)
    )
    mark += minaret(1046, 4, 62) + minaret(1114, 4, 62)
    return done(far, near, mark)


def bengaluru():
    rnd = random.Random(307)
    far, near = town(
        "bengaluru", rnd, left=(6, 18), mid=(24, 48), right=(6, 16), roofs=False
    )
    mark = []
    # The Vidhana Soudha: a long granite front under a central dome
    mark += (
        [R(650, 750, 22), R(684, 716, 32, 22)]
        + drum_dome(700, 10, 32, drum=4, lantern=4)
        + drum_dome(658, 4, 22, drum=2)
        + drum_dome(742, 4, 22, drum=2)
    )
    # UB City's towers, with their crowns
    mark += [
        R(940, 954, 76),
        dome(947, 7, 76, 0.7, 14),
        R(962, 974, 66),
        R(1000, 1014, 84),
        R(1020, 1032, 70),
    ]
    # Rain trees: the garden city
    for x in list(range(20, 640, 26)) + list(range(1160, 1600, 28)):
        mark += [tree(x + rnd.uniform(-5, 5), rnd.uniform(7, 11), 0, rnd)]
    return done(far, near, mark)


def ahmedabad():
    rnd = random.Random(308)
    far, near = town(
        "ahmedabad", rnd, left=(6, 18), mid=(20, 44), right=(6, 16), roofs=False
    )
    mark = []
    # The Jhulta Minar: the shaking minarets either side of an arch
    mark += (
        [arch_gate(684, 716, 20, 694, 706, 16)]
        + minaret(684, 5, 58)
        + minaret(716, 5, 58)
    )
    # The Atal Bridge: a footbridge of arched steel over the Sabarmati
    mark += [R(900, 1110, 9, 7)]
    for x0 in range(900, 1110, 42):
        mark += [arch_band(x0, x0 + 42, 9, 24, 1.4)]
    # The Jama Masjid's domes
    mark += (
        [R(1000, 1060, 18)]
        + drum_dome(1030, 8, 18, drum=3)
        + drum_dome(1010, 5, 18)
        + drum_dome(1050, 5, 18)
    )
    return done(far, near, mark)


def kathmandu():
    rnd = random.Random(309)
    far, near = town(
        "kathmandu", rnd, left=(6, 18), mid=(14, 30), right=(6, 16), pitched=True
    )
    mark = []
    # The Himalaya, far beyond the valley rim
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 16),
                (200, 20),
                (420, 15),
                (560, 19), (640, 52), (680, 76), (710, 64), (744, 96), (772, 70), (800, 86), (830, 66), (880, 104), (918, 76), (960, 92), (996, 72), (1040, 100), (1080, 74), (1116, 62),
                (1150, 44),
                (1300, 40),
                (1600, 30),
            ],
            jag=3.2,
            step=3,
            city="kathmandu",
        )
    ]
    # Boudhanath: terraces, the great white dome, the gilded tower and its spire
    mark += [
        R(664, 736, 6),
        R(672, 728, 11, 6),
        dome(700, 20, 11, 0.62, 32),
        R(693, 707, 32, 22),
        taper(700, 11, 2.4, 54, 32),
        R(696, 704, 56, 54),
        spire(700, 2, 56, 62),
    ]
    # The Dharahara tower
    mark += (
        [taper(960, 9, 6, 70), R(955, 965, 56, 54)]
        + drum_dome(960, 3.2, 70, drum=4)
        + [spire(960, 1.2, 77, 86)]
    )
    # Five-roofed temples in Durbar Square
    mark += pagoda(1030, 24, 5, 9, spire_h=6) + pagoda(1080, 18, 3, 9)
    return done(far, near, mark)


def dhaka():
    rnd = random.Random(310)
    far, near = town(
        "dhaka", rnd, left=(8, 22), mid=(24, 50), right=(8, 20), roofs=False
    )
    mark = []
    # The Shaheed Minar: tall frames with a bowed top, and its sun disc
    for k, (h, w) in enumerate(((40, 10), (30, 7), (30, 7), (24, 6), (24, 6))):
        x = 700 + (0, -12, 12, -22, 22)[k]
        mark += [frame(x - w / 2, x + w / 2, h, 1.2)]
    mark += [P((695, 40), (697, 46), (703, 46), (705, 40))]
    # The National Parliament: concrete towers cut with great circles and triangles
    body = [(920, 0), (920, 48), (1040, 48), (1040, 0)]
    holes = [
        circle_pts(950, 30, 6, 24)[::-1],
        circle_pts(1010, 30, 6, 24)[::-1],
        [(975, 12), (985, 24), (995, 12)],
    ]
    mark += [shape(body, *holes, rule="evenodd"), R(972, 988, 56, 48)]
    for x in range(1170, 1600, 36):
        mark += palm(x, rnd.uniform(16, 24), rnd)
    return done(far, near, mark)


def bangkok():
    rnd = random.Random(311)
    far, near = town(
        "bangkok",
        rnd,
        left=(8, 22),
        mid=(14, 34),
        right=(8, 20),
        far_mid=(22, 44),
        roofs=False,
    )
    mark = []
    # The Grand Palace: steep tiered roofs and a gilded spire
    mark += [R(500, 600, 14)]
    for x in (520, 580):
        mark += [eaves(x, 28, 14, 10, 4), eaves(x, 20, 22, 8, 3)]
    mark += [chedi(550, 14, 34, 14)]
    # Wat Arun: the central prang on its terraces, smaller prangs either side
    mark += [
        R(674, 726, 6),
        R(682, 718, 12, 6),
        chedi(700, 18, 84, 12),
        chedi(672, 9, 40, 4),
        chedi(728, 9, 40, 4),
    ]
    # King Power Mahanakhon: a tower that looks pixelated where its surface is cut away
    mark += [R(952, 966, 118)]
    for i in range(10):
        h = 20 + i * 9
        side = 1 if i % 2 else -1
        mark += [R(959 + side * 7, 959 + side * 9, h + 6, h)]
    # The Baiyoke Tower II
    mark += [R(1010, 1024, 104), mast(1017, 0.8, 104, 114)]
    return done(far, near, mark)


def singapore():
    rnd = random.Random(312)
    far, near = town(
        "singapore",
        rnd,
        left=(8, 22),
        mid=(14, 32),
        right=(8, 20),
        far_mid=(22, 44),
        roofs=False,
    )
    mark = []
    # The Esplanade's two spiky domes
    mark += [dome(668, 14, 0, 0.8, 24), dome(696, 12, 0, 0.8, 24)]
    # The Supertrees of Gardens by the Bay
    for x, h in ((730, 36), (746, 46), (762, 40), (778, 30)):
        mark += [supertree(x, h)]
    # Marina Bay Sands: three towers carrying a long sky park
    for x in (954, 972, 990):
        mark += [P((x - 6, 0), (x - 6, 66), (x + 6, 66), (x + 6, 0))]
    mark += [P((942, 66), (942, 70), (1004, 70), (1012, 68), (1006, 66))]
    # The Singapore Flyer
    mark += ferris(1100, 28, 33, n=20)
    return done(far, near, mark)


def kualalumpur():
    rnd = random.Random(313)
    far, near = town(
        "kualalumpur",
        rnd,
        left=(8, 22),
        mid=(28, 56),
        right=(8, 20),
        far_mid=(34, 62),
        roofs=False,
    )
    mark = []
    # The Petronas Twin Towers and their sky bridge
    for cx in (684, 716):
        mark += stack(cx, [(12, 80), (10, 90), (8, 98), (5, 104)]) + [
            spire(cx, 3, 104, 120)
        ]
    mark += [R(690, 710, 46, 43), seg(690, 36, 696, 43, 1), seg(710, 36, 704, 43, 1)]
    # The KL Tower
    mark += tv_tower(950, 106, shaft=3.4, pod_at=0.76, pod_w=13, pod_h=9)
    # Merdeka 118: faceted, with a long spire
    mark += [
        P(
            (1030, 0),
            (1030, 70),
            (1034, 104),
            (1038, 112),
            (1042, 104),
            (1046, 70),
            (1046, 0),
        ),
        spire(1038, 2, 112, 128),
    ]
    return done(far, near, mark)


def jakarta():
    rnd = random.Random(314)
    far, near = town(
        "jakarta",
        rnd,
        left=(8, 22),
        mid=(28, 56),
        right=(8, 20),
        far_mid=(34, 62),
        roofs=False,
    )
    mark = []
    # Monas: the obelisk on its cup, topped with a golden flame
    mark += [
        R(676, 724, 6),
        P((684, 6), (690, 14), (710, 14), (716, 6)),
        taper(700, 7, 4, 82, 14),
        P(
            (697, 82),
            (703, 82),
            (701.5, 86),
            (702, 92),
            (700, 88),
            (698, 92),
            (698.5, 86),
        ),
    ]
    # The Istiqlal Mosque: a great dome and one minaret
    mark += (
        [R(930, 990, 24)]
        + drum_dome(960, 18, 24, drum=3, squash=0.85)
        + minaret(1000, 5, 90)
    )
    mark += [R(1040, 1054, 96), R(1060, 1074, 84)]
    for x in range(30, 640, 44):
        mark += palm(x, rnd.uniform(18, 26), rnd)
    return done(far, near, mark)


def manila():
    rnd = random.Random(315)
    far, near = town(
        "manila",
        rnd,
        left=(8, 22),
        mid=(28, 56),
        right=(8, 20),
        far_mid=(34, 62),
        roofs=False,
    )
    mark = []
    # Manila Cathedral: a dome and a square bell tower
    mark += (
        [R(674, 724, 24)]
        + drum_dome(704, 11, 24, drum=5, lantern=5)
        + [R(676, 690, 50), R(678, 688, 56, 50), dome(683, 5, 56, 1.1, 12)]
    )
    # Makati's towers
    for x, h in (
        (930, 88),
        (948, 100),
        (964, 80),
        (984, 108),
        (1004, 92),
        (1022, 84),
        (1040, 96),
    ):
        mark += [R(x, x + 13, h)]
    for x in list(range(30, 640, 44)) + list(range(1170, 1600, 48)):
        mark += palm(x, rnd.uniform(18, 26), rnd)
    return done(far, near, mark)


def hongkong():
    rnd = random.Random(316)
    far, near = town(
        "hongkong",
        rnd,
        left=(10, 26),
        mid=(36, 66),
        right=(8, 22),
        far_mid=(44, 74),
        roofs=False,
    )
    mark = []
    # The Peak behind the island
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 20),
                (300, 34),
                (640, 56),
                (800, 88),
                (900, 96),
                (1000, 86),
                (1150, 44),
                (1400, 30),
                (1600, 22),
            ],
            jag=1.4,
            step=4,
        )
    ]
    # Two International Finance Centre
    mark += [
        profile(
            690,
            112,
            0,
            lambda t: 9 * (1 - 0.18 * t) - (3 * (t - 0.9) / 0.1 if t > 0.9 else 0),
        )
    ]
    # The Bank of China Tower: triangular facets and two masts
    mark += [
        P((744, 0), (744, 72), (754, 86), (754, 96), (764, 104), (764, 0)),
        mast(746, 0.8, 76, 112),
        mast(762, 0.8, 104, 116),
    ]
    # The International Commerce Centre, across the harbour
    mark += [R(960, 978, 122), R(962, 976, 126, 122)]
    # A junk under sail in the harbour
    mark += [R(1220, 1260, 4), P((1218, 4), (1222, 7), (1258, 7), (1262, 4))]
    for x0, x1, h in ((1228, 1238, 22), (1242, 1252, 18)):
        mark += [P((x0, 7), (x0 - 1, h), (x1 + 1, h + 2), (x1, 7))]
    return done(far, near, mark)


def shanghai():
    rnd = random.Random(317)
    far, near = town(
        "shanghai",
        rnd,
        left=(8, 22),
        mid=(30, 60),
        right=(8, 20),
        far_mid=(38, 66),
        roofs=False,
    )
    mark = []
    # The Bund's riverside buildings, low on the left
    for x in range(420, 640, 26):
        h = rnd.uniform(18, 26)
        mark += [R(x, x + 22, h), R(x + 8, x + 14, h + 6, h)]
    # The Oriental Pearl Tower
    mark += [
        taper(700, 6, 3, 88),
        seg(690, 0, 697, 32, 2),
        seg(710, 0, 703, 32, 2),
        circle(700, 36, 9.5, 32),
        circle(700, 76, 6, 28),
        circle(700, 92, 2.4, 14),
        mast(700, 0.9, 92, 112),
    ]
    # The Jin Mao Tower: tiers like a pagoda
    mark += (
        [taper(930, 15, 10, 70)]
        + stack(930, [(9, 80), (7, 88), (5, 94), (3, 98)], 70)
        + [spire(930, 2, 98, 108)]
    )
    # The Shanghai World Financial Center, with its opening at the top
    outer = [(960, 0), (962, 116), (976, 116), (978, 0)]
    hole = [(965.5, 104), (972.5, 104), (972, 111), (966, 111)]
    mark += [shape(outer, hole[::-1], rule="evenodd")]
    # The Shanghai Tower, twisting as it rises
    mark += [
        profile(
            1024,
            128,
            0,
            lambda t: (
                10 * (1 - 0.45 * t) - (1.5 * (t - 0.92) / 0.08 if t > 0.92 else 0)
            ),
        )
    ]
    return done(far, near, mark)


def beijing():
    rnd = random.Random(318)
    far, near = town(
        "beijing",
        rnd,
        left=(6, 18),
        mid=(24, 50),
        right=(6, 18),
        far_mid=(30, 56),
        roofs=False,
    )
    mark = []
    # The Western Hills
    far += [
        ridge(
            rnd,
            0,
            640,
            [(0, 22), (160, 36), (320, 30), (480, 40), (640, 26)],
            jag=1.4,
            step=4,
        )
    ]
    # Tiananmen: a gate tower with double eaves on a long wall
    mark += [
        R(460, 600, 16),
        R(500, 560, 24, 16),
        eaves(530, 66, 24, 6, 4),
        R(510, 550, 32, 29),
        eaves(530, 48, 32, 6, 3),
    ]
    # The Temple of Heaven: three round roofs on marble terraces
    mark += [R(674, 726, 4), R(680, 720, 8, 4)]
    b = 8
    for w in (30, 24, 18):
        mark += [
            R(700 - w * 0.36, 700 + w * 0.36, b + 6, b),
            eaves(700, w, b + 5, 5, 2),
        ]
        b += 10
    mark += [circle(700, b + 2, 2, 10)]
    # CCTV Headquarters: a loop of two leaning towers
    outer = [(920, 0), (924, 62), (972, 62), (968, 0)]
    hole = [(932, 10), (958, 10), (962, 46), (936, 46)]
    mark += [shape(outer, hole[::-1], rule="evenodd")]
    # China Zun: wider at the foot and the crown than in the middle
    mark += [profile(1010, 126, 0, lambda t: 10 - 3.4 * math.sin(math.pi * t**1.1))]
    return done(far, near, mark)


def taipei():
    rnd = random.Random(319)
    far, near = town("taipei", rnd, left=(8, 20), mid=(20, 44), right=(8, 18))
    mark = []
    # The hills around the basin
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 26),
                (300, 40),
                (640, 50),
                (800, 60),
                (1000, 52),
                (1150, 40),
                (1400, 34),
                (1600, 24),
            ],
            jag=1.4,
            step=4,
        )
    ]
    # The Grand Hotel: a palace roof on the hill
    mark += [
        R(670, 740, 22),
        eaves(705, 74, 22, 8, 4),
        R(690, 720, 34, 30),
        eaves(705, 40, 34, 6, 3),
    ]
    # Taipei 101: eight flared sections stacked like a bamboo stalk
    tx, b = 960, 0
    mark += [R(tx - 11, tx + 11, 34)]
    b = 34
    for _ in range(8):
        mark += [P((tx - 8, b), (tx - 10, b + 10), (tx + 10, b + 10), (tx + 8, b))]
        b += 10
    mark += [R(tx - 5, tx + 5, b + 4, b), spire(tx, 2, b + 4, b + 14)]
    return done(far, near, mark)


def seoul():
    rnd = random.Random(320)
    far, near = town(
        "seoul", rnd, left=(8, 20), mid=(24, 50), right=(8, 18), far_mid=(30, 56)
    )
    mark = []
    # Bukhansan's granite peaks to the north
    far += [
        ridge(
            rnd,
            0,
            640,
            [(0, 24), (140, 40), (220, 46), (320, 36), (460, 44), (640, 28)],
            jag=2.0,
            step=3,
        )
    ]
    # Gyeongbokgung: a palace gate with a curved roof
    mark += [
        R(470, 560, 14),
        eaves(515, 70, 14, 8, 5),
        R(498, 532, 26, 22),
        eaves(515, 44, 26, 6, 3),
    ]
    # Namsan and the N Seoul Tower on top of it
    mark += [
        ridge(rnd, 640, 770, [(640, 6), (690, 34), (710, 38), (730, 34), (770, 6)])
    ]
    mark += [
        taper(705, 5, 3.6, 86, 36),
        P((700, 80), (697, 84), (697, 88), (713, 88), (713, 84), (710, 80)),
        R(702, 708, 94, 88),
        mast(705, 0.8, 94, 112),
    ]
    # The Lotte World Tower, tapering to a fine point
    mark += [profile(1010, 128, 0, lambda t: 10 * (1 - t) ** 0.85 + 0.6)]
    return done(far, near, mark)


def tokyo():
    rnd = random.Random(321)
    far, near = town(
        "tokyo",
        rnd,
        left=(8, 22),
        mid=(28, 56),
        right=(8, 20),
        far_mid=(34, 62),
        roofs=False,
    )
    mark = []
    # Mount Fuji, far to the west
    far += [
        P(
            (150, 0),
            (230, 14),
            (290, 30),
            (318, 44),
            (330, 46),
            (342, 44),
            (370, 30),
            (430, 14),
            (510, 0),
        )
    ]
    # Tokyo Tower
    mark += lattice_tower(700, 30, 92)
    mark += [R(696, 704, 54, 50), R(697.5, 702.5, 76, 73)]
    # The Tokyo Skytree
    mark += [
        profile(970, 116, 0, lambda t: 9 * (1 - t) ** 1.3 + 1.6),
        R(965, 975, 74, 68),
        R(966.5, 973.5, 96, 92),
        mast(970, 1, 116, 130),
    ]
    mark += [R(1030, 1046, 72), R(1052, 1064, 64)]
    return done(far, near, mark)


def sapporo():
    rnd = random.Random(322)
    far, near = town(
        "sapporo", rnd, left=(6, 18), mid=(20, 44), right=(6, 16), pitched=True
    )
    mark = []
    # The mountains west of the city
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 30),
                (200, 44),
                (420, 38),
                (600, 48),
                (700, 40),
                (900, 34),
                (1150, 40),
                (1350, 32),
                (1600, 26),
            ],
            jag=1.8,
            step=4,
            city="sapporo",
        )
    ]
    # The Clock Tower: a wooden hall with a small belfry
    mark += [gable_house(560, 590, 14, 6), R(570, 580, 30, 18), pyramid(575, 12, 6, 30)]
    # The Sapporo TV Tower
    mark += lattice_tower(700, 22, 70) + [R(695, 705, 52, 46)]
    # JR Tower
    mark += [R(940, 956, 82), R(944, 952, 86, 82)]
    return done(far, near, mark)


def perth():
    rnd = random.Random(323)
    far, near = town(
        "perth", rnd, left=(6, 18), mid=(24, 50), right=(6, 16), roofs=False
    )
    mark = []
    # Kings Park's trees, high on the left
    for x in range(20, 640, 24):
        mark += [tree(x + rnd.uniform(-4, 4), rnd.uniform(7, 11), 0, rnd)]
    # The Bell Tower: a glass spire
    mark += [
        P((692, 0), (692, 20), (700, 54), (708, 20), (708, 0)),
        R(695, 705, 28, 18),
    ]
    # Elizabeth Quay's footbridge
    mark += [arch_band(726, 786, 4, 16, 1.4), R(722, 790, 5, 3)]
    # The towers on St Georges Terrace
    for x, h in ((900, 88), (918, 104), (936, 80), (956, 92), (976, 72), (994, 84)):
        mark += [R(x, x + 14, h)]
    return done(far, near, mark)


def adelaide():
    rnd = random.Random(324)
    far, near = town(
        "adelaide", rnd, left=(6, 16), mid=(20, 40), right=(6, 14), pitched=True
    )
    mark = []
    # The Mount Lofty Ranges
    far += [
        ridge(
            rnd,
            0,
            1600,
            [
                (0, 16),
                (300, 26),
                (640, 34),
                (900, 40),
                (1150, 34),
                (1400, 38),
                (1600, 24),
            ],
            jag=1.4,
            step=4,
            city="adelaide",
        )
    ]
    # St Peter's Cathedral: two spires
    mark += [
        gable_house(670, 730, 22, 10),
        R(670, 682, 46),
        spire(676, 12, 46, 60),
        R(718, 730, 46),
        spire(724, 12, 46, 60),
    ]
    # The city centre's towers
    mark += [R(930, 946, 72), R(952, 966, 62), R(976, 990, 68)]
    return done(far, near, mark)


def melbourne():
    rnd = random.Random(325)
    far, near = town(
        "melbourne",
        rnd,
        left=(8, 20),
        mid=(26, 54),
        right=(6, 18),
        far_mid=(34, 62),
        roofs=False,
    )
    mark = []
    # The Shrine of Remembrance: a stepped pyramid roof on a temple
    mark += [R(560, 610, 20), R(566, 604, 28, 20), pyramid(585, 40, 10, 28)]
    # Flinders Street Station: its dome and clock tower
    mark += [
        R(660, 720, 18),
        R(682, 698, 24, 18),
        dome(690, 8, 24, 1.1, 18),
        R(710, 718, 34, 18),
        pyramid(714, 10, 6, 34),
    ]
    # The Arts Centre's spire
    mark += [R(732, 748, 12), taper(740, 8, 0.6, 96, 12)]
    # The Eureka Tower and its gold crown
    mark += [R(936, 950, 108), R(936, 950, 116, 108)]
    # Australia 108, with its starburst
    mark += [R(1000, 1012, 124), P((1012, 80), (1018, 86), (1018, 92), (1012, 98))]
    return done(far, near, mark)


def brisbane():
    rnd = random.Random(326)
    far, near = town(
        "brisbane",
        rnd,
        left=(8, 20),
        mid=(26, 52),
        right=(6, 18),
        far_mid=(32, 58),
        roofs=False,
    )
    mark = []
    # The Wheel of Brisbane
    mark += ferris(700, 18, 22, n=16)
    # The towers of the CBD
    for x, h in ((850, 92), (866, 104), (884, 84), (900, 98)):
        mark += [R(x, x + 13, h)]
    # The Story Bridge: a cantilever truss across the river
    a, t1, t2, b = 940, 970, 1070, 1110
    top = [(a, 14), (t1, 44), (1020, 26), (t2, 44), (b, 14)]
    mark += [R(a, b, 14, 12)]
    for (x0, h0), (x1, h1) in zip(top, top[1:]):
        mark += [seg(x0, h0, x1, h1, 1.4)]
        for i in range(1, 6):
            t = i / 6
            x = x0 + (x1 - x0) * t
            mark += [seg(x, 13, x, h0 + (h1 - h0) * t, 0.6)]
    mark += [R(t1 - 2, t1 + 2, 46), R(t2 - 2, t2 + 2, 46)]
    for x in list(range(30, 640, 40)) + list(range(1170, 1600, 44)):
        mark += palm(x, rnd.uniform(18, 26), rnd)
    return done(far, near, mark)


def auckland():
    rnd = random.Random(327)
    far, near = town(
        "auckland", rnd, left=(6, 18), mid=(24, 48), right=(6, 16), pitched=False
    )
    mark = []
    # Rangitoto: the island volcano's gentle shield
    far += [
        P(
            (1180, 0),
            (1280, 16),
            (1360, 24),
            (1400, 26),
            (1440, 24),
            (1520, 16),
            (1600, 8),
            (1600, 0),
        )
    ]
    # Maungawhau, Mount Eden
    far += [ridge(rnd, 200, 520, [(200, 4), (330, 32), (390, 34), (520, 4)])]
    # The Sky Tower
    mark += tv_tower(700, 124, shaft=4, pod_at=0.6, pod_w=14, pod_h=10)
    # The Harbour Bridge: an arched truss over the main span
    mark += [R(940, 1130, 14, 12)]
    mark += [arch_band(1000, 1080, 14, 34, 2.2)]
    for i in range(1, 8):
        x = 1000 + 80 * i / 8
        mark += [seg(x, 13, x, 14 + 20 * 4 * (i / 8) * (1 - i / 8), 0.6)]
    for x in range(950, 1130, 16):
        if not 996 < x < 1084:
            mark += [R(x - 1, x + 1, 12)]
    return done(far, near, mark)


CITIES = {
    "dubai": dubai,
    "riyadh": riyadh,
    "telaviv": telaviv,
    "karachi": karachi,
    "mumbai": mumbai,
    "delhi": delhi,
    "bengaluru": bengaluru,
    "ahmedabad": ahmedabad,
    "kathmandu": kathmandu,
    "dhaka": dhaka,
    "bangkok": bangkok,
    "singapore": singapore,
    "kualalumpur": kualalumpur,
    "jakarta": jakarta,
    "manila": manila,
    "hongkong": hongkong,
    "shanghai": shanghai,
    "beijing": beijing,
    "taipei": taipei,
    "seoul": seoul,
    "tokyo": tokyo,
    "sapporo": sapporo,
    "perth": perth,
    "adelaide": adelaide,
    "melbourne": melbourne,
    "brisbane": brisbane,
    "auckland": auckland,
}
