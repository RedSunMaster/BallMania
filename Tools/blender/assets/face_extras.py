"""Face extras: glasses, noses, beards and scarves worn on a ball's face. 1 unit = 1 m.

  * SM_Extra_<Name>  made for the 0.25 m radius ball; origin at the BALL'S CENTRE, forward +X, up +Z, like the hats.
                     Slot "Tint" is recoloured at run time with the player's trim colour.

The face underneath is a thin shell at radius 0.254 with eyes at azimuth +-20, elevation +10 and a mouth at elevation -20, so
nothing here comes closer than R0 and only the goggles, hearts, pixel shades and eyepatch cover an eye.
ASSETS order is the menu order and saved looks store the index: only ever append. No collision: these are cosmetic.
"""
import math
from mathutils import Vector
from kit_lib import *
from hats import blob, mi, TINT

R0 = 0.259                 # just clear of the face shell
EYE_AZ, EYE_EL = 20, 10
MOUTH_EL = -20


# ---------------------------------------------------------------- helpers

def sph(az, el, r=R0):
    a, e = math.radians(az), math.radians(el)
    return Vector((r * math.cos(e) * math.cos(a), r * math.cos(e) * math.sin(a), r * math.sin(e)))


def on(az, el, roll=0.0, curved=False):
    """f(u, v, h): a drawing board touching the ball at (az, el). u = the viewer's right, v = up, h = distance from the ball's
    centre. Flat like a lens, or curved to follow the ball like a sticker."""
    n = sph(az, el, 1.0)
    u0 = Vector((-math.sin(math.radians(az)), math.cos(math.radians(az)), 0))
    v0 = n.cross(u0)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))

    def f(u, v, h):
        u, v = u * c - v * s, u * s + v * c
        return (n * R0 + u0 * u + v0 * v).normalized() * h if curved else n * h + u0 * u + v0 * v
    return f


def ngon(n, r, rv=None, rot=0.0):
    return [(r * math.cos(2 * math.pi * k / n + math.radians(rot)), (rv or r) * math.sin(2 * math.pi * k / n + math.radians(rot)))
            for k in range(n)]


def scaled(outline, k):
    return [(u * k, v * k) for u, v in outline]


def heart(s, n=16):
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        out.append((s * math.sin(t) ** 3, s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2) / 16))
    return out


def rounded(w, h, c, two=False):
    """Half width, half height, corner cut; `two` gives a corner two cuts."""
    k = c * 0.3
    q = [(w, h - c), (w - k, h - k), (w - c, h)] if two else [(w, h - c), (w - c, h)]
    return q + [(-u, v) for u, v in q[::-1]] + [(-u, -v) for u, v in q] + [(u, -v) for u, v in q[::-1]]


def pad(m, f, outline, h0, h1, slot, side=None):
    """A plate cut to `outline` (convex) on a board."""
    lo, hi = (add_ring(m, [f(u, v, h) for u, v in outline]) for h in (h0, h1))
    cap(m, lo, side or slot, up=False)
    bridge(m, lo, hi, side or slot)
    cap(m, hi, slot)


def turned(m, f, outline, levels, tip, back=0.258):
    """A solid built up on a board from one outline: levels = [(scale, h, slot of the band up to here)], closed by a fan to `tip` = (h, slot)."""
    prev = add_ring(m, [f(u, v, back) for u, v in scaled(outline, levels[0][0])])
    cap(m, prev, levels[0][2], up=False, fill=True)
    for k, h, slot in levels:
        cur = add_ring(m, [f(u, v, h) for u, v in scaled(outline, k)])
        bridge(m, prev, cur, slot)
        prev = cur
    mid = m.bm.verts.new(f(0, 0, tip[0]))
    for i in range(len(prev)):
        m.face((prev[i], prev[(i + 1) % len(prev)], mid), tip[1])


def rim(m, f, outer, inner, h0, h1, slot, inner_slot=None, h_in=None):
    """A frame round a hole: `outer` and `inner` are outlines of equal length."""
    h_in = h_in or h1
    loops = [add_ring(m, [f(u, v, h) for u, v in o]) for o, h in ((outer, h0), (outer, h1), (inner, h_in), (inner, h0))]
    for i, sl in enumerate((slot, slot, inner_slot or slot, slot)):
        bridge(m, loops[i], loops[(i + 1) % 4], sl)


def glint(m, f, u, v, h, size, slot="Shine"):
    """Two slanted strokes, the cartoon mark for glass."""
    for du, w in ((0.0, 0.0065), (0.016, 0.003)):
        o = [(u + du * size - w * size + s * 0.35 * size, v + s * size - 0.25 * du * size) for s in (-0.016, 0.016)]
        o = [o[0], (o[0][0] + 2 * w * size, o[0][1]), (o[1][0] + 2 * w * size, o[1][1]), o[1]]
        pad(m, f, o, h, h + 0.003, slot)


