"""Broadleaf trees: a general-purpose pack of stylised deciduous trees (back gardens, fairs, lakesides, castle grounds,
village boards, race-course dressing). Replaces the old SM_PuffTree* meshes.

Look: chunky faceted canopies of 3 to 9 overlapping, jittered icospheres (flat shaded) on a 6-sided tapered trunk whose
branch stubs dive into the blobs. Two leaf slots so the cel bands read: `Leaf` (the darker underside blobs and the
undersides of the top blobs) and `LeafTop` (the lit top blobs). Themes are material swaps (Autumn, Blossom use the same
builders with other colours and seeds).

Every asset: origin at the centre of the trunk foot (between the trunks for Birch_B), z = 0 on the ground, front +X.
Collision is UCX convex hulls: one round the trunk (up to where the canopy starts) and a canopy hull ONLY where the
canopy comes low enough to touch a 0.5 m ball (Bush, Topiary). Branches and high canopies are left open so balls and
cameras pass through the leaves.

  * SM_Broadleaf_Round_A    classic round tree, fat trunk, tall 6-blob crown  ~5.7 x 7 m     trunk hull
  * SM_Broadleaf_Round_B    strongly leaning trunk, wide flat lopsided crown   ~6.6 x 6 m   trunk hull
  * SM_Broadleaf_Round_C    small tree, forked trunk, two canopy clumps         ~3.5 x 5 m   trunk hull (both forks)
  * SM_Broadleaf_Poplar_A   tall narrow poplar, stacked long blobs              ~2 x 9 m     trunk hull
  * SM_Broadleaf_Poplar_B   shorter poplar with a bent tip                      ~1.8 x 7 m   trunk hull
  * SM_Broadleaf_Oak_Giant  landmark oak: buttressed trunk, roots, wide crown   ~12 x 13 m   trunk hull + root-flare ramp
  * SM_Broadleaf_Autumn_A   round tree in orange autumn leaves                  ~5 x 7 m     trunk hull
  * SM_Broadleaf_Autumn_B   small russet tree (clay red, orange top), twigs     ~4 x 5.5 m   trunk hull
  * SM_Broadleaf_Blossom_A  cherry blossom: twisty dark trunk, flat pink crown  ~5 x 5 m     trunk hull
  * SM_Broadleaf_Fruit_A    apple tree studded with chunky red apples           ~4 x 5 m     trunk hull
  * SM_Broadleaf_Birch_A    slim white birch with dark bark dashes              ~2.5 x 8 m   trunk hull
  * SM_Broadleaf_Birch_B    twin-trunk birch clump (origin between the trunks)  ~3 x 7 m     two trunk hulls
  * SM_Broadleaf_Willow_A   weeping willow: dome plus 32 pointed hanging strands ~8 x 7 m     trunk hull (curtain tips stop
                            about 0.8 m up, so balls roll underneath)
  * SM_Broadleaf_Sapling_A  young forked tree tied to a short pale stake        ~1 x 2.2 m   one box (1.05 m)
  * SM_Broadleaf_Topiary_A  clipped ball on a stem in a square stone planter    ~1.2 x 2 m   planter box + ball hull
  * SM_Broadleaf_Bush_A     (extra) round leafy bush sitting on the ground      ~2.2 x 1.3 m one canopy hull
  * SM_Broadleaf_Stump_A    (extra) sawn stump with 5 blunt root flares         ~1.3 x 0.5 m one hull
"""
import math
from kit_lib import *
from graveyard import limb
from mathutils import Matrix, Vector
import props_palette as P

mi = P.mi

# TUNE
CANOPY_SUB = 2          # bmesh icosphere subdivisions for canopy blobs (2 = 80 tris, 1 = a 20-tri icosahedron)
CANOPY_JITTER = 0.13    # radial vertex jitter of a blob (fraction of its radius)
CANOPY_FLAT = 0.62      # blob bottoms are cut flat this far below the centre (fraction of rz): big flat undersides
UNDER_NZ = -0.3         # faces of a top blob pointing further down than this use the dark Leaf slot
TRUNK_SIDES = 6

EXTRA_COLOURS = {
    "PropBroadleafBlossomPale": ((1.0, 0.6, 0.76), 0.08, 0.0, 1.0),   # pale pink for the lit tops of blossom
}

BASE = {"Trunk": mi("PropBark"), "Leaf": mi("PropLeafMid"), "LeafTop": mi("PropLeafLight")}


# ---- helpers -------------------------------------------------------------------------------------------------------
def leaf_blob(m, centre, radii, slot, under=None, sub=CANOPY_SUB, jitter=CANOPY_JITTER, flat=CANOPY_FLAT):
    """One jittered icosphere. `under` (a slot) repaints its downward faces, so a light top blob keeps a dark belly."""
    r = m.rnd
    old = set(m.bm.faces)
    ret = bmesh.ops.create_icosphere(m.bm, subdivisions=sub, radius=1.0)
    verts = ret["verts"]
    rot = Matrix.Rotation(r.uniform(0, 6.283), 3, "Z") @ Matrix.Rotation(r.uniform(-0.5, 0.5), 3, "X")
    for v in verts:
        p = rot @ v.co
        p *= 1 + r.uniform(-jitter, jitter)
        p = Vector((p.x * radii[0], p.y * radii[1], max(p.z, -flat) * radii[2]))
        v.co = Vector(centre) + p
    faces = [f for f in m.bm.faces if f not in old]
    m.bm.normal_update()
    for f in faces:
        f.material_index = m.slots.index(under if (under and f.normal.z < UNDER_NZ) else slot)
    return faces


