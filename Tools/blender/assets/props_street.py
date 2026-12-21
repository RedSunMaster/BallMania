"""Street pack: village street dressing, fences and paths (general purpose, goes with the houses pack).

Used for back gardens, village boards, the lobby, castle towns, harvest fairs and race edges. Fences, walls and
paths sit on a 2 m grid. Thick, chunky, toy-like: no detail under about 10 cm. Front faces +X.

Fences and walls run 2 m along X, centred on the origin, with their end posts (or end stones) at x = +-1 m, so the
next module's post lands on the same spot. Paths and the cobble tile have their surface 2 cm above the origin (no
z-fight with flat ground) and sink a few cm below it at their edges.

  * SM_Street_LampPost          0.6 x 0.6 x 3.6   iron post, glowing lantern on top. Origin at the foot.
                                                  Collision: 2 hulls (plinth, pole and head).
  * SM_Street_Bench             0.6 x 1.8 x 0.9   park bench along Y facing +X, seat top 0.45 m. Origin at the foot.
                                                  Collision: box.
  * SM_Street_Signpost          1.6 x 0.9 x 2.4   post with three arrow boards. Origin at the foot. Collision: box (post).
  * SM_Street_Mailbox           0.6 x 0.4 x 1.4   round-top mailbox on a post, door at +X, flag on +Y. Origin at the
                                                  foot. Collision: box.
  * SM_Street_Well              2.4 x 2.6 x 2.9   stone well, gable roof (ridge along Y), roller, crank on +Y, bucket.
                                                  Origin at the centre of the foot. Collision: 3 hulls (wall, posts).
  * SM_Street_Fountain          4.2 x 4.2 x 2.5   two-tier round fountain, landmark: domed top jet, four water tongues
                                                  pouring from rim lips into the basin. Origin at the centre of the foot.
                                                  Collision: 3 hulls (basin, column, upper bowl).
  * SM_Street_Fence_Picket      2.1 x 0.15 x 1.1  white picket fence along X, posts at x = +-1. Origin at the middle
                                                  of the foot. Collision: box.
  * SM_Street_Fence_PicketGate  2.1 x 0.2 x 1.8   gateway module: end posts, ball-finial gate posts at x = +-0.64 under an
                                                  arbour (crossbar, spindles, smooth arched board),
                                                  short picket runs either side, 1.1 m opening. Origin as the fence.
                                                  Collision: 2 boxes (the side runs; the opening is open).
  * SM_Street_Fence_PicketGate_Leaf  1.1 x 0.1 x 0.9  the swinging leaf, origin ON THE HINGE (its -X edge, ground
                                                  level); it extends along +X. Place it at (-0.56, 0, 0) in the gate's
                                                  space to close the gate; rotate about Z to open. Collision: box.
  * SM_Street_Fence_Rail        2.1 x 0.25 x 1.0  rustic post-and-rail fence along X (farm, fair, race edges). Origin
                                                  as the picket fence. Collision: box.
  * SM_Street_Wall_Stone        2.1 x 0.7 x 1.0  dry stone wall along X, flat cap stones, moss. Origin at the middle of
                                                  the foot. Collision: box.
  * SM_Street_Wall_Pillar       0.9 x 0.9 x 1.55 square stone pillar to end a wall or flank a gateway. Origin at the
                                                  foot. Collision: box.
  * SM_Street_Path_Straight     2.0 x 2.0 x 0.1   dirt strip along X with stepping-stone flags. Origin at the centre,
                                                  ground level (surface at +2 cm). Ends at x = +-1 are straight
                                                  and 1.8 m wide. No collision (walk on the ground under it).
  * SM_Street_Path_Curve        5.0 x 5.0 x 0.1   90 degree turn, 4 m centreline radius. Origin at the CURVE CENTRE:
                                                  the path runs from (4, 0) heading +Y to (0, 4) heading -X, so both
                                                  ends land on the 2 m grid. No collision.
  * SM_Street_Path_End          1.6 x 2.0 x 0.1   rounded end. Origin at the centre of the joint edge, path extends to
                                                  +X (put it at a straight's +X end). No collision.
  * SM_Street_Cobble_Tile       2.0 x 2.0 x 0.15  cobble plaza tile, staggered stones. Origin at the centre, ground
                                                  level (stone tops about +6 cm). Collision: box.
  * SM_Street_Planter           1.0 x 1.0 x 1.05  plank planter with a bush and yellow flowers. Origin at the foot.
                                                  Collision: box.
  * SM_Street_Awning_Stall      2.0 x 3.1 x 2.8   market stall facing +X: counter, striped sloping awning with a
                                                  scalloped valance, fruit crates. Origin at the centre of the foot.
                                                  Collision: 3 hulls (counter, back posts).
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from dock import loft, beam
from magma import hull, blob

# TUNE
GRID = 2.0              # module length of fences, walls and paths, m
POST_X = 1.0            # fence posts sit at x = +-POST_X (shared with the next module)
PATH_TOP = 0.02         # path / tile surface above the origin (avoids z-fight with flat ground)
PATH_BOT = -0.05        # how far paths sink at their edges
PATH_HW = 0.9           # path half width at the joints
FLAG_TOP = 0.05         # stepping-stone tops
PICKET_H = 0.86         # picket height (tips vary a little)
FENCE_POST_H = 1.0      # picket fence post height (cap on top)

NO_COLLISION = ["SM_Street_Path_Straight", "SM_Street_Path_Curve", "SM_Street_Path_End"]


# ---- helpers -------------------------------------------------------------------------------------------------------
def _mark(m):
    """Snapshot of the current vertices (bmesh reuses freed slots, so indices can't mark 'new')."""
    return set(m.bm.verts)


def _new_verts(m, mark):
    return [v for v in m.bm.verts if v not in mark]


def _place(m, mark, centre, rz=0.0, ry=0.0, rx=0.0):
    """Rotate (degrees, X then Y then Z) and move every vertex added since `mark` (from _mark)."""
    R = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
         @ Matrix.Rotation(math.radians(rx), 3, "X"))
    c = Vector(centre)
    for v in _new_verts(m, mark):
        v.co = R @ v.co + c