def sweep(m, path, w, t, slot, closed=False, up=None):
    """A strap along a path: `w` wide across it and `t` thick away from the ball (numbers, or lists per point).
    `slot` may be a list that repeats along the strap. `up` fixes the thickness direction for straps that leave the ball."""
    path, n = [Vector(p) for p in path], len(path)
    at = lambda v, i: v[i] if isinstance(v, (list, tuple)) else v
    loops = []
    for i, p in enumerate(path):
        a, b = (path[i - 1], path[(i + 1) % n]) if closed else (path[max(i - 1, 0)], path[min(i + 1, n - 1)])
        d = (b - a).normalized()
        side = (Vector(up) if up else p).cross(d).normalized()
        out = d.cross(side)
        ww, tt = at(w, i) / 2, at(t, i)
        loops.append(add_ring(m, [p - side * ww, p + side * ww, p + side * ww * 0.86 + out * tt, p - side * ww * 0.86 + out * tt]))
    pick = lambda i: slot[i % len(slot)] if isinstance(slot, (list, tuple)) else slot
    for i in range(n if closed else n - 1):
        bridge(m, loops[i], loops[(i + 1) % n], pick(i))
    if not closed:
        cap(m, loops[0], pick(0), up=False)
        cap(m, loops[-1], pick(n - 2))


def pipe(m, path, radii, slot, n=6, flat=1.0, end_slot=None):
    """A tapering tube like hats.tube, whose section turns smoothly on bends and can be squashed (`flat`) in height."""
    path, loops, side = [Vector(p) for p in path], [], None
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = (side - d * side.dot(d)).normalized() if side else d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
        top = side.cross(d)
        loops.append(add_ring(m, [p + (side * math.cos(2 * math.pi * (k + .5) / n) + top * flat * math.sin(2 * math.pi * (k + .5) / n)) * radii[i]
                                  for k in range(n)]))
    pick = lambda i: slot[i % len(slot)] if isinstance(slot, (list, tuple)) else slot
    cap(m, loops[0], pick(0), up=False)
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], pick(i))
    cap(m, loops[-1], end_slot or pick(len(loops) - 2))


def arc(az0, az1, el, n, r=R0):
    """Points round the ball; `el` is a number or a function of azimuth."""
    azs = [az0 + (az1 - az0) * k / (n - 1) for k in range(n)]
    return [sph(a, el(a) if callable(el) else el, r) for a in azs]


def shell(m, azs, top, bot, r, t, slot, rows=2, bow=None):
    """Cloth or hair wrapped round the ball: a closed sheet between two edges given as elevation(az).
    `r(az, s)` is the inside radius, s = 0 at the top edge and 1 at the bottom; t is the thickness."""
    grid = [[[m.bm.verts.new(sph(a, top(a) + (bot(a) - top(a)) * j / rows, r(a, j / rows) + (t if side else 0))) for j in range(rows + 1)]
             for a in azs] for side in (0, 1)]
    n = len(azs)
    pick = lambda j: slot[j] if isinstance(slot, (list, tuple)) else slot
    for i in range(n - 1):
        for j in range(rows):
            for g in grid:
                m.face((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]), pick(j))
        for j in (0, rows):
            m.face((grid[0][i][j], grid[0][i + 1][j], grid[1][i + 1][j], grid[1][i][j]), pick(min(j, rows - 1)))
    for i in (0, n - 1):
        for j in range(rows):
            m.face((grid[0][i][j], grid[0][i][j + 1], grid[1][i][j + 1], grid[1][i][j]), pick(j))


def arms(m, slot, el, u, h=0.262, w=0.021, back=108):
    """Glasses' side arms: from the hinge at board distance `u` outside each eye, along the ball, with a hook behind the 'ear'."""
    for s in (1, -1):
        hinge = on(s * EYE_AZ, EYE_EL)(s * u, 0, h)
        a0 = abs(math.degrees(math.atan2(hinge.y, hinge.x))) + 14
        path = [hinge] + [sph(s * (a0 + (back - a0) * k / 3), el, 0.263) for k in range(4)] + [sph(s * (back + 9), el - 9, 0.262)]
        sweep(m, path, w, 0.011, slot)


# ---------------------------------------------------------------- eyewear

def build_specs():
    m = Mesh("SM_Extra_Specs", ["Tint", "Shine"], seed=1)
    for s in (1, -1):
        f = on(s * EYE_AZ, EYE_EL)
        rim(m, f, ngon(14, 0.073), ngon(14, 0.053), 0.258, 0.276, "Tint")
        glint(m, f, -0.034, 0.024, 0.266, 0.6)
    a, b = on(EYE_AZ, EYE_EL)(-0.058, 0.012, 0.267), on(-EYE_AZ, EYE_EL)(0.058, 0.012, 0.267)
    pipe(m, [a, (a + b) / 2 + Vector((0.008, 0, 0.012)), b], [0.0095] * 3, "Tint", n=5)
    arms(m, "Tint", 12, 0.062)
    return [m.finish()]


