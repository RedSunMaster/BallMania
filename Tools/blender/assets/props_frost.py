"""Frost pack: general-purpose snow and ice props (Polar Shuffle fjord, Frostbite Peak board, winter race variants,
the ice and snow ground types). Not themed to any one minigame. Front faces +X, 1 unit = 1 m.

Floors (pivot at the centre of the TOP, z = 0 is the walking surface):
  * SM_Frost_IceSheet_Tile     4 x 4 x 0.3 m ice floor tile, a 0.6 m "Band" strip across the middle (along Y) that a
                               level recolours for scoring. Straight edges, so tiles butt at 4 m. Collision: one box.
  * SM_Frost_IceSheet_Target   6 m curling-style target (blue, white, red rings, white button), 5 cm thick, top at
                               z 0 so it sits flush when placed on an ice sheet. No collision (lay it on a floor).
  * SM_Frost_IceShelf_Break    4 x 4 x 0.6 m breakaway ice floe with a snow crust, already cracked along jagged
                               lines into 5 chunks (6 cm gaps, dark "Crack" faces between them). Collision: one
                               hull per chunk (5; a hull is a chunk's convex hull, a little fuller than a concave chunk).
  * SM_Frost_IceShelf_Chunk_1..5  the same five chunks as separate meshes for a breakaway spawner. Pivot at the
                               centre of each chunk's TOP; the offsets that rebuild the shelf (metres, from the
                               shelf centre) are CHUNK_OFFSETS below: 1 (-0.82, -0.90), 2 (0.79, -0.65),
                               3 (1.00, 0.94), 4 (-0.68, 0.82), 5 (-1.58, 1.68). Collision: one hull.
Snow (pivot at the base, centre):
  * SM_Frost_SnowBank_A        straight bank, 4 m along Y (4.3 m with soft ends so neighbours overlap), 1.5 m deep,
                               1 m high. Place at 4 m spacing. Collision: 2 hulls.
  * SM_Frost_SnowBank_B        90 degree curved bank, centreline radius 3.25 m from +X round to +Y; pivot at the ARC
                               CENTRE. Ends meet SM_Frost_SnowBank_A. Collision: 3 hulls.
  * SM_Frost_Drift_A / _B      low drift mounds, 2.5 x 1.5 x 0.5 m and 1.8 x 1.2 x 0.35 m. No collision (scatter).
  * SM_Frost_SnowRock_A / _B   big-facet hull boulders under a snow blanket that follows their facets (tilted snow
                               line with drips). A: squat boulder with a small rock at its foot, about
                               1.75 x 1.7 x 1.15 m, collision 2 hulls. B: tall tapered leaning stone, about
                               1.25 x 1.1 x 1.6 m, collision 1 hull.
Props (pivot at the foot, centre):
  * SM_Frost_Igloo             snow-block dome (4.1 m across, 2.5 m high) with a block tunnel out along +X to x 2.95
                               and a dark doorway. Pivot at the centre of the dome's base. Collision: 2 hulls (solid).
  * SM_Frost_IceBlock_A        chipped 1.2 m ice block with a snow cap, crate-like obstacle. Collision: one box.
  * SM_Frost_IceSpire          cluster of ice crystals on a snow mound, about 2 x 2 x 3.5 m. Collision: 3 hulls.
  * SM_Frost_Icicles           2 m row of icicles on an ice lip, hangs DOWN from z 0; pivot at the top BACK edge
                               centre (x 0 is the wall, they reach to x 0.3, up to 0.8 m long). No collision.
  * SM_Frost_Snowman           three snowballs, carrot nose (+X), coal, scarf, stick arms, 1.8 m. Collision: 3 hulls.
  * SM_Frost_WindFlag          3 m metal pole with a rigid orange pennant streaming along +X. Pivot at the pole foot.
                               Collision: one thin box (pole only).
  * SM_Frost_Sled              wooden sled with red runners curling up at the front (+X) and a rope loop, 1.55 x 0.6
                               x 0.4 m. Collision: one box.
  * SM_Frost_SnowPine          snowy fir, about 5 m, four tiers each white on top. Collision: one trunk box.
"""
import math
from kit_lib import *
from props_palette import mi
from magma import hull, blob, ccw, obox
from dock import loft
from graveyard import limb

# TUNE
TILE = 4.0                # ice sheet tile size, m
TILE_T = 0.3              # ice sheet thickness
BAND_W = 0.6              # scoring band width across the tile
TARGET_R = (3.0, 2.0, 1.0, 0.35)   # target ring radii: blue, white, red, button
BANK_H, BANK_D = 1.0, 1.5  # snow bank height and depth
BANK_LEN = 4.0            # placement spacing of straight banks (mesh is BANK_LEN + 2 * BANK_OVERLAP)
BANK_OVERLAP = 0.15
BANK_ARC_R = 3.25         # centreline radius of the curved bank
SHELF = 4.0               # breakaway shelf size
SHELF_T = 0.6
SHELF_GAP = 0.06          # crack width between chunks
IGLOO_R, IGLOO_H = 1.9, 2.25   # dome inner shell radius (horizontal) and height
BLOCK_T = 0.17            # igloo block thickness

SNOW, ICE = mi("PropSnow"), mi("PropIce")

EXTRA_COLOURS = {}


# ---- helpers -------------------------------------------------------------------------------------------------------
def sweep(m, path, profiles, edge_slots, side_axis=None, cap_slot=None):
    """Loft a closed (s, u) cross-section along a 3D path. `profiles` is one profile per path point (same length),
    `edge_slots[i]` is the slot of the band from profile point i to i+1. s runs to the left of travel, u up."""
    path = [Vector(p) for p in path]
    loops = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = Vector(side_axis) if side_axis else Vector((0, 0, 1)).cross(t).normalized()
        up = t.cross(side).normalized()
        loops.append(add_ring(m, [p + side * s + up * u for s, u in profiles[i]]))
    n = len(loops[0])
    for a, b in zip(loops, loops[1:]):
        for k in range(n):
            j = (k + 1) % n
            m.face((a[k], a[j], b[j], b[k]), edge_slots[k])
    cap(m, loops[0], cap_slot or edge_slots[-1], fill=True)
    cap(m, loops[-1], cap_slot or edge_slots[-1], fill=True)
    return loops


