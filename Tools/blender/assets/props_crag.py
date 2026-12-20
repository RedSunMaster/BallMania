"""Crag pack: cliffs, ledges and rock formations (general purpose, not themed). Replaces SM_Cliff_A/B/C.

Pieces are built from a few big faceted rock CHUNKS that overlap (not snapped): a chunk is the convex hull of a
jittered box or n-gon with chamfered edges (`chunk`, `rchunk`), turned and tipped a few degrees, so every face is a big
flat facet and no two line up. A dark slab sits a little back from the face at each seam between stacked layers, so
the strata show in the grooves between chunks. Walkable tops are exactly flat, under a turf slab that overhangs the
edge a little. The mesa is the exception: a lofted outline (`block`) with dipping bands, as mesas are layered.

Wall modules are 4 m long along X. The PLAY SIDE faces -Y and its face is about the plane y = 0 (the foot juts up to
0.35 m toward the player, the top leans back a little); the rock fills y = 0 .. depth behind it. At both joints
(x = +-2) everything is cut flat, so modules placed every 4 m line up; nothing goes past x = +-2. Rotate a module about
Z to run a wall another way. Pivot = base (z = 0) at the centre of the play-side face.

  * SM_Crag_Wall_A       4 x 2 x 4 m cliff wall, grass top.                                   1 hull.
  * SM_Crag_Wall_B       4 x 2.4 x 4 m wall with a bulge and a deep crack.                    1 hull.
  * SM_Crag_Wall_Tall    4 x 2.5 x 8 m wall for arena backs.                                  2 hulls.
  * SM_Crag_End_A        2 x 2 x 4 m rounded end of a wall run. Joint = the plane x = 0 (pivot x 0, y 0, z 0); the
                         rock rounds off toward -X. For the other end of a run, mirror it (scale X -1).  1 hull.
  * SM_Crag_Corner_Out   4 x 4 x 4 m outside (convex) corner. Pivot at the corner where the two play faces meet:
                         y = 0 (x -4..0, facing -Y) and x = 0 (y 0..4, facing +X). Walls continue from x = -4 and
                         from y = +4 (a wall turned 90 degrees).                               2 hulls.
  * SM_Crag_Corner_In    6 x 6 x 4 m inside (concave) corner. Pivot at the inner corner: play faces y = 0
                         (x -4..0, facing -Y) and x = 0 (y -4..0, facing -X), 2 m of rock behind both. Walls continue
                         from x = -4 and y = -4, so both corners keep a wall run on the 4 m grid.  2 hulls.
  * SM_Crag_Overhang_A   4 x 4 x 5 m cliff whose top juts 1.6 m out over the play side.          3 hulls.
  * SM_Crag_Ledge_A      4 x 3.5 x 1.5 m seven-sided rock shelf, flat light top, dark seam, three foot rocks (a low
                         one pokes out as a half step, top 0.55 m). Pivot base centre.  2 hulls (shelf, step).
  * SM_Crag_Steps_A      4 x 4 x 2 m: five 0.4 m terraces (0.8 m deep) rising toward -X from a foot at x = 0;
                         pivot = foot centre, so the climb faces +X. Under the 0.45 m step rule. The back
                         (x = -4) is cut flat: set it against a ledge or wall.  5 hulls.
  * SM_Crag_Pillar_A     3 x 2.5 x 6 m hoodoo pillar: narrowing foot, two widening blocks above, grassy perch ~2 m
                         across that follows the rock outline. Pivot base centre.   1 hull.
  * SM_Crag_Pillar_B     2 x 2 x 7.5 m wonky spire of six stacked rocks. Pivot base centre.         2 hulls.
  * SM_Crag_Arch_A       7.6 x 2.8 x 4.85 m natural arch along X: ~3 m wide, 3.2 m clear. Pivot base, centre of the
                         opening.                                                             3 hulls (legs, span).
  * SM_Crag_Mesa_A       10.4 x 8.6 x 7 m desert butte: talus skirt with boulders, a 7 m cliff and a 4.6 m shoulder,
                         banded red rock, pale caprock, flat sandy tops. Base centre. 2 hulls (skirt, body).
  * SM_Crag_SeaStack_A   4.7 x 4.5 x 8.75 m sea stack: foot rocks and a notch, three stepped column pieces with dark
                         seams, a slab leaning on the +X side, grassy cap. Base centre.  2 hulls.
  * SM_Crag_Cap_A        4 x 2 x 0.6 m grassy lip for a wall top. Pivot = centre of the top front edge (place it at
                         the wall top, z = wall height); turf hangs 0.35 m down the face. No collision.
"""
import math
from kit_lib import *
from props_palette import mi

# TUNE
MOD = 4.0               # module length along X, m
DEPTH = 2.0             # wall depth behind the play face, m
SINK = 0.15             # how far chunks reach below z = 0
JIT = 0.12              # jitter of chunk corners, m
TURF = 0.24             # thickness of the turf slab on a top, m
TURF_OUT = 0.1          # how far the turf overhangs the rock under it, m
STRATA_H = 0.36         # thickness of the dark strata slab at a seam, m
STRATA_IN = 0.06        # how far the strata slab sits back from the faces (it shows in the grooves), m
YAW = 7.0               # random turn of wall chunks about Z, degrees
TILT = 5.0              # random lean of wall chunks, degrees
SLOPE = 0.3             # most a chunk's front face leans back over its height, m
OVERLAP = 0.35          # how far stacked chunks reach into the one below, m
SHRINK = 0.04           # collision sits this far inside the visual, m

