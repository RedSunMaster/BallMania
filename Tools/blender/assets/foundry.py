"""Meltdown: a round crucible floor of cooling slag with a glowing tap hole in the middle (docs/minigames/meltdown.md).

Everything a ball can touch is in COMPLEX: it collides with its visual mesh (complex as simple), so the mesh IS the
playing surface. Floor, collar and shaft are closed solids that join into one funnel when placed at the arena centre:

    piece    place at (relative to the floor)     surface it adds
    Floor    z 0                                  flat top at z 0, radius 3 to 20.5 m
    Collar   z 0                                  cone from radius 3 m at z 0 down 20 degrees to radius 1.8 m at z -0.4368
    Shaft    z -0.4368 m (-43.68 cm)              tube of inner radius 1.8 m, 6 m deep (lava at -6.4368 m)

Sizes are X x Y x Z in metres.
  * SM_Foundry_Floor    41 x 41 x 1. Disc of radius 20.5 m, 1 m thick, hole of radius 3 m. The top is perfectly flat at
                        z 0: the slabs and cracks are flush faces in one plane, not relief. Painted in rings: Lip
                        3 to 4.2 m, Mid 4.2 to 9 m, Rim 9 to 20.5 m, with a glowing line just outside 9 m and a
                        dark one just outside 4.2 m. Origin at the centre of the top. COMPLEX. (Rings were 5.5 and
                        12 m before 21 December 2026.)
  * SM_Foundry_Collar   6 x 6 x 0.44. Cone ring from radius 3 m (z 0) to radius 1.8 m (z -0.4368), a solid wedge with a
                        flat underside. Its top ring is the floor's hole ring vertex for vertex, and its radial cracks
                        carry on from the floor's. Origin at the centre, floor height. COMPLEX.
  * SM_Foundry_Shaft    5.2 x 5.2 x 6.6. Stone cup: inner wall of radius 1.8 m facing inward, 6 m deep, lava disc at
                        the bottom (z -6), outer radius 2.6 m. Origin at the top centre. COMPLEX (the lava collides too;
                        the fall zone is above it).
  * SM_Foundry_LipWide  12 x 12 x 0.02. Flat ring, radius 4.2 to 6 m, top at z 0.02: the wider lip paint. Unused since
                        21 December 2026 (the lip no longer widens); kept for the crack row and WideEdges. It repeats the floor's slab pattern underneath it. Origin at the centre, floor height.
  * SM_Foundry_Swirl    38 x 38 x 0. Six tapering spiral streaks from radius 19 m in to 3 m, flat at z 0.03 (above the
                        2 cm lip overlay, which would hide it at the spec's 1 cm). Each streak turns CLOCKWISE seen from
                        above as it runs inward, fat at the rim and sharp at the drain, so it reads as slag being
                        drawn round and down; spin it clockwise, and mirror it (scale Y -1) and spin the other way for
                        the reverse. Origin at the centre, floor height.
  * SM_Foundry_Wall     30 degree arc (-15 to +15 degrees about +X), inner face at radius 20 m, outside at 21.5 m, 2 m
                        high: basalt wall, riveted iron band on top, iron straps inside. Origin at the ARENA CENTRE,
                        floor height: twelve copies yawed 0, 30, 60 ... make the ring. Both ends are the same flat
                        radial section and the rivets and straps keep their spacing across the seams.
  * SM_Foundry_Chimney  3 x 3 x 14. Tapering eight-sided brick stack on a plinth, iron bands and crown, glowing mouth
                        at the top (the ember leaves from z 13.5), a glowing stoke door facing +X. Origin at the foot.
  * SM_Foundry_Ember    0.7 across. Lumpy glowing shell with crust plates, hollow look only (it is a closed lump); it
                        clears a 0.5 m ball everywhere. Origin at the centre.
"""
import math
import random
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


