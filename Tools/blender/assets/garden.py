"""Mole in One: a back-garden putting lawn and its mole (docs/minigames/mole-in-one.md).

Only the pieces the rules depend on are here. Everything else in the spec's Art table is an existing prop
(see "Not built" at the bottom). Sizes are x * y * z in metres, 1 unit = 1 m. Front faces +X.
FBX flips Y: a Blender +Y arrives as -Y in Unreal. Positions below are given both ways where it matters.

Arena (the visual mesh IS the playing surface: these are in COMPLEX and collide complex-as-simple, no UCX):
  * SM_Garden_Lawn      38 x 30 x 1.5   the whole floor, 1 m past the hedge line on every side (the lawn inside the
                        hedge is 36 x 28: walls at x = +-18, y = +-14). Top flat at z 0, 1 m thick, soil sides.
                        Origin: centre of the top. One closed mesh:
                          - two mounds, 6 m across and 0.5 m high, 11 degrees at the steepest (a cone with an eased
                            foot and crown, 20 facets round, 6 rings; creases are under 6 degrees). MOUNDS, Blender
                            (-5, -4.5) and (7.5, 2.5) = Unreal cm (-500, 450) and (750, -250);
                          - a kidney pond hole 7 x 4.5 m through the full thickness, its edge flush with the lawn
                            (a ball rolls straight in), dent toward the lawn. POND_C, Blender (-14.3, -11.55) =
                            Unreal cm (-1430, 1155): the corner at -X, +Y in Unreal. A flush paving rim 0.35 m
                            wide runs round it (Path slot) so the hazard reads from the camera;
                          - a winding path of flush stepping slabs (Path slot, coplanar with the grass, never
                            raised) from the shed corner (Unreal +X, +Y) to the far corner (Unreal -X, -Y).
                        Slots: Grass, Path, Bank.
  * SM_Garden_Bed       3.0 x 1.2 x 0.6 (flowers to 0.85)  raised bed along X: four posts, two plank courses with
                        flat outer faces (a putt bounces off them; 0.6 m is over the ball's 0.45 m step), soil,
                        five flower clumps. Origin: foot centre. Slots: Wood, Soil, Petal, Leaf.
Scenery and markers (NO_COLLISION):
  * SM_Garden_Pond      7.3 x 4.8 x 0.26  kidney water sheet, the hole's outline grown 0.15 m so it tucks under the
                        bank, three lily pads, one with a bud. Origin: centre of the water (the hole's centre).
                        Place at POND_C, 0.6 m below the lawn, WITH NO ROTATION (the kidney is not symmetric; it
                        and the lawn's hole flip together on import). Slots: Water, Lily, Flower.
  * SM_Garden_Molehill  1.8 x 1.75 x 0.32  ring of dug soil, crest 0.3 m, HOLE 1.1 m ACROSS (HILL_HOLE_R 0.55: a
                        0.5 m ball sinks in beside the 0.8 m mole), black disc at the bottom, a few clods on the
                        slope. Origin: ground centre. Slots: Soil, Hole.
  * SM_Garden_Ridge     1.2 x 0.8 x 0.36  turf hump travelling toward +X (wider, higher head at +X), a zig-zag
                        split along the top with soil pushing through. Origin: ground centre. Slots: Grass, Soil.
  * SM_Garden_Clod      0.15 m soil lump. Origin: its centre. Slot: Soil.

The mole (NO_COLLISION; rigid parts, each with its origin ON ITS JOINT; sockets are in the BODY's space, metres,
Blender axes: negate Y for Unreal):
  * SM_Garden_MoleBody  0.87 x 0.81 x 0.9  pear-shaped body facing +X: fat belly, small head pushed forward, a
                        stub muzzle tilted up, bead eyes, two buck teeth. Origin: base centre (at ground level when fully up).
                        Slots: Fur, Eye, Tooth.
  * SM_Garden_MoleNose  0.09 x 0.27 x 0.29  pink star nose pointing +X: a button with ten rays (0.3 m across
                        the long rays; the spec's 0.22 was too small to read from the camera). Origin: back
                        centre. Socket NOSE_SOCKET (0.475, 0, 0.665), pitched NOSE_PITCH (25) degrees nose-up.
                        Slot: Nose.
  * SM_Garden_MolePaw   0.16 x 0.26 x 0.35  spade paw raised (0.3 m above the wrist), pink palm to +X and tipped
                        back PAW_PITCH (32) degrees so it shows from above, fur back, four pale claws, thumb
                        side splayed to +Y. Origin: the wrist. Sockets PAW_SOCKETS (0.2, +-0.37, 0.42): as built
                        it is the paw for Blender +Y = Unreal -Y (the mole's right); the other paw is the same
                        mesh with scale Y -1. Slots: Nose, Fur, Claw.
  * SM_Garden_MoleHat   0.44 x 0.4 x 0.2  hard hat: dome, brim with a front peak, crest, lamp on the front.
                        Origin: base centre. Socket HAT_SOCKET (0.05, 0, 0.8), tipped back HAT_PITCH (10) degrees
                        (front up) so the brim does not hide the face. Slots: Hat, Lamp.

Not built, use the prop library (decided 20 December 2026):
  * hedge    SM_Shrub_Hedge_Straight / _Corner at scale 1 on a 2 m grid (18 x 14 tiles); scenery, walls block.
  * gnome    SM_Yard_Gnome, scale 1 (0.9 m).            * birdbath  SM_Yard_Birdbath, scale 1.
  * can      SM_Yard_WateringCan, scale 1.4 (0.63 m: at scale 1 it is exactly the 0.45 m step height).
  * barrow   SM_Farm_Wheelbarrow, scale 0.8 (1.5 m).    * shed      SM_Cottage_Shed, scale 1.
  * fence    SM_Yard_Fence_Panel + SM_Yard_Fence_Post, scale 1.
  The bed IS built: SM_Yard_FlowerBed's sleepers are 0.3 m high, under the step height, so balls would climb it.
"""
import sys
from mathutils import Matrix
from mathutils.geometry import delaunay_2d_cdt
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