GRASS_SLOTS = {"Rock": mi("PropStoneMid"), "Strata": mi("PropStoneDark"), "Top": mi("PropGrass")}
STONE_SLOTS = {"Rock": mi("PropStoneMid"), "Top": mi("PropStoneLight")}
LEDGE_SLOTS = {"Rock": mi("PropStoneMid"), "Strata": mi("PropStoneDark"), "Top": mi("PropStoneLight")}
SPIRE_SLOTS = {"Rock": mi("PropStoneMid"), "Strata": mi("PropStoneDark")}
MESA_SLOTS = {"Rock": mi("PropClay"), "Strata": mi("PropStoneWarm"), "Top": mi("PropSandDark")}
STACK_SLOTS = {"Rock": mi("PropStoneMid"), "Strata": mi("PropStoneDark"), "Top": mi("PropGrass")}
CAP_SLOTS = {"Top": mi("PropGrass"), "Tip": mi("PropGrassTip"), "Dirt": mi("PropDirt")}


# ---- core helpers ---------------------------------------------------------------------------------------------------
def hull(m, pts, slot):
    """Convex hull of points as part of the mesh (one faceted chunk)."""
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    faces = [f for f in ret["geom"] if isinstance(f, bmesh.types.BMFace) and f.is_valid]
    for f in faces:
        f.material_index = m.slots.index(slot)
    return faces


def rot_z(deg, origin=(0.0, 0.0)):
    """Point transform: turn about Z by deg round origin (for corner arms built as wall runs)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda p: (origin[0] + p[0] * c - p[1] * s, origin[1] + p[0] * s + p[1] * c, p[2])


def chunk(m, box, slot, bev=(0.35, 0.3, 0.22), jit=JIT, clip_x=None, back=None, flat_top=False, dip=0.0,
          xf=None, paint_top=None, yaw=0.0, tilt=0.0, slope=0.0):
    """A chamfered, jittered box rock: box = (x0, x1, y0, y1, z0, z1). Every corner is cut into three points
    (pulled in by bev along x, y or z), so the hull has big main faces, chamfered edges and cut corners.
    clip_x (lo, hi): points past it are cut flat on that plane (module joints), with no y jitter there.
    back: y is cut flat at this value (the back of a wall). flat_top: the top is exactly z1 (walkable).
    dip: tilts the chunk's strata (z += dip * x) except on a flat top. xf: final transform.
    paint_top: slot for the faces that point up. yaw (degrees about Z) and tilt (degrees about X, + leans the top
    back toward +Y) turn the chunk about its centre, so faces stop lining up; slope pushes the top of the front
    face back by that many metres (a battered face). Returns the point list (for collision)."""
    x0, x1, y0, y1, z0, z1 = box
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    bx, by, bz = bev
    cyaw, syaw = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ctl, stl = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    pts = []
    for X, sx in ((x0, -1), (x1, 1)):
        for Y, sy in ((y0, -1), (y1, 1)):
            for Z, sz in ((z0, -1), (z1, 1)):
                for a in range(3):
                    p = [X - sx * bx * (a == 0), Y - sy * by * (a == 1), Z - sz * bz * (a == 2)]
                    if sy < 0 and sz > 0:
                        p[1] += slope
                    if yaw or tilt:
                        dx, dy, dz = p[0] - cx, p[1] - cy, p[2] - cz
                        dy, dz = dy * ctl + dz * stl, -dy * stl + dz * ctl
                        dx, dy = dx * cyaw - dy * syaw, dx * syaw + dy * cyaw
                        p = [cx + dx, cy + dy, cz + dz]
                    jx, jy, jz = (m.rnd.uniform(-jit, jit), m.rnd.uniform(-jit, jit), m.rnd.uniform(-jit, jit) * 0.6)
                    top = flat_top and sz > 0 and a != 2
                    if top:
                        jz = 0.0
                    elif sz > 0 or a == 2:
                        jz += dip * (p[0] - cx)
                    x = p[0] + jx
                    if clip_x and (x < clip_x[0] or x > clip_x[1]):
                        x = min(max(x, clip_x[0]), clip_x[1])
                        jy = 0.0
                    y = p[1] + jy
                    if back is not None:
                        y = min(y, back)
                    z = max(p[2] + jz, -SINK)
                    pts.append((x, y, z))
    if xf:
        pts = [xf(p) for p in pts]
    faces = hull(m, pts, slot)
    if paint_top:
        m.bm.normal_update()
        for f in faces:
            if f.is_valid and f.normal.z > 0.7:
                f.material_index = m.slots.index(paint_top)
    return pts


def rchunk(m, centre, z0, z1, r, slot, n=7, bev=0.3, bevt=0.25, rough=0.15, flat_top=False, lean=(0.0, 0.0),
           rot=None, paint_top=None, taper=0.92, ringjit=0.08, toptilt=0.0):
    """A chamfered n-sided rock column piece: four rings (foot in, full, full * taper, top in). r = (rx, ry).
    Each ring is turned and scaled a little on its own so the sides break into uneven facets. toptilt tips a
    non-flat top (metres of rise per metre along X)."""
    rot = m.rnd.uniform(0, 360) if rot is None else rot
    rx, ry = r
    angs = [rot + 360.0 * i / n + m.rnd.uniform(-12, 12) for i in range(n)]
    ks = [1 + m.rnd.uniform(-rough, rough) for _ in range(n)]
    pts = []
    rings = ((z0, bev, 1.0), (z0 + bev, 0.0, 1.0), (z1 - bevt, 0.0, taper), (z1, bevt * 1.2, taper))
    for ri, (z, shrink_r, sc) in enumerate(rings):
        twist = m.rnd.uniform(-6, 6)
        for a, k in zip(angs, ks):
            ar = math.radians(a + twist)
            kk = k * sc * (1 + m.rnd.uniform(-ringjit, ringjit))
            x = (rx * kk - shrink_r) * math.cos(ar)
            y = (ry * kk - shrink_r) * math.sin(ar)
            if ri == 3 and flat_top:
                zz = z
            elif ri == 0:
                zz = z
            else:
                zz = z + m.rnd.uniform(-0.07, 0.07) + (toptilt * x if ri >= 2 else 0.0)
            h = zz - z0
            pts.append((centre[0] + x + lean[0] * h, centre[1] + y + lean[1] * h, max(zz, -SINK)))
    faces = hull(m, pts, slot)
    if paint_top:
        m.bm.normal_update()
        for f in faces:
            if f.is_valid and f.normal.z > 0.7:
                f.material_index = m.slots.index(paint_top)
    return pts


def shrink(pts, d=SHRINK):
    """Pull points toward their centroid by d (xy) and the top down by d: collision a hair inside the visual."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    ztop = max(p[2] for p in pts)
    out = []
    for x, y, z in pts:
        vx, vy = x - cx, y - cy
        L = math.hypot(vx, vy) or 1.0
        out.append((x - vx / L * d, y - vy / L * d, min(z, ztop - d)))
    return out


