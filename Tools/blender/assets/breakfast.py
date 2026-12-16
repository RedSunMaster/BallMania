"""Cookie Crumble's kitchen: a giant breakfast table with the milk in a bowl.

  * SM_Breakfast_Table      96 m checked tablecloth. Origin at the centre of the table top.
  * SM_Breakfast_Bowl       30 m bowl, 6.3 m high. Origin at its foot.
  * SM_Breakfast_Milk       the milk's surface, a 12.45 m disc. Origin at its centre.
  * SM_Breakfast_Cereal     22 m cereal box. Origin at its foot.
  * SM_Breakfast_Glass      13 m glass of milk. Origin at its foot.
  * SM_Breakfast_Mug        10 m mug. Origin at its foot.
  * SM_Breakfast_Spoon      22 m spoon lying along X. Origin on the table under its middle.
  * SM_Breakfast_Star       2.6 m cereal star. Origin at its centre.
  * SM_Breakfast_Sugar      3 m sugar cube. Origin at its foot.
  The kitchen walls are in kitchen.py.

All scenery: no collision, so anything that misses the bowl still reaches the fall zone.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


def ring_at(m, n, r, z, turn=0.0, cx=0.0, cy=0.0):
    return add_ring(m, [(cx + r * math.cos(math.radians(turn + 360.0 * i / n)),
                         cy + r * math.sin(math.radians(turn + 360.0 * i / n)), z) for i in range(n)])


def lathe(m, n, levels, close_bottom=True, close_top=True):
    """levels = [(radius, z, slot of the band to the next level)]."""
    loops = [ring_at(m, n, r, z) for r, z, _ in levels]
    if close_bottom:
        cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    if close_top:
        cap(m, loops[-1], levels[-1][2])


def tube(m, pts, radius, slot, n=8):
    loops = []
    for i, p in enumerate(pts):
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        loops.append(add_ring(m, [Vector(p) + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * radius
                                  for k in range(n)]))
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


def box(m, centre, size, slot, chamfer=0.15):
    return chamfer_box(m, centre, size, chamfer, slot)


def build_table():
    m = Mesh("SM_Breakfast_Table", ["Cloth", "Check", "Wood"], seed=1)
    n, size = 16, 96.0
    w, h = size / n, size / 2
    v = [[m.bm.verts.new((-h + i * w, -h + j * w, 0.0)) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            m.face((v[i][j], v[i + 1][j], v[i + 1][j + 1], v[i][j + 1]), "Check" if (i + j) % 2 else "Cloth")
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):        # the cloth hanging over each side
        for i in range(n):
            a, b = -h + i * w, -h + (i + 1) * w
            p = [(dx * h, a), (dx * h, b)] if dx else [(a, dy * h), (b, dy * h)]
            drop = -5.0 - (1.2 if i % 2 else 0.0)
            top = [m.bm.verts.new((x, y, -0.01)) for x, y in p]
            low = [m.bm.verts.new((x + dx * 1.5, y + dy * 1.5, drop)) for x, y in p]
            m.face((top[0], top[1], low[1], low[0]), "Check" if i % 2 else "Cloth")
    box(m, (0, 0, -3.2), (size - 2, size - 2, 3.0), "Wood", 0.5)
    return [m.finish()]


def build_bowl():
    m = Mesh("SM_Breakfast_Bowl", ["China", "Stripe"], seed=2)
    lathe(m, 24, [(8.0, 0.0, "Stripe"), (9.4, 0.7, "China"), (12.4, 2.6, "Stripe"), (13.2, 3.5, "China"),
                  (13.8, 4.4, "Stripe"), (14.3, 5.2, "China"), (14.9, 6.1, "Stripe"), (14.7, 6.35, "Stripe"),
                  (14.0, 6.2, "China"), (12.9, 5.1, "China"), (8.6, 1.1, "China")])
    return [m.finish()]


def build_milk():
    m = Mesh("SM_Breakfast_Milk", ["Milk"], seed=3)
    cap(m, ring_at(m, 48, 12.6, 0.0), "Milk", up=False)
    ob = m.finish()
    if ob.data.polygons[0].normal.z < 0:
        ob.data.flip_normals()
    return [ob]


def build_cereal():
    m = Mesh("SM_Breakfast_Cereal", ["Box", "Panel", "Trim", "Star"], seed=4)
    box(m, (0, 0, 11), (6, 15, 22), "Box", 0.35)
    box(m, (3.05, 0, 9.5), (0.2, 12.5, 13), "Panel", 0.08)
    box(m, (3.1, 0, 18.8), (0.25, 11, 3.0), "Trim", 0.1)
    for y, z, r, t in ((-2.8, 11.5, 2.6, 10), (2.6, 8.4, 3.2, -14), (-1.8, 5.8, 1.7, 24)):   # stars on the front
        star(m, (3.35, y, z), r, 0.4, "Star", facing="X", turn=t)
    box(m, (-0.6, 0, 22.3), (3.6, 14.4, 0.5), "Trim", 0.1)
    return [m.finish()]


def build_glass():
    m = Mesh("SM_Breakfast_Glass", ["Glass", "Milk"], seed=5)
    lathe(m, 14, [(3.2, 0.0, "Glass"), (3.4, 0.9, "Milk"), (4.0, 9.4, "Glass"), (4.35, 13.0, "Glass"),
                  (3.95, 13.0, "Glass"), (3.65, 9.6, "Milk")])
    return [m.finish()]


def build_mug():
    m = Mesh("SM_Breakfast_Mug", ["Mug", "Band", "Drink"], seed=6)
    lathe(m, 16, [(4.6, 0.0, "Mug"), (5.0, 0.6, "Mug"), (5.0, 3.4, "Band"), (5.0, 5.2, "Mug"), (5.0, 9.6, "Mug"),
                  (4.7, 10.0, "Mug"), (4.3, 9.7, "Mug"), (4.3, 8.4, "Drink")])
    pts = [(0, 4.6 + 3.4 * math.sin(a * math.pi / 8), 5.0 - 3.0 * math.cos(a * math.pi / 8)) for a in range(9)]
    tube(m, pts, 0.75, "Mug")
    return [m.finish()]


def build_spoon():
    m = Mesh("SM_Breakfast_Spoon", ["Silver"], seed=7)
    loops = []
    for r, x, z in ((0.4, -11.0, 0.5), (1.1, -10.2, 0.7), (0.9, -7.0, 0.7), (0.55, -2.0, 1.1), (0.6, 2.0, 1.4),
                    (1.3, 4.0, 1.1), (2.9, 6.0, 0.8), (3.2, 8.0, 0.75), (2.4, 10.0, 0.9), (0.8, 11.0, 1.1)):
        loops.append(add_ring(m, [(x, r * math.cos(2 * math.pi * k / 10), z + 0.45 * math.sin(2 * math.pi * k / 10))
                                  for k in range(10)]))
    cap(m, loops[0], "Silver", up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Silver")
    cap(m, loops[-1], "Silver")
    return [m.finish()]


def star(m, centre, r, depth, slot, facing="Z", turn=0.0):
    """A chunky five-point star, flat on the table (facing Z) or on the box front (facing X)."""
    cx, cy, cz = centre

    def point(i, d, s):
        a = math.radians(turn + 36.0 * i)
        rr = r * s * (1.0 if i % 2 == 0 else 0.55)
        u, v = rr * math.cos(a), rr * math.sin(a)
        return (cx + u, cy + v, cz + d) if facing == "Z" else (cx + d, cy - v, cz + u)

    loops = [add_ring(m, [point(i, d, s) for i in range(10)])
             for d, s in ((-depth / 2, 0.82), (0.0, 1.0), (depth / 2, 0.82))]
    cap(m, loops[0], slot, up=False)
    bridge(m, loops[0], loops[1], slot)
    bridge(m, loops[1], loops[2], slot)
    cap(m, loops[2], slot)


def build_star():
    m = Mesh("SM_Breakfast_Star", ["Star"], seed=8)
    star(m, (0, 0, 0), 1.3, 0.8, "Star")
    return [m.finish()]


def build_sugar():
    m = Mesh("SM_Breakfast_Sugar", ["Sugar"], seed=9)
    chamfer_box(m, (0, 0, 1.5), (3, 3, 3), 0.3, "Sugar", jitter=0.05)
    return [m.finish()]


ASSETS = [
    Asset("SM_Breakfast_Table", build_table, {"Cloth": mi("Cloth"), "Check": mi("ClothCheck"), "Wood": mi("DockWoodDark")}),
    Asset("SM_Breakfast_Bowl", build_bowl, {"China": mi("China"), "Stripe": mi("ChinaBlue")}),
    Asset("SM_Breakfast_Milk", build_milk, {"Milk": "/Game/BallMania/Art/Stylised/M_Milk"}),
    Asset("SM_Breakfast_Cereal", build_cereal, {"Box": mi("CerealBox"), "Panel": mi("CerealPanel"),
                                                "Trim": mi("China"), "Star": mi("CerealLoop")}),
    Asset("SM_Breakfast_Glass", build_glass, {"Glass": mi("Glass"), "Milk": mi("MilkWhite")}),
    Asset("SM_Breakfast_Mug", build_mug, {"Mug": mi("Mug"), "Band": mi("China"), "Drink": mi("Cocoa")}),
    Asset("SM_Breakfast_Spoon", build_spoon, {"Silver": mi("Silver")}),
    Asset("SM_Breakfast_Star", build_star, {"Star": mi("CerealLoop")}),
    Asset("SM_Breakfast_Sugar", build_sugar, {"Sugar": mi("Sugar")}),
]