def build_hearts():
    m = Mesh("SM_Extra_Hearts", ["Tint", "Lens", "Shine"], seed=2)
    for s in (1, -1):
        f = on(s * 21.5, EYE_EL - 3, roll=-s * 10)               # low and wide enough to hide the tallest eyes
        turned(m, f, heart(0.1), [(1, 0.279, "Tint"), (0.79, 0.279, "Tint"), (0.79, 0.27, "Tint")], (0.284, "Lens"))
        glint(m, f, -0.034, 0.026, 0.277, 0.9)
    a, b = on(21.5, EYE_EL)(-0.07, 0.012, 0.268), on(-21.5, EYE_EL)(0.07, 0.012, 0.268)
    pipe(m, [a, b], [0.009] * 2, "Tint", n=5)
    arms(m, "Tint", 14, 0.066)
    return [m.finish()]


PIXELS = ["###############",
          ".#o#o##.#o#o##.",
          ".##o#o#.##o#o#.",
          ".######.######.",
          "..####...####.."]


def build_pixel():
    m = Mesh("SM_Extra_Pixel", ["Black", "White", "Tint"], seed=3)
    cell, h0, h1 = 5.5, 0.262, 0.276                          # degrees a pixel
    verts = {}

    def v(c, r, h):
        k = (c, r, h)
        if k not in verts:
            verts[k] = m.bm.verts.new(sph((c - 7.5) * cell, EYE_EL + (2.4 - r) * cell, h))
        return verts[k]
    full = lambda c, r: 0 <= r < len(PIXELS) and 0 <= c < 15 and PIXELS[r][c] != "."
    for r, row in enumerate(PIXELS):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            q = [(c, r), (c + 1, r), (c + 1, r + 1), (c, r + 1)]
            m.face([v(*p, h1) for p in q], "White" if ch == "o" else "Black")
            m.face([v(*p, h0) for p in q[::-1]], "Black")
            for i, (dc, dr) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                if not full(c + dc, r + dr):
                    a, b = q[i], q[(i + 1) % 4]
                    m.face((v(*a, h0), v(*b, h0), v(*b, h1), v(*a, h1)), "Black")
    top = EYE_EL + 1.9 * cell
    for s in (1, -1):                                        # arms step down like everything else on them
        sweep(m, arc(s * 7.5 * cell, s * 92, top, 5, 0.263), 0.024, 0.012, "Tint")
        sweep(m, arc(s * 92, s * 104, top - 5, 2, 0.263), 0.03, 0.012, "Tint")
    return [m.finish()]


def build_goggles():
    m = Mesh("SM_Extra_Goggles", ["Tint", "Leather", "Brass", "Lens", "Shine"], seed=4)
    for s in (1, -1):
        f = on(s * EYE_AZ, EYE_EL)
        turned(m, f, ngon(11, 0.08), [(1, 0.278, "Leather"), (0.84, 0.28, "Leather"), (0.82, 0.297, "Brass"), (0.65, 0.297, "Brass"),
                                      (0.65, 0.287, "Brass")], (0.299, "Lens"))
        glint(m, f, -0.022, 0.014, 0.294, 0.95)
    pipe(m, [on(-s * EYE_AZ, EYE_EL)(s * 0.06, 0, 0.274) for s in (1, -1)], [0.013] * 2, "Brass", n=3)
    path = arc(38, 322, EYE_EL, 12, 0.261)
    sweep(m, path, [0.036] + [0.054] * 10 + [0.036], 0.012, "Tint")
    f = on(180, EYE_EL)
    rim(m, f, rounded(0.036, 0.038, 0.012), rounded(0.02, 0.022, 0.006), 0.262, 0.281, "Brass")
    pad(m, f, rounded(0.024, 0.005, 0.002), 0.27, 0.284, "Brass")
    return [m.finish()]


def build_snorkel():
    m = Mesh("SM_Extra_Snorkel", ["Tint", "Tube", "Tip", "Shine", "Rubber"], seed=5)
    f = on(0, EYE_EL + 1, curved=True)
    outer, inner = rounded(0.18, 0.08, 0.05, True), rounded(0.15, 0.054, 0.036, True)
    rim(m, f, outer, inner, 0.257, 0.288, "Tint", inner_slot="Rubber", h_in=0.282)
    glint(m, f, -0.142, 0.022, 0.2575, 1.1)
    sweep(m, arc(38, 322, EYE_EL, 15, 0.258), [0.054] + [0.038] * 13 + [0.054], 0.01, "Tint")
    # the tube starts at the mouth and leans back, to pass behind the widest part of a hat's brim
    path = [sph(-9, -21, 0.268), sph(-26, -25, 0.284), sph(-52, -19, 0.292), sph(-74, -4, 0.298), Vector((-0.02, -0.304, 0.085)),
            Vector((-0.12, -0.308, 0.175)), Vector((-0.18, -0.308, 0.275)), Vector((-0.20, -0.308, 0.335))]
    pipe(m, path, [0.017] * 8, ["Tube"] * 6 + ["Tip"], n=6)
    blob(m, sph(0, -21, 0.262), (0.02, 0.042, 0.022), "Rubber")
    return [m.finish()]