# ---- lofted blocks (the mesa: sheer banded sides) -------------------------------------------------------------------
def block(m, base, levels, top=None, edge_slots=None, cap_bottom=True, jit=0.09, dip=(0.0, 0.0)):
    """Loft a rock block from a 2D outline.

    base   [(x, y, dx, dy, j)]: outline point (CCW seen from above), the direction offsets push it (unit outward, or
           (0, 0) for a point that must not move, e.g. the back of a wall) and its jitter scale (0 on module joints so
           neighbouring modules meet exactly).
    levels [(z, off, slot)]: rings bottom up; `off` pushes every point along its direction (+ = outward), `slot` paints
           the band from this ring up to the next. The last level's slot is ignored.
    top    slot of the top cap (None = the last band's slot).
    edge_slots {i: slot} paints the side faces of outline edge i (point i to i+1) on every band.
    dip (dx, dy) tilts the middle rings (z += dx * x + dy * y), so the strata dip instead of running level.
    Returns every vertex position (for collision)."""
    rnd, rings, pts_all = m.rnd, [], []
    nlev = len(levels)
    for k, (z, off, _) in enumerate(levels):
        ring = []
        for x, y, dx, dy, j in base:
            jj = rnd.uniform(-jit, jit) * j
            zj = 0.0 if k in (0, nlev - 1) else rnd.uniform(-0.05, 0.05) * j + dip[0] * x + dip[1] * y
            ring.append((x + dx * (off + jj), y + dy * (off + jj), z + zj))
        pts_all += ring
        rings.append(add_ring(m, ring))
    n = len(base)
    for k in range(nlev - 1):
        a, b, slot = rings[k], rings[k + 1], levels[k][2]
        for i in range(n):
            s = (edge_slots or {}).get(i, slot)
            m.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), s)
    if cap_bottom:
        cap(m, rings[0], levels[0][2], up=False, fill=True)
    cap(m, rings[-1], top or levels[-2][2], fill=True)
    return pts_all


def strata(z0, z1, off0, off1, bands, slot="Rock", band_slot="Strata", top_band=None):
    """Levels from z0 to z1 with the offset easing off0 -> off1 (batter), and strata bands.

    bands [(t, h, d)]: a band starting at fraction t of the height, h metres tall, pushed d metres (+ out, - in).
    top_band (slot, h, out): a final band (grass rim) of height h pushed `out` past the rock under it."""
    lv = []

    def off(z):
        return off0 + (off1 - off0) * (z - z0) / (z1 - z0)

    zt = z1 - (top_band[1] if top_band else 0.0)
    lv.append((z0, off(z0), slot))
    for t, h, d in sorted(bands):
        za = z0 + (zt - z0) * t
        lv.append((za, off(za), band_slot))           # step out/in into the band
        lv.append((za + 0.05, off(za) + d, band_slot))
        lv.append((za + h - 0.05, off(za + h) + d, slot))
        lv.append((za + h, off(za + h), slot))
    if top_band:
        s, h, out = top_band
        lv.append((zt, off(zt), s))
        lv.append((zt + 0.04, off(zt) + out, s))
    lv.append((z1, off(z1) + (top_band[2] if top_band else 0.0), slot))
    return lv