def canopy(m, blobs, leaf="Leaf", top="LeafTop"):
    """blobs = [(centre, radii, is_top)]: top blobs are light with dark undersides, the rest dark."""
    for c, rad, is_top in blobs:
        if is_top:
            leaf_blob(m, c, rad, top, under=leaf)
        else:
            leaf_blob(m, c, rad, leaf)


def crown(rnd, centre, radius, n, rz=0.85, spread=0.55, drop=(-0.6, 0.0), size=(0.52, 0.66), lop=(1.0, 1.0)):
    """A crown of n blobs round `centre`: n - 1 round the rim (dark, lower) and one big lit blob on top.
    lop scales the rim offsets in x / y (lopsided crowns)."""
    out = []
    cx, cy, cz = centre
    a0 = rnd.uniform(0, 360)
    for i in range(n - 1):
        a = math.radians(a0 + 360.0 * i / (n - 1) + rnd.uniform(-18, 18))
        d = radius * spread * rnd.uniform(0.85, 1.1)
        s = radius * rnd.uniform(*size)
        z = cz + radius * rz * rnd.uniform(*drop)
        out.append(((cx + d * math.cos(a) * lop[0], cy + d * math.sin(a) * lop[1], z), (s, s, s * rz),
                    z > cz - radius * 0.12))
    s = radius * rnd.uniform(0.62, 0.72)
    out.append(((cx + rnd.uniform(-0.1, 0.1) * radius, cy + rnd.uniform(-0.1, 0.1) * radius, cz + radius * rz * 0.32),
                (s, s, s * rz), True))
    return out


def trunk(m, pts, radii, slot="Trunk", n=TRUNK_SIDES):
    limb(m, pts, radii, slot, n=n)


def stubs(m, starts, ends, r0, r1, slot="Trunk"):
    """Branch stubs from the trunk diving into the canopy blobs."""
    for a, b in zip(starts, ends):
        a, b = Vector(a), Vector(b)
        mid = a.lerp(b, 0.5) + Vector((0, 0, (b - a).length * 0.12))
        limb(m, [a, mid, b], [r0, (r0 + r1) / 2, r1], slot, n=5)


def roots(m, rnd, count, r_out, thick, z_top, slot="Trunk", turn=0.0, centre=(0.0, 0.0)):
    """Short root nubs splayed round the foot (wedges that end at ground level)."""
    cx, cy = centre
    for k in range(count):
        a = math.radians(turn + 360.0 * k / count + rnd.uniform(-15, 15))
        ca, sa = math.cos(a), math.sin(a)
        ro = r_out * rnd.uniform(0.85, 1.15)
        d, q = Vector((ca, sa, 0)), Vector((-sa, ca, 0))
        o = Vector((cx, cy, 0))
        ri = ro * 0.25
        # chunky toy root: wide at the trunk, a rounded shoulder half-way, a blunt nose (no knife-thin spikes)
        pts = [o + d * ri + q * thick, o + d * ri - q * thick,
               o + d * ri + q * thick * 0.7 + Vector((0, 0, z_top)), o + d * ri - q * thick * 0.7 + Vector((0, 0, z_top)),
               o + d * ro * 0.6 + q * thick * 0.8, o + d * ro * 0.6 - q * thick * 0.8,
               o + d * ro * 0.6 + q * thick * 0.4 + Vector((0, 0, z_top * 0.45)),
               o + d * ro * 0.6 - q * thick * 0.4 + Vector((0, 0, z_top * 0.45)),
               o + d * ro + q * thick * 0.55, o + d * ro - q * thick * 0.55,
               o + d * ro * 0.94 + Vector((0, 0, thick * 0.7))]
        hull(m, pts, slot)


def hull(m, pts, slot):
    """Convex hull of points added to the mesh (root flares, wedges)."""
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    for f in ret["geom"]:
        if isinstance(f, bmesh.types.BMFace) and f.is_valid:
            f.material_index = m.slots.index(slot)


def ring_pts(c, r, z, n=6):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def trunk_hull(base, top, r_base, r_top, z_top):
    """Points for a tapered trunk hull from the ground (z 0) to z_top."""
    return ring_pts(base, r_base, 0.0) + ring_pts(top, r_top, z_top)


def flatten_foot(obj, z=0.0):
    """Clamp everything below the ground to it (roots and leaning trunks), so the asset sits at z 0."""
    for v in obj.data.vertices:
        if v.co.z < z:
            v.co.z = z


