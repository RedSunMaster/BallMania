"""Farm pack: barn, silo, windmill, hay, pumpkins, corn, farm vehicles, fences (general purpose).

Used for Bale Out (harvest fair), back gardens, Red Rag Rodeo (hay, barrels), railway countryside, village boards and
autumn race variants. One warm main hue (barn red, golden hay, pumpkin orange) with green accents. Toy-like and
chunky: vehicles are rigid blocky toys with oversized wheels. Front faces +X. Origin at the centre of the foot, z = 0
on the ground, unless noted. Fresh hay uses the pack's own PropFarmHay (golden straw); PropThatch is the darker
weathered straw (bale ends, the haystack skirt, the scarecrow).

  * SM_Farm_Barn              11.6 x 9.7 x 9.0  red gambrel-roof barn, ridge along X, big white-X doors and an open
                                                hayloft with hay on the +X gable. Collision: 1 hull (walls and roof).
  * SM_Farm_Silo              3.7 x 3.9 x 11.4  round metal silo with bands, red domed cap, ladder on +X, blower pipe
                                                on -Y. Collision: 1 hull.
  * SM_Farm_Windmill          7.7 x 5.5 x 11.6  tapered white octagonal tower, wooden stage at 3.9 m, red cap, hub
                                                stub, tail pole to the ground on -X. Collision: 2 hulls (tower, cap).
  * SM_Farm_Windmill_Sails    0.35 x 9.2 x 9.2  four lattice sails in the YZ plane. Origin ON THE HUB AXIS; rotate
                                                about X. Place at WINDMILL_HUB in the windmill's space.
                                                Collision: 4 hulls (one per arm, they turn with the mesh).
  * SM_Farm_HayBale_Round     1.6 x 1.4 x 1.6   round bale on its side, axis along Y, ten flat faces (stacks and
                                                rolls), ringed darker ends. Collision: 1 hull (the decagon prism).
  * SM_Farm_HayBale_Square    1.2 x 0.65 x 0.55 square bale of five pressed flakes, long along X, level top for
                                                stacking, two twine bands. Collision: box.
  * SM_Farm_HayStack          3.8 x 3.3 x 2.4   beehive hay mound (darker trodden skirt, straw tufts, pointed
                                                crown), pitchfork leaning on +X.
                                                Collision: 1 hull.
  * SM_Farm_Pumpkin_A         0.9 x 0.9 x 0.75  large ribbed pumpkin with a curly stem. Collision: 1 hull.
  * SM_Farm_Pumpkin_B         0.75 x 0.7 x 0.36 two small pumpkins and a yellow gourd. Collision: 1 hull.
  * SM_Farm_Corn_Row          2.3 x 1.0 x 2.4   2 m row of corn stalks with cobs on a soil ridge, along X.
                                                No collision.
  * SM_Farm_Scarecrow         0.85 x 1.8 x 2.35 scarecrow on a cross post, arms along Y, facing +X; big sack head,
                                                hat tipped back so the stitched face reads from above. Collision: box.
  * SM_Farm_Tractor           3.6 x 2.1 x 2.4   green toy tractor facing +X, huge rear wheels, open cab with canopy,
                                                exhaust stack. Collision: 4 hulls (body, cab, rear wheels, front axle).
  * SM_Farm_Cart              3.4 x 2.0 x 1.8   two-wheel hay cart, shafts raised to +X on a prop. Collision: 1 hull
                                                (bed, hay and wheels; the shafts are high enough to roll under).
  * SM_Farm_Wheelbarrow       1.85 x 0.7 x 0.85  red wheelbarrow with a pumpkin load, wheel at +X. Collision: box.
  * SM_Farm_Fence_Log         2.2 x 0.25 x 1.2  round-log fence along X, posts at x = +-1 (2 m grid), three rails.
                                                Collision: box.
  * SM_Farm_Fence_Gate        2.3 x 0.3 x 1.4   gateway module: two heavy posts at x = +-1, 1.74 m opening.
                                                Collision: 2 hulls (the posts).
  * SM_Farm_Fence_Gate_Leaf   1.85 x 0.15 x 1.1 five-bar gate leaf, hung 0.1 m off the ground. Origin ON
                                                THE HINGE axis (ground level), leaf extends along +X. Place at (-0.87, 0, 0) in the gateway's space to
                                                close it; rotate about Z to open. Collision: box.
  * SM_Farm_Trough            2.0 x 0.8 x 0.75  plank water trough on A-frame legs, iron bands. Collision: box.
  * SM_Farm_Barrel            0.65 x 0.65 x 0.9 wooden barrel with iron hoops (rodeo barrel racing, fair).
                                                Collision: 1 hull.
  * SM_Farm_Crate_Apples      0.65 x 0.45 x 0.4 slatted crate heaped with red apples. Collision: box.
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from dock import loft, beam
from graveyard import limb
from magma import hull, blob

# TUNE
GRID = 2.0              # fence module length, m
POST_X = 1.0            # fence posts at x = +-POST_X
BARN_L, BARN_W = 10.0, 8.0           # barn walls (x length, y width)
BARN_EAVE, BARN_KNEE, BARN_RIDGE = 4.6, 7.0, 8.6   # gambrel heights
BARN_KNEE_Y = 2.7                    # half width at the roof knee
ROOF_T = 0.3            # roof thickness
ROOF_OVER = 0.35        # roof overhang past the gables
WINDMILL_HUB = (2.45, 0.0, 9.6)      # where the sails' origin goes in the windmill's space
SAIL_R = 4.6            # sail tip radius
TRACTOR_REAR_R, TRACTOR_FRONT_R = 0.78, 0.42

EXTRA_COLOURS = {
    "PropFarmHay": ((0.82, 0.54, 0.12), 0.12, 0.0, 1.0),   # bright golden straw (PropThatch reads as dull khaki for fresh hay)
}

NO_COLLISION = ["SM_Farm_Corn_Row"]


# ---- helpers -------------------------------------------------------------------------------------------------------
def _mark(m):
    return set(m.bm.verts)


def _place(m, mark, centre, rz=0.0, ry=0.0, rx=0.0):
    """Rotate (degrees, X then Y then Z) and move every vertex added since `mark`."""
    R = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
         @ Matrix.Rotation(math.radians(rx), 3, "X"))
    c = Vector(centre)
    for v in m.bm.verts:
        if v not in mark:
            v.co = R @ v.co + c


def rbox(m, centre, size, slot, rz=0.0, ry=0.0, rx=0.0, chamfer=0.0, jitter=0.0, top_slot=None, side_slot=None):
    """A box (chamfered if chamfer > 0) rotated about its centre; jitter moves the corners a little."""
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


def _pt(axis, centre, u, v, t):
    cx, cy, cz = centre
    if axis == "z":
        return (cx + u, cy + v, cz + t)
    if axis == "y":
        return (cx + u, cy + t, cz + v)
    return (cx + t, cy + u, cz + v)


def tube(m, axis, centre, n, levels, rot=0.0, jitter=0.0, caps=(True, True), fill=False):
    """Closed round body along `axis` ('x', 'y' or 'z') through `centre`.
    levels = [(radius, t, slot of the band to the NEXT level)]; radius may be a float or a per-vertex list.
    The first and last slots cap the ends. Returns the rings."""
    loops = []
    for r, t, _ in levels:
        pts = []
        for i in range(n):
            a = math.radians(rot + 360.0 * i / n)
            rr = r[i] if isinstance(r, (list, tuple)) else r
            rr *= 1 + (m.rnd.uniform(-jitter, jitter) if jitter else 0.0)
            pts.append(_pt(axis, centre, rr * math.cos(a), rr * math.sin(a), t))
        loops.append(add_ring(m, pts))
    if caps[0]:
        cap(m, loops[0], levels[0][2], up=False, fill=fill)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    if caps[1]:
        cap(m, loops[-1], levels[-1][2], fill=fill)
    return loops


def cyl_pts(axis, centre, r, t0, t1, n=8):
    """Points of a cylinder (for collision hulls)."""
    return [_pt(axis, centre, r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), t)
            for i in range(n) for t in (t0, t1)]


def box_pts(lo, hi):
    return [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]


def extrude_x(m, pts_yz, x0, x1, slot, side_slot=None):
    """Prism from a (y, z) outline (any simple polygon) between x0 and x1."""
    a = add_ring(m, [(x0, y, z) for y, z in pts_yz])
    b = add_ring(m, [(x1, y, z) for y, z in pts_yz])
    cap(m, a, slot, up=False, fill=True)
    bridge(m, a, b, side_slot or slot)
    cap(m, b, slot, fill=True)


def offset_line(pts, d):
    """Offset an open 2D polyline by d to its left (mitred)."""
    out = []
    n = len(pts)
    for i in range(n):
        ns = []
        for j in (i - 1, i):
            if 0 <= j < n - 1:
                ax, ay = pts[j]
                bx, by = pts[j + 1]
                L = math.hypot(bx - ax, by - ay)
                ns.append((-(by - ay) / L, (bx - ax) / L))
        nx = sum(p[0] for p in ns)
        ny = sum(p[1] for p in ns)
        L = math.hypot(nx, ny)
        nx, ny = nx / L, ny / L
        k = d / max(0.3, (nx * ns[0][0] + ny * ns[0][1]))
        out.append((pts[i][0] + nx * k, pts[i][1] + ny * k))
    return out


def ell(n, a, b):
    """Per-vertex radii of an n-point ellipse ring (a along the first axis, b along the second)."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        out.append(1.0 / math.sqrt((math.cos(t) / a) ** 2 + (math.sin(t) / b) ** 2))
    return out


