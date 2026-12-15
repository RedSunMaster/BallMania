"""Pusher: a padded candy-red block that slides across the lane, plus a floor track it runs along.

`BP_Race_Hazard` slides the head along Y by SlideOffset (330 in the Race map), so:
  * SM_Pusher_Head  1.3 (x) x 1.9 (y) x 1.3 (z) m, pivot at the CENTRE (sits at HitOffset z = 75 cm).
  * SM_Pusher_Track 1.7 (x) x 8.5 (y) m flat inlay, pivot at the centre of its top face. Scale Y by
    (2 * SlideOffset + 190 + 40) / 850 for other slide lengths. No collision (it is a decal on the floor).
Look: hazard = strong contrast, so candy red body with cream pads on the two faces that do the pushing.
Slots: Body, Pad (head);  Track, Line (track).  TUNE values at the top.
"""
from kit_lib import *

HEAD = (1.3, 1.9, 1.3)   # x, y, z
CORE_Y = 1.5             # red core length; the pads add the rest
PAD_T = 0.22             # pad thickness (each side)
CHAMFER = 0.16           # TUNE: big soft edges read as padding
STRIPE_W = 0.18          # TUNE: width of the cream top stripes

HEAD_SLOTS = {"Body": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_CandyRed",
              "Pad": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Cream"}
TRACK_SLOTS = {"Track": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Chocolate",
               "Line": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Cream"}


def build_head(name, seed):
    m = Mesh(name, ["Body", "Pad"], seed)
    sx, sy, sz = HEAD
    chamfer_box(m, (0, 0, 0), (sx, CORE_Y, sz), CHAMFER, "Body")
    for sgn in (1, -1):    # pads proud of the two pushing faces
        chamfer_box(m, (0, sgn * (CORE_Y / 2 + PAD_T / 2 - 0.02), 0), (sx * 0.86, PAD_T + 0.04, sz * 0.8),
                    0.07, "Pad")
    for sgn in (1, -1):    # two cream stripes over the top, along the push direction
        chamfer_box(m, (sgn * sx * 0.2, 0, sz / 2 - 0.02), (STRIPE_W, CORE_Y * 0.9, 0.07), 0.025, "Pad")
    ob = m.finish()
    col = collision_box(name, HEAD, (0, 0, 0))
    return [ob, col]


def build_track(name, seed, length=8.5, width=1.7):
    m = Mesh(name, ["Track", "Line"], seed)
    chamfer_box(m, (0, 0, -0.02), (width, length, 0.08), 0.03, "Track", top_slot="Track")
    for sgn in (1, -1):    # thin cream guide lines along the edges
        chamfer_box(m, (sgn * (width / 2 - 0.12), 0, 0.02), (0.08, length - 0.3, 0.03), 0.01, "Line")
    return [m.finish()]


ASSETS = [
    Asset("SM_Pusher_Head", lambda: build_head("SM_Pusher_Head", 11), HEAD_SLOTS),
    Asset("SM_Pusher_Track", lambda: build_track("SM_Pusher_Track", 12), TRACK_SLOTS),
]