def rbox(m, centre, size, slot, rz=0.0, ry=0.0, rx=0.0, chamfer=0.0, jitter=0.0, top_slot=None, side_slot=None):
    """A box (chamfered if chamfer > 0) rotated about its centre. jitter moves the corners for a hand-cut look."""
    mark = _mark(m)
    if chamfer > 0:
        chamfer_box(m, (0, 0, 0), size, chamfer, slot, side_slot=side_slot, top_slot=top_slot, jitter=jitter)
    else:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        j = lambda: m.rnd.uniform(-jitter, jitter) if jitter else 0.0
        v = [m.bm.verts.new((sx * hx + j(), sy * hy + j(), sz * hz + j()))
             for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for k, f in enumerate(((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))):
            m.face([v[i] for i in f], (top_slot or slot) if k == 1 else (side_slot or slot) if k > 1 else slot)
    _place(m, mark, centre, rz, ry, rx)


def bar(m, a, b, w, h, slot, up=(0, 0, 1)):
    """Square-section bar from a to b (w across, h along `up`)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    xd = d.normalized()
    yd = Vector(up).cross(xd).normalized()
    zd = xd.cross(yd)
    c = (a + b) / 2
    hx, hy, hz = d.length / 2, w / 2, h / 2
    v = [m.bm.verts.new(c + xd * (sx * hx) + yd * (sy * hy) + zd * (sz * hz))
         for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        m.face([v[i] for i in f], slot)


def sheet(m, outline, axis_a, axis_b, normal, origin, thick, slot, edge_slot=None):
    """Extrude a 2D outline (in the plane spanned by axis_a, axis_b) `thick` along `normal`, centred on origin."""
    A, B, N, O = Vector(axis_a), Vector(axis_b), Vector(normal), Vector(origin)
    rings = [add_ring(m, [O + A * u + B * v + N * s for u, v in outline]) for s in (-thick / 2, thick / 2)]
    cap(m, rings[0], slot, up=False, fill=True)
    bridge(m, rings[0], rings[1], edge_slot or slot)
    cap(m, rings[1], slot, fill=True)


def slab_ring(m, top, bot, ztop, zbot, slot, edge_slot=None):
    """Flat slab from a top outline and a (wider) bottom outline, both (x, y) lists of equal length."""
    t = add_ring(m, [(x, y, ztop) for x, y in top])
    b = add_ring(m, [(x, y, zbot) for x, y in bot])
    cap(m, t, slot, fill=True)
    bridge(m, b, t, edge_slot or slot)
    cap(m, b, slot, up=False, fill=True)


def stone_poly(rnd, cx, cy, r, n=6, rough=0.25, sx=1.0, sy=1.0, turn=None):
    """Irregular convex-ish polygon for a flag stone."""
    t0 = rnd.uniform(0, 360) if turn is None else turn
    out = []
    for i in range(n):
        a = math.radians(t0 + 360.0 * i / n + rnd.uniform(-12, 12))
        k = r * (1 + rnd.uniform(-rough, rough))
        out.append((cx + k * sx * math.cos(a), cy + k * sy * math.sin(a)))
    return out


def flag(m, pts, slot, z0=0.0, z1=FLAG_TOP, bevel=0.82):
    """Stepping stone: polygon footprint, top face inset (a single bevel, few big facets)."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    top = [(cx + (x - cx) * bevel, cy + (y - cy) * bevel) for x, y in pts]
    slab_ring(m, top, pts, z1, z0, slot)


def pyramid_post(m, x, y, w, h, cap_h, slot, cap_slot=None):
    """Square post with a pyramid cap (fences)."""
    rbox(m, (x, y, h / 2), (w, w, h), slot, chamfer=0.012)
    loft(m, 4, [(w * 0.78, h - 0.005, cap_slot or slot), (0.012, h + cap_h, cap_slot or slot)],
         centre=(x, y), turn=45)


def picket(m, x, y, w, t, z0, h, slot, lean=0.0):
    """Flat picket with a pointed top, thickness along Y."""
    mark = _mark(m)
    out = [(-w / 2, 0), (w / 2, 0), (w / 2, h - w * 0.45), (0, h), (-w / 2, h - w * 0.45)]
    sheet(m, out, (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, 0, 0), t, slot)
    _place(m, mark, (x, y, z0), ry=lean)


# ---- lamp post -----------------------------------------------------------------------------------------------------
def build_lamp():
    m = Mesh("SM_Street_LampPost", ["Iron", "Lamp", "Cap"], seed=11)
    loft(m, 8, [(0.27, 0.0, "Iron"), (0.27, 0.1, "Iron"), (0.2, 0.2, "Iron"), (0.13, 0.42, "Iron")], turn=22.5)
    loft(m, 6, [(0.1, 0.4, "Iron"), (0.08, 2.8, "Iron")], turn=30)
    loft(m, 8, [(0.14, 1.0, "Iron"), (0.14, 1.12, "Iron")], turn=22.5)                  # collar
    loft(m, 8, [(0.1, 2.66, "Iron"), (0.2, 2.84, "Iron"), (0.2, 2.9, "Iron")], turn=22.5)  # cup under the head
    # lantern: glass flares out to the top, four chunky corner bars, pyramid cap, ball finial
    loft(m, 4, [(0.17, 2.9, "Lamp"), (0.23, 3.28, "Lamp")], turn=45)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        bar(m, (0.19 * math.cos(a), 0.19 * math.sin(a), 2.88), (0.255 * math.cos(a), 0.255 * math.sin(a), 3.3),
            0.05, 0.05, "Iron", up=(math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0))
    loft(m, 4, [(0.33, 3.27, "Cap"), (0.33, 3.33, "Cap"), (0.06, 3.52, "Cap")], turn=45)
    hull(m, blob(m.rnd, (0, 0, 3.57), (0.065, 0.065, 0.065), n=8, rough=0.05), "Cap")
    base = [(0.25 * math.cos(math.radians(45 * i)), 0.25 * math.sin(math.radians(45 * i)), z)
            for i in range(8) for z in (0.0, 0.3)]
    pole = [(0.2 * math.cos(math.radians(90 * i + 45)), 0.2 * math.sin(math.radians(90 * i + 45)), z)
            for i in range(4) for z in (0.0, 3.4)]
    return [m.finish()] + collision_hulls("SM_Street_LampPost", [base, pole])


# ---- bench ---------------------------------------------------------------------------------------------------------
def bench_frame(m, y):
    t = 0.075
    bar(m, (0.19, y, 0.0), (0.2, y, 0.66), t, t, "Iron", up=(0, 1, 0))            # front leg rising to the arm
    bar(m, (-0.2, y, 0.0), (-0.23, y, 0.44), t, t, "Iron", up=(0, 1, 0))           # back leg
    bar(m, (-0.23, y, 0.4), (-0.34, y, 0.9), t, t, "Iron", up=(0, 1, 0))           # back support
    bar(m, (0.25, y, 0.39), (-0.25, y, 0.39), t, t, "Iron", up=(0, 1, 0))          # seat bearer
    bar(m, (-0.29, y, 0.66), (0.27, y, 0.66), 0.1, 0.07, "Iron", up=(0, 1, 0))     # arm rest
    for x in (0.195, -0.2):
        rbox(m, (x, y, 0.025), (0.16, 0.12, 0.05), "Iron", chamfer=0.012)          # feet


def build_bench():
    m = Mesh("SM_Street_Bench", ["Plank", "Iron"], seed=12)
    L = 1.8
    for y in (-0.68, 0.68):
        bench_frame(m, y)
    for i, x in enumerate((0.17, 0.02, -0.13)):
        rbox(m, (x, m.rnd.uniform(-0.02, 0.02), 0.45 - 0.035), (0.135, L + m.rnd.uniform(-0.03, 0.03), 0.07),
             "Plank", rz=m.rnd.uniform(-0.6, 0.6), chamfer=0.018, jitter=0.006)
    for z in (0.62, 0.8):
        x = -0.235 - (z - 0.4) * 0.22
        rbox(m, (x, 0.0, z), (0.06, L - 0.04, 0.14), "Plank", ry=-12, rz=m.rnd.uniform(-0.6, 0.6),
             chamfer=0.018, jitter=0.006)
    return [m.finish(), collision_box("SM_Street_Bench", (0.6, 1.76, 0.88), (-0.03, 0, 0.44))]


# ---- signpost ------------------------------------------------------------------------------------------------------
def arrow_board(m, z, yaw, length, h, t, rnd):
    mark = _mark(m)
    tip = h * 0.8
    out = [(0.02, -h / 2), (length - tip, -h / 2), (length, 0.0), (length - tip, h / 2), (0.02, h / 2)]
    sheet(m, out, (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, 0, 0), t, "Board")
    # painted arrow head, proud of both faces: reads as a direction from far away
    p = [(length - tip - 0.04, -h / 2 + 0.035), (length - 0.05, 0.0), (length - tip - 0.04, h / 2 - 0.035)]
    sheet(m, p, (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, 0, 0), t + 0.02, "Paint")
    _place(m, mark, (0, 0, z), rz=yaw, rx=rnd.uniform(-3, 3))


def build_signpost():
    m = Mesh("SM_Street_Signpost", ["Post", "Board", "Paint"], seed=13)
    rbox(m, (0, 0, 0.09), (0.26, 0.26, 0.18), "Post", chamfer=0.03, jitter=0.01)
    rbox(m, (0, 0, 1.1), (0.15, 0.15, 2.2), "Post", rz=4, chamfer=0.02, jitter=0.008)
    loft(m, 4, [(0.13, 2.19, "Post"), (0.13, 2.24, "Post"), (0.02, 2.4, "Post")], turn=49)
    for z, yaw, ln in ((2.0, 14, 0.9), (1.68, 212, 0.82), (1.36, -62, 0.76)):
        arrow_board(m, z, yaw, ln, 0.26, 0.075, m.rnd)
    return [m.finish(), collision_box("SM_Street_Signpost", (0.24, 0.24, 2.3), (0, 0, 1.15))]


# ---- mailbox -------------------------------------------------------------------------------------------------------
def build_mailbox():
    m = Mesh("SM_Street_Mailbox", ["Box", "Post", "Flag"], seed=14)
    rbox(m, (0, 0, 0.45), (0.13, 0.13, 0.9), "Post", rz=3, chamfer=0.018, jitter=0.006)
    rbox(m, (0.02, 0, 0.92), (0.46, 0.2, 0.06), "Post", chamfer=0.015)              # shelf under the box
    # D-profile body along X: flat bottom, round top
    hw, side, seg = 0.17, 0.16, 5
    prof = [(-hw, 0.0), (hw, 0.0), (hw, side)]
    prof += [(hw * math.cos(math.pi * i / seg), side + hw * math.sin(math.pi * i / seg)) for i in range(1, seg)]
    prof += [(-hw, side)]
    sheet(m, prof, (0, 1, 0), (0, 0, 1), (1, 0, 0), (0.02, 0, 0.95), 0.5, "Box")
    door = [(y * 1.08, z * 1.06 - 0.01) for y, z in prof]
    sheet(m, door, (0, 1, 0), (0, 0, 1), (1, 0, 0), (0.285, 0, 0.95), 0.04, "Box")
    rbox(m, (0.32, 0, 1.17), (0.05, 0.1, 0.05), "Flag", chamfer=0.012)               # door pull
    # flag on the +Y side, raised
    # (fy keeps the arm's inner face inside the body's side at y = 0.17, so the flag is attached)
    fy = 0.18
    rbox(m, (-0.12, fy, 1.15), (0.05, 0.04, 0.42), "Flag", ry=8, chamfer=0.01)
    rbox(m, (-0.02, fy, 1.31), (0.2, 0.04, 0.15), "Flag", ry=8, chamfer=0.01)
    hull(m, blob(m.rnd, (-0.11, fy + 0.01, 1.05), (0.04, 0.04, 0.04), n=6, rough=0.05), "Post")
    return [m.finish(), collision_box("SM_Street_Mailbox", (0.48, 0.32, 1.28), (0.02, 0, 0.64))]


# ---- well ----------------------------------------------------------------------------------------------------------
def build_well():
    m = Mesh("SM_Street_Well", ["Stone", "Wood", "Roof", "Rope", "Water"], seed=15)
    n, R, Ri, H, W = 10, 0.86, 0.6, 0.78, 0.5

    def ring(r, z, j):
        return add_ring(m, [((r + m.rnd.uniform(-j, j)) * math.cos(2 * math.pi * (i + 0.5) / n),
                             (r + m.rnd.uniform(-j, j)) * math.sin(2 * math.pi * (i + 0.5) / n), z)
                            for i in range(n)])
    o0, o1, i1, iw = ring(R + 0.04, 0.0, 0.02), ring(R, H - 0.08, 0.02), ring(Ri, H - 0.08, 0.0), ring(Ri, W, 0.0)
    cap(m, o0, "Stone", up=False)
    bridge(m, o0, o1, "Stone")
    # Close the rim under the loose stones so normal recalculation keeps water facing up.
    bridge(m, o1, i1, "Stone")
    bridge(m, i1, iw, "Stone")
    cap(m, iw, "Water")
    # cap stones round the rim: a big flat facet each, laid as a ring with a little wobble
    for i in range(n):
        a = 360.0 * (i + 0.5) / n
        r = (R + Ri) / 2
        rbox(m, (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), H - 0.04),
             (R - Ri + 0.12, 2 * math.pi * r / n * 0.97, 0.14), "Stone", rz=a + m.rnd.uniform(-3, 3),
             ry=m.rnd.uniform(-3, 3), jitter=0.02)
    # a few proud stones on the outer wall
    for i in range(5):
        a = math.radians(i * 72 + m.rnd.uniform(-15, 15))
        z = 0.22 + 0.25 * (i % 2)
        rbox(m, ((R + 0.02) * math.cos(a), (R + 0.02) * math.sin(a), z), (0.12, 0.34, 0.2), "Stone",
             rz=math.degrees(a), jitter=0.025)
    # posts, roller, crank
    for y in (-0.98, 0.98):
        rbox(m, (0, y, 1.2), (0.16, 0.16, 2.4), "Wood", rz=m.rnd.uniform(-3, 3), chamfer=0.02, jitter=0.008)
    beam(m, (0, -1.06, 1.62), (0, 1.18, 1.62), 0.075, "Wood", n=6)
    loft_y = 0.0
    beam(m, (0, loft_y - 0.2, 1.62), (0, loft_y + 0.2, 1.62), 0.11, "Rope", n=6)      # rope coil
    bar(m, (0, 1.16, 1.62), (0, 1.16, 1.32), 0.06, 0.06, "Wood", up=(1, 0, 0))      # crank arm
    bar(m, (-0.02, 1.13, 1.32), (-0.02, 1.36, 1.32), 0.07, 0.07, "Wood")            # handle
    beam(m, (0.1, 0, 1.6), (0.1, 0, 1.12), 0.03, "Rope", n=4)
    loft(m, 8, [(0.15, 0.82, "Wood"), (0.19, 1.12, "Wood")], centre=(0.1, 0))         # bucket
    bar(m, (0.1, -0.19, 1.12), (0.1, 0.19, 1.12), 0.035, 0.05, "Rope")               # bucket handle
    # gable roof, ridge along Y
    span, rise, L = 1.12, 0.6, 2.5
    ang = math.degrees(math.atan2(rise, span))
    run = math.hypot(span, rise)
    for s in (-1, 1):
        rbox(m, (s * span / 2, 0, 2.2 + rise / 2 + 0.04), (run + 0.12, L, 0.1), "Roof", ry=s * ang,
             chamfer=0.025, jitter=0.01)
    rbox(m, (0, 0, 2.2 + rise + 0.06), (0.16, L + 0.06, 0.12), "Wood", chamfer=0.02)  # ridge board
    tri = [(-span + 0.12, 0.0), (span - 0.12, 0.0), (0.0, rise - 0.06)]
    for y in (-0.98, 0.98):
        sheet(m, tri, (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, y, 2.2), 0.08, "Wood")
    rbox(m, (0, 0, 2.2), (0.14, 2.12, 0.14), "Wood", chamfer=0.02)                     # tie beam
    wall = [((R + 0.02) * math.cos(2 * math.pi * i / 10), (R + 0.02) * math.sin(2 * math.pi * i / 10), z)
            for i in range(10) for z in (0.0, H)]
    posts = [[(x, y + dy, z) for x in (-0.07, 0.07) for dy in (-0.07, 0.07) for z in (0.0, 2.3)] for y in (-0.98, 0.98)]
    # Project each flat face in its own plane for non-degenerate UV tangents.
    ob = m.finish()
    uv = ob.data.uv_layers.new(name="UVMap")
    for face in ob.data.polygons:
        tangent = face.normal.orthogonal().normalized()
        bitangent = face.normal.cross(tangent)
        for loop in face.loop_indices:
            co = ob.data.vertices[ob.data.loops[loop].vertex_index].co
            uv.data[loop].uv = (co.dot(tangent), co.dot(bitangent))
    return [ob] + collision_hulls("SM_Street_Well", [wall] + posts)


