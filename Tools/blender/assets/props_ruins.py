"""Jungle ruins: a general-purpose pack of mossy, warm stone Mayan-style ruins and jungle plants (jungle minigames and
boards, temple landmarks on non-volcanic boards, adventure race courses, Leaf It Late).

Look: chunky stepped silhouettes in warm stone, a cooler grey carved band, big flat moss caps that hang over the edges
in a few drips, and vines draped over the tops. Broken pieces break CLEAN and FLAT so a ball can land on them.

Every asset: front faces +X, origin at the centre of the foot (z = 0 on the ground) unless said. Collision is UCX
convex hulls a hair inside the visual.

  * SM_Ruins_Temple_Tier     stepped pyramid tier, 10 x 10 x 2.5 m, flat top at z 2.5. Stack 2 to 4: scale each tier
                             0.8 of the one below and place it on top (z += 2.5 x scale). Moss and vines keep to the
                             outer 0.9 m of the top so a 0.8 tier sits clean.               1 hull
  * SM_Ruins_Temple_Shrine   top shrine, 5 x 5 x 4.4 m, doorway (1.3 x 1.7 m) on +X, roof comb.  5 hulls (open door)
  * SM_Ruins_Stairs          steep stair flight with cheek walls, 4 m run (x -4..0) x 3 m wide x 2.5 m rise, 8 steps
                             of 0.31 m rising toward -X. Origin at the FOOT of the flight (front edge of the first
                             step); the top step ends at x -4, z 2.5, to butt against a tier. Warm cheek walls with grey
                             coping, newel blocks at the foot (to z 0.9), caps at the top (z 2.76), a loose chip on a
                             tread. 4.7 x 3.35 x 2.84 m overall.                                 ramp hull + 2 cheeks
  * SM_Ruins_Column_A        carved column with banded shaft and capital, 1 x 1 x 4 m.          2 hulls
  * SM_Ruins_Column_Broken   stump broken clean (flat, slightly tilted top) at 1.8 m plus a fallen drum lying along Y
                             at +X, footprint 2.2 x 1.4 m.                                       2 hulls
  * SM_Ruins_Arch            corbelled arch with the keystone missing: opening 2.4 m wide along Y, 3.3 m to the
                             corbel string course (grey), corbels stepping in from both sides (a stepped roof line);
                             1.2 (X) x 5 (Y) x 4.9 m. Origin at the centre of the opening.     2 hulls
  * SM_Ruins_Wall            4 m wall along Y, 1 m thick, broken in flat steps to 3 m.          4 hulls
  * SM_Ruins_IdolHead        giant carved head sunk to the chin, glowing eye slits, head 2.8 x 3.3 x 3.5 m on a
                             mossy mound ~3.7 x 4 m.                                           1 hull
  * SM_Ruins_Altar           altar slab with a gold bowl and a green gem, 1.25 (X) x 2.1 (Y) x 1.4 m.  1 box
  * SM_Ruins_FloorTile       4 x 4 x 0.2 m carved floor tile with a square spiral, origin at the CENTRE OF THE TOP.  1 box
  * SM_Ruins_JungleTree      kapok: blade buttress roots (to 5 m up, 4.9 m out), tall pale trunk, flat umbrella
                             canopy, ~13 x 13 x 14 m (canopy underside ~12 m up).
                             Trunk hull + 3 biggest roots; the canopy is open.
  * SM_Ruins_BananaPlant     banana plant with paddle leaves and a hanging bunch, ~2.8 x 2.8 x 3 m. No collision.
  * SM_Ruins_VineDrape       hanging vine curtain 2.3 m wide (Y), strands 1.3 to 2.8 m long, origin at the TOP BACK
                             CENTRE (hangs down to z -2.8 and out toward +X up to 0.5 m). No collision.
  * SM_Ruins_Statue_Frog     squat frog guardian on a plinth, 1.5 x 1.5 x 1.9 m, gem eyes.     2 hulls
  * SM_Ruins_Stele           (extra) carved standing stone with glyph panels, 0.6 (X) x 1.2 (Y) x 2.7 m.  1 hull
  * SM_Ruins_Rubble          (extra) heap of fallen cut blocks with flat tops (hop-up platforms), ~3 x 2.4 x 1.2 m.  4 hulls
"""
import math
from kit_lib import *
from mathutils import Vector, Matrix
import props_palette as P
from magma import hull, blob, obox
from graveyard import limb

mi = P.mi

# TUNE
TIER_W, TIER_H = 10.0, 2.5     # temple tier footprint and height, m
STEP_RISE, STEP_N = 0.3125, 8  # stairs: 8 x 0.3125 = 2.5 m
STAIR_RUN = 0.5                # tread depth, m
STAIR_W = 3.0                  # total stair width including cheek walls, m
MOSS_T = 0.07                  # moss cap thickness, m
SEAM_JIT = 0.03                # outline jitter on stone blocks, m (keep small: few big facets)
CANOPY_SUB = 2                 # icosphere subdivisions for the kapok canopy lumps
TREE_H = 10.6                  # kapok trunk height to the branch crown, m

MOSS_SCALE = 1.45             # moss pads that spill over edges: size multiplier

EXTRA_COLOURS = {
    "PropRuinsStoneDeep": ((0.27, 0.17, 0.09), 0.16, 0.0, 1.0),   # darker warm stone for proud wall blocks
    "PropRuinsKapokBark": ((0.5, 0.45, 0.36), 0.14, 0.0, 1.0),    # pale warm-grey kapok trunk
    "PropRuinsKapokRoot": ((0.3, 0.24, 0.16), 0.16, 0.0, 1.0),    # buttress roots, same family, darker
}


# ---- helpers -------------------------------------------------------------------------------------------------------
def oct_pts(cx, cy, hw, hd, c, rnd=None, jit=0.0):
    """Chamfered rectangle (8 points, counter-clockwise)."""
    pts = [(hw, -hd + c), (hw, hd - c), (hw - c, hd), (-hw + c, hd), (-hw, hd - c), (-hw, -hd + c), (-hw + c, -hd),
           (hw - c, -hd)]

    def j():
        return rnd.uniform(-jit, jit) if (rnd and jit) else 0.0
    return [(cx + x + j(), cy + y + j()) for x, y in pts]


def block(m, c, size0, z0, z1, slot, size1=None, ch=0.08, top=None, jit=0.0):
    """Chamfered box or frustum from z0 to z1: size0 (x, y) at the bottom, size1 at the top. Tops stay flat."""
    hw0, hd0 = size0[0] / 2, size0[1] / 2
    hw1, hd1 = (size1[0] / 2, size1[1] / 2) if size1 else (hw0, hd0)
    a = add_ring(m, [(x, y, z0) for x, y in oct_pts(c[0], c[1], hw0, hd0, ch, m.rnd, jit)])
    b = add_ring(m, [(x, y, z1) for x, y in oct_pts(c[0], c[1], hw1, hd1, ch, m.rnd, jit)])
    bridge(m, a, b, slot)
    cap(m, a, slot, up=False)
    cap(m, b, top or slot)


def cyl(m, c, r0, r1, z0, z1, slot, n=8, top=None, turn=22.5, jit=0.0):
    a = add_ring(m, poly_ring(n, r0, r0, z0, turn, m.rnd, jit))
    b = add_ring(m, poly_ring(n, r1, r1, z1, turn, m.rnd, jit))
    for v in a + b:
        v.co.x += c[0]
        v.co.y += c[1]
    bridge(m, a, b, slot)
    cap(m, a, slot, up=False)
    cap(m, b, top or slot)


def wedge_hull(m, pts, slot):
    hull(m, [tuple(p) for p in pts], slot)


def moss_cap(m, cx, cy, z, rx, ry, n=7, slot="Moss", rot=0.0):
    """Flat irregular moss pad lying on a top face (sticks up MOSS_T)."""
    a0 = m.rnd.uniform(0, 6.28)
    pts = []
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        k = m.rnd.uniform(0.75, 1.1)
        x, y = rx * k * math.cos(a), ry * k * math.sin(a)
        cr, sr = math.cos(rot), math.sin(rot)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    lo = add_ring(m, [(x, y, z - 0.02) for x, y in pts])
    hi = add_ring(m, [(x, y, z + MOSS_T * m.rnd.uniform(0.8, 1.2)) for x, y in pts])
    bridge(m, lo, hi, slot)
    cap(m, lo, slot, up=False)
    cap(m, hi, slot)


def drip(m, p, nrm, w, h, slot="Moss"):
    """Moss tongue hanging down a vertical face from point p (on the face edge), nrm = outward face normal."""
    p, n = Vector(p), Vector((nrm[0], nrm[1], 0)).normalized()
    t = Vector((-n.y, n.x, 0))
    z = Vector((0, 0, 1))
    pts = [p + t * w / 2 + n * 0.01 + z * 0.05, p - t * w / 2 + n * 0.01 + z * 0.05,
           p + t * w / 2 + n * 0.08 + z * 0.06, p - t * w / 2 + n * 0.08 + z * 0.06,
           p + t * w * 0.42 + n * 0.05 - z * h * 0.55, p - t * w * 0.38 + n * 0.05 - z * h * 0.6,
           p + t * w * 0.15 + n * 0.035 - z * h, p - t * w * 0.12 + n * 0.035 - z * h * 0.95,
           p + n * -0.01 - z * h * 0.5]
    hull(m, pts, slot)


