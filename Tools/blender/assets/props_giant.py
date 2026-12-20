"""Giant household pack: school desk, sewing box, bathtub and toy room things at ball scale (a pencil is a 6 m log).

Used for Rock Paper Stampede (school desk), Button It (sewing box), Ducks in a Row (bathtub), Wet Paint (art studio),
the Toybox Circuit board and any toy room. Pairs with the SM_Kitchen_ / SM_Breakfast_ giant-room pieces. Clean
plastic-toy colours, chunky bevels, flat tops for play surfaces; printed marks are raised geometry in their own slot.
Front faces +X. Sizes are X x Y x Z in metres (the player ball is 0.5 m).

  * SM_Giant_DeskTop      8 x 5 x 0.7      wooden desk top slab of three planks, a pencil groove (0.72 wide, fits the
                                           pencil) along the -Y edge and a brass-rimmed inkwell (0.68 m hole, 0.3 deep)
                                           at the back-right corner. Origin at the centre of the TOP (surface at z = 0;
                                           the inkwell rim and seams stand up to 0.1).
                                           Collision: 3 boxes (top either side of the groove, groove floor).
  * SM_Giant_Pencil       6 x 0.6 x 0.6    hexagonal pencil along X lying on a flat: eraser and ferrule at -X,
                                           sharpened wood cone and lead at +X. Origin at the centre of the underside.
                                           Collision: 2 hulls (body, cone).
  * SM_Giant_Ruler        8 x 1 x 0.2      ruler with a bevelled -Y edge, raised ticks (long every metre) and
                                           seven-segment numbers 1-7.
                                           Origin at the centre of the underside. Collision: box.
  * SM_Giant_Eraser       1.6 x 0.8 x 0.5  pink / blue eraser, the pink end worn to a slant. Origin at the centre of
                                           the foot. Collision: box.
  * SM_Giant_BookStack    3 x 2 x 1.4      three closed books stacked and twisted, flat top. Origin at the centre of
                                           the foot. Collision: 3 boxes (one per book).
  * SM_Giant_Crayon       3 x 0.5 x 0.5    octagonal crayon along X with a paper wrapper and a blunt cone tip at +X.
                                           Origin at the centre of the underside. Collision: 2 hulls (body, tip).
  * SM_Giant_YarnBall     3.1 x 2.1 x 2.1  2 m yarn ball: a dark core wound with three crossing bands of light strand
                                           ridges, loose end
                                           trailing 1 m toward +X.
                                           Origin at the bottom of the ball. Collision: 1 hull (the ball).
  * SM_Giant_Spool        1.6 x 1.6 x 1.8  thread spool, wooden flanges, flat top with a shallow centre hole (platform),
                                           a loose thread end down the front. Origin at the centre of the foot.
                                           Collision: 1 hull.
  * SM_Giant_Button       2 x 2 x 0.3      four-hole sewing button with a raised rim (the holes go through).
                                           Origin at the centre of the underside. Collision: 1 hull (a flat disc).
  * SM_Giant_Thimble      1.3 x 1.3 x 1.4  dimpled thimble with a rolled brass lip. Origin at the centre of the foot.
                                           Collision: 1 hull.
  * SM_Giant_ToyBlock     1.5 m cube       wooden alphabet block (1.7 over the raised letters), coloured panels with
                                           raised letters (A front, E left, H right, K back, Z top). Origin at the
                                           centre of the foot.
                                           Collision: box.
  * SM_Giant_RubberDuck   1.9 x 1.1 x 1.6  rubber duck facing +X, tail swept up at -X. Origin at the WATER LINE under
                                           its middle (0.3 m of the body is below z = 0). Collision: 2 hulls (body, head).
  * SM_Giant_BathTap      1.3 x 2 x 1.55   chrome swan-neck spout pointing +X between two cross-head taps on a plinth
                                           2 m along Y. Hot (red) is at -Y in
                                           Blender, so +Y in UE (FBX flips Y). Origin at the centre of the foot.
                                           Collision: 4 hulls (plinth, spout, two taps).
  * SM_Giant_SoapBar      1.7 x 1.2 x 0.8  rounded soap bar (1.5 x 1 x 0.48) with foam bubbles on top and at its foot.
                                           Origin at the centre of the foot. Collision: box (the bar).
  * SM_Giant_PaintPot     1.3 x 1.3 x 1.5  open paint tin, white label with a paint swatch, two drips down the front
                                           and a handle leaning back. Origin at the centre of the foot. Collision: 1 hull.
  * SM_Giant_TileFloor    4 x 4 x 0.1      4 x 4 one-metre tiles proud of a grout bed; tiles seamlessly. Origin at the
                                           centre of the TOP (tile tops at z = 0). Collision: box.
  Extras:
  * SM_Giant_Toybox       7.7 x 4.3 x 9.2  open painted toybox (box 6.3 x 4.3 x 3) with stars and discs, lid hinged open 100
                                           degrees at -X, a star inside the lid. Inside floor at 0.35 m,
                                           walls 3 m. Origin at the centre of the foot. Collision: 6 (floor, 4 walls, lid).
  * SM_Giant_BlockArch    3 x 1.2 x 1.5    red toy arch block with bare-wood bevels and arch rims, 1.6 m wide x 1 m
                                           high tunnel along Y. Origin at the centre
                                           of the foot. Collision: 8 hulls (two legs, six arch segments).
  * SM_Giant_Bathtub      24 x 11 x 7.65   roll-top bath on four brass claw feet: arena or backdrop. Rim top at 7.65
                                           (0.6 m flat walkway), inside floor at 2.25 with a plug toward +X, belly
                                           1.8 m off the floor (balls roll under). Origin at the centre of the foot.
                                           Collision: 17 hulls (floor, 4 feet, 12 wall segments).
"""
import math
import bmesh
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from magma import hull, blob, ccw, obox
from graveyard import limb

# TUNE
PENCIL_L = 6.0          # pencil length
PENCIL_W = 0.6          # across the flats
PENCIL_CONE = 1.15      # sharpened cone length (to the tip, at the hex corners)
DESK_L, DESK_D, DESK_T = 8.0, 5.0, 0.6
GROOVE_W, GROOVE_D, GROOVE_Y = 0.72, 0.22, -1.85    # pencil groove width, depth, centre y
RULER_L, RULER_W, RULER_T = 8.0, 1.0, 0.15
TICK = 0.25             # ruler tick spacing
CRAYON_L, CRAYON_W = 2.97, 0.5
YARN_R = 1.0
BLOCK = 1.5             # toy block edge
TB_L, TB_D, TB_H, TB_T = 6.0, 4.0, 3.0, 0.25        # toybox outer size and wall thickness
TB_LID_OPEN = 100.0     # degrees the lid is swung open
TUB_W, TUB_D, TUB_R = 24.0, 11.0, 4.2               # bathtub outline and end radius
TUB_LIFT = 1.8                                      # height of the tub's belly on its claw feet
DUCK_TAIL = 0.75        # how far the duck's tail sweeps up
TILE_N, TILE_GAP = 4, 0.07                          # tiles per side of the 4 m floor, grout width

NO_COLLISION = []


# ---- helpers -------------------------------------------------------------------------------------------------------
def _frame(origin=(0, 0, 0), axis=(0, 0, 1)):
    """Map local (x, y, z) with z along `axis` to world space."""
    O, w = Vector(origin), Vector(axis).normalized()
    if abs(w.z) > 0.999:
        u, v = Vector((1, 0, 0)), Vector((0, w.z, 0))
    else:
        u = Vector((0, 0, 1)).cross(w).normalized()
        v = w.cross(u)
    return lambda p: O + u * p[0] + v * p[1] + w * p[2]


