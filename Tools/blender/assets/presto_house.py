"""Hey Presto's theatre round the stage: curtains, swags, columns, header, walls, balconies and seats.

Same space, sizes and helpers as presto_stage.py (metres, y negative toward the audience, z from the stage top).
All scenery, no collision. The shell's faces look inward only, so a camera outside a wall sees through it.
SM_Presto_Drape_L and _R, and Balcony_L and _R, are mirror pairs: _R is at positive x, screen LEFT in the game.
"""
import math
from mathutils import Vector
from presto_stage import (Geo, asset, offset, tri2, ring, KIT, HOUSE, HALF, LAY)

EXTRA_COLOURS = {
    "PrestoVelvet": ((0.42, 0.012, 0.016), 0.05, 0.05, 0.95),
    "PrestoVelvetDark": ((0.30, 0.008, 0.013), 0.05, 0.05, 0.95),
    "PrestoTie": ((0.72, 0.36, 0.045), 0.03, 0.05, 0.6),
    "PrestoStone": ((0.17, 0.135, 0.145), 0.10, 0.0, 1.0),
    "PrestoStoneDark": ((0.105, 0.083, 0.095), 0.10, 0.0, 1.0),
    "PrestoCapital": ((0.42, 0.25, 0.075), 0.06, 0.0, 0.7),
    "PrestoWall": ((0.022, 0.024, 0.075), 0.12, 0.25, 1.0),
    "PrestoParapet": ((0.17, 0.15, 0.30), 0.08, 0.10, 0.9),
    "PrestoWallLight": ((0.026, 0.028, 0.085), 0.12, 0.25, 1.0),
    "PrestoCarpet": ((0.105, 0.014, 0.034), 0.16, 0.12, 1.0),
    "PrestoCeiling": ((0.012, 0.012, 0.035), 0.08, 0.2, 1.0),
    "PrestoTrim": ((0.21, 0.115, 0.062), 0.08, 0.0, 0.9),
    "PrestoSeatWood": ((0.14, 0.075, 0.045), 0.08, 0.05, 0.9),
    "PrestoCushion": ((0.16, 0.018, 0.035), 0.05, 0.08, 1.0),
}
NO_COLLISION = ["SM_Presto_Backdrop", "SM_Presto_Drape_L", "SM_Presto_Drape_R", "SM_Presto_Swags", "SM_Presto_Column",
                "SM_Presto_Header", "SM_Presto_Shell", "SM_Presto_Balcony_L", "SM_Presto_Balcony_R",
                "SM_Presto_Pillar", "SM_Presto_Balustrade", "SM_Presto_SeatRow"]
ASSETS = []

# TUNE
OPEN_W = 11.7           # half the opening between the columns
WALL_Y = 9.4            # back wall
PARAPET = [(13.7, 8.3), (15.2, 6.1), (17.9, 4.7), (21.6, 4.0), (26.4, 1.2)]    # balcony front, seen from above
BALC_Z = 3.1            # balcony floor


# ---- cloth --------------------------------------------------------------------------------------------------------
def folds(g, x0, x1, pitch, depth, y):
    """Points across a hanging curtain: (0..1 along it, how far it comes forward)."""
    n = max(2, round((x1 - x0) / pitch))
    out = []
    for i in range(n):
        a, b = i / n, (i + 1) / n
        w = b - a
        d = depth * g.rnd.uniform(0.75, 1.15)
        out += [(a, 0), (a + w * g.rnd.uniform(.14, .22), d), (a + w * g.rnd.uniform(.52, .62), d * .92), (a + w * .74, 0)]
    return out + [(1, 0)]


VELVET = dict(Velvet="PrestoVelvet", Shade="PrestoVelvetDark")


def fold_slot(i):
    return "Shade" if i % 4 in (2, 3) else "Velvet"