def moss_edge(m, p, nrm, w, depth, drops, slot="Moss"):
    """Moss pad on a top edge that spills over: p = point on the top edge, nrm = outward normal of that side."""
    p, n = Vector(p), Vector((nrm[0], nrm[1], 0)).normalized()
    t = Vector((-n.y, n.x, 0))
    w, depth, drops = w * MOSS_SCALE, depth * MOSS_SCALE, [h * 1.2 for h in drops]
    c = p - n * (depth / 2 - 0.08)
    ang = math.atan2(n.y, n.x)
    moss_cap(m, c.x, c.y, p.z, depth / 2, w / 2, rot=ang)
    for k, h in enumerate(drops):
        off = (k - (len(drops) - 1) / 2) * w / max(1, len(drops)) * 0.9 + m.rnd.uniform(-0.1, 0.1)
        drip(m, p + t * off + n * 0.04, n, w * m.rnd.uniform(0.22, 0.35), h, slot)


def leaf(m, base, d, side, L, W, slot, thick=0.025):
    """Flat diamond leaf (a thin closed hull)."""
    base, d, side = Vector(base), Vector(d).normalized(), Vector(side).normalized()
    nrm = d.cross(side).normalized()
    mid = base + d * L * 0.45
    hull(m, [base, base + d * L, mid + side * W / 2, mid - side * W / 2, mid + nrm * thick, mid - nrm * thick * 0.6],
         slot)


def flower(m, c, out, r, slot):
    """Five petals round a point, facing `out`."""
    c, out = Vector(c), Vector(out).normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    a0 = m.rnd.uniform(0, 6.28)
    for k in range(5):
        a = a0 + 2 * math.pi * k / 5
        d = u * math.cos(a) + v * math.sin(a) + out * 0.25
        leaf(m, c, d, d.cross(out), r, r * 0.7, slot, thick=0.015)


def vine(m, top, length, out, leaf_slot, vine_slot, flower_slot=None, sway=0.12, leaf_len=0.26, every=0.3,
         flowers=0):
    """A hanging vine from `top` straight down `length` m, waving a little, with leaves facing `out`."""
    top, out = Vector(top), Vector((out[0], out[1], 0)).normalized()
    t = Vector((-out.y, out.x, 0))
    r = m.rnd
    ph, ph2 = r.uniform(0, 6.28), r.uniform(0, 6.28)
    n = max(3, int(length / 0.45))

    def at(s):
        return (top + out * (0.04 + sway * (0.5 + 0.5 * math.sin(s * 3.6 + ph)))
                + t * (sway * 0.7 * math.sin(s * 2.3 + ph2)) - Vector((0, 0, length * s)))
    pts = [at(i / n) for i in range(n + 1)]
    limb(m, pts, [0.045 - 0.02 * i / n for i in range(n + 1)], vine_slot, n=4)
    s, side = 0.1, 1
    while s < length - 0.05:
        p = at(s / length)
        d = (t * side * 0.75 + out * 0.45 + Vector((0, 0, -0.55))).normalized()
        sd = d.cross(out).normalized()
        L = leaf_len * r.uniform(0.8, 1.15) * (1.0 - 0.3 * s / length)
        leaf(m, p, d, sd, L, L * 0.55, leaf_slot)
        s += every * r.uniform(0.8, 1.2)
        side = -side
    if flower_slot:
        for k in range(flowers):
            p = at(r.uniform(0.35, 0.95))
            flower(m, p + out * 0.06, out, 0.12, flower_slot)
    # leafy tip
    leaf(m, pts[-1], Vector((0, 0, -1)) + out * 0.3, t, leaf_len * 0.9, leaf_len * 0.5, leaf_slot)


def lump(m, centre, radii, slot, under=None, sub=CANOPY_SUB, jit=0.12, flat=0.45, under_nz=-0.35):
    """Jittered icosphere with a flattened belly (canopy pads)."""
    r = m.rnd
    old = set(m.bm.faces)
    ret = bmesh.ops.create_icosphere(m.bm, subdivisions=sub, radius=1.0)
    rot = Matrix.Rotation(r.uniform(0, 6.283), 3, "Z")
    for v in ret["verts"]:
        p = rot @ v.co
        p *= 1 + r.uniform(-jit, jit)
        v.co = Vector(centre) + Vector((p.x * radii[0], p.y * radii[1], max(p.z, -flat) * radii[2]))
    faces = [f for f in m.bm.faces if f not in old]
    m.bm.normal_update()
    for f in faces:
        f.material_index = m.slots.index(under if (under and f.normal.z < under_nz) else slot)
    return faces


def extrude_yz(m, profile, x0, x1, slot, side=None):
    """Extrude a (y, z) outline (any simple polygon) along X from x0 to x1."""
    a = add_ring(m, [(x0, y, z) for y, z in profile])
    b = add_ring(m, [(x1, y, z) for y, z in profile])
    bridge(m, a, b, side or slot)
    cap(m, a, slot, fill=True)
    cap(m, b, slot, up=False, fill=True)


