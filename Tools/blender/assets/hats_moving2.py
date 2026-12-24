"""Hats with moving parts, second batch: WingedHelm, Windmill, Jelly, CuckooClock, Crab, WeatherVane. 1 unit = 1 m.

Same conventions as hats.py: origin at the ball's centre, +X forward, slot "Tint" takes the player's trim colour.
SM_HatPart_<Hat>_<Part> is a moving piece; its origin is its own pivot. PARTS says where each pivot sits (and a sample turn
for wear_preview.py --phase), MOTION how it moves at run time (Saved/Customise2/CONTRACT.md).
"""
import math
import bmesh
from mathutils import Vector, Matrix, Quaternion
from kit_lib import *
from hats import lathe, dome, blob, tube, ring_pts, mi, TINT


def rad(*a):
    return [math.radians(v) for v in a]


def turn(axis, deg):
    """The Euler angles (degrees) of a turn about any axis, as PARTS wants them."""
    return tuple(math.degrees(v) for v in Quaternion(Vector(axis).normalized(), math.radians(deg)).to_euler())


class posed:
    """with posed(m, matrix): everything built inside is moved by the matrix afterwards."""
    def __init__(self, m, matrix):
        self.m, self.matrix = m, matrix

    def __enter__(self):
        self.m.bm.verts.ensure_lookup_table()
        self.first = len(self.m.bm.verts)

    def __exit__(self, *_):
        vs = self.m.bm.verts
        vs.ensure_lookup_table()
        bmesh.ops.transform(self.m.bm, matrix=self.matrix, verts=[vs[i] for i in range(self.first, len(vs))])


def slab(m, outline, thick, slot, o=(0, 0, 0), u=(0, 1, 0), v=(0, 0, 1), side=None):
    """A flat cut-out: outline [(a, b)] on the plane o + a u + b v, `thick` through."""
    o, u, v = Vector(o), Vector(u).normalized(), Vector(v).normalized()
    w = u.cross(v).normalized() * thick / 2
    a = add_ring(m, [o + u * p + v * q - w for p, q in outline])
    b = add_ring(m, [o + u * p + v * q + w for p, q in outline])
    m.face(a[::-1], slot)
    bridge(m, a, b, side or slot)
    m.face(b, slot)


def leaf(m, outline, thick, slot, o=(0, 0, 0), u=(0, 1, 0), v=(0, 0, 1), peak=None):
    """A cut-out with sharp edges, raised to a point on both faces: feathers, leaves, claws. Must be star-shaped about `peak`."""
    o, u, v = Vector(o), Vector(u).normalized(), Vector(v).normalized()
    w = u.cross(v).normalized() * thick / 2
    c = peak or (sum(p for p, _ in outline) / len(outline), sum(q for _, q in outline) / len(outline))
    ring = add_ring(m, [o + u * p + v * q for p, q in outline])
    for s in (1, -1):
        top = m.bm.verts.new(o + u * c[0] + v * c[1] + w * s)
        for i in range(len(ring)):
            m.face((ring[i], ring[(i + 1) % len(ring)], top), slot)


def feather(m, ang, length, width, slot, o=(0, 0, 0), u=(0, 1, 0), v=(0, 0, 1), curl=0.0, thick=0.02):
    """One feather pointing `ang` degrees up from u, its tip curling by `curl` metres."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = []
    for t, w in ((0, -.28), (.45, -.52), (.82, -.42), (1.0, .02), (.8, .46), (.4, .5), (0, .28)):
        x, y = t * length, w * width + curl * t * t
        pts.append((x * c - y * s, x * s + y * c))
    x, y = .4 * length, curl * .16
    leaf(m, pts, thick, slot, o, u, v, peak=(x * c - y * s, x * s + y * c))


def box(m, centre, size, slot, turn_deg=(0, 0, 0)):
    x, y, z = [v / 2 for v in size]
    mat = Matrix.Translation(Vector(centre))
    for a, ax in zip(rad(*turn_deg), "XYZ"):
        mat = mat @ Matrix.Rotation(a, 4, ax)
    lo, hi = [add_ring(m, [mat @ Vector(p) for p in ((-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h))]) for h in (-z, z)]
    m.face(lo[::-1], slot)
    bridge(m, lo, hi, slot)
    m.face(hi, slot)


def hoop(m, centre, r, thick, slot, u=(0, 1, 0), v=(0, 0, 1), n=8):
    """A chunky ring lying on the plane of u and v (a key's bow)."""
    c, u, v = Vector(centre), Vector(u), Vector(v)
    w = u.cross(v)
    loops = []
    for k in range(4):
        rr, ww = r + thick * math.cos(k * math.pi / 2), thick * math.sin(k * math.pi / 2)
        loops.append(add_ring(m, [c + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * rr + w * ww
                                  for i in range(n)]))
    for k in range(4):
        bridge(m, loops[k], loops[(k + 1) % 4], slot)


def done(m):
    return [m.finish(triangulate=True)]


# ---------------------------------------------------------------- winged helm: one feather is in plaster

HINGE = (-0.015, 0.142, 0.262)


def build_wingedhelm():
    m = Mesh("SM_Hat_WingedHelm", ["Metal", "Gold", "Tint"], seed=1)
    dome(m, 0.157, 0.225, 0.13, "Metal", n=12, steps=4)
    lathe(m, [(0.16, 0.172, "Gold"), (0.172, 0.196, "Tint"), (0.168, 0.232, "Gold"), (0.16, 0.243, "Gold")], n=12)
    # a comb over the crown, front to back, and a brow plate that dips between the eyes
    arc = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(8, 173, 20)]
    slab(m, [(0.171 * c, 0.225 + 0.152 * s) for c, s in arc] + [(0.14 * c, 0.225 + 0.11 * s) for c, s in arc[::-1]],
         0.026, "Gold", u=(1, 0, 0))
    leaf(m, [(0, -0.052), (0.036, 0.0), (0.03, 0.05), (0, 0.075), (-0.03, 0.05), (-0.036, 0.0)], 0.03, "Gold",
         o=(0.172, 0, 0.222), v=(-0.25, 0, 1))
    for s in (1, -1):                                        # the bosses the wings are bolted to
        blob(m, (HINGE[0], s * 0.146, HINGE[2]), (0.036, 0.02, 0.036), "Gold")
    # a dent on the left, beaten out and patched with a riveted plate
    with posed(m, Matrix.Translation((-0.102, 0.078, 0.312)) @ Matrix.Rotation(math.radians(143), 4, "Z") @ Matrix.Rotation(math.radians(-42), 4, "Y")):
        box(m, (0, 0, 0), (0.014, 0.062, 0.05), "Tint", (12, 0, 0))
        for y, z in ((0.021, 0.014), (-0.021, 0.014), (0.021, -0.014), (-0.021, -0.014)):
            box(m, (0.008, y, z), (0.009, 0.01, 0.01), "Gold")
    return done(m)


