"""Ball hats for customisation, and the Customise station's paint palette. 1 unit = 1 m.

  * SM_Hat_<Name>      worn on a player's ball. Made for the 0.25 m radius ball; origin at the BALL'S CENTRE,
                       forward is +X (a cap's peak, a top hat's bow), up is +Z. BP_Character tilts the hat
                       about the ball's centre, so the origin must stay there.
                       Slot "Tint" is recoloured at runtime with the player's secondary colour.
  * SM_Station_Palette the painter's palette spinning over the Customise station's pad. Origin at its centre;
                       BP_LobbyStation scales the prop by 3.5.

No collision on any of these: they are cosmetic.
"""
import math
import bmesh
from mathutils import Vector, Matrix
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


TINT = mi("Lilac")         # stand-in for the player's secondary colour (replaced at runtime)

# TUNE
SIDES = 12                 # facets round a hat
BASE_Z = 0.205             # where a hat's band meets the ball (top of ball is 0.25)
BASE_R = 0.135             # radius of the ball at BASE_Z is about 0.125, so bands overlap a touch


# ---------------------------------------------------------------- helpers

def ring_pts(n, r, z, rot=0.0, rfn=None, zfn=None, dx=0.0, sx=1.0, sy=1.0):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n + math.radians(rot)
        rr = rfn(i, a) if rfn else r
        zz = z + (zfn(i, a) if zfn else 0.0)
        out.append((dx + rr * sx * math.cos(a), rr * sy * math.sin(a), zz))
    return out


def lathe(m, levels, n=SIDES, close_bottom=True, close_top=True, **kw):
    """levels = [(radius, z, slot of the band up to the next level)]; kw goes to ring_pts for every level."""
    loops = [add_ring(m, ring_pts(n, r, z, **kw)) for r, z, _ in levels]
    if close_bottom:
        cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    if close_top:
        cap(m, loops[-1], levels[-1][2])
    return loops


def dome(m, r, z0, h, slot, n=SIDES, steps=4, base_slot=None, sx=1.0, sy=1.0, dx=0.0):
    """A rounded cap: a quarter-ellipse profile from radius r at z0 up to height h, closed at the top."""
    levels = []
    for k in range(steps + 1):
        t = k / steps
        a = t * math.pi / 2
        rr = max(0.004, r * math.cos(a))
        levels.append((rr, z0 + h * math.sin(a), slot))
    if base_slot:
        levels[0] = (levels[0][0], levels[0][1], base_slot)
    return lathe(m, levels, n=n, sx=sx, sy=sy, dx=dx)


def blob(m, centre, scale, slot, rot_z=0.0, rot_y=0.0, subdiv=1):
    """A faceted lump (icosphere) scaled per axis then turned about Y and Z."""
    ret = bmesh.ops.create_icosphere(m.bm, subdivisions=subdiv, radius=1.0)
    verts = ret["verts"]
    mat = (Matrix.Translation(Vector(centre)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z")
           @ Matrix.Rotation(math.radians(rot_y), 4, "Y") @ Matrix.Diagonal(Vector((*scale, 1.0))))
    bmesh.ops.transform(m.bm, matrix=mat, verts=verts)
    faces = {f for v in verts for f in v.link_faces}
    for f in faces:
        f.material_index = m.slots.index(slot)
    return faces


def tube(m, path, radii, slot, n=6, end_slot=None):
    """A tapering tube along a list of points; closed at both ends (a horn, a stalk, a handle)."""
    loops = []
    for i, p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
        side = d.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = d.cross(Vector((1, 0, 0)))
        side.normalize()
        up = side.cross(d).normalized()
        r = radii[i]
        loops.append(add_ring(m, [tuple(p + (side * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * r)
                                  for k in range(n)]))
    cap(m, loops[0], slot, up=False)
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], slot)
    cap(m, loops[-1], end_slot or slot)


