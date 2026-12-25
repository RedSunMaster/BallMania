"""Ducks in a Row: a giant bathtub and the bathroom round it (25 December 2026). Metres, Z up. +Y here is -Y in Unreal.

  Tub        water area 32 x 20 with rounded ends (WATER and tub_line()), sides 0.5 above the water, rim 1.2 thick, floor of the
             room at FLOOR. Origin at the water's centre. No collision: invisible walls on tub_line() keep balls in.
  Water      the playing floor, one flat sheet with the foam cut into it, top at 0. One flat collision box.
  Soap, Sponge, Float   the obstacles, origin at the foot. Collision follows the drawn outline.
  Drain, Plug, Chain    origin at the centre / base / bottom. Chain is 1 m: stack copies, don't stretch it.
  Fleck, Bubbles, PatchRing   foam: a flat fleck, a heap, and the ring of suds round a duck patch (radius 4.5).
  Wall, WallPlain, WallWindow, WallTop   20 x 20 panels, origin at the foot, wall face at x = 0, everything stands out toward +X.
             WallTop goes on top of the others. The window is a real hole: put something outside.
  Ledge      20 long (Y), 10 deep (toward +X), 9 high; stands on the floor against a wall, so its top is level with the tub's rim.
  Floor      80 x 60 tiles, origin at the centre of its top.
  Taps       4 m tall, spout toward +X. Origin at the foot. Bottle, PumpBottle, Jar, Towels, BrushCup, Shelf, Mat, Slipper: dressing.
  Duck       0.5 m long, origin at the waterline centre, facing +X. Tint is the bandana: paint it with the owner's ball colour.
             Its white hem (Trim) keeps a yellow or orange bandana apart from the yellow duck.
"""
from math import asin, cos, degrees, hypot, pi, radians, sin, tau
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
import kit_lib as K

KIT = "/Game/BallMania/Art/Stylised/Kit/MI_Kit_"
# name: (linear colour, variation, glow, roughness)
EXTRA_COLOURS = {
    "BathDuck": ((1.0, .70, .035), .03, .06, .5),
    "BathBeak": ((1.0, .26, .02), .03, .05, .5),
    "BathWater": ((.115, .50, .50), .05, .04, .55),
    "BathWaterLight": ((.155, .565, .555), .05, .04, .55),
    "BathWaterDeep": ((.088, .44, .455), .05, .04, .55),
    "BathWaterEdge": ((.27, .65, .62), .05, .04, .55),
    "BathFoam": ((.93, .96, 1.0), .03, .1, .9),
    "BathFoamShade": ((.72, .84, .90), .03, .1, .9),
    "BathTubPaint": ((.30, .47, .43), .06, .05, .7),
    "BathSoap": ((.95, .42, .55), .05, .03, .6),
    "BathSoapDark": ((.80, .27, .41), .05, .03, .6),
    "BathSpongeHole": ((.42, .22, .075), .05, 0.0, 1.0),
    "BathPlug": ((.05, .05, .06), .05, 0.0, .6),
    "BathTileRose": ((.70, .53, .46), .05, .12, .8),
    "BathTileSage": ((.46, .60, .49), .05, .12, .8),
    "BathTilePale": ((.70, .74, .62), .05, .12, .8),
    "BathChrome": ((.38, .42, .49), .04, .10, .3),
    "BathWall": ((.66, .70, .60), .03, .22, 1.0),
    "BathFloor": ((.52, .40, .33), .07, .04, .9),
    "BathFloorAlt": ((.43, .33, .275), .07, .04, .9),
    "BathFloorJoint": ((.31, .235, .195), .05, .03, 1.0),
    "BathBottleSage": ((.36, .53, .33), .04, .08, .6),
    "BathBottleRose": ((.66, .27, .25), .04, .08, .6),
    "BathLabel": ((.84, .74, .62), .03, .1, .9),
    "BathMat": ((.80, .62, .52), .10, .04, 1.0),
    "BathTowel": ((.16, .36, .78), .06, .02, .9),
}
VARIATION_SCALE = {}
NO_COLLISION = ["SM_Bath_Duck", "SM_Bath_Tub", "SM_Bath_Drain", "SM_Bath_Plug", "SM_Bath_Chain", "SM_Bath_Fleck", "SM_Bath_Bubbles",
                "SM_Bath_PatchRing", "SM_Bath_Taps", "SM_Bath_Wall", "SM_Bath_WallPlain", "SM_Bath_WallWindow", "SM_Bath_WallTop",
                "SM_Bath_Ledge", "SM_Bath_Floor", "SM_Bath_Mat", "SM_Bath_Bottle", "SM_Bath_PumpBottle", "SM_Bath_Jar", "SM_Bath_Shelf",
                "SM_Bath_Towels", "SM_Bath_BrushCup", "SM_Bath_Slipper"]
ASSETS = []
# TUNE
WATER, CORNER = (32.0, 20.0), 7.0    # the water inside the tub, and the radius of its corners
FLOOR = -8.5                         # the bathroom floor below the water


def register(name, slots, make, seed=3):
    """slots: "Slot=Material Slot=Material". make(m) builds into m and returns its collision hulls, if any."""
    full = "SM_Bath_" + name
    slots = dict(s.split("=") for s in slots.split())

    def build():
        m = K.Mesh(full, slots, seed)
        hulls = make(m) or []
        assert bool(hulls) == (full not in NO_COLLISION), full
        return [m.finish(triangulate=True)] + hulls
    ASSETS.append(K.Asset(full, build, {k: KIT + v for k, v in slots.items()}))


def loft(m, rings, slots, lo=True, hi=True):
    """Rings of points joined up; slots is one name or one per band."""
    n = len(rings) - 1
    slots = [slots] * n if isinstance(slots, str) else slots
    rows = [K.add_ring(m, r) for r in rings]
    for a, b, s in zip(rows, rows[1:], slots):
        K.bridge(m, a, b, s)
    if lo:
        K.cap(m, rows[0], slots[0], False)
    if hi:
        K.cap(m, rows[-1], slots[-1])
    return rows


def ell(n, rx, ry, z, x=0, y=0, turn=0):
    return [Vector((x + rx * cos(tau * i / n + turn), y + ry * sin(tau * i / n + turn), z)) for i in range(n)]


def hull(m, pts, slot):
    vs = [m.bm.verts.new(p) for p in pts]
    out = bmesh.ops.convex_hull(m.bm, input=vs)
    for f in out["geom"]:
        if isinstance(f, bmesh.types.BMFace):
            f.material_index = m.slots.index(slot)
    bmesh.ops.delete(m.bm, geom=[v for v in vs if v.is_valid and not v.link_faces], context="VERTS")