# ---- wall runs ------------------------------------------------------------------------------------------------------
def wall_run(m, xa, xb, H, depth, seams, fronts, splits, joints=(True, True), round_bev=0.8, xf=None,
             turf=None, turf_dz=0.0, bulge=None, crack=None, slopes=None, groups=None):
    """Cliff rock between xa and xb (play face ~ y 0, rock back to `depth`), built from chunks.

    seams  heights where one layer of chunks ends and the next starts (the top layer ends at H).
    fronts front y of each layer (negative = toward the player; the foot juts out, the top leans back).
    splits per layer, x positions where it splits into side-by-side chunks (they overlap 0.3 m).
    joints whether each end is a module joint (cut flat) or a free end (rounded with round_bev).
    bulge  (layer, x0, x1, y): one chunk of that layer pushed out to y.  crack (x, width): a gap in the upper layers
    with a dark chunk recessed at its back.  turf (x0, x1, cut0, cut1): where the turf runs (default the whole run),
    cutting it flat at an end when cut is True (corners, so two arms' turf meet edge to edge, not overlapping).
    slopes per layer (lo, hi) for the front lean (negative leans out: overhangs). groups: a list that gets each
    layer's points (collision per layer). Returns the points of every chunk (for collision)."""
    pts = []
    clip = (xa if joints[0] else -1e9, xb if joints[1] else 1e9)
    layers = len(seams) + 1
    bounds = [-SINK] + list(seams) + [H]
    for li in range(layers):
        top = li == layers - 1
        start = len(pts)
        xs = [xa] + sorted(splits[li]) + [xb]
        for ci in range(len(xs) - 1):
            a, b = xs[ci], xs[ci + 1]
            a0 = a - (0.45 if (ci == 0 and joints[0]) else (0.0 if ci == 0 else 0.3))
            b0 = b + (0.45 if (ci == len(xs) - 2 and joints[1]) else (0.0 if ci == len(xs) - 2 else 0.3))
            z0 = bounds[li] - (OVERLAP if li else 0.0)
            z1 = H - TURF * 0.5 if top else bounds[li + 1] + m.rnd.uniform(-0.25, 0.25)
            f = fronts[li] + m.rnd.uniform(-0.12, 0.12)
            if bulge and bulge[0] == li and a < (bulge[1] + bulge[2]) / 2 < b:
                f = bulge[3]
            bxa = round_bev if (ci == 0 and not joints[0]) else m.rnd.uniform(0.3, 0.5)
            bxb = round_bev if (ci == len(xs) - 2 and not joints[1]) else m.rnd.uniform(0.3, 0.5)
            by, bz = m.rnd.uniform(0.3, 0.45), m.rnd.uniform(0.2, 0.32)
            sl = slopes[li] if slopes else (0.05, SLOPE)
            kw = dict(clip_x=clip, back=depth, flat_top=top, xf=xf, yaw=m.rnd.uniform(-YAW, YAW),
                      tilt=0.0 if top else m.rnd.uniform(-TILT, TILT), slope=m.rnd.uniform(*sl),
                      dip=0.0 if top else m.rnd.uniform(-0.06, 0.06))
            if crack and li > 0 and a0 < crack[0] < b0:
                # split this chunk round the crack, a dark chunk filling its back
                cx, cw = crack
                pts += chunk(m, (a0, cx - cw / 2, f, depth + 0.3, z0, z1), "Rock", (bxa, by, bz), **kw)
                kw["yaw"] = m.rnd.uniform(-YAW, YAW)
                pts += chunk(m, (cx + cw / 2, b0, f, depth + 0.3, z0, z1), "Rock", (0.3, by, bz), **kw)
                chunk(m, (cx - cw, cx + cw, f + 0.5, depth, z0, z1 - 0.1), "Strata", (0.1, 0.1, 0.1),
                      jit=0.05, back=depth, xf=xf)
                continue
            pts += chunk(m, (a0, b0, f, depth + 0.3, z0, z1), "Rock", (max(bxa, bxb), by, bz), **kw)
        if groups is not None:
            groups.append(pts[start:])
        if not top:                                         # dark strata seam, set back so it shows in the grooves
            z = bounds[li + 1]
            f = max(fronts[li], fronts[li + 1]) + STRATA_IN
            ea = xa - (0.3 if joints[0] else -0.35)
            eb = xb + (0.3 if joints[1] else -0.35)
            chunk(m, (ea, eb, f, depth, z - STRATA_H / 2, z + STRATA_H / 2), "Strata", (0.12, 0.1, 0.06),
                  jit=0.06, clip_x=clip, back=depth, dip=m.rnd.uniform(-0.03, 0.03), xf=xf)
    # turf on top
    tf = fronts[-1] - TURF_OUT
    ea = xa - (0.3 if joints[0] else -0.2)
    eb = xb + (0.3 if joints[1] else -0.2)
    tclip = clip
    if turf:
        ea, eb = turf[0] - (0.3 if turf[2] else 0.0), turf[1] + (0.3 if turf[3] else 0.0)
        tclip = (turf[0] if turf[2] else -1e9, turf[1] if turf[3] else 1e9)
    tp = chunk(m, (ea, eb, tf, depth, H - TURF + turf_dz, H + turf_dz), "Top", (0.25 if not all(joints) else 0.12, 0.12, 0.08), jit=0.05,
               clip_x=tclip, back=depth, flat_top=True, xf=xf)
    pts += tp
    if groups is not None:
        groups[-1] += tp
    return pts


WALL_SEAMS = [1.5, 2.9]
WALL_FRONTS = [-0.3, -0.12, 0.0]


def build_wall_a():
    m = Mesh("SM_Crag_Wall_A", ["Rock", "Strata", "Top"], seed=401)
    pts = wall_run(m, -2.0, 2.0, 4.0, DEPTH, WALL_SEAMS, WALL_FRONTS, [[-0.3], [0.7], [-0.9]])
    return [m.finish()] + collision_hulls("SM_Crag_Wall_A", [shrink(pts)])