@asset(ASSETS, "Backdrop", VELVET)
def backdrop(g):
    """Two closed curtains that meet in the middle. 24 m wide, 8 m tall. Origin on the floor, middle; faces -y."""
    for side in (-1, 1):
        a, b = (-12, 0.12) if side < 0 else (0.0, 12)
        y = 0.0 if side < 0 else 0.16
        prof = folds(g, a, b, 1.12, 0.36, y)
        rows = []
        for z in (0.02, 1.3, 4.6, 8.0):
            k = {0.02: 1.15, 1.3: 1.0, 4.6: .9, 8.0: .75}[z]
            rows.append([(a + (b - a) * t + (0.05 if z in (1.3, 4.6) and 0 < t < 1 else 0) * g.rnd.uniform(-1, 1), y - d * k, z) for t, d in prof])
        g.sheet(rows, "Velvet", (0, -1, 0), lambda r, i: fold_slot(i))


def drape(s):
    def make(g):
        """Side curtain pulled back to the column with a gold tie. Origin on the floor at the stage's middle line."""
        levels = [  # height, inner edge, outer edge, depth of the folds, bow forward
            (7.8, 7.5, 11.9, .34, 0), (6.6, 7.6, 11.9, .36, .05), (5.6, 7.9, 11.85, .38, .12), (4.75, 8.5, 11.8, .36, .2),
            (4.0, 9.35, 11.75, .32, .28), (3.35, 10.05, 11.7, .24, .3), (3.0, 10.3, 11.7, .2, .3), (2.6, 10.2, 11.7, .22, .28),
            (1.7, 9.85, 11.75, .3, .2), (0.02, 9.35, 11.85, .38, .12)]
        prof = folds(g, 0, 1, 1 / 8, 1, 0)
        rows = [[(s * (a + (b - a) * t), -bow * (1 - (2 * t - 1) ** 2) - d * f, z) for t, f in prof] for z, a, b, d, bow in levels[::-1]]
        g.sheet(rows, "Velvet", (0, -1, 0), lambda r, i: fold_slot(i))
        for r, q in zip(rows, rows[1:]):        # close the free edge, which can be seen from the middle of the stage
            g.add([r[0], q[0], (q[0][0] + s * .12, 0.2, q[0][2]), (r[0][0] + s * .12, 0.2, r[0][2])], "Shade", (-s, -.3, 0))
        band = lambda z, k: [(s * (11.0 + 0.84 * k * math.cos(a)), -0.18 + 0.52 * k * math.sin(a), z + 0.09 * math.cos(a))
                             for a in (math.tau * i / 10 for i in range(10))]
        g.loft([band(2.78, .97), band(2.82, 1.04), band(3.14, 1.04), band(3.18, .97)], "Tie")
    return make


asset(ASSETS, "Drape_L", dict(VELVET, Tie="PrestoTie"))(drape(-1))
asset(ASSETS, "Drape_R", dict(VELVET, Tie="PrestoTie"))(drape(1))


@asset(ASSETS, "Swags", VELVET)
def swags(g):
    """Three deep swags with pleated tails between them. Origin at stage level, middle; hangs from 7.7 m."""
    top, w, n = 7.7, 2 * OPEN_W / 3, 10

    def swag(cx, y, seed):
        cols = [2 * i / n - 1 for i in range(n + 1)]
        # (share of the drop, how far forward) for each lip and valley of the four rolls
        prof = [(0, 0.10), (.20, .62), (.30, .30), (.46, .78), (.56, .44), (.70, .90), (.79, .56), (.95, .98), (1.0, .60)]
        rows = []
        for v, f in prof:
            row = []
            for u in cols:
                hang = (1 - abs(u) ** 1.9)
                z = top - v * (1.05 + 1.95 * hang) + (.05 if v == 1.0 and f < .5 else 0)
                row.append((cx + u * w / 2 * 1.03, y - f * (.35 + .65 * hang) - .12 * hang, z))
            rows.append(row)
        g.sheet(rows, "Velvet", (0, -1, 0.05), lambda r, i: "Shade" if r in (1, 3, 5, 7) else "Velvet")

    swag(-w, 0, 1)
    swag(w, 0, 2)
    swag(0, -0.14, 3)
    for cx in (-w / 2, w / 2):                  # pleated tails
        k = 6
        rows = []
        for t in (0, 1):
            row = []
            for i in range(2 * k + 1):
                u = i / k - 1
                z = top - (0.6 if t == 0 else 2.35 - 1.05 * abs(u))
                row.append((cx + u * (.5 + .42 * t), -0.62 - (.2 if i % 2 else 0) - .15 * t, z))
            rows.append(row)
        g.sheet(rows, "Velvet", (0, -1, 0), lambda r, i: "Shade" if i % 2 else "Velvet")