LAWN, PAVING, SOIL, HOLE = mi("Lawn"), mi("GardenPaving"), mi("GardenSoil"), mi("GardenHole")
FUR, NOSE, WATER, PETAL = mi("GardenMole"), mi("GardenNose"), mi("GardenPond"), mi("GardenPetal")

# New material instances (name without MI_Kit_). Read as text by Tools/kit_import.py: keep these plain literals.
# (linear colour, variation, glow strength, roughness[, glow colour])
EXTRA_COLOURS = {
    "GardenSoil": ((0.16, 0.09, 0.05), 0.2, 0.0, 1.0),
    "GardenHole": ((0.02, 0.015, 0.01), 0.0, 0.0, 1.0),
    "GardenMole": ((0.18, 0.15, 0.16), 0.1, 0.0, 1.0),
    "GardenNose": ((1.0, 0.4, 0.55), 0.1, 0.0, 1.0),
    "GardenPond": ((0.05, 0.3, 0.35), 0.1, 0.1, 0.3, (0.05, 0.3, 0.35)),
    "GardenPetal": ((0.95, 0.25, 0.4), 0.1, 0.0, 1.0),
    "GardenPaving": ((0.7, 0.68, 0.62), 0.15, 0.0, 1.0),
}
VARIATION_SCALE = {"GardenSoil": 80}

# Collision (also read as text): every asset is in exactly one list.
COMPLEX = ["SM_Garden_Lawn", "SM_Garden_Bed"]
NO_COLLISION = ["SM_Garden_Pond", "SM_Garden_Molehill", "SM_Garden_Ridge", "SM_Garden_Clod", "SM_Garden_MoleBody",
                "SM_Garden_MoleNose", "SM_Garden_MolePaw", "SM_Garden_MoleHat"]

# Preview-only colours for kit materials that exist in Unreal but are not in props_palette.EXISTING (they would
# render grey). Added to the dict at run time under preview_kit.py only; the importer never sees them.
_PREVIEW_EXISTING = {
    "IslandGrass": ((0.2, 0.5, 0.1), 0.1, 0.0, 1.0),
    "IslandGrassDark": ((0.07, 0.28, 0.06), 0.1, 0.0, 1.0),
    "DockWood": ((0.36, 0.2, 0.09), 0.1, 0.0, 1.0),
}
if any("preview" in os.path.basename(a) for a in sys.argv):
    EXTRA_COLOURS.update(_PREVIEW_EXISTING)

# TUNE ---------------------------------------------------------------------------------------------------------------
LAWN_SIZE = (38.0, 30.0)        # the mesh; the playing lawn inside the hedge is LAWN_INNER
LAWN_INNER = (36.0, 28.0)
LAWN_THICK = 1.0
BANK_TAPER = 0.3                # the soil sides lean in this far at the bottom
MOUNDS = [(-5.0, -4.5), (7.5, 2.5)]     # Blender x, y (negate y for Unreal)
MOUND_R, MOUND_H = 3.0, 0.5
MOUND_EASE = 0.5                # width of the eased foot and crown; steepest slope = H / (R - EASE) = 0.2 (11 deg)
MOUND_SEG, MOUND_RINGS = 20, 6
POND_C = (-14.3, -11.55)        # Blender x, y (negate y for Unreal): 0.2 m inside the walls at -X and -Y
POND_SIZE = (7.0, 4.5)
POND_N = 28                     # points round the kidney
POND_BEND = 0.34                # how far the kidney's ends curl toward +Y
POND_RIM = 0.35                 # flush paving band round the hole
POND_SKIRT = 0.15               # the water sheet is this much bigger than the hole
# the stepping-slab path: control points of a smooth curve, Blender x, y
PATH = [(14.0, -15.6), (13.0, -10.5), (9.5, -7.0), (4.0, -5.5), (0.0, -1.5), (-2.5, 3.5), (-7.0, 6.5),
        (-12.5, 8.0), (-16.0, 11.5), (-17.5, 15.6)]