def wing(side):
    m = Mesh("SM_HatPart_WingedHelm_Wing" + ("L" if side > 0 else "R"), ["White", "Tint", "Gold"] + ["Plaster"] * (side < 0), seed=2)
    u, v = Vector((-0.62, side, 0)), Vector((-0.1, 0, 1))      # swept back, so the side view gets some wing too
    n = Vector((1, side * 0.62, 0)).normalized()
    # flight feathers from the leading one, tall, down to the short one by the ear
    for k, (ang, ln, w) in enumerate(((76, .262, .082), (59, .262, .086), (41, .238, .082), (22, .205, .076), (2, .165, .066))):
        if side < 0 and k == 1:                              # broken: it bends half way and wears a plaster
            feather(m, ang, .165, w, "White", o=n * -0.004, u=u, v=v)
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            joint = u.normalized() * .155 * c + v.normalized() * .155 * s
            feather(m, ang - 80, .1, w * .8, "White", o=joint - n * 0.004, u=u, v=v)
            for a in (35, -55):
                a = math.radians(ang - 35 + a)
                d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
                slab(m, [(d[0] * p + e[0] * q, d[1] * p + e[1] * q) for p, q in ((-.04, -.013), (.04, -.013), (.04, .013), (-.04, .013))],
                     0.03, "Plaster", o=joint, u=u, v=v)
            continue
        feather(m, ang, ln, w, "White", o=n * (0.006 if k % 2 else -0.004), u=u, v=v, curl=0.03)
    for k, (ang, ln, w) in enumerate(((74, .145, .066), (48, .14, .068), (22, .125, .064), (-4, .1, .056))):
        feather(m, ang, ln, w, "Tint", o=n * 0.004, u=u, v=v, curl=0.012, thick=0.04)
    blob(m, (0, side * 0.012, 0.004), (0.026, 0.02, 0.026), "Gold")
    return done(m)


# ---------------------------------------------------------------- windmill: a mouse is riding round on a sail

AXLE = (0.985, 0, 0.174)                                    # the sails lean back 10 degrees
HUB = (0.122, 0, 0.382)


def build_windmill():
    m = Mesh("SM_Hat_Windmill", ["Grass", "Wall", "Wood", "Tint", "Dark", "Flower"], seed=3)
    lathe(m, [(0.168, 0.168, "Grass"), (0.165, 0.2, "Grass"), (0.125, 0.236, "Grass"), (0.06, 0.262, "Grass")], n=11,
          rfn=None, zfn=lambda i, a: 0.006 * math.sin(3 * a))
    lathe(m, [(0.1, 0.225, "Wood"), (0.098, 0.262, "Wall"), (0.07, 0.4, "Wall")], n=8, rot=22.5, dx=-0.015)
    lathe(m, [(0.098, 0.316, "Wood"), (0.112, 0.322, "Wood"), (0.112, 0.332, "Wood")], n=8, rot=22.5, dx=-0.015)   # gallery
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        x, y = -0.015 + 0.106 * math.cos(a), 0.106 * math.sin(a)
        tube(m, [(x, y, 0.33), (x, y, 0.36)], [0.006, 0.006], "Wood", n=3)
    # the cap: an upturned boat that overhangs the tower, higher at the front where the axle comes out
    with posed(m, Matrix.Translation((-0.012, 0, 0.398)) @ Matrix.Rotation(math.radians(-8), 4, "Y")):
        lathe(m, [(0.078, -0.008, "Wood"), (0.084, 0.006, "Tint"), (0.078, 0.036, "Tint"), (0.05, 0.068, "Tint"), (0.012, 0.086, "Tint")],
              n=8, rot=22.5, sx=1.14)
        blob(m, (0, 0, 0.094), (0.014, 0.014, 0.018), "Flower")
    d = Vector(AXLE)
    tube(m, [Vector(HUB) - d * 0.09, HUB], [0.016, 0.013], "Dark", n=6)
    # door behind, a round window each side and one over the door
    slab(m, [(-.026, 0), (.026, 0), (.026, .042), (0, .06), (-.026, .042)], 0.012, "Dark", o=(-0.107, 0, 0.255), v=(0.2, 0, 1))
    for a in (90, 270, 180):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        slab(m, [(.017 * math.cos(math.radians(60 * k)), .017 * math.sin(math.radians(60 * k))) for k in range(6)], 0.012, "Dark",
             o=(-0.015 + 0.075 * c, 0.075 * s, 0.363), u=(-s, c, 0), v=(-0.2 * c, -0.2 * s, 1))
    for x, y in ((0.12, 0.085), (0.1, -0.11), (-0.125, 0.06), (-0.1, -0.1)):   # flowers on the hill
        blob(m, (x, y, math.sqrt(0.262 ** 2 - x * x - y * y) + 0.0), (0.013, 0.013, 0.011), "Flower")
    return done(m)