def tyre_radii(r, lugs, depth):
    return [r if i % 2 == 0 else r * (1 - depth) for i in range(lugs * 2)]


def wheel(m, centre, r, width, tyre, hub, lugs=10, depth=0.09, rim=0.6, side=1):
    """Chunky tyre on axis Y: lugged tread, sidewall step, recessed rim, a proud hub boss on the outer side.
    `side` = which Y direction faces out (+1 / -1)."""
    n = lugs * 2
    cx, cy, cz = centre
    hw = width / 2
    tread = tyre_radii(r, lugs, depth)
    lv = [(tread, -hw, tyre), (tread, hw, tyre), (r * 0.8, hw + 0.01, hub), (r * rim, hw - 0.04, hub),
          (r * 0.22, hw - 0.04, hub), (r * 0.2, hw + 0.08, hub)]
    lv_in = [(r * 0.2, -hw - 0.01, tyre), (r * 0.8, -hw - 0.01, tyre)]
    levels = lv_in + lv
    if side < 0:
        levels = [(rr, -t, s) for rr, t, s in levels]
    tube(m, "y", centre, n, levels, rot=90.0 / lugs)


def spoked_wheel(m, centre, r, width, wood, iron, spokes=8, n=12):
    """Cart wheel on axis Y: rim ring with an iron tyre, spokes, round hub."""
    cx, cy, cz = centre
    hw = width / 2
    ri = r * 0.8
    rings = []
    for rr, t in ((r, -hw), (r, hw), (ri, hw), (ri, -hw)):
        rings.append(add_ring(m, [(cx + rr * math.cos(2 * math.pi * i / n + 0.26), cy + t,
                                   cz + rr * math.sin(2 * math.pi * i / n + 0.26)) for i in range(n)]))
    bridge(m, rings[0], rings[1], iron)
    bridge(m, rings[1], rings[2], wood)
    bridge(m, rings[2], rings[3], wood)
    bridge(m, rings[3], rings[0], wood)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        beam(m, (cx + 0.1 * math.cos(a), cy, cz + 0.1 * math.sin(a)),
             (cx + (ri + 0.02) * math.cos(a), cy, cz + (ri + 0.02) * math.sin(a)), r * 0.05, wood, n=4)
    tube(m, "y", centre, 8, [(r * 0.17, -hw - 0.08, wood), (r * 0.17, hw + 0.08, iron), (r * 0.1, hw + 0.13, iron)],
         rot=22.5)


def pumpkin(m, centre, r, h, slot, stem, ribs=8, lean=0.0, stem_h=None):
    """Ribbed pumpkin: ribs alternate radius, squashed sphere, dimpled top, a short curved stem."""
    n = ribs * 2
    prof = [(0.4, 0.0), (0.82, 0.12), (1.0, 0.38), (0.94, 0.66), (0.66, 0.9), (0.3, 0.96), (0.12, 0.9)]
    levels = []
    for k, (rr, zz) in enumerate(prof):
        rad = [r * rr * (1.0 if i % 2 == 0 else 0.86 + 0.06 * (k == 0)) for i in range(n)]
        levels.append((rad, zz * h, slot))
    tube(m, "z", centre, n, levels, rot=m.rnd.uniform(0, 30), jitter=0.025, fill=True)
    cx, cy, cz = centre
    sh = stem_h or h * 0.35
    a = m.rnd.uniform(0, 2 * math.pi)
    lx, ly = math.cos(a), math.sin(a)
    limb(m, [(cx, cy, cz + h * 0.82), (cx + lx * 0.02, cy + ly * 0.02, cz + h * 0.9 + sh * 0.6),
             (cx + lx * sh * 0.45, cy + ly * sh * 0.45, cz + h * 0.86 + sh)],
         [r * 0.13, r * 0.1, r * 0.07], stem, n=5)


def blade(m, root, direction, length, width, droop, slot, segs=3, ridge=0.02):
    """Long leaf: a thin triangular-section strip that arcs out from `root` and droops, tapering to a point."""
    root = Vector(root)
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    pts = []
    for i in range(segs + 1):
        t = i / segs
        p = root + d * (length * t) + Vector((0, 0, -droop * t * t))
        pts.append(p)
    rings = []
    for i, p in enumerate(pts[:-1]):
        w = width * (1 - 0.55 * i / segs)
        up = Vector((0, 0, ridge))
        rings.append(add_ring(m, [p - side * w, p + up, p + side * w]))
    tip = m.bm.verts.new(pts[-1])
    m.face(rings[0], slot)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, slot)
    for i in range(3):
        m.face((rings[-1][i], rings[-1][(i + 1) % 3], tip), slot)