SLAB_GAP = 1.6                  # centre to centre along the path
SLAB_R = (0.62, 0.46)           # half length along the path, half width
FILL_STEP = 3.2                 # spacing of the loose points that keep the flat lawn's triangles well shaped

BED = (3.0, 1.2, 0.6)
HILL_R, HILL_H, HILL_HOLE_R = 0.88, 0.3, 0.55
RIDGE = (1.2, 0.8, 0.35)
CLOD = 0.15

# the mole: sockets in the body's space (Blender axes; negate Y for Unreal)
NOSE_SOCKET = (0.475, 0.0, 0.665)
NOSE_PITCH = 25.0               # degrees, nose-up (toward the high camera)
PAW_SOCKETS = [(0.2, 0.37, 0.42), (0.2, -0.37, 0.42)]     # the second one takes scale Y -1
HAT_SOCKET = (0.05, 0.0, 0.8)
HAT_PITCH = 10.0                # degrees, tipped back (front up) so the brim does not hide the face from above
NOSE_D = 0.3                    # the spec says 0.22; bigger so the star reads from the high camera
PAW_PITCH = 32.0                # built into the paw: palm tipped back to show pink from above
HAT_R = 0.2


# ---- helpers -------------------------------------------------------------------------------------------------------
def hull(m, pts, slot, pick=None):
    """Convex hull of points as part of the mesh; pick(d) -> slot by a face's direction from the hull centre."""
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    cen = sum((Vector(p) for p in pts), Vector()) / len(pts)
    for f in ret["geom"]:
        if isinstance(f, bmesh.types.BMFace) and f.is_valid:
            d = (f.calc_center_median() - cen).normalized()
            f.material_index = m.slots.index(pick(d) if pick else slot)


def blob(rnd, centre, radii, n=14, rough=0.18, zmin=None):
    """Points on a lumpy ellipsoid; zmin flattens the bottom."""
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


def cone(m, base, tip, r, slot, n=4, turn=45.0, r2=None):
    """Pyramid from a base centre to a tip (claws, nose rays). r2 squashes the base one way."""
    base, tip = Vector(base), Vector(tip)
    d = (tip - base).normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u)
    rb = r2 if r2 is not None else r
    ring = add_ring(m, [base + u * (r * math.cos(math.radians(turn + 360 * i / n)))
                        + v * (rb * math.sin(math.radians(turn + 360 * i / n))) for i in range(n)])
    apex = m.bm.verts.new(tip)
    m.face(ring, slot)
    for i in range(n):
        m.face([ring[i], ring[(i + 1) % n], apex], slot)


def lathe(m, levels, slot, n=10, rot=18.0, jitter=0.0, top=None):
    """Closed stack of n-gon rings. levels = [(radius, z, x shift)]; top = z of a closing point (else a flat cap)."""
    rings = []
    for r, z, dx in levels:
        rings.append(add_ring(m, [(x + dx, y, zz) for x, y, zz in
                                  poly_ring(n, r, r, z, rot=rot, rnd=m.rnd, jitter=jitter)]))
    m.face(rings[0], slot)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, slot)
    if top is None:
        m.face(rings[-1][::-1], slot)
    else:
        apex = m.bm.verts.new((levels[-1][2], 0, top))
        for i in range(n):
            m.face((rings[-1][i], rings[-1][(i + 1) % n], apex), slot)
    return rings


def prism(m, pts, z0, z1, slot):
    """Extrude a 2D outline (any simple polygon, counter-clockwise) from z0 to z1."""
    bot = add_ring(m, [(x, y, z0) for x, y in pts])
    top = add_ring(m, [(x, y, z1) for x, y in pts])
    bridge(m, bot, top, slot)
    cap(m, top, slot, fill=True)
    cap(m, bot, slot, up=False, fill=True)


def inside(p, poly):
    """Point in a simple 2D polygon."""
    x, y, hit = p[0], p[1], False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def grow(poly, d):
    """Push a counter-clockwise outline outward by d (inward if negative)."""
    out, n = [], len(poly)
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e0, e1 = (b - a).normalized(), (c - b).normalized()
        nrm = (Vector((e0.y, -e0.x)) + Vector((e1.y, -e1.x))).normalized()
        out.append((b.x + nrm.x * d, b.y + nrm.y * d))
    return out


def triangulate(points, edges):
    """Constrained Delaunay over 2D points; returns (points, triangles), every triangle counter-clockwise."""
    res = delaunay_2d_cdt([Vector(p) for p in points], edges, [], 0, 1e-5)
    pts = [(v.x, v.y) for v in res[0]]
    tris = []
    for f in res[2]:
        (ax, ay), (bx, by), (cx, cy) = (pts[i] for i in f)
        tris.append(tuple(f) if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0 else tuple(f)[::-1])
    return pts, tris


def key(p):
    return (round(p[0], 4), round(p[1], 4))