def build_windmill_sails():
    m = Mesh("SM_HatPart_Windmill_Sails", ["Canvas", "Wood", "Tint", "Mouse", "Pink"], seed=4)
    for k in range(4):                                       # built as if the axle were +X, then leant back with it
        with posed(m, Matrix.Rotation(math.radians(-10), 4, "Y") @ Matrix.Rotation(math.radians(90 * k + 12), 4, "X")):
            box(m, (0.008, 0, 0.078), (0.012, 0.012, 0.156), "Wood")
            cloth = "Tint" if k % 2 else "Canvas"
            box(m, (0.004, 0.034, 0.094), (0.005, 0.058, 0.112), cloth, (0, 0, -9))
            for z in (0.04, 0.095, 0.151):
                box(m, (0.006, 0.031, z), (0.011, 0.07, 0.007), "Wood", (0, 0, -9))
            if k == 0:                                       # the passenger, hugging the edge of the sail
                blob(m, (0.012, 0.07, 0.074), (0.022, 0.021, 0.03), "Mouse")
                blob(m, (0.026, 0.07, 0.109), (0.022, 0.019, 0.019), "Mouse")
                for s in (1, -1):
                    blob(m, (0.016, 0.07 + s * 0.02, 0.125), (0.007, 0.015, 0.015), "Pink")
                blob(m, (0.049, 0.07, 0.106), (0.007, 0.007, 0.007), "Pink")
                tube(m, [(0.008, 0.074, 0.052), (0.006, 0.09, 0.03), (0.01, 0.08, 0.004)], [0.006, 0.005, 0.002], "Pink", n=3)
    blob(m, Vector(AXLE) * 0.014, (0.02, 0.02, 0.02), "Wood")
    return done(m)


# ---------------------------------------------------------------- jelly: somebody couldn't wait

PLATE_Z = 0.262


def build_jelly():
    m = Mesh("SM_Hat_Jelly", ["Plate", "Rim", "Cream"], seed=5)
    lathe(m, [(0.09, 0.215, "Plate"), (0.185, 0.244, "Rim"), (0.202, 0.262, "Rim"), (0.186, 0.266, "Plate"), (0.13, 0.256, "Plate")], n=16)
    piped = lambda r: (lambda i, a: r + (0.007 if i % 2 else -0.007))
    loops = [add_ring(m, ring_pts(18, 0, z, rfn=piped(r))) for r, z in ((.085, .255), (.143, .258), (.147, .27), (.128, .286), (.1, .284))]
    for a, b in zip(loops, loops[1:] + loops[:1]):           # a piped ring hides the joint while the jelly leans
        bridge(m, a, b, "Cream")
    return done(m)


