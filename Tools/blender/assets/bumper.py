"""Bumper: a bright, glowing gumdrop dome that throws balls away, and a bar version for lane edges.

Colour language (docs/level-design.md): bright, glowing, simple shape = bounce / help, so the dome is sun yellow with an emissive
glow (`MI_Kit_Sun`), a cream highlight band, a cream collar and a chocolate base. Origin = the floor under the middle of the piece.
It needs no code of its own: `BP_Race_Hazard` with SpinRate, SwingDegrees and SlideOffset all 0 and `HitMesh` = the dome
knocks balls radially away from the hazard's pivot (see docs/art-kit.md for the settings).
  * SM_Bumper      1.9 m across, 1.28 m tall. Scale uniformly for a bigger or smaller bumper.
  * SM_Bumper_Bar  4.0 (x) x 1.0 x 0.9 m, round ends. Scale X for the length. The knock pushes away from the pivot, so for a long
                   bar keep it short or place several hazards.
Slots: Dome, Band, Base (dome);  Dome, Band (bar).  TUNE values at the top.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
DOME_SLOTS = {"Dome": K + "MI_Kit_Sun", "Band": K + "MI_Kit_Cream", "Base": K + "MI_Kit_Chocolate"}
BAR_SLOTS = {"Dome": K + "MI_Kit_Sun", "Band": K + "MI_Kit_Cream"}

SIDES = 12            # TUNE: facets around the dome


def build_dome(name, seed):
    m = Mesh(name, ["Dome", "Band", "Base"], seed)
    # (radius, z, slot of the band that ENDS at this ring)
    prof = [(0.95, 0.00, None), (0.95, 0.18, "Base"), (0.86, 0.24, "Base"),
            (0.90, 0.26, "Band"), (0.90, 0.40, "Band"), (0.80, 0.44, "Band"),
            (0.80, 0.56, "Dome"), (0.82, 0.62, "Dome"), (0.82, 0.70, "Band"), (0.80, 0.76, "Dome"),
            (0.62, 1.00, "Dome"), (0.36, 1.19, "Dome"), (0.12, 1.28, "Dome")]
    rings = [add_ring(m, poly_ring(SIDES, rad, rad, z, 15.0, m.rnd, 0.006)) for rad, z, _ in prof]
    cap(m, rings[0], "Base", up=False)
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], prof[k + 1][2])
    cap(m, rings[-1], "Dome")
    hull = [(0.93 * math.cos(2 * math.pi * i / 12), 0.93 * math.sin(2 * math.pi * i / 12), 0.0) for i in range(12)] + \
           [(0.78 * math.cos(2 * math.pi * i / 12), 0.78 * math.sin(2 * math.pi * i / 12), 0.7) for i in range(12)] + \
           [(0.3 * math.cos(2 * math.pi * i / 12), 0.3 * math.sin(2 * math.pi * i / 12), 1.26) for i in range(12)]
    return [m.finish()] + collision_hulls(name, [hull])


def yz_ring(n, r, x, cz, rot=22.5):
    """n-gon in the YZ plane at position x along the bar, centred at height cz"""
    return [(x, r * math.cos(math.radians(rot + 360.0 * i / n)), cz + r * math.sin(math.radians(rot + 360.0 * i / n)))
            for i in range(n)]


def build_bar(name, seed):
    m = Mesh(name, ["Dome", "Band"], seed)
    r = 0.45 / math.cos(math.radians(22.5))       # flat sides at +-0.45
    stations = [(0.20, -2.00), (0.40, -1.93), (r, -1.80), (r, -1.46), (r + 0.03, -1.44), (r + 0.03, -1.26), (r, -1.24),
                (r, 1.24), (r + 0.03, 1.26), (r + 0.03, 1.44), (r, 1.46), (r, 1.80), (0.40, 1.93), (0.20, 2.00)]
    band_slots = ["Dome", "Dome", "Dome", "Band", "Band", "Band", "Dome", "Dome", "Band", "Band", "Band", "Dome", "Dome"]
    rings = [add_ring(m, yz_ring(8, rad, x, 0.45)) for rad, x in stations]
    cap(m, rings[0], "Dome", up=False)
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], band_slots[k])
    cap(m, rings[-1], "Dome")
    return [m.finish(), collision_box(name, (4.0, 0.9, 0.9), (0, 0, 0.45))]


ASSETS = [
    Asset("SM_Bumper", lambda: build_dome("SM_Bumper", 71), DOME_SLOTS),
    Asset("SM_Bumper_Bar", lambda: build_bar("SM_Bumper_Bar", 72), BAR_SLOTS),
]
