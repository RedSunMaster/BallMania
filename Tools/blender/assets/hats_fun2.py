"""Silly hats, second batch: things that have no business being worn. Same rules as hats.py (origin at the BALL'S CENTRE,
forward +X, up +Z, slot "Tint" is the player's trim colour); limits in Saved/Customise2/CONTRACT.md.

Each hat is built upright, then `turned` about the ball's centre for its jaunty angle, so it stays seated on the ball.
Every piece is a closed shape: a kit material shows one side only.
"""
import math
import bmesh
from mathutils import Vector, Matrix
from kit_lib import *
from hats import lathe, blob, tube, ring_pts, mi, TINT


# ---------------------------------------------------------------- helpers

def rot(x=0.0, y=0.0, z=0.0, at=(0, 0, 0)):
    """Turn about X, then Y, then Z (degrees), then move to `at`."""
    return (Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(z), 4, "Z")
            @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X"))


def turned(m, first, mat):
    """Move every vertex made since `first` = len(m.bm.verts)."""
    bmesh.ops.transform(m.bm, matrix=mat, verts=list(m.bm.verts)[first:])


def block(m, size, mat, slot, top=1.0):
    """A plain box standing on z = 0, its top scaled by `top`; 12 triangles."""
    x, y, z = size[0] / 2, size[1] / 2, size[2]
    c = [(x, y), (-x, y), (-x, -y), (x, -y)]
    lo = add_ring(m, [mat @ Vector((a, b, 0)) for a, b in c])
    hi = add_ring(m, [mat @ Vector((a * top, b * top, z)) for a, b in c])
    cap(m, lo, slot, up=False)
    bridge(m, lo, hi, slot)
    cap(m, hi, slot)


def sheet(m, pts, thick, mat, slot, edge=None):
    """A flat outline [(u, v)] standing in the local XZ plane, `thick` deep along Y (flags, wings, folded paper)."""
    a = add_ring(m, [mat @ Vector((u, -thick / 2, v)) for u, v in pts])
    b = add_ring(m, [mat @ Vector((u, thick / 2, v)) for u, v in pts])
    cap(m, a, slot, up=False)
    bridge(m, a, b, edge or slot)
    cap(m, b, slot)


def leaf(m, base, az, out, up, width, slot, curl=0.0):
    """A pointed blade with a raised spine: leaves `base` toward azimuth `az`, reaching `out` and `up`."""
    a = math.radians(az)
    f, s, z = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)), Vector((0, 0, 1))
    base = Vector(base)
    rings = []
    for t, w in ((0.0, 0.7), (0.5, 1.0)):
        p = base + f * out * t ** 1.5 + z * up * (t + 0.18 * math.sin(math.pi * t))
        rings.append(add_ring(m, [p - s * width * w / 2, p + (f * 0.6 - z * 0.3) * width * 0.35, p + s * width * w / 2]))
    tip = m.bm.verts.new(base + f * out + z * (up - curl))
    cap(m, rings[0], slot, up=False)
    bridge(m, rings[0], rings[1], slot)
    for i in range(3):
        m.face((rings[1][i], rings[1][(i + 1) % 3], tip), slot)


def ribbon(m, path, slot, thick=0.006):
    """A strip of paper along [(centre, half width vector)]."""
    rings = []
    for k, (c, side) in enumerate(path):
        along = path[min(k + 1, len(path) - 1)][0] - path[max(k - 1, 0)][0]
        nrm = along.cross(side).normalized() * thick / 2
        rings.append(add_ring(m, [c - side - nrm, c + side - nrm, c + side + nrm, c - side + nrm]))
    cap(m, rings[0], slot, up=False)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, slot)
    cap(m, rings[-1], slot)


# ---------------------------------------------------------------- hats

