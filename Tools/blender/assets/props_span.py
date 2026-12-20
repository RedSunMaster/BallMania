"""Span pack: generic crossings and island bases for level blocking (general purpose, not themed).

Neutral wood-and-stone bridges, boardwalks, ramps and stepping stones, plus grass island bases and shore edges, in the
same grass / stone / wood as props_crag, props_stone and props_cottage. Built on a strict grid: 2 m walk widths, 4 m and
8 m lengths, deck tops at 0 or 0.4 m (under the 0.45 m step), slopes under 20 degrees. Travel runs along X. Turf tops
are exactly flat with a softened rim and turf tongues hanging over a dirt band; island masses taper under to a rock
skirt so they sit on water or float.

  * SM_Span_Plank_Straight   4 x 2 x 0.53 m plank bridge on two stringers, 0.15 m kerbs (no rails, balls can be knocked
                             off). Pivot = deck top centre; joints at x = +-2.            3 boxes (deck, 2 kerbs).
  * SM_Span_Plank_Rope       8.2 x 2.3 x 1.9 m rope bridge sagging 0.35 m, rope rails on four end posts. Pivot = middle,
                             z = 0 at deck height of both ends (x = +-4).                  4 deck hulls; rails none.
  * SM_Span_StoneArch        8.8 x 3.3 x 2.6 m humped stone arch over water: ramps under 19 degrees to a 1.0 m crown,
                             0.35 m parapets, keystone, string course, plinth and quoins, 4.4 m wide opening. Pivot = centre at bank level: deck ends
                             meet z = 0 at x = +-4; piers reach 1.2 m down.  9 hulls (2 piers, 3 deck slabs,
                             4 parapets) so the arch stays open.
  * SM_Span_Boardwalk_Straight 4 x 2 x 0.7 m boardwalk on stubby posts, deck top 0.4. Pivot = base centre (z 0 = ground
                             or water bed); joints at x = +-2; posts sink 0.3 m.          1 box.
  * SM_Span_Boardwalk_Corner 2 x 2 x 0.7 m mitred 90 degree corner, same height. Enters from -X (joint x = -1),
                             leaves to +Y (joint y = +1). Pivot base centre.               1 box.
  * SM_Span_Boardwalk_Ramp   2 x 2 x 0.4 m ramp from the ground up to boardwalk height along +X (17 degrees).
                             Pivot = low end base centre (x 0 .. 2).                       1 wedge hull.
  * SM_Span_Ramp_Wood        4 x 2 x 1 m timber ramp rising 1 m over 4 m along +X (14 degrees) with cleats.
                             Pivot = low end base centre (x 0 .. 4).                       1 wedge hull.
  * SM_Span_SteppingStones   4 x 1.2 x 0.4 m: five flat-topped stones along X, 0.25-0.35 m gaps. Pivot base centre
                             (z 0 = bed, tops 0.4; set water about 0.15).                   5 hulls.
  * SM_Span_Island_S         6.3 x 5.9 x 3.4 m lumpy oval grass island: flat turf top, dirt band, rock skirt tapering to a
                             point, boulders bulging from it. Pivot = turf top centre.     1 hull.
  * SM_Span_Island_L         15.5 x 12.4 x 5.5 m island with two terraces (upper at 0, lower 0.4 m down) and a sand beach
                             on the lower +X side. Pivot = upper turf top centre.          2 hulls.
  * SM_Span_Shore_Straight   4 x 3 x 1 m bank: 1 m of flat turf (y 0 .. 1), a turf roll into a sand lip and sloped
                             shallows toward -Y. Pivot = top of the turf edge, centre; joints at x = +-2 (both ends
                             the same profile).  Water level about -0.5.                    2 hulls (turf, beach).
  * SM_Span_Shore_Corner     3 x 3 x 1 m rounded outer corner with its own land: the shore profile swept a quarter
                             turn round C = (-1, 1) (profile distance d at radius 1 + d), so the turf is a 1 m quarter
                             disc and the edge a 1 m radius arc through the pivot (0, 0) from -Y to +X. Joins a
                             straight ending at x = -1 (water -Y) and a straight turned +90 degrees starting at
                             y = +1 (water +X), with the same profile at both joints.      3 hulls (turf, 2 beach).
  * SM_Span_Waterfall        3.1 x 5.1 x 4.9 m drop (4 m water face between the cheeks): water sheet with lighter streaks over a rock lip into foam 4 m below, rock cheeks.
                             Flows toward +X. Pivot = water surface at the lip edge, centre. Collision: rock hulls
                             only (lip + cliff, three boulders per cheek); the water has none.
  * SM_Span_Pontoon          3 x 3 x 0.6 m floating raft on four red barrels, mooring ring and a rope coil. Pivot =
                             deck top centre.                                                1 box.
"""
import math
from mathutils import Vector
from kit_lib import *
from props_palette import mi
from magma import hull, ccw, obox
from dock import loft
from graveyard import limb

# TUNE
GRID_W = 2.0            # walk width of bridges and boardwalks, m
KERB_H = 0.15           # kerb height on the plank bridge, m
DECK_T = 0.09           # plank thickness, m
PLANK_W = 0.4           # plank width across the travel, m
GAP = 0.025             # drawn gap between planks, m
BOARD_H = 0.4           # boardwalk deck top, m
ROPE_SAG = 0.35         # rope bridge sag at the middle, m
ARCH_TOP = 1.0          # stone arch deck crown, m
TURF = 0.22             # turf slab thickness, m
DIRT = 0.38             # dirt band under the turf, m
SHRINK = 0.04           # collision inset, m

PLANK_SLOTS = {"Plank": mi("PropWoodLight"), "Stringer": mi("PropWoodMid"), "Nail": mi("PropMetalDark")}
ROPE_SLOTS = {"Plank": mi("PropWoodLight"), "Rope": mi("PropRope"), "Post": mi("PropWoodMid")}
ARCH_SLOTS = {"Stone": mi("PropStoneLight"), "Cap": mi("PropStoneMid"), "Moss": mi("PropMoss")}
BOARD_SLOTS = {"Plank": mi("PropWoodLight"), "Post": mi("PropWoodMid")}
RAMP_SLOTS = {"Plank": mi("PropWoodLight"), "Frame": mi("PropWoodMid"), "Cleat": mi("PropWoodDark")}
STEP_SLOTS = {"Stone": mi("PropStoneLight"), "Wet": mi("PropStoneMid"), "Moss": mi("PropMoss")}
ISLE_SLOTS = {"Grass": mi("PropGrass"), "Dirt": mi("PropDirt"), "Rock": mi("PropStoneMid")}
ISLE_L_SLOTS = {"Grass": mi("PropGrass"), "Dirt": mi("PropDirt"), "Rock": mi("PropStoneMid"), "Sand": mi("PropSand")}
SHORE_SLOTS = {"Grass": mi("PropGrass"), "Sand": mi("PropSand"), "Rock": mi("PropStoneMid")}
FALL_SLOTS = {"Water": mi("PropWater"), "Streak": mi("PropWaterShallow"), "Foam": mi("PropWhite"),
              "Rock": mi("PropStoneMid"), "Moss": mi("PropMoss")}
PONT_SLOTS = {"Plank": mi("PropWoodLight"), "Barrel": mi("PropRed"), "Hoop": mi("PropMetalDark"), "Rope": mi("PropRope")}


# ---- helpers --------------------------------------------------------------------------------------------------------
def box(m, x0, x1, y0, y1, z0, z1, slot, ch=0.025, jit=0.0, **kw):
    """Chamfered box from extents."""
    return chamfer_box(m, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), ch, slot,
                       jitter=jit, **kw)