# ---- lawn and pond -------------------------------------------------------------------------------------------------
def kidney(centre=(0.0, 0.0)):
    """The pond outline, counter-clockwise, POND_SIZE across, its dent on the +Y side (Unreal -Y)."""
    raw = []
    for i in range(POND_N):
        t = 2 * math.pi * i / POND_N
        x = math.cos(t)
        raw.append((x, 0.4 * math.sin(t) + POND_BEND * x * x))
    x0, x1 = min(p[0] for p in raw), max(p[0] for p in raw)
    y0, y1 = min(p[1] for p in raw), max(p[1] for p in raw)
    return [(centre[0] + ((x - x0) / (x1 - x0) - 0.5) * POND_SIZE[0],
             centre[1] + ((y - y0) / (y1 - y0) - 0.5) * POND_SIZE[1]) for x, y in raw]


def mound_height(r):
    """A cone with an eased foot and crown: the gentlest steepest slope a 0.5 m mound 6 m across can have
    without a sharp crease at its foot."""
    if r >= MOUND_R:
        return 0.0
    d, a = MOUND_R - r, MOUND_EASE
    s = MOUND_H / (MOUND_R - a)
    if d < a:
        return s * d * d / (2 * a)
    if d < MOUND_R - a:
        return s * (d - a / 2)
    return MOUND_H - s * (MOUND_R - d) ** 2 / (2 * a)


def lawn_z(x, y):
    return max(mound_height(math.hypot(x - cx, y - cy)) for cx, cy in MOUNDS)


def path_slabs(rnd):
    """Irregular six-sided slabs along a smooth curve through PATH, alternating a little left and right."""
    pts = []
    for i in range(len(PATH) - 1):                      # Catmull-Rom
        p0, p1, p2, p3 = (Vector(PATH[max(0, min(len(PATH) - 1, i + k))]) for k in (-1, 0, 1, 2))
        for s in range(24):
            t = s / 24
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    pts.append(Vector(PATH[-1]))
    slabs, run, side = [], SLAB_GAP * 0.5, 1
    hx, hy = LAWN_SIZE[0] / 2 - 0.25, LAWN_SIZE[1] / 2 - 0.25
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length
        while run <= seg:
            c = a.lerp(b, run / seg)
            d = (b - a).normalized()
            ang = math.atan2(d.y, d.x) + rnd.uniform(-0.2, 0.2)
            c = c + Vector((-d.y, d.x)) * (0.13 * side)
            side = -side
            poly = []
            for k in range(6):
                t = 2 * math.pi * (k + rnd.uniform(-0.22, 0.22)) / 6
                u, v = SLAB_R[0] * math.cos(t) * rnd.uniform(0.86, 1.0), SLAB_R[1] * math.sin(t) * rnd.uniform(0.86, 1.0)
                poly.append((c.x + u * math.cos(ang) - v * math.sin(ang), c.y + u * math.sin(ang) + v * math.cos(ang)))
            if all(abs(x) < hx and abs(y) < hy for x, y in poly):
                assert all(math.hypot(c.x - mx, c.y - my) > MOUND_R + 1.0 for mx, my in MOUNDS), "path crosses a mound"
                slabs.append(poly)
            run += SLAB_GAP
        run -= seg
    return slabs