def box_pts(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def hulls(name, boxes):
    """Collision from a list of point lists or (x0, x1, y0, y1, z0, z1) boxes."""
    sets = [b if isinstance(b, list) else box_pts(*b) for b in boxes]
    return collision_hulls(name, sets)


# ---- temple --------------------------------------------------------------------------------------------------------
def build_tier():
    m = Mesh("SM_Ruins_Temple_Tier", ["Stone", "Band", "Moss", "Vine"], seed=301)
    W, H = TIER_W, TIER_H
    block(m, (0, 0), (W, W), 0.0, 0.3, "Stone", ch=0.3, jit=SEAM_JIT)                              # footing course
    block(m, (0, 0), (W - 0.2, W - 0.2), 0.3, 1.45, "Stone", size1=(W - 0.75, W - 0.75), ch=0.3, jit=SEAM_JIT)  # talud
    block(m, (0, 0), (W - 0.7, W - 0.7), 1.45, 2.08, "Band", ch=0.26)                              # recessed band
    block(m, (0, 0), (W - 0.1, W - 0.1), 2.08, H, "Stone", ch=0.24)                                # cornice, flat top
    face = W / 2 - 0.35
    for k in range(4):                                     # panel frames on the band, every side
        ang = k * math.pi / 2
        n = Vector((math.cos(ang), math.sin(ang), 0))
        t = Vector((-n.y, n.x, 0))
        for s in (-4.1, -2.05, 0.0, 2.05, 4.1):
            c = n * (face + 0.11) + t * s + Vector((0, 0, 1.765))
            obox(m, c, n, t, (0.26, 0.36, 0.63), "Stone")
        for s in (-3.07, -1.02, 1.02, 3.07):               # stepped glyph in each panel
            c = n * (face + 0.05) + t * s + Vector((0, 0, 1.7))
            obox(m, c, n, t, (0.12, 0.7, 0.2), "Stone")
            obox(m, c + Vector((0, 0, 0.18)), n, t, (0.12, 0.3, 0.18), "Stone")
    e = W / 2 - 0.05
    moss_edge(m, (e, -3.2, H), (1, 0), 1.6, 0.45, [0.5, 0.9, 0.4])
    moss_edge(m, (-2.0, e, H), (0, 1), 2.2, 0.5, [0.7, 0.35, 1.0])
    moss_edge(m, (-e, 2.5, H), (-1, 0), 1.4, 0.45, [0.6, 0.3])
    moss_edge(m, (1.8, -e, H), (0, -1), 1.8, 0.5, [0.4, 0.8])
    moss_edge(m, (e, 3.9, H), (1, 0), 1.0, 0.45, [0.35])
    moss_cap(m, -e + 0.45, -e + 0.45, H, 0.4, 0.4)
    for x, y in ((5.0, 1.0), (-5.0, -2.6), (1.5, 5.0), (-3.4, -5.0), (5.0, 4.0), (-1.0, 5.0)):   # moss at the foot
        moss_cap(m, x * 0.98, y * 0.98, 0.02, 0.9, 0.35, rot=math.atan2(y, x) + math.pi / 2)
    vine(m, (e + 0.03, 1.0, H), 1.9, (1, 0), "Vine", "Vine", leaf_len=0.32)
    vine(m, (e + 0.03, 1.4, H), 1.2, (1, 0), "Vine", "Vine", leaf_len=0.32)
    vine(m, (e + 0.03, -3.5, H), 1.5, (1, 0), "Vine", "Vine", leaf_len=0.32)
    vine(m, (-3.0, e + 0.03, H), 1.6, (0, 1), "Vine", "Vine", leaf_len=0.32)
    vine(m, (-e - 0.03, -1.0, H), 2.1, (-1, 0), "Vine", "Vine", leaf_len=0.32)
    vine(m, (2.2, -e - 0.03, H), 1.7, (0, -1), "Vine", "Vine", leaf_len=0.32)
    cols = hulls("SM_Ruins_Temple_Tier", [[(sx * (W / 2 - 0.05), sy * (W / 2 - 0.05), 0.0) for sx in (-1, 1) for sy in (-1, 1)]
                                          + [(sx * (W / 2 - 0.1), sy * (W / 2 - 0.1), H) for sx in (-1, 1) for sy in (-1, 1)]])
    return [m.finish(triangulate=True)] + cols


def build_shrine():
    m = Mesh("SM_Ruins_Temple_Shrine", ["Stone", "Carving", "Door", "Moss", "Vine"], seed=307)
    j = SEAM_JIT
    block(m, (0, 0), (5.0, 5.0), 0.0, 0.25, "Stone", ch=0.15, jit=j)                       # platform
    bw = 4.2
    hw = bw / 2
    dw, dh = 0.65, 1.95                                                                     # door half width, top
    block(m, (-0.35, 0), (bw - 0.7, bw), 0.25, 2.3, "Stone", ch=0.12, jit=j)               # body behind the door
    chamfer_box(m, (1.53, 0, 1.1), (0.04, 2 * dw + 0.1, 1.7), 0.01, "Door")                 # dark back of the doorway
    for s in (-1, 1):                                                                       # jambs
        yc = s * (dw + (hw - dw) / 2)
        block(m, (1.8, yc), (0.6, hw - dw), 0.25, dh, "Stone", ch=0.08, jit=j)
    block(m, (1.8, 0), (0.62, bw), dh, 2.3, "Stone", ch=0.08)                               # lintel
    for s in (-1, 1):                                                                       # carved panels by the door
        chamfer_box(m, (2.12, s * 1.38, 1.15), (0.06, 0.8, 1.3), 0.02, "Carving")
        for z in (0.75, 1.15, 1.55):
            chamfer_box(m, (2.17, s * 1.38, z), (0.06, 0.4, 0.22), 0.02, "Stone")
    block(m, (0, 0), (4.5, 4.5), 2.3, 2.72, "Carving", ch=0.14)                             # frieze
    for k in range(4):
        ang = k * math.pi / 2
        n = Vector((math.cos(ang), math.sin(ang), 0))
        t = Vector((-n.y, n.x, 0))
        for s in (-1.5, -0.5, 0.5, 1.5):
            obox(m, n * 2.27 + t * s + Vector((0, 0, 2.51)), n, t, (0.1, 0.42, 0.26), "Stone")
    block(m, (0, 0), (4.1, 4.1), 2.72, 3.02, "Stone", ch=0.12)                              # stepped roof
    block(m, (0, 0), (3.2, 3.2), 3.02, 3.26, "Stone", ch=0.1)
    # roof comb: open lattice along Y on the centre line
    block(m, (0, 0), (0.6, 2.9), 3.26, 3.4, "Carving", ch=0.05)
    for y in (-1.3, -0.45, 0.45, 1.3):
        block(m, (0, y), (0.42, 0.3), 3.4, 3.95, "Carving", ch=0.05)
    block(m, (0, 0), (0.5, 2.9), 3.95, 4.15, "Carving", ch=0.06)
    for y in (-0.9, 0.0, 0.9):                                                              # crest merlons
        block(m, (0, y), (0.36, 0.34), 4.15, 4.4, "Carving", ch=0.05)
    moss_edge(m, (2.0, -1.2, 3.02), (1, 0), 1.0, 0.4, [0.3, 0.5])
    moss_edge(m, (-1.2, 2.0, 3.02), (0, 1), 1.4, 0.45, [0.45, 0.2])
    moss_edge(m, (1.55, 1.1, 3.26), (1, 0), 0.8, 0.4, [0.25])
    moss_cap(m, -1.45, -1.45, 3.26, 0.4, 0.3)
    moss_edge(m, (2.45, 1.8, 0.25), (1, 0), 0.9, 0.5, [0.18])
    vine(m, (2.12, -1.95, 2.72), 1.7, (1, 0), "Vine", "Vine")
    vine(m, (2.12, 1.95, 2.72), 1.1, (1, 0), "Vine", "Vine")
    vine(m, (-2.27, 0.6, 2.72), 1.8, (-1, 0), "Vine", "Vine")
    vine(m, (-2.27, 1.0, 2.72), 1.1, (-1, 0), "Vine", "Vine")
    vine(m, (-0.8, 2.27, 2.72), 1.5, (0, 1), "Vine", "Vine")
    moss_edge(m, (-2.02, -0.6, 3.02), (-1, 0), 1.0, 0.4, [0.35, 0.2])
    cols = hulls("SM_Ruins_Temple_Shrine", [
        (-2.45, 2.45, -2.45, 2.45, 0.0, 0.24),
        (-2.05, 1.5, -2.05, 2.05, 0.25, 3.2),
        (1.5, 2.08, -2.05, -dw - 0.02, 0.25, 2.3),
        (1.5, 2.08, dw + 0.02, 2.05, 0.25, 2.3),
        (1.5, 2.08, -dw, dw, dh + 0.02, 2.3)])
    return [m.finish(triangulate=True)] + cols


def build_stairs():
    m = Mesh("SM_Ruins_Stairs", ["Stone", "Edge", "Moss"], seed=311)
    run, rise = STAIR_RUN, STEP_RISE
    inner = STAIR_W / 2 - 0.32                                     # half width between the cheek walls
    back = -STEP_N * run
    r = m.rnd
    for i in range(STEP_N):
        x0 = -i * run + (0.0 if i == 0 else r.uniform(-0.035, 0.035))   # worn, slightly uneven step noses
        z0, z1 = i * rise, (i + 1) * rise
        sx = x0 - back
        chamfer_box(m, ((x0 + back) / 2, r.uniform(-0.02, 0.02), (z0 + z1) / 2 + (0.0 if i == 0 else -0.02)),
                    (sx, 2 * inner + 0.04, rise + (0.0 if i == 0 else 0.04)), 0.05, "Stone",
                    jitter=0.0 if i == 0 else 0.012)
    cz0, cz1 = 0.45, TIER_H + 0.1                                  # cheek wall top line (under the coping)
    for s in (-1, 1):                                              # sloped cheek walls (alfardas) with grey coping
        y0, y1 = s * inner, s * (STAIR_W / 2)
        prof = [(0.2, 0.0), (0.2, cz0), (back + 0.6, cz1), (back, cz1), (back, 0.0)]
        hull(m, [(x, y, z) for x, z in prof for y in (y0, y1)], "Stone")
        ya, yb = y0 - s * 0.03, y1 + s * 0.05                      # coping overhangs a little on the outside
        hull(m, [(x, y, z + dz) for x, z in ((0.32, cz0 - 0.05), (back + 0.6, cz1 - 0.02)) for y in (ya, yb)
                 for dz in (0.0, 0.17)], "Edge")
        yc = (y0 + y1) / 2 + s * 0.03
        block(m, (back + 0.32, yc), (0.7, 0.42), cz1 - 0.04, cz1 + 0.16, "Edge", ch=0.05)    # flat top cap
        block(m, (0.12, yc + s * 0.02), (0.6, 0.46), 0.0, 0.74, "Stone", ch=0.06, jit=0.02)  # newel block at the foot
        block(m, (0.12, yc + s * 0.02), (0.68, 0.54), 0.74, 0.9, "Edge", ch=0.05)
        block(m, (0.43, yc + s * 0.02), (0.04, 0.26), 0.22, 0.52, "Edge", ch=0.01)          # carved plate on its face
    # moss: on the newel and the top cap, spilling down; tufts in the tread corners against the cheeks
    moss_edge(m, (0.43, -(inner + 0.2), 0.9), (1, 0), 0.4, 0.34, [0.3, 0.16])
    moss_edge(m, (back + 0.2, inner + 0.18, cz1 + 0.16), (0, 1), 0.5, 0.3, [0.5, 0.25])
    for i, s, w in ((2, -1, 0.42), (5, 1, 0.36), (6, -1, 0.3)):
        moss_edge(m, (-i * run, s * (inner - 0.2), (i + 1) * rise), (1, 0), w, 0.4, [0.14])
    moss_cap(m, -3.75, -0.55, TIER_H, 0.3, 0.26)
    # a loose fallen chip on a tread (flat top)
    obox(m, (-1.25, 0.55, 3 * rise + 0.09), (math.cos(0.5), math.sin(0.5), 0), (-math.sin(0.5), math.cos(0.5), 0),
         (0.3, 0.24, 0.18), "Stone")
    cols = hulls("SM_Ruins_Stairs", [
        [(0.0, -inner, 0.0), (0.0, inner, 0.0), (0.0, -inner, 0.26), (0.0, inner, 0.26),
         (back + 0.5, -inner, TIER_H - 0.02), (back + 0.5, inner, TIER_H - 0.02), (back, -inner, TIER_H - 0.02),
         (back, inner, TIER_H - 0.02), (back, -inner, 0.0), (back, inner, 0.0)],
        [(x, y, z) for x, z in ((0.4, 0.0), (0.4, 0.86), (back + 0.6, cz1 + 0.12), (back, cz1 + 0.12), (back, 0.0))
         for y in (-inner, -STAIR_W / 2 + 0.02)],
        [(x, y, z) for x, z in ((0.4, 0.0), (0.4, 0.86), (back + 0.6, cz1 + 0.12), (back, cz1 + 0.12), (back, 0.0))
         for y in (inner, STAIR_W / 2 - 0.02)]])
    return [m.finish(triangulate=True)] + cols


# ---- columns, arch, wall -------------------------------------------------------------------------------------------
def column_body(m, c, top_z, broken=False):
    """Plinth and banded 8-sided shaft up to top_z (a flat, slightly tilted break when broken)."""
    block(m, c, (1.0, 1.0), 0.0, 0.18, "Stone", ch=0.08, jit=0.02)
    block(m, c, (0.86, 0.86), 0.18, 0.42, "Band", ch=0.1)
    z = 0.42
    bands = [0.95, 2.05, 3.1]
    r = 0.36
    segs = [0.42] + [b for b in bands if b < top_z - 0.15] + [top_z]
    for k, (z0, z1) in enumerate(zip(segs, segs[1:])):
        r0 = 0.36 - 0.012 * k
        r1 = 0.36 - 0.012 * (k + 1)
        if broken and z1 == top_z:
            a = add_ring(m, poly_ring(8, r0, r0, z0, 22.5, m.rnd, 0.015))
            b = add_ring(m, [(c[0] + x, c[1] + y, z1 + 0.18 * x) for x, y, _ in poly_ring(8, r1, r1, 0, 22.5)])
            for v in a:
                v.co.x += c[0]
                v.co.y += c[1]
            bridge(m, a, b, "Stone")
            cap(m, a, "Stone", up=False)
            cap(m, b, "Stone")
        else:
            cyl(m, c, r0, r1, z0, z1, "Stone", jit=0.012)
        if z1 != top_z:
            cyl(m, c, r1 + 0.06, r1 + 0.06, z1 - 0.09, z1 + 0.09, "Band", turn=0)
    return r


def build_column_a():
    m = Mesh("SM_Ruins_Column_A", ["Stone", "Band", "Moss", "Vine"], seed=313)
    column_body(m, (0, 0), 3.4)
    cyl(m, (0, 0), 0.34, 0.5, 3.4, 3.62, "Band", turn=0)                      # flared capital
    block(m, (0, 0), (1.0, 1.0), 3.62, 3.98, "Stone", ch=0.08, jit=0.015)     # abacus
    obox(m, (0.36, 0, 2.5), (1, 0, 0), (0, 1, 0), (0.08, 0.3, 0.5), "Band")    # glyph plate on the shaft
    moss_edge(m, (0.45, 0.15, 3.98), (1, 0), 0.6, 0.5, [0.25, 0.45])
    moss_edge(m, (-0.2, 0.45, 3.98), (0, 1), 0.5, 0.35, [0.3])
    moss_cap(m, 0.3, -0.3, 0.42, 0.25, 0.2)
    moss_cap(m, -0.45, 0.2, 0.18, 0.2, 0.3)
    vine(m, (0.38, -0.3, 3.62), 1.8, (1, -0.4), "Vine", "Vine", sway=0.06)
    cols = hulls("SM_Ruins_Column_A", [(-0.48, 0.48, -0.48, 0.48, 0.0, 0.42),
                                       [(x, y, z) for x, y, _ in poly_ring(8, 0.4, 0.4, 0, 22.5) for z in (0.4, 3.62)]
                                       + box_pts(-0.47, 0.47, -0.47, 0.47, 3.62, 3.96)])
    return [m.finish(triangulate=True)] + cols


def build_column_broken():
    m = Mesh("SM_Ruins_Column_Broken", ["Stone", "Band", "Moss"], seed=317)
    cx = -0.45
    column_body(m, (cx, 0), 1.8, broken=True)
    # fallen drum lying along Y with the band ring on it
    dc = Vector((0.72, 0.05, 0.34))
    rot = Matrix.Rotation(math.radians(12), 3, "Z")
    rings = []
    for y in (-0.42, 0.42):
        ring = [rot @ Vector((0.34 * math.cos(math.radians(22.5 + 45 * i)) + 0.0, y,
                              0.34 * math.sin(math.radians(22.5 + 45 * i)))) + dc for i in range(8)]
        rings.append(add_ring(m, ring))
    bridge(m, rings[0], rings[1], "Stone")
    cap(m, rings[0], "Stone", up=False)
    cap(m, rings[1], "Stone")
    ring = [rot @ Vector((0.38 * math.cos(math.radians(22.5 + 45 * i)), y, 0.38 * math.sin(math.radians(22.5 + 45 * i)))) + dc
            for y in (-0.3, -0.12) for i in range(8)]
    a, b = add_ring(m, ring[:8]), add_ring(m, ring[8:])
    bridge(m, a, b, "Band")
    cap(m, a, "Band", up=False)
    cap(m, b, "Band")
    for p, s in (((0.2, -0.5, 0.0), 0.2), ((1.1, 0.6, 0.0), 0.17), ((0.15, 0.55, 0.0), 0.14)):   # chips, flat on top
        hull(m, [(p[0] + s * math.cos(a) * m.rnd.uniform(0.8, 1.2), p[1] + s * math.sin(a) * m.rnd.uniform(0.8, 1.2), z)
                 for a in (0.3, 1.9, 3.4, 4.9) for z in (0.0, s * 0.9)], "Stone")
    moss_cap(m, cx - 0.04, 0.0, 1.8 - 0.18 * 0.05, 0.28, 0.26)
    moss_edge(m, (cx - 0.33, 0.1, 1.74), (-1, 0), 0.4, 0.2, [0.3, 0.5])
    moss_cap(m, 0.72, 0.1, 0.68, 0.22, 0.32, rot=0.2)
    moss_cap(m, cx + 0.4, -0.35, 0.18, 0.22, 0.2)
    cols = hulls("SM_Ruins_Column_Broken", [
        box_pts(cx - 0.48, cx + 0.48, -0.48, 0.48, 0.0, 0.42)
        + [(cx + x, y, z) for x, y, _ in poly_ring(8, 0.36, 0.36, 0, 22.5) for z in (1.6,)],
        [rot @ Vector((x, y, z)) + dc for x in (-0.32, 0.32) for y in (-0.4, 0.4) for z in (-0.33, 0.32)]])
    return [m.finish(triangulate=True)] + cols


def build_arch():
    m = Mesh("SM_Ruins_Arch", ["Stone", "Band", "Moss", "Vine"], seed=331)
    half = 1.2                                 # half the opening at the ground
    outer = 2.5
    d = 1.2
    band_z = 3.3
    tops = {}
    for s in (-1, 1):
        # pillar: three courses of big blocks, the outer face leaning in a little
        z = 0.0
        for k, h in enumerate((1.15, 1.05, 1.1)):
            o = outer - 0.06 * k
            yc = s * (half + o) / 2
            block(m, (m.rnd.uniform(-0.06, 0.06), yc + s * m.rnd.uniform(-0.03, 0.03)),
                  (d - 0.08 * (k % 2), o - half), z, z + h, "Stone", ch=0.1, jit=0.03)
            z += h
        # grey carved string course where the corbelling starts
        block(m, (0, s * (half - 0.05 + outer - 0.1) / 2), (d + 0.12, outer - half - 0.05), band_z - 0.02,
              band_z + 0.2, "Band", ch=0.05)
        z = band_z + 0.2
        # corbels stepping in toward the gap AND in from the outside: a stepped roof line (Mayan corbel arch).
        # The right side has lost its top course (the keystone gap).
        steps = 3 if s < 0 else 2
        for k in range(steps):
            y_in = half - 0.38 * (k + 1)
            y_out = outer - 0.12 - 0.34 * k
            h = 0.46
            block(m, (m.rnd.uniform(-0.03, 0.03), s * (y_in + y_out) / 2), (d - 0.05 * k, y_out - y_in), z, z + h,
                  "Stone", ch=0.08, jit=0.02)
            z += h
        tops[s] = (z, half - 0.38 * steps, outer - 0.12 - 0.34 * (steps - 1))
    zt, yi, yo = tops[-1]
    moss_edge(m, (0.0, -yi, zt), (0, 1), 0.7, 0.7, [0.45, 0.25])
    moss_cap(m, 0.05, -(yi + yo) / 2 - 0.15, zt, 0.42, 0.4)
    zt, yi, yo = tops[1]
    moss_cap(m, 0.0, (yi + yo) / 2 + 0.1, zt, 0.4, 0.45)
    moss_edge(m, (0.62, (yi + yo) / 2, zt), (1, 0), 0.8, 0.4, [0.3])
    moss_edge(m, (-0.66, -1.85, band_z + 0.2), (-1, 0), 0.6, 0.3, [0.35])     # moss on the string course ledge
    # a fallen block from the missing course at the foot, flat top
    obox(m, (0.9, 0.35, 0.2), (math.cos(0.4), math.sin(0.4), 0), (-math.sin(0.4), math.cos(0.4), 0), (0.9, 0.55, 0.4),
         "Stone")
    moss_cap(m, 0.9, 0.35, 0.4, 0.25, 0.2)
    ztl = tops[-1][0]
    vine(m, (0.6, -0.3, ztl), ztl - 2.4, (1, 0), "Vine", "Vine", sway=0.1)
    vine(m, (0.6, -0.05, ztl), 1.3, (1, 0), "Vine", "Vine", sway=0.08)
    vine(m, (0.62, 0.75, tops[1][0]), 1.6, (1, 0), "Vine", "Vine", sway=0.1)
    vine(m, (-0.62, -1.3, ztl), 1.9, (-1, 0), "Vine", "Vine")
    cols = []
    for s in (-1, 1):
        zt, yi, yo = tops[s]
        pts = box_pts(-d / 2 + 0.04, d / 2 - 0.04, s * (half + 0.02), s * (outer - 0.03), 0.0, band_z + 0.18)
        pts += [(x, s * y, zt - 0.03) for x in (-d / 2 + 0.06, d / 2 - 0.06) for y in (yi + 0.02, yo - 0.02)]
        cols.append(pts)
    return [m.finish(triangulate=True)] + hulls("SM_Ruins_Arch", cols)


WALL_PROFILE = [(-2.0, 0.0), (2.0, 0.0), (2.0, 1.85), (1.15, 1.85), (1.15, 2.45), (0.25, 2.45), (0.25, 3.0),
                (-0.95, 3.0), (-0.95, 2.55), (-1.5, 2.55), (-1.5, 2.15), (-2.0, 2.15)]


def build_wall():
    m = Mesh("SM_Ruins_Wall", ["Stone", "Block", "Moss", "Vine"], seed=337)
    T = 0.92
    prof = [(y + m.rnd.uniform(-0.03, 0.03) if abs(y) < 1.99 else y, z) for y, z in WALL_PROFILE]
    extrude_yz(m, prof, -T / 2, T / 2, "Stone")
    # proud ashlar blocks on both faces, in courses
    for sx in (-1, 1):
        for row, z in enumerate((0.35, 0.95, 1.55)):
            y = -1.95 + (0.45 if row % 2 else 0.0)
            while y < 1.8:
                w = m.rnd.uniform(0.75, 1.05)
                if m.rnd.random() < 0.55 and y + w < 1.98:
                    chamfer_box(m, (sx * (T / 2 + 0.03), y + w / 2, z), (0.08, w - 0.08, 0.5), 0.03, "Block",
                                jitter=0.012)
                y += w
    # loose capstones on the steps, flat on top
    for y0, y1, z in ((1.2, 1.95, 1.85), (-0.85, 0.15, 3.0), (-1.45, -1.0, 2.55)):
        chamfer_box(m, (m.rnd.uniform(-0.05, 0.05), (y0 + y1) / 2, z + 0.11), (T + 0.06, y1 - y0, 0.22), 0.04, "Block")
    moss_edge(m, (0.47, 0.7, 2.45), (1, 0), 0.8, 0.6, [0.4, 0.7])
    moss_edge(m, (-0.47, -0.4, 3.22), (-1, 0), 0.9, 0.5, [0.35, 0.6])
    moss_cap(m, 0.1, -1.75, 2.15, 0.35, 0.22)
    moss_edge(m, (0.47, 1.55, 2.07), (1, 0), 0.6, 0.4, [0.3])
    moss_cap(m, 0.7, -0.6, 0.02, 0.55, 0.35)
    moss_cap(m, -0.65, 1.2, 0.02, 0.5, 0.3)
    vine(m, (0.5, -0.55, 3.22), 2.2, (1, 0), "Vine", "Vine", sway=0.1)
    vine(m, (0.5, 0.0, 3.0), 1.3, (1, 0), "Vine", "Vine", sway=0.08)
    vine(m, (-0.5, 0.6, 2.45), 1.7, (-1, 0), "Vine", "Vine")
    # a fallen block at the foot
    obox(m, (0.95, -1.3, 0.22), (math.cos(0.3), math.sin(0.3), 0), (-math.sin(0.3), math.cos(0.3), 0),
         (0.55, 0.8, 0.44), "Block")
    t = T / 2 - 0.02
    cols = hulls("SM_Ruins_Wall", [
        (-t, t, -1.98, -0.95, 0.0, 2.15),
        (-t, t, -0.95, 0.25, 0.0, 3.0),
        (-t, t, 0.25, 1.15, 0.0, 2.45),
        (-t, t, 1.15, 1.98, 0.0, 1.85)])
    return [m.finish(triangulate=True)] + cols


# ---- idol, altar, floor, statues ----------------------------------------------------------------------------------
def build_idol():
    m = Mesh("SM_Ruins_IdolHead", ["Stone", "Carving", "Eye", "Moss"], seed=341)
    fx = 1.3                                                    # front face x
    # head: chunky, cheeks bulging, narrowing to the crown
    pts = []
    for z, hw, hd, c in ((0.0, 1.3, 1.4, 0.45), (1.1, 1.38, 1.5, 0.55), (2.1, 1.3, 1.4, 0.5), (2.55, 1.12, 1.24, 0.5)):
        pts += [(x, y, z) for x, y in oct_pts(0, 0, hw, hd, c, m.rnd, 0.03)]
    hull(m, pts, "Stone")
    # helmet: a carved band and a domed cap, a fan crest on the forehead
    block(m, (0, 0), (2.72, 2.92), 2.08, 2.5, "Carving", size1=(2.56, 2.8), ch=0.55)
    hull(m, [(x, y, z) for z, hw, hd, c in ((2.5, 1.22, 1.34, 0.5), (2.85, 1.05, 1.15, 0.5), (3.1, 0.6, 0.7, 0.3))
             for x, y in oct_pts(-0.05, 0, hw, hd, c)], "Stone")
    hull(m, [(1.25, -0.7, 2.2), (1.25, 0.7, 2.2), (1.02, -0.95, 3.25), (1.02, 0.95, 3.25), (0.82, -0.75, 3.5),
             (0.82, 0.75, 3.5), (0.75, -0.6, 2.3), (0.75, 0.6, 2.3)], "Carving")
    hull(m, [(1.2, -0.22, 2.62), (1.2, 0.22, 2.62), (1.12, -0.25, 3.1), (1.12, 0.25, 3.1), (0.95, 0, 2.6),
             (0.9, 0, 3.15)], "Eye")
    # heavy brow
    hull(m, [(fx - 0.05, y, z) for y in (-1.2, 1.2) for z in (1.85, 2.12)] + [(fx + 0.22, y, z) for y in (-1.05, 1.05)
                                                                              for z in (1.92, 2.06)], "Stone")
    # eye sockets with glowing slits
    for s in (-1, 1):
        obox(m, (fx + 0.02, s * 0.56, 1.6), (1, 0, 0), (0, 1, 0), (0.16, 0.8, 0.44), "Carving")
        hull(m, [(fx + 0.08, s * 0.56 + dy, 1.6 + dz) for dy in (-0.3, 0.3) for dz in (-0.06, 0.08)]
             + [(fx + 0.16, s * 0.56 + dy, 1.61 + dz) for dy in (-0.24, 0.24) for dz in (-0.04, 0.06)], "Eye")
    # nose: a broad wedge with flared nostrils
    hull(m, [(fx, -0.36, 0.95), (fx, 0.36, 0.95), (fx, -0.14, 1.8), (fx, 0.14, 1.8), (fx + 0.45, -0.42, 0.98),
             (fx + 0.45, 0.42, 0.98), (fx + 0.4, -0.22, 1.22), (fx + 0.4, 0.22, 1.22), (fx + 0.2, -0.13, 1.72),
             (fx + 0.2, 0.13, 1.72)], "Stone")
    # mouth: dark slot between thick lips
    obox(m, (fx + 0.02, 0, 0.6), (1, 0, 0), (0, 1, 0), (0.16, 1.1, 0.22), "Carving")
    hull(m, [(fx - 0.05, y, z) for y in (-0.62, 0.62) for z in (0.7, 0.86)] + [(fx + 0.22, y, z) for y in (-0.5, 0.5)
                                                                              for z in (0.73, 0.83)], "Stone")
    hull(m, [(fx - 0.05, y, z) for y in (-0.52, 0.52) for z in (0.3, 0.5)] + [(fx + 0.18, y, z) for y in (-0.42, 0.42)
                                                                             for z in (0.34, 0.48)], "Stone")
    # ear spools
    for s in (-1, 1):
        for r0, y0, y1, slot in ((0.44, 1.38, 1.62, "Carving"), (0.22, 1.55, 1.68, "Stone")):
            ring = [(0.05 + r0 * math.cos(2 * math.pi * i / 10), s * y0, 1.45 + r0 * math.sin(2 * math.pi * i / 10))
                    for i in range(10)]
            a = add_ring(m, ring)
            b = add_ring(m, [(x, s * y1, z) for x, _, z in ring])
            bridge(m, a, b, slot)
            cap(m, a, slot)
            cap(m, b, slot)
    # moss over the crown and an earth-and-moss mound round the sunk chin
    moss_cap(m, -0.35, -0.2, 3.08, 0.6, 0.7)
    moss_edge(m, (-0.95, 0.5, 2.9), (-1, 0), 0.8, 0.35, [0.5, 0.8])
    moss_edge(m, (0.3, -1.1, 2.88), (0, -1), 0.6, 0.3, [0.35, 0.6])
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.2
        x, y = 1.45 * math.cos(a), 1.55 * math.sin(a)
        if x > 1.0 and abs(y) < 0.7:
            continue                                            # keep the mouth clear
        hull(m, blob(m.rnd, (x, y, 0.0), (0.55, 0.55, 0.3), n=12, rough=0.1, zmin=0.0), "Moss")
    cols = hulls("SM_Ruins_IdolHead", [[(x, y, 0.0) for x, y in oct_pts(0, 0, 1.3, 1.4, 0.45)]
                                       + [(x, y, 1.1) for x, y in oct_pts(0, 0, 1.35, 1.45, 0.55)]
                                       + [(x, y, 3.0) for x, y in oct_pts(0, 0, 1.0, 1.1, 0.5)]
                                       + [(fx + 0.4, -0.35, 1.0), (fx + 0.4, 0.35, 1.0)]])
    return [m.finish(triangulate=True)] + cols


def build_altar():
    m = Mesh("SM_Ruins_Altar", ["Stone", "Gem", "Gold"], seed=347)
    block(m, (0, 0), (1.25, 2.1), 0.0, 0.14, "Stone", ch=0.08, jit=0.02)
    block(m, (0, 0), (0.95, 1.8), 0.14, 0.72, "Stone", size1=(0.9, 1.74), ch=0.1, jit=0.02)
    for s in (-1, 1):                                                       # carved relief on the front and back
        for y in (-0.5, 0.0, 0.5):
            chamfer_box(m, (s * 0.47, y, 0.43), (0.06, 0.32, 0.34), 0.02, "Stone")
    block(m, (0, 0), (1.22, 2.06), 0.72, 0.9, "Stone", ch=0.08, jit=0.015)
    # gold bowl with a gem
    loft_bowl = [(0.22, 0.9), (0.3, 0.98), (0.42, 1.12), (0.36, 1.12), (0.26, 1.05)]
    rings = [add_ring(m, [(r * math.cos(2 * math.pi * i / 10), r * math.sin(2 * math.pi * i / 10), z)
                          for i in range(10)]) for r, z in loft_bowl]
    cap(m, rings[0], "Gold", up=False)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Gold")
    cap(m, rings[-1], "Gold")
    gem = [(0, 0, 1.42)] + [(0.17 * math.cos(2 * math.pi * i / 6 + 0.3), 0.17 * math.sin(2 * math.pi * i / 6 + 0.3),
                             1.17 + 0.03 * (i % 2)) for i in range(6)] + [(0, 0, 1.0)]
    hull(m, gem, "Gem")
    for s in (-1, 1):                                                       # small gold studs on the slab ends
        chamfer_box(m, (0.55, s * 0.85, 0.81), (0.14, 0.14, 0.12), 0.03, "Gold")
    return [m.finish(triangulate=True), collision_box("SM_Ruins_Altar", (1.2, 2.04, 0.9), (0, 0, 0.45))]


def build_floor_tile():
    m = Mesh("SM_Ruins_FloorTile", ["Stone", "Groove"], seed=353)
    S = 4.0
    block(m, (0, 0), (S - 0.04, S - 0.04), -0.2, 0.0, "Stone", size1=(S, S), ch=0.18, jit=0.025)
    g, z0, z1 = 0.13, -0.01, 0.012

    def strip(x0, y0, x1, y1):
        xa, xb = min(x0, x1) - g / 2, max(x0, x1) + g / 2
        ya, yb = min(y0, y1) - g / 2, max(y0, y1) + g / 2
        prism_pts = [(xb, ya), (xb, yb), (xa, yb), (xa, ya)]
        a = add_ring(m, [(x, y, z0) for x, y in prism_pts])
        b = add_ring(m, [(x, y, z1) for x, y in prism_pts])
        bridge(m, a, b, "Groove")
        cap(m, b, "Groove")
    # border frame
    e = S / 2 - 0.3
    strip(-e, -e, e, -e)
    strip(e, -e, e, e)
    strip(e, e, -e, e)
    strip(-e, e, -e, -e)
    # square spiral in the middle (Mayan step fret)
    x, y = 0.0, 0.0
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    step = 0.3
    for k in range(9):
        L = step * (k // 2 + 1)
        dx, dy = dirs[k % 4]
        nx, ny = x + dx * L, y + dy * L
        strip(x, y, nx, ny)
        x, y = nx, ny
    # corner fret hooks
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (e - 0.45), sy * (e - 0.45)
            strip(cx, cy, cx - sx * 0.3, cy)
            strip(cx, cy, cx, cy - sy * 0.3)
    return [m.finish(), collision_box("SM_Ruins_FloorTile", (S - 0.02, S - 0.02, 0.2), (0, 0, -0.1))]


def build_frog():
    m = Mesh("SM_Ruins_Statue_Frog", ["Stone", "Plinth", "Moss", "Gem", "Carving"], seed=359)
    block(m, (0, 0), (1.5, 1.5), 0.0, 0.2, "Plinth", ch=0.1, jit=0.02)
    block(m, (0, 0), (1.22, 1.22), 0.2, 0.72, "Plinth", size1=(1.16, 1.16), ch=0.1, jit=0.02)
    block(m, (0, 0), (1.38, 1.38), 0.72, 0.88, "Plinth", ch=0.08)
    t = 0.88
    # body: a squat faceted dome with a broad head pushed forward
    hull(m, blob(m.rnd, (-0.1, 0, t + 0.12), (0.56, 0.56, 0.6), n=22, rough=0.02, zmin=t), "Stone")
    hull(m, blob(m.rnd, (0.28, 0, t + 0.42), (0.34, 0.5, 0.32), n=18, rough=0.02, zmin=t + 0.2), "Stone")
    # wide mouth line round the snout
    hull(m, [(0.62, -0.3, t + 0.33), (0.62, 0.3, t + 0.33), (0.63, -0.26, t + 0.38), (0.63, 0.26, t + 0.38),
             (0.4, -0.5, t + 0.33), (0.4, 0.5, t + 0.33), (0.41, -0.5, t + 0.37), (0.41, 0.5, t + 0.37)], "Carving")
    for s in (-1, 1):
        # eye bulbs on top of the head with gem eyes looking forward and out
        hull(m, blob(m.rnd, (0.3, s * 0.3, t + 0.72), (0.2, 0.2, 0.19), n=16, rough=0.02), "Stone")
        hull(m, blob(m.rnd, (0.45, s * 0.34, t + 0.76), (0.08, 0.12, 0.12), n=12, rough=0.02), "Gem")
        # haunches: big folded back legs
        hull(m, [(-0.5, s * 0.42, t), (0.12, s * 0.5, t), (-0.42, s * 0.66, t), (0.08, s * 0.68, t),
                 (-0.32, s * 0.5, t + 0.42), (-0.12, s * 0.6, t + 0.34), (-0.45, s * 0.6, t + 0.2)], "Stone")
        hull(m, [(0.02, s * 0.56, t), (0.34, s * 0.6, t), (0.02, s * 0.72, t), (0.3, s * 0.74, t),
                 (0.08, s * 0.65, t + 0.08)], "Stone")                                                # back foot
        # stout front legs
        hull(m, [(0.32, s * 0.3, t + 0.32), (0.44, s * 0.32, t + 0.3), (0.38, s * 0.42, t + 0.36),
                 (0.42, s * 0.36, t), (0.56, s * 0.38, t), (0.48, s * 0.5, t)], "Stone")
        hull(m, [(0.42, s * 0.3, t), (0.42, s * 0.56, t), (0.7, s * 0.32, t), (0.7, s * 0.6, t),
                 (0.52, s * 0.44, t + 0.09)], "Stone")                                                 # front foot
    moss_cap(m, -0.25, 0.06, t + 0.6, 0.24, 0.22)
    moss_edge(m, (0.64, 0.5, t), (1, 0), 0.3, 0.16, [0.14])
    moss_edge(m, (-0.3, -0.66, t), (0, -1), 0.35, 0.16, [0.2, 0.1])
    moss_cap(m, -0.76, 0.4, 0.2, 0.3, 0.18, rot=1.5)
    cols = hulls("SM_Ruins_Statue_Frog", [(-0.68, 0.68, -0.68, 0.68, 0.0, t),
                                          [(x, y, t) for x in (-0.5, 0.62) for y in (-0.62, 0.62)]
                                          + [(-0.05, 0, t + 0.64), (0.3, -0.4, t + 0.86), (0.3, 0.4, t + 0.86),
                                             (0.56, 0, t + 0.5)]])
    return [m.finish(triangulate=True)] + cols


def build_stele():
    m = Mesh("SM_Ruins_Stele", ["Stone", "Carving", "Moss"], seed=367)
    block(m, (0, 0), (0.8, 1.4), 0.0, 0.22, "Stone", ch=0.08, jit=0.02)
    block(m, (0, 0), (0.48, 1.12), 0.22, 2.4, "Stone", size1=(0.42, 1.04), ch=0.06, jit=0.015)
    hull(m, [(x, y, z) for x in (-0.21, 0.21) for y, z in ((-0.52, 2.4), (0.52, 2.4), (-0.35, 2.62), (0.35, 2.62),
                                                          (0.0, 2.7))], "Stone")
    for s in (-1, 1):
        chamfer_box(m, (s * 0.23, 0, 1.4), (0.04, 0.86, 1.8), 0.01, "Carving")     # inset glyph panel
        for z in (0.75, 1.2, 1.65, 2.1):
            for y in (-0.2, 0.2):
                chamfer_box(m, (s * 0.255, y, z), (0.05, 0.3, 0.3), 0.04, "Stone")
    moss_edge(m, (0.0, 0.4, 2.55), (0, 1), 0.42, 0.25, [0.4])
    moss_cap(m, 0.32, 0.4, 0.22, 0.12, 0.25)
    cols = collision_hulls("SM_Ruins_Stele", [box_pts(-0.38, 0.38, -0.68, 0.68, 0.0, 0.2)
                                              + box_pts(-0.2, 0.2, -0.5, 0.5, 2.4, 2.4)])
    return [m.finish(triangulate=True)] + cols


def build_rubble():
    m = Mesh("SM_Ruins_Rubble", ["Stone", "Band", "Moss"], seed=373)
    blocks = [((0.0, 0.0), (1.2, 0.9, 0.75), 0.1, "Stone"), ((0.2, -0.95), (0.9, 0.8, 0.45), -0.25, "Band"),
              ((-0.95, 0.4), (0.8, 1.0, 0.4), 0.3, "Stone"), ((0.95, 0.55), (0.7, 0.9, 0.3), -0.15, "Stone"),
              ((-0.1, 0.15), (0.8, 0.6, 0.4), 0.5, "Stone")]
    zs = [0.0, 0.0, 0.0, 0.0, 0.75]
    cols = []
    for ((x, y), (sx, sy, sz), a, slot), z0 in zip(blocks, zs):
        pts0 = [Vector((px, py, 0)) for px, py in oct_pts(0, 0, sx / 2, sy / 2, 0.06, m.rnd, 0.02)]
        R = Matrix.Rotation(a, 3, "Z")
        lo = add_ring(m, [R @ p + Vector((x, y, z0)) for p in pts0])
        hi = add_ring(m, [R @ p + Vector((x, y, z0 + sz)) for p in pts0])
        bridge(m, lo, hi, slot)
        cap(m, lo, slot, up=False)
        cap(m, hi, slot)
        if len(cols) < 4:
            cols.append([R @ Vector((px, py, 0)) + Vector((x, y, zz)) for px in (-sx / 2 + 0.03, sx / 2 - 0.03)
                         for py in (-sy / 2 + 0.03, sy / 2 - 0.03) for zz in (z0, z0 + sz - 0.01)])
    for p, s in (((0.95, -0.55, 0.0), 0.2), ((-0.55, -0.6, 0.0), 0.22), ((-1.4, -0.35, 0.0), 0.17)):   # flat chips
        hull(m, [(p[0] + s * math.cos(a) * m.rnd.uniform(0.8, 1.2), p[1] + s * math.sin(a) * m.rnd.uniform(0.8, 1.2), z)
                 for a in (0.3, 1.9, 3.4, 4.9) for z in (0.0, s * 0.9)], "Stone")
    # carved glyph strip on the front of the big block
    R = Matrix.Rotation(0.1, 3, "Z")
    for y in (-0.3, 0.0, 0.3):
        c = R @ Vector((0.6, y, 0.0)) + Vector((0, 0, 0.45))
        obox(m, c, R @ Vector((1, 0, 0)), R @ Vector((0, 1, 0)), (0.08, 0.2, 0.2), "Band")
    moss_cap(m, -0.1, 0.15, 1.15, 0.25, 0.2)
    moss_edge(m, (-1.3, 0.5, 0.4), (-1, 0), 0.6, 0.35, [0.25])
    moss_cap(m, 0.3, -1.1, 0.45, 0.25, 0.2)
    # the top block's hull reaches the full stack height
    cols[0] = cols[0] + [Vector((x, y, 1.14)) for x in (-0.4, 0.3) for y in (-0.1, 0.4)]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Ruins_Rubble", cols)


# ---- plants ---------------------------------------------------------------------------------------------------------
def fin(m, ang, r0, r1, h0, t0, t1, slot, wig=0.25, n=6):
    """Buttress root: a thin blade from the trunk (r0, height h0) curving down to the ground at r1."""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    q = Vector((-d.y, d.x, 0))
    z = Vector((0, 0, 1))
    rings = []
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t
        h = h0 * (1 - t) ** 1.8 + 0.1 * (1 - t) + 0.06
        th = t0 + (t1 - t0) * t
        c = d * r + q * (wig * math.sin(t * math.pi))
        rings.append(add_ring(m, [c + q * th / 2 - z * 0.2, c + q * th * 0.22 + z * h, c - q * th * 0.22 + z * h,
                                  c - q * th / 2 - z * 0.2]))
    cap(m, rings[0], slot, up=False)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, slot)
    cap(m, rings[-1], slot)
    return d, q


def build_jungle_tree():
    m = Mesh("SM_Ruins_JungleTree", ["Trunk", "Root", "Leaf", "LeafTop"], seed=379)
    r = m.rnd
    H = TREE_H
    limb(m, [(0, 0, -0.2), (0.05, 0.0, 3.5), (-0.08, 0.1, 7.0), (0.1, 0.0, H)], [1.4, 1.08, 0.9, 0.78], "Trunk", n=8)
    fins = []
    for k in range(6):
        a = 2 * math.pi * k / 6 + r.uniform(-0.2, 0.2)
        big = k % 2 == 0
        r1 = r.uniform(4.2, 4.9) if big else r.uniform(2.8, 3.4)
        h0 = r.uniform(4.6, 5.4) if big else r.uniform(3.0, 3.6)
        fin(m, a, 0.6, r1, h0, 1.05, 0.34, "Root", wig=r.uniform(-0.45, 0.45))
        fins.append((a, r1, h0, big))
    # branches spreading out wide and flat under the canopy
    tips = []
    for k in range(6):
        a = 2 * math.pi * k / 6 + r.uniform(-0.25, 0.25)
        d = Vector((math.cos(a), math.sin(a), 0))
        L = r.uniform(3.4, 4.2)
        tip = d * L + Vector((0, 0, H + r.uniform(1.4, 1.8)))
        mid = d * L * 0.45 + Vector((0, 0, H + 0.2))
        limb(m, [Vector((0.1, 0, H - 2.4)) + d * 0.3, mid, tip], [0.5, 0.32, 0.16], "Trunk", n=6)
        tips.append(tip)
    # flat umbrella canopy: wide thin pads in a ring round a big central one, dark thin under-layer
    for t in tips:
        lump(m, (t.x * 1.15, t.y * 1.15, H + 2.3 + r.uniform(-0.12, 0.15)), (2.9, 2.6, 0.5), "LeafTop", under="Leaf",
             flat=0.35)
    lump(m, (0.2, 0, H + 2.6), (3.6, 3.5, 0.6), "LeafTop", under="Leaf", flat=0.35)
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.4
        lump(m, (2.8 * math.cos(a), 2.8 * math.sin(a), H + 1.95), (2.8, 2.8, 0.35), "Leaf", flat=0.5)
    cols = collision_hulls("SM_Ruins_JungleTree", [
        [(x, y, 0.0) for x, y, _ in poly_ring(8, 1.05, 1.05, 0, 22.5)]
        + [(x, y, H) for x, y, _ in poly_ring(8, 0.5, 0.5, 0, 22.5)]])
    big = sorted(fins, key=lambda f: -f[1])[:3]
    for i, (a, r1, h0, _) in enumerate(big):
        d = Vector((math.cos(a), math.sin(a), 0))
        q = Vector((-d.y, d.x, 0))
        pts = [d * 0.5 + q * 0.2, d * 0.5 - q * 0.2, d * 0.5 + q * 0.12 + Vector((0, 0, h0 * 0.85)),
               d * 0.5 - q * 0.12 + Vector((0, 0, h0 * 0.85)), d * (r1 * 0.75) + q * 0.12, d * (r1 * 0.75) - q * 0.12,
               d * (r1 * 0.4) + Vector((0, 0, h0 * 0.25))]
        cols += collision_hulls("SM_Ruins_JungleTree_R%d" % i, [pts])
    for i, o in enumerate(cols):                                   # one name sequence for UE
        o.name = "UCX_SM_Ruins_JungleTree_%02d" % (i + 1)
        o.data.name = o.name
    return [m.finish()] + cols


def paddle(m, base, ang, length, width, lift, droop, slot, rib_slot):
    """Broad banana leaf: a short stalk then a long paddle blade with a folded midrib, arching up then down."""
    ca, sa = math.cos(ang), math.sin(ang)
    d = Vector((ca, sa, 0))
    side = Vector((-sa, ca, 0))
    n = 6
    rows = []
    for i in range(n + 1):
        t = i / n
        rr = length * t
        z = base[2] + lift * math.sin(t * math.pi * 0.7) - droop * t * t
        c = Vector(base) + d * rr + Vector((0, 0, z - base[2]))
        w = 0.0 if t < 0.15 else width * (math.sin(math.pi * (t - 0.15) / 0.85) ** 0.55 if t < 0.999 else 0.0)
        w = max(w, 0.03)
        fold = 0.06 * w / max(width, 0.01)
        rows.append([m.bm.verts.new(c + side * w - Vector((0, 0, fold))), m.bm.verts.new(c + Vector((0, 0, 0.03))),
                     m.bm.verts.new(c - side * w - Vector((0, 0, fold))), m.bm.verts.new(c - Vector((0, 0, 0.03)))])
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        sl = rib_slot if i == 0 else slot
        for k in range(4):
            m.face([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]], sl)
    m.face(rows[-1][::-1], slot)
    m.face(rows[0], rib_slot)


