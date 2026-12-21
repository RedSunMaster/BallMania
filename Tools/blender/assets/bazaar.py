"""Shade Parade: a desert bazaar square at noon with parasols gliding overhead on cables (docs/minigames/shade-parade.md).

Only the pieces the general prop library does not cover. Use these library meshes for the rest:
  * the spec's SM_Bazaar_Stall -> SM_Desert_Stall (2.8 x 3.6 x 2.85 m, actor scale about 1.2), SM_Street_Awning_Stall
  * the spec's SM_Bazaar_Rug   -> SM_Desert_Rug_Flat (2 x 3.2 m, scale 1), SM_Desert_Rug_Rolled
  * pots, crates, palms        -> SM_Desert_Pot_A/B, SM_Gear_*, SM_Beach_Palm_A/B/C

Playing pieces (a ball touches them: collide with the visual mesh, see COMPLEX):
  * SM_Bazaar_Floor        square of flagstones, 46 x 46 m, 1 m thick. The top is ONE flat plane at z 0: stones and
                           grout lines are flush faces in their own slots (no bevels, nothing to disturb a ball).
                           Origin at the centre of the top. A UCX box is exported too (the spec's "one flat box").
  * SM_Bazaar_Planter      round 12-sided stone tub, 2 m across, 0.6 m high, filled to the brim with a low mound of
                           soil (a ball thrown onto it rolls off). The only obstacle. Origin at the centre of the foot.
                           The mast stands in its middle. A UCX 12-sided hull is exported too.
Scenery and effects (no collision):
  * SM_Bazaar_PlanterPalm  the planter's plants: a small palm leaning out to +X and a spiky agave on the other side,
                           leaving the middle free for the mast. ~3.3 x 2.8 m, top at 3.0 m. SAME origin as the planter (place
                           both at the same transform); nothing of it blocks.
  * SM_Bazaar_Shade        the painted shadow: flat disc, radius 4.5 m, top at z +0.01 with a rim skirt down to
                           z -0.01 (2 cm thick, no underside). Origin at the centre: place it 1 cm above the floor.
                           Slots: Shade (the blue), Rim (the outer ring, 4.24 to 4.5 m: turn it red before a fold),
                           Ring (the 3 m ring), Eye (the bullseye: the ring whose OUTER edge is 1.5 m, and the dot:
                           swap to gold at 61 s).
  * SM_Bazaar_Parasol      hanging parasol: canopy 9 m across (rib tips at 4.5 m), eight panels alternating CanvasA
                           and CanvasB, scalloped edge with a valance in the other colour, 1.2 m deep. Origin at the
                           TROLLEY, on the cable: the wheel rides on top of the cable (up to z +0.37, rolling along X)
                           and everything else hangs below: canopy apex z -0.9, rim z -2.1, pole end z -3.0.
                           With the cable at the mast pulley (8.7 m) the rim is 6.6 m over the floor.
  * SM_Bazaar_Mast         pole 9 m tall, 0.3 m across, iron bands, a cross-tree and a flat iron pulley wheel
                           (0.8 m across) at z 8.6 to 8.8: run the cables at z 8.7. Origin at the foot.
  * SM_Bazaar_Cable        unit cable: 1 m along +X from the origin at one end, 4 cm thick, six sides. Scale X.
  * SM_Bazaar_Devil        dust devil, 5 m tall: a dust skirt 1.6 m across on the ground, a narrow waist, then a
                           twisted funnel of stepped tiers that sways off its axis and widens to about 2 m at the
                           top (hollow), three loose ribbons of dust round it and a few flying chunks. Spin it about
                           Z. Origin at the foot.
  * SM_Bazaar_Star         leader star: five points, 0.4 m across, 0.08 m thick at the middle, standing in the XZ
                           plane (one point up) so a spin about Z shows it. Origin at its centre.
  * SM_Bazaar_Crown        the shade leader's crown (21 December 2026, replaces the floating star on the ball): a
                           ten-sided gold band 0.3 m across, five points up to 0.17 m, hollow. Origin at the centre of
                           its foot: sit it on the ball's HatPivot.
  * SM_Bazaar_Dizzy        three small pale four-point stars on a 0.32 m circle, flat in XY, for a ball a devil threw
                           (no points while dizzy). Spin it about Z. Origin at the centre.
  * SM_Bazaar_Arcade       arched wall section along Y: 4 m long, 6 m high, 0.8 m thick (plinth and beam ends reach
                           x +0.8), pale plaster with a dark blind arch facing +X, a stepped parapet whose half
                           merlons at each end pair up with the next section. Tiles every 4 m along Y. Origin at the
                           foot, centre. Stands outside the invisible walls.
"""
import math
from kit_lib import *
from props_palette import mi
from magma import hull, blob
from dock import beam
from graveyard import limb

