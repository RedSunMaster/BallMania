"""Sumo's festival dohyo: a clay ring edged with rice-straw bales.

  * SM_Dohyo_Inner  the same for the middle ring, radius 3.5 to 6.25 m, with lighter clay.
  * SM_Dohyo_Outer  one of twelve 30 degree wedges, radius 6.25 to 9.0 m. Origin at the CENTRE of the ring, clay top
                    at z = 0, pointing along +X. BP_SumoSegment places it by yaw and drops it.

Slot 2 must stay the clay top: BP_SumoSegment swaps that slot to blink red before the wedge falls. The bales are
for looks only (they stand a few cm proud and have no collision), so the edge stays open.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
# TUNE
HALF = 15.0             # half the wedge angle, degrees
STEPS = 6               # facets along the arc
DEPTH = 1.1             # thickness of the clay mound
BALE_R = 0.30           # thickness of a straw bale
BALE_PROUD = 0.13       # how far it stands above the clay
# bales per wedge are set per ring in ASSETS so they stay about 1.5 m long


def polar(r, a, z):
    a = math.radians(a)
    return (r * math.cos(a), r * math.sin(a), z)


def mound(m, r_in, r_out):
    """The clay wedge: a cross-section swept round the arc. Its two ends match, so neighbours meet flush."""
    angles = [-HALF + 2 * HALF * i / STEPS for i in range(STEPS + 1)]
    wobble = [m.rnd.uniform(-0.04, 0.04) for _ in range(STEPS)]
    wobble.append(wobble[0])
    #          radius          z        wobble  slot of the face to the NEXT point
    section = [(r_in,          0.0,     0.0,    "Clay"),
               (r_out - 0.08,  0.0,     0.0,    "ClaySide"),
               (r_out,        -0.09,    0.6,    "ClaySide"),
               (r_out - 0.03, -0.44,    1.0,    "ClayDark"),
               (r_out - 0.14, -0.60,    1.0,    "ClaySide"),
               (r_out - 0.30, -DEPTH,   1.0,    "ClayDark"),
               (r_in,         -DEPTH,   0.0,    "ClayDark")]
    cols = [add_ring(m, [polar(r + k * w, a, z) for r, z, k, _ in section]) for a, w in zip(angles, wobble)]
    n = len(section)
    for i in range(STEPS):
        for j in range(n):
            q = (j + 1) % n
            m.face((cols[i][j], cols[i + 1][j], cols[i + 1][q], cols[i][q]), section[j][3])
    m.face(cols[0], "ClaySide")
    m.face(cols[-1][::-1], "ClaySide")


def bale(m, radius, a0, a1):
    """A straw sack lying along the arc from a0 to a1, tied with two ropes."""
    cz = BALE_PROUD - BALE_R
    #          along  fatness  slot of the band to the NEXT section
    profile = [(0.00, 0.55, "Straw"), (0.08, 0.90, "Straw"), (0.22, 1.00, "Rope"), (0.30, 1.00, "Straw"),
               (0.50, 1.05, "Straw"), (0.70, 1.00, "Rope"), (0.78, 1.00, "Straw"), (0.92, 0.90, "Straw"),
               (1.00, 0.55, "Straw")]
    rings = []
    for t, s, _ in profile:
        a = a0 + (a1 - a0) * t
        rings.append(add_ring(m, [polar(radius + BALE_R * s * math.cos(math.radians(22.5 + 45 * i)), a,
                                        cz + BALE_R * s * math.sin(math.radians(22.5 + 45 * i)))
                                  for i in range(8)]))
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], profile[k][2])
    cap(m, rings[0], "Rope", up=True)
    cap(m, rings[-1], "Rope", up=False)


def build_ring(name, r_in, r_out, bales, seed):
    m = Mesh(name, ["ClaySide", "Straw", "Clay", "Rope", "ClayDark"], seed=seed)
    mound(m, r_in, r_out)
    span = 2 * HALF / bales
    for i in range(bales):
        a = -HALF + span * i
        bale(m, r_out - 0.40, a + 0.14, a + span - 0.14)
    hulls = []
    for i in range(3):                  # three narrow hulls keep the curved inner edge close
        a0, a1 = -HALF + 10 * i, -HALF + 10 * (i + 1)
        hulls.append([polar(r, a, z) for r in (r_in, r_out - 0.02) for a in (a0, a1) for z in (0.0, -DEPTH)])
    return [m.finish()] + collision_hulls(name, hulls)


SLOTS = {"ClaySide": K + "MI_Kit_Clay", "Straw": K + "MI_Kit_Straw", "Clay": K + "MI_Kit_ClayTop",
         "Rope": K + "MI_Kit_Rope", "ClayDark": K + "MI_Kit_ClayDark"}

ASSETS = [
    Asset("SM_Dohyo_Inner", lambda: build_ring("SM_Dohyo_Inner", 3.5, 6.25, 2, 42),
          dict(SLOTS, Clay=K + "MI_Kit_ClayMid")),
    Asset("SM_Dohyo_Outer", lambda: build_ring("SM_Dohyo_Outer", 6.25, 9.0, 3, 41), SLOTS),
]
