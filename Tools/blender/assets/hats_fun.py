"""Second set of ball hats: seven big silhouettes, each with one joke for whoever looks closer. 1 unit = 1 m.

Same rules as hats.py: 0.25 m ball, origin at the BALL'S CENTRE, +X forward, slot "Tint" takes the player's trim colour.
Every hat is built upright, then tipped a few degrees about the ball's centre, so it sits at an angle and still touches.

  * Wizard      a wilted tip that has hooked a falling star
  * Pirate      tricorn; the skull has lost an eye, and wears a patch
  * TrafficCone a seagull has fallen asleep on the foot
  * Teapot      cup print in front, forgotten teabag tag behind, a drip on the spout
  * Sombrero    a gecko sunning itself on the back of the brim
  * Toadstool   somebody's front door, and a snail on the roof
  * FriedEgg    a toast soldier on guard in the yolk, and sauce all over the lot
"""
import math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from kit_lib import *
from hats import lathe, dome, blob, ring_pts, mi, TINT


# ---------------------------------------------------------------- helpers

def mark(m):
    return len(m.bm.verts)


def turn(m, first, rx=0.0, ry=0.0, rz=0.0, at=(0, 0, 0)):
    """Turn everything made since `mark` about `at`: rx + tips toward -Y, ry + tips forward (degrees)."""
    m.bm.verts.ensure_lookup_table()                         # bmesh wrappers aren't stable set members: go by index
    r = [Matrix.Rotation(math.radians(a), 4, x) for a, x in ((rz, "Z"), (ry, "Y"), (rx, "X"))]
    mat = Matrix.Translation(Vector(at)) @ r[0] @ r[1] @ r[2] @ Matrix.Translation(-Vector(at))
    for i in range(first, len(m.bm.verts)):
        m.bm.verts[i].co = mat @ m.bm.verts[i].co


def place(m, first, at, rx=0.0, ry=0.0, rz=0.0, scale=1.0, at0=(0, 0, 0)):
    """Turn and scale what was made since `mark` about its own centre `at0`, then move it by `at`."""
    turn(m, first, rx, ry, rz, at0)
    for i in range(first, len(m.bm.verts)):
        m.bm.verts[i].co = (m.bm.verts[i].co - Vector(at0)) * scale + Vector(at0) + Vector(at)


def sweep(m, path, radii, slot, n=8, flat=1.0, side=(1, 0, 0), rot=0.0):
    """A closed tube along a bent path that never twists. `slot` may be a list, one per band. `side` is the wide way of a
    flattened section, so n=4 with a small `flat` is a feather or a leaf."""
    path = [Vector(p) for p in path]
    bands = [slot] * (len(path) - 1) if isinstance(slot, str) else slot
    loops, s, last = [], Vector(side), None
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if last:
            s = last.rotation_difference(t) @ s
        s = (s - t * s.dot(t)).normalized()
        b, last = t.cross(s), t
        loops.append(add_ring(m, [tuple(p + (s * math.cos(a) + b * math.sin(a) * flat) * radii[i])
                                  for a in (2 * math.pi * k / n + math.radians(rot) for k in range(n))]))
    cap(m, loops[0], bands[0], up=False)
    for i, sl in enumerate(bands):
        bridge(m, loops[i], loops[i + 1], sl)
    cap(m, loops[-1], bands[-1])


def badge(m, outline, at, normal, slot, thick=0.006, sink=0.006, peak=None, up=(0, 0, 1), spin=0.0, stick=True):
    """A shape stuck on whatever is already there: outline [(right, up)] as seen from outside, each point dropped along
    -normal onto the surface (stick=False leaves it flat, for things that hang free). `peak` lifts the middle to a point."""
    at, nn = Vector(at), Vector(normal).normalized()
    u = Vector(up).cross(nn).normalized()
    v, c, s = nn.cross(u), math.cos(math.radians(spin)), math.sin(math.radians(spin))
    tree = BVHTree.FromBMesh(m.bm) if stick else None

    def put(x, y):
        p = at + u * (x * c - y * s) + v * (x * s + y * c)
        hit = tree.ray_cast(p + nn * 0.05, -nn, 0.12)[0] if stick else None
        return hit or p
    pts = [put(x, y) for x, y in outline]
    lo, hi = (add_ring(m, [tuple(p + nn * h) for p in pts]) for h in (-sink, thick))
    bridge(m, lo, hi, slot)
    cap(m, lo, slot, up=False, fill=True)
    if peak is None:
        cap(m, hi, slot, fill=True)
    else:
        mid = m.bm.verts.new(put(0, 0) + nn * peak)
        for i in range(len(hi)):
            m.face((hi[i], hi[(i + 1) % len(hi)], mid), slot)