def build_wall_b():
    m = Mesh("SM_Crag_Wall_B", ["Rock", "Strata", "Top"], seed=417)
    pts = wall_run(m, -2.0, 2.0, 4.0, 2.4, [1.3, 2.8], [-0.3, -0.15, 0.0], [[0.4], [-0.2], [0.0]],
                   bulge=(1, -2.0, -0.2, -0.55), crack=(0.75, 0.3))
    return [m.finish()] + collision_hulls("SM_Crag_Wall_B", [shrink(pts)])


def build_wall_tall():
    m = Mesh("SM_Crag_Wall_Tall", ["Rock", "Strata", "Top"], seed=433)
    pts = wall_run(m, -2.0, 2.0, 8.0, 2.5, [2.0, 4.1, 6.1], [-0.4, -0.25, -0.1, 0.0],
                   [[0.2], [-0.8], [0.9], [-0.2]])
    lo = [p for p in pts if p[2] <= 4.4]
    hi = [p for p in pts if p[2] >= 3.8]
    return [m.finish()] + collision_hulls("SM_Crag_Wall_Tall", [shrink(lo), shrink(hi)])


def build_end():
    m = Mesh("SM_Crag_End_A", ["Rock", "Strata", "Top"], seed=449)
    pts = wall_run(m, -2.0, 0.0, 4.0, DEPTH, WALL_SEAMS, WALL_FRONTS, [[], [], []], joints=(False, True),
                   round_bev=0.75)
    return [m.finish()] + collision_hulls("SM_Crag_End_A", [shrink(pts)])


def build_corner_out():
    m = Mesh("SM_Crag_Corner_Out", ["Rock", "Strata", "Top"], seed=461)
    # arm A along the -Y face, x -4..0, rounded where it turns the corner
    a = wall_run(m, -4.0, 0.0, 4.0, DEPTH, WALL_SEAMS, WALL_FRONTS, [[-2.1], [-2.6], [-1.8]], joints=(True, False),
                 round_bev=0.6)
    # arm B: the same wall turned to face +X, covering y 0..4 (local x 0..4 -> world y; local y -> world -x)
    b = wall_run(m, 0.0, 4.0, 4.0, DEPTH, WALL_SEAMS, WALL_FRONTS, [[2.0], [1.4], [2.3]], joints=(False, True),
                 round_bev=0.6, xf=rot_z(90), turf=(2.0, 4.0, True, True))
    return [m.finish()] + collision_hulls("SM_Crag_Corner_Out", [shrink(a), shrink(b)])


def build_corner_in():
    m = Mesh("SM_Crag_Corner_In", ["Rock", "Strata", "Top"], seed=467)
    a = wall_run(m, -4.0, 0.3, 4.0, DEPTH, WALL_SEAMS, WALL_FRONTS, [[-2.0], [-1.2], [-2.6]], joints=(True, False),
                 round_bev=0.3)
    # arm B faces -X: local x -2..4 -> world y 2..-4, local y (depth) -> world +x
    b = wall_run(m, -2.0, 4.0, 4.0, DEPTH, WALL_SEAMS, WALL_FRONTS, [[1.6], [0.8, 2.6], [1.9]], joints=(True, True),
                 xf=rot_z(-90), turf_dz=-0.015)
    return [m.finish()] + collision_hulls("SM_Crag_Corner_In", [shrink(a), shrink(b)])


def build_overhang():
    """Cliff whose upper layers lean out, the top jutting 1.6 m over the play side (shade, frames)."""
    m = Mesh("SM_Crag_Overhang_A", ["Rock", "Strata", "Top"], seed=479)
    groups = []
    wall_run(m, -2.0, 2.0, 5.0, 2.4, [2.0, 3.3], [-0.1, -0.75, -1.55], [[-0.4], [0.5], [-0.6]],
             slopes=[(0.05, 0.25), (-0.5, -0.3), (-0.15, 0.0)], groups=groups)
    return [m.finish()] + collision_hulls("SM_Crag_Overhang_A", [shrink(g) for g in groups])


# ---- free-standing pieces -------------------------------------------------------------------------------------------
def turf_cap(m, ring, z0, z1, slot="Top", grow=1.07):
    """Turf slab that follows a column's top outline (ring: its points; only x, y are used): a little wider than the
    rock under it, with a chamfered rim, so the cap is never a square tile. Returns its points."""
    cx = sum(p[0] for p in ring) / len(ring)
    cy = sum(p[1] for p in ring) / len(ring)
    pts = []
    for z, k in ((z0, grow - 0.04), (z1 - 0.07, grow), (z1, grow - 0.07)):
        pts += [(cx + (p[0] - cx) * k, cy + (p[1] - cy) * k, z) for p in ring]
    hull(m, pts, slot)
    return pts


def build_ledge():
    """4 x 3 m flat rock shelf, 1.5 m high: an uneven seven-sided slab with a flat light top and a thick rim, a
    dark seam under it, and three foot rocks of different sizes tucked under it (one pokes out as a half step)."""
    m = Mesh("SM_Crag_Ledge_A", ["Rock", "Strata", "Top"], seed=487)
    foot = chunk(m, (-1.6, 0.3, -1.0, 0.8, -SINK, 0.95), "Rock", (0.45, 0.4, 0.3), yaw=12, tilt=4)
    foot += chunk(m, (-0.1, 1.5, -0.8, 1.05, -SINK, 0.85), "Rock", (0.4, 0.45, 0.3), yaw=-9, tilt=-5)
    step = chunk(m, (0.9, 2.1, -1.75, -0.75, -SINK, 0.55), "Rock", (0.3, 0.3, 0.2), yaw=24, tilt=6,
                 flat_top=True, paint_top="Top")                                  # low side rock: reads as a half step up
    rchunk(m, (0.05, 0.0), 0.62, 0.92, (1.75, 1.3), "Strata", n=7, bev=0.1, bevt=0.05, rough=0.08, rot=8,
           taper=1.0, ringjit=0.03)
    pts = rchunk(m, (0.05, 0.0), 0.78, 1.5, (2.05, 1.6), "Rock", n=7, bev=0.32, bevt=0.16, rough=0.1, rot=8,
                 flat_top=True, paint_top="Top", taper=1.0, ringjit=0.04)
    return [m.finish()] + collision_hulls("SM_Crag_Ledge_A", [shrink(pts + foot), shrink(step)])