# New instances; Tools/meltdown_import.py makes them in the editor with the same values.
# (linear colour, variation, glow strength, roughness[, glow colour]). Green is kept low in the glow so it stays orange.
EXTRA_COLOURS = {
    # The spec's lip (1.0, 0.38, 0.06) at glow 1.5 clipped to yellow in engine and matched the amber middle ring, so
    # the three heats are now dark basalt, burnt orange (no glow) and a deep glowing orange, with the swirl palest.
    "FoundryLip": ((0.9, 0.22, 0.03), 0.1, 1.0, 1.0, (1.0, 0.18, 0.005)),
    "FoundryBrick": ((0.32, 0.12, 0.08), 0.2, 0.1, 1.0),
    "FoundryMid": ((0.5, 0.22, 0.07), 0.15, 0.0, 1.0),
    "FoundrySwirl": ((0.95, 0.35, 0.03), 0.0, 0.9, 1.0, (1.0, 0.3, 0.02)),   # MagmaGlow (glow 3) washed the floor out
}
VARIATION_SCALE = {"FoundryBrick": 120}

# Preview only (Tools/blender/preview_kit.py): the Magma* instances exist in the editor but have no preview colour, so
# they would render grey. Lava and glow are shown at their lit colour, and the near-black rock and iron are lifted so
# their shapes can be seen. Nothing here reaches the importer.
try:
    import props_palette as _pp
    for _k, _v in {"MagmaBasalt": (0.16, 0.14, 0.19), "MagmaBasaltDark": (0.05, 0.045, 0.06),
                   "MagmaCrust": (0.14, 0.04, 0.03), "MagmaStoneDark": (0.14, 0.12, 0.12),
                   "MagmaLava": (0.8, 0.12, 0.01), "MagmaLavaHot": (1.0, 0.3, 0.02), "MagmaGlow": (1.0, 0.5, 0.08),
                   "MagmaIron": (0.2, 0.2, 0.23), "MagmaIronDark": (0.06, 0.06, 0.075)}.items():
        _pp.PALETTE.setdefault(_k, (_v, 0.0, 0.0, 1.0))
except ImportError:
    pass

# TUNE: the playing surface (metres). The game's numbers (LipRadius 550, MidRadius 1200, wall 2000) match these.
FLOOR_R = 20.5         # floor disc radius (the wall stands on its outer half metre)
FLOOR_T = 1.0          # floor thickness
HOLE_R = 3.0           # hole in the floor = top of the collar
LIP_R = 4.2            # brink ring 3 to 4.2 pays most (21 Dec 2026: was 5.5)
LIP_WIDE_R = 6.0       # the unused wide-lip overlay reaches this (was 9.0; kept for the crack row and WideEdges)
MID_R = 9.0            # middle ring to here, rim beyond (was 12.0)
SHAFT_R = 1.8          # inner radius of the shaft = bottom of the collar
COLLAR_DEG = 20.0      # collar slope
SHAFT_DEPTH = 6.0
SHAFT_WALL = 0.8       # stone thickness round the shaft
COLLAR_DROP = (HOLE_R - SHAFT_R) * math.tan(math.radians(COLLAR_DEG))      # 0.4368 m: the shaft is placed this low
# TUNE: the slab pattern on the floor
COLS = 36              # slabs round the floor (10 degrees each); the shaft is a 36-gon
FREE_LINES = (7.4, 11.8, 14.6, 17.5)     # ring cracks between the exact ring edges (these wobble; 11.8 added 21 Dec 2026 when MID_R moved in)
CRACK_W0, CRACK_W1 = 0.06, 0.006    # crack width = W0 + W1 x radius (0.08 m at the hole, 0.18 m at the rim)
ANG_JITTER = 2.3       # degrees a radial crack wanders at each ring line
RAD_JITTER = 0.22      # metres a free ring crack wanders
P_RADIAL = (0.45, 0.6, 0.65)        # chance a radial crack is drawn: lip, mid, rim
P_RING = 0.6           # chance a free ring crack is drawn
EDGE_LINE = 2.2        # the lines that mark the lip and middle ring edges are this many crack widths wide
GRID_SEED = 7
OVERLAY_Z = 0.02       # top of the lip overlay
# TUNE: swirl
SWIRL_R0, SWIRL_R1 = 19.0, 3.0
SWIRL_ARMS = 6
SWIRL_SWEEP = 215.0    # degrees each streak turns on its way in
SWIRL_W_OUT, SWIRL_W_IN = 0.6, 0.08      # half widths at the rim end and near the drain
SWIRL_Z = 0.03
SWIRL_STEPS = 18
# TUNE: wall
WALL_R0, WALL_R1, WALL_H = 20.0, 21.5, 2.0
WALL_ARC = 30.0
WALL_SEGS = 4          # facets per arc
# TUNE: chimney and ember
CHIMNEY_H = 14.0
CHIMNEY_BASE = 1.5     # half the width across the plinth's flats
EMBER_SIZE = 0.7