def bow(m, az, el, slot, knot_slot, r=0.262):
    """A small ribbon bow lying on the ball: two loops, two ends, a knot."""
    f = on(az, el)
    for s in (1, -1):
        loop = [(s * u, v) for u, v in ((.004, .012), (.054, .040), (.066, .008), (.058, -.026), (.004, -.012))]
        lo, hi = (add_ring(m, [f(u, v, h - .25 * abs(u)) for u, v in loop]) for h in (r, r + .024))
        cap(m, lo, slot, up=False), bridge(m, lo, hi, slot), cap(m, hi, slot)
        sweep(m, [sph(az + s * a, el + e, r + .002) for a, e in ((0, 0), (5, -13), (12, -25))], [.022, .034, .042], .008, slot)
    blob(m, f(0, 0, r + .016), (.018, .018, .018), knot_slot)


def build_monocle():
    m = Mesh("SM_Extra_Monocle", ["Tint", "Gold", "Shine"], seed=6)
    f = on(EYE_AZ, EYE_EL)
    rim(m, f, ngon(14, 0.086), ngon(14, 0.066), 0.257, 0.281, "Tint")
    rim(m, f, ngon(14, 0.068), ngon(14, 0.052), 0.257, 0.287, "Gold", h_in=0.272)
    glint(m, f, -0.034, 0.024, 0.266, 0.6)
    # a broad ribbon sags round the side to a bow behind, which is what its own player sees
    blob(m, f(0.080, -0.026, 0.276), (0.015, 0.015, 0.015), "Gold")
    a, b = 41, 163
    path = [sph(a + (b - a) * t, 3 - 9 * t - 52 * t * (1 - t), 0.260) for t in (k / 9 for k in range(10))]
    sweep(m, path, [0.022] + [0.036] * 9, 0.009, "Tint")
    bow(m, 166, -6, "Tint", "Gold")
    return [m.finish()]


def through(keys, n):
    """n points of a smooth closed line (az, el) through `keys` = [(az, el)], the last key one full turn after the first."""
    out, span = [], keys[-1][0] - keys[0][0]
    ks = [(keys[-2][0] - span, keys[-2][1])] + keys + [(keys[1][0] + span, keys[1][1])]
    for k in range(n):
        a = keys[0][0] + span * k / n
        i = next(i for i in range(1, len(ks) - 2) if (a - ks[i][0]) * (a - ks[i + 1][0]) <= 0)
        (a0, e0), (a1, e1), (a2, e2), (a3, e3) = ks[i - 1:i + 3]
        t, d1, d2 = (a - a1) / (a2 - a1), (e2 - e0) / (a2 - a0) * (a2 - a1), (e3 - e1) / (a3 - a1) * (a2 - a1)
        out.append((a, e1 * (2 * t ** 3 - 3 * t ** 2 + 1) + e2 * (3 * t ** 2 - 2 * t ** 3) + d1 * (t ** 3 - 2 * t ** 2 + t) + d2 * (t ** 3 - t ** 2)))
    return out


def build_eyepatch():
    m = Mesh("SM_Extra_Eyepatch", ["Patch", "Tint", "Bone"], seed=7)
    f = on(EYE_AZ, EYE_EL - 1, curved=True)
    shape = [(-0.056, 0.036), (-0.03, 0.05), (0.03, 0.05), (0.056, 0.036), (0.058, 0.0), (0.04, -0.036), (0.0, -0.058), (-0.04, -0.036), (-0.058, 0.0)]
    turned(m, f, scaled(shape, 1.38), [(1, 0.266, "Tint"), (0.86, 0.27, "Tint")], (0.276, "Patch"), back=0.257)
    # skull: dome, jaw, two sockets
    pad(m, f, [(u, v + 0.009) for u, v in ngon(8, 0.030, 0.026, rot=22.5)], 0.268, 0.281, "Bone")
    pad(m, f, [(-0.016, -0.032), (0.016, -0.032), (0.017, -0.009), (-0.017, -0.009)], 0.268, 0.28, "Bone")
    for s in (1, -1):
        pad(m, f, [(u + s * 0.0125, v + 0.006) for u, v in ngon(6, 0.0085)], 0.278, 0.2835, "Patch")
    # one strap all round: under the patch, over the other eye's brow, then low round the back, clear of every hat's rim
    line = through([(20, 14), (0, 21), (-20, 24), (-40, 21), (-60, 14), (-100, 4), (-150, -5), (-200, -7), (-245, -2), (-290, 7), (-340, 14)], 24)
    sweep(m, [sph(a, e, 0.259) for a, e in line], 0.031, 0.01, "Tint", closed=True)
    knot = sph(200, -7, 0.27)
    blob(m, knot, (0.018, 0.024, 0.022), "Tint")
    for d in ((-6, -13), (9, -16)):
        sweep(m, [knot, sph(200 + d[0] * .5, -7 + d[1] * .5, 0.268), sph(200 + d[0], -7 + d[1], 0.272)], [0.016, 0.026, 0.032], 0.008, "Tint")
    return [m.finish()]