def build_banana():
    m = Mesh("SM_Ruins_BananaPlant", ["Stem", "Leaf", "Fruit", "Bud"], seed=383)
    r = m.rnd
    limb(m, [(0, 0, -0.1), (0.02, 0, 0.8), (0.0, 0.02, 1.6)], [0.2, 0.16, 0.12], "Stem", n=6)
    cnt = 8
    for k in range(cnt):
        a = 2 * math.pi * k / cnt + r.uniform(-0.2, 0.2)
        up = k % 2 == 0
        paddle(m, (0.08 * math.cos(a), 0.08 * math.sin(a), 1.5 + (0.15 if up else 0.0)), a,
               r.uniform(1.25, 1.55), r.uniform(0.26, 0.32), r.uniform(0.9, 1.25) if up else r.uniform(0.55, 0.8),
               r.uniform(0.9, 1.4), "Leaf", "Stem")
    # hanging bunch on a curved stalk toward +X
    stalk = [Vector((0.05, 0, 1.55)), Vector((0.4, 0.05, 1.6)), Vector((0.6, 0.05, 1.3)), Vector((0.62, 0.05, 0.75))]
    limb(m, stalk, [0.05, 0.045, 0.04, 0.035], "Stem", n=5)
    for tier, z in enumerate((1.35, 1.17, 0.99)):
        for k in range(6):
            a = 2 * math.pi * k / 6 + tier * 0.5
            o = Vector((0.61 + 0.08 * math.cos(a), 0.05 + 0.08 * math.sin(a), z))
            tip = o + Vector((0.1 * math.cos(a), 0.1 * math.sin(a), 0.17))
            hull(m, [o + Vector((0.05, 0, 0)), o - Vector((0.05, 0, 0)), o + Vector((0, 0.05, 0)),
                     o - Vector((0, 0.05, 0)), (o + tip) / 2 + Vector((0.07 * math.cos(a), 0.07 * math.sin(a), 0)),
                     (o + tip) / 2 - Vector((0.02 * math.cos(a), 0.02 * math.sin(a), 0)), tip], "Fruit")
    hull(m, blob(r, (0.62, 0.05, 0.62), (0.08, 0.08, 0.16), n=8, rough=0.05), "Bud")
    for k in range(3):                                           # little sucker shoot at the foot
        a = 2 * math.pi * k / 3 + 1.0
        paddle(m, (0.3, -0.25, 0.25), a, 0.45, 0.1, 0.35, 0.2, "Leaf", "Stem")
    limb(m, [(0.3, -0.25, -0.05), (0.3, -0.25, 0.3)], [0.07, 0.05], "Stem", n=5)
    return [m.finish()]


