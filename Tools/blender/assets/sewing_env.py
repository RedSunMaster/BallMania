"""Button It environment pass (23 December 2026). Replacement court, rim and box lining, plus dressing and room.
Metres, Z up, court surface at zero. Works beside sewing_box.py, whose yarn, button, spool, thimble, pincushion and
scissors stay in use. +Y here is -Y in Unreal.

  Court, CourtLarge  replace SM_Sewing_Court(Large). Flat linen in big quiet facets, hem band by the rim, faint sprigs.
                     Same single collision box.
  Rim, RimLarge      replace SM_Sewing_Rim(Large). Banded boards, flush tape measure, brass hoop clamp outside.
                     Same collision hulls, same inner face.
  BoxWall            replaces SM_Sewing_BoxWall. Buttoned quilting and a woven wicker top. Origin and radius unchanged.
  BoxFloor           cloth under the props, radius 18 to 40.3, bunched up against the wall.
  Lid                the open lid. Origin at the hinge on the box's top edge; it leans toward +X, quilted face -X.
  Room               table top, papered walls and a window at +X, radius 90. Origin at the court centre.
  FabricStack, FabricRolls, TapeCoil, BigButton, ButtonTin, Needle   dressing, origins at the foot.
"""
from math import sin, cos, pi, tau, tan, hypot, atan2
import random
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
import kit_lib as K
from sewing_box import xyz, lathe, block, orb

# TUNE
HEM = 1.75             # hem band width at the rim
SCALLOP = 0.32
WALL_R, PILLOW, SEAT = 40.0, 38.95, 39.5
ROOM_R, ROOM_H = 90.0, 75.0
KIT = "/Game/BallMania/Art/Stylised/Kit/MI_Kit_"
EXTRA_COLOURS = {
    "SewEnvLinen": ((.72, .55, .33), .015, 0., .95),
    "SewEnvLinenLight": ((.765, .595, .365), .015, 0., .95),
    "SewEnvLinenShade": ((.67, .505, .295), .015, 0., .95),
    "SewEnvLinenPale": ((.81, .66, .43), .01, 0., .95),
    "SewEnvHem": ((.53, .335, .175), .02, 0., .95),
    "SewEnvStitch": ((.36, .16, .08), .02, 0., .95),
    "SewEnvSprig": ((.58, .43, .235), .01, 0., .95),
    "SewEnvWood": ((.46, .225, .09), .05, .12, .9),
    "SewEnvWoodLight": ((.58, .31, .14), .05, .12, .9),
    "SewEnvWoodDark": ((.20, .08, .03), .03, .1, .9),
    "SewEnvTape": ((.95, .66, .16), .02, .12, .9),
    "SewEnvInk": ((.08, .035, .03), 0., 0., .9),
    "SewEnvBrass": ((.72, .42, .08), .03, .12, .6),
    "SewEnvLining": ((.42, .155, .15), .02, .28, .95),
    "SewEnvStud": ((.62, .33, .26), .02, .25, .9),
    "SewEnvLiningTrim": ((.86, .62, .40), .02, .25, .9),
    "SewEnvWicker": ((.55, .32, .13), .04, .22, .95),
    "SewEnvWickerDark": ((.34, .17, .06), .04, .22, .95),
    "SewEnvCloth": ((.40, .215, .11), .02, .06, .95),
    "SewEnvClothLight": ((.415, .225, .116), .02, .06, .95),
    "SewEnvClothShade": ((.385, .205, .104), .02, .06, .95),
    "SewEnvPaper": ((.62, .50, .36), .01, .35, 1.),
    "SewEnvPaperStripe": ((.52, .40, .28), .01, .35, 1.),
    "SewEnvPanel": ((.30, .17, .09), .02, .3, 1.),
    "SewEnvTable": ((.24, .12, .055), .03, .1, .95),
    "SewEnvPane": ((.55, .72, .85), 0., .6, 1.),
    "SewEnvFabricRose": ((.62, .16, .22), .02, .12, .95),
    "SewEnvFabricTeal": ((.10, .34, .34), .02, .12, .95),
    "SewEnvFabricCream": ((.82, .66, .44), .02, .08, .95),
    "SewEnvFabricPlum": ((.27, .11, .30), .02, .12, .95),
    "SewEnvThreadSky": ((.10, .42, .62), .02, .1, .95),
    "SewEnvSteel": ((.50, .52, .56), .02, .1, .55),
}
VARIATION_SCALE = {}
NO_COLLISION = ["SM_SewEnv_BoxWall", "SM_SewEnv_BoxFloor", "SM_SewEnv_Lid", "SM_SewEnv_Room", "SM_SewEnv_FabricStack",
                "SM_SewEnv_FabricRolls", "SM_SewEnv_TapeCoil", "SM_SewEnv_BigButton", "SM_SewEnv_ButtonTin",
                "SM_SewEnv_Needle"]
