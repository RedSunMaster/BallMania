"""Giant classroom round Rock Paper Stampede. Metres, no collision, no new materials.

The wall faces and chair face Blender -Y (Unreal +Y). Put the window 42 m down Unreal -Y,
the chair 29 m down -Y and the other three walls 42 m up +Y and 56 m out on +/-X.
These four pieces have their origins at desk height. The 130 m floor goes 30 m below it.
Turn off shadow casting on the walls so the morning sun comes through the outdoor scenery.
"""
import math

from breakfast import box, mi, tube
from desk import stick
from kit_lib import Asset, Mesh, Outline, add_ring, bridge, cap, section_ring
from magma import blob, hull, obox

# TUNE: the window is an opening in the wall. Trees and clouds sit behind it for parallax.
WALL_WIDTH, BASE, TOP = 115.0, -30.0, 45.0
OPEN_WIDTH, SILL, LINTEL = 46.0, -6.0, 30.0
PANEL_COUNT, CHAIR_RAIL = 10, -8.5
PLEATS, HEM = 4, -9.5
SKY_DEPTH = 19.0
CHAIR_WIDTH, CHAIR_TOP, SEAT_Z = 14.0, 7.0, -11.0
FLOOR, ROWS, SEAM = 130.0, 26, 0.12

CHAIR = dict(Wood=mi("PropWoodLight"), Edge=mi("Bowl_Wood"), Steel=mi("PropMetal"),
             Socket=mi("PropMetalDark"), Feet=mi("PropRubber"))
WALL = dict(Plaster=mi("Bowl_Wall"), Timber=mi("Bowl_Wood"), Moulding=mi("PropWoodLight"))
WINDOW = dict(WALL, Trim=mi("Bowl_Cream"), Linen=mi("BalloonCream"), Rod=mi("PropBrass"),
              Leaf=mi("PropLeafLight"), Shade=mi("PropLeafMid"), Tips=mi("PropGrassTip"),
              Sky=mi("Bowl_Sky"), Cloud=mi("Bowl_Cloud"))
BOARDS = dict(Board=mi("Bowl_Wood"), BoardAlt=mi("PropWoodMid"), Seam=mi("PropWoodDark"))


def chair_seat(m):
    """Rounded plywood with a darker central ply and chamfers at either rim."""
    outline = Outline(CHAIR_WIDTH, 12, 1.8, seg=3, step=2.1)
    prev = None
    for z, inset, slot in ((0, .22, "Wood"), (.22, 0, "Wood"), (1.03, 0, "Edge"), (1.25, .22, "Wood")):
        ring = add_ring(m, [(x, y - 6.8, SEAT_Z - 1.25 + z) for x, y, z in outline.ring(inset, z)])
        if prev is None:
            cap(m, ring, "Wood", up=False)
        else:
            bridge(m, prev, ring, slot)
        prev = ring
    cap(m, prev, "Wood")


def build_chair():
    m = Mesh("SM_Classroom_Chair", CHAIR, seed=143)
    # Curved crown, forward-wrapped sides, and a small backwards lean.
    def back(x, v, t):
        bend = (x / (CHAIR_WIDTH / 2)) ** 2
        return x, .09 * v - .95 * bend + t - .5, CHAIR_TOP + v - 2.8 - .73 * bend

    # Loft sections across the bend so a long triangle can't cut across the curve.
    half = CHAIR_WIDTH / 2
    profile = [(0, 2.8), (2.6, 2.8), (5.1, 2.8), (half - 1.4, 2.8),
               (half - .68, 2.65), (half - .18, 2.16), (half, 1.48)]
    prev = None
    for x, h in [(-x, h) for x, h in reversed(profile[1:])] + profile:
        ring = add_ring(m, [back(x, v, t + .5) for t, _, v in section_ring(.5, h, .18, 0)])
        if prev is None:
            cap(m, ring, "Edge", up=False)
        else:
            for k in range(8):
                m.face((prev[k-1], ring[k-1], ring[k], prev[k]), "Edge" if k in (2, 6) else "Wood")
        prev = ring
    cap(m, prev, "Edge")
    chair_seat(m)
    for s in (-1, 1):
        x = s * (CHAIR_WIDTH / 2 - 1.9)
        # Domed bolt in a dark washer.
        stick(m, back(x, 0, .16), (0, -1, 0),
              [(0, .46, "Socket"), (.25, .46, "Socket"), (.26, .37, "Steel"),
               (.41, .34, "Steel"), (.5, .21, "Steel")], n=10)
        tube(m, [(x, .52, CHAIR_TOP - 2.65), (x, -.56, SEAT_Z - .5),
                 (x, -1.15, SEAT_Z - 1.7), (x, -2, SEAT_Z - 1.8),
                 (x, -10.2, SEAT_Z - 1.8)], .52, "Socket")
        for y, lean in ((-1.65, 1.1), (-10.8, -1.1)):
            foot = (x + s * .68, y + lean, BASE)
            tube(m, [(x, y, SEAT_Z - 1), (foot[0], foot[1], BASE + .35)], .51, "Socket")
            stick(m, foot, (0, 0, 1), [(0, .63, "Feet"), (.85, .63, "Steel"), (1.05, .54, "Steel")], n=8)
    tube(m, [(-5.1, -2.2, SEAT_Z - 2.2), (5.1, -2.2, SEAT_Z - 2.2)], .42, "Socket")
    return [m.finish(triangulate=True)]