# ---------------------------------------------------------------- noses and mouths

def build_moustache():
    m = Mesh("SM_Extra_Moustache", ["Tint"], seed=8)
    for s in (1, -1):
        path = [sph(s * az, el, r) for az, el, r in ((0.5, -7, .272), (7, -7.5, .283), (15, -11, .285), (24, -14, .282), (33, -12.5, .279),
                                                     (41, -6, .277), (43, 2.5, .276), (39, 8, .275), (34, 6, .274))]
        pipe(m, path, [0.018, 0.031, 0.033, 0.027, 0.020, 0.016, 0.0135, 0.011, 0.006], "Tint", n=6)
    return [m.finish()]


def build_beard():
    m = Mesh("SM_Extra_Beard", ["Hair", "HairLight", "Tint"], seed=9)
    n, rows = 17, 4
    azs = [-68 + 136 * k / (n - 1) for k in range(n)]
    grid = []
    for i, a in enumerate(azs):                              # locks: every other column is a ridge that hangs lower
        full, ridge = max(0.0, math.cos(math.radians(a * 1.22))), i % 2 == 0
        top = 13 - 38 * math.exp(-(a / 25) ** 4)             # hugs the mouth, stays under the eyes, climbs to the sideburns
        low = -7 - 29 * full - (4 if ridge else -4)
        low = top + (low - top) * min(1.0, 0.12 + (68 - abs(a)) / 26)      # the sideburns end in a point
        col = []
        for j in range(rows + 1):
            t = j / rows
            out = 0.276 + 0.088 * full * t ** 0.7 + (0.008 if ridge else -0.007) * min(1, 2 * t)
            col.append(sph(a, top + (low - top) * t, out + m.rnd.uniform(-.004, .004) * (j > 0)))
        col += [sph(a, top + (low - top) * t, 0.256) for t in (0.9, 0.0)]
        for q in col:
            q.z = max(q.z, -0.237)
        grid.append([m.bm.verts.new(q) for q in col])
    k = rows + 3
    for i in range(n - 1):
        for j in range(k):
            m.face((grid[i][j], grid[i + 1][j], grid[i + 1][(j + 1) % k], grid[i][(j + 1) % k]), "HairLight" if (i // 2) % 2 else "Hair")
    cap(m, grid[0], "Hair")
    cap(m, grid[-1], "Hair", up=False)
    for s in (1, -1):                                        # the moustache that joins it above the mouth
        pipe(m, [sph(s * az, el, r) for az, el, r in ((0.3, -8, .272), (9, -9, .284), (19, -13, .286), (28, -19, .284), (35, -27, .276))],
             [0.018, 0.031, 0.032, 0.026, 0.014], "HairLight", n=6)
    # a bow tied in the end
    c = Vector((.286, 0, -.186))
    for s in (1, -1):
        tri = [(.004, .012), (.056, .034), (.062, 0), (.056, -.034), (.004, -.012)]
        lo, hi = (add_ring(m, [c + Vector((x + .012 - .3 * u, s * u, v)) for u, v in tri]) for x in (0, .02))
        cap(m, lo, "Tint", up=False), bridge(m, lo, hi, "Tint"), cap(m, hi, "Tint")
    blob(m, c + Vector((.024, 0, 0)), (.016, .017, .02), "Tint")
    return [m.finish()]


def build_clown():
    m = Mesh("SM_Extra_Clown", ["Nose", "Shine", "Tint", "Frill"], seed=10)
    blob(m, sph(0, -3, 0.281), (0.048, 0.048, 0.048), "Nose", subdiv=2)
    blob(m, sph(-6, 4, 0.323), (0.006, 0.010, 0.008), "Shine")
    # a pleated ruff all the way round, below the mouth
    n = 32
    def ring(r, z, wave):
        return add_ring(m, [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z + (wave if k % 2 else -wave)) for k in range(n)])
    lo, up = ring(0.178, -0.182, 0.002), ring(0.196, -0.154, 0.002)
    a, b, c = ring(0.272, -0.164, 0.02), ring(0.30, -0.172, 0.024), ring(0.272, -0.184, 0.02)
    for p, q, sl in ((lo, up, "Tint"), (up, a, "Tint"), (a, b, "Frill"), (b, c, "Frill"), (c, lo, "Tint")):
        bridge(m, p, q, sl)
    return [m.finish()]


def build_duck():
    m = Mesh("SM_Extra_Duck", ["Bill", "Dark", "Tongue", "Tint"], seed=11)
    def bill(rows, slot):
        """rows = (x, half width, middle z, half height): flattened octagons lofted forward."""
        loops = [add_ring(m, [(x - 0.05 * (abs(c) ** 3) * (x < 0.27), w * c, z + h * s) for c, s in ngon(10, 1.0)]) for x, w, z, h in rows]
        cap(m, loops[0], slot, up=False)
        for p, q in zip(loops, loops[1:]):
            bridge(m, p, q, slot)
        cap(m, loops[-1], slot)
    bill([(.240, .098, -.050, .044), (.285, .086, -.054, .034), (.345, .104, -.068, .020), (.395, .102, -.068, .015), (.43, .062, -.060, .010)], "Bill")
    bill([(.226, .080, -.112, .020), (.29, .072, -.122, .017), (.35, .082, -.136, .014), (.385, .050, -.138, .010)], "Bill")
    blob(m, (.30, 0, -.106), (.062, .050, .012), "Tongue", rot_y=10)
    for s in (1, -1):
        blob(m, (.305, s * .032, -.029), (.015, .008, .007), "Dark", rot_y=22)
    # held on with elastic, which is what shows from behind
    sweep(m, arc(17, 343, lambda a: -13 + 14 * math.sin(math.radians((a - 17) / 326 * 180)), 17, 0.259), 0.032, 0.01, "Tint")
    return [m.finish()]


def build_elephant():
    m = Mesh("SM_Extra_Elephant", ["Skin", "Tint", "Tip"], seed=12)
    path = [(.225, 0, -.022), (.285, -.002, -.026), (.335, -.008, -.050), (.372, -.024, -.086), (.398, -.052, -.114), (.412, -.09, -.120),
            (.416, -.126, -.102), (.414, -.152, -.066), (.414, -.160, -.026), (.424, -.158, .004)]
    pipe(m, path, [.064, .058, .050, .044, .039, .036, .033, .031, .031, .039], "Skin", n=8, end_slot="Tip")
    # ears: fans standing out from the sides, lined with the player's colour
    for s in (1, -1):
        o, x, y = Vector((.120, s * .190, .036)), Vector((-.55, s * .83, 0)).normalized(), Vector((0, 0, 1))
        front = x.cross(y) * s
        f = lambda u, v, h: o + x * u + y * v + front * h
        ear = [(0, .062), (.05, .118), (.11, .124), (.150, .075), (.152, .005), (.122, -.070), (.075, -.118), (.03, -.095), (0, -.05)]
        inner = [(.022, .048), (.057, .092), (.102, .096), (.128, .062), (.130, .006), (.106, -.052), (.074, -.088), (.042, -.070), (.022, -.036)]
        lo, hi, a, b = (add_ring(m, [f(u, v, h) for u, v in q]) for q, h in ((ear, -.008), (ear, .012), (inner, .016), (inner, .004)))
        cap(m, lo, "Skin", up=False)
        bridge(m, lo, hi, "Skin"), bridge(m, hi, a, "Skin"), bridge(m, a, b, "Tint")
        cap(m, b, "Tint")
    return [m.finish()]


def build_pipe():
    m = Mesh("SM_Extra_BubblePipe", ["Tint", "Wood", "Gold", "Bubble", "Shine"], seed=13)
    c = sph(-36, -19, 0.362)
    pipe(m, [sph(-7, MOUTH_EL, 0.25), sph(-13, -23, 0.295), sph(-24, -27, 0.335), c + Vector((0, 0, -.026))], [.015, .015, .019, .024], "Wood", n=6)
    loops = [add_ring(m, [(c.x + r * u, c.y + r * v, c.z + z) for u, v in ngon(8, 1.0)]) for r, z in
             ((.032, -.052), (.057, -.030), (.061, .028), (.069, .033), (.069, .050), (.052, .050), (.045, .026))]
    cap(m, loops[0], "Tint", up=False)
    for i, sl in enumerate(("Tint", "Tint", "Gold", "Gold", "Gold", "Wood")):
        bridge(m, loops[i], loops[i + 1], sl)
    cap(m, loops[-1], "Wood")
    # three loose bubbles drift outward and back, away from the eye
    for x, y, z, r in ((.290, -.236, .014, .036), (.215, -.281, .090, .047), (.100, -.297, .164, .031)):
        blob(m, (x, y, z), (r, r, r), "Bubble", subdiv=2)
        d = Vector((.62, -.35, .62)).normalized()
        blob(m, Vector((x, y, z)) + d * r * .84, (r * .24, r * .50, r * .36), "Shine", rot_z=-30, rot_y=-40)
    ob = m.finish()
    for p in ob.data.polygons:                               # soap is round, everything else is cut
        p.use_smooth = ob.data.materials[p.material_index].name.startswith("Bubble")
    return [ob]


def build_blower():
    m = Mesh("SM_Extra_Blower", ["Tint", "Stripe", "Gold"], seed=14)
    # held out to the side, so the curl breaks the ball's outline from the front and from behind
    d = Vector((math.cos(math.radians(70)), math.sin(math.radians(70)), -0.06)).normalized()
    side = Vector((-d.y, d.x, 0)).normalized()
    up = d.cross(side) if d.cross(side).z > 0 else side.cross(d)
    a = sph(9, MOUTH_EL, 0.25)
    pipe(m, [a, a + d * .045, a + d * .052, a + d * .068], [.018, .026, .038, .038], "Gold", n=8)
    # paper tube, then the curl still to be blown out
    p0, straight, curl = a + d * .062, 6, 17
    path = [p0 + d * .027 * k for k in range(straight)]
    end, r = path[-1], .086
    for k in range(1, curl + 1):
        t = math.radians(38 * k)
        rr = r * (1 - .80 * k / curl)
        path.append(end + up * r + (d * math.sin(t) - up * math.cos(t)) * rr)
    loops = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = side.cross(t)
        w, h = .034, (.030, .031, .030, .026, .020, .013)[i] if i < straight else .010
        loops.append(add_ring(m, [p - side * w - n * h, p + side * w - n * h, p + side * w + n * h, p - side * w + n * h]))
    cap(m, loops[0], "Tint", up=False)
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], ("Tint", "Stripe", "Tint", "Gold")[i % 4])   # two stripe colours, so one always shows
    cap(m, loops[-1], "Tint")
    # three paper streamers hang from the turn of the curl (standing up out of it they looked like fingers)
    mid = end + up * r
    for u, v, length, w in ((-.020, -.084, .100, .014), (.012, -.086, .130, 0), (.042, -.070, .108, -.014)):
        pts = [mid + d * (u + .010 * math.sin(k * 1.15) - .012 * k / 7) - side * w - Vector((0, 0, -v + length * k / 7)) for k in range(8)]
        sweep(m, pts, .025, .006, "Tint", up=-side)
    return [m.finish()]