# ---- fountain ------------------------------------------------------------------------------------------------------
def build_fountain():
    m = Mesh("SM_Street_Fountain", ["Stone", "Trim", "Water"], seed=16)
    n = 12

    def ring(r, z, j=0.0, turn=0.0, cx=0.0):
        return add_ring(m, [((r + m.rnd.uniform(-j, j)) * math.cos(2 * math.pi * i / n + turn),
                             (r + m.rnd.uniform(-j, j)) * math.sin(2 * math.pi * i / n + turn), z) for i in range(n)])
    # lower basin: flared wall, overhanging rim, water inside
    a, b = ring(2.0, 0.0, 0.02), ring(1.9, 0.48, 0.02)
    c, d, e = ring(2.1, 0.5), ring(2.1, 0.66), ring(1.66, 0.66)
    f, g = ring(1.66, 0.6), ring(1.66, 0.44)
    cap(m, a, "Stone", up=False)
    bridge(m, a, b, "Stone")
    bridge(m, b, c, "Trim")
    bridge(m, c, d, "Trim")
    bridge(m, d, e, "Trim")
    bridge(m, e, f, "Trim")
    bridge(m, f, g, "Stone")
    cap(m, g, "Water")
    # central column, upper bowl, top spout
    loft(m, 8, [(0.42, 0.4, "Trim"), (0.42, 0.56, "Trim"), (0.3, 0.62, "Stone"), (0.24, 1.15, "Trim"),
                (0.34, 1.22, "Trim")], turn=22.5)
    ub = [ring(0.3, 1.2), ring(0.92, 1.5), ring(1.02, 1.52), ring(1.02, 1.64), ring(0.84, 1.64), ring(0.84, 1.56)]
    cap(m, ub[0], "Stone", up=False)
    for i, sl in enumerate(("Stone", "Trim", "Trim", "Trim", "Trim")):
        bridge(m, ub[i], ub[i + 1], sl)
    cap(m, ub[-1], "Water")
    loft(m, 8, [(0.2, 1.5, "Stone"), (0.14, 1.9, "Trim"), (0.28, 2.0, "Trim"), (0.28, 2.08, "Trim"),
                (0.2, 2.08, "Water")], turn=22.5)
    # top jet: a short chunky column of water opening into a domed umbrella that spills over
    loft(m, 8, [(0.1, 2.06, "Water"), (0.12, 2.26, "Water"), (0.38, 2.3, "Water"), (0.34, 2.42, "Water"),
                (0.12, 2.5, "Water")], turn=22.5)
    # water tongues pouring in an arc from spout lips on the upper bowl's rim, widening as they fall, splash rings
    arc = [(0.92, 1.67, 0.26), (1.14, 1.66, 0.27), (1.3, 1.5, 0.29), (1.42, 1.12, 0.32), (1.48, 0.44, 0.36)]
    for k in range(4):
        a = math.radians(45 + 90 * k)
        ca, sa = math.cos(a), math.sin(a)
        for (ra, za, wa), (rb, zb, wb) in zip(arc, arc[1:]):
            bar(m, (ra * ca, ra * sa, za), (rb * ca, rb * sa, zb), (wa + wb) / 2, 0.07, "Water", up=(ca, sa, 0))
        rbox(m, (1.08 * ca, 1.08 * sa, 1.62), (0.32, 0.36, 0.06), "Trim", rz=math.degrees(a), chamfer=0.015)  # lip
        hull(m, blob(m.rnd, (1.48 * ca, 1.48 * sa, 0.46), (0.3, 0.3, 0.06), n=10, rough=0.08, zmin=0.43), "Water")
    basin = [(2.05 * math.cos(2 * math.pi * i / n), 2.05 * math.sin(2 * math.pi * i / n), z)
             for i in range(n) for z in (0.0, 0.64)]
    col = [(0.4 * math.cos(2 * math.pi * i / 8), 0.4 * math.sin(2 * math.pi * i / 8), z)
           for i in range(8) for z in (0.0, 2.1)]
    bowl = [(1.0 * math.cos(2 * math.pi * i / n), 1.0 * math.sin(2 * math.pi * i / n), z)
            for i in range(n) for z in (1.3, 1.62)]
    return [m.finish()] + collision_hulls("SM_Street_Fountain", [basin, col, bowl])


