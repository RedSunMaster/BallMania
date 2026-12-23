"""Lightning Rod's Clockwork Square (22 December 2026): a hill-top town square built as a bowl.

Designed from the rules only (docs/minigames/lightning-rod.md, "Clockwork Square"). The low ground is in the middle and
the high ground runs all the way round, so there is no single summit and everyone can see everyone:

  * square 0 m (pays nothing), then three terraces at 1.6, 3.2 and 4.8 m (pay 1, 2, 3). Each step can be jumped (a jump
    is 2.5 m); streets (STREETS) are ramps cut into the terrace above, for rolling up without a jump;
  * four clock towers on the rim (BP_MovingPlatform + SM_Square_Tower) rise and sink a quarter cycle apart. Up, a tower
    is the only place that pays 4, and the highest spot in town: the place to be struck keeps moving round the rim;
  * a parapet, then streets and houses outside the wall (scenery only).

Origin at the centre, square level z 0. Angles are Unreal degrees; FBX flips Y, so pt() mirrors Y for Blender.
Tools/lightning_square_build.py imports this file in the editor for `layout()` and `height_ue()`.
"""
import math
try:
    import bpy
except ImportError:
    bpy = None

WALL_R = 14.0                       # the invisible wall and the parapet's inner face
LEVELS = (0.0, 1.6, 3.2, 4.8)
COLS = 120                          # 3 degrees each
TOWER_AT, TOWER_R = 11.65, 2.3
TOWER_DEGS = (20.0, 110.0, 200.0, 290.0)
TOWER_LOW, TOWER_HIGH = 5.0, (7.55, 7.45, 7.7, 7.6)
RAMP = 2.2                          # length of a street's ramp: 36 degrees (a ball climbs up to 44)
# (step climbed 1..3, first column, columns wide)
STREETS = [(1, 18, 10), (1, 56, 10), (1, 99, 10), (2, 109, 5), (2, 40, 5), (2, 88, 5), (3, 20, 4), (3, 52, 4), (3, 78, 4), (3, 102, 4)]
CLOCK_Z, CLOCK_S = -1.08, 0.66        # clock centre below the tower top, and its size (1 = 0.92 m radius)
TRIM = 0.22                         # pale kerb along each terrace edge


def edge(k, deg):
    """Radius (m) of the wall up to level k (1..3): wobbly, so no two stretches of terrace are the same width."""
    t = math.radians(deg)
    if k == 1:
        return 3.6 + 0.3 * math.sin(3 * t + 1.0)
    if k == 2:
        return 6.8 + 0.35 * math.sin(2 * t + 0.5) + 0.15 * math.sin(5 * t)
    return 10.2 + 0.35 * math.sin(3 * t + 2.0)


def street_at(k, col):
    return any(s == k and c0 <= col % COLS < c0 + n for s, c0, n in STREETS)


def height(r, deg):
    """Ground height (m), towers left out."""
    col = int((deg % 360.0) / (360.0 / COLS))
    h = 0.0
    for k in (1, 2, 3):
        e = edge(k, deg)
        if r >= e:
            h = LEVELS[k]
            if street_at(k, col) and r < e + RAMP:
                h = LEVELS[k - 1] + (LEVELS[k] - LEVELS[k - 1]) * (r - e) / RAMP
    return h


def height_ue(x_cm, y_cm):
    return 100.0 * height(math.hypot(x_cm, y_cm) / 100.0, math.degrees(math.atan2(y_cm, x_cm)))


def layout():
    return {"towers": [(100 * TOWER_AT * math.cos(math.radians(a)), 100 * TOWER_AT * math.sin(math.radians(a)), 100 * h)
                       for a, h in zip(TOWER_DEGS, TOWER_HIGH)],
            "tower_low": 100 * TOWER_LOW, "wall_cm": 100 * WALL_R}


