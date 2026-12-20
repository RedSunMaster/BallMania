"""Stone pack: general-purpose rocks and boulders for every outdoor map and board (arena borders, stepping stones,
path edges). The generic, non-volcanic counterpart to SM_Magma_Rock_*; replaces the old SM_Boulder.

Every rock is one or more convex hulls of a few stacked, jittered rings, so it has a handful of big facets, a flat
(slightly tilted) top that reads as a ledge, and a belly wider than its foot; the middle rings' points are
jittered in height (ZJIT) so no horizontal barrel band runs round the rock. Upward faces (normal z > TOP_NZ) take
the `Top` slot (a lighter stone, moss or grass), so the same shapes recolour per theme by swapping instances.

All pieces: origin at the centre of the foot, z = 0 on the ground (the foot sinks SINK m below it so it never
floats on uneven ground). Front faces +X. Collision is 1-3 convex UCX hulls a little inside the visual.

  * SM_Stone_Boulder_S_A   0.7 x 0.6 x 0.6   small rounded chunky boulder, small light top         1 hull
  * SM_Stone_Boulder_S_B   0.8 x 0.6 x 0.5   small rounded boulder with a moss lid                 1 hull
  * SM_Stone_Boulder_S_C   0.8 x 0.55 x 0.55 small angular wedge, leaning, sloped top             1 hull
  * SM_Stone_Boulder_M_A   1.7 x 1.4 x 1.2   medium faceted boulder, flat top                      1 hull
  * SM_Stone_Boulder_M_B   1.7 x 1.65 x 1.3  medium boulder, grass lid with a few tufts            1 hull
  * SM_Stone_Boulder_M_C   2.0 x 1.4 x 1.2   medium boulder split in two, dark crack faces         2 hulls
  * SM_Stone_Boulder_L_A   3.8 x 2.6 x 2.3   large boulder, light top, lower moss-lidded ledge on +X 2 hulls
  * SM_Stone_Boulder_L_B   3.0 x 2.3 x 2.9   large stack: a smaller rock resting on a big one      2 hulls
  * SM_Stone_Flat_A        1.2 x 1.0 x 0.25  near-round stepping stone, light walk face            1 hull
  * SM_Stone_Flat_B        1.6 x 0.9 x 0.3   long irregular stepping slab                          1 hull
  * SM_Stone_Standing_A    1.1 x 0.6 x 3.0   leaning menhir, moss draped over its sloped top       1 hull
  * SM_Stone_Pebbles_A     0.9 x 0.9 x 0.15  scatter of 8 pebbles, decor                           no collision
  * SM_Stone_Rubble_A      2.0 x 1.5 x 0.6   low pile of broken angular rocks                      1 hull (mound)
  * SM_Stone_Warm_A        1.6 x 1.4 x 1.5   sandstone strata: 3 offset slabs, thin clay seams     1 hull
  * SM_Stone_Edge_A        0.8 x 3.0 x 0.5   path / arena edging, a row of low rocks along Y       1 hull
          (ends taper so copies placed every 3 m along Y read as one border).
  * SM_Stone_Steps_A       2.4 x 1.8 x 0.8   two-tier rock a ball can climb: 0.4 m step, then 0.8 m 2 hulls
"""
import math
from kit_lib import *
from props_palette import mi

# TUNE
SINK = 0.05          # how far the foot reaches below z = 0
TOP_NZ = 0.6         # faces whose normal points up more than this take the Top slot
MERGE_DEG = 4.0      # near-coplanar hull triangles within this angle merge into one big facet
TWIST = 9.0          # max turn of each ring against the one below, degrees
ZJIT = 0.09          # per-point height jitter of the middle rings (fraction of height): breaks the barrel bands
SPLIT_TURN = 28.0    # M_C: angle of the crack against the X axis, degrees
WARM_DIP = (0.05, 0.08)  # Warm_A: rise of the strata per metre along x, y
COL_IN = 0.95        # collision hull scale towards the rock's axis (keeps it inside the visual)