def lathe(m, prof, n, slot, origin=(0, 0, 0), axis=(0, 0, 1), turn=0.0, sx=1.0, sy=1.0, jitter=0.0):
    """Round body from a profile [(r, z)] bottom up (r = 0 makes a pole). `slot` is a name, a list (one per band,
    the last one also caps the top) or f(band, segment). Returns the loops."""
    xf = _frame(origin, axis)
    if callable(slot):
        sl = slot
    elif isinstance(slot, (list, tuple)):
        sl = lambda j, i, s=slot: s[min(j, len(s) - 1)]
    else:
        sl = lambda j, i, s=slot: s
    loops = []
    for j, (r, z) in enumerate(prof):
        if r <= 1e-6:
            loops.append([m.bm.verts.new(xf((0, 0, z)))])
            continue
        ring = []
        for i in range(n):
            a = math.radians(turn + 360.0 * i / n)
            k = 1 + (m.rnd.uniform(-jitter, jitter) if jitter else 0.0)
            ring.append(m.bm.verts.new(xf((r * sx * k * math.cos(a), r * sy * k * math.sin(a), z))))
        loops.append(ring)
    for j in range(len(loops) - 1):
        a, b = loops[j], loops[j + 1]
        for i in range(n):
            k = (i + 1) % n
            s = sl(j, i)
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                m.face([a[0], b[k], b[i]], s)
            elif len(b) == 1:
                m.face([a[i], a[k], b[0]], s)
            else:
                m.face([a[i], a[k], b[k], b[i]], s)
    if len(loops[0]) > 1:
        m.face(loops[0][::-1], sl(0, 0))
    if len(loops[-1]) > 1:
        m.face(loops[-1], sl(len(loops) - 2, 0))
    return loops


def fin(m):
    """Finish a mesh. Normals are refreshed first: recalc_face_normals in Mesh.finish works from cached face normals,
    and moved or rotated parts (a swung lid) otherwise come out inside out."""
    m.bm.normal_update()
    return m.finish()


def _mark(m):
    return set(m.bm.verts)


def _rot(rz=0.0, ry=0.0, rx=0.0):
    return (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
            @ Matrix.Rotation(math.radians(rx), 3, "X"))


def _place(m, mark, centre, rz=0.0, ry=0.0, rx=0.0):
    R, c = _rot(rz, ry, rx), Vector(centre)
    for v in m.bm.verts:
        if v not in mark:
            v.co = R @ v.co + c


