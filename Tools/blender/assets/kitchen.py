"""The giant kitchen round Cookie Crumble's table: 40 m wall panels and the garden seen through the windows.

  * SM_Kitchen_Counter   cupboards, worktop, tiled splashback and wall cupboards.
  * SM_Kitchen_Window    sink and tap under a window that is really open.
  * SM_Kitchen_Fridge    a fridge with a freezer door, magnets and a drawing.
  * SM_Kitchen_Cooker    an oven with a hob, pan, pot and hood.
  * SM_Kitchen_Shelf     worktop with shelves of jars and plates and a clock.
  * SM_Kitchen_Garden    the lawn, hedge and fence outside, a ring 80 to 190 m out. Origin at the room's centre.

Panels: 40 wide (Y) x 80 high (Z), fixtures below 45, origin at the foot, wall face at x = 0, everything stands out toward +X.
All scenery, no collision.
"""
import math
from kit_lib import *
from breakfast import box, lathe, tube, mi

W, H = 40.0, 45.0
TOP = 13.0                      # worktop height above the panel's foot
SLOTS = {"Paint": mi("Paint"), "Cupboard": mi("Cupboard"), "Worktop": mi("Worktop"), "Tile": mi("Tile"),
         "TileAlt": mi("TileAlt"), "Grout": mi("Grout"), "Trim": mi("China"), "Steel": mi("Silver"),
         "Dark": mi("BombIron"), "Glass": mi("Glass"), "Curtain": mi("Curtain"), "Copper": mi("Copper"),
         "Red": mi("CerealBox"), "Yellow": mi("CerealPanel"), "Green": mi("Mug"), "Blue": mi("ChinaBlue"), "Enamel": mi("Enamel")}


def panel(name):
    m = Mesh(name, list(SLOTS), seed=21)
    slab(m, -W / 2, W / 2, H, H + 35)                          # plain wall up out of the players' view
    box(m, (0.3, 0, H), (0.8, W, 1.4), "Trim", 0.2)            # picture rail
    return m


def slab(m, y0, y1, z0, z1, slot="Paint"):
    box(m, (-0.6, (y0 + y1) / 2, (z0 + z1) / 2), (1.2, y1 - y0, z1 - z0), slot, 0.02)


def disc(m, x, y, z, r, depth, slot, n=12):
    """A round plate facing +X."""
    loops = [add_ring(m, [(x + d, y + r * s * math.cos(2 * math.pi * i / n), z + r * s * math.sin(2 * math.pi * i / n))
                          for i in range(n)]) for d, s in ((0.0, 1.0), (depth, 0.92))]
    cap(m, loops[0], slot, up=False)
    bridge(m, loops[0], loops[1], slot)
    cap(m, loops[1], slot)


def pot(m, x, y, z, r, h, slot, n=10):
    loops = [add_ring(m, [(x + r * s * math.cos(2 * math.pi * i / n), y + r * s * math.sin(2 * math.pi * i / n), z + dz)
                          for i in range(n)]) for s, dz in ((0.85, 0.0), (1.0, h * 0.25), (1.0, h))]
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


def cupboards(m, y0, y1, z0, z1, depth, doors, handle_low=False):
    box(m, (depth / 2, (y0 + y1) / 2, (z0 + z1) / 2), (depth, y1 - y0, z1 - z0), "Cupboard", 0.2)
    w = (y1 - y0) / doors
    for i in range(doors):
        y = y0 + w * (i + 0.5)
        box(m, (depth + 0.15, y, (z0 + z1) / 2), (0.4, w - 0.9, z1 - z0 - 1.2), "Cupboard", 0.18)
        box(m, (depth + 0.4, y, (z0 + z1) / 2), (0.2, w - 2.8, z1 - z0 - 3.2), "Cupboard", 0.08)
        hy = y + (w / 2 - 1.4) * (1 if i % 2 == 0 else -1)
        hz = z0 + 1.8 if handle_low else z1 - 2.4
        box(m, (depth + 0.9, hy, hz), (0.55, 0.45, 2.0), "Steel", 0.15)