# New material instances (name without MI_Kit_): (linear colour, variation, glow strength, roughness[, glow colour]).
# Read as text by the importer: keep these plain literals.
EXTRA_COLOURS = {
    "BazaarStone": ((0.86, 0.74, 0.56), 0.12, 0.0, 1.0),
    "BazaarShade": ((0.12, 0.16, 0.38), 0.03, 0.0, 1.0),
    "BazaarShadeRing": ((0.4, 0.55, 0.9), 0.0, 0.3, 1.0, (0.4, 0.55, 0.9)),
    "BazaarCanvas": ((1.0, 0.55, 0.08), 0.06, 0.0, 1.0),
    "BazaarDust": ((0.7, 0.45, 0.2), 0.25, 0.0, 1.0),
}
VARIATION_SCALE = {"BazaarStone": 250}

# TUNE
FLOOR_SIZE = 46.0       # square side, m (the invisible walls stand at 44)
FLOOR_THICK = 1.0
FLOOR_ROW = 2.9         # average depth of a course of flagstones, m
FLOOR_STONE = 3.7       # average length of a flagstone, m
GROUT_W = 0.09          # grout line width, m
SHADE_R = 4.5           # shadow radius, m (ShadeRadius 450)
SHADE_RING = 3.0        # middle ring radius
SHADE_BULL = 1.5        # bullseye radius (BullseyeRadius 150): the gold ring's outer edge
SHADE_LINE = 0.2        # ring line width
SHADE_RIM = 0.26        # rim line width
SHADE_DOT = 0.4         # bullseye dot radius
SHADE_T = 0.02          # thickness
SHADE_SEGS = 48
PARASOL_R = 4.5         # canopy radius at the rib tips
PARASOL_DEPTH = 1.2     # apex to rim
PARASOL_APEX = -0.9     # canopy apex below the trolley origin
PARASOL_SCALLOP = 0.07  # how far the edge pulls in between ribs (fraction of the chord radius)
MAST_H = 9.0
MAST_R = 0.15
TUB_R = 1.0             # planter radius (12-gon corner radius)
TUB_H = 0.6
CABLE_R = 0.02
DEVIL_H = 5.0
DEVIL_SKIRT = 0.8       # radius of the dust skirt on the ground
DEVIL_WAIST = 0.2       # funnel radius at the waist
DEVIL_FLARE = 0.72      # extra radius at the top
DEVIL_SIDES = 7
DEVIL_TIERS = 7
DEVIL_TWIST = 24.0      # degrees each ring is turned from the one below
DEVIL_SWAY = 0.2        # how far the funnel wanders off its axis, m
STAR_R = 0.2
STAR_T = 0.08
ARC_LEN, ARC_H, ARC_T = 4.0, 6.0, 0.8      # arcade section length (Y), height, thickness (X)
ARCH_HW, ARCH_SPRING = 1.15, 2.1            # arch half width and height where the curve starts


# ---- helpers -------------------------------------------------------------------------------------------------------
def circ(r, z, n, rot=0.0, centre=(0.0, 0.0)):
    return [(centre[0] + r * math.cos(math.radians(rot) + 2 * math.pi * i / n),
             centre[1] + r * math.sin(math.radians(rot) + 2 * math.pi * i / n), z) for i in range(n)]


def spin(m, centre, axis, levels, n, slot, turn=0.0):
    """Closed round body about any axis from levels = [(distance along the axis, radius)] (wheels, bands, caps)."""
    c, ax = Vector(centre), Vector(axis).normalized()
    u = ax.orthogonal().normalized()
    v = ax.cross(u)
    loops = [add_ring(m, [c + ax * o + (u * math.cos(math.radians(turn) + 2 * math.pi * i / n) +
                                        v * math.sin(math.radians(turn) + 2 * math.pi * i / n)) * r for i in range(n)])
             for o, r in levels]
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