def wall_shell(m, window):
    half = WALL_WIDTH / 2
    hw = OPEN_WIDTH / 2
    panel_width = WALL_WIDTH / PANEL_COUNT

    def slab(x0, x1, z0, z1, slot):
        obox(m, ((x0 + x1) / 2, .65, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0),
             (x1 - x0, 1.3, z1 - z0), slot)

    slab(-half, half, BASE, CHAIR_RAIL, "Timber")
    if window:
        slab(-half, -hw, CHAIR_RAIL, TOP, "Plaster")
        slab(hw, half, CHAIR_RAIL, TOP, "Plaster")
        slab(-hw, hw, CHAIR_RAIL, SILL, "Plaster")
        slab(-hw, hw, LINTEL, TOP, "Plaster")
    else:
        slab(-half, half, CHAIR_RAIL, TOP, "Plaster")
    for z, depth, height, slot in ((BASE + .95, .94, 1.9, "Moulding"),
                                   (CHAIR_RAIL - .88, .85, 1.8, "Moulding"),
                                   (CHAIR_RAIL + .15, 1.25, .55, "Timber"),
                                   (TOP - .8, 1.1, 1.6, "Moulding")):
        box(m, (0, -.5 * depth, z), (WALL_WIDTH, depth, height), slot, .14)
    for i in range(PANEL_COUNT + 1):
        x = (i - PANEL_COUNT / 2) * (panel_width - .1)
        box(m, (x, -.31, (CHAIR_RAIL + BASE) / 2), (1, .68, CHAIR_RAIL - BASE - 3.5), "Moulding", .12)


def build_wall():
    m = Mesh("SM_Classroom_Wall", WALL, seed=144)
    wall_shell(m, False)
    return [m.finish()]


def curtain(m, side):
    # A pleated sheet gathered at the tie. A little wave along the hem breaks up the silhouette.
    hw = OPEN_WIDTH / 2
    centre = hw + 2.3
    profiles = [(HEM, 8.8, .95, -.65), (6, 4.6, .44, .5), (7.2, 4.6, .44, .5),
                (16, 8.8, .72, -1.35), (LINTEL + 3, 12, .82, -2.35)]
    folds = []
    for z, width, ripple, offset in profiles:
        row = []
        for i in range(4 * PLEATS + 1):
            x = side * (centre + offset + width * (i / (4 * PLEATS) - .5))
            y = -3.5 + ripple * math.cos(i * math.pi / 2)
            dz = .32 * math.cos(i * math.pi / 2) + .28 * math.sin(i * .7) if z == HEM else 0
            row.append((x, y, z + dz))
        folds.append(row)
    for low, high in zip(folds, folds[1:]):
        for i in range(4 * PLEATS):
            m.one_sided([low[i], low[i + 1], high[i + 1], high[i]], "Linen", (0, -1, 0))
    box(m, (side * (centre + .5), -3.5, 6.6), (5.1, 1.5, 1.24), "Rod", .3)
    for i in range(PLEATS + 1):
        x = side * (centre - 2.35 + 12 * (i / PLEATS - .5))
        box(m, (x, -3.5, LINTEL + 3.5), (.76, 1.46, 1.8), "Linen", .26)