def line_points(w, d, r, seg, sx, sy):
    """Rounded rectangle as (point, outward normal), counter-clockwise from +X: seg steps a corner, sx and sy along the sides."""
    out = []
    for k, (cx, cy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        c = Vector((cx * (w / 2 - r), cy * (d / 2 - r), 0))
        for i in range(seg + 1):
            a = pi / 2 * (k + i / seg)
            n = Vector((cos(a), sin(a), 0))
            out.append((c + n * r, n))
        n = Vector((cos(pi / 2 * (k + 1)), sin(pi / 2 * (k + 1)), 0))
        steps = (sx, sy)[k % 2]
        length = (w, d)[k % 2] - 2 * r
        t = Vector((-n.y, n.x, 0))
        out += [(c + n * r + t * length * i / steps, n) for i in range(1, steps)]
    return out


def tub_line():
    """The inside of the tub at the water, 60 points. Place the invisible walls on it."""
    return line_points(*WATER, CORNER, 8, 10, 4)


# ---- duck ----------------------------------------------------------------------------------------------------------
HEAD, HR = Vector((.075, 0, .258)), .132


def duck(m):
    # body: a fat boat with a full chest and a tail that flicks up
    def body(rx, ry, z, x, tail=0):
        out = []
        for p in ell(10, rx, ry, z, x):
            back = max(0, (x - p.x) / rx)
            out.append(p + Vector((-.02 * back * (tail > 0), -p.y * .25 * back, tail * back ** 2.2)))
        return out
    loft(m, [body(.115, .085, -.06, -.02), body(.195, .148, .012, -.025, .015), body(.205, .158, .085, -.025, .06),
             body(.150, .118, .150, -.005, .085), body(.07, .062, .178, .03, .0)], "Duck")
    for s in (-1, 1):                                     # wings
        hull(m, [(.045, s * .125, .065), (.05, s * .13, .125), (.0, s * .168, .06), (-.02, s * .172, .115), (-.02, s * .12, .15),
                 (-.10, s * .150, .075), (-.165, s * .135, .155), (-.12, s * .10, .165)], "Duck")
    lat = (-62, -22, 18, 52)
    loft(m, [ell(10, HR * cos(radians(a)), HR * cos(radians(a)) * .97, HEAD.z + HR * sin(radians(a)), HEAD.x) for a in lat] +
         [ell(10, HR * .22, HR * .22, HEAD.z + HR * .97, HEAD.x)], "Duck")
    # a wide smiling beak: two lips
    hull(m, [(.185, -.062, .232), (.185, .062, .232), (.180, -.05, .272), (.180, .05, .272), (.245, -.050, .240), (.245, .050, .240),
             (.262, -.02, .247), (.262, .02, .247), (.215, 0, .268)], "Beak")
    hull(m, [(.180, -.045, .205), (.180, .045, .205), (.180, -.05, .230), (.180, .05, .230), (.228, -.032, .216), (.228, .032, .216),
             (.232, -.03, .230), (.232, .03, .230)], "Beak")
    for s in (-1, 1):
        d = Vector((cos(radians(47)) * cos(radians(17)), s * sin(radians(47)) * cos(radians(17)), sin(radians(17))))
        side = Vector((-d.y, d.x, 0)).normalized()
        up = d.cross(side)
        for r, h, at, slot, n in ((.030, .010, Vector(), "Eye", 7), (.0115, .015, up * .011 - side * .008 * s, "Trim", 4)):
            c = HEAD + d * (HR * .955) + at
            loft(m, [[c + (side * cos(tau * i / n) * .82 + up * sin(tau * i / n) * 1.12) * r * q + d * e for i in range(n)]
                     for q, e in ((1.15, -.02), (.9, h))], slot, lo=False)
    # the bandana: a thick roll round the neck and a big hemmed point down the back, the side the play camera sees
    loft(m, [ell(10, .112, .108, .138, .05), ell(10, .184, .172, .148, .045), ell(10, .160, .152, .170, .04), ell(10, .158, .150, .190, .04), ell(10, .112, .108, .207, .05)],
         ["Trim", "Trim", "Tint", "Tint"], False, False)

    def drape(k, lift):
        c = Vector((-.085, 0, 0))
        top = [(.0, .166, .148), (.0, -.166, .148), (-.115, -.122, .182), (-.232, 0, .232), (-.115, .122, .182), (-.04, 0, .212), (-.15, 0, .232)]
        top = [c + (Vector(p) - c) * k + Vector((0, 0, p[2] * (1 - k) + lift)) for p in top]
        return top + [p - Vector((0, 0, .022)) for p in top]
    hull(m, drape(1.0, 0), "Trim")
    hull(m, drape(.80, .008), "Tint")


register("Duck", "Duck=BathDuck Beak=BathBeak Tint=Cream Trim=Sugar Eye=PropBlack", duck)


# ---- tub and water -------------------------------------------------------------------------------------------------
def sheet(m, loops, points, slot_of, z=0.):
    """A flat sheet cut along closed loops and creased between loose points. slot_of(x, y) names each facet's slot, None leaves a hole."""
    verts, edges = [], []
    for loop in loops:
        s = len(verts)
        verts += [Vector((p[0], p[1])) for p in loop]
        edges += [(s + i, s + (i + 1) % len(loop)) for i in range(len(loop))]
    verts += [Vector((p[0], p[1])) for p in points]
    vs, _, fs, *_ = delaunay_2d_cdt(verts, edges, [], 0, 1e-5)
    bv = {}
    for f in fs:
        c = sum((vs[i] for i in f), Vector((0, 0))) / len(f)
        slot = slot_of(c.x, c.y)
        if slot:
            for i in f:
                if i not in bv:
                    bv[i] = m.bm.verts.new((vs[i].x, vs[i].y, z))
            a = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
            m.one_sided_faces.append((m.face([bv[i] for i in (f if a > 0 else f[::-1])], slot), Vector((0, 0, 1))))


def inside(loop, x, y):
    hit = False
    for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def tub(m):
    line = tub_line()
    # out from the water's edge, height: inside wall, roll, then the painted body curving in to its base
    prof = [(.02, -.5, "Enamel"), (.02, .12, "Enamel"), (.10, .34, "Enamel"), (.30, .48, "Enamel"), (.62, .5, "Enamel"), (.94, .40, "Enamel"),
            (1.16, .12, "Enamel"), (1.2, -.22, "Enamel"), (1.04, -.55, "Enamel"), (.72, -.7, "Paint"), (.50, -1.0, "Paint"), (.30, -3.2, "Paint"),
            (-.5, -5.2, "Paint"), (-2.0, -6.5, "Paint"), (-3.6, -7.0, "Paint")]
    rows = [K.add_ring(m, [p + n * o + Vector((0, 0, z)) for p, n in line]) for o, z, _ in prof]
    for a, b, q in zip(rows, rows[1:], prof):
        K.bridge(m, a, b, q[2])
    K.cap(m, rows[-1], "Paint", False)
    for sx in (-1, 1):                                    # claw feet: a scrolled leg on a ball with three toes
        for sy in (-1, 1):
            d = Vector((sx * .72, sy * .70, 0)).normalized()
            side = Vector((-d.y, d.x, 0))
            at = Vector((sx * 11.2, sy * 6.9, FLOOR))

            def ring(o, z, w, t):
                c = at + d * o + Vector((0, 0, z))
                return [c + side * w * cos(tau * i / 8 + pi / 8) + d * t * sin(tau * i / 8 + pi / 8) for i in range(8)]
            loft(m, [ring(-1.0, 3.6, 1.5, .5), ring(-.1, 2.9, 1.25, .55), ring(.45, 2.0, .75, .5), ring(.35, 1.2, .55, .45), ring(.5, .9, .7, .6)][::-1], "Feet")
            loft(m, [[p + at + d * .5 for p in ell(10, r, r, z)] for r, z in ((.42, 0), (.78, .28), (.86, .62), (.6, 1.05))], "Feet")
            for k in (-1, 0, 1):
                e = Matrix.Rotation(k * .75, 3, "Z") @ d
                f = Vector((-e.y, e.x, 0))
                c = at + d * .5
                hull(m, [c + e * o + f * w * s + Vector((0, 0, z)) for o, w, z in ((.5, .26, 1.15), (.95, .22, .95), (1.18, .15, .3), (.95, .2, .02), (.6, .24, .3)) for s in (-1, 1)], "Feet")


def water(m):
    rnd = m.rnd
    line = tub_line()
    # the soap scum round the edge: a jagged foam line, then a paler band
    edge, scum, pale = [], [], []
    fine = line_points(*WATER, CORNER, 24, 40, 14)
    for i, (p, n) in enumerate(fine):
        edge.append(tuple((p + n * .06)[:2]))
        scum.append(tuple((p - n * (rnd.uniform(.16, .26) if i % 2 else rnd.uniform(.42, .70)))[:2]))
    for i, (p, n) in enumerate(line):
        pale.append(tuple((p - n * (1.45 + (.35 if i % 2 else 0) + rnd.uniform(-.12, .12)))[:2]))
    flecks = []
    tries = 0
    while len(flecks) < 26 and tries < 4000:              # torn little scraps of suds, thicker toward the edges, none near the drain
        tries += 1
        x, y = rnd.uniform(-14.8, 14.8), rnd.uniform(-8.8, 8.8)
        if not inside(pale, x * 1.03, y * 1.05) or hypot(x, y) < 5.5 or (hypot(x / 14, y / 8) < .8 and rnd.random() < .72):
            continue
        if any(hypot(x - q[0], y - q[1]) < 1.9 for q in flecks):
            continue
        flecks.append((x, y))
    scraps = []
    for x, y in flecks:
        n, a0 = rnd.choice((5, 6, 7)), rnd.uniform(0, tau)
        rx, ry, t = rnd.uniform(.16, .42), rnd.uniform(.09, .18), rnd.uniform(0, pi)
        scraps.append([(x + cos(t) * u - sin(t) * v, y + sin(t) * u + cos(t) * v) for u, v in
                       ((rx * cos(a0 + tau * i / n) * rnd.uniform(.7, 1.1), ry * sin(a0 + tau * i / n) * rnd.uniform(.7, 1.1)) for i in range(n))])
    pts, tries = [], 0
    while tries < 5000:
        tries += 1
        x, y = rnd.uniform(-15, 15), rnd.uniform(-9, 9)
        if inside(pale, x * 1.05, y * 1.08) and all(hypot(x - q[0], y - q[1]) > 2.7 for q in pts):
            pts.append((x, y))

    def slot_of(x, y):
        if not inside(scum, x, y):
            return "Foam"
        if not inside(pale, x, y):
            return "Edge"
        return rnd.choice(("Water", "Water", "Light", "Deep"))
    sheet(m, [edge, scum, pale], pts, slot_of)
    for q in scraps:                                      # 6 mm up: laid on, so the big facets stay whole
        c = Vector((sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q), 0))
        loft(m, [[c + (Vector((p[0], p[1], 0)) - c) * k + Vector((0, 0, z)) for p in q] for k, z in ((1, -.01), (.95, .006))], "Foam", lo=False)
    return [K.collision_box(m.name, (WATER[0], WATER[1], .5), (0, 0, -.25))]


