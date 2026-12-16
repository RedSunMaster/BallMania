"""The pirate dock: Hot Cookie's arena, a wooden pier off a sand beach.

  * SM_Dock_Deck    4 x 4 m plank tile. Origin at the centre of the walking surface.
  * SM_Dock_Piling  post under the deck. Origin at deck height (z = 0); runs down past the sea, 15.3 m below.
  * SM_Dock_Crate   1.3 m cargo crate. Origin at its foot.
  * SM_Dock_Barrel  1.4 m barrel with two iron hoops. Origin at its foot.
  * SM_Dock_Rail    4 m of rope rail along X. Origin at the middle, deck height.
  * SM_Dock_Mast    9 m mast with a furled sail and a red pennant. Origin at its foot.
  * SM_Dock_Beach   14 x 24 m of sand with sides sloping into the sea. Origin at the centre of the flat top.
  * SM_Dock_Ramp    4 m wide plank ramp rising 1.6 m over 4.5 m along +X. Origin at its foot.
  * SM_Dock_Palisade 4 m of sharpened-log fence along Y.
  * SM_Dock_Bank    grassy rise, 7 x 28 m, to back the fence. Scenery.
  * SM_Dock_Block   solid 4 x 4 m lookout, 1.6 m high. Origin at its foot.

The plank joints are only drawn: collision is flat, so nothing catches a ball.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
WOOD, LIGHT, DARK = K + "MI_Kit_DockWood", K + "MI_Kit_DockWoodLight", K + "MI_Kit_DockWoodDark"
ROPE, IRON = K + "MI_Kit_Rope", K + "MI_Kit_Iron"
SEA = -15.3             # sea level below the deck top, m
TILE = 4.0


def loft(m, n, levels, centre=(0.0, 0.0), turn=0.0):
    """Closed round body from `levels` = [(radius, z, slot of the band to the NEXT level)], bottom up."""
    loops = []
    for r, z, _ in levels:
        loops.append(add_ring(m, [(centre[0] + r * math.cos(math.radians(turn + 360.0 * i / n)),
                                   centre[1] + r * math.sin(math.radians(turn + 360.0 * i / n)), z)
                                  for i in range(n)]))
    cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    cap(m, loops[-1], levels[-1][2])


def beam(m, a, b, thick, slot, n=6):
    """Straight round bar between two points."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    loops = [add_ring(m, [p + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * thick
                          for i in range(n)]) for p in (a, b)]
    cap(m, loops[0], slot, up=False)
    bridge(m, loops[0], loops[1], slot)
    cap(m, loops[1], slot)


def build_deck():
    m = Mesh("SM_Dock_Deck", ["Wood", "WoodLight", "Frame"], seed=4)
    planks = 8
    w = TILE / planks
    for i in range(planks):
        x = -TILE / 2 + w * (i + 0.5)
        tone = m.rnd.choice(["Wood", "Wood", "WoodLight"])
        split = m.rnd.uniform(-1.0, 1.0)                       # each run of planking is two boards
        for y0, y1 in ((-TILE / 2, split), (split, TILE / 2)):
            chamfer_box(m, (x, (y0 + y1) / 2, -0.09), (w - 0.04, y1 - y0 - 0.04, 0.18), 0.03, tone)
            tone = "WoodLight" if tone == "Wood" else "Wood"
    chamfer_box(m, (0, 0, -0.33), (TILE - 0.02, TILE - 0.02, 0.36), 0.06, "Frame")
    return [m.finish(), collision_box("SM_Dock_Deck", (TILE, TILE, 0.5), (0, 0, -0.25))]


def build_piling():
    m = Mesh("SM_Dock_Piling", ["WoodDark", "Rope"], seed=9)
    loft(m, 8, [(0.36, SEA - 1.0, "WoodDark"), (0.30, -0.5, "WoodDark")])
    for z in (-1.35, -1.15, -0.95):
        loft(m, 8, [(0.33, z, "Rope"), (0.39, z + 0.08, "Rope"), (0.33, z + 0.17, "Rope")])
    return [m.finish()]