# ---------------------------------------------------------------- things that wrap round

def tails(m, root, ends, w, t, slot, wave=0.02):
    """Loose cloth ends from a knot at the back: each end = (direction, length)."""
    for d, length in ends:
        d = Vector(d).normalized()
        path = [Vector(root) + d * length * k / 4 + Vector((0, 0, wave * math.sin(k * 1.9))) for k in range(5)]
        sweep(m, path, [w * .45, w * .8, w, w * 1.1, w * 1.2], t, slot, up=(-.5, 0, .85))


def build_bandana():
    m = Mesh("SM_Extra_Bandana", ["Tint", "Dot", "Spot"], seed=15)
    n = 21
    azs = [-180 + 360 * k / (n - 1) for k in range(n)]
    top = lambda a: -1 - 7 * (abs(a) / 180)
    low = lambda a: -17 - 31 * max(0, 1 - abs(a) / 95) ** 0.9
    r = lambda a, s: 0.258 + 0.022 * s * max(0, 1 - abs(a) / 80) + (0.004 if round((a + 180) / 18) % 2 else 0)
    shell(m, azs, top, low, r, 0.007, "Tint")
    for az, el in ((0, -10), (0, -32), (-14, -21), (14, -21), (-28, -10), (28, -10), (-38, -23), (38, -23), (-56, -11), (56, -11)):
        s = (top(az) - el) / (top(az) - low(az))
        f, h = on(az, el, curved=True), r(az, s)             # a dark spot with a pale edge shows on every trim
        lo, hi = (add_ring(m, [f(u, v, h + k) for u, v in ngon(5, q, rot=az * 3)]) for q, k in ((.0245, .002), (.0185, .012)))
        cap(m, lo, "Spot", up=False), bridge(m, lo, hi, "Spot"), cap(m, hi, "Dot")
    knot = sph(180, -11, 0.272)
    blob(m, knot, (0.032, 0.044, 0.038), "Tint")
    tails(m, knot, [((-.62, .62, -.12), .19), ((-.62, -.66, .16), .17)], 0.078, 0.009, "Tint", wave=0.014)
    return [m.finish()]