def rbox(m, centre, size, slot, rz=0.0, ry=0.0, rx=0.0, chamfer=0.0, jitter=0.0, top_slot=None, side_slot=None):
    """A box (chamfered if chamfer > 0) rotated about its centre."""
    mark = _mark(m)
    if chamfer > 0:
        faces = chamfer_box(m, (0, 0, 0), size, chamfer, slot, jitter=jitter)
        m.bm.normal_update()
        for f in faces:                                  # pick slots by the outward direction (bevel winding varies)
            n = f.normal.copy()
            if n.dot(f.calc_center_median()) < 0:
                n = -n
            sl = (top_slot or slot) if n.z > 0.7 else (side_slot or slot) if n.z > -0.7 and (abs(n.x) > 0.7 or abs(n.y) > 0.7) else slot
            f.material_index = m.slots.index(sl)
    else:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        j = lambda: m.rnd.uniform(-jitter, jitter) if jitter else 0.0
        v = [m.bm.verts.new((sx * hx + j(), sy * hy + j(), sz * hz + j()))
             for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for k, f in enumerate(((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))):
            m.face([v[i] for i in f], (top_slot or slot) if k == 1 else (side_slot or slot) if k > 1 else slot)
    _place(m, mark, centre, rz, ry, rx)


def box_pts(centre, size, rz=0.0, ry=0.0):
    """The 8 corners of a rotated box (for collision hulls)."""
    R, c = _rot(rz, ry), Vector(centre)
    return [tuple(R @ Vector((sx * size[0] / 2, sy * size[1] / 2, sz * size[2] / 2)) + c)
            for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def extrude(m, prof, seg_slots, a0, a1, cap_slot, axis="x"):
    """Extrude a 2D profile [(s, t)] (any simple polygon) from a0 to a1 along X (s = y) or Y (s = x); t is z.
    seg_slots: one slot, or a list with one slot per profile edge (edge i runs from point i to i + 1)."""
    P = (lambda a, s, t: (a, s, t)) if axis == "x" else (lambda a, s, t: (s, a, t))
    r0 = add_ring(m, [P(a0, s, t) for s, t in prof])
    r1 = add_ring(m, [P(a1, s, t) for s, t in prof])
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        sl = seg_slots[i] if isinstance(seg_slots, (list, tuple)) else seg_slots
        if sl:
            m.face((r0[i], r0[j], r1[j], r1[i]), sl)
    cap(m, r0, cap_slot, up=False, fill=True)
    cap(m, r1, cap_slot, fill=True)
    return r0, r1


def face_frame(n, up):
    """Right, up and out vectors of a face seen from outside (so letters read the right way round)."""
    n, up = Vector(n).normalized(), Vector(up).normalized()
    return (-n).cross(up), up, n


def strokes(m, glyph, centre, n, up, scale, width, depth, slot, ext=0.5):
    """Raised letter from straight strokes [(a, b)] in a unit box, stuck on a face (centre = point on the face)."""
    r, v, nn = face_frame(n, up)
    for k, (a, b) in enumerate(glyph):
        a, b = Vector(a) * scale, Vector(b) * scale
        d2 = b - a
        mid = (a + b) / 2
        c = Vector(centre) + r * mid.x + v * mid.y + nn * (depth / 2 - 0.02 + 0.004 * k)
        xdir = (r * d2.x + v * d2.y).normalized()
        obox(m, c, xdir, nn, (d2.length + width * ext * 2, depth, width), slot)


def plate(m, outline, centre, n, up, z0, z1, slot, side_slot=None):
    """A flat shape (2D outline in face u, v) stood proud of a face from z0 to z1 along its normal."""
    r, v, nn = face_frame(n, up)
    C = Vector(centre)
    outline = ccw(outline)
    rings = [add_ring(m, [C + r * u + v * w + nn * z for u, w in outline]) for z in (z0, z1)]
    bridge(m, rings[0], rings[1], side_slot or slot)
    cap(m, rings[0], slot, up=False, fill=True)
    cap(m, rings[1], slot, fill=True)


def star(points, r_out, r_in, turn=90.0):
    return [((r_out if i % 2 == 0 else r_in) * math.cos(math.radians(turn + 180.0 * i / points)),
             (r_out if i % 2 == 0 else r_in) * math.sin(math.radians(turn + 180.0 * i / points)))
            for i in range(points * 2)]


def circle(n, r, cx=0.0, cy=0.0, turn=0.0):
    return [(cx + r * math.cos(math.radians(turn + 360.0 * i / n)), cy + r * math.sin(math.radians(turn + 360.0 * i / n)))
            for i in range(n)]


def tube(m, pts, radii, slot, n=6, turn=0.0):
    """Round bar along a bent line with a twist-free frame (parallel transport), its own radius at each point."""
    pts = [Vector(p) for p in pts]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    tang = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    nrm = tang[0].orthogonal().normalized()
    loops = []
    for i, p in enumerate(pts):
        if i:
            nrm = tang[i - 1].rotation_difference(tang[i]) @ nrm
        b = tang[i].cross(nrm)
        loops.append(add_ring(m, [p + (nrm * math.cos(math.radians(turn) + 2 * math.pi * k / n) +
                                       b * math.sin(math.radians(turn) + 2 * math.pi * k / n)) * radii[i]
                                  for k in range(n)]))
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)
    return loops


def annulus(m, prof, n, slot, origin=(0, 0, 0), turn=0.0):
    """Closed ring (torus-like) from a closed profile [(r, z)]: lips, rims."""
    O = Vector(origin)
    rings = [add_ring(m, [O + Vector((r * math.cos(math.radians(turn + 360.0 * i / n)),
                                      r * math.sin(math.radians(turn + 360.0 * i / n)), z)) for i in range(n)])
             for r, z in prof]
    for k in range(len(rings)):
        bridge(m, rings[k], rings[(k + 1) % len(rings)], slot)
    return rings


def fill_loops(m, loops, slot):
    """One flat face with holes: the first loop is the outline, the rest are holes (constrained triangle fill)."""
    edges = []
    for ring in loops:
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            edges.append(m.bm.edges.get((a, b)) or m.bm.edges.new((a, b)))
    out = bmesh.ops.triangle_fill(m.bm, edges=edges, use_beauty=True, use_dissolve=False)
    for f in out["geom"]:
        if isinstance(f, bmesh.types.BMFace):
            f.material_index = m.slots.index(slot)


def sphere(m, centre, r, slot, n=8, lat=(-90, -45, 0, 45, 90), sz=1.0, turn=0.0):
    return lathe(m, [(r * math.cos(math.radians(a)), r * sz * math.sin(math.radians(a))) for a in lat], n, slot,
                 origin=centre, turn=turn)


def vpos(loops):
    return [tuple(v.co) for ring in loops for v in ring]


# ---- school desk ---------------------------------------------------------------------------------------------------
def build_desk():
    m = Mesh("SM_Giant_DeskTop", ["Wood", "Edge", "Inkwell", "Ink"], seed=101)
    hd, t, c = DESK_D / 2, DESK_T, 0.07
    g0, g1 = GROOVE_Y - GROOVE_W / 2, GROOVE_Y + GROOVE_W / 2
    gd = GROOVE_D
    # cross-section in (y, z), counter-clockwise, extruded along X; the main top (edge 4) is filled round the inkwell
    groove = [(g1, 0.0), (g1 - 0.08, -gd * 0.75), (g1 - 0.22, -gd), (g0 + 0.22, -gd), (g0 + 0.08, -gd * 0.75), (g0, 0.0)]
    prof = [(-hd + c, -t), (hd - c, -t), (hd, -t + c), (hd, -c), (hd - c, 0.0)] + groove + \
           [(-hd + c, 0.0), (-hd, -c), (-hd, -t + c)]
    slots = ["Edge", "Edge", "Edge", "Edge", None, "Wood", "Wood", "Wood", "Wood", "Wood", "Wood", "Edge", "Edge",
             "Edge"]
    r0, r1 = extrude(m, prof, slots, -DESK_L / 2, DESK_L / 2, "Edge", axis="x")
    for v in r0 + r1:                                   # a hand-cut slab: ends not quite square
        v.co.x += m.rnd.uniform(-0.04, 0.04)
    ix, iy, ir = DESK_L / 2 - 0.95, hd - 0.85, 0.34     # inkwell in the back-right corner
    hole = add_ring(m, [(x, y, 0.0) for x, y in circle(10, ir, ix, iy)])
    well = add_ring(m, [(x, y, -0.3) for x, y in circle(10, ir * 0.9, ix, iy)])
    fill_loops(m, [[r0[4], r0[5], r1[5], r1[4]], hole], "Wood")
    bridge(m, hole, well, "Edge")
    cap(m, well, "Ink")
    annulus(m, [(ir, -0.03), (ir, 0.05), (ir + 0.05, 0.1), (ir + 0.15, 0.08), (ir + 0.18, -0.03)], 10, "Inkwell",
            origin=(ix, iy, 0))
    for y in (-0.22, 0.98):                             # plank seams: thin dark strips, barely proud
        rbox(m, (m.rnd.uniform(-0.1, 0.1), y, 0.004), (DESK_L - 0.3, 0.05, 0.016), "Edge")
    L = DESK_L - 0.1
    cols = [box_pts((0, (hd + g1) / 2, -t / 2), (L, hd - g1 - 0.02, t - 0.02)),
            box_pts((0, (g0 - hd) / 2, -t / 2), (L, g0 + hd - 0.02, t - 0.02)),
            box_pts((0, GROOVE_Y, -(t + gd) / 2), (L, GROOVE_W, t - gd - 0.02))]
    return [fin(m)] + collision_hulls("SM_Giant_DeskTop", cols)


# ---- pencil --------------------------------------------------------------------------------------------------------
def build_pencil():
    m = Mesh("SM_Giant_Pencil", ["Body", "Wood", "Lead", "Ferrule", "Eraser"], seed=111)
    ap = PENCIL_W / 2
    rc = ap / math.cos(math.radians(30))
    cz, x0, xt, Lc = ap, -PENCIL_L / 2, PENCIL_L / 2, PENCIL_CONE

    def ring(fx, scale=1.0):
        out = []
        for k in range(12):
            a = math.radians(30 * k)
            r = (rc if k % 2 == 0 else ap) * scale
            out.append(Vector((fx(r), r * math.cos(a), cz + r * math.sin(a))))
        return out

    # eraser and ferrule
    lathe(m, [(0.0, 0.0), (0.17, 0.02), (0.25, 0.09), (0.27, 0.18), (0.27, 0.44), (0.29, 0.44), (0.3, 0.48),
              (0.3, 0.55), (0.285, 0.58), (0.285, 0.66), (0.3, 0.69), (0.3, 0.76), (0.285, 0.79), (0.285, 0.88)],
          12, ["Eraser"] * 4 + ["Ferrule"] * 9, origin=(x0, 0, cz), axis=(1, 0, 0))
    xb = x0 + 0.84
    back = add_ring(m, ring(lambda r: xb))
    edge = add_ring(m, ring(lambda r: xt - r * Lc / rc))                    # scalloped paint line
    lead = add_ring(m, ring(lambda r: xt - r * Lc / rc, 0.3))
    tip = add_ring(m, ring(lambda r: xt - r * Lc / rc, 0.06))
    cap(m, back, "Body", up=False)
    bridge(m, back, edge, "Body")
    bridge(m, edge, lead, "Wood")
    bridge(m, lead, tip, "Lead")
    cap(m, tip, "Lead")
    body_pts = [(x0 + 0.05, p.y, p.z) for p in ring(lambda r: 0)] + [tuple(v.co) for v in edge]
    cone_pts = [tuple(v.co) for v in edge] + [(xt, 0, cz)]
    return [fin(m)] + collision_hulls("SM_Giant_Pencil", [body_pts, cone_pts])


# ---- ruler ---------------------------------------------------------------------------------------------------------
_SEG = {"a": ((-0.25, 0.5), (0.25, 0.5)), "b": ((0.25, 0.5), (0.25, 0.0)), "c": ((0.25, 0.0), (0.25, -0.5)),
        "d": ((-0.25, -0.5), (0.25, -0.5)), "e": ((-0.25, -0.5), (-0.25, 0.0)), "f": ((-0.25, 0.0), (-0.25, 0.5)),
        "g": ((-0.25, 0.0), (0.25, 0.0))}
DIGITS = {k: [_SEG[c] for c in v] for k, v in
          {1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc"}.items()}


def build_ruler():
    m = Mesh("SM_Giant_Ruler", ["Body", "Tick"], seed=121)
    hw, t, c = RULER_W / 2, RULER_T, 0.025
    prof = [(-hw + c, 0.0), (hw - c, 0.0), (hw, c), (hw, t - c), (hw - c, t), (-hw + 0.22, t), (-hw, 0.06),
            (-hw, c)]
    extrude(m, prof, "Body", -RULER_L / 2, RULER_L / 2, "Body", axis="x")
    n = int(round(RULER_L / TICK)) - 1
    for i in range(1, n + 1):
        x = -RULER_L / 2 + i * TICK
        ln = 0.42 if i % 4 == 0 else 0.28 if i % 2 == 0 else 0.18
        y0 = -hw + 0.24
        rbox(m, (x, y0 + ln / 2, t + 0.012), (0.06, ln, 0.04), "Tick")
        if i % 4 == 0:                                   # metre numbers, seven-segment strokes
            strokes(m, DIGITS[i // 4], (x + 0.15, 0.31, t), (0, 0, 1), (0, 1, 0), 0.26, 0.05, 0.045, "Tick")
    return [fin(m), collision_box("SM_Giant_Ruler", (RULER_L - 0.02, RULER_W - 0.04, t), (0, 0, t / 2))]


# ---- eraser --------------------------------------------------------------------------------------------------------
def _chamfer_pts(x0, x1, hy, z1, c):
    pts = []
    for x in (x0, x1):
        for y in (-hy, hy):
            for z in (0.0, z1):
                sx, sy, sz = (1 if x == x1 else -1), (1 if y > 0 else -1), (1 if z > 0 else -1)
                pts += [(x - sx * c, y, z - sz * c), (x, y - sy * c, z - sz * c), (x - sx * c, y - sy * c, z)]
    return pts


def build_eraser():
    m = Mesh("SM_Giant_Eraser", ["Pink", "Blue"], seed=131)
    pink = _chamfer_pts(-0.8, 0.28, 0.4, 0.5, 0.06)
    worn = []
    for x, y, z in pink:                               # the used end, rubbed down to a slant
        if x < -0.4:
            z = min(z, 0.5 - (-0.4 - x) * 0.55)
            z = max(0.0, z + m.rnd.uniform(-0.01, 0.01))
        worn.append((x, y, z))
    hull(m, worn, "Pink")
    hull(m, _chamfer_pts(0.28, 0.8, 0.41, 0.51, 0.08), "Blue")
    return [fin(m), collision_box("SM_Giant_Eraser", (1.56, 0.78, 0.46), (0, 0, 0.23))]


# ---- book stack ----------------------------------------------------------------------------------------------------
def book(m, centre, size, rz, slot, ribbon=None):
    """A closed hardback: covers and a spine (at -Y) round an inset block of pages."""
    mark = _mark(m)
    L, W, H = size
    ct, ov = 0.07, 0.07
    rbox(m, (0, 0, ct / 2), (L, W, ct), slot, chamfer=0.02)
    rbox(m, (0, 0, H - ct / 2), (L, W, ct), slot, chamfer=0.02)
    rbox(m, (0, -W / 2 + 0.05, H / 2), (L, 0.12, H), slot, chamfer=0.035)
    rbox(m, (0, 0.0 - ov / 2 + 0.02, H / 2), (L - 2 * ov, W - ov - 0.04, H - 2 * ct + 0.02), "Pages", chamfer=0.012)
    if ribbon:
        rbox(m, (L * 0.15, W / 2 - 0.02, H / 2 - 0.12), (0.12, 0.03, H * 0.9), ribbon, rz=0, rx=0)
    _place(m, mark, centre, rz=rz)


def build_books():
    m = Mesh("SM_Giant_BookStack", ["BookA", "BookB", "BookC", "Pages"], seed=141)
    specs = [((0.0, 0.0, 0.0), (3.0, 2.0, 0.52), 0.0, "BookA", None),
             ((0.12, -0.05, 0.52), (2.7, 1.8, 0.46), 9.0, "BookB", None),
             ((-0.06, 0.06, 0.98), (2.45, 1.65, 0.4), -5.0, "BookC", "BookA")]
    cols = []
    for c, s, rz, sl, rib in specs:
        book(m, c, s, rz, sl, rib)
        cols.append(box_pts((c[0], c[1], c[2] + s[2] / 2), (s[0] - 0.04, s[1] - 0.04, s[2] - 0.01), rz=rz))
    return [fin(m)] + collision_hulls("SM_Giant_BookStack", cols)


# ---- crayon --------------------------------------------------------------------------------------------------------
def build_crayon():
    m = Mesh("SM_Giant_Crayon", ["Wax", "Wrapper"], seed=151)
    ap = CRAYON_W / 2
    rc = ap / math.cos(math.radians(22.5))
    w = rc * 0.93
    x0 = -CRAYON_L / 2
    prof = [(0.2, 0.0), (w, 0.05), (w, 0.3), (rc, 0.3), (rc, 0.44), (rc, 0.54), (rc, 1.9), (rc, 2.0), (rc, 2.12),
            (w, 2.12), (w, 2.4), (rc * 0.38, 2.9), (rc * 0.3, CRAYON_L)]
    bands = ["Wax", "Wax", "Wrapper", "Wrapper", "Wax", "Wrapper", "Wax", "Wrapper", "Wrapper", "Wax", "Wax", "Wax"]
    loops = lathe(m, prof, 8, bands, origin=(x0, 0, ap), axis=(1, 0, 0), turn=22.5)
    cols = [vpos(loops[:11]), vpos(loops[10:])]
    return [fin(m)] + collision_hulls("SM_Giant_Crayon", cols)


# ---- yarn ball -----------------------------------------------------------------------------------------------------
def build_yarn():
    m = Mesh("SM_Giant_YarnBall", ["Yarn", "Strand"], seed=161)
    R = YARN_R
    C = Vector((0, 0, R + 0.03))                         # the strand ridges reach just below the ball
    lat = [-90, -66, -44, -22, 0, 22, 44, 66, 90]
    prof = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in lat]
    loops = lathe(m, prof, 16, "Yarn", origin=C, jitter=0.015)
    # wound strands: bands of parallel ridges (a triangular section half sunk in the ball), three crossing bands
    groups = [((0.25, 0.15, 1.0), (-0.3, -0.15, 0.0, 0.15, 0.3)), ((1.0, 0.5, -0.25), (-0.22, -0.07, 0.08, 0.23)),
              ((-0.4, 1.0, 0.5), (-0.15, 0.0, 0.15))]
    for axis, offs in groups:
        A = Vector(axis).normalized()
        u = A.orthogonal().normalized()
        v = A.cross(u)
        for phi in offs:
            seg = 14
            rings = []
            for i in range(seg):
                t = 2 * math.pi * i / seg
                d = (A * math.sin(phi) + (u * math.cos(t) + v * math.sin(t)) * math.cos(phi)).normalized()
                T = (-u * math.sin(t) + v * math.cos(t)).normalized()
                S = T.cross(d).normalized()
                base = C + d * (R - 0.06)
                rings.append(add_ring(m, [base + S * 0.08, C + d * (R + 0.04 + m.rnd.uniform(-0.008, 0.008)),
                                          base - S * 0.08]))
            for i in range(seg):
                bridge(m, rings[i], rings[(i + 1) % seg], "Strand")
    tail = [(0.66, -0.5, 0.5), (0.8, -0.62, 0.28), (0.95, -0.72, 0.1), (1.15, -0.76, 0.075), (1.4, -0.68, 0.075),
            (1.62, -0.58, 0.075), (1.85, -0.6, 0.075), (2.05, -0.7, 0.075)]
    tube(m, tail, 0.075, "Strand", n=5)
    cols = [vpos(loops)]
    return [fin(m)] + collision_hulls("SM_Giant_YarnBall", cols)


# ---- spool ---------------------------------------------------------------------------------------------------------
def build_spool():
    m = Mesh("SM_Giant_Spool", ["End", "Thread"], seed=171)
    prof = [(0.76, 0.0), (0.8, 0.04), (0.8, 0.2), (0.76, 0.24), (0.6, 0.24)]
    bands = ["End"] * 4
    z = 0.24
    k = 0
    while z < 1.5:                                       # wound thread: shallow ridges
        z = min(z + 0.17, 1.56)
        prof.append((0.665 if k % 2 == 0 else 0.62, z))
        bands.append("Thread")
        k += 1
    prof[-1] = (0.6, 1.56)
    prof += [(0.76, 1.56), (0.8, 1.6), (0.8, 1.76), (0.76, 1.8), (0.2, 1.8), (0.18, 1.7), (0.0, 1.7)]
    bands += ["Thread", "End", "End", "End", "End", "End", "End", "End"]
    loops = lathe(m, prof, 12, bands, turn=15, jitter=0.008)
    a = math.radians(-35)                                # loose end over the front flange
    d = Vector((math.cos(a), math.sin(a), 0))
    t = Vector((-math.sin(a), math.cos(a), 0))
    pts = [d * 0.66 + Vector((0, 0, 1.1)) + t * 0.1, d * 0.7 + Vector((0, 0, 0.7)), d * 0.72 + Vector((0, 0, 0.35)),
           d * 0.86 + Vector((0, 0, 0.18)) - t * 0.05, d * 1.02 + Vector((0, 0, 0.06)) - t * 0.12,
           d * 1.3 + Vector((0, 0, 0.05)) - t * 0.05]
    limb(m, pts, [0.06, 0.06, 0.06, 0.06, 0.055, 0.05], "Thread", n=5)
    cols = [vpos([loops[0], loops[-5]])]
    return [fin(m)] + collision_hulls("SM_Giant_Spool", cols)


# ---- button --------------------------------------------------------------------------------------------------------
def build_button():
    m = Mesh("SM_Giant_Button", ["Button", "Rim"], seed=181)
    n = 20
    prof = [(0.95, 0.0), (1.0, 0.05), (1.0, 0.2), (0.95, 0.29), (0.8, 0.3), (0.7, 0.21)]
    slots = ["Button", "Button", "Rim", "Rim", "Rim"]
    rings = [add_ring(m, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)])
             for r, z in prof]
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], slots[k])
    holes_top, holes_bot = [], []
    for hx, hy in ((0.24, 0.24), (-0.24, 0.24), (-0.24, -0.24), (0.24, -0.24)):
        ht = add_ring(m, [(x, y, 0.19) for x, y in circle(8, 0.12, hx, hy, 22.5)])
        hb = add_ring(m, [(x, y, 0.0) for x, y in circle(8, 0.12, hx, hy, 22.5)])
        bridge(m, ht, hb, "Button")
        holes_top.append(ht)
        holes_bot.append(hb)
    # the dish sinks a touch toward the middle: lower the hole rims
    for loops, outer, slot in ((holes_top, rings[-1], "Button"), (holes_bot, rings[0], "Button")):
        edges = []
        for ring in [outer] + loops:
            for i in range(len(ring)):
                a, b = ring[i], ring[(i + 1) % len(ring)]
                edges.append(m.bm.edges.get((a, b)) or m.bm.edges.new((a, b)))
        out = bmesh.ops.triangle_fill(m.bm, edges=edges, use_beauty=True, use_dissolve=False)
        for f in out["geom"]:
            if isinstance(f, bmesh.types.BMFace):
                f.material_index = m.slots.index(slot)
    pts = [(1.0 * math.cos(2 * math.pi * i / 16), 1.0 * math.sin(2 * math.pi * i / 16), z) for i in range(16)
           for z in (0.0, 0.29)]
    return [fin(m)] + collision_hulls("SM_Giant_Button", [pts])


