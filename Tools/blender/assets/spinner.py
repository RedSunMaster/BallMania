"""Spinner: a long padded candy-red sweeper bar and the chocolate hub it turns on.

`BP_Race_Hazard` spins a Hit mesh and a Rod mesh about Z at PivotHeight (45 cm in the generated courses):
  * SM_Spinner_Bar  10.0 (x) x 0.5 (y) x 0.6 (z) m, pivot at the CENTRE. The course scales X to fit the lane:
    HitScale = (length / 10, 1, 1), length = min(11.4, (lane width - 80) / 100) m. Cream bands and end caps
    stretch slightly with it, which is fine for 0.6x-1.15x.
  * SM_Spinner_Hub  0.95 dia x 1.3 (z) m, pivot at the centre (RodScale = 1,1,1). It stands proud of the bar
    so the bar reads as turning on it.
Look: hazard = strong contrast, red body with cream bands (same language as the pusher), dark hub.
Slots: Body, Band (bar);  Body, Cap (hub).  TUNE values at the top.
"""
from kit_lib import *

BAR = (10.0, 0.5, 0.6)   # x, y, z
CHAMFER = 0.14           # TUNE: big soft edges read as padding
BAND_X = [-4.3, -2.2, 2.2, 4.3]   # TUNE: cream band centres along the bar
BAND_W = 0.55            # TUNE: band width
CAP_W = 0.5              # TUNE: cream end cap length
HUB_R = 0.47             # TUNE: hub radius
HUB_H = 1.3

BAR_SLOTS = {"Body": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_CandyRed",
             "Band": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Cream"}
HUB_SLOTS = {"Body": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Chocolate",
             "Cap": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Cream"}


def build_bar(name, seed):
    m = Mesh(name, ["Body", "Band"], seed)
    sx, sy, sz = BAR
    core = sx - 2 * CAP_W + 0.12
    chamfer_box(m, (0, 0, 0), (core, sy, sz), CHAMFER, "Body")
    for sgn in (1, -1):       # cream end caps
        chamfer_box(m, (sgn * (sx / 2 - CAP_W / 2), 0, 0), (CAP_W, sy + 0.04, sz + 0.04), CHAMFER, "Band")
    for x in BAND_X:          # cream bands that wrap the bar, proud by 2 cm
        chamfer_box(m, (x, 0, 0), (BAND_W, sy + 0.04, sz + 0.04), 0.06, "Band")
    ob = m.finish()
    return [ob, collision_box(name, BAR, (0, 0, 0))]


def build_hub(name, seed):
    m = Mesh(name, ["Body", "Cap"], seed)
    r, rn, h = HUB_R, m.rnd, HUB_H / 2
    # (radius, z, slot of the band ABOVE this ring)
    prof = [
        (r + 0.10, -h, None),
        (r + 0.10, -h + 0.14, "Body"),    # base flare
        (r, -h + 0.24, "Body"),
        (r, h - 0.30, "Body"),            # shaft
        (r + 0.07, h - 0.24, "Cap"),      # cream collar
        (r + 0.07, h - 0.10, "Cap"),
        (r - 0.06, h, "Cap"),             # domed top
    ]
    rings = [add_ring(m, poly_ring(8, rad, rad, z, 22.5, rn, 0.008)) for rad, z, _ in prof]
    cap(m, rings[0], "Body", up=False)
    for k in range(len(prof) - 1):
        bridge(m, rings[k], rings[k + 1], prof[k + 1][2])
    cap(m, rings[-1], "Cap")
    return [m.finish(), collision_box(name, (0.95, 0.95, HUB_H), (0, 0, 0))]


ASSETS = [
    Asset("SM_Spinner_Bar", lambda: build_bar("SM_Spinner_Bar", 21), BAR_SLOTS),
    Asset("SM_Spinner_Hub", lambda: build_hub("SM_Spinner_Hub", 22), HUB_SLOTS),
]
