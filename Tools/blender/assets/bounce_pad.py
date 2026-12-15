"""Bounce pad: a ridged pink jelly with arrows. Used by BP_LaunchPad. (A biscuit tart shell round it was tried and
rejected.)

  * SM_Bounce_Jelly  1.3 m across, top at z = 0.26. Squashes and springs when a ball hits it.
  * SM_Bounce_Arrow  two cream chevrons on the jelly, pointing +X; BP_LaunchPad turns them the way it throws.
Both share one origin (floor under the middle). No collision: the Blueprint's trigger box does the work, and the
pad is kept low so a ball (centre 0.25 m up) rolls onto it and not into it.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def loop(m, n, radius, z, ripple=0.0):
    """A ring of n points; ripple pushes every other point out and the rest in."""
    return add_ring(m, [(radius * (1 + (ripple if i % 2 else -ripple)) * math.cos(2 * math.pi * i / n),
                         radius * (1 + (ripple if i % 2 else -ripple)) * math.sin(2 * math.pi * i / n), z)
                        for i in range(n)])


def build_jelly():
    m = Mesh("SM_Bounce_Jelly", ["Jelly"], seed=4)
    rings = [loop(m, 20, r, z, rip) for r, z, rip in
             ((0.60, 0.0, 0.05), (0.63, 0.14, 0.06), (0.55, 0.215, 0.05), (0.42, 0.26, 0.02))]
    for k in range(3):
        bridge(m, rings[k], rings[k + 1], "Jelly")
    cap(m, rings[0], "Jelly", up=False)
    cap(m, rings[-1], "Jelly")
    return [m.finish()]


def build_arrow():
    m = Mesh("SM_Bounce_Arrow", ["Arrow"], seed=5)
    for x in (-0.17, 0.09):
        for side in (1, -1):        # each chevron is two straight bars, so no concave faces
            flat = [(x + 0.17, 0.0), (x, 0.23 * side), (x - 0.11, 0.23 * side), (x + 0.04, 0.0)]
            low = add_ring(m, [(u, v, 0.255) for u, v in flat])
            high = add_ring(m, [(u, v, 0.285) for u, v in flat])
            bridge(m, low, high, "Arrow")
            cap(m, low, "Arrow", up=False)
            cap(m, high, "Arrow")
    return [m.finish()]


ASSETS = [
    Asset("SM_Bounce_Jelly", build_jelly, {"Jelly": K + "MI_Bounce_Jelly"}),
    Asset("SM_Bounce_Arrow", build_arrow, {"Arrow": K + "MI_Pickup_Cream"}),
]