def box(m, lo, hi, slot):
    """Plain axis-aligned box from corner to corner."""
    v = [m.bm.verts.new((x, y, z)) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        m.face([v[i] for i in f], slot)


def extrude_x(m, prof, x0, x1, slot, edge_slots=None):
    """Extrude a (y, z) outline along X; edge_slots[i] is the slot of the side made from edge i -> i + 1."""
    a = add_ring(m, [(x0, y, z) for y, z in prof])
    b = add_ring(m, [(x1, y, z) for y, z in prof])
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        m.face((a[i], a[j], b[j], b[i]), edge_slots[i] if edge_slots else slot)
    cap(m, a, slot, fill=True)
    cap(m, b, slot, fill=True)


def splits(rnd, total, avg, var):
    """Cut `total` (centred on 0) into about total / avg uneven parts; returns the boundaries."""
    n = max(2, round(total / avg))
    w = [1 + rnd.uniform(-var, var) for _ in range(n)]
    s, acc, out = sum(w), -total / 2, [-total / 2]
    for x in w:
        acc += x * total / s
        out.append(acc)
    out[-1] = total / 2
    return out


# ---- the square ----------------------------------------------------------------------------------------------------
def build_floor():
    """Every top face lies in z = 0 and is wound to face up (recalc is off: the faces are separate flat islands)."""
    m = Mesh("SM_Bazaar_Floor", ["Stone", "Grout"], seed=601)
    rnd, H, g = m.rnd, FLOOR_SIZE / 2, GROUT_W

    def top(pts, slot):
        m.face([m.bm.verts.new((x, y, 0.0)) for x, y in pts], slot)

    ys = splits(rnd, FLOOR_SIZE, FLOOR_ROW, 0.14)
    rows = len(ys) - 1
    for j in range(rows):
        yb = ys[j] + (g / 2 if j > 0 else 0.0)
        yt = ys[j + 1] - (g / 2 if j < rows - 1 else 0.0)
        xs = splits(rnd, FLOOR_SIZE, FLOOR_STONE, 0.32)
        n = len(xs) - 1
        # each joint leans a little and has its own width, so the paving is not a grid
        joints = [None] + [(xs[k] + rnd.uniform(-0.09, 0.09), xs[k] + rnd.uniform(-0.09, 0.09),
                            g * rnd.uniform(0.75, 1.3) / 2) for k in range(1, n)] + [None]
        for k in range(n):
            l, r = joints[k], joints[k + 1]
            lb, lt = (l[0] + l[2], l[1] + l[2]) if l else (-H, -H)
            rb, rt = (r[0] - r[2], r[1] - r[2]) if r else (H, H)
            top([(lb, yb), (rb, yb), (rt, yt), (lt, yt)], "Stone")
            if r:
                top([(r[0] - r[2], yb), (r[0] + r[2], yb), (r[1] + r[2], yt), (r[1] - r[2], yt)], "Grout")
        if j > 0:
            top([(-H, ys[j] - g / 2), (H, ys[j] - g / 2), (H, ys[j] + g / 2), (-H, ys[j] + g / 2)], "Grout")
    # body: a hidden sheet of grout just under the top (covers hairline cracks at T-junctions), sides and bottom
    corners = [(-H, -H), (H, -H), (H, H), (-H, H)]
    m.face([m.bm.verts.new((x, y, -0.02)) for x, y in corners], "Grout")
    up = [m.bm.verts.new((x, y, 0.0)) for x, y in corners]
    dn = [m.bm.verts.new((x, y, -FLOOR_THICK)) for x, y in corners]
    for i in range(4):
        k = (i + 1) % 4
        m.face((dn[i], dn[k], up[k], up[i]), "Stone")
    m.face(dn[::-1], "Stone")
    ob = m.finish(recalc=False)
    col = collision_box("SM_Bazaar_Floor", (FLOOR_SIZE, FLOOR_SIZE, FLOOR_THICK - 0.01), (0, 0, -FLOOR_THICK / 2 - 0.005))
    return [ob, col]


def build_shade():
    """Concentric flat bands, all facing up, plus a 2 cm skirt round the rim."""
    m = Mesh("SM_Bazaar_Shade", ["Shade", "Rim", "Ring", "Eye"], seed=602)
    n, z = SHADE_SEGS, SHADE_T / 2
    bands = [(SHADE_DOT, "Eye"), (SHADE_BULL - SHADE_LINE, "Shade"), (SHADE_BULL, "Eye"),
             (SHADE_RING - SHADE_LINE / 2, "Shade"), (SHADE_RING + SHADE_LINE / 2, "Ring"),
             (SHADE_R - SHADE_RIM, "Shade"), (SHADE_R, "Rim")]
    centre = m.bm.verts.new((0, 0, z))
    prev = None
    for r, slot in bands:
        ring = add_ring(m, circ(r, z, n))
        for i in range(n):
            k = (i + 1) % n
            if prev is None:
                m.face((centre, ring[i], ring[k]), slot)
            else:
                m.face((prev[i], ring[i], ring[k], prev[k]), slot)
        prev = ring
    low = add_ring(m, circ(SHADE_R, -z, n))
    for i in range(n):
        k = (i + 1) % n
        m.face((low[i], low[k], prev[k], prev[i]), "Rim")
    return [m.finish(recalc=False)]


# ---- parasol, mast, cable ------------------------------------------------------------------------------------------
def build_parasol():
    m = Mesh("SM_Bazaar_Parasol", ["CanvasA", "CanvasB", "Wood"], seed=603)
    R, top_z = PARASOL_R, PARASOL_APEX
    chord = math.cos(math.pi / 8)

    def cz(t):
        return top_z - PARASOL_DEPTH * t ** 1.5

    def rib_pt(k, t, dz=0.0):
        a = 2 * math.pi * k / 8
        return (R * t * math.cos(a), R * t * math.sin(a), cz(t) + dz)

    def mid_pt(k, dz=0.0):
        a = 2 * math.pi * (k + 0.5) / 8
        r = R * chord * (1 - PARASOL_SCALLOP)
        return (r * math.cos(a), r * math.sin(a), cz(1.0) + 0.14 + dz)

    T = 0.05                                                 # canvas thickness
    for side, dz in ((1, 0.0), (-1, -T)):
        apex = m.bm.verts.new((0, 0, top_z + dz))
        r1 = add_ring(m, [rib_pt(k, 0.36, dz) for k in range(8)])
        r2 = add_ring(m, [rib_pt(k, 0.72, dz) for k in range(8)])
        rim = add_ring(m, [rib_pt(k, 1.0, dz) for k in range(8)])
        mid = add_ring(m, [mid_pt(k, dz) for k in range(8)])
        if side == 1:
            top_rim, top_mid = rim, mid
        for k in range(8):
            j, sl = (k + 1) % 8, "CanvasA" if k % 2 == 0 else "CanvasB"
            faces = [(apex, r1[k], r1[j]), (r1[k], r2[k], r2[j], r1[j]), (r2[k], rim[k], mid[k]),
                     (r2[k], mid[k], r2[j]), (r2[j], mid[k], rim[j])]
            for f in faces:
                m.face(f if side == 1 else f[::-1], sl)
    for k in range(8):                                       # the canvas edge
        j, sl = (k + 1) % 8, "CanvasA" if k % 2 == 0 else "CanvasB"
        m.face((top_rim[k], rim[k], mid[k], top_mid[k]), sl)
        m.face((top_mid[k], mid[k], rim[j], top_rim[j]), sl)
    # valance: a scallop hanging under each half edge, in the other colour
    for k in range(8):
        sl = "CanvasB" if k % 2 == 0 else "CanvasA"
        for p, q in ((Vector(rib_pt(k, 1.0)), Vector(mid_pt(k))), (Vector(mid_pt(k)), Vector(rib_pt(k + 1, 1.0)))):
            out = Vector((p.x + q.x, p.y + q.y, 0)).normalized() * 0.02
            a, b = p.lerp(q, 0.04), p.lerp(q, 0.96)
            pts = []
            for u, drop in ((0.0, 0.04), (0.28, 0.36), (0.72, 0.36), (1.0, 0.04)):
                c = a.lerp(b, u) - Vector((0, 0, drop))
                pts += [tuple(c + out), tuple(c - out)]
            hull(m, pts, sl)
    # frame: hub cap, ribs under the canvas, stretchers up from the pole
    spin(m, (0, 0, top_z - 0.1), (0, 0, 1), [(0.0, 0.3), (0.16, 0.26), (0.3, 0.1), (0.42, 0.12), (0.5, 0.0)], 8, "Wood")
    for k in range(8):
        limb(m, [rib_pt(k, 0.03, -0.12), rib_pt(k, 0.5, -0.1), rib_pt(k, 0.985, -0.09)], [0.04, 0.035, 0.03], "Wood", n=4)
        beam(m, (0, 0, top_z - 1.55), rib_pt(k, 0.5, -0.1), 0.028, "Wood", n=4)
    # pole from the trolley down through the canopy, with a runner ring and a knob at the end
    beam(m, (0, 0, -0.3), (0, 0, top_z - 2.0), 0.065, "Wood", n=6)
    spin(m, (0, 0, top_z - 1.65), (0, 0, 1), [(0.0, 0.1), (0.05, 0.13), (0.17, 0.13), (0.22, 0.09)], 6, "Wood")
    spin(m, (0, 0, top_z - 2.1), (0, 0, 1), [(0.0, 0.0), (0.05, 0.1), (0.14, 0.11), (0.2, 0.065)], 6, "Wood")
    # trolley: a grooved wheel riding on the cable (which runs along X through the origin) between two cheeks
    WR = 0.19
    spin(m, (0, 0, WR - 0.01), (0, 1, 0), [(-0.07, WR * 0.7), (-0.06, WR), (-0.02, WR), (0.0, WR * 0.72), (0.02, WR),
                                           (0.06, WR), (0.07, WR * 0.7)], 10, "Wood")
    spin(m, (0, 0, WR - 0.01), (0, 1, 0), [(-0.17, 0.04), (0.17, 0.04)], 6, "Wood")
    for sy in (-1, 1):
        chamfer_box(m, (0, sy * 0.115, 0.0), (0.17, 0.05, 0.72), 0.02, "Wood", jitter=0.004)
    chamfer_box(m, (0, 0, -0.34), (0.22, 0.32, 0.14), 0.03, "Wood", jitter=0.004)
    return [m.finish()]


def build_mast():
    m = Mesh("SM_Bazaar_Mast", ["Wood", "Iron"], seed=604)
    r, top = MAST_R, MAST_H - 0.45
    limb(m, [(0, 0, 0), (0.015, 0.01, 2.8), (-0.012, 0.015, 5.8), (0, 0, top)], [r * 1.05, r, r * 0.95, r * 0.88],
         "Wood", n=8)
    for z, k in ((0.72, 1.06), (3.1, 1.0), (6.0, 0.96), (top - 0.25, 0.9)):       # iron bands
        spin(m, (0, 0, z), (0, 0, 1), [(0.0, r * k + 0.01), (0.02, r * k + 0.03), (0.12, r * k + 0.03),
                                       (0.14, r * k + 0.01)], 8, "Iron")
    # cross-tree with two iron braces up to the pulley
    zc = top - 0.75
    chamfer_box(m, (0, 0, zc), (0.14, 1.3, 0.13), 0.03, "Wood", jitter=0.006)
    for sy in (-1, 1):
        beam(m, (0, sy * 0.58, zc + 0.05), (0, sy * 0.1, top + 0.02), 0.022, "Iron", n=4)
        spin(m, (0, sy * 0.66, zc), (0, 1, 0), [(-0.03, 0.09), (0.03, 0.09)], 6, "Iron")
    # the pulley: a flat grooved wheel the cables turn round, on an iron spindle with a finial
    spin(m, (0, 0, top), (0, 0, 1), [(0.0, r), (0.04, 0.2), (0.1, 0.2), (0.1, 0.36), (0.14, 0.4), (0.19, 0.29),
                                     (0.24, 0.4), (0.28, 0.36), (0.28, 0.14), (0.36, 0.06), (0.4, 0.09), (0.45, 0.0)],
         8, "Iron")
    return [m.finish()]


def build_cable():
    m = Mesh("SM_Bazaar_Cable", ["Rope"], seed=605)
    spin(m, (0, 0, 0), (1, 0, 0), [(0.0, CABLE_R), (1.0, CABLE_R)], 6, "Rope")
    return [m.finish()]


# ---- planter -------------------------------------------------------------------------------------------------------
TUB_SIDES = 12
TUB_PROFILE = [(0.9, 0.0), (0.965, 0.07), (0.955, 0.4), (1.0, 0.43), (1.0, 0.6)]     # (radius as a fraction of TUB_R, z in m for a 0.6 m tub)


def build_planter():
    """The tub alone: this is what blocks a ball."""
    m = Mesh("SM_Bazaar_Planter", ["Stone", "Soil"], seed=606)
    n = TUB_SIDES
    loops = [add_ring(m, circ(TUB_R * r, TUB_H / 0.6 * z, n, rot=0)) for r, z in TUB_PROFILE]
    cap(m, loops[0], "Stone", up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Stone")
    lip = add_ring(m, circ(TUB_R * 0.86, TUB_H, n, rot=0))
    bridge(m, loops[-1], lip, "Stone")
    mound = add_ring(m, circ(TUB_R * 0.5, TUB_H + 0.05, n, rot=0))
    bridge(m, lip, mound, "Soil")
    tip = m.bm.verts.new((0, 0, TUB_H + 0.07))
    for i in range(n):
        m.face((mound[i], mound[(i + 1) % n], tip), "Soil")
    for v in m.bm.verts:                       # a hand-made wobble, small enough to keep the 2 m footprint
        if 0.01 < v.co.z < TUB_H - 0.01:
            v.co.x += m.rnd.uniform(-0.008, 0.008)
            v.co.y += m.rnd.uniform(-0.008, 0.008)
    ob = m.finish()
    col = collision_hulls("SM_Bazaar_Planter", [circ(TUB_R * 0.98, 0.0, n, rot=0) + circ(TUB_R * 0.98, TUB_H - 0.01, n, rot=0)])
    return [ob] + col


def build_planter_palm():
    m = Mesh("SM_Bazaar_PlanterPalm", ["Leaf", "Trunk"], seed=607)
    rnd = m.rnd
    base = Vector((0.46, 0.1, TUB_H - 0.02))

    def spine(t):
        return base + Vector((0.55 * t * t, 0.12 * t, 1.95 * t))

    steps = 5
    for s in range(steps):                                  # trunk: stacked flared segments
        p0, p1 = spine(s / steps), spine((s + 1) / steps)
        r = 0.16 - 0.06 * s / steps
        a = add_ring(m, circ(r * 0.8, p0.z, 6, rot=30 * s, centre=(p0.x, p0.y)))
        b = add_ring(m, circ(r * 1.1, p1.z, 6, rot=30 * s, centre=(p1.x, p1.y)))
        cap(m, a, "Trunk", up=False)
        bridge(m, a, b, "Trunk")
        cap(m, b, "Trunk")
    top = spine(1.0)
    hull(m, blob(rnd, top + Vector((0, 0, 0.02)), (0.16, 0.16, 0.14), n=10, rough=0.08), "Trunk")
    for i in range(7):                                      # fronds: a solid drooping blade each
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.15, 0.15)
        d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        length = rnd.uniform(1.25, 1.6)
        rows = []
        for t, half, lift in ((0.0, 0.06, 0.06), (0.28, 0.3, 0.36), (0.62, 0.27, 0.22), (0.86, 0.16, -0.1),
                              (1.0, 0.015, -0.42)):
            c = top + d * (length * t) + Vector((0, 0, lift))
            rows.append(add_ring(m, [c + side * half, c + Vector((0, 0, 0.07)), c - side * half,
                                     c - Vector((0, 0, 0.03))]))
        for k in range(len(rows) - 1):
            bridge(m, rows[k], rows[k + 1], "Leaf")
        cap(m, rows[0], "Leaf", up=True)
        cap(m, rows[-1], "Leaf", up=False)
    # agave on the other side of the mast: a fan of thick pointed leaves
    c = Vector((-0.48, -0.16, TUB_H))
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.2, 0.2)
        d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        length, rise = rnd.uniform(0.42, 0.58), rnd.uniform(0.3, 0.55)
        tip = c + d * length + Vector((0, 0, rise))
        mid = c + d * (length * 0.45) + Vector((0, 0, rise * 0.42))
        hull(m, [tuple(c + side * 0.06), tuple(c - side * 0.06), tuple(c + Vector((0, 0, 0.08))),
                 tuple(mid + side * 0.1), tuple(mid - side * 0.1), tuple(mid + Vector((0, 0, 0.07))),
                 tuple(mid - Vector((0, 0, 0.03))), tuple(tip)], "Leaf")
    hull(m, [tuple(c + Vector((0.05 * math.cos(k * 2.1), 0.05 * math.sin(k * 2.1), 0))) for k in range(3)] +
         [tuple(c + Vector((0, 0, 0.6)))], "Leaf")
    return [m.finish()]