# ---- fences --------------------------------------------------------------------------------------------------------
def picket_run(m, x0, x1, count, rail_y, rails=(0.3, 0.68), slot="Picket", rail_slot="Rail"):
    for i in range(count):
        x = x0 + (x1 - x0) * (i + 0.5) / count
        h = PICKET_H + (0.04 if i % 2 else 0.0) + m.rnd.uniform(-0.015, 0.015)
        picket(m, x, 0.0, 0.12, 0.05, 0.06, h, slot, lean=m.rnd.uniform(-1.5, 1.5))
    for z in rails:
        rbox(m, ((x0 + x1) / 2, rail_y, z), (x1 - x0 + 0.04, 0.05, 0.09), rail_slot, chamfer=0.012)


def build_picket():
    m = Mesh("SM_Street_Fence_Picket", ["Picket", "Rail"], seed=17)
    for x in (-POST_X, POST_X):
        pyramid_post(m, x, -0.02, 0.13, FENCE_POST_H, 0.1, "Rail")
    picket_run(m, -POST_X + 0.07, POST_X - 0.07, 7, -0.05)
    return [m.finish(), collision_box("SM_Street_Fence_Picket", (2.0, 0.14, 1.0), (0, -0.02, 0.5))]


GATE_X = 0.64           # gate post centres
GATE_W = 0.16