# ---- helpers -------------------------------------------------------------------------------------------------------
def hull(m, pts, slot):
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    faces = [f for f in ret["geom"] if isinstance(f, bmesh.types.BMFace) and f.is_valid]
    for f in faces:
        f.material_index = m.slots.index(slot)
    return faces


def blob(rnd, centre, radii, n=14, rough=0.18):
    pts, ga = [], math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        a = ga * i + rnd.uniform(-0.3, 0.3)
        k = 1 + rnd.uniform(-rough, rough)
        pts.append((centre[0] + radii[0] * r * math.cos(a) * k, centre[1] + radii[1] * r * math.sin(a) * k,
                    centre[2] + radii[2] * z * k))
    return pts


def loft(m, n, prof, turn=0.0):
    """Closed solid of revolution with n sides. prof = [(radius, z, slot)]: each band takes the slot of its upper
    entry, the bottom cap the first slot and the top cap the last."""
    rings = [add_ring(m, poly_ring(n, r, r, z, rot=turn)) for r, z, _ in prof]
    cap(m, rings[0], prof[0][2], up=False)
    for (a, b), p in zip(zip(rings, rings[1:]), prof[1:]):
        bridge(m, a, b, p[2])
    cap(m, rings[-1], prof[-1][2])


def obox(m, centre, xdir, size, slot):
    """A box with its X along xdir (flat, unit or not) and Z up; size (x, y, z)."""
    c, xd = Vector(centre), Vector((xdir[0], xdir[1], 0)).normalized()
    yd, zd = Vector((-xd.y, xd.x, 0)), Vector((0, 0, 1))
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    v = [m.bm.verts.new(c + xd * (sx * hx) + yd * (sy * hy) + zd * (sz * hz))
         for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        m.face([v[i] for i in f], slot)


def polar(r, deg, z=0.0):
    return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)), z)


# ---- the slab pattern (shared by the floor, the collar and the lip overlay) ----------------------------------------
def crack_w(r):
    return CRACK_W0 + CRACK_W1 * r


def zone(r):
    return "Lip" if r < LIP_R else ("Mid" if r < MID_R else "Rim")


def floor_grid():
    """The flat top as rings of 2 x COLS points. Every grid line is doubled, so between any two slabs there is a thin
    cell that is either painted as a crack or left the slab's colour. Returns (rings, rows):
      rings[k] = [(x, y)] x 72, column i has points 2i (just before its radial line) and 2i + 1 (just after);
      rows[k]  = the band between rings k and k + 1: {"kind": "slab" or "crack", "zone", "radial": [bool] x COLS (a
                 radial crack runs through this band at column i), "ring": [bool] x COLS (crack rows only: the ring
                 crack is drawn between columns i and i + 1), "r": (inner, outer) nominal radii}.
    The hole ring (ring 0) and the outer ring have no jitter; the edges at LIP_R, LIP_WIDE_R and MID_R are exact circles."""
    rnd = random.Random(GRID_SEED)
    lines = [(HOLE_R, "end")]
    for r in sorted(list(FREE_LINES) + [LIP_R, LIP_WIDE_R, MID_R]):
        lines.append((r, "free" if r in FREE_LINES else "edge"))
    lines.append((FLOOR_R, "end"))
    step = 360.0 / COLS
    rings, ring_line = [], []
    for k, (r, kind) in enumerate(lines):
        aj = [0.0 if k == 0 else rnd.uniform(-ANG_JITTER, ANG_JITTER) for _ in range(COLS)]
        rj = [rnd.uniform(-RAD_JITTER, RAD_JITTER) if kind == "free" else 0.0 for _ in range(COLS)]
        w = crack_w(r) * (EDGE_LINE if r in (LIP_R, MID_R) else 1.0)
        radii = [r] if kind == "end" else ([r, r + w] if kind == "edge" else [r - w / 2, r + w / 2])
        for rr in radii:
            pts = []
            for i in range(COLS):
                half = math.degrees(crack_w(r) / 2 / r)
                for s in (-1, 1):
                    pts.append(polar(rr + rj[i], i * step + aj[i] + s * half)[:2])
            rings.append(pts)
            ring_line.append(k)
    rows = []
    for k in range(len(rings) - 1):
        la, lb = ring_line[k], ring_line[k + 1]
        r_in, kind = lines[la]
        if la == lb:                     # the thin row of a doubled line
            forced = kind == "edge" and r_in in (LIP_R, MID_R)
            z = zone(r_in + 0.01 if kind == "edge" else r_in)
            rows.append({"kind": "crack", "zone": z, "r": (r_in, r_in),
                         "ring": [forced or rnd.random() < P_RING for _ in range(COLS)], "radial": None})
        else:
            z = zone((lines[la][0] + lines[lb][0]) / 2)
            p = P_RADIAL[("Lip", "Mid", "Rim").index(z)]
            rows.append({"kind": "slab", "zone": z, "r": (lines[la][0], lines[lb][0]),
                         "radial": [rnd.random() < p for _ in range(COLS)], "ring": None})
    # a radial crack passes through a ring crack's thin row when it is drawn on either side, or the ring crack is
    for k, row in enumerate(rows):
        if row["kind"] == "crack":
            below, above = rows[k - 1]["radial"], rows[k + 1]["radial"]
            row["radial"] = [below[i] or above[i] or row["ring"][i] or row["ring"][i - 1] for i in range(COLS)]
    return rings, rows