# ---- dust devil and star -------------------------------------------------------------------------------------------
def devil_radius(t):
    return DEVIL_WAIST + DEVIL_FLARE * t ** 1.3


def devil_centre(t):
    a = 2 * math.pi * 0.85 * t
    off = DEVIL_SWAY * math.sin(math.pi * min(1.0, t * 1.15)) * (0.4 + 0.6 * t)
    return (off * math.cos(a), off * math.sin(a))


def build_devil():
    m = Mesh("SM_Bazaar_Devil", ["Dust"], seed=608)
    rnd, n, H = m.rnd, DEVIL_SIDES, DEVIL_H
    z_waist = 0.55
    rings = []                                              # (radius, z, turn, centre)
    rings.append((DEVIL_SKIRT, 0.0, 0.0, (0, 0)))
    rings.append((DEVIL_SKIRT * 0.93, 0.12, 8.0, (0, 0)))
    rings.append((DEVIL_SKIRT * 0.5, 0.3, 20.0, (0, 0)))
    rings.append((DEVIL_WAIST * 1.05, z_waist, 34.0, (0, 0)))
    turn = 34.0
    for i in range(DEVIL_TIERS):                            # each tier flares up and out, the next starts narrower
        t0, t1 = i / DEVIL_TIERS, (i + 1) / DEVIL_TIERS
        z1 = z_waist + (H - z_waist) * t1
        turn += DEVIL_TWIST
        rings.append((devil_radius(t1) * 1.12, z1, turn, devil_centre(t1)))
        if i < DEVIL_TIERS - 1:
            turn += DEVIL_TWIST * 0.5
            rings.append((devil_radius(t1) * 0.8, z1 - 0.16, turn, devil_centre(t1)))
    # hollow top
    turn += DEVIL_TWIST * 0.5
    rings.append((devil_radius(1.0) * 0.7, H - 0.3, turn, devil_centre(1.0)))
    loops = [add_ring(m, circ(r * (1 + rnd.uniform(-0.04, 0.04)), z, n, rot=tn, centre=c)) for r, z, tn, c in rings]
    cap(m, loops[0], "Dust", up=False)
    for a, b in zip(loops, loops[1:]):                      # triangles, all split the same way: the twist shows
        for j in range(n):
            k = (j + 1) % n
            m.face((a[j], a[k], b[j]), "Dust")
            m.face((a[k], b[k], b[j]), "Dust")
    cx, cy = devil_centre(1.0)
    pit = m.bm.verts.new((cx, cy, H - 0.75))
    for j in range(n):
        m.face((loops[-1][j], loops[-1][(j + 1) % n], pit), "Dust")
    # three loose ribbons of dust winding up round the funnel
    for t, a0, sweep, rise in ((0.2, 20.0, 250.0, 0.55), (0.5, 150.0, 265.0, 0.6), (0.8, 285.0, 240.0, 0.5)):
        zb = z_waist + (H - z_waist) * t
        segs, rows = 9, []
        for s in range(segs + 1):
            u = s / segs
            tt = t + (rise * (u - 0.5)) / (H - z_waist)
            cxy = devil_centre(tt)
            rr = devil_radius(tt) * 1.12 + 0.2 + 0.07 * math.sin(u * math.pi)
            a = math.radians(a0 + sweep * u)
            out = Vector((math.cos(a), math.sin(a), 0))
            c = Vector((cxy[0], cxy[1], zb + rise * (u - 0.5))) + out * rr
            k = max(0.06, math.sin(math.pi * u) ** 0.6)     # tapers to a point at both ends
            up = Vector((0, 0, 1))
            rows.append(add_ring(m, [c + out * 0.06 * k, c + up * 0.19 * k, c - out * 0.04 * k, c - up * 0.19 * k]))
        cap(m, rows[0], "Dust", up=False)
        for x, y in zip(rows, rows[1:]):
            bridge(m, x, y, "Dust")
        cap(m, rows[-1], "Dust")
    # chunks thrown up round the foot
    for i in range(6):
        a = 2 * math.pi * i / 6 + rnd.uniform(-0.4, 0.4)
        r, s = rnd.uniform(0.5, 0.7), rnd.uniform(0.06, 0.1)
        hull(m, blob(rnd, (r * math.cos(a), r * math.sin(a), rnd.uniform(0.3, 0.75)), (s, s, s), n=6, rough=0.3), "Dust")
    return [m.finish()]