if bpy:
    import random
    from mathutils import Vector
    from kit_lib import Mesh, Asset

    KIT = "/Game/BallMania/Art/Stylised/Kit/MI_Kit_"
    COLOURS = {"Cobble": "SquareCobble", "CobbleLite": "SquareCobbleLite", "Pay1": "SquarePay1", "Pay2": "SquarePay2", "Pay3": "SquarePay3",
               "Wall": "SquareWall", "WallDark": "SquareWallDark", "Kerb": "SquareKerb", "Brass": "PropBrass", "Hill": "SquareHill",
               "Top": "SquareKerb", "Face": "PropWhite", "Hands": "PropBlack", "Lit": "PropWindowLit"}
    SLOT = {k: KIT + v for k, v in COLOURS.items()}
    # (linear colour, variation, glow, roughness): cool and dark at the bottom, warm at the top
    EXTRA_COLOURS = {
        "SquareCobble": ((0.13, 0.17, 0.28), 0.14, 0.0, 1.0), "SquareCobbleLite": ((0.19, 0.24, 0.37), 0.14, 0.0, 1.0),
        "SquarePay1": ((0.1, 0.42, 0.62), 0.1, 0.03, 1.0), "SquarePay2": ((0.42, 0.24, 0.68), 0.1, 0.03, 1.0),
        "SquarePay3": ((0.72, 0.13, 0.12), 0.1, 0.03, 1.0), "SquareWall": ((0.42, 0.38, 0.42), 0.18, 0.0, 1.0),
        "SquareWallDark": ((0.22, 0.2, 0.26), 0.18, 0.0, 1.0), "SquareKerb": ((0.7, 0.64, 0.56), 0.1, 0.0, 1.0),
        "SquareHill": ((0.07, 0.17, 0.13), 0.18, 0.0, 1.0),
    }

    def pt(r, deg, z):
        a = math.radians(deg)
        return (r * math.cos(a), -r * math.sin(a), z)

    UP = (0, 0, 1)

    def build_arena():
        m = Mesh("SM_Square_Arena", ["Cobble", "CobbleLite", "Pay1", "Pay2", "Pay3", "Wall", "WallDark", "Kerb", "Brass", "Hill"], seed=9)
        step = 360.0 / COLS
        tops = ["Cobble", "Pay1", "Pay2", "Pay3"]

        def sheet(r0, z0, r1, z1, d0, d1, slot):             # r0/r1 are functions of the angle
            m.one_sided([pt(r0(d0), d0, z0), pt(r1(d0), d0, z1), pt(r1(d1), d1, z1), pt(r0(d1), d1, z0)], slot, UP)

        for c in range(COLS):
            d0, d1 = c * step, (c + 1) * step
            mid = math.radians((d0 + d1) / 2)
            inward = (-math.cos(mid), math.sin(mid), 0)
            e = [None] + [lambda d, k=k: edge(k, d) for k in (1, 2, 3)] + [lambda d: WALL_R]
            # the square: two rings of cobbles in alternating wedges, like a clock face
            wedge = "CobbleLite" if (c // 10) % 2 else "Cobble"
            m.one_sided([pt(0, 0, 0), pt(1.7, d0, 0), pt(1.7, d1, 0)], "Cobble", UP)
            sheet(lambda d: 1.7, 0, e[1], 0, d0, d1, wedge)
            for k in (1, 2, 3):
                lo, hi = LEVELS[k - 1], LEVELS[k]
                if street_at(k, c):
                    sheet(e[k], lo, lambda d: edge(k, d) + RAMP, hi, d0, d1, "Kerb" if (c - next(c0 for s, c0, n in STREETS if s == k and c0 <= c < c0 + n)) in (0, next(n for s, c0, n in STREETS if s == k and c0 <= c < c0 + n) - 1) else "CobbleLite")
                    sheet(lambda d: edge(k, d) + RAMP, hi, e[k + 1], hi, d0, d1, tops[k])
                    for side, other in ((d0, c - 1), (d1, c + 1)):      # the cut sides of the street
                        if not street_at(k, other):
                            s = math.radians(side)
                            into = (-math.sin(s), -math.cos(s), 0) if side == d0 else (math.sin(s), math.cos(s), 0)
                            m.one_sided([pt(edge(k, side), side, lo), pt(edge(k, side) + RAMP, side, hi), pt(edge(k, side), side, hi)], "Wall", into)
                else:
                    foot = lo + 0.35
                    for za, zb, sl in ((lo, foot, "WallDark"), (foot, hi, "Wall")):
                        m.one_sided([pt(edge(k, d0), d0, za), pt(edge(k, d1), d1, za), pt(edge(k, d1), d1, zb), pt(edge(k, d0), d0, zb)], sl, inward)
                    sheet(e[k], hi, lambda d: edge(k, d) + TRIM, hi, d0, d1, "Kerb")
                    sheet(lambda d: edge(k, d) + TRIM, hi, e[k + 1], hi, d0, d1, tops[k])
            # parapet: merlons every other pair of columns
            top = LEVELS[3] + (0.95 if (c // 3) % 2 else 0.55)
            for ra, za, zb, n in ((WALL_R, LEVELS[3], top, inward), (WALL_R + 0.6, LEVELS[3], top, tuple(-v for v in inward))):
                m.one_sided([pt(ra, d0, za), pt(ra, d1, za), pt(ra, d1, zb), pt(ra, d0, zb)], "Wall", n)
            sheet(lambda d: WALL_R, top, lambda d: WALL_R + 0.6, top, d0, d1, "Kerb")
            if c % 3 == 0:
                for side in (d0,):
                    q = [pt(WALL_R, side, LEVELS[3] + 0.55), pt(WALL_R + 0.6, side, LEVELS[3] + 0.55), pt(WALL_R + 0.6, side, LEVELS[3] + 0.95), pt(WALL_R, side, LEVELS[3] + 0.95)]
                    s = math.radians(side)
                    n = (-math.sin(s), -math.cos(s), 0)
                    m.one_sided(q, "Wall", n if not (c // 3) % 2 else tuple(-v for v in n))
        # clock numerals and a brass ring on the square, flat on the ground
        for i in range(60):
            d0, d1 = i * 6.0, i * 6.0 + 6.0
            sheet(lambda d: 1.62, 0.012, lambda d: 1.72, 0.012, d0, d1, "Brass")
        for i in range(12):
            w = 3.4 if i % 3 == 0 else 1.6
            sheet(lambda d: 2.3 if i % 3 == 0 else 2.6, 0.012, lambda d: 3.0, 0.012, i * 30 - w, i * 30 + w, "Brass")
        # outside the wall: a paved ring for the houses, then the dark hillside falling away
        rnd = random.Random(4)
        rows, N = [], 30
        for r, z, j in ((WALL_R + 0.6, 4.8, 0), (25.0, 4.8, 0), (31.0, 3.2, 0.8), (42.0, -4.0, 1.6), (62.0, -18.0, 2.5), (90.0, -44.0, 3.0)):
            rows.append([pt(r + (rnd.uniform(-j, j)), i * 360.0 / N, z + rnd.uniform(-j, j) * 0.6) for i in range(N)])
        for a, (r0, r1) in enumerate(zip(rows, rows[1:])):
            for i in range(N):
                q = (i + 1) % N
                sl = "Cobble" if a == 0 else "Hill"
                m.one_sided([r0[i], r1[i], r1[q]], sl, UP)
                m.one_sided([r0[i], r1[q], r0[q]], sl, UP)
        return [m.finish(recalc=False)]

    def build_tower():
        """Origin on the walking surface. Goes 8.6 m down, so its foot never leaves the ground."""
        m = Mesh("SM_Square_Tower", ["Top", "Brass", "Wall", "WallDark", "Kerb", "Face", "Hands"], seed=5)
        N = 24
        ring = lambda r, z: [(r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z) for i in range(N)]
        R = TOWER_R
        rings = [(R - 0.18, 0.0), (R, 0.0), (R, -0.3), (R - 0.12, -0.42), (R - 0.12, -2.35), (R, -2.45), (R, -2.7), (R - 0.12, -2.8), (R - 0.12, -8.6)]
        slots = ["Brass", "Brass", "Brass", "Wall", "Kerb", "Kerb", "Kerb", "WallDark"]
        m.one_sided(ring(*rings[0]), "Top", UP)
        for (ra, za), (rb, zb), sl in zip(rings, rings[1:], slots):
            a, b = ring(ra, za), ring(rb, zb)
            for i in range(N):
                q = (i + 1) % N
                mid = Vector(a[i]) + Vector(a[q])
                n = UP if abs(za - zb) < 1e-6 else (mid.x, mid.y, 0)
                m.one_sided([a[i], a[q], b[q], b[i]], sl, n)
        for k in range(1):      # one clock, facing the square (+X). It must fit between the rim and the purple terrace with the tower down
            a = math.pi / 2 * k
            out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            at = lambda u, v, d: tuple(out * (R - 0.12 + d) + side * u * CLOCK_S + Vector((0, 0, CLOCK_Z + v * CLOCK_S)))
            disc = lambda r, d, sl: m.one_sided([at(r * math.cos(t * math.pi / 8), r * math.sin(t * math.pi / 8), d) for t in range(16)], sl, out)
            disc(0.92, 0.05, "Brass")
            disc(0.78, 0.08, "Face")
            for ang, ln, w in ((62, 0.6, 0.05), (150, 0.42, 0.07)):
                c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                m.one_sided([at(-s * w, c * w, 0.1), at(s * w, -c * w, 0.1), at(c * ln + s * w, s * ln - c * w, 0.1), at(c * ln - s * w, s * ln + c * w, 0.1)], "Hands", out)
            for t in range(12):
                c, s = math.cos(t * math.pi / 6), math.sin(t * math.pi / 6)
                m.one_sided([at(c * .62 - s * .03, s * .62 + c * .03, .1), at(c * .62 + s * .03, s * .62 - c * .03, .1), at(c * .72 + s * .03, s * .72 - c * .03, .1), at(c * .72 - s * .03, s * .72 + c * .03, .1)], "Hands", out)
        return [m.finish(recalc=False)]

    pick = lambda *names: {n: SLOT[n] for n in names}
    ASSETS = [Asset("SM_Square_Arena", build_arena, pick("Cobble", "CobbleLite", "Pay1", "Pay2", "Pay3", "Wall", "WallDark", "Kerb", "Brass", "Hill")),
              Asset("SM_Square_Tower", build_tower, pick("Top", "Brass", "Wall", "WallDark", "Kerb", "Face", "Hands"))]
    NO_COLLISION = []
    COMPLEX = ["SM_Square_Arena", "SM_Square_Tower"]