def build_lawn():
    m = Mesh("SM_Garden_Lawn", ["Grass", "Path", "Bank"], seed=101)
    rnd = m.rnd
    hx, hy = LAWN_SIZE[0] / 2, LAWN_SIZE[1] / 2
    hole = kidney(POND_C)
    rim = grow(hole, POND_RIM)
    slabs = path_slabs(rnd)

    pts, edges = [], []

    def loop(poly):
        base = len(pts)
        pts.extend(poly)
        edges.extend((base + i, base + (i + 1) % len(poly)) for i in range(len(poly)))

    # outer edge, split so the border triangles stay well shaped
    nx, ny = round(LAWN_SIZE[0] / FILL_STEP), round(LAWN_SIZE[1] / FILL_STEP)
    outer = ([(-hx + 2 * hx * i / nx, -hy) for i in range(nx)] + [(hx, -hy + 2 * hy * i / ny) for i in range(ny)]
             + [(hx - 2 * hx * i / nx, hy) for i in range(nx)] + [(-hx, hy - 2 * hy * i / ny) for i in range(ny)])
    loop(outer)
    loop(hole)
    loop(rim)
    for s in slabs:
        loop(s)
    for cx, cy in MOUNDS:                                # staggered rings, so the slope is evenly faceted
        for k in range(MOUND_RINGS):
            r = MOUND_R * (1 - k / MOUND_RINGS)
            loop([(cx + r * math.cos(2 * math.pi * (i + 0.5 * (k % 2)) / MOUND_SEG),
                   cy + r * math.sin(2 * math.pi * (i + 0.5 * (k % 2)) / MOUND_SEG)) for i in range(MOUND_SEG)])
        pts.append((cx, cy))
    # loose points over the flat grass, clear of everything drawn above
    keep_off = grow(rim, 1.0)
    slab_c = [(sum(p[0] for p in s) / 6, sum(p[1] for p in s) / 6) for s in slabs]
    gx, gy = int(LAWN_SIZE[0] / FILL_STEP), int(LAWN_SIZE[1] / FILL_STEP)
    for i in range(1, gx):
        for j in range(1, gy):
            p = (-hx + 2 * hx * i / gx + rnd.uniform(-0.8, 0.8), -hy + 2 * hy * j / gy + rnd.uniform(-0.8, 0.8))
            if (inside(p, keep_off) or any(math.hypot(p[0] - cx, p[1] - cy) < MOUND_R + 0.9 for cx, cy in MOUNDS)
                    or any(math.hypot(p[0] - cx, p[1] - cy) < 1.5 for cx, cy in slab_c)):
                continue
            pts.append(p)

    # top: grass, path slabs and the pond rim, all in one welded sheet (flat except the mounds)
    tp, tris = triangulate(pts, edges)
    tv = [m.bm.verts.new((x, y, lawn_z(x, y))) for x, y in tp]
    top = {key(p): v for p, v in zip(tp, tv)}
    for t in tris:
        c = (sum(tp[i][0] for i in t) / 3, sum(tp[i][1] for i in t) / 3)
        if inside(c, hole):
            continue
        paved = inside(c, rim) or any(inside(c, s) for s in slabs)
        m.face([tv[i] for i in t], "Path" if paved else "Grass")

    # underside (the hole goes right through) and the soil banks
    low_outer = [(x * (hx - BANK_TAPER) / hx, y * (hy - BANK_TAPER) / hy) for x, y in outer]
    bp, btris = triangulate(low_outer + hole, [(i, (i + 1) % len(outer)) for i in range(len(outer))]
                            + [(len(outer) + i, len(outer) + (i + 1) % len(hole)) for i in range(len(hole))])
    bv = [m.bm.verts.new((x, y, -LAWN_THICK)) for x, y in bp]
    low = {key(p): v for p, v in zip(bp, bv)}
    for t in btris:
        c = (sum(bp[i][0] for i in t) / 3, sum(bp[i][1] for i in t) / 3)
        if not inside(c, hole):
            m.face([bv[i] for i in t][::-1], "Bank")
    n = len(outer)
    for i in range(n):                                   # outer bank faces out
        j = (i + 1) % n
        m.face((top[key(outer[j])], top[key(outer[i])], low[key(low_outer[i])], low[key(low_outer[j])]), "Bank")
    n = len(hole)
    for i in range(n):                                   # pond bank faces into the hole
        j = (i + 1) % n
        m.face((top[key(hole[i])], top[key(hole[j])], low[key(hole[j])], low[key(hole[i])]), "Bank")
    return [m.finish(recalc=False)]


def build_pond():
    m = Mesh("SM_Garden_Pond", ["Water", "Lily", "Flower"], seed=102)
    rnd = m.rnd
    shape = kidney()
    edge = grow(shape, POND_SKIRT)
    core = grow(shape, -1.1)
    pts, tris = triangulate(edge + core, [(i, (i + 1) % len(edge)) for i in range(len(edge))])
    lifted = {key(p): rnd.uniform(0.015, 0.04) for p in core}       # a few low facets so the water is not one flat tile
    for t in tris:
        c = (sum(pts[i][0] for i in t) / 3, sum(pts[i][1] for i in t) / 3)
        if inside(c, edge):
            m.one_sided([(pts[i][0], pts[i][1], lifted.get(key(pts[i]), 0.0)) for i in t], "Water", (0, 0, 1))
    # three lily pads (round leaves with a wedge cut out), the biggest with a closed bud
    for (x, y), r, turn in (((-1.7, -0.55), 0.42, 40), ((1.3, -1.0), 0.34, 200), ((2.3, 0.75), 0.28, 310)):
        assert inside((x, y), grow(shape, -r)), "lily pad off the water"
        leaf = [(x, y)] + [(x + r * rnd.uniform(0.9, 1.0) * math.cos(math.radians(turn + 25 + 310 * i / 8)),
                            y + r * rnd.uniform(0.9, 1.0) * math.sin(math.radians(turn + 25 + 310 * i / 8)))
                           for i in range(9)]
        prism(m, leaf, -0.02, 0.05, "Lily")
    bx, by = -1.62, -0.5
    for i in range(5):
        a = 2 * math.pi * i / 5
        cone(m, (bx + 0.05 * math.cos(a), by + 0.05 * math.sin(a), 0.05),
             (bx + 0.1 * math.cos(a), by + 0.1 * math.sin(a), 0.2), 0.05, "Flower", n=4)
    cone(m, (bx, by, 0.05), (bx, by, 0.24), 0.06, "Flower", n=5)
    return [m.finish()]