def worktop(m, y0, y1, depth=6.0):
    box(m, (depth / 2 + 0.3, (y0 + y1) / 2, TOP + 0.5), (depth + 0.6, y1 - y0, 1.0), "Worktop", 0.25)


def splashback(m, y0, y1, z0=TOP + 1.0, z1=TOP + 11.0, t=2.5):
    box(m, (0.05, (y0 + y1) / 2, (z0 + z1) / 2), (0.1, y1 - y0, z1 - z0), "Grout", 0.0)
    ny, nz = round((y1 - y0) / t), round((z1 - z0) / t)
    ty, tz = (y1 - y0) / ny, (z1 - z0) / nz
    for i in range(ny):
        for j in range(nz):
            box(m, (0.2, y0 + ty * (i + 0.5), z0 + tz * (j + 0.5)), (0.25, ty - 0.18, tz - 0.18),
                "TileAlt" if (i * 3 + j * 5) % 7 == 0 else "Tile", 0.08)


def base_run(m, y0=-W / 2, y1=W / 2, doors=5):
    cupboards(m, y0, y1, 0.0, TOP, 5.6, doors)
    worktop(m, y0, y1)


def build_counter():
    m = panel("SM_Kitchen_Counter")
    slab(m, -W / 2, W / 2, 0, H)
    base_run(m)
    splashback(m, -W / 2, W / 2)
    cupboards(m, -W / 2, W / 2, 27.0, 40.0, 4.0, 4, handle_low=True)
    # bread bin, jars and a kettle on the worktop
    box(m, (3.0, -11, TOP + 3.0), (4.0, 8, 4.0), "Red", 1.0)
    for y, r, h, s in ((1, 1.8, 4.6, "Glass"), (5.5, 1.5, 3.6, "Glass")):
        pot(m, 3.0, y, TOP + 1.0, r, h, s)
        pot(m, 3.0, y, TOP + 1.0 + h, r * 0.8, 0.7, "Worktop")
    pot(m, 3.2, 13, TOP + 1.0, 2.6, 4.2, "Blue", n=12)
    tube(m, [(3.2, 10.9, TOP + 2.4), (3.2, 8.9, TOP + 4.6)], 0.45, "Blue")
    tube(m, [(3.2, 11.6, TOP + 5.2), (3.2, 12.2, TOP + 7.0), (3.2, 14.2, TOP + 7.0), (3.2, 14.8, TOP + 5.2)], 0.35, "Dark")
    return [m.finish()]