def crack_slot(z):
    """Cracks glow on the dark rim and are dark crust on the hot rings."""
    return "Crack" if z == "Rim" else "Crust"


def grid_cells(rings, rows, k0=0, k1=None):
    """Yield (four corner indices as (ring, point), slot) for every cell of rows k0 to k1, wound anticlockwise seen
    from above."""
    n = 2 * COLS
    for k in range(k0, len(rows) if k1 is None else k1):
        row = rows[k]
        for c in range(n):
            i = c // 2
            if c % 2 == 0:               # the thin column on radial line i
                on = row["radial"][i]
            else:                        # the slab column between lines i and i + 1
                on = row["kind"] == "crack" and row["ring"][i]
            slot = crack_slot(row["zone"]) if on else row["zone"]
            d = (c + 1) % n
            yield ((k, c), (k, d), (k + 1, d), (k + 1, c)), slot


# ---- arena ---------------------------------------------------------------------------------------------------------
def build_floor():
    m = Mesh("SM_Foundry_Floor", ["Rim", "Mid", "Lip", "Crack", "Crust"], seed=1)
    rings, rows = floor_grid()
    top = [add_ring(m, [(x, y, 0.0) for x, y in ring]) for ring in rings]
    for cell, slot in grid_cells(rings, rows):
        m.face([top[k][c] for k, c in cell], slot)
    low_out = add_ring(m, [(x, y, -FLOOR_T) for x, y in rings[-1]])
    low_in = add_ring(m, [(x, y, -FLOOR_T) for x, y in rings[0]])
    bridge(m, low_out, top[-1], "Rim")           # outer side
    bridge(m, top[0], low_in, "Rim")             # the hole's wall (hidden behind the collar)
    bridge(m, low_in, low_out, "Rim")            # underside
    return [m.finish()]


def build_collar():
    m = Mesh("SM_Foundry_Collar", ["Lip", "Crust"], seed=2)
    rings, rows = floor_grid()
    radial = rows[0]["radial"]
    top = add_ring(m, [(x, y, 0.0) for x, y in rings[0]])
    low = add_ring(m, [(x, y, -COLLAR_DROP) for x, y in rings[0]])
    inner = add_ring(m, [polar(SHAFT_R, i * 360.0 / COLS, -COLLAR_DROP) for i in range(COLS)])
    for i in range(COLS):
        j = (i + 1) % COLS
        a, b, c = top[2 * i], top[2 * i + 1], top[(2 * i + 2) % (2 * COLS)]
        m.face((a, b, inner[i]), "Crust" if radial[i] else "Lip")      # the crack narrows to a point at the shaft
        m.face((b, c, inner[j], inner[i]), "Lip")
        la, lb, lc = low[2 * i], low[2 * i + 1], low[(2 * i + 2) % (2 * COLS)]
        m.face((lb, la, inner[i]), "Lip")                               # flat underside
        m.face((lc, lb, inner[i], inner[j]), "Lip")
    bridge(m, low, top, "Lip")                                          # outer wall, against the floor's hole
    return [m.finish()]


