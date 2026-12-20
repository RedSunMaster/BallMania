"""Castle pack: medieval walls, towers, gate, keep and dressing (general purpose, not dessert themed).

Used for Gate Crashers (castle bridge), castle board ideas, Spooky Hollow dressing, kingdom race courses and the lobby
backdrop. Walls are 4 m modules, 1.4 m thick with a 1.1 m walkway on top, crenellations 0.8 m. Stone comes in two
tones: the body is "Stone" (light) and the separate block faces, plinths, string courses and corbels are "Block"
(mid). Front (the outer, attacker side) faces +X. Walls run along Y and tile every 4 m (the merlon rhythm repeats).

  * SM_Castle_Wall_A          1.8 x 4.0 x 6.45 curtain wall along Y, battered outer face (+X), crenellated parapet
                                               (capped merlons) on +X, cobbled walkway on top at z = 5.0 (1.1 m wide). Origin at the
                                               centre of the foot. Collision: 2 boxes (body, parapet).
  * SM_Castle_Wall_Window     1.9 x 4.0 x 6.45 the same wall with an arched window cut right through it (0.64 m wide,
                                               sill at 2.3 m). Collision as Wall_A (the window is closed to collision).
  * SM_Castle_Wall_Ruin       1.6 x 4.0 x 4.75 broken wall module (no walkway), jagged top with moss, fallen blocks
                                               spilling out to x = +2.8. Origin at the centre of the foot.
                                               Collision: 2 boxes (high and low part; rubble has none).
  * SM_Castle_Tower_Round     5.1 x 4.9 x 13.7 round tower (10 facets), slight taper, corbelled crenellated top,
                                               conical red roof lifted on a drum, window slits. Origin at the centre of
                                               the foot. Collision: 3 hulls (tapered body, parapet, roof).
  * SM_Castle_Tower_Small     3.8 x 3.8 x 8.35 square corner turret, slight taper, battlements with cap stones. Origin at the
                                               centre of the foot. Collision: 2 hulls (tapered body, parapet). Walls
                                               butt into its faces (half width 1.55 at the foot).
  * SM_Castle_Gatehouse       4.9 x 12.9 x 14.2  two round towers with blue roofs either side of a 4 m wide, 5.2 m
                                               high arch running along X. Origin at the centre of the arch on the
                                               ground. The portcullis plane is x = +1.4 (put SM_Castle_Portcullis
                                               there, origin on the ground; raise it 5.2 m to open). Walkway over the
                                               gate at z = 6.8, walkable between the parapets. Collision: 7 pieces
                                               (two towers, two piers and the block over the arch up to the walkway,
                                               front and back parapets). The arch is open.
  * SM_Castle_Portcullis      0.25 x 4.3 x 5.3 iron grid with spiked feet, in the Y-Z plane. Origin at the bottom
                                               centre (spike tips at z = 0). Slides up. Collision: box.
  * SM_Castle_Drawbridge      8.1 x 4.2 x 1.1  plank deck running along +X from its hinge, iron straps, hinge barrels,
                                               chain eyes, low side kerbs. Origin ON THE HINGE LINE (x = 0, deck top
                                               z = 0); rotate about Y to raise it. Collision: 3 boxes (deck, kerbs).
  * SM_Castle_Chain           0.2 x 0.2 x 1.05 1 m of chain hanging from its origin (top) down -Z; stack or scale
                                               along Z to reach the drawbridge eyes. No collision.
  * SM_Castle_Battlement_Walk 3.3 x 4.0 x 1.65 4 m raised stone walk, paved top at 0.7 m, crenels along the +X side,
                                               kerb on -X. Origin at the centre of the foot. Collision: 2 boxes.
  * SM_Castle_Stairs          4.1 x 2.2 x 3.3  8 steps of 0.375 m (0.5 m run) rising toward -X between cheek walls,
                                               1.56 m clear width. Origin at the centre of the bottom step's front
                                               edge (foot). Collision: 3 hulls (a smooth ramp, two cheeks).
  * SM_Castle_MoatEdge        4.2 x 4.0 x 2.2  4 m of moat bank along Y: grass over dirt at x < 0, coping stones on
                                               the top edge, a battered wall down to a water sheet 1.4 m below at
                                               x > 0 (to x = 2.95). Origin at the top edge centre (ground level).
                                               Collision: 1 hull (the bank; the water has none).
  * SM_Castle_Banner          0.2 x 1.6 x 3.05 hanging banner with a crest roundel and a tower emblem (team colour =
                                               Cloth). Origin at the top back centre; hangs down -Z on a wall facing
                                               +X. No collision.
  * SM_Castle_Pennant         1.6 x 0.25 x 3.1 pole with a swallowtail pennant flying along +X. Origin at the foot of
                                               the pole. No collision.
  * SM_Castle_Torch           0.4 x 0.2 x 1.15 wall sconce with a burning torch. Origin at the centre of the back
                                               plate (on the wall), torch out along +X. No collision.
  * SM_Castle_Keep            12.2 x 12.2 x 19.3  landmark keep: square block, four round corner turrets with blue
                                               cones, pyramid roof, red flag. Door on +X. Origin at the centre of the
                                               foot. Collision: 2 hulls (body with turrets, roof).
"""
import math
import bmesh
from mathutils import Vector
from kit_lib import *
from props_palette import mi
from dock import beam
from magma import hull, blob, obox

# TUNE
WALL_LEN = 4.0          # wall module length along Y, m
WALL_HALF = 0.7         # body half thickness at the top
BATTER = 0.14           # extra outer thickness at the foot (battered face)
WALK = 5.0              # walkway height on the walls
PARA_X = (0.4, 0.92)    # parapet inner / outer face (x) on the walls
PARA_LOW = 0.5          # solid parapet above the walkway before the merlons start
MERLON_H = 0.8          # crenellation height
ROOF_LIFT = 0.75        # gap between merlon tops and a cone roof's eave (the drum shows through the crenels)
MERLON_W = 0.85         # merlon width on walls
PITCH = WALL_LEN / 3.0  # merlon spacing (3 per module, so modules tile)
BLOCK_ROW = 0.62        # height of a course of stone blocks
STEP_N, STEP_RISE, STEP_RUN = 8, 0.375, 0.5

NO_COLLISION = ["SM_Castle_Banner", "SM_Castle_Pennant", "SM_Castle_Torch", "SM_Castle_Chain"]


# ---- helpers -------------------------------------------------------------------------------------------------------
def fill_loops(m, loops, slot):
    """Triangle-fill a face bounded by an outer loop and any hole loops (lists of BMVerts)."""
    edges = []
    for ring in loops:
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            edges.append(m.bm.edges.get((a, b)) or m.bm.edges.new((a, b)))
    out = bmesh.ops.triangle_fill(m.bm, edges=edges, use_beauty=True, use_dissolve=False)
    faces = [f for f in out["geom"] if isinstance(f, bmesh.types.BMFace)]
    for f in faces:
        f.material_index = m.slots.index(slot)
    return faces


def extrude(m, outline, p, u, v, n, t0, t1, slot, holes=(), side=None, hole_side=None):
    """Flat 2D outline (a, b) placed at p + u*a + v*b and extruded along n from t0 to t1; holes go right through.
    `side` is one slot for every side face or a list with one slot per outline edge."""
    p, u, v, n = Vector(p), Vector(u), Vector(v), Vector(n)
    rings = []
    for t in (t0, t1):
        o = add_ring(m, [p + u * a + v * b + n * t for a, b in outline])
        hs = [add_ring(m, [p + u * a + v * b + n * t for a, b in h]) for h in holes]
        fill_loops(m, [o] + hs, slot)
        rings.append((o, hs))
    a, b = rings[0][0], rings[1][0]
    for i in range(len(a)):
        j = (i + 1) % len(a)
        sl = side[i] if isinstance(side, list) else (side or slot)
        m.face((a[i], a[j], b[j], b[i]), sl)
    for ha, hb in zip(rings[0][1], rings[1][1]):
        bridge(m, ha, hb, hole_side or slot)


