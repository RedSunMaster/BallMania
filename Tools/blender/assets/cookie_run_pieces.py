"""Cookie Run's wafer bridge and the plates that mark where cookies appear.

  * SM_Wafer_Bridge  4.8 (x, along the bridge) x 3.0 x 0.4 m, origin at the CENTRE, deck top at z = +0.2.
                     A wafer sandwich with a waffle grid on top and a low chocolate edge each side. The edges have no
                     collision, so they never catch a ball.
  * SM_Cookie_Plate  1.1 m across, 4 cm tall, origin on the floor. No collision. BP_CookieSpawner tints the rim
                     (slot 0) silver or gold on spots that always give that value.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
LENGTH, WIDTH = 4.8, 3.0


def build_bridge():
    m = Mesh("SM_Wafer_Bridge", ["Wafer", "Cream", "Groove", "Edge"], seed=21)
    chamfer_box(m, (0, 0, -0.135), (LENGTH, WIDTH, 0.13), 0.02, "Wafer")
    chamfer_box(m, (0, 0, -0.025), (LENGTH - 0.08, WIDTH - 0.08, 0.10), 0.015, "Cream")
    chamfer_box(m, (0, 0, 0.0875), (LENGTH, WIDTH, 0.145), 0.02, "Groove")
    nx, ny, gap = 8, 5, 0.07
    w, d = (LENGTH - gap) / nx, (WIDTH - gap) / ny
    for i in range(nx):
        for j in range(ny):
            chamfer_box(m, (-LENGTH / 2 + gap / 2 + w * (i + 0.5), -WIDTH / 2 + gap / 2 + d * (j + 0.5), 0.175),
                        (w - gap, d - gap, 0.05), 0.015, "Wafer")
    for side in (1, -1):
        chamfer_box(m, (0, side * (WIDTH / 2 - 0.07), 0.235), (3.4, 0.14, 0.09), 0.035, "Edge")
    return [m.finish(), collision_box("SM_Wafer_Bridge", (LENGTH, WIDTH, 0.4), (0, 0, 0))]


def build_plate():
    m = Mesh("SM_Cookie_Plate", ["Rim", "Plate"], seed=22)

    def loop(radius, z, ripple=0.0):
        return add_ring(m, [(radius * (1 + (ripple if i % 2 else -ripple)) * math.cos(2 * math.pi * i / 24),
                             radius * (1 + (ripple if i % 2 else -ripple)) * math.sin(2 * math.pi * i / 24), z)
                            for i in range(24)])

    outer, lip, inner, dish = loop(0.55, 0.0, 0.05), loop(0.54, 0.035, 0.05), loop(0.41, 0.040), loop(0.37, 0.018)
    bridge(m, outer, lip, "Rim")
    bridge(m, lip, inner, "Rim")
    bridge(m, inner, dish, "Plate")
    cap(m, outer, "Plate", up=False)
    cap(m, dish, "Plate")
    return [m.finish()]


ASSETS = [
    Asset("SM_Wafer_Bridge", build_bridge, {"Wafer": K + "MI_Kit_Wafer", "Cream": K + "MI_Kit_Cream",
                                            "Groove": K + "MI_Kit_Cookie", "Edge": K + "MI_Kit_Chocolate"}),
    Asset("SM_Cookie_Plate", build_plate, {"Rim": K + "MI_Kit_Cream", "Plate": K + "MI_Kit_Frosting"}),
]