def build_star():
    m = Mesh("SM_Bazaar_Star", ["Gold"], seed=609)
    edge = STAR_T * 0.2
    front, back = [], []
    for i in range(10):
        a = math.pi / 2 + math.pi * i / 5
        r = STAR_R if i % 2 == 0 else STAR_R * 0.45
        front.append(m.bm.verts.new((r * math.cos(a), -edge, r * math.sin(a))))
        back.append(m.bm.verts.new((r * math.cos(a), edge, r * math.sin(a))))
    cf, cb = m.bm.verts.new((0, -STAR_T / 2, 0)), m.bm.verts.new((0, STAR_T / 2, 0))
    for i in range(10):
        k = (i + 1) % 10
        m.face((front[i], front[k], cf), "Gold")
        m.face((back[k], back[i], cb), "Gold")
        m.face((front[k], front[i], back[i], back[k]), "Gold")
    return [m.finish()]


CROWN_R, CROWN_WALL, CROWN_LOW, CROWN_HIGH, CROWN_N = 0.15, 0.018, 0.08, 0.17, 10


def build_crown():
    m = Mesh("SM_Bazaar_Crown", ["Gold"], seed=611)
    ro, ri = CROWN_R, CROWN_R - CROWN_WALL
    h = [CROWN_HIGH if k % 2 == 0 else CROWN_LOW for k in range(CROWN_N)]
    ang = [2 * math.pi * k / CROWN_N for k in range(CROWN_N)]
    B = [m.bm.verts.new((ro * math.cos(a), ro * math.sin(a), 0.0)) for a in ang]
    T = [m.bm.verts.new((ro * math.cos(a), ro * math.sin(a), z)) for a, z in zip(ang, h)]
    b = [m.bm.verts.new((ri * math.cos(a), ri * math.sin(a), 0.0)) for a in ang]
    t = [m.bm.verts.new((ri * math.cos(a), ri * math.sin(a), z)) for a, z in zip(ang, h)]
    for k in range(CROWN_N):
        n = (k + 1) % CROWN_N
        m.face((B[k], B[n], T[n], T[k]), "Gold")      # outside
        m.face((b[n], b[k], t[k], t[n]), "Gold")      # inside
        m.face((T[k], T[n], t[n], t[k]), "Gold")      # rim along the points
        m.face((B[n], B[k], b[k], b[n]), "Gold")      # foot
    return [m.finish()]