# ---- proscenium ---------------------------------------------------------------------------------------------------
def square(cx, cy, hx, hy, z, c=0.12):
    return [(cx + sx * (hx - (c if i else 0)), cy + sy * (hy - (0 if i else c)), z)
            for sx, sy, order in ((1, 1, (0, 1)), (-1, 1, (1, 0)), (-1, -1, (0, 1)), (1, -1, (1, 0))) for i in order]


@asset(ASSETS, "Column", dict(Stone="PrestoStone", Shade="PrestoStoneDark", Gold="PrestoCapital"))
def column(g):
    """Square stone column with a sunk panel, gold foot and gold capital. 7.75 m. Origin at the foot's middle."""
    def stack(levels, slot):
        g.loft([square(0, 0, h, h, z, .14) for h, z in levels], slot, caps=(False, True))
    stack([(1.34, 0), (1.34, .42), (1.22, .5), (1.22, .78), (1.12, .9), (1.12, 1.0)], "Gold")
    a, b, z0, z1 = 1.02, .94, 1.0, 5.4
    g.loft([square(0, 0, a, a, z0, .16), square(0, 0, b, b, z1, .16)], "Stone", caps=(False, False))
    for ang in (-90, 0, 180):                   # sunk panels: a raised frame round them reads the same and stays closed
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        def P(u, z, d):
            r = a + (b - a) * (z - z0) / (z1 - z0) + d
            return (c * r - s * u, s * r + c * u, z)
        look = (c, s, 0)
        O, I = (.70, z0 + .28, z1 - .28), (.48, z0 + .62, z1 - .72)
        q = lambda e, d: [P(-e[0], e[1], d), P(e[0], e[1], d), P(e[0], e[2], d), P(-e[0], e[2], d)]
        out, mid, inn = q(O, 0), q(O, .09), q(I, .09)
        low = q((I[0] - .07, I[1] + .1, I[2] - .1), .012)
        for i in range(4):
            j = (i + 1) % 4
            side = (Vector(out[i]) + Vector(out[j])) / 2 - sum((Vector(p) for p in out), Vector()) / 4
            g.add([out[i], out[j], mid[j], mid[i]], "Stone", side)
            g.add([mid[i], mid[j], inn[j], inn[i]], "Stone", look)
            g.add([inn[i], inn[j], low[j], low[i]], "Shade", look)
        g.add(low, "Shade", look)
    stack([(.94, 5.4), (1.06, 5.45), (1.06, 5.67), (1.0, 5.75), (1.12, 6.0), (1.12, 6.2), (1.24, 6.33), (1.42, 6.7), (1.42, 6.95),
           (1.3, 7.05), (1.56, 7.4), (1.56, 7.75)], "Gold")


@asset(ASSETS, "Header", dict(Stone="PrestoStoneDark", Gold="PrestoCapital"))
def header(g):
    """Beam across the two columns with a gold cornice and a star boss. 29 m wide. Origin at stage level, middle."""
    for z, h, d, slot in ((8.0, .5, 2.5, "Gold"), (8.95, 1.4, 2.2, "Stone"), (9.9, .5, 2.8, "Gold"), (10.35, .4, 3.2, "Gold")):
        g.box((0, 0, z), (29, d, h), slot, .1)
    star = [(math.sin(math.tau * i / 10) * (1.25 if i % 2 == 0 else .55), 9.05 + math.cos(math.tau * i / 10) * (1.25 if i % 2 == 0 else .55)) for i in range(10)]
    mid = (0, -1.62, 9.05)
    for a, b in zip(star, star[1:] + star[:1]):
        g.add([(a[0], -1.24, a[1]), (b[0], -1.24, b[1]), mid], "Gold", (0, -1, 0))


# ---- house --------------------------------------------------------------------------------------------------------
PLAN = [(-26.5, WALL_Y), (26.5, WALL_Y), (26.5, -20), (17, -46), (-17, -46), (-26.5, -20)]


@asset(ASSETS, "Shell", dict(Wall="PrestoWall", Light="PrestoWallLight", Carpet="PrestoCarpet", Ceiling="PrestoCeiling",
                             Stone="PrestoStoneDark"))