def hexa(m, a, b, slot, cap_slot=None):
    """Six-sided solid from a bottom quad `a` and a matching top quad `b` (any shape, normals recalculated).
    cap_slot colours the `b` face on its own (a stone's front)."""
    A = [m.bm.verts.new(Vector(q)) for q in a]
    B = [m.bm.verts.new(Vector(q)) for q in b]
    m.face(A[::-1], slot)
    m.face(B, cap_slot or slot)
    for i in range(4):
        j = (i + 1) % 4
        m.face((A[i], A[j], B[j], B[i]), slot)


def block(m, p, u, v, n, w, h, d=0.07, slot="Block", bev=0.05, face=None):
    """A raised stone block on a surface: back rectangle sunk into the wall, bevelled front `d` proud of it.
    `face` gives the front its own slot (light face + dark bevel ring reads as a block line)."""
    p, u, v, n = Vector(p), Vector(u), Vector(v), Vector(n)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    back = [p + u * (sa * w / 2) + v * (sb * h / 2) - n * 0.05 for sa, sb in corners]
    j = lambda: m.rnd.uniform(-0.015, 0.015)
    front = [p + u * (sa * (w / 2 - bev) + j()) + v * (sb * (h / 2 - bev) + j()) + n * (d + j()) for sa, sb in corners]
    hexa(m, back, front, slot, face)


def scatter_blocks(m, p, u, v, n, half_w, z0, z1, keep=0.45, avoid=(), depth=None, row=BLOCK_ROW, slot="Block",
                   wmin=0.75, wmax=1.4, fade=0.7, face="Stone", dark=0.35):
    """Courses of blocks across a face: a from -half_w..half_w, b from z0..z1 (b measured along v from p).
    `avoid` = [(a0, a1, b0, b1)] rectangles to keep clear; depth(b) shifts the face along n (battered walls).
    `fade` thins the blocks out toward the top (weathered look: dense at the foot, sparse up high)."""
    b = z0
    while b + row <= z1 + 0.01:
        a = -half_w + m.rnd.uniform(0.0, 0.5)
        k = keep * (1.0 + fade * (0.5 - (b - z0) / max(0.01, z1 - z0)))
        while a < half_w - 0.35:
            w = min(m.rnd.uniform(wmin, wmax), half_w - a)
            if w > 0.35 and m.rnd.random() < k:
                ca, cb = a + w / 2, b + row / 2
                clear = all(not (ca + w / 2 > a0 - 0.1 and ca - w / 2 < a1 + 0.1 and cb + row / 2 > b0 - 0.1
                                 and cb - row / 2 < b1 + 0.1) for a0, a1, b0, b1 in avoid)
                if clear:
                    off = depth(cb) if depth else 0.0
                    block(m, Vector(p) + Vector(u) * ca + Vector(v) * cb + Vector(n) * off, u, v, n,
                          w - 0.08, row - 0.08, d=0.1, slot=slot, bev=0.07,
                          face=None if (face is None or m.rnd.random() < dark) else face)
            a += w + m.rnd.uniform(0.0, 0.25)
        b += row


def tube(m, n, levels, centre=(0.0, 0.0), turn=0.0, jit=0.0):
    """Closed n-sided body from levels [(radius, z, slot of the band to the next level)], bottom up, small jitter."""
    loops = []
    for r, z, _ in levels:
        pts = []
        for i in range(n):
            a = math.radians(turn + 360.0 * i / n)
            rr = r + (m.rnd.uniform(-jit, jit) if jit else 0.0)
            pts.append((centre[0] + rr * math.cos(a), centre[1] + rr * math.sin(a), z))
        loops.append(add_ring(m, pts))
    cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    cap(m, loops[-1], levels[-1][2])
    return loops


def facet(n, turn, i, r, z, centre=(0.0, 0.0)):
    """Centre point, tangent and outward normal of facet i of an n-sided tube of corner radius r, at height z."""
    a = math.radians(turn + 360.0 * (i + 0.5) / n)
    apo = r * math.cos(math.pi / n)
    nrm = Vector((math.cos(a), math.sin(a), 0.0))
    return Vector((centre[0], centre[1], z)) + nrm * apo, Vector((-math.sin(a), math.cos(a), 0.0)), nrm


def corner(n, turn, i, r, z, centre=(0.0, 0.0)):
    a = math.radians(turn + 360.0 * i / n)
    return Vector((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), z))


def arch_outline(hw, spring, b0=0.0, seg=5):
    """(a, b) outline of an opening with straight sides from b0 to `spring` and a round head of radius hw."""
    pts = [(-hw, b0), (hw, b0)]
    pts += [(hw * math.cos(math.pi * k / seg), spring + hw * math.sin(math.pi * k / seg)) for k in range(seg + 1)]
    return pts


def opening(m, p, u, n, hw, spring, slot, sill_slot="Block", sill=True, proud=0.05):
    """A dark arched panel (window / door) standing `proud` off a surface, with a stone sill under it."""
    extrude(m, arch_outline(hw, spring), p, u, (0, 0, 1), n, -0.06, proud, slot)
    if sill:
        block(m, Vector(p) + Vector((0, 0, -0.07)), u, (0, 0, 1), n, 2 * hw + 0.3, 0.16, d=0.12, slot=sill_slot,
              bev=0.03)


def voussoirs(m, p, u, n, r0, r1, count, d=0.08, slot="Block", gap_deg=3.0):
    """Ring of wedge stones round a semicircular arch head centred at p (in the plane of u and up)."""
    p, u, n, up = Vector(p), Vector(u), Vector(n), Vector((0, 0, 1))
    for k in range(count):
        a0 = math.radians(180.0 * k / count + gap_deg / 2)
        a1 = math.radians(180.0 * (k + 1) / count - gap_deg / 2)
        ro = r1 + (0.12 if k == count // 2 else 0.0)        # keystone stands taller
        quad = [(r0, a0), (ro, a0), (ro, a1), (r0, a1)]
        back = [p + u * (r * math.cos(a)) + up * (r * math.sin(a)) - n * 0.05 for r, a in quad]
        front = [q + n * (d + 0.05) for q in back]
        cen = sum(front, Vector()) / 4
        front = [q.lerp(cen, 0.12) for q in front]
        hexa(m, back, front, slot)


def crenel_outline(y0, y1, zb, zp, zm, pitch, mw, rnd, phase=0.0):
    """(y, z) outline of a parapet from y0 to y1: solid to zp, merlons to zm centred on phase + k * pitch."""
    k0 = math.ceil((y0 - phase) / pitch) - 1
    cs = [phase + k * pitch for k in range(k0, k0 + int((y1 - y0) / pitch) + 3)]
    cs = [c for c in cs if c - mw / 2 > y0 + 0.05 and c + mw / 2 < y1 - 0.05]
    pts = [(y0, zb), (y1, zb), (y1, zp)]
    for c in sorted(cs, reverse=True):
        top = zm + rnd.uniform(-0.04, 0.04)
        pts += [(c + mw / 2, zp), (c + mw / 2, top), (c - mw / 2, top + rnd.uniform(-0.04, 0.04)), (c - mw / 2, zp)]
    pts.append((y0, zp))
    return pts


def merlon_centres(y0, y1, pitch, mw, phase=0.0):
    """The merlon centres crenel_outline uses for the same arguments."""
    k0 = math.ceil((y0 - phase) / pitch) - 1
    cs = [phase + k * pitch for k in range(k0, k0 + int((y1 - y0) / pitch) + 3)]
    return [c for c in cs if c - mw / 2 > y0 + 0.05 and c + mw / 2 < y1 - 0.05]


def parapet_dress(m, y0, y1, x0, x1, zp, zm, pitch, mw, phase=0.0, slot="Block"):
    """Chunky coping on a crenellated parapet (x0..x1 thick, along Y): a sill band along the embrasures at zp and a
    slightly wider, tilted cap stone on every merlon top at zm (breaks the perfect-box merlons)."""
    xc, xt = (x0 + x1) / 2, x1 - x0
    chamfer_box(m, (xc, (y0 + y1) / 2, zp - 0.02), (xt + 0.1, y1 - y0 - 0.02, 0.14), 0.04, slot, jitter=0.01)
    for c in merlon_centres(y0, y1, pitch, mw, phase):
        f = chamfer_box(m, (xc, c, zm - 0.02), (xt + 0.14, mw + 0.12, 0.22), 0.06, slot, jitter=0.02)
        vs = {v for fa in f for v in fa.verts}
        tilt = m.rnd.uniform(-0.03, 0.03)
        for v in vs:
            v.co.z += tilt * (v.co.y - c) / (mw / 2)


def mark(m):
    return set(m.bm.verts)


def new_verts(m, before):
    return [v for v in m.bm.verts if v not in before]


def wobble(m, verts, amount):
    for v in verts:
        v.co += Vector((m.rnd.uniform(-amount, amount), m.rnd.uniform(-amount, amount), m.rnd.uniform(-amount, amount)))


def box_pts(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


# ---- walls ---------------------------------------------------------------------------------------------------------
def outer_x(z):
    """Outer (+X) face of a wall body at height z (battered)."""
    return WALL_HALF + BATTER * max(0.0, 1.0 - z / WALK)


def wall_body(m, top_outline=None, holes=(), walk=True):
    """Wall body along Y: rectangle (or a custom outline) extruded through x, outer face battered, then dressed."""
    hl = WALL_LEN / 2
    outline = top_outline or [(-hl, 0.0), (hl, 0.0), (hl, WALK), (-hl, WALK)]
    before = mark(m)
    extrude(m, outline, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), -WALL_HALF, WALL_HALF, "Stone", holes=holes,
            hole_side="Window")
    for v in new_verts(m, before):
        if v.co.x > 0:
            v.co.x += BATTER * max(0.0, 1.0 - v.co.z / WALK)
        v.co.z += m.rnd.uniform(-0.02, 0.02) if 0.05 < v.co.z < WALK - 0.05 else 0.0
        v.co.y += m.rnd.uniform(-0.02, 0.02) if abs(v.co.y) < hl - 0.05 else 0.0
    if walk:
        m.bm.normal_update()
        for f in m.bm.faces:
            if f.normal.z > 0.9 and abs(f.calc_center_median().z - WALK) < 0.05:
                f.material_index = m.slots.index("Top")
    # plinth course along the foot, both faces
    chamfer_box(m, (outer_x(0) - 0.02, 0, 0.3), (0.3, WALL_LEN - 0.02, 0.6), 0.06, "Block", jitter=0.015)
    chamfer_box(m, (-WALL_HALF + 0.02, 0, 0.3), (0.24, WALL_LEN - 0.02, 0.6), 0.06, "Block", jitter=0.015)


def wall_parapet(m):
    hl = WALL_LEN / 2
    out = crenel_outline(-hl, hl, WALK - 0.35, WALK + PARA_LOW, WALK + PARA_LOW + MERLON_H, PITCH, MERLON_W, m.rnd)
    extrude(m, out, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), PARA_X[0], PARA_X[1], "Stone")
    parapet_dress(m, -hl, hl, PARA_X[0], PARA_X[1], WALK + PARA_LOW, WALK + PARA_LOW + MERLON_H, PITCH, MERLON_W)
    for k in range(6):                                        # corbels under the overhang
        y = -hl + (k + 0.5) * WALL_LEN / 6
        chamfer_box(m, (WALL_HALF + 0.1, y, WALK - 0.55), (0.34, 0.4, 0.44), 0.06, "Block", jitter=0.01)