def build_jelly_pudding():
    m = Mesh("SM_HatPart_Jelly_Pudding", ["Tint", "Cream", "Cherry", "Spoon", "Stalk"], seed=6)
    n, bite = 20, math.radians(142)
    # a fluted mould of two tiers, caught mid-wobble: each level slides a little off the one below
    levels = ((.1, -.004, 0), (.116, .022, 0), (.114, .062, .008), (.1, .08, .014), (.084, .084, .016), (.09, .108, .024), (.082, .136, .03),
              (.056, .152, .03))
    loops = []
    for j, (r, z, dy) in enumerate(levels):
        def rfn(i, a, r=r, j=j):
            rr = r + (0.009 if i % 2 else -0.009) * (r / .1)
            off = abs((a - bite + math.pi) % (2 * math.pi) - math.pi)
            return rr * (0.55 if 3 <= j <= 6 and off < 0.5 else 1.0)
        loops.append(add_ring(m, [(x, y + dy, zz) for x, y, zz in ring_pts(n, 0, z, rfn=rfn)]))
    cap(m, loops[0], "Tint", up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Tint")
    cap(m, loops[-1], "Tint")
    with posed(m, Matrix.Translation((0, 0.03, 0))):
        lathe(m, [(0.056, 0.146, "Cream"), (0.062, 0.158, "Cream"), (0.034, 0.178, "Cream"), (0.008, 0.184, "Cream")], n=8,
              zfn=lambda i, a: 0.005 * (-1) ** i)
    blob(m, (0.0, 0.034, 0.202), (0.034, 0.034, 0.032), "Cherry", subdiv=2)
    tube(m, [(0.0, 0.034, 0.226), (0.0, 0.044, 0.256), (-0.012, 0.066, 0.272)], [0.004, 0.0035, 0.005], "Stalk", n=4)
    # the spoon, left standing in the bite
    d = Vector((math.cos(bite), math.sin(bite), 0))
    tube(m, [d * 0.05 + Vector((0, 0, .07)), d * 0.112 + Vector((0, 0, .145)), d * 0.17 + Vector((0, 0, .205)), d * 0.194 + Vector((0, 0, .218))],
         [0.011, 0.01, 0.018, 0.01], "Spoon", n=5)
    return done(m)


# ---------------------------------------------------------------- cuckoo clock: wound by the key at the back, bird still in its nightcap

HOUSE = Matrix.Translation((0, 0, 0.2)) @ Matrix.Rotation(math.radians(-6), 4, "X") @ Matrix.Translation((0, 0, -0.2))   # it leans; the pendulum doesn't
KEY_DROOP, KEY_TURN = -28, 24                               # degrees the key sags on its shaft, and how far round it was left
BIRD = tuple(HOUSE @ Vector((0.128, 0, 0.428)))
SWING = tuple(HOUSE @ Vector((0.17, 0, 0.292)))


def build_cuckoo():
    m = Mesh("SM_Hat_CuckooClock", ["Wood", "Tint", "Dark", "Dial", "Leaf", "Gold"], seed=7)
    lathe(m, [(0.158, 0.18, "Dark"), (0.152, 0.215, "Dark"), (0.13, 0.236, "Dark")], n=12)
    with posed(m, HOUSE):
        slab(m, [(-.098, .222), (.098, .222), (.098, .378), (0, .505), (-.098, .378)], 0.215, "Wood", o=(0.018, 0, 0))
        box(m, (0.018, 0, 0.228), (0.25, 0.23, 0.02), "Dark")
        for s in (1, -1):                                    # roof: two courses of shingle a side
            for (y0, z0), (y1, z1), x0, x1 in (((0.0, .532), (.105, .418), -.108, .16), ((.075, .438), (.166, .338), -.1, .152)):
                a, b = Vector((0, s * y0, z0)), Vector((0, s * y1, z1))
                d = (b - a).normalized()
                w = Vector((0, -d.z, d.y)) * s * 0.02
                slab(m, [(x0, 0), (x1, 0), (x1, (b - a).length), (x0, (b - a).length)], 0.02, "Tint", o=a, u=(1, 0, 0), v=d)
        # dial
        disc = lambda r, n: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        slab(m, disc(0.06, 10), 0.016, "Gold", o=(0.13, 0, 0.325))
        slab(m, disc(0.048, 10), 0.016, "Dial", o=(0.134, 0, 0.325))
        for a, ln, w in ((58, 0.036, 0.009), (-42, 0.026, 0.011)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            box(m, (0.145, s * ln / 2, 0.325 + c * ln / 2), (0.006, w, ln), "Dark", (-a, 0, 0))
        # the bird's doorway, its two shutters flung open
        slab(m, [(-.032, -.036), (.032, -.036), (.032, .012), (0, .036), (-.032, .012)], 0.012, "Dark", o=(0.127, 0, 0.428))
        for s in (1, -1):
            box(m, (0.14, s * 0.043, 0.418), (0.007, 0.034, 0.052), "Tint", (0, 0, s * 38))
        for s, z, a, k in ((1, .36, -25, 1), (-1, .36, 205, 1), (1, .345, -70, .8), (-1, .345, 250, .8)):   # carved leaves at the eaves
            feather(m, a, 0.07 * k, 0.04 * k, "Leaf", o=(0.14, s * 0.075, z), thick=0.02)
        blob(m, (0.158, 0, 0.525), (0.016, 0.02, 0.02), "Gold")
        # behind, where its owner looks: a heart window with shutters, and the big winding key hanging a little loose in its hole
        leaf(m, [(0, -.034), (.031, .004), (.018, .025), (0, .012), (-.018, .025), (-.031, .004)], 0.018, "Dark", o=(-0.09, 0, 0.408))
        for s in (1, -1):
            box(m, (-0.099, s * 0.043, 0.402), (0.008, 0.024, 0.062), "Tint", (0, 0, s * -22))
        slab(m, disc(0.024, 8), 0.012, "Dark", o=(-0.09, 0, 0.338))
        with posed(m, Matrix.Translation((-0.088, 0, 0.338)) @ Matrix.Rotation(math.radians(KEY_DROOP), 4, "Y") @ Matrix.Rotation(math.radians(KEY_TURN), 4, "X")):
            tube(m, [(0.012, 0, 0), (-0.055, 0, 0)], [0.011, 0.011], "Gold", n=6)
            half = [(-.05, .012), (-.044, .034), (-.056, .06), (-.082, .066), (-.104, .052), (-.106, .028), (-.094, .01)]      # a butterfly bow
            slab(m, half + [(x, -y) for x, y in half[::-1]], 0.016, "Gold", u=(1, 0, 0), v=(0, 1, 0))
            for s in (1, -1):
                slab(m, [(-.079 + .01 * c, s * .043 + .01 * q) for c, q in ((1, 0), (0, 1), (-1, 0), (0, -1))], 0.018, "Dark", u=(1, 0, 0), v=(0, 1, 0))
    # pine-cone weights on chains, one wound up, one nearly down
    for y, z0, z1 in ((0.15, 0.335, 0.262), (-0.148, 0.37, 0.325)):
        tube(m, [(0.06, y, z0), (0.06, y, z1)], [0.004, 0.004], "Gold", n=4)
        with posed(m, Matrix.Translation((0.06, y, z1))):
            lathe(m, [(0.012, -0.054, "Dark"), (0.022, -0.03, "Dark"), (0.004, 0, "Dark")], n=6)
    return done(m)


def build_cuckoo_bird():
    m = Mesh("SM_HatPart_CuckooClock_Bird", ["Bird", "Beak", "Tint", "Dark", "Spring"], seed=8)
    blob(m, (0.0, 0, -0.012), (0.03, 0.024, 0.023), "Bird")
    blob(m, (0.012, 0, 0.012), (0.022, 0.022, 0.021), "Bird")
    leaf(m, [(0.028, -.012), (0.064, .002), (0.028, .016)], 0.026, "Beak", u=(1, 0, 0))
    for s in (1, -1):
        blob(m, (0.026, s * 0.014, 0.018), (0.006, 0.006, 0.007), "Dark")
        leaf(m, [(0.012, -.022), (0.014, -.004), (-.012, .0), (-0.036, -.012)], 0.012, "Beak", o=(0, s * 0.025, 0), u=(1, 0, 0))
    # nightcap, flopped to one side
    tube(m, [(0.008, 0, 0.022), (0.002, 0.004, 0.04), (-0.008, 0.022, 0.05), (-0.006, 0.036, 0.038)], [0.023, 0.017, 0.009, 0.003], "Tint", n=6)
    blob(m, (-0.005, 0.039, 0.032), (0.01, 0.01, 0.01), "Bird")
    # the spring: a zigzag that hides in the house at rest
    for k in range(5):
        box(m, (-0.03 - 0.021 * k, 0, -0.012), (0.006, 0.01, 0.04), "Spring", (0, 32 if k % 2 else -32, 0))
    return done(m)


def build_cuckoo_pendulum():
    m = Mesh("SM_HatPart_CuckooClock_Pendulum", ["Gold", "Tint"], seed=9)
    box(m, (0, 0, -0.03), (0.007, 0.009, 0.07), "Gold")
    leaf(m, [(0.029 * math.cos(math.radians(45 * k)), -0.076 + 0.029 * math.sin(math.radians(45 * k))) for k in range(8)], 0.024, "Gold")
    slab(m, [(0, -.097), (.02, -.073), (.012, -.058), (0, -.068), (-.012, -.058), (-.02, -.073)], 0.026, "Tint")   # a heart
    return done(m)


# ---------------------------------------------------------------- crab: guarding a stolen cookie, one eye on it

CLAWS = {1: (0.045, 0.122, 0.285), -1: (0.045, -0.122, 0.285)}
STALKS = (0.072, 0, 0.3)


def build_crab():
    m = Mesh("SM_Hat_Crab", ["Shell", "Tint", "Belly"], seed=10)
    lathe(m, [(0.07, 0.225, "Belly"), (0.098, 0.252, "Shell"), (0.108, 0.274, "Tint"), (0.092, 0.312, "Tint"), (0.052, 0.34, "Tint")],
          n=12, sx=0.98, sy=1.42, rot=15)
    for x, y, r in ((-0.055, -0.045, .026), (0.01, 0.01, .018)):    # barnacled back
        z = 0.342 - 0.9 * max(0, math.hypot(x, y / 1.42) - .052)
        blob(m, (x, y, z), (r, r, r * .6), "Belly", rot_z=50 * r * 100)
    for s in (1, -1):                                        # legs gripping the ball
        for az, el, x in ((72, 24, 0.045), (100, 20, 0.0), (128, 24, -0.045)):
            c = lambda rr, e: Vector((rr * math.cos(math.radians(e)) * math.cos(math.radians(az)),
                                      s * rr * math.cos(math.radians(e)) * math.sin(math.radians(az)), rr * math.sin(math.radians(e))))
            tube(m, [(x, s * 0.11, 0.258), c(0.327, 46), c(0.256, el)], [0.017, 0.02, 0.004], "Shell", n=4)
    return done(m)


def claw(side):
    big = side > 0
    m = Mesh("SM_HatPart_Crab_Claw" + ("L" if big else "R"), ["Shell", "Tint"] + ["Cookie", "Choc"] * (not big), seed=11)
    k = 1.0 if big else 0.72
    hand = Vector((0.03, side * 0.1, 0.075))
    tube(m, [(-0.01, side * -0.02, -0.01), (0.015, side * 0.055, 0.012), hand], [0.02, 0.022, 0.024], "Shell", n=5)
    blob(m, hand - Vector((0, 0, 0.0)), (0.03, 0.03, 0.02), "Tint", rot_z=20)
    # pincers in the plane that faces forward: a fat finger outside, a thin thumb inside
    u, v = (0, side, 0), (0.12, side * -0.1, 1)
    leaf(m, [(p * k, q * k) for p, q in ((-.03, .0), (.022, -.004), (.062, .035), (.072, .085), (.048, .13), (.006, .158), (.024, .105), (.008, .066), (-.03, .045))],
         0.075 * k, "Shell", o=hand, u=u, v=v, peak=(.03 * k, .06 * k))
    leaf(m, [(p * k, q * k) for p, q in ((-.012, .01), (-.004, .05), (-.022, .082), (-.026, .122), (-.056, .08), (-.052, .035))],
         0.05 * k, "Shell", o=hand, u=u, v=v, peak=(-.032 * k, .055 * k))
    if not big:                                              # the cookie, with a bite out of it
        o = hand + Vector((0.016, side * 0.004, 0.115))
        pts = [(.052 * math.cos(math.radians(36 * i)), .052 * math.sin(math.radians(36 * i))) for i in range(10)]
        pts[0:3] = [(.047, .0), (.028, .003), (.026, .02), (.012, .022), (.008, .05)]     # bitten at the outer top corner
        slab(m, pts, 0.022, "Cookie", o=o, u=(0, side, 0), v=(0.1, 0, 1))
        for y, z in ((-.03, .018), (-.006, .002), (.03, -.022), (-.02, -.026)):
            blob(m, o + Vector((z * .1, side * y, z)), (0.016, 0.009, 0.009), "Choc")
    return done(m)


def build_crab_eyes():
    m = Mesh("SM_HatPart_Crab_Eyes", ["Shell", "White", "Dark", "Tint"], seed=12)
    for s, h, look in ((1, 0.125, (0.86, 0.1, 0.1)), (-1, 0.104, (0.6, -0.72, 0.25))):    # the lower eye watches the cookie
        top = Vector((0.02, s * 0.046, h))
        tube(m, [(-0.005, s * 0.036, -0.02), (0.016, s * 0.04, h * .5), top], [0.014, 0.011, 0.012], "Shell", n=5)
        blob(m, top, (0.033, 0.033, 0.035), "White", subdiv=2)
        blob(m, top + Vector(look).normalized() * 0.024, (0.017, 0.017, 0.019), "Dark")
        # a heavy lid
        with posed(m, Matrix.Translation(top) @ Matrix.Rotation(math.radians(-18), 4, "Y")):
            dome(m, 0.037, 0.006, 0.034, "Tint", n=8, steps=2)
    return done(m)


# ---------------------------------------------------------------- weather vane: the cockerel will never catch that worm

PIVOT = (0, 0, 0.339)
HEADING = 68                                                 # degrees round from forward, so the front view gets a profile
ROOF_TURN = 25                                               # so a corner, not a flat side, faces whoever looks from behind
COURSES = (((.168, .223), (.168, .24), (.11, .265)), ((.127, .25), (.127, .266), (.07, .291)), ((.086, .28), (.086, .295), (.02, .322)))


def build_weathervane():
    m = Mesh("SM_Hat_WeatherVane", ["Tint", "Wood", "Iron", "Gold", "Brick", "Lit"], seed=13)
    with posed(m, Matrix.Rotation(math.radians(ROOF_TURN), 4, "Z")):
        # a little roof in three courses with a beam down every ridge, a crooked chimney and an attic window at the back
        lathe(m, [(0.148, 0.18, "Wood"), (0.148, 0.23, "Wood")], n=4, rot=45)
        for ring in COURSES:
            lathe(m, [(r, z, "Tint") for r, z in ring], n=4, rot=45)
        for k in range(4):
            c, s = math.cos(math.radians(45 + 90 * k)), math.sin(math.radians(45 + 90 * k))
            tube(m, [(r * c, r * s, z) for r, z in ((.177, .235), (.086, .293), (.012, .325))], [0.01, 0.01, 0.009], "Wood", n=4)
        with posed(m, Matrix.Translation((0.012, -0.075, 0.255)) @ Matrix.Rotation(math.radians(8), 4, "X")):
            box(m, (0, 0, 0.012), (0.046, 0.04, 0.076), "Brick")
            box(m, (0, 0, 0.052), (0.06, 0.054, 0.016), "Brick")
            box(m, (0, 0, 0.062), (0.028, 0.024, 0.014), "Iron")
        for a, h in ((48, 0), (-34, 0.005)):                 # a leak, boarded over
            box(m, (0.09 + h * .8, 0.004, 0.264 + h), (0.019, 0.074, 0.009), "Wood", (0, 40, a))
        box(m, (-0.078, 0, 0.25), (0.066, 0.062, 0.05), "Wood")
        slab(m, [(-.021, -.016), (.021, -.016), (.021, .016), (-.021, .016)], 0.008, "Lit", o=(-0.112, 0, 0.252))
        box(m, (-0.082, 0, 0.279), (0.084, 0.082, 0.012), "Tint", (0, -10, 0))
    blob(m, (0, 0, 0.32), (0.026, 0.026, 0.018), "Gold")
    return done(m)


def build_weathervane_cockerel():
    m = Mesh("SM_HatPart_WeatherVane_Cockerel", ["Bird", "Tint", "Comb", "Gold", "Worm", "Iron"], seed=14)
    f = dict(u=(1, 0, 0))                                    # drawn heading along +X, then turned
    with posed(m, Matrix.Rotation(math.radians(HEADING), 4, "Z") @ Matrix.Scale(1.34, 4)):
        lathe(m, [(0.014, -0.012, "Iron"), (0.014, 0.012, "Iron")], n=6)
        box(m, (0.0, 0, 0.006), (0.27, 0.011, 0.011), "Iron")
        leaf(m, [(0.125, -.024), (0.178, .006), (0.125, .036)], 0.026, "Gold", peak=(.14, .006), **f)
        slab(m, [(-.17, -.02), (-.115, .006), (-.17, .032), (-.15, .006)], 0.012, "Gold", **f)
        # body: a fat comma, chest out, with a neck reaching for the worm
        leaf(m, [(-.06, .062), (-.03, .028), (.012, .022), (.046, .04), (.06, .072), (.066, .104), (.05, .122), (.03, .112), (.012, .085), (-.03, .084)],
             0.084, "Bird", peak=(.012, .062), **f)
        blob(m, (0.056, 0, 0.112), (0.021, 0.017, 0.02), "Bird")
        for k, (ang, ln) in enumerate(((158, .085), (136, .105), (114, .105), (92, .085))):
            feather(m, ang, ln, 0.038, "Tint" if k % 2 == 0 else "Gold", o=(-0.036, 0, 0.066), curl=0.03, thick=0.02 + 0.008 * (k % 2),
                    u=(1, (.36, -.3, -.36, .3)[k], 0))         # splayed, so there is still a tail when it points at you
        for s in (1, -1):                                    # folded wings
            leaf(m, [(-.044, .07), (-.014, .044), (.02, .046), (.034, .066), (.014, .08)], 0.026, "Gold", o=(0, s * 0.03, 0), **f)
        leaf(m, [(.034, .124), (.03, .146), (.046, .138), (.054, .154), (.064, .138), (.078, .142), (.072, .122)], 0.016, "Comb", peak=(.055, .128), **f)
        leaf(m, [(.066, .102), (.074, .082), (.062, .078), (.058, .098)], 0.014, "Comb", **f)
        leaf(m, [(.072, .104), (.1, .108), (.073, .12)], 0.018, "Gold", **f)
        for s in (1, -1):
            blob(m, (0.063, s * 0.016, 0.117), (0.005, 0.004, 0.005), "Iron")
            tube(m, [(0.006, s * 0.01, 0.03), (0.008, s * 0.01, 0.01)], [0.005, 0.005], "Gold", n=3)
        # the bait: a rod from its back, a line, and a worm just out of reach
        tube(m, [(0.0, 0.026, 0.05), (0.07, 0.03, 0.142), (0.142, 0.012, 0.142)], [0.005, 0.004, 0.003], "Iron", n=4)
        tube(m, [(0.142, 0.012, 0.142), (0.142, 0.004, 0.105)], [0.002, 0.002], "Iron", n=3)
        tube(m, [(0.142, 0, 0.11), (0.152, 0, 0.098), (0.136, 0, 0.082), (0.15, 0, 0.066), (0.142, 0, 0.052)], [.005, .008, .009, .008, .004], "Worm", n=5)
    return done(m)


# ---------------------------------------------------------------- tables

SLOTS = {
    "Tint": TINT, "Metal": mi("Silver"), "Gold": mi("Gold"), "White": mi("MilkWhite"), "Plaster": mi("Peach"), "Grass": mi("PropGrass"),
    "Wall": mi("MilkWhite"), "Wood": mi("Cocoa"), "Dark": mi("PropBlack"), "Flower": mi("Sun"), "Canvas": mi("Cream"), "Mouse": mi("Iron"),
    "Pink": mi("Frosting"), "Plate": mi("MilkWhite"), "Rim": mi("Blueberry"), "Cream": mi("Sugar"), "Cherry": mi("CandyRed"),
    "Spoon": mi("Silver"), "Stalk": mi("PropLeafMid"), "Dial": mi("Cream"), "Leaf": mi("PropLeafMid"), "Bird": mi("Sun"),
    "Beak": mi("PropOrange"), "Spring": mi("Silver"), "Shell": mi("PropRed"), "Belly": mi("Cream"), "Cookie": mi("Cookie"),
    "Choc": mi("Chocolate"), "Iron": mi("BombIron"), "Comb": mi("CandyRed"), "Worm": mi("PropPink"), "Brick": mi("PropBrick"), "Lit": mi("Sun"),
}


def asset(name, fn, names, **over):
    return Asset(name, fn, {n: mi(over[n]) if n in over else SLOTS[n] for n in names.split()})


# the six hats in menu order, then their moving parts
ASSETS = [
    asset("SM_Hat_WingedHelm", build_wingedhelm, "Metal Gold Tint"),
    asset("SM_Hat_Windmill", build_windmill, "Grass Wall Wood Tint Dark Flower"),
    asset("SM_Hat_Jelly", build_jelly, "Plate Rim Cream"),
    asset("SM_Hat_CuckooClock", build_cuckoo, "Wood Tint Dark Dial Leaf Gold", Wood="DockWoodLight", Dark="Chocolate"),
    asset("SM_Hat_Crab", build_crab, "Shell Tint Belly"),
    asset("SM_Hat_WeatherVane", build_weathervane, "Tint Wood Iron Gold Brick Lit"),
    asset("SM_HatPart_WingedHelm_WingL", lambda: wing(1), "White Tint Gold"),
    asset("SM_HatPart_WingedHelm_WingR", lambda: wing(-1), "White Tint Gold Plaster"),
    asset("SM_HatPart_Windmill_Sails", build_windmill_sails, "Canvas Wood Tint Mouse Pink"),
    asset("SM_HatPart_Jelly_Pudding", build_jelly_pudding, "Tint Cream Cherry Spoon Stalk"),
    asset("SM_HatPart_CuckooClock_Bird", build_cuckoo_bird, "Bird Beak Tint Dark Spring"),
    asset("SM_HatPart_CuckooClock_Pendulum", build_cuckoo_pendulum, "Gold Tint"),
    asset("SM_HatPart_Crab_ClawL", lambda: claw(1), "Shell Tint"),
    asset("SM_HatPart_Crab_ClawR", lambda: claw(-1), "Shell Tint Cookie Choc"),
    asset("SM_HatPart_Crab_Eyes", build_crab_eyes, "Shell White Dark Tint"),
    asset("SM_HatPart_WeatherVane_Cockerel", build_weathervane_cockerel, "Bird Tint Comb Gold Worm Iron", Bird="MilkWhite"),
]

NAMES = {
    "SM_Hat_WingedHelm": "WINGED HELM", "SM_Hat_Windmill": "WINDMILL", "SM_Hat_Jelly": "WOBBLY JELLY",
    "SM_Hat_CuckooClock": "CUCKOO CLOCK", "SM_Hat_Crab": "CRAB", "SM_Hat_WeatherVane": "WEATHER VANE",
}

MOTION = {
    "SM_HatPart_WingedHelm_WingL": dict(kind="FLAP", axis=(1, 0, 0), amount=16, speed=0.7),
    "SM_HatPart_WingedHelm_WingR": dict(kind="FLAP", axis=(1, 0, 0), amount=-16, speed=0.7),
    "SM_HatPart_Windmill_Sails": dict(kind="SPIN", axis=AXLE, amount=360, speed=70),
    "SM_HatPart_Jelly_Pudding": dict(kind="SWAY", axis=(0, 0, 0), amount=14, speed=60),
    "SM_HatPart_CuckooClock_Bird": dict(kind="POP", axis=(1, 0, 0), amount=0.095, speed=1, slide=True),    # metres, not degrees
    "SM_HatPart_CuckooClock_Pendulum": dict(kind="FLAP", axis=(1, 0, 0), amount=24, speed=1.0),
    "SM_HatPart_Crab_ClawL": dict(kind="FLAP", axis=(1, 0, 0), amount=11, speed=0.6),
    "SM_HatPart_Crab_ClawR": dict(kind="FLAP", axis=(1, 0, 0), amount=-11, speed=0.6),
    "SM_HatPart_Crab_Eyes": dict(kind="SWAY", axis=(0, 0, 0), amount=14, speed=90),
    "SM_HatPart_WeatherVane_Cockerel": dict(kind="SPIN", axis=(0, 0, 1), amount=360, speed=50),
}

PIVOTS = {
    "SM_Hat_WingedHelm": [("SM_HatPart_WingedHelm_WingL", HINGE), ("SM_HatPart_WingedHelm_WingR", (HINGE[0], -HINGE[1], HINGE[2]))],
    "SM_Hat_Windmill": [("SM_HatPart_Windmill_Sails", HUB)],
    "SM_Hat_Jelly": [("SM_HatPart_Jelly_Pudding", (0, 0, PLATE_Z))],
    "SM_Hat_CuckooClock": [("SM_HatPart_CuckooClock_Bird", BIRD), ("SM_HatPart_CuckooClock_Pendulum", SWING)],
    "SM_Hat_Crab": [("SM_HatPart_Crab_ClawL", CLAWS[1]), ("SM_HatPart_Crab_ClawR", CLAWS[-1]), ("SM_HatPart_Crab_Eyes", STALKS)],
    "SM_Hat_WeatherVane": [("SM_HatPart_WeatherVane_Cockerel", PIVOT)],
}


def sample(part):
    """The turn a part shows at --phase 1: a full swing, 45 or 120 degrees of a spin, nothing for a slide."""
    d = MOTION[part]
    if d["kind"] == "SWAY":
        return (d["amount"] * 0.8, d["amount"] * 0.6, 0)     # leaning sideways and forward at once: the worst case
    if d["kind"] == "SPIN":
        return turn(d["axis"], 45 if "Windmill" in part else 120)
    return (0, 0, 0) if d.get("slide") else turn(d["axis"], d["amount"])


PARTS = {hat: [(p, pivot, sample(p)) for p, pivot in v] for hat, v in PIVOTS.items()}