def disc(r, n=6, sy=1.0):
    return [(r * math.cos(2 * math.pi * k / n), r * sy * math.sin(2 * math.pi * k / n)) for k in range(n)]


def star(r, inner=0.45, pts=5):
    return [((r if k % 2 == 0 else r * inner) * math.sin(-math.pi * k / pts), (r if k % 2 == 0 else r * inner) * math.cos(math.pi * k / pts))
            for k in range(2 * pts)]


def moon(r, n=6):
    """A crescent, horns to the right."""
    out = [(r * math.cos(a), r * math.sin(a)) for a in (math.radians(60 + 240 * k / n) for k in range(n + 1))]
    x0, y0 = out[-1]
    return out + [(x0 + (0 - 0.62 * r) * math.sin(math.pi * k / 4) * 1.1, y0 - 2 * y0 * k / 4) for k in range(1, 4)]


def polar(az, r, z):
    a = math.radians(az)
    return (r * math.cos(a), r * math.sin(a), z)


def away(az, lift=0.0):
    a = math.radians(az)
    return (math.cos(a), math.sin(a), lift)


# ---------------------------------------------------------------- hats

def build_wizard():
    m = Mesh("SM_Hat_Wizard", ["Body", "Tint", "Star"], seed=21)
    wave = lambda i, a: 0.016 * math.sin(2 * a + 0.9) + 0.008 * math.sin(3 * a)
    flop = lambda k: (lambda i, a: k * (1 + 0.06 * math.sin(3 * a + 1.0)))
    rings = [add_ring(m, ring_pts(16, 0, z, rfn=flop(r), zfn=wave if w else None))
             for r, z, w in ((0.135, 0.196, 0), (0.262, 0.186, 1), (0.282, 0.197, 1), (0.255, 0.206, 1), (0.13, 0.214, 0))]
    cap(m, rings[0], "Body", up=False)
    for a, b, s in zip(rings, rings[1:], ("Body", "Tint", "Tint", "Body")):
        bridge(m, a, b, s)
    # the cone: it sags in two creases, then gives up and flops over to the viewer's right
    sweep(m, [(0, 0, 0.205), (0, 0, 0.252), (0, 0, 0.256), (-0.006, -0.006, 0.315), (-0.012, -0.004, 0.328), (-0.03, 0.0, 0.392),
              (-0.038, 0.006, 0.404), (-0.056, 0.036, 0.462), (-0.066, 0.088, 0.496), (-0.066, 0.148, 0.480), (-0.062, 0.176, 0.432)],
          [0.146, 0.139, 0.128, 0.108, 0.090, 0.078, 0.062, 0.050, 0.036, 0.022, 0.008],
          ["Tint"] + ["Body"] * 9, n=10)
    badge(m, star(0.034), (-0.055, 0.180, 0.402), (1, 0.15, 0), "Star", thick=0.004, sink=0.004, peak=0.014, spin=12, stick=False)
    badge(m, moon(0.040), (0.114, 0.004, 0.292), (1, 0.03, 0.35), "Star", spin=-14)
    for az, r, z, s in ((-52, 0.112, 0.302, 0.022), (62, 0.100, 0.336, 0.024), (172, 0.118, 0.300, 0.034), (128, 0.120, 0.286, 0.018),
                        (-128, 0.118, 0.282, 0.020), (-20, 0.075, 0.375, 0.016), (-165, 0.105, 0.372, 0.017)):
        badge(m, star(s), polar(az, r, z), away(az, 0.35), "Star", thick=0.003, peak=0.009, spin=az)
    turn(m, 0, rx=5, ry=-6)
    return [m.finish()]