ASSETS = []


def register(name, slots, make, seed=5):
    full = "SM_SewEnv_" + name
    slots = {s: KIT + "SewEnv" + s if not s.startswith("*") else KIT + s[1:] for s in slots.split()}
    slots = {k.lstrip("*"): v for k, v in slots.items()}

    def build():
        m = K.Mesh(full, slots, seed)
        hulls = make(m) or []
        assert bool(hulls) == (full not in NO_COLLISION)
        return [m.finish(triangulate=True)] + hulls
    ASSETS.append(K.Asset(full, build, slots))


def sheet(m, loops, points, slot_of, z=lambda x, y: 0.0, keep=lambda r: True):
    """A flat sheet cut along closed loops and creased between loose points. slot_of(x, y) names each facet's slot."""
    verts, edges = [], []
    for loop in loops:
        s = len(verts)
        verts += [Vector(p[:2]) for p in loop]
        edges += [(s + i, s + (i + 1) % len(loop)) for i in range(len(loop))]
    verts += [Vector(p) for p in points]
    vs, _, fs, *_ = delaunay_2d_cdt(verts, edges, [], 0, 1e-5)
    bv = [m.bm.verts.new((v.x, v.y, z(v.x, v.y))) for v in vs]
    for f in fs:
        c = sum((vs[i] for i in f), Vector((0, 0))) / len(f)
        if keep(c.length):
            a = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
            fc = m.face([bv[i] for i in (f if a > 0 else f[::-1])], slot_of(c.x, c.y))
            m.one_sided_faces.append((fc, Vector((0, 0, 1))))


def scatter(rnd, r0, r1, gap):
    out, tries = [], 0
    while tries < 6000:
        tries += 1
        r, a = (rnd.uniform(r0 * r0, r1 * r1)) ** .5, rnd.uniform(0, tau)
        p = (r * cos(a), r * sin(a))
        if all(hypot(p[0] - q[0], p[1] - q[1]) > gap for q in out):
            out.append(p)
    return out


def dash(m, r, n, length, width, slot):
    for i in range(n):
        a = tau * i / n
        block(m, slot, xyz(r, a, .008), (width, length, .016), a)


def leaf(m, o, angle, length, width):
    mat = Matrix.Rotation(angle, 3, "Z")
    pts = [(0, 0), (.35, .5), (.7, .38), (1, 0), (.7, -.38), (.35, -.5)]
    rows = [K.add_ring(m, [Vector(o) + mat @ Vector((x * length, y * width, h)) for x, y in pts]) for h in (0, .009)]
    K.bridge(m, *rows, "Sprig")
    K.cap(m, rows[1], "Sprig")