# ---- thimble -------------------------------------------------------------------------------------------------------
def build_thimble():
    m = Mesh("SM_Giant_Thimble", ["Metal", "Band"], seed=191)
    prof = [(0.6, 0.0), (0.65, 0.05), (0.65, 0.19), (0.6, 0.25), (0.57, 0.27), (0.55, 0.42), (0.53, 0.6),
            (0.51, 0.78), (0.49, 0.96), (0.44, 1.14), (0.32, 1.3), (0.0, 1.38)]
    bands = ["Band"] * 4 + ["Metal"] * 7
    loops = lathe(m, prof, 12, bands, turn=15)
    dimple = [f for f in m.bm.faces if f.material_index == m.slots.index("Metal") and len(f.verts) == 4
              and f.calc_center_median().z > 0.3]
    m.bm.normal_update()
    bmesh.ops.inset_individual(m.bm, faces=dimple, thickness=0.035, depth=-0.035, use_even_offset=True)
    cols = [vpos(loops)]
    return [fin(m)] + collision_hulls("SM_Giant_Thimble", cols)


# ---- toy block -----------------------------------------------------------------------------------------------------
GLYPHS = {
    "A": [((-0.3, -0.4), (0.0, 0.4)), ((0.0, 0.4), (0.3, -0.4)), ((-0.15, -0.08), (0.15, -0.08))],
    "E": [((-0.24, -0.4), (-0.24, 0.4)), ((-0.24, 0.4), (0.26, 0.4)), ((-0.24, 0.0), (0.16, 0.0)),
          ((-0.24, -0.4), (0.26, -0.4))],
    "H": [((-0.25, -0.4), (-0.25, 0.4)), ((0.25, -0.4), (0.25, 0.4)), ((-0.25, 0.0), (0.25, 0.0))],
    "K": [((-0.22, -0.4), (-0.22, 0.4)), ((-0.22, -0.02), (0.26, 0.4)), ((-0.08, 0.1), (0.26, -0.4))],
    "Z": [((-0.25, 0.4), (0.25, 0.4)), ((0.25, 0.4), (-0.25, -0.4)), ((-0.25, -0.4), (0.25, -0.4))],
}