def plate(m, outline, z0, z1, slot, side_slot=None):
    """Extrude a flat outline [(x, y)] (counter-clockwise) between two heights."""
    lo = add_ring(m, [(x, y, z0) for x, y in outline])
    hi = add_ring(m, [(x, y, z1) for x, y in outline])
    cap(m, lo, slot, up=False)
    bridge(m, lo, hi, side_slot or slot)
    cap(m, hi, slot)


# ---------------------------------------------------------------- hats

def build_party():
    m = Mesh("SM_Hat_Party", ["Tint", "Trim", "Pom"], seed=1)
    lathe(m, [(BASE_R + 0.008, BASE_Z - 0.01, "Trim"), (BASE_R, BASE_Z + 0.03, "Tint"),
              (0.012, 0.50, "Tint")], n=10)
    # a stripe twisting up the cone: three small bands
    for k, z in enumerate((0.29, 0.37, 0.44)):
        t = (z - (BASE_Z + 0.03)) / (0.50 - BASE_Z - 0.03)
        r = BASE_R + (0.012 - BASE_R) * t
        lathe(m, [(r + 0.006, z - 0.012, "Trim"), (r + 0.004, z + 0.012, "Trim")], n=10)
    blob(m, (0, 0, 0.51), (0.042, 0.042, 0.038), "Pom")
    return [m.finish()]


def build_tophat():
    m = Mesh("SM_Hat_TopHat", ["Body", "Tint"], seed=2)
    lathe(m, [(0.225, BASE_Z - 0.02, "Body"), (0.23, BASE_Z, "Body"), (0.15, BASE_Z + 0.008, "Body")], n=SIDES,
          zfn=lambda i, a: 0.025 * math.sin(a) ** 2)       # brim curls up at the sides
    lathe(m, [(0.142, BASE_Z, "Tint"), (0.144, BASE_Z + 0.055, "Body"), (0.155, 0.47, "Body"), (0.15, 0.48, "Body")],
          n=SIDES)
    # a little bow on the band, at the front
    blob(m, (0.145, 0.0, BASE_Z + 0.03), (0.02, 0.035, 0.022), "Tint")
    return [m.finish()]


def build_cap():
    m = Mesh("SM_Hat_Cap", ["Tint", "Peak", "Button"], seed=3)
    dome(m, 0.17, BASE_Z - 0.03, 0.12, "Tint", n=SIDES, steps=4)
    # the peak sticks out forward (+X), a flat curved tongue
    outline = []
    for k in range(9):                                       # back edge, hugging the dome
        a = math.radians(70 - 140 * k / 8)
        outline.append((0.13 * math.cos(a), 0.13 * math.sin(a)))
    for k in range(7):                                       # round front edge
        a = math.radians(-80 + 160 * k / 6)
        outline.append((0.17 + 0.15 * math.cos(a), 0.15 * math.sin(a) * 0.95))
    outline = list(reversed(outline))
    lo = add_ring(m, [(x, y, BASE_Z - 0.035 - 0.03 * max(0.0, x - 0.15) - 0.6 * y * y) for x, y in outline])
    hi = add_ring(m, [(x, y, BASE_Z - 0.02 - 0.03 * max(0.0, x - 0.15) - 0.6 * y * y) for x, y in outline])
    cap(m, lo, "Peak", up=False, fill=True)
    bridge(m, lo, hi, "Peak")
    cap(m, hi, "Peak", fill=True)
    blob(m, (0, 0, BASE_Z + 0.09), (0.022, 0.022, 0.014), "Button", subdiv=1)
    return [m.finish()]