def build_pirate():
    m = Mesh("SM_Hat_Pirate", ["Body", "Edge", "Bone", "Tint"], seed=22)
    n = 24

    def corner(a):                                           # 1 at the three points, 0 where the brim is folded up
        d = min(abs((math.degrees(a) - c + 180) % 360 - 180) for c in (88, -88, 180))
        return max(0.0, 1 - d / 52) ** 1.5

    def loop(up, out):                                       # each (radius, z): folded up, and out at a point
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            w, front = corner(a), 0.035 * max(0.0, math.cos(a)) ** 3
            r, z = up[0] + (out[0] - up[0]) * w, up[1] + front * up[2] + (out[1] - up[1] - front * up[2]) * w
            pts.append((r * math.cos(a), r * math.sin(a), z))
        return add_ring(m, pts)
    loops = [loop((0.140, 0.196, 0), (0.140, 0.196)), loop((0.182, 0.206, 0), (0.215, 0.200)), loop((0.186, 0.270, 0.6), (0.270, 0.222)),
             loop((0.176, 0.318, 1), (0.300, 0.250)), loop((0.180, 0.334, 1), (0.312, 0.262)), loop((0.164, 0.334, 1), (0.296, 0.270)),
             loop((0.160, 0.312, 1), (0.284, 0.256)), loop((0.150, 0.230, 0), (0.170, 0.226))]
    cap(m, loops[0], "Body", up=False)
    for a, b, s in zip(loops, loops[1:], ("Body", "Body", "Body", "Edge", "Edge", "Edge", "Body")):
        bridge(m, a, b, s)
    cap(m, loops[-1], "Body")
    dome(m, 0.142, 0.22, 0.155, "Body", n=12, steps=3)
    # the skull, one eye patched
    first = mark(m)
    for s in (1, -1):
        sweep(m, [(0.186, -0.066, 0.276 - s * 0.034), (0.186, -0.052, 0.276 - s * 0.026), (0.186, 0.052, 0.276 + s * 0.026),
                  (0.186, 0.066, 0.276 + s * 0.034)], [0.014, 0.0075, 0.0075, 0.014], "Bone", n=5)
    blob(m, (0.192, 0, 0.290), (0.022, 0.044, 0.038), "Bone", subdiv=2)
    badge(m, [(-0.024, 0.012), (-0.020, -0.012), (0.020, -0.012), (0.024, 0.012)], (0.196, 0, 0.252), (1, 0, 0), "Bone", thick=0.012)
    badge(m, disc(0.0125, 6), (0.210, -0.017, 0.286), (1, -0.25, 0), "Body", thick=0.005)
    badge(m, disc(0.018, 6), (0.210, 0.018, 0.287), (1, 0.25, 0), "Body", thick=0.008)
    badge(m, [(-0.052, 0.004), (-0.052, -0.004), (0.052, -0.004), (0.052, 0.004)], (0.212, 0.0, 0.300), (1, 0, 0.1), "Body", thick=0.005, spin=-28)
    badge(m, [(0, 0.007), (-0.006, -0.005), (0.006, -0.005)], (0.212, 0, 0.268), (1, 0, 0), "Body", thick=0.003)
    place(m, first, (0.002, 0, 0), ry=-6, scale=1.18, at0=(0.186, 0, 0.270))
    # an ostrich plume tucked in behind the fold on the viewer's left: plump, so it reads from every side, and curling over at the tip
    sweep(m, [(0.050, -0.128, 0.270), (0.042, -0.160, 0.322), (0.024, -0.192, 0.376), (-0.006, -0.216, 0.426), (-0.050, -0.224, 0.466), (-0.104, -0.212, 0.484),
              (-0.150, -0.188, 0.470), (-0.176, -0.166, 0.436), (-0.180, -0.156, 0.404)],
          [0.008, 0.030, 0.050, 0.062, 0.067, 0.064, 0.054, 0.036, 0.008], "Tint", n=6, flat=0.5, side=(0.8, -0.5, 0))
    sweep(m, [(0.050, -0.128, 0.262), (0.042, -0.172, 0.318), (0.028, -0.214, 0.372)], [0.007, 0.007, 0.002], "Bone", n=4)
    turn(m, 0, rx=-5, ry=-5)
    return [m.finish()]