def wall_collision(name, top):
    hl = WALL_LEN / 2 - 0.02
    return collision_hulls(name, [box_pts(-WALL_HALF + 0.03, WALL_HALF + 0.05, -hl, hl, 0.0, WALK - 0.03),
                                  box_pts(PARA_X[0] + 0.03, PARA_X[1] - 0.04, -hl, hl, WALK - 0.1, top)])


def build_wall_a():
    m = Mesh("SM_Castle_Wall_A", ["Stone", "Block", "Top"], seed=101)
    wall_body(m)
    wall_parapet(m)
    hl = WALL_LEN / 2
    scatter_blocks(m, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), hl - 0.1, 0.65, WALK - 0.7, keep=0.55,
                   depth=outer_x)
    scatter_blocks(m, (-WALL_HALF, 0, 0), (0, -1, 0), (0, 0, 1), (-1, 0, 0), hl - 0.1, 0.65, WALK - 0.2, keep=0.6)
    return [m.finish()] + wall_collision("SM_Castle_Wall_A", WALK + PARA_LOW + MERLON_H - 0.05)


WIN_HW, WIN_SILL, WIN_SPRING = 0.32, 2.3, 3.5


def build_wall_window():
    m = Mesh("SM_Castle_Wall_Window", ["Stone", "Block", "Top", "Window"], seed=103)
    hole = arch_outline(WIN_HW, WIN_SPRING, WIN_SILL, seg=6)
    wall_body(m, holes=[hole[::-1]])
    wall_parapet(m)
    hl = WALL_LEN / 2
    for sx, xf in ((1, outer_x), (-1, lambda z: WALL_HALF)):
        n, u = Vector((sx, 0, 0)), Vector((0, sx, 0))
        voussoirs(m, Vector((sx * xf(WIN_SPRING), 0, WIN_SPRING)), u, n, WIN_HW + 0.02, WIN_HW + 0.36, 5)
        block(m, Vector((sx * xf(WIN_SILL), 0, WIN_SILL - 0.1)), u, (0, 0, 1), n, 2 * WIN_HW + 0.5, 0.2, d=0.14,
              bev=0.03)
        for side in (-1, 1):                                  # jamb stones
            for z in (WIN_SILL + 0.3, WIN_SILL + 0.85):
                block(m, Vector((sx * xf(z), side * (WIN_HW + 0.2), z)), u, (0, 0, 1), n, 0.34, 0.44, d=0.08)
    avoid = [(-WIN_HW - 0.5, WIN_HW + 0.5, WIN_SILL - 0.3, WIN_SPRING + WIN_HW + 0.5)]
    scatter_blocks(m, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), hl - 0.1, 0.65, WALK - 0.7, keep=0.55,
                   avoid=avoid, depth=outer_x)
    scatter_blocks(m, (-WALL_HALF, 0, 0), (0, -1, 0), (0, 0, 1), (-1, 0, 0), hl - 0.1, 0.65, WALK - 0.2, keep=0.6,
                   avoid=avoid)
    return [m.finish()] + wall_collision("SM_Castle_Wall_Window", WALK + PARA_LOW + MERLON_H - 0.05)


def build_wall_ruin():
    m = Mesh("SM_Castle_Wall_Ruin", ["Stone", "Block", "Moss"], seed=107)
    hl = WALL_LEN / 2
    top = [(-hl, 0.0), (hl, 0.0), (hl, 1.9), (1.55, 2.3), (1.05, 2.05), (0.55, 2.9), (0.05, 3.2), (-0.3, 4.1),
           (-0.75, 4.35), (-1.1, 4.0), (-1.5, 4.7), (-hl, 4.55)]
    wall_body(m, top_outline=top, walk=False)
    scatter_blocks(m, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), hl - 0.1, 0.65, 3.6, keep=0.4, depth=outer_x,
                   avoid=[(0.2, 2.0, 1.6, 5.0), (-0.4, 2.0, 2.6, 5.0)])
    scatter_blocks(m, (-WALL_HALF, 0, 0), (0, -1, 0), (0, 0, 1), (-1, 0, 0), hl - 0.1, 0.65, 3.6, keep=0.3,
                   avoid=[(-2.0, -0.2, 1.6, 5.0), (-2.0, 0.4, 2.6, 5.0)])
    r = m.rnd
    for x, y, s in ((1.55, 1.1, 0.62), (2.3, 0.2, 0.45), (1.35, -0.4, 0.36), (-1.3, 1.4, 0.5), (2.5, 1.5, 0.32)):
        hull(m, blob(r, (x, y, s * 0.45), (s, s * 1.15, s * 0.6), n=9, rough=0.12, zmin=0.0), "Block")
    chamfer_box(m, (1.25, 0.2, 0.3), (0.7, 1.1, 0.6), 0.08, "Block", jitter=0.04)   # a whole fallen block
    for y, z, s in ((-1.75, 4.62, 0.42), (-0.72, 4.3, 0.36), (1.65, 2.25, 0.3), (0.3, 3.0, 0.28)):
        hull(m, blob(r, (0.05, y, z), (WALL_HALF + 0.12, s, 0.14), n=10, rough=0.1), "Moss")
    for x, y, s in ((0.95, -1.2, 0.3), (-0.82, 0.9, 0.26), (0.9, 1.7, 0.22)):
        hull(m, blob(r, (x, y, 0.62), (s * 0.6, s, s * 0.35), n=8, rough=0.1, zmin=0.5), "Moss")
    return [m.finish()] + collision_hulls("SM_Castle_Wall_Ruin", [
        box_pts(-WALL_HALF + 0.03, WALL_HALF + 0.05, -hl + 0.02, -0.1, 0.0, 4.0),
        box_pts(-WALL_HALF + 0.03, WALL_HALF + 0.05, -0.1, hl - 0.02, 0.0, 1.9)])


