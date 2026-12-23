"""Red Rag Rodeo environment pass, 23 December 2026. Metres, +X forward, floor at z = 0. Blender +Y is Unreal -Y.

Extra and replacement pieces for the map built by Tools/red_rag_rodeo_build.py. The first set, assets/rodeo.py, is
untouched: each replacement here has a new name.

  * SM_RodeoEnv_Floor       ring floor, radius 24 m, one flat sheet of sand facets in four close tones, with rake arcs and
                            hoof prints 3 to 4 mm proud. Same collision box as SM_Rodeo_Ground, which it replaces.
  * SM_RodeoEnv_Desert      sand from 24 m to 150 m that shares the floor's edge points. Flat to 45 m, then dunes. No collision.
  * SM_RodeoEnv_Bale        hay bale in pressed flakes with sunk twine. Never outside 1.6 x 1 x 1 m, same collision box as
                            SM_Rodeo_Bale, which it replaces.
  * SM_RodeoEnv_HayScatter  loose straw on the ground round a bale. Flat, no collision.
  * SM_RodeoEnv_BullBody, _BullBodyStar   angular two-tone bull body for the same head, leg and tail joints.
  * SM_RodeoEnv_Bunting     one 4 m fence bay of sagging string and seven flags along Blender -Y, like SM_Rodeo_Fence. No red:
                            the second rag is a red pennant.
  * SM_RodeoEnv_FansA, _FansB   seven seated spectators for one bench, with gaps where the hopping ones stand (y +-1.65).
  * SM_RodeoEnv_Valance     8 m scalloped cloth for the front of a stand's roof. Origin at the roof's front edge, underneath.
  * SM_RodeoEnv_RanchArch   ranch gateway, 5.6 m wide and 5 m tall, with a horned skull.
  * SM_RodeoEnv_Wheel       1.2 m wagon wheel, upright in the YZ plane. Origin at its foot.
  * SM_RodeoEnv_Cliff       44 m terraced red rock wall for the horizon, front to +X.
"""
import math
import random
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from kit_lib import *
from magma import obox
from props_critter import ell, slab, limb, mi, hullp

# TUNE
SEED = 1223
RADIUS = 24.0       # floor radius: the same as SM_Rodeo_Ground
RIM = 72            # points shared by the floor's edge and the desert
CELL = 1.25         # size of a sand facet on the floor, m
RAKES = 30          # rake arcs on the floor
EXTRA_COLOURS = {
    'RodeoEnvSand': ((0.71, 0.293, 0.092), 0.06, 0, 1.0),
    'RodeoEnvSandLight': ((0.755, 0.322, 0.107), 0.06, 0, 1.0),
    'RodeoEnvSandDark': ((0.657, 0.264, 0.081), 0.06, 0, 1.0),
    'RodeoEnvSandDeep': ((0.585, 0.227, 0.069), 0.06, 0, 1.0),
    'RodeoEnvMark': ((0.45, 0.165, 0.05), 0.04, 0, 1.0),
    'RodeoEnvHay': ((0.98, 0.49, 0.045), 0.1, 0.08, 1.0),
    'RodeoEnvHayLight': ((1.0, 0.57, 0.085), 0.1, 0.08, 1.0),
    'RodeoEnvHayDark': ((0.6, 0.27, 0.035), 0.1, 0.04, 1.0),
    'RodeoEnvTwine': ((0.2, 0.075, 0.035), 0.05, 0, 1.0),
    'RodeoEnvHide': ((0.25, 0.1, 0.045), 0.08, 0.1, 1.0),
    'RodeoEnvRock': ((0.58, 0.235, 0.12), 0.14, 0, 1.0),
    'RodeoEnvRockPale': ((0.72, 0.36, 0.2), 0.14, 0, 1.0),
    'RodeoEnvDenim': ((0.09, 0.2, 0.42), 0.06, 0.05, 1.0),
    'RodeoEnvScrub': ((0.3, 0.27, 0.06), 0.12, 0, 1.0),
    'RodeoEnvScrubTip': ((0.62, 0.5, 0.16), 0.12, 0, 1.0),
    # recolours for pieces from other modules, set on the map
    'RodeoEnvFence': ((0.2, 0.085, 0.036), 0.1, 0, 1.0),
    'RodeoEnvFenceDark': ((0.14, 0.06, 0.028), 0.1, 0, 1.0),
    'RodeoEnvCloud': ((0.95, 0.84, 0.75), 0.03, 0.45, 1.0),
}
VARIATION_SCALE = {'RodeoEnvSand': 420, 'RodeoEnvSandLight': 420, 'RodeoEnvSandDark': 420, 'RodeoEnvSandDeep': 420,
                   'RodeoEnvRock': 900, 'RodeoEnvRockPale': 900}