def build_window():
    m = panel("SM_Kitchen_Window")
    hw, z0, z1 = 13.0, 16.5, 34.0
    slab(m, -W / 2, -hw, 0, H)
    slab(m, hw, W / 2, 0, H)
    slab(m, -hw, hw, 0, z0)
    slab(m, -hw, hw, z1, H)
    base_run(m)
    splashback(m, -W / 2, -hw - 2)
    splashback(m, hw + 2, W / 2)
    splashback(m, -hw - 2, hw + 2, TOP + 1.0, z0 - 1.0, 2.5)
    for y in (-hw - 0.5, hw + 0.5):                                   # frame
        box(m, (-0.2, y, (z0 + z1) / 2), (2.2, 1.4, z1 - z0 + 2.4), "Trim", 0.3)
    for z in (z0 - 0.5, z1 + 0.5):
        box(m, (-0.2, 0, z), (2.2, 2 * hw + 2.4, 1.4), "Trim", 0.3)
    box(m, (-0.5, 0, (z0 + z1) / 2), (0.7, 0.8, z1 - z0), "Trim", 0.15)       # glazing bars
    box(m, (-0.5, 0, z0 + (z1 - z0) * 0.62), (0.7, 2 * hw, 0.8), "Trim", 0.15)
    box(m, (0.9, 0, z0 - 1.3), (2.8, 2 * hw + 5, 0.9), "Trim", 0.3)           # sill
    for side in (-1, 1):                                              # tied-back curtains
        for f in range(3):
            y = side * (hw + 0.9 + f * 1.25)
            tube(m, [(1.4 + 0.25 * (f % 2), y, z1 + 1.0), (1.3, y, 25.0), (1.6, side * (hw + 2.4 + f * 0.6), 21.0),
                     (1.4, y + side * 0.6, z0 - 0.5)], 0.75, "Curtain", n=6)
        box(m, (2.0, side * (hw + 3.0), 21.0), (1.0, 4.4, 1.0), "Red", 0.3)
    tube(m, [(1.6, -hw - 6, z1 + 2.2), (1.6, hw + 6, z1 + 2.2)], 0.45, "Worktop")
    for y in (-7.0, 7.0):                                             # herbs on the sill
        pot(m, 1.2, y, z0 - 0.85, 1.2, 2.0, "Copper")
        for dy, dz, r in ((0, 3.2, 1.3), (-0.8, 2.5, 0.9), (0.8, 2.7, 1.0)):
            pot(m, 1.2, y + dy, z0 - 0.85 + dz - r / 2, r, r, "Green", n=6)
    box(m, (3.4, 0, TOP + 1.15), (4.6, 13, 0.5), "Steel", 0.2)        # sink and tap
    box(m, (3.4, 0, TOP + 1.42), (3.4, 11, 0.15), "Dark", 0.05)
    tube(m, [(1.2, 0, TOP + 1.2), (1.2, 0, TOP + 4.6), (2.0, 0, TOP + 5.6), (3.2, 0, TOP + 5.6), (3.8, 0, TOP + 4.6)],
         0.5, "Steel")
    for y in (-2.2, 2.2):
        tube(m, [(1.2, y, TOP + 1.2), (1.2, y, TOP + 2.4)], 0.45, "Steel")
        box(m, (1.2, y, TOP + 2.6), (0.6, 1.6, 0.4), "Red" if y < 0 else "Blue", 0.1)
    return [m.finish()]


def build_fridge():
    m = panel("SM_Kitchen_Fridge")
    slab(m, -W / 2, W / 2, 0, H)
    base_run(m, -W / 2, -9.5, 1)
    base_run(m, 9.5, W / 2, 1)
    splashback(m, -W / 2, -9.5)
    splashback(m, 9.5, W / 2)
    box(m, (4.0, 0, 17.5), (8.0, 17, 35), "Enamel", 1.2)
    box(m, (8.2, 0, 10.8), (0.8, 16, 20.6), "Enamel", 0.35)
    box(m, (8.2, 0, 28.0), (0.8, 16, 12.6), "Enamel", 0.35)
    for z, h in ((15.0, 8.0), (26.0, 6.0)):
        box(m, (9.4, -6.2, z), (0.9, 0.9, h), "Steel", 0.3)
    box(m, (8.75, 2.5, 14.0), (0.12, 6.5, 8.0), "Trim", 0.05)          # a child's drawing
    disc(m, 8.85, 1.2, 15.8, 1.3, 0.1, "Yellow")
    box(m, (8.9, 3.0, 11.6), (0.08, 4.6, 1.4), "Green", 0.02)
    box(m, (8.9, 4.0, 13.4), (0.08, 2.2, 2.2), "Red", 0.02)
    for y, z, s in ((2.5, 18.2, "Red"), (-1.5, 9.0, "Blue"), (5.5, 7.5, "Green"), (3.0, 29.5, "Yellow")):
        disc(m, 8.7, y, z, 0.75, 0.45, s, n=8)
    pot(m, 4.0, -13.5, TOP + 1.0, 2.2, 3.0, "Copper")
    for dy, dz, r, s in ((0, 5.2, 1.7, "Red"), (-1.3, 4.4, 1.4, "Yellow"), (1.4, 4.6, 1.4, "Green")):
        pot(m, 4.0, -13.5 + dy, TOP + dz - r / 2, r, r * 1.4, s, n=7)
    return [m.finish()]


