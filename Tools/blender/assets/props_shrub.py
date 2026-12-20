"""Shrub pack: bushes, hedges and plants for any arena (garden borders, villages, castle gardens, lake edges,
jungle understory, maze hedges). General purpose, not themed. Front faces +X. Sizes are width (X) x depth (Y) x height.

Bushes (origin at the centre of the foot, z 0; convex hull collision, one per blob, a hair inside the leaves):
  * SM_Shrub_Bush_A        round bush, 5 blobs                         ~1.4 x 1.4 x 1.0
  * SM_Shrub_Bush_B        wide low bush, 4 blobs                      ~2.0 x 1.3 x 0.8
  * SM_Shrub_Bush_C        small dark bush, 2 blobs                    ~0.9 x 0.9 x 0.7
  * SM_Shrub_Flowering_A   round bush dotted with pink flower clumps   ~1.4 x 1.4 x 1.0
  * SM_Shrub_Berry_A       dark bush with clusters of blue berries     ~1.2 x 1.2 x 0.9
  * SM_Shrub_Topiary_A     clipped two-ball topiary on a short trunk   ~1.0 x 1.0 x 1.9

Hedges, a 2 m tile set: every piece is placed by the CENTRE OF ITS 2 m TILE (z 0), the hedge runs along the tile's
centre lines and every open end is the same flat 0.8 x 1.2 m face on a tile edge, so pieces snap on a 2 m grid.
Up to two soft leafy billows per arm rise ~0.13 m above the clipped top (to ~1.33 m) and stop 0.1 m short of every
tile edge. Box collision (one box per arm, a hair inside, 1.16 m high; the billows are not in it):
  * SM_Shrub_Hedge_Straight   along X, ends at x = -1 and +1             2.0 x 0.8 x 1.2
  * SM_Shrub_Hedge_Corner     L turning at the tile centre: ends at x = -1 and y = +1      1.4 x 1.4 x 1.2
  * SM_Shrub_Hedge_T          T: ends at x = -1, x = +1 and y = +1      2.0 x 1.4 x 1.2
  * SM_Shrub_Hedge_Cross      +: ends on all four tile edges           2.0 x 2.0 x 1.2
  * SM_Shrub_Hedge_End        dead end: open end at x = -1, rounded cap at the tile centre (hull collision)
                                                                      1.4 x 0.8 x 1.2

Plants (no collision: you roll through them):
  * SM_Shrub_Fern_A        low fern fan, 7 fronds; origin at the foot                      ~1.0 x 1.0 x 0.55
  * SM_Shrub_Fern_B        big jungle fern, 8 long arching fronds + 4 young ones; foot     ~1.8 x 1.8 x 1.0
  * SM_Shrub_Reeds_A       reed clump with bulrush heads for pond edges; origin at the foot ~0.6 x 0.6 x 1.4
  * SM_Shrub_LilyPad_A     three floating pads, one with a pink flower; origin at the centre ON the water
                           surface (pads reach 2 cm below it)                               ~1.3 x 1.1 x 0.2
  * SM_Shrub_Ivy_A         flat ivy patch for wall faces; origin at the BACK face (x 0), bottom centre, the
                           leaves stand off the wall toward +X, the patch spreads along Y, 6 vines   0.1 x 1.7 x 2.0
  * SM_Shrub_LeafGiant_A   elephant-ear plant, 3 big leaves on stems; origin at the foot    ~2.0 x 2.0 x 1.6
"""
import math
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit_lib import *
from magma import hull, blob, ccw
from graveyard import limb
import props_palette as P

mi = P.mi

# TUNE ----------------------------------------------------------------------------------------------------------------
HEDGE_H = 1.2          # hedge height, m
HEDGE_HW = 0.4         # half the hedge thickness, m
TILE = 2.0             # hedge grid
HEDGE_STEP = 0.62      # spacing of the side facets along a hedge, m (few big facets)
HEDGE_BULGE = 0.035    # how far the side bellies out at mid height, m
HEDGE_WOBBLE = 0.055   # random in/out of the side facets, m
HEDGE_TOP_IN = 0.12    # chamfer of the clipped top edge, m
HEDGE_LUMPS = (2, 0)   # (top, side) leafy lumps per hedge arm; they keep 0.35 m clear of every tile edge
HEDGE_LUMP_UP = 0.13   # how far a top lump rises above the clipped top, m
STIPE = 0.14           # bare stem at the foot of a fern frond, fraction of its length
TOP_FACE_Z = 0.62      # leaf faces whose normal points up more than this get the light top colour
COL_SHRINK = 0.88      # collision hulls are this much of each blob
TUFT_R = (0.5, 0.62)   # crown lump radius, fraction of its blob's smallest radius
TUFT_SINK = 0.55       # how deep a crown lump sinks into its blob, fraction of its radius (deep = part of the bush)