DIZZY_R, DIZZY_STAR, DIZZY_T = 0.32, 0.075, 0.03


def build_dizzy():
    m = Mesh("SM_Bazaar_Dizzy", ["Star"], seed=612)
    for j in range(3):
        a0 = 2 * math.pi * j / 3
        cx, cy = DIZZY_R * math.cos(a0), DIZZY_R * math.sin(a0)
        top, bot = [], []
        for i in range(8):
            a = a0 + math.pi * i / 4
            r = DIZZY_STAR if i % 2 == 0 else DIZZY_STAR * 0.4
            top.append(m.bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), DIZZY_T / 2)))
            bot.append(m.bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), -DIZZY_T / 2)))
        ct, cb = m.bm.verts.new((cx, cy, DIZZY_T)), m.bm.verts.new((cx, cy, -DIZZY_T))
        for i in range(8):
            k = (i + 1) % 8
            m.face((top[i], top[k], ct), "Star")
            m.face((bot[k], bot[i], cb), "Star")
            m.face((bot[i], bot[k], top[k], top[i]), "Star")
    return [m.finish()]


# ---- arcade --------------------------------------------------------------------------------------------------------
def arch_points(hw, spring, grow=0.0, seg=5):
    """Pointed arch from the left jamb's foot over the apex to the right jamb's foot, as (y, z), left to right.
    grow widens it all round (for the raised band)."""
    hw2 = hw + grow
    cx, rad = hw * 0.3, hw * 1.3 + grow
    a1 = math.acos(-cx / rad)                                # angle where the left arc meets the middle
    left = [(-hw2, 0.0), (-hw2, spring)]
    for i in range(1, seg + 1):
        a = math.pi - (math.pi - a1) * i / seg
        left.append((cx + rad * math.cos(a), spring + rad * math.sin(a)))
    right = [(-y, z) for y, z in left[:-1]][::-1]
    return left + right