def garden(m):
    # The sky is further away than the clouds, which are further away than the trees.
    m.one_sided([(x, SKY_DEPTH, z) for x, z in ((-57, BASE), (57, BASE), (57, TOP), (-57, TOP))],
                "Sky", (0, -1, 0))
    for cx, cz, r in ((-18, 18, 4.5), (-3, 11, 2.6), (16, 22, 4.1), (30, 13, 3.5)):
        for dx, dz, scale in ((-1.0, -.3, .75), (0, 0, 1), (.95, -.38, .62)):
            hull(m, blob(m.rnd, (cx + dx * r, 15, cz + dz * r),
                         (1.25 * scale * r, 2, scale * r), n=18, rough=.065, zmin=cz - .74 * r), "Cloud")
    for i in range(-5, 6):
        x = i * 7.2
        y = m.rnd.uniform(7, 10)
        z = m.rnd.uniform(-4, -1) + 6 * math.sin(i * .64) ** 2
        hull(m, blob(m.rnd, (x, y, z - 7), (8, 5, 10), n=25, rough=.08), "Shade")
        for dx, dy, dz, r in ((0, 0, 0, 5.4), (-3, -2, -3, 4.2), (3, 1, -1, 4.7)):
            faces = hull(m, blob(m.rnd, (x + dx, y + dy, z + dz), (r, r * .8, r), n=22, rough=.11), "Leaf")
            for f in faces:
                h = (f.calc_center_median().z - z - dz) / r
                if h > .44:
                    f.material_index = m.slots.index("Tips")
                elif h < -.2:
                    f.material_index = m.slots.index("Shade")


def build_window():
    m = Mesh("SM_Classroom_Window", WINDOW, seed=145)
    wall_shell(m, True)
    hw, height, mid = OPEN_WIDTH / 2, LINTEL - SILL, (LINTEL + SILL) / 2
    for s in (-1, 1):
        box(m, (s * (hw + .7), .12, mid), (1.8, 3.2, height + 3), "Trim", .19)
        box(m, (s * hw / 3, .36, mid), (.92, 1.48, height), "Trim", .12)
        curtain(m, s)
    box(m, (0, -.74, SILL - .62), (OPEN_WIDTH + 6, 3.7, 1.7), "Trim", .24)
    box(m, (0, .12, LINTEL + .65), (OPEN_WIDTH + 4, 3.2, 1.7), "Trim", .19)
    box(m, (0, .44, mid + .14 * height), (OPEN_WIDTH, 1.2, 1), "Trim", .12)
    tube(m, [(-hw - 8, -3.5, LINTEL + 3.8), (hw + 8, -3.5, LINTEL + 3.8)], .5, "Rod")
    for s in (-1, 1):
        hull(m, blob(m.rnd, (s * (hw + 8), -3.5, LINTEL + 3.8), (1.1, 1, 1), n=20, rough=0), "Rod")
    garden(m)
    return [m.finish()]


def build_floor():
    m = Mesh("SM_Classroom_Floor", BOARDS, seed=146)
    half, width = FLOOR / 2, FLOOR / ROWS
    obox(m, (0, 0, -.36), (1, 0, 0), (0, 1, 0), (FLOOR, FLOOR, .5), "Seam")
    for i in range(ROWS):
        y = -half + i * width + SEAM / 2
        x = -half
        while x < half:
            end = x + m.rnd.uniform(9 if x == -half else 23, 38)
            if end > half - 7:
                end = half
            slot = m.rnd.choice(("Board", "Board", "BoardAlt"))
            m.one_sided([(x, y, 0), (end - SEAM, y, 0), (end - SEAM, y + width - SEAM, 0),
                         (x, y + width - SEAM, 0)], slot, (0, 0, 1))
            x = end
    return [m.finish()]


ASSETS = [Asset("SM_Classroom_Chair", build_chair, CHAIR),
          Asset("SM_Classroom_Window", build_window, WINDOW),
          Asset("SM_Classroom_Wall", build_wall, WALL),
          Asset("SM_Classroom_Floor", build_floor, BOARDS)]
NO_COLLISION = ["SM_Classroom_Chair", "SM_Classroom_Window", "SM_Classroom_Wall", "SM_Classroom_Floor"]