def shell(g):
    """Walls, carpet and dark ceiling as one closed room, seen from inside only."""
    top = LAY["clear_height"]["house_ceiling_z"] / 100
    heights = [HOUSE, 2.4, 7.0, 12.5, 20.0, 29.0, top]
    for a, b in zip(PLAN, PLAN[1:] + PLAN[:1]):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        inn = Vector((d.y, -d.x))                       # PLAN runs clockwise seen from above
        n = max(3, round((b - a).length / 4.6))
        rows = []
        for k, z in enumerate(heights):
            row = []
            for i in range(n + 1):
                edge = i in (0, n)
                j = 0 if edge else g.rnd.uniform(0, .55)
                p = a.lerp(b, (i + (0 if edge else g.rnd.uniform(-.2, .2))) / n) + inn * j
                row.append((p.x, p.y, z + (0 if k in (0, len(heights) - 1) or edge else g.rnd.uniform(-.7, .7))))
            rows.append(row)
        for r, s in zip(rows, rows[1:]):
            for i in range(n):
                q = [r[i], r[i + 1], s[i + 1], s[i]]
                t = ([q[0], q[1], q[2]], [q[0], q[2], q[3]]) if g.rnd.random() < .5 else ([q[0], q[1], q[3]], [q[1], q[2], q[3]])
                for f in t:
                    g.add(f, "Light" if g.rnd.random() < .3 else "Wall", (inn.x, inn.y, 0))
    for t in tri2(PLAN):
        g.add([(x, y, HOUSE) for x, y in t], "Carpet", (0, 0, 1))
        g.add([(x, y, top) for x, y in t], "Ceiling", (0, 0, -1))
    for x, y in ((19.6, WALL_Y), (-19.6, WALL_Y), (26.4, -6), (-26.4, -6), (26.4, -19), (-26.4, -19)):      # wall columns
        g.loft([ring(8, r, z, (x, y), math.pi / 8) for r, z in ((1.15, HOUSE), (1.15, HOUSE + .5), (.85, HOUSE + .8), (.75, 13.5), (1.1, 14.3), (1.1, 14.9))],
               "Stone", caps=(False, True))
    for s in (-1, 1):                                   # the stage's own side wall, below the boards
        g.add([(s * HALF, -4, HOUSE), (s * HALF, WALL_Y, HOUSE), (s * HALF, WALL_Y, -.002), (s * HALF, -4, -.002)], "Stone", (s, 0, 0))


def balcony(s):
    def make(g):
        """Angled side balcony with a panelled front, two stepped tiers and a dark underside. Origin at the stage's middle."""
        line = [(s * x, y) for x, y in PARAPET]
        if s < 0:
            line = line[::-1]                           # keep the stage on the right of travel
        right = offset(line, 1, closed=False)
        d = 1 if (Vector(right[2]) - Vector((0, 0))).length < Vector(line[2]).length else -1
        out = lambda k: offset(line, d * k, closed=False)       # k > 0 is toward the stage
        z = BALC_Z
        sec = [(-7, z + 1.0), (-7, z + .9), (-2.7, z + .9), (-2.7, z + .45), (-1.35, z + .45), (-1.35, z), (-.32, z), (-.32, z + .92), (-.38, z + .98), (-.38, z + 1.16),
               (.12, z + 1.16), (.17, z + 1.08), (.17, z + .92), (.02, z + .84), (-.03, z + .1), (.1, z - .04), (.1, z - .34), (0, z - .42), (-7, z - .42)]
        slots = ["Floor", "Floor", "Floor", "Floor", "Floor", "Rail", "Trim", "Trim", "Trim", "Trim", "Trim", "Trim", "Rail", "Trim", "Trim", "Trim", "Under", ]
        for (a, b), slot in zip(zip(sec[1:], sec[2:]), slots):
            la, lb = out(a[0]), out(b[0])
            for i in range(len(line) - 1):
                e = Vector(line[i + 1]) - Vector(line[i])
                ac = Vector((e.y, -e.x)).normalized() * d
                t, h = b[0] - a[0], b[1] - a[1]
                look = Vector((ac.x * -h, ac.y * -h, t))
                g.add([(*la[i], a[1]), (*la[i + 1], a[1]), (*lb[i + 1], b[1]), (*lb[i], b[1])], slot, look if t or h < 0 else look)
        for i in (0, len(line) - 1):                    # end by the column
            if abs(line[i][0]) < 15:
                for t in tri2(sec[5:18]):
                    g.add([(*out(k)[i], h) for k, h in t], "Rail", (-s, 0, 0))
        for i, (a, b) in enumerate(zip(out(.05), out(.05)[1:])):    # uprights on the panelled front
            for t in ((0.0, .5) if i else (.5,)):
                p = Vector(a).lerp(Vector(b), t)
                e = (Vector(b) - Vector(a)).normalized()
                from mathutils import Matrix
                g.box((p.x, p.y, z + .47), (.3, .16, .86), "Trim", .04, Matrix.Rotation(math.atan2(e.y, e.x), 3, "Z"))
    return make