def build_toy_block():
    m = Mesh("SM_Giant_ToyBlock", ["Block", "Letter", "Edge"], seed=201)
    h = BLOCK / 2
    chamfer_box(m, (0, 0, h), (BLOCK, BLOCK, BLOCK), 0.09, "Edge", jitter=0.012)
    faces = [((1, 0, 0), (0, 0, 1), "A"), ((0, -1, 0), (0, 0, 1), "E"), ((0, 1, 0), (0, 0, 1), "H"),
             ((-1, 0, 0), (0, 0, 1), "K"), ((0, 0, 1), (-1, 0, 0), "Z")]
    for n, up, ch in faces:
        nv = Vector(n)
        surf = Vector((0, 0, h)) + nv * h
        r, v, nn = face_frame(n, up)
        obox(m, surf + nn * 0.015, r, v, (1.16, 1.16, 0.07), "Block")
        strokes(m, GLYPHS[ch], surf + nn * 0.05, n, up, 1.05, 0.17, 0.06, "Letter", ext=0.15 if ch == "A" else 0.5)
    return [fin(m), collision_box("SM_Giant_ToyBlock", (BLOCK - 0.02, BLOCK - 0.02, BLOCK - 0.01),
                                      (0, 0, h - 0.005))]


# ---- rubber duck ---------------------------------------------------------------------------------------------------
def build_duck():
    m = Mesh("SM_Giant_RubberDuck", ["Body", "Beak", "Eye"], seed=211)
    rx, ry, rz = 0.8, 0.55, 0.45
    lat = [-90, -50, -15, 20, 55, 90]
    mark = _mark(m)
    body = lathe(m, [(rx * math.cos(math.radians(a)), rz * math.sin(math.radians(a))) for a in lat], 12, "Body",
                 origin=(0, 0, 0.1), sy=ry / rx)
    for v in m.bm.verts:
        if v in mark:
            continue
        x, y, z = v.co
        t = max(0.0, -x / rx)
        up = min(1.0, max(0.0, (z + 0.05) / 0.5))
        v.co.z = z + DUCK_TAIL * t ** 3 * up               # tail sweeps up to a point
        v.co.y = y * (1 - 0.45 * t * t * (0.4 + 0.6 * up))
        v.co.x = x - 0.16 * t * t * up
        if x > 0:                                         # a fuller chest
            v.co.x += 0.05 * (x / rx) * max(0.0, 1 - abs(z - 0.1) / 0.4)
        v.co.z = max(v.co.z, -0.3)                        # floats: flat underside below the water line
    hc = Vector((0.36, 0, 0.88))
    head = lathe(m, [(0.4 * math.cos(math.radians(a)), 0.4 * math.sin(math.radians(a))) for a in (-90, -50, -10, 30, 65, 90)],
                 10, "Body", origin=hc, turn=18)
    hull(m, [(0.66, -0.19, 0.76), (0.66, 0.19, 0.76), (0.66, -0.17, 0.9), (0.66, 0.17, 0.9), (1.05, -0.11, 0.8),
             (1.05, 0.11, 0.8), (1.03, -0.09, 0.86), (1.03, 0.09, 0.86), (0.86, 0.0, 0.93)], "Beak")
    for s in (-1, 1):
        hull(m, blob(m.rnd, (0.63, s * 0.23, 1.02), (0.05, 0.07, 0.09), n=10, rough=0.05), "Eye")
        wing = blob(m.rnd, (0.0, s * 0.43, 0.3), (0.3, 0.12, 0.17), n=12, rough=0.03)
        hull(m, [(x, y * (1 - 0.25 * max(0.0, -x) / 0.3), z + (-x) * 0.2) for x, y, z in wing], "Body")
    body_pts = [tuple(v.co) for ring in body for v in ring]
    cols = [body_pts, vpos(head)]
    return [fin(m)] + collision_hulls("SM_Giant_RubberDuck", cols)


