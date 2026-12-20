"""Vista pack: backdrops, sky pieces and floating islands (general purpose, not themed). Replaces SM_Cloud_A/B.

Backdrop pieces are huge and plain (a few hundred to ~2000 triangles), have no collision and use slots meant to sit in
height fog. Clouds are merged faceted icospheres (convex hulls) with flattened bottoms; faces pointing down and the
bottom quarter of the sides get the Shade slot (a light blue-grey, PropVistaCloudShade), so every cloud has a
cool belly (CLOUD_BELLY). For a storm sky, override a cloud's Cloud / Shade slots with
MI_Kit_PropStoneMid / MI_Kit_PropStoneDark in the level (no separate mesh). Ring pieces wrap 90 degrees about the
pivot: place four at the same point, turned 0 / 90 / 180 / 270 degrees, for a seamless full ring (heights and jitter
repeat every 90 degrees, so the ends meet exactly). Front faces +X unless said.

Backdrops (no collision):
  * SM_Vista_HillRing_Near   90 degree arc (-45..+45 degrees about +X) of rolling green hills, crest about 120 m
                             from the pivot; 102..160 m band, up to ~19 m high. Pivot = ring centre at ground.
  * SM_Vista_HillRing_Far    the same, taller blue-green hills at 228..300 m, up to ~44 m. Pivot = ring centre.
  * SM_Vista_Mountain_A      ~125 x 120 x 94 m faceted peak with a shoulder and foothill, grassy foot. Base centre
                             (sinks 4 m below z 0).
  * SM_Vista_Mountain_Snow   ~130 x 150 x 114 m twin peaks side by side along Y, jagged snow caps. Base centre.
  * SM_Vista_TreeLine        ~44 x 4.3 x 11.6 m strip for forest edges: a back row of grounded round crowns (some
                             with a second crown on top) and three-tier pines (Pine slot), a front row of low bushes,
                             flat back (-X). Pivot = base centre. Place every 40 m along Y (the ends overlap a little).
  * SM_Vista_SeaHorizon      800 m sea disc, 0.1 m of facet wobble, lighter shallow water out to ~110 m.
                             Pivot = centre at the water line.
  * SM_Vista_CloudCard_A     58 x 5.3 x 14 m flat-backed (-X) cloud bank for the horizon. Base centre.
  * SM_Vista_CloudPuff_A     10 x 8 x 4.6 m puffy cloud: a flat pancake under 5 domes. Pivot = centre of the underside.
  * SM_Vista_CloudPuff_B     5.6 x 4.1 x 2.5 m small cloud: pancake under 3 domes. Pivot = centre of the underside.
  * SM_Vista_SunDisc         29 x 1.5 x 29 m sun disc with a ring of 12 chunky rays, facing +X. Pivot = centre.
  * SM_Vista_Rainbow         ~91 x 11 x 44 m six-band rainbow arc (radius 40 m, 1.6 m thick) standing in the YZ
                             plane (faces +X), cloud puffs at its feet. Pivot = base centre; the ends sink 5 m.
Play pieces (convex UCX hulls a little inside the visual; walkable tops exactly flat at z = 0 where said):
  * SM_Vista_CloudTerrace    8.6 x 9 x 3 m cloud platform, flat wobbly top (r ~3.1 m) at z 0 ringed by puffs whose
                             flat tops sit 6 cm below it. Pivot = centre of the top. 1 hull (top, rim slope, belly).
  * SM_Vista_StormDome       15 x 15 x 6.5 m dark storm-cloud dome (smooth walkable cap, 6 m base radius, 4 m high)
                             ringed by 8 puffs, brass rod socket on top with a glowing band and spark tip (top 6.55 m).
                             Pivot = centre of the underside. 2 hulls (dome wrapping the puffs, rod).
  * SM_Vista_Island_Float_A  12 x 10 x 10 m floating island: flat grass top at z 0 with a dripping turf edge, dirt
                             band, inverted rock cone with jutting rocks, dangling roots. Pivot = centre of the top. 2 hulls.
  * SM_Vista_Island_Float_B  6 x 5 x 6 m small rock island, two tiers: main top z 0, upper tier +0.4 m (one ball
                             step). Pivot = centre of the main top. 3 hulls.
  * SM_Vista_Beanstalk_Segment  2.7 x 2.7 x 4 m twisting stalk (core r 1.05 m), three spiral ridges; turns
                             120 degrees over its height, so segments stack end to end every 4 m with no seam (ridge ends poke 0.14 m past each end,
                             into the next segment). Pivot = base centre. 1 hull (r 1.15 m).
  * SM_Vista_Beanstalk_Top   5.2 x 2.8 x 6.1 m tapering tip ending in a thick fiddlehead curl, with a sprout leaf; sits on
                             a segment. Pivot = base centre. 1 hull (the lower stalk).
  * SM_Vista_Beanstalk_Leaf  5 x 3 x 0.5 m flat leaf platform along +X, flat top at z 0, midrib and side veins
                             painted in. Pivot = stem attach point (place it on the stalk surface, ~1.1 m from the
                             stalk axis). 1 hull.
"""
import math
from kit_lib import *
from props_palette import mi

# TUNE
SHADE_DOWN = -0.2        # cloud faces whose normal z is below this get the Shade slot
HILL_JIT = 0.15           # hill grid jitter, fraction of a cell (more looks crumpled)
HILL_SINK = 1.5           # how far hill rings dip below z 0 at their inner and outer edges, m
SEA_R = 400.0             # sea disc radius, m
SHALLOW_R = 95.0          # mean radius of the shallow-water patch, m
TERRACE_TOP_R = 3.1       # cloud terrace walkable top radius, m
CLOUD_BELLY = 0.25        # bottom fraction of a cloud's height painted in the Shade slot
RIM_DROP = 0.06           # cloud terrace rim puffs sit this far below the top, m
STALK_R = 1.05            # beanstalk core radius, m
STALK_H = 4.0             # segment height, m
STALK_TWIST = 120.0       # twist per segment, degrees (must be a multiple of 360 / RIDGES)
RIDGES = 3
SHRINK = 0.05             # collision sits this far inside the visual, m
SNOW_FROM = 2             # Mountain_Snow: first height band (of 6) that is part snow
TREE_PINE_CHANCE = 0.3    # share of back-row trees in the tree line that are pines


# ---- generic helpers -----------------------------------------------------------------------------------------------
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


_ICO = {}


def unit_ico(sub):
    if sub not in _ICO:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        _ICO[sub] = [v.co.copy() for v in bm.verts]
        bm.free()
    return _ICO[sub]