def court(m, r):
    edge = r - HEM
    n = 24 * round(edge * tau / 2.1 / 24)        # scallops
    steps = 6
    hem = [xyz(edge - SCALLOP * abs(sin(pi * i / steps)), tau * i / (n * steps), 0) for i in range(n * steps)]
    outer = [xyz(r + .6, tau * i / 96, 0) for i in range(96)]
    mid = [xyz(5, tau * i / 48, 0) for i in range(48)]
    # creases run between two coarse rings, so the fine scallops and centre circle don't fan out into slivers
    far, near = edge - 1.0, 6.6
    rings = [[xyz(q, tau * i / c, 0) for i in range(c)] for q, c in ((far, 30), (near, 12))]
    pts = scatter(m.rnd, near + 1.6, far - 1.3, 3.1)

    def within(x, y, q, c):
        t = (atan2(y, x) % (tau / c)) - pi / c
        return hypot(x, y) * cos(t) < q * cos(pi / c)

    def slot_of(x, y):
        d = hypot(x, y)
        a = (atan2(y, x) % tau) / tau * n % 1
        if d < 4.99:
            return "LinenPale"
        if d > edge - SCALLOP * abs(sin(pi * a)):
            return "Hem"
        if within(x, y, near, 12) or not within(x, y, far, 30):
            return "Linen"
        return m.rnd.choice(("Linen", "Linen", "LinenLight", "LinenShade"))
    sheet(m, [outer, hem, mid] + rings, pts, slot_of)
    skirt = [K.add_ring(m, [xyz(r + .6, tau * i / 96, z) for i in range(96)]) for z in (-.6, 0)]
    K.bridge(m, *skirt, "Hem")                    # no top cap: it would fight with the sheet
    K.cap(m, skirt[0], "Hem", False)
    dash(m, 12, 96, .42, .085, "Stitch")
    dash(m, 4.72, 44, .3, .06, "Stitch")
    dash(m, r - HEM + .42, 6 * round(edge), .42, .085, "LinenPale")
    for i in range(12):                           # quiet embroidery, tone on tone, clear of the dashed ring
        a = tau * (i + .5) / 12
        o = xyz(12.95, a, 0)
        out = a
        for k in range(4):
            p = o + xyz(.42 * k, out, .004)
            for s in (-1, 1):
                leaf(m, p + xyz(.05, out + s * pi / 2, 0), out + s * .95, .62 - .08 * k, .26)
        leaf(m, o + xyz(1.62, out, .004), out, .6, .28)
    return [K.collision_box(m.name, (2 * r + 1.2, 2 * r + 1.2, .6), (0, 0, -.3))]


def rim(m, r, n):
    R = r / cos(pi / n)
    zs = [0, .16, 1.06, 1.12, 2.06, 2.13, 2.7, 2.77]
    kinds = ["WoodDark", "a", "WoodDark", "b", "WoodDark", "Tape", "WoodDark"]
    profile = [(R, z) for z in zs] + [(R - .03, 2.9), (R + .03, 3), (R + .32, 3), (R + .4, 2.89), (R + .4, 2.06),
                                      (R + .4, 2.0), (R + .4, 1.06), (R + .4, 1.0), (R + .4, 0)]
    kinds += ["WoodLight"] * 4 + ["b", "WoodDark", "a", "WoodDark", "b", "WoodDark"]
    rows = [K.add_ring(m, [xyz(q, tau * i / n, z) for i in range(n)]) for q, z in profile]
    for k, (a, b) in enumerate(zip(rows, rows[1:] + rows[:1])):
        for i in range(n):
            s = kinds[k]
            if s in "ab":
                s = ("Wood", "WoodLight")[(i * 7 // 3 + (s == "b")) % 2]
            m.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), s)
    hulls = []
    for i in range(n):
        a = (i + .5) * tau / n
        hulls.append([xyz(rad, tau * j / n, z) for rad in (R, R + .4) for j in (i, i + 1) for z in (0, 3)])
        half = r * tan(pi / n)
        for j in range(6):
            h = .4 if j % 3 == 0 else .2
            block(m, "Ink", xyz(r - .006, a, 2.7 - h / 2) + xyz((j - 2.5) * half / 3, a + pi / 2, 0), (.012, .085, h), a)
    # brass hoop clamp, outside only
    a = pi / n
    for s in (-1, 1):
        block(m, "Brass", xyz(r + .75, a, 1.6) + xyz(.62 * s, a + pi / 2, 0), (.75, .5, 2.0), a)
    block(m, "WoodDark", xyz(r + .42, a, 1.5), (.06, .7, 2.9), a)
    rot = Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(pi / 2, 3, "X")
    o = xyz(r + .85, a, 1.9)
    lathe(m, "Brass", [(.13, -1.5), (.13, 1.5), (.42, 1.5), (.5, 1.6), (.5, 2.0), (.42, 2.1)], 10, warp=lambda v, t: o + rot @ v)
    return K.collision_hulls(m.name, hulls)