def build_cooker():
    m = panel("SM_Kitchen_Cooker")
    slab(m, -W / 2, W / 2, 0, H)
    base_run(m, -W / 2, -9.0, 2)
    base_run(m, 9.0, W / 2, 2)
    splashback(m, -W / 2, W / 2)
    box(m, (3.3, 0, TOP / 2), (6.6, 17, TOP), "Steel", 0.4)            # oven
    box(m, (6.75, 0, 5.4), (0.4, 14, 7.6), "Steel", 0.2)
    box(m, (6.98, 0, 5.2), (0.15, 10.5, 5.0), "Dark", 0.05)
    tube(m, [(7.6, -6, 9.8), (7.6, 6, 9.8)], 0.42, "Trim")
    for i in range(5):
        disc(m, 6.65, -5.6 + 2.8 * i, 11.6, 0.65, 0.55, "Dark", n=8)
    box(m, (3.4, 0, TOP + 0.4), (6.8, 17.4, 0.8), "Dark", 0.2)         # hob, pan, pot
    for y in (-4.6, 4.6):
        for x in (2.0, 5.0):
            pot(m, x, y, TOP + 0.8, 1.25, 0.18, "Steel")
    pot(m, 3.6, -4.6, TOP + 1.0, 3.2, 1.3, "Dark", n=12)
    tube(m, [(3.6, -7.6, TOP + 1.9), (4.6, -11.6, TOP + 2.4)], 0.42, "Dark")
    pot(m, 3.4, 4.6, TOP + 1.0, 2.8, 4.4, "Red", n=12)
    pot(m, 3.4, 4.6, TOP + 5.4, 2.9, 0.5, "Red", n=12)
    pot(m, 3.4, 4.6, TOP + 5.9, 0.6, 0.8, "Dark", n=8)
    box(m, (2.6, 0, 29.0), (5.2, 18, 2.6), "Steel", 0.6)              # hood
    box(m, (1.8, 0, 33.0), (3.6, 9, 5.6), "Steel", 0.5)
    box(m, (1.2, 0, 40.5), (2.4, 6, 9.6), "Steel", 0.3)
    for y, r, z in ((-13.5, 2.3, 21.0), (13.5, 2.0, 21.6), (16.8, 1.5, 22.4)):     # pans on hooks
        disc(m, 0.5, y, z, r, 0.9, "Copper")
        box(m, (1.0, y, z + r + 1.2), (0.45, 0.6, 2.6), "Dark", 0.15)
    tube(m, [(1.0, -17, 26.0), (1.0, -10, 26.0)], 0.3, "Steel")
    tube(m, [(1.0, 10, 26.0), (1.0, 18.5, 26.0)], 0.3, "Steel")
    return [m.finish()]


def build_shelf():
    m = panel("SM_Kitchen_Shelf")
    slab(m, -W / 2, W / 2, 0, H)
    base_run(m)
    splashback(m, -W / 2, W / 2, TOP + 1.0, TOP + 6.0)
    for z in (22.0, 30.0):
        box(m, (2.0, -5, z), (4.0, 26, 0.8), "Worktop", 0.2)
        for y in (-16, 6):
            box(m, (1.4, y, z - 1.4), (2.6, 0.7, 2.4), "Worktop", 0.2)
    for i, s in enumerate(("Red", "Yellow", "Green", "Blue", "Red")):   # jars
        y = -15.0 + 4.6 * i
        pot(m, 2.0, y, 30.4, 1.5, 3.4 + (i % 2), "Glass")
        pot(m, 2.0, y, 30.4, 1.35, 2.0 + (i % 3) * 0.5, s)
        pot(m, 2.0, y, 33.8 + (i % 2), 1.2, 0.7, "Worktop")
    for i in range(6):                                                  # plates on edge
        disc(m, 0.6 + 0.1 * (i % 2), -15.0 + 4.0 * i, 24.9, 2.4, 0.5, "Trim")
        disc(m, 1.15 + 0.1 * (i % 2), -15.0 + 4.0 * i, 24.9, 1.4, 0.15, "Blue")
    disc(m, 0.1, 13.5, 28.0, 5.0, 0.8, "Red", n=16)                     # clock
    disc(m, 0.9, 13.5, 28.0, 4.2, 0.2, "Trim", n=16)
    box(m, (1.2, 13.5, 29.4), (0.15, 0.5, 3.0), "Dark", 0.05)
    box(m, (1.2, 14.6, 28.0), (0.15, 2.4, 0.5), "Dark", 0.05)
    for y, r in ((-12, 2.6), (-5, 2.0)):                                # mixing bowls
        pot(m, 3.2, y, TOP + 1.0, r, r * 0.9, "Blue" if r > 2.2 else "Yellow", n=12)
    box(m, (2.0, 7, TOP + 4.6), (1.0, 6.5, 7.2), "Worktop", 0.4)        # chopping board
    return [m.finish()]