# ---- bath taps -----------------------------------------------------------------------------------------------------
def build_taps():
    m = Mesh("SM_Giant_BathTap", ["Chrome", "HotCap", "ColdCap"], seed=221)
    rbox(m, (-0.1, 0, 0.11), (0.7, 2.0, 0.22), "Chrome", chamfer=0.06)
    # spout: a pillar, then a swan neck over to +X ending in a nozzle pointing down
    lathe(m, [(0.22, 0.2), (0.17, 0.3), (0.15, 0.95), (0.0, 1.05)], 10, "Chrome", origin=(-0.1, 0, 0))
    spout = [(-0.1, 0, 0.85), (-0.08, 0, 1.15), (0.05, 0, 1.36), (0.28, 0, 1.44), (0.5, 0, 1.36), (0.63, 0, 1.18),
             (0.66, 0, 1.02)]
    tube(m, spout, [0.14, 0.14, 0.13, 0.12, 0.12, 0.12, 0.12], "Chrome", n=8)
    lathe(m, [(0.1, 0.9), (0.16, 0.92), (0.16, 1.04), (0.0, 1.06)], 8, "Chrome", origin=(0.66, 0, 0))
    cols = [box_pts((-0.1, 0, 0.11), (0.66, 1.96, 0.2)),
            [(x, y, z) for x in (-0.3, 0.8) for y in (-0.15, 0.15) for z in (0.2, 1.5)]]
    for s, capslot in ((-1, "HotCap"), (1, "ColdCap")):
        y = s * 0.68
        lathe(m, [(0.19, 0.2), (0.13, 0.3), (0.12, 0.7), (0.22, 0.78), (0.22, 0.9), (0.0, 0.92)], 8, "Chrome",
              origin=(-0.1, y, 0), turn=22.5)
        for rz in (0, 90):
            rbox(m, (-0.1, y, 0.92), (0.66, 0.12, 0.12), "Chrome", rz=rz + 20, chamfer=0.03)
        lathe(m, [(0.14, 0.9), (0.15, 1.0), (0.1, 1.08), (0.0, 1.1)], 8, capslot, origin=(-0.1, y, 0), turn=22.5)
        cols.append([(x, y + dy, z) for x in (-0.4, 0.2) for dy in (-0.3, 0.3) for z in (0.2, 1.08)])
    return [fin(m)] + collision_hulls("SM_Giant_BathTap", cols)


# ---- soap ----------------------------------------------------------------------------------------------------------
def build_soap():
    m = Mesh("SM_Giant_SoapBar", ["Soap", "Foam"], seed=231)
    o = Outline(1.5, 1.0, r=0.36, seg=2, step=0.6)
    levels = [(0.1, 0.0), (0.0, 0.1), (0.0, 0.3), (0.09, 0.43), (0.28, 0.48)]
    rings = [add_ring(m, o.ring(i, z, m.rnd, 0.01)) for i, z in levels]
    cap(m, rings[0], "Soap", up=False)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Soap")
    cap(m, rings[-1], "Soap")
    foam = [((0.2, 0.08, 0.47), 0.21), ((0.42, -0.1, 0.46), 0.16), ((0.02, -0.12, 0.47), 0.15),
            ((0.36, 0.22, 0.45), 0.13), ((0.22, -0.02, 0.64), 0.13),
            ((-0.24, 0.18, 0.47), 0.09),
            ((0.66, -0.44, 0.0), 0.13), ((0.82, -0.26, 0.0), 0.09), ((0.47, -0.58, 0.0), 0.08)]
    for k, (c, r) in enumerate(foam):                   # soft round bubbles, sunk into the bar or the floor
        sphere(m, c, r, "Foam", n=8, lat=(-35, 10, 50, 90) if c[2] > 0 else (0, 40, 70, 90), turn=k * 17)
    return [fin(m), collision_box("SM_Giant_SoapBar", (1.46, 0.96, 0.46), (0, 0, 0.23))]


# ---- paint pot -----------------------------------------------------------------------------------------------------
def build_paint_pot():
    m = Mesh("SM_Giant_PaintPot", ["Pot", "Paint", "Label"], seed=241)
    prof = [(0.53, 0.0), (0.57, 0.04), (0.57, 0.1), (0.55, 0.13), (0.55, 0.3), (0.55, 0.52), (0.55, 0.64),
            (0.55, 0.9), (0.55, 1.08), (0.59, 1.12), (0.59, 1.18), (0.53, 1.2), (0.53, 1.1), (0.0, 1.1)]
    bands = ["Pot", "Pot", "Pot", "Pot", "Label", "Paint", "Label", "Pot", "Pot", "Pot", "Pot", "Pot", "Paint"]
    loops = lathe(m, prof, 14, bands, jitter=0.006)
    for ang, length, seed_r in ((-38, 1.0, 0.11), (-5, 0.55, 0.09)):
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0))
        zs = [1.21, 1.14, 1.02, 1.02 - 0.4 * length, 1.02 - 0.62 * length, 1.02 - 0.75 * length]
        rs = [0.52, 0.6, 0.585, 0.585, 0.59, 0.58]
        pts = [d * r + Vector((0, 0, z)) for r, z in zip(rs, zs)]
        limb(m, pts, [0.06, 0.075, 0.07, 0.065, seed_r, 0.03], "Paint", n=6)
    for s in (-1, 1):                                    # handle ears and the wire handle leaning back
        rbox(m, (0, s * 0.58, 1.0), (0.14, 0.06, 0.16), "Pot", chamfer=0.02)
    D = Vector((-0.72, 0, 0.7)).normalized()
    c = Vector((0, 0, 1.0))
    arc = [c + (Vector((0, -1, 0)) * math.cos(t) + D * math.sin(t)) * 0.62
           for t in [math.pi * i / 10 for i in range(11)]]
    limb(m, arc, [0.04] * len(arc), "Pot", n=6)
    cols = [vpos([loops[1], loops[10]])]
    return [fin(m)] + collision_hulls("SM_Giant_PaintPot", cols)