# ---- the obstacles -------------------------------------------------------------------------------------------------
def bubble(m, o, r, n=8, low=-20, slot="Foam", turn=0.):
    """A faceted soap bubble cut off at angle low."""
    lat = [a for a in (-50, -15, 22, 58) if a > low + 8]
    loft(m, [ell(n, r * cos(radians(a)), r * cos(radians(a)), o[2] + r * sin(radians(a)), o[0], o[1], turn) for a in [low] + lat] +
         [ell(n, r * .2, r * .2, o[2] + r * .98, o[0], o[1], turn)], slot)


def slab_rings(o, levels, rnd=None, j=0.):
    return [[Vector(p) for p in o.ring(i, z, rnd, j)] for i, z in levels]


def soap(m):
    o = K.Outline(2.5, 1.5, r=.52, seg=3, step=1.0)
    rings = slab_rings(o, [(.14, 0), (.03, .10), (0, .26), (.05, .42), (.20, .55), (.36, .6)])
    loft(m, rings, "Soap", hi=False)
    # a pressed oval in the top, with a raised bar inside
    n = o.count()
    top = [m.bm.verts.new(p) for p in rings[-1]]
    dip = [Vector((p.x * .78, p.y * .66, .6)) for p in rings[-1]]
    a, b = K.add_ring(m, dip), K.add_ring(m, [Vector((p.x * .95, p.y * .90, .535)) for p in dip])
    K.bridge(m, top, a, "Soap"), K.bridge(m, a, b, "Dark"), K.cap(m, b, "Dark")
    bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts[:], dist=.0005)
    loft(m, [[Vector((p.x * .55, p.y * .32, z)) for p in dip] for z in (.53, .585)], "Soap", lo=False)
    for k, (x, y, z, r) in enumerate(((.78, .40, .55, .25), (1.0, .14, .50, .19), (.56, .58, .50, .17), (.92, .52, .36, .20), (.70, .2, .60, .13),
                                      (-1.02, -.44, .48, .17), (-.84, -.60, .40, .13), (-1.16, .30, .06, .17), (-1.24, .08, .04, .12), (.3, -.74, .05, .14))):
        bubble(m, (x, y, z), r, 8, -30, turn=k)
    hullpts = [p for i, z in ((.10, 0), (.0, .26), (.05, .42), (.36, .6)) for p in o.ring(i, z)]
    return K.collision_hulls(m.name, [hullpts])