GATE_POST_H = 1.36      # gate post height (the arch springs from the top)


def gate_post(m, x):
    rbox(m, (x, -0.02, GATE_POST_H / 2), (GATE_W, GATE_W, GATE_POST_H), "Picket", chamfer=0.016)
    rbox(m, (x, -0.02, 0.06), (GATE_W + 0.05, GATE_W + 0.05, 0.12), "Picket", chamfer=0.016)   # plinth
    # ball finial standing on a flat cap, above the arch: a strong silhouette at the gateway
    rbox(m, (x, -0.02, GATE_POST_H + 0.03), (GATE_W + 0.06, GATE_W + 0.06, 0.06), "Picket", chamfer=0.014)
    loft(m, 6, [(0.035, GATE_POST_H + 0.05, "Picket"), (0.035, GATE_POST_H + 0.29, "Picket")], centre=(x, -0.02))
    hull(m, blob(m.rnd, (x, -0.02, GATE_POST_H + 0.36), (0.085, 0.085, 0.085), n=10, rough=0.03), "Picket")


def arch_band(m, half, z0, rise, thick, depth, slot, y=-0.02, n=10):
    """One smooth arched board in the XZ plane (sine arch, `thick` tall, `depth` along Y), built as a quad strip."""
    rings = []
    for i in range(n + 1):
        x = -half + 2 * half * i / n
        z = z0 + rise * math.sin(math.pi * i / n)
        rings.append([m.bm.verts.new((x, y + sy * depth / 2, z + sz * thick / 2))
                      for sy, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            m.face([a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]], slot)
    m.face(rings[0][::-1], slot)
    m.face(rings[-1], slot)


def gate_arch(m, half, z0, rise):
    """Arbour header between the gate posts: a straight crossbar, a smooth arched board over it and short spindles
    between the two (reads as a gateway with or without the leaf)."""
    rbox(m, (0, -0.02, z0), (2 * half, 0.1, 0.1), "Picket", chamfer=0.014)
    arch_band(m, half + 0.05, z0 + 0.06, rise, 0.12, 0.13, "Picket")
    for xi in (-0.5, -0.25, 0.0, 0.25, 0.5):
        x = xi * half * 1.5
        top = z0 + 0.06 + rise * math.cos(math.pi * x / (2 * (half + 0.05))) - 0.04
        rbox(m, (x, -0.02, (z0 + top) / 2), (0.05, 0.06, top - z0), "Picket")


def build_gate():
    m = Mesh("SM_Street_Fence_PicketGate", ["Picket", "Hinge"], seed=18)
    for x in (-POST_X, POST_X):
        pyramid_post(m, x, -0.02, 0.13, FENCE_POST_H, 0.1, "Picket")
    gate_arch(m, GATE_X, GATE_POST_H - 0.1, 0.3)
    for s in (-1, 1):
        gate_post(m, s * GATE_X)
        a, b = sorted((s * (POST_X - 0.07), s * (GATE_X + GATE_W / 2)))
        picket_run(m, a, b, 1, -0.05, rail_slot="Picket")
    for z in (0.3, 0.7):                                                    # hinge pins / latch keeper
        rbox(m, (-GATE_X + GATE_W / 2 + 0.02, -0.02, z), (0.05, 0.08, 0.1), "Hinge", chamfer=0.01)
    rbox(m, (GATE_X - GATE_W / 2 - 0.02, -0.02, 0.62), (0.05, 0.1, 0.1), "Hinge", chamfer=0.01)
    side = [[(x, y, z) for x in (a, b) for y in (-0.09, 0.05) for z in (0.0, 1.05)]
            for a, b in ((-POST_X, -GATE_X + GATE_W / 2), (GATE_X - GATE_W / 2, POST_X))]
    return [m.finish()] + collision_hulls("SM_Street_Fence_PicketGate", side)


def build_gate_leaf():
    m = Mesh("SM_Street_Fence_PicketGate_Leaf", ["Picket", "Hinge"], seed=19)
    W = 2 * (GATE_X - GATE_W / 2) - 0.04
    x0, x1 = 0.02, W
    for i in range(4):
        x = x0 + (x1 - x0) * (i + 0.5) / 4
        h = 0.78 + 0.08 * math.sin(math.pi * (i + 0.5) / 4)        # a gentle arch over the leaf
        picket(m, x, 0.0, 0.13, 0.05, 0.08, h, "Picket")
    for z in (0.28, 0.66):
        rbox(m, ((x0 + x1) / 2, -0.05, z), (x1 - x0, 0.05, 0.1), "Picket", chamfer=0.012)
    bar(m, (x0 + 0.06, -0.05, 0.31), (x1 - 0.06, -0.05, 0.63), 0.05, 0.1, "Picket", up=(0, 1, 0))  # Z brace
    for z in (0.28, 0.66):
        rbox(m, (0.16, -0.06, z), (0.3, 0.08, 0.06), "Hinge", chamfer=0.01)         # hinge straps
        rbox(m, (0.02, -0.03, z), (0.05, 0.08, 0.12), "Hinge", chamfer=0.01)        # knuckles
    rbox(m, (x1 - 0.06, -0.02, 0.62), (0.08, 0.14, 0.06), "Hinge", chamfer=0.01)    # latch
    return [m.finish(), collision_box("SM_Street_Fence_PicketGate_Leaf", (x1 - x0, 0.1, 0.84), ((x0 + x1) / 2, -0.03, 0.5))]


def build_rail_fence():
    m = Mesh("SM_Street_Fence_Rail", ["Post", "Rail"], seed=20)
    for x in (-POST_X, POST_X):
        loft(m, 6, [(0.115, 0.0, "Post"), (0.1, 0.98, "Post"), (0.045, 1.07, "Post")], centre=(x, 0),
             turn=m.rnd.uniform(0, 60))
    for z, ry in ((0.38, 2.0), (0.76, -1.5)):
        # split rails: a chunky triangle-ish section, slightly bowed in the middle, running past the posts
        mid = (0, 0.075, z - 0.025)
        a = (-POST_X - 0.07, 0.085, z + m.rnd.uniform(-0.02, 0.02))
        b = (POST_X + 0.07, 0.085, z + m.rnd.uniform(-0.02, 0.02))
        for p, q in ((a, mid), (mid, b)):
            bar(m, p, q, 0.09, 0.15, "Rail", up=(0, 1, 0))
    return [m.finish(), collision_box("SM_Street_Fence_Rail", (2.0, 0.2, 1.0), (0, 0.03, 0.5))]


# ---- stone wall ----------------------------------------------------------------------------------------------------
def build_wall():
    m = Mesh("SM_Street_Wall_Stone", ["Stone", "Dark", "Moss"], seed=21)
    rbox(m, (0, 0, 0.4), (GRID, 0.42, 0.8), "Dark")                                   # mortar-less core in the gaps
    courses = [(0.0, 0.32, 0.62), (0.3, 0.58, 0.56), (0.56, 0.78, 0.5)]
    for ci, (z0, z1, d) in enumerate(courses):
        x, total = -POST_X - 0.04, GRID + 0.08
        lens = [0.3] if ci == 1 else []
        while sum(lens) < total - 0.001:
            lens.append(m.rnd.uniform(0.4, 0.62))
        lens[-1] -= sum(lens) - total
        if lens[-1] < 0.2:
            lens[-2] += lens.pop()
        for ln in lens:
            slot = "Dark" if m.rnd.random() < 0.18 else "Stone"
            rbox(m, (x + ln / 2, m.rnd.uniform(-0.015, 0.015), (z0 + z1) / 2),
                 (ln - 0.04, d + m.rnd.uniform(-0.03, 0.03), z1 - z0 - 0.02), slot, rz=m.rnd.uniform(-2.5, 2.5),
                 rx=m.rnd.uniform(-2, 2), jitter=0.025)
            x += ln
    x = -POST_X - 0.03
    while x < POST_X:
        ln = min(m.rnd.uniform(0.45, 0.6), POST_X + 0.03 - x)
        if ln < 0.2:
            break
        rbox(m, (x + ln / 2, m.rnd.uniform(-0.02, 0.02), 0.84), (ln - 0.03, 0.62, 0.13), "Stone",
             ry=m.rnd.uniform(-3, 3), rz=m.rnd.uniform(-2, 2), chamfer=0.03, jitter=0.012)
        x += ln
    for x, y, s in ((-0.45, 0.12, 0.2), (0.55, -0.16, 0.16)):                       # moss clumps on the caps
        hull(m, blob(m.rnd, (x, y, 0.91), (s, s * 0.8, 0.06), n=10, rough=0.12, zmin=0.88), "Moss")
    hull(m, blob(m.rnd, (0.2, 0.33, 0.0), (0.26, 0.1, 0.12), n=10, rough=0.1, zmin=-0.02), "Moss")  # at the foot
    return [m.finish(), collision_box("SM_Street_Wall_Stone", (2.0, 0.56, 0.9), (0, 0, 0.45))]


def build_wall_pillar():
    m = Mesh("SM_Street_Wall_Pillar", ["Stone", "Dark", "Moss"], seed=22)
    rbox(m, (0, 0, 0.55), (0.62, 0.62, 1.1), "Dark")
    for i, (z0, z1) in enumerate(((0.0, 0.3), (0.28, 0.56), (0.54, 0.82), (0.8, 1.08))):
        w = 0.8 - 0.025 * i
        if i % 2 == 0:
            for s in (-1, 1):
                rbox(m, (0, s * w / 4, (z0 + z1) / 2), (w, w / 2 - 0.03, z1 - z0 - 0.02), "Stone",
                     rz=m.rnd.uniform(-2, 2), jitter=0.025)
        else:
            for s in (-1, 1):
                rbox(m, (s * w / 4, 0, (z0 + z1) / 2), (w / 2 - 0.03, w, z1 - z0 - 0.02), "Stone",
                     rz=m.rnd.uniform(-2, 2), jitter=0.025)
    rbox(m, (0, 0, 1.16), (0.86, 0.86, 0.14), "Stone", rz=3, chamfer=0.035, jitter=0.01)
    loft(m, 4, [(0.5, 1.22, "Stone"), (0.5, 1.27, "Stone"), (0.07, 1.55, "Stone")], turn=48)
    hull(m, blob(m.rnd, (0.3, -0.3, 1.24), (0.16, 0.14, 0.05), n=9, rough=0.1, zmin=1.21), "Moss")  # on the cap
    hull(m, blob(m.rnd, (0.44, -0.18, 0.0), (0.12, 0.24, 0.1), n=10, rough=0.1, zmin=-0.02), "Moss")  # at the foot
    return [m.finish(), collision_box("SM_Street_Wall_Pillar", (0.8, 0.8, 1.3), (0, 0, 0.65))]


# ---- paths ---------------------------------------------------------------------------------------------------------
def strip(m, samples, slot, flare=0.1, wob=0.07):
    """Dirt slab along centreline samples [(point, normal)]: the ends keep exactly PATH_HW, the sides wobble."""
    tl, tr, bl, br = [], [], [], []
    k = len(samples)
    raw = [[m.rnd.uniform(-wob, wob) for _ in range(k)] for _ in range(2)]
    smooth = [[0.0 if i in (0, k - 1) else (r[i - 1] + 2 * r[i] + r[i + 1]) / 4 for i in range(k)] for r in raw]
    for i, (c, n) in enumerate(samples):
        jl, jr = smooth[0][i], smooth[1][i]
        tl.append(m.bm.verts.new((c + n * (PATH_HW + jl)).to_2d().to_3d() + Vector((0, 0, PATH_TOP))))
        tr.append(m.bm.verts.new((c - n * (PATH_HW + jr)).to_2d().to_3d() + Vector((0, 0, PATH_TOP))))
        bl.append(m.bm.verts.new((c + n * (PATH_HW + jl + flare)).to_2d().to_3d() + Vector((0, 0, PATH_BOT))))
        br.append(m.bm.verts.new((c - n * (PATH_HW + jr + flare)).to_2d().to_3d() + Vector((0, 0, PATH_BOT))))
    for i in range(len(samples) - 1):
        m.face([tr[i], tr[i + 1], tl[i + 1], tl[i]], slot)
        m.face([br[i], bl[i], bl[i + 1], br[i + 1]], slot)
        m.face([tl[i], tl[i + 1], bl[i + 1], bl[i]], slot)
        m.face([tr[i], br[i], br[i + 1], tr[i + 1]], slot)
    m.face([tl[0], bl[0], br[0], tr[0]], slot)
    m.face([tl[-1], tr[-1], br[-1], bl[-1]], slot)


def ccw_xy(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0 else pts[::-1]


def flags_along(m, pts):
    for (x, y), r in pts:
        flag(m, stone_poly(m.rnd, x, y, r, n=7, rough=0.2, sx=1.0, sy=0.82), "Flag", z0=PATH_TOP - 0.02,
             z1=FLAG_TOP + m.rnd.uniform(-0.008, 0.008), bevel=0.86)


def build_path_straight():
    m = Mesh("SM_Street_Path_Straight", ["Dirt", "Flag"], seed=23)
    k = 8
    strip(m, [(Vector((-1 + 2 * i / k, 0, 0)), Vector((0, 1, 0))) for i in range(k + 1)], "Dirt")
    flags_along(m, [((-0.68, 0.2), 0.3), ((-0.12, -0.18), 0.33), ((0.42, 0.24), 0.3), ((0.78, -0.4), 0.2),
                    ((-0.5, -0.5), 0.17)])
    return [m.finish()]


def build_path_curve():
    m = Mesh("SM_Street_Path_Curve", ["Dirt", "Flag"], seed=24)
    r, k = 2 * GRID, 14
    s = []
    for i in range(k + 1):
        t = math.pi / 2 * i / k
        s.append((Vector((r * math.cos(t), r * math.sin(t), 0)), Vector((math.cos(t), math.sin(t), 0))))
    strip(m, s, "Dirt", wob=0.08)
    fl = []
    for i, (deg, off, rad) in enumerate(((8, 0.2, 0.3), (24, -0.2, 0.33), (40, 0.22, 0.3), (56, -0.18, 0.33),
                                         (72, 0.22, 0.3), (86, -0.3, 0.2), (31, 0.55, 0.18), (64, -0.55, 0.17))):
        t = math.radians(deg)
        fl.append((((r + off) * math.cos(t), (r + off) * math.sin(t)), rad))
    flags_along(m, fl)
    return [m.finish()]


def build_path_end():
    m = Mesh("SM_Street_Path_End", ["Dirt", "Flag"], seed=25)
    straight, n = 0.55, 9
    top, bot = [(0.0, -PATH_HW)], [(0.0, -PATH_HW - 0.1)]
    for x in (0.28, straight):
        j = m.rnd.uniform(-0.06, 0.06)
        top.append((x, -PATH_HW - j))
        bot.append((x, -PATH_HW - j - 0.1))
    for i in range(1, n):
        a = -math.pi / 2 + math.pi * i / n
        rr = PATH_HW * (1 + m.rnd.uniform(-0.08, 0.06))
        top.append((straight + rr * 0.95 * math.cos(a), rr * math.sin(a)))
        bot.append((straight + (rr + 0.1) * 0.95 * math.cos(a), (rr + 0.1) * math.sin(a)))
    for x in (straight, 0.28):
        j = m.rnd.uniform(-0.06, 0.06)
        top.append((x, PATH_HW + j))
        bot.append((x, PATH_HW + j + 0.1))
    top.append((0.0, PATH_HW))
    bot.append((0.0, PATH_HW + 0.1))
    slab_ring(m, top, bot, PATH_TOP, PATH_BOT, "Dirt")
    flags_along(m, [((0.3, 0.22), 0.3), ((0.88, -0.14), 0.28), ((0.3, -0.5), 0.17)])
    return [m.finish()]


def build_cobble():
    m = Mesh("SM_Street_Cobble_Tile", ["Cobble", "Light", "Grout"], seed=26)
    half = GRID / 2
    sq = [(-half, -half), (half, -half), (half, half), (-half, half)]
    slab_ring(m, sq, sq, PATH_TOP, -0.08, "Grout")
    rows, gap = 5, 0.045
    rw = GRID / rows
    for r in range(rows):
        y0 = -half + r * rw
        x = -half
        lens = [m.rnd.uniform(0.18, 0.26)] if r % 2 else []
        while sum(lens) < GRID - 0.001:
            lens.append(m.rnd.uniform(0.36, 0.5))
        lens[-1] -= sum(lens) - GRID
        if lens[-1] < 0.16:                     # fold a sliver into its neighbour
            lens[-2] += lens.pop()
        for ln in lens:
            x0, x1 = x + gap / 2, x + ln - gap / 2
            yy0, yy1 = y0 + gap / 2, y0 + rw - gap / 2
            j = lambda: m.rnd.uniform(-0.012, 0.012)
            c1, c2 = m.rnd.uniform(0.04, 0.09), m.rnd.uniform(0.04, 0.09)
            if m.rnd.random() < 0.5:            # cut two opposite corners: a rounded, hand-laid stone
                foot = [(x0 + c1, yy0), (x1, yy0), (x1, yy1 - c2), (x1 - c2, yy1), (x0, yy1), (x0, yy0 + c1)]
            else:
                foot = [(x0, yy0), (x1 - c1, yy0), (x1, yy0 + c1), (x1, yy1), (x0 + c2, yy1), (x0, yy1 - c2)]
            foot = [(min(max(px + j(), -half), half), min(max(py + j(), -half), half)) for px, py in foot]
            hgt = FLAG_TOP + m.rnd.uniform(-0.005, 0.02)
            flag(m, foot, "Light" if m.rnd.random() < 0.28 else "Cobble", z0=PATH_TOP - 0.01, z1=hgt, bevel=0.8)
            x += ln
    return [m.finish(), collision_box("SM_Street_Cobble_Tile", (GRID, GRID, 0.12), (0, 0, -0.02))]


# ---- planter -------------------------------------------------------------------------------------------------------
def build_planter():
    m = Mesh("SM_Street_Planter", ["Box", "Soil", "Leaf", "Flower"], seed=27)
    S, H = 0.96, 0.56
    for x in (-1, 1):
        for y in (-1, 1):
            rbox(m, (x * (S / 2 - 0.05), y * (S / 2 - 0.05), (H + 0.04) / 2), (0.12, 0.12, H + 0.04), "Box",
                 chamfer=0.018, jitter=0.005)
    for i, z in enumerate((0.15, 0.4)):
        for k in range(4):
            a = 90 * k
            u = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * (S / 2 - 0.04)
            rbox(m, (u.x, u.y, z), (0.06, S - 0.14, 0.26), "Box", rz=a + m.rnd.uniform(-0.8, 0.8),
                 chamfer=0.016, jitter=0.006)
    rbox(m, (0, 0, H - 0.06), (S - 0.12, S - 0.12, 0.08), "Soil")
    bc, br = Vector((0.0, 0.0, 0.7)), Vector((0.43, 0.43, 0.36))
    hull(m, blob(m.rnd, bc, br, n=18, rough=0.06, zmin=H - 0.04), "Leaf")
    for i in range(7):
        a = 2 * math.pi * i / 7 + m.rnd.uniform(-0.2, 0.2)
        el = m.rnd.uniform(0.3, 1.1)
        nrm = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        p = bc + Vector((nrm.x * br.x, nrm.y * br.y, nrm.z * br.z)) * 0.9
        # a flat five-petal button facing out of the bush
        u = nrm.orthogonal().normalized()
        v = nrm.cross(u)
        pts = []
        for k in range(5):
            t = 2 * math.pi * k / 5
            pts += [p + (u * math.cos(t) + v * math.sin(t)) * 0.085 + nrm * d for d in (-0.01, 0.035)]
        hull(m, pts, "Flower")
    return [m.finish(), collision_box("SM_Street_Planter", (0.94, 0.94, 0.95), (0, 0, 0.475))]


# ---- market stall --------------------------------------------------------------------------------------------------
def build_stall():
    m = Mesh("SM_Street_Awning_Stall", ["Wood", "Awning", "Stripe", "Goods"], seed=28)
    LY = 1.45
    # counter: body with vertical front planks and an overhanging top
    rbox(m, (0.42, 0, 0.46), (0.62, 2 * LY - 0.1, 0.92), "Wood")
    for i in range(6):
        y = -LY + 0.05 + (2 * LY - 0.1) * (i + 0.5) / 6
        rbox(m, (0.75, y, 0.46), (0.05, (2 * LY - 0.1) / 6 - 0.03, 0.86), "Wood", rz=m.rnd.uniform(-1, 1),
             chamfer=0.015, jitter=0.006)
    rbox(m, (0.46, 0, 0.95), (0.8, 2 * LY + 0.1, 0.07), "Wood", chamfer=0.02)
    # posts
    for y in (-LY, LY):
        rbox(m, (0.72, y, 1.1), (0.12, 0.12, 2.2), "Wood", chamfer=0.018, jitter=0.006)
        rbox(m, (-0.78, y, 1.32), (0.12, 0.12, 2.64), "Wood", chamfer=0.018, jitter=0.006)
        bar(m, (-0.78, y, 2.56), (0.72, y, 2.14), 0.1, 0.1, "Wood", up=(0, 1, 0))    # side rafter
    # striped awning sloping down to the front, scalloped valance
    x0, z0, x1, z1 = -0.92, 2.7, 1.02, 2.16
    run = math.hypot(x1 - x0, z1 - z0)
    ang = math.degrees(math.atan2(z0 - z1, x1 - x0))
    k = 6
    w = (2 * LY + 0.2) / k
    for i in range(k):
        y = -LY - 0.1 + w * (i + 0.5)
        sl = "Awning" if i % 2 == 0 else "Stripe"
        rbox(m, ((x0 + x1) / 2, y, (z0 + z1) / 2 + 0.07), (run, w + 0.002, 0.06), sl, ry=ang, chamfer=0.012)
        flap = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, -0.17), (w * 0.3, -0.27), (0.0, -0.3), (-w * 0.3, -0.27),
                (-w / 2, -0.17)]
        sheet(m, flap, (0, 1, 0), (0, 0, 1), (1, 0, 0), (x1 + 0.0, y, z1 + 0.09), 0.04, sl)
    # goods: low crates of fruit on the counter
    for cy, cx in ((-0.85, 0.42), (0.05, 0.5), (0.9, 0.4)):
        rbox(m, (cx, cy, 1.04), (0.46, 0.56, 0.12), "Wood", rz=m.rnd.uniform(-6, 6), chamfer=0.02)
        for j, (dx, dy, dz) in enumerate(((-0.1, -0.13, 0), (0.1, -0.12, 0), (-0.08, 0.13, 0), (0.1, 0.12, 0),
                                          (0.0, 0.0, 0.1))):
            hull(m, blob(m.rnd, (cx + dx, cy + dy, 1.19 + dz), (0.13, 0.13, 0.11), n=12, rough=0.04), "Goods")
    counter = [(x, y, z) for x in (0.1, 0.84) for y in (-LY - 0.06, LY + 0.06) for z in (0.0, 1.0)]
    posts = [[(x, y + dy, z) for x in (-0.84, -0.72) for dy in (-0.06, 0.06) for z in (0.0, 2.6)] for y in (-LY, LY)]
    return [m.finish()] + collision_hulls("SM_Street_Awning_Stall", [counter] + posts)