# ---- barn ----------------------------------------------------------------------------------------------------------
def build_barn():
    m = Mesh("SM_Farm_Barn", ["Wall", "Trim", "Roof", "Door", "Hay", "Inside"], seed=101)
    hl, hw = BARN_L / 2, BARN_W / 2
    wall = [(-hw, 0.0), (hw, 0.0), (hw, BARN_EAVE), (BARN_KNEE_Y, BARN_KNEE), (0.0, BARN_RIDGE),
            (-BARN_KNEE_Y, BARN_KNEE), (-hw, BARN_EAVE)]
    extrude_x(m, wall, -hl, hl, "Wall")
    # roof: a thick gambrel shell from eave to eave, overhanging the gables
    dx, dz = BARN_KNEE_Y - hw, BARN_KNEE - BARN_EAVE
    k = 0.42
    inner = [(-hw + dx * k, BARN_EAVE - dz * k), (-BARN_KNEE_Y, BARN_KNEE), (0.0, BARN_RIDGE),
             (BARN_KNEE_Y, BARN_KNEE), (hw - dx * k, BARN_EAVE - dz * k)]
    # inner goes from -y to +y over the top: its left side is up, the outside
    outer = offset_line(inner, ROOF_T)
    shell = inner + outer[::-1]
    extrude_x(m, shell, -hl - ROOF_OVER, hl + ROOF_OVER, "Roof")
    # bargeboards (white) along both gables, and a ridge cap
    mid = offset_line(inner, ROOF_T / 2)
    for sx in (-1, 1):
        x = sx * (hl + ROOF_OVER + 0.03)
        for (y0, z0), (y1, z1) in zip(mid, mid[1:]):
            bar(m, (x, y0, z0), (x, y1, z1), ROOF_T + 0.14, 0.12, "Trim", up=(1, 0, 0))
    # corner boards
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(m, (sx * hl, sy * hw, BARN_EAVE / 2 - 0.1), (0.28, 0.28, BARN_EAVE - 0.2), "Trim", chamfer=0.03)
    # big double doors on +X with white frames and X braces
    xf = hl
    dw, dh = 1.6, 3.7
    for sy in (-1, 1):
        yc = sy * dw / 2
        rbox(m, (xf + 0.05, yc, dh / 2), (0.1, dw - 0.04, dh), "Door", chamfer=0.02)
        t = 0.17
        y0, y1 = yc - dw / 2 + t / 2, yc + dw / 2 - t / 2
        x = xf + 0.13
        for a, b in (((x, y0, t / 2), (x, y1, t / 2)), ((x, y0, dh - t / 2), (x, y1, dh - t / 2)),
                     ((x, y0, 0.0), (x, y0, dh)), ((x, y1, 0.0), (x, y1, dh)),
                     ((x, y0, t), (x, y1, dh - t)), ((x, y1, t), (x, y0, dh - t))):
            bar(m, a, b, t, 0.08, "Trim", up=(1, 0, 0))
    for a, b in (((xf + 0.08, -dw - 0.12, 0.0), (xf + 0.08, -dw - 0.12, dh + 0.24)),
                 ((xf + 0.08, dw + 0.12, 0.0), (xf + 0.08, dw + 0.12, dh + 0.24)),
                 ((xf + 0.08, -dw - 0.24, dh + 0.12), (xf + 0.08, dw + 0.24, dh + 0.12))):
        bar(m, a, b, 0.24, 0.12, "Trim", up=(1, 0, 0))
    # a gable hood over the doors (tiny roof)
    for sy in (-1, 1):
        bar(m, (xf + 0.45, sy * (dw + 0.45), dh + 0.32), (xf + 0.45, -sy * 0.08, dh + 0.64), 0.75, 0.12, "Roof",
            up=(1, 0, 0))
    # hayloft: dark opening, white frame, hay spilling out, door swung open, hoist beam
    lz0, lz1, lw = 5.25, 6.95, 0.8
    rbox(m, (xf + 0.03, 0, (lz0 + lz1) / 2), (0.06, 2 * lw, lz1 - lz0), "Inside")
    for a, b in (((xf + 0.1, -lw - 0.08, lz0 - 0.08), (xf + 0.1, lw + 0.08, lz0 - 0.08)),
                 ((xf + 0.1, -lw - 0.08, lz1 + 0.08), (xf + 0.1, lw + 0.08, lz1 + 0.08)),
                 ((xf + 0.1, -lw - 0.08, lz0 - 0.16), (xf + 0.1, -lw - 0.08, lz1 + 0.16)),
                 ((xf + 0.1, lw + 0.08, lz0 - 0.16), (xf + 0.1, lw + 0.08, lz1 + 0.16))):
        bar(m, a, b, 0.17, 0.12, "Trim", up=(1, 0, 0))
    tube(m, "z", (xf + 0.12, 0.0, 0), 10, [(ell(10, 0.42, 0.74), lz0 - 0.04, "Hay"), (ell(10, 0.44, 0.76), lz0 + 0.3, "Hay"),
                                          (ell(10, 0.32, 0.6), lz0 + 0.62, "Hay"), (ell(10, 0.12, 0.25), lz0 + 0.8, "Hay")],
         rot=18, jitter=0.06)
    hull(m, blob(m.rnd, (xf + 0.42, -0.3, lz0 - 0.02), (0.3, 0.4, 0.26), n=12, rough=0.12), "Hay")
    oy = lw + 0.2
    rbox(m, (xf + 0.06, oy + 0.66, (lz0 + lz1) / 2), (0.08, 1.3, lz1 - lz0 - 0.05), "Door")
    for a, b in (((xf + 0.13, oy + 0.08, lz0 + 0.08), (xf + 0.13, oy + 1.24, lz1 - 0.08)),
                 ((xf + 0.13, oy + 1.24, lz0 + 0.08), (xf + 0.13, oy + 0.08, lz1 - 0.08))):
        bar(m, a, b, 0.14, 0.06, "Trim", up=(1, 0, 0))
    for a, b in (((xf + 0.13, oy + 0.0, lz0), (xf + 0.13, oy + 1.32, lz0)),
                 ((xf + 0.13, oy + 0.0, lz1), (xf + 0.13, oy + 1.32, lz1))):
        bar(m, a, b, 0.14, 0.06, "Trim", up=(0, 0, 1))
    rbox(m, (xf + 0.55, 0, 7.75), (1.3, 0.22, 0.22), "Inside", chamfer=0.03)
    beam(m, (xf + 1.05, 0, 7.64), (xf + 1.05, 0, 6.9), 0.02, "Inside", n=4)
    rbox(m, (xf + 1.05, 0, 6.85), (0.1, 0.06, 0.14), "Inside", chamfer=0.02)
    # side windows with white frames and crosses
    for sy in (-1, 1):
        for x in (-2.6, 2.6):
            y = sy * (hw + 0.03)
            rbox(m, (x, y, 2.6), (1.0, 0.06, 1.0), "Inside")
            yb = sy * (hw + 0.08)
            for a, b, up in (((x - 0.56, yb, 2.04), (x + 0.56, yb, 2.04), (0, 0, 1)),
                             ((x - 0.56, yb, 3.16), (x + 0.56, yb, 3.16), (0, 0, 1)),
                             ((x - 0.56, yb, 2.0), (x - 0.56, yb, 3.2), (1, 0, 0)),
                             ((x + 0.56, yb, 2.0), (x + 0.56, yb, 3.2), (1, 0, 0)),
                             ((x, yb, 2.1), (x, yb, 3.1), (1, 0, 0)),
                             ((x - 0.5, yb, 2.6), (x + 0.5, yb, 2.6), (0, 0, 1))):
                bar(m, a, b, 0.12, 0.1, "Trim", up=up if up != (1, 0, 0) else (0, 1, 0))
        # a sill plank along the foot of each long wall
        rbox(m, (0, sy * (hw + 0.04), 0.12), (BARN_L, 0.1, 0.24), "Trim", chamfer=0.02)
    # back gable: a small hayloft window
    for sx in (-1,):
        x = sx * (hl + 0.03)
        rbox(m, (x, 0, 6.0), (0.06, 1.0, 1.0), "Inside")
        for a, b in (((x - 0.05, -0.55, 5.45), (x - 0.05, 0.55, 5.45)), ((x - 0.05, -0.55, 6.55), (x - 0.05, 0.55, 6.55)),
                     ((x - 0.05, -0.55, 5.4), (x - 0.05, -0.55, 6.6)), ((x - 0.05, 0.55, 5.4), (x - 0.05, 0.55, 6.6)),
                     ((x - 0.05, -0.45, 5.5), (x - 0.05, 0.45, 6.5)), ((x - 0.05, 0.45, 5.5), (x - 0.05, -0.45, 6.5))):
            bar(m, a, b, 0.12, 0.1, "Trim", up=(1, 0, 0))
    pts = [(x, y, z) for x in (-hl - ROOF_OVER + 0.1, hl + ROOF_OVER - 0.1) for y, z in wall + outer]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Farm_Barn", [pts])


# ---- silo ----------------------------------------------------------------------------------------------------------
def build_silo():
    m = Mesh("SM_Farm_Silo", ["Wall", "Band", "Cap"], seed=102)
    R, H = 1.7, 9.4
    tube(m, "z", (0, 0, 0), 12, [(R + 0.12, 0.0, "Band"), (R + 0.12, 0.35, "Band"), (R, 0.35, "Wall"),
                                 (R * 0.97, H, "Wall")], rot=15, jitter=0.008)
    for z in (1.9, 3.7, 5.5, 7.3):
        rr = R * (1 - 0.03 * z / H) + 0.05
        tube(m, "z", (0, 0, 0), 12, [(rr, z, "Band"), (rr, z + 0.14, "Band")], rot=15)
    tube(m, "z", (0, 0, 0), 12, [(R + 0.12, H - 0.05, "Cap"), (R + 0.12, H + 0.12, "Cap"), (R * 0.88, H + 0.75, "Cap"),
                                 (R * 0.55, H + 1.3, "Cap"), (0.3, H + 1.55, "Cap")], rot=15)
    tube(m, "z", (0, 0, 0), 6, [(0.24, H + 1.5, "Band"), (0.24, H + 1.75, "Band"), (0.36, H + 1.78, "Cap"),
                                (0.36, H + 1.86, "Cap"), (0.05, H + 2.02, "Cap")], rot=0)
    # ladder up the +X side
    xl = R + 0.16
    for y in (-0.24, 0.24):
        bar(m, (xl, y, 0.35), (xl - 0.05, y, H + 0.3), 0.07, 0.07, "Band")
    z = 0.75
    while z < H + 0.1:
        bar(m, (xl - 0.02, -0.24, z), (xl - 0.02, 0.24, z), 0.05, 0.05, "Band")
        z += 0.45
    # blower pipe up the -Y side, hooking over into the dome
    yp = -(R + 0.22)
    limb(m, [(0.25, yp, 0.0), (0.25, yp, H - 0.2), (0.2, yp + 0.05, H + 0.35), (0.15, yp + 0.55, H + 0.75)],
         [0.13, 0.13, 0.13, 0.12], "Band", n=6)
    tube(m, "z", (0.25, yp, 0), 6, [(0.2, 0.0, "Band"), (0.2, 0.4, "Band")])
    pts = cyl_pts("z", (0, 0, 0), R + 0.05, 0.0, H, 12) + [(0, 0, H + 1.6)]
    return [m.finish()] + collision_hulls("SM_Farm_Silo", [pts])