def build_arcade():
    m = Mesh("SM_Bazaar_Arcade", ["Plaster", "Shadow"], seed=610)
    rnd = m.rnd
    hl, x0, x1, xm = ARC_LEN / 2, -ARC_T / 2, ARC_T / 2, -ARC_T / 2 + 0.22
    low, high = ARC_H - 0.42, ARC_H
    # stepped parapet, right to left: half merlons at both ends (they pair up with the next section), one in the middle
    parapet = [(hl, high), (hl - 0.45, high), (hl - 0.45, low), (0.5, low), (0.5, high - 0.12), (-0.5, high - 0.12),
               (-0.5, low), (-hl + 0.45, low), (-hl + 0.45, high), (-hl, high)]
    # back slab: a plain wall behind the arch
    extrude_x(m, [(-hl, 0.0), (hl, 0.0)] + parapet, x0, xm, "Plaster")
    # front slab with the arch cut out of it; the reveal is dark
    arch = arch_points(ARCH_HW, ARCH_SPRING)
    prof = [(-hl, 0.0)] + arch + [(hl, 0.0)] + parapet
    slots = ["Plaster"] + ["Shadow"] * (len(arch) - 1) + ["Plaster"] * (len(parapet) + 2)
    extrude_x(m, prof, xm, x1, "Plaster", slots)
    m.one_sided([(xm + 0.004, y, z) for y, z in arch], "Shadow", (1, 0, 0))
    # raised band round the arch
    outer = arch_points(ARCH_HW, ARCH_SPRING, grow=0.3)
    inner = arch_points(ARCH_HW, ARCH_SPRING, grow=0.02)
    extrude_x(m, outer + inner[::-1], x1 - 0.02, x1 + 0.09, "Plaster")
    # plinth either side of the arch, cornice under the parapet
    for sy in (-1, 1):
        ya, yb = sorted((sy * (ARCH_HW + 0.3), sy * hl))
        box(m, (x0, ya, 0.0), (x1 + 0.14, yb, 0.55 + rnd.uniform(-0.03, 0.03)), "Plaster")
    box(m, (x0 - 0.04, -hl, low - 0.62), (x1 + 0.1, hl, low - 0.45), "Plaster")
    # dark beam ends poking out under the cornice, and two small window slots
    for y in (-1.5, -0.5, 0.5, 1.5):
        yy = y + rnd.uniform(-0.05, 0.05)
        spin(m, (x1 - 0.05, yy, low - 0.95 + rnd.uniform(-0.03, 0.03)), (1, 0, 0), [(0.0, 0.085), (0.42, 0.075)], 6,
             "Shadow", turn=rnd.uniform(0, 60))
    for sy in (-1, 1):
        box(m, (x1 - 0.02, sy * 1.55 - 0.16, 2.6), (x1 + 0.012, sy * 1.55 + 0.16, 3.15), "Shadow")
        hull(m, [(x1 - 0.02, sy * 1.55 - 0.16, 3.15), (x1 + 0.012, sy * 1.55 - 0.16, 3.15),
                 (x1 - 0.02, sy * 1.55 + 0.16, 3.15), (x1 + 0.012, sy * 1.55 + 0.16, 3.15),
                 (x1 - 0.02, sy * 1.55, 3.38), (x1 + 0.012, sy * 1.55, 3.38)], "Shadow")
    return [m.finish()]