def build_crate():
    m = Mesh("SM_Dock_Crate", ["Wood", "Frame"], seed=2)
    s = 1.3
    h = s / 2
    chamfer_box(m, (0, 0, h), (s - 0.10, s - 0.10, s - 0.10), 0.02, "Wood")
    e = 0.17
    for a in (-1, 1):
        for b in (-1, 1):
            off = h - e / 2
            chamfer_box(m, (a * off, b * off, h), (e, e, s), 0.035, "Frame")          # uprights
            chamfer_box(m, (0, a * off, h + b * off), (s - 2 * e, e, e), 0.035, "Frame")
            chamfer_box(m, (a * off, 0, h + b * off), (e, s - 2 * e, e), 0.035, "Frame")
    for a in (-1, 1):                                                                  # one brace a side
        beam(m, (-h + 0.14, a * (h - 0.06), 0.14), (h - 0.14, a * (h - 0.06), s - 0.14), 0.06, "Frame", n=4)
        beam(m, (a * (h - 0.06), -h + 0.14, 0.14), (a * (h - 0.06), h - 0.14, s - 0.14), 0.06, "Frame", n=4)
    return [m.finish(), collision_box("SM_Dock_Crate", (s, s, s), (0, 0, h))]


def build_barrel():
    m = Mesh("SM_Dock_Barrel", ["Wood", "Frame", "Hoop"], seed=3)
    loft(m, 11, [(0.46, 0.0, "Wood"), (0.55, 0.28, "Hoop"), (0.60, 0.44, "Wood"), (0.63, 0.70, "Wood"),
                 (0.60, 0.96, "Hoop"), (0.55, 1.12, "Wood"), (0.46, 1.40, "Frame")])
    loft(m, 11, [(0.34, 1.38, "Frame"), (0.34, 1.43, "Frame")])
    hull = [(r * math.cos(math.radians(36 * i)), r * math.sin(math.radians(36 * i)), z)
            for i in range(10) for r, z in ((0.47, 0.0), (0.62, 0.7), (0.47, 1.43))]
    return [m.finish()] + collision_hulls("SM_Dock_Barrel", [hull])


def build_rail():
    m = Mesh("SM_Dock_Rail", ["WoodDark", "Rope"], seed=6)
    for x in (-1.85, 0.0, 1.85):
        loft(m, 7, [(0.15, -0.05, "WoodDark"), (0.13, 0.72, "WoodDark"), (0.18, 0.76, "WoodDark"),
                    (0.11, 0.90, "WoodDark")], centre=(x, 0))
    for x0 in (-1.85, 0.0):
        pts = [(x0 + 1.85 * t, 0.0, 0.62 - 0.16 * 4 * t * (1 - t)) for t in (0, 0.25, 0.5, 0.75, 1)]
        for a, b in zip(pts, pts[1:]):
            beam(m, a, b, 0.065, "Rope")
    return [m.finish(), collision_box("SM_Dock_Rail", (4.0, 0.3, 0.85), (0, 0, 0.42))]


def build_mast():
    m = Mesh("SM_Dock_Mast", ["WoodDark", "Sail", "Rope", "Flag"], seed=8)
    loft(m, 9, [(0.42, 0.0, "Rope"), (0.42, 0.35, "WoodDark"), (0.32, 0.45, "WoodDark"), (0.18, 9.0, "WoodDark")])
    beam(m, (-2.4, 0, 6.4), (2.4, 0, 6.4), 0.12, "WoodDark")
    for i in range(6):                                                    # furled sail, tied in bunches
        x0, x1 = -2.2 + 4.4 * i / 6, -2.2 + 4.4 * (i + 1) / 6
        mid = (x0 + x1) / 2
        beam(m, (x0, 0, 6.12), (mid, 0, 6.04), 0.27, "Sail", n=7)
        beam(m, (mid, 0, 6.04), (x1, 0, 6.12), 0.25, "Sail", n=7)
        beam(m, (x0 - 0.04, 0, 6.14), (x0 + 0.04, 0, 6.14), 0.31, "Rope", n=7)
    top = add_ring(m, [(0.1, 0.04, 8.9), (0.1, -0.04, 8.9)])
    low = add_ring(m, [(0.1, 0.04, 8.0), (0.1, -0.04, 8.0)])
    tip = add_ring(m, [(1.9, 0.0, 8.35)])[0]
    m.face((top[0], low[0], tip), "Flag")
    m.face((low[1], top[1], tip), "Flag")
    m.face((top[0], tip, top[1]), "Flag")
    m.face((low[0], low[1], tip), "Flag")
    m.face((top[0], top[1], low[1], low[0]), "Flag")
    hull = [(0.42 * math.cos(math.radians(45 * i)), 0.42 * math.sin(math.radians(45 * i)), z)
            for i in range(8) for z in (0.0, 4.0)]
    return [m.finish()] + collision_hulls("SM_Dock_Mast", [hull])