def build_vine_drape():
    m = Mesh("SM_Ruins_VineDrape", ["Vine", "Leaf", "Flower"], seed=389)
    r = m.rnd
    # top tangle along Y: a thick runner buried in leafy clumps
    limb(m, [(0.1, -1.0, -0.08), (0.14, -0.4, -0.04), (0.12, 0.3, -0.1), (0.1, 1.0, -0.06)],
         [0.06, 0.07, 0.07, 0.05], "Vine", n=5)
    for y in (-0.8, -0.25, 0.3, 0.8):
        lump(m, (0.16, y + r.uniform(-0.1, 0.1), -0.08), (0.2, 0.34, 0.17), "Leaf", sub=1, jit=0.15, flat=0.8)
    for k in range(10):
        y = -0.95 + k * 0.21
        d = Vector((0.7, r.uniform(-0.6, 0.6), r.uniform(-0.5, 0.2))).normalized()
        leaf(m, (0.18, y, -0.06), d, d.cross(Vector((0, 0, 1))), 0.36, 0.22, "Leaf")
    for k, (y, L, fl) in enumerate(((-0.85, 1.7, 1), (-0.52, 2.45, 2), (-0.18, 1.3, 0), (0.15, 2.15, 1), (0.5, 1.55, 1),
                                    (0.85, 2.0, 1))):
        vine(m, (0.06, y, -0.08), L, (1, 0), "Leaf", "Vine", "Flower", sway=0.1, leaf_len=0.34, every=0.22, flowers=fl)
    return [m.finish()]