def build_crown():
    m = Mesh("SM_Hat_Crown", ["Gold", "Tint"], seed=4)
    n, pts = 10, 5
    zfn = lambda i, a: 0.09 if i % 2 == 0 else 0.0
    outer_lo = add_ring(m, ring_pts(n, 0.145, BASE_Z - 0.015))
    outer_mid = add_ring(m, ring_pts(n, 0.15, BASE_Z + 0.045))
    outer_top = add_ring(m, ring_pts(n, 0.16, BASE_Z + 0.06, zfn=zfn))
    inner_top = add_ring(m, ring_pts(n, 0.14, BASE_Z + 0.055, zfn=zfn))
    inner_lo = add_ring(m, ring_pts(n, 0.13, BASE_Z - 0.015))
    bridge(m, outer_lo, outer_mid, "Gold")
    bridge(m, outer_mid, outer_top, "Gold")
    bridge(m, outer_top, inner_top, "Gold")
    bridge(m, inner_top, inner_lo, "Gold")
    bridge(m, inner_lo, outer_lo, "Gold")
    for k in range(pts):                                     # a ball on each point and a gem below it
        a = 2 * math.pi * (2 * k) / n
        blob(m, (0.162 * math.cos(a), 0.162 * math.sin(a), BASE_Z + 0.155), (0.018, 0.018, 0.018), "Gold", subdiv=1)
        blob(m, (0.155 * math.cos(a), 0.155 * math.sin(a), BASE_Z + 0.02), (0.014, 0.022, 0.022), "Tint",
             rot_z=math.degrees(a), subdiv=1)
    return [m.finish()]


def build_beanie():
    m = Mesh("SM_Hat_Beanie", ["Tint", "Fold", "Pom"], seed=5)
    lathe(m, [(0.152, BASE_Z - 0.045, "Fold"), (0.158, BASE_Z + 0.005, "Fold"), (0.15, BASE_Z + 0.012, "Tint")],
          n=SIDES, close_top=False)
    dome(m, 0.15, BASE_Z + 0.012, 0.13, "Tint", n=SIDES, steps=4)
    blob(m, (0, 0, BASE_Z + 0.16), (0.055, 0.055, 0.05), "Pom", subdiv=2)
    return [m.finish()]


def build_cowboy():
    m = Mesh("SM_Hat_Cowboy", ["Body", "Tint"], seed=6)
    curl = lambda i, a: 0.07 * abs(math.sin(a)) ** 2.2        # brim rolls up at the sides (+-Y)
    lathe(m, [(0.30, BASE_Z - 0.01, "Body"), (0.31, BASE_Z + 0.01, "Body"), (0.15, BASE_Z + 0.015, "Body")],
          n=16, zfn=curl, sx=1.08)
    lathe(m, [(0.148, BASE_Z, "Tint"), (0.15, BASE_Z + 0.04, "Body"), (0.135, BASE_Z + 0.16, "Body")],
          n=16, sx=1.12, close_top=False)
    # pinched top: a ridge along X with a dent either side
    top = ring_pts(16, 0.135, BASE_Z + 0.16, sx=1.12)
    ring = add_ring(m, top)
    ridge = add_ring(m, [(x * 0.7, y * 0.25, BASE_Z + 0.2 - 0.03 * abs(x) / 0.15) for x, y, z in top])
    bridge(m, ring, ridge, "Body")
    cap(m, ridge, "Body")
    return [m.finish()]


def build_chef():
    m = Mesh("SM_Hat_Chef", ["White", "Tint"], seed=7)
    lathe(m, [(0.14, BASE_Z - 0.02, "White"), (0.143, BASE_Z + 0.07, "White"), (0.12, BASE_Z + 0.075, "White")],
          n=SIDES)
    lathe(m, [(0.146, BASE_Z + 0.004, "Tint"), (0.146, BASE_Z + 0.02, "Tint")], n=SIDES, close_bottom=False,
          close_top=False)
    for k in range(6):                                       # the puffs
        a = 2 * math.pi * k / 6 + 0.3
        blob(m, (0.11 * math.cos(a), 0.11 * math.sin(a), BASE_Z + 0.15), (0.085, 0.085, 0.09), "White", subdiv=2)
    blob(m, (0, 0, BASE_Z + 0.2), (0.11, 0.11, 0.08), "White", subdiv=2)
    return [m.finish()]