def quilt(m, at, cols, rows, deep, high, inside=lambda j, k: True):
    """Buttoned diamonds. at(j, k, depth) gives a point; even nodes are pulled in, odd ones puff out."""
    cache = {}

    def v(p):
        key = tuple(round(c, 4) for c in p)
        if key not in cache:
            cache[key] = m.bm.verts.new(p)
        return cache[key]
    for j in range(cols):
        for k in range(rows):
            cs = [(j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1)]
            if not all(inside(*c) for c in cs):
                continue
            e = [c for c in cs if sum(c) % 2 == 0]
            for o in [c for c in cs if sum(c) % 2]:
                A, B, O = at(*e[0], deep), at(*e[1], deep), at(*o, high)
                mix = lambda c: at(c[0] + (o[0] - c[0]) * .42, c[1] + (o[1] - c[1]) * .42, deep + (high - deep) * .8)
                P, Q = mix(e[0]), mix(e[1])
                m.face([v(A), v(B), v(Q), v(P)], "Lining")
                m.face([v(P), v(Q), v(O)], "Lining")


def stud(m, o, out, r, slot):
    out = Vector(out).normalized()
    side = out.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(out)
    rows = [K.add_ring(m, [Vector(o) + out * d + (side * cos(tau * q / 8) + up * sin(tau * q / 8)) * w for q in range(8)])
            for d, w in ((-.1, r), (.1, r), (.2, r * .6))]
    for a, b in zip(rows, rows[1:]):
        K.bridge(m, a, b, slot)
    K.cap(m, rows[-1], slot)


def panel(m):
    base = Vector((WALL_R, 0, 0))
    cols, rows, z0, z1 = 16, 6, .55, 10.35
    ang = lambda j: (j / cols - .5) * pi / 6
    at = lambda j, k, d: xyz(d, ang(j), z0 + (z1 - z0) * k / rows) - base
    quilt(m, at, cols, rows, SEAT, PILLOW)
    for j in range(cols):
        for k in range(1, rows):
            if (j + k) % 2 == 0:
                stud(m, at(j, k, SEAT - .02), -xyz(1, ang(j), 0), .3, "Stud")
    for i in range(8):
        a = (i - 3.5) * pi / 48
        w = 2 * WALL_R * tan(pi / 96)
        block(m, "Wicker", xyz(39.85, a, 6.2) - base, (.5, w + .02, 12.4), a)
        block(m, "LiningTrim", xyz(39.05, a, .3) - base, (.9, w - .02, .6), a)
        block(m, "LiningTrim", xyz(39.0, a, 10.4) - base, (.9, w - .03, .36), a)
        for k in range(3):                        # basket weave, over and under
            proud = (i + k) % 2
            block(m, "Wicker" if proud else "WickerDark", xyz(39.3 - .22 * proud, a, 10.98 + .72 * k) - base,
                  (.8, w * (1.02 if proud else .98), .68), a)