def build_cone():
    m = Mesh("SM_Hat_TrafficCone", ["Orange", "White", "Tint", "Rubber", "Wing"], seed=23)
    # a floppy square foot that sags over the ball
    half, sq = 0.172, []
    for k in range(4):
        for t in (-0.78, -0.26, 0.26, 0.78):
            x, y = half, half * t
            for _ in range(k):
                x, y = -y, x
            sq.append((x, y))
    foot = lambda grow, z: add_ring(m, [(x * grow, y * grow, z - 0.30 * max(0.0, math.hypot(x, y) * grow - 0.15)) for x, y in sq])
    a, b, c, d = foot(0.97, 0.194), foot(1.0, 0.204), foot(0.98, 0.222), foot(0.86, 0.230)
    cap(m, a, "Rubber", up=False)
    for p, q in ((a, b), (b, c), (c, d)):
        bridge(m, p, q, "Rubber")
    cap(m, d, "Rubber")

    def path(z):                                             # the lean: straight at the foot, tired at the top
        t = (z - 0.22) / 0.30
        return Vector((-0.007 * t * t, 0.083 * t * t, 0))
    first, n = mark(m), 14
    levels = [(0.150, 0.222, "Orange"), (0.140, 0.240, "Orange"), (0.128, 0.266, "White"), (0.107, 0.320, "Orange"), (0.099, 0.340, "Tint"),
              (0.075, 0.408, "Orange"), (0.046, 0.504, "Orange"), (0.036, 0.512, "Rubber"), (0.026, 0.485, "Rubber")]
    loops = []
    for r, z, _ in levels:
        o, pts = path(z), []
        for i in range(n):
            a = 2 * math.pi * i / n
            dent = 0.5 * max(0.0, math.cos(a + math.radians(82))) ** 2 * math.exp(-((z - 0.375) / 0.06) ** 2)
            rr = r * (1 - dent)
            pts.append((o.x + rr * math.cos(a), o.y + rr * math.sin(a), z))
        loops.append(add_ring(m, pts))
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    cap(m, loops[-1], "Rubber")
    cap(m, loops[0], "Orange", up=False)
    # a seagull, fast asleep on the back corner of the foot: chin on its chest, eyes shut
    gull = mark(m)
    sweep(m, [(-0.074, 0, 0.040), (-0.052, 0, 0.036), (-0.018, 0, 0.031), (0.022, 0, 0.033), (0.050, 0, 0.042), (0.062, 0, 0.050)],
          [0.006, 0.026, 0.039, 0.041, 0.030, 0.010], "White", n=8, flat=0.84, side=(0, 1, 0))
    blob(m, (0.046, 0, 0.071), (0.031, 0.029, 0.027), "White")
    sweep(m, [(0.070, 0, 0.070), (0.090, 0, 0.063), (0.106, 0, 0.053)], [0.011, 0.009, 0.003], "Orange", n=5)
    for y in (1, -1):                                        # folded wings, black tips crossed over the tail
        sweep(m, [(0.034, y * 0.034, 0.044), (0.010, y * 0.040, 0.046), (-0.030, y * 0.033, 0.050), (-0.062, y * 0.016, 0.052), (-0.100, -y * 0.006, 0.054)],
              [0.006, 0.027, 0.025, 0.014, 0.003], ["Wing", "Wing", "Wing", "Rubber"], n=5, flat=0.42, side=(0, y * 0.45, 0.9))
        badge(m, [(-0.011, 0.004), (-0.006, -0.003), (0.006, -0.003), (0.011, 0.004), (0.006, 0.001), (-0.006, 0.001)], (0.064, y * 0.024, 0.076),
              (0.45, y, 0.12), "Rubber", thick=0.003)
    place(m, gull, polar(135, 0.200, 0.203), ry=-4, rz=190, scale=1.18)
    turn(m, 0, rz=34)
    turn(m, 0, rx=6, ry=-7)
    return [m.finish()]