def sponge(m):
    rnd = m.rnd
    # a rounded brick with a pinched waist, cut into big facets, holes sunk into every face

    def edge_pull(x, y):
        return 1 - .07 * (1 - abs(x)) * (abs(y) > .9)
    levels = [(.93, 0), (1.0, .10), (1.0, .68), (.92, .8)]
    o = K.Outline(3.0, 2.0, r=.34, seg=2, step=.62)
    rings = [[Vector((p[0] * k, p[1] * k * edge_pull(p[0] / 1.5, p[1]), z)) for p in o.ring(0, 0)] for k, z in levels]
    loft(m, rings, "Sponge", hi=False)
    # the top is a sheet with the holes left out, so they are real dents
    top = [tuple(p[:2]) for p in rings[-1]]
    holes = []
    for x, y, r in ((-1.0, .5, .20), (-.52, -.44, .17), (-.36, .52, .12), (.10, .10, .22), (.62, .58, .15), (.95, -.18, .19), (.50, -.60, .13),
                    (-1.10, -.32, .12), (1.12, .42, .10), (-.70, .08, .09), (-.05, -.68, .09), (.55, .02, .08)):
        a0 = rnd.uniform(0, tau)
        holes.append([(x + r * cos(a0 + tau * i / 7) * rnd.uniform(.85, 1.1), y + r * .85 * sin(a0 + tau * i / 7) * rnd.uniform(.85, 1.1)) for i in range(7)])
    sheet(m, [top] + holes, [], lambda x, y: None if any(inside(h, x, y) for h in holes) else "Sponge", .8)
    for h in holes:
        c = Vector((sum(p[0] for p in h) / 7, sum(p[1] for p in h) / 7))
        rows = [K.add_ring(m, [(c.x + (p[0] - c.x) * k, c.y + (p[1] - c.y) * k, z) for p in h]) for k, z in ((1, .8), (.72, .68))]
        for i in range(7):
            f = m.face((rows[0][i], rows[0][(i + 1) % 7], rows[1][(i + 1) % 7], rows[1][i]), "Hole")
            m.one_sided_faces.append((f, Vector((c.x - (h[i][0] + h[(i + 1) % 7][0]) / 2, c.y - (h[i][1] + h[(i + 1) % 7][1]) / 2, .1))))
        mid = m.bm.verts.new((c.x, c.y, .665))
        for i in range(7):
            m.one_sided_faces.append((m.face((rows[1][i], rows[1][(i + 1) % 7], mid), "Hole"), Vector((0, 0, 1))))
    for x, y, z, nx_, ny_, r in ((-.9, -1, .42, 0, -1, .13), (-.2, -1, .30, 0, -1, .10), (.45, -1, .50, 0, -1, .14), (1.0, -1, .28, 0, -1, .09),
                                 (-.6, 1, .32, 0, 1, .12), (.2, 1, .48, 0, 1, .14), (.9, 1, .36, 0, 1, .10),
                                 (1.5, -.4, .45, 1, 0, .13), (1.5, .35, .30, 1, 0, .10), (-1.5, .3, .46, -1, 0, .13), (-1.5, -.35, .30, -1, 0, .10)):
        yy = y * edge_pull(x / 1.5, y)                    # flat dark pores, a hair proud of the sides
        out, up = Vector((nx_, ny_, 0)), Vector((0, 0, 1))
        side = up.cross(out)
        c = Vector((x, yy, z)) + out * .008
        m.one_sided([c + side * r * cos(tau * i / 7) + up * r * sin(tau * i / 7) for i in range(7)], "Hole", out)
    return K.collision_hulls(m.name, [[p for r in rings for p in r]])


FLOAT_R, FLOAT_W, FLOAT_H = 1.06, .44, .4                 # middle of the tube, half its width, half its height


def swim_ring(m):
    n, k = 32, 8

    def sec(a, grow=0.):
        out = []
        for j in range(k):
            b = tau * (j + .5) / k
            out.append(Vector(((FLOAT_R + (FLOAT_W + grow) * cos(b)) * cos(a), (FLOAT_R + (FLOAT_W + grow) * cos(b)) * sin(a),
                               FLOAT_H + (FLOAT_H + grow) * sin(b) / cos(pi / k))))
        return out
    rows = [K.add_ring(m, sec(tau * i / n)) for i in range(n)]
    for i in range(n):
        K.bridge(m, rows[i], rows[(i + 1) % n], "Foam" if i % 8 in (0, 1, 2) else "Ring")
    a = tau * 5.5 / n                                     # the valve
    c = Vector((FLOAT_R * cos(a), FLOAT_R * sin(a), 2 * FLOAT_H - .03))
    loft(m, [[c + Vector((r * cos(tau * i / 8), r * sin(tau * i / 8), z)) for i in range(8)] for r, z in ((.10, 0), (.10, .05), (.055, .06), (.055, .13))], "Foam", lo=False)
    hulls = [[p for a in (tau * i / 12, tau * (i + 1) / 12) for p in sec(a)] for i in range(12)]
    return K.collision_hulls(m.name, hulls)


# ---- drain, plug, chain --------------------------------------------------------------------------------------------
def drain(m):
    """Lies on the water: 25 mm at its highest, so a ball rolls over it without seeming to."""
    n = 24
    loft(m, [ell(n, 1.0, 1.0, -.05), ell(n, 1.0, 1.0, .010), ell(n, .94, .94, .025), ell(n, .70, .70, .025), ell(n, .64, .64, .008)], "Chrome", False, False)
    m.one_sided([p for p in ell(n, .64, .64, .008)], "Grate", (0, 0, 1))
    loft(m, [ell(12, .17, .17, .008), ell(12, .17, .17, .020), ell(12, .13, .13, .025)], "Chrome", lo=False)
    for i in range(6):                                    # spokes
        a = tau * (i + .5) / 6
        d, s = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        rows = [[d * o + s * w * t + Vector((0, 0, z)) for o, t in ((.14, -1), (.67, -1), (.67, 1), (.14, 1))] for w, z in ((.045, .008), (.035, .020))]
        loft(m, rows, "Chrome", lo=False)


def torus(m, slot, c, u, v, R, r, n=12, k=6):
    w = u.cross(v)
    rows = [K.add_ring(m, [c + (u * cos(tau * i / n) + v * sin(tau * i / n)) * (R + r * cos(tau * j / k)) + w * r * sin(tau * j / k) for j in range(k)]) for i in range(n)]
    for i in range(n):
        K.bridge(m, rows[i], rows[(i + 1) % n], slot)