NO_COLLISION = ['SM_RodeoEnv_Desert', 'SM_RodeoEnv_HayScatter', 'SM_RodeoEnv_BullBody', 'SM_RodeoEnv_BullBodyStar',
                'SM_RodeoEnv_Bunting', 'SM_RodeoEnv_FansA', 'SM_RodeoEnv_FansB', 'SM_RodeoEnv_Valance',
                'SM_RodeoEnv_RanchArch', 'SM_RodeoEnv_Wheel', 'SM_RodeoEnv_Cliff']

SANDS = dict(Sand='RodeoEnvSand', SandLight='RodeoEnvSandLight', SandDark='RodeoEnvSandDark', SandDeep='RodeoEnvSandDeep')


def tone(rnd, x, y, spread=1.0):
    """Sand tone from slow waves plus a little chance, so facets gather into patches instead of speckling."""
    v = (math.sin(x * .37 + 1.3) * math.cos(y * .31 - .6) + .6 * math.sin(x * .16 - y * .21 + 2.1)) * .42
    v += rnd.uniform(-.8, .8) * spread
    return 'SandLight' if v > .42 else 'Sand' if v > -.22 else 'SandDark' if v > -.82 else 'SandDeep'


def rim():
    return [(RADIUS * math.cos(2 * math.pi * i / RIM), RADIUS * math.sin(2 * math.pi * i / RIM)) for i in range(RIM)]