ASSETS = [
    Asset("SM_Street_LampPost", build_lamp,
          {"Iron": mi("PropMetalDark"), "Lamp": mi("PropGlowWarm"), "Cap": mi("PropMetalDark")}),
    Asset("SM_Street_Bench", build_bench, {"Plank": mi("PropWoodLight"), "Iron": mi("PropMetalDark")}),
    Asset("SM_Street_Signpost", build_signpost,
          {"Post": mi("PropWoodMid"), "Board": mi("PropWoodLight"), "Paint": mi("PropTrimWhite")}),
    Asset("SM_Street_Mailbox", build_mailbox, {"Box": mi("PropRed"), "Post": mi("PropWoodMid"), "Flag": mi("PropYellow")}),
    Asset("SM_Street_Well", build_well, {"Stone": mi("PropStoneLight"), "Wood": mi("PropWoodMid"),
                                         "Roof": mi("PropRoofRed"), "Rope": mi("PropRope"), "Water": mi("PropWater")}),
    Asset("SM_Street_Fountain", build_fountain,
          {"Stone": mi("PropStoneLight"), "Trim": mi("PropStoneMid"), "Water": mi("PropWaterShallow")}),
    Asset("SM_Street_Fence_Picket", build_picket, {"Picket": mi("PropTrimWhite"), "Rail": mi("PropTrimWhite")}),
    Asset("SM_Street_Fence_PicketGate", build_gate, {"Picket": mi("PropTrimWhite"), "Hinge": mi("PropMetalDark")}),
    Asset("SM_Street_Fence_PicketGate_Leaf", build_gate_leaf,
          {"Picket": mi("PropTrimWhite"), "Hinge": mi("PropMetalDark")}),
    Asset("SM_Street_Fence_Rail", build_rail_fence, {"Post": mi("PropWoodMid"), "Rail": mi("PropWoodLight")}),
    Asset("SM_Street_Wall_Stone", build_wall,
          {"Stone": mi("PropStoneLight"), "Dark": mi("PropStoneMid"), "Moss": mi("PropMoss")}),
    Asset("SM_Street_Wall_Pillar", build_wall_pillar,
          {"Stone": mi("PropStoneLight"), "Dark": mi("PropStoneMid"), "Moss": mi("PropMoss")}),
    Asset("SM_Street_Path_Straight", build_path_straight, {"Dirt": mi("PropDirt"), "Flag": mi("PropCobble")}),
    Asset("SM_Street_Path_Curve", build_path_curve, {"Dirt": mi("PropDirt"), "Flag": mi("PropCobble")}),
    Asset("SM_Street_Path_End", build_path_end, {"Dirt": mi("PropDirt"), "Flag": mi("PropCobble")}),
    Asset("SM_Street_Cobble_Tile", build_cobble, {"Cobble": mi("PropCobble"), "Light": mi("PropStoneLight"),
                                                  "Grout": mi("PropStoneDark")}),
    Asset("SM_Street_Planter", build_planter, {"Box": mi("PropWoodMid"), "Soil": mi("PropDirt"),
                                               "Leaf": mi("PropLeafMid"), "Flower": mi("PropFlowerYellow")}),
    Asset("SM_Street_Awning_Stall", build_stall, {"Wood": mi("PropWoodLight"), "Awning": mi("PropRed"),
                                                  "Stripe": mi("PropWhite"), "Goods": mi("PropOrange")}),
]