# ---- tile floor ----------------------------------------------------------------------------------------------------
def build_tiles():
    m = Mesh("SM_Giant_TileFloor", ["Tile", "Grout"], seed=251)
    S = 4.0
    rbox(m, (0, 0, -0.07), (S, S, 0.06), "Grout")
    t = S / TILE_N
    for i in range(TILE_N):
        for j in range(TILE_N):
            cx, cy = -S / 2 + t * (i + 0.5), -S / 2 + t * (j + 0.5)
            dz = m.rnd.uniform(-0.006, 0.0)
            chamfer_box(m, (cx, cy, -0.035 + dz), (t - TILE_GAP, t - TILE_GAP, 0.07), 0.025, "Tile")
    return [fin(m), collision_box("SM_Giant_TileFloor", (S, S, 0.1), (0, 0, -0.05))]


# ---- toybox --------------------------------------------------------------------------------------------------------
def build_toybox():
    m = Mesh("SM_Giant_Toybox", ["Box", "Trim", "Inside", "Lid"], seed=261)
    o = Outline(TB_L, TB_D, r=0.15, seg=1, step=20.0)
    T, fl = TB_T, 0.35
    rings = [add_ring(m, o.ring(i, z, m.rnd, 0.01)) for i, z in ((0.0, 0.0), (0.0, TB_H), (T, TB_H), (T, fl))]
    cap(m, rings[0], "Box", up=False)
    for (a, b), sl in zip(zip(rings, rings[1:]), ("Box", "Trim", "Inside")):
        bridge(m, a, b, sl)
    cap(m, rings[-1], "Inside")
    rbox(m, (0, 0, 0.18), (TB_L + 0.3, TB_D + 0.3, 0.36), "Trim", chamfer=0.07)            # plinth
    for sy in (-1, 1):                                                                     # top band
        rbox(m, (0, sy * (TB_D / 2 - 0.07), TB_H - 0.16), (TB_L + 0.16, 0.32, 0.34), "Trim", chamfer=0.05)
    for sx in (-1, 1):
        rbox(m, (sx * (TB_L / 2 - 0.07), 0, TB_H - 0.16), (0.32, TB_D + 0.16, 0.34), "Trim", chamfer=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(m, (sx * (TB_L / 2 - 0.1), sy * (TB_D / 2 - 0.1), TB_H / 2 + 0.05), (0.42, 0.42, TB_H + 0.1), "Trim",
                 chamfer=0.07)
    zc = (0.36 + TB_H - 0.35) / 2
    plate(m, star(5, 0.95, 0.42), (TB_L / 2, 0, zc), (1, 0, 0), (0, 0, 1), -0.02, 0.07, "Trim")
    for sy in (-1, 1):                                                                     # star, disc, star
        n = (0, sy, 0)
        plate(m, star(5, 0.72, 0.32, 100), (-1.75 * sy, sy * TB_D / 2, zc), n, (0, 0, 1), -0.02, 0.07, "Trim")
        plate(m, circle(12, 0.6), (0, sy * TB_D / 2, zc), n, (0, 0, 1), -0.02, 0.07, "Lid")
        plate(m, star(5, 0.72, 0.32, 80), (1.75 * sy, sy * TB_D / 2, zc), n, (0, 0, 1), -0.02, 0.07, "Trim")
    # lid, built closed with its hinge edge at the origin, then swung open about the back top edge
    mark = _mark(m)
    LL, LD, LT = TB_L + 0.3, TB_D + 0.3, 0.32
    rbox(m, (LL / 2, 0, LT / 2), (LL, LD, LT), "Lid", chamfer=0.06, side_slot="Trim")
    plate(m, star(5, 1.1, 0.48, 0), (LL / 2, 0, 0), (0, 0, -1), (1, 0, 0), -0.02, 0.06, "Trim")
    plate(m, star(5, 1.1, 0.48, 0), (LL / 2, 0, LT), (0, 0, 1), (1, 0, 0), -0.02, 0.06, "Trim")
    hinge = (-TB_L / 2 - 0.15, 0, TB_H)
    _place(m, mark, hinge, ry=-TB_LID_OPEN)
    lid = box_pts((LL / 2, 0, LT / 2), (LL - 0.1, LD - 0.1, LT - 0.04))
    R = _rot(ry=-TB_LID_OPEN)
    lid = [tuple(R @ Vector(p) + Vector(hinge)) for p in lid]
    hl, hw = TB_L / 2, TB_D / 2
    cols = [box_pts((0, 0, fl / 2), (TB_L, TB_D, fl)),
            box_pts((hl - T / 2, 0, TB_H / 2), (T, TB_D, TB_H)), box_pts((-hl + T / 2, 0, TB_H / 2), (T, TB_D, TB_H)),
            box_pts((0, hw - T / 2, TB_H / 2), (TB_L, T, TB_H)), box_pts((0, -hw + T / 2, TB_H / 2), (TB_L, T, TB_H)),
            lid]
    return [fin(m)] + collision_hulls("SM_Giant_Toybox", cols)


# ---- arch block ----------------------------------------------------------------------------------------------------
def build_arch():
    m = Mesh("SM_Giant_BlockArch", ["Block", "Edge"], seed=271)
    W, H, A, spring, D = 3.0, 1.5, 0.8, 0.2, 1.2
    c = 0.14
    arc = [(A * math.cos(math.radians(180 - 180 * i / 8)), spring + A * math.sin(math.radians(180 - 180 * i / 8)))
           for i in range(9)]
    prof = [(-W / 2 + c, 0.0), (-A, 0.0)] + arc + [(A, 0.0), (W / 2 - c, 0.0), (W / 2, c), (W / 2, H - c),
                                                    (W / 2 - c, H), (-W / 2 + c, H), (-W / 2, H - c), (-W / 2, c)]
    prof = ccw(prof)
    seg = []                                             # red faces, bare wood on the chamfers and the tunnel
    for i, (x0, z0) in enumerate(prof):
        x1, z1 = prof[(i + 1) % len(prof)]
        on_arc = all(abs(math.hypot(x, z - spring) - A) < 0.01 and z >= spring - 0.01 for x, z in ((x0, z0), (x1, z1)))
        chamf = abs(x1 - x0) > 1e-4 and abs(z1 - z0) > 1e-4 and math.hypot(x1 - x0, z1 - z0) < 0.25
        seg.append("Edge" if on_arc or chamf else "Block")
    r0, r1 = extrude(m, prof, seg, -D / 2, D / 2, "Block", axis="y")
    # raised painted rims on both faces, following the arch
    for s in (-1, 1):
        inner = [(x * 1.0, z) for x, z in arc]
        band = [(-A - 0.18, 0.0), (-A, 0.0)] + inner + [(A, 0.0), (A + 0.18, 0.0)] + \
               [((A + 0.18) * math.cos(math.radians(180 * i / 8)),
                 spring + (A + 0.18) * math.sin(math.radians(180 * i / 8))) for i in range(9)]
        band = ccw(band)
        plate(m, band, (0, s * D / 2, 0), (0, s, 0), (0, 0, 1), -0.01, 0.05, "Edge")
    cols = [[(x, y, z) for x in (-W / 2 + 0.02, -A) for y in (-D / 2, D / 2) for z in (0.0, H - 0.01)],
            [(x, y, z) for x in (A, W / 2 - 0.02) for y in (-D / 2, D / 2) for z in (0.0, H - 0.01)]]
    segs = [(0, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 8)]
    for a, b in segs:
        pts = []
        for x, z in arc[a:b + 1]:
            for y in (-D / 2, D / 2):
                pts += [(x, y, z), (x, y, H - 0.01)]
        cols.append(pts)
    return [fin(m)] + collision_hulls("SM_Giant_BlockArch", cols)


# ---- bathtub -------------------------------------------------------------------------------------------------------
def build_bathtub():
    m = Mesh("SM_Giant_Bathtub", ["Outer", "Enamel", "Feet", "Plug"], seed=281)
    o = Outline(TUB_W, TUB_D, r=TUB_R, seg=3, step=1.7)
    levels = [(1.7, 0.0, "Outer"), (0.9, 0.6, "Outer"), (0.4, 1.9, "Outer"), (0.15, 3.5, "Outer"), (0.0, 5.1, "Enamel"),
              (0.05, 5.6, "Enamel"), (0.35, 5.85, "Enamel"), (0.95, 5.85, "Enamel"), (1.2, 5.55, "Enamel"),
              (1.6, 4.1, "Enamel"), (2.3, 1.0, "Enamel"), (2.9, 0.45, "Enamel")]
    rings = [add_ring(m, o.ring(i, z + TUB_LIFT, m.rnd, 0.03 if 0 < k < 6 else 0.0))
             for k, (i, z, _) in enumerate(levels)]
    cap(m, rings[0], "Outer", up=False)
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], levels[k][2])
    cap(m, rings[-1], "Enamel")
    # claw feet
    fx, fy, feet = TUB_W / 2 - 3.6, TUB_D / 2 - 2.6, []
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * fx, sy * fy, 0)
            lathe(m, [(0.7, 0.0), (0.9, 0.22), (0.8, 0.55), (0.45, 1.0), (0.5, 1.5), (0.9, 2.0), (0.0, 2.15)],
                  8, "Feet", origin=c, jitter=0.04)
            out = Vector((sx * 0.7, sy * 0.5, 0)).normalized()
            side = Vector((-out.y, out.x, 0))
            for k in (-1, 0, 1):
                tc = Vector(c) + out * (0.8 - 0.1 * abs(k)) + side * (k * 0.42) + Vector((0, 0, 0.2))
                hull(m, blob(m.rnd, tc, (0.32, 0.22, 0.22), n=9, rough=0.08, zmin=0.0), "Feet")
            feet.append([(c[0] + dx, c[1] + dy, z) for dx in (-0.8, 0.8) for dy in (-0.8, 0.8) for z in (0.0, 2.0)])
    z0 = TUB_LIFT + 0.45
    lathe(m, [(0.45, z0 - 0.05), (0.45, z0 + 0.07), (0.38, z0 + 0.11), (0.0, z0 + 0.11)], 10, "Plug",
          origin=(TUB_W / 2 - 4.2, 0, 0))
    # overflow disc on the inner end wall
    lathe(m, [(0.35, -0.05), (0.35, 0.06), (0.28, 0.1), (0.0, 0.1)], 10, "Plug",
          origin=(TUB_W / 2 - 1.62, 0, TUB_LIFT + 4.1), axis=(-1, 0, -0.27))
    n = len(rings[0])
    cols = [vpos([rings[0], rings[-1]])] + feet
    k = 12
    for s in range(k):
        i0, i1 = s * n // k, (s + 1) * n // k
        idx = [i % n for i in range(i0, i1 + 1)]
        cols.append([tuple(rings[r][i].co) for r in (1, 2, 3, 4, 6, 7, 9, 10, 11) for i in idx])
    return [fin(m)] + collision_hulls("SM_Giant_Bathtub", cols)