# ---- shared helpers ------------------------------------------------------------------------------------------------
def leaf_blob(m, centre, radii, slot, top_slot, n=26, rough=0.07, top=TOP_FACE_Z, flat=True):
    """A faceted canopy blob (convex hull of a lumpy ellipsoid); upward faces get top_slot. Returns its hull points."""
    zmin = 0.0 if flat and centre[2] - radii[2] < 0.05 else None
    pts = blob(m.rnd, centre, radii, n=n, rough=rough, zmin=zmin)
    faces = hull(m, pts, slot)
    m.bm.normal_update()
    for f in faces:
        if f.is_valid and top_slot and f.normal.z > top:
            f.material_index = m.slots.index(top_slot)
    return pts


def shrink(pts, centre, k=COL_SHRINK):
    c = Vector(centre)
    return [tuple(c + (Vector(p) - c) * k) for p in pts]


def surface(m, centre, yaw, elev):
    """Where a ray from far outside toward `centre` first hits the mesh so far: (point, normal) or None."""
    m.bm.normal_update()
    tree = BVHTree.FromBMesh(m.bm)
    d = Vector((math.cos(elev) * math.cos(yaw), math.cos(elev) * math.sin(yaw), math.sin(elev)))
    hit = tree.ray_cast(Vector(centre) + d * 5.0, -d)
    return (hit[0], hit[1]) if hit[0] is not None else None


def tufts(m, blobs, per_blob=2, slot="LeafTop"):
    """Small light blobs sitting on the crown of each big blob (the light catching the top leaves)."""
    for c, r in blobs:
        for k in range(per_blob):
            s = surface(m, c, m.rnd.uniform(0, 2 * math.pi), m.rnd.uniform(0.6, 1.1))
            if not s:
                continue
            p, nrm = s
            rr = min(r) * m.rnd.uniform(TUFT_R[0], TUFT_R[1])
            cc = p - nrm * rr * TUFT_SINK
            cc.z = max(cc.z, rr * 0.75 + 0.02)
            leaf_blob(m, tuple(cc), (rr, rr, rr * 0.75), "Leaf", slot, n=18, rough=0.05, flat=False)


def bush(name, blobs, slots, seed, extra=None, n_tufts=2):
    """Bush from blobs [(centre, radii)]; `extra(m, blobs)` adds flowers or berries. Hull collision per blob."""
    def build():
        m = Mesh(name, slots, seed=seed)
        cols = []
        for c, r in blobs:
            pts = leaf_blob(m, c, r, "Leaf", "LeafTop")
            cols.append(shrink(pts, c))
        tufts(m, blobs, n_tufts)
        if extra:
            extra(m, blobs)
        return [m.finish()] + collision_hulls(name, cols)
    return build


def berry(m, centre, r, slot):
    """Round berry: an icosahedron (20 faces)."""
    ret = bmesh.ops.create_icosphere(m.bm, subdivisions=1, radius=r)
    bmesh.ops.translate(m.bm, vec=Vector(centre), verts=ret["verts"])
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = m.slots.index(slot)


def gem(m, centre, r, slot, rnd, squash=1.0):
    """Small chunky round thing (flower centre, bud): a jittered hull of 8 points."""
    pts = []
    for i in range(6):
        a = 2 * math.pi * i / 6 + rnd.uniform(-0.2, 0.2)
        pts.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), centre[2] + rnd.uniform(-0.2, 0.2) * r))
    pts += [(centre[0], centre[1], centre[2] + r * squash), (centre[0], centre[1], centre[2] - r * squash)]
    return hull(m, pts, slot)


# ---- bushes --------------------------------------------------------------------------------------------------------
BUSH = {"Leaf": mi("PropLeafMid"), "LeafTop": mi("PropLeafLight")}
BUSH_DARK = {"Leaf": mi("PropLeafDark"), "LeafTop": mi("PropLeafMid")}

BLOBS_A = [((0.0, 0.0, 0.5), (0.58, 0.56, 0.5)), ((0.36, -0.28, 0.32), (0.4, 0.38, 0.32)),
           ((-0.3, 0.32, 0.34), (0.42, 0.4, 0.34)), ((-0.34, -0.3, 0.28), (0.34, 0.34, 0.28)),
           ((0.3, 0.34, 0.3), (0.32, 0.32, 0.3))]
BLOBS_B = [((-0.45, 0.05, 0.4), (0.55, 0.52, 0.42)), ((0.4, -0.05, 0.38), (0.55, 0.55, 0.4)),
           ((0.0, 0.25, 0.42), (0.5, 0.4, 0.38)), ((0.75, 0.25, 0.25), (0.3, 0.32, 0.27))]
BLOBS_C = [((0.0, 0.0, 0.38), (0.42, 0.4, 0.4)), ((0.22, -0.2, 0.24), (0.27, 0.27, 0.27))]
BLOBS_F = [((0.0, 0.0, 0.5), (0.6, 0.62, 0.52)), ((-0.32, -0.28, 0.33), (0.4, 0.4, 0.34)),
           ((0.3, 0.32, 0.33), (0.4, 0.4, 0.34))]
