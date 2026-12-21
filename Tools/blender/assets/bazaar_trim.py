"""Shade Parade additions. The same four-sided pier closes a free arcade end
and covers both half-merlons at a right-angle joint. Curb tiles along Y.
CableTurn's pivot is the centre of the arc, from +X to +Y after FBX's Y flip.
"""
import math

from kit_lib import Asset, Mesh, add_ring, bridge, cap, chamfer_box
from props_palette import mi
from bazaar import CABLE_R, ARC_H, EXTRA_COLOURS  # preview palette only, no new materials

# All slots use existing kit materials.
# TUNE (metres)
PIER_WIDTH = 1.09
PIER_TOP = ARC_H + .44
CURB_LENGTH, CURB_DEPTH, CURB_HEIGHT = 4., .20, .12
CURB_STONES = 4
TURN_RADIUS, TURN_STEPS, ROPE_SIDES = 6., 32, 6


def pier():
    m = Mesh("SM_Bazaar_ArcadePier", ["Plaster", "Trim"], seed=611)

    def course(lo, hi, width, bevel, slot="Plaster"):
        chamfer_box(m, (0, 0, (lo + hi) / 2), (width, width, hi - lo), bevel, slot)

    # A recessed band under the cap and a wide sandstone foot. The square
    # cross-section seats an incoming wall on any face without exposed ends.
    course(0, .63, 1.36, .055, "Trim")
    course(.56, .78, 1.26, .028)
    course(.73, PIER_TOP - .62, PIER_WIDTH, .045)
    course(4.92, 5.16, 1.24, .032)
    course(PIER_TOP - .69, PIER_TOP - .49, 1.16, .02, "Trim")
    course(PIER_TOP - .50, PIER_TOP - .26, 1.38, .045)
    course(PIER_TOP - .29, PIER_TOP, 1.19, .065)
    return [m.finish()]


def curb():
    m = Mesh("SM_Bazaar_Curb", ["Stone", "Joint"], seed=612)
    # The recessed backing joins the bevels, including at either end of a run.
    chamfer_box(m, (0, 0, .04), (CURB_DEPTH - .018, CURB_LENGTH, .095), .006, "Joint")
    pitch = CURB_LENGTH / CURB_STONES
    for j in range(CURB_STONES):
        y = (j + .5) * pitch - CURB_LENGTH / 2
        chamfer_box(m, (0, y, CURB_HEIGHT / 2), (CURB_DEPTH, pitch - .012, CURB_HEIGHT), .019, "Stone")
    return [m.finish()]


def turn():
    m = Mesh("SM_Bazaar_CableTurn", ["Rope"], seed=613)
    last = None
    for j in range(TURN_STEPS + 1):
        a = -math.pi / 2 * j / TURN_STEPS
        points = []
        for k in range(ROPE_SIDES):
            phase = math.tau * k / ROPE_SIDES
            r = TURN_RADIUS + CABLE_R * math.cos(phase)
            points.append((r * math.cos(a), r * math.sin(a), CABLE_R * math.sin(phase)))
        ring = add_ring(m, points)
        if last is None:
            cap(m, ring, "Rope", up=False)
        else:
            bridge(m, last, ring, "Rope")
        last = ring
    cap(m, last, "Rope")
    return [m.finish()]


ASSETS = [
    Asset("SM_Bazaar_ArcadePier", pier, {"Plaster": mi("BazaarStone"), "Trim": mi("PropSandDark")}),
    Asset("SM_Bazaar_Curb", curb, {"Stone": mi("BazaarStone"), "Joint": mi("Grout")}),
    Asset("SM_Bazaar_CableTurn", turn, {"Rope": mi("Rope")}),
]
COMPLEX = ["SM_Bazaar_Curb"]
NO_COLLISION = ["SM_Bazaar_ArcadePier", "SM_Bazaar_CableTurn"]