def plug(m):
    n = 16
    loft(m, [ell(n, .36, .36, 0), ell(n, .40, .40, .07), ell(n, .45, .45, .08), ell(n, .45, .45, .125), ell(n, .40, .40, .15), ell(n, .16, .16, .165)], "Plug")
    loft(m, [ell(10, .13, .13, .15), ell(10, .13, .13, .20), ell(10, .08, .08, .225)], "Chrome", lo=False)
    torus(m, "Chrome", Vector((0, 0, .31)), Vector((1, 0, 0)), Vector((0, 0, 1)), .10, .024)


def chain(m):
    for k in range(5):
        z = .1 + .2 * k
        loft(m, [ell(8, r, r, z + h) for r, h in ((.018, -.045), (.042, -.018), (.042, .018), (.018, .045))], "Chrome")
        loft(m, [ell(5, .011, .011, z - .1), ell(5, .011, .011, z + .1)], "Chrome", False, False)


# ---- foam ----------------------------------------------------------------------------------------------------------
def fleck(m):
    rnd = m.rnd
    pts = [Vector((.10 * cos(tau * i / 7) * rnd.uniform(.75, 1.05), .10 * sin(tau * i / 7) * rnd.uniform(.6, 1.0), 0)) for i in range(7)]
    loft(m, [[p + Vector((0, 0, -.004)) for p in pts], [p * .92 + Vector((0, 0, .010)) for p in pts]], "Foam")


def bubbles(m):
    for k, (x, y, z, r) in enumerate(((0, .02, .30, .42), (.42, .12, .18, .30), (-.40, .14, .16, .29), (.10, -.42, .15, .28), (-.14, .46, .14, .25),
                                      (-.36, -.28, .10, .22), (.42, -.24, .10, .22), (.36, .44, .08, .19), (.02, .06, .70, .18), (.58, .34, .04, .13),
                                      (-.62, -.10, .05, .13), (.28, -.12, .50, .16), (-.60, .40, .03, .11))):
        low = max(-50, -degrees(asin(min(1, z / r))))
        bubble(m, (x, y, z), r, 9 if r > .24 else 7, low, "Foam" if k % 3 else "Shade" if r < .24 else "Foam", turn=k * .9)


def patch_ring(m):
    """Suds in a ring of radius 4.5: low enough to roll through (0.2 high, a few bubbles 0.32), with gaps so it reads as froth."""
    rnd = m.rnd
    n = 54
    for i in range(n):
        a = tau * (i + rnd.uniform(-.2, .2)) / n
        big = i % 9 == 0
        r = rnd.uniform(.26, .30) if big else rnd.uniform(.15, .24)
        R = 4.5 + rnd.uniform(-.09, .09)
        z = .02 if big else -.03
        bubble(m, (R * cos(a), R * sin(a), z), r, 8 if big else 7, -5 if big else 8, "Foam", turn=i)
        if i % 2:
            r2, R2 = rnd.uniform(.07, .12), 4.5 + rnd.choice((-1, 1)) * rnd.uniform(.26, .42)
            bubble(m, (R2 * cos(a + .05), R2 * sin(a + .05), 0), r2, 6, 0, "Shade", turn=i)


register("Tub", "Enamel=Enamel Paint=BathTubPaint Feet=Brass", tub)
register("Water", "Water=BathWater Light=BathWaterLight Deep=BathWaterDeep Edge=BathWaterEdge Foam=BathFoam", water, 11)
register("Soap", "Soap=BathSoap Dark=BathSoapDark Foam=BathFoam", soap)
register("Sponge", "Sponge=Sponge Hole=BathSpongeHole", sponge)
register("Float", "Ring=BathTowel Foam=BathFoam", swim_ring)
register("Drain", "Chrome=BathChrome Grate=PropMetalDark", drain)
register("Plug", "Plug=BathPlug Chrome=BathChrome", plug)
register("Chain", "Chrome=BathChrome", chain)
register("Fleck", "Foam=BathFoam", fleck)
register("Bubbles", "Foam=BathFoam Shade=BathFoamShade", bubbles)
register("PatchRing", "Foam=BathFoam Shade=BathFoamShade", patch_ring)


# ---- the room ------------------------------------------------------------------------------------------------------
def box(m, slot, c, size, bevel=.0, yaw=0.):
    """A block, with its vertical and horizontal edges cut when bevel is given."""
    if bevel:
        f = K.chamfer_box(m, (0, 0, 0), size, bevel, slot)
        rot = Matrix.Rotation(yaw, 3, "Z")
        for v in {v for q in f for v in q.verts}:
            v.co = Vector(c) + rot @ v.co
        return
    rot = Matrix.Rotation(yaw, 3, "Z")
    loft(m, [[Vector(c) + rot @ Vector((x * size[0] / 2, y * size[1] / 2, z * size[2] / 2)) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for z in (-1, 1)], slot)


def tile(m, slot, o, u, v, w, h, deep=.12, bevel=.16):
    """One bevelled tile on a wall: o its corner on the grout, u and v its edges."""
    out = Vector(u).cross(Vector(v))
    lo = [o, o + u * w, o + u * w + v * h, o + v * h]
    hi = [o + u * bevel + v * bevel, o + u * (w - bevel) + v * bevel, o + u * (w - bevel) + v * (h - bevel), o + u * bevel + v * (h - bevel)]
    a, b = K.add_ring(m, lo), K.add_ring(m, [p + out * deep for p in hi])
    for i in range(4):
        m.one_sided_faces.append((m.face((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]), slot), out + (((lo[i] + lo[(i + 1) % 4]) / 2) - (lo[0] + lo[2]) / 2).normalized()))
    m.one_sided_faces.append((m.face(b, slot), out))


Y, Z = Vector((0, 1, 0)), Vector((0, 0, 1))
MIX = ("Tile", "Rose", "Tile", "TileAlt", "Tile", "Rose", "TileAlt", "Tile", "Tile", "Rose", "TileAlt")


def tiles(m, y0, y1, z0, z1, x=0., size=2.5, hole=None, seed=0):
    """Tiles facing +X on a flat of grout. hole = (y0, y1, z0, z1) is left open."""
    ny, nz = round((y1 - y0) / size), round((z1 - z0) / size)
    w, h, g = (y1 - y0) / ny, (z1 - z0) / nz, .09
    for i in range(ny):
        for j in range(nz):
            a, b = y0 + w * i, z0 + h * j
            if hole and a + w > hole[0] + .01 and a < hole[1] - .01 and b + h > hole[2] + .01 and b < hole[3] - .01:
                continue
            m.one_sided([(x, a, b), (x, a + w, b), (x, a + w, b + h), (x, a, b + h)], "Grout", (1, 0, 0))
            tile(m, MIX[(i * 7 + j * 4 + (i * j) % 3 + seed) % 11], Vector((x, a + g, b + g)), Y, Z, w - 2 * g, h - 2 * g)