def build_teapot():
    m = Mesh("SM_Hat_Teapot", ["China", "Tint", "Gold", "Tea", "Print"], seed=24)
    # one flat facet faces forward, for the print
    lathe(m, [(0.130, 0.194, "Tint"), (0.138, 0.228, "China"), (0.174, 0.264, "China"), (0.182, 0.340, "China"), (0.154, 0.378, "China"),
              (0.112, 0.400, "Gold"), (0.114, 0.411, "Gold"), (0.098, 0.413, "China")], n=12, rot=15)
    dome(m, 0.100, 0.411, 0.050, "Tint", n=10, steps=2)
    blob(m, (0, 0, 0.478), (0.024, 0.024, 0.022), "Gold")
    sweep(m, [(0, 0.120, 0.290), (0, 0.186, 0.296), (0, 0.226, 0.336), (0, 0.242, 0.390), (0, 0.264, 0.414)],
          [0.058, 0.044, 0.030, 0.023, 0.028], ["China", "China", "China", "Gold"], n=8)
    sweep(m, [(0, -0.140, 0.368), (0, -0.204, 0.392), (0, -0.258, 0.366), (0, -0.270, 0.312), (0, -0.236, 0.266), (0, -0.150, 0.262)],
          [0.020, 0.019, 0.018, 0.018, 0.018, 0.020], "China", n=6)
    sweep(m, [(0, 0.274, 0.408), (0, 0.275, 0.388), (0, 0.276, 0.366), (0, 0.276, 0.350)], [0.005, 0.010, 0.017, 0.007], "Tea", n=6)
    # the print: a teacup, of course, on its saucer, with a curl of steam
    f, up = (1, 0, 0), (0, 0, 1)
    badge(m, [(-0.034, 0.018), (-0.031, -0.004), (-0.017, -0.019), (0.015, -0.019), (0.029, -0.004), (0.032, 0.018)], (0.17, -0.004, 0.302), f, "Print")
    badge(m, [(-0.036, 0.003), (-0.027, -0.004), (0.027, -0.004), (0.036, 0.003)], (0.17, -0.004, 0.275), f, "Print")
    badge(m, [(0.026, 0.014), (0.045, 0.014), (0.047, 0.003), (0.038, -0.008), (0.026, -0.010), (0.028, -0.003), (0.035, -0.001), (0.039, 0.007), (0.026, 0.007)],
          (0.17, -0.004, 0.302), f, "Print")
    badge(m, [(-0.005, -0.008), (0.002, -0.008), (0.000, -0.003), (0.006, 0.002), (0.002, 0.009), (-0.005, 0.009), (-0.001, 0.003), (-0.007, -0.002)],
          (0.17, -0.004, 0.330), f, "Print")
    # the teabag's tag, still hanging out of the lid at the back
    b = (-0.87, -0.40, 0.50)
    sweep(m, [(-0.090, -0.040, 0.412), (-0.116, -0.054, 0.410), (-0.160, -0.074, 0.384)], [0.004] * 3, "Tea", n=4)
    badge(m, [(-0.034, -0.052), (0.034, -0.052), (0.034, 0.012), (0.013, 0.032), (-0.013, 0.032), (-0.034, 0.012)], (-0.176, -0.081, 0.358), b, "Tint",
          thick=0.006, spin=7, stick=False)
    badge(m, [(0, -0.036), (0.022, -0.010), (0.015, 0.006), (0, -0.002), (-0.015, 0.006), (-0.022, -0.010)], (-0.176, -0.081, 0.358), b, "Print",
          thick=0.004, spin=7)
    turn(m, 0, rx=-6, ry=-4)
    return [m.finish()]