ASSETS = [
    Asset("SM_Giant_DeskTop", build_desk, {"Wood": mi("PropWoodLight"), "Edge": mi("PropWoodMid"),
                                           "Inkwell": mi("PropBrass"), "Ink": mi("PropBlack")}),
    Asset("SM_Giant_Pencil", build_pencil,
          {"Body": mi("PropYellow"), "Wood": mi("PropWoodLight"), "Lead": mi("PropBlack"), "Ferrule": mi("PropMetal"),
           "Eraser": mi("PropPink")}),
    Asset("SM_Giant_Ruler", build_ruler, {"Body": mi("PropTrimWhite"), "Tick": mi("PropBlack")}),
    Asset("SM_Giant_Eraser", build_eraser, {"Pink": mi("PropPink"), "Blue": mi("PropBlue")}),
    Asset("SM_Giant_BookStack", build_books,
          {"BookA": mi("PropRed"), "BookB": mi("PropBlue"), "BookC": mi("PropGreen"), "Pages": mi("PropCanvas")}),
    Asset("SM_Giant_Crayon", build_crayon, {"Wax": mi("PropPurple"), "Wrapper": mi("PropWhite")}),
    Asset("SM_Giant_YarnBall", build_yarn, {"Yarn": mi("PropMushroomRed"), "Strand": mi("PropPink")}),
    Asset("SM_Giant_Spool", build_spool, {"End": mi("PropWoodLight"), "Thread": mi("PropBlue")}),
    Asset("SM_Giant_Button", build_button, {"Button": mi("PropRed"), "Rim": mi("PropOrange")}),
    Asset("SM_Giant_Thimble", build_thimble, {"Metal": mi("PropMetal"), "Band": mi("PropBrass")}),
    Asset("SM_Giant_ToyBlock", build_toy_block,
          {"Block": mi("PropBlue"), "Letter": mi("PropYellow"), "Edge": mi("PropWoodLight")}),
    Asset("SM_Giant_RubberDuck", build_duck, {"Body": mi("PropYellow"), "Beak": mi("PropOrange"), "Eye": mi("PropBlack")}),
    Asset("SM_Giant_BathTap", build_taps, {"Chrome": mi("PropMetal"), "HotCap": mi("PropRed"), "ColdCap": mi("PropBlue")}),
    Asset("SM_Giant_SoapBar", build_soap, {"Soap": mi("PropPink"), "Foam": mi("PropWhite")}),
    Asset("SM_Giant_PaintPot", build_paint_pot, {"Pot": mi("PropMetal"), "Paint": mi("PropBlue"), "Label": mi("PropWhite")}),
    Asset("SM_Giant_TileFloor", build_tiles, {"Tile": mi("PropPlasterWhite"), "Grout": mi("PropStoneLight")}),
    Asset("SM_Giant_Toybox", build_toybox,
          {"Box": mi("PropRed"), "Trim": mi("PropYellow"), "Inside": mi("PropWoodLight"), "Lid": mi("PropBlue")}),
    Asset("SM_Giant_BlockArch", build_arch, {"Block": mi("PropRed"), "Edge": mi("PropWoodLight")}),
    Asset("SM_Giant_Bathtub", build_bathtub,
          {"Outer": mi("PropTeal"), "Enamel": mi("PropPlasterWhite"), "Feet": mi("PropBrass"), "Plug": mi("PropMetal")}),
]