# ---- towers --------------------------------------------------------------------------------------------------------
def round_tower(m, c, r0, r1, h, n=10, turn=0.0, roof_h=3.4, windows=(), n_blocks=20, win_slot="Window"):
    """Round tower: plinth, tapered body to h, corbel, parapet, merlons on every other facet, drum and cone roof.
    windows = [(facet, z)] arched slits. Returns the top of the merlons."""
    rp = r1 + 0.35
    zt = h + 0.9
    tube(m, n, [(r0 + 0.2, 0.0, "Block"), (r0 + 0.12, 0.55, "Block"), (r0, 0.62, "Stone"), (r1, h, "Block"),
                (rp, h + 0.4, "Stone"), (rp, zt, "Stone")], c, turn, jit=0.025)

    def rad(z):
        return r0 + (r1 - r0) * min(1.0, max(0.0, (z - 0.62) / (h - 0.62)))

    zm = zt + MERLON_H
    for i in range(0, n, 2):
        a = [corner(n, turn, i, rp, 0, c), corner(n, turn, i + 1, rp, 0, c)]
        b = [corner(n, turn, i, rp - 0.45, 0, c), corner(n, turn, i + 1, rp - 0.45, 0, c)]
        ring = [a[0].lerp(a[1], 0.08), a[0].lerp(a[1], 0.92), b[0].lerp(b[1], 0.92), b[0].lerp(b[1], 0.08)]
        bot = [q + Vector((0, 0, zt - 0.05)) for q in ring]
        top = [q + Vector((0, 0, zm + m.rnd.uniform(-0.04, 0.04))) for q in ring]
        hexa(m, bot, top, "Stone")
    for fi, z in windows:
        p, u, nn = facet(n, turn, fi, rad(z), z, c)
        opening(m, p, u, nn, 0.27, 0.85, win_slot)
    tries = 0
    placed = 0
    while placed < n_blocks and tries < 200:
        tries += 1
        fi = m.rnd.randrange(n)
        z = 1.0 + (h - 1.6) * m.rnd.random() ** 1.6          # denser toward the foot
        if any(fi == wf and -0.75 < z - wz < 1.9 for wf, wz in windows):
            continue
        p, u, nn = facet(n, turn, fi, rad(z), z, c)
        fw = 2 * rad(z) * math.sin(math.pi / n)
        w = min(m.rnd.uniform(0.7, 1.2), fw * 0.75)
        block(m, p + u * m.rnd.uniform(-(fw - w) / 2 * 0.8, (fw - w) / 2 * 0.8), u, (0, 0, 1), nn, w, 0.52, d=0.1,
              bev=0.07, face=None if m.rnd.random() < 0.35 else "Stone")
        placed += 1
    if roof_h:
        zr = zm + ROOF_LIFT
        tube(m, n, [(r1 - 0.35, zt - 0.05, "Stone"), (r1 - 0.35, zr + 0.05, "Stone")], c, turn)
        tube(m, n, [(rp + 0.15, zr, "Roof"), (r1 - 0.05, zr + 0.22 * roof_h, "Roof"),
                    (r1 * 0.4, zr + 0.66 * roof_h, "Roof"), (0.07, zr + roof_h, "Roof")], c, turn)
    return zm


def round_tower_hulls(c, r, zt, zr=None, rr=None, roof_h=0.0, n=10):
    out = [[(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), z)
            for i in range(n) for z in (0.0, zt)]]
    if roof_h:
        out.append([(c[0] + rr * math.cos(2 * math.pi * i / n), c[1] + rr * math.sin(2 * math.pi * i / n), zr)
                    for i in range(n)] + [(c[0], c[1], zr + roof_h * 0.95)])
    return out


def build_tower_round():
    m = Mesh("SM_Castle_Tower_Round", ["Stone", "Block", "Roof", "Window"], seed=111)
    h, roof_h = 7.6, 3.6
    zm = round_tower(m, (0, 0), 2.3, 2.05, h, roof_h=roof_h, windows=[(0, 2.6), (9, 5.0), (3, 4.4), (6, 3.0)])
    zr = zm + ROOF_LIFT
    ring = lambda r, z: [(r * math.cos(2 * math.pi * i / 10), r * math.sin(2 * math.pi * i / 10), z) for i in range(10)]
    return [m.finish()] + collision_hulls("SM_Castle_Tower_Round", [
        ring(2.27, 0.0) + ring(2.02, h),
        ring(2.37, h + 0.15) + ring(2.37, zm - 0.05),
        ring(2.5, zr) + [(0, 0, zr + roof_h * 0.95)]])