def ucx_boxes(name, boxes, shrink=0.0):
    """Several UCX boxes from (x0, x1, y0, y1, z0, z1)."""
    sets = []
    for x0, x1, y0, y1, z0, z1 in boxes:
        x0, x1, y0, y1 = x0 + shrink, x1 - shrink, y0 + shrink, y1 - shrink
        sets.append([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    return collision_hulls(name, sets)


def shrink(pts, d=SHRINK):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    cz = sum(p[2] for p in pts) / len(pts)
    out = []
    for x, y, z in pts:
        v = Vector((x - cx, y - cy, z - cz))
        L = v.length
        out.append((x - v.x / L * d, y - v.y / L * d, z - v.z / L * d) if L > d * 2 else (x, y, z))
    return out


def plank(m, x, w, y0, y1, z_top, slot, tilt=0.012):
    """One deck board across the travel (spans Y), top within a centimetre of z_top, a hair of twist."""
    r = m.rnd
    hw = w / 2 - GAP / 2
    dz = [r.uniform(-tilt, tilt) for _ in range(4)]
    dx = [r.uniform(-0.015, 0.015) for _ in range(2)]
    pts = []
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        px = x + sx * hw + dx[0 if sy < 0 else 1]
        py = y0 if sy < 0 else y1
        pts.append((px, py, z_top + min(0.0, dz[k])))
        pts.append((px - sx * 0.02, py, z_top + min(0.0, dz[k]) + 0.0))
        pts.append((px, py, z_top - DECK_T))
    # chamfer the long top edges: pull top points in a little along X, keep a lower full-width line
    top = [(p[0] - (0.02 if p[0] > x else -0.02), p[1], p[2]) for p in pts[0::3]]
    mid = [(p[0], p[1], p[2] - 0.025) for p in pts[0::3]]
    bot = pts[2::3]
    hull(m, top + mid + bot, slot)


def plank_run(m, x0, x1, y0, y1, z_top, slot, w=PLANK_W, jag=0.06):
    """Boards across Y from x0 to x1; board ends stagger a little so the edge is not ruler-straight."""
    n = max(1, round((x1 - x0) / w))
    w = (x1 - x0) / n
    xs = []
    for i in range(n):
        x = x0 + w * (i + 0.5)
        a = y0 + m.rnd.uniform(0.0, jag)
        b = y1 - m.rnd.uniform(0.0, jag)
        plank(m, x, w, a, b, z_top, slot)
        xs.append(x)
    return xs


def outward(p, c):
    v = Vector((p[0] - c[0], p[1] - c[1], 0.0))
    return v.normalized() if v.length > 1e-6 else Vector((1, 0, 0))


def offset(pts, c, d, z):
    """Push each outline point d metres away from centre c (radially), at height z."""
    out = []
    for p in pts:
        u = outward(p, c)
        out.append((p[0] + u.x * d, p[1] + u.y * d, z if not callable(z) else z(p)))
    return out


def scaled(pts, c, k, z, rnd=None, jit=0.0):
    out = []
    for p in pts:
        j = 1.0 + (rnd.uniform(-jit, jit) if rnd and jit else 0.0)
        out.append((c[0] + (p[0] - c[0]) * k * j, c[1] + (p[1] - c[1]) * k * j, z))
    return out


def lumpy_outline(rnd, rx, ry, n, lump=0.08, centre=(0.0, 0.0), rot=0.0, bulges=()):
    """Closed CCW outline: an ellipse with a few soft lumps (bulges = [(angle deg, extra fraction, width deg)])."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1.0 + rnd.uniform(-lump, lump)
        for ang, amt, wid in bulges:
            d = math.degrees(math.atan2(math.sin(a - math.radians(ang)), math.cos(a - math.radians(ang))))
            k += amt * math.exp(-(d / wid) ** 2)
        x, y = rx * k * math.cos(a), ry * k * math.sin(a)
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts.append((centre[0] + x * c - y * s, centre[1] + x * s + y * c))
    return pts


def tongue(m, p, u, z_rim, w, h, slot):
    """A tongue of turf hanging over the edge at rim point p, outward direction u (Vector, horizontal)."""
    t = Vector((-u.y, u.x, 0.0))
    P = Vector((p[0], p[1], z_rim))
    pts = [P + t * (w / 2) + u * 0.04, P - t * (w / 2) + u * 0.04,
           P + t * (w / 2) - u * 0.25, P - t * (w / 2) - u * 0.25,
           P + t * (w * 0.33) + u * 0.06 + Vector((0, 0, -h * 0.55)),
           P - t * (w * 0.3) + u * 0.06 + Vector((0, 0, -h * 0.6)),
           P + t * (w * 0.05) + u * 0.04 + Vector((0, 0, -h)),
           P + t * (w * 0.05) - u * 0.1 + Vector((0, 0, -h * 0.9))]
    hull(m, [tuple(q) for q in pts], slot)


def turf_mass(m, outline, z_top, skirt, rock_k=2, tongues=8, grass="Grass", dirt="Dirt", rock="Rock",
              top_fn=None, band_slot_fn=None, skip_tongue=None, cap_top=True, bottom=True):
    """Island body from a CCW outline (x, y): flat turf top at z_top with a softened rim, a dirt band set back under
    it, then a coarse rock skirt `skirt` = [(scale, dz below the dirt, jitter)] tapering to the bottom. Returns
    (top ring points, all rock points) for collision. top_fn(i) may lower a top point (a beach); band_slot_fn(i)
    overrides the turf band slot per edge (sand)."""
    n = len(outline)
    c = (sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n)
    zt = [z_top + (top_fn(i) if top_fn else 0.0) for i in range(n)]
    top = [(q[0], q[1], zt[i]) for i, q in enumerate(offset(outline, c, -0.07, 0.0))]
    rim = [(q[0], q[1], zt[i] - 0.07) for i, q in enumerate(offset(outline, c, 0.0, 0.0))]
    tb = [(q[0], q[1], zt[i] - TURF) for i, q in enumerate(offset(outline, c, -0.03, 0.0))]
    d0 = [(q[0], q[1], zt[i] - TURF - 0.02) for i, q in enumerate(offset(outline, c, -0.12, 0.0))]
    dv = [DIRT * (1.0 + m.rnd.uniform(-0.25, 0.25)) for _ in range(n)]
    d1 = [(q[0], q[1], zt[i] - TURF - dv[i]) for i, q in enumerate(offset(outline, c, -0.16, 0.0))]
    rings = [add_ring(m, r) for r in (top, rim, tb, d0, d1)]
    if cap_top:
        cap(m, rings[0], grass, fill=True)
    for k, slot in ((0, grass), (1, grass), (2, dirt), (3, dirt)):
        a, b = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            s = slot
            if band_slot_fn and k < 2:
                s = band_slot_fn(i) or slot
            m.face((a[i], a[j], b[j], b[i]), s)
    rock_pts = []
    if skirt:
        idx = coarse_indices(n, rock_k)
        base = [outline[i] for i in idx]
        z = zt[0] - TURF - DIRT
        prev_fine = rings[4]
        first = True
        prev = None
        for k, dz, jit in skirt:
            ring_pts = scaled(base, c, k, z - dz, m.rnd, jit)
            ring_pts = [(p[0], p[1], p[2] + m.rnd.uniform(-dz * 0.12, dz * 0.12)) for p in ring_pts]
            rock_pts += ring_pts
            r = add_ring(m, ring_pts)
            if first:
                bridge_fan(m, prev_fine, r, idx, rock)
                first = False
            else:
                bridge(m, prev, r, rock)
            prev = r
        if bottom:
            cap(m, prev, rock, up=False, fill=True)
    if tongues:
        step = n / tongues
        for t in range(tongues):
            i = int(t * step + m.rnd.uniform(0, step * 0.6)) % n
            if skip_tongue and skip_tongue(i):
                continue
            p = rim[i]
            u = outward(p, c)
            tongue(m, p, u, zt[i] - 0.03, m.rnd.uniform(0.45, 0.85), m.rnd.uniform(0.32, 0.5), grass)
    return top, rock_pts, c, rings[0]


def chunk_rock(m, centre, size, slot, yaw=0.0, bev=0.3, jit=0.08, top_cut=None):
    """Faceted boulder: a chamfered box (bevel = fraction of the smallest half size) turned by yaw, corners jittered.
    centre = (x, y, z of the middle); top_cut flattens the top at that height. Returns its points."""
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    b = bev * min(hx, hy, hz)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for ax in range(3):
                    q = [sx * hx, sy * hy, sz * hz]
                    q[ax] -= (sx, sy, sz)[ax] * b * (1.6 if ax == 2 else 1.0)
                    q = [v + m.rnd.uniform(-jit, jit) for v in q]
                    pts.append(q)
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    out = []
    for x, y, z in pts:
        z = centre[2] + z
        if top_cut is not None:
            z = min(z, top_cut)
        out.append((centre[0] + x * c - y * sn, centre[1] + x * sn + y * c, z))
    hull(m, out, slot)
    return out


def moss_lump(m, x, y, z, s, slot="Moss"):
    pts = [(x + s * math.cos(math.radians(a)) * m.rnd.uniform(0.8, 1.2),
            y + s * 0.8 * math.sin(math.radians(a)) * m.rnd.uniform(0.8, 1.2), z - 0.03) for a in range(0, 360, 60)]
    pts += [(x + s * 0.5 * math.cos(math.radians(a)), y + s * 0.4 * math.sin(math.radians(a)), z + s * 0.3)
            for a in (30, 150, 270)]
    hull(m, pts, slot)


def nail(m, x, y, z, r=0.03):
    """Flat square nail head, 12 triangles."""
    obox(m, (x, y, z + 0.004), (1, 0, 0), (0, 1, 0), (r * 1.6, r * 1.6, 0.02), "Nail")


# ---- plank bridge ---------------------------------------------------------------------------------------------------
def build_plank_straight():
    name = "SM_Span_Plank_Straight"
    m = Mesh(name, ["Plank", "Stringer", "Nail"], seed=11)
    hw = GRID_W / 2
    xs = plank_run(m, -2.0, 2.0, -hw + 0.12, hw - 0.12, 0.0, "Plank")
    for y in (-0.62, 0.62):                                                     # stringers under the planks
        box(m, -2.0, 2.0, y - 0.11, y + 0.11, -0.36, -DECK_T + 0.005, "Stringer", ch=0.03, jit=0.008)
    for s in (-1, 1):                                                           # kerbs on the edges
        y0, y1 = (hw - 0.14, hw) if s > 0 else (-hw, -hw + 0.14)
        box(m, -2.0, 2.0, y0, y1, -DECK_T - 0.02, KERB_H, "Stringer", ch=0.035, jit=0.006)
    for x in xs:                                                                # nail heads over the stringers
        for y in (-0.62, 0.62):
            nail(m, x + m.rnd.uniform(-0.03, 0.03), y, 0.0)
    for s in (-1, 1):
        y = s * (hw - 0.07)
        for x in (-1.5, -0.5, 0.5, 1.5):
            nail(m, x, y, KERB_H)
    cols = ucx_boxes(name, [(-2.0, 2.0, -hw + 0.14, hw - 0.14, -0.36, 0.0),
                            (-2.0, 2.0, -hw, -hw + 0.14, -0.36, KERB_H),
                            (-2.0, 2.0, hw - 0.14, hw, -0.36, KERB_H)], shrink=0.0)
    return [m.finish()] + cols


# ---- rope bridge ----------------------------------------------------------------------------------------------------
def sag(x, half=4.0, depth=ROPE_SAG):
    return -depth * (1.0 - (x / half) ** 2)


def build_plank_rope():
    name = "SM_Span_Plank_Rope"
    m = Mesh(name, ["Plank", "Rope", "Post"], seed=23)
    hw = GRID_W / 2
    n = 18
    w = 7.4 / n
    for i in range(n):                                       # planks follow the sag, a few with a small gap / skew
        x = -3.7 + w * (i + 0.5)
        z = sag(x)
        slope = 2 * ROPE_SAG * x / 16.0
        d = Vector((1.0, 0.0, slope)).normalized()
        yaw = m.rnd.uniform(-0.04, 0.04)
        ydir = Vector((-math.sin(yaw), math.cos(yaw), 0.0))
        length = 1.8 - m.rnd.uniform(0.0, 0.12)
        obox(m, (x, m.rnd.uniform(-0.04, 0.04), z - 0.045), d, ydir, (w - 0.06, length, 0.09), "Plank")
    xs = [-4.0 + 8.0 * i / 10 for i in range(11)]
    for y in (-0.82, 0.82):                                  # deck ropes under the plank ends
        limb(m, [(x, y, sag(x) - 0.1) for x in xs], [0.05] * len(xs), "Rope", n=5)
    rail_z = 0.95
    for y in (-1.0, 1.0):                                    # hand ropes, gentler sag
        limb(m, [(x * 0.99, y, rail_z + sag(x, depth=0.22)) for x in xs], [0.045] * len(xs), "Rope", n=5)
        for x in xs[1:-1]:                                   # hangers
            top = (x, y, rail_z + sag(x, depth=0.22))
            bot = (x, y * 0.84, sag(x) - 0.08)
            limb(m, [top, bot], [0.025, 0.025], "Rope", n=4)
    for sx in (-1, 1):                                       # end posts with knob tops and a cross beam under the deck
        for y in (-1.0, 1.0):
            x = sx * 3.95
            box(m, x - 0.13, x + 0.13, y - 0.13, y + 0.13, -0.6, 1.08, "Post", ch=0.04, jit=0.02)
            pts = [(x + 0.17 * math.cos(math.radians(a)), y + 0.17 * math.sin(math.radians(a)), 1.08)
                   for a in range(0, 360, 60)]
            pts += [(x + 0.1 * math.cos(math.radians(a + 30)), y + 0.1 * math.sin(math.radians(a + 30)), 1.3)
                    for a in range(0, 360, 60)]
            hull(m, pts, "Post")
            limb(m, [(x - sx * 0.02, y * 1.0, rail_z + 0.02), (x + sx * 0.02, y * 1.0, rail_z - 0.12)],
                 [0.085, 0.085], "Rope", n=6)                 # lashing
        box(m, sx * 3.95 - 0.14, sx * 3.95 + 0.14, -1.05, 1.05, -0.32, -0.08, "Post", ch=0.04, jit=0.01)
        plank(m, sx * 3.85, 0.3, -0.86, 0.86, 0.0, "Plank")   # end board flush with the bank at z = 0
    sets = []
    for k in range(4):
        x0, x1 = -4.0 + 2.0 * k, -2.0 + 2.0 * k
        z0, z1 = sag(x0), sag(x1)
        sets.append([(x, y, z + dz) for x, z in ((x0, z0), (x1, z1)) for y in (-0.88, 0.88) for dz in (0.0, -0.2)])
    return [m.finish()] + collision_hulls(name, sets)


# ---- stone arch -----------------------------------------------------------------------------------------------------
ARCH_A, ARCH_B, ARCH_SPRING = 2.2, 1.6, -1.2          # opening half-width, rise, springing height


def arch_deck(x):
    """Deck top height along the bridge."""
    ax = abs(x)
    if ax <= 0.6:
        return ARCH_TOP
    if ax <= 1.2:
        return ARCH_TOP - 0.05 * (ax - 0.6) / 0.6
    return (ARCH_TOP - 0.05) * (4.0 - ax) / 2.8


def intrados(x):
    return ARCH_SPRING + ARCH_B * math.sqrt(max(0.0, 1 - (x / ARCH_A) ** 2))


def build_stone_arch():
    name = "SM_Span_StoneArch"
    m = Mesh(name, ["Stone", "Cap", "Moss"], seed=37)
    hw = 1.5
    # elevation outline in (x, z), counter-clockwise seen from -Y
    deck_x = [4.0, 3.0, 2.0, 1.2, 0.6, -0.6, -1.2, -2.0, -3.0, -4.0]
    arch_n = 10
    arch = [(ARCH_A * math.cos(math.pi * i / arch_n), intrados(ARCH_A * math.cos(math.pi * i / arch_n)))
            for i in range(arch_n + 1)]                                         # +x -> -x over the top
    outline = [(-4.35, ARCH_SPRING), (-ARCH_A, ARCH_SPRING)] + arch[::-1][1:-1] + [(ARCH_A, ARCH_SPRING),
                                                                                    (4.35, ARCH_SPRING), (4.35, -0.12)]
    outline += [(x, arch_deck(x)) for x in deck_x] + [(-4.35, -0.12)]
    # note: arch[::-1] runs -x -> +x under... build loops
    loops = []
    for y in (-hw, hw):
        loops.append(add_ring(m, [(x + m.rnd.uniform(-0.0, 0.0), y, z) for x, z in outline]))
    cap(m, loops[0], "Stone", up=False, fill=True)
    cap(m, loops[1], "Stone", up=True, fill=True)
    bridge(m, loops[0], loops[1], "Stone")
    # voussoirs round the opening on both faces, keystone proud
    vn = 9
    for side in (-1, 1):
        yf = side * hw
        for i in range(vn):
            a0, a1 = math.pi * i / vn, math.pi * (i + 1) / vn
            key = i == vn // 2
            t_out = 0.42 if key else 0.32
            pts = []
            for a in (a0 + 0.015, a1 - 0.015):
                cx, cz = math.cos(a), math.sin(a)
                for r_add in (-0.02, t_out):
                    x = (ARCH_A + r_add) * cx
                    z = ARCH_SPRING + (ARCH_B + r_add) * cz
                    for yy in (yf - side * 0.06, yf + side * (0.09 if key else 0.05)):
                        pts.append((x, yy, z))
            if key:
                pts = [(p[0], p[1], p[2] + (0.12 if p[2] > ARCH_SPRING + ARCH_B + 0.2 else 0.0)) for p in pts]
            hull(m, pts, "Cap")
    # parapets: a wall along each edge following the deck, with a coping on top and end newels
    px = [-4.0, -3.0, -2.0, -1.2, -0.6, 0.6, 1.2, 2.0, 3.0, 4.0]
    for side in (-1, 1):
        y0, y1 = side * (hw - 0.3), side * hw
        if side < 0:
            y0, y1 = y1, y0
        rings = []
        for x in px:
            z = arch_deck(x)
            rings.append(add_ring(m, [(x, y0, z - 0.05), (x, y1, z - 0.05), (x, y1, z + 0.28), (x, y0, z + 0.28)]))
        cap(m, rings[0], "Stone", up=False)
        for a, b in zip(rings, rings[1:]):
            bridge(m, a, b, "Stone")
        cap(m, rings[-1], "Stone")
        # coping stones, one per segment, a touch wider than the wall
        for a, b in zip(px, px[1:]):
            za, zb = arch_deck(a) + 0.28, arch_deck(b) + 0.28
            ya, yb = y0 - 0.05, y1 + 0.05
            j = m.rnd.uniform(-0.015, 0.015)
            pts = [(a + 0.02, ya, za - 0.03), (a + 0.02, yb, za - 0.03), (b - 0.02, ya, zb - 0.03), (b - 0.02, yb, zb - 0.03),
                   (a + 0.05, ya + 0.04, za + 0.09 + j), (a + 0.05, yb - 0.04, za + 0.09 + j),
                   (b - 0.05, ya + 0.04, zb + 0.09 - j), (b - 0.05, yb - 0.04, zb + 0.09 - j)]
            hull(m, pts, "Cap")
        for x in (-4.1, 4.1):                                                   # newel stones at the ends
            pts = []
            for z, k in ((-0.1, 0.24), (0.5, 0.22), (0.62, 0.15)):
                pts += [(x + k * math.cos(math.radians(a + 45)), (y0 + y1) / 2 + k * math.sin(math.radians(a + 45)), z)
                        for a in range(0, 360, 90)]
            hull(m, pts, "Cap")
    # string course under the parapets, plinth along the piers and quoins at the corners: reads as masonry
    for side in (-1, 1):
        yi, yo = side * (hw - 0.02), side * (hw + 0.07)
        rings = []
        for x in [-4.35] + px[1:-1] + [4.35]:
            z = arch_deck(max(-4.0, min(4.0, x)))
            rings.append(add_ring(m, [(x, yi, z - 0.19), (x, yo, z - 0.17), (x, yo, z - 0.05), (x, yi, z - 0.03)]))
        cap(m, rings[0], "Cap", up=False)
        for r0, r1 in zip(rings, rings[1:]):
            bridge(m, r0, r1, "Cap")
        cap(m, rings[-1], "Cap")
        for sx in (-1, 1):
            xa, xb = sorted((sx * 4.38, sx * (ARCH_A + 0.05)))
            box(m, xa, xb, yi - side * 0.1 if side > 0 else yo, yo if side > 0 else yi + 0.1, ARCH_SPRING,
                ARCH_SPRING + 0.38, "Cap", ch=0.05, jit=0.02)
        for sx in (-1, 1):                                                       # quoins up the end corners
            z = ARCH_SPRING + 0.38
            k = 0
            while z < -0.25:
                h = min(0.34, -0.12 - z)
                long_x = 0.55 if k % 2 == 0 else 0.32
                xa, xb = sorted((sx * 4.4, sx * (4.4 - long_x)))
                box(m, xa, xb, (yi - side * 0.25) if side > 0 else yo, yo if side > 0 else (yi + 0.25),
                    z + 0.02, z + h, "Cap", ch=0.04, jit=0.015)
                z += h + 0.02
                k += 1
    # moss: draped over the plinth near the water and tufts on the parapets
    for x, side, w in ((-3.4, -1, 0.7), (3.1, 1, 0.8), (-2.7, 1, 0.55), (3.6, -1, 0.5)):
        y = side * (hw + 0.1)
        z = ARCH_SPRING + 0.38
        pts = [(x + w * 0.5 * math.cos(math.radians(a)), y + side * 0.03 * math.sin(math.radians(a)), z + 0.05)
               for a in range(0, 360, 60)]
        pts += [(x - w * 0.4, y + side * 0.03, z - 0.25), (x + w * 0.1, y + side * 0.03, z - 0.33),
                (x + w * 0.35, y + side * 0.03, z - 0.18), (x, y - side * 0.12, z + 0.05)]
        hull(m, pts, "Moss")
    for x, side in ((-2.4, 1), (1.6, -1), (3.2, 1), (-0.9, -1)):
        y = side * (hw - 0.15)
        moss_lump(m, x, y, arch_deck(x) + 0.37, 0.2)
    # collision
    S = 0.02
    sets = []
    for s in (-1, 1):                                                           # piers
        xa, xb = sorted((s * 4.35, s * ARCH_A))
        sets.append([(x, y, z) for x in (xa + S, xb - S) for y in (-hw + S, hw - S) for z in (ARCH_SPRING, 0.0)]
                    + [(s * 4.0, y, -0.02) for y in (-hw + S, hw - S)])
    for xa, xb in ((-4.0, -1.2), (-1.2, 1.2), (1.2, 4.0)):                       # deck slabs
        pts = []
        for x in (xa, xb, (xa + xb) / 2):
            for y in (-hw + S, hw - S):
                pts += [(x, y, arch_deck(x)), (x, y, arch_deck(x) - 0.45)]
        sets.append(pts)
    for s in (-1, 1):                                                           # parapets, one per half per side
        y0, y1 = sorted((s * (hw - 0.3), s * hw))
        for xa, xb in ((-4.0, 0.0), (0.0, 4.0)):
            xx = [x for x in px if xa <= x <= xb] + [0.0]
            sets.append([(x, y, arch_deck(x) + dz) for x in xx for y in (y0 + S, y1 - S) for dz in (0.0, 0.35)])
    return [m.finish(triangulate=True)] + collision_hulls(name, sets)


# ---- boardwalk ------------------------------------------------------------------------------------------------------
def stub_post(m, x, y, z_top, slot, r=0.13):
    """Stubby post from 0.3 m under the ground to under the deck, with a slanted cut top."""
    pts = []
    rot = m.rnd.uniform(0, 45)
    for z, k in ((-0.3, 1.0), (z_top - 0.06, 0.95), (z_top, 0.8)):
        for i in range(6):
            a = math.radians(rot + 60 * i)
            pts.append((x + r * k * math.cos(a), y + r * k * math.sin(a), z + (0.02 * math.cos(a) if z > 0 else 0)))
    hull(m, pts, slot)


def build_boardwalk_straight():
    name = "SM_Span_Boardwalk_Straight"
    m = Mesh(name, ["Plank", "Post"], seed=41)
    hw = GRID_W / 2
    plank_run(m, -2.0, 2.0, -hw + 0.02, hw - 0.02, BOARD_H, "Plank")
    for y in (-0.75, 0.75):                                                     # bearers
        box(m, -2.0, 2.0, y - 0.1, y + 0.1, BOARD_H - 0.27, BOARD_H - DECK_T + 0.005, "Post", ch=0.03, jit=0.006)
    for x in (-1.0, 1.0):                                                       # cross beams on the posts
        box(m, x - 0.11, x + 0.11, -0.92, 0.92, BOARD_H - 0.36, BOARD_H - 0.25, "Post", ch=0.03, jit=0.008)
        for y in (-0.75, 0.75):
            stub_post(m, x + m.rnd.uniform(-0.04, 0.04), y + m.rnd.uniform(-0.03, 0.03), BOARD_H - 0.33, "Post")
    return [m.finish()] + ucx_boxes(name, [(-2.0, 2.0, -hw, hw, 0.0, BOARD_H)], shrink=0.0)


def build_boardwalk_corner():
    """Mitred corner: boards across X on the -X leg, across Y on the +Y leg, meeting on the diagonal x + y = 0."""
    name = "SM_Span_Boardwalk_Corner"
    m = Mesh(name, ["Plank", "Post"], seed=43)
    n = 5
    w = 2.0 / n
    z1, z0 = BOARD_H, BOARD_H - DECK_T
    for i in range(n):                                                          # leg A (enters from -X): boards span Y
        a, b = -1.0 + w * i + GAP / 2, -1.0 + w * (i + 1) - GAP / 2
        y0 = -1.0 + 0.02 + m.rnd.uniform(0, 0.04)
        pts = ccw([(a, y0), (b, y0), (b, -b - 0.012), (a, -a - 0.012)])
        if -a - 0.012 - y0 > 0.05:
            _board(m, pts, z0, z1)
    for i in range(n):                                                          # leg B (leaves to +Y): boards span X
        a, b = -1.0 + w * i + GAP / 2, -1.0 + w * (i + 1) - GAP / 2
        x1 = 1.0 - 0.02 - m.rnd.uniform(0, 0.04)
        pts = ccw([(-a + 0.012, a), (x1, a), (x1, b), (-b + 0.012, b)])
        if x1 - (-b + 0.012) > 0.05:
            _board(m, pts, z0, z1)
    for y in (-0.75,):                                                          # bearers: an L under each leg
        box(m, -1.0, 0.85, y - 0.1, y + 0.1, BOARD_H - 0.27, z0 + 0.005, "Post", ch=0.03, jit=0.006)
    box(m, 0.65, 0.85, -0.85, 1.0, BOARD_H - 0.27, z0 + 0.005, "Post", ch=0.03, jit=0.006)
    box(m, -1.0, -0.4, 0.55, 0.75, BOARD_H - 0.27, z0 + 0.005, "Post", ch=0.03, jit=0.006)
    box(m, -0.75, -0.55, 0.3, 1.0, BOARD_H - 0.27, z0 + 0.005, "Post", ch=0.03, jit=0.006)
    for x, y in ((-0.5, -0.75), (0.75, -0.75), (0.75, 0.5), (-0.65, 0.65)):
        stub_post(m, x, y, BOARD_H - 0.27, "Post")
    return [m.finish()] + ucx_boxes(name, [(-1.0, 1.0, -1.0, 1.0, 0.0, BOARD_H)])


def _board(m, pts, z0, z1):
    """Board from a 2D outline, top edge chamfered in."""
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    dz = m.rnd.uniform(-0.01, 0.0)
    top = [(cx + (x - cx) * 0.96, cy + (y - cy) * 0.96, z1 + dz) for x, y in pts]
    mid = [(x, y, z1 - 0.025 + dz) for x, y in pts]
    bot = [(x, y, z0) for x, y in pts]
    hull(m, top + mid + bot, "Plank")


def build_boardwalk_ramp():
    name = "SM_Span_Boardwalk_Ramp"
    m = Mesh(name, ["Plank", "Post"], seed=47)
    L, H = 1.4, BOARD_H
    hw = GRID_W / 2
    n = 5
    w = L / n
    slope = H / L
    d = Vector((1.0, 0.0, slope)).normalized()
    for i in range(n):
        x = w * (i + 0.5)
        z = slope * x
        length = 1.96 - m.rnd.uniform(0, 0.06)
        obox(m, (x, 0, z - 0.05), d, (0, 1, 0), (w * math.sqrt(1 + slope ** 2) - GAP, length, 0.09), "Plank")
    plank_run(m, L, 2.0, -hw + 0.02, hw - 0.02, H, "Plank", w=0.3)                             # landing boards
    for y in (-0.75, 0.75):                                                    # sloped stringers
        pts = [(0.05, y + s, z) for s in (-0.09, 0.09) for z in (-0.05, 0.0)]
        pts += [(2.0, y + s, z) for s in (-0.09, 0.09) for z in (0.0, H - DECK_T)]
        pts += [(L, y + s, H - DECK_T) for s in (-0.09, 0.09)]
        hull(m, pts, "Post")
    box(m, 1.6, 1.82, -0.92, 0.92, -0.05, H - DECK_T - 0.01, "Post", ch=0.03, jit=0.008)   # support under the landing
    col = [(x, y, z) for y in (-hw, hw) for x, z in ((0.0, 0.0), (2.0, 0.0), (2.0, H), (L, H))]
    return [m.finish()] + collision_hulls(name, [col])


# ---- timber ramp ----------------------------------------------------------------------------------------------------
def build_ramp_wood():
    name = "SM_Span_Ramp_Wood"
    m = Mesh(name, ["Plank", "Frame", "Cleat"], seed=53)
    L, H = 4.0, 1.0
    hw = GRID_W / 2
    slope = H / L
    d = Vector((1.0, 0.0, slope)).normalized()
    n = 10
    w = L / n
    for i in range(n):
        x = w * (i + 0.5)
        z = slope * x
        length = 1.94 - m.rnd.uniform(0, 0.06)
        obox(m, (x, m.rnd.uniform(-0.02, 0.02), z - 0.05), d, (0, 1, 0),
             (w * math.sqrt(1 + slope ** 2) - GAP, length, 0.1), "Plank")
        if i % 2 == 1 and i < n - 1:                                            # cleats every 0.8 m
            obox(m, (x + w / 2, 0, slope * (x + w / 2) + 0.02), d, (0, 1, 0), (0.07, 1.7, 0.05), "Cleat")
    for s in (-1, 1):                                                           # side frames under the deck edge
        y = s * 0.78
        d2 = Vector((1.0, 0.0, slope)).normalized()
        obox(m, (2.47, y, slope * 2.47 - 0.2), d2, (0, 1, 0), (3.2, 0.16, 0.2), "Frame")   # sloped stringer
        for x, top in ((3.86, H - 0.1), (2.5, slope * 2.5 - 0.1), (1.2, slope * 1.2 - 0.1)):
            if top < 0.15:
                continue
            box(m, x - 0.09, x + 0.09, y - 0.09, y + 0.09, -0.02, top, "Frame", ch=0.03, jit=0.008)  # legs
        obox(m, (3.18, y + s * 0.1, 0.36), Vector((1.0, 0, 0.72)).normalized(), (0, 1, 0), (1.0, 0.07, 0.1), "Cleat")
        box(m, 3.86 - 0.11, 3.86 + 0.11, y - 0.11, y + 0.11, -0.04, 0.05, "Cleat", ch=0.02)   # foot pads
        box(m, 2.5 - 0.11, 2.5 + 0.11, y - 0.11, y + 0.11, -0.04, 0.05, "Cleat", ch=0.02)
    box(m, 3.8, 3.94, -0.86, 0.86, H - 0.36, H - 0.2, "Frame", ch=0.03, jit=0.008)   # cross beam at the top
    col = [(x, y, z) for y in (-hw, hw) for x, z in ((0.0, 0.0), (4.0, 0.0), (4.0, H))]
    return [m.finish()] + collision_hulls(name, [col])


# ---- stepping stones ------------------------------------------------------------------------------------------------
def build_stepping_stones():
    name = "SM_Span_SteppingStones"
    m = Mesh(name, ["Stone", "Wet", "Moss"], seed=59)
    sets = []
    xs = [-1.6, -0.8, 0.0, 0.8, 1.6]
    for k, x0 in enumerate(xs):
        x = x0 + m.rnd.uniform(-0.05, 0.05)
        y = m.rnd.uniform(-0.12, 0.12)
        rx, ry = m.rnd.uniform(0.3, 0.36), m.rnd.uniform(0.36, 0.46)
        top = 0.4 + m.rnd.uniform(-0.03, 0.02)
        rot = m.rnd.uniform(0, 60)
        n = 7
        base = poly_ring(n, rx, ry, 0.0, rot=rot, rnd=m.rnd, jitter=0.04)
        rings = []
        for z, k2 in ((top, 0.86), (top - 0.07, 1.0), (0.2, 1.08), (0.0, 1.16)):
            rings.append(add_ring(m, [(x + p[0] * k2, y + p[1] * k2, z) for p in base]))
        cap(m, rings[0], "Stone")
        bridge(m, rings[0], rings[1], "Stone")
        bridge(m, rings[1], rings[2], "Stone")
        bridge(m, rings[2], rings[3], "Wet")
        cap(m, rings[3], "Wet", up=False)
        if k in (0, 2, 3):                                                      # moss on a side near the waterline
            a = math.radians(rot + m.rnd.uniform(0, 360))
            mx, my = x + math.cos(a) * rx * 1.05, y + math.sin(a) * ry * 1.05
            moss_lump(m, mx, my, 0.22, 0.13)
        sets.append(shrink([(x + p[0] * k2, y + p[1] * k2, z) for z, k2 in ((top, 0.9), (0.0, 1.12)) for p in base], 0.02))
    return [m.finish()] + collision_hulls(name, sets)


# ---- islands --------------------------------------------------------------------------------------------------------
def skirt_rocks(m, c, rings, count, size, slot="Rock"):
    """Boulders half sunk into the skirt, spread evenly round it: each sits on a skirt point, pushed a little outward, so it bulges out."""
    out = []
    for k in range(count):
        ring = rings[k % len(rings)]
        p = ring[int((k + m.rnd.uniform(0.0, 0.5)) * len(ring) / count) % len(ring)]   # spread round the island
        u = outward(p, c)
        sz = size * m.rnd.uniform(0.75, 1.2)
        ctr = (p[0] - u.x * sz * 0.3, p[1] - u.y * sz * 0.3, p[2] - m.rnd.uniform(0.1, 0.3) * sz)
        out += chunk_rock(m, ctr, (sz, sz * 1.5, sz * 0.9), slot, yaw=math.degrees(math.atan2(u.y, u.x)) +
                          m.rnd.uniform(-20, 20), bev=0.35, jit=sz * 0.08)
    return out


def build_island_s():
    name = "SM_Span_Island_S"
    m = Mesh(name, ["Grass", "Dirt", "Rock"], seed=61)
    outline = lumpy_outline(m.rnd, 3.15, 2.7, 18, lump=0.05, rot=15,
                            bulges=((40, 0.12, 28), (160, -0.08, 25), (215, 0.09, 35), (300, -0.06, 20)))
    skirt = [(0.97, 0.1, 0.03), (0.92, 0.75, 0.06), (0.68, 1.5, 0.12), (0.34, 2.15, 0.14), (0.06, 2.55, 0.1)]
    top, rock, c, _ = turf_mass(m, outline, 0.0, skirt, rock_k=3, tongues=10)
    k = len(rock) // len(skirt)
    rings = [rock[i * k:(i + 1) * k] for i in range(len(skirt))]
    skirt_rocks(m, c, [rings[1]], 4, 0.85)
    col = shrink(top + rock)
    return [m.finish()] + collision_hulls(name, [col])


def build_island_l():
    name = "SM_Span_Island_L"
    m = Mesh(name, ["Grass", "Dirt", "Rock", "Sand"], seed=67)
    # lower terrace: the whole island, top 0.4 m below the upper; beach on the +X side
    low = lumpy_outline(m.rnd, 7.4, 6.2, 30, lump=0.05, centre=(2.5, 0.4), rot=-6,
                        bulges=((15, 0.08, 25), (100, -0.1, 18), (140, 0.1, 25), (250, 0.08, 30), (320, -0.1, 15)))
    c = (sum(p[0] for p in low) / len(low), sum(p[1] for p in low) / len(low))
    beach = []
    for p in low:
        ang = math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))
        beach.append(max(0.0, 1.0 - abs(ang - 5) / 55.0))
    n = len(low)
    is_sand = lambda i: beach[i] > 0.05 and beach[(i + 1) % n] > 0.05
    skirt = [(0.97, 0.12, 0.03), (0.93, 1.0, 0.05), (0.72, 2.1, 0.1), (0.42, 3.2, 0.13), (0.12, 4.1, 0.12)]
    # lower top: an inner grass disc plus a rim band that turns to sand on the beach side
    inner = scaled(low, c, 0.8, -BOARD_H)
    zl = -BOARD_H
    top, rock, _, ro = turf_mass(m, low, zl, skirt, rock_k=3, tongues=14, cap_top=False,
                             top_fn=lambda i: -0.16 * beach[i],
                             band_slot_fn=lambda i: "Sand" if is_sand(i) else None,
                             skip_tongue=lambda i: beach[i] > 0.0)
    ri = add_ring(m, inner)
    cap(m, ri, "Grass", fill=True)
    for i in range(n):
        j = (i + 1) % n
        m.face((ri[i], ri[j], ro[j], ro[i]), "Sand" if is_sand(i) else "Grass")
    # upper terrace: a smaller plateau centred on the pivot, its dirt side is the 0.4 m step
    up = lumpy_outline(m.rnd, 4.0, 3.3, 16, lump=0.06, rot=24,
                      bulges=((160, 0.1, 30), (300, 0.16, 22), (60, -0.18, 24), (230, -0.08, 18)))
    utop, _, _, _ = turf_mass(m, up, 0.0, [], tongues=8, bottom=False)
    k = len(rock) // len(skirt)
    rings = [rock[i * k:(i + 1) * k] for i in range(len(skirt))]
    skirt_rocks(m, c, [rings[1], rings[2]], 6, 1.4)
    sets = [shrink(utop + [(p[0], p[1], -BOARD_H - 0.05) for p in utop]), shrink(top + rock)]
    return [m.finish()] + collision_hulls(name, sets)


# ---- shore ----------------------------------------------------------------------------------------------------------
# (d, z) with d = distance out toward the water; bands: slot of the face from this point to the next
SHORE = [(-1.0, 0.0, "Grass"), (-0.12, 0.0, "Grass"), (0.06, -0.05, "Grass"), (0.24, -0.17, "Sand"),
         (0.36, -0.22, "Sand"), (0.8, -0.32, "Sand"), (1.3, -0.46, "Sand"), (1.65, -0.66, "Rock"),
         (2.0, -1.0, "Rock")]
SHORE_JIT = {2: 0.06, 3: 0.1, 4: 0.12, 5: 0.12, 6: 0.1}      # how far the transition lines wander between joints


def _shore_section(rnd, ends):
    out = []
    for k, (d, z, _) in enumerate(SHORE):
        j = 0.0 if ends else rnd.uniform(-SHORE_JIT.get(k, 0.0), SHORE_JIT.get(k, 0.0))
        zj = 0.0 if ends or k < 3 else rnd.uniform(-0.03, 0.03)
        out.append((d + j, z + zj))
    return out


def _shore_tongues(m, pos_fn, ts, rnd):
    """Soft turf tongues lying over the sand along the edge. pos_fn(t, d, z) -> world point; t along the edge (m or
    0..1 for the corner), d outward from the rim."""
    for t in ts:
        w = rnd.uniform(0.4, 0.7)
        reach = rnd.uniform(0.1, 0.22)
        sk = rnd.uniform(-0.25, 0.25) * w
        pts = []
        for tv in (t - w / 2, t + w / 2):
            pts += [pos_fn(tv, -0.15, 0.012), pos_fn(tv, 0.0, -0.02), pos_fn(tv, -0.1, -0.12)]
        for tv, f in ((t - w * 0.22 + sk, 1.0), (t + w * 0.22 + sk, 0.8)):
            pts += [pos_fn(tv, 0.12 + reach * f, -0.12 - reach * f * 0.25 + 0.02),
                    pos_fn(tv, 0.08 + reach * f, -0.2 - reach * f * 0.25)]
        hull(m, pts, "Grass")


def build_shore_straight():
    name = "SM_Span_Shore_Straight"
    m = Mesh(name, ["Grass", "Sand", "Rock"], seed=71)
    xs = [-2.0, -1.0, 0.0, 1.0, 2.0]
    secs = [_shore_section(m.rnd, x in (-2.0, 2.0)) for x in xs]
    bottom = -1.0
    rings = []
    for x, sec in zip(xs, secs):
        pts = [(x, -d, z) for d, z in sec] + [(x, 1.0, bottom)]
        rings.append(add_ring(m, pts))
    np_ = len(SHORE)
    for a, b in zip(rings, rings[1:]):
        for k in range(len(a)):
            k2 = (k + 1) % len(a)
            slot = SHORE[k][2] if k < np_ - 1 else "Rock"
            m.face((a[k], b[k], b[k2], a[k2]), slot)
    cap(m, rings[0], "Rock", up=False, fill=True)
    cap(m, rings[-1], "Rock", up=True, fill=True)
    _shore_tongues(m, lambda t, d, z: (t, -(0.06 + d), z), [-1.55, -0.95, -0.2, 0.45, 1.05, 1.6], m.rnd)
    for x, d, s in ((-1.1, 1.7, 0.55), (0.85, 1.85, 0.42), (1.55, 1.45, 0.3)):   # boulders in the shallows
        chunk_rock(m, (x, -d, -0.62 + s * 0.15), (s * 1.3, s, s * 0.75), "Rock", yaw=x * 40, jit=s * 0.08)
    land = [(x, y, z) for x in (-2.0, 2.0) for y, z in ((1.0, 0.0), (0.12, 0.0), (-0.06, -0.05), (1.0, bottom),
                                                         (-0.06, bottom))]
    beach = [(x, y, z) for x in (-2.0, 2.0) for y, z in ((-0.06, -0.05), (-0.24, -0.17), (-0.8, -0.32),
                                                          (-1.3, -0.46), (-2.0, -1.0), (-0.06, bottom))]
    return [m.finish()] + collision_hulls(name, [shrink(land, 0.02), shrink(beach, 0.02)])


def build_shore_corner():
    """Outer corner with its own land: the shore profile swept a quarter turn round C = (-1, 1), the inner corner of
    the land, with profile distance d at radius 1 + d. So the turf edge is a 1 m radius quarter circle through (0, 0)
    and the piece meets a straight ending at x = -1 (water -Y) and a straight turned +90 degrees starting at y = +1
    (water +X) with the same profile at both joints."""
    name = "SM_Span_Shore_Corner"
    m = Mesh(name, ["Grass", "Sand", "Rock"], seed=73)
    C = (-1.0, 1.0)
    angs = [-90.0 + 15.0 * i for i in range(7)]
    bottom = -1.0
    prof = SHORE[1:]                                               # SHORE[0] (d = -1) is the centre C itself
    rings = []
    for a in angs:
        sec = _shore_section(m.rnd, a in (-90.0, 0.0))[1:]
        u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        rings.append(add_ring(m, [(C[0] + u[0] * (1 + d), C[1] + u[1] * (1 + d), z) for d, z in sec]))
    top_c = m.bm.verts.new((C[0], C[1], 0.0))
    bot_c = m.bm.verts.new((C[0], C[1], bottom))
    for a, b in zip(rings, rings[1:]):
        m.face((top_c, a[0], b[0]), "Grass")
        for k in range(len(a) - 1):
            m.face((a[k], a[k + 1], b[k + 1], b[k]), prof[k][2])
        m.face((a[-1], bot_c, b[-1]), "Rock")
    m.face([bot_c, top_c] + list(rings[0]), "Rock")
    m.face([top_c, bot_c] + list(reversed(rings[-1])), "Rock")

    def pos(t, d, z):                                              # t = metres of arc along the turf edge
        a = -math.pi / 2 + t / 1.06
        rr = 1.06 + d
        return (C[0] + rr * math.cos(a), C[1] + rr * math.sin(a), z)
    _shore_tongues(m, pos, [0.4, 1.12], m.rnd)
    for ang, rr, s in ((-62.0, 2.75, 0.5), (-18.0, 2.55, 0.34)):  # boulders in the shallows
        u = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        chunk_rock(m, (C[0] + u[0] * rr, C[1] + u[1] * rr, -0.62 + s * 0.15), (s * 1.3, s, s * 0.75), "Rock",
                   yaw=ang + 90, jit=s * 0.08)
    land = [(C[0], C[1], 0.0), (C[0], C[1], bottom)]
    for a in angs:
        u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        for rr, z in ((0.88, 0.0), (1.06, -0.05)):
            land.append((C[0] + u[0] * rr, C[1] + u[1] * rr, z))
        land.append((C[0] + u[0] * 1.06, C[1] + u[1] * 1.06, bottom))
    beaches = []
    for half in (angs[:4], angs[3:]):
        pts = []
        for a in half:
            u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            pts += [(C[0] + u[0] * (1 + d), C[1] + u[1] * (1 + d), z) for d, z in
                    ((0.06, -0.05), (0.24, -0.17), (0.8, -0.32), (1.3, -0.46), (2.0, -1.0), (0.06, bottom))]
        beaches.append(shrink(pts, 0.02))
    return [m.finish(triangulate=True)] + collision_hulls(name, [shrink(land, 0.02)] + beaches)


# ---- waterfall ------------------------------------------------------------------------------------------------------
FALL_H = 4.0


def _sheet(m, rows, ys, thick, rnd, slot_fn):
    """Closed thin water sheet: rows = [(x, z)] along the flow, ys = columns across; per-vertex jitter in x."""
    F, B = [], []
    for i, (x, z) in enumerate(rows):
        i0, i1 = max(i - 1, 0), min(i + 1, len(rows) - 1)
        t = Vector((rows[i1][0] - rows[i0][0], 0.0, rows[i1][1] - rows[i0][1])).normalized()
        nrm = Vector((-t.z, 0.0, t.x))                                         # points up / out of the flow
        if nrm.z < 0 and nrm.x < 0:
            nrm = -nrm
        fr, br = [], []
        for j, y in enumerate(ys):
            jx = rnd.uniform(-0.05, 0.05) if 0 < i else 0.0
            p = Vector((x + jx * max(0.0, -t.z), y, z))
            fr.append(m.bm.verts.new(p))
            br.append(m.bm.verts.new(p - nrm * thick))
        F.append(fr)
        B.append(br)
    for i in range(len(rows) - 1):
        for j in range(len(ys) - 1):
            s = slot_fn(i, j)
            m.face((F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]), s)
            m.face((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]), s)
        for j in (0, len(ys) - 1):
            m.face((F[i][j], B[i][j], B[i + 1][j], F[i + 1][j]), slot_fn(i, 0))
    for i in (0, len(rows) - 1):
        for j in range(len(ys) - 1):
            m.face((F[i][j], F[i][j + 1], B[i][j + 1], B[i][j]), slot_fn(min(i, len(rows) - 2), j))


def build_waterfall():
    name = "SM_Span_Waterfall"
    m = Mesh(name, ["Water", "Streak", "Foam", "Rock", "Moss"], seed=79)
    hw = 1.35
    # rock lip and cliff behind the water: two big faceted pieces (lip block, cliff)
    lip = chunk_rock(m, (-0.6, 0.0, -0.75), (1.3, 2 * hw + 0.5, 1.2), "Rock", yaw=0, bev=0.25, jit=0.06, top_cut=-0.13)
    cliff = chunk_rock(m, (-0.65, 0.0, -2.75), (1.2, 2 * hw + 0.6, 2.9), "Rock", yaw=0, bev=0.2, jit=0.08)
    chunk_rock(m, (0.0, 0.1, -2.25), (0.55, 1.4, 0.4), "Rock", yaw=8, bev=0.35, jit=0.05)   # ledge the water breaks on
    # cheeks either side: three stacked boulders each, turned and stepped, mossy tops
    cheek_sets = []
    for s_ in (-1, 1):
        yc = s_ * (hw + 0.42)
        lo = chunk_rock(m, (-0.35, yc + s_ * 0.08, -3.4), (1.9, 1.05, 1.7), "Rock", yaw=s_ * 8, jit=0.07)
        mid = chunk_rock(m, (-0.5, yc, -1.75), (1.55, 0.95, 1.8), "Rock", yaw=-s_ * 6, jit=0.07)
        top_h = 0.55 if s_ > 0 else 0.3
        hi = chunk_rock(m, (-0.65, yc - s_ * 0.05, (top_h - 0.95) / 2), (1.25, 0.9, top_h + 1.0), "Rock",
                        yaw=s_ * 11, jit=0.06, top_cut=top_h)
        cheek_sets += [shrink(lo, 0.05), shrink(mid, 0.05), shrink(hi, 0.05)]
        moss_pad(m, (-0.62, yc - s_ * 0.05), top_h, 0.6)
        moss_lump(m, 0.25, yc, -0.95, 0.18)
    # the water: flat run to the lip, then a curtain falling a little out from the cliff
    rows = [(-1.25, -0.03), (-0.5, -0.015), (0.0, 0.0), (0.22, -0.08), (0.42, -0.38), (0.55, -0.9), (0.62, -1.7),
            (0.68, -2.6), (0.72, -3.5), (0.74, -FALL_H - 0.05)]
    ys = [-hw, -1.05, -0.92, -0.45, -0.3, 0.15, 0.32, 0.8, 0.95, hw]
    streak = {1, 3, 5, 7}
    _sheet(m, rows, ys, 0.08, m.rnd,
           lambda i, j: "Foam" if i == 2 else ("Streak" if j in streak and i >= 2 else "Water"))
    # foam at the foot: a broad flat pad plus puffs
    pad = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        pad.append((0.8 + 0.85 * math.cos(a) * m.rnd.uniform(0.85, 1.1), 1.5 * math.sin(a) * m.rnd.uniform(0.9, 1.05),
                    -FALL_H - 0.08))
    pad += [(0.8 + 0.55 * math.cos(2 * math.pi * i / 6), 1.1 * math.sin(2 * math.pi * i / 6), -FALL_H + 0.07)
            for i in range(6)]
    hull(m, pad, "Foam")
    for x, y, s in ((0.62, -0.75, 0.34), (0.78, 0.25, 0.4), (0.6, 0.95, 0.3), (1.25, -0.15, 0.26)):
        pts = [(x + s * math.cos(math.radians(a)), y + s * math.sin(math.radians(a)), -FALL_H) for a in range(0, 360, 60)]
        pts += [(x + s * 0.55 * math.cos(math.radians(a + 30)), y + s * 0.55 * math.sin(math.radians(a + 30)),
                 -FALL_H + s * 0.6) for a in range(0, 360, 120)]
        hull(m, pts, "Foam")
    cols = collision_hulls(name, [shrink(lip + cliff, 0.04)] + cheek_sets)
    return [m.finish()] + cols


def moss_pad(m, c, z, r):
    """A flat moss cushion over a rock top at height z."""
    pts = [(c[0] + r * math.cos(math.radians(a)) * m.rnd.uniform(0.85, 1.1),
            c[1] + r * 0.8 * math.sin(math.radians(a)) * m.rnd.uniform(0.85, 1.1), z - m.rnd.uniform(0.1, 0.3))
           for a in range(0, 360, 45)]
    pts += [(c[0] + r * 0.8 * math.cos(math.radians(a)), c[1] + r * 0.65 * math.sin(math.radians(a)), z + 0.07)
            for a in range(20, 380, 72)]
    hull(m, pts, "Moss")


# ---- pontoon --------------------------------------------------------------------------------------------------------
def build_pontoon():
    name = "SM_Span_Pontoon"
    m = Mesh(name, ["Plank", "Barrel", "Hoop", "Rope"], seed=83)
    plank_run(m, -1.5, 1.5, -1.42, 1.42, 0.0, "Plank", w=0.43)
    for y in (-1.25, 1.25):                                                    # frame under the boards
        box(m, -1.5, 1.5, y - 0.11, y + 0.11, -0.24, -DECK_T + 0.005, "Plank", ch=0.03, jit=0.008)
    for x in (-0.95, 0.95):
        box(m, x - 0.1, x + 0.1, -1.2, 1.2, -0.3, -0.2, "Plank", ch=0.03, jit=0.008)
    for x in (-0.95, 0.95):                                                    # barrels lying along Y under each beam
        for y in (-0.62, 0.62):
            r = 0.3
            n = 8
            loops = []
            prof = [(-0.5, 0.84), (-0.42, 0.97), (0.0, 1.03), (0.42, 0.97), (0.5, 0.84)]
            for t, k in prof:
                loops.append(add_ring(m, [(x + r * k * math.cos(2 * math.pi * i / n + 0.2), y + t,
                                            -0.42 + r * k * math.sin(2 * math.pi * i / n + 0.2)) for i in range(n)]))
            cap(m, loops[0], "Barrel", up=False)
            for a, b in zip(loops, loops[1:]):
                bridge(m, a, b, "Barrel")
            cap(m, loops[-1], "Barrel")
            for t in (-0.32, 0.32):                                            # hoops
                for i in range(n):
                    pass
                hl = []
                for dt in (-0.035, 0.035):
                    hl.append(add_ring(m, [(x + r * 1.03 * math.cos(2 * math.pi * i / n + 0.2), y + t + dt,
                                             -0.42 + r * 1.03 * math.sin(2 * math.pi * i / n + 0.2)) for i in range(n)]))
                bridge(m, hl[0], hl[1], "Hoop")
                inner = [add_ring(m, [(x + r * 0.96 * math.cos(2 * math.pi * i / n + 0.2), y + t + dt,
                                        -0.42 + r * 0.96 * math.sin(2 * math.pi * i / n + 0.2)) for i in range(n)])
                         for dt in (-0.035, 0.035)]
                bridge(m, inner[1], inner[0], "Hoop")
                bridge(m, hl[1], inner[1], "Hoop")
                bridge(m, inner[0], hl[0], "Hoop")
    # mooring ring on a cleat at the +X edge
    box(m, 1.22, 1.42, -0.1, 0.1, -0.02, 0.1, "Hoop", ch=0.02)
    rr, tr, n, k = 0.16, 0.03, 10, 5
    ring_loops = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c = Vector((1.52 + rr * math.cos(a) * 0.15, 0.0 + rr * math.sin(a), 0.05 - rr - rr * math.cos(a) * 0.0))
        cen = Vector((1.47, 0.0, -0.05)) + Vector((0.0, rr * math.cos(a), rr * math.sin(a)))
        u = Vector((0.0, math.cos(a), math.sin(a)))
        v = Vector((1.0, 0.0, 0.0))
        ring_loops.append(add_ring(m, [cen + (u * math.cos(2 * math.pi * j / k) + v * math.sin(2 * math.pi * j / k)) * tr
                                       for j in range(k)]))
    for i in range(n):
        bridge(m, ring_loops[i], ring_loops[(i + 1) % n], "Hoop")
    # rope coil on the deck, its end running to the ring
    for i, (rad, z) in enumerate(((0.3, 0.035), (0.22, 0.09))):
        pts = [(0.85 + rad * math.cos(2 * math.pi * j / 8), -0.75 + rad * math.sin(2 * math.pi * j / 8), z)
               for j in range(9)]
        limb(m, pts, [0.04] * len(pts), "Rope", n=5)
    limb(m, [(1.15, -0.75, 0.035), (1.38, -0.3, 0.04), (1.47, -0.12, 0.0)], [0.035] * 3, "Rope", n=5)
    return [m.finish()] + ucx_boxes(name, [(-1.5, 1.5, -1.5, 1.5, -0.3, 0.0)])


ASSETS = [
    Asset("SM_Span_Plank_Straight", build_plank_straight, PLANK_SLOTS),
    Asset("SM_Span_Plank_Rope", build_plank_rope, ROPE_SLOTS),
    Asset("SM_Span_StoneArch", build_stone_arch, ARCH_SLOTS),
    Asset("SM_Span_Boardwalk_Straight", build_boardwalk_straight, BOARD_SLOTS),
    Asset("SM_Span_Boardwalk_Corner", build_boardwalk_corner, BOARD_SLOTS),
    Asset("SM_Span_Boardwalk_Ramp", build_boardwalk_ramp, BOARD_SLOTS),
    Asset("SM_Span_Ramp_Wood", build_ramp_wood, RAMP_SLOTS),
    Asset("SM_Span_SteppingStones", build_stepping_stones, STEP_SLOTS),
    Asset("SM_Span_Island_S", build_island_s, ISLE_SLOTS),
    Asset("SM_Span_Island_L", build_island_l, ISLE_L_SLOTS),
    Asset("SM_Span_Shore_Straight", build_shore_straight, SHORE_SLOTS),
    Asset("SM_Span_Shore_Corner", build_shore_corner, SHORE_SLOTS),
    Asset("SM_Span_Waterfall", build_waterfall, FALL_SLOTS),
    Asset("SM_Span_Pontoon", build_pontoon, PONT_SLOTS),
]

NO_COLLISION = []