def build_scarf():
    m = Mesh("SM_Extra_Scarf", ["Tint", "Stripe", "Cream"], seed=16)
    at = lambda az, r, z: Vector((r * math.cos(math.radians(az)), r * math.sin(math.radians(az)), z))
    band = ["Tint", "Tint", "Stripe", "Tint", "Tint", "Cream"]  # two stripe colours, so one always shows on the trim
    # one lumpy roll: starts at the front, goes right round (higher behind) and laps over its own beginning, off-centre
    a0, turn, n = -62, 412, 26
    loops = []
    for i in range(n + 1):
        t = i / n
        a = a0 + turn * t
        lap = max(0.0, (t - .80) / .20) ** 1.5
        back = (1 - math.cos(math.radians(a))) / 2
        z, r = -.174 + .036 * back + .026 * lap, .206 + .014 * back + .052 * lap
        fat = 1 + .15 * math.sin(math.radians(a * 3 + 40)) + m.rnd.uniform(-.06, .06) - .25 * (i == 0)
        loops.append(add_ring(m, [at(a, r + .052 * fat * c, z + .041 * fat * s) for c, s in ngon(6, 1.0, rot=30)]))
    cap(m, loops[0], "Tint", up=False)
    for i in range(n):
        bridge(m, loops[i], loops[i + 1], band[i % 6])
    cap(m, loops[-1], "Tint")

    def end(prof, w, slots_):
        """A flat fringed end over the roll: prof = [(az, distance from the axis, z)]."""
        path = [at(*q) for q in prof]
        mid = at(prof[-1][0], 1, 0)
        sweep(m, path, [w * .8] + [w] * (len(path) - 2) + [w * 1.08], 0.016, slots_, up=mid + Vector((0, 0, .5)))
        d = (path[-1] - path[-2]).normalized()
        across = d.cross(mid).normalized()
        for j in (-1.5, -.5, .5, 1.5):
            q = path[-1] + across * j * w * .275
            sweep(m, [q, q + d * .021], [w * .23, w * .19], 0.014, "Stripe", up=mid)
    end([(-13, .235, -.112), (-14, .290, -.103), (-16, .314, -.136), (-18, .314, -.174), (-20, .322, -.208)], .088, ["Tint", "Tint", "Stripe", "Cream"])
    end([(160, .215, -.108), (159, .262, -.092), (156, .292, -.122), (152, .306, -.162), (147, .335, -.203)], .104, ["Tint", "Tint", "Stripe", "Cream"])
    return [m.finish()]