def build_shaft():
    m = Mesh("SM_Foundry_Shaft", ["Stone", "Lava"], seed=3)
    n, out = COLS, SHAFT_R + SHAFT_WALL
    ring = lambda r, z: add_ring(m, [polar(r, i * 360.0 / n, z) for i in range(n)])
    in_top, in_bot = ring(SHAFT_R, 0.0), ring(SHAFT_R, -SHAFT_DEPTH)
    out_top, out_bot = ring(out, 0.0), ring(out, -SHAFT_DEPTH - 0.6)
    bridge(m, in_top, out_top, "Stone")          # top rim, under the collar
    bridge(m, in_bot, in_top, "Stone")           # the inner wall, facing inward
    bridge(m, out_top, out_bot, "Stone")
    cap(m, out_bot, "Stone", up=False)
    cap(m, in_bot, "Lava")                       # the lava disc
    return [m.finish()]


def build_lip_wide():
    m = Mesh("SM_Foundry_LipWide", ["Lip", "Crust"], seed=4)
    rings, rows = floor_grid()
    k0 = next(k for k, r in enumerate(rows) if r["kind"] == "crack" and r["r"][0] == LIP_R)
    k1 = next(k for k, r in enumerate(rows) if r["kind"] == "crack" and r["r"][0] == LIP_WIDE_R)
    for cell, slot in grid_cells(rings, rows, k0, k1):
        zone_slot = "Crust" if slot in ("Crack", "Crust") else "Lip"
        m.one_sided([(*rings[k][c], OVERLAY_Z) for k, c in cell], zone_slot, (0, 0, 1))
    n = 2 * COLS
    for ring, sign in ((rings[k0], -1), (rings[k1], 1)):          # the 2 cm edges
        for c in range(n):
            a, b = ring[c], ring[(c + 1) % n]
            mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)).normalized() * sign
            m.one_sided([(*a, 0.0), (*b, 0.0), (*b, OVERLAY_Z), (*a, OVERLAY_Z)], "Lip", mid)
    return [m.finish()]


def build_swirl():
    """Each streak follows a log spiral, turning clockwise (angle falling) as it runs in to the drain."""
    m = Mesh("SM_Foundry_Swirl", ["Streak"], seed=5)
    up = (0, 0, 1)

    def centre(t, base):
        r = SWIRL_R0 * (SWIRL_R1 / SWIRL_R0) ** t
        a = math.radians(base - SWIRL_SWEEP * t)
        return Vector((r * math.cos(a), r * math.sin(a), SWIRL_Z))

    def half(t):
        w = SWIRL_W_OUT + (SWIRL_W_IN - SWIRL_W_OUT) * t ** 0.75
        return w * min(1.0, 0.35 + t / 0.06 * 0.65)           # a blunt, slightly narrowed tail end at the rim

    for arm in range(SWIRL_ARMS):
        base = arm * 360.0 / SWIRL_ARMS
        left, right = [], []
        for s in range(SWIRL_STEPS):
            t = s / SWIRL_STEPS
            p = centre(t, base)
            d = (centre(t + 0.01, base) - centre(max(0.0, t - 0.01), base)).normalized()
            side = Vector((-d.y, d.x, 0))
            for edge, q in ((left, p + side * half(t)), (right, p - side * half(t))):
                r = math.hypot(q.x, q.y)
                if r > SWIRL_R0:                               # the tail's outer corner stays inside the radius
                    q = Vector((q.x * SWIRL_R0 / r, q.y * SWIRL_R0 / r, q.z))
                edge.append(q)
        tip = centre(1.0, base)
        for s in range(SWIRL_STEPS - 1):
            m.one_sided([right[s], right[s + 1], left[s + 1], left[s]], "Streak", up)
        m.one_sided([right[-1], tip, left[-1]], "Streak", up)
    return [m.finish()]