def bar(m, slot, a, b, r, n=8):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    loft(m, [[p + (u * cos(tau * i / n) + v * sin(tau * i / n)) * r for i in range(n)] for p in (a, b)], slot)


def tube(m, slot, path, radii, n=8, up=Vector((0, 1, 0))):
    rings = []
    for i, p in enumerate(path):
        d = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
        u = up
        v = d.cross(u).normalized()
        rings.append([Vector(p) + (u * cos(tau * (k + .5) / n) + v * sin(tau * (k + .5) / n)) * radii[i] for k in range(n)])
    loft(m, rings, slot)


def wall(m):
    tiles(m, -10, 10, 0, 20)
    for y in (-6.2, 6.2):                                 # rail, held off the wall at both ends
        bar(m, "Chrome", (0, y, 17.6), (.2, y, 17.6), .75)
        bar(m, "Chrome", (.1, y, 17.6), (1.7, y, 17.6), .28)
        loft(m, [[Vector((1.7, y, 17.6)) + Vector((cos(tau * i / 8) * r, h, sin(tau * i / 8) * r)) for i in range(8)] for r, h in ((.3, -.5), (.5, -.25), (.5, .25), (.3, .5))], "Chrome")
    bar(m, "Chrome", (1.7, -6.3, 17.6), (1.7, 6.3, 17.6), .26)
    # a towel folded over the rail, in soft folds
    n = 9
    for x0, z0 in ((2.2, 10.6), (1.1, 12.4)):
        ring = lambda z, k: [Vector((x0 + (.16 if i % 2 else -.10) * k + t, -3.9 + 7.8 * i / (n - 1), z)) for t, seq in ((.16, range(n)), (-.16, range(n - 1, -1, -1))) for i in seq]
        loft(m, [ring(z0, 1.5), ring(z0 + .9, 1.3), ring(z0 + 1.0, 1.3), ring(z0 + 1.7, 1.15), ring(z0 + 1.8, 1.15), ring(17.3, .4), ], ["Towel", "Towel", "Stripe", "Towel", "Towel"])
    loft(m, [[Vector((1.65 + r * cos(pi * i / 6), y, 17.3 + r * 1.05 * sin(pi * i / 6))) for r, seq in ((.75, range(7)), (.40, range(6, -1, -1))) for i in seq] for y in (-3.9, 3.9)], "Towel")


WIN = (-7.5, 7.5, 10.0, 20.0)


def wall_window(m):
    tiles(m, -10, 10, 0, 20, hole=WIN, seed=3)
    y0, y1, z0, z1 = WIN
    z1 -= .02
    for y in (y0 + .35, y1 - .35):
        box(m, "Frame", (-.35, y, (z0 + z1) / 2), (1.9, .9, z1 - z0), .12)
    box(m, "Frame", (-.35, 0, z1 - .4), (1.9, y1 - y0, .8), .12)
    box(m, "Frame", (.5, 0, z0 + .05), (3.4, y1 - y0 + 1.6, .7), .18)
    box(m, "Frame", (-.7, 0, (z0 + z1) / 2), (.6, .5, z1 - z0 - .8))
    box(m, "Frame", (-.7, 0, z0 + 6.4), (.55, y1 - y0 - 1.4, .45))
    # a short blind, rolled most of the way up
    bar(m, "Blind", (.75, y0 + .4, z1 - .55), (.75, y1 - .4, z1 - .55), .5, 10)
    box(m, "Blind", (.95, 0, z1 - 1.5), (.1, y1 - y0 - 1.0, 1.7))
    box(m, "Frame", (.95, 0, z1 - 2.4), (.22, y1 - y0 - .8, .28))


def wall_top(m):
    tiles(m, -10, 10, 0, 2.5, seed=5)
    box(m, "Trim", (.12, 0, 2.85), (.9, 20, .7), .14)
    m.one_sided([(0, -10, 3.1), (0, 10, 3.1), (0, 10, 20), (0, -10, 20)], "Paint", (1, 0, 0))


LEDGE_H, LEDGE_D = 9.0, 10.0


def ledge(m):
    tiles(m, -10, 10, 0, 8.1, LEDGE_D - .5, 2.5, seed=2)
    prof = [(0, LEDGE_H), (LEDGE_D - .32, LEDGE_H), (LEDGE_D, LEDGE_H - .28), (LEDGE_D, LEDGE_H - .72), (LEDGE_D - .22, LEDGE_H - .95), (LEDGE_D - .5, LEDGE_H - .95)]
    for (a, c), (b, d) in zip(prof, prof[1:]):
        for k in range(4):
            y = -10 + 5 * k
            m.one_sided([(a, y, c), (b, y, d), (b, y + 5, d), (a, y + 5, c)], "Top", (d - c < -.01 and 1 or 0, 0, 1) if d >= LEDGE_H - .3 else (1, 0, -.4) if d > LEDGE_H - .9 else (.3, 0, -1))


def floor(m):
    X = Vector((1, 0, 0))
    m.one_sided([(-40, -30, -.12), (40, -30, -.12), (40, 30, -.12), (-40, 30, -.12)], "Joint", (0, 0, 1))
    for i in range(16):
        for j in range(12):
            tile(m, "Alt" if (i + j) % 2 else "Floor", Vector((-40 + 5 * i + .1, -30 + 5 * j + .1, -.12)), X, Y, 4.8, 4.8, .12, .16)


def mat(m):
    o = K.Outline(12.0, 6.0, r=1.0, seg=3, step=1.0)
    loft(m, slab_rings(o, [(.1, 0), (0, .12), (.12, .34), (.5, .42)], m.rnd, .03), "Mat")
    loft(m, slab_rings(K.Outline(10.2, 4.2, r=.7, seg=3, step=1.0), [(0, .40), (.05, .48)]), "Stripe", lo=False)
    loft(m, slab_rings(K.Outline(9.2, 3.2, r=.5, seg=3, step=1.0), [(0, .46), (.05, .54)], m.rnd, .02), "Mat", lo=False)