def box_floor(m):
    rnd = m.rnd
    inner = [xyz(18, tau * i / 48, 0) for i in range(48)]
    outer = [xyz(40.3, tau * i / 72, 0) for i in range(72)]
    pts = scatter(rnd, 19.5, 36.2, 3.4)
    folds = {}
    for i in range(90):
        a = tau * (i + rnd.uniform(-.3, .3)) / 90
        r = (36.6, 37.7, 38.7)[i % 3]
        p = (r * cos(a), r * sin(a))
        pts.append(p)
        folds[(round(p[0], 3), round(p[1], 3))] = rnd.uniform(.05, .95) if i % 3 else -.03
    z = lambda x, y: folds.get((round(x, 3), round(y, 3)), .25 if hypot(x, y) > 40 else -.04)
    sheet(m, [inner, outer], pts, lambda x, y: rnd.choice(("Cloth", "Cloth", "ClothLight", "ClothShade")), z,
          keep=lambda r: r > 17.9)


def lid(m):
    R, lean = 38.0, .2
    rot = Matrix.Rotation(lean, 3, "Y")
    put = lambda p: rot @ Vector(p)
    # local: disc in the YZ plane, centre at z = R, facing -X
    n = 40
    circ = lambda r, x: [put((x, r * sin(tau * i / n), R + r * cos(tau * i / n))) for i in range(n)]
    face = [K.add_ring(m, circ(r, x)) for r, x in ((R, .2), (R, -2.6), (R - 1.5, -2.6), (R - 2.2, -.3))]
    K.bridge(m, face[0], face[1], "WickerDark")
    for i in range(n):
        for a, b, s in ((1, 2, "Wicker" if i % 2 else "WickerDark"), (2, 3, "LiningTrim")):
            j = (i + 1) % n
            m.face((face[a][i], face[a][j], face[b][j], face[b][i]), s)
    K.cap(m, face[3], "Lining")
    K.cap(m, face[0], "WickerDark", False)
    step = 3.55
    N = 22
    inside = lambda j, k: hypot((j - N / 2) * step, (k - N / 2) * step) < R - 2.6
    at = lambda j, k, d: put((d, (j - N / 2) * step, R + (k - N / 2) * step))
    quilt(m, at, N, N, -.35, -1.5, inside)
    for j in range(N):
        for k in range(N):
            if (j + k) % 2 == 0 and inside(j, k) and inside(j - 1, k) and inside(j + 1, k):
                stud(m, at(j, k, -.4), put((-1, 0, 0)), .55, "Stud")
    # a ribbon band holding two folded cloths and three needles
    def bar(slot, y, z, sx, sy, sz, x=-2.0):
        ps = [K.add_ring(m, [put((x + sx * a / 2, y + sy * b / 2, z + sz * c / 2)) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]) for c in (-1, 1)]
        K.bridge(m, *ps, slot)
        for q in ps:
            m.face(q, slot)
    bar("LiningTrim", 0, 20, .5, 62, 2.6, -2.9)
    for y, s, w in ((-15, "FabricTeal", 10), (14, "FabricCream", 12)):
        bar(s, y, 21, 1.6, w, 13)
        bar("LiningTrim", y, 26, 1.7, w + .1, .7)
    for y in (-3.4, -.6, 2.2):
        bar("Steel", y, 22, .5, .5, 17, -2.4)