def build_steps():
    """Five 0.4 m terraces climbing toward -X over 4 m. Each terrace is two chunks side by side (turned a little,
    their front edges staggered) reaching under the terrace above; the tops are exactly flat."""
    m = Mesh("SM_Crag_Steps_A", ["Rock", "Top"], seed=491)
    n, rise, run = 5, 0.4, 0.8
    cols = []
    for k in range(n):
        z1 = (k + 1) * rise
        z0 = -SINK if k == 0 else z1 - rise - 0.3
        split = m.rnd.uniform(-0.6, 0.6)
        pts = []
        for y0, y1 in ((-2.0, split + 0.25), (split - 0.25, 2.0)):
            xf = -k * run + m.rnd.uniform(-0.12, 0.08)
            pts += chunk(m, (-4.2, xf, y0, y1, z0, z1), "Rock", (0.3, 0.35, 0.14), jit=0.08, flat_top=True,
                         paint_top="Top", yaw=m.rnd.uniform(-5, 5), clip_x=(-4.0, 1.0), slope=0.0)
        cols.append(shrink(pts))
    return [m.finish()] + collision_hulls("SM_Crag_Steps_A", cols)


def build_pillar_a():
    """Hoodoo-like rock pillar: a foot that narrows to a waist, a chipped boulder at its side, then two blocks that
    widen again, each turned and nudged off the one below with a dark seam between, and a flat grassy perch
    (about 2 m across) that follows the top block's outline. Top-heavy, so it reads apart from the tapering sea
    stack and the stacked spire."""
    m = Mesh("SM_Crag_Pillar_A", ["Rock", "Strata", "Top"], seed=503)
    pts = rchunk(m, (0.0, 0.0), -SINK, 2.7, (1.2, 1.1), "Rock", n=6, bev=0.3, bevt=0.25, rough=0.14, rot=20,
                 taper=0.72, ringjit=0.1)
    pts += chunk(m, (0.55, 1.5, -1.0, 0.1, -SINK, 1.05), "Rock", (0.3, 0.3, 0.25), yaw=28, tilt=7)
    rchunk(m, (0.05, -0.05), 2.45, 2.8, (0.8, 0.74), "Strata", n=6, bev=0.06, bevt=0.05, rough=0.06, rot=5,
           taper=1.0, ringjit=0.03)
    pts += rchunk(m, (0.12, -0.08), 2.55, 4.45, (0.82, 0.78), "Rock", n=6, bev=0.25, bevt=0.2, rough=0.14,
                  rot=45, taper=1.18, ringjit=0.1, toptilt=0.05)
    rchunk(m, (0.0, 0.05), 4.2, 4.55, (0.92, 0.86), "Strata", n=6, bev=0.06, bevt=0.05, rough=0.06, rot=12,
           taper=1.0, ringjit=0.03)
    n = 7
    up = rchunk(m, (-0.1, 0.1), 4.3, 6.0 - TURF * 0.5, (1.05, 0.98), "Rock", n=n, bev=0.3, bevt=0.18,
                rough=0.12, rot=70, flat_top=True, taper=1.04, ringjit=0.08)
    pts += up
    pts += turf_cap(m, up[2 * n:3 * n], 6.0 - TURF, 6.0)
    return [m.finish()] + collision_hulls("SM_Crag_Pillar_A", [shrink(pts)])


def build_pillar_b():
    """Wonky spire: six stacked rocks, each smaller, turned, tipped and nudged off centre; the fourth is dark."""
    m = Mesh("SM_Crag_Pillar_B", ["Rock", "Strata"], seed=509)
    lo, hi = [], []
    z, cx, cy = -SINK, 0.0, 0.0
    sizes = [(0.8, 1.8), (0.68, 1.6), (0.58, 1.5), (0.5, 1.3), (0.42, 1.3), (0.3, 1.0)]
    for bi, (r, h) in enumerate(sizes):
        last = bi == len(sizes) - 1
        p = chunk(m, (cx - r, cx + r, cy - r * 0.9, cy + r * 0.9, z, z + h), "Strata" if bi == 3 else "Rock",
                  (r * 0.45, r * 0.4, h * (0.4 if last else 0.18)), jit=0.06, yaw=m.rnd.uniform(0, 90),
                  tilt=m.rnd.uniform(-6, 6))
        (lo if bi < 2 else hi).extend(p)
        cx += m.rnd.uniform(-0.12, 0.12)
        cy += m.rnd.uniform(-0.12, 0.12)
        z = z + h - 0.18
    return [m.finish()] + collision_hulls("SM_Crag_Pillar_B", [shrink(lo), shrink(hi)])