def puff_points(rnd, centre, radii, sub=2, rough=0.06, zmin=None, zmax=None, xmin=None):
    """Points of a lumpy, randomly spun icosphere; zmin / zmax / xmin flatten it into flat bottoms, tops or backs."""
    spin = rnd.uniform(0, 2 * math.pi)
    c, s = math.cos(spin), math.sin(spin)
    out = []
    for p in unit_ico(sub):
        x, y = p.x * c - p.y * s, p.x * s + p.y * c
        k = 1 + rnd.uniform(-rough, rough)
        q = [centre[0] + radii[0] * x * k, centre[1] + radii[1] * y * k, centre[2] + radii[2] * p.z * k]
        if zmin is not None:
            q[2] = max(q[2], zmin)
        if zmax is not None:
            q[2] = min(q[2], zmax)
        if xmin is not None:
            q[0] = max(q[0], xmin)
        out.append(tuple(q))
    return out


def puff(m, rnd, centre, radii, slot="Cloud", **kw):
    return hull(m, puff_points(rnd, centre, radii, **kw), slot)


def retint(m, rule, recalc=True):
    """Re-slot faces by rule(face, current_slot) -> new slot or None (normals made consistent first)."""
    if recalc:
        bmesh.ops.recalc_face_normals(m.bm, faces=m.bm.faces[:])
    m.bm.normal_update()
    for f in m.bm.faces:
        s = rule(f, m.slots[f.material_index])
        if s:
            f.material_index = m.slots.index(s)


def shade_belly(m, cloud="Cloud", shade="Shade", limit=SHADE_DOWN, zcut=None):
    """Faces pointing down get the shade slot; with zcut, so does every side face whose centre is below zcut
    (a flat grey band along the bottom: the classic cartoon cloud belly)."""
    def rule(f, cur):
        if cur != cloud:
            return None
        if f.normal.z < limit:
            return shade
        if zcut is not None and f.normal.z < 0.6 and f.calc_center_median().z < zcut:
            return shade
        return None
    retint(m, rule)


def tri(m, a, b, c, slot):
    return m.face((a, b, c), slot)


def circle(r, z, n, rot=0.0, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(math.radians(rot + 360.0 * i / n)), cy + r * math.sin(math.radians(rot + 360.0 * i / n)), z)
            for i in range(n)]


