"""Hammer: a swinging candy-red mallet on a chocolate handle, hung from a red gantry on two tall cream pillars.

`BP_Race_Hazard` swings the Hit mesh about X at PivotHeight (560 cm above the hazard) with the head HitOffset z -480 below it:
  * SM_Hammer_Head   mallet, axis along Y (the swing direction): 1.5 x 1.9 x 1.5 m, pivot at the CENTRE, cream pads on the two
                     striking ends, one cream band, a cream boss on top where the handle enters. HitScale = 1.
  * SM_Hammer_Rod    handle, 4.2 m (z -2.1..2.1), pivot at the centre; RodOffset z -210 puts its top at the pivot, RodScale = 1.
  * SM_Hammer_Post   pillar for the gantry, z -5.5 .. 6.64 (origin at hazard height), octagonal, cream with candy-red bands.
  * SM_Hammer_Beam   gantry beam, 9 m along Y (scale Y = span / 9), centred, sits at hazard z + 600.
Slots: Body, Pad (head);  Body, Band (rod);  Post, Stripe (post);  Body, Band (beam).  TUNE values at the top.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
HEAD_SLOTS = {"Body": K + "MI_Kit_CandyRed", "Pad": K + "MI_Kit_Cream"}
ROD_SLOTS = {"Body": K + "MI_Kit_Chocolate", "Band": K + "MI_Kit_Cream"}
POST_SLOTS = {"Post": K + "MI_Kit_Cream", "Stripe": K + "MI_Kit_CandyRed"}
BEAM_SLOTS = {"Body": K + "MI_Kit_CandyRed", "Band": K + "MI_Kit_Cream"}

HEAD_R = 0.74        # TUNE: core radius (head height = 2 x this; the floor is 0.8 m below the head centre)
BEAM_LEN = 9.0


def xz_ring(n, r, y, rot=22.5):
    """octagon (or n-gon) in the XZ plane at height y along Y"""
    return [(r * math.cos(math.radians(rot + 360.0 * i / n)), y, r * math.sin(math.radians(rot + 360.0 * i / n))) for i in range(n)]


def loft(m, rings_pts, slots_after, first_slot):
    rings = [add_ring(m, p) for p in rings_pts]
    cap(m, rings[0], first_slot, up=False)
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], slots_after[k])
    cap(m, rings[-1], slots_after[-1])
    return rings


def build_head(name, seed):
    m = Mesh(name, ["Body", "Pad"], seed)
    r = HEAD_R
    # (radius, y, slot of the band that ENDS at this ring)
    prof = [(0.60, -0.95, None), (0.68, -0.92, "Pad"), (0.68, -0.74, "Pad"), (r, -0.72, "Body"), (r, -0.26, "Body"),
            (r + 0.02, -0.24, "Pad"), (r + 0.02, 0.24, "Pad"), (r, 0.26, "Body"), (r, 0.72, "Body"),
            (0.68, 0.74, "Pad"), (0.68, 0.92, "Pad"), (0.60, 0.95, "Pad")]
    rings = [add_ring(m, xz_ring(8, rad, y)) for rad, y, _ in prof]
    cap(m, rings[0], "Pad", up=False)
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], prof[k + 1][2])
    cap(m, rings[-1], "Pad")
    # boss on top, where the handle enters
    boss = [(0.30, 0.55), (0.30, 0.86), (0.22, 0.94)]
    br = [add_ring(m, poly_ring(8, rad, rad, z, 22.5)) for rad, z in boss]
    cap(m, br[0], "Pad", up=False)
    for k in range(2):
        bridge(m, br[k], br[k + 1], "Pad")
    cap(m, br[-1], "Pad")
    return [m.finish(), collision_box(name, (2 * r, 1.9, 2 * r), (0, 0, 0))]


def build_rod(name, seed):
    m = Mesh(name, ["Body", "Band"], seed)
    prof = [(0.16, -2.10, None), (0.20, -2.08, "Band"), (0.20, -1.82, "Band"), (0.14, -1.79, "Body"), (0.14, 1.55, "Body"),
            (0.20, 1.58, "Band"), (0.20, 1.76, "Band"), (0.14, 1.79, "Body"), (0.14, 1.86, "Body"),
            (0.29, 1.89, "Band"), (0.29, 2.04, "Band"), (0.22, 2.10, "Band")]
    rings = [add_ring(m, poly_ring(8, rad, rad, z, 22.5)) for rad, z, _ in prof]
    cap(m, rings[0], "Band", up=False)
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], prof[k + 1][2])
    cap(m, rings[-1], "Band")
    return [m.finish(), collision_box(name, (0.4, 0.4, 4.2), (0, 0, 0))]


def build_post(name, seed):
    m = Mesh(name, ["Post", "Stripe"], seed)
    r, rn = 0.42, m.rnd
    prof = [(r, -5.50, None), (r, 0.95, "Post"),
            (r + 0.05, 1.00, "Stripe"), (r + 0.05, 1.45, "Stripe"), (r, 1.50, "Post"),
            (r, 2.95, "Post"), (r + 0.05, 3.00, "Stripe"), (r + 0.05, 3.45, "Stripe"), (r, 3.50, "Post"),
            (r - 0.03, 5.30, "Post"),
            (r + 0.14, 5.38, "Stripe"), (r + 0.14, 6.40, "Stripe"), (r + 0.04, 6.64, "Stripe")]
    rings = [add_ring(m, poly_ring(8, rad, rad, z, 22.5, rn, 0.008)) for rad, z, _ in prof]
    cap(m, rings[0], "Post", up=False)
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], prof[k + 1][2])
    cap(m, rings[-1], "Stripe")
    return [m.finish(), collision_box(name, (0.9, 0.9, 12.14), (0, 0, 0.57))]


def build_beam(name, seed):
    m = Mesh(name, ["Body", "Band"], seed)
    h = BEAM_LEN / 2
    ys = [(-h, 0.8), (-h + 0.2, 1.0), (h - 0.2, 1.0), (h, 0.8)]
    rings = [add_ring(m, section_ring(0.3, 0.3, 0.08, y, sc)) for y, sc in ys]
    cap(m, rings[0], "Band", up=False)
    for k in range(3):
        bridge(m, rings[k], rings[k + 1], "Body")
    cap(m, rings[-1], "Band")
    for x in (-3.4, -1.7, 1.7, 3.4):    # cream bands that wrap the beam, proud by 2 cm
        chamfer_box(m, (0, x, 0), (0.64, 0.4, 0.64), 0.05, "Band")
    return [m.finish(), collision_box(name, (0.6, BEAM_LEN, 0.6), (0, 0, 0))]


ASSETS = [
    Asset("SM_Hammer_Head", lambda: build_head("SM_Hammer_Head", 61), HEAD_SLOTS),
    Asset("SM_Hammer_Rod", lambda: build_rod("SM_Hammer_Rod", 62), ROD_SLOTS),
    Asset("SM_Hammer_Post", lambda: build_post("SM_Hammer_Post", 63), POST_SLOTS),
    Asset("SM_Hammer_Beam", lambda: build_beam("SM_Hammer_Beam", 64), BEAM_SLOTS),
]