def room(m):
    lathe(m, "Table", [(ROOM_R, -1.2), (ROOM_R, -.5), (40.2, -.5)], 48)
    n = 72
    for i in range(n):
        a0, a1 = tau * (i - .5) / n, tau * (i + .5) / n
        window = min(i, n - i) <= 5
        cuts = [(-.5, 13, "Panel"), (13, 14.5, "LiningTrim"), (14.5, ROOM_H, "Paper" if i % 2 else "PaperStripe")]
        if window:
            cuts = [(-.5, 13, "Panel"), (13, 14.5, "LiningTrim"), (14.5, 20, "Paper"), (20, 62, "Pane"), (62, ROOM_H, "Paper")]
        for z0, z1, s in cuts:
            m.one_sided([xyz(ROOM_R, a0, z0), xyz(ROOM_R, a1, z0), xyz(ROOM_R, a1, z1), xyz(ROOM_R, a0, z1)], s, -xyz(1, tau * i / n, 0))
    w = lambda i: tau * i / n
    for i in (-5.5, -2, 2, 5.5):
        block(m, "LiningTrim", xyz(89, w(i), 41), (1.6, 1.6, 44), w(i))
    for z in (20, 41, 62):
        for i in range(-5, 6):
            block(m, "LiningTrim", xyz(89, w(i), z), (1.5, 8.0, 1.6), w(i))
    for s in (-1, 1):                             # curtains in chunky folds
        for k in range(5):
            block(m, "FabricRose", xyz(87.6 - .9 * (k % 2), w(s * (5.2 + .42 * k)), 40), (2, 3.4, 52), w(s * (5.2 + .42 * k)))
    for side in (22, 36, 50):                     # shelves of folded cloth
        for level, z in enumerate((26, 42)):
            for i in range(-3, 4):
                a = w(side + i)
                block(m, "Panel", xyz(86, a, z), (8, 8.1, 1.2), a)
                h = 5 + 2.2 * ((side + 3 * i + level) % 4)
                block(m, ("FabricRose", "FabricTeal", "FabricCream", "FabricPlum")[(i + side + level) % 4],
                      xyz(86, a, z + .6 + h / 2), (6, 6.6, h), a)


def soft_box(m, slot, o, size, yaw, bevel=.16, trim=None):
    f = K.chamfer_box(m, (0, 0, 0), size, bevel, slot, side_slot=None)
    mat = Matrix.Rotation(yaw, 3, "Z")
    for v in {v for q in f for v in q.verts}:
        v.co = Vector(o) + mat @ v.co
    if trim:
        block(m, trim, Vector(o) + mat @ Vector((-size[0] / 2 - .01, 0, 0)), (.08, size[1] * .86, size[2] * .16), yaw)


def fabric_stack(m):
    z = 0
    for i, (s, t, h) in enumerate((("FabricPlum", "FabricCream", 1.25), ("FabricCream", "FabricRose", 1.05),
                                   ("FabricTeal", "FabricCream", 1.3), ("FabricRose", "FabricCream", 1.1), ("FabricCream", "FabricTeal", .8))):
        yaw = (-.07, .06, -.03, .1, -.05)[i]
        soft_box(m, s, (0, 0, z + h / 2), (5.0 - .2 * i, 6.4 - .25 * i, h), yaw, .28, t)
        z += h - .02


def roll(m, slot, o, axis_yaw, length, r=1.1):
    rot = Matrix.Rotation(axis_yaw, 3, "Z") @ Matrix.Rotation(pi / 2, 3, "X")
    w = lambda v, a: Vector(o) + rot @ v
    lathe(m, slot, [(r * .93, -length / 2), (r, -length / 2 + .12), (r, length / 2 - .12), (r * .93, length / 2)], 14, warp=w)
    for s in (-1, 1):
        lathe(m, "WoodLight", [(.42, s * length / 2 - .1), (.42, s * length / 2 + .35)], 10, warp=w)
        lathe(m, "FabricCream", [(.72, s * length / 2 - .1), (.72, s * length / 2 + .02)], 14, warp=w)
    mat = Matrix.Rotation(axis_yaw, 3, "Z")
    block(m, slot, Vector(o) + mat @ Vector((-r * .72, 0, -r + .16)), (r * 1.3, length - .3, .14), axis_yaw)


def fabric_rolls(m):
    roll(m, "FabricRose", (-1.16, 0, 1.12), .03, 8.2)
    roll(m, "FabricTeal", (1.16, .2, 1.12), -.03, 7.8)
    roll(m, "FabricPlum", (0, -.15, 3.06), .07, 7.2)