def square_merlons(m, hp, z, mw, th, slot="Stone", cap=None):
    """Merlons on a square parapet of half width hp: one on every corner and one mid-side."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            chamfer_box(m, (sx * (hp - mw / 2), sy * (hp - mw / 2), z + MERLON_H / 2), (mw, mw, MERLON_H), 0.05, slot,
                        jitter=0.015)
    for k in range(4):
        a = math.radians(90 * k)
        cx, cy = math.cos(a) * (hp - th / 2), math.sin(a) * (hp - th / 2)
        sz = (th, mw, MERLON_H) if k % 2 == 0 else (mw, th, MERLON_H)
        chamfer_box(m, (cx, cy, z + MERLON_H / 2), sz, 0.05, slot, jitter=0.015)
    if cap:                                                   # chunky cap stones, one per merlon
        for sx in (-1, 1):
            for sy in (-1, 1):
                chamfer_box(m, (sx * (hp - mw / 2), sy * (hp - mw / 2), z + MERLON_H), (mw + 0.12, mw + 0.12, 0.2),
                            0.06, cap, jitter=0.02)
        for k in range(4):
            a = math.radians(90 * k)
            cx, cy = math.cos(a) * (hp - th / 2), math.sin(a) * (hp - th / 2)
            sz = (th + 0.12, mw + 0.12, 0.2) if k % 2 == 0 else (mw + 0.12, th + 0.12, 0.2)
            chamfer_box(m, (cx, cy, z + MERLON_H), sz, 0.06, cap, jitter=0.02)


def build_tower_small():
    m = Mesh("SM_Castle_Tower_Small", ["Stone", "Block", "Window"], seed=113)
    s2 = math.sqrt(2)
    hb, ht, h = 1.55, 1.42, 6.6
    hp = 1.8
    zt = h + 0.85
    tube(m, 4, [((hb + 0.12) * s2, 0.0, "Block"), ((hb + 0.08) * s2, 0.6, "Block"), (hb * s2, 0.66, "Stone"),
                (ht * s2, h, "Block"), (hp * s2, h + 0.4, "Stone"), (hp * s2, zt, "Stone")], turn=45, jit=0.02)
    square_merlons(m, hp, zt - 0.03, 0.75, 0.42, cap="Block")

    def half(z):
        return hb + (ht - hb) * min(1.0, max(0.0, (z - 0.66) / (h - 0.66)))

    win = (3.6, 0.28)
    for k in range(4):
        a = math.radians(90 * k)
        n, u = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        avoid = []
        if k in (0, 1):
            opening(m, n * half(win[0]) + Vector((0, 0, win[0])), u, n, win[1], 0.7, "Window")
            avoid = [(-0.5, 0.5, win[0] - 0.4, win[0] + 1.3)]
        scatter_blocks(m, (0, 0, 0), u, (0, 0, 1), n, ht - 0.1, 0.75, h - 0.3, keep=0.4, avoid=avoid,
                       depth=half)
    return [m.finish()] + collision_hulls("SM_Castle_Tower_Small", [
        box_pts(-hb + 0.03, hb - 0.03, -hb + 0.03, hb - 0.03, 0.0, 0.01) + box_pts(-ht + 0.03, ht - 0.03, -ht + 0.03,
                                                                                    ht - 0.03, h - 0.01, h),
        box_pts(-hp + 0.04, hp - 0.04, -hp + 0.04, hp - 0.04, h + 0.15, zt + MERLON_H - 0.05)])


# ---- gatehouse, portcullis, drawbridge -----------------------------------------------------------------------------
GATE_HW = 2.0           # half width of the arch opening
GATE_SPRING = 3.2       # where the arch head starts (top at GATE_SPRING + GATE_HW)
GATE_DEPTH = 2.1        # half depth of the gate block along X
GATE_TOP = 6.8          # walkway over the gate
GATE_TOWER_Y = 4.1
PORTCULLIS_X = 1.4


def build_gatehouse():
    m = Mesh("SM_Castle_Gatehouse", ["Stone", "Block", "Roof", "Arch"], seed=121)
    hw, sp, d = GATE_HW, GATE_SPRING, GATE_DEPTH
    ey = GATE_TOWER_Y - 1.0
    arch = [(hw * math.cos(math.pi * k / 8), sp + hw * math.sin(math.pi * k / 8)) for k in range(9)]
    outline = [(-ey, 0.0), (-hw, 0.0)] + [(a, b) for a, b in arch[::-1]] + [(hw, 0.0), (ey, 0.0), (ey, GATE_TOP),
                                                                           (-ey, GATE_TOP)]
    side = ["Stone"] + ["Arch"] * 10 + ["Stone"] * 4
    # edges: 0 bottom-left, 1 up the left jamb, 2..9 the head, 10 down the right jamb, 11 bottom right, 12.. outer
    before = mark(m)
    extrude(m, outline, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), -d, d, "Stone", side=side)
    wobble(m, [v for v in new_verts(m, before) if 0.05 < v.co.z < GATE_TOP - 0.05], 0.015)
    # threshold and arch dressing, both faces
    chamfer_box(m, (0, 0, 0.04), (2 * d + 0.3, 2 * hw + 0.1, 0.08), 0.03, "Block")
    for sx in (-1, 1):
        n, u = Vector((sx, 0, 0)), Vector((0, sx, 0))
        voussoirs(m, Vector((sx * d, 0, sp)), u, n, hw + 0.02, hw + 0.62, 9, d=0.1)
        for sy in (-1, 1):
            for z in (0.35, 1.3, 2.25):                       # jamb quoins
                w = 0.7 if z != 1.3 else 0.5
                block(m, Vector((sx * d, sy * (hw + w / 2 + 0.02), z + 0.42)), u, (0, 0, 1), n, w, 0.86, d=0.1)
        # machicolation corbels under the parapet
        for k in range(7):
            y = -ey + 0.4 + k * (2 * ey - 0.8) / 6
            chamfer_box(m, (sx * (d + 0.12), y, GATE_TOP - 0.55), (0.3, 0.36, 0.4), 0.05, "Block", jitter=0.01)
        out = crenel_outline(-ey, ey, GATE_TOP - 0.3, GATE_TOP + PARA_LOW, GATE_TOP + PARA_LOW + MERLON_H, 1.2, 0.8,
                             m.rnd, phase=0.6)
        x0, x1 = (d - 0.4, d + 0.25) if sx > 0 else (-d - 0.25, -d + 0.4)
        extrude(m, out, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), x0, x1, "Stone")
        parapet_dress(m, -ey, ey, x0, x1, GATE_TOP + PARA_LOW, GATE_TOP + PARA_LOW + MERLON_H, 1.2, 0.8, phase=0.6)
        scatter_blocks(m, (sx * d, 0, 0), u, (0, 0, 1), n, ey - 0.1, sp + hw + 0.9, GATE_TOP - 0.8, keep=0.45)
    chamfer_box(m, (0, 0, GATE_TOP + 0.02), (2 * d - 0.6, 2 * ey, 0.06), 0.02, "Block")      # walkway paving
    roof_h = 3.4
    zm = 0.0
    for sy in (-1, 1):
        turn = 0.0
        zm = round_tower(m, (0, sy * GATE_TOWER_Y), 2.15, 1.95, 8.3, turn=turn, roof_h=roof_h, n_blocks=12,
                         win_slot="Arch", windows=[(0, 3.6), (0, 6.0), (2 if sy > 0 else 8, 4.8), (5, 4.2)])
    cols = []
    for sy in (-1, 1):
        cols += round_tower_hulls((0, sy * GATE_TOWER_Y), 2.12, zm - 0.05, zm + ROOF_LIFT, 2.4, roof_h)[:1]
        cols.append(box_pts(-d + 0.03, d - 0.03, sy * (hw + 0.03), sy * (GATE_TOWER_Y - 0.5), 0.0, GATE_TOP))
        # front / back parapet, so the walkway over the gate stays walkable
        x0, x1 = (d - 0.38, d + 0.23) if sy > 0 else (-d - 0.23, -d + 0.38)
        cols.append(box_pts(x0, x1, -ey, ey, GATE_TOP - 0.1, GATE_TOP + PARA_LOW + MERLON_H - 0.05))
    cols.append(box_pts(-d + 0.03, d - 0.03, -hw - 0.05, hw + 0.05, sp + hw, GATE_TOP))
    return [m.finish()] + collision_hulls("SM_Castle_Gatehouse", cols)


def build_portcullis():
    m = Mesh("SM_Castle_Portcullis", ["Iron", "Spike"], seed=131)
    hw, top, spike = 2.15, 5.3, 0.35
    nb = 9
    for i in range(nb):
        y = -hw + 0.12 + (2 * hw - 0.24) * i / (nb - 1)
        obox(m, (0, y, (spike + top) / 2), (0, 0, 1), (0, 1, 0), (top - spike, 0.15, 0.15), "Iron")
        ring = [(x, y + yy, spike + 0.02) for x, yy in ((0.09, 0), (0, 0.09), (-0.09, 0), (0, -0.09))]
        hull(m, ring + [(0, y, 0.0)], "Spike")
    for z in (0.75, 1.85, 2.95, 4.05, 5.05):
        obox(m, (0.1, 0, z), (0, 1, 0), (1, 0, 0), (2 * hw, 0.12, 0.19), "Iron")
    return [m.finish(), collision_box("SM_Castle_Portcullis", (0.24, 2 * hw - 0.04, top - 0.05),
                                      (0.02, 0, (top - 0.05) / 2))]


BRIDGE_L, BRIDGE_HW = 8.0, 2.0


def build_drawbridge():
    m = Mesh("SM_Castle_Drawbridge", ["Wood", "Band", "Chain"], seed=141)
    n = 15
    pw = BRIDGE_L / n
    for i in range(n):
        x = (i + 0.5) * pw
        dz = m.rnd.uniform(-0.025, 0.0)
        chamfer_box(m, (x, 0, -0.14 + dz), (pw - 0.04, 2 * BRIDGE_HW - m.rnd.uniform(0.0, 0.12), 0.28), 0.04, "Wood",
                    jitter=0.012)
    for y in (-1.3, 0.0, 1.3):                                 # bearers under the planks
        chamfer_box(m, (BRIDGE_L / 2, y, -0.38), (BRIDGE_L - 0.3, 0.3, 0.22), 0.04, "Wood")
    for sy in (-1, 1):                                         # kerbs
        chamfer_box(m, (BRIDGE_L / 2, sy * (BRIDGE_HW - 0.06), 0.1), (BRIDGE_L - 0.1, 0.26, 0.22), 0.05, "Wood",
                    jitter=0.01)
    for y in (-1.0, 1.0):                                      # iron straps along the deck
        chamfer_box(m, (BRIDGE_L / 2, y, 0.005), (BRIDGE_L - 0.4, 0.2, 0.05), 0.015, "Band")
    for x in (0.4, BRIDGE_L - 0.35):                           # cross straps at both ends
        chamfer_box(m, (x, 0, 0.0), (0.22, 2 * BRIDGE_HW - 0.5, 0.05), 0.015, "Band")
    for y in (-1.0, 1.0):                                      # hinge barrels on the hinge line
        obox(m, (0.0, y, -0.12), (0, 1, 0), (1, 0, 0), (0.7, 0.22, 0.22), "Band")
    for sy in (-1, 1):                                         # chain eyes at the far end, on the kerbs
        y = sy * (BRIDGE_HW - 0.06)
        chamfer_box(m, (BRIDGE_L - 0.55, y, 0.24), (0.34, 0.3, 0.08), 0.02, "Band")
        link(m, (BRIDGE_L - 0.55, y, 0.4), 0.13, 0.17, 0.035, "Chain", plane="xz")
    return [m.finish()] + collision_hulls("SM_Castle_Drawbridge", [
        box_pts(0.02, BRIDGE_L - 0.02, -BRIDGE_HW + 0.02, BRIDGE_HW - 0.02, -0.4, -0.02),
        box_pts(0.05, BRIDGE_L - 0.05, BRIDGE_HW - 0.17, BRIDGE_HW - 0.02, -0.05, 0.19),
        box_pts(0.05, BRIDGE_L - 0.05, -BRIDGE_HW + 0.02, -BRIDGE_HW + 0.17, -0.05, 0.19)])


def link(m, c, rw, rh, t, slot, plane="xz", n=8):
    """One chain link: an oval ring of square section, in the xz or yz plane, centred at c."""
    c = Vector(c)
    ax = Vector((1, 0, 0)) if plane == "xz" else Vector((0, 1, 0))
    up = Vector((0, 0, 1))
    nrm = ax.cross(up)
    loops = []
    for i in range(n):
        a = 2 * math.pi * i / n
        p = c + ax * (rw * math.cos(a)) + up * (rh * math.sin(a))
        radial = (ax * (math.cos(a) / rw) + up * (math.sin(a) / rh)).normalized()
        loops.append(add_ring(m, [p + radial * (t * math.cos(math.pi / 2 * k)) + nrm * (t * math.sin(math.pi / 2 * k))
                                  for k in range(4)]))
    for i in range(n):
        bridge(m, loops[i], loops[(i + 1) % n], slot)


def build_chain():
    m = Mesh("SM_Castle_Chain", ["Chain"], seed=143)
    k = 0
    z = -0.12
    while z > -1.0:
        link(m, (0, 0, z), 0.075, 0.13, 0.026, "Chain", plane="xz" if k % 2 == 0 else "yz")
        z -= 0.19
        k += 1
    return [m.finish()]


# ---- walk, stairs, moat --------------------------------------------------------------------------------------------
def build_battlement_walk():
    m = Mesh("SM_Castle_Battlement_Walk", ["Stone", "Floor", "Block"], seed=151)
    hl, hx, top = WALL_LEN / 2, 1.5, 0.7
    before = mark(m)
    extrude(m, [(-hl, 0.0), (hl, 0.0), (hl, top), (-hl, top)], (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), -hx, hx,
            "Stone")
    vs = new_verts(m, before)
    for v in vs:
        if v.co.z > 0.1:
            v.co.z += m.rnd.uniform(-0.015, 0.015)
    m.bm.normal_update()
    for f in m.bm.faces:
        if f.normal.z > 0.9 and f.calc_center_median().z > top - 0.1:
            f.material_index = m.slots.index("Floor")
    out = crenel_outline(-hl, hl, top - 0.2, top + 0.0, top + MERLON_H, PITCH, MERLON_W, m.rnd)
    extrude(m, out, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), hx - 0.45, hx + 0.08, "Stone")
    parapet_dress(m, -hl, hl, hx - 0.45, hx + 0.08, top + 0.12, top + MERLON_H, PITCH, MERLON_W)
    chamfer_box(m, (-hx + 0.04, 0, top - 0.04), (0.26, WALL_LEN - 0.04, 0.16), 0.04, "Block", jitter=0.01)   # kerb
    for k, xa in enumerate((-hx + 0.2, -hx + 1.15)):              # paving slabs, staggered rows
        y = -hl + (0.45 if k % 2 else 0.0)
        while y < hl - 0.1:
            w = min(0.9, hl - y)
            if w > 0.3:
                chamfer_box(m, (xa + 0.47, y + w / 2, top + 0.0), (0.9, w - 0.06, 0.06), 0.02, "Floor")
            y += w
    scatter_blocks(m, (hx + 0.08, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), hl - 0.1, 0.03, top - 0.05, keep=0.75,
                   row=0.33, wmin=0.5, wmax=1.0, fade=0.0)
    scatter_blocks(m, (-hx, 0, 0), (0, -1, 0), (0, 0, 1), (-1, 0, 0), hl - 0.1, 0.03, top - 0.12, keep=0.75,
                   row=0.33, wmin=0.5, wmax=1.0, fade=0.0)
    return [m.finish()] + collision_hulls("SM_Castle_Battlement_Walk", [
        box_pts(-hx + 0.02, hx - 0.02, -hl + 0.02, hl - 0.02, 0.0, top - 0.02),
        box_pts(hx - 0.43, hx + 0.06, -hl + 0.02, hl - 0.02, top - 0.1, top + MERLON_H - 0.05)])


def build_stairs():
    m = Mesh("SM_Castle_Stairs", ["Stone", "Edge"], seed=161)
    n, r, run = STEP_N, STEP_RISE, STEP_RUN
    hw, cheek = 0.78, 0.22
    pts = [(0.0, 0.0), (0.0, r)]
    slots = ["Edge", "Stone"]                                  # risers dark, treads light
    for k in range(1, n):
        pts += [(-k * run, k * r), (-k * run, (k + 1) * r)]
        slots += ["Edge", "Stone"]
    pts += [(-n * run, n * r), (-n * run, 0.0)]
    slots += ["Stone", "Stone"]
    # outline is clockwise in (x, z) seen from +Y; extrude does not care
    before = mark(m)
    extrude(m, pts, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), -hw, hw, "Stone", side=slots)
    for v in new_verts(m, before):
        if v.co.z > 0.05:
            v.co.z += m.rnd.uniform(-0.02, 0.02)
            v.co.x += m.rnd.uniform(-0.02, 0.02)
    for k in range(n):                                         # nosing stones on every tread
        x = -k * run - 0.0
        chamfer_box(m, (x - 0.06, 0, (k + 1) * r - 0.03), (0.16, 2 * hw - 0.08, 0.1), 0.03, "Stone", jitter=0.01)
    for sy in (-1, 1):                                         # cheek walls rising with the steps
        y0 = sy * hw
        outline = [(0.1, 0.0), (0.1, r + 0.3), (-(n - 1) * run, n * r + 0.3), (-n * run, n * r + 0.3), (-n * run, 0.0)]
        extrude(m, outline, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), y0, y0 + sy * cheek, "Stone", side="Edge")
        top_at = lambda x: r + 0.3 + (n - 1) * r * min(1.0, max(0.0, -x / ((n - 1) * run)))
        z = 0.05
        while z < n * r:
            x = -m.rnd.uniform(0.0, 0.5)
            while x > -n * run + 0.4:
                w = m.rnd.uniform(0.6, 1.1)
                if x - w > -n * run + 0.05 and z + 0.42 < top_at(x - w) - 0.12 and m.rnd.random() < 0.7:
                    block(m, (x - w / 2, sy * (hw + cheek), z + 0.21), (-sy, 0, 0), (0, 0, 1), (0, sy, 0), w - 0.08,
                          0.36, d=0.08, slot="Edge", bev=0.07, face=None if m.rnd.random() < 0.35 else "Stone")
                x -= w + m.rnd.uniform(0.0, 0.3)
            z += 0.45
    w = hw - 0.02
    ramp = [(0.08, y, 0.0) for y in (-w, w)] + [(-(n - 1) * run, y, n * r - 0.02) for y in (-w, w)] + \
           [(-n * run + 0.02, y, z) for y in (-w, w) for z in (0.0, n * r - 0.02)]
    cheeks = []
    for sy in (-1, 1):
        ya, yb = sy * (hw + 0.02), sy * (hw + cheek - 0.02)
        cheeks.append([(0.08, y, z) for y in (ya, yb) for z in (0.0, r + 0.25)] +
                      [(-n * run + 0.02, y, z) for y in (ya, yb) for z in (0.0, n * r + 0.25)])
    return [m.finish()] + collision_hulls("SM_Castle_Stairs", [ramp] + cheeks)


def build_moat_edge():
    m = Mesh("SM_Castle_MoatEdge", ["Stone", "Grass", "Water", "Dirt"], seed=171)
    hl = WALL_LEN / 2
    water_z = -1.4
    # land behind the lip
    before = mark(m)
    extrude(m, [(-hl, -2.0), (hl, -2.0), (hl, -0.12), (-hl, -0.12)], (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), -1.2,
            -0.35, "Dirt")
    chamfer_box(m, (-0.79, 0, -0.08), (0.86, WALL_LEN, 0.16), 0.03, "Grass")
    # battered retaining wall
    out = [(-hl, -2.05), (hl, -2.05), (hl, -0.05), (-hl, -0.05)]
    vs = new_verts(m, before)
    before = mark(m)
    extrude(m, out, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), -0.4, 0.05, "Stone")
    for v in new_verts(m, before):
        if v.co.x > 0:
            v.co.x += 0.3 * (-v.co.z / 2.05)
    # coping stones along the lip
    y = -hl
    while y < hl - 0.05:
        w = min(m.rnd.uniform(0.6, 1.0), hl - y)
        chamfer_box(m, (-0.12, y + w / 2, 0.0), (0.56, w - 0.05, 0.22), 0.05, "Stone", jitter=0.015)
        y += w
    scatter_blocks(m, (0.0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), hl - 0.1, -1.95, -0.3, keep=0.7, row=0.42,
                   depth=lambda z: 0.05 + 0.3 * (-z / 2.05), slot="Stone", wmin=0.5, wmax=1.0, fade=0.0)
    for x, y, s in ((-0.75, -1.2, 0.16), (-0.6, 1.4, 0.12), (-1.0, 0.3, 0.1)):    # grass tufts
        hull(m, blob(m.rnd, (x, y, 0.02), (s, s, s * 0.8), n=8, rough=0.1, zmin=0.0), "Grass")
    chamfer_box(m, (1.55, 0, water_z - 0.03), (2.8, WALL_LEN, 0.06), 0.01, "Water")
    return [m.finish()] + collision_hulls("SM_Castle_MoatEdge", [
        box_pts(-1.18, 0.05, -hl + 0.02, hl - 0.02, -2.0, 0.08) + [(0.3, y, -2.0) for y in (-hl + 0.02, hl - 0.02)]])


# ---- dressing ------------------------------------------------------------------------------------------------------
def build_banner():
    m = Mesh("SM_Castle_Banner", ["Cloth", "Trim", "Crest"], seed=181)
    ys = [-0.6, -0.36, 0.0, 0.36, 0.6]
    bulge = [0.0, 0.045, 0.045, 0.045, 0.0]                      # flat middle panel, sides fold back
    t = 0.035
    top, mid = -0.12, -1.6

    def bottom(y):
        return -2.55 - 0.5 * (1 - abs(y) / 0.6)

    rows = lambda y: [top, -0.27, -0.39, mid, -2.17, -2.29, bottom(y)]
    flare = [0.0, 0.0, 0.0, 0.0, 0.02, 0.03, 0.06]
    trim_rows = (1, 4)                                            # front faces of these rows are the trim bands
    F = [[m.bm.verts.new((0.04 + bulge[j] + t, y * (1 + flare[k]), z)) for k, z in enumerate(rows(y))]
         for j, y in enumerate(ys)]
    B = [[m.bm.verts.new((0.04 + bulge[j], y * (1 + flare[k]), z)) for k, z in enumerate(rows(y))]
         for j, y in enumerate(ys)]
    J, K = len(ys), 7
    for j in range(J - 1):
        for k in range(K - 1):
            m.face((F[j][k], F[j][k + 1], F[j + 1][k + 1], F[j + 1][k]), "Trim" if k in trim_rows else "Cloth")
            m.face((B[j][k], B[j + 1][k], B[j + 1][k + 1], B[j][k + 1]), "Cloth")
        m.face((F[j][0], F[j + 1][0], B[j + 1][0], B[j][0]), "Cloth")
        m.face((F[j][-1], B[j][-1], B[j + 1][-1], F[j + 1][-1]), "Cloth")
    for j in (0, J - 1):
        for k in range(K - 1):
            m.face((F[j][k], B[j][k], B[j][k + 1], F[j][k + 1]), "Cloth")
    # rod with knobs
    obox(m, (0.07, 0, -0.08), (0, 1, 0), (1, 0, 0), (1.45, 0.08, 0.08), "Trim")
    for sy in (-1, 1):
        hull(m, blob(m.rnd, (0.07, sy * 0.76, -0.08), (0.07, 0.07, 0.07), n=10, rough=0.05), "Trim")
    beam(m, (0.0, 0, 0.0), (0.07, 0, -0.08), 0.025, "Trim", n=4)        # wall hook
    # crest roundel on the flat middle panel
    cx = 0.04 + bulge[2] + t
    zc = -1.2
    disc = lambda r, x0, x1, slot, n=10: extrude(
        m, [(r * math.cos(2 * math.pi * i / n + math.pi / n), r * math.sin(2 * math.pi * i / n + math.pi / n))
            for i in range(n)], (0, 0, zc), (0, 1, 0), (0, 0, 1), (1, 0, 0), x0, x1, slot)
    disc(0.42, cx - 0.022, cx + 0.015, "Trim")
    disc(0.35, cx - 0.02, cx + 0.03, "Crest")
    # little tower emblem on the roundel, in the cloth colour
    tw = [(-0.17, -0.2), (0.17, -0.2), (0.17, 0.12), (0.1, 0.12), (0.1, 0.06), (0.035, 0.06), (0.035, 0.12),
          (-0.035, 0.12), (-0.035, 0.06), (-0.1, 0.06), (-0.1, 0.12), (-0.17, 0.12)]
    extrude(m, tw, (0, 0, zc), (0, 1, 0), (0, 0, 1), (1, 0, 0), cx, cx + 0.05, "Cloth")
    return [m.finish()]


def build_pennant():
    m = Mesh("SM_Castle_Pennant", ["Pole", "Flag"], seed=191)
    tube(m, 6, [(0.07, 0.0, "Pole"), (0.05, 2.95, "Pole")])
    hull(m, blob(m.rnd, (0, 0, 3.02), (0.09, 0.09, 0.09), n=10, rough=0.05), "Pole")
    L = 1.5
    xs = [0.0, 0.3, 0.6, 0.9, 1.2]
    zc = lambda x: 2.55 - 0.12 * (x / L)
    hh = lambda x: 0.32 * (1 - 0.45 * x / L)
    topl = [(x, zc(x) + hh(x)) for x in xs] + [(L, zc(L) + hh(L))]
    botl = [(x, zc(x) - hh(x)) for x in xs] + [(L, zc(L) - hh(L))]
    outline = botl + [(L - 0.38, zc(L))] + topl[::-1]
    outline = [(x if x > 0 else 0.04, z) for x, z in outline]
    before = mark(m)
    extrude(m, outline, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), -0.02, 0.02, "Flag")
    for v in new_verts(m, before):
        v.co.y += 0.1 * math.sin(v.co.x / L * 2.6 * math.pi) * min(1.0, v.co.x / 0.4)
    for z in (2.25, 2.85):                                     # ties
        obox(m, (0.0, 0, z), (0, 0, 1), (1, 0, 0), (0.06, 0.15, 0.15), "Pole")
    return [m.finish()]


def build_torch():
    m = Mesh("SM_Castle_Torch", ["Iron", "Wood", "Flame"], seed=201)
    chamfer_box(m, (0.03, 0, 0.0), (0.06, 0.2, 0.36), 0.02, "Iron")
    beam(m, (0.05, 0, -0.1), (0.28, 0, 0.12), 0.025, "Iron", n=4)
    beam(m, (0.05, 0, 0.12), (0.26, 0, 0.18), 0.022, "Iron", n=4)
    tube(m, 6, [(0.05, 0.08, "Iron"), (0.1, 0.24, "Iron"), (0.1, 0.27, "Iron")], centre=(0.28, 0))
    beam(m, (0.25, 0, -0.18), (0.3, 0, 0.5), 0.042, "Wood", n=5)
    tube(m, 6, [(0.065, 0.4, "Wood"), (0.07, 0.56, "Wood")], centre=(0.3, 0))           # wrapped head
    pts = blob(m.rnd, (0.31, 0, 0.66), (0.12, 0.12, 0.14), n=12, rough=0.12) + [(0.34, 0.02, 0.98), (0.25, -0.03, 0.82)]
    hull(m, pts, "Flame")
    return [m.finish()]


# ---- keep ----------------------------------------------------------------------------------------------------------
KEEP_HB, KEEP_HT, KEEP_H = 4.5, 4.25, 11.6
TURRET = 4.35


def build_keep():
    m = Mesh("SM_Castle_Keep", ["Stone", "Block", "Roof", "Window", "Flag", "Pole", "Door"], seed=211)
    s2 = math.sqrt(2)
    hb, ht, h = KEEP_HB, KEEP_HT, KEEP_H
    hp = ht + 0.35
    zt = h + 0.9
    tube(m, 4, [((hb + 0.2) * s2, 0.0, "Block"), ((hb + 0.12) * s2, 0.7, "Block"), (hb * s2, 0.78, "Stone"),
                (ht * s2, h, "Block"), (hp * s2, h + 0.4, "Stone"), (hp * s2, zt, "Stone")], turn=45, jit=0.03)
    zs = h * 0.5                                               # string course half way up
    tube(m, 4, [((hb + (ht - hb) * 0.5 + 0.12) * s2, zs, "Block"), ((hb + (ht - hb) * 0.5 + 0.12) * s2, zs + 0.3,
                                                                      "Block")], turn=45)

    def half(z):
        return hb + (ht - hb) * min(1.0, max(0.0, (z - 0.78) / (h - 0.78)))

    # merlons along the parapet between the turrets
    for k in range(4):
        a = math.radians(90 * k)
        n, u = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        for t in (-1.9, 0.0, 1.9):
            c = n * (hp - 0.22) + u * t
            sz = (0.44, 1.0, MERLON_H) if k % 2 == 0 else (1.0, 0.44, MERLON_H)
            chamfer_box(m, (c.x, c.y, zt - 0.03 + MERLON_H / 2), sz, 0.05, "Stone", jitter=0.015)
        # windows: two rows, two per face; the door on +X
        avoid = []
        for z in (h * 0.5 + 0.9, h - 2.6):
            for t in (-1.7, 1.7):
                opening(m, n * half(z) + u * t + Vector((0, 0, z)), u, n, 0.36, 0.95, "Window")
                avoid.append((t - 0.7, t + 0.7, z - 0.4, z + 1.8))
        if k == 0:
            dz, dw = 0.06, 1.15
            opening(m, n * half(1.0) + Vector((0, 0, dz)), u, n, dw, 2.2, "Door", sill=False, proud=0.04)
            voussoirs(m, n * half(2.2) + Vector((0, 0, 2.2)), u, n, dw + 0.02, dw + 0.55, 7, d=0.1)
            for sy in (-1, 1):
                for z in (0.95, 1.65):
                    block(m, n * half(z) + u * (sy * (dw + 0.3)) + Vector((0, 0, z)), u, (0, 0, 1), n, 0.5, 0.62,
                          d=0.1)
            chamfer_box(m, (half(0) + 0.55, 0, 0.09), (0.9, 2 * dw + 0.7, 0.18), 0.04, "Block")       # door step
            avoid.append((-dw - 0.8, dw + 0.8, 0.0, 3.4))
        scatter_blocks(m, (0, 0, 0), u, (0, 0, 1), n, ht - 1.2, 1.0, h - 0.4, keep=0.3, avoid=avoid, depth=half,
                       row=0.55)
    # pyramid roof and flag
    zr = zt
    tube(m, 4, [((ht - 0.2) * s2, zr - 0.3, "Roof"), ((ht - 0.2) * s2, zr + 0.1, "Roof"), (0.12, zr + 3.7, "Roof")],
         turn=45)
    tube(m, 6, [(0.08, zr + 3.3, "Pole"), (0.06, zr + 6.6, "Pole")])
    hull(m, blob(m.rnd, (0, 0, zr + 6.66), (0.12, 0.12, 0.12), n=10, rough=0.05), "Pole")
    L = 2.0
    before = mark(m)
    fl = [(0.05, zr + 5.4), (L, zr + 5.75), (L - 0.45, zr + 6.05), (L, zr + 6.4), (0.05, zr + 6.5)]
    extrude(m, fl, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), -0.03, 0.03, "Flag")
    for v in new_verts(m, before):
        v.co.y += 0.14 * math.sin(v.co.x / L * 2.2 * math.pi) * min(1.0, v.co.x / 0.5)
    # corner turrets
    roof_h = 3.2
    zm = 0.0
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        zm = round_tower(m, (sx * TURRET, sy * TURRET), 1.55, 1.38, h + 1.5, n=8, turn=22.5, roof_h=roof_h,
                         n_blocks=6, windows=[(i * 2, h - 1.8)])
    body = [(sx * TURRET + r * math.cos(math.radians(a)), sy * TURRET + r * math.sin(math.radians(a)), z)
            for sx in (-1, 1) for sy in (-1, 1) for a in range(0, 360, 45)
            for r, z in ((1.52, 0.0), (1.52 + (1.36 - 1.52) * (zt - 0.7) / (h + 0.8), zt - 0.1))]
    roof = [(x, y, zr - 0.3) for x in (-ht + 0.3, ht - 0.3) for y in (-ht + 0.3, ht - 0.3)] + [(0, 0, zr + 3.5)]
    return [m.finish()] + collision_hulls("SM_Castle_Keep", [body, roof])


EXTRA_COLOURS = {}

STONE2 = {"Stone": mi("PropStoneLight"), "Block": mi("PropStoneMid")}
ASSETS = [
    Asset("SM_Castle_Wall_A", build_wall_a, {**STONE2, "Top": mi("PropCobble")}),
    Asset("SM_Castle_Wall_Window", build_wall_window, {**STONE2, "Top": mi("PropCobble"),
                                                       "Window": mi("PropStoneDark")}),
    Asset("SM_Castle_Wall_Ruin", build_wall_ruin, {**STONE2, "Moss": mi("PropMoss")}),
    Asset("SM_Castle_Tower_Round", build_tower_round, {**STONE2, "Roof": mi("PropRoofRed"),
                                                       "Window": mi("PropStoneDark")}),
    Asset("SM_Castle_Tower_Small", build_tower_small, {**STONE2, "Window": mi("PropStoneDark")}),
    Asset("SM_Castle_Gatehouse", build_gatehouse, {**STONE2, "Roof": mi("PropRoofBlue"), "Arch": mi("PropStoneDark")}),
    Asset("SM_Castle_Portcullis", build_portcullis, {"Iron": mi("PropMetalDark"), "Spike": mi("PropMetal")}),
    Asset("SM_Castle_Drawbridge", build_drawbridge, {"Wood": mi("PropWoodMid"), "Band": mi("PropMetalDark"),
                                                     "Chain": mi("PropMetal")}),
    Asset("SM_Castle_Chain", build_chain, {"Chain": mi("PropMetal")}),
    Asset("SM_Castle_Battlement_Walk", build_battlement_walk, {**STONE2, "Floor": mi("PropCobble")}),
    Asset("SM_Castle_Stairs", build_stairs, {"Stone": mi("PropStoneLight"), "Edge": mi("PropStoneMid")}),
    Asset("SM_Castle_MoatEdge", build_moat_edge, {"Stone": mi("PropStoneMid"), "Grass": mi("PropGrass"),
                                                  "Water": mi("PropWater"), "Dirt": mi("PropDirt")}),
    Asset("SM_Castle_Banner", build_banner, {"Cloth": mi("PropBlue"), "Trim": mi("PropYellow"),
                                             "Crest": mi("PropWhite")}),
    Asset("SM_Castle_Pennant", build_pennant, {"Pole": mi("PropWoodDark"), "Flag": mi("PropRed")}),
    Asset("SM_Castle_Torch", build_torch, {"Iron": mi("PropMetalDark"), "Wood": mi("PropWoodMid"),
                                           "Flame": mi("PropFire")}),
    Asset("SM_Castle_Keep", build_keep, {**STONE2, "Roof": mi("PropRoofBlue"), "Window": mi("PropStoneDark"),
                                         "Flag": mi("PropRed"), "Pole": mi("PropWoodDark"), "Door": mi("PropDoor")}),
]