BLOBS_BERRY = [((0.0, 0.0, 0.46), (0.52, 0.5, 0.46)), ((0.3, 0.25, 0.3), (0.34, 0.34, 0.3)),
               ((-0.2, -0.3, 0.28), (0.34, 0.32, 0.28))]


def add_flowers(m, blobs):
    """Pink flower clumps half sunk in the leaves: a squat five-sided rosette with a yellow eye."""
    spots = []
    for bi, (c, r) in enumerate(blobs):
        k = 5 if bi == 0 else 3
        off = m.rnd.uniform(0, 2 * math.pi)
        for i in range(k):
            spots.append((c, off + 2 * math.pi * i / k + m.rnd.uniform(-0.3, 0.3), m.rnd.uniform(0.25, 1.0)))
    hits = [surface(m, c, yaw, elev) for c, yaw, elev in spots]
    for h in hits:
        if not h or h[0].z < 0.18:
            continue
        p, nrm = h
        s = m.rnd.uniform(0.1, 0.12)
        u = nrm.orthogonal().normalized()
        v = nrm.cross(u)
        ring = [p + (u * math.cos(2 * math.pi * i / 5) + v * math.sin(2 * math.pi * i / 5)) * s + nrm * 0.02
                for i in range(5)]
        hull(m, ring + [p - nrm * 0.05, p + nrm * 0.05], "Flower")
        gem(m, p + nrm * 0.055, 0.03, "Centre", m.rnd, squash=0.6)


def add_berries(m, blobs):
    """Blue berries in clusters of three, half sunk in the leaves."""
    c, r = blobs[0]
    spots = [(c, 0.2, 0.35), (c, 1.3, 0.75), (c, 2.4, 0.3), (c, 3.5, 0.8), (blobs[1][0], 0.6, 0.4),
             (blobs[2][0], 4.2, 0.4)]
    hits = [surface(m, cc, yaw + m.rnd.uniform(-0.2, 0.2), elev) for cc, yaw, elev in spots]
    for h in hits:
        if not h:
            continue
        p, nrm = h
        u = nrm.orthogonal().normalized()
        v = nrm.cross(u)
        for k in range(3):
            a = 2 * math.pi * k / 3
            q = p + (u * math.cos(a) + v * math.sin(a)) * 0.065 + nrm * 0.015
            berry(m, q, m.rnd.uniform(0.055, 0.065), "Berry")


def build_topiary():
    name = "SM_Shrub_Topiary_A"
    m = Mesh(name, ["Leaf", "LeafTop", "Trunk"], seed=41)
    limb(m, [(0, 0, 0.0), (0, 0, 0.5), (0, 0, 1.5)], [0.08, 0.065, 0.05], "Trunk", n=5)
    big = ((0.0, 0.0, 0.86), (0.5, 0.5, 0.47))
    small = ((0.0, 0.0, 1.55), (0.31, 0.31, 0.3))
    p1 = leaf_blob(m, *big, "Leaf", "LeafTop", n=24, rough=0.04, flat=False)
    p2 = leaf_blob(m, *small, "Leaf", "LeafTop", n=18, rough=0.04, flat=False)
    cols = [shrink(p1, big[0]), shrink(p2, small[0]),
            [(x * 0.06, y * 0.06, z) for x in (-1, 1) for y in (-1, 1) for z in (0.0, 0.5)]]
    return [m.finish()] + collision_hulls(name, cols)


# ---- hedges --------------------------------------------------------------------------------------------------------
def _line_meet(p1, d1, p2, d2):
    den = d1.x * d2.y - d1.y * d2.x
    if abs(den) < 1e-6:
        return None
    t = ((p2.x - p1.x) * d2.y - (p2.y - p1.y) * d2.x) / den
    return p1 + d1 * t


def hedge_footprint(corners, joints, step=HEDGE_STEP):
    """corners: counter-clockwise 2D polygon; joints: set of edge indices that are open ends (flat, not split, no
    jitter). Returns (points, edge_is_joint per point->next, fixed per point)."""
    pts, ej = [], []
    n = len(corners)
    for i in range(n):
        a, b = Vector(corners[i]), Vector(corners[(i + 1) % n])
        k = 1 if i in joints else max(1, round((b - a).length / step))
        for s in range(k):
            pts.append(a.lerp(b, s / k))
            ej.append(i in joints)
    fixed = [ej[i] or ej[i - 1] for i in range(len(pts))]
    return pts, ej, fixed