def build_sombrero():
    m = Mesh("SM_Hat_Sombrero", ["Straw", "Tint", "Trim", "Gecko", "Eye"], seed=25)
    n = 16
    zig = lambda lo, hi: (lambda i, a: hi if i % 2 else lo)
    prof = lambda r: 0.212 - 0.10 * max(0.0, r - 0.14) + 4.2 * max(0.0, r - 0.20) ** 2 + 26 * max(0.0, r - 0.24) ** 3   # dips, then curls up
    lo = [add_ring(m, ring_pts(n, r, prof(r) - 0.014)) for r in (0.135, 0.225, 0.290)]
    top = [add_ring(m, ring_pts(n, 0, 0, rfn=f, zfn=lambda i, a, f=f: prof(f(i, a))))
           for f in (zig(0.300, 0.300), zig(0.284, 0.284), zig(0.276, 0.236), zig(0.246, 0.206), zig(0.140, 0.140))]
    cap(m, lo[0], "Straw", up=False)
    for a, b, s in zip(lo + top, (lo + top)[1:], ("Straw", "Straw", "Tint", "Trim", "Straw", "Tint", "Straw")):
        bridge(m, a, b, s)
    crown = [add_ring(m, ring_pts(n, 0, 0, rfn=zig(*r), zfn=zig(*z))) for r, z in
             (((0.140, 0.140), (0.205, 0.205)), ((0.139, 0.139), (0.246, 0.246)), ((0.135, 0.127), (0.258, 0.292)), ((0.128, 0.119), (0.288, 0.322)),
              ((0.112, 0.112), (0.345, 0.345)), ((0.094, 0.094), (0.410, 0.410)), ((0.066, 0.066), (0.456, 0.456)), ((0.026, 0.026), (0.476, 0.476)))]
    for a, b, s in zip(crown, crown[1:], ("Trim", "Straw", "Tint", "Straw", "Straw", "Straw", "Straw")):
        bridge(m, a, b, s)
    cap(m, crown[-1], "Straw")
    for k in range(8):                                       # bobbles round the edge
        blob(m, polar(45 * k + 11, 0.299, prof(0.299) - 0.004), (0.016, 0.016, 0.018), "Trim" if k % 2 else "Tint")
    # the gecko, flat out in the shade behind the crown
    first = mark(m)
    sweep(m, [(0.098, 0.020, 0.0), (0.078, 0.006, 0.003), (0.052, 0.0, 0.004), (0.020, 0.004, 0.006), (-0.012, 0.0, 0.005), (-0.040, -0.012, 0.002),
              (-0.066, -0.010, 0), (-0.082, 0.010, 0), (-0.078, 0.028, 0)], [0.006, 0.019, 0.013, 0.019, 0.015, 0.009, 0.006, 0.004, 0.002], "Gecko",
          n=5, flat=0.8, side=(0, 1, 0))
    for x, y, fx in ((0.036, 1, 0.022), (0.036, -1, -0.004), (-0.004, 1, -0.018), (-0.004, -1, 0.010)):
        sweep(m, [(x, y * 0.010, 0.002), (x + fx, y * 0.036, 0.002), (x + fx * 1.8, y * 0.046, -0.002)], [0.007, 0.006, 0.009], "Gecko", n=4)
    for y in (0.022, -0.008):
        blob(m, (0.084, y, 0.014), (0.007, 0.007, 0.007), "Eye")
    m.bm.verts.ensure_lookup_table()
    for i in range(first, len(m.bm.verts)):                  # head and tail follow the brim up
        m.bm.verts[i].co.z += 1.3 * m.bm.verts[i].co.x ** 2
    place(m, first, (-0.196, -0.012, 0.221), ry=3, rz=74, scale=1.25)
    turn(m, 0, rx=5, ry=-7)
    return [m.finish()]