def ribbon(m, pts, y0, y1, thick, slot):
    rows = []
    for k, p in enumerate(pts):
        t = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        nrm = Vector((-t.z, 0, t.x)) * thick / 2
        rows.append(K.add_ring(m, [p + nrm + Vector((0, y0, 0)), p + nrm + Vector((0, y1, 0)), p - nrm + Vector((0, y1, 0)), p - nrm + Vector((0, y0, 0))]))
    for a, b in zip(rows, rows[1:]):
        K.bridge(m, a, b, slot)
    K.cap(m, rows[0], slot, False)
    K.cap(m, rows[-1], slot)


def tape_coil(m):
    """A rolled tape measure standing on edge, its end running out along +X."""
    pts = []
    for k in range(76):
        a = -pi / 2 - tau * (75 - k) / 20
        r = .75 + 1.5 * k / 75
        pts.append(Vector((r * cos(a), 0, 2.25 + r * sin(a))))
    pts += [Vector((x, 0, .06 + h)) for x, h in ((1.2, 0), (2.6, .0), (4.0, .28), (5.2, .0), (6.6, 0))]
    ribbon(m, pts, -.8, .8, .17, "Tape")
    for k in range(4, 75, 3):
        p = pts[k]
        if k > 54:
            out = (p - Vector((0, 0, 2.25))).normalized()
            up = Vector((-out.z, 0, out.x))
            L = .8 if k % 2 else .45
            q = p + out * .09
            rows = [K.add_ring(m, [q + out * d + up * u * .07 + Vector((0, y, 0)) for u, y in ((1, .8 - L), (1, .8), (-1, .8), (-1, .8 - L))]) for d in (0, .03)]
            K.bridge(m, *rows, "Ink")
            K.cap(m, rows[1], "Ink")
    block(m, "Brass", (6.75, 0, .08), (.5, 1.7, .2))
    for x in (1.8, 2.5):
        block(m, "Ink", (x, .5, .16), (.13, .6, .03))
    for x in (5.6, 6.2):
        block(m, "Ink", (x, .5, .16), (.13, .6, .03))


def big_button(m):
    """Chunky wooden four-hole button, 4 m across, lying flat. Tilt it to lean on things."""
    n = 16
    lathe(m, "Wood", [(1.5, .1), (1.62, 0), (2, .08), (2, .38), (1.88, .5), (1.6, .5), (1.5, .36)], n, closed=True)
    for j in range(4):
        rot = Matrix.Rotation(pi / 2 * j, 3, "Z")
        border = [xyz(1.52, i * pi / 16, 0) if i % 2 == 0 else (xyz(1.52, (i - 1) * pi / 16, 0) + xyz(1.52, (i + 1) * pi / 16, 0)) / 2 for i in range(9)] + [Vector((0, .76, 0)), Vector((0, 0, 0)), Vector((.76, 0, 0))]
        c = Vector((.5, .5, 0))
        rows = []
        for z in (.1, .36):
            ring = [rot @ (p + Vector((0, 0, z))) for p in border]
            cc = rot @ (c + Vector((0, 0, z)))
            rows.append((K.add_ring(m, ring), K.add_ring(m, [cc + (p - cc).normalized() * .24 for p in ring])))
            K.bridge(m, *rows[-1], "WoodLight")
        K.bridge(m, rows[0][1], rows[1][1], "WoodDark")