def hedge_ring(pts, ej, fixed, inset, z, rnd=None, wobble=0.0, zwob=0.0):
    """Offset the footprint inward by `inset` on the leafy sides only (open ends stay on the tile edge)."""
    n = len(pts)
    dirs = [(pts[(i + 1) % n] - pts[i]).normalized() for i in range(n)]
    nrm = [Vector((-d.y, d.x)) for d in dirs]                       # inward (left of a ccw edge)
    out = []
    for i in range(n):
        dp, dc = dirs[i - 1], dirs[i]
        op = 0.0 if ej[i - 1] else inset
        oc = 0.0 if ej[i] else inset
        p = _line_meet(pts[i] + nrm[i - 1] * op, dp, pts[i] + nrm[i] * oc, dc)
        if p is None:
            p = pts[i] + nrm[i] * oc
        zz = z
        if rnd and not fixed[i]:
            vn = (nrm[i - 1] + nrm[i]).normalized()
            p = p - vn * rnd.uniform(-wobble, wobble)
            zz += rnd.uniform(-zwob, zwob)
        out.append((p.x, p.y, zz))
    return out


def hedge_lumps(m, arms):
    """Leafy lumps that break the clipped box: flat ones on the top, shallow ones on the sides. Placed by raycast
    onto the hedge so far, never within 0.35 m of a tile edge, so tiles still meet on clean open-end faces."""
    r = m.rnd
    m.bm.normal_update()
    tree = BVHTree.FromBMesh(m.bm)
    lim = TILE / 2 - 0.35
    n_arms = max(1, arms)
    placed, tops = 0, []
    for _ in range(HEDGE_LUMPS[0] * n_arms * 20):                   # top lumps (tries; stop when enough land)
        x, y = r.uniform(-lim, lim), r.uniform(-lim, lim)
        hit = tree.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
        if hit[0] is None or hit[1].z < 0.9 or hit[0].z < HEDGE_H - 0.02:
            continue
        rx, ry, rz = r.uniform(0.36, 0.46), r.uniform(0.26, 0.3), 0.18
        if abs(y) > HEDGE_HW:                                       # on an arm that runs along Y: centre on it
            rx, ry = ry, rx
            x = r.uniform(-0.05, 0.05)
            y = max(-(0.9 - ry), min(0.9 - ry, y))                  # the lump ends 0.1 m short of the tile edge
        else:                                                       # on an arm along X (or the middle)
            y = r.uniform(-0.05, 0.05)
            x = max(-(0.9 - rx), min(0.9 - rx, x))
        if any((Vector((x, y)) - q).length < 0.6 for q in tops):
            continue
        leaf_blob(m, (x, y, HEDGE_H + HEDGE_LUMP_UP - rz), (rx, ry, rz), "Top", "Top", n=20, rough=0.05, flat=False)
        tops.append(Vector((x, y)))
        placed += 1
        if placed >= HEDGE_LUMPS[0] * n_arms:
            break
    placed = 0
    for _ in range(HEDGE_LUMPS[1] * n_arms * 4):                    # side lumps
        yaw = r.choice((0.0, 0.5, 1.0, 1.5)) * math.pi
        d = Vector((math.cos(yaw), math.sin(yaw), 0.0))
        t = Vector((-d.y, d.x, 0.0))
        along, z = r.uniform(-lim + 0.1, lim - 0.1), r.uniform(0.35, 0.85)
        start = d * 3.0 + t * along + Vector((0, 0, z))
        hit = tree.ray_cast(start, -d)
        if hit[0] is None or abs(hit[1].z) > 0.4:
            continue
        p = hit[0]
        if abs(p.x) > TILE / 2 - 0.38 or abs(p.y) > TILE / 2 - 0.38:
            continue
        rt, rzz, rn = r.uniform(0.2, 0.27), r.uniform(0.18, 0.24), 0.11
        rad = (rn if abs(d.x) > 0.5 else rt, rn if abs(d.y) > 0.5 else rt, rzz)
        leaf_blob(m, tuple(p - d * 0.06), rad, "Leaf", "Top", n=14, rough=0.06, flat=False)
        placed += 1
        if placed >= HEDGE_LUMPS[1] * n_arms:
            break


def hedge(name, corners, joints, seed, col_boxes=None, col_hull=False, arms=1):
    def build():
        m = Mesh(name, ["Leaf", "Top"], seed=seed)
        pts, ej, fixed = hedge_footprint(corners, joints)
        r = m.rnd
        H = HEDGE_H
        levels = [  # (inset, z, wobble, zwobble, slot of the band to the next level)
            (0.05, 0.0, 0.0, 0.0, "Leaf"),
            (-0.005, 0.12, HEDGE_WOBBLE * 0.5, 0.02, "Leaf"),
            (-HEDGE_BULGE, 0.62, HEDGE_WOBBLE, 0.06, "Leaf"),
            (0.0, H - 0.17, HEDGE_WOBBLE * 0.6, 0.05, "Top"),
            (HEDGE_TOP_IN, H, 0.02, 0.025, "Top"),
        ]
        rings = [add_ring(m, hedge_ring(pts, ej, fixed, ins, z, r, w, zw)) for ins, z, w, zw, _ in levels]
        for v in rings[-1]:                                             # clipped top: never above the height
            v.co.z = min(v.co.z, H)
        cap(m, rings[0], "Leaf", up=False, fill=True)
        for i in range(len(rings) - 1):
            bridge(m, rings[i], rings[i + 1], levels[i][4])
        cap(m, rings[-1], "Top", fill=True)
        hedge_lumps(m, arms)
        objs = [m.finish()]
        if col_boxes:
            sets = []
            for (x0, x1, y0, y1) in col_boxes:
                sets.append([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, H * 0.97)])
            objs += collision_hulls(name, sets)
        if col_hull:
            base = hedge_ring(pts, ej, fixed, 0.04, 0.0)
            topr = hedge_ring(pts, ej, fixed, HEDGE_TOP_IN + 0.02, H * 0.97)
            objs += collision_hulls(name, [base + topr])
        return objs
    return build