BALC = dict(Rail="PrestoParapet", Trim="PrestoTrim", Floor="PrestoCarpet", Under="PrestoCeiling")
asset(ASSETS, "Balcony_L", BALC)(balcony(-1))
asset(ASSETS, "Balcony_R", BALC)(balcony(1))


@asset(ASSETS, "Pillar", dict(Stone="PrestoStoneDark", Trim="PrestoTrim"))
def pillar(g):
    """Square post that holds up a balcony. Origin at its foot on the house floor."""
    h = BALC_Z - .42 - HOUSE
    g.loft([square(0, 0, r, r, z, .06) for r, z in ((.5, 0), (.5, .3), (.36, .42))], "Trim", caps=(False, True))
    g.loft([square(0, 0, r, r, z, .08) for r, z in ((.33, .4), (.29, h - .5))], "Stone", caps=(False, False))
    g.loft([square(0, 0, r, r, z, .06) for r, z in ((.3, h - .52), (.4, h - .38), (.4, h - .22), (.52, h - .1), (.52, h))], "Trim", caps=(True, True))


@asset(ASSETS, "Balustrade", dict(Stone="PrestoStoneDark", Trim="PrestoTrim"))
def balustrade(g):
    """3 m of stage-side railing along x with a post at the origin end. 1.1 m tall."""
    g.box((0, 0, .6), (.4, .4, 1.2), "Stone", .05)
    g.box((0, 0, 1.26), (.52, .52, .16), "Trim", .05)
    g.box((1.5, 0, .1), (2.7, .24, .16), "Trim", .03)
    g.box((1.5, 0, 1.02), (2.7, .3, .16), "Trim", .04)
    for i in range(6):
        g.loft([ring(6, r, z, (.42 + i * .43, 0)) for r, z in ((.07, .17), (.12, .4), (.06, .66), (.08, .95))], "Stone", caps=(False, False))


@asset(ASSETS, "SeatRow", dict(Wood="PrestoSeatWood", Cushion="PrestoCushion"))
def seat_row(g):
    """Four theatre seats, 4.8 m, facing +y. Origin on the floor, middle."""
    from mathutils import Matrix
    lean = Matrix.Rotation(math.radians(9), 3, "X")
    for i in range(4):
        x = (i - 1.5) * 1.2
        half = [(.0, .0), (.47, .0), (.5, .15), (.5, .92), (.4, 1.08), (.0, 1.13)]
        o = half + [(-u, v) for u, v in half[::-1] if u]
        o = [p for j, p in enumerate(o) if p != (.0, .0) or j == 0]
        for k, t0, t1, slot in ((1.0, 0, -.12, "Wood"), (.86, .12, 0, "Cushion")):
            P = lambda p, t, k=k: Vector((x, -.42, .5)) + lean @ Vector((p[0] * k, t, (p[1] - .55) * k + .55))
            g.loft([[P(p, t1) for p in o], [P(p, t0) for p in o]], slot)
        g.box((x, .04, .52), (.96, .84, .2), "Cushion", .06)
        g.box((x, .02, .36), (.9, .8, .14), "Wood", .03)
    for i in range(5):
        x = (i - 2) * 1.2
        g.box((x, .02, .84), (.18, .9, .1), "Wood", .03)
        g.box((x, .04, .4), (.12, .6, .8), "Wood", .02)