def button_tin(m):
    lathe(m, "FabricTeal", [(2.0, 0), (2.1, .1), (2.1, 2.1), (2.18, 2.16), (2.18, 2.34), (2.0, 2.34), (1.95, 1.5)], 20)
    lathe(m, "Brass", [(2.12, .35), (2.14, .4), (2.14, .6), (2.12, .65)], 20, closed=True)
    lathe(m, "Brass", [(2.12, 1.6), (2.14, 1.65), (2.14, 1.8), (2.12, 1.85)], 20, closed=True)
    rnd = random.Random(3)
    slots = ("FabricRose", "Tape", "FabricCream", "FabricPlum", "WoodLight")
    for i in range(22):
        r, a = 1.5 * (rnd.random() ** .5), i * 2.4
        o = xyz(r, a, 2.75 - .34 * r + .1 * (i % 3))
        t = Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(rnd.uniform(.15, .55), 3, "Y")
        s = slots[i % 5]
        lathe(m, s, [(.62, 0), (.66, .06), (.62, .17), (.5, .17), (.46, .1)], 10, warp=lambda v, q: o + t @ v)
        for j in range(4):
            c = Vector((.15 * cos(pi / 4 + j * pi / 2), .15 * sin(pi / 4 + j * pi / 2), 0))
            lathe(m, "Ink", [(.075, .09), (.075, .115)], 6, warp=lambda v, q: o + t @ (v + c))


def needle(m):
    """9 m needle lying along X, eye at -X, with a loose tail of thread."""
    rows = []
    for x, a, b in ((-4.5, .08, .1), (-4.3, .13, .26), (-3.2, .13, .26), (-2.8, .15, .16), (2.6, .13, .13), (4.5, .01, .01)):
        rows.append(K.add_ring(m, [Vector((x, b * cos(tau * q / 8), .24 + a * sin(tau * q / 8))) for q in range(8)]))
    for p, q in zip(rows, rows[1:]):
        K.bridge(m, p, q, "Steel")
    K.cap(m, rows[0], "Steel", False)
    K.cap(m, rows[-1], "Steel")
    block(m, "Ink", (-3.75, 0, .24), (.8, .16, .285))
    path = [Vector(p) for p in ((-3.75, .02, .5), (-3.9, .5, .3), (-4.6, 1.4, .1), (-5.9, 1.9, .1), (-6.9, 1.1, .1), (-6.6, 0, .1),
                                (-5.6, -.7, .1), (-4.4, -1.6, .1), (-3.0, -2.1, .1), (-1.4, -1.7, .1), (-.4, -2.2, .1), (1.1, -2.7, .1))]
    rows = []
    for k, p in enumerate(path):
        f = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        s = f.cross(Vector((0, 0, 1))).normalized()
        u = s.cross(f)
        rows.append(K.add_ring(m, [p + (s * cos(tau * q / 6) + u * sin(tau * q / 6)) * .1 for q in range(6)]))
    for a, b in zip(rows, rows[1:]):
        K.bridge(m, a, b, "FabricRose")
    K.cap(m, rows[0], "FabricRose", False)
    K.cap(m, rows[-1], "FabricRose")


for suffix, r, n in (("", 18, 32), ("Large", 24, 40)):
    register("Court" + suffix, "Linen LinenLight LinenShade LinenPale Hem Stitch Sprig", lambda m, r=r: court(m, r))
    register("Rim" + suffix, "Wood WoodLight WoodDark Tape Ink Brass", lambda m, r=r, n=n: rim(m, r, n))
register("BoxWall", "Lining LiningTrim Stud Wicker WickerDark", panel)
register("BoxFloor", "Cloth ClothLight ClothShade", box_floor)
register("Lid", "Lining LiningTrim Stud Wicker WickerDark FabricTeal FabricCream Steel", lid)
register("Room", "Table Panel Paper PaperStripe LiningTrim Pane FabricRose FabricTeal FabricCream FabricPlum", room)
register("FabricStack", "FabricRose FabricTeal FabricCream FabricPlum", fabric_stack)
register("FabricRolls", "FabricRose FabricTeal FabricPlum FabricCream WoodLight", fabric_rolls)
register("TapeCoil", "Tape Ink Brass", tape_coil)
register("BigButton", "Wood WoodLight WoodDark", big_button)
register("ButtonTin", "FabricTeal FabricRose FabricCream FabricPlum Tape WoodLight Brass Ink", button_tin)
register("Needle", "Steel Ink FabricRose", needle)