T, W = TILE / 2, HEDGE_HW
C = W - 0.02           # collision half width
HEDGE_STRAIGHT = ([(-T, -W), (T, -W), (T, W), (-T, W)], {1, 3})
HEDGE_CORNER = ([(-T, -W), (W, -W), (W, T), (-W, T), (-W, W), (-T, W)], {2, 5})
HEDGE_T = ([(-T, -W), (T, -W), (T, W), (W, W), (W, T), (-W, T), (-W, W), (-T, W)], {1, 4, 7})
HEDGE_X = ([(-T, -W), (-W, -W), (-W, -T), (W, -T), (W, -W), (T, -W), (T, W), (W, W), (W, T), (-W, T), (-W, W), (-T, W)],
           {2, 5, 8, 11})
_end = [(-T, -W)] + [(0.0 + W * math.cos(math.radians(a)), W * math.sin(math.radians(a))) for a in (-90, -45, 0, 45, 90)] + [(-T, W)]
HEDGE_END = (_end, {6})


# ---- ferns, reeds, pads --------------------------------------------------------------------------------------------
def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3


def frond(m, base, yaw, reach, height, droop, width, slot, tip_slot, rows=9, notch=0.5, thick=0.03, lean=0.3):
    """A fern frond: a thin blade with a raised midrib (triangle section) that rises, arches out along `yaw` and droops
    at the tip. Every other row is pinched by `notch` and the wide rows lean forward, so the edge reads as leaflets."""
    h = Vector((math.cos(yaw), math.sin(yaw), 0.0))
    side = Vector((-h.y, h.x, 0.0))
    b = Vector(base)
    p0, p1 = b, b + h * reach * lean + Vector((0, 0, height * 0.85))
    p2, p3 = b + h * reach * 0.72 + Vector((0, 0, height * 1.1)), b + h * reach + Vector((0, 0, height - droop))
    rings = []
    for i in range(rows):
        t = 0.9 * i / rows
        c = _bez(p0, p1, p2, p3, t)
        tan = (_bez(p0, p1, p2, p3, t + 0.01) - c).normalized()
        up = tan.cross(side).normalized()
        if up.z < 0:
            up = -up
        tr = (t - STIPE) / (1.0 - STIPE)
        env = 0.1 if tr <= 0 else max(0.12, math.sin(math.pi * (0.12 + 0.88 * tr)) ** 0.6)
        wide = i % 2 == 1 and tr > 0
        w = width * max(0.15, env) * (1.0 if wide else (1 - notch))
        fwd = tan * (w * 0.6 if wide else 0.0)
        drop = up * w * 0.3
        rings.append(add_ring(m, [c + side * w - drop + fwd, c + up * thick, c - side * w - drop + fwd]))
    tip = m.bm.verts.new(_bez(p0, p1, p2, p3, 1.0))
    m.face(rings[0], slot)
    for i in range(rows - 1):
        bridge(m, rings[i], rings[i + 1], tip_slot if i >= rows - 3 else slot)
    last = rings[-1]
    for k in range(3):
        m.face([last[k], last[(k + 1) % 3], tip], tip_slot)


def build_fern(name, seed, count, reach, height, droop, width, rows, spread=0.05, lean=0.3, inner=0):
    """`inner` short young fronds fill the middle of the clump."""
    def build():
        m = Mesh(name, ["Frond", "Tip"], seed=seed)
        off = m.rnd.uniform(0, 2 * math.pi)
        for k in range(count):
            a = off + 2 * math.pi * k / count + m.rnd.uniform(-0.2, 0.2)
            base = (spread * math.cos(a), spread * math.sin(a), 0.0)
            frond(m, base, a, reach * m.rnd.uniform(0.88, 1.08), height * m.rnd.uniform(0.88, 1.06), droop,
                  width, "Frond", "Tip", rows=rows, lean=lean)
        for k in range(inner):
            a = off + 2 * math.pi * (k + 0.5) / inner + m.rnd.uniform(-0.3, 0.3)
            frond(m, (0.0, 0.0, 0.0), a, reach * 0.4, height * 0.6, droop * 0.35, width * 0.7, "Frond", "Tip",
                  rows=7, lean=0.2)
        return [m.finish()]
    return build