def build_wall():
    m = Mesh("SM_Foundry_Wall", ["Iron", "Stone"], seed=6)
    seg = WALL_ARC / WALL_SEGS
    k = 1.0 / math.cos(math.radians(seg / 2))      # vertices sit this much further out, so the flats touch the radius

    def arc(prof, slot):
        stations = []
        for s in range(WALL_SEGS + 1):
            a = -WALL_ARC / 2 + seg * s
            stations.append(add_ring(m, [polar(r * k, a, z) for r, z in prof]))
        m.face(stations[0], slot)
        for a, b in zip(stations, stations[1:]):
            bridge(m, a, b, slot)
        m.face(stations[-1][::-1], slot)

    # the inner flats touch WALL_R0 (never inside it); the outside corners reach WALL_R1 exactly
    r0, r1, band = WALL_R0, WALL_R1 / k, WALL_H - 0.38
    # basalt body: a thicker foot course inside, battered outside
    arc([(r0 + 0.04, 0.0), (r1 - 0.03, 0.0), (r1 - 0.18, band), (r0 + 0.12, band), (r0 + 0.12, 0.8),
         (r0 + 0.04, 0.72)], "Stone")
    # iron band along the top, overhanging the stone both sides
    arc([(r0, band), (r1, band), (r1, WALL_H - 0.14), (r1 - 0.06, WALL_H - 0.08), (r0 + 0.06, WALL_H - 0.08),
         (r0, WALL_H - 0.14)], "Iron")
    # rivets on the band every 5 degrees, two rows; straps inside every 15 degrees (spacing carries across the seams)
    for a in (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5):
        for r in (r0 + 0.32, r1 - 0.32):
            obox(m, polar(r, a, WALL_H - 0.045), polar(1, a), (0.16, 0.16, 0.09), "Iron")
    for a in (-11.25, 3.75):
        obox(m, polar(r0 + 0.08, a, band / 2), polar(1, a), (0.12, 0.34, band), "Iron")
    return [m.finish()]


def build_chimney():
    m = Mesh("SM_Foundry_Chimney", ["Brick", "Iron", "Glow"], seed=7)
    f = 1.0 / math.cos(math.radians(22.5))         # flat radius -> vertex radius of an octagon
    base = CHIMNEY_BASE - 0.05
    joints = [1.2, 3.6, 6.0, 8.4, 10.7, 12.9]
    r_of = lambda z: 1.2 - 0.42 * (z - 1.2) / (12.9 - 1.2)        # flat radius of the stack at height z
    prof = [(base, 0.0, "Brick"), (base, 0.9, "Brick"), (r_of(1.2) + 0.06, 1.2, "Brick")]
    for k, (z0, z1) in enumerate(zip(joints, joints[1:])):
        step = 0.05 * k                                             # each tier steps in a little, like corbelled brick
        prof += [(r_of(z0) - step, z0, "Brick"), (r_of(z1) - step, z1, "Brick")]
    top_r = prof[-1][0]
    h = CHIMNEY_H
    prof += [(top_r + 0.1, h - 1.0, "Iron"), (top_r + 0.2, h - 0.25, "Iron"), (top_r + 0.12, h, "Iron"),
             (top_r - 0.12, h, "Iron"), (top_r - 0.16, h - 0.5, "Glow")]
    loft(m, 8, [(r * f, z, s) for r, z, s in prof], turn=22.5)
    for z in (3.6, 8.4):                                            # iron bands over two of the joints
        r = r_of(z) + 0.08
        loft(m, 8, [(r * f, z - 0.16, "Iron"), (r * f, z + 0.16, "Iron")], turn=22.5)
    # a few proud bricks so the faces read as brickwork
    for _ in range(16):
        z = m.rnd.uniform(1.6, 12.4)
        if min(abs(z - j) for j in joints) < 0.35:
            continue
        a = 45.0 * m.rnd.randrange(8)
        tier = max(i for i, j in enumerate(joints) if j <= z)
        r = r_of(z) - 0.05 * tier
        tang = m.rnd.uniform(-0.25, 0.25) * r
        c = Vector(polar(r, a, z)) + Vector(polar(1, a + 90)) * tang
        obox(m, c, polar(1, a), (0.12, 0.46, 0.2), "Brick")
    # stoke door facing +X: a glowing opening in an iron frame
    obox(m, (base, 0, 0.5), (1, 0), (0.1, 0.8, 0.8), "Glow")
    obox(m, (base + 0.01, 0, 0.98), (1, 0), (0.08, 1.1, 0.16), "Iron")
    for y in (-0.47, 0.47):
        obox(m, (base + 0.01, y, 0.45), (1, 0), (0.08, 0.14, 0.9), "Iron")
    return [m.finish()]


FLECK_SIZE = 0.24       # across, metres