EXTRA_SLOTS = {
    "Tint": TINT, "Shine": mi("PropWhite"), "Lens": mi("CandyRed"), "Black": mi("PropBlack"), "White": mi("PropWhite"),
    "Leather": mi("Cocoa"), "Brass": mi("Gold"), "Gold": mi("Gold"), "Tube": mi("Sun"), "Tip": mi("PropOrange"), "Rubber": mi("BombIron"),
    "Patch": mi("BombIron"), "Bone": mi("MilkWhite"), "Hair": mi("PropClay"), "HairLight": mi("RodeoRock"), "Nose": mi("CandyRed"),
    "Frill": mi("MilkWhite"), "Bill": mi("PropOrange"), "Dark": mi("Cocoa"), "Tongue": mi("Frosting"), "Skin": mi("PropMetal"),
    "Wood": mi("Cocoa"), "Bubble": mi("Glass"), "Stripe": mi("CandyRed"), "Cream": mi("Cream"),
    "Dot": mi("BombIron"), "Spot": mi("Cream"),
}

# order here = order in the menu after NO EXTRA (index 0, no mesh)
EXTRAS = [
    ("Specs", "ROUND SPECS", build_specs, ["Tint", "Shine"], {}),
    ("Moustache", "MOUSTACHE", build_moustache, ["Tint"], {}),
    ("Bandana", "BANDIT", build_bandana, ["Tint", "Dot", "Spot"], {}),
    ("Clown", "CLOWN", build_clown, ["Nose", "Shine", "Tint", "Frill"], {}),
    ("Pixel", "DEAL WITH IT", build_pixel, ["Black", "White", "Tint"], {}),
    ("Goggles", "GOGGLES", build_goggles, ["Tint", "Leather", "Brass", "Lens", "Shine"], {"Lens": mi("PropTeal")}),
    ("Duck", "DUCK BILL", build_duck, ["Bill", "Dark", "Tongue", "Tint"], {}),
    ("Scarf", "SCARF", build_scarf, ["Tint", "Stripe", "Cream"], {}),
    ("Hearts", "HEART SHADES", build_hearts, ["Tint", "Lens", "Shine"], {}),
    ("Eyepatch", "EYEPATCH", build_eyepatch, ["Patch", "Tint", "Bone"], {}),
    ("BubblePipe", "BUBBLE PIPE", build_pipe, ["Tint", "Wood", "Gold", "Bubble", "Shine"], {}),
    ("Beard", "BIG BEARD", build_beard, ["Hair", "HairLight", "Tint"], {}),
    ("Snorkel", "SNORKEL", build_snorkel, ["Tint", "Tube", "Tip", "Shine", "Rubber"], {}),
    ("Elephant", "ELEPHANT", build_elephant, ["Skin", "Tint", "Tip"], {"Tip": mi("Frosting")}),
    ("Monocle", "MONOCLE", build_monocle, ["Tint", "Gold", "Shine"], {}),
    ("Blower", "PARTY BLOWER", build_blower, ["Tint", "Stripe", "Gold"], {}),
]

ASSETS = [Asset("SM_Extra_" + n, fn, {**{s: EXTRA_SLOTS[s] for s in sl}, **over}) for n, _, fn, sl, over in EXTRAS]
NAMES = {"SM_Extra_" + n: label for n, label, *_ in EXTRAS}