# ---- round trees ---------------------------------------------------------------------------------------------------
def round_tree(name, seed, height, crown_r, blobs, trunk_r, lean=(0.0, 0.0), leaf="Leaf", top="LeafTop",
               extra_slots=(), lop=(1.0, 1.0), twigs=0, rz=0.85):
    """Shared builder of the round family. Returns (mesh, crown blob list, trunk top) before finishing."""
    m = Mesh(name, ["Trunk", leaf, top] + list(extra_slots), seed)
    r = m.rnd
    cz = height - crown_r * rz * 1.0
    cx, cy = lean
    bottom = cz - crown_r * rz * 0.45
    tz = cz - crown_r * rz * 0.1
    trunk(m, [(0, 0, 0), (0, 0, 0.35), (cx * 0.35, cy * 0.35, bottom * 0.55), (cx * 0.8, cy * 0.8, bottom),
              (cx, cy, tz)], [trunk_r * 1.35, trunk_r * 1.05, trunk_r * 0.88, trunk_r * 0.7, trunk_r * 0.5])
    roots(m, r, 3, trunk_r * 2.6, trunk_r * 0.8, 0.5, turn=r.uniform(0, 120))
    bl = crown(r, (cx, cy, cz), crown_r, blobs, rz=rz, lop=lop)
    # two stubs from the upper trunk into two of the lower blobs
    low = sorted(bl[:-1], key=lambda b: b[0][2])[:2]
    starts = [(cx * 0.7, cy * 0.7, bottom * 0.9), (cx * 0.85, cy * 0.85, bottom * 1.02)]
    stubs(m, starts, [Vector(b[0]).lerp(Vector((cx, cy, cz)), 0.25) for b in low], trunk_r * 0.45, trunk_r * 0.22)
    canopy(m, bl, leaf, top)
    for k in range(twigs):                                       # bare twig tips poking out of the crown
        b = bl[k % (len(bl) - 1)]
        c = Vector(b[0])
        out = (c - Vector((cx, cy, cz))).normalized()
        out = (out + Vector((0, 0, 0.5))).normalized()
        tip = c + out * b[1][0] * 1.6
        limb(m, [c, c.lerp(tip, 0.6) + Vector((0, 0, 0.1)), tip], [0.13, 0.09, 0.045], "Trunk", n=4)
    return m, bl, (cx, cy, bottom), trunk_r


def finish_round(m, name, trunk_top, trunk_r):
    ob = m.finish()
    flatten_foot(ob)
    cx, cy, bottom = trunk_top
    hull = trunk_hull((0, 0), (cx * 0.8, cy * 0.8), trunk_r * 1.1, trunk_r * 0.6, bottom)
    return [ob] + collision_hulls(name, [hull])


def build_round_a():
    m, bl, tt, tr = round_tree("SM_Broadleaf_Round_A", 11, 7.0, 2.5, 6, 0.46)
    return finish_round(m, "SM_Broadleaf_Round_A", tt, tr)


def build_round_b():
    m, bl, tt, tr = round_tree("SM_Broadleaf_Round_B", 23, 6.0, 2.3, 6, 0.3, lean=(1.5, -0.55), lop=(1.6, 0.8),
                                rz=0.62)
    return finish_round(m, "SM_Broadleaf_Round_B", tt, tr)


def build_round_c():
    name = "SM_Broadleaf_Round_C"
    m = Mesh(name, ["Trunk", "Leaf", "LeafTop"], seed=37)
    r = m.rnd
    fork = (0.05, 0.0, 1.05)
    trunk(m, [(0, 0, 0), (0, 0, 0.3), (0.03, 0, 0.7), fork], [0.3, 0.24, 0.2, 0.17])
    roots(m, r, 3, 0.75, 0.13, 0.35, turn=20)
    blobs = []
    for side, (dx, dy, h, cr) in enumerate([(-0.5, -0.95, 4.65, 1.15), (0.55, 0.9, 4.0, 0.95)]):
        tip = (dx * 0.9, dy * 0.9, h - cr * 0.9)
        trunk(m, [fork, (dx * 0.45, dy * 0.45, fork[2] + 0.8), tip], [0.16, 0.12, 0.08])
        blobs += crown(r, (dx, dy, h - cr * 0.75), cr, 4, rz=0.85, spread=0.45)
    canopy(m, blobs)
    ob = m.finish()
    flatten_foot(ob)
    hulls = [trunk_hull((0, 0), fork, 0.24, 0.15, fork[2]),
             ring_pts(fork, 0.13, fork[2]) + ring_pts((-0.4, -0.76), 0.1, 3.0) + ring_pts((0.44, 0.72), 0.1, 2.7)]
    return [ob] + collision_hulls(name, hulls)


# ---- poplars -------------------------------------------------------------------------------------------------------
def poplar(name, seed, height, width, bend):
    """Thin trunk, a column of long blobs that narrows to a point; bend pushes the top blobs sideways (x)."""
    m = Mesh(name, ["Trunk", "Leaf", "LeafTop"], seed=seed)
    r = m.rnd
    base = 1.5
    trunk(m, [(0, 0, 0), (0, 0, 0.3), (0, 0, base + 1.0), (bend * 0.3, 0, height * 0.6)], [0.24, 0.19, 0.15, 0.09])
    roots(m, r, 3, 0.55, 0.1, 0.3, turn=r.uniform(0, 120))
    blobs = []
    n = 5
    col = height - base
    for i in range(n):
        t = i / (n - 1)
        z = base + col * (0.14 + 0.72 * t)
        w = width * 0.5 * (0.82, 1.0, 0.9, 0.7, 0.45)[i] * r.uniform(0.94, 1.04)
        off = bend * t ** 2
        side = 0.12 * width * (1 if i % 2 else -1)
        blobs.append(((off + side * r.uniform(0.5, 1), side * r.uniform(-0.8, 0.8), z),
                      (w, w * 0.95, col * 0.21 * (1.05 - 0.25 * t)), i >= 2))
    # two side blobs half-way up to break the outline
    for k, sgn in enumerate((1, -1)):
        t = 0.3 + 0.2 * k
        w = width * 0.32
        blobs.append(((bend * t ** 2 + sgn * width * 0.3, -sgn * width * 0.15, base + col * (0.2 + 0.6 * t)),
                      (w, w, col * 0.13), k == 1))
    canopy(m, blobs)
    ob = m.finish()
    flatten_foot(ob)
    return [ob] + collision_hulls(name, [trunk_hull((0, 0), (0, 0), 0.17, 0.12, base + 0.5)])


