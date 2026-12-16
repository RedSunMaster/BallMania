"""Sumo's duel arena: a pale stone deck high over the sea, with one bold colour band on each ring.

  * SM_Duel_Dot    the red dot in the middle, radius 1.2 m. Never drops.
  * SM_Duel_Centre one of twelve wedges round the dot, radius 1.2 to 3.5 m, gold band. Drops last.
  * SM_Duel_Inner  one of twelve 30 degree wedges, radius 3.5 to 6.25 m, blue band.
  * SM_Duel_Outer  the same, radius 6.25 to 9.0 m, red band.

Origin at the CENTRE of the arena, deck top at z = 0, wedges pointing along +X. BP_SumoSegment places a wedge by yaw
and drops it. Slot 2 must stay the deck: the Blueprint swaps that slot to blink red before the wedge falls.
Everything on top is flat, so nothing catches a ball.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
# TUNE
HALF = 15.0             # half the wedge angle, degrees
STEPS = 6               # facets along a wedge's arc
SEAM = 0.18             # half the width of the joint drawn between wedges, degrees
DEPTH = 1.1             # thickness of the deck
BAND = 0.55             # width of the colour band
BAND_EDGE = 0.35        # deck left between the band and the edge of its ring
DOT = 1.2               # radius of the red dot left at the end

ORDER = ["Side", "Trim", "Deck", "Band", "Seam", "Under"]


def polar(r, a, z):
    a = math.radians(a)
    return (r * math.cos(a), r * math.sin(a), z)


def section(r_in, r_out):
    """Cross-section from the inner edge, over the top, down the outer side: (radius, z, slot to the next point)."""
    band_out = r_out - BAND_EDGE
    return [(r_in,               0.0,   "Deck"),
            (band_out - BAND,    0.0,   "Band"),
            (band_out,           0.0,   "Deck"),
            (r_out - 0.10,       0.0,   "Trim"),
            (r_out,             -0.10,  "Side"),
            (r_out,             -0.38,  "Band"),
            (r_out,             -0.52,  "Side"),
            (r_out - 0.04,      -0.66,  "Under"),
            (r_out - 0.34,      -DEPTH, "Under")]


def build_wedge(name, r_in, r_out):
    m = Mesh(name, ORDER, seed=1)
    pts = section(r_in, r_out) + [(r_in, -DEPTH, "Under")]
    step = 2 * HALF / STEPS
    angles = [-HALF, -HALF + SEAM] + [-HALF + step * i for i in range(1, STEPS)] + [HALF - SEAM, HALF]
    cols = [add_ring(m, [polar(r, a, z) for r, z, _ in pts]) for a in angles]
    last = len(angles) - 2
    for i in range(last + 1):
        for j in range(len(pts)):
            q = (j + 1) % len(pts)
            slot = pts[j][2]
            if slot == "Deck" and i in (0, last):
                slot = "Seam"
            m.face((cols[i][j], cols[i + 1][j], cols[i + 1][q], cols[i][q]), slot)
    m.face(cols[0], "Side")
    m.face(cols[-1][::-1], "Side")
    hulls = []
    for i in range(3):                  # three narrow hulls keep the curved inner edge close
        a0, a1 = -HALF + 10 * i, -HALF + 10 * (i + 1)
        hulls.append([polar(r, a, z) for r in (r_in, r_out - 0.02) for a in (a0, a1) for z in (0.0, -DEPTH)])
    return [m.finish()] + collision_hulls(name, hulls)


def build_dot(name="SM_Duel_Dot", radius=DOT, sides=48):
    """The last stand: a small red disc left when every ring has gone."""
    m = Mesh(name, ORDER, seed=1)
    pts = [(radius - 0.14, 0.0, "Trim"), (radius, -0.10, "Side"), (radius, -0.52, "Side"),
           (radius - 0.04, -0.66, "Under"), (radius - 0.34, -DEPTH, "Under")]
    loops = [add_ring(m, [polar(r, 360.0 * i / sides, z) for i in range(sides)]) for r, z, _ in pts]
    cap(m, loops[0], "Band")
    for j in range(len(loops) - 1):
        bridge(m, loops[j], loops[j + 1], pts[j][2])
    cap(m, loops[-1], "Under", up=False)
    hull = [polar(radius - 0.02, 15.0 * i, z) for i in range(24) for z in (0.0, -DEPTH)]
    return [m.finish()] + collision_hulls(name, [hull])


def slots(band):
    return {"Side": K + "MI_Kit_DuelSide", "Trim": K + "MI_Kit_DuelTrim", "Deck": K + "MI_Kit_DuelDeck",
            "Band": K + band, "Seam": K + "MI_Kit_DuelSeam", "Under": K + "MI_Kit_DuelUnder"}


ASSETS = [
    Asset("SM_Duel_Dot", build_dot, slots("MI_Kit_DuelRed")),
    Asset("SM_Duel_Centre", lambda: build_wedge("SM_Duel_Centre", DOT, 3.5), slots("MI_Kit_DuelGold")),
    Asset("SM_Duel_Inner", lambda: build_wedge("SM_Duel_Inner", 3.5, 6.25), slots("MI_Kit_DuelBlue")),
    Asset("SM_Duel_Outer", lambda: build_wedge("SM_Duel_Outer", 6.25, 9.0), slots("MI_Kit_DuelRed")),
]