def build_beach():
    """14 x 24 m of flat sand whose sides slope into the sea, so a ball rolls off into the water. The collision is
    the same convex shape."""
    m = Mesh("SM_Dock_Beach", ["Sand", "Wet"], seed=12)

    def outline(z):
        grow = -z * 1.7                        # one slope all the way down keeps the shape convex
        x, y, c = 7.0 + grow, 12.0 + grow, 2.2 + grow * 0.6
        return [(x, y - c, z), (x - c, y, z), (-x + c, y, z), (-x, y - c, z),
                (-x, -y + c, z), (-x + c, -y, z), (x - c, -y, z), (x, -y + c, z)]

    levels = [(0.0, "Sand"), (-0.75, "Wet"), (-2.6, "Wet")]
    loops = [add_ring(m, outline(z)) for z, _ in levels]
    cap(m, loops[0], "Sand")
    bridge(m, loops[0], loops[1], "Sand")
    bridge(m, loops[1], loops[2], "Wet")
    cap(m, loops[2], "Wet", up=False)
    return [m.finish()] + collision_hulls("SM_Dock_Beach", [outline(0.0) + outline(-2.6)])


RISE, RUN = 1.6, 4.5


def build_ramp():
    """4 m wide plank ramp climbing along +X from z = 0 to RISE. Origin at the middle of its foot."""
    m = Mesh("SM_Dock_Ramp", ["Wood", "WoodLight", "Frame"], seed=14)

    def z(x):
        return RISE * x / RUN

    def wedge(x0, x1, y0, y1, drop, thick, slot):
        pts = [(x, y, z(x) - d) for x in (x0, x1) for y in (y0, y1) for d in (drop, drop + thick)]
        out = bmesh.ops.convex_hull(m.bm, input=[m.bm.verts.new(p) for p in pts])
        for f in [g for g in out["geom"] if isinstance(g, bmesh.types.BMFace)]:
            f.material_index = m.slots.index(slot)

    step = RUN / 10
    for i in range(10):                                                     # boards laid across the slope
        wedge(i * step + 0.02, (i + 1) * step - 0.02, -2.0, 2.0, 0.0, 0.14, "WoodLight" if i % 2 else "Wood")
    for y in (-1.95, 0.0, 1.95):
        wedge(0.0, RUN, y - 0.09, y + 0.09, 0.12, 0.24, "Frame")
    hull = [(x, y, h) for y in (-2.0, 2.0) for x, h in ((0.0, 0.0), (RUN, RISE), (RUN, RISE - 0.4), (0.0, -0.4))]
    return [m.finish()] + collision_hulls("SM_Dock_Ramp", [hull])


def build_palisade():
    """4 m of sharpened logs lashed with rope, along Y. The collision is taller than the logs so nothing jumps it."""
    m = Mesh("SM_Dock_Palisade", ["Wood", "WoodDark", "Rope"], seed=21)
    for i in range(9):
        y = -2.0 + 4.0 / 9 * (i + 0.5)
        h = m.rnd.uniform(2.7, 3.3)
        r = m.rnd.uniform(0.21, 0.24)
        loft(m, 7, [(r, -0.3, "Wood" if i % 3 else "WoodDark"), (r * 0.94, h, "Wood"), (0.03, h + 0.45, "Wood")],
             centre=(m.rnd.uniform(-0.04, 0.04), y), turn=m.rnd.uniform(0, 50))
    for h in (0.7, 2.2):
        chamfer_box(m, (-0.23, 0, h), (0.12, 4.0, 0.18), 0.04, "Rope")
    return [m.finish(), collision_box("SM_Dock_Palisade", (0.6, 4.0, 5.0), (0, 0, 2.5))]