def build_reeds():
    m = Mesh("SM_Shrub_Reeds_A", ["Blade", "Head"], seed=83)
    r = m.rnd
    for k in range(11):
        a = 2 * math.pi * k / 11 + r.uniform(-0.25, 0.25)
        d = r.uniform(0.03, 0.17)
        x, y = d * math.cos(a), d * math.sin(a)
        hgt = r.uniform(0.75, 1.2)
        lean = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(0.12, 0.3)
        face = r.uniform(0, math.pi)
        fw, ft = r.uniform(0.045, 0.06), 0.016                      # flat blade: wide one way, thin the other
        u = Vector((math.cos(face), math.sin(face), 0))
        v = Vector((-u.y, u.x, 0))
        base = add_ring(m, [Vector((x, y, 0)) + u * fw, Vector((x, y, 0)) + v * ft, Vector((x, y, 0)) - u * fw,
                            Vector((x, y, 0)) - v * ft])
        mc = Vector((x, y, hgt * 0.55)) + lean * 0.35
        mid = add_ring(m, [mc + u * fw * 0.8, mc + v * ft, mc - u * fw * 0.8, mc - v * ft])
        tip = m.bm.verts.new(Vector((x, y, hgt)) + lean)
        cap(m, base, "Blade", up=False)
        bridge(m, base, mid, "Blade")
        for i in range(4):
            m.face([mid[i], mid[(i + 1) % 4], tip], "Blade")
    for k, (a, d, hgt) in enumerate([(0.4, 0.05, 1.38), (2.5, 0.09, 1.2), (4.4, 0.07, 1.06)]):
        x, y = d * math.cos(a), d * math.sin(a)
        lean = Vector((math.cos(a), math.sin(a), 0)) * 0.07
        top = Vector((x, y, hgt)) + lean
        limb(m, [(x, y, 0.0), top - Vector((0, 0, 0.26)) - lean * 0.15], [0.016, 0.012], "Blade", n=4)
        hb, ht = top - Vector((0, 0, 0.28)), top - Vector((0, 0, 0.02))
        limb(m, [hb, hb.lerp(ht, 0.12), hb.lerp(ht, 0.85), ht], [0.03, 0.048, 0.045, 0.03], "Head", n=6)
        limb(m, [ht, ht + Vector((0, 0, 0.1))], [0.01, 0.006], "Blade", n=3)
    return [m.finish()]


def pad(m, cx, cy, r, notch_yaw, z0=-0.02, z1=0.025):
    n = 11
    gap = math.radians(34)
    pts = [(cx, cy)]
    for i in range(n + 1):
        a = notch_yaw + gap / 2 + (2 * math.pi - gap) * i / n
        rr = r * (1 + m.rnd.uniform(-0.04, 0.04))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pts = ccw(pts)
    bot = add_ring(m, [(x, y, z0) for x, y in pts])
    top = add_ring(m, [(x, y, z1 + (0.006 if i == 0 else 0.0)) for i, (x, y) in enumerate(pts)])
    bridge(m, bot, top, "Pad")
    cap(m, top, "Pad", fill=True)
    cap(m, bot, "Pad", up=False, fill=True)


def petal(m, centre, yaw, length, width, rise, z, slot):
    c = Vector(centre)
    h = Vector((math.cos(yaw), math.sin(yaw), 0))
    s = Vector((-h.y, h.x, 0))
    tip = c + h * length + Vector((0, 0, z + rise))
    mid = c + h * length * 0.5 + Vector((0, 0, z + rise * 0.45))
    hull(m, [c + Vector((0, 0, z)), c + Vector((0, 0, z - 0.02)) + h * 0.02, tip, mid + s * width, mid - s * width,
             mid + Vector((0, 0, -0.025))], slot)


def build_lilypad():
    m = Mesh("SM_Shrub_LilyPad_A", ["Pad", "Flower", "Centre"], seed=89)
    pad(m, -0.24, -0.05, 0.4, 0.6)                                  # spaced so no two pads overlap
    pad(m, 0.36, 0.31, 0.27, 3.4, z1=0.02)
    pad(m, 0.27, -0.37, 0.17, 1.9, z1=0.03)
    fc = (-0.29, -0.09, 0.0)
    for k in range(7):                                              # outer petals, splayed
        petal(m, fc, 2 * math.pi * k / 7, 0.21, 0.065, 0.07, 0.03, "Flower")
    for k in range(5):                                              # inner petals, upright
        petal(m, fc, 2 * math.pi * (k + 0.5) / 5, 0.1, 0.05, 0.15, 0.04, "Flower")
    gem(m, (fc[0], fc[1], 0.075), 0.035, "Centre", m.rnd, squash=0.7)
    return [m.finish()]


