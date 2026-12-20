"""Yard pack: a suburban back garden (general purpose, normal human scale: the 0.5 m ball reads as a football).

Used for Mole in One (back garden), outdoor Wet Paint / Ducks in a Row, lobby and board garden corners and Toybox
Circuit outdoor bits. Chunky, faceted, toy-like; flat tops where a ball may roll. Front faces +X. The fence and the
patio tile sit on the 2 m grid of props_street. Pivots are at the centre of the foot (z = 0 on the ground) unless
noted.

  * SM_Yard_Molehill        2.0 x 2.0 x 0.39  dirt mound with a 0.6 m ball cup in the top (floor at ground level),
                                              turf skirt, clods. Collision: 6 hulls round the rim (the cup stays open).
  * SM_Yard_Mole            0.55 x 0.58 x 0.5 cartoon mole popping up out of a soil collar, pink snout to +X, big
                                              white eyes, pink spade paws with pale claws. Sits in the cup.
                                              Collision: 1 hull.
  * SM_Yard_TurfRidge       4.0 x 1.1 x 0.39  lumpy turf ridge pushed up by a tunnelling mole, cracked dirt crest.
                                              Along X, joints at x = +-2 (identical end sections). Collision: 1 hull.
  * SM_Yard_Gnome           0.7 x 0.4 x 0.9   garden gnome fishing: pointed hat, beard, rod held out to +X with a
                                              float on the line. Collision: 1 hull (body only).
  * SM_Yard_FlowerBed       2.0 x 1.0 x 0.76  raised two-course sleeper bed, flat 0.3 m edge tops, soil, leaf clumps
                                              and star flowers. Collision: 1 box to sleeper height.
  * SM_Yard_FlowerBed_Square 1.0 x 1.0 x 0.7  the same bed, square (corners and ends). Collision: 1 box.
  * SM_Yard_Birdbath        0.7 x 0.7 x 1.13  stone baluster birdbath, water in the bowl, a bird on the rim.
                                              Collision: 1 hull.
  * SM_Yard_Greenhouse      4.0 x 3.0 x 2.85  glass greenhouse on a brick dwarf wall, ridge along X, door in the +X
                                              gable swung open, staging and pots inside. Collision: 1 hull (closed).
  * SM_Yard_HoseReel        2.9 x 0.85 x 0.85  hose reel cart (pivot: centre of the reel's foot), hose snaking out to
                                              +X on the lawn with a spray gun. Collision: 1 hull (reel only).
  * SM_Yard_WateringCan     0.7 x 0.25 x 0.45 watering can, long spout with rose to +X. Collision: 1 hull.
  * SM_Yard_Fence_Panel     0.15 x 2.0 x 1.8  lap-board fence panel ALONG Y, boards face +X, one post at y = -1,
                                              front end battens, gravel board. Place panels every 2 m along Y; end a run with a Fence_Post at
                                              the +1 end. Collision: 1 box.
  * SM_Yard_Fence_Post      0.14 x 0.14 x 1.9 the fence post alone (ends a run). Collision: 1 box.
  * SM_Yard_HouseBack       1.2 x 8.4 x 6.05  back of a house along Y facing +X: brick wall (face at x = 0, flat back
                                              at x = -0.6), patio doors, kitchen and upstairs windows, stone quoins,
                                              drainpipe, gutter, slate eaves, back step (0.17 m). Collision: 2 boxes
                                              (wall, step).
  * SM_Yard_Patio_Tile      2.0 x 2.0 x 0.1   four bevelled paving slabs with joints. Origin at the TOP surface
                                              centre (slabs top at z = 0, bed down to -0.1). Collision: 1 box.
  * SM_Yard_Patio_TileB     2.0 x 2.0 x 0.1   same tile laid as one long slab, one square and four small squares.
                                              Collision: 1 box. Slabs in both tiles sit slightly tilted and sunk.
  * SM_Yard_WashingLine     1.75 x 1.75 x 2.15  rotary washing line, shirt, trousers, towel, socks. Origin at the foot of
                                              the pole. Collision: 1 hull (pole only; clothes hang above 1.2 m).
  * SM_Yard_Barbecue        0.9 x 0.8 x 1.5   kettle barbecue on three legs, lid propped open at the back, glowing
                                              coals, sausages on the grill. Collision: 1 hull (bowl and legs).
  * SM_Yard_PaddlingPool    2.6 x 2.6 x 0.56  inflatable pool: three puffy rings, shallow water, a rubber duck.
                                              Collision: 8 hulls round the ring, none over the water.
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from dock import loft, beam
from graveyard import limb
from magma import hull, blob, prism, ccw, obox

# TUNE
GRID = 2.0              # fence and patio module, m
FENCE_H = 1.8           # fence board top, m
CUP_R = 0.32            # molehill cup radius at the floor (ball is 0.25)
MOUND_H = 0.34          # molehill rim height
RIDGE_H = 0.3           # turf ridge crest height
BED_H = 0.3             # flower bed sleeper top
POOL_R = 1.2            # paddling pool ring centre radius
POOL_TUBE = 0.1         # paddling pool tube radius

EXTRA_COLOURS = {
    "PropYardMoleFur": ((0.06, 0.045, 0.05), 0.08, 0.0, 1.0),
    "PropYardSoil": ((0.07, 0.035, 0.02), 0.15, 0.0, 1.0),      # dark turned soil (beds, the molehill cup)
}

NO_COLLISION = []


# ---- helpers -------------------------------------------------------------------------------------------------------
def _mark(m):
    return set(m.bm.verts)


def _xform(m, mark, move=(0, 0, 0), rot=(0, 0, 0), pivot=(0, 0, 0), scale=(1, 1, 1)):
    """Scale and rotate (degrees, X then Y then Z) about `pivot` every vertex added since `mark`, then put the pivot
    at `move`."""
    R = (Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y")
         @ Matrix.Rotation(math.radians(rot[0]), 3, "X"))
    p, mv = Vector(pivot), Vector(move)
    for v in m.bm.verts:
        if v not in mark:
            d = v.co - p
            v.co = R @ Vector((d.x * scale[0], d.y * scale[1], d.z * scale[2])) + mv


def rbox(m, centre, size, slot, rot=(0, 0, 0), chamfer=0.0, jitter=0.0, top_slot=None):
    mark = _mark(m)
    if chamfer > 0:
        chamfer_box(m, (0, 0, 0), size, chamfer, slot, top_slot=top_slot, jitter=jitter)
    else:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        j = (lambda: m.rnd.uniform(-jitter, jitter)) if jitter else (lambda: 0.0)
        v = [m.bm.verts.new((sx * hx + j(), sy * hy + j(), sz * hz + j()))
             for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for k, f in enumerate(((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))):
            m.face([v[i] for i in f], (top_slot or slot) if k == 1 else slot)
    _xform(m, mark, move=centre, rot=rot)


def bar(m, a, b, w, h, slot, up=(0, 0, 1)):
    """Square-section bar from a to b (w across, h along `up`)."""
    a, b = Vector(a), Vector(b)
    xd = (b - a).normalized()
    yd = Vector(up).cross(xd).normalized()
    obox(m, (a + b) / 2, xd, yd, ((b - a).length, w, h), slot)


def sheet(m, outline, axis_a, axis_b, origin, thick, slot):
    """Extrude a 2D outline (u, v) in the plane of axis_a, axis_b by `thick` (centred), any simple polygon."""
    A, B, O = Vector(axis_a), Vector(axis_b), Vector(origin)
    N = A.cross(B).normalized()
    outline = ccw(outline)
    rings = [add_ring(m, [O + A * u + B * v + N * s for u, v in outline]) for s in (-thick / 2, thick / 2)]
    cap(m, rings[0], slot, up=False, fill=True)
    bridge(m, rings[0], rings[1], slot)
    cap(m, rings[1], slot, fill=True)


def lathe(m, n, levels, centre=(0, 0, 0), sx=1.0, sy=1.0, turn=0.0, rough=0.0):
    """Closed round body from levels [(radius, z, slot of the band to the next level)], bottom up. A radius of 0
    at the first or last level makes a point (apex). sx / sy squash it into an ellipse; rough wobbles each vertex."""
    loops = []
    for r, z, _ in levels:
        if r <= 0:
            loops.append([m.bm.verts.new((centre[0], centre[1], centre[2] + z))])
            continue
        pts = []
        for i in range(n):
            a = math.radians(turn + 360.0 * i / n)
            k = 1 + m.rnd.uniform(-rough, rough) if rough else 1.0
            pts.append((centre[0] + r * k * sx * math.cos(a), centre[1] + r * k * sy * math.sin(a), centre[2] + z))
        loops.append(add_ring(m, pts))
    if len(loops[0]) > 1:
        cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(loops) - 1):
        a, b, sl = loops[i], loops[i + 1], levels[i][2]
        if len(a) == 1:
            for k in range(n):
                m.face((b[(k + 1) % n], b[k], a[0]), sl)
        elif len(b) == 1:
            for k in range(n):
                m.face((a[k], a[(k + 1) % n], b[0]), sl)
        else:
            bridge(m, a, b, sl)
    if len(loops[-1]) > 1:
        cap(m, loops[-1], levels[-1][2])


def torus(m, centre, R, r, n_major, n_minor, slot, wob=0.0, turn=0.0, minor_turn=0.0):
    rings = []
    for i in range(n_major):
        a = math.radians(turn) + 2 * math.pi * i / n_major
        k = 1 + m.rnd.uniform(-wob, wob) if wob else 1.0
        ring = []
        for j in range(n_minor):
            b = math.radians(minor_turn) + 2 * math.pi * j / n_minor
            rr = R + r * k * math.cos(b)
            ring.append((centre[0] + rr * math.cos(a), centre[1] + rr * math.sin(a), centre[2] + r * k * math.sin(b)))
        rings.append(add_ring(m, ring))
    for i in range(n_major):
        bridge(m, rings[i], rings[(i + 1) % n_major], slot)


def _catmull(pts, k):
    """Catmull-Rom resample of a polyline, k points per segment (keeps the ends)."""
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(k):
            t = j / k
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out


def tube(m, pts, radius, slot, n=6, smooth=1, up=(0, 0, 1)):
    """Round bar along a bent line with parallel-transported rings (no twisting, unlike limb). smooth > 1
    resamples the line as a curve with that many rings per segment."""
    pts = [Vector(p) for p in pts]
    if smooth > 1:
        pts = _catmull(pts, smooth)
    t = (pts[1] - pts[0]).normalized()
    u = t.cross(Vector(up))
    if u.length < 1e-4:
        u = t.cross(Vector((1, 0, 0)))
    u.normalize()
    loops = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        loops.append(add_ring(m, [p + (u * math.cos(2 * math.pi * k / n + math.pi / n)
                                       + v * math.sin(2 * math.pi * k / n + math.pi / n)) * radius for k in range(n)]))
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


def lump(m, centre, radii, slot, n=9, rough=0.2, zmin=None):
    hull(m, blob(m.rnd, centre, radii, n=n, rough=rough, zmin=zmin), slot)


def star(m, cx, cy, z, r_out, thick, slot, points=5, turn=None, centre_slot=None):
    """Flat five-petal flower head (star prism) with an optional raised centre."""
    t0 = m.rnd.uniform(0, 72) if turn is None else turn
    pts = []
    for i in range(points * 2):
        a = math.radians(t0 + 180.0 * i / points)
        r = r_out if i % 2 == 0 else r_out * 0.5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    prism(m, ccw(pts), z, z + thick, slot)
    if centre_slot:
        lathe(m, 4, [(r_out * 0.34, z + thick - 0.005, centre_slot), (0.0, z + thick + 0.02, centre_slot)],
              centre=(cx, cy, 0), turn=t0)


def ring_pts(n, r, z, cx=0.0, cy=0.0, turn=0.0):
    return [(cx + r * math.cos(math.radians(turn + 360.0 * i / n)), cy + r * math.sin(math.radians(turn + 360.0 * i / n)), z)
            for i in range(n)]


# ---- molehill and mole ---------------------------------------------------------------------------------------------
# (radius, height) from the lawn edge up over the rim and down the cup wall to the floor
MOUND = [(0.95, -0.02, "Grass"), (0.8, 0.07, "Dirt"), (0.62, 0.2, "Dirt"), (0.47, 0.31, "Dirt"),
         (0.38, MOUND_H, "Dirt"), (CUP_R + 0.02, 0.26, "Hole"), (CUP_R, 0.02, "Hole")]


def _mound_z(r):
    prof = [(rr, z) for rr, z, _ in MOUND[:5]]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if r1 <= r <= r0:
            return z0 + (z1 - z0) * (r0 - r) / (r0 - r1)
    return 0.0


def build_molehill():
    m = Mesh("SM_Yard_Molehill", ["Dirt", "Grass", "Hole"], seed=3)
    n = 12
    rings = []
    for i, (r, z, _) in enumerate(MOUND):
        jr = 0.07 if i < 3 else 0.03 if i < 5 else 0.0
        jz = 0.025 if 0 < i < 5 else 0.0
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n + (0.13 if i % 2 else 0.0)
            rr = r * (1 + m.rnd.uniform(-jr, jr))
            pts.append((rr * math.cos(a), rr * math.sin(a), z + m.rnd.uniform(-jz, jz)))
        rings.append(add_ring(m, pts))
    for i in range(len(rings) - 1):
        bridge(m, rings[i], rings[i + 1], MOUND[i][2])
    cap(m, rings[-1], "Hole")
    cap(m, rings[0], "Dirt", up=False)
    # heaped soil lumps round the lip, clods rolled down the slope
    for k in range(3):                         # torn turf lying flat on the lawn
        a = 2 * math.pi * k / 3 + 0.9 + m.rnd.uniform(-0.3, 0.3)
        r = m.rnd.uniform(1.02, 1.1)
        rbox(m, (r * math.cos(a), r * math.sin(a), 0.025), (0.24, 0.2, 0.05), "Dirt", top_slot="Grass",
             rot=(0, 0, math.degrees(a) + m.rnd.uniform(-20, 20)), chamfer=0.015, jitter=0.01)
    for k in range(6):
        a = 2 * math.pi * k / 6 + m.rnd.uniform(-0.25, 0.25)
        r = m.rnd.uniform(0.5, 0.56)
        s = m.rnd.uniform(0.08, 0.11)
        lump(m, (r * math.cos(a), r * math.sin(a), _mound_z(r) + s * 0.15), (s, s, s * 0.7), "Dirt", n=8, rough=0.2)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.5 + m.rnd.uniform(-0.3, 0.3)
        r = m.rnd.uniform(0.66, 0.8) if k < 4 else m.rnd.uniform(1.02, 1.15)
        s = m.rnd.uniform(0.06, 0.09)
        lump(m, (r * math.cos(a), r * math.sin(a), _mound_z(r) + s * 0.35), (s, s, s * 0.8), "Dirt", n=8, rough=0.3)
    sets = []
    for k in range(6):
        a0, a1 = 2 * math.pi * k / 6, 2 * math.pi * (k + 1) / 6
        pts = []
        for a in (a0, a1):
            for r, z in ((0.88, 0.0), (0.62, 0.17), (0.4, MOUND_H - 0.04), (0.35, MOUND_H - 0.04), (0.35, 0.0)):
                pts.append((r * math.cos(a), r * math.sin(a), z))
        sets.append(pts)
    return [m.finish()] + collision_hulls("SM_Yard_Molehill", sets)


def build_mole():
    m = Mesh("SM_Yard_Mole", ["Fur", "Nose", "Paw", "Claw", "Eye", "Pupil", "Dirt"], seed=8)
    lathe(m, 8, [(0.15, 0.0, "Fur"), (0.17, 0.12, "Fur"), (0.165, 0.27, "Fur"), (0.13, 0.39, "Fur"),
                 (0.07, 0.47, "Fur"), (0.0, 0.5, "Fur")], turn=22.5, rough=0.03)
    # long tapering snout: furry root, bare pink tip, big button nose
    limb(m, [(0.08, 0, 0.37), (0.18, 0, 0.355)], [0.085, 0.06], "Fur", n=6)
    limb(m, [(0.17, 0, 0.355), (0.26, 0, 0.345)], [0.058, 0.04], "Nose", n=6)
    lump(m, (0.28, 0, 0.35), (0.04, 0.055, 0.045), "Nose", n=10, rough=0.05)
    for s in (-1, 1):
        # big cartoon eyes: white with a black pupil, so they read on the dark fur
        lump(m, (0.135, s * 0.065, 0.425), (0.03, 0.036, 0.042), "Eye", n=10, rough=0.03)
        lump(m, (0.16, s * 0.068, 0.43), (0.014, 0.018, 0.022), "Pupil", n=6, rough=0.0)
        limb(m, [(0.02, s * 0.13, 0.25), (0.13, s * 0.19, 0.2)], [0.055, 0.042], "Fur", n=6)
        # spade paws: flat, broad, facing forward, three pale claws
        lump(m, (0.16, s * 0.2, 0.2), (0.035, 0.095, 0.085), "Paw", n=12, rough=0.06)
        for c in (-1, 0, 1):
            y = s * 0.2 + c * 0.055
            hull(m, [(0.15, y - 0.017, 0.255), (0.15, y + 0.017, 0.255), (0.185, y, 0.255),
                     (0.19, y + c * 0.008, 0.33)], "Claw")
    # loose soil collar round the base: the mole is popping out of the ground
    for k in range(7):
        a = 2 * math.pi * k / 7 + m.rnd.uniform(-0.2, 0.2)
        r = m.rnd.uniform(0.15, 0.18)
        sz = m.rnd.uniform(0.06, 0.08)
        lump(m, (r * math.cos(a), r * math.sin(a), 0.0), (sz, sz, sz * 0.75), "Dirt", n=8, rough=0.2, zmin=0.0)
    base = ring_pts(8, 0.16, 0.0) + ring_pts(8, 0.15, 0.4) + [(0.29, 0, 0.35), (0.18, 0.27, 0.2), (0.18, -0.27, 0.2)]
    return [m.finish()] + collision_hulls("SM_Yard_Mole", [base])


# ---- turf ridge ----------------------------------------------------------------------------------------------------
RIDGE_SEC = [(-0.45, -0.02), (-0.32, 0.1), (-0.16, 0.24), (0.0, 0.3), (0.16, 0.24), (0.32, 0.1), (0.45, -0.02)]


def build_turf_ridge():
    m = Mesh("SM_Yard_TurfRidge", ["Grass", "Dirt"], seed=21)
    st = 11
    rings, crack, offs = [], [], []
    for i in range(st):
        x = -GRID + 2 * GRID * i / (st - 1)
        end = i in (0, st - 1)
        h = 1.0 if end else m.rnd.uniform(0.72, 1.25)
        w = 1.0 if end else m.rnd.uniform(0.85, 1.12)
        off = 0.0 if end else 0.1 * math.sin(i * 1.1) + m.rnd.uniform(-0.03, 0.03)
        offs.append(off)
        pts = []
        for j, (y, z) in enumerate(RIDGE_SEC):
            zz = z if j in (0, 6) else z * h * RIDGE_H / 0.3 + (0 if end else m.rnd.uniform(-0.035, 0.035))
            yy = y * w + off + (0 if end or j in (0, 6) else m.rnd.uniform(-0.03, 0.03))
            pts.append((x + (0 if end else m.rnd.uniform(-0.06, 0.06)), yy, zz))
        rings.append(add_ring(m, pts))
        crack.append(2 <= i <= st - 3)
    for i in range(st - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(6):
            sl = "Dirt" if (j in (2, 3) and crack[i] and crack[i + 1]) or (j == 2 and i == 1) or (j == 3 and i == st - 3) \
                else "Grass"
            m.face((a[j], b[j], b[j + 1], a[j + 1]), sl)
        m.face((a[6], b[6], b[0], a[0]), "Grass")       # bottom
    m.face(rings[0], "Dirt")
    m.face(rings[-1][::-1], "Dirt")
    # clods kicked up along the crack
    for k in range(6):
        i = 2 + k
        x = -GRID + 2 * GRID * i / (st - 1) + m.rnd.uniform(-0.1, 0.1)
        y = offs[i] + m.rnd.uniform(-0.04, 0.04)
        s = m.rnd.uniform(0.07, 0.1)
        lump(m, (x, y, RIDGE_H * 0.9 + s * 0.2), (s, s * 0.9, s * 0.7), "Dirt", n=8, rough=0.3)
    pts = []
    for x in (-GRID + 0.02, GRID - 0.02):
        for y, z in RIDGE_SEC:
            pts.append((x, y * 0.95, max(0.0, z * 0.9)))
    return [m.finish()] + collision_hulls("SM_Yard_TurfRidge", [pts])


# ---- gnome ---------------------------------------------------------------------------------------------------------
def build_gnome():
    m = Mesh("SM_Yard_Gnome", ["Hat", "Coat", "Beard", "Face", "Boots", "Rod", "Line", "Float"], seed=5)
    for s in (-1, 1):
        rbox(m, (0.03, s * 0.065, 0.045), (0.17, 0.1, 0.09), "Boots", chamfer=0.025)
    lathe(m, 8, [(0.13, 0.08, "Coat"), (0.155, 0.16, "Coat"), (0.15, 0.3, "Coat"), (0.115, 0.44, "Coat"),
                 (0.07, 0.5, "Coat")], turn=22.5, rough=0.02)
    lathe(m, 8, [(0.158, 0.25, "Boots"), (0.155, 0.3, "Boots")], turn=22.5)           # belt
    rbox(m, (0.15, 0, 0.275), (0.03, 0.07, 0.06), "Rod", chamfer=0.008)                 # buckle
    lump(m, (0.0, 0, 0.56), (0.11, 0.11, 0.1), "Face", n=14, rough=0.05)
    lump(m, (0.115, 0, 0.555), (0.04, 0.035, 0.035), "Face", n=8, rough=0.05)           # nose
    for s in (-1, 1):
        lump(m, (0.095, s * 0.045, 0.6), (0.015, 0.015, 0.018), "Boots", n=6, rough=0.05)  # eyes
    hull(m, [(0.06, -0.1, 0.55), (0.06, 0.1, 0.55), (0.1, -0.07, 0.5), (0.1, 0.07, 0.5), (0.13, 0, 0.47),
             (0.12, 0, 0.3), (0.1, -0.05, 0.36), (0.1, 0.05, 0.36), (0.0, -0.11, 0.5), (0.0, 0.11, 0.5)], "Beard")
    limb(m, [(0.0, 0, 0.61), (-0.01, 0, 0.72), (-0.05, 0, 0.83), (-0.12, 0, 0.88)], [0.12, 0.085, 0.045, 0.012],
         "Hat", n=8)
    # arms: left hand on the belly, right hand forward holding the rod
    limb(m, [(0.0, 0.13, 0.43), (0.06, 0.15, 0.36), (0.12, 0.09, 0.33)], [0.045, 0.042, 0.038], "Coat", n=6)
    lump(m, (0.14, 0.07, 0.33), (0.035, 0.035, 0.035), "Face", n=8, rough=0.05)
    limb(m, [(0.0, -0.13, 0.43), (0.08, -0.16, 0.38), (0.16, -0.14, 0.36)], [0.045, 0.042, 0.038], "Coat", n=6)
    lump(m, (0.18, -0.13, 0.36), (0.035, 0.035, 0.035), "Face", n=8, rough=0.05)
    tip = Vector((0.5, -0.16, 0.78))
    beam(m, (0.08, -0.13, 0.3), tip, 0.014, "Rod", n=5)
    lathe(m, 6, [(0.03, -0.0, "Rod"), (0.03, 0.04, "Rod")], centre=(0.17, -0.12, 0.32))       # reel
    beam(m, tip, (0.5, -0.16, 0.12), 0.005, "Line", n=4)
    lathe(m, 6, [(0.0, 0.0, "Float"), (0.035, 0.035, "Float"), (0.035, 0.055, "Line"), (0.0, 0.09, "Line")],
          centre=(0.5, -0.16, 0.06))
    pts = ring_pts(8, 0.17, 0.0, 0.02) + ring_pts(8, 0.13, 0.5) + [(-0.05, 0, 0.85), (0.14, 0, 0.5)]
    return [m.finish()] + collision_hulls("SM_Yard_Gnome", [pts])


# ---- flower bed ----------------------------------------------------------------------------------------------------
FLOWERS = ["FlowerRed", "FlowerYellow", "FlowerPurple"]


def flower_bed(name, w, d, seed):
    def build():
        m = Mesh(name, ["Timber", "Soil", "Leaf", "Stem", "FlowerRed", "FlowerYellow", "FlowerPurple", "Centre"],
                 seed=seed)
        t, ch = 0.16, BED_H / 2
        for c in range(2):                       # two courses of sleepers, the joints swap each course
            z = ch * (c + 0.5)
            longw = w if c == 0 else w - 2 * t
            shortd = d - 2 * t if c == 0 else d
            for s in (-1, 1):
                rbox(m, (0, s * (d / 2 - t / 2), z), (longw - 0.005, t, ch - 0.006), "Timber", chamfer=0.02,
                     jitter=0.004)
                rbox(m, (s * (w / 2 - t / 2), 0, z), (t, shortd - 0.005, ch - 0.006), "Timber", chamfer=0.02,
                     jitter=0.004)
        rbox(m, (0, 0, BED_H - 0.08), (w - 2 * t + 0.02, d - 2 * t + 0.02, 0.12), "Soil", jitter=0.01)
        # leaf clumps on a loose grid, flower heads poking out of them
        nx = max(2, round((w - 0.3) / 0.5))
        ny = max(2, round((d - 0.3) / 0.45))
        k = 0
        for i in range(nx):
            for j in range(ny):
                x = (-(w - 2 * t) / 2 + (w - 2 * t) * (i + 0.5) / nx) + m.rnd.uniform(-0.05, 0.05)
                y = (-(d - 2 * t) / 2 + (d - 2 * t) * (j + 0.5) / ny) + m.rnd.uniform(-0.04, 0.04)
                r = m.rnd.uniform(0.18, 0.22) * (0.85 if nx * ny == 4 else 1.0)
                top = BED_H + r * 1.1
                lump(m, (x, y, BED_H + r * 0.4), (r, r, r * 0.75), "Leaf", n=10, rough=0.18, zmin=BED_H - 0.04)
                for f in range(3):
                    a = m.rnd.uniform(0, 2 * math.pi) if f == 0 else a + 2.1 + m.rnd.uniform(-0.3, 0.3)
                    fr = m.rnd.uniform(0.05, r * 0.6)
                    fx, fy = x + fr * math.cos(a), y + fr * math.sin(a)
                    fz = BED_H + r * 0.4 + r * 0.7 * math.sqrt(max(0.0, 1 - (fr / r) ** 2)) - 0.02
                    star(m, fx, fy, fz, m.rnd.uniform(0.07, 0.09), 0.03, FLOWERS[k % 3], centre_slot="Centre")
                    k += 1
                if (i + j) % 2 == 0:              # a tall spike above the clump
                    tz = top + m.rnd.uniform(0.12, 0.2)
                    beam(m, (x, y, BED_H + 0.1), (x, y, tz), 0.012, "Stem", n=4)
                    lathe(m, 6, [(0.0, tz - 0.12, FLOWERS[(k + 1) % 3]), (0.045, tz - 0.06, FLOWERS[(k + 1) % 3]),
                                 (0.0, tz + 0.03, FLOWERS[(k + 1) % 3])], centre=(x, y, 0))
                    k += 1
        return [m.finish(), collision_box(name, (w - 0.02, d - 0.02, BED_H), (0, 0, BED_H / 2))]
    return build


# ---- birdbath ------------------------------------------------------------------------------------------------------
def build_birdbath():
    m = Mesh("SM_Yard_Birdbath", ["Stone", "Water", "Bird", "Beak"], seed=9)
    lathe(m, 8, [(0.25, 0.0, "Stone"), (0.25, 0.07, "Stone"), (0.18, 0.11, "Stone"), (0.1, 0.2, "Stone"),
                 (0.135, 0.42, "Stone"), (0.075, 0.64, "Stone"), (0.11, 0.72, "Stone"), (0.3, 0.84, "Stone"),
                 (0.36, 0.9, "Stone"), (0.36, 0.96, "Stone"), (0.3, 0.97, "Stone"), (0.28, 0.91, "Water")],
          turn=22.5, rough=0.015)
    # robin-ish bird perched on the rim, facing +X
    bx, by, bz = -0.05, 0.31, 0.97
    lump(m, (bx, by, bz + 0.065), (0.08, 0.055, 0.06), "Bird", n=12, rough=0.06)
    lump(m, (bx + 0.07, by, bz + 0.12), (0.045, 0.04, 0.042), "Bird", n=10, rough=0.05)
    hull(m, [(bx + 0.105, by - 0.012, bz + 0.12), (bx + 0.105, by + 0.012, bz + 0.12), (bx + 0.105, by, bz + 0.135),
             (bx + 0.15, by, bz + 0.118)], "Beak")
    hull(m, [(bx - 0.06, by - 0.03, bz + 0.08), (bx - 0.06, by + 0.03, bz + 0.08), (bx - 0.06, by, bz + 0.05),
             (bx - 0.15, by - 0.035, bz + 0.13), (bx - 0.15, by + 0.035, bz + 0.13)], "Bird")
    hull(m, [(bx + 0.01, by - 0.05, bz + 0.04), (bx + 0.01, by + 0.05, bz + 0.04), (bx + 0.04, by, bz + 0.07),
             (bx + 0.01, by, bz + 0.0)], "Beak")          # orange breast patch
    pts = ring_pts(8, 0.24, 0.0, turn=22.5) + ring_pts(8, 0.34, 0.95, turn=22.5)
    return [m.finish()] + collision_hulls("SM_Yard_Birdbath", [pts])


# ---- greenhouse ----------------------------------------------------------------------------------------------------
GH_L, GH_W, GH_WALL, GH_EAVE, GH_RIDGE, GH_DOOR = 4.0, 3.0, 0.5, 1.85, 2.75, 0.5


def build_greenhouse():
    m = Mesh("SM_Yard_Greenhouse", ["Frame", "Glass", "Base", "Pot", "Leaf", "Soil"], seed=13)
    hx, hy, t = GH_L / 2 - 0.06, GH_W / 2 - 0.06, 0.13
    gh = GH_EAVE - GH_WALL
    # brick dwarf wall with a white coping, gap for the door at +X
    for s in (-1, 1):
        rbox(m, (0, s * hy, GH_WALL / 2), (GH_L, t, GH_WALL), "Base", jitter=0.008)
        rbox(m, (hx, s * (GH_DOOR + (hy - GH_DOOR) / 2 + 0.03), GH_WALL / 2), (t, hy - GH_DOOR + 0.07, GH_WALL),
             "Base", jitter=0.008)
    rbox(m, (-hx, 0, GH_WALL / 2), (t, GH_W - 0.1, GH_WALL), "Base", jitter=0.008)
    # glass walls: long sides, back, front either side of the door
    for s in (-1, 1):
        rbox(m, (0, s * hy, GH_WALL + gh / 2), (GH_L - 0.1, 0.03, gh), "Glass")
        rbox(m, (hx, s * (GH_DOOR + (hy - GH_DOOR) / 2), GH_WALL + gh / 2), (0.03, hy - GH_DOOR, gh), "Glass")
    rbox(m, (-hx, 0, GH_WALL + gh / 2), (0.03, GH_W - 0.12, gh), "Glass")
    gable = [(-hy, GH_EAVE), (hy, GH_EAVE), (0, GH_RIDGE - 0.02)]
    for x in (-hx, hx):
        sheet(m, gable, (0, 1, 0), (0, 0, 1), (x, 0, 0), 0.03, "Glass")
    # roof glass
    slope = Vector((0, hy, GH_EAVE - GH_RIDGE))
    for s in (-1, 1):
        d = Vector((0, -s * hy, GH_RIDGE - GH_EAVE)).normalized()
        mid = Vector((0, s * hy / 2, (GH_EAVE + GH_RIDGE) / 2 + 0.01))
        obox(m, mid, (1, 0, 0), d, (GH_L + 0.1, slope.length + 0.08, 0.03), "Glass")
    # frame: coping, eaves, ridge, posts, glazing bars and the roof bars over the glass
    f = 0.075
    for s in (-1, 1):
        rbox(m, (0, s * hy, GH_WALL + 0.02), (GH_L + 0.04, t + 0.04, 0.05), "Frame")
        rbox(m, (0, s * hy, GH_EAVE), (GH_L + 0.12, 0.11, 0.09), "Frame")
        rbox(m, (-hx, s * (hy / 2), GH_WALL + 0.02), (t + 0.04, hy + 0.06, 0.05), "Frame")
        rbox(m, (hx, s * (GH_DOOR + (hy - GH_DOOR) / 2), GH_WALL + 0.02), (t + 0.04, hy - GH_DOOR + 0.06, 0.05), "Frame")
    rbox(m, (0, 0, GH_RIDGE + 0.02), (GH_L + 0.16, 0.11, 0.1), "Frame")
    xs = [-hx, -hx / 2, 0.0, hx / 2, hx]
    for x in xs:
        for s in (-1, 1):
            rbox(m, (x, s * hy, GH_WALL + gh / 2), (f, f + 0.03, gh), "Frame")
            d = Vector((0, -s * hy, GH_RIDGE - GH_EAVE)).normalized()
            mid = Vector((x, s * hy / 2, (GH_EAVE + GH_RIDGE) / 2 + 0.05))
            obox(m, mid, (1, 0, 0), d, (f, slope.length + 0.1, 0.06), "Frame")
    for s in (-1, 1):                          # gable verticals and door posts
        rbox(m, (-hx, s * hy / 2, GH_WALL + (GH_EAVE + 0.4 - GH_WALL) / 2), (f + 0.03, f, GH_EAVE + 0.4 - GH_WALL),
             "Frame")
        rbox(m, (hx, s * GH_DOOR, GH_EAVE / 2), (f + 0.04, f + 0.02, GH_EAVE), "Frame")
        for x in (-hx, hx):                    # gable rakes
            a, b = Vector((x, s * (hy + 0.04), GH_EAVE)), Vector((x, 0, GH_RIDGE + 0.02))
            bar(m, a, b, f + 0.03, f, "Frame", up=(0, -s * 0.7, 0.7))
    rbox(m, (hx, 0, GH_EAVE), (0.11, GH_W - 0.05, 0.09), "Frame")
    rbox(m, (-hx, 0, GH_EAVE), (0.11, GH_W - 0.05, 0.09), "Frame")
    # door, hinged on its +Y post and swung 75 degrees outward
    mk = _mark(m)
    dw, dh = 2 * GH_DOOR - 0.08, GH_EAVE - 0.06
    for y in (-0.03, -dw + 0.03):
        rbox(m, (0, y, dh / 2 + 0.02), (0.06, 0.06, dh), "Frame")
    for z in (0.05, 0.55, dh - 0.01):
        rbox(m, (0, -dw / 2, z), (0.06, dw, 0.07), "Frame")
    rbox(m, (0, -dw / 2, dh / 2 + 0.02), (0.025, dw - 0.06, dh - 0.06), "Glass")
    rbox(m, (0.05, -dw + 0.09, 0.95), (0.04, 0.03, 0.12), "Frame")
    _xform(m, mk, move=(hx + 0.04, GH_DOOR - 0.04, 0), rot=(0, 0, 75))
    # staging down both sides with pots
    for s in (-1, 1):
        y = s * (hy - 0.42)
        rbox(m, (-0.2, y, 0.78), (GH_L - 0.8, 0.55, 0.05), "Frame")
        for x in (-hx + 0.25, -0.2, hx - 0.65):
            for yy in (y - 0.22, y + 0.22):
                rbox(m, (x, yy, 0.38), (0.05, 0.05, 0.76), "Frame")
        for i, x in enumerate((-1.3, -0.5, 0.3, 1.0)):
            px, py = x + m.rnd.uniform(-0.1, 0.1), y + m.rnd.uniform(-0.1, 0.1)
            lathe(m, 6, [(0.08, 0.805, "Pot"), (0.11, 0.95, "Pot"), (0.09, 0.95, "Soil")], centre=(px, py, 0))
            lump(m, (px, py, 1.03), (0.13, 0.13, 0.11), "Leaf", n=9, rough=0.2)
    for p in ((1.2, 0.0), (0.7, 0.15)):        # pots on the floor by the door
        lathe(m, 6, [(0.12, 0.0, "Pot"), (0.16, 0.22, "Pot"), (0.13, 0.22, "Soil")], centre=(p[0], p[1], 0))
        lump(m, (p[0], p[1], 0.33), (0.18, 0.18, 0.16), "Leaf", n=10, rough=0.2)
    pts = [(x, y, z) for x in (-GH_L / 2 + 0.03, GH_L / 2 - 0.03) for y in (-GH_W / 2 + 0.03, GH_W / 2 - 0.03)
           for z in (0.0, GH_EAVE)] + [(x, 0, GH_RIDGE) for x in (-GH_L / 2 + 0.03, GH_L / 2 - 0.03)]
    return [m.finish()] + collision_hulls("SM_Yard_Greenhouse", [pts])


# ---- hose reel -----------------------------------------------------------------------------------------------------
HOSE_PATH = [(0.05, 0.02, 0.17), (0.3, 0.05, 0.04), (0.6, 0.18, 0.04), (0.9, 0.38, 0.04), (1.2, 0.36, 0.04),
             (1.45, 0.12, 0.04), (1.62, -0.18, 0.04), (1.85, -0.38, 0.04), (2.1, -0.34, 0.04), (2.3, -0.12, 0.04)]


def build_hose_reel():
    m = Mesh("SM_Yard_HoseReel", ["Reel", "Hose", "Nozzle", "Wheel"], seed=17)
    c = (0.0, 0.0, 0.4)
    for s in (-1, 1):                            # side plates
        beam(m, (0, s * 0.2, c[2]), (0, s * 0.245, c[2]), 0.3, "Reel", n=10)
    beam(m, (0, -0.2, c[2]), (0, 0.2, c[2]), 0.17, "Reel", n=10)
    for k in range(5):                           # wound coils
        y = -0.16 + 0.08 * k
        mk = _mark(m)
        torus(m, (0, 0, 0), 0.2, 0.042, 10, 5, "Hose", turn=18 * k)
        _xform(m, mk, move=(0, y, c[2]), rot=(90, 0, 0))
    beam(m, (0, -0.33, c[2]), (0, 0.33, c[2]), 0.035, "Nozzle", n=6)            # axle
    # frame: A legs, back feet, front wheels, handle
    for s in (-1, 1):
        y = s * 0.3
        bar(m, (0, y, c[2]), (-0.32, y, 0.03), 0.05, 0.05, "Reel", up=(0, 1, 0))
        bar(m, (0, y, c[2]), (0.24, y, 0.14), 0.05, 0.05, "Reel", up=(0, 1, 0))
        bar(m, (-0.05, y, c[2] + 0.05), (-0.38, y, 0.8), 0.05, 0.05, "Reel", up=(0, 1, 0))
        beam(m, (0.24, s * 0.33, 0.13), (0.24, s * 0.4, 0.13), 0.13, "Wheel", n=8)
        beam(m, (0.24, s * 0.32, 0.13), (0.24, s * 0.42, 0.13), 0.05, "Reel", n=6)
    bar(m, (-0.32, -0.3, 0.05), (-0.32, 0.3, 0.05), 0.05, 0.05, "Reel")
    beam(m, (0.24, -0.33, 0.13), (0.24, 0.33, 0.13), 0.02, "Nozzle", n=5)
    beam(m, (-0.38, -0.33, 0.8), (-0.38, 0.33, 0.8), 0.035, "Hose", n=6)        # grip
    # hose off the bottom of the drum, snaking across the lawn
    tube(m, HOSE_PATH, 0.035, "Hose", n=6, smooth=3)
    a, b = Vector(HOSE_PATH[-2]), Vector(HOSE_PATH[-1])
    d = (b - a).normalized()
    side = Vector((-d.y, d.x, 0))
    tip = b + d * 0.2
    limb(m, [b - d * 0.01, b + d * 0.05, tip], [0.045, 0.045, 0.035], "Nozzle", n=6)
    limb(m, [tip - d * 0.01, tip + d * 0.05], [0.055, 0.06], "Nozzle", n=6)
    bar(m, b + d * 0.06 - side * 0.01, b + d * 0.02 - side * 0.12 + Vector((0, 0, 0.02)), 0.06, 0.04, "Reel")
    pts = [(x, y, z) for x in (-0.36, 0.3) for y in (-0.38, 0.38) for z in (0.0, 0.7)]
    return [m.finish()] + collision_hulls("SM_Yard_HoseReel", [pts])


# ---- watering can --------------------------------------------------------------------------------------------------
def build_watering_can():
    m = Mesh("SM_Yard_WateringCan", ["Body", "Rose"], seed=19)
    cx = -0.08
    lathe(m, 10, [(0.12, 0.0, "Body"), (0.13, 0.03, "Body"), (0.13, 0.25, "Body"), (0.11, 0.29, "Body"),
                  (0.06, 0.305, "Body")], centre=(cx, 0, 0), sx=1.25, sy=1.0)
    lathe(m, 8, [(0.055, 0.29, "Rose"), (0.055, 0.33, "Rose"), (0.04, 0.335, "Rose")], centre=(cx + 0.03, 0, 0))
    tube(m, [(cx - 0.16, 0, 0.27), (cx - 0.15, 0, 0.39), (cx - 0.03, 0, 0.43), (cx + 0.09, 0, 0.29)], 0.024,
         "Body", n=6, smooth=3, up=(0, 1, 0))
    tube(m, [(cx - 0.15, 0, 0.07), (cx - 0.2, 0, 0.16), (cx - 0.16, 0, 0.25)], 0.022, "Body", n=6, smooth=2,
         up=(0, 1, 0))
    sp = [Vector((cx + 0.12, 0, 0.07)), Vector((0.2, 0, 0.2)), Vector((0.29, 0, 0.33))]
    limb(m, sp, [0.04, 0.03, 0.022], "Body", n=6)
    d = (sp[2] - sp[1]).normalized()
    limb(m, [sp[2] - d * 0.01, sp[2] + d * 0.05, sp[2] + d * 0.08], [0.025, 0.065, 0.065], "Rose", n=8)
    pts = [(x, y, z) for x in (cx - 0.2, cx + 0.16) for y in (-0.12, 0.12) for z in (0.0, 0.32)] + \
          [tuple(sp[2] + d * 0.08), (0.2, 0, 0.12)]
    return [m.finish()] + collision_hulls("SM_Yard_WateringCan", [pts])


# ---- fence ---------------------------------------------------------------------------------------------------------
def fence_post(m, y):
    rbox(m, (0, y, 0.95), (0.12, 0.12, 1.9), "Post", chamfer=0.015, jitter=0.004)
    loft(m, 4, [(0.1, 1.895, "Post"), (0.1, 1.93, "Post"), (0.012, 1.99, "Post")], centre=(0, y), turn=45)


def build_fence_panel():
    m = Mesh("SM_Yard_Fence_Panel", ["Board", "Post", "Gravel"], seed=23)
    fence_post(m, -GRID / 2)
    L = GRID - 0.12
    rbox(m, (0.005, 0, 0.08), (0.06, L, 0.16), "Gravel", chamfer=0.01)
    n, z0, z1 = 9, 0.16, FENCE_H - 0.05
    pitch = (z1 - z0) / n
    for i in range(n):
        zb = z0 + i * pitch
        # each board leans and sits a little differently, so the panel is hand-built, not a flat sheet
        up = Vector((-0.022 + m.rnd.uniform(-0.009, 0.009), 0, pitch + 0.03)).normalized()
        h = pitch + 0.035
        c = Vector((0.032, m.rnd.uniform(-0.01, 0.01), zb + h / 2 - 0.005 + m.rnd.uniform(-0.006, 0.006)))
        obox(m, c, (0, 1, 0), up, (L - 0.07, h, 0.018 + m.rnd.uniform(0, 0.008)), "Board")
    for s in (-1, 1):                                                            # front frame battens at the ends
        rbox(m, (0.058, s * (L / 2 - 0.035), (z0 + FENCE_H) / 2 - 0.02), (0.035, 0.07, FENCE_H - z0 - 0.02), "Post",
             chamfer=0.008, jitter=0.003)
    rbox(m, (0.015, 0, FENCE_H - 0.02), (0.1, L, 0.05), "Post", chamfer=0.01)     # capping rail
    for z in (0.45, 1.4):                                                        # back rails
        rbox(m, (-0.03, 0, z), (0.045, L, 0.08), "Post", chamfer=0.01)
    return [m.finish(), collision_box("SM_Yard_Fence_Panel", (0.12, GRID - 0.04, FENCE_H), (0, -0.04, FENCE_H / 2))]


def build_fence_post():
    m = Mesh("SM_Yard_Fence_Post", ["Post"], seed=24)
    fence_post(m, 0.0)
    return [m.finish(), collision_box("SM_Yard_Fence_Post", (0.11, 0.11, 1.9), (0, 0, 0.95))]


# ---- house back ----------------------------------------------------------------------------------------------------
HOUSE_W, WALL_TOP, EAVE_Z, BACK_X = 8.0, 5.45, 5.28, -0.6


def window(m, y0, y1, z0, z1, panes=2, sill=True, transom=None):
    w, h = y1 - y0, z1 - z0
    yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
    f = 0.09
    rbox(m, (0.012, yc, zc), (0.03, w - 0.04, h - 0.04), "Window")
    for y in (y0 + f / 2, y1 - f / 2):
        rbox(m, (0.05, y, zc), (0.1, f, h), "Trim")
    for z in (z0 + f / 2, z1 - f / 2):
        rbox(m, (0.05, yc, z), (0.1, w, f), "Trim")
    for k in range(1, panes):
        rbox(m, (0.045, y0 + w * k / panes, zc), (0.08, 0.07, h - 0.1), "Trim")
    if transom:
        rbox(m, (0.045, yc, z0 + transom), (0.08, w - 0.1, 0.06), "Trim")
    if sill:
        rbox(m, (0.1, yc, z0 - 0.04), (0.2, w + 0.18, 0.08), "Step", chamfer=0.012)
    rbox(m, (0.015, yc, z1 + 0.1), (0.04, w + 0.16, 0.2), "Wall", jitter=0.006)          # soldier course


def build_house_back():
    m = Mesh("SM_Yard_HouseBack", ["Wall", "Trim", "Window", "Roof", "Pipe", "Step"], seed=29)
    hw = HOUSE_W / 2
    rbox(m, ((BACK_X) / 2, 0, WALL_TOP / 2), (-BACK_X, HOUSE_W, WALL_TOP), "Wall")
    rbox(m, (0.0, 0, 0.14), (0.08, HOUSE_W + 0.02, 0.28), "Step", chamfer=0.01)           # plinth
    # stone quoins up both corners, long and short in turn
    z, i = 0.3, 0
    while z < EAVE_Z - 0.3:
        h = 0.32
        lw = 0.5 if i % 2 == 0 else 0.3
        for s in (-1, 1):
            rbox(m, (0.015, s * (hw - lw / 2 + 0.01), z + h / 2), (0.05, lw, h - 0.04), "Step", chamfer=0.012,
                 jitter=0.006)
        z += h
        i += 1
    # ground floor: patio doors on the left, kitchen window on the right; two windows upstairs
    window(m, -3.1, -0.7, 0.28, 2.45, panes=2, sill=False, transom=1.95)
    for s in (-1, 1):
        rbox(m, (0.11, -1.9 + s * 0.12, 1.1), (0.05, 0.04, 0.22), "Pipe")                   # door handles
    window(m, 0.8, 2.4, 1.15, 2.25, panes=2, transom=0.75)
    window(m, -2.8, -1.4, 3.25, 4.4, panes=2, transom=0.8)
    window(m, 0.9, 2.3, 3.25, 4.4, panes=2, transom=0.8)
    rbox(m, (0.03, -0.1, 2.15), (0.06, 0.22, 0.14), "Trim", chamfer=0.01)                 # air brick
    # outside lamp by the patio doors and a garden tap under the kitchen window
    rbox(m, (0.06, -0.35, 2.2), (0.12, 0.12, 0.08), "Pipe")
    rbox(m, (0.1, -0.35, 2.06), (0.14, 0.14, 0.2), "Window")
    rbox(m, (0.1, -0.35, 1.93), (0.17, 0.17, 0.05), "Pipe")
    beam(m, (0.0, 3.0, 0.65), (0.12, 3.0, 0.65), 0.03, "Pipe", n=6)
    beam(m, (0.12, 3.0, 0.65), (0.12, 3.0, 0.55), 0.025, "Pipe", n=6)
    # eaves: soffit, fascia, gutter, four overlapping courses of slates up to the flat back
    rbox(m, (0.2, 0, EAVE_Z - 0.1), (0.42, HOUSE_W + 0.2, 0.05), "Trim")
    rbox(m, (0.42, 0, EAVE_Z), (0.06, HOUSE_W + 0.24, 0.26), "Trim")
    rbox(m, (0.53, 0, EAVE_Z - 0.07), (0.14, HOUSE_W + 0.28, 0.13), "Pipe")
    x0, z0, x1, z1 = 0.47, EAVE_Z + 0.1, BACK_X + 0.13, 5.93
    d = Vector((x1 - x0, 0, z1 - z0))
    L = d.length
    dn = d.normalized()
    nrm = Vector((dn.z, 0, -dn.x)) if Vector((dn.z, 0, -dn.x)).z > 0 else Vector((-dn.z, 0, dn.x))
    courses = 4
    for k in range(courses):
        a = Vector((x0, 0, z0)) + d * (k / courses)
        c = a + dn * (L / courses * 0.5 + 0.06) + nrm * (0.05 - 0.012 * k)
        obox(m, c, dn, (0, 1, 0), (L / courses + 0.14, HOUSE_W + 0.36, 0.08), "Roof")
    kz = (z1 - z0) / (x1 - x0)
    roof_z = lambda x: z0 + (x - x0) * kz
    sheet(m, [(BACK_X, WALL_TOP - 0.05), (0.0, WALL_TOP - 0.05), (0.0, roof_z(0.0) - 0.02),
              (BACK_X, roof_z(BACK_X) - 0.02)], (1, 0, 0), (0, 0, 1), (0, 0, 0), HOUSE_W, "Wall")
    # drainpipe from the gutter at +Y down to a shoe
    py = hw - 0.4
    beam(m, (0.11, py, 0.16), (0.11, py, EAVE_Z - 0.4), 0.05, "Pipe", n=6)
    beam(m, (0.11, py, EAVE_Z - 0.4), (0.5, py, EAVE_Z - 0.12), 0.05, "Pipe", n=6)
    beam(m, (0.11, py, 0.2), (0.26, py, 0.06), 0.05, "Pipe", n=6)
    for z in (1.2, 2.6, 4.0):
        rbox(m, (0.06, py, z), (0.13, 0.14, 0.05), "Pipe")
    # back step along the patio doors
    rbox(m, (0.28, -1.9, 0.085), (0.56, 2.8, 0.17), "Step", chamfer=0.02, jitter=0.006)
    wall = collision_box("SM_Yard_HouseBack", (-BACK_X, HOUSE_W, WALL_TOP), (BACK_X / 2, 0, WALL_TOP / 2))
    step = collision_box("SM_Yard_HouseBack_step", (0.54, 2.76, 0.16), (0.27, -1.9, 0.08))
    step.name = step.data.name = "UCX_SM_Yard_HouseBack_02"
    return [m.finish(), wall, step]


# ---- patio ---------------------------------------------------------------------------------------------------------
def patio(name, slabs, seed):
    def build():
        m = Mesh(name, ["Slab", "Joint"], seed=seed)
        rbox(m, (0, 0, -0.065), (GRID - 0.01, GRID - 0.01, 0.07), "Joint")
        gap = 0.035
        for x0, y0, x1, y1 in slabs:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            dz = m.rnd.uniform(-0.006, -0.001)
            tilt = (m.rnd.uniform(-0.3, 0.3), m.rnd.uniform(-0.3, 0.3), m.rnd.uniform(-1.2, 1.2))   # settled slabs
            rbox(m, (cx, cy, -0.044 + dz), (x1 - x0 - gap, y1 - y0 - gap, 0.08), "Slab", rot=tilt, chamfer=0.025,
                 jitter=0.004)
        return [m.finish(), collision_box(name, (GRID, GRID, 0.1), (0, 0, -0.05))]
    return build


# ---- rotary washing line -------------------------------------------------------------------------------------------
HUB_Z, TIP_Z, ARM_R = 1.72, 1.97, 1.2


def garment(m, outline, side_a, side_b, u, z, slot):
    """Hang an outline (u along the line, v up from it) on the line from side_a to side_b, `u` along it (0..1)."""
    A, B = Vector(side_a), Vector(side_b)
    p = A.lerp(B, u)
    p.z = z
    d = (B - A).normalized()
    mk = _mark(m)
    sheet(m, outline, d, (0, 0, 1), (0, 0, 0), 0.04, slot)
    _xform(m, mk, move=p)


SHIRT = [(-0.26, 0), (-0.08, 0), (0, -0.05), (0.08, 0), (0.26, 0), (0.32, -0.15), (0.2, -0.2), (0.17, -0.14),
         (0.17, -0.52), (-0.17, -0.52), (-0.17, -0.14), (-0.2, -0.2), (-0.32, -0.15)]
TROUSERS = [(-0.19, 0), (0.19, 0), (0.21, -0.62), (0.05, -0.62), (0.0, -0.18), (-0.05, -0.62), (-0.21, -0.62)]
TOWEL = [(-0.28, 0), (0.28, 0), (0.27, -0.55), (-0.26, -0.57)]
SOCK = [(-0.045, 0), (0.045, 0), (0.045, -0.2), (0.14, -0.25), (0.13, -0.31), (-0.045, -0.3)]


def build_washing_line():
    m = Mesh("SM_Yard_WashingLine", ["Pole", "Line", "Shirt", "Trousers", "Towel", "Sock"], seed=31)
    beam(m, (0, 0, -0.02), (0, 0, TIP_Z + 0.08), 0.03, "Pole", n=6)
    lathe(m, 6, [(0.06, -0.01, "Pole"), (0.06, 0.12, "Pole"), (0.035, 0.16, "Pole")])
    lathe(m, 6, [(0.06, HUB_Z - 0.06, "Pole"), (0.06, HUB_Z + 0.06, "Pole")])
    lathe(m, 6, [(0.045, TIP_Z + 0.06, "Pole"), (0.0, TIP_Z + 0.16, "Pole")])
    corners = {}
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u = Vector((math.cos(a), math.sin(a), 0))
        tip = u * ARM_R + Vector((0, 0, TIP_Z))
        bar(m, (0, 0, HUB_Z), tip, 0.03, 0.03, "Pole")
        bar(m, (0, 0, HUB_Z - 0.4), u * ARM_R * 0.45 + Vector((0, 0, HUB_Z + 0.1)), 0.022, 0.022, "Pole")
        for t in (0.42, 0.71, 1.0):
            corners[(k, t)] = u * ARM_R * t + Vector((0, 0, HUB_Z + (TIP_Z - HUB_Z) * t + 0.015))
    for t in (0.42, 0.71, 1.0):
        for k in range(4):
            bar(m, corners[(k, t)], corners[((k + 1) % 4, t)], 0.02, 0.02, "Line")
    # clothes: corner k=0 at +X+Y; side (0 -> 1) is the +Y side, (3 -> 0) the +X side
    def side(k, t):
        return corners[(k, t)], corners[((k + 1) % 4, t)]
    a, b = side(3, 1.0)
    garment(m, SHIRT, a, b, 0.5, a.z, "Shirt")
    a, b = side(0, 1.0)
    garment(m, TROUSERS, a, b, 0.45, a.z, "Trousers")
    a, b = side(2, 1.0)
    garment(m, TOWEL, a, b, 0.5, a.z, "Towel")
    a, b = side(1, 1.0)
    for u in (0.35, 0.55):
        garment(m, SOCK, a, b, u, a.z, "Sock")
    a, b = side(3, 0.71)
    for u in (0.3, 0.45):
        garment(m, SOCK, a, b, u, a.z, "Sock")
    a, b = side(1, 0.71)
    garment(m, [(x * 0.7, y * 0.7) for x, y in SHIRT], a, b, 0.5, a.z, "Towel")
    pts = ring_pts(6, 0.06, 0.0) + ring_pts(6, 0.06, TIP_Z)
    return [m.finish()] + collision_hulls("SM_Yard_WashingLine", [pts])


# ---- barbecue ------------------------------------------------------------------------------------------------------
BOWL_Z = 0.84


def build_barbecue():
    m = Mesh("SM_Yard_Barbecue", ["Body", "Legs", "Coal", "Food"], seed=37)
    lathe(m, 10, [(0.06, BOWL_Z - 0.31, "Body"), (0.19, BOWL_Z - 0.29, "Body"), (0.28, BOWL_Z - 0.21, "Body"),
                  (0.315, BOWL_Z - 0.1, "Body"), (0.325, BOWL_Z, "Body"), (0.295, BOWL_Z + 0.005, "Body"),
                  (0.27, BOWL_Z - 0.08, "Coal")], rough=0.01)
    for k in range(6):                          # glowing lumps on the coal bed
        a = m.rnd.uniform(0, 2 * math.pi)
        r = m.rnd.uniform(0.04, 0.2)
        lump(m, (r * math.cos(a), r * math.sin(a), BOWL_Z - 0.07), (0.05, 0.05, 0.03), "Coal", n=7, rough=0.2)
    for k in range(-3, 4):                      # grill bars
        y = k * 0.07
        half = math.sqrt(max(0.0, 0.29 ** 2 - y * y))
        bar(m, (-half, y, BOWL_Z - 0.03), (half, y, BOWL_Z - 0.03), 0.014, 0.014, "Legs")
    bar(m, (0, -0.29, BOWL_Z - 0.035), (0, 0.29, BOWL_Z - 0.035), 0.016, 0.016, "Legs")
    for i, (x, y) in enumerate(((0.05, -0.12), (0.04, 0.0), (0.06, 0.12), (-0.13, 0.05))):
        a, b = Vector((x - 0.1, y, BOWL_Z)), Vector((x + 0.1, y + 0.02, BOWL_Z))
        limb(m, [a, (a + b) / 2, b], [0.026, 0.03, 0.026], "Food", n=6)
    # three legs and a brace triangle
    feet = []
    for k in range(3):
        a = math.radians(60 + 120 * k)
        top = (0.2 * math.cos(a), 0.2 * math.sin(a), BOWL_Z - 0.24)
        foot = (0.36 * math.cos(a), 0.36 * math.sin(a), 0.0)
        beam(m, top, foot, 0.022, "Legs", n=5)
        lathe(m, 6, [(0.04, 0.0, "Body"), (0.04, 0.04, "Body")], centre=foot)
        feet.append(Vector(top).lerp(Vector(foot), 0.7))
    for k in range(3):
        beam(m, feet[k], feet[(k + 1) % 3], 0.014, "Legs", n=4)
    lathe(m, 8, [(0.12, 0.0, "Body"), (0.14, 0.05, "Body")], centre=(0, 0, BOWL_Z - 0.6))   # ash catcher
    for s in (-1, 1):                           # side handles
        bar(m, (0, s * 0.3, BOWL_Z - 0.06), (0, s * 0.39, BOWL_Z - 0.06), 0.03, 0.03, "Legs")
        bar(m, (-0.05, s * 0.39, BOWL_Z - 0.06), (0.05, s * 0.39, BOWL_Z - 0.06), 0.035, 0.035, "Body")
    # the lid, propped open on its hinge at the back
    mk = _mark(m)
    lathe(m, 10, [(0.33, 0.0, "Body"), (0.32, 0.1, "Body"), (0.26, 0.2, "Body"), (0.13, 0.27, "Body"),
                  (0.0, 0.29, "Body")], rough=0.01)
    for y in (-0.06, 0.06):
        beam(m, (0, y, 0.28), (0, y, 0.33), 0.012, "Legs", n=4)
    bar(m, (0, -0.09, 0.34), (0, 0.09, 0.34), 0.04, 0.04, "Legs")
    _xform(m, mk, move=(-0.35, 0, BOWL_Z + 0.02), rot=(0, -72, 0), pivot=(-0.33, 0, 0))
    for y in (-0.1, 0.1):                       # hinge brackets
        bar(m, (-0.27, y, BOWL_Z - 0.02), (-0.37, y, BOWL_Z + 0.06), 0.03, 0.025, "Legs")
    pts = ring_pts(10, 0.31, BOWL_Z) + ring_pts(3, 0.34, 0.0, turn=60) + ring_pts(6, 0.2, BOWL_Z - 0.3)
    return [m.finish()] + collision_hulls("SM_Yard_Barbecue", [pts])


# ---- paddling pool -------------------------------------------------------------------------------------------------
def build_paddling_pool():
    m = Mesh("SM_Yard_PaddlingPool", ["RingBottom", "RingMiddle", "RingTop", "Water", "Floor", "Duck", "Beak", "Eye"], seed=41)
    r = POOL_TUBE
    for k, sl in enumerate(("RingBottom", "RingMiddle", "RingTop")):
        torus(m, (0, 0, r * (1 + 1.7 * k)), POOL_R, r * (1.0 + 0.04 * k), 20, 6, sl, wob=0.05, turn=k * 6,
              minor_turn=30)
    top = r * (2 + 1.7 * 2)
    lathe(m, 20, [(POOL_R + 0.02, 0.0, "Floor"), (POOL_R + 0.02, 0.02, "Floor")])
    lathe(m, 20, [(POOL_R - r * 0.6, 0.02, "Water"), (POOL_R - r * 0.6, top * 0.62, "Water")], turn=4.5)
    # valve nub on the top ring
    lathe(m, 6, [(0.03, top - 0.03, "RingMiddle"), (0.03, top + 0.02, "RingMiddle")],
          centre=(POOL_R * math.cos(math.radians(30)), POOL_R * math.sin(math.radians(30)), 0))
    # rubber duck afloat, facing +X
    dx, dy, dz = 0.3, -0.25, top * 0.62
    lump(m, (dx, dy, dz + 0.04), (0.14, 0.1, 0.07), "Duck", n=14, rough=0.04, zmin=dz - 0.02)
    hull(m, [(dx - 0.12, dy - 0.04, dz + 0.06), (dx - 0.12, dy + 0.04, dz + 0.06), (dx - 0.19, dy, dz + 0.14),
             (dx - 0.08, dy, dz + 0.1)], "Duck")
    lump(m, (dx + 0.08, dy, dz + 0.16), (0.065, 0.06, 0.065), "Duck", n=12, rough=0.04)
    hull(m, [(dx + 0.13, dy - 0.03, dz + 0.155), (dx + 0.13, dy + 0.03, dz + 0.155), (dx + 0.13, dy, dz + 0.135),
             (dx + 0.2, dy, dz + 0.15)], "Beak")
    for s in (-1, 1):
        lump(m, (dx + 0.12, dy + s * 0.035, dz + 0.185), (0.012, 0.012, 0.014), "Eye", n=6, rough=0.0)
    sets = []
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        pts = []
        for a in (a0, a1):
            for rr in (POOL_R - r * 0.9, POOL_R + r * 0.9):
                for z in (0.0, top - 0.02):
                    pts.append((rr * math.cos(a), rr * math.sin(a), z))
        sets.append(pts)
    return [m.finish()] + collision_hulls("SM_Yard_PaddlingPool", sets)


ASSETS = [
    Asset("SM_Yard_Molehill", build_molehill,
          {"Dirt": mi("PropDirt"), "Grass": mi("PropGrass"), "Hole": mi("PropYardSoil")}),
    Asset("SM_Yard_Mole", build_mole,
          {"Fur": mi("PropYardMoleFur"), "Nose": mi("PropPink"), "Paw": mi("PropPink"), "Claw": mi("PropWhite"),
           "Eye": mi("PropWhite"), "Pupil": mi("PropBlack"), "Dirt": mi("PropYardSoil")}),
    Asset("SM_Yard_TurfRidge", build_turf_ridge, {"Grass": mi("PropGrass"), "Dirt": mi("PropDirt")}),
    Asset("SM_Yard_Gnome", build_gnome,
          {"Hat": mi("PropRed"), "Coat": mi("PropBlue"), "Beard": mi("PropWhite"), "Face": mi("PropPlaster"),
           "Boots": mi("PropBlack"), "Rod": mi("PropWoodMid"), "Line": mi("PropWhite"), "Float": mi("PropRed")}),
    Asset("SM_Yard_FlowerBed", flower_bed("SM_Yard_FlowerBed", 2.0, 1.0, 43),
          {"Timber": mi("PropWoodMid"), "Soil": mi("PropYardSoil"), "Leaf": mi("PropLeafMid"), "Stem": mi("PropLeafMid"),
           "FlowerRed": mi("PropFlowerRed"), "FlowerYellow": mi("PropFlowerYellow"),
           "FlowerPurple": mi("PropFlowerPurple"), "Centre": mi("PropFlowerWhite")}),
    Asset("SM_Yard_FlowerBed_Square", flower_bed("SM_Yard_FlowerBed_Square", 1.0, 1.0, 47),
          {"Timber": mi("PropWoodMid"), "Soil": mi("PropYardSoil"), "Leaf": mi("PropLeafMid"), "Stem": mi("PropLeafMid"),
           "FlowerRed": mi("PropFlowerRed"), "FlowerYellow": mi("PropFlowerYellow"),
           "FlowerPurple": mi("PropFlowerPurple"), "Centre": mi("PropFlowerWhite")}),
    Asset("SM_Yard_Birdbath", build_birdbath,
          {"Stone": mi("PropStoneLight"), "Water": mi("PropWaterShallow"), "Bird": mi("PropBlue"),
           "Beak": mi("PropOrange")}),
    Asset("SM_Yard_Greenhouse", build_greenhouse,
          {"Frame": mi("PropTrimWhite"), "Glass": mi("PropWindow"), "Base": mi("PropBrick"), "Pot": mi("PropClay"),
           "Leaf": mi("PropLeafLight"), "Soil": mi("PropYardSoil")}),
    Asset("SM_Yard_HoseReel", build_hose_reel,
          {"Hose": mi("PropGreen"), "Reel": mi("PropYellow"), "Nozzle": mi("PropMetal"), "Wheel": mi("PropRubber")}),
    Asset("SM_Yard_WateringCan", build_watering_can, {"Body": mi("PropGreen"), "Rose": mi("PropMetal")}),
    Asset("SM_Yard_Fence_Panel", build_fence_panel,
          {"Board": mi("PropWoodLight"), "Post": mi("PropWoodMid"), "Gravel": mi("PropStoneMid")}),
    Asset("SM_Yard_Fence_Post", build_fence_post, {"Post": mi("PropWoodMid")}),
    Asset("SM_Yard_HouseBack", build_house_back,
          {"Wall": mi("PropBrick"), "Trim": mi("PropTrimWhite"), "Window": mi("PropWindow"),
           "Roof": mi("PropRoofSlate"), "Pipe": mi("PropBlack"), "Step": mi("PropStoneLight")}),
    Asset("SM_Yard_Patio_Tile", patio("SM_Yard_Patio_Tile", [(-1, -1, 0, 0), (0, -1, 1, 0), (-1, 0, 0, 1),
                                                             (0, 0, 1, 1)], 51),
          {"Slab": mi("PropStoneLight"), "Joint": mi("PropStoneMid")}),
    Asset("SM_Yard_Patio_TileB", patio("SM_Yard_Patio_TileB", [(-1, -1, 0, 1), (0, -1, 1, 0), (0, 0, 0.5, 0.5), (0.5, 0, 1, 0.5),
                                                              (0, 0.5, 0.5, 1), (0.5, 0.5, 1, 1)], 53),
          {"Slab": mi("PropStoneLight"), "Joint": mi("PropStoneMid")}),
    Asset("SM_Yard_WashingLine", build_washing_line,
          {"Pole": mi("PropMetal"), "Line": mi("PropWhite"), "Shirt": mi("PropRed"), "Trousers": mi("PropBlue"),
           "Towel": mi("PropYellow"), "Sock": mi("PropPink")}),
    Asset("SM_Yard_Barbecue", build_barbecue,
          {"Body": mi("PropBlack"), "Legs": mi("PropMetal"), "Coal": mi("PropFire"), "Food": mi("PropClay")}),
    Asset("SM_Yard_PaddlingPool", build_paddling_pool,
          {"RingBottom": mi("PropBlue"), "RingMiddle": mi("PropWhite"), "RingTop": mi("PropYellow"),
           "Water": mi("PropWaterShallow"), "Floor": mi("PropBlue"), "Duck": mi("PropYellow"),
           "Beak": mi("PropOrange"), "Eye": mi("PropBlack")}),
]