STONE, LIGHT, DARK = mi("PropStoneMid"), mi("PropStoneLight"), mi("PropStoneDark")
MOSS, GRASS = mi("PropMoss"), mi("PropGrass")

# Default ring profile for a boulder: (height fraction, size factor). Foot a bit narrower than the belly, then a
# shoulder ring and a smaller flat top.
BOULDER = [(0.0, 0.86), (0.35, 1.0), (0.8, 0.92), (1.0, 0.76)]


# ---- helpers -------------------------------------------------------------------------------------------------------
def hull(m, pts, slot):
    """Convex hull of points, added to the mesh. Returns its faces."""
    old = set(m.bm.faces)
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    faces = [f for f in ret["geom"] if isinstance(f, bmesh.types.BMFace) and f.is_valid]
    for f in faces:
        f.material_index = m.slots.index(slot)
    # merge the coplanar triangles of the flat cuts into single faces (cleaner flat shading, same look)
    bmesh.ops.dissolve_limit(m.bm, angle_limit=math.radians(MERGE_DEG), verts=[], edges=list({e for f in faces for e in f.edges}),
                             delimit={"MATERIAL"})
    return [f for f in m.bm.faces if f not in old]


def rock_pts(rnd, size, profile=BOULDER, n=6, centre=(0.0, 0.0, 0.0), tilt=(0.0, 0.0), lean=(0.0, 0.0),
             rjit=0.16, ajit=0.22, turn=None, sink=SINK, twist=TWIST, ring_jit=0.05, zjit=ZJIT):
    """Points for one rock: `n` columns of points stacked in rings by `profile` [(z fraction, size factor)].
    size = (x, y, h) full sizes. Each column keeps its own radius all the way up and the rings only twist a little,
    so the hull's sides are big slanted planes (carved, not geodesic). tilt tips the top ring's plane (rise per
    metre along x, y); lean shears the whole rock (offset per metre of height)."""
    sx, sy, h = size[0] / 2, size[1] / 2, size[2]
    cx, cy, cz = centre
    turn = rnd.uniform(0, 2 * math.pi) if turn is None else turn
    cols = [(2 * math.pi * (i + rnd.uniform(-ajit, ajit)) / n, 1 + rnd.uniform(-rjit, rjit)) for i in range(n)]
    out = []
    for k, (zf, s) in enumerate(profile):
        tw = turn + math.radians(rnd.uniform(-twist, twist))
        z = -sink if zf == 0 else zf * h
        for a, rc in cols:
            r = s * rc * (1 + rnd.uniform(-ring_jit, ring_jit))
            x, y = sx * r * math.cos(a + tw), sy * r * math.sin(a + tw)
            zz = z
            if 0 < k < len(profile) - 1:
                zz += h * rnd.uniform(-zjit, zjit)
            if k == len(profile) - 1:
                zz += tilt[0] * x + tilt[1] * y
            out.append((cx + x + lean[0] * max(zz, 0), cy + y + lean[1] * max(zz, 0), cz + zz))
    return out


def tint_up(m, faces, slot, nz=TOP_NZ):
    m.bm.normal_update()
    for f in faces:
        if f.is_valid and f.normal.z > nz:
            f.material_index = m.slots.index(slot)


def shrink(pts, k=COL_IN, zk=0.97):
    """Collision points pulled in towards the points' vertical axis, top pulled down a little."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    z0 = min(p[2] for p in pts)
    return [(cx + (p[0] - cx) * k, cy + (p[1] - cy) * k, z0 + (p[2] - z0) * zk) for p in pts]


def rotate_pts(pts, axis, deg, pivot):
    """Rotate points about an axis ('x' or 'y') through pivot (x, y, z)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    out = []
    for x, y, z in pts:
        x, y, z = x - pivot[0], y - pivot[1], z - pivot[2]
        if axis == "x":
            y, z = y * c - z * s, y * s + z * c
        else:
            x, z = x * c + z * s, -x * s + z * c
        out.append((x + pivot[0], y + pivot[1], z + pivot[2]))
    return out


