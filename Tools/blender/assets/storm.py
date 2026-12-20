"""Lightning Rod: a domed cloud summit under a black thunderhead (docs/minigames/lightning-rod.md).

Arena pieces (origin at the centre of the base floor unless said; the map places them all at the arena centre):
  * SM_Storm_Base        cloud floor, radius 26 m, flat top at z 0 painted in three rings (the invisible wall
                         stands at 25.4 m; the puffy lip beyond it is scenery). One convex 24-sided collision prism.
  * SM_Storm_Terrace     solid cloud plateau, radius 13 m, 3 m high; the top ring (7 to 13 m) is the x1 band.
                         The dome sits on its centre. One convex collision prism.
  * SM_Storm_Ramp        4 m wide, rising 3 m over 8 m. Built rising toward -Y so it travels +Y in Unreal (FBX flips
                         Y). Origin at the centre of the LOW end. Place it with the high end on the terrace edge.
  * SM_Storm_Step        3 x 3 m puff block, 1.5 m high: the jump route (floor, step, terrace). Origin at its foot.
  * SM_Storm_Dome        spherical cap, base radius 7 m, 2.5 m high; gold above 2.2 m (the x4 band, 2.56 m radius).
                         Origin at the centre of its base (place at z 3 on the terrace).
  * SM_Storm_DomeLarge   the same with a 9 m base, for 9 to 12 players (gold radius 3.2 m).
Effects and markers (no collision):
  * SM_Storm_Thunderhead ring of dark cloud, open eye 14 m radius, out to 45 m. Origin at its centre (place 35 m up).
  * SM_Storm_Bolt        zig-zag bolt, 1 m tall along +Z (scale Z to length), two crossed blades. Origin at the bottom.
  * SM_Storm_RodMarker   0.6 m bolt glyph standing in the XZ plane, spun by the Blueprint. Origin at its centre.
  * SM_Storm_Spark       four-point star, 0.35 m across. Origin at its centre.
  * SM_Storm_Pylon       copper lightning rod on a cloud puff, 4.2 m, scenery outside the wall. Origin at its foot.

Height bands the game mode uses (ball centre above the base floor): x1 from 200 cm (the terrace, 325),
x4 from 545 cm (dome surface 2.2 m above its base + 3 m terrace + 25 cm ball radius).
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


CLOUD, CLOUD_DARK = mi("StormCloud"), mi("StormCloudDark")
LOW, MID, TOP = mi("StormBandLow"), mi("StormBandMid"), mi("Gold")
BOLT = mi("StormBolt")

# Preview colours for the new instances; Tools/lightning_rod_import.py makes them in the editor with the same values.
# (linear colour, variation, glow strength, roughness[, glow colour])
EXTRA_COLOURS = {
    "StormCloud": ((0.82, 0.8, 0.92), 0.15, 0.1, 1.0),
    "StormCloudDark": ((0.08, 0.05, 0.14), 0.12, 0.15, 1.0),
    "StormBandLow": ((0.5, 0.48, 0.6), 0.1, 0.05, 1.0),
    "StormBandMid": ((0.45, 0.65, 0.95), 0.08, 0.08, 1.0),
    "StormBolt": ((1.0, 0.8, 0.2), 0.0, 4.0, 1.0, (1.0, 0.55, 0.08)),
}

# TUNE
BASE_R = 26.0          # floor radius, m (wall at WALL_R)
WALL_R = 25.4
LOW_R0 = 13.0          # painted lilac ring from the terrace foot ...
LOW_R1 = 24.9          # ... to just inside the wall
TERRACE_R = 13.0
TERRACE_H = 3.0
DOME_INNER = 7.0       # terrace top ring runs from here out
RAMP_W, RAMP_RISE, RAMP_RUN = 4.0, 3.0, 8.0
STEP = (3.0, 3.0, 1.5)
DOME_H = 2.5
GOLD_H = 2.2           # dome height above its base where the gold x4 band starts
SEGS = 24              # facets round the round pieces


# ---- helpers -------------------------------------------------------------------------------------------------------
def circle(r, z, n=SEGS, rot=0.0, rnd=None, jitter=0.0, zjitter=0.0):
    out = []
    for i in range(n):
        a = math.radians(rot) + 2 * math.pi * i / n
        rr = r + (rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0)
        zz = z + (rnd.uniform(-zjitter, zjitter) if rnd and zjitter else 0.0)
        out.append((rr * math.cos(a), rr * math.sin(a), zz))
    return out


def prism_points(r, z0, z1, n=SEGS):
    return circle(r, z0, n) + circle(r, z1, n)


def hull(m, pts, slot):
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    for f in ret["geom"]:
        if isinstance(f, bmesh.types.BMFace) and f.is_valid:
            f.material_index = m.slots.index(slot)


def blob(rnd, centre, radii, n=16, rough=0.15, zmin=None):
    pts, ga = [], math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        a = ga * i + rnd.uniform(-0.3, 0.3)
        k = 1 + rnd.uniform(-rough, rough)
        p = [centre[0] + radii[0] * r * math.cos(a) * k, centre[1] + radii[1] * r * math.sin(a) * k,
             centre[2] + radii[2] * z * k]
        if zmin is not None:
            p[2] = max(p[2], zmin)
        pts.append(tuple(p))
    return pts


def fan(m, ring, centre, slot, up=True):
    """Close a ring to a single centre vertex (round tops with many facets read better than one n-gon)."""
    c = m.bm.verts.new(centre)
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        m.face((a, b, c) if up else (b, a, c), slot)


def flat_xz(m, outline, thick, slot, scale=1.0, z_off=0.0):
    """Extrude a 2D outline (x = up, y = across, counter-clockwise) into a blade standing in the XZ plane."""
    front = add_ring(m, [(y * scale, -thick / 2, x * scale + z_off) for x, y in outline])
    back = add_ring(m, [(y * scale, thick / 2, x * scale + z_off) for x, y in outline])
    bridge(m, front, back, slot)
    cap(m, front, slot, fill=True)
    cap(m, back, slot, up=False, fill=True)


BOLT_GLYPH = [(0.5, 0.12), (0.06, -0.26), (0.06, -0.02), (-0.5, -0.14), (-0.06, 0.26), (-0.06, 0.02)]


# ---- arena ---------------------------------------------------------------------------------------------------------
def build_base():
    m = Mesh("SM_Storm_Base", ["Cloud", "BandLow"], seed=11)
    rnd = m.rnd
    n = 72
    centre = m.bm.verts.new((0, 0, 0))
    inner = add_ring(m, circle(LOW_R0, 0.0, n))
    band_out = add_ring(m, circle(LOW_R1, 0.0, n))
    rim = add_ring(m, circle(BASE_R, 0.0, n))
    lip = add_ring(m, circle(BASE_R + 0.5, -0.45, n, rnd=rnd, jitter=0.25, zjitter=0.1))
    under = add_ring(m, circle(BASE_R - 0.6, -1.1, n, rnd=rnd, jitter=0.3, zjitter=0.1))
    for i in range(n):
        j = (i + 1) % n
        m.face((inner[i], inner[j], centre), "Cloud")
    bridge(m, inner, band_out, "BandLow")
    bridge(m, band_out, rim, "Cloud")
    bridge(m, rim, lip, "Cloud")
    bridge(m, lip, under, "Cloud")
    fan(m, under, (0, 0, -1.2), "Cloud", up=False)
    # puffs along the lip, outside the wall, so the edge reads as cloud
    for i in range(30):
        a = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / 30
        r = BASE_R + rnd.uniform(-0.1, 0.5)
        size = rnd.uniform(0.9, 1.6)
        hull(m, blob(rnd, (r * math.cos(a), r * math.sin(a), -0.1), (size * 1.3, size * 1.3, size * 0.7),
                     zmin=-0.9), "Cloud")
    ob = m.finish()
    col = collision_hulls("SM_Storm_Base", [prism_points(BASE_R - 0.02, -1.0, -0.01)])
    return [ob] + col


def build_terrace():
    m = Mesh("SM_Storm_Terrace", ["Cloud", "BandMid"], seed=12)
    rnd = m.rnd
    n = 48
    centre = m.bm.verts.new((0, 0, TERRACE_H))
    inner = add_ring(m, circle(DOME_INNER, TERRACE_H, n))
    top = add_ring(m, circle(TERRACE_R, TERRACE_H, n))
    lip = add_ring(m, circle(TERRACE_R + 0.35, TERRACE_H - 0.4, n, rnd=rnd, jitter=0.12))
    bulge = add_ring(m, circle(TERRACE_R + 0.7, TERRACE_H * 0.5, n, rnd=rnd, jitter=0.35, zjitter=0.25))
    foot = add_ring(m, circle(TERRACE_R + 0.25, 0.02, n, rnd=rnd, jitter=0.1))
    for i in range(n):
        m.face((inner[i], inner[(i + 1) % n], centre), "Cloud")
    bridge(m, inner, top, "BandMid")
    bridge(m, top, lip, "Cloud")
    bridge(m, lip, bulge, "Cloud")
    bridge(m, bulge, foot, "Cloud")
    fan(m, foot, (0, 0, 0.02), "Cloud", up=False)
    ob = m.finish()
    col = collision_hulls("SM_Storm_Terrace", [prism_points(TERRACE_R - 0.02, 0.0, TERRACE_H - 0.01)])
    return [ob] + col


def build_ramp():
    """Rises toward -Y (Unreal +Y). Top is the x1 colour where it is high enough to pay, cloud below."""
    m = Mesh("SM_Storm_Ramp", ["Cloud", "BandMid"], seed=13)
    hw, run, rise = RAMP_W / 2, RAMP_RUN, RAMP_RISE
    k = 6                                  # lengthwise sections
    top_l, top_r, low_l, low_r = [], [], [], []
    for i in range(k + 1):
        t = i / k
        y, z = -run * t, rise * t
        top_l.append(m.bm.verts.new((-hw, y, z)))
        top_r.append(m.bm.verts.new((hw, y, z)))
        bulge = 0.25 + m.rnd.uniform(-0.08, 0.08)
        low_l.append(m.bm.verts.new((-hw - bulge, y, z * 0.45)))
        low_r.append(m.bm.verts.new((hw + bulge, y, z * 0.45)))
    gl = [m.bm.verts.new((-hw - 0.05, -run * i / k, 0.0)) for i in range(k + 1)]
    gr = [m.bm.verts.new((hw + 0.05, -run * i / k, 0.0)) for i in range(k + 1)]
    for i in range(k):
        m.face((top_l[i], top_r[i], top_r[i + 1], top_l[i + 1]), "BandMid" if i >= k // 2 else "Cloud")
        m.face((top_l[i + 1], low_l[i + 1], low_l[i], top_l[i]), "Cloud")
        m.face((low_l[i + 1], gl[i + 1], gl[i], low_l[i]), "Cloud")
        m.face((top_r[i], low_r[i], low_r[i + 1], top_r[i + 1]), "Cloud")
        m.face((low_r[i], gr[i], gr[i + 1], low_r[i + 1]), "Cloud")
        m.face((gl[i], gl[i + 1], gr[i + 1], gr[i]), "Cloud")              # underside
    # high end face (against the terrace)
    m.face((top_l[k], top_r[k], low_r[k], gr[k], gl[k], low_l[k]), "Cloud")
    ob = m.finish()
    col = collision_hulls("SM_Storm_Ramp", [[(-hw, 0, 0), (hw, 0, 0), (-hw, -run, 0), (hw, -run, 0),
                                             (-hw, -run, rise - 0.01), (hw, -run, rise - 0.01)]])
    return [ob] + col


def build_step():
    m = Mesh("SM_Storm_Step", ["Cloud", "BandLow"], seed=14)
    sx, sy, sz = STEP
    chamfer_box(m, (0, 0, sz / 2), (sx, sy, sz), 0.35, "Cloud", top_slot="BandLow", jitter=0.06)
    ob = m.finish()
    col = collision_box("SM_Storm_Step", (sx - 0.1, sy - 0.1, sz - 0.02), (0, 0, sz / 2 - 0.01))
    return [ob, col]


def dome(name, base_r, seed):
    """Spherical cap, faceted. Ring radii follow the sphere so the collision hull matches the visual exactly."""
    R = (base_r ** 2 + DOME_H ** 2) / (2 * DOME_H)
    gold_r = math.sqrt(R ** 2 - (R - DOME_H + GOLD_H) ** 2)
    m = Mesh(name, ["BandMid", "BandTop", "Cloud"], seed=seed)

    def h(r):
        return math.sqrt(R ** 2 - r ** 2) - (R - DOME_H)

    radii = [base_r, base_r * 0.78, base_r * 0.56, gold_r, gold_r * 0.55]
    rings = [add_ring(m, circle(r, h(r), SEGS, rot=(7.5 if i % 2 else 0.0))) for i, r in enumerate(radii)]
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        slot = "BandTop" if radii[i] <= gold_r + 1e-6 else "BandMid"
        # staggered rings: two triangles per facet give the faceted, slightly twisted look
        for j in range(SEGS):
            jn = (j + 1) % SEGS
            m.face((a[j], a[jn], b[j]), slot)
            m.face((a[jn], b[jn], b[j]), slot)
    fan(m, rings[-1], (0, 0, DOME_H), "BandTop")
    # skirt down to the terrace so the rim has a lip of cloud
    skirt = add_ring(m, circle(base_r + 0.15, -0.05, SEGS))
    bridge(m, skirt, rings[0], "Cloud")
    fan(m, skirt, (0, 0, -0.05), "Cloud", up=False)
    ob = m.finish()
    pts = [v for r in radii for v in circle(r, h(r), SEGS)] + [(0, 0, DOME_H)] + circle(base_r, 0.0, SEGS)
    col = collision_hulls(name, [pts])
    return [ob] + col


def build_dome():
    return dome("SM_Storm_Dome", 7.0, 15)


def build_dome_large():
    return dome("SM_Storm_DomeLarge", 9.0, 16)


# ---- sky, effects and markers --------------------------------------------------------------------------------------
def build_thunderhead():
    """Wide, flat, overlapping puffs in two rings so they merge into one mass with an open eye in the middle."""
    m = Mesh("SM_Storm_Thunderhead", ["CloudDark"], seed=17)
    rnd = m.rnd
    for band, (count, r0, r1, s0, s1) in enumerate(((22, 17.0, 22.0, 5.5, 7.0), (30, 27.0, 40.0, 7.0, 10.0))):
        for i in range(count):
            a = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / count
            r = rnd.uniform(r0, r1)
            size = rnd.uniform(s0, s1)
            hull(m, blob(rnd, (r * math.cos(a), r * math.sin(a), rnd.uniform(-0.6, 0.8) + band * 1.2),
                         (size * 1.35, size * 1.35, size * 0.42), n=26, rough=0.08), "CloudDark")
    return [m.finish()]


def build_bolt():
    """A tapered square tube along a zig-zag, 1 m tall (scale Z to length)."""
    m = Mesh("SM_Storm_Bolt", ["Bolt"], seed=18)
    path = [(0.0, 0.0, 1.0), (0.13, 0.03, 0.72), (-0.05, -0.02, 0.66), (0.11, 0.02, 0.36),
            (-0.07, -0.03, 0.31), (0.0, 0.0, 0.0)]
    loops = []
    for i, p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
        u = d.cross(Vector((0, 1, 0))).normalized()
        v = d.cross(u)
        r = 0.055 - 0.035 * i / (len(path) - 1)
        loops.append(add_ring(m, [p + (u * math.cos(math.pi / 2 * k + 0.78) + v * math.sin(math.pi / 2 * k + 0.78)) * r
                                  for k in range(4)]))
    cap(m, loops[0], "Bolt", up=False)
    for x, y in zip(loops, loops[1:]):
        bridge(m, x, y, "Bolt")
    cap(m, loops[-1], "Bolt")
    return [m.finish()]


def build_rod_marker():
    m = Mesh("SM_Storm_RodMarker", ["Bolt"], seed=19)
    pts = BOLT_GLYPH
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    flat_xz(m, pts if area > 0 else pts[::-1], 0.12, "Bolt", scale=0.6)
    return [m.finish()]


def build_spark():
    m = Mesh("SM_Storm_Spark", ["Bolt"], seed=20)
    ring = []
    for i in range(8):
        a = math.pi / 4 * i
        r = 0.175 if i % 2 == 0 else 0.06
        ring.append(m.bm.verts.new((r * math.cos(a), r * math.sin(a), 0.0)))
    top, bot = m.bm.verts.new((0, 0, 0.06)), m.bm.verts.new((0, 0, -0.06))
    for i in range(8):
        a, b = ring[i], ring[(i + 1) % 8]
        m.face((a, b, top), "Bolt")
        m.face((b, a, bot), "Bolt")
    return [m.finish()]


def build_pylon():
    m = Mesh("SM_Storm_Pylon", ["Cloud", "Copper", "Glass"], seed=21)
    rnd = m.rnd
    hull(m, blob(rnd, (0, 0, 0.35), (1.3, 1.3, 0.75), zmin=0.0), "Cloud")
    hull(m, blob(rnd, (0.6, 0.4, 0.25), (0.8, 0.7, 0.5), zmin=0.0), "Cloud")

    def tube(z0, z1, r0, r1, slot, n=8):
        a = add_ring(m, circle(r0, z0, n))
        b = add_ring(m, circle(r1, z1, n))
        bridge(m, a, b, slot)
        cap(m, a, slot, up=False)
        cap(m, b, slot)

    tube(0.8, 3.6, 0.09, 0.07, "Copper")
    for z in (1.4, 2.2, 3.0):                       # glass insulators
        tube(z, z + 0.18, 0.2, 0.2, "Glass")
    tube(3.6, 4.2, 0.05, 0.0, "Copper", n=6)        # the point
    hull(m, blob(rnd, (0, 0, 3.6), (0.16, 0.16, 0.16), n=10, rough=0.0), "Copper")
    for a in (0, 120, 240):                          # three prongs
        x, y = 0.22 * math.cos(math.radians(a)), 0.22 * math.sin(math.radians(a))
        hull(m, [(0, 0, 3.5), (x, y, 3.55), (x * 1.1, y * 1.1, 3.95), (x * 0.9, y * 0.9, 3.95)], "Copper")
    return [m.finish()]


ASSETS = [
    Asset("SM_Storm_Base", build_base, {"Cloud": CLOUD, "BandLow": LOW}),
    Asset("SM_Storm_Terrace", build_terrace, {"Cloud": CLOUD, "BandMid": MID}),
    Asset("SM_Storm_Ramp", build_ramp, {"Cloud": CLOUD, "BandMid": MID}),
    Asset("SM_Storm_Step", build_step, {"Cloud": CLOUD, "BandLow": LOW}),
    Asset("SM_Storm_Dome", build_dome, {"BandMid": MID, "BandTop": TOP, "Cloud": CLOUD}),
    Asset("SM_Storm_DomeLarge", build_dome_large, {"BandMid": MID, "BandTop": TOP, "Cloud": CLOUD}),
    Asset("SM_Storm_Thunderhead", build_thunderhead, {"CloudDark": CLOUD_DARK}),
    Asset("SM_Storm_Bolt", build_bolt, {"Bolt": BOLT}),
    Asset("SM_Storm_RodMarker", build_rod_marker, {"Bolt": BOLT}),
    Asset("SM_Storm_Spark", build_spark, {"Bolt": BOLT}),
    Asset("SM_Storm_Pylon", build_pylon, {"Cloud": CLOUD, "Copper": mi("Copper"), "Glass": mi("Glass")}),
]
NO_COLLISION = ["SM_Storm_Thunderhead", "SM_Storm_Bolt", "SM_Storm_RodMarker", "SM_Storm_Spark", "SM_Storm_Pylon"]