# ---- bed -----------------------------------------------------------------------------------------------------------
def build_bed():
    m = Mesh("SM_Garden_Bed", ["Wood", "Soil", "Petal", "Leaf"], seed=103)
    rnd = m.rnd
    sx, sy, sz = BED
    post = 0.14
    for ax in (1, -1):
        for ay in (1, -1):
            chamfer_box(m, (ax * (sx - post) / 2, ay * (sy - post) / 2, sz / 2), (post, post, sz), 0.02, "Wood")
    course = (sz - 0.06) / 2                             # two plank courses with a dark gap between
    for k in range(2):
        z = 0.02 + course / 2 + k * (course + 0.02)
        for ay in (1, -1):
            chamfer_box(m, (rnd.uniform(-0.01, 0.01), ay * (sy / 2 - 0.045), z),
                        (sx - 2 * post + 0.04, 0.06, course), 0.012, "Wood", jitter=0.004)
        for ax in (1, -1):
            chamfer_box(m, (ax * (sx / 2 - 0.045), rnd.uniform(-0.01, 0.01), z),
                        (0.06, sy - 2 * post + 0.04, course), 0.012, "Wood", jitter=0.004)
    # soil: a lumpy sheet just under the plank tops, closed down to the ground inside the planks
    nx, ny, ix, iy = 8, 3, sx / 2 - 0.07, sy / 2 - 0.07
    grid = [[m.bm.verts.new((-ix + 2 * ix * i / nx, -iy + 2 * iy * j / ny,
                             sz - 0.09 + (rnd.uniform(-0.025, 0.03) if 0 < j < ny else 0.0)))
             for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            m.face((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]), "Soil")
    edge = grid[0] + [grid[j][nx] for j in range(1, ny)] + grid[ny][::-1] + [grid[j][0] for j in range(ny - 1, 0, -1)]
    foot = add_ring(m, [(v.co.x, v.co.y, 0.02) for v in edge])
    bridge(m, foot, edge, "Soil")
    m.face(foot[::-1], "Soil")
    # five flower clumps: a leaf mound and three chunky flower heads each
    for i in range(5):
        cx, cy = -1.1 + 0.55 * i + rnd.uniform(-0.06, 0.06), rnd.uniform(-0.2, 0.2)
        hull(m, blob(rnd, (cx, cy, sz - 0.02), (0.23, 0.2, 0.14), n=12, zmin=sz - 0.1), "Leaf")
        for k in range(3):
            a = 2 * math.pi * (k + rnd.uniform(-0.2, 0.2)) / 3 + i
            fx, fy, fz = cx + 0.11 * math.cos(a), cy + 0.1 * math.sin(a), sz + rnd.uniform(0.12, 0.2)
            ring = add_ring(m, poly_ring(5, 0.085, 0.085, fz, rot=rnd.uniform(0, 72)))
            for v in ring:
                v.co.x += fx
                v.co.y += fy
            up, down = m.bm.verts.new((fx, fy, fz + 0.05)), m.bm.verts.new((fx, fy, fz - 0.07))
            for q in range(5):
                m.face((ring[q], ring[(q + 1) % 5], up), "Petal")
                m.face((ring[(q + 1) % 5], ring[q], down), "Petal")
    return [m.finish()]


# ---- molehill, ridge, clod -----------------------------------------------------------------------------------------
def build_molehill():
    m = Mesh("SM_Garden_Molehill", ["Soil", "Hole"], seed=104)
    rnd = m.rnd
    n = 12

    def ring(r, z, jit=0.0, zlo=0.0, zhi=0.0, rot=0.0):
        return add_ring(m, [(x, y, zz + rnd.uniform(zlo, zhi)) for x, y, zz in
                            poly_ring(n, r, r, z, rot=rot, rnd=rnd, jitter=jit)])

    foot = ring(HILL_R, -0.02, jit=0.03)
    mid = ring(HILL_R - 0.13, HILL_H * 0.55, jit=0.03, zlo=-0.03, zhi=0.03, rot=15)
    crest = ring(HILL_HOLE_R + 0.1, HILL_H, zlo=-0.06, zhi=0.0)
    lip = ring(HILL_HOLE_R, HILL_H - 0.07, zlo=-0.03, zhi=0.0)
    dark = ring(HILL_HOLE_R, 0.12)
    floor = ring(HILL_HOLE_R - 0.03, 0.02)
    bridge(m, foot, mid, "Soil")
    bridge(m, mid, crest, "Soil")
    bridge(m, crest, lip, "Soil")
    bridge(m, lip, dark, "Soil")
    bridge(m, dark, floor, "Hole")
    m.face(floor[::-1], "Hole")
    m.face(foot, "Soil")
    for i in range(6):                                   # clods rolled down the slope
        a = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / 6
        r = rnd.uniform(0.74, 0.84)
        s = rnd.uniform(0.05, 0.08)
        hull(m, blob(rnd, (r * math.cos(a), r * math.sin(a), 0.06), (s * 1.2, s, s * 0.9), n=9, zmin=-0.02), "Soil")
    return [m.finish(recalc=False)]


def build_ridge():
    """Cross-sections along X: grass flanks, torn lips, soil pushing up through the split."""
    m = Mesh("SM_Garden_Ridge", ["Grass", "Soil"], seed=105)
    rnd = m.rnd
    L, W, H = RIDGE
    xs = [-0.5, -0.43, -0.27, -0.08, 0.1, 0.27, 0.41, 0.5]      # fractions of L
    ws = [0.5, 0.8, 0.95, 0.9, 1.0, 0.96, 0.84, 0.55]           # fractions of W / 2 (blunt ends, wider head)
    hs = [0.06, 0.42, 0.7, 0.8, 0.88, 0.86, 0.55, 0.06]         # fractions of H (the soil crest adds the rest)
    slots = ["Grass", "Grass", "Soil", "Soil", "Soil", "Soil", "Grass", "Grass"]
    rows = []
    for k, (x, w, h) in enumerate(zip(xs, ws, hs)):
        w, h = w * W / 2, h * H
        end = k in (0, len(xs) - 1)
        yc = 0.0 if end else (0.1 if k % 2 else -0.1) * w + rnd.uniform(-0.03, 0.03)    # the split zig-zags
        gap = 0.1 if end else rnd.uniform(0.24, 0.4)                                   # and gapes unevenly
        lipl, lipr = h * rnd.uniform(0.82, 1.0), h * rnd.uniform(0.82, 1.0)
        rows.append(add_ring(m, [
            (x * L, -w, -0.02), (x * L, -0.72 * w, 0.6 * h), (x * L, yc - gap * w, lipl),
            (x * L, yc - gap * 0.55 * w, 0.72 * h),
            (x * L + (0 if end else rnd.uniform(-0.04, 0.04)), yc, min(H, h + (0.0 if end else rnd.uniform(0.02, 0.045)))),
            (x * L, yc + gap * 0.55 * w, 0.72 * h), (x * L, yc + gap * w, lipr), (x * L, 0.72 * w, 0.6 * h),
            (x * L, w, -0.02)]))
    for a, b in zip(rows, rows[1:]):
        for j in range(8):
            m.face((a[j], a[j + 1], b[j + 1], b[j]), slots[j])
        m.face((a[8], a[0], b[0], b[8]), "Grass")         # underside
    m.face(rows[0], "Grass")
    m.face(rows[-1][::-1], "Grass")
    return [m.finish()]


def build_clod():
    m = Mesh("SM_Garden_Clod", ["Soil"], seed=106)
    hull(m, blob(m.rnd, (0, 0, 0), (CLOD * 0.5, CLOD * 0.42, CLOD * 0.38), n=9, rough=0.2), "Soil")
    return [m.finish()]


# ---- the mole ------------------------------------------------------------------------------------------------------
def build_mole_body():
    m = Mesh("SM_Garden_MoleBody", ["Fur", "Eye", "Tooth"], seed=107)
    # pear: fat belly, small round head (narrow enough at HAT_SOCKET for the hat to sit over it)
    lathe(m, [(0.34, 0.0, 0.0), (0.4, 0.14, 0.0), (0.4, 0.3, 0.0), (0.365, 0.46, 0.02), (0.31, 0.58, 0.05),
              (0.275, 0.68, 0.07), (0.22, 0.77, 0.07), (0.14, 0.85, 0.06)], "Fur", n=10, jitter=0.006, top=0.9)
    # stub muzzle tilted up toward the camera; the nose goes on its tip (NOSE_SOCKET)
    hull(m, [(0.22, 0.16, 0.5), (0.22, -0.16, 0.5), (0.22, 0.13, 0.74), (0.22, -0.13, 0.74), (0.25, 0.0, 0.8),
             (0.46, 0.08, 0.615), (0.46, -0.08, 0.615), (0.485, 0.065, 0.715), (0.485, -0.065, 0.715),
             (0.43, 0.0, 0.58), (0.47, 0.0, 0.74)], "Fur")
    for sy in (1, -1):
        hull(m, blob(m.rnd, (0.285, sy * 0.17, 0.705), (0.05, 0.055, 0.06), n=10, rough=0.0), "Eye")
        chamfer_box(m, (0.43, sy * 0.027, 0.565), (0.03, 0.048, 0.08), 0.007, "Tooth")
    return [m.finish()]


def build_mole_nose():
    """Pointing +X from its back centre: a stem, a button, and ten rays (long and short by turns)."""
    m = Mesh("SM_Garden_MoleNose", ["Nose"], seed=108)
    back = add_ring(m, [(0.0, y, z) for y, z, _ in poly_ring(8, 0.06, 0.06, 0)])
    front = add_ring(m, [(0.045, y, z) for y, z, _ in poly_ring(8, 0.085, 0.085, 0)])
    tip = m.bm.verts.new((0.085, 0, 0))
    m.face(back[::-1], "Nose")
    bridge(m, back, front, "Nose")
    for i in range(8):
        m.face((front[i], front[(i + 1) % 8], tip), "Nose")
    for i in range(10):
        a = 2 * math.pi * i / 10
        r = NOSE_D / 2 * (1.0 if i % 2 == 0 else 0.8)
        cone(m, (0.035, 0.055 * math.cos(a), 0.055 * math.sin(a)), (0.06, r * math.cos(a), r * math.sin(a)),
             0.036, "Nose", n=4)
    return [m.finish()]


def build_mole_paw():
    """The paw for Blender +Y (Unreal -Y): raised, palm forward, leaning out to +Y. Mirror on Y for the other."""
    m = Mesh("SM_Garden_MolePaw", ["Nose", "Fur", "Claw"], seed=109)
    # tips out toward +Y, and back so the pink palm faces up and forward
    lean = Matrix.Rotation(math.radians(-16), 3, "X") @ Matrix.Rotation(math.radians(-PAW_PITCH), 3, "Y")

    def at(x, y, z):
        return tuple(lean @ Vector((x, y, z)))

    # fur wrist stub
    hull(m, [at(x, y, z) for x, y, z in ((-0.02, -0.05, -0.03), (-0.02, 0.05, -0.03), (0.07, -0.05, -0.02),
                                         (0.07, 0.05, -0.02), (-0.01, -0.06, 0.06), (-0.01, 0.06, 0.06),
                                         (0.08, -0.06, 0.07), (0.08, 0.06, 0.07))], "Fur")
    # the spade: pink palm facing +X, fur on the back, wider on the thumb side (+Y)
    outline = [(-0.07, 0.04), (-0.1, 0.12), (-0.085, 0.2), (0.0, 0.22), (0.095, 0.2), (0.13, 0.13), (0.09, 0.04)]
    hull(m, [at(x, y, z) for y, z in outline for x in (0.03, 0.105)]
         + [at(0.125, 0.01, 0.13), at(0.015, 0.01, 0.13)], "Fur",
         pick=lambda d: "Nose" if d.x > 0.15 else "Fur")
    for y, dy in ((-0.07, -0.02), (-0.02, -0.006), (0.04, 0.01), (0.095, 0.03)):
        cone(m, at(0.07, y, 0.19), at(0.095, y + dy, 0.275), 0.036, "Claw", n=4, r2=0.03)
    return [m.finish()]


def build_mole_hat():
    m = Mesh("SM_Garden_MoleHat", ["Hat", "Lamp"], seed=110)
    r = HAT_R
    # brim: a thin plate, longer at the front (the peak)
    brim = [(r * math.cos(2 * math.pi * i / 12) * (1.18 if math.cos(2 * math.pi * i / 12) > 0.6 else 1.0),
             r * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    prism(m, brim, 0.0, 0.028, "Hat")
    lathe(m, [(r * 0.85, 0.01, 0.0), (r * 0.85, 0.06, 0.0), (r * 0.74, 0.12, 0.0), (r * 0.45, 0.165, 0.0)],
          "Hat", n=8, rot=22.5, top=0.18)
    # crest along the top
    hull(m, [(x, y, z) for x, z in ((-0.16, 0.085), (-0.09, 0.175), (0.0, 0.2), (0.09, 0.175), (0.16, 0.085))
             for y in (-0.028, 0.028)] + [(-0.14, 0, 0.03), (0.14, 0, 0.03)], "Hat")
    # lamp: a housing on the front and a glowing lens
    hull(m, [(x, y, z) for x in (0.1, 0.205) for y in (-0.055, 0.055) for z in (0.045, 0.15)], "Hat")
    lens = add_ring(m, [(0.205, y, z + 0.098) for y, z, _ in poly_ring(6, 0.042, 0.042, 0)])
    glass = add_ring(m, [(0.228, y, z + 0.098) for y, z, _ in poly_ring(6, 0.032, 0.032, 0)])
    bridge(m, lens, glass, "Lamp")
    m.face(lens[::-1], "Lamp")
    m.face(glass, "Lamp")
    return [m.finish()]


ASSETS = [
    Asset("SM_Garden_Lawn", build_lawn, {"Grass": LAWN, "Path": PAVING, "Bank": SOIL}),
    Asset("SM_Garden_Pond", build_pond, {"Water": WATER, "Lily": mi("IslandGrass"), "Flower": PETAL}),
    Asset("SM_Garden_Bed", build_bed, {"Wood": mi("DockWood"), "Soil": SOIL, "Petal": PETAL,
                                       "Leaf": mi("IslandGrassDark")}),
    Asset("SM_Garden_Molehill", build_molehill, {"Soil": SOIL, "Hole": HOLE}),
    Asset("SM_Garden_Ridge", build_ridge, {"Grass": LAWN, "Soil": SOIL}),
    Asset("SM_Garden_Clod", build_clod, {"Soil": SOIL}),
    Asset("SM_Garden_MoleBody", build_mole_body, {"Fur": FUR, "Eye": HOLE, "Tooth": mi("Cream")}),
    Asset("SM_Garden_MoleNose", build_mole_nose, {"Nose": NOSE}),
    Asset("SM_Garden_MolePaw", build_mole_paw, {"Nose": NOSE, "Fur": FUR, "Claw": mi("Cream")}),
    Asset("SM_Garden_MoleHat", build_mole_hat, {"Hat": mi("Gold"), "Lamp": mi("Sun")}),
]