def rotz(pts, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x * c - y * s, x * s + y * c, z) for x, y, z in pts]


def tuft(m, x, y, z, h, slot, rnd):
    """A little three-sided grass spike."""
    r = h * 0.5
    a0 = rnd.uniform(0, 2 * math.pi)
    base = [(x + r * math.cos(a0 + 2.1 * i), y + r * math.sin(a0 + 2.1 * i), z - 0.04) for i in range(3)]
    hull(m, base + [(x + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.05, 0.05), z + h)], slot)


def lid(m, pts, n, slot, up=0.05, down=0.14, grow=1.14):
    """A thick cap (grass or moss) over a rock's top ring (the last `n` of its points) with a lip that hangs over
    the shoulder; every other lip point hangs lower so the edge waves."""
    top = pts[-n:]
    cx = sum(p[0] for p in top) / n
    cy = sum(p[1] for p in top) / n
    out = []
    for i, (x, y, z) in enumerate(top):
        out.append((cx + (x - cx) * 0.97, cy + (y - cy) * 0.97, z + up))
        dz = down * (1.35 if i % 2 else 0.8) * m.rnd.uniform(0.85, 1.15)
        out.append((cx + (x - cx) * grow, cy + (y - cy) * grow, z - dz))
    hull(m, out, slot)
    return out


def outline(rnd, rx, ry, n, rjit=0.1):
    pts = []
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + 2 * math.pi * (i + rnd.uniform(-0.25, 0.25)) / n
        r = 1 + rnd.uniform(-rjit, rjit)
        pts.append((rx * r * math.cos(a), ry * r * math.sin(a)))
    return pts


# ---- boulders ------------------------------------------------------------------------------------------------------
def boulder(name, seed, size, top_slot, profile=BOULDER, n=6, tilt=(0.0, 0.0), lean=(0.0, 0.0), tufts=0,
            cap=False, ajit=0.22):
    """cap=True puts a grass / moss lid on the top instead of tinting the top faces."""
    def build():
        m = Mesh(name, ["Stone", "Top"], seed=seed)
        pts = rock_pts(m.rnd, size, profile, n=n, tilt=tilt, lean=lean, ajit=ajit)
        faces = hull(m, pts, "Stone")
        if cap:
            lid(m, pts, n, "Top", up=size[2] * 0.05, down=size[2] * 0.14)
        else:
            tint_up(m, faces, "Top")
        for k in range(tufts):
            a = 2 * math.pi * k / tufts + m.rnd.uniform(-0.4, 0.4)
            r = m.rnd.uniform(0.35, 0.6)
            x, y = size[0] / 2 * r * math.cos(a), size[1] / 2 * r * math.sin(a)
            tuft(m, x, y, size[2] * 1.04 + tilt[0] * x + tilt[1] * y, m.rnd.uniform(0.14, 0.22), "Top", m.rnd)
        return [m.finish()] + collision_hulls(name, [shrink(pts)])
    return build