def build_arch():
    """Two legs of stacked chunks and a heavy span of three chunks with a faceted underside; turf along the top."""
    m = Mesh("SM_Crag_Arch_A", ["Rock", "Strata", "Top"], seed=521)
    cols = []
    for sx in (-1, 1):
        cx = sx * 2.6
        pts = chunk(m, (cx - 1.05, cx + 1.05, -1.2, 1.2, -SINK, 2.0), "Rock", (0.45, 0.45, 0.3),
                    yaw=m.rnd.uniform(-8, 8), tilt=m.rnd.uniform(-4, 4))
        chunk(m, (cx - 0.9, cx + 0.9, -1.0, 1.0, 1.75, 2.15), "Strata", (0.12, 0.12, 0.06), jit=0.05)
        pts += chunk(m, (cx - 0.95, cx + 0.95, -1.1, 1.1, 1.75, 3.6), "Rock", (0.4, 0.4, 0.3),
                     yaw=m.rnd.uniform(-10, 10), tilt=m.rnd.uniform(-4, 4), dip=-sx * 0.05)
        cols.append(shrink(pts))
    span = []
    span += chunk(m, (-3.6, -0.9, -1.1, 1.1, 2.85, 4.5), "Rock", (0.5, 0.35, 0.45), dip=0.05, yaw=4)
    span += chunk(m, (0.9, 3.6, -1.1, 1.1, 2.85, 4.5), "Rock", (0.5, 0.35, 0.45), dip=-0.05, yaw=-5)
    span += chunk(m, (-1.5, 1.5, -1.0, 1.0, 3.2, 4.6), "Rock", (0.45, 0.3, 0.3), yaw=3)
    chunk(m, (-3.4, 3.4, -0.98, 0.98, 3.55, 3.85), "Strata", (0.2, 0.12, 0.06), jit=0.05)
    span += chunk(m, (-3.3, 3.3, -1.05, 1.05, 4.6 - TURF + 0.05, 4.85), "Top", (0.3, 0.15, 0.08), jit=0.05,
                  flat_top=True)
    cols.append(shrink(span))
    return [m.finish()] + collision_hulls("SM_Crag_Arch_A", cols)


def mesa_outline(rnd, cx, cy, rx, ry, n, gullies, rot):
    out = []
    for i in range(n):
        a = math.radians(rot + 360.0 * i / n + rnd.uniform(-8, 8))
        k = (0.78 if i in gullies else 1.0) * (1 + rnd.uniform(-0.1, 0.1))
        out.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), math.cos(a), math.sin(a), 1.0))
    return out


def build_mesa():
    """Desert butte: a sloping talus skirt with fallen boulders, a main cliff 7 m tall and a lower shoulder 4.6 m
    tall beside it, both banded (red rock, pale sandstone) at the same heights with a slight dip, cut by gullies,
    under a jutting pale caprock and a flat sandy top."""
    m = Mesh("SM_Crag_Mesa_A", ["Rock", "Strata", "Top"], seed=541)
    skirt = rchunk(m, (0.0, 0.0), -SINK, 2.0, (5.0, 4.0), "Strata", n=9, bev=1.6, bevt=1.0, rough=0.12, rot=15,
                   taper=0.86)
    for i in range(4):                                      # fallen boulders half buried in the talus
        a = math.radians(30 + i * 90 + m.rnd.uniform(-25, 25))
        r = m.rnd.uniform(0.7, 1.0)
        cx, cy = 4.4 * math.cos(a), 3.5 * math.sin(a)
        chunk(m, (cx - r, cx + r, cy - r * 0.8, cy + r * 0.8, -SINK - 0.3, r * 1.1), "Rock",
              (r * 0.5, r * 0.45, r * 0.4), jit=0.08, yaw=m.rnd.uniform(0, 90), tilt=m.rnd.uniform(-12, 12))
    dip = (0.035, 0.02)
    main = mesa_outline(m.rnd, 0.7, 0.35, 3.2, 2.6, 9, {2, 6}, 10)
    lv = strata(1.4, 7.0, 0.2, -0.2, [(0.1, 0.25, 0.03), (0.34, 0.8, -0.03), (0.74, 0.2, 0.03)],
                top_band=("Strata", 0.55, 0.28))
    body = block(m, main, lv, top="Top", jit=0.2, dip=dip)
    side = mesa_outline(m.rnd, -1.9, -0.9, 2.3, 1.9, 8, {3}, 40)
    lv = strata(1.4, 4.6, 0.15, -0.1, [(0.16, 0.42, 0.03), (0.58, 1.1, -0.03)], top_band=("Strata", 0.45, 0.22))
    body += block(m, side, lv, top="Top", jit=0.18, dip=dip)
    return [m.finish(triangulate=True)] + collision_hulls("SM_Crag_Mesa_A", [shrink(skirt), shrink(body)])