def build_toadstool():
    m = Mesh("SM_Hat_Toadstool", ["Cap", "Tint", "Stem", "Door", "Snail"], seed=26)
    # a fat stem with a frill, flared where it meets the ball
    lathe(m, [(0.150, 0.186, "Stem"), (0.128, 0.215, "Stem"), (0.112, 0.262, "Stem"), (0.104, 0.330, "Stem")], n=12)
    first = mark(m)
    n, rx, rz, z0 = 14, 0.232, 0.180, 0.312
    lathe(m, [(0.100, z0 + 0.012, "Stem"), (0.205, z0 - 0.018, "Stem"), (0.231, z0 - 0.014, "Tint"), (0.237, z0 + 0.008, "Cap"), (0.212, z0 + 0.078, "Cap"),
              (0.160, z0 + 0.132, "Cap"), (0.088, z0 + 0.168, "Cap"), (0.020, z0 + 0.180, "Cap")], n=n)
    # cream and trim-coloured spots mixed, so a red trim still leaves a spotty cap
    for k, (az, el, r) in enumerate(((8, 38, 0.044), (-46, 22, 0.034), (58, 20, 0.032), (-20, 72, 0.034), (100, 46, 0.040), (-92, 44, 0.036), (150, 24, 0.036),
                      (-142, 30, 0.042), (172, 66, 0.030), (28, 10, 0.018), (-72, 8, 0.018))):
        e, a = math.radians(el), math.radians(az)
        p = (rx * math.cos(e) * math.cos(a), rx * math.cos(e) * math.sin(a), z0 + rz * math.sin(e))
        nn = (math.cos(e) * math.cos(a) / rx, math.cos(e) * math.sin(a) / rx, math.sin(e) / rz)
        badge(m, disc(r, 6), p, nn, "Stem" if k in (1, 2, 4, 6, 8, 10) else "Tint", thick=0.005, peak=0.012, spin=az, up=(0, 0.02, 1))
    # the lodger on the roof: foot, shell with a spiral, two stalks
    snail = mark(m)
    sweep(m, [(-0.050, 0, 0.004), (-0.025, 0, 0.007), (0.020, 0, 0.008), (0.042, 0, 0.016), (0.052, 0, 0.034), (0.056, 0, 0.046)],
          [0.003, 0.012, 0.013, 0.012, 0.012, 0.008], "Stem", n=6)
    for y in (0.008, -0.008):
        sweep(m, [(0.054, y * 0.6, 0.040), (0.062, y * 1.6, 0.064), (0.064, y * 1.8, 0.070)], [0.003, 0.003, 0.006], "Stem", n=4)
    disc_y = [add_ring(m, [(-0.008 + x, y, 0.044 + z) for x, z in disc(r, 9)]) for y, r in ((-0.019, 0.016), (-0.008, 0.037), (0.008, 0.037), (0.019, 0.016))]
    for a, b in zip(disc_y, disc_y[1:]):
        bridge(m, a, b, "Snail")
    cap(m, disc_y[0], "Snail")
    cap(m, disc_y[-1], "Snail")
    for y in (0.019, -0.019):                                # the whorl, on both sides
        w = [(0.028 * (1 - k / 8) * math.cos(k + 2.4), 0.028 * (1 - k / 8) * math.sin(k + 2.4)) for k in range(6)]
        hull = w + [(x * 0.64, z * 0.64) for x, z in w[::-1]]
        badge(m, hull, (-0.008, y, 0.044), (0, y, 0), "Door", thick=0.002, sink=0.003)
    place(m, snail, (-0.128, -0.075, z0 + 0.128), rx=-18, ry=-28, rz=28, scale=1.15)
    turn(m, first, rx=-7, ry=-8, at=(0, 0, z0))
    # home sweet home: front door and knob
    arch = [(-0.032, -0.030), (0.032, -0.030), (0.032, 0.014), (0.022, 0.032), (0, 0.041), (-0.022, 0.032), (-0.032, 0.014)]
    badge(m, [(x * 1.28, y * 1.2) for x, y in arch], (0.116, 0.0, 0.252), (1, 0, 0), "Tint")
    badge(m, arch, (0.116, 0.0, 0.252), (1, 0, 0), "Door")
    badge(m, disc(0.007, 5), (0.126, 0.018, 0.252), (1, 0, 0), "Snail", peak=0.010)
    return [m.finish()]