def build_split():
    """Medium boulder cracked in two along the XZ plane; the halves lean apart so the crack opens at the top."""
    name = "SM_Stone_Boulder_M_C"
    m = Mesh(name, ["Stone", "Top", "Crack"], seed=306)
    size = (2.0, 1.4, 1.2)
    pts = rock_pts(m.rnd, size, BOULDER, n=7, tilt=(0.05, 0.0))
    gap, cols, a = 0.06, [], math.radians(SPLIT_TURN)
    pts = rotz(pts, -SPLIT_TURN)                                      # split along local Y, turned back after
    ny = Vector((-math.sin(a), math.cos(a), 0.0))                     # the crack plane's normal in the end
    for side, deg in ((-1, 4.0), (1, 3.5)):
        half = [p for p in pts if p[1] * side > gap]
        # cut face: every point of the other side pressed onto the crack plane
        half += [(p[0], side * gap, p[2]) for p in pts if p[1] * side <= gap]
        half = rotate_pts(half, "x", -side * deg, (0, side * gap, 0))      # lean the halves apart
        half = rotz([(x, y + side * 0.03, max(z, -SINK - 0.05)) for x, y, z in half], SPLIT_TURN)
        faces = hull(m, half, "Stone")
        m.bm.normal_update()
        for f in faces:
            if not f.is_valid:
                continue
            if f.normal.dot(ny) * -side > 0.8:
                f.material_index = m.slots.index("Crack")
            elif f.normal.z > TOP_NZ:
                f.material_index = m.slots.index("Top")
        cols.append(shrink(half))
    return [m.finish()] + collision_hulls(name, cols)


def build_large_a():
    """Big boulder with a flat light top and a lower ledge on its +X side (a step up for the camera to read)."""
    name = "SM_Stone_Boulder_L_A"
    m = Mesh(name, ["Stone", "Top", "Moss"], seed=307)
    main = rock_pts(m.rnd, (3.0, 2.8, 2.2), [(0.0, 0.88), (0.35, 1.0), (0.82, 0.88), (1.0, 0.66)], n=7,
                    centre=(-0.3, 0.0, 0.0), tilt=(-0.04, 0.03), lean=(-0.04, 0.0))
    ledge = rock_pts(m.rnd, (2.0, 2.0, 1.15), [(0.0, 0.9), (0.5, 1.0), (0.86, 0.96), (1.0, 0.84)], n=6,
                     centre=(0.75, -0.2, 0.0), tilt=(-0.05, 0.0))
    fm = hull(m, main, "Stone")
    tint_up(m, fm, "Top")
    hull(m, ledge, "Stone")
    lid(m, ledge, 6, "Moss", up=0.06, down=0.2, grow=1.12)        # a mossy shelf on the lower step
    return [m.finish()] + collision_hulls(name, [shrink(main), shrink(ledge)])


def build_large_b():
    """Stack: a wide flat-topped rock with a smaller leaning rock resting on it, off-centre."""
    name = "SM_Stone_Boulder_L_B"
    m = Mesh(name, ["Stone", "Top"], seed=308)
    base = rock_pts(m.rnd, (3.0, 2.6, 1.7), [(0.0, 0.86), (0.4, 1.0), (0.85, 0.9), (1.0, 0.7)], n=7,
                    tilt=(0.0, 0.0))
    top_z = min(p[2] for p in base[-7:]) - 0.06
    upper = rock_pts(m.rnd, (1.8, 1.4, 1.1), [(0.0, 0.8), (0.4, 1.0), (0.8, 0.9), (1.0, 0.7)], n=5,
                     centre=(-0.25, 0.2, top_z), tilt=(0.22, -0.06), lean=(0.1, 0.0), sink=0.0, ajit=0.3)
    for pts in (base, upper):
        tint_up(m, hull(m, pts, "Stone"), "Top")
    return [m.finish()] + collision_hulls(name, [shrink(base), shrink(upper)])


# ---- flat stones ---------------------------------------------------------------------------------------------------
def flat(name, seed, rx, ry, h, n):
    """Stepping stone: an irregular slab with a chamfered rim and a level walk face (ball steps up easily)."""
    def build():
        m = Mesh(name, ["Stone", "Edge"], seed=seed)
        o = outline(m.rnd, rx, ry, n)
        pts = [(x * 0.84, y * 0.84, -SINK) for x, y in o]
        pts += [(x, y, h - 0.08 + m.rnd.uniform(-0.02, 0.02)) for x, y in o]
        pts += [(x * (1 - 0.09 / rx), y * (1 - 0.09 / ry), h) for x, y in o]
        faces = hull(m, pts, "Edge")
        tint_up(m, faces, "Stone", 0.95)
        return [m.finish()] + collision_hulls(name, [shrink(pts, 0.97, 1.0)])
    return build