def build_sea_stack():
    """Sea stack: tipped foot rocks and a cut-in notch, then three broken column pieces stacked up, each narrower,
    turned and stepped off the one below with a dark seam at each break, one big slab split off and leaning on the
    +X side, and a grass cap that follows the top's outline."""
    m = Mesh("SM_Crag_SeaStack_A", ["Rock", "Strata", "Top"], seed=557)
    H = 8.75
    foot = chunk(m, (-2.0, 0.5, -1.9, 0.9, -SINK, 0.75), "Rock", (0.6, 0.55, 0.35), yaw=18, tilt=-4)
    foot += chunk(m, (-0.5, 2.0, -1.1, 1.9, -SINK, 0.95), "Rock", (0.55, 0.6, 0.35), yaw=-14, tilt=5)
    foot += chunk(m, (-1.35, 1.3, -1.3, 1.25, 0.3, 1.7), "Rock", (0.4, 0.4, 0.2), yaw=-6)
    col = []
    # (centre, z0, z1, r, n, rot): each piece narrower and stepped off the last
    pieces = [((0.1, 0.0), 1.35, 4.0, (1.8, 1.6), 7, 10),
              ((0.3, -0.2), 3.8, 6.4, (1.5, 1.35), 6, 35),
              ((-0.15, 0.15), 6.2, H - TURF * 0.5, (1.25, 1.15), 6, 70)]
    up = None
    for i, (c, z0, z1, r, n, rot) in enumerate(pieces):
        last = i == len(pieces) - 1
        up = rchunk(m, c, z0, z1, r, "Rock", n=n, bev=0.3, bevt=0.22 if last else 0.3, rough=0.13, rot=rot,
                    flat_top=last, taper=0.95 if last else 0.9, ringjit=0.1, toptilt=0.0 if last else 0.07)
        col += up
        if not last:                                        # dark seam at the break, set in so it shows as a groove
            rchunk(m, c, z1 - 0.25, z1 + 0.1, (r[0] * 0.8, r[1] * 0.8), "Strata", n=6, bev=0.06, bevt=0.05,
                   rough=0.06, rot=rot + 15, taper=1.0, ringjit=0.03)
    col += chunk(m, (1.2, 2.1, -1.25, 0.55, 1.0, 5.4), "Rock", (0.3, 0.35, 0.5), yaw=-12, tilt=-6, slope=0.25,
                 dip=0.08)                                  # the slab split off the side
    col += turf_cap(m, up[2 * 6:3 * 6], H - TURF, H, grow=1.09)
    return [m.finish()] + collision_hulls("SM_Crag_SeaStack_A", [shrink(foot), shrink(col)])


def build_cap():
    """Grassy lip for a wall top: a turf slab over a dirt layer that shows along the face, uneven turf tongues
    hanging over the edge, and a few low grass mounds."""
    m = Mesh("SM_Crag_Cap_A", ["Top", "Tip", "Dirt"], seed=563)
    clip = (-2.0, 2.0)
    chunk(m, (-2.3, 2.3, -0.1, 2.3, -0.42, -0.1), "Dirt", (0.1, 0.1, 0.08), jit=0.04, clip_x=clip, back=DEPTH)
    chunk(m, (-2.3, 2.3, -0.16, 2.3, -0.18, 0.0), "Top", (0.1, 0.1, 0.06), jit=0.04, clip_x=clip, back=DEPTH,
          flat_top=True)
    x = -1.95
    while x < 1.6:                                          # tongues of turf hanging over the face
        w = min(m.rnd.uniform(0.45, 0.9), 1.95 - x)
        h = m.rnd.uniform(0.15, 0.38)
        t = x + w * m.rnd.uniform(0.35, 0.65)
        y = -0.2
        pts = [(x, y, -0.06), (x + w, y, -0.06), (x, 0.08, -0.06), (x + w, 0.08, -0.06),
               (x + w * 0.15, y + 0.02, -0.06 - h * 0.55), (x + w * 0.85, y + 0.02, -0.06 - h * 0.55),
               (t, y + 0.06, -0.06 - h), (t, y + 0.16, -0.02 - h)]
        hull(m, pts, "Top")
        x += w + m.rnd.uniform(0.05, 0.3)
    for cx in (-1.2, 0.3, 1.4):                             # low grass mounds on top
        cx, cy = cx + m.rnd.uniform(-0.3, 0.3), m.rnd.uniform(0.4, 1.5)
        r, h = m.rnd.uniform(0.32, 0.42), m.rnd.uniform(0.12, 0.17)
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * 0.8 * math.sin(math.radians(a)), -0.03)
               for a in range(0, 360, 60)]
        pts += [(cx + r * 0.5 * math.cos(math.radians(a)), cy + r * 0.4 * math.sin(math.radians(a)), h * 0.8)
                for a in (30, 150, 270)]
        pts.append((cx, cy, h))
        hull(m, pts, "Tip")
    return [m.finish()]


ASSETS = [
    Asset("SM_Crag_Wall_A", build_wall_a, GRASS_SLOTS),
    Asset("SM_Crag_Wall_B", build_wall_b, GRASS_SLOTS),
    Asset("SM_Crag_Wall_Tall", build_wall_tall, GRASS_SLOTS),
    Asset("SM_Crag_End_A", build_end, GRASS_SLOTS),
    Asset("SM_Crag_Corner_Out", build_corner_out, GRASS_SLOTS),
    Asset("SM_Crag_Corner_In", build_corner_in, GRASS_SLOTS),
    Asset("SM_Crag_Overhang_A", build_overhang, GRASS_SLOTS),
    Asset("SM_Crag_Ledge_A", build_ledge, LEDGE_SLOTS),
    Asset("SM_Crag_Steps_A", build_steps, STONE_SLOTS),
    Asset("SM_Crag_Pillar_A", build_pillar_a, GRASS_SLOTS),
    Asset("SM_Crag_Pillar_B", build_pillar_b, SPIRE_SLOTS),
    Asset("SM_Crag_Arch_A", build_arch, GRASS_SLOTS),
    Asset("SM_Crag_Mesa_A", build_mesa, MESA_SLOTS),
    Asset("SM_Crag_SeaStack_A", build_sea_stack, STACK_SLOTS),
    Asset("SM_Crag_Cap_A", build_cap, CAP_SLOTS),
]

NO_COLLISION = ["SM_Crag_Cap_A"]