# ---- ivy -----------------------------------------------------------------------------------------------------------
def ivy_leaf(m, y, z, yaw, size, slot):
    """Three-lobed ivy leaf in the wall plane (Y right, Z up), tip pointing along `yaw`; the lower edge stands
    further off the wall like a shingle. A closed double pyramid: front and back fans."""
    u = Vector((0, math.cos(yaw), math.sin(yaw)))
    v = Vector((0, -math.sin(yaw), math.cos(yaw)))
    shape = [(1.0, 0.0), (0.25, 0.7), (-0.3, 0.45), (-0.3, -0.45), (0.25, -0.7)]
    pts = []
    for a, b in shape:
        p = Vector((0, y, z)) + (u * a + v * b) * size
        stand = 0.025 + min(0.09, max(0.0, (z - p.z) * 0.5 + 0.03))
        pts.append(m.bm.verts.new((stand, p.y, p.z)))
    front = m.bm.verts.new((0.025 + 0.055, y + u.y * size * 0.15, z + u.z * size * 0.15))
    back = m.bm.verts.new((0.004, y, z))
    n = len(pts)
    for i in range(n):
        m.face([pts[i], pts[(i + 1) % n], front], slot)
        m.face([pts[(i + 1) % n], pts[i], back], "Leaf")


IVY_LOBES = [(-0.42, 1.75, 0.38), (0.08, 2.2, 0.36), (0.5, 1.5, 0.3), (0.0, 1.1, 0.78)]   # (y, top z, half width)


def _ivy_top(y):
    return max(h * (1 - ((y - c) / w) ** 2) for c, h, w in IVY_LOBES)


def build_ivy():
    """Leaves scattered over a three-fingered patch outline, overlapping like shingles, on four wandering vines."""
    m = Mesh("SM_Shrub_Ivy_A", ["Leaf", "LeafLight"], seed=97)
    r = m.rnd
    for y0 in (-0.42, 0.08, 0.5, -0.15, 0.3, -0.62):
        top = _ivy_top(y0) - 0.38
        pts, y, z = [], y0 + r.uniform(-0.05, 0.05), 0.0
        while z < top:
            pts.append((0.02, y, z))
            z += r.uniform(0.25, 0.35)
            y += r.uniform(-0.08, 0.08)
        pts.append((0.02, y, top))
        limb(m, pts, [0.02] * len(pts), "Leaf", n=3)
    step = 0.2
    z = 0.2
    row = 0
    while z < 2.1:
        y = -0.75 + (step * 0.5 if row % 2 else 0.0)
        while y < 0.75:
            yy, zz = y + r.uniform(-0.05, 0.05), z + r.uniform(-0.05, 0.05)
            top = _ivy_top(yy)
            if zz < top - 0.05 and r.random() < (0.92 if zz < top - 0.3 else 0.8):
                yaw = math.radians(-90 + r.uniform(-55, 55))
                size = r.uniform(0.15, 0.19) * (1.0 - 0.2 * zz / 2.0)
                ivy_leaf(m, yy, zz, yaw, size, "LeafLight" if r.random() < 0.35 else "Leaf")
            y += step
        z += step * 0.85
        row += 1
    return [m.finish()]