def taps(m):
    loft(m, slab_rings(K.Outline(1.5, 5.6, r=.45, seg=2, step=2.2), [(.0, 0), (0, .28), (.14, .42)]), "Chrome")
    at = lambda prof, x, y, n=10: [[Vector((x + r * cos(tau * (i + .5) / n), y + r * sin(tau * (i + .5) / n), z)) for i in range(n)] for r, z in prof]
    loft(m, at([(.62, .4), (.50, .62), (.40, .9), (.38, 2.35), (.50, 2.5), (.50, 2.75), (.34, 2.95), (.30, 3.55), (.42, 3.65), (.42, 3.9), (.2, 4.0)], 0, 0), "Chrome")
    tube(m, "Chrome", [(.1, 0, 2.62), (.8, 0, 2.98), (1.7, 0, 3.05), (2.5, 0, 2.75), (2.95, 0, 2.15), (3.02, 0, 1.75)], [.40, .40, .38, .36, .35, .35], 8)
    loft(m, at([(.36, 1.42), (.44, 1.48), (.44, 1.74), (.36, 1.80)], 3.03, 0, 10), "Chrome")
    m.one_sided([Vector((3.03 + .26 * cos(tau * i / 8), .26 * sin(tau * i / 8), 1.415)) for i in range(8)], "Dark", (0, 0, -1))
    for s, cap in ((-1, "Hot"), (1, "Cold")):
        y = s * 1.95
        loft(m, at([(.56, .4), (.44, .62), (.33, .85), (.33, 1.75), (.46, 1.9), (.46, 2.12), (.28, 2.25), (.28, 2.45)], 0, y, 8), "Chrome")
        for k in range(4):                                # cross handle: four china arms
            d = Vector((cos(pi / 2 * k + .5), sin(pi / 2 * k + .5), 0))
            c = Vector((0, y, 2.62))
            tube(m, "Handle", [c + d * .1, c + d * .72, c + d * .80, c + d * 1.08, c + d * 1.16], [.13, .16, .25, .25, .14], 7, Z)
        loft(m, at([(.30, 2.42), (.36, 2.5), (.36, 2.78), (.27, 2.86)], 0, y, 8), "Chrome")
        loft(m, at([(.22, 2.84), (.22, 2.94), (.12, 2.99)], 0, y, 8), cap, lo=False)


def flat_ring(rx, ry, z, n=14, p=2.6):
    f = lambda c: abs(c) ** (2 / p) * (1 if c > 0 else -1)
    return [Vector((rx * f(cos(tau * i / n)), ry * f(sin(tau * i / n)), z)) for i in range(n)]


def label(m, slot, rx, ry, z0, z1, n=14, arc=2, p=2.6, side=1):
    """A panel standing just off the front (+X) of a flat_ring bottle."""
    a, b = flat_ring(rx + .03, ry + .03, z0, n, p), flat_ring(rx + .03, ry + .03, z1, n, p)
    ids = [i % n for i in range(-arc, arc + 1)]
    for i, j in zip(ids, ids[1:]):
        m.one_sided([a[i], a[j], b[j], b[i]], slot, (a[i] + a[j]).normalized())


def bottle(m):
    """Shampoo: flat, broad shouldered, 6.4 tall."""
    prof = [(.80, 1.25, 0), (.92, 1.42, .22), (.98, 1.55, 2.2), (.94, 1.5, 4.0), (.74, 1.15, 4.75), (.42, .55, 5.05)]
    loft(m, [flat_ring(a, b, z) for a, b, z in prof], "Body")
    label(m, "Label", .985, 1.555, 1.0, 3.5, arc=3)
    label(m, "Band", 1.0, 1.57, 1.45, 1.75, arc=3)
    loft(m, [ell(10, r, r, z) for r, z in ((.50, 5.0), (.62, 5.05), (.62, 6.2), (.50, 6.4))], "Cap", lo=False)


def pump_bottle(m):
    """Hand soap: round, two-tone, 5.6 tall."""
    prof = [(1.02, 0), (1.18, .2), (1.18, 1.2), (1.18, 2.7), (1.10, 3.1), (.62, 3.75), (.46, 3.85)]
    loft(m, [ell(12, r, r, z, turn=tau / 24) for r, z in prof], ["Body", "Body", "Label", "Body", "Body", "Body"])
    loft(m, [ell(10, r, r, z) for r, z in ((.52, 3.8), (.60, 3.85), (.60, 4.35), (.50, 4.45))], "Cap", lo=False)
    loft(m, [ell(8, r, r, z) for r, z in ((.15, 4.4), (.15, 5.1))], "Cap", False, False)
    tube(m, "Cap", [(-.45, 0, 5.28), (.35, 0, 5.32), (1.0, 0, 5.22), (1.28, 0, 4.92)], [.30, .32, .20, .15], 8)


def jar(m):
    """A glass jar of bath salts with a cork lid, 2.6 tall."""
    loft(m, [ell(12, r, r, z) for r, z in ((.95, 0), (1.10, .15), (1.10, 1.2))], "Salt")
    loft(m, [ell(12, r, r, z) for r, z in ((1.10, 1.2), (1.10, 1.85), (.86, 2.1))], "Glass", False)
    loft(m, [ell(10, r, r, z) for r, z in ((.80, 2.08), (.90, 2.15), (.90, 2.5), (.80, 2.6))], "Cork", lo=False)


def folded(m, slot, stripe, c, size, yaw):
    """One folded towel: a soft slab whose front (+X) shows the fold."""
    o = K.Outline(size[0], size[1], r=.3, seg=2, step=2.4)
    rot = Matrix.Rotation(yaw, 3, "Z")
    h = size[2]
    loft(m, [[Vector(c) + rot @ Vector(p) for p in o.ring(i, z)] for i, z in ((.22, 0), (.02, h * .18), (0, h * .42), (.10, h * .5), (0, h * .58), (.02, h * .82), (.22, h))], slot)
    loft(m, [[Vector(c) + rot @ Vector((x, y, z)) for x, y in ((size[0] / 2 + .02, -.5), (size[0] / 2 + .02, .5), (-size[0] / 2 - .02, .5), (-size[0] / 2 - .02, -.5))] for z in (h * .16, h * 1.015)], stripe)


def towels(m):
    folded(m, "Towel", "Stripe", (0, 0, 0), (4.0, 5.2, 1.15), .04)
    folded(m, "Rose", "Stripe", (0, 0, 1.13), (3.8, 5.0, 1.05), -.06)
    folded(m, "Stripe", "Towel", (0, 0, 2.16), (3.6, 4.8, .95), .08)