def shrink_pts(pts, d=SHRINK, keep_top=None):
    """Pull points toward their centroid (xy) by d metres; points at z >= keep_top keep their height."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for x, y, z in pts:
        dx, dy = x - cx, y - cy
        l = math.hypot(dx, dy) or 1.0
        k = max(0.0, l - d) / l
        out.append((cx + dx * k, cy + dy * k, z))
    return out


def limb(m, pts, radii, slot, n=5):
    """Round bar along a bent line, with its own radius at each point."""
    pts = [Vector(p) for p in pts]
    loops = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
        u = d.cross(ref).normalized()
        v = d.cross(u)
        loops.append(add_ring(m, [p + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * radii[i]
                                  for k in range(n)]))
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


# ---- staggered ring loft (mountains, island cones, stalks) ---------------------------------------------------------
def stagger_loft(m, rings, slot, flip=False, shifts=None):
    """Join rings where each ring is turned half a step further than the one before: two triangles per facet.
    Returns [(band, 'up' | 'down', face)]. Rings go bottom to top and run counter-clockwise (outward normals);
    flip=True reverses the winding. shifts[k] = -1 when ring k + 1 is turned half a step BACK from ring k."""
    out = []
    for k in range(len(rings) - 1):
        a, b = rings[k], rings[k + 1]
        if shifts and shifts[k] < 0:
            b = b[1:] + b[:1]
        n = len(a)
        for j in range(n):
            jn = (j + 1) % n
            for kind, vs in (("up", (a[j], a[jn], b[j])), ("down", (b[j], a[jn], b[jn]))):
                out.append((k, kind, tri(m, *(vs[::-1] if flip else vs), slot)))
    return out


def peak(m, rnd, cx, cy, base_r, height, n=10, ts=(0.0, 0.2, 0.42, 0.62, 0.8), lean=(0.0, 0.0), sink=4.0,
         wobble=0.18, squash=1.0, slot="Rock"):
    """Faceted mountain peak: staggered rings shrinking to an apex. Returns the band list from stagger_loft plus the
    apex fan as band len(ts) - 1."""
    rot0 = rnd.uniform(0, 360)
    lobes = [(kk, rnd.uniform(0.08, 0.16), rnd.uniform(0, 2 * math.pi)) for kk in (2, 3, 5)]
    rings = []
    for k, t in enumerate(ts):
        r = base_r * (1 - t) ** 0.9
        ox, oy = cx + lean[0] * t * height, cy + lean[1] * t * height
        pts = []
        for i in range(n):
            a = math.radians(rot0 + (360.0 * i + 180.0 * k) / n + rnd.uniform(-6, 6))
            rr = r * rnd.uniform(1 - wobble, 1 + wobble * 0.6) * (1 + sum(am * math.cos(kk * a + ph) for kk, am, ph in lobes))
            z = -sink if k == 0 else t * height + rnd.uniform(-0.04, 0.04) * height
            pts.append((ox + rr * math.cos(a), oy + rr * math.sin(a) * squash, z))
        rings.append(add_ring(m, pts))
    bands = stagger_loft(m, rings, slot)
    apex = m.bm.verts.new((cx + lean[0] * height, cy + lean[1] * height, height))
    top = rings[-1]
    for j in range(n):
        bands.append((len(ts) - 1, "up", tri(m, top[j], top[(j + 1) % n], apex, slot)))
    return bands


def face_normal(f):
    f.normal_update()
    return f.normal


# ---- backdrops: hill rings -----------------------------------------------------------------------------------------
def hill_ring(name, slots, r_in, r_out, h_max, n_a, n_r, rows, seed, shade_tan=0.32):
    """Open heightfield over a 90 degree arc (-45..45 degrees). rows = [(crest t across the band, half width t,
    height scale, [(waves per 90 degrees, amplitude, phase)])]; the height is the max of the rows, so they read as
    a front and a back line of hills. Everything repeats every 90 degrees, so four copies make a seamless ring."""
    m = Mesh(name, ["Grass", "Shade"], seed=seed)
    rnd = m.rnd
    jit = {}
    for i in range(n_a):
        for j in range(n_r + 1):
            jit[(i, j)] = (rnd.uniform(-HILL_JIT, HILL_JIT), rnd.uniform(-HILL_JIT, HILL_JIT), rnd.uniform(-0.05, 0.05))
    grid = []
    for i in range(n_a + 1):
        col = []
        for j in range(n_r + 1):
            ja, jr, jh = jit[(i % n_a, j)]
            a = math.radians(-45.0 + 90.0 * (i + (ja if 0 < j < n_r else 0.0)) / n_a)
            t = (j + (jr if 0 < j < n_r else 0.0)) / n_r
            r = r_in + (r_out - r_in) * t
            h = -HILL_SINK
            if 0 < j < n_r:
                h = h_max * 0.14 * math.sin(math.pi * t)                # low ground between the rows
                for crest, half, scale, waves in rows:
                    w = sum(amp * math.cos(k * 4 * a + ph) for k, amp, ph in waves)
                    c = crest + 0.06 * math.sin(4 * a * 2 + seed)
                    prof = max(0.0, 1 - ((t - c) / half) ** 2)
                    h = max(h, h_max * scale * prof * max(0.15, 0.55 + w) * (1 + jh))
            col.append(m.bm.verts.new((r * math.cos(a), r * math.sin(a), h)))
        grid.append(col)
    faces = []
    for i in range(n_a):
        for j in range(n_r):
            a, b, c, d = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
            if (i + j) % 2:
                faces += [tri(m, a, b, c, "Grass"), tri(m, a, c, d, "Grass")]
            else:
                faces += [tri(m, a, b, d, "Grass"), tri(m, b, c, d, "Grass")]
    # shade the slopes that face the clockwise side (consistent all round the ring)
    for f in faces:
        nrm = face_normal(f)
        cen = f.calc_center_median()
        tan = Vector((-cen.y, cen.x, 0)).normalized()
        rad = Vector((cen.x, cen.y, 0)).normalized()
        if nrm.dot(tan) < -shade_tan or nrm.dot(rad) > 0.45:
            f.material_index = m.slots.index("Shade")
    return [m.finish(recalc=False)]


def build_hill_near():
    return hill_ring("SM_Vista_HillRing_Near", None, 102.0, 160.0, 18.0, 36, 7,
                     [(0.3, 0.3, 0.7, [(2, 0.3, 0.4), (5, 0.14, 1.7)]),
                      (0.62, 0.34, 1.0, [(3, 0.35, 2.2), (7, 0.08, 0.3)])], seed=31)


def build_hill_far():
    return hill_ring("SM_Vista_HillRing_Far", None, 228.0, 300.0, 40.0, 40, 7,
                     [(0.32, 0.3, 0.65, [(3, 0.3, 1.1), (7, 0.1, 0.4)]),
                      (0.64, 0.33, 1.0, [(2, 0.38, 0.2), (5, 0.14, 2.6)])], seed=37)


# ---- backdrops: mountains ------------------------------------------------------------------------------------------
SHADE_DIR = Vector((-0.45, 0.89, 0.0)).normalized()     # back-left slopes are the shaded side


def paint_mountain(m, bands, grass_bands=0, snow_from=None, rnd=None):
    for band, kind, f in bands:
        n = face_normal(f)
        cen = f.calc_center_median()
        slot = "Rock"
        if snow_from is not None and (band > snow_from or (band == snow_from and (kind == "down" or rnd.random() < 0.3))):
            slot = "Snow"
        elif band < grass_bands or (band == grass_bands and kind == "up" and rnd.random() < 0.5):
            slot = "Grass" if "Grass" in m.slots else "Rock"
        if slot == "Rock" and Vector((n.x, n.y, 0)).dot(SHADE_DIR) > 0.3:
            slot = "Shade"
        f.material_index = m.slots.index(slot)


def build_mountain_a():
    m = Mesh("SM_Vista_Mountain_A", ["Rock", "Shade", "Grass"], seed=41)
    rnd = m.rnd
    bands = peak(m, rnd, 4, 0, 52, 90, n=13, ts=(0.0, 0.16, 0.33, 0.5, 0.66, 0.82), lean=(-0.08, 0.05))
    bands += peak(m, rnd, -28, 26, 32, 56, n=9, ts=(0.0, 0.25, 0.5, 0.75), lean=(0.1, -0.05))
    bands += peak(m, rnd, 30, -26, 30, 34, n=9, ts=(0.0, 0.3, 0.6, 0.82))
    paint_mountain(m, bands, grass_bands=1, rnd=rnd)
    return [m.finish(recalc=False)]


def build_mountain_snow():
    m = Mesh("SM_Vista_Mountain_Snow", ["Rock", "Shade", "Snow"], seed=43)
    rnd = m.rnd
    ts = (0.0, 0.22, 0.42, 0.58, 0.74, 0.88)
    bands = peak(m, rnd, 4, -22, 52, 110, n=13, ts=ts, lean=(-0.05, 0.06))
    bands += peak(m, rnd, -6, 30, 46, 94, n=12, ts=ts, lean=(0.03, -0.08))
    paint_mountain(m, bands, snow_from=SNOW_FROM, rnd=rnd)
    bands = peak(m, rnd, 30, 6, 30, 42, n=9, ts=(0.0, 0.3, 0.6, 0.82))
    paint_mountain(m, bands, rnd=rnd)
    return [m.finish(recalc=False)]


# ---- backdrops: tree line, sea, cloud bank, sun, rainbow -----------------------------------------------------------
def build_tree_line():
    """Two rows: a back row of tall round crowns (some with a second crown on top) and three-tier pines, and a front
    row of low chunky bushes, so the top edge steps up and down instead of reading as a row of equal balls."""
    m = Mesh("SM_Vista_TreeLine", ["Leaf", "LeafTop", "Pine"], seed=47)
    rnd = m.rnd
    back = -1.6
    y = -20.0
    while y < 20.0:                                                     # back row
        if rnd.random() < TREE_PINE_CHANCE:                             # a pine: three stacked hexagonal tiers
            h, r = rnd.uniform(9.0, 12.0), rnd.uniform(1.7, 2.1)
            x = rnd.uniform(-0.3, 0.2)
            for z0, z1, rr in ((1.2, h * 0.5, r), (h * 0.32, h * 0.76, r * 0.78), (h * 0.58, h, r * 0.55)):
                rot = rnd.uniform(0, 60)
                pts = [(max(back, x + rr * math.cos(math.radians(rot + 60 * i))),
                        y + rr * math.sin(math.radians(rot + 60 * i)), z0) for i in range(6)]
                pts.append((x + rnd.uniform(-0.15, 0.15), y, z1))
                hull(m, pts, "Pine")
            y += r * 1.3 + rnd.uniform(0.3, 1.0)
        else:                                                           # a round crown
            h, r = rnd.uniform(5.0, 9.0), rnd.uniform(2.0, 3.0)
            x = rnd.uniform(-0.4, 0.2)
            hull(m, puff_points(rnd, (x, y, h * 0.55), (r * 0.95, r, h * 0.45), sub=2, rough=0.1,
                                zmin=0.0, xmin=back), "Leaf")             # reaches the ground: no floating crowns
            if rnd.random() < 0.45:                                     # a smaller second crown sunk into the top
                rr = r * rnd.uniform(0.6, 0.75)
                hull(m, puff_points(rnd, (x, y + rnd.uniform(-0.5, 0.5), h * 0.95), (rr, rr, rr * 0.85), sub=1,
                                    rough=0.1, xmin=back), "Leaf")
            y += r * 1.35 + rnd.uniform(0.0, 0.8)
    y = -19.0
    while y < 19.0:                                                     # front row: low bushes down to the ground
        r = rnd.uniform(1.6, 2.4)
        hull(m, puff_points(rnd, (1.1, y, r * 0.6), (r * 0.8, r * 1.2, r * 0.95), sub=1, rough=0.12, zmin=0.0),
             "Leaf")
        y += r * 2.1 + rnd.uniform(0.0, 1.2)
    # trunks are hidden: a low dark filler runs along the base so no sky shows through
    for k in range(5):
        yc = -16 + 8 * k + rnd.uniform(-1, 1)
        puff(m, rnd, (-0.3, yc, 1.4), (1.3, 5.5, 2.6), "Leaf", sub=1, rough=0.08, zmin=0.0, xmin=back)
    retint(m, lambda f, cur: "LeafTop" if cur == "Leaf" and f.normal.z > 0.35 else None)
    return [m.finish()]


def build_sea():
    m = Mesh("SM_Vista_SeaHorizon", ["Deep", "Shallow"], seed=53)
    rnd = m.rnd
    n = 30
    radii = [SHALLOW_R * 0.45, SHALLOW_R, SHALLOW_R * 1.75, 230.0, SEA_R]
    lobes = [(kk, rnd.uniform(0.06, 0.12), rnd.uniform(0, 2 * math.pi)) for kk in (2, 3, 5)]
    rings = []
    for k, r in enumerate(radii):
        pts = []
        for i in range(n):
            a = math.radians((360.0 * i + 180.0 * k) / n + (rnd.uniform(-2, 2) if k < 4 else 0))
            lob = 1 + sum(am * math.cos(kk * a + ph) for kk, am, ph in lobes)       # smooth bays, not spikes
            rr = r * (lob * rnd.uniform(0.96, 1.04) if k < 3 else 1.0)
            pts.append((rr * math.cos(a), rr * math.sin(a), rnd.uniform(-0.05, 0.05) if k < 4 else 0.0))
        rings.append(add_ring(m, pts))
    c = m.bm.verts.new((0, 0, 0.02))
    for j in range(n):
        tri(m, rings[0][j], rings[0][(j + 1) % n], c, "Shallow")
    for band, kind, f in stagger_loft(m, rings, "Deep", flip=True):
        if band == 0:
            f.material_index = m.slots.index("Shallow")
    return [m.finish(recalc=False)]


def cloud_mass(m, rnd, L, W, H, lumps, front=0, xmin=None, sub=2):
    """Cumulus along Y: a flat pancake under `lumps` domes (tallest in the middle, cut low so each is mostly its top
    half) and `front` smaller domes in front (+X) of the gaps. L x W x H overall."""
    puff(m, rnd, (0.0, 0.0, H * 0.12), (W * 0.5, L * 0.42, H * 0.22), zmin=0.0, xmin=xmin, sub=sub)
    for i in range(lumps):
        t = (i + 0.5) / lumps * 2 - 1
        top = H * (1 - 0.55 * t * t) * rnd.uniform(0.88, 1.0)
        ry = L / lumps * 0.78 * (0.85 + 0.3 * (1 - abs(t)))
        rz = min(top * 0.82, ry * 1.05)                # round domes, not eggs
        puff(m, rnd, (rnd.uniform(-0.05, 0.05) * W, t * (L * 0.5 - ry * 0.8), top - rz),
             (W * 0.42 * (0.8 + 0.2 * (1 - abs(t))), ry, rz), zmin=0.0, xmin=xmin, sub=sub)
    for i in range(front):
        t = ((i + 0.5) / front * 2 - 1) * 0.8
        top = H * 0.55 * (1 - 0.5 * t * t) * rnd.uniform(0.85, 1.05)
        ry = L / max(front, lumps) * 0.7
        puff(m, rnd, (W * 0.28, t * L * 0.42 + rnd.uniform(-0.1, 0.1) * ry, top * 0.2), (W * 0.3, ry, min(top * 0.8, ry)),
             zmin=0.0, xmin=xmin, sub=sub)


def build_cloud_card():
    m = Mesh("SM_Vista_CloudCard_A", ["Cloud", "Shade"], seed=59)
    cloud_mass(m, m.rnd, 64.0, 5.0, 15.0, 6, front=5, xmin=-2.5)
    shade_belly(m, zcut=15.0 * CLOUD_BELLY)
    return [m.finish()]


def build_puff_a():
    m = Mesh("SM_Vista_CloudPuff_A", ["Cloud", "Shade"], seed=61)
    cloud_mass(m, m.rnd, 11.5, 7.5, 5.0, 3, front=2)
    shade_belly(m, zcut=5.0 * CLOUD_BELLY)
    return [m.finish()]


def build_puff_b():
    m = Mesh("SM_Vista_CloudPuff_B", ["Cloud", "Shade"], seed=67)
    cloud_mass(m, m.rnd, 5.8, 3.8, 3.0, 2, front=1)
    shade_belly(m, zcut=3.0 * CLOUD_BELLY)
    return [m.finish()]


def build_sun():
    m = Mesh("SM_Vista_SunDisc", ["Sun", "Ray"], seed=71)
    n, r = 16, 9.0
    back = add_ring(m, [(-0.5, p[1], p[0]) for p in circle(r, 0, n)])
    rim = add_ring(m, [(0.3, p[1], p[0]) for p in circle(r * 0.97, 0, n)])
    face = add_ring(m, [(0.8, p[1], p[0]) for p in circle(r * 0.62, 0, n, rot=180.0 / n)])
    cap(m, back, "Sun", up=False)
    bridge(m, back, rim, "Sun")
    stagger_loft(m, [rim, face], "Sun")
    c = m.bm.verts.new((0.95, 0, 0))
    for j in range(n):
        tri(m, face[j], face[(j + 1) % n], c, "Sun")
    rays = 12
    for i in range(rays):
        a = math.radians(360.0 * i / rays + 15)
        r0, r1 = 10.4, (15.0 if i % 2 == 0 else 13.2)
        w = 1.9 if i % 2 == 0 else 1.5
        u = Vector((0, math.cos(a), math.sin(a)))
        v = Vector((0, -math.sin(a), math.cos(a)))
        pts = []
        for dx in (-0.3, 0.3):
            pts += [Vector((dx, 0, 0)) + u * r0 + v * w, Vector((dx, 0, 0)) + u * r0 - v * w,
                    Vector((dx * 0.5, 0, 0)) + u * r1]
        hull(m, pts, "Ray")
    return [m.finish()]


RAINBOW = ["Red", "Orange", "Yellow", "Green", "Blue", "Purple"]


def build_rainbow():
    m = Mesh("SM_Vista_Rainbow", RAINBOW + ["Cloud", "Shade"], seed=73)
    rnd = m.rnd
    r_out, band, depth, n = 40.0, 2.2, 1.6, 22
    for b, slot in enumerate(RAINBOW):
        r1 = r_out - b * band
        r0 = r1 - band
        prof = [(-depth / 2, r0), (-depth / 2, r1), (depth / 2, r1), (depth / 2, r0)]
        loops = []
        for i in range(n + 1):
            a = math.radians(-6 + 192.0 * i / n)
            loops.append(add_ring(m, [(x, r * math.cos(a), r * math.sin(a) - 1.0) for x, r in prof]))
        cap(m, loops[0], slot)
        for lo, hi in zip(loops, loops[1:]):
            bridge(m, lo, hi, slot)
        cap(m, loops[-1], slot, up=False)
    for side in (-1, 1):                                                # cloud puffs at the feet
        yc = side * (r_out - 3 * band)
        puff(m, rnd, (0.5, yc, 3.4), (5.5, 8.0, 5.5), "Cloud", rough=0.06, zmin=0.0)
        puff(m, rnd, (1.5, yc + side * 7.0, 2.0), (4.2, 5.0, 3.8), "Cloud", rough=0.06, zmin=0.0)
        puff(m, rnd, (2.0, yc - side * 6.5, 1.8), (3.8, 4.6, 3.4), "Cloud", rough=0.06, zmin=0.0)
    shade_belly(m, zcut=2.0)
    return [m.finish()]


# ---- play pieces: cloud terrace and storm dome ---------------------------------------------------------------------
def build_cloud_terrace():
    name = "SM_Vista_CloudTerrace"
    m = Mesh(name, ["Cloud", "Rim"], seed=79)
    rnd = m.rnd
    n = 14
    ph = [rnd.uniform(0, 2 * math.pi) for _ in range(2)]

    def rad(a):
        return TERRACE_TOP_R * (1 + 0.06 * math.cos(3 * a + ph[0]) + 0.04 * math.cos(5 * a + ph[1]))

    def ring(scale, z, rot):
        return [(scale * rad(a) * math.cos(a), scale * rad(a) * math.sin(a), z)
                for a in (math.radians(rot + 360.0 * i / n) for i in range(n))]

    top_pts = ring(1.0, 0.0, 0.0)
    top = add_ring(m, top_pts)
    low = add_ring(m, ring(0.96, -0.7, -180.0 / n))
    cap(m, top, "Cloud")
    stagger_loft(m, [low, top], "Cloud")
    cap(m, low, "Cloud", up=False)
    rim = 8
    for i in range(rim):
        a = 2 * math.pi * i / rim + math.radians(rnd.uniform(-10, 10))
        s = rnd.uniform(0.85, 1.3)
        r = rad(a) + 0.05
        puff(m, rnd, (r * math.cos(a), r * math.sin(a), -0.45 * s), (1.0 * s, 1.2 * s, 0.85 * s), "Cloud",
             rough=0.06, zmax=-RIM_DROP)
    for (x, y, rr) in ((0.0, 0.0, 3.0), (1.2, -0.8, 2.2), (-1.0, 1.0, 2.2)):
        puff(m, rnd, (x, y, -1.4), (rr, rr, 1.6), "Cloud", rough=0.06, zmax=-0.4)
    shade_belly(m, "Cloud", "Rim", limit=-0.2)
    ob = m.finish()
    pts = shrink_pts(top_pts) + circle(3.8, -0.6, n) + circle(3.4, -1.8, n) + circle(1.8, -2.85, n)
    return [ob] + collision_hulls(name, [pts])


def build_storm_dome():
    name = "SM_Vista_StormDome"
    m = Mesh(name, ["Cloud", "Shade", "Rod", "Spark"], seed=83)
    rnd = m.rnd
    base_r, H, n = 6.0, 4.0, 14
    R = (base_r ** 2 + H ** 2) / (2 * H)

    def h(r):
        return math.sqrt(R ** 2 - r ** 2) - (R - H)

    radii = [base_r, base_r * 0.8, base_r * 0.58, base_r * 0.34, 0.62]
    rings = [add_ring(m, circle(r, h(r), n, rot=k * 180.0 / n)) for k, r in enumerate(radii)]
    cap(m, rings[0], "Shade", up=False)
    stagger_loft(m, rings, "Cloud")
    cap(m, rings[-1], "Cloud")
    rim = 8
    rim_pts = []
    for i in range(rim):                                                # dark puffs round the foot
        a = math.radians(360.0 * i / rim + rnd.uniform(-8, 8))
        s = rnd.uniform(0.85, 1.15)
        r = 5.6
        pp = puff_points(rnd, (r * math.cos(a), r * math.sin(a), 0.25), (1.7 * s, 2.1 * s, 1.35 * s), rough=0.05,
                         zmin=0.0)
        hull(m, pp, "Cloud")
        rim_pts += [p for p in pp if p[2] > 0.6]
    shade_belly(m, limit=-0.05)
    # rod socket: a brass collar with a glowing band, the rod and a spark tip
    top = h(0.62)
    loft_rings = [(0.8, top - 0.3, "Rod"), (0.75, top + 0.25, "Spark"), (0.7, top + 0.4, "Rod"), (0.5, top + 0.6, "Rod")]
    loops = [add_ring(m, circle(r, z, 8, rot=22.5)) for r, z, _ in loft_rings]
    cap(m, loops[0], "Rod", up=False)
    for k in range(len(loops) - 1):
        bridge(m, loops[k], loops[k + 1], loft_rings[k][2])
    cap(m, loops[-1], "Rod")
    rod_top = 6.2
    limb(m, [(0, 0, top + 0.5), (0, 0, rod_top - 0.4)], [0.16, 0.1], "Rod", n=6)
    spark = [(0, 0, rod_top + 0.35), (0, 0, rod_top - 0.55)]
    spark += [(0.38 * math.cos(math.radians(a)), 0.38 * math.sin(math.radians(a)), rod_top - 0.1) for a in range(0, 360, 90)]
    hull(m, spark, "Spark")
    ob = m.finish()
    dome = [p for r in radii for p in circle(max(0.1, r - SHRINK), h(r) - SHRINK, n)] + circle(6.8, 0.0, n) + \
        shrink_pts(rim_pts, 0.15)
    rod = circle(0.12, top, 6) + [(0, 0, rod_top)]
    return [ob] + collision_hulls(name, [dome, rod])


# ---- play pieces: floating islands ---------------------------------------------------------------------------------
def island_outline(rnd, rx, ry, n, cx=0.0, cy=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-0.2, 0.2)) / n
        k = rnd.uniform(0.9, 1.05)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    out = []                                         # midpoints between: the turf skirt drips at every other point
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        out += [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2)]
    return out


def grass_slab(m, rnd, outline, z_top, turf, drip):
    """Flat grass top with a turf skirt whose lower edge zig-zags (grass hanging over the dirt). Returns the
    lower ring of the skirt (for the dirt below)."""
    top = add_ring(m, [(x, y, z_top) for x, y in outline])
    lo = add_ring(m, [(x * 0.995, y * 0.995, z_top - turf - (drip if i % 2 else 0.0) * rnd.uniform(0.6, 1.0))
                      for i, (x, y) in enumerate(outline)])
    cap(m, top, "Grass", fill=True)
    bridge(m, lo, top, "Grass")
    return lo


def island_cone(m, rnd, outline, z0, depth, levels, tip=(0.0, 0.0), slot="Rock", dirt=None):
    """Inverted faceted cone under an outline: rings shrink toward a tip `depth` below z0."""
    n = len(outline)
    cx = sum(p[0] for p in outline) / n
    cy = sum(p[1] for p in outline) / n
    rings = []
    for k, (t, s) in enumerate(levels):
        pts = []
        for i in range(n):
            x, y = outline[i]
            x2, y2 = outline[(i + 1) % n]
            if k % 2:                                                    # stagger: midway between outline points
                x, y = (x + x2) / 2, (y + y2) / 2
            j = rnd.uniform(0.88, 1.08) if k else 1.0
            ox, oy = cx + tip[0] * t, cy + tip[1] * t
            pts.append((ox + (x - cx) * s * j, oy + (y - cy) * s * j, z0 - depth * t + (rnd.uniform(-0.15, 0.15) if k else 0)))
        rings.append(add_ring(m, pts))
    # rings go top to bottom, odd rings half a step on; loft them bottom up
    up = rings[::-1]
    shifts = [(-1 if (len(rings) - 1 - k) % 2 else 1) for k in range(len(up) - 1)]
    bands = stagger_loft(m, up, slot, shifts=shifts)
    apex = m.bm.verts.new((cx + tip[0], cy + tip[1], z0 - depth))
    bot = rings[-1]
    for j in range(n):
        tri(m, bot[(j + 1) % n], bot[j], apex, slot)
    return rings, bands


def build_island_a():
    name = "SM_Vista_Island_Float_A"
    m = Mesh(name, ["Grass", "Dirt", "Rock", "Root"], seed=89)
    rnd = m.rnd
    outline = island_outline(rnd, 6.0, 5.0, 13)
    lo = grass_slab(m, rnd, outline, 0.0, 0.28, 0.42)
    # dirt band then rock cone; the first cone ring is the skirt ring pulled in a little
    dirt = add_ring(m, [(x * 0.97, y * 0.97, -1.25 + rnd.uniform(-0.12, 0.12)) for x, y in outline])
    bridge(m, dirt, lo, "Dirt")
    cone_out = [(x * 0.97, y * 0.97) for x, y in outline]
    rings, bands = island_cone(m, rnd, cone_out, -1.25, 8.7, [(0.0, 1.0), (0.22, 0.8), (0.48, 0.52), (0.74, 0.27)],
                               tip=(0.6, -0.4))
    # weld the cone's first ring onto the dirt ring by sharing positions (it is the same ring: drop the duplicate)
    for v_cone, v_dirt in zip(rings[0], dirt):
        v_cone.co = v_dirt.co.copy()
    bmesh.ops.remove_doubles(m.bm, verts=rings[0] + dirt, dist=0.001)
    # chunky rocks jutting from the cone (12-point icosahedra: big facets)
    for c, r in (((-3.4, 2.1, -3.0), (1.9, 1.7, 2.1)), ((3.5, -2.3, -2.5), (1.6, 1.5, 1.5)),
                 ((1.2, 2.6, -5.2), (1.3, 1.2, 1.6))):
        hull(m, puff_points(rnd, c, r, sub=1, rough=0.2), "Rock")
    # roots hanging from the dirt band, clear of the cone
    for i, (x, y) in enumerate(outline[1::7]):
        drop = rnd.uniform(3.0, 4.8)
        side = rnd.choice((-1, 1))
        tx, ty = -y * side, x * side                 # sideways along the rim, for the wiggle
        l = math.hypot(tx, ty)
        tx, ty = tx / l, ty / l
        pts = []
        for k, (f, out, wig) in enumerate(((0.0, 0.86, 0.0), (0.12, 0.9, 0.05), (0.38, 0.9, 0.35), (0.62, 0.88, 0.05),
                                            (0.84, 0.87, -0.3), (1.0, 0.86, -0.1))):
            pts.append((x * out + tx * wig, y * out + ty * wig, -0.8 - drop * f))
        limb(m, pts, [0.28, 0.24, 0.18, 0.13, 0.08, 0.03], "Root", n=5)
    ob = m.finish()
    top = [(x, y, 0.0) for x, y in outline]
    col_top = shrink_pts(top + [(x * 0.9, y * 0.9, -1.2) for x, y in outline])
    col_cone = shrink_pts([(x * 0.9, y * 0.9, -1.3) for x, y in outline] + [(0.5, -0.3, -9.0)], d=0.3)
    return [ob] + collision_hulls(name, [col_top, col_cone])


def build_island_b():
    name = "SM_Vista_Island_Float_B"
    m = Mesh(name, ["Grass", "Dirt", "Rock"], seed=97)
    rnd = m.rnd
    main = island_outline(rnd, 3.0, 2.5, 9, cx=0.2)
    lo = grass_slab(m, rnd, main, 0.0, 0.22, 0.3)
    dirt = add_ring(m, [(x * 0.97, y * 0.97, -0.75) for x, y in main])
    bridge(m, dirt, lo, "Dirt")
    rings, _ = island_cone(m, rnd, [(x * 0.97, y * 0.97) for x, y in main], -0.75, 5.0,
                           [(0.0, 1.0), (0.3, 0.72), (0.62, 0.4)], tip=(-0.3, 0.4))
    for v_cone, v_dirt in zip(rings[0], dirt):
        v_cone.co = v_dirt.co.copy()
    bmesh.ops.remove_doubles(m.bm, verts=rings[0] + dirt, dist=0.001)
    # upper tier: a rock block on the back half, its own grass top 0.4 m up
    upper = island_outline(rnd, 1.45, 1.35, 6, cx=-1.5, cy=0.5)
    lo2 = grass_slab(m, rnd, upper, 0.4, 0.18, 0.12)
    rock2 = add_ring(m, [(x, y, -0.6) for x, y in upper])
    bridge(m, rock2, lo2, "Dirt")
    cap(m, rock2, "Dirt", up=False)
    for c, r in (((2.0, -1.2, -1.6), (1.1, 1.0, 1.2)), ((-1.0, 1.4, -2.4), (0.9, 0.9, 1.1))):
        hull(m, puff_points(rnd, c, r, sub=1, rough=0.2), "Rock")
    ob = m.finish()
    col_main = shrink_pts([(x, y, 0.0) for x, y in main] + [(x * 0.9, y * 0.9, -0.7) for x, y in main])
    col_up = shrink_pts([(x, y, 0.4) for x, y in upper] + [(x, y, -0.05) for x, y in upper])
    col_cone = shrink_pts([(x * 0.9, y * 0.9, -0.8) for x, y in main] + [(-0.1, 0.4, -5.5)], d=0.25)
    return [ob] + collision_hulls(name, [col_main, col_up, col_cone])


# ---- play pieces: beanstalk ----------------------------------------------------------------------------------------
def stalk_rings(m, n, zs, radius_fn, twist_fn, offset_fn=lambda z: (0.0, 0.0)):
    rings = []
    for k, z in enumerate(zs):
        ox, oy = offset_fn(z)
        r = radius_fn(z)
        rings.append(add_ring(m, [(ox + r * math.cos(math.radians(twist_fn(z) + 360.0 * i / n + 180.0 * k / n)),
                                   oy + r * math.sin(math.radians(twist_fn(z) + 360.0 * i / n + 180.0 * k / n)), z)
                                  for i in range(n)]))
    return rings


def build_bean_segment():
    name = "SM_Vista_Beanstalk_Segment"
    m = Mesh(name, ["Stalk", "Ridge"], seed=101)
    n = 9
    zs = [0.0, 1.0, 2.0, 3.0, 4.0]

    # the stagger turns every ring half a step; the twist adds the spiral; ring 0 and ring 4 must match the
    # next segment, so the total (twist + stagger) over 4 rings is a whole number of steps
    def twist(z):
        return STALK_TWIST * z / STALK_H - 180.0 * (4 * z / STALK_H) / n

    def radius(z):
        return STALK_R * (1 + 0.05 * math.sin(math.pi * z / STALK_H))

    rings = stalk_rings(m, n, zs, radius, twist)
    stagger_loft(m, rings, "Stalk")
    cap(m, rings[0], "Stalk", up=False)
    cap(m, rings[-1], "Stalk")
    for r in range(RIDGES):
        pts = []
        for k in range(9):
            z = STALK_H * k / 8
            a = math.radians(360.0 * r / RIDGES + STALK_TWIST * z / STALK_H + 20)
            rr = radius(z) * 0.98
            pts.append((rr * math.cos(a), rr * math.sin(a), z))
        limb(m, pts, [0.3] * len(pts), "Ridge", n=5)
    ob = m.finish()
    col = circle(STALK_R + 0.1, 0.0, 8) + circle(STALK_R + 0.1, STALK_H, 8)
    return [ob] + collision_hulls(name, [col])


def build_bean_top():
    name = "SM_Vista_Beanstalk_Top"
    m = Mesh(name, ["Stalk", "Ridge", "Leaf"], seed=103)
    n = 9
    H = 4.6
    zs = [0.0, 1.0, 2.0, 2.9, 3.6, 4.1]

    def radius(z):                                   # stays thick to the top so the curl reads as the stalk itself
        return STALK_R * (1 - 0.66 * (z / H) ** 1.4)

    def off(z):
        t = z / H
        return (0.8 * t ** 2.4, 0.0)

    def twist(z):
        return STALK_TWIST * z / STALK_H - 180.0 * (4 * z / STALK_H) / n

    rings = stalk_rings(m, n, zs, radius, twist, off)
    stagger_loft(m, rings, "Stalk")
    cap(m, rings[0], "Stalk", up=False)
    # the curl: the tip bends over and down toward +X
    x_top = off(4.1)[0]
    c = (x_top + 0.95, 4.75)                         # a fiddlehead: the tip spirals over toward +X
    start = math.degrees(math.atan2(4.1 - c[1], x_top - c[0]))
    r0 = math.hypot(x_top - c[0], 4.1 - c[1])
    tip, rads = [(x_top, 0.0, 3.85)], [radius(3.85)]  # starts inside the stalk top so the joint is hidden
    for k in range(13):
        ang = math.radians(start - 34.0 * k)
        rr = r0 * (1 - 0.055 * k)
        tip.append((c[0] + rr * math.cos(ang), 0.0, c[1] + rr * math.sin(ang)))
        rads.append(radius(4.1) * (1 - 0.06 * k))
    limb(m, tip, rads, "Stalk", n=7)
    for r in range(RIDGES):
        pts = []
        for k in range(7):
            z = 3.0 * k / 6
            a = math.radians(360.0 * r / RIDGES + STALK_TWIST * z / STALK_H + 20)
            ox, oy = off(z)
            rr = radius(z) * 0.98
            pts.append((ox + rr * math.cos(a), oy + rr * math.sin(a), z))
        limb(m, pts, [0.3, 0.29, 0.27, 0.24, 0.2, 0.14, 0.06], "Ridge", n=5)
    # a sprout leaf on a short stem
    stem = [(-0.3, 0.2, 2.6), (-0.8, 0.55, 2.95), (-1.1, 0.75, 3.05)]
    limb(m, stem, [0.12, 0.09, 0.07], "Ridge", n=5)
    leaf = [(-1.05, 0.72, 3.05), (-1.5, 0.75, 3.3), (-2.1, 1.0, 3.4), (-2.6, 1.4, 3.25), (-2.2, 1.55, 3.3),
            (-1.6, 1.35, 3.25)]
    up = add_ring(m, leaf)
    dn = add_ring(m, [(x, y, z - 0.12) for x, y, z in leaf])
    cap(m, up, "Leaf", fill=True)
    cap(m, dn, "Leaf", up=False, fill=True)
    bridge(m, dn, up, "Leaf")
    ob = m.finish()
    col = circle(STALK_R + 0.1, 0.0, 8) + circle(STALK_R * 0.55, 2.9, 8, cx=off(2.9)[0])
    return [ob] + collision_hulls(name, [col])


def build_bean_leaf():
    """Flat-topped leaf along +X. The top is one plane (z 0) cut into a midrib strip, five vein strips that run from
    the midrib out toward the tip, and the blade facets between them; every strip shares its corners, so there are
    no T-junctions. Underside: a slightly smaller outline 0.3 m down and a shallow keel."""
    name = "SM_Vista_Beanstalk_Leaf"
    m = Mesh(name, ["Leaf", "Vein"], seed=107)
    x0, x1, half_w = 0.75, 5.0, 1.5
    V, vein_m, vein_o = 5, 0.17, 0.13
    xm = [x0 + 0.3 + k * 0.7 for k in range(V)]                   # midrib sample k, vein k + 1 starts here
    xo = [xm[k] + 0.85 for k in range(V)]                         # where vein k + 1 meets the outline

    def width(x):
        u = min(1.0, max(0.0, (x - x0) / (x1 - x0)))
        return half_w * math.sin(math.pi * u ** 0.8) ** 0.7

    def mid_w(x):
        return 0.12 * (1 - 0.6 * (x - x0) / (x1 - x0))

    base = m.bm.verts.new((x0 - 0.05, 0.0, 0.0))
    tip = m.bm.verts.new((x1 + 0.12, 0.0, 0.0))
    xe = x1 - 0.45
    halves = {}
    for s in (1, -1):
        M = [(m.bm.verts.new((x, s * mid_w(x), 0.0)), m.bm.verts.new((x + vein_m, s * mid_w(x + vein_m), 0.0)))
             for x in xm]
        O = [(m.bm.verts.new((x - vein_o, s * width(x - vein_o), 0.0)), m.bm.verts.new((x, s * width(x), 0.0)))
             for x in xo]
        Me = m.bm.verts.new((xe, s * mid_w(xe), 0.0))
        halves[s] = (M, O, Me)
        m.face([base, M[0][0], O[0][0]], "Leaf")                   # before the first vein
        for k in range(V):
            m.face([M[k][0], M[k][1], O[k][1], O[k][0]], "Vein")
            if k + 1 < V:
                m.face([M[k][1], M[k + 1][0], O[k + 1][0], O[k][1]], "Leaf")
        m.face([M[-1][1], Me, tip, O[-1][1]], "Leaf")              # after the last vein
    # midrib strip between the halves
    L = [halves[1][0][k][i] for k in range(V) for i in (0, 1)] + [halves[1][2]]
    R = [halves[-1][0][k][i] for k in range(V) for i in (0, 1)] + [halves[-1][2]]
    m.face([base, R[0], L[0]], "Vein")
    for i in range(len(L) - 1):
        m.face([L[i], R[i], R[i + 1], L[i + 1]], "Vein")
    m.face([L[-1], R[-1], tip], "Vein")
    # outline ring: base, +Y half to the tip, -Y half back
    ring = [base] + [v for k in range(V) for v in halves[1][1][k]] + [tip] + \
        [v for k in reversed(range(V)) for v in halves[-1][1][k][::-1]]
    bot_pts = [(v.co.x * 0.97 + 0.1, v.co.y * 0.88, -0.28) for v in ring]
    bot = add_ring(m, bot_pts)
    keel = m.bm.verts.new(((x0 + x1) / 2, 0.0, -0.45))
    n = len(bot)
    for i in range(n):
        j = (i + 1) % n
        m.face([ring[i], ring[j], bot[j], bot[i]], "Leaf")
        m.face([bot[j], bot[i], keel], "Vein")
    limb(m, [(0.0, 0, -0.22), (0.45, 0, -0.17), (x0 + 0.15, 0, -0.17)], [0.15, 0.13, 0.12], "Vein", n=6)
    pts = [(v.co.x, v.co.y, 0.0) for v in ring] + bot_pts
    ob = m.finish()
    return [ob] + collision_hulls(name, [shrink_pts(pts)])


EXTRA_COLOURS = {
    # light blue-grey cloud belly: cool shade reads as cloud, warm grey (PropStoneLight) read as rock
    "PropVistaCloudShade": ((0.45, 0.52, 0.7), 0.04, 0.0, 0.9),
}

ASSETS = [
    Asset("SM_Vista_HillRing_Near", build_hill_near, {"Grass": mi("PropGrass"), "Shade": mi("PropLeafMid")}),
    Asset("SM_Vista_HillRing_Far", build_hill_far, {"Grass": mi("PropLeafMid"), "Shade": mi("PropPine")}),
    Asset("SM_Vista_Mountain_A", build_mountain_a,
          {"Rock": mi("PropStoneMid"), "Shade": mi("PropStoneDark"), "Grass": mi("PropLeafMid")}),
    Asset("SM_Vista_Mountain_Snow", build_mountain_snow,
          {"Rock": mi("PropStoneMid"), "Shade": mi("PropStoneDark"), "Snow": mi("PropSnow")}),
    Asset("SM_Vista_TreeLine", build_tree_line, {"Leaf": mi("PropLeafDark"), "LeafTop": mi("PropLeafMid"),
                                                   "Pine": mi("PropPine")}),
    Asset("SM_Vista_SeaHorizon", build_sea, {"Deep": mi("PropWater"), "Shallow": mi("PropWaterShallow")}),
    Asset("SM_Vista_CloudCard_A", build_cloud_card, {"Cloud": mi("PropWhite"), "Shade": mi("PropVistaCloudShade")}),
    Asset("SM_Vista_CloudPuff_A", build_puff_a, {"Cloud": mi("PropWhite"), "Shade": mi("PropVistaCloudShade")}),
    Asset("SM_Vista_CloudPuff_B", build_puff_b, {"Cloud": mi("PropWhite"), "Shade": mi("PropVistaCloudShade")}),
    Asset("SM_Vista_CloudTerrace", build_cloud_terrace, {"Cloud": mi("PropWhite"), "Rim": mi("PropVistaCloudShade")}),
    Asset("SM_Vista_StormDome", build_storm_dome, {"Cloud": mi("PropStoneMid"), "Shade": mi("PropStoneDark"),
                                                   "Rod": mi("PropBrass"), "Spark": mi("PropGlowCyan")}),
    Asset("SM_Vista_Island_Float_A", build_island_a, {"Grass": mi("PropGrass"), "Dirt": mi("PropDirt"),
                                                      "Rock": mi("PropStoneMid"), "Root": mi("PropBark")}),
    Asset("SM_Vista_Island_Float_B", build_island_b, {"Grass": mi("PropGrass"), "Dirt": mi("PropDirt"),
                                                      "Rock": mi("PropStoneMid")}),
    Asset("SM_Vista_Beanstalk_Segment", build_bean_segment, {"Stalk": mi("PropLeafMid"), "Ridge": mi("PropLeafDark")}),
    Asset("SM_Vista_Beanstalk_Top", build_bean_top, {"Stalk": mi("PropLeafMid"), "Ridge": mi("PropLeafDark"),
                                                     "Leaf": mi("PropLeafLight")}),
    Asset("SM_Vista_Beanstalk_Leaf", build_bean_leaf, {"Leaf": mi("PropLeafLight"), "Vein": mi("PropLeafMid")}),
    Asset("SM_Vista_SunDisc", build_sun, {"Sun": mi("PropGlowWarm"), "Ray": mi("PropYellow")}),
    Asset("SM_Vista_Rainbow", build_rainbow, {"Red": mi("PropRed"), "Orange": mi("PropOrange"),
                                              "Yellow": mi("PropYellow"), "Green": mi("PropGreen"),
                                              "Blue": mi("PropBlue"), "Purple": mi("PropPurple"),
                                              "Cloud": mi("PropWhite"), "Shade": mi("PropVistaCloudShade")}),
]

NO_COLLISION = ["SM_Vista_HillRing_Near", "SM_Vista_HillRing_Far", "SM_Vista_Mountain_A", "SM_Vista_Mountain_Snow",
                "SM_Vista_TreeLine", "SM_Vista_SeaHorizon", "SM_Vista_CloudCard_A", "SM_Vista_CloudPuff_A",
                "SM_Vista_CloudPuff_B", "SM_Vista_SunDisc", "SM_Vista_Rainbow"]