def build_propeller():
    m = Mesh("SM_Hat_Propeller", ["Tint", "Cream", "Blade", "Stalk"], seed=8)
    # quartered beanie: alternate faces by angle
    dome(m, 0.155, BASE_Z - 0.025, 0.125, "Tint", n=16, steps=4)
    lathe(m, [(0.158, BASE_Z - 0.03, "Cream"), (0.16, BASE_Z - 0.005, "Cream")], n=16)
    m.bm.normal_update()
    for f in m.bm.faces:
        c = f.calc_center_median()
        if c.z > BASE_Z and f.material_index == m.slots.index("Tint"):
            q = int(((math.atan2(c.y, c.x) + 2 * math.pi) % (2 * math.pi)) / (math.pi / 2))
            if q % 2:
                f.material_index = m.slots.index("Cream")
    tube(m, [(0, 0, BASE_Z + 0.09), (0, 0, BASE_Z + 0.155)], [0.012, 0.01], "Stalk", n=6)
    blob(m, (0, 0, BASE_Z + 0.16), (0.018, 0.018, 0.014), "Stalk", subdiv=1)
    for s in (1, -1):                                        # two blades, slightly pitched
        blob(m, (s * 0.085, 0, BASE_Z + 0.162), (0.08, 0.026, 0.007), "Blade", rot_y=s * 8, subdiv=1)
    return [m.finish()]


def build_viking():
    m = Mesh("SM_Hat_Viking", ["Metal", "Band", "Horn"], seed=9)
    lathe(m, [(0.158, BASE_Z - 0.035, "Band"), (0.162, BASE_Z, "Band"), (0.152, BASE_Z + 0.008, "Metal")],
          n=SIDES, close_top=False)
    dome(m, 0.152, BASE_Z + 0.008, 0.13, "Metal", n=SIDES, steps=4)
    # rivets round the band
    for k in range(8):
        a = 2 * math.pi * k / 8
        blob(m, (0.163 * math.cos(a), 0.163 * math.sin(a), BASE_Z - 0.017), (0.011, 0.011, 0.011), "Metal")
    for s in (1, -1):                                        # horns out to the sides, curling up and forward
        path = [(0.0, s * 0.13, BASE_Z + 0.04), (0.02, s * 0.2, BASE_Z + 0.07), (0.04, s * 0.255, BASE_Z + 0.13),
                (0.05, s * 0.27, BASE_Z + 0.2), (0.06, s * 0.255, BASE_Z + 0.25)]
        tube(m, path, [0.045, 0.036, 0.026, 0.016, 0.004], "Horn", n=7)
    return [m.finish()]


def build_cupcake():
    m = Mesh("SM_Hat_Cupcake", ["Tint", "Frosting", "Cherry", "Sprinkle"], seed=10)
    # pleated wrapper: alternate the radius round the ring
    pleat = lambda r: (lambda i, a: r + (0.012 if i % 2 else 0.0))
    lo = add_ring(m, ring_pts(20, 0, BASE_Z - 0.03, rfn=pleat(0.125)))
    hi = add_ring(m, ring_pts(20, 0, BASE_Z + 0.07, rfn=pleat(0.15)))
    cap(m, lo, "Tint", up=False)
    bridge(m, lo, hi, "Tint")
    cap(m, hi, "Tint")
    # frosting swirl: three tiers, each a fat ring, smaller as it rises
    for k, (r, z, h) in enumerate(((0.15, 0.06, 0.06), (0.11, 0.105, 0.055), (0.065, 0.145, 0.05))):
        dome(m, r, BASE_Z + z, h, "Frosting", n=14, steps=3)
    blob(m, (0, 0, BASE_Z + 0.215), (0.04, 0.04, 0.04), "Cherry", subdiv=2)
    tube(m, [(0, 0, BASE_Z + 0.245), (0.012, 0.01, BASE_Z + 0.29)], [0.005, 0.003], "Frosting", n=4)
    rnd = m.rnd
    for k in range(10):                                      # sprinkles
        a = rnd.uniform(0, 2 * math.pi)
        t = rnd.uniform(0.2, 0.9)
        r = 0.14 * (1 - t * 0.6)
        z = BASE_Z + 0.07 + t * 0.12
        blob(m, (r * math.cos(a), r * math.sin(a), z), (0.016, 0.005, 0.005), "Sprinkle", rot_z=rnd.uniform(0, 180),
             rot_y=rnd.uniform(-30, 30), subdiv=1)
    return [m.finish()]