def shelf(m):
    """12 long, stands off the wall by 4: a board on two brackets with rolled towels, a jar and a bottle on it."""
    box(m, "Wood", (2.0, 0, 0), (4.0, 12, .55), .14)
    for y in (-4.2, 4.2):
        tube(m, "Chrome", [(.1, y, -2.6), (.9, y, -2.3), (2.6, y, -.9), (3.0, y, -.3)], [.22] * 4, 6)
        bar(m, "Chrome", (0, y, -2.6), (.25, y, -2.6), .5)
    for y, z, s in ((-3.9, 1.12, "Towel"), (-2.2, 1.12, "Rose"), (-3.05, 2.56, "White")):
        n = 12                                            # a rolled towel, end on, with its spiral
        rows = [[Vector((x, y + r * cos(tau * i / n), z + r * sin(tau * i / n))) for i in range(n)] for x, r in ((.6, .74), (.75, .85), (3.45, .85), (3.6, .74))]
        loft(m, rows, s)
        for r in (.52, .26):
            loft(m, [[Vector((x, y + q * cos(tau * i / n), z + q * sin(tau * i / n))) for i in range(n)] for x, q in ((3.58, r), (3.66, r - .03))], "Rose" if s != "Rose" and r > .5 else "White")
    for x, y, r in ((2.0, 1.2, .9),):
        loft(m, [ell(10, a, a, z, x, y) for a, z in ((.8, .27), (r, .4), (r, 1.9), (.7, 2.15))], "Glass")
        loft(m, [ell(10, a, a, z, x, y) for a, z in ((.72, 2.1), (.72, 2.5), (.6, 2.6))], "Wood", lo=False)
    loft(m, [ell(10, a, a, z, 2.0, 4.0) for a, z in ((.95, .27), (1.05, .4), (1.05, 2.4), (.5, 3.0))], "Rose")
    loft(m, [ell(8, a, a, z, 2.0, 4.0) for a, z in ((.5, 2.95), (.5, 3.7), (.4, 3.8))], "White", lo=False)


def brush_cup(m):
    loft(m, [ell(12, r, r, z) for r, z in ((1.05, 0), (1.15, .15), (1.28, 3.0), (1.32, 3.1), (1.18, 3.1), (1.08, 1.4))], ["Cup", "Cup", "Band", "Cup", "Cup"], hi=False)
    m.one_sided(ell(12, 1.09, 1.09, 1.5), "Cup", (0, 0, 1))
    for lean, yaw, slot in ((.24, .5, "Towel"), (.26, 3.5, "Rose")):
        rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(lean, 3, "Y")
        put = lambda x, y, z: rot @ Vector((x, y, z)) + Vector((0, 0, 1.6))
        sec = lambda z, a, b: [put(a * cos(tau * i / 8 + pi / 8), b * sin(tau * i / 8 + pi / 8), z) for i in range(8)]
        loft(m, [sec(z, a, b) for z, a, b in ((0, .16, .22), (2.6, .16, .24), (3.4, .12, .15), (3.9, .15, .30), (5.2, .15, .32), (5.4, .10, .22))], slot)
        loft(m, [[put(x, sy * w, sz) for sy, sz in ((-1, 4.0), (1, 4.0), (1, 5.15), (-1, 5.15))] for x, w in ((.12, .25), (.62, .27))], "Bristle", lo=False)


def slipper(m):
    """A fluffy slipper, 5 long, toe toward +X. Mirror it on Y for the other foot."""
    def sole(k, z, dy=0.):
        pts = ((2.5, .1), (2.2, .85), (1.2, 1.15), (0, .95), (-1.3, .80), (-2.2, .72), (-2.55, 0), (-2.2, -.70), (-1.3, -.74), (0, -.80), (1.2, -.95), (2.15, -.72))
        return [Vector((x * k, y * k + dy, z)) for x, y in pts]
    loft(m, [sole(.94, 0), sole(1, .14), sole(1, .40), sole(.95, .5)], "Sole")
    m.one_sided([p for p in sole(.84, .52)], "Lining", (0, 0, 1))
    n = 7                                                 # the upper: arches over the toe half
    arcs = []
    for x, w0, w1, h in ((2.62, -.30, .42, .50), (2.28, -.80, .95, 1.10), (1.2, -1.04, 1.24, 1.62), (.35, -.93, 1.09, 1.82), (.05, -.90, 1.04, 1.75)):
        c, r = (w0 + w1) / 2, (w1 - w0) / 2
        arcs.append([Vector((x, c + r * cos(pi * i / (n - 1)), .24 + (h - .24) * sin(pi * i / (n - 1)))) for i in range(n)])
    rows = [K.add_ring(m, a) for a in arcs]
    for a, b in zip(rows, rows[1:]):
        for i in range(n - 1):
            m.one_sided_faces.append((m.face((a[i], a[i + 1], b[i + 1], b[i]), "Upper"), (a[i].co + b[i + 1].co) / 2 - Vector((1, .08, .2))))
    m.one_sided_faces.append((m.face(rows[0], "Upper"), Vector((1, 0, .2))))
    for i in range(n - 1):                                # a fluffy cuff round the opening
        a, b = arcs[-1][i], arcs[-1][i + 1]
        c = (a + b) / 2
        bubble(m, (c.x - .02, c.y, c.z), .36, 7, -70, "Lining", turn=i)


TILES = "Tile=BathTilePale TileAlt=BathTileSage Rose=BathTileRose Grout=Grout"
register("Taps", "Chrome=BathChrome Handle=China Hot=CandyRed Cold=ChinaBlue Dark=PropMetalDark", taps)
register("Wall", TILES + " Chrome=BathChrome Towel=BathTowel Stripe=BathFoam", wall)
register("WallPlain", TILES, lambda m: tiles(m, -10, 10, 0, 20, seed=6))
register("WallWindow", TILES + " Frame=China Blind=BathTowel", wall_window)
register("WallTop", TILES + " Trim=China Paint=BathWall", wall_top)
register("Ledge", TILES + " Top=Enamel", ledge)
register("Floor", "Floor=BathFloor Alt=BathFloorAlt Joint=BathFloorJoint", floor)
register("Mat", "Mat=BathMat Stripe=BathTowel", mat)
register("Bottle", "Body=BathBottleSage Label=BathLabel Band=BathBottleRose Cap=China", bottle)
register("PumpBottle", "Body=BathBottleRose Label=BathLabel Cap=ChinaBlue", pump_bottle)
register("Jar", "Salt=BathSoap Glass=Glass Cork=Worktop", jar)
register("Shelf", "Wood=Worktop Chrome=BathChrome Towel=BathTowel Rose=BathBottleRose White=BathFoam Glass=Glass", shelf)
register("Towels", "Towel=BathTowel Rose=BathBottleRose Stripe=BathLabel", towels)
register("BrushCup", "Cup=China Band=BathBottleSage Towel=BathTowel Rose=BathBottleRose Bristle=BathFoam", brush_cup)
register("Slipper", "Upper=BathBottleRose Lining=BathFoam Sole=BathLabel", slipper)