# ---- giant leaf ----------------------------------------------------------------------------------------------------
def giant_leaf(m, attach, yaw, length, width, pitch, droop, roll=0.0, rows=7):
    """Heart-shaped elephant-ear leaf from `attach`. Cross-section: edge, two midrib points (the vein strip between
    them), other edge, and one point underneath. The base row's edges reach back past the stem into two lobes."""
    h = Vector((math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)))
    side = Vector((-math.sin(yaw), math.cos(yaw), 0.0))
    up = side.cross(h).normalized()
    a = Vector(attach)
    vein = 0.05
    rings = []
    for i in range(rows):
        t = i / rows
        c = a + h * length * t + Vector((0, 0, -droop * t * t))
        env = [0.78, 0.98, 1.0, 0.9, 0.72, 0.48, 0.24, 0.1][min(i, 7)]
        w = width * env
        back = length * 0.2 * (1 - i / 2.0) if i < 2 else 0.0        # heart lobes
        cup = w * (0.22 + roll * (1 if i % 2 else -1) * 0.05)
        rl = c - h * back + side * w - up * cup
        rr = c - h * back - side * w - up * cup
        rings.append(add_ring(m, [rl, c + side * vein + up * 0.012, c - side * vein + up * 0.012, rr,
                                  c - up * 0.035]))
    tip = m.bm.verts.new(a + h * length + Vector((0, 0, -droop * 1.15)))
    m.face(rings[0][::-1], "Leaf")
    for i in range(rows - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(5):
            sl = "Vein" if k == 1 else "Leaf"
            m.face([A[k], A[(k + 1) % 5], B[(k + 1) % 5], B[k]], sl)
    last = rings[-1]
    for k in range(5):
        m.face([last[k], last[(k + 1) % 5], tip], "Vein" if k == 1 else "Leaf")


def build_leaf_giant():
    m = Mesh("SM_Shrub_LeafGiant_A", ["Leaf", "Vein", "Stem"], seed=101)
    leaves = [(0.3, 1.4, 1.05, 0.6, 0.3), (2.4, 1.15, 1.0, 0.56, 0.12), (4.3, 0.9, 0.95, 0.52, 0.0)]
    for yaw, hgt, length, width, pitch in leaves:
        yaw += m.rnd.uniform(-0.1, 0.1)
        dx, dy = math.cos(yaw), math.sin(yaw)
        top = Vector((dx * 0.22, dy * 0.22, hgt))
        limb(m, [(dx * 0.02, dy * 0.02, 0.0), (dx * 0.08, dy * 0.08, hgt * 0.5), top], [0.05, 0.04, 0.03], "Stem", n=5)
        giant_leaf(m, top - Vector((dx, dy, 0)) * 0.02, yaw, length, width, pitch, length * 0.55)
    # a young rolled leaf in the middle
    limb(m, [(0, 0, 0), (0.02, 0.0, 0.6), (0.06, 0.02, 1.05)], [0.05, 0.04, 0.022], "Leaf", n=5)
    return [m.finish()]


# ---- assets --------------------------------------------------------------------------------------------------------
HEDGE = {"Leaf": mi("PropLeafDark"), "Top": mi("PropLeafMid")}
FERN = {"Frond": mi("PropLeafMid"), "Tip": mi("PropLeafLight")}

ASSETS = [
    Asset("SM_Shrub_Bush_A", bush("SM_Shrub_Bush_A", BLOBS_A, ["Leaf", "LeafTop"], 11), BUSH),
    Asset("SM_Shrub_Bush_B", bush("SM_Shrub_Bush_B", BLOBS_B, ["Leaf", "LeafTop"], 13), BUSH),
    Asset("SM_Shrub_Bush_C", bush("SM_Shrub_Bush_C", BLOBS_C, ["Leaf", "LeafTop"], 17, n_tufts=1), BUSH_DARK),
    Asset("SM_Shrub_Flowering_A", bush("SM_Shrub_Flowering_A", BLOBS_F, ["Leaf", "LeafTop", "Flower", "Centre"], 19,
                                       add_flowers, n_tufts=1),
          dict(BUSH, Flower=mi("PropBlossom"), Centre=mi("PropFlowerYellow"))),
    Asset("SM_Shrub_Berry_A", bush("SM_Shrub_Berry_A", BLOBS_BERRY, ["Leaf", "LeafTop", "Berry"], 23, add_berries, n_tufts=1),
          dict(BUSH_DARK, Berry=mi("PropFlowerBlue"))),
    Asset("SM_Shrub_Topiary_A", build_topiary, dict(BUSH_DARK, Trunk=mi("PropBark"))),
    Asset("SM_Shrub_Hedge_Straight", hedge("SM_Shrub_Hedge_Straight", *HEDGE_STRAIGHT, 29, arms=1,
                                           col_boxes=[(-T, T, -C, C)]), HEDGE),
    Asset("SM_Shrub_Hedge_Corner", hedge("SM_Shrub_Hedge_Corner", *HEDGE_CORNER, 31, arms=1,
                                         col_boxes=[(-T, C, -C, C), (-C, C, -C, T)]), HEDGE),
    Asset("SM_Shrub_Hedge_T", hedge("SM_Shrub_Hedge_T", *HEDGE_T, 37, arms=2, col_boxes=[(-T, T, -C, C), (-C, C, -C, T)]), HEDGE),
    Asset("SM_Shrub_Hedge_Cross", hedge("SM_Shrub_Hedge_Cross", *HEDGE_X, 43, arms=2,
                                        col_boxes=[(-T, T, -C, C), (-C, C, -T, T)]), HEDGE),
    Asset("SM_Shrub_Hedge_End", hedge("SM_Shrub_Hedge_End", *HEDGE_END, 47, col_hull=True, arms=1), HEDGE),
    Asset("SM_Shrub_Fern_A", build_fern("SM_Shrub_Fern_A", 53, 7, 0.5, 0.6, 0.4, 0.12, 9), FERN),
    Asset("SM_Shrub_Fern_B", build_fern("SM_Shrub_Fern_B", 59, 8, 0.85, 1.15, 0.7, 0.22, 11, lean=0.45, inner=4), FERN),
    Asset("SM_Shrub_Reeds_A", build_reeds, {"Blade": mi("PropGrass"), "Head": mi("PropWoodMid")}),
    Asset("SM_Shrub_LilyPad_A", build_lilypad, {"Pad": mi("PropLeafLight"), "Flower": mi("PropBlossom"),
                                                "Centre": mi("PropFlowerYellow")}),
    Asset("SM_Shrub_Ivy_A", build_ivy, {"Leaf": mi("PropLeafMid"), "LeafLight": mi("PropLeafLight")}),
    Asset("SM_Shrub_LeafGiant_A", build_leaf_giant, {"Leaf": mi("PropLeafLight"), "Vein": mi("PropLeafMid"),
                                                     "Stem": mi("PropLeafMid")}),
]

NO_COLLISION = ["SM_Shrub_Fern_A", "SM_Shrub_Fern_B", "SM_Shrub_Reeds_A", "SM_Shrub_LilyPad_A", "SM_Shrub_Ivy_A",
                "SM_Shrub_LeafGiant_A"]