ASSETS = [
    Asset("SM_Ruins_Temple_Tier", build_tier, {"Stone": mi("PropStoneWarm"), "Band": mi("PropStoneMid"),
                                               "Moss": mi("PropMoss"), "Vine": mi("PropLeafMid")}),
    Asset("SM_Ruins_Temple_Shrine", build_shrine, {"Stone": mi("PropStoneWarm"), "Carving": mi("PropStoneMid"),
                                                   "Door": mi("PropStoneDark"), "Moss": mi("PropMoss"),
                                                   "Vine": mi("PropLeafMid")}),
    Asset("SM_Ruins_Stairs", build_stairs, {"Stone": mi("PropStoneWarm"), "Edge": mi("PropStoneMid"),
                                            "Moss": mi("PropMoss")}),
    Asset("SM_Ruins_Column_A", build_column_a, {"Stone": mi("PropStoneWarm"), "Band": mi("PropStoneMid"),
                                                "Moss": mi("PropMoss"), "Vine": mi("PropLeafMid")}),
    Asset("SM_Ruins_Column_Broken", build_column_broken, {"Stone": mi("PropStoneWarm"), "Band": mi("PropStoneMid"),
                                                          "Moss": mi("PropMoss")}),
    Asset("SM_Ruins_Arch", build_arch, {"Stone": mi("PropStoneWarm"), "Band": mi("PropStoneMid"), "Moss": mi("PropMoss"), "Vine": mi("PropLeafMid")}),
    Asset("SM_Ruins_Wall", build_wall, {"Stone": mi("PropStoneWarm"), "Block": mi("PropRuinsStoneDeep"),
                                        "Moss": mi("PropMoss"), "Vine": mi("PropLeafMid")}),
    Asset("SM_Ruins_IdolHead", build_idol, {"Stone": mi("PropStoneMid"), "Carving": mi("PropStoneDark"),
                                            "Eye": mi("PropGlowGreen"), "Moss": mi("PropMoss")}),
    Asset("SM_Ruins_Altar", build_altar, {"Stone": mi("PropStoneWarm"), "Gem": mi("PropCrystalGreen"),
                                          "Gold": mi("PropBrass")}),
    Asset("SM_Ruins_FloorTile", build_floor_tile, {"Stone": mi("PropStoneWarm"), "Groove": mi("PropStoneMid")}),
    Asset("SM_Ruins_JungleTree", build_jungle_tree, {"Trunk": mi("PropRuinsKapokBark"), "Root": mi("PropRuinsKapokRoot"),
                                                     "Leaf": mi("PropLeafMid"), "LeafTop": mi("PropLeafLight")}),
    Asset("SM_Ruins_BananaPlant", build_banana, {"Stem": mi("PropLeafMid"), "Leaf": mi("PropLeafLight"),
                                                 "Fruit": mi("PropFlowerYellow"), "Bud": mi("PropFlowerPurple")}),
    Asset("SM_Ruins_VineDrape", build_vine_drape, {"Vine": mi("PropLeafMid"), "Leaf": mi("PropLeafLight"),
                                                   "Flower": mi("PropFlowerPurple")}),
    Asset("SM_Ruins_Statue_Frog", build_frog, {"Stone": mi("PropStoneMid"), "Plinth": mi("PropStoneWarm"),
                                               "Moss": mi("PropMoss"), "Gem": mi("PropCrystalBlue"),
                                               "Carving": mi("PropStoneDark")}),
    Asset("SM_Ruins_Stele", build_stele, {"Stone": mi("PropStoneWarm"), "Carving": mi("PropStoneMid"),
                                          "Moss": mi("PropMoss")}),
    Asset("SM_Ruins_Rubble", build_rubble, {"Stone": mi("PropStoneWarm"), "Band": mi("PropStoneMid"),
                                            "Moss": mi("PropMoss")}),
]

NO_COLLISION = ["SM_Ruins_BananaPlant", "SM_Ruins_VineDrape"]