def build_flower():
    m = Mesh("SM_Hat_Flower", ["Petal", "Centre", "Leaf", "Tint"], seed=11)
    # a band of the player's colour with one big daisy on top, tipped forward a little
    lathe(m, [(0.142, BASE_Z - 0.01, "Tint"), (0.142, BASE_Z + 0.015, "Tint")], n=SIDES)
    tilt = Matrix.Translation(Vector((0.02, 0, BASE_Z + 0.06))) @ Matrix.Rotation(math.radians(18), 4, "Y")
    m.bm.verts.ensure_lookup_table()
    first = len(m.bm.verts)                                  # bmesh wrappers aren't stable set members: go by index
    for k in range(8):
        a = 360.0 * k / 8
        blob(m, (0.085 * math.cos(math.radians(a)), 0.085 * math.sin(math.radians(a)), 0.0), (0.075, 0.034, 0.012),
             "Petal", rot_z=a, subdiv=1)
    blob(m, (0, 0, 0.012), (0.05, 0.05, 0.026), "Centre", subdiv=2)
    for s in (1, -1):
        blob(m, (-0.1, s * 0.09, -0.02), (0.07, 0.03, 0.008), "Leaf", rot_z=s * 140, subdiv=1)
    m.bm.verts.ensure_lookup_table()
    new = [m.bm.verts[i] for i in range(first, len(m.bm.verts))]
    bmesh.ops.transform(m.bm, matrix=tilt, verts=new)
    return [m.finish()]


# ---------------------------------------------------------------- the station prop

def build_palette():
    m = Mesh("SM_Station_Palette", ["Wood", "Red", "Yellow", "Green", "Blue", "Purple", "Pink", "Handle", "Ferrule"],
             seed=12)
    # kidney-shaped board in the XZ plane (stands upright, faces -Y and +Y), thumb hole near the left edge
    outline = []
    n = 28
    for k in range(n):
        a = 2 * math.pi * k / n
        rx, rz = 0.30, 0.22
        x, z = rx * math.cos(a), rz * math.sin(a)
        # the notch on the right where the thumb goes
        notch = math.exp(-((a - 0.0) ** 2) / 0.08) * 0.09
        x -= notch
        x += m.rnd.uniform(-0.006, 0.006)
        z += m.rnd.uniform(-0.006, 0.006)
        outline.append((x, z))
    hole_c, hole_r = (0.16, -0.06), 0.045
    th = 0.022
    front = add_ring(m, [(x, -th, z) for x, z in outline])
    back = add_ring(m, [(x, th, z) for x, z in outline])
    bridge(m, back, front, "Wood")
    # faces with a hole: build each side as a ring of quads between the outline and the hole
    hole_f = add_ring(m, [(hole_c[0] + hole_r * math.cos(2 * math.pi * k / n), -th,
                           hole_c[1] + hole_r * math.sin(2 * math.pi * k / n)) for k in range(n)])
    hole_b = add_ring(m, [(hole_c[0] + hole_r * math.cos(2 * math.pi * k / n), th,
                           hole_c[1] + hole_r * math.sin(2 * math.pi * k / n)) for k in range(n)])
    # outline and hole are both sampled CCW by angle from their own centre, so pair them by index
    bridge(m, front, hole_f, "Wood")
    bridge(m, hole_b, back, "Wood")
    bridge(m, hole_f, hole_b, "Wood")
    # paint blobs on both faces
    blobs = [(-0.19, 0.06, "Red"), (-0.08, 0.13, "Yellow"), (0.04, 0.14, "Green"), (-0.2, -0.08, "Blue"),
             (-0.07, -0.12, "Purple"), (0.05, -0.13, "Pink")]
    for x, z, slot in blobs:
        for side in (-1, 1):
            blob(m, (x, side * (th + 0.004), z), (0.05, 0.022, 0.045), slot, subdiv=1)
    # a brush stuck through the thumb hole, pointing up and out
    path = [(hole_c[0] - 0.12, -0.10, hole_c[1] - 0.12), (hole_c[0], 0.0, hole_c[1]),
            (hole_c[0] + 0.13, 0.11, hole_c[1] + 0.16)]
    tube(m, path, [0.012, 0.018, 0.015], "Handle", n=6)
    tip = Vector(path[-1])
    d = (Vector(path[-1]) - Vector(path[-2])).normalized()
    tube(m, [tuple(tip), tuple(tip + d * 0.04)], [0.017, 0.019], "Ferrule", n=6)
    tube(m, [tuple(tip + d * 0.04), tuple(tip + d * 0.08), tuple(tip + d * 0.115)], [0.021, 0.017, 0.002], "Blue",
         n=6)
    return [m.finish()]