def build_birdnest():
    """The chick is wearing its own hat: the shell it came out of."""
    m = Mesh("SM_Hat_BirdNest", ["Nest", "Twig", "Tint", "Chick", "Beak", "Eye"], seed=21)
    rnd, loops = m.rnd, []
    for k, (r, z) in enumerate(((0.13, 0.19), (0.187, 0.205), (0.214, 0.25), (0.217, 0.295), (0.196, 0.325), (0.155, 0.318),
                                (0.12, 0.275))):
        loops.append(add_ring(m, ring_pts(12, r, z, rot=k * 7, rfn=lambda i, a: r + rnd.uniform(-0.009, 0.009),
                                          zfn=lambda i, a: rnd.uniform(-0.006, 0.008))))
    cap(m, loops[0], "Nest", up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Nest")
    cap(m, loops[-1], "Nest")
    for k in range(18):                                      # twigs laid round the bowl, their ends poking out
        a = 360 * k / 18 + rnd.uniform(-8, 8)
        z, r = ((0.232, 0.207), (0.268, 0.219), (0.3, 0.219), (0.328, 0.19))[k % 4]
        half, lift = rnd.uniform(0.075, 0.12), rnd.uniform(-0.03, 0.04)
        mat = rot(z=a)
        tube(m, [mat @ Vector((r - 0.012, -half, z - lift)), mat @ Vector((r + 0.007, 0, z)),
                 mat @ Vector((r - 0.002, half, z + lift))], [0.006, 0.011, 0.005], "Twig", n=3)
    egg = [(0.022, -0.055), (0.05, -0.028), (0.053, 0.0), (0.04, 0.036), (0.016, 0.06)]
    for x, y, z, tx, ty in ((-0.085, 0.045, 0.335, -14, -16), (0.045, 0.09, 0.33, -24, 14)):
        first = len(m.bm.verts)
        lathe(m, [(r, h, "Tint") for r, h in egg], n=8)
        turned(m, first, rot(tx, ty, at=(x, y, z)))
    first = len(m.bm.verts)                                  # the chick, built facing +X
    blob(m, (0, 0, 0), (0.07, 0.064, 0.062), "Chick", subdiv=2)
    blob(m, (0.018, 0, 0.082), (0.052, 0.052, 0.05), "Chick", subdiv=2)
    blob(m, (-0.075, 0, 0.022), (0.03, 0.022, 0.016), "Chick", rot_y=40)
    tube(m, [(0.06, 0, 0.076), (0.1, 0, 0.068)], [0.018, 0.002], "Beak", n=4)
    for s in (1, -1):
        blob(m, (0.058, s * 0.027, 0.094), (0.0095, 0.0095, 0.012), "Eye")
        blob(m, (0.03, s * 0.066, -0.006), (0.036, 0.014, 0.026), "Chick", rot_z=-s * 25, rot_y=30)
    shell = len(m.bm.verts)
    lathe(m, [(0.057, 0, "Tint"), (0.047, 0.026, "Tint"), (0.02, 0.046, "Tint")], n=10, close_bottom=False)
    for i, v in enumerate(list(m.bm.verts)[shell:shell + 10]):
        v.co.z -= 0.02 * (i % 2)                             # the cracked edge
    cap(m, list(m.bm.verts)[shell:shell + 10], "Tint", up=False)
    turned(m, shell, rot(12, -14, at=(0.008, 0, 0.112)))
    turned(m, first, rot(0, 8, -28, at=(0.085, -0.065, 0.35)))
    turned(m, 0, rot(5, -4))
    return [m.finish()]


def build_burger():
    """Somebody has already had a bite."""
    m = Mesh("SM_Hat_Burger", ["Bun", "Leaf", "Patty", "Cheese", "Tint", "Crumb"], seed=22)
    mid, turn = -70, -24                                     # where the bite is, and how the cheese slice lies (degrees)
    bites = ((0.235, 0, 0.115), (0.222, 31, 0.06), (0.222, -31, 0.06))
    # most of the points go to the bite and to the cheese's corners
    angles = [mid + d for d in (-46, -39, -31, -23, -16, -8, 0, 8, 16, 23, 31, 39, 46)] + [-24 + 22.4 * k for k in range(1, 12)]
    n = len(angles)

    def cut(a):
        """How far out from the middle a direction (degrees) is still uneaten: three tooth marks."""
        best = 9.0
        for d, off, r in bites:
            t = math.radians((a - mid - off + 180) % 360 - 180)
            q = r * r - (d * math.sin(t)) ** 2
            if abs(t) < 1.2 and q > 0:
                best = min(best, d * math.cos(t) - math.sqrt(q))
        return best

    def layer(levels, rfn=lambda i, r: r, zfn=lambda i, k: 0.0):
        loops = []
        for k, (r, z, _) in enumerate(levels):
            rr = [min(rfn(i, r), cut(a)) for i, a in enumerate(angles)]
            loops.append(add_ring(m, [(q * math.cos(math.radians(a)), q * math.sin(math.radians(a)), z + zfn(i, k))
                                      for i, (q, a) in enumerate(zip(rr, angles))]))
        cap(m, loops[0], levels[0][2], up=False, fill=True)
        for k in range(len(loops) - 1):
            bridge(m, loops[k], loops[k + 1], levels[k][2])
        cap(m, loops[-1], levels[-1][2], fill=True)

    eaten = [cut(a) < 0.2 for a in angles]
    layer([(0.175, 0.185, "Bun"), (0.192, 0.212, "Bun"), (0.186, 0.24, "Bun")])
    layer([(0.214, 0.238, "Leaf"), (0.2, 0.254, "Leaf")], lambda i, r: r + (0.016 if i % 2 else -0.006),
          lambda i, k: 0 if eaten[i] else -0.018 if i % 2 else 0.01)
    layer([(0.202, 0.252, "Patty"), (0.198, 0.296, "Patty")])
    side = [0.178 / max(abs(math.cos(math.radians(a - turn))), abs(math.sin(math.radians(a - turn)))) for a in angles]
    layer([(0, 0.293, "Cheese"), (0, 0.306, "Cheese")], lambda i, r: min(side[i], 0.232),
          lambda i, k: 0 if eaten[i] else -1.1 * max(0.0, min(side[i], 0.232) - 0.18))
    # sauce in the player's colour, running down between the cheese's corners
    drip = {13: 0.058, 16: 0.035, 17: 0.05, 20: 0.045, 23: 0.05}
    layer([(0.21, 0.302, "Tint"), (0.2, 0.324, "Tint")], zfn=lambda i, k: 0 if k else -drip.get(i, 0.0))
    crown = [(0.19, 0.32), (0.203, 0.342), (0.186, 0.384), (0.143, 0.418), (0.075, 0.437)]
    layer([(r, z, "Bun") for r, z in crown])
    m.bm.normal_update()
    for f in m.bm.faces:                                     # the bitten bread is pale inside
        c = f.calc_center_median()
        out = math.hypot(c.x, c.y)
        if f.material_index == 0 and abs(f.normal.z) < 0.35 and out < 0.176 and out > 0.02:
            f.material_index = m.slots.index("Crumb")
    for a, r in ((8, 0.145), (45, 0.1), (75, 0.155), (118, 0.11), (150, 0.16), (190, 0.115), (222, 0.16), (258, 0.09), (0, 0.055)):
        k = next(k for k in range(4, 0, -1) if crown[k][0] >= r or k == 1)
        (r1, z1), (r2, z2) = crown[k], crown[k + 1] if k < 4 else (0, 0.437)
        z = z1 + (z2 - z1) * (r1 - r) / (r1 - r2)
        lay = rot(0, math.degrees(math.atan2(z2 - z1, r1 - r2)), a, (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z))
        ring = add_ring(m, [lay @ rot(z=a * 3) @ Vector(p) for p in ((0.02, 0, 0), (0, 0.011, 0), (-0.02, 0, 0), (0, -0.011, 0))])
        top = m.bm.verts.new(lay @ Vector((0, 0, 0.009)))
        cap(m, ring, "Crumb", up=False)
        for i in range(4):
            m.face((ring[i], ring[(i + 1) % 4], top), "Crumb")
    first = len(m.bm.verts)                                  # a flag on a cocktail stick
    tube(m, [(0, 0, 0), (0, 0, 0.125)], [0.0055, 0.0055], "Crumb", n=4)
    sheet(m, [(0, 0.04), (0.07, 0.05), (0.145, 0.034), (0.11, 0.075), (0.145, 0.112), (0.07, 0.126), (0, 0.118)], 0.008,
          Matrix.Identity(4), "Tint")
    turned(m, first, rot(0, 10, 112, at=(-0.03, -0.02, 0.425)))
    turned(m, 0, rot(-5, -5))
    return [m.finish()]


def build_plunger():
    """Stuck on for good, with a sheet of toilet paper still on it."""
    m = Mesh("SM_Hat_Plunger", ["Tint", "Wood", "Grip", "Paper"], seed=23)
    lathe(m, [(0.168, 0.163, "Tint"), (0.194, 0.17, "Tint"), (0.198, 0.192, "Tint"), (0.172, 0.207, "Tint"),
              (0.176, 0.235, "Tint"), (0.156, 0.272, "Tint"), (0.11, 0.3, "Tint"), (0.064, 0.312, "Tint"),
              (0.052, 0.316, "Tint"), (0.049, 0.352, "Tint"), (0.038, 0.36, "Tint")], n=14)
    lathe(m, [(0.029, 0.345, "Wood"), (0.023, 0.41, "Wood"), (0.027, 0.515, "Wood")], n=8)
    lathe(m, [(0.031, 0.513, "Grip"), (0.036, 0.522, "Grip"), (0.035, 0.546, "Grip"), (0.021, 0.557, "Grip")], n=8)
    lathe(m, [(0.06, 0.316, "Paper"), (0.063, 0.344, "Paper")], n=9, rot=8)          # one turn round the neck, like a scarf
    first = len(m.bm.verts)                                  # one short tail in front
    ribbon(m, [(Vector((x, y, z)), Vector((0, w, 0))) for x, y, z, w in
               ((0.054, 0, 0.333, 0.028), (0.075, 0, 0.317, 0.032), (0.119, 0, 0.304, 0.036), (0.163, 0.004, 0.276, 0.038),
                (0.187, 0.009, 0.242, 0.039))], "Paper")
    turned(m, first, rot(z=-38))
    # the other end lies over the back of the cup, and its last sheet kicks up off the rim
    ribbon(m, [(Vector((-x, y, z)), Vector((0.004, -w, 0))) for x, y, z, w in
               ((0.052, 0, 0.334, 0.036), (0.072, 0, 0.318, 0.042), (0.118, 0.002, 0.306, 0.048), (0.164, 0.004, 0.277, 0.051),
                (0.186, 0.006, 0.235, 0.052), (0.208, 0.008, 0.196, 0.052), (0.226, 0.011, 0.16, 0.053), (0.262, 0.016, 0.142, 0.054))], "Paper")
    turned(m, 0, rot(-10, -8.5))
    return [m.finish()]


def build_pineapple():
    """Halfway to being a cocktail: paper umbrella and a bendy straw."""
    m = Mesh("SM_Hat_Pineapple", ["Skin", "Shade", "Leaf", "LeafDark", "Tint", "Cream"], seed=24)
    n, prof = 10, [(0.128, 0.185), (0.158, 0.212), (0.176, 0.246), (0.18, 0.28), (0.17, 0.313), (0.147, 0.342), (0.11, 0.364),
                   (0.06, 0.376)]
    rows = [add_ring(m, ring_pts(n, r, z, rot=18 * (j % 2))) for j, (r, z) in enumerate(prof)]
    cap(m, rows[0], "Shade", up=False)
    cap(m, rows[-1], "Shade")
    at = lambda j, i: rows[j][i % n]
    for i in range(n):                                       # half diamonds close the two ends
        m.face((at(0, i), at(0, i + 1), at(1, i)), "Shade")
        j = len(rows) - 2
        m.face((at(j + 1, i), at(j, i + 1 - j % 2), at(j + 1, i + 1)), "Skin")
    for j in range(len(rows) - 2):                           # diamonds, each raised to a point: lit above, dark below
        for i in range(n):
            lo, hi = at(j, i), at(j + 2, i)
            a, b = (at(j + 1, i - 1), at(j + 1, i)) if j % 2 == 0 else (at(j + 1, i), at(j + 1, i + 1))
            mid = (lo.co + hi.co + a.co + b.co) / 4
            out = Vector((mid.x, mid.y, (mid.z - 0.28) * 0.7)).normalized()
            tip = m.bm.verts.new(mid + out * 0.022 + Vector((0, 0, 0.006)))
            for p, q, s in ((lo, b, "Shade"), (b, hi, "Skin"), (hi, a, "Skin"), (a, lo, "Shade")):
                m.face((p, q, tip), s)
    for k in range(7):
        leaf(m, (0.035 * math.cos(k * 0.9), 0.035 * math.sin(k * 0.9), 0.362), k * 51.4 + 10, 0.15, 0.085, 0.062, "LeafDark", 0.035)
    for k in range(6):
        leaf(m, (0, 0, 0.37), k * 60 + 34, 0.105, 0.14, 0.058, "Leaf", 0.01)
    for k in range(3):
        leaf(m, (0, 0, 0.375), k * 120 + 80, 0.035, 0.17, 0.05, "Leaf")
    turned(m, 0, rot(5, -5))
    first = len(m.bm.verts)                                  # umbrella: eight panels, trim colour and cream by turns
    rim, under = add_ring(m, ring_pts(8, 0.1, 0.1)), add_ring(m, ring_pts(8, 0.093, 0.094))
    top, low = m.bm.verts.new((0, 0, 0.15)), m.bm.verts.new((0, 0, 0.138))
    for i in range(8):
        j, s = (i + 1) % 8, "Tint" if i % 2 else "Cream"
        m.face((rim[i], rim[j], top), s)
        m.face((under[j], under[i], low), s)
        m.face((rim[j], rim[i], under[i], under[j]), s)
    tube(m, [(0, 0, -0.05), (0, 0, 0.17)], [0.005, 0.005], "Cream", n=4)
    turned(m, first, rot(38, 12, at=(0.045, -0.115, 0.355)))
    tube(m, [(-0.03, 0.09, 0.34), (-0.045, 0.135, 0.455), (-0.043, 0.155, 0.487), (-0.03, 0.225, 0.52)], [0.013] * 4, "Tint", n=6)
    return [m.finish()]


def build_lampshade():
    """The bulb is still on, and a moth has noticed."""
    m = Mesh("SM_Hat_Lampshade", ["Tint", "Cream", "Fringe", "Bulb", "Cord", "Moth"], seed=25)
    n = 16
    pleat = lambda i, a, r: r * (1.0 if i % 2 else 0.93)
    prof = [(0.222, 0.225, "Cream"), (0.216, 0.243, "Tint"), (0.17, 0.315, "Tint"), (0.134, 0.385, "Tint"), (0.112, 0.45, "Cream"),
            (0.114, 0.466, "Cream"), (0.092, 0.464, "Cream"), (0.092, 0.42, "Cream")]
    loops = [add_ring(m, ring_pts(n, r, z, rfn=lambda i, a: pleat(i, a, r))) for r, z, _ in prof]
    cap(m, loops[0], "Cream", up=False)
    for k in range(len(loops) - 1):
        bridge(m, loops[k], loops[k + 1], prof[k][2])
    cap(m, loops[-1], "Cream")
    blob(m, (0, 0, 0.47), (0.05, 0.05, 0.055), "Bulb", subdiv=2)
    for k in range(24):                                      # the fringe: little tassels
        a = math.radians(360 * k / 24)
        p = Vector((0.211 * math.cos(a), 0.211 * math.sin(a), 0.229))
        tube(m, [p, p + Vector((0.005 * math.cos(a), 0.005 * math.sin(a), -0.03 - 0.008 * (k % 2)))], [0.009, 0.016], "Fringe", n=4)
    x, y = 0.05, -0.235                                      # the pull cord, clear of the ball
    tube(m, [(x, y + 0.03, 0.235), (x, y - 0.01, 0.21), (x, y - 0.02, 0.145)], [0.005] * 3, "Cord", n=4)
    blob(m, (x, y - 0.02, 0.135), (0.021, 0.021, 0.024), "Fringe")
    wing = [(0.0, -0.012), (0.022, -0.05), (0.05, -0.042), (0.056, -0.012), (0.088, 0.012), (0.082, 0.042), (0.0, 0.026)]
    for size, at in ((1.2, rot(-27, 0, 62, at=(0.143, -0.076, 0.36))), (0.85, rot(-20, 25, -115, at=(-0.128, 0.058, 0.42)))):
        moth = len(m.bm.verts)                               # one has settled, a smaller one is climbing toward the light
        for s in (1, -1):
            fold = rot(z=s * 16)
            sheet(m, [(s * u, v) for u, v in (wing if s > 0 else wing[::-1])], 0.007, fold, "Moth")
            spot = [(0.04, 0.0), (0.056, -0.009), (0.072, 0.012), (0.056, 0.027)]        # pale eye spots: the wings show on a dark shade too
            sheet(m, [(s * u, v) for u, v in (spot if s > 0 else spot[::-1])], 0.0115, fold, "Cream")
        blob(m, (0, 0, -0.004), (0.012, 0.015, 0.042), "Cream")
        for s in (1, -1):
            tube(m, [(0, -0.004, 0.028), (s * 0.02, -0.01, 0.062)], [0.0035, 0.0035], "Cord", n=3)
        turned(m, moth, at @ Matrix.Scale(size, 4))
    turned(m, 0, rot(-8, -5))
    return [m.finish()]


def build_paperboat():
    """Folded from this morning's newspaper, with the player's own ball on the front page."""
    m = Mesh("SM_Hat_PaperBoat", ["Paper", "Fold", "Tint", "Ink"], seed=26)
    # built with its bow along +X, then yawed so the broadside faces front and back
    L, W, midz = 0.325, 0.155, 0.305
    keel = [Vector((0.21, 0, 0.215)), Vector((0, 0.115, 0.185)), Vector((-0.21, 0, 0.215)), Vector((0, -0.115, 0.185))]
    side = (keel[1] - keel[0]).cross(Vector((0, W, midz)) - keel[1])
    tipz = keel[0].z - side.x * (L - keel[0].x) / side.z     # paper folds flat: the bow is as high as the hull's plane says
    rim = [Vector((L, 0, tipz)), Vector((0, W, midz)), Vector((-L, 0, tipz)), Vector((0, -W, midz))]
    lo, hi = add_ring(m, keel), add_ring(m, rim)
    ih = add_ring(m, [Vector((v.x * 0.955, v.y * 0.92, v.z)) for v in rim])
    il = add_ring(m, [Vector((v.x * 0.6, v.y * 0.6, 0.265)) for v in rim])
    cap(m, lo, "Paper", up=False)
    for i in range(4):
        j = (i + 1) % 4
        m.face((lo[i], lo[j], hi[j], hi[i]), ("Paper", "Fold")[i % 2])
        m.face((hi[i], hi[j], ih[j], ih[i]), "Paper")
        m.face((ih[i], ih[j], il[j], il[i]), "Tint")
    cap(m, il, "Tint")
    foot = [Vector(p) for p in ((0.19, 0, 0.28), (0, 0.062, 0.25), (-0.19, 0, 0.28), (0, -0.062, 0.25))]      # the peak in the middle
    base, peak = add_ring(m, foot), Vector((0, 0, 0.53))
    top = m.bm.verts.new(peak)
    cap(m, base, "Paper", up=False)
    for i in range(4):
        m.face((base[i], base[(i + 1) % 4], top), ("Paper", "Fold")[i % 2])

    def printed(quad, u0, u1, v0, v1, slot, off=0.0035):
        """Something printed on a sheet: a thin block over part of a quad (corners: bottom left, bottom right, top right, top left)."""
        a, b, c, d = quad
        nrm = (b - a).cross(d - a).normalized()
        if nrm.dot((a + b + c + d) / 4 - Vector((0, 0, 0.3))) < 0:
            nrm = -nrm
        p = [a.lerp(b, u).lerp(d.lerp(c, u), v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        back, front = add_ring(m, [q - nrm * 0.004 for q in p]), add_ring(m, [q + nrm * off for q in p])
        bridge(m, back, front, slot)
        cap(m, front, slot)
        cap(m, back, slot, up=False)

    for i in range(4):
        j = (i + 1) % 4
        hull, sail = (keel[i], keel[j], rim[j], rim[i]), (foot[i], foot[j], peak, peak)
        printed(hull, 0.0, 1.0, 0.72, 0.93, "Tint")          # a stripe in the trim colour under the rim
        near = lambda a, b: (a, b) if i % 2 == 0 else (1 - b, 1 - a)          # u measured toward the crease amidships
        printed(hull, *near(0.12, 0.88), 0.5, 0.6, "Ink")    # the headline, then the columns
        for k in range(3):
            printed(hull, *near(0.16, 0.48), 0.12 + 0.12 * k, 0.16 + 0.12 * k, "Ink", 0.002)
            printed(hull, *near(0.56, (0.88, 0.8, 0.88)[k]), 0.12 + 0.12 * k, 0.16 + 0.12 * k, "Ink", 0.002)
    for i in (1, 3):                                         # the photograph's caption, across the fold
        a, b = foot[i], foot[(i + 1) % 4]
        text = [a.lerp(b, u).lerp(peak, v) for u, v in ((0.06, 0.2), (0.6, 0.2), (0.6, 0.55), (0.1, 0.55))]
        for k, u in enumerate((0.7, 0.95, 0.9)):
            printed(text, 0, u, 0.08 + 0.32 * k, 0.24 + 0.32 * k, "Ink", 0.002)
    for i in (0, 2):                                         # the photograph
        a, b = foot[i], foot[i + 1]
        frame = [a.lerp(b, u).lerp(peak, v) for u, v in ((0.5, 0.2), (0.96, 0.2), (0.93, 0.55), (0.4, 0.55))]
        printed(frame, 0, 1, 0, 1, "Ink")
        c, nrm = sum(frame, Vector()) / 4, (b - a).cross(peak - a).normalized()
        side = (b - a).normalized()
        up = nrm.cross(side)
        disc = [add_ring(m, [c + nrm * h + (side * math.cos(k * math.pi / 4) + up * math.sin(k * math.pi / 4)) * 0.024 for k in range(8)])
                for h in (0.0, 0.009)]
        bridge(m, *disc, "Tint")
        cap(m, disc[0], "Tint", up=False)
        cap(m, disc[1], "Tint")
    turned(m, 0, rot(8, 0, 72))
    return [m.finish()]


def build_sandcastle():
    """The tide has got to one tower, and the bucket has been left on the back."""
    m = Mesh("SM_Hat_SandCastle", ["Sand", "Wet", "Shell", "Tint", "Dark", "Trim"], seed=27)
    rnd = m.rnd
    loops = [add_ring(m, ring_pts(13, r, z, rfn=lambda i, a: r + rnd.uniform(-0.012, 0.012), zfn=lambda i, a: rnd.uniform(-0.005, 0.005)))
             for r, z in ((0.165, 0.185), (0.215, 0.2), (0.2, 0.232), (0.15, 0.25))]
    cap(m, loops[0], "Wet", up=False)
    for a, b, s in zip(loops, loops[1:], ("Wet", "Wet", "Sand")):
        bridge(m, a, b, s)
    cap(m, loops[-1], "Sand")

    def tower(x, y, r, z0, z1, teeth, n=10):
        first, h = len(m.bm.verts), z1 - z0
        lathe(m, [(r, 0, "Sand"), (r * 0.84, h - 0.04, "Wet"), (r * 1.06, h - 0.02, "Wet"), (r * 1.06, h, "Wet")], n=n)
        for k in range(teeth):
            block(m, (r * 0.38, r * 0.62, 0.03), rot(z=360 * k / teeth) @ rot(at=(r * 0.86, 0, h - 0.002)), "Wet", 0.88)
        turned(m, first, rot(at=(x, y, z0)))

    def arch(x, y, z, az, w, h):
        """A dark opening on a wall that faces `az`."""
        sheet(m, [(-w, 0), (w, 0), (w, h * 0.6), (w * 0.6, h * 0.9), (0, h), (-w * 0.6, h * 0.9), (-w, h * 0.6)], 0.02,
              rot(-4, 0, az + 90, (x, y, z)), "Dark")

    tower(0.0, 0.015, 0.1, 0.235, 0.42, 6)
    tower(0.075, 0.135, 0.06, 0.23, 0.345, 5, 8)
    arch(0.0945, 0.002, 0.24, -6, 0.032, 0.085)
    arch(0.033, -0.062, 0.33, -66, 0.013, 0.038)
    arch(0.13, 0.137, 0.265, 0, 0.012, 0.036)
    arch(-0.08, 0.05, 0.315, 156, 0.016, 0.045)              # a window on the side its own player sees
    # the crumbling one: leaning, a slope torn out of its top, the pieces on the sand below
    first = len(m.bm.verts)
    gone = lambda a: 0.5 + 0.5 * math.cos(a + 0.75)
    lo = add_ring(m, ring_pts(10, 0.07, 0.0))
    hi = add_ring(m, ring_pts(10, 0.06, 0.125, zfn=lambda i, a: -0.09 * gone(a)))
    cap(m, lo, "Sand", up=False)
    bridge(m, lo, hi, "Sand")
    mid = m.bm.verts.new((0, 0, sum(v.co.z for v in hi) / 10 - 0.022))
    for i in range(10):
        m.face((hi[i], hi[(i + 1) % 10], mid), "Wet")
    for a in (105, 170):
        block(m, (0.022, 0.034, 0.034), rot(z=a) @ rot(at=(0.048, 0, 0.1)), "Sand", 0.88)
    turned(m, first, rot(13, 3, at=(0.03, -0.125, 0.225)))
    for x, y, z, size, turn in ((0.125, -0.13, 0.226, 0.036, 25), (0.095, -0.175, 0.214, 0.026, 60), (0.15, -0.085, 0.228, 0.022, 10),
                                (0.17, -0.118, 0.212, 0.018, 50)):
        block(m, (size, size * 1.2, size), rot(20, 14, turn, (x, y, z)), "Wet" if size < 0.03 else "Sand", 0.8)
    first = len(m.bm.verts)                                  # a scallop shell pressed into the front
    fan = [(-80 + 20 * k, 0.05 if k % 2 == 0 else 0.056, 0.006 if k % 2 == 0 else 0.018) for k in range(9)]
    pts = lambda depth: [(depth(h), r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a, r, h in fan]
    front, back = add_ring(m, pts(lambda h: h)), add_ring(m, pts(lambda h: -0.008))
    hinge = add_ring(m, [(0.012, 0, -0.012), (-0.008, 0, -0.012)])
    for k in range(8):
        m.face((front[k], front[k + 1], hinge[0]), "Shell")
        m.face((back[k + 1], back[k], hinge[1]), "Shell")
        m.face((front[k + 1], front[k], back[k], back[k + 1]), "Shell")
    m.face((front[0], hinge[0], hinge[1], back[0]), "Shell")
    m.face((hinge[0], front[-1], back[-1], hinge[1]), "Shell")
    turned(m, first, rot(14, -38, 4, (0.176, 0.072, 0.238)))
    # a pennant on each tower still standing
    for x, y, z, tall, long, turn in ((0.0, -0.025, 0.415, 0.135, 0.13, 100), (0.075, 0.135, 0.34, 0.12, 0.105, 92)):
        first = len(m.bm.verts)
        tube(m, [(0, 0, 0), (0, 0, tall)], [0.007, 0.006], "Dark", n=4)
        sheet(m, [(0, tall - 0.68 * long), (long, tall - 0.34 * long), (0, tall)], 0.009, Matrix.Identity(4), "Tint")
        turned(m, first, rot(0, 5, turn, (x, y, z)))
    first = len(m.bm.verts)                                  # the bucket, still upside down on the last tower it made
    lathe(m, [(0.07, 0, "Trim"), (0.071, 0.02, "Trim"), (0.063, 0.021, "Tint"), (0.047, 0.118, "Tint")], n=10, rot=18)
    ring = [(-0.1 * math.cos(math.radians(a)), 0.074 * math.sin(math.radians(a)), 0.012 - 0.06 * math.cos(math.radians(a)))
            for a in (-90, -55, -20, 20, 55, 90)]
    tube(m, ring, [0.0075] * 6, "Trim", n=4)                 # its handle, dangling over the edge
    star = [(r * math.sin(math.radians(36 * k)), r * math.cos(math.radians(36 * k))) for k, r in enumerate((0.029, 0.013) * 5)]
    sheet(m, star, 0.012, rot(z=90, at=(-0.0535, 0, 0.067)) @ rot(-9.4), "Trim")
    turned(m, first, rot(-6, -9, 16, (-0.13, -0.07, 0.24)))
    turned(m, 0, rot(-4, -4))
    return [m.finish()]


SLOTS = {
    "BirdNest": dict(Nest="PropWoodMid", Twig="DockWoodLight", Tint="", Chick="PropYellow", Beak="PropOrange", Eye="PropBlack"),
    "Burger": dict(Bun="PropSweetsDough", Leaf="PropLeafLight", Patty="Chocolate", Cheese="PropYellow", Tint="", Crumb="Cream"),
    "Plunger": dict(Tint="", Wood="DockWoodLight", Grip="Cream", Paper="PropWhite"),
    "Pineapple": dict(Skin="Sun", Shade="PropOrange", Leaf="PropGreen", LeafDark="PropLeafMid", Tint="", Cream="Cream"),
    "Lampshade": dict(Tint="", Cream="Cream", Fringe="Gold", Bulb="PropWindowLit", Cord="Cocoa", Moth="PropWoodMid"),
    "PaperBoat": dict(Paper="PropWhite", Fold="PropCanvas", Tint="", Ink="PropBlack"),
    "SandCastle": dict(Sand="PropSand", Wet="MagmaSandstoneDark", Shell="Frosting", Tint="", Dark="Cocoa", Trim="PropTeal"),
}
BUILD = [("BirdNest", build_birdnest, "BIRD'S NEST"), ("Burger", build_burger, "BURGER"), ("Plunger", build_plunger, "PLUNGER"),
         ("Pineapple", build_pineapple, "PINEAPPLE"), ("Lampshade", build_lampshade, "LAMPSHADE"),
         ("PaperBoat", build_paperboat, "PAPER BOAT"), ("SandCastle", build_sandcastle, "SANDCASTLE")]

# order here = order in the customise menu
ASSETS = [Asset("SM_Hat_" + n, fn, {k: mi(v) if v else TINT for k, v in SLOTS[n].items()}) for n, fn, _ in BUILD]
NAMES = {"SM_Hat_" + n: label for n, _, label in BUILD}