def bank_profile(rnd, scale=1.0, hscale=1.0):
    """Soft snow-bank cross-section, flat-ish top leaning back a little; first and last bands are the icy foot."""
    d, h = BANK_D / 2 * scale, BANK_H * scale * hscale
    # the +s (back) side has a small wind-blown lip that overhangs a little
    base = [(-1.0, 0.0), (-0.96, 0.16), (-0.74, 0.6), (-0.42, 0.93), (0.15, 1.0), (0.62, 0.93), (0.86, 0.7),
            (0.9, 0.2), (1.0, 0.0)]
    out = []
    for i, (s, u) in enumerate(base):
        j = 0.0 if u == 0.0 else rnd.uniform(-0.05, 0.05)
        out.append((s * d + (rnd.uniform(-0.04, 0.04) if 0 < i < len(base) - 1 else 0.0), u * h * (1 + j)))
    return out


BANK_SLOTS = ["Shade", "Snow", "Snow", "Snow", "Snow", "Snow", "Snow", "Shade", "Snow"]


def bank_hulls(path, profiles, groups):
    """Convex collision pieces: the stations split into `groups` runs, each hull a hair inside the visual."""
    sets, n = [], len(path)
    step = (n - 1) / groups
    for g in range(groups):
        i0, i1 = int(round(g * step)), int(round((g + 1) * step))
        pts = []
        for i in range(i0, i1 + 1):
            p = Vector(path[i])
            t = (Vector(path[min(i + 1, n - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
            side = Vector((0, 0, 1)).cross(t).normalized()
            pts += [tuple(p + side * s * 0.92 + Vector((0, 0, max(0.0, u * 0.94)))) for s, u in profiles[i]]
        sets.append(pts)
    return sets


def mound(m, rnd, rx, ry, h, slot, n=10, levels=((1.0, 0.0), (0.9, 0.38), (0.68, 0.78), (0.38, 1.0)),
          lean=(0.0, 0.0), top_slot=None, foot_slot=None):
    """Soft drift: stacked ellipse rings with the same lumpy radius per angle, flat top, upper rings drifted by `lean`."""
    wob = [1 + rnd.uniform(-0.12, 0.12) for _ in range(n)]
    loops = []
    for li, (k, z) in enumerate(levels):
        cx, cy = lean[0] * z, lean[1] * z
        zz = z * h
        loops.append(add_ring(m, [(cx + rx * k * wob[i] * math.cos(2 * math.pi * (i + 0.3 * li) / n),
                                   cy + ry * k * wob[i] * math.sin(2 * math.pi * (i + 0.3 * li) / n),
                                   zz + (rnd.uniform(-0.03, 0.03) * h if 0 < li else 0.0)) for i in range(n)]))
    cap(m, loops[0], slot, up=False)
    for li, (a, b) in enumerate(zip(loops, loops[1:])):
        bridge(m, a, b, foot_slot if (foot_slot and li == 0) else slot)
    cap(m, loops[-1], top_slot or slot, fill=True)
    return loops


def ico(m, centre, radii, slot, subdiv=1, rnd=None, jitter=0.0, zmin=None):
    """Faceted ball (icosphere) as part of the mesh."""
    old = set(m.bm.verts)
    ret = bmesh.ops.create_icosphere(m.bm, subdivisions=subdiv, radius=1.0)
    vs = ret["verts"]
    for v in vs:
        k = 1 + (rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0)
        v.co = Vector((centre[0] + v.co.x * radii[0] * k, centre[1] + v.co.y * radii[1] * k,
                       centre[2] + v.co.z * radii[2] * k))
        if zmin is not None:
            v.co.z = max(v.co.z, zmin)
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = m.slots.index(slot)
    return vs


def lowball(m, centre, r, slot, n=10, lats=(-55, -18, 20, 56), rnd=None, jitter=0.0, zmin=None, squash=1.0):
    """Round faceted ball: latitude rings of n points plus poles (rounder silhouette than a low icosphere)."""
    loops = []
    for li, la in enumerate(lats):
        a = math.radians(la)
        ring = []
        for i in range(n):
            t = 2 * math.pi * (i + 0.5 * (li % 2)) / n
            k = 1 + (rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0)
            z = centre[2] + r * squash * math.sin(a) * k
            if zmin is not None:
                z = max(z, zmin)
            ring.append((centre[0] + r * math.cos(a) * math.cos(t) * k, centre[1] + r * math.cos(a) * math.sin(t) * k, z))
        loops.append(add_ring(m, ring))
    bz = centre[2] - r * squash
    bot = m.bm.verts.new((centre[0], centre[1], max(bz, zmin) if zmin is not None else bz))
    top = m.bm.verts.new((centre[0], centre[1], centre[2] + r * squash))
    for i in range(n):
        j = (i + 1) % n
        m.face((loops[0][j], loops[0][i], bot), slot)
        m.face((loops[-1][i], loops[-1][j], top), slot)
    for li in range(len(loops) - 1):
        a, b = loops[li], loops[li + 1]
        for i in range(n):
            j = (i + 1) % n
            if li % 2 == 0:                               # staggered rings: two triangles per step
                m.face((a[i], a[j], b[i]), slot)
                m.face((a[j], b[j], b[i]), slot)
            else:
                m.face((a[i], a[j], b[j]), slot)
                m.face((a[i], b[j], b[i]), slot)


def inset_poly(pts, d):
    """Offset a convex counter-clockwise polygon inward by d."""
    n = len(pts)
    P = [Vector(p) for p in pts]
    dirs = [(P[(i + 1) % n] - P[i]).normalized() for i in range(n)]
    nrm = [Vector((-v.y, v.x)) for v in dirs]          # inward (left) normal for CCW
    out = []
    for i in range(n):
        n1, n2 = nrm[i - 1], nrm[i]
        w = P[i] + d * (n1 + n2) / (1.0 + n1.dot(n2))
        out.append((w.x, w.y))
    return out


def crystal_pts(rnd, base, tilt, r, h, n=6):
    """Points of one ice crystal: an n-sided prism with a pointed tip, tilted (dx, dy per metre of height)."""
    pts = []
    rot = rnd.uniform(0, 360)
    for z, k in ((-0.25, 1.0), (h * rnd.uniform(0.62, 0.74), rnd.uniform(0.85, 1.0))):
        for x, y, _ in poly_ring(n, r * k, r * k, 0, rot=rot, rnd=rnd, jitter=r * 0.12):
            pts.append((base[0] + x + tilt[0] * z, base[1] + y + tilt[1] * z, z))
    tz = h
    pts.append((base[0] + tilt[0] * tz + rnd.uniform(-0.05, 0.05) * r, base[1] + tilt[1] * tz, tz))
    return pts


# ---- floors --------------------------------------------------------------------------------------------------------
def build_ice_tile():
    name = "SM_Frost_IceSheet_Tile"
    m = Mesh(name, ["Ice", "Band", "Edge"], seed=1)
    h, b = TILE / 2, BAND_W / 2
    ring = [(h, -h), (h, h), (b, h), (-b, h), (-h, h), (-h, -h), (-b, -h), (b, -h)]
    top = add_ring(m, [(x, y, 0.0) for x, y in ring])
    lip = add_ring(m, [(x, y, -0.06) for x, y in ring])
    bot = add_ring(m, [(x * 0.985, y * 0.985, -TILE_T) for x, y in ring])
    m.face([top[7], top[0], top[1], top[2]], "Ice")
    m.face([top[6], top[7], top[2], top[3]], "Band")
    m.face([top[5], top[6], top[3], top[4]], "Ice")
    for i in range(8):                                   # a thin ice edge, then packed snow below
        j = (i + 1) % 8
        mid = (ring[i][0] + ring[j][0]) / 2
        sl = "Band" if abs(mid) < b and ring[i][0] != ring[j][0] else "Ice"
        m.face((top[i], top[j], lip[j], lip[i]), sl)
        m.face((lip[i], lip[j], bot[j], bot[i]), "Edge")
    cap(m, bot, "Edge", up=False)
    col = collision_box(name, (TILE - 0.02, TILE - 0.02, TILE_T - 0.01), (0, 0, -TILE_T / 2))
    return [m.finish(), col]


def build_target():
    name = "SM_Frost_IceSheet_Target"
    m = Mesh(name, ["RingA", "RingB", "RingC", "Ice"], seed=2)
    n = 36
    slots = ["RingC", "RingB", "RingA", "RingB"]

    def ring(r, z):
        return add_ring(m, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)])

    rings = [ring(r, 0.0) for r in TARGET_R]
    for k in range(3):
        a, b = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            m.face((a[i], a[j], b[j], b[i]), slots[k])
    cap(m, rings[-1], "RingB")
    under = ring(TARGET_R[0] - 0.03, -0.05)
    bridge(m, rings[0], under, "Ice")
    cap(m, under, "Ice", up=False)
    return [m.finish()]


def shelf_chunks():
    """The five chunk outlines (CCW, metres, shelf centred on 0): jagged cracks meeting at two junctions,
    plus a corner flake. Mildly concave in places; each chunk's collision is its convex hull."""
    h = SHELF / 2
    A, B, C, D = (-h, -h), (h, -h), (h, h), (-h, h)
    j1, j2 = (-0.3, -0.4), (0.6, 0.5)                       # junctions
    e1, e2, e3, e4 = (-h, 0.3), (0.4, -h), (h, -0.2), (-0.2, h)
    e5, e6 = (-h, 1.25), (-0.95, h)
    k1, k2, k3, k4, k5 = (-1.1, -0.1), (0.1, -1.2), (0.25, -0.05), (1.3, 0.12), (0.3, 1.2)
    k6 = (-1.35, 1.45)
    chunks = [[A, e2, k2, j1, k1, e1],
              [e2, B, e3, k4, j2, k3, j1, k2],
              [e3, C, e4, k5, j2, k4],
              [e4, e6, k6, e5, e1, k1, j1, k3, j2, k5],
              [e6, D, e5, k6]]
    return [ccw(p) for p in chunks]


def _centroid(p):
    return (sum(x for x, _ in p) / len(p), sum(y for _, y in p) / len(p))


CHUNK_OFFSETS = [tuple(round(v, 3) for v in _centroid(p)) for p in shelf_chunks()]


def _chunk(m, poly, off, k):
    """One floe chunk: flat snow top at z 0, a snow crust band, ice tapering underneath. Cut faces get Crack."""
    h = SHELF / 2
    rnd = random.Random(300 + k)

    def outer(a, b):
        return (abs(a[0]) > h - 1e-3 and abs(b[0]) > h - 1e-3 and a[0] == b[0]) or \
               (abs(a[1]) > h - 1e-3 and abs(b[1]) > h - 1e-3 and a[1] == b[1])

    g = SHELF_GAP / 2
    levels = [(g + 0.07, 0.0, 0.0), (g, -0.07, 0.0), (g, -0.17, 0.02), (g + 0.17, -SHELF_T, 0.05)]
    loops = []
    for inset, z, jit in levels:
        pp = inset_poly(poly, inset)
        loops.append(add_ring(m, [(x - off[0] + rnd.uniform(-jit, jit), y - off[1] + rnd.uniform(-jit, jit),
                                   z + (rnd.uniform(-jit, jit) if z < -0.1 else 0.0)) for x, y in pp]))
    n = len(poly)
    cap(m, loops[0], "Snow", fill=True)
    for li in range(3):
        for i in range(n):
            j = (i + 1) % n
            if li < 2:
                sl = "Snow"
            else:
                sl = "Ice" if outer(poly[i], poly[j]) else "Crack"
            m.face((loops[li][i], loops[li][j], loops[li + 1][j], loops[li + 1][i]), sl)
    cap(m, loops[-1], "Ice", up=False, fill=True)
    return [tuple(v.co) for lp in (loops[1], loops[3]) for v in lp]


def build_shelf():
    name = "SM_Frost_IceShelf_Break"
    m = Mesh(name, ["Ice", "Snow", "Crack"], seed=3)
    sets = []
    for k, poly in enumerate(shelf_chunks()):
        pts = _chunk(m, poly, (0.0, 0.0), k)
        cx, cy = _centroid(poly)
        sets.append([(cx + (x - cx) * 0.96, cy + (y - cy) * 0.96, min(z, -0.01)) for x, y, z in pts])
    return [m.finish()] + collision_hulls(name, sets)


def chunk_builder(k):
    name = "SM_Frost_IceShelf_Chunk_%d" % (k + 1)

    def build():
        m = Mesh(name, ["Ice", "Snow", "Crack"], seed=3)
        pts = _chunk(m, shelf_chunks()[k], CHUNK_OFFSETS[k], k)     # same seed as in the whole shelf
        sets = [[(x * 0.96, y * 0.96, min(z, -0.01)) for x, y, z in pts]]
        return [m.finish()] + collision_hulls(name, sets)
    return build


# ---- snow ----------------------------------------------------------------------------------------------------------
def build_bank_straight():
    name = "SM_Frost_SnowBank_A"
    m = Mesh(name, ["Snow", "Shade"], seed=11)
    half = BANK_LEN / 2 + BANK_OVERLAP
    ys = [-half, -half + 0.12, -half + 0.45] + [-1.2, -0.4, 0.4, 1.2] + [half - 0.45, half - 0.12, half]
    path = [(m.rnd.uniform(-0.04, 0.04) if abs(y) < half - 0.5 else 0.0, y, 0.0) for y in ys]
    ends = {0: 0.45, 1: 0.78, 2: 0.95, len(ys) - 3: 0.95, len(ys) - 2: 0.78, len(ys) - 1: 0.45}
    profiles = [bank_profile(m.rnd, ends.get(i, 1.0), m.rnd.uniform(0.8, 1.12) if i not in (0, len(ys) - 1) else 0.8)
                for i in range(len(ys))]
    sweep(m, path, profiles, BANK_SLOTS)
    cols = collision_hulls(name, bank_hulls(path, profiles, 2))
    return [m.finish()] + cols


def build_bank_arc():
    name = "SM_Frost_SnowBank_B"
    m = Mesh(name, ["Snow", "Shade"], seed=12)
    # travel round the arc anticlockwise from +X to +Y; the straight bank's ends lie along Y, so the arc's ends
    # point along Y at +X and along X at +Y. Extra length matches the straight bank's overlap.
    over = math.degrees(BANK_OVERLAP / BANK_ARC_R)
    angs = [-over, -over + 2.0, -over + 8.0, 18, 34, 45, 56, 72, 90 + over - 8.0, 90 + over - 2.0, 90 + over]
    path = []
    for i, a in enumerate(angs):
        r = BANK_ARC_R + (m.rnd.uniform(-0.05, 0.05) if 2 < i < len(angs) - 3 else 0.0)
        path.append((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0.0))
    ends = {0: 0.45, 1: 0.78, 2: 0.95, len(angs) - 3: 0.95, len(angs) - 2: 0.78, len(angs) - 1: 0.45}
    profiles = [bank_profile(m.rnd, ends.get(i, 1.0), m.rnd.uniform(0.8, 1.12) if i not in (0, len(angs) - 1) else 0.8)
                for i in range(len(angs))]
    sweep(m, path, profiles, BANK_SLOTS)
    cols = collision_hulls(name, bank_hulls(path, profiles, 3))
    return [m.finish()] + cols


def drift_builder(name, rx, ry, h, seed, lean):
    def build():
        m = Mesh(name, ["Snow"], seed=seed)
        mound(m, m.rnd, rx, ry, h, "Snow", n=10, lean=lean)
        return [m.finish()]
    return build


SNOW_OUT, SNOW_THICK, SNOW_DRIP = 0.06, 0.08, 0.14   # TUNE snow cap on rocks: overhang, thickness on top, drip depth


def stagger_bridge(m, a, b, slot, b_ahead=True):
    """Band between two equal rings where ring b is turned half a step ahead of a: triangles, not quads."""
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        if b_ahead:
            m.face((a[i], a[j], b[i]), slot)
            m.face((a[j], b[j], b[i]), slot)
        else:
            m.face((a[i], a[j], b[j]), slot)
            m.face((a[i], b[j], b[i]), slot)


def snow_rock_builder(name, rx, ry, h, seed, n=20, snow=0.62, lean=(0.0, 0.0), tilt=(0.0, 0.0), side=None, taper=0.15):
    """Faceted boulder: the convex hull of a lumpy point cloud (a few big facets), leaning by `lean`. The snow cap is
    the hull of the rock's own top corners pushed out and up, cut along a tilted snow line (`snow` = height fraction,
    `tilt` = rise per metre in x and y) with a few drips, so it follows the rock's facets like a thick blanket.
    `taper` narrows the top. `side` = (x, y, r, h) adds a smaller leaning rock at its foot with its own snow cap."""
    def rock(m, rnd, cx, cy, rx_, ry_, h_, n_, snow_, lean_, tilt_):
        pts = blob(rnd, (0, 0, h_ * 0.45), (rx_, ry_, h_ * 0.75), n=n_, rough=0.12, zmin=0.0)
        pts = [(cx + x * (1 - taper * z / h_) + lean_[0] * z, cy + y * (1 - taper * z / h_) + lean_[1] * z,
                min(z, h_ * rnd.uniform(0.93, 1.0))) for x, y, z in pts]
        # a flat foot ring so it sits on the ground without a point
        pts += [(cx + rx_ * 0.8 * math.cos(a), cy + ry_ * 0.8 * math.sin(a), 0.0)
                for a in [2 * math.pi * (i + rnd.uniform(-0.2, 0.2)) / 6 for i in range(6)]]
        faces = hull(m, pts, "Stone")
        verts = {v for f in faces for v in f.verts}
        ctr = Vector((cx + lean_[0] * h_ * snow_, cy + lean_[1] * h_ * snow_, 0))

        def line(p):
            return h_ * snow_ + tilt_[0] * (p[0] - cx) + tilt_[1] * (p[1] - cy)

        cap_pts = []
        for v in verts:
            if v.co.z > line(v.co):
                d = Vector((v.co.x - ctr.x, v.co.y - ctr.y, 0))
                d = d.normalized() if d.length > 1e-4 else Vector((0, 0, 0))
                cap_pts.append(tuple(v.co + d * SNOW_OUT + Vector((0, 0, SNOW_THICK))))
        edges = {e for f in faces for e in f.edges}
        for e in edges:
            a, b = e.verts[0].co, e.verts[1].co
            fa, fb = a.z - line(a), b.z - line(b)
            if (fa > 0) != (fb > 0):
                p = a + (b - a) * (fa / (fa - fb))
                d = Vector((p.x - ctr.x, p.y - ctr.y, 0)).normalized()
                drip = rnd.choice((0.0, 0.0, SNOW_DRIP))
                cap_pts.append(tuple(p + d * (SNOW_OUT + 0.02) - Vector((0, 0, drip))))
        hull(m, cap_pts, "Snow")
        return pts

    def build():
        m = Mesh(name, ["Stone", "Snow"], seed=seed)
        rnd = m.rnd
        pts = rock(m, rnd, 0.0, 0.0, rx, ry, h, n, snow, lean, tilt)
        sets = [[(x * 0.95, y * 0.95, z * 0.97) for x, y, z in pts]]
        if side:
            sx, sy, sr, sh = side
            sp = rock(m, rnd, sx, sy, sr, sr * 0.85, sh, 14, 0.6, (-sx * 0.12, -sy * 0.12), (0.1, 0.0))
            sets.append([(sx + (x - sx) * 0.92, sy + (y - sy) * 0.92, z * 0.95) for x, y, z in sp])
        cols = collision_hulls(name, sets)
        return [m.finish()] + cols
    return build


# ---- igloo ---------------------------------------------------------------------------------------------------------
def build_igloo():
    name = "SM_Frost_Igloo"
    m = Mesh(name, ["Snow", "Seam", "Dark"], seed=21)
    R, H = IGLOO_R, IGLOO_H
    so = 1 + BLOCK_T / R

    def P(a, e, s):
        a, e = math.radians(a), math.radians(e)
        return (R * s * math.cos(e) * math.cos(a), R * s * math.cos(e) * math.sin(a), H * s * math.sin(e))

    def block(corners_in, corners_out, slot="Snow"):
        vi = add_ring(m, corners_in)
        vo = add_ring(m, corners_out)
        m.face(vi[::-1], slot)
        m.face(vo, slot)
        for i in range(4):
            j = (i + 1) % 4
            m.face((vi[i], vi[j], vo[j], vo[i]), slot)

    # seam shell just under the blocks' outer face, seen in the gaps
    rows = [0, 17, 33, 48, 62, 75]
    loft_levels = []
    n = 14
    shell = []
    for e in [0, 17, 33, 48, 62, 75, 84]:
        shell.append(add_ring(m, [P(360.0 * i / n, e, 1.0 + 0.55 * BLOCK_T / R) for i in range(n)]))
    cap(m, shell[0], "Seam", up=False)
    for a, b in zip(shell, shell[1:]):
        bridge(m, a, b, "Seam")
    cap(m, shell[-1], "Seam")
    counts = [13, 12, 10, 8, 6]
    gap_a, gap_e = 1.6, 1.4
    tunnel_half = 26.0                                    # no dome blocks in front of the tunnel mouth, lowest rows
    for r in range(len(counts)):
        e0, e1 = rows[r] + (gap_e if r else 0.0), rows[r + 1] - gap_e
        c = counts[r]
        off = (r % 2) * 0.5 * 360.0 / c + m.rnd.uniform(-4, 4)
        for i in range(c):
            a0 = off + 360.0 * i / c + gap_a / max(0.3, math.cos(math.radians(e1)))
            a1 = off + 360.0 * (i + 1) / c - gap_a / max(0.3, math.cos(math.radians(e1)))
            t = so + m.rnd.uniform(-0.02, 0.02)
            # the top edge of a block bulges a touch, so the rows read as stacked blocks
            ins = [P(a0, e0, 1.0), P(a1, e0, 1.0), P(a1, e1, 1.0), P(a0, e1, 1.0)]
            outs = [P(a0, e0, t), P(a1, e0, t), P(a1, e1, t + 0.015), P(a0, e1, t + 0.015)]
            block(ins, outs)
    # crown cap
    top = [P(360.0 * i / 7 + 10, 75 + gap_e, so) for i in range(7)] + [P(0, 90, so + 0.02)]
    hull(m, top + [P(360.0 * i / 7 + 10, 75 + gap_e, 1.0) for i in range(7)], "Snow")

    # tunnel: two arches of blocks along +X, a seam half-ring under them, and a dark doorway
    rin, rout = 0.62, 0.86
    x0, x1, x2 = 1.55, 2.25, 2.95
    seg = 5
    for xa, xb, rot in ((x0, x1 - 0.03, 0.0), (x1 + 0.03, x2, 0.5)):
        angs = [0.0] + [180.0 * (k + rot) / seg for k in range(1, seg + (0 if rot == 0 else 1))] + [180.0]
        angs = sorted(set(x for x in angs if x <= 180.0))
        for k in range(len(angs) - 1):
            g0 = math.radians(angs[k] + (1.5 if angs[k] > 0 else 0))
            g1 = math.radians(angs[k + 1] - (1.5 if angs[k + 1] < 180 else 0))
            ro = rout + m.rnd.uniform(-0.02, 0.02)

            def q(x, g, rr):
                return (x, rr * math.cos(g), rr * math.sin(g))
            block([q(xa, g0, rin), q(xa, g1, rin), q(xb, g1, rin), q(xb, g0, rin)],
                  [q(xa, g0, ro), q(xa, g1, ro), q(xb, g1, ro), q(xb, g0, ro)])
    hs = 10
    sa = add_ring(m, [(x0, 0.74 * math.cos(math.pi * k / hs), 0.74 * math.sin(math.pi * k / hs)) for k in range(hs + 1)]
                  + [(x0, 0.68 * math.cos(math.pi * k / hs), 0.68 * math.sin(math.pi * k / hs)) for k in range(hs, -1, -1)])
    sb = add_ring(m, [(x2 - 0.02, v.co.y, v.co.z) for v in sa])
    bridge(m, sa, sb, "Seam")
    for ring_, back in ((sa, True), (sb, False)):          # U-shaped ends as quads (an n-gon fill spans the opening)
        nn = len(ring_)
        for k in range(hs):
            q4 = (ring_[k], ring_[k + 1], ring_[nn - 2 - k], ring_[nn - 1 - k])
            m.face(q4 if back else q4[::-1], "Seam")
    door = [(2.05, rin * 0.98 * math.cos(math.pi * k / 8), rin * 0.98 * math.sin(math.pi * k / 8)) for k in range(9)]
    m.one_sided(door[::-1], "Dark", (1, 0, 0))
    floor = [(2.05, -rin, 0.005), (x2, -rin, 0.005), (x2, rin, 0.005), (2.05, rin, 0.005)]
    m.one_sided(floor, "Dark", (0, 0, 1))

    dome = [P(360.0 * i / 10, e, so * 0.97) for e in (0, 25, 50, 75) for i in range(10)] + [P(0, 90, so * 0.97)]
    tun = [(x, y * s, z) for x in (x0, x2 - 0.03) for y, z, s in ((-1, 0, 0.84), (1, 0, 0.84), (-0.6, 0.6, 0.84),
                                                                     (0.6, 0.6, 0.84), (0, 0.84, 1))]
    cols = collision_hulls(name, [dome, tun])
    return [m.finish(triangulate=False)] + cols


# ---- ice props -----------------------------------------------------------------------------------------------------
def build_ice_block():
    name = "SM_Frost_IceBlock_A"
    m = Mesh(name, ["Ice", "Snow"], seed=31)
    s, hgt = 1.2, 1.05
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (0, 1):
                k = 0.96 if sz else 1.0                         # a touch narrower at the top
                cx, cy, cz = sx * s / 2 * k, sy * s / 2 * k, sz * hgt + (m.rnd.uniform(-0.05, 0.03) if sz else 0)
                cut = m.rnd.uniform(0.1, 0.28)
                dz = -1 if sz else 1
                pts += [(cx - sx * cut * m.rnd.uniform(0.7, 1.3), cy, cz), (cx, cy - sy * cut * m.rnd.uniform(0.7, 1.3), cz),
                        (cx, cy, cz + dz * cut * 0.7)]
    pts = [(x, y, max(0.0, z)) for x, y, z in pts]
    hull(m, pts, "Ice")
    # snow cap: a lumpy pillow that laps over the top edge
    cap_pts = []
    n = 12
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        sq = min(1.0 / max(abs(math.cos(a)), abs(math.sin(a))), 1.3)   # square-ish, corners pulled in
        for r, z in ((0.69, hgt - 0.1 + m.rnd.uniform(-0.09, 0.02)), (0.65, hgt + 0.08), (0.36, hgt + 0.17)):
            rr = r * sq * m.rnd.uniform(0.93, 1.04)
            cap_pts.append((rr * math.cos(a), rr * math.sin(a), z + m.rnd.uniform(-0.02, 0.02)))
    hull(m, cap_pts, "Snow")
    col = collision_box(name, (s - 0.08, s - 0.08, hgt + 0.08), (0, 0, (hgt + 0.08) / 2))
    return [m.finish()] + [col]


def build_spire():
    name = "SM_Frost_IceSpire"
    m = Mesh(name, ["Ice", "Snow"], seed=41)
    spec = [((0.0, 0.0), (0.04, -0.03), 0.42, 3.5),
            ((0.55, 0.35), (0.28, 0.18), 0.28, 2.1),
            ((-0.5, 0.45), (-0.25, 0.22), 0.3, 2.5),
            ((-0.3, -0.55), (-0.15, -0.3), 0.26, 1.8),
            ((0.45, -0.5), (0.3, -0.25), 0.22, 1.4),
            ((0.85, -0.05), (0.45, 0.0), 0.16, 0.9)]
    sets = []
    for base, tilt, r, h in spec:
        pts = crystal_pts(m.rnd, base, tilt, r, h)
        hull(m, pts, "Ice")
        if h > 2.0:
            sets.append([(x, y, max(z, 0.0)) for x, y, z in pts])
    mound(m, m.rnd, 1.1, 1.0, 0.55, "Snow", n=11, levels=((1.0, 0.0), (0.86, 0.42), (0.58, 0.85), (0.3, 1.0)))
    sets.append(blob(m.rnd, (0, 0, 0.0), (1.0, 0.9, 0.5), n=12, rough=0.0, zmin=0.0))
    return [m.finish()] + collision_hulls(name, sets[:2] + sets[-1:])


def build_icicles():
    name = "SM_Frost_Icicles"
    m = Mesh(name, ["Ice"], seed=51)
    # the lip they hang from, with a lumpy front edge
    n = 9
    back = [(0.0, -1.0 + 2.0 * i / (n - 1), 0.0) for i in range(n)]
    front_t = [(0.22 + m.rnd.uniform(-0.03, 0.03), -1.0 + 2.0 * i / (n - 1), 0.0) for i in range(n)]
    front_b = [(x - 0.02, y, -0.1 + m.rnd.uniform(-0.03, 0.01)) for x, y, _ in front_t]
    ft = add_ring(m, front_t)
    fb = add_ring(m, front_b)
    bt = add_ring(m, back)
    bb = add_ring(m, [(0.0, y, -0.09) for _, y, _ in back])
    for i in range(n - 1):
        m.face((bt[i], bt[i + 1], ft[i + 1], ft[i]), "Ice")          # top
        m.face((ft[i], ft[i + 1], fb[i + 1], fb[i]), "Ice")          # front
        m.face((fb[i], fb[i + 1], bb[i + 1], bb[i]), "Ice")          # under
        m.face((bb[i], bb[i + 1], bt[i + 1], bt[i]), "Ice")          # back
    m.face((bt[0], ft[0], fb[0], bb[0]), "Ice")
    m.face((bt[-1], bb[-1], fb[-1], ft[-1]), "Ice")
    lens = [0.35, 0.62, 0.28, 0.8, 0.5, 0.22, 0.7, 0.42, 0.58, 0.3, 0.75]
    k = len(lens)
    for i, L in enumerate(lens):
        y = -0.92 + 1.84 * i / (k - 1) + m.rnd.uniform(-0.04, 0.04)
        x = 0.11 + m.rnd.uniform(-0.02, 0.03)
        r = 0.045 + 0.05 * L
        pts = [(x + px, y + py, -0.06) for px, py, _ in poly_ring(5, r, r, 0, rot=m.rnd.uniform(0, 72))]
        pts += [(x + px * 0.55 + 0.01, y + py * 0.55, -0.06 - L * 0.35)
                for px, py, _ in poly_ring(4, r, r, 0, rot=m.rnd.uniform(0, 90))]
        pts.append((x + m.rnd.uniform(-0.02, 0.03), y + m.rnd.uniform(-0.02, 0.02), -0.06 - L))
        hull(m, pts, "Ice")
    return [m.finish()]


# ---- snowman, flag, sled, pine -------------------------------------------------------------------------------------
def build_snowman():
    name = "SM_Frost_Snowman"
    m = Mesh(name, ["Snow", "Nose", "Scarf", "Stick", "Coal"], seed=61)
    balls = [((0, 0, 0.4), 0.47), ((0.01, 0, 1.03), 0.34), ((0.03, 0, 1.5), 0.25)]
    for i, (c, r) in enumerate(balls):
        lowball(m, c, r, "Snow", n=10 if i < 2 else 9, rnd=m.rnd, jitter=0.035, zmin=0.0 if i == 0 else None,
                squash=0.94)
    hx, hz, hr = 0.03, 1.5, 0.25
    # carrot nose along +X, a little droop
    ring = [(hx + hr * 0.92, 0.0 + y, hz + 0.01 + z) for _, y, z in
            [(0, 0.055 * math.cos(2 * math.pi * k / 5), 0.055 * math.sin(2 * math.pi * k / 5)) for k in range(5)]]
    hull(m, ring + [(hx + hr + 0.3, 0.02, hz - 0.04)], "Nose")
    for sy in (-1, 1):                                                   # coal eyes
        chamfer_box(m, (hx + hr * 0.86, sy * 0.09, hz + 0.09), (0.06, 0.06, 0.06), 0.015, "Coal")
    for k, z in enumerate((0.92, 1.05, 1.18)):                           # buttons on the middle ball
        rr = 0.34
        dz = z - 1.03
        x = 0.01 + math.sqrt(max(rr * rr - dz * dz, 0.0)) * 0.98
        chamfer_box(m, (x, 0.0, z), (0.07, 0.07, 0.07), 0.018, "Coal")
    # scarf: a chunky collar and a tail hanging down the front-left
    loft(m, 9, [(0.27, 1.27, "Scarf"), (0.29, 1.33, "Scarf"), (0.24, 1.39, "Scarf")], centre=(0.02, 0.0), turn=8)
    obox(m, (0.2, -0.16, 1.14), (0.25, -0.1, -1.0), (0.0, 1.0, 0.0), (0.3, 0.13, 0.05), "Scarf")
    # stick arms with a twig each
    for sy in (-1, 1):
        a = (0.0, sy * 0.28, 1.12)
        b = (0.05, sy * 0.62, 1.32)
        c = (0.08, sy * 0.85, 1.52)
        limb(m, [a, b, c], [0.03, 0.025, 0.015], "Stick", n=5)
        limb(m, [b, (0.12, sy * 0.74, 1.3), (0.2, sy * 0.86, 1.33)], [0.02, 0.015, 0.01], "Stick", n=4)
    cols = collision_hulls(name, [blob(m.rnd, c, (r * 0.95, r * 0.95, r * 0.9), n=12, rough=0.0,
                                       zmin=0.0 if i == 0 else None) for i, (c, r) in enumerate(balls)])
    return [m.finish()] + cols


def build_flag():
    name = "SM_Frost_WindFlag"
    m = Mesh(name, ["Pole", "Flag"], seed=71)
    loft(m, 6, [(0.07, 0.0, "Pole"), (0.05, 0.12, "Pole"), (0.04, 0.2, "Pole"), (0.035, 2.96, "Pole")], turn=0)
    ico(m, (0, 0, 3.0), (0.07, 0.07, 0.07), "Pole", subdiv=1)
    # pennant: stations along +X, half-height shrinking, a wave in Y and a slight droop
    st = [(0.03, 0.0, 0.3), (0.38, 0.07, 0.24), (0.75, -0.04, 0.15), (1.15, 0.05, 0.03)]
    loops = []
    for x, y, hh in st:
        zc = 2.62 - 0.12 * x
        loops.append(add_ring(m, [(x, y - 0.018, zc - hh), (x, y + 0.018, zc - hh), (x, y + 0.018, zc + hh),
                                  (x, y - 0.018, zc + hh)]))
    cap(m, loops[0], "Flag")
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Flag")
    cap(m, loops[-1], "Flag")
    col = collision_box(name, (0.12, 0.12, 3.0), (0, 0, 1.5))
    return [m.finish()] + [col]


def build_sled():
    name = "SM_Frost_Sled"
    m = Mesh(name, ["Wood", "Runner", "Rope"], seed=81)
    rw = 0.026
    prof = [(-rw, -rw), (rw, -rw), (rw, rw), (-rw, rw)]
    run = [(-0.66, 0.03), (-0.3, 0.026), (0.2, 0.026), (0.48, 0.045), (0.62, 0.11), (0.7, 0.22), (0.68, 0.33),
           (0.58, 0.38), (0.5, 0.34)]
    for sy in (-1, 1):
        y = sy * 0.26
        path = [(x, y, z) for x, z in run]
        sweep(m, path, [prof] * len(path), ["Runner"] * 4, side_axis=(0, 1, 0))
        for x in (-0.5, -0.05, 0.38):                                    # struts
            obox(m, (x, y, 0.13), (0, 0, 1), (1, 0, 0), (0.17, 0.05, 0.04), "Runner")
    for x in (-0.5, -0.05, 0.38):                                        # cross bars
        obox(m, (x, 0, 0.225), (0, 1, 0), (1, 0, 0), (0.62, 0.05, 0.04), "Wood")
    for k in range(4):                                                   # deck slats
        y = -0.21 + 0.14 * k
        chamfer_box(m, (-0.07 + m.rnd.uniform(-0.02, 0.02), y, 0.27), (1.12, 0.12, 0.045), 0.012, "Wood")
    obox(m, (0.53, 0, 0.36), (0, 1, 0), (1, 0, 0), (0.6, 0.06, 0.05), "Wood")   # front bar
    limb(m, [(0.53, -0.22, 0.36), (0.72, -0.2, 0.3), (0.86, -0.08, 0.25), (0.88, 0.06, 0.25), (0.74, 0.19, 0.3),
             (0.53, 0.22, 0.36)], [0.016] * 6, "Rope", n=5)
    col = collision_box(name, (1.3, 0.56, 0.32), (0.0, 0, 0.16))
    return [m.finish()] + [col]


def build_pine():
    name = "SM_Frost_SnowPine"
    m = Mesh(name, ["Trunk", "Leaves", "Snow"], seed=91)
    loft(m, 6, [(0.2, -0.1, "Trunk"), (0.16, 1.2, "Trunk")], turn=m.rnd.uniform(0, 60))
    tiers = [(1.55, 0.75, 1.75), (1.2, 1.75, 1.6), (0.85, 2.7, 1.45), (0.5, 3.6, 1.35)]
    for i, (r, z0, h) in enumerate(tiers):
        n = 8 if i < 2 else 7
        wob = [1 + m.rnd.uniform(-0.1, 0.1) for _ in range(n)]
        rot = m.rnd.uniform(0, 360)

        def ring(k, z, jz=0.0):
            return add_ring(m, [(r * k * wob[j] * math.cos(math.radians(rot + 360.0 * j / n)),
                                 r * k * wob[j] * math.sin(math.radians(rot + 360.0 * j / n)),
                                 z + (m.rnd.uniform(-jz, jz) if jz else 0.0)) for j in range(n)])
        under = ring(0.55, z0 + 0.12)
        rim = ring(1.0, z0, 0.06)
        # snow line with a zig-zag edge (drips), then snow up to the tip
        line = add_ring(m, [(r * 0.7 * wob[j] * math.cos(math.radians(rot + 360.0 * j / n)),
                             r * 0.7 * wob[j] * math.sin(math.radians(rot + 360.0 * j / n)),
                             z0 + h * 0.3 + (-0.16 if j % 2 else 0.05)) for j in range(n)])
        mid = ring(0.4, z0 + h * 0.62, 0.04)
        tip = m.bm.verts.new((m.rnd.uniform(-0.04, 0.04), m.rnd.uniform(-0.04, 0.04), z0 + h))
        cap(m, under, "Leaves", up=False)
        bridge(m, under, rim, "Leaves")
        bridge(m, rim, line, "Leaves")
        bridge(m, line, mid, "Snow")
        for j in range(n):
            m.face((mid[j], mid[(j + 1) % n], tip), "Snow")
    col = collision_box(name, (0.32, 0.32, 2.0), (0, 0, 1.0))
    return [m.finish()] + [col]


ASSETS = [
    Asset("SM_Frost_IceSheet_Tile", build_ice_tile, {"Ice": ICE, "Band": mi("PropRed"), "Edge": SNOW}),
    Asset("SM_Frost_IceSheet_Target", build_target,
          {"RingA": mi("PropRed"), "RingB": mi("PropWhite"), "RingC": mi("PropBlue"), "Ice": ICE}),
    Asset("SM_Frost_IceShelf_Break", build_shelf, {"Ice": ICE, "Snow": SNOW, "Crack": mi("PropWater")}),
] + [
    Asset("SM_Frost_IceShelf_Chunk_%d" % (k + 1), chunk_builder(k), {"Ice": ICE, "Snow": SNOW, "Crack": mi("PropWater")})
    for k in range(5)
] + [
    Asset("SM_Frost_SnowBank_A", build_bank_straight, {"Snow": SNOW, "Shade": ICE}),
    Asset("SM_Frost_SnowBank_B", build_bank_arc, {"Snow": SNOW, "Shade": ICE}),
    Asset("SM_Frost_Drift_A", drift_builder("SM_Frost_Drift_A", 1.25, 0.75, 0.5, 13, (-0.35, 0.1)), {"Snow": SNOW}),
    Asset("SM_Frost_Drift_B", drift_builder("SM_Frost_Drift_B", 0.9, 0.6, 0.35, 14, (0.25, -0.15)), {"Snow": SNOW}),
    Asset("SM_Frost_Igloo", build_igloo, {"Snow": SNOW, "Seam": ICE, "Dark": mi("PropStoneDark")}),
    Asset("SM_Frost_IceBlock_A", build_ice_block, {"Ice": ICE, "Snow": SNOW}),
    Asset("SM_Frost_IceSpire", build_spire, {"Ice": ICE, "Snow": SNOW}),
    Asset("SM_Frost_Icicles", build_icicles, {"Ice": ICE}),
    Asset("SM_Frost_Snowman", build_snowman, {"Snow": SNOW, "Nose": mi("PropOrange"), "Scarf": mi("PropRed"),
                                              "Stick": mi("PropWoodDark"), "Coal": mi("PropBlack")}),
    Asset("SM_Frost_WindFlag", build_flag, {"Pole": mi("PropMetal"), "Flag": mi("PropOrange")}),
    Asset("SM_Frost_SnowRock_A", snow_rock_builder("SM_Frost_SnowRock_A", 0.95, 0.75, 1.1, 15, lean=(0.08, 0.0),
                                                                  tilt=(0.12, -0.08), side=(0.55, -0.75, 0.42, 0.6)),
          {"Stone": mi("PropStoneMid"), "Snow": SNOW}),
    Asset("SM_Frost_SnowRock_B", snow_rock_builder("SM_Frost_SnowRock_B", 0.7, 0.62, 1.55, 16, n=20, snow=0.74,
                                                                  lean=(-0.1, 0.06), tilt=(-0.2, 0.1), taper=0.35),
          {"Stone": mi("PropStoneMid"), "Snow": SNOW}),
    Asset("SM_Frost_Sled", build_sled, {"Wood": mi("PropWoodLight"), "Runner": mi("PropRed"), "Rope": mi("PropRope")}),
    Asset("SM_Frost_SnowPine", build_pine, {"Trunk": mi("PropBark"), "Leaves": mi("PropPine"), "Snow": SNOW}),
]

NO_COLLISION = ["SM_Frost_IceSheet_Target", "SM_Frost_Drift_A", "SM_Frost_Drift_B", "SM_Frost_Icicles"]