def build_bank():
    """Grassy rise behind the beach, 7 x 28 m along Y. Scenery: the palisade keeps balls off it."""
    m = Mesh("SM_Dock_Bank", ["Sand", "Grass", "GrassSide"], seed=29)

    def ring(hx, hy, z, wobble):
        pts = []
        for k in range(28):
            a = 2 * math.pi * k / 28
            cx, cy = math.cos(a), math.sin(a)
            f = 1 + m.rnd.uniform(-wobble, wobble)
            pts.append((hx * f * math.copysign(abs(cx) ** 0.45, cx), hy * f * math.copysign(abs(cy) ** 0.45, cy), z))
        return add_ring(m, pts)

    base = [ring(4.6, 15.5, -2.6, 0.03), ring(3.8, 14.6, 0.15, 0.05)]
    cap(m, base[0], "Sand", up=False)
    bridge(m, base[1], base[0], "Sand")
    cap(m, base[1], "Sand")
    mound = [ring(3.4, 14.0, 0.05, 0.08), ring(2.7, 13.2, 1.1, 0.10), ring(1.6, 12.0, 1.7, 0.12)]
    bridge(m, mound[1], mound[0], "GrassSide")
    bridge(m, mound[2], mound[1], "Grass")
    cap(m, mound[2], "Grass")
    return [m.finish()]


def build_block():
    """A solid 4 x 4 m lookout, RISE high: planks on top, braced timber sides. Origin at its foot."""
    m = Mesh("SM_Dock_Block", ["Wood", "WoodLight", "Frame", "Rope"], seed=18)
    h, half = RISE, TILE / 2
    w = TILE / 8
    for i in range(8):
        chamfer_box(m, (-half + w * (i + 0.5), 0, h - 0.09), (w - 0.04, TILE - 0.04, 0.18), 0.03,
                    "WoodLight" if i % 2 else "Wood")
    chamfer_box(m, (0, 0, (h - 0.14) / 2), (TILE - 0.3, TILE - 0.3, h - 0.18), 0.02, "Frame")
    for a in (-1, 1):
        for b in (-1, 1):
            loft(m, 8, [(0.22, 0.0, "Frame"), (0.2, h - 0.02, "Frame")], centre=(a * (half - 0.2), b * (half - 0.2)))
            loft(m, 8, [(0.25, h - 0.45, "Rope"), (0.25, h - 0.25, "Rope")], centre=(a * (half - 0.2), b * (half - 0.2)))
        for z0, z1 in ((0.1, h - 0.3), (h - 0.3, 0.1)):                               # crossed braces
            beam(m, (-half + 0.3, a * (half - 0.1), z0), (half - 0.3, a * (half - 0.1), z1), 0.08, "Wood", n=4)
            beam(m, (a * (half - 0.1), -half + 0.3, z0), (a * (half - 0.1), half - 0.3, z1), 0.08, "Wood", n=4)
    return [m.finish(), collision_box("SM_Dock_Block", (TILE, TILE, h), (0, 0, h / 2))]


ASSETS = [
    Asset("SM_Dock_Deck", build_deck, {"Wood": WOOD, "WoodLight": LIGHT, "Frame": DARK}),
    Asset("SM_Dock_Piling", build_piling, {"WoodDark": DARK, "Rope": ROPE}),
    Asset("SM_Dock_Crate", build_crate, {"Wood": LIGHT, "Frame": DARK}),
    Asset("SM_Dock_Barrel", build_barrel, {"Wood": WOOD, "Frame": DARK, "Hoop": IRON}),
    Asset("SM_Dock_Rail", build_rail, {"WoodDark": DARK, "Rope": ROPE}),
    Asset("SM_Dock_Mast", build_mast, {"WoodDark": DARK, "Sail": K + "MI_Kit_Sail", "Rope": ROPE,
                                       "Flag": K + "MI_Kit_DuelRed"}),
    Asset("SM_Dock_Beach", build_beach, {"Sand": K + "MI_Kit_Sand", "Wet": K + "MI_Kit_SandWet"}),
    Asset("SM_Dock_Ramp", build_ramp, {"Wood": WOOD, "WoodLight": LIGHT, "Frame": DARK}),
    Asset("SM_Dock_Palisade", build_palisade, {"Wood": WOOD, "WoodDark": DARK, "Rope": ROPE}),
    Asset("SM_Dock_Bank", build_bank, {"Sand": K + "MI_Kit_Sand", "Grass": K + "MI_Kit_IslandGrass",
                                       "GrassSide": K + "MI_Kit_IslandGrassDark"}),
    Asset("SM_Dock_Block", build_block, {"Wood": WOOD, "WoodLight": LIGHT, "Frame": DARK, "Rope": ROPE}),
]