def rot2(pts, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


# ---- standing stone ------------------------------------------------------------------------------------------------
def build_standing():
    name = "SM_Stone_Standing_A"
    m = Mesh(name, ["Stone", "Moss"], seed=311)
    prof = [(0.0, 0.92), (0.3, 1.0), (0.68, 0.9), (0.9, 0.8), (1.0, 0.72)]
    pts = rock_pts(m.rnd, (1.05, 0.62, 2.8), prof, n=5, tilt=(0.36, 0.05), lean=(-0.06, 0.02), rjit=0.12, ajit=0.18,
                   twist=14.0)
    hull(m, pts, "Stone")
    lid(m, pts, 5, "Moss", up=0.05, down=0.38, grow=1.2)         # moss draped over the sloped top
    return [m.finish()] + collision_hulls(name, [shrink(pts)])


# ---- scatter -------------------------------------------------------------------------------------------------------
def build_pebbles():
    name = "SM_Stone_Pebbles_A"
    m = Mesh(name, ["Stone", "Dark"], seed=312)
    spots = []
    for k in range(8):
        for _ in range(30):                                   # keep pebbles from piling into each other
            x, y = m.rnd.uniform(-0.42, 0.42), m.rnd.uniform(-0.42, 0.42)
            s = m.rnd.uniform(0.09, 0.2)
            if all(math.hypot(x - a, y - b) > (s + c) * 0.9 for a, b, c in spots):
                break
        spots.append((x, y, s))
        pts = rock_pts(m.rnd, (2 * s, 2 * s * m.rnd.uniform(0.65, 0.9), s * m.rnd.uniform(0.55, 0.8)),
                       [(0.0, 0.8), (0.5, 1.0), (1.0, 0.6)], n=5, centre=(x, y, 0), sink=0.02,
                       turn=m.rnd.uniform(0, 6.3))
        hull(m, pts, "Stone" if k % 3 else "Dark")
    return [m.finish()]


def build_rubble():
    """Broken angular blocks, big ones on the ground and small ones on top."""
    name = "SM_Stone_Rubble_A"
    m = Mesh(name, ["Stone", "Light"], seed=313)
    pieces = [(-0.45, -0.2, 0.0, 0.85, 0.45), (0.45, 0.1, 0.0, 0.8, 0.4), (0.05, 0.45, 0.0, 0.7, 0.35),
              (-0.1, -0.5, 0.0, 0.55, 0.28), (0.75, -0.45, 0.0, 0.45, 0.25), (-0.8, 0.35, 0.0, 0.45, 0.22),
              (-0.05, 0.0, 0.25, 0.55, 0.32), (0.35, -0.15, 0.28, 0.35, 0.22)]
    allp = []
    for x, y, z, s, h in pieces:
        pts = rock_pts(m.rnd, (s * m.rnd.uniform(0.9, 1.2), s * m.rnd.uniform(0.7, 1.0), h),
                       [(0.0, 0.95), (0.6, 1.0), (1.0, 0.7)], n=4, centre=(x, y, z),
                       tilt=(m.rnd.uniform(-0.25, 0.25), m.rnd.uniform(-0.25, 0.25)), turn=m.rnd.uniform(0, 6.3),
                       sink=SINK if z == 0 else -0.0, rjit=0.15)
        tint_up(m, hull(m, pts, "Stone"), "Light")
        allp += pts
    return [m.finish()] + collision_hulls(name, [shrink(allp, 0.88, 0.85)])


def build_edge():
    """A 3 m row of low rocks along Y for path and arena edges."""
    name = "SM_Stone_Edge_A"
    m = Mesh(name, ["Stone", "Top"], seed=315)
    ys = [-1.15, -0.4, 0.38, 1.12]
    allp = []
    for i, y in enumerate(ys):
        h = (0.38, 0.5, 0.44, 0.34)[i]
        pts = rock_pts(m.rnd, (0.75 * m.rnd.uniform(0.9, 1.1), 0.85, h), BOULDER, n=5, centre=(m.rnd.uniform(-0.06, 0.06), y, 0),
                       tilt=(m.rnd.uniform(-0.1, 0.1), m.rnd.uniform(-0.1, 0.1)))
        tint_up(m, hull(m, pts, "Stone"), "Top")
        allp += pts
    return [m.finish()] + collision_hulls(name, [shrink(allp, 0.92, 0.95)])


def build_steps():
    """Two-tier rock: a 0.4 m step a ball rolls up, then the 0.8 m top. Low side faces +X."""
    name = "SM_Stone_Steps_A"
    m = Mesh(name, ["Stone", "Top"], seed=316)
    upper = rock_pts(m.rnd, (1.5, 1.9, 0.8), [(0.0, 0.92), (0.6, 1.0), (1.0, 0.9)], n=6, centre=(-0.5, 0, 0),
                     rjit=0.06)
    lower = rock_pts(m.rnd, (1.5, 1.7, 0.4), [(0.0, 0.95), (0.55, 1.0), (1.0, 0.9)], n=6, centre=(0.45, 0.05, 0),
                     rjit=0.06)
    # flatten the walk faces exactly
    upper = [(x, y, min(z, 0.8)) for x, y, z in upper]
    lower = [(x, y, min(z, 0.4)) for x, y, z in lower]
    for pts in (upper, lower):
        tint_up(m, hull(m, pts, "Stone"), "Top")
    return [m.finish()] + collision_hulls(name, [shrink(upper, 0.97, 1.0), shrink(lower, 0.97, 1.0)])


# ---- warm sandstone ------------------------------------------------------------------------------------------------
def build_warm():
    """Sandstone outcrop in strata: three warm slabs, each its own outline, stepping back towards -X so the
    front (+X) has sand-covered ledges, parted by thin recessed clay bands. The strata dip a little (WARM_DIP)."""
    name = "SM_Stone_Warm_A"
    m = Mesh(name, ["Stone", "Band", "Top"], seed=314)
    o = outline(m.rnd, 0.95, 0.75, 6, rjit=0.22)
    dx_, dy_ = WARM_DIP

    def dip(x, y, z):
        return z + dx_ * x + dy_ * y

    # (z0, z1, size, shift x, shift y, slot): slabs of nearly equal size shifted different ways (some overhang, like
    # weathered strata, not a tiered cake); bands are thin and well inset, so they read as shadowed seams
    layers = [(0.0, 0.52, 1.0, 0.0, 0.0, "Stone"), (0.52, 0.58, 0.72, -0.06, 0.0, "Band"),
              (0.58, 1.02, 0.94, -0.12, 0.1, "Stone"), (1.02, 1.08, 0.62, -0.12, 0.0, "Band"),
              (1.08, 1.4, 0.8, 0.02, -0.08, "Stone")]
    allp = []
    for z0, z1, s, sx, sy, slot in layers:
        dx, dy = sx + m.rnd.uniform(-0.03, 0.03), sy + m.rnd.uniform(-0.04, 0.04)
        oo = [(x * m.rnd.uniform(0.82, 1.14), y * m.rnd.uniform(0.82, 1.14)) for x, y in rot2(o, m.rnd.uniform(-30, 30))]
        if slot == "Band":
            pts = [(x * s + dx, y * s + dy, dip(x * s + dx, y * s + dy, z)) for x, y in oo for z in (z0, z1)]
        else:
            pts = []
            for x, y in oo:
                bx, by = x * s * 0.97 + dx, y * s * 0.97 + dy
                pts.append((bx, by, -SINK if z0 == 0 else dip(bx, by, z0)))
                mx, my = x * s + dx, y * s + dy
                pts.append((mx, my, dip(mx, my, z0 + (z1 - z0) * m.rnd.uniform(0.55, 0.75))))
                ti = m.rnd.uniform(0.74, 0.95)              # uneven inset: slanted, weathered sides
                tx, ty = x * s * ti + dx, y * s * ti + dy
                pts.append((tx, ty, dip(tx, ty, z1)))
        faces = hull(m, pts, slot)
        if slot == "Stone":
            tint_up(m, faces, "Top")
        allp += pts
    return [m.finish()] + collision_hulls(name, [shrink(allp)])


ST = {"Stone": STONE, "Top": LIGHT}
ASSETS = [
    Asset("SM_Stone_Boulder_S_A", boulder("SM_Stone_Boulder_S_A", 301, (0.82, 0.7, 0.52), "Top", n=5, tilt=(0.16, 0.1),
                                          profile=[(0.0, 0.74), (0.3, 1.0), (0.7, 0.86), (1.0, 0.52)], ajit=0.3,
                                          lean=(0.08, -0.05)), ST),
    Asset("SM_Stone_Boulder_S_B", boulder("SM_Stone_Boulder_S_B", 302, (0.72, 0.62, 0.46), "Top", n=7,
                                          profile=[(0.0, 0.72), (0.3, 1.0), (0.68, 0.94), (1.0, 0.6)], cap=True),
          {"Stone": STONE, "Top": MOSS}),
    Asset("SM_Stone_Boulder_S_C", boulder("SM_Stone_Boulder_S_C", 303, (0.95, 0.55, 0.34), "Top", n=5,
                                          profile=[(0.0, 0.95), (0.5, 1.0), (1.0, 0.72)], tilt=(0.5, 0.08),
                                          lean=(0.25, 0.0), ajit=0.3), ST),
    Asset("SM_Stone_Boulder_M_A", boulder("SM_Stone_Boulder_M_A", 304, (1.8, 1.5, 1.1), "Top", n=7, tilt=(-0.05, 0.04)), ST),
    Asset("SM_Stone_Boulder_M_B", boulder("SM_Stone_Boulder_M_B", 305, (1.6, 1.6, 1.0), "Top", n=7, tilt=(0.04, -0.03),
                                          tufts=3, cap=True), {"Stone": STONE, "Top": GRASS}),
    Asset("SM_Stone_Boulder_M_C", build_split, {"Stone": STONE, "Top": LIGHT, "Crack": DARK}),
    Asset("SM_Stone_Boulder_L_A", build_large_a, {"Stone": STONE, "Top": LIGHT, "Moss": MOSS}),
    Asset("SM_Stone_Boulder_L_B", build_large_b, ST),
    Asset("SM_Stone_Flat_A", flat("SM_Stone_Flat_A", 309, 0.6, 0.5, 0.22, 8), {"Stone": LIGHT, "Edge": STONE}),
    Asset("SM_Stone_Flat_B", flat("SM_Stone_Flat_B", 310, 0.8, 0.45, 0.26, 7), {"Stone": LIGHT, "Edge": STONE}),
    Asset("SM_Stone_Standing_A", build_standing, {"Stone": STONE, "Moss": MOSS}),
    Asset("SM_Stone_Pebbles_A", build_pebbles, {"Stone": LIGHT, "Dark": STONE}),
    Asset("SM_Stone_Rubble_A", build_rubble, {"Stone": STONE, "Light": LIGHT}),
    Asset("SM_Stone_Warm_A", build_warm, {"Stone": mi("PropStoneWarm"), "Band": mi("PropClay"), "Top": mi("PropSand")}),
    Asset("SM_Stone_Edge_A", build_edge, ST),
    Asset("SM_Stone_Steps_A", build_steps, ST),
]

NO_COLLISION = ["SM_Stone_Pebbles_A"]