# ---- registry ------------------------------------------------------------------------------------------------------
STONE, RING = mi("BazaarStone"), mi("BazaarShadeRing")

ASSETS = [
    Asset("SM_Bazaar_Floor", build_floor, {"Stone": STONE, "Grout": mi("Grout")}),
    Asset("SM_Bazaar_Shade", build_shade, {"Shade": mi("BazaarShade"), "Rim": RING, "Ring": RING, "Eye": RING}),
    Asset("SM_Bazaar_Parasol", build_parasol, {"CanvasA": mi("BazaarCanvas"), "CanvasB": mi("Cream"),
                                               "Wood": mi("DockWood")}),
    Asset("SM_Bazaar_Mast", build_mast, {"Wood": mi("DockWoodDark"), "Iron": mi("Iron")}),
    Asset("SM_Bazaar_Planter", build_planter, {"Stone": mi("Clay"), "Soil": mi("PropDirt")}),
    Asset("SM_Bazaar_PlanterPalm", build_planter_palm, {"Leaf": mi("PalmLeaf"), "Trunk": mi("PalmTrunk")}),
    Asset("SM_Bazaar_Cable", build_cable, {"Rope": mi("Rope")}),
    Asset("SM_Bazaar_Devil", build_devil, {"Dust": mi("BazaarDust")}),
    Asset("SM_Bazaar_Star", build_star, {"Gold": mi("Gold")}),
    Asset("SM_Bazaar_Crown", build_crown, {"Gold": mi("Gold")}),
    Asset("SM_Bazaar_Dizzy", build_dizzy, {"Star": mi("Cream")}),
    Asset("SM_Bazaar_Arcade", build_arcade, {"Plaster": STONE, "Shadow": mi("ClayDark")}),
]

# Collision, read as text by the importer. COMPLEX: a ball touches it, collide with the visual mesh (complex as simple).
COMPLEX = ["SM_Bazaar_Floor", "SM_Bazaar_Planter"]
NO_COLLISION = ["SM_Bazaar_Shade", "SM_Bazaar_Parasol", "SM_Bazaar_Mast", "SM_Bazaar_PlanterPalm", "SM_Bazaar_Cable",
                "SM_Bazaar_Devil", "SM_Bazaar_Star", "SM_Bazaar_Crown", "SM_Bazaar_Dizzy", "SM_Bazaar_Arcade"]