def build_poplar_a():
    return poplar("SM_Broadleaf_Poplar_A", 41, 9.0, 2.0, 0.0)


def build_poplar_b():
    return poplar("SM_Broadleaf_Poplar_B", 43, 7.0, 1.8, 0.95)


# ---- the giant oak -------------------------------------------------------------------------------------------------
def build_oak_giant():
    name = "SM_Broadleaf_Oak_Giant"
    m = Mesh(name, ["Trunk", "Leaf", "LeafTop", "Root"], seed=53)
    r = m.rnd
    # buttressed trunk: an 8-sided loft whose bottom rings bulge on alternate corners
    n = 8
    levels = [(0.0, 1.45, 0.75), (0.6, 1.05, 0.45), (1.6, 0.82, 0.15), (3.0, 0.74, 0.08), (4.4, 0.7, 0.05)]
    loops = []
    for z, rad, bulge in levels:
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n + math.radians(12 * z)            # a slow twist up the trunk
            k = rad * (1 + (bulge if i % 2 == 0 else -bulge * 0.3)) * r.uniform(0.94, 1.06)
            pts.append((k * math.cos(a), k * math.sin(a), z))
        loops.append(add_ring(m, pts))
    cap(m, loops[0], "Trunk", up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Trunk")
    cap(m, loops[-1], "Trunk")
    # great boughs out to the crown
    boughs = []
    for k in range(5):
        a = math.radians(72 * k + r.uniform(-15, 15))
        reach = r.uniform(3.2, 4.0)
        start = (0.35 * math.cos(a), 0.35 * math.sin(a), 4.0)
        elbow = (reach * 0.5 * math.cos(a), reach * 0.5 * math.sin(a), 5.6 + r.uniform(-0.3, 0.3))
        tip = (reach * math.cos(a), reach * math.sin(a), 7.1 + r.uniform(-0.4, 0.4))
        limb(m, [start, elbow, tip], [0.5, 0.36, 0.2], "Trunk", n=6)
        boughs.append(tip)
    limb(m, [(0, 0, 4.2), (0.2, 0.1, 6.5), (0, 0, 8.5)], [0.55, 0.4, 0.22], "Trunk", n=6)
    # exposed roots snaking over the ground
    roots(m, r, 4, 3.0, 0.6, 1.4, slot="Root", turn=0)            # buttress fins between the trunk bulges
    for k in range(3):                                         # and three long roots that snake away
        a = math.radians(120 * k + 50 + r.uniform(-12, 12))
        ca, sa = math.cos(a), math.sin(a)
        L = r.uniform(3.4, 4.0)
        side = Vector((-sa, ca, 0)) * r.uniform(-0.5, 0.5)
        pts = [Vector((1.0 * ca, 1.0 * sa, 0.6)), Vector((L * 0.45 * ca, L * 0.45 * sa, 0.34)) + side,
               Vector((L * 0.75 * ca, L * 0.75 * sa, 0.2)) - side * 0.5, Vector((L * ca, L * sa, 0.0))]
        limb(m, pts, [0.48, 0.38, 0.3, 0.2], "Root", n=5)
    # the crown: boughs end in rim blobs, plus a few high lit blobs
    blobs = []
    for i, t in enumerate(boughs):
        s = r.uniform(2.1, 2.5)
        blobs.append(((t[0] * 1.08, t[1] * 1.08, t[2] + 0.4), (s, s, s * 0.78), False))
    for k in range(3):
        a = math.radians(120 * k + r.uniform(0, 40))
        s = r.uniform(2.4, 2.8)
        blobs.append(((1.9 * math.cos(a), 1.9 * math.sin(a), 9.6 + r.uniform(-0.3, 0.3)), (s, s, s * 0.78), True))
    for k in range(4):                                         # a lower dark skirt between the boughs
        a = math.radians(90 * k + 45 + r.uniform(-10, 10))
        s = r.uniform(1.7, 2.0)
        blobs.append(((3.0 * math.cos(a), 3.0 * math.sin(a), 6.6), (s, s, s * 0.7), False))
    blobs.append(((0.2, -0.2, 10.6), (2.6, 2.6, 2.0), True))
    canopy(m, blobs)
    ob = m.finish()
    flatten_foot(ob)
    trunk_h = trunk_hull((0, 0), (0, 0), 1.15, 0.65, 4.6)
    flare = ring_pts((0, 0), 2.6, 0.0, n=8) + ring_pts((0, 0), 1.25, 0.45, n=8)   # low ramp a ball rides up
    return [ob] + collision_hulls(name, [trunk_h, flare])


# ---- theme variants ------------------------------------------------------------------------------------------------
AUTUMN_A = {"Trunk": mi("PropBark"), "Leaf": mi("PropLeafAutumn"), "LeafTop": mi("PropLeafGold")}
AUTUMN_B = {"Trunk": mi("PropBark"), "Leaf": mi("PropClay"), "LeafTop": mi("PropLeafAutumn")}   # rust red under orange


def build_autumn_a():
    m, bl, tt, tr = round_tree("SM_Broadleaf_Autumn_A", 61, 7.0, 2.5, 7, 0.36, lean=(-0.2, 0.15))
    return finish_round(m, "SM_Broadleaf_Autumn_A", tt, tr)


def build_autumn_b():
    m, bl, tt, tr = round_tree("SM_Broadleaf_Autumn_B", 67, 5.5, 1.8, 4, 0.27, lean=(0.25, 0.1), twigs=3)
    return finish_round(m, "SM_Broadleaf_Autumn_B", tt, tr)


def build_blossom_a():
    name = "SM_Broadleaf_Blossom_A"
    m = Mesh(name, ["Trunk", "Leaf", "LeafTop"], seed=71)
    r = m.rnd
    # twisty trunk: a zig-zag that splits into three spreading limbs
    split = (0.25, -0.15, 2.0)
    trunk(m, [(0, 0, 0), (0, 0, 0.3), (0.3, 0.2, 0.9), (-0.05, -0.1, 1.5), split], [0.32, 0.26, 0.22, 0.2, 0.18])
    roots(m, r, 3, 0.9, 0.15, 0.35, turn=40)
    blobs = []
    tips = []
    for k in range(3):
        a = math.radians(120 * k + 25 + r.uniform(-15, 15))
        reach = r.uniform(1.6, 2.0)
        mid = (split[0] + reach * 0.45 * math.cos(a), split[1] + reach * 0.45 * math.sin(a), 2.9)
        tip = (split[0] + reach * math.cos(a), split[1] + reach * math.sin(a), 3.4)
        limb(m, [split, mid, tip], [0.15, 0.1, 0.06], "Trunk", n=5)
        tips.append(tip)
        s = r.uniform(1.2, 1.45)
        blobs.append(((tip[0], tip[1], tip[2] + 0.1), (s, s, s * 0.5), False))
    for k in range(3):                                         # flat lit tops between and over the limbs
        a = math.radians(120 * k + 85 + r.uniform(-15, 15))
        s = r.uniform(1.1, 1.3)
        blobs.append(((split[0] + 1.1 * math.cos(a), split[1] + 1.1 * math.sin(a), 3.9), (s, s, s * 0.5), True))
    blobs.append(((split[0], split[1], 4.25), (1.3, 1.3, 0.62), True))
    canopy(m, blobs)
    ob = m.finish()
    flatten_foot(ob)
    return [ob] + collision_hulls(name, [trunk_hull((0, 0), split, 0.28, 0.17, split[2])])


BLOSSOM = {"Trunk": mi("PropWoodDark"), "Leaf": mi("PropBlossom"), "LeafTop": mi("PropBroadleafBlossomPale")}


def build_fruit_a():
    name = "SM_Broadleaf_Fruit_A"
    m, bl, tt, tr = round_tree(name, 79, 5.0, 1.9, 6, 0.29, lean=(0.1, 0.0), extra_slots=("Fruit",), rz=0.8)
    r = m.rnd
    # apples sit on the outside of the blobs, mostly round the middle band where the camera sees them
    placed = 0
    tries = 0
    while placed < 14 and tries < 400:
        tries += 1
        c, rad, _ = bl[r.randrange(len(bl))]
        a = r.uniform(0, 2 * math.pi)
        e = r.uniform(-0.45, 0.35)
        p = Vector((c[0] + rad[0] * 0.98 * math.cos(a) * math.cos(e), c[1] + rad[1] * 0.98 * math.sin(a) * math.cos(e),
                    c[2] + rad[2] * 0.98 * math.sin(e)))
        # keep apples that are not buried inside another blob
        if any((Vector(((p.x - o[0]) / orad[0], (p.y - o[1]) / orad[1], (p.z - o[2]) / orad[2]))).length < 0.9
               for o, orad, _ in bl if o is not c) or (p.x < -0.3 and placed < 9):
            continue
        leaf_blob(m, p, (0.22, 0.22, 0.21), "Fruit", sub=1, jitter=0.06, flat=1.0)
        placed += 1
    return finish_round(m, name, tt, tr)


FRUIT = dict(BASE, Fruit=mi("PropRed"))


# ---- birches -------------------------------------------------------------------------------------------------------
def birch_trunk(m, base, top, height, r0, bend):
    """Slim white trunk; short segments every so often carry dark dashes (some of their faces use Bands)."""
    pts, radii, bands = [], [], []
    z = 0.0
    k = 0
    while z < height:
        t = z / height
        x = base[0] + (top[0] - base[0]) * t + bend * math.sin(t * 3.1)
        y = base[1] + (top[1] - base[1]) * t
        pts.append((x, y, z))
        radii.append(r0 * (1 - 0.65 * t))
        z += m.rnd.uniform(0.35, 0.55) if k % 2 == 0 else 0.12
        bands.append(k % 2 == 1)
        k += 1
    pts.append((top[0], top[1], height))
    radii.append(r0 * 0.3)
    n = TRUNK_SIDES
    loops = []
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        u = d.cross(Vector((1, 0, 0))).normalized()
        v = d.cross(u)
        loops.append(add_ring(m, [p + (u * math.cos(2 * math.pi * q / n) + v * math.sin(2 * math.pi * q / n)) * radii[i]
                                  for q in range(n)]))
    cap(m, loops[0], "Trunk", up=False)
    for i in range(len(loops) - 1):
        dark = set(m.rnd.sample(range(n), m.rnd.choice((2, 3)))) if bands[i] and i > 0 else set()
        for q in range(n):
            j = (q + 1) % n
            m.face((loops[i][q], loops[i][j], loops[i + 1][j], loops[i + 1][q]), "Bands" if q in dark else "Trunk")
    cap(m, loops[-1], "Trunk")
    return pts


BIRCH = {"Trunk": mi("PropBarkBirch"), "Bands": mi("PropBlack"), "Leaf": mi("PropLeafLight"),
         "LeafTop": mi("PropGrassTip")}


def birch_crown(m, top, height, width, n):
    """Airy birch canopy: smaller, more separate blobs hung down the upper trunk."""
    r = m.rnd
    out = []
    for i in range(n):
        t = i / (n - 1)
        z = height * (0.5 + 0.38 * t)
        a = math.radians(i * 137 + r.uniform(-20, 20))
        d = width * 0.2 * (1 - 0.4 * t)
        s = width * r.uniform(0.33, 0.38) * (1 - 0.3 * t)
        out.append(((top[0] + d * math.cos(a), top[1] + d * math.sin(a), z), (s, s, s * 1.25), t > 0.45))
    return out


def build_birch_a():
    name = "SM_Broadleaf_Birch_A"
    m = Mesh(name, ["Trunk", "Bands", "Leaf", "LeafTop"], seed=83)
    birch_trunk(m, (0, 0), (0.1, 0.05), 7.0, 0.19, 0.12)
    stubs(m, [(0.08, 0, 4.4), (0.05, 0, 5.3)], [(0.6, 0.35, 5.0), (-0.5, -0.3, 5.9)], 0.07, 0.04)
    canopy(m, birch_crown(m, (0.05, 0.03), 8.0, 2.6, 7))
    ob = m.finish()
    flatten_foot(ob)
    return [ob] + collision_hulls(name, [trunk_hull((0, 0), (0.08, 0.04), 0.17, 0.1, 4.0)])


def build_birch_b():
    name = "SM_Broadleaf_Birch_B"
    m = Mesh(name, ["Trunk", "Bands", "Leaf", "LeafTop"], seed=89)
    blobs = []
    hulls = []
    for (bx, by, tx, ty, h, w, bend) in [(0.25, 0.1, 0.75, 0.35, 7.0, 2.1, 0.1), (-0.25, -0.1, -0.7, -0.3, 5.6, 1.8, -0.1)]:
        birch_trunk(m, (bx, by), (tx, ty), h - 0.8, 0.16, bend)
        blobs += birch_crown(m, (tx, ty), h, w, 5)
        hulls.append(trunk_hull((bx, by), (bx + (tx - bx) * 0.5, by + (ty - by) * 0.5), 0.14, 0.09, h * 0.45))
    canopy(m, blobs)
    ob = m.finish()
    flatten_foot(ob)
    return [ob] + collision_hulls(name, hulls)


# ---- willow --------------------------------------------------------------------------------------------------------
WILLOW = {"Trunk": mi("PropBark"), "Leaf": mi("PropLeafLight"), "LeafDroop": mi("PropLeafMid")}
WILLOW_STRANDS = 26     # TUNE: hanging curtain slabs round the dome
WILLOW_HEM = 1.0        # TUNE: lowest point of the curtains (balls roll under)


def curtain(m, rnd, a, r_top, z_top, length, width, slot):
    """One hanging leaf slab: a lens cross-section lofted down and slightly outward, tapering to a point."""
    ca, sa = math.cos(a), math.sin(a)
    radial, tang = Vector((ca, sa, 0)), Vector((-sa, ca, 0))
    rings = []
    steps = 3
    for i in range(steps):
        t = i / (steps - 1)
        rr = r_top + length * 0.28 * math.sin(t * 1.6) + rnd.uniform(-0.05, 0.05)
        c = Vector((rr * ca, rr * sa, z_top - length * t))
        w = width * (1 - 0.55 * t) / 2
        th = 0.13 * (1 - 0.5 * t)
        sway = tang * rnd.uniform(-0.1, 0.1)
        rings.append(add_ring(m, [c + sway + radial * th, c + sway + tang * w, c + sway - radial * th, c + sway - tang * w]))
    tip = m.bm.verts.new(Vector((0, 0, -0.45)) + (rings[-1][0].co + rings[-1][2].co) / 2)
    cap(m, rings[0], slot)
    for p, q in zip(rings, rings[1:]):
        bridge(m, p, q, slot)
    for i in range(4):
        m.face([rings[-1][i], rings[-1][(i + 1) % 4], tip], slot)


def build_willow_a():
    name = "SM_Broadleaf_Willow_A"
    m = Mesh(name, ["Trunk", "Leaf", "LeafDroop"], seed=97)
    r = m.rnd
    top = (0.2, 0.1, 4.2)
    trunk(m, [(0, 0, 0), (0, 0, 0.35), (0.25, -0.1, 1.6), (0.05, 0.1, 3.0), top], [0.42, 0.33, 0.28, 0.24, 0.18])
    roots(m, r, 4, 1.2, 0.2, 0.45, turn=10)
    for k in range(4):                                         # boughs arching out under the dome
        a = math.radians(90 * k + 45 + r.uniform(-15, 15))
        limb(m, [(0.1, 0, 3.0), (1.3 * math.cos(a), 1.3 * math.sin(a), 4.6), (2.3 * math.cos(a), 2.3 * math.sin(a), 4.9)],
             [0.16, 0.11, 0.06], "Trunk", n=5)
    # dome: a ring of lit blobs plus one on top (all LeafTop light; Leaf underneath)
    blobs = [((top[0], top[1], 5.6), (2.2, 2.2, 1.35), True)]
    for k in range(5):
        a = math.radians(72 * k + r.uniform(-12, 12))
        s = r.uniform(1.35, 1.6)
        blobs.append(((top[0] + 1.9 * math.cos(a), top[1] + 1.9 * math.sin(a), 5.0), (s, s, s * 0.75), True))
    canopy(m, blobs, "Leaf", "Leaf")                         # the dome is all light green; curtains are darker
    for k in range(WILLOW_STRANDS):
        a = 2 * math.pi * k / WILLOW_STRANDS + r.uniform(-0.12, 0.12)
        r_top = r.uniform(2.6, 3.0)
        z_top = r.uniform(5.0, 5.4)
        length = z_top - WILLOW_HEM - 0.25 - r.uniform(0.0, 1.0)   # the pointed tip adds 0.45 below the last ring
        curtain(m, r, a, r_top, z_top, length, r.uniform(0.7, 0.95), "Leaf" if k % 3 == 1 else "LeafDroop")
    for k in range(6):                                         # an inner ring, shorter, fills the gaps
        a = 2 * math.pi * (k + 0.5) / 6 + r.uniform(-0.2, 0.2)
        curtain(m, r, a, 1.9, 4.6, 2.4, 0.8, "LeafDroop")
    ob = m.finish()
    flatten_foot(ob)
    return [ob] + collision_hulls(name, [trunk_hull((0, 0), (0.15, 0.05), 0.4, 0.22, 3.4)])


# ---- small pieces --------------------------------------------------------------------------------------------------
def build_sapling_a():
    name = "SM_Broadleaf_Sapling_A"
    m = Mesh(name, ["Trunk", "Stake", "Tie", "Leaf", "LeafTop"], seed=101)
    r = m.rnd
    # a gently kinked young trunk that forks into three twigs, each ending in its own small leaf clump
    trunk(m, [(0, 0, 0), (0, 0, 0.15), (0.06, 0.03, 0.7), (0.02, 0.0, 1.25)], [0.085, 0.07, 0.058, 0.045], n=5)
    tips = [(0.32, 0.16, 1.62), (-0.26, -0.2, 1.55), (0.0, 0.05, 1.82)]
    for b in tips:
        limb(m, [(0.02, 0.0, 1.2), b], [0.035, 0.022], "Trunk", n=4)
    # stake: a pale, thin, shorter post with a pointed top (clearly not a second trunk)
    chamfer_box(m, (-0.17, 0.02, 0.5), (0.05, 0.05, 1.0), 0.01, "Stake", jitter=0.004)
    sv = [v for v in m.bm.verts if v.co.z > 0.98 and abs(v.co.x + 0.17) < 0.04]
    for v in sv:                                                # taper the top of the stake to a blunt point
        v.co.x = -0.17 + (v.co.x + 0.17) * 0.3
        v.co.y = 0.02 + (v.co.y - 0.02) * 0.3
        v.co.z += 0.07
    for z in (0.45, 0.85):
        chamfer_box(m, (-0.08, 0.01, z), (0.26, 0.14, 0.07), 0.02, "Tie")
    leaf_blob(m, (0.02, 0.03, 1.86), (0.36, 0.34, 0.3), "LeafTop", under="Leaf")
    leaf_blob(m, (0.34, 0.16, 1.62), (0.26, 0.26, 0.22), "Leaf")
    leaf_blob(m, (-0.27, -0.2, 1.56), (0.25, 0.25, 0.21), "Leaf")
    ob = m.finish()
    flatten_foot(ob)
    return [ob, collision_box(name, (0.3, 0.18, 1.05), (-0.08, 0.01, 0.525))]


def build_topiary_a():
    name = "SM_Broadleaf_Topiary_A"
    m = Mesh(name, ["Leaf", "Stem", "Planter"], seed=103)
    # square planter that tapers in to the foot, with a lip
    hw0, hw1, hw2, h = 0.42, 0.52, 0.6, 0.6
    rings = []
    for z, hw in ((0.0, hw0), (h - 0.1, hw1), (h - 0.1, hw2), (h, hw2), (h, hw1 - 0.04), (h - 0.08, hw1 - 0.04)):
        j = m.rnd.uniform(-0.01, 0.01)
        rings.append(add_ring(m, [(hw + j, hw, z), (-hw, hw + j, z), (-hw - j, -hw, z), (hw, -hw - j, z)]))
    cap(m, rings[0], "Planter", up=False)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Planter")
    cap(m, rings[-1], "Stem")                                  # the soil
    trunk(m, [(0, 0, 0.5), (0.02, 0, 0.9), (0, 0, 1.15)], [0.085, 0.07, 0.06], "Stem")
    leaf_blob(m, (0, 0, 1.4), (0.56, 0.56, 0.54), "Leaf", sub=3, jitter=0.03, flat=0.9)
    ob = m.finish()
    box = [(x * 0.56, y * 0.56, z) for x in (-1, 1) for y in (-1, 1) for z in (0.0, 0.6)]
    return [ob] + collision_hulls(name, [box, blob(m.rnd, (0, 0, 1.42), (0.5, 0.5, 0.48))])


def blob(rnd, centre, radii, n=14):
    pts = []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(1 - z * z)
        a = ga * i
        pts.append((centre[0] + radii[0] * rr * math.cos(a), centre[1] + radii[1] * rr * math.sin(a), centre[2] + radii[2] * z))
    return pts


def build_bush_a():
    name = "SM_Broadleaf_Bush_A"
    m = Mesh(name, ["Leaf", "LeafTop"], seed=107)
    blobs = [((0, 0, 0.62), (0.85, 0.8, 0.68), True), ((0.6, 0.35, 0.45), (0.6, 0.58, 0.5), False),
             ((-0.55, 0.3, 0.42), (0.6, 0.55, 0.46), False), ((0.1, -0.6, 0.42), (0.55, 0.55, 0.45), False)]
    for c, rad, t in blobs:
        leaf_blob(m, c, rad, "LeafTop" if t else "Leaf", under="Leaf" if t else None, flat=c[2] / rad[2])
    ob = m.finish()
    flatten_foot(ob)
    pts = []
    for c, rad, _ in blobs:
        pts += blob(m.rnd, (c[0], c[1], max(c[2], rad[2] * 0.5)), (rad[0] * 0.85, rad[1] * 0.85, rad[2] * 0.8), n=10)
    pts = [(x, y, max(z, 0.0)) for x, y, z in pts]
    return [ob] + collision_hulls(name, [pts])


def build_stump_a():
    name = "SM_Broadleaf_Stump_A"
    m = Mesh(name, ["Trunk", "Rings"], seed=109)
    r = m.rnd
    n = 7
    loops = []
    for z, rad in ((0.0, 0.5), (0.15, 0.4), (0.42, 0.36)):
        loops.append(add_ring(m, [(rad * r.uniform(0.92, 1.06) * math.cos(2 * math.pi * i / n),
                                   rad * r.uniform(0.92, 1.06) * math.sin(2 * math.pi * i / n),
                                   z + (r.uniform(-0.04, 0.05) if z > 0.3 else 0.0)) for i in range(n)]))
    cap(m, loops[0], "Trunk", up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Trunk")
    # sawn top: a bark rim then the pale cut face
    inner = add_ring(m, [(v.co.x * 0.82, v.co.y * 0.82, v.co.z + 0.02) for v in loops[-1]])
    bridge(m, loops[-1], inner, "Trunk")
    cap(m, inner, "Rings", fill=True)
    roots(m, r, 5, 0.66, 0.24, 0.28, turn=15)
    ob = m.finish()
    flatten_foot(ob)
    return [ob] + collision_hulls(name, [ring_pts((0, 0), 0.45, 0.0, 7) + ring_pts((0, 0), 0.34, 0.44, 7)])


# ---- registry ------------------------------------------------------------------------------------------------------
DARK = {"Trunk": mi("PropBark"), "Leaf": mi("PropLeafDark"), "LeafTop": mi("PropLeafMid")}

ASSETS = [
    Asset("SM_Broadleaf_Round_A", build_round_a, BASE),
    Asset("SM_Broadleaf_Round_B", build_round_b, BASE),
    Asset("SM_Broadleaf_Round_C", build_round_c, BASE),
    Asset("SM_Broadleaf_Poplar_A", build_poplar_a, DARK),
    Asset("SM_Broadleaf_Poplar_B", build_poplar_b, DARK),
    Asset("SM_Broadleaf_Oak_Giant", build_oak_giant, dict(BASE, Root=mi("PropWoodDark"))),
    Asset("SM_Broadleaf_Autumn_A", build_autumn_a, AUTUMN_A),
    Asset("SM_Broadleaf_Autumn_B", build_autumn_b, AUTUMN_B),
    Asset("SM_Broadleaf_Blossom_A", build_blossom_a, BLOSSOM),
    Asset("SM_Broadleaf_Fruit_A", build_fruit_a, FRUIT),
    Asset("SM_Broadleaf_Birch_A", build_birch_a, BIRCH),
    Asset("SM_Broadleaf_Birch_B", build_birch_b, BIRCH),
    Asset("SM_Broadleaf_Willow_A", build_willow_a, WILLOW),
    Asset("SM_Broadleaf_Sapling_A", build_sapling_a,
          {"Trunk": mi("PropBark"), "Stake": mi("PropWoodLight"), "Tie": mi("PropRope"), "Leaf": mi("PropLeafMid"),
           "LeafTop": mi("PropLeafLight")}),
    Asset("SM_Broadleaf_Topiary_A", build_topiary_a,
          {"Leaf": mi("PropLeafMid"), "Stem": mi("PropBark"), "Planter": mi("PropStoneLight")}),
    Asset("SM_Broadleaf_Bush_A", build_bush_a, {"Leaf": mi("PropLeafMid"), "LeafTop": mi("PropLeafLight")}),
    Asset("SM_Broadleaf_Stump_A", build_stump_a, {"Trunk": mi("PropBark"), "Rings": mi("PropWoodLight")}),
]

NO_COLLISION = []