# ---- windmill ------------------------------------------------------------------------------------------------------
def build_windmill():
    m = Mesh("SM_Farm_Windmill", ["Wall", "Cap", "Frame", "Door", "Window"], seed=103)
    r0, r1, H = 2.55, 1.75, 9.0
    tube(m, "z", (0, 0, 0), 8, [(r0 + 0.12, 0.0, "Frame"), (r0 + 0.12, 0.3, "Frame"), (r0, 0.3, "Wall"),
                                (r1, H, "Wall")], rot=22.5, jitter=0.01)
    ap = math.cos(math.radians(22.5))

    def face_x(z):
        return (r0 + (r1 - r0) * z / H) * ap
    lean = math.degrees(math.atan2((r0 - r1) * ap, H))
    # door on the +X face
    xd = face_x(1.1)
    rbox(m, (xd + 0.04, 0, 1.15), (0.12, 1.2, 1.9), "Door", ry=-lean, chamfer=0.03)
    rbox(m, (face_x(2.2) + 0.06, 0, 2.2), (0.14, 1.5, 0.2), "Frame", ry=-lean, chamfer=0.03)
    for sy in (-1, 1):
        rbox(m, (face_x(1.1) + 0.07, sy * 0.68, 1.1), (0.14, 0.18, 2.2), "Frame", ry=-lean, chamfer=0.03)
    # windows: +X face up high, and the side faces
    def window(yaw, z, w, h):
        mark = _mark(m)
        xw = face_x(z)
        rbox(m, (xw + 0.03, 0, 0), (0.08, w, h), "Window", ry=-lean)
        rbox(m, (xw + 0.06, 0, -h / 2 - 0.06), (0.16, w + 0.3, 0.13), "Frame", ry=-lean, chamfer=0.02)
        rbox(m, (xw + 0.06, 0, h / 2 + 0.06), (0.16, w + 0.3, 0.13), "Frame", ry=-lean, chamfer=0.02)
        rbox(m, (xw + 0.06, 0, 0), (0.1, 0.07, h), "Frame", ry=-lean)
        _place(m, mark, (0, 0, z), rz=yaw)
    window(0, 5.7, 0.75, 0.95)
    for yaw, z in ((90, 2.6), (90, 6.6), (270, 2.6), (270, 6.6), (180, 5.4), (45, 2.4), (315, 5.8)):
        window(yaw, z, 0.6, 0.8)
    # reefing stage: an octagonal deck ring with a rail, on diagonal struts
    zs = 3.9
    rs = r0 + (r1 - r0) * zs / H
    inner = [(rs * math.cos(math.radians(22.5 + 45 * i)), rs * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    outer = [(x * (rs + 0.75) / rs, y * (rs + 0.75) / rs) for x, y in inner]
    for k in range(8):
        a, b = k, (k + 1) % 8
        quad = [inner[a], outer[a], outer[b], inner[b]]
        bot = add_ring(m, [(x, y, zs - 0.16) for x, y in quad])
        top = add_ring(m, [(x, y, zs) for x, y in quad])
        cap(m, bot, "Frame", up=False)
        bridge(m, bot, top, "Frame")
        cap(m, top, "Frame")
        ox, oy = outer[a]
        ux, uy = ox / (rs + 0.75), oy / (rs + 0.75)
        px, py = ox - ux * 0.06, oy - uy * 0.06
        beam(m, (px, py, zs), (px, py, zs + 0.85), 0.045, "Frame", n=4)
        bx, by = outer[b][0] - ux * 0.06 * 0 - outer[b][0] / (rs + 0.75) * 0.06, outer[b][1] - outer[b][1] / (rs + 0.75) * 0.06
        bar(m, (px, py, zs + 0.82), (bx, by, zs + 0.82), 0.07, 0.06, "Frame")
        rx, ry = inner[a]
        beam(m, (rx * 0.97 + ux * 0.0, ry * 0.97, zs - 1.1), (px, py, zs - 0.12), 0.05, "Frame", n=4)
    # cap: overhanging boat-ish dome
    tube(m, "z", (0, 0, 0), 8, [(r1 + 0.32, H - 0.05, "Cap"), (r1 + 0.32, H + 0.25, "Cap"), (r1 + 0.05, H + 1.35, "Cap"),
                                (0.9, H + 2.2, "Cap"), (0.15, H + 2.55, "Cap")], rot=22.5)
    # hub stub out to the front (the sails mount on its end)
    hx, _, hz = WINDMILL_HUB
    tube(m, "x", (0, 0, hz), 8, [(0.28, 1.0, "Frame"), (0.28, hx - 0.15, "Frame"), (0.36, hx - 0.15, "Frame"),
                                 (0.36, hx, "Frame")], rot=22.5)
    # tail pole down to the ground at the back, with a small capstan wheel
    beam(m, (-r1 - 0.1, 0, H + 0.4), (-4.4, 0, 0.55), 0.13, "Frame", n=6)
    beam(m, (-r1 + 0.3, -0.6, H + 0.2), (-3.6, 0, 2.3), 0.07, "Frame", n=4)
    beam(m, (-r1 + 0.3, 0.6, H + 0.2), (-3.6, 0, 2.3), 0.07, "Frame", n=4)
    spoked_wheel(m, (-4.4, 0, 0.55), 0.55, 0.12, "Frame", "Frame", spokes=6, n=10)
    tower = cyl_pts("z", (0, 0, 0), r0, 0.0, 0.05, 8) + cyl_pts("z", (0, 0, 0), r1 * 0.95, H, H + 0.01, 8) + \
        cyl_pts("z", (0, 0, 0), rs + 0.7, zs - 0.15, zs, 8)
    capp = cyl_pts("z", (0, 0, 0), r1 + 0.25, H, H + 1.3, 8) + [(0, 0, H + 2.5)]
    return [m.finish()] + collision_hulls("SM_Farm_Windmill", [tower, capp])


def build_sails():
    m = Mesh("SM_Farm_Windmill_Sails", ["Sail", "Frame"], seed=104)
    tube(m, "x", (0, 0, 0), 8, [(0.32, -0.02, "Frame"), (0.32, 0.12, "Frame"), (0.16, 0.26, "Frame")], rot=22.5)
    pieces = []
    for k in range(4):
        mark = _mark(m)
        # arm along +Z in local space: stock, canvas panel to one side (the trailing side), lattice bars
        bar(m, (0.02, 0, 0.2), (0.02, 0, SAIL_R), 0.26, 0.2, "Frame", up=(1, 0, 0))
        z0, z1, w = 0.9, SAIL_R - 0.1, 1.3
        rbox(m, (-0.04, w / 2 + 0.08, (z0 + z1) / 2), (0.06, w, z1 - z0), "Sail", rx=m.rnd.uniform(-1, 1))
        rbox(m, (0.02, w + 0.12, (z0 + z1) / 2), (0.13, 0.13, z1 - z0 + 0.05), "Frame", chamfer=0.02)
        z = z0
        while z <= z1 + 0.01:
            bar(m, (0.04, -0.26, z), (0.04, w + 0.16, z), 0.09, 0.09, "Frame", up=(1, 0, 0))
            z += (z1 - z0) / 4
        _place(m, mark, (0, 0, 0), rx=90 * k)
        lo, hi = (-0.1, -0.25, 0.3), (0.1, w + 0.18, SAIL_R)
        c = [Vector(p) for p in box_pts(lo, hi)]
        R = Matrix.Rotation(math.radians(90 * k), 3, "X")
        pieces.append([tuple(R @ p) for p in c])
    return [m.finish()] + collision_hulls("SM_Farm_Windmill_Sails", pieces)


# ---- hay -----------------------------------------------------------------------------------------------------------
def build_bale_round():
    m = Mesh("SM_Farm_HayBale_Round", ["Hay", "End"], seed=105)
    n, ap = 10, 0.78
    rv = ap / math.cos(math.pi / n)
    rot = -90 + 180.0 / n                         # a flat face down
    c = (0, 0, ap)
    L = 0.7
    rings = [(0.16, 0.07), (0.4, 0.04), (0.52, 0.02), (0.86, 0.0), (0.97, 0.1), (1.0, 0.45)]
    rings = rings + [(r, -d) for r, d in rings[::-1]]          # d = distance in from the -Y end (mirrored: from +Y)
    # one slot per band (the band from this ring to the next); the last entry caps the +Y end
    slots = ["End", "Hay", "End", "Hay", "Hay", "Hay", "Hay", "Hay", "End", "Hay", "End", "End"]
    lv = [(rv * r, (-L + d) if d >= 0 and i < 6 else (L + d), s) for i, ((r, d), s) in enumerate(zip(rings, slots))]
    loops = tube(m, "y", c, n, [(r, t, s) for r, t, s in lv], rot=rot)
    for ring in loops[:4] + loops[-4:]:
        for v in ring:
            v.co.x += m.rnd.uniform(-0.02, 0.02)
            v.co.z = max(v.co.z + m.rnd.uniform(-0.02, 0.02), 0.03)
    pts = cyl_pts("y", c, rv * 0.97, -L + 0.04, L - 0.04, n)
    return [m.finish()] + collision_hulls("SM_Farm_HayBale_Round", [pts])


def build_bale_square():
    m = Mesh("SM_Farm_HayBale_Square", ["Hay", "Twine"], seed=106)
    # five pressed flakes side by side: the grooves between them read as a bale, tops stay level for stacking
    k = 5
    for i in range(k):
        x = -0.6 + 1.2 * (i + 0.5) / k
        h = 0.5 + m.rnd.uniform(-0.012, 0.012)
        w = 0.6 + m.rnd.uniform(-0.02, 0.02)
        rbox(m, (x, m.rnd.uniform(-0.01, 0.01), h / 2), (1.2 / k + 0.005, w, h), "Hay", chamfer=0.035, jitter=0.01)
    for x in (-0.3, 0.3):
        x += m.rnd.uniform(-0.03, 0.03)
        rbox(m, (x, 0, 0.26), (0.05, 0.63, 0.53), "Twine", chamfer=0.07)
    return [m.finish(), collision_box("SM_Farm_HayBale_Square", (1.18, 0.58, 0.5), (0, 0, 0.25))]


def build_haystack():
    m = Mesh("SM_Farm_HayStack", ["Hay", "Base", "Fork", "Tine"], seed=107)
    # beehive mound: a darker trodden skirt at the foot, a bulging body, a pointed crown; big vertical facets
    n = 12
    prof = [(1.3, 0.0, "Base"), (1.55, 0.26, "Hay"), (1.63, 0.62, "Hay"), (1.52, 1.04, "Hay"), (1.2, 1.46, "Hay"),
            (0.78, 1.84, "Hay"), (0.3, 2.14, "Hay"), (0.12, 2.22, "Hay")]
    loops = tube(m, "z", (0, 0, 0), n, prof, rot=7, jitter=0.01)
    for i in range(n):                                  # each column bulges as one, so facets stay big and clean
        f = 1 + m.rnd.uniform(-0.06, 0.06)
        for ring in loops[:-1]:
            ring[i].co.x *= f
            ring[i].co.y *= f
    for v in loops[-1]:                                 # crown leans a touch off-centre
        v.co.x += 0.08
        v.co.y -= 0.05

    def surf(a, z):
        for (r0, z0, _), (r1, z1, _) in zip(prof, prof[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return prof[-1][0]
    # straw tufts poking out of the mound, pointing out and down
    for k in range(7):
        a = math.radians(51 * k + m.rnd.uniform(-12, 12))
        z = (0.6, 1.15, 1.5)[k % 3] + m.rnd.uniform(-0.08, 0.08)
        r = surf(a, z) - 0.04
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = -sa, ca
        w = 0.24
        tip_r = r + m.rnd.uniform(0.32, 0.42)
        hull(m, [(r * ca + tx * w, r * sa + ty * w, z + 0.08), (r * ca - tx * w, r * sa - ty * w, z + 0.08),
                 ((r - 0.12) * ca, (r - 0.12) * sa, z + 0.24),
                 (tip_r * ca + tx * 0.04, tip_r * sa + ty * 0.04, z - m.rnd.uniform(0.2, 0.3)),
                 (tip_r * ca - tx * 0.06, tip_r * sa - ty * 0.06, z - m.rnd.uniform(0.14, 0.24))], "Hay")
    # a top tuft
    for k in range(3):
        a = math.radians(120 * k + 20)
        hull(m, [(0.08 + 0.1 * math.cos(a + 1), -0.05 + 0.1 * math.sin(a + 1), 2.12),
                 (0.08 + 0.1 * math.cos(a - 1), -0.05 + 0.1 * math.sin(a - 1), 2.12), (0.08, -0.05, 2.28),
                 (0.08 + 0.3 * math.cos(a), -0.05 + 0.3 * math.sin(a), 2.42)], "Hay")
    # pitchfork stuck in the +X side, tines up
    a, b = Vector((2.1, 0.55, 0.0)), Vector((1.55, 0.75, 1.75))
    beam(m, a, b, 0.05, "Fork", n=5)
    d = (b - a).normalized()
    side = d.cross(Vector((1, 0, 0))).normalized()
    head = b + d * 0.04
    bar(m, head - side * 0.17, head + side * 0.17, 0.06, 0.05, "Tine", up=d.cross(side))
    for s in (-0.15, 0.0, 0.15):
        base = head + side * s
        beam(m, base, base + d * 0.45 + Vector((0.06, 0, 0)), 0.018, "Tine", n=4)
    beam(m, b - d * 0.05, b + d * 0.06, 0.055, "Tine", n=6)
    pts = cyl_pts("z", (0, 0, 0), 1.45, 0.0, 0.95, 12) + cyl_pts("z", (0, 0, 0), 1.0, 1.55, 1.6, 10) + [(0.05, 0, 2.15)]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Farm_HayStack", [pts])


# ---- pumpkins and corn ---------------------------------------------------------------------------------------------
def build_pumpkin_a():
    m = Mesh("SM_Farm_Pumpkin_A", ["Skin", "Stem"], seed=108)
    pumpkin(m, (0, 0, 0), 0.45, 0.62, "Skin", "Stem", ribs=8, stem_h=0.18)
    # a leaf curling off the stem
    blade(m, (0.02, 0.0, 0.6), (0.6, 0.8, 0.25), 0.32, 0.09, 0.12, "Stem", segs=3, ridge=0.03)
    pts = cyl_pts("z", (0, 0, 0), 0.4, 0.04, 0.42, 8) + [(0, 0, 0.6)]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Farm_Pumpkin_A", [pts])


def build_pumpkin_b():
    m = Mesh("SM_Farm_Pumpkin_B", ["Skin", "Gourd", "Stem"], seed=109)
    pumpkin(m, (-0.2, -0.04, 0), 0.22, 0.3, "Skin", "Stem", ribs=7, stem_h=0.09)
    pumpkin(m, (0.04, 0.16, 0), 0.17, 0.24, "Skin", "Stem", ribs=6, stem_h=0.07)
    # gourd lying in front: round bulb, neck curving up at the end
    path = [(0.2, -0.36, 0.11), (0.21, -0.31, 0.11), (0.23, -0.22, 0.12), (0.25, -0.13, 0.11), (0.27, -0.06, 0.12),
            (0.28, -0.01, 0.17), (0.28, 0.01, 0.23)]
    limb(m, path, [0.03, 0.1, 0.115, 0.08, 0.05, 0.045, 0.034], "Gourd", n=8)
    limb(m, [(0.28, 0.01, 0.22), (0.285, 0.02, 0.27), (0.3, 0.05, 0.3)], [0.018, 0.016, 0.012], "Stem", n=4)
    pts = [(x, y, z) for x, y in ((-0.42, -0.25), (-0.42, 0.2), (0.2, 0.32), (0.36, 0.0), (0.33, -0.45), (0.0, -0.3)) for z in (0.0, 0.26)]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Farm_Pumpkin_B", [pts])


def build_corn_row():
    m = Mesh("SM_Farm_Corn_Row", ["Stalk", "Leaf", "Cob", "Soil"], seed=110)
    # soil ridge along X
    extrude_x(m, [(-0.34, -0.03), (0.34, -0.03), (0.2, 0.08), (0.05, 0.12), (-0.16, 0.1)], -1.0, 1.0, "Soil")
    xs = [-0.78, -0.4, -0.02, 0.38, 0.76]
    for i, x in enumerate(xs):
        x += m.rnd.uniform(-0.05, 0.05)
        y = m.rnd.uniform(-0.06, 0.06)
        h = m.rnd.uniform(1.85, 2.2)
        bend = (m.rnd.uniform(-0.12, 0.12), m.rnd.uniform(-0.12, 0.12))
        pts = [(x, y, 0.0), (x + bend[0] * 0.2, y + bend[1] * 0.2, h * 0.4), (x + bend[0] * 0.6, y + bend[1] * 0.6, h * 0.75),
               (x + bend[0], y + bend[1], h)]
        limb(m, pts, [0.06, 0.05, 0.036, 0.016], "Stalk", n=5)

        def at(t):
            return Vector((x + bend[0] * t * t, y + bend[1] * t * t, h * t))
        # leaves, alternating sides, arching out and drooping
        a0 = m.rnd.uniform(0, 360)
        for k, t in enumerate((0.25, 0.4, 0.55, 0.7, 0.84)):
            a = math.radians(a0 + 180 * k + m.rnd.uniform(-35, 35))
            d = (math.cos(a), math.sin(a) * 0.75, 0.75 - 0.25 * t)
            blade(m, at(t), d, m.rnd.uniform(0.6, 0.8) * (1.15 - 0.4 * t), 0.11, 0.42, "Leaf", segs=3, ridge=0.035)
        # tassel
        top = at(1.0)
        for k in range(3):
            a = math.radians(a0 + 120 * k)
            beam(m, top, top + Vector((0.12 * math.cos(a), 0.12 * math.sin(a), 0.16)), 0.012, "Cob", n=3)
        # one or two cobs, husk green at the base, yellow tip showing
        for t in ((0.5,) if i % 2 else (0.45, 0.6)):
            a = math.radians(a0 + 90 + m.rnd.uniform(-30, 30))
            base = at(t) + Vector((0.04 * math.cos(a), 0.04 * math.sin(a), 0.0))
            d = Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 0.9)).normalized()
            tube_pts = [base, base + d * 0.12, base + d * 0.24, base + d * 0.3]
            limb(m, tube_pts[:3], [0.045, 0.068, 0.062], "Leaf", n=6)
            hull(m, blob(m.rnd, tuple(base + d * 0.25), (0.06, 0.06, 0.06), n=8, rough=0.05), "Cob")
            limb(m, [base + d * 0.2, base + d * 0.31, base + d * 0.38], [0.06, 0.052, 0.016], "Cob", n=6)
    return [m.finish()]


# ---- scarecrow -----------------------------------------------------------------------------------------------------
def build_scarecrow():
    m = Mesh("SM_Farm_Scarecrow", ["Post", "Shirt", "Patch", "Hat", "Head", "Face"], seed=111)
    rbox(m, (0, 0, 1.0), (0.11, 0.11, 2.0), "Post", rz=4, chamfer=0.015, jitter=0.006)
    rbox(m, (-0.07, 0, 1.47), (0.09, 1.7, 0.09), "Post", rx=2, chamfer=0.015, jitter=0.006)
    # shirt: tapered torso, sleeves drooping along the crossbar
    tube(m, "z", (0.0, 0, 0), 4, [(0.29, 0.92, "Shirt"), (0.33, 1.2, "Shirt"), (0.36, 1.5, "Shirt"), (0.2, 1.6, "Shirt")],
         rot=45, jitter=0.04)
    for sy in (-1, 1):
        bar(m, (-0.04, sy * 0.18, 1.47), (-0.06, sy * 0.68, 1.42), 0.22, 0.22, "Shirt", up=(1, 0, 0))
        # straw hands
        for k in range(3):
            tip = (-0.06 + m.rnd.uniform(-0.06, 0.06), sy * (0.85 + m.rnd.uniform(0, 0.06)), 1.38 + m.rnd.uniform(-0.08, 0.06))
            hull(m, [(-0.08, sy * 0.68, 1.36), (-0.03, sy * 0.68, 1.48), (-0.12, sy * 0.68, 1.48), tip], "Hat")
    # straw at the waist
    for k in range(5):
        y = -0.18 + 0.09 * k
        tip = (0.05 + m.rnd.uniform(-0.05, 0.05), y * 1.2, 0.68 + m.rnd.uniform(-0.05, 0.04))
        hull(m, [(0.1, y - 0.05, 0.94), (0.1, y + 0.05, 0.94), (-0.04, y, 0.94), tip], "Hat")
    # patches on the front and a sleeve
    rbox(m, (0.205, 0.09, 1.15), (0.03, 0.16, 0.15), "Patch", rx=12)
    rbox(m, (0.07, -0.5, 1.45), (0.04, 0.16, 0.16), "Patch", rx=-8)
    rbox(m, (0.2, -0.1, 1.37), (0.03, 0.1, 0.1), "Patch", rx=-20)
    # sack head with a stitched face: big enough to read from above, the hat pushed back so the face shows
    hull(m, blob(m.rnd, (0.0, 0, 1.85), (0.24, 0.25, 0.26), n=16, rough=0.04), "Head")
    tube(m, "z", (0.0, 0, 0), 6, [(0.13, 1.57, "Head"), (0.1, 1.64, "Head")], rot=30)
    for sy in (-1, 1):                                   # button-cross eyes
        rbox(m, (0.235, sy * 0.09, 1.9), (0.04, 0.085, 0.085), "Face", rx=45)
    for k in range(5):                                   # stitched grin
        y = -0.1 + 0.05 * k
        rbox(m, (0.225, y, 1.75 + (0.02 if k in (0, 4) else 0.0)), (0.04, 0.042, 0.022), "Face")
    rbox(m, (0.245, 0, 1.83), (0.05, 0.05, 0.05), "Patch", rx=45, ry=45)   # a red button nose
    # floppy straw hat with a red band, tipped back
    mark = _mark(m)
    tube(m, "z", (0, 0, 0), 8, [(0.44, -0.03, "Hat"), (0.46, 0.01, "Hat"), (0.21, 0.02, "Hat"), (0.21, 0.08, "Patch"),
                                (0.2, 0.13, "Hat"), (0.16, 0.25, "Hat"), (0.05, 0.27, "Hat")], rot=22.5, jitter=0.04)
    _place(m, mark, (-0.05, 0, 2.06), ry=-16, rx=6)
    return [m.finish(triangulate=True), collision_box("SM_Farm_Scarecrow", (0.4, 0.5, 2.1), (0, 0, 1.05))]


# ---- tractor -------------------------------------------------------------------------------------------------------
def build_tractor():
    m = Mesh("SM_Farm_Tractor", ["Body", "Wheel", "Hub", "Seat", "Pipe"], seed=112)
    rr, fr = TRACTOR_REAR_R, TRACTOR_FRONT_R
    xr, xf = -0.75, 1.3
    for sy in (-1, 1):
        wheel(m, (xr, sy * 0.76, rr), rr, 0.46, "Wheel", "Hub", lugs=10, depth=0.1, rim=0.62, side=sy)
        wheel(m, (xf, sy * 0.66, fr), fr, 0.28, "Wheel", "Hub", lugs=7, depth=0.1, rim=0.6, side=sy)
    # axles
    tube(m, "y", (xr, 0, rr), 6, [(0.1, -0.6, "Seat"), (0.1, 0.6, "Seat")])
    tube(m, "y", (xf, 0, fr), 6, [(0.08, -0.55, "Seat"), (0.08, 0.55, "Seat")])
    # chassis and hood (tapers a little to the nose)
    rbox(m, (0.25, 0, 0.62), (2.3, 0.7, 0.36), "Body", chamfer=0.06, jitter=0.01)
    mark = _mark(m)
    rbox(m, (0.0, 0, 0.0), (1.75, 0.84, 0.62), "Body", chamfer=0.1, jitter=0.012)
    for v in m.bm.verts:
        if v not in mark and v.co.x > 0:
            v.co.z -= 0.08 * v.co.x / 0.875 * (1 if v.co.z > 0 else 0)
            v.co.y *= 1 - 0.08 * v.co.x / 0.875
    _place(m, mark, (0.72, 0, 1.06), 0, 0, 0)
    # grille, headlights, front weight
    rbox(m, (1.62, 0, 1.0), (0.08, 0.6, 0.42), "Seat", chamfer=0.02)
    for z in (0.88, 0.98, 1.08):
        rbox(m, (1.66, 0, z), (0.04, 0.54, 0.04), "Pipe")
    for sy in (-1, 1):
        tube(m, "x", (1.55, sy * 0.33, 1.27), 6, [(0.09, 0.0, "Pipe"), (0.09, 0.1, "Hub"), (0.07, 0.12, "Hub")], rot=30)
    rbox(m, (1.75, 0, 0.58), (0.3, 0.9, 0.3), "Seat", chamfer=0.05)
    # stripe along the hood
    for sy in (-1, 1):
        rbox(m, (0.72, sy * 0.415, 1.12), (1.55, 0.03, 0.08), "Hub", rz=sy * 1.5)
    # exhaust stack and air intake
    tube(m, "z", (1.05, 0.22, 0), 6, [(0.075, 1.25, "Pipe"), (0.075, 2.05, "Pipe"), (0.1, 2.05, "Pipe"),
                                      (0.1, 2.15, "Pipe"), (0.06, 2.16, "Pipe")], rot=30)
    tube(m, "z", (0.6, -0.22, 0), 6, [(0.06, 1.3, "Body"), (0.06, 1.62, "Body"), (0.1, 1.62, "Seat"),
                                      (0.1, 1.72, "Seat")], rot=30)
    # cab floor, seat, wheel, fenders, canopy
    rbox(m, (-0.85, 0, 1.0), (1.2, 1.05, 0.14), "Body", chamfer=0.04)
    rbox(m, (-1.05, 0, 1.17), (0.42, 0.5, 0.18), "Seat", chamfer=0.05)
    rbox(m, (-1.27, 0, 1.45), (0.12, 0.5, 0.5), "Seat", ry=-10, chamfer=0.05)
    beam(m, (-0.15, 0, 1.15), (-0.45, 0, 1.6), 0.035, "Seat", n=5)
    mark = _mark(m)
    tube(m, "z", (0, 0, 0), 8, [(0.2, -0.03, "Seat"), (0.2, 0.03, "Seat")], rot=22.5)
    _place(m, mark, (-0.47, 0, 1.63), ry=-30)
    for sy in (-1, 1):
        n = 7
        outer, inner = [], []
        for i in range(n + 1):
            a = math.radians(0 + 180 * i / n)
            for lst, r in ((outer, rr + 0.13), (inner, rr + 0.04)):
                lst.append((xr + r * math.cos(a), rr + r * math.sin(a)))
        prof = outer + inner[::-1]
        y0, y1 = sy * 0.5, sy * 1.02
        a = add_ring(m, [(x, y0, z) for x, z in prof])
        b = add_ring(m, [(x, y1, z) for x, z in prof])
        cap(m, a, "Body", fill=True)
        bridge(m, a, b, "Body")
        cap(m, b, "Body", up=False, fill=True)
    for sx in (-1.45, -0.25):
        for sy in (-1, 1):
            beam(m, (sx, sy * 0.48, 1.05), (sx + (0.05 if sx > -1 else -0.05), sy * 0.48, 2.2), 0.05, "Seat", n=5)
    rbox(m, (-0.85, 0, 2.27), (1.6, 1.3, 0.14), "Body", chamfer=0.05, jitter=0.01)
    rbox(m, (-0.85, 0, 2.36), (1.3, 1.0, 0.08), "Hub", chamfer=0.03)
    # tow hitch
    rbox(m, (-1.55, 0, 0.6), (0.25, 0.2, 0.12), "Seat", chamfer=0.03)
    body = box_pts((-1.45, -0.45, 0.3), (1.9, 0.45, 1.4))
    cab = box_pts((-1.55, -0.62, 1.0), (-0.15, 0.62, 2.4))
    rear = cyl_pts("y", (xr, 0, rr), rr * 0.97, -1.0, 1.0, 10)
    front = cyl_pts("y", (xf, 0, fr), fr * 0.97, -0.8, 0.8, 8)
    return [m.finish(triangulate=True)] + collision_hulls("SM_Farm_Tractor", [body, cab, rear, front])


# ---- cart ----------------------------------------------------------------------------------------------------------
def build_cart():
    m = Mesh("SM_Farm_Cart", ["Wood", "Wheel", "Iron", "Hay"], seed=113)
    R = 0.62
    for sy in (-1, 1):
        spoked_wheel(m, (-0.05, sy * 0.86, R), R, 0.1, "Wheel", "Iron")
    tube(m, "y", (-0.05, 0, R), 6, [(0.05, -0.95, "Iron"), (0.05, 0.95, "Iron")])
    x0, x1, hw, zb = -1.2, 1.0, 0.72, 0.78
    rbox(m, ((x0 + x1) / 2, 0, zb), (x1 - x0, 2 * hw, 0.1), "Wood", chamfer=0.03, jitter=0.01)
    for sy in (-1, 1):
        rbox(m, (-0.05, sy * 0.45, zb - 0.1), (2.3, 0.12, 0.12), "Wheel", chamfer=0.02)     # under beams
    # plank sides with gaps, stakes, iron corner straps
    for z in (zb + 0.18, zb + 0.4):
        for sy in (-1, 1):
            rbox(m, ((x0 + x1) / 2, sy * (hw - 0.03), z), (x1 - x0 + 0.06, 0.06, 0.16), "Wood", rx=m.rnd.uniform(-2, 2),
                 chamfer=0.015, jitter=0.008)
        for sx in (x0, x1):
            rbox(m, (sx, 0, z), (0.06, 2 * hw, 0.16), "Wood", chamfer=0.015, jitter=0.008)
    for sx in (x0 + 0.04, -0.05, x1 - 0.04):
        for sy in (-1, 1):
            rbox(m, (sx, sy * (hw + 0.02), zb + 0.24), (0.1, 0.08, 0.6), "Wood", chamfer=0.02)
            rbox(m, (sx, sy * (hw + 0.05), zb + 0.3), (0.12, 0.03, 0.07), "Iron")
    # hay heaped above the sides
    # a smooth heaped load (no folded lip: it read as a crumpled sack)
    tube(m, "z", (-0.1, 0, 0), 10, [(ell(10, 1.08, 0.68), zb + 0.05, "Hay"), (ell(10, 1.2, 0.8), zb + 0.42, "Hay"),
                                    (ell(10, 1.16, 0.76), zb + 0.62, "Hay"), (ell(10, 0.94, 0.6), zb + 0.86, "Hay"),
                                    (ell(10, 0.56, 0.36), zb + 1.0, "Hay"), (ell(10, 0.2, 0.14), zb + 1.05, "Hay")],
         jitter=0.02)
    # shafts raised forward, resting on a prop
    for sy in (-1, 1):
        a, b = (x1 - 0.2, sy * 0.42, zb - 0.02), (2.0, sy * 0.36, 1.15)
        bar(m, a, b, 0.09, 0.09, "Wood")
        rbox(m, (1.92, sy * 0.36, 1.12), (0.05, 0.11, 0.11), "Iron", ry=-20)
    bar(m, (1.15, -0.4, 0.88), (1.15, 0.4, 0.88), 0.08, 0.08, "Wood")
    bar(m, (1.15, 0, 0.88), (1.25, 0, 0.0), 0.1, 0.1, "Wood", up=(1, 0, 0))
    pts = box_pts((x0, -0.95, 0.04), (x1, 0.95, zb + 0.1)) + [(0.0, 0, zb + 1.0)] + \
        cyl_pts("y", (-0.05, 0, R), R * 0.95, -0.92, 0.92, 8)
    return [m.finish(triangulate=True)] + collision_hulls("SM_Farm_Cart", [pts])


# ---- wheelbarrow ---------------------------------------------------------------------------------------------------
def chamfer_rect(hx, hy, c, z, ox=0.0):
    return [(ox + hx, -hy + c, z), (ox + hx, hy - c, z), (ox + hx - c, hy, z), (ox - hx + c, hy, z),
            (ox - hx, hy - c, z), (ox - hx, -hy + c, z), (ox - hx + c, -hy, z), (ox + hx - c, -hy, z)]


def open_tray(m, bot, top, wall, z0, z1, slot, ox_top=0.0, ox_bot=0.0):
    """Open-topped tray: outer and inner skins joined at the rim. bot/top = (hx, hy, chamfer)."""
    ob = add_ring(m, chamfer_rect(*bot, z0, ox_bot))
    ot = add_ring(m, chamfer_rect(*top, z1, ox_top))
    it = add_ring(m, chamfer_rect(top[0] - wall, top[1] - wall, max(0.01, top[2] - wall * 0.4), z1, ox_top))
    ib = add_ring(m, chamfer_rect(bot[0] - wall, bot[1] - wall, max(0.01, bot[2] - wall * 0.4), z0 + wall, ox_bot))
    cap(m, ob, slot, up=False)
    bridge(m, ob, ot, slot)
    bridge(m, ot, it, slot)
    bridge(m, it, ib, slot)
    cap(m, ib, slot)


def build_wheelbarrow():
    m = Mesh("SM_Farm_Wheelbarrow", ["Tray", "Handle", "Wheel", "Load"], seed=114)
    open_tray(m, (0.3, 0.19, 0.06), (0.5, 0.34, 0.08), 0.04, 0.46, 0.8, "Tray", ox_top=0.06, ox_bot=-0.02)
    for sy in (-1, 1):
        bar(m, (0.64, sy * 0.1, 0.22), (-0.9, sy * 0.3, 0.56), 0.065, 0.065, "Handle")
        rbox(m, (-0.88, sy * 0.3, 0.555), (0.2, 0.08, 0.08), "Wheel", ry=-13, chamfer=0.015)
        bar(m, (-0.28, sy * 0.21, 0.43), (-0.32, sy * 0.24, 0.0), 0.055, 0.055, "Tray", up=(1, 0, 0))
        rbox(m, (-0.32, sy * 0.24, 0.02), (0.12, 0.08, 0.04), "Wheel", chamfer=0.01)
        bar(m, (0.4, sy * 0.15, 0.3), (0.3, sy * 0.15, 0.47), 0.05, 0.05, "Tray", up=(0, 1, 0))      # front strut
    wheel(m, (0.64, 0.0, 0.22), 0.22, 0.12, "Wheel", "Tray", lugs=8, depth=0.12, rim=0.66, side=1)
    tube(m, "y", (0.64, 0, 0.22), 6, [(0.03, -0.12, "Tray"), (0.03, 0.12, "Tray")])
    pumpkin(m, (0.04, 0.0, 0.56), 0.17, 0.24, "Load", "Handle", ribs=7, stem_h=0.07)
    pumpkin(m, (-0.22, 0.03, 0.55), 0.14, 0.2, "Load", "Handle", ribs=6, stem_h=0.06)
    pumpkin(m, (0.28, -0.03, 0.62), 0.13, 0.18, "Load", "Handle", ribs=6, stem_h=0.06)
    return [m.finish(triangulate=True), collision_box("SM_Farm_Wheelbarrow", (1.5, 0.66, 0.8), (-0.08, 0, 0.4))]


# ---- fences --------------------------------------------------------------------------------------------------------
def log_post(m, x, y, r, h, slot):
    """Round log post with a slanted saw-cut top."""
    loops = tube(m, "z", (x, y, 0), 7, [(r * 1.08, 0.0, slot), (r, h * 0.5, slot), (r * 0.96, h, slot)],
                 rot=m.rnd.uniform(0, 50), jitter=0.04)
    a = m.rnd.uniform(0, 2 * math.pi)
    for v in loops[-1]:
        v.co.z += 0.07 * ((v.co.x - x) * math.cos(a) + (v.co.y - y) * math.sin(a)) / r


def log_rail(m, a, b, r, slot):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2 + Vector((0, m.rnd.uniform(-0.015, 0.015), -0.03))
    limb(m, [a, a.lerp(mid, 0.5), mid, mid.lerp(b, 0.5), b], [r * 0.95, r, r * 1.05, r, r * 0.92], slot, n=6)


def build_fence_log():
    m = Mesh("SM_Farm_Fence_Log", ["Post", "Rail"], seed=115)
    for x in (-POST_X, POST_X):
        log_post(m, x, 0, 0.11, 1.12, "Post")
    for z in (0.3, 0.62, 0.94):
        z += m.rnd.uniform(-0.02, 0.02)
        log_rail(m, (-POST_X - 0.1, 0.0, z), (POST_X + 0.1, 0.0, z + m.rnd.uniform(-0.03, 0.03)), 0.065, "Rail")
    return [m.finish(), collision_box("SM_Farm_Fence_Log", (2.0, 0.2, 1.1), (0, 0, 0.55))]


def build_fence_gate():
    m = Mesh("SM_Farm_Fence_Gate", ["Post", "Hinge"], seed=116)
    for x in (-POST_X, POST_X):
        log_post(m, x, 0, 0.14, 1.38, "Post")
        tube(m, "z", (x, 0, 0), 7, [(0.17, 1.1, "Hinge"), (0.17, 1.16, "Hinge")], rot=10)
    # hinge pins on the -X post, latch hook on the +X post
    for z in (0.28, 0.98):
        rbox(m, (-POST_X + 0.15, 0, z), (0.1, 0.06, 0.06), "Hinge")
        tube(m, "z", (-POST_X + 0.19, 0, 0), 6, [(0.025, z - 0.06, "Hinge"), (0.025, z + 0.06, "Hinge")])
    rbox(m, (POST_X - 0.16, 0, 0.98), (0.08, 0.06, 0.1), "Hinge")
    # short rail stubs out to the next fence module's line so the gate reads as part of the run
    pts = [box_pts((x - 0.13, -0.13, 0), (x + 0.13, 0.13, 1.4)) for x in (-POST_X, POST_X)]
    return [m.finish()] + collision_hulls("SM_Farm_Fence_Gate", pts)


def build_gate_leaf():
    m = Mesh("SM_Farm_Fence_Gate_Leaf", ["Gate", "Hinge"], seed=117)
    L = 2 * POST_X - 0.26
    x0, x1 = 0.06, L
    rbox(m, (x0 + 0.05, 0, 0.66), (0.1, 0.1, 1.12), "Gate", chamfer=0.02)                 # hinge stile
    rbox(m, (x1 - 0.04, 0, 0.66), (0.08, 0.08, 1.06), "Gate", chamfer=0.02)               # latch stile
    zs = [0.18, 0.4, 0.62, 0.86, 1.12]
    for z in zs:
        rbox(m, ((x0 + x1) / 2 + 0.02, 0, z), (x1 - x0, 0.06, 0.12 if z < 1.1 else 0.14), "Gate",
             rx=m.rnd.uniform(-1, 1), chamfer=0.015, jitter=0.006)
    bar(m, (x0 + 0.1, 0.05, 0.18), (x1 - 0.1, 0.05, 1.12), 0.11, 0.05, "Gate", up=(0, 1, 0))  # brace
    rbox(m, ((x0 + x1) / 2, -0.05, 0.62), (0.08, 0.05, 1.0), "Gate", chamfer=0.01)        # middle upright
    for z in (0.28, 0.98):
        rbox(m, (0.3, 0, z), (0.55, 0.075, 0.05), "Hinge")
        tube(m, "z", (0.0, 0, 0), 6, [(0.04, z - 0.04, "Hinge"), (0.04, z + 0.04, "Hinge")])
    rbox(m, (x1 + 0.02, 0, 0.98), (0.1, 0.08, 0.04), "Hinge")
    return [m.finish(), collision_box("SM_Farm_Fence_Gate_Leaf", (x1 - x0, 0.1, 1.1), ((x0 + x1) / 2, 0, 0.6))]


# ---- trough, barrel, crate -----------------------------------------------------------------------------------------
def build_trough():
    m = Mesh("SM_Farm_Trough", ["Wood", "Band", "Water"], seed=118)
    open_tray(m, (0.88, 0.26, 0.04), (0.98, 0.36, 0.05), 0.07, 0.3, 0.7, "Wood")
    rbox(m, (0, 0, 0.59), (1.82, 0.56, 0.04), "Water")
    for x in (-0.62, 0.62):
        for sy in (-1, 1):                                   # iron straps up the sloping sides and over the rim
            bar(m, (x, sy * 0.282, 0.29), (x, sy * 0.382, 0.71), 0.1, 0.03, "Band", up=(0, sy, 0))
            rbox(m, (x, sy * 0.33, 0.715), (0.1, 0.1, 0.03), "Band")
        rbox(m, (x, 0, 0.29), (0.1, 0.56, 0.03), "Band")
        for sy in (-1, 1):
            bar(m, (x, sy * 0.16, 0.36), (x, sy * 0.33, 0.0), 0.1, 0.1, "Wood", up=(1, 0, 0))
        bar(m, (x, -0.28, 0.14), (x, 0.28, 0.14), 0.07, 0.07, "Wood", up=(0, 0, 1))
    return [m.finish(), collision_box("SM_Farm_Trough", (1.95, 0.7, 0.7), (0, 0, 0.35))]


def build_barrel():
    m = Mesh("SM_Farm_Barrel", ["Wood", "Band"], seed=119)
    lv = [(0.27, 0.0, "Wood"), (0.31, 0.22, "Wood"), (0.325, 0.45, "Wood"), (0.31, 0.68, "Wood"), (0.27, 0.9, "Wood"),
          (0.24, 0.87, "Wood")]
    tube(m, "z", (0, 0, 0), 10, lv, rot=18, jitter=0.008)
    for z, r in ((0.1, 0.302), (0.3, 0.34), (0.6, 0.34), (0.8, 0.302)):
        tube(m, "z", (0, 0, 0), 10, [(r, z - 0.04, "Band"), (r, z + 0.04, "Band")], rot=18)
    rbox(m, (0.08, 0.0, 0.875), (0.05, 0.3, 0.02), "Band")
    return [m.finish()] + collision_hulls("SM_Farm_Barrel", [cyl_pts("z", (0, 0, 0), 0.3, 0.0, 0.9, 10)])


def build_crate_apples():
    m = Mesh("SM_Farm_Crate_Apples", ["Wood", "Fruit", "Leaf"], seed=120)
    hx, hy, h = 0.32, 0.22, 0.3
    for z in (0.05, 0.17):
        for sy in (-1, 1):
            rbox(m, (0, sy * (hy - 0.015), z + 0.04), (2 * hx, 0.03, 0.09), "Wood", jitter=0.004)
        for sx in (-1, 1):
            rbox(m, (sx * (hx - 0.015), 0, z + 0.04), (0.03, 2 * hy - 0.06, 0.09), "Wood", jitter=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(m, (sx * (hx - 0.03), sy * (hy - 0.03), h / 2), (0.06, 0.06, h), "Wood", chamfer=0.01)
    rbox(m, (0, 0, 0.02), (2 * hx - 0.02, 2 * hy - 0.02, 0.03), "Wood")
    rbox(m, (0, 0, 0.18), (2 * hx - 0.06, 2 * hy - 0.06, 0.06), "Fruit")
    for i in range(4):
        for j in range(3):
            if (i + j) % 2 and m.rnd.random() < 0.3:
                continue
            x = -0.21 + 0.14 * i + m.rnd.uniform(-0.02, 0.02)
            y = -0.13 + 0.13 * j + m.rnd.uniform(-0.02, 0.02)
            z = 0.27 + (0.05 if 0 < i < 3 and j == 1 else 0.0) + m.rnd.uniform(-0.01, 0.02)
            hull(m, blob(m.rnd, (x, y, z), (0.07, 0.07, 0.064), n=12, rough=0.03), "Fruit")
            if m.rnd.random() < 0.35:
                rbox(m, (x + 0.02, y, z + 0.07), (0.05, 0.025, 0.012), "Leaf", rz=m.rnd.uniform(0, 180), ry=-20)
    return [m.finish(), collision_box("SM_Farm_Crate_Apples", (0.62, 0.42, 0.34), (0, 0, 0.17))]


ASSETS = [
    Asset("SM_Farm_Barn", build_barn, {"Wall": mi("PropRed"), "Trim": mi("PropTrimWhite"), "Roof": mi("PropRoofSlate"),
                                       "Door": mi("PropRed"), "Hay": mi("PropFarmHay"), "Inside": mi("PropWoodDark")}),
    Asset("SM_Farm_Silo", build_silo, {"Wall": mi("PropMetal"), "Band": mi("PropMetalDark"), "Cap": mi("PropRoofRed")}),
    Asset("SM_Farm_Windmill", build_windmill,
          {"Wall": mi("PropPlasterWhite"), "Cap": mi("PropRoofRed"), "Frame": mi("PropWoodMid"),
           "Door": mi("PropDoor"), "Window": mi("PropWindow")}),
    Asset("SM_Farm_Windmill_Sails", build_sails, {"Sail": mi("PropCanvas"), "Frame": mi("PropWoodMid")}),
    Asset("SM_Farm_HayBale_Round", build_bale_round, {"Hay": mi("PropFarmHay"), "End": mi("PropThatch")}),
    Asset("SM_Farm_HayBale_Square", build_bale_square, {"Hay": mi("PropFarmHay"), "Twine": mi("PropRope")}),
    Asset("SM_Farm_HayStack", build_haystack, {"Hay": mi("PropFarmHay"), "Base": mi("PropThatch"),
                                               "Fork": mi("PropWoodLight"), "Tine": mi("PropMetal")}),
    Asset("SM_Farm_Pumpkin_A", build_pumpkin_a, {"Skin": mi("PropPumpkin"), "Stem": mi("PropLeafMid")}),
    Asset("SM_Farm_Pumpkin_B", build_pumpkin_b,
          {"Skin": mi("PropPumpkin"), "Gourd": mi("PropYellow"), "Stem": mi("PropLeafMid")}),
    Asset("SM_Farm_Corn_Row", build_corn_row, {"Stalk": mi("PropLeafLight"), "Leaf": mi("PropLeafMid"),
                                               "Cob": mi("PropFlowerYellow"), "Soil": mi("PropDirt")}),
    Asset("SM_Farm_Scarecrow", build_scarecrow,
          {"Post": mi("PropWoodMid"), "Shirt": mi("PropBlue"), "Patch": mi("PropRed"), "Hat": mi("PropThatch"),
           "Head": mi("PropCanvas"), "Face": mi("PropBlack")}),
    Asset("SM_Farm_Tractor", build_tractor, {"Body": mi("PropGreen"), "Wheel": mi("PropRubber"), "Hub": mi("PropYellow"),
                                             "Seat": mi("PropBlack"), "Pipe": mi("PropMetal")}),
    Asset("SM_Farm_Cart", build_cart, {"Wood": mi("PropWoodLight"), "Wheel": mi("PropWoodMid"),
                                       "Iron": mi("PropMetalDark"), "Hay": mi("PropFarmHay")}),
    Asset("SM_Farm_Wheelbarrow", build_wheelbarrow, {"Tray": mi("PropRed"), "Handle": mi("PropWoodLight"),
                                                     "Wheel": mi("PropRubber"), "Load": mi("PropPumpkin")}),
    Asset("SM_Farm_Fence_Log", build_fence_log, {"Post": mi("PropWoodMid"), "Rail": mi("PropWoodLight")}),
    Asset("SM_Farm_Fence_Gate", build_fence_gate, {"Post": mi("PropWoodMid"), "Hinge": mi("PropMetalDark")}),
    Asset("SM_Farm_Fence_Gate_Leaf", build_gate_leaf, {"Gate": mi("PropWoodLight"), "Hinge": mi("PropMetalDark")}),
    Asset("SM_Farm_Trough", build_trough, {"Wood": mi("PropWoodMid"), "Band": mi("PropMetalDark"),
                                           "Water": mi("PropWater")}),
    Asset("SM_Farm_Barrel", build_barrel, {"Wood": mi("PropWoodMid"), "Band": mi("PropMetalDark")}),
    Asset("SM_Farm_Crate_Apples", build_crate_apples, {"Wood": mi("PropWoodLight"), "Fruit": mi("PropFlowerRed"),
                                                       "Leaf": mi("PropLeafMid")}),
]