HAT_SLOTS = {
    "Tint": TINT, "Trim": mi("Cream"), "Pom": mi("Sun"), "Body": mi("BombIron"), "Peak": mi("Cream"),
    "Button": mi("Cream"), "Gold": mi("Gold"), "Fold": mi("Cream"), "White": mi("MilkWhite"), "Cream": mi("Cream"),
    "Blade": mi("CandyRed"), "Stalk": mi("Sun"), "Metal": mi("Silver"), "Band": mi("Cocoa"), "Horn": mi("Cream"),
    "Frosting": mi("Frosting"), "Cherry": mi("CandyRed"), "Sprinkle": mi("Sun"), "Petal": mi("MilkWhite"),
    "Centre": mi("Sun"), "Leaf": mi("Mint"),
}


def slots(names, **over):
    d = {n: HAT_SLOTS[n] for n in names}
    d.update({k: v for k, v in over.items()})
    return d


# order here = order in the customise menu (index 0 is "no hat", which has no mesh)
HATS = [
    ("Party", build_party, ["Tint", "Trim", "Pom"], {}),
    ("TopHat", build_tophat, ["Body", "Tint"], {}),
    ("Cap", build_cap, ["Tint", "Peak", "Button"], {}),
    ("Crown", build_crown, ["Gold", "Tint"], {}),
    ("Beanie", build_beanie, ["Tint", "Fold", "Pom"], {"Pom": mi("Cream")}),
    ("Cowboy", build_cowboy, ["Body", "Tint"], {"Body": mi("Cocoa")}),
    ("Chef", build_chef, ["White", "Tint"], {}),
    ("Propeller", build_propeller, ["Tint", "Cream", "Blade", "Stalk"], {}),
    ("Viking", build_viking, ["Metal", "Band", "Horn"], {}),
    ("Cupcake", build_cupcake, ["Tint", "Frosting", "Cherry", "Sprinkle"], {}),
    ("Flower", build_flower, ["Petal", "Centre", "Leaf", "Tint"], {}),
]

ASSETS = [Asset("SM_Hat_" + name, fn, slots(sl, **over)) for name, fn, sl, over in HATS] + [
    Asset("SM_Station_Palette", build_palette, {
        "Wood": mi("DockWoodLight"), "Red": mi("CandyRed"), "Yellow": mi("Sun"), "Green": mi("Mint"),
        "Blue": mi("Blueberry"), "Purple": mi("Lilac"), "Pink": mi("Frosting"), "Handle": mi("CandyRed"),
        "Ferrule": mi("Silver")}),
]