def flat(m, pts, z, slot):
    """A flat patch that must face up."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    m.face(add_ring(m, [(x, y, z) for x, y in (pts if area > 0 else pts[::-1])]), slot)


def build_floor():
    name = 'SM_RodeoEnv_Floor'
    m = Mesh(name, list(SANDS) + ['Mark'], seed=SEED)
    rnd = m.rnd
    pts = [Vector(p) for p in rim()]
    row = CELL * .87
    n = int(RADIUS / row) + 1
    for j in range(-n, n + 1):
        for i in range(-n - 2, n + 3):
            x = (i + (j % 2) * .5) * CELL + rnd.uniform(-.42, .42)
            y = j * row + rnd.uniform(-.42, .42)
            if math.hypot(x, y) < RADIUS - .9:
                pts.append(Vector((x, y)))
    vs, _, faces, *_ = delaunay_2d_cdt(pts, [], [list(range(RIM))], 1, 1e-4)
    bv = [m.bm.verts.new((v.x, v.y, 0)) for v in vs]
    for f in faces:
        if (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]]) < 0:
            f = f[::-1]
        c = sum((vs[i] for i in f), Vector((0, 0))) / 3
        m.face([bv[i] for i in f], tone(rnd, c.x, c.y))
    # rake arcs: short curved sweeps left by the harrow, tapered at both ends
    for i in range(RAKES):
        r = 3.5 + 19 * math.sqrt((i + .5) / RAKES)
        a0 = i * 2.4 + rnd.uniform(-.3, .3)
        span = rnd.uniform(2.2, 4.6) / r
        for k in range(rnd.choice((2, 3))):
            rr = r + k * .3
            q = [a0 + k * .05 + span * t / 5 for t in range(6)]
            w = [0, .035, .05, .05, .035, 0]
            flat(m, [((rr - d) * math.cos(a), (rr - d) * math.sin(a)) for a, d in zip(q, w)]
                 + [((rr + d) * math.cos(a), (rr + d) * math.sin(a)) for a, d in list(zip(q, w))[-2:0:-1]], .003, 'SandDeep')
    # hoof prints: two trails wandering in from each gate, cloven prints in pairs
    for side in (-1, 1):
        for trail in range(2):
            x, y, h = (trail - .5) * 1.1, side * 21.0, -side * math.pi / 2
            for step in range(21):
                h += rnd.uniform(-.13, .13) + (trail - .5) * .05
                x, y = x + .8 * math.cos(h), y + .8 * math.sin(h)
                off = .24 * (-1) ** step
                cx, cy = x - off * math.sin(h), y + off * math.cos(h)
                for s in (-1, 1):
                    toe = [(-.11, .02 * s), (-.09, .085 * s), (.02, .1 * s), (.12, .035 * s), (.05, .018 * s)]
                    flat(m, [(cx + u * math.cos(h) - v * math.sin(h), cy + u * math.sin(h) + v * math.cos(h))
                             for u, v in toe], .004, 'Mark')
    return [m.finish(recalc=False), collision_box(name, (48, 48, 1), (0, 0, -.5))]


def dune(x, y):
    """Height of the desert: nothing to 45 m, where buildings and cacti stand, then dunes that sink away behind the crest."""
    r, a = math.hypot(x, y), math.atan2(y, x)
    if r <= 45:
        return 0.0
    rise = min(1, (r - 45) / 48)
    rise = rise * rise * (3 - 2 * rise)
    crest = 4.4 + 1.7 * math.sin(a * 3 + .8) + 1.3 * math.sin(a * 7 - .4) + .6 * math.sin(a * 13 + 2)
    ripple = math.sin(r * .19 + 2.2 * math.sin(a * 4)) * .7 * rise
    fall = max(0, (r - 100) / 50)
    return (crest * rise + ripple) * (1 - fall) - 1.2 * fall


def build_desert():
    m = Mesh('SM_RodeoEnv_Desert', list(SANDS), seed=SEED + 1)
    rnd = m.rnd
    rings = [add_ring(m, [(x, y, 0) for x, y in rim()])]
    radii = [26.6, 29.8, 33.6, 38, 43, 49, 56, 64, 73, 82, 91, 100, 112, 128, 150]
    for k, r in enumerate(radii):
        ring = []
        for i in range(RIM):
            a = 2 * math.pi * (i + (k % 2) * .5 - .25 + rnd.uniform(-.24, .24)) / RIM
            rr = r * (1 + rnd.uniform(-.028, .028))
            x, y = rr * math.cos(a), rr * math.sin(a)
            ring.append(m.bm.verts.new((x, y, dune(x, y))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(RIM):
            j = (i + 1) % RIM
            quads = [(a[i], b[i], b[j]), (a[i], b[j], a[j])] if rnd.random() < .5 else [(a[i], b[i], a[j]), (a[j], b[i], b[j])]
            for q in quads:
                c = (q[0].co + q[1].co + q[2].co) / 3
                m.face(q, tone(rnd, c.x * .5, c.y * .5, .8))
    return [m.finish(recalc=False)]


def build_bale():
    name = 'SM_RodeoEnv_Bale'
    m = Mesh(name, ['Hay', 'HayLight', 'HayDark', 'Twine'], seed=SEED + 2)
    rnd = m.rnd

    def ring(x, hy, lo, hi, c=.06):
        j = lambda: rnd.uniform(-.011, .011)
        lean = rnd.uniform(-.018, .018)                         # flakes lean a little, so the seams aren't ruled lines
        return add_ring(m, [(max(-.795, min(.795, px + lean * (pz * 2 - 1) + j())), max(-.489, min(.489, py + j())),
                             max(0, min(.997, pz + j() * .6))) for px, py, pz in [(x, hy, hi - c), (x, hy - c, hi), (x, c - hy, hi), (x, -hy, hi - c),
                            (x, -hy, lo + c), (x, c - hy, lo), (x, hy - c, lo), (x, hy, lo + c)]])
    cuts = [-.79, -.55, -.3, -.02, .27, .54, .79]
    ties = (1, 5)                                               # the twine pulls the hay in at these two seams
    last = None
    for k, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        hy, hi = rnd.uniform(.466, .486), rnd.uniform(.972, .994)
        g0, g1 = [(.06 if c in ties else .026) for c in (k, k + 1)]
        e = .03
        slot = ('Hay', 'HayLight', 'Hay', 'Hay', 'HayLight', 'Hay')[k]
        rs = [ring(x0, hy - g0, g0 * .3, hi - g0), ring(x0 + e, hy, 0, hi), ring(x1 - e, hy, 0, hi), ring(x1, hy - g1, g1 * .3, hi - g1)]
        if last:
            bridge(m, last, rs[0], 'HayDark')
        else:
            cap(m, rs[0], 'HayDark', up=False)
        bridge(m, rs[0], rs[1], 'HayDark' if k else 'Hay')
        bridge(m, rs[1], rs[2], slot)
        bridge(m, rs[2], rs[3], 'HayDark' if k < 5 else 'Hay')
        last = rs[3]
    cap(m, last, 'HayDark')
    for k in ties:                                              # sunk twine, standing just clear of the groove
        x = cuts[k]
        for y in (-.455, .455):
            obox(m, (x, y, .48), (1, 0, 0), (0, 1, 0), (.075, .05, .94), 'Twine')
        obox(m, (x, 0, .945), (1, 0, 0), (0, 1, 0), (.075, .93, .05), 'Twine')
    # straw: long stalks pressed into the sides, top and butts, and tufts bursting from the seams. All inside 1.6 x 1 x 1 m

    def stalk(c, u, v, nrm, d, w, slot):
        """A flat pointed stalk along u, w wide along v, a few mm proud of the face it lies on."""
        c, u, v, nrm = Vector(c), Vector(u) * d, Vector(v) * w, Vector(nrm) * .007
        a = add_ring(m, [c - u - nrm, c - v - nrm, c + u - nrm, c + v - nrm])
        b = add_ring(m, [c - u * .8 + nrm, c - v * .7 + nrm, c + u * .8 + nrm, c + v * .7 + nrm])
        m.face(a, slot)
        m.face(b[::-1], slot)
        bridge(m, a, b, slot)
    for s in (-1, 1):
        for i in range(26):                                     # butts: cut stalks lying every way, spread on a grid
            t, d = rnd.uniform(0, math.pi), rnd.uniform(.05, .1)
            y, z = (i % 5 - 2) * .16 + rnd.uniform(-.05, .05), .14 + (i // 5) * .145 + rnd.uniform(-.04, .04)
            stalk((s * .793, y, z), (0, math.cos(t), math.sin(t)), (0, -math.sin(t), math.cos(t)), (1, 0, 0), d, .011, 'Hay')
        for i in range(14):                                     # flanks
            t, d = rnd.uniform(-.35, .35), rnd.uniform(.09, .16)
            x, z = rnd.uniform(-.58, .58), rnd.uniform(.12, .84)
            stalk((x, s * .489, z), (math.cos(t), 0, math.sin(t)), (-math.sin(t), 0, math.cos(t)), (0, 1, 0), d, .009, ('HayLight', 'HayDark')[i % 2])
        for k in (1, 2, 3, 4, 5):                               # tufts from the seams, low down where hay sags out
            for z in (.16, .42, .7, .93):
                x, z, d = cuts[k] + rnd.uniform(-.02, .02), z + rnd.uniform(-.04, .02), rnd.uniform(-.1, .1)
                hullp(m, [(x - .045, s * .44, z), (x + .045, s * .44, z), (x, s * .44, z + .04), (x + d, s * .498, z - rnd.uniform(.06, .12))],
                      ('Hay', 'HayLight')[k % 2])
    return [m.finish(triangulate=True), collision_box(name, (1.6, 1, 1), (0, 0, .5))]


def build_scatter():
    m = Mesh('SM_RodeoEnv_HayScatter', ['Hay', 'HayLight'], seed=SEED + 3)
    rnd = m.rnd
    for i in range(80):
        a = i * 2.39996
        k = 1 + rnd.random() ** 2 * .75
        x, y, t, d = 1.0 * k * math.cos(a), .72 * k * math.sin(a), rnd.uniform(0, math.pi), rnd.uniform(.05, .13)
        u, v, w = d * math.cos(t), d * math.sin(t), .01
        flat(m, [(x - u, y - v), (x + w * math.sin(t), y - w * math.cos(t)), (x + u, y + v), (x - w * math.sin(t), y + w * math.cos(t))],
             .005 + .001 * (i % 3), ('Hay', 'HayLight')[i % 2])
    return [m.finish(recalc=False)]


# x, half width, belly, back: rump to neck. Body origin is at hip height, 0.75 m up, as SM_Rodeo_BullBody's is.
BULL = [(-1.27, .17, .34, .68), (-1.17, .37, .12, .86), (-.92, .51, -.04, .95), (-.55, .52, -.07, .91), (-.12, .47, -.06, .87),
        (.24, .55, -.14, .99), (.58, .64, -.2, 1.17), (.88, .57, -.18, 1.13), (1.12, .43, -.02, .93), (1.27, .3, .16, .74)]


def build_bull(star):
    m = Mesh('SM_RodeoEnv_BullBody' + ('Star' if star else ''), ['Mane', 'Hide', 'Belly', 'Mark'], seed=SEED + 4)
    rnd = m.rnd

    def section(x, w, lo, hi):
        h = hi - lo
        prof = [(0, 1), (.42, .95), (.86, .74), (1, .47), (.8, .17), (.4, .02)]     # one flank, top to bottom
        ring = [(w * u, lo + h * v) for u, v in prof] + [(0, lo)] + [(-w * u, lo + h * v) for u, v in prof[:0:-1]]
        j = lambda: rnd.uniform(-.013, .013)
        return add_ring(m, [(x + j(), y + j(), z + j()) for y, z in ring])
    rings = [section(*s) for s in BULL]
    n = len(rings[0])
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            low = i in (4, 5, 6, 7)
            m.face((a[i], a[j], b[j], b[i]), 'Belly' if low and k in (3, 4) else 'Mane' if k >= 4 + (i in (2, 3, 8, 9)) else 'Hide')
    cap(m, rings[0], 'Hide', up=False)
    cap(m, rings[-1], 'Mane')
    for s in (-1, 1):                                           # haunch and shoulder muscles over the leg joints
        hullp(m, [(-.7 + .42 * math.cos(t) * k, s * (.3 + .25 * (1 - k * .55) + .05 * math.sin(t)), .34 + .4 * math.sin(t) * k)
                  for k in (.45, 1) for t in [i * math.pi / 4 for i in range(8)]], 'Hide')
        hullp(m, [(.7 + .36 * math.cos(t) * k, s * (.35 + .31 * (1 - k * .55) + .07 * math.sin(t)), .42 + .5 * math.sin(t) * k)
                  for k in (.45, 1) for t in [i * math.pi / 4 + .2 for i in range(8)]], 'Mane')
        y = s * .487
        if star:
            for i in range(5):
                a = i * 2 * math.pi / 5
                slab(m, [(-.1 + math.sin(t) * d, y, .44 + math.cos(t) * d) for t, d in
                         ((a - .63, .13), (a, .29), (a + .63, .13), (a + math.pi, .08))], (0, 1, 0), .05, 'Mark')
        else:
            chamfer_box(m, (-.1, y, .43), (.38, .05, .38), .012, 'Mark')
    return [m.finish(triangulate=True)]


def build_bunting():
    m = Mesh('SM_RodeoEnv_Bunting', ['String', 'FlagA', 'FlagB', 'FlagC'], seed=SEED + 5)
    x = -.15                                                    # the ring side of the fence post
    sag = lambda y: 1.2 - .17 * (1 - ((y + 2) / 2) ** 2)
    ys = [-4 * i / 8 for i in range(9)]
    limb(m, [(x, y, sag(y)) for y in ys], [.016] * 9, 'String', 4)
    for i in range(7):
        y = -4 * (i + .5) / 7
        a, b, t = y - .19, y + .19, m.rnd.uniform(-.05, .05)
        slab(m, [(x, a, sag(a)), (x, b, sag(b)), (x - .03 + t, y + t, sag(y) - .37)], (1, 0, 0), .014,
             ('FlagA', 'FlagB', 'FlagC')[i % 3])
    return [m.finish()]


def build_fans(which):
    m = Mesh('SM_RodeoEnv_Fans' + 'AB'[which], ['White', 'Blue', 'Yellow', 'Green', 'Orange', 'Straw', 'Felt', 'Band'], seed=SEED + 6 + which)
    rnd = m.rnd
    cols = ['Blue', 'Yellow', 'Green', 'Orange']
    for i, y in enumerate((-3.35, -2.5, -.82, 0, .8, 2.55, 3.35)):
        x, y, c, turn = rnd.uniform(-.1, .1), y + rnd.uniform(-.08, .08), cols[(i * 3 + which) % 4], rnd.uniform(-40, 40)
        ell(m, (x, y, .25), (.25, .25, .25), c, seg=12, rings=6, rot=(rnd.uniform(-25, 25), 0, turn),
            pick=lambda d, c=c: c if int((math.atan2(d.y, d.x) + math.pi) / (math.pi / 3)) % 2 else 'White')
        if (i + which) % 3:                                      # two in three wear a cowboy hat
            felt, z = ('Straw', 'Felt')[(i + which) % 2], .44
            r = [[(x + a * math.cos(t), y + b * math.sin(t), z + dz + up * abs(math.sin(t)) ** 3) for t in [k * math.pi / 5 for k in range(10)]]
                 for a, b, dz, up in ((.17, .15, -.01, 0), (.36, .3, 0, .09), (.36, .3, .025, .09), (.16, .14, .03, 0), (.155, .135, .07, 0), (.12, .1, .21, 0))]
            rs = [add_ring(m, q) for q in r]
            cap(m, rs[0], felt, up=False)
            for k, (a, b) in enumerate(zip(rs, rs[1:])):
                bridge(m, a, b, 'Band' if k == 3 else felt)
            cap(m, rs[-1], felt)
    return [m.finish(triangulate=True)]


def build_valance():
    m = Mesh('SM_RodeoEnv_Valance', ['FlagA', 'FlagB', 'String'], seed=SEED + 8)
    chamfer_box(m, (.02, 0, -.05), (.05, 7.95, .1), .01, 'String')
    for i in range(10):
        y = (i - 4.5) * .79
        slab(m, [(.02, y + .39 * math.cos(t), -.09 - .5 * math.sin(t)) for t in [k * math.pi / 6 for k in range(7)]], (1, 0, 0), .025,
             ('FlagA', 'FlagB')[i % 2])
    return [m.finish(triangulate=True)]


def build_arch():
    m = Mesh('SM_RodeoEnv_RanchArch', ['Wood', 'WoodDark', 'Bone', 'Socket', 'Iron'], seed=SEED + 9)
    for s in (-1, 1):
        limb(m, [(0, s * 2.55, -.1), (.02, s * 2.6, 2.2), (0, s * 2.55, 4.7)], [.22, .19, .17], 'WoodDark', 7)
        limb(m, [(0, s * 2.5, 3.3), (0, s * 1.55, 4.2)], [.09, .09], 'Wood', 5)
        for z in (.5, 4.0):
            limb(m, [(0, s * 2.57, z - .07), (0, s * 2.57, z + .07)], [.225, .225], 'Iron', 7)
        for y in (.9, 1.35):
            limb(m, [(0, s * y, 3.98), (0, s * y, 4.25)], [.025, .025], 'Iron', 4)
    limb(m, [(0, -3.1, 4.3), (.03, 0, 4.4), (0, 3.1, 4.28)], [.16, .18, .15], 'WoodDark', 7)
    chamfer_box(m, (0, 0, 3.7), (.12, 3.0, .56), .04, 'Wood', jitter=.012)
    # the skull hangs over the board, looking down the ring
    hullp(m, [(.12 + .1 * k, s * w, z) for k in (0, 1) for s in (-1, 1) for w, z in ((.17, 3.9), (.36, 4.3), (.3, 4.55))]
          + [(.36, s * .13, 4.35) for s in (-1, 1)] + [(.3, s * .1, 3.85) for s in (-1, 1)], 'Bone')
    for s in (-1, 1):
        ell(m, (.31, s * .19, 4.27), (.05, .08, .1), 'Socket', 6, 3)
        limb(m, [(.18, s * .28, 4.45), (.2, s * .75, 4.5), (.22, s * 1.05, 4.75), (.24, s * 1.08, 5.05)], [.12, .1, .07, .02], 'Bone', 6)
    return [m.finish(triangulate=True)]


def build_wheel():
    m = Mesh('SM_RodeoEnv_Wheel', ['Wood', 'WoodDark', 'Iron'], seed=SEED + 10)
    n, c = 14, .6
    rs = [add_ring(m, [(x, r * math.cos(2 * math.pi * i / n), c + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
          for x, r in ((-.05, .5), (-.05, .57), (-.05, .6), (.05, .6), (.05, .57), (.05, .5))]
    for k in range(6):
        bridge(m, rs[k], rs[(k + 1) % 6], 'Iron' if k in (1, 2, 3) else 'WoodDark')
    for i in range(8):
        a = i * math.pi / 4 + .2
        limb(m, [(0, .08 * math.cos(a), c + .08 * math.sin(a)), (0, .52 * math.cos(a), c + .52 * math.sin(a))], [.04, .03], 'Wood', 5)
    limb(m, [(-.1, 0, c), (.1, 0, c)], [.13, .11], 'WoodDark', 8)
    limb(m, [(.09, 0, c), (.14, 0, c)], [.06, .05], 'Iron', 6)
    return [m.finish(triangulate=True)]


def build_cliff():
    m = Mesh('SM_RodeoEnv_Cliff', ['Rock', 'RockPale', 'Top'], seed=SEED + 11)
    rnd = m.rnd
    n, half, back = 15, 22.0, -13.0
    base = [rnd.uniform(-2.2, 2.2) + 2.4 * math.sin(i * 1.1) for i in range(n)]
    # bottom, top, set back, slot, how much of the length it covers
    beds = [(-2.0, 2.1, 0, 'Rock', 1), (2.1, 2.8, -.9, 'RockPale', .98), (2.8, 5.2, -1.6, 'Rock', .93), (5.2, 5.8, -3.6, 'RockPale', .8),
            (5.8, 8.6, -4.2, 'Rock', .72), (8.6, 9.5, -3.9, 'RockPale', .7)]
    for z0, z1, set_, slot, cover in beds:
        shift = [rnd.uniform(-.45, .45) for _ in range(n)]
        front = [(6 + set_ + base[i] + shift[i], (2 * i / (n - 1) - 1) * half * cover) for i in range(n)]
        plan = [(back, front[0][1] * .9)] + front[:1] + front[1:] + [(back, front[-1][1] * .9)]
        plan = plan if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(plan, plan[1:] + plan[:1])) > 0 else plan[::-1]
        lip = .3 if slot == 'Rock' else .12
        inset = lambda p, d: (p[0] - d if p[0] > back else p[0], p[1] * (1 - d / half))
        a = add_ring(m, [(x + (.7 if slot == 'Rock' and x > back else 0), y, z0) for x, y in plan])
        b = add_ring(m, [(x, y, z1 - lip) for x, y in plan])
        c = add_ring(m, [(*inset(p, lip * 1.3), z1) for p in plan])
        bridge(m, a, b, slot)
        bridge(m, b, c, slot)
        cap(m, a, slot, up=False, fill=True)
        cap(m, c, 'Top', fill=True)
    for i in range(9):                                          # fallen blocks along the foot
        y, s = rnd.uniform(-20, 20), rnd.uniform(.8, 1.9)
        x = 9.5 + rnd.uniform(-1, 2.2)
        hullp(m, [(x + s * rnd.uniform(.6, 1) * math.cos(t) * k, y + s * rnd.uniform(.6, 1) * math.sin(t) * k, z * s)
                  for k, z in ((1, -.6), (1, .35), (.55, .8)) for t in [j * math.pi / 3 for j in range(6)]], rnd.choice(('Rock', 'RockPale')))
    return [m.finish(triangulate=True)]


def _asset(key, build, **slots):
    return Asset('SM_RodeoEnv_' + key, build, {k: mi(v) for k, v in slots.items()})


BULL_SLOTS = dict(Mane='RodeoBull', Hide='RodeoEnvHide', Belly='RodeoBullLight', Mark='Gold')
FAN_SLOTS = dict(White='PropWhite', Blue='PropBlue', Yellow='PropYellow', Green='PropGreen', Orange='PropOrange',
                 Straw='RodeoEnvHayLight', Felt='PropWoodMid', Band='PropWoodDark')
ASSETS = [
    _asset('Floor', build_floor, Mark='RodeoEnvMark', **SANDS),
    _asset('Desert', build_desert, **SANDS),
    _asset('Bale', build_bale, Hay='RodeoEnvHay', HayLight='RodeoEnvHayLight', HayDark='RodeoEnvHayDark', Twine='RodeoEnvTwine'),
    _asset('HayScatter', build_scatter, Hay='RodeoEnvHay', HayLight='RodeoEnvHayLight'),
    _asset('BullBody', lambda: build_bull(False), **BULL_SLOTS),
    _asset('BullBodyStar', lambda: build_bull(True), **BULL_SLOTS),
    _asset('Bunting', build_bunting, String='Rope', FlagA='Cream', FlagB='RodeoEnvDenim', FlagC='Gold'),
    _asset('FansA', lambda: build_fans(0), **FAN_SLOTS),
    _asset('FansB', lambda: build_fans(1), **FAN_SLOTS),
    _asset('Valance', build_valance, FlagA='Cream', FlagB='RodeoEnvDenim', String='DockWoodDark'),
    _asset('RanchArch', build_arch, Wood='DockWood', WoodDark='DockWoodDark', Bone='Cream', Socket='PropBlack', Iron='Iron'),
    _asset('Wheel', build_wheel, Wood='DockWood', WoodDark='DockWoodDark', Iron='Iron'),
    _asset('Cliff', build_cliff, Rock='RodeoEnvRock', RockPale='RodeoEnvRockPale', Top='RodeoEnvSand'),
]