def build_egg():
    m = Mesh("SM_Hat_FriedEgg", ["White", "Crisp", "Yolk", "Crumb", "Tint", "Bearskin"], seed=27)
    n = 28

    def on(deg, a, h):
        t = math.radians(deg)
        return ((0.25 + h) * math.sin(t) * math.cos(a), (0.25 + h) * math.sin(t) * math.sin(a), (0.25 + h) * math.cos(t))

    def run(a):
        """How far down the ball the white has spread, in degrees from the top: short in front, where a face lives."""
        lumps = sum(h * math.exp(-(((math.degrees(a) - c + 180) % 360 - 180) / w) ** 2) for c, w, h in
                    ((44, 13, 7), (94, 19, 15), (138, 13, 5), (184, 26, 27), (232, 13, 5), (274, 24, 15), (322, 11, 3), (0, 9, 3)))
        return 44 + lumps

    def loop(f, h, back=0.0):
        return add_ring(m, [on(run(a) * f - back, a, h) for a in (2 * math.pi * i / n for i in range(n))])
    loops = [loop(1, -0.008), loop(1, 0.006, -0.6), loop(1, 0.017, 2.0), loop(1, 0.024, 7), loop(0.72, 0.034), loop(0.40, 0.040), loop(0.14, 0.038)]
    for a, b, s in zip(loops, loops[1:], ("Crisp", "Crisp", "White", "White", "White", "White")):
        bridge(m, a, b, s)
    cap(m, loops[-1], "White")
    first = mark(m)
    lathe(m, [(0.090, 0.236, "Yolk"), (0.094, 0.270, "Yolk"), (0.086, 0.298, "Yolk"), (0.060, 0.322, "Yolk"), (0.022, 0.333, "Yolk")], n=12)
    turn(m, first, ry=23, rx=5)
    # sauce, squeezed on in one go from the front edge to the back, straight over the yolk: a fat ribbon laid on whatever is there
    tree, n = BVHTree.FromBMesh(m.bm), 26
    line = [(0.166 - 0.366 * t, (0.098 - 0.018 * t) * math.cos(math.pi * 4.7 * t)) for t in (k / (n - 1) for k in range(n))]
    laid = []
    for x, y in line:
        d = Vector((x, y, math.sqrt(0.27 ** 2 - x * x - y * y))).normalized()
        laid.append((tree.ray_cast(d * 0.6, -d)[0], d))
    rings = []
    for i, (p, up) in enumerate(laid):
        t = laid[min(i + 1, n - 1)][0] - laid[max(i - 1, 0)][0]
        s, w = t.cross(up).normalized(), 0.008 if i in (0, n - 1) else 0.0185
        rings.append(add_ring(m, [tuple(p + s * w * a + up * h) for a, h in ((-1, -0.010), (1, -0.010), (0.7, 0.012), (-0.7, 0.012))]))
    cap(m, rings[0], "Tint")
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Tint")
    cap(m, rings[-1], "Tint")
    # the soldier: a strip of toast in the player's colours, under a bearskin
    first, w, d = mark(m), 0.036, 0.021

    def box(z0, z1, g, slot):
        lo, hi = (add_ring(m, [(d * g, -w * g, z), (d * g, w * g, z), (-d * g, w * g, z), (-d * g, -w * g, z)]) for z in (z0, z1))
        cap(m, lo, slot, up=False)
        bridge(m, lo, hi, slot)
        cap(m, hi, slot)
    box(-0.03, 0.122, 1.0, "Crisp")
    for x in (d, -d):                                        # crumb inside the crust, front and back
        badge(m, [(-0.027, -0.075), (0.027, -0.075), (0.027, 0.075), (-0.027, 0.075)], (x, 0, 0.046), (x, 0, 0), "Crumb", thick=0.002)
    box(0.016, 0.082, 1.15, "Tint")
    lathe(m, [(0.044, 0.108, "Bearskin"), (0.050, 0.136, "Bearskin"), (0.044, 0.172, "Bearskin"), (0.022, 0.190, "Bearskin")], n=8)
    for y in (-0.013, 0.013):
        badge(m, disc(0.006, 5), (d, y, 0.096), (1, 0, 0), "Bearskin", thick=0.002)
    for x in (d, -d):
        badge(m, [(-0.040, 0.016), (-0.036, 0.023), (0.040, -0.016), (0.036, -0.023)][::-1], (x, 0, 0.050), (x, 0, 0), "Yolk", thick=0.003)
    place(m, first, (-0.012, 0.018, 0.300), rx=-9, ry=-5, rz=-8, scale=1.05)
    return [m.finish()]


# order here = order in the customise menu, after hats.py's
HATS = [
    ("Wizard", "WIZARD", build_wizard, {"Body": "PropPurple", "Star": "PropYellow"}),
    ("Pirate", "PIRATE", build_pirate, {"Body": "PropBlack", "Edge": "Gold", "Bone": "MilkWhite"}),
    ("TrafficCone", "TRAFFIC CONE", build_cone, {"Orange": "PropOrange", "White": "PropWhite", "Rubber": "PropRubber", "Wing": "Silver"}),
    ("Teapot", "TEAPOT", build_teapot, {"China": "MilkWhite", "Gold": "Gold", "Tea": "Cocoa", "Print": "PropRoofBlue"}),
    ("Sombrero", "SOMBRERO", build_sombrero, {"Straw": "PropFarmHay", "Trim": "CandyRed", "Gecko": "PropGreen", "Eye": "PropBlack"}),
    ("Toadstool", "TOADSTOOL", build_toadstool, {"Cap": "CandyRed", "Stem": "Cream", "Door": "PropDoor", "Snail": "Gold"}),
    ("FriedEgg", "FRIED EGG", build_egg, {"White": "PropWhite", "Crisp": "PropSweetsDough", "Yolk": "Sun", "Crumb": "MilkWhite", "Bearskin": "PropBlack"}),
]

ASSETS = [Asset("SM_Hat_" + n, fn, {"Tint": TINT, **{k: mi(v) for k, v in sl.items()}}) for n, _, fn, sl in HATS]
NAMES = {"SM_Hat_" + n: label for n, label, _, _ in HATS}