def build_fleck():
    """A drifting slag fleck for Meltdown's flow (21 Dec 2026, replaces the spinning swirl): a flat, irregular
    seven-sided chip, 0.24 m across and 0.04 m thick, basalt on top with a thin warm crust round the edge.
    Origin at the centre of its underside, so it sits on the floor."""
    m = Mesh("SM_Foundry_Fleck", ["Crust", "Edge"], seed=11)
    rnd = m.rnd
    pts = []
    for i in range(7):
        a = (i + rnd.uniform(-0.3, 0.3)) / 7 * 2 * math.pi
        r = FLECK_SIZE / 2 * rnd.uniform(0.7, 1.0)
        top = 0.04 * rnd.uniform(0.75, 1.0)
        pts.append((r * math.cos(a), r * math.sin(a), 0.0))
        pts.append((r * 0.82 * math.cos(a), r * 0.82 * math.sin(a), top))
    faces = hull(m, pts, "Crust")
    m.bm.normal_update()
    for fc in faces:
        if fc.is_valid and abs(fc.normal.z) < 0.6:
            fc.material_index = m.slots.index("Edge")
    return [m.finish()]


def build_ember():
    m = Mesh("SM_Foundry_Ember", ["Glow", "Crust"], seed=8)
    rnd = m.rnd
    pts = blob(rnd, (0, 0, 0), (0.32, 0.32, 0.32), n=34, rough=0.06)
    for _ in range(7):                             # lumps: a few points pushed out
        a, zc = rnd.uniform(0, 2 * math.pi), rnd.uniform(-0.8, 0.8)
        rr = math.sqrt(1 - zc * zc)
        d = Vector((rr * math.cos(a), rr * math.sin(a), zc))
        pts.append(tuple(d * rnd.uniform(0.35, 0.385)))
    # scale to exactly EMBER_SIZE across the widest axis
    span = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
    pts = [tuple(c * EMBER_SIZE / span for c in p) for p in pts]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    pts = [tuple(c - o for c, o in zip(p, mid)) for p in pts]
    faces = hull(m, pts, "Glow")
    m.bm.normal_update()
    caps = []
    for _ in range(7):                             # crust plates: patches of faces round a few directions
        a, zc = rnd.uniform(0, 2 * math.pi), rnd.uniform(-1, 1)
        rr = math.sqrt(1 - zc * zc)
        caps.append(Vector((rr * math.cos(a), rr * math.sin(a), zc)))
    for fc in faces:
        if fc.is_valid and max(fc.normal.dot(c) for c in caps) > 0.86:
            fc.material_index = m.slots.index("Crust")
    return [m.finish()]


FLOOR_SLOTS = {"Rim": mi("MagmaBasaltDark"), "Mid": mi("FoundryMid"), "Lip": mi("FoundryLip"),
               "Crack": mi("MagmaLava"), "Crust": mi("MagmaCrust")}
LIP_SLOTS = {"Lip": mi("FoundryLip"), "Crust": mi("MagmaCrust")}

ASSETS = [
    Asset("SM_Foundry_Floor", build_floor, FLOOR_SLOTS),
    Asset("SM_Foundry_Collar", build_collar, LIP_SLOTS),
    Asset("SM_Foundry_Shaft", build_shaft, {"Stone": mi("MagmaStoneDark"), "Lava": mi("MagmaLavaHot")}),
    Asset("SM_Foundry_LipWide", build_lip_wide, LIP_SLOTS),
    Asset("SM_Foundry_Swirl", build_swirl, {"Streak": mi("FoundrySwirl")}),
    Asset("SM_Foundry_Wall", build_wall, {"Iron": mi("MagmaIronDark"), "Stone": mi("MagmaBasalt")}),
    Asset("SM_Foundry_Chimney", build_chimney, {"Brick": mi("FoundryBrick"), "Iron": mi("MagmaIron"),
                                                "Glow": mi("MagmaLava")}),
    Asset("SM_Foundry_Ember", build_ember, {"Glow": mi("MagmaLavaHot"), "Crust": mi("MagmaCrust")}),
    Asset("SM_Foundry_Fleck", build_fleck, {"Crust": mi("MagmaBasalt"), "Edge": mi("MagmaCrust")}),
]
COMPLEX = ["SM_Foundry_Floor", "SM_Foundry_Collar", "SM_Foundry_Shaft"]
NO_COLLISION = ["SM_Foundry_LipWide", "SM_Foundry_Swirl", "SM_Foundry_Wall", "SM_Foundry_Chimney", "SM_Foundry_Ember",
                "SM_Foundry_Fleck"]