def build_garden():
    m = Mesh("SM_Kitchen_Garden", ["Grass", "Hedge", "Fence", "Path"], seed=33)
    n = 36

    def ring(r, z):
        return add_ring(m, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)])

    bands = ((76, -8, "Grass"), (100, -8, "Path"), (105, -8, "Grass"), (150, -7, "Grass"), (170, 0, "Grass"),
             (200, 3, "Grass"))
    loops = [ring(r, z) for r, z, _ in bands]
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], bands[i + 1][2] if bands[i + 1][2] != "Path" else "Path")
    for i in range(120):                                                # picket fence
        a = 2 * math.pi * i / 120
        box(m, (112 * math.cos(a), 112 * math.sin(a), -3.5), (1.6, 1.6, 9 + m.rnd.uniform(-0.3, 0.3)), "Fence", 0.5)
    for i in range(64):                                                 # hedge lumps
        a = 2 * math.pi * i / 64 + m.rnd.uniform(-0.03, 0.03)
        r, s = m.rnd.uniform(122, 130), m.rnd.uniform(6, 10)
        chamfer_box(m, (r * math.cos(a), r * math.sin(a), -8 + s * 0.45), (s, s, s), s * 0.28, "Hedge", jitter=0.5)
    return [m.finish()]


def build_floor():
    """Plank floor, 78 m radius, plus the table's four legs. Origin at the room's centre, floor level."""
    m = Mesh("SM_Kitchen_Floor", ["Plank", "PlankAlt"], seed=34)
    width, reach = 6.0, 78.0
    for i in range(26):
        x = -reach + width * (i + 0.5)
        half = math.sqrt(max(reach * reach - x * x, 4.0))
        split = m.rnd.uniform(-0.5, 0.5) * half
        for y0, y1 in ((-half, split), (split, half)):
            box(m, (x, (y0 + y1) / 2, -0.5), (width - 0.15, y1 - y0 - 0.15, 1.0),
                "PlankAlt" if m.rnd.random() < 0.4 else "Plank", 0.1)
    for x in (-41, 41):
        for y in (-41, 41):
            box(m, (x, y, 2.8), (5, 5, 5.6), "PlankAlt", 0.8)
    return [m.finish()]


ASSETS = [
    Asset("SM_Kitchen_Floor", build_floor, {"Plank": mi("DockWood"), "PlankAlt": mi("DockWoodDark")}),
    Asset("SM_Kitchen_Counter", build_counter, SLOTS),
    Asset("SM_Kitchen_Window", build_window, SLOTS),
    Asset("SM_Kitchen_Fridge", build_fridge, SLOTS),
    Asset("SM_Kitchen_Cooker", build_cooker, SLOTS),
    Asset("SM_Kitchen_Shelf", build_shelf, SLOTS),
    Asset("SM_Kitchen_Garden", build_garden, {"Grass": mi("Lawn"), "Hedge": mi("Hedge"), "Fence": mi("China"),
                                              "Path": mi("Worktop")}),
]
