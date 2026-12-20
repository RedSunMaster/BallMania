"""Telegraph kit: the warning shapes BP_Telegraph draws under anything about to land, rise or hit
(docs/minigames/high-and-dry.md, "Telegraph kit"). Shared by every game; scaled by the Blueprint (`Size` = radius or
half side in m, so every shape here has radius / half side 1 m).

All are flat, face up only (`Mesh.one_sided`, nothing underneath) and have no collision.
  * SM_Telegraph_Disc           dark ground shadow, radius 1 m, its face 2 cm above the origin so it never fights the
                                floor. Origin at the centre of the base.
  * SM_Telegraph_Square         2 x 2 m, the same.
  * SM_Telegraph_SquareStriped  2 x 2 m with eight diagonal warning stripes cut into it (coplanar, own slot).
  * SM_Telegraph_Ring           closed band, centre line radius 1 m, 8 cm wide, 3 cm thick, so it still reads from a
                                low camera. Origin at its centre.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


SHADOW, RING, STRIPE = mi("TelegraphShadow"), mi("TelegraphRing"), mi("TelegraphStripe")

# (linear colour, variation, glow strength, roughness[, glow colour])
EXTRA_COLOURS = {
    "TelegraphShadow": ((0.06, 0.04, 0.1), 0.0, 0.0, 1.0),
    "TelegraphRing": ((1.0, 0.3, 0.05), 0.0, 2.0, 1.0, (1.0, 0.25, 0.03)),
    "TelegraphStripe": ((1.0, 0.75, 0.05), 0.0, 0.5, 1.0, (1.0, 0.6, 0.04)),
}

# TUNE
LIFT = 0.02            # the flat shapes sit this far above the origin (m)
DISC_SEGS = 32
RING_SEGS = 40
RING_BAND, RING_THICK = 0.08, 0.03
STRIPES = 8            # yellow stripes across the striped square
UP = (0, 0, 1)


def build_disc():
    m = Mesh("SM_Telegraph_Disc", ["Shadow"], seed=1)
    m.one_sided([(math.cos(2 * math.pi * i / DISC_SEGS), math.sin(2 * math.pi * i / DISC_SEGS), LIFT)
                 for i in range(DISC_SEGS)], "Shadow", UP)
    return [m.finish()]


def build_square():
    m = Mesh("SM_Telegraph_Square", ["Shadow"], seed=2)
    m.one_sided([(-1, -1, LIFT), (1, -1, LIFT), (1, 1, LIFT), (-1, 1, LIFT)], "Shadow", UP)
    return [m.finish()]


def clip(poly, a, b, c):
    """Keep the part of a convex polygon where a*x + b*y <= c."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0:
            out.append(p)
        if (dp < 0 < dq) or (dq < 0 < dp):
            t = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def build_square_striped():
    """Bands across the diagonal (x + y runs -2 .. 2), alternating shadow and stripe, shadow at both corners."""
    m = Mesh("SM_Telegraph_SquareStriped", ["Shadow", "Stripe"], seed=3)
    square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    bands = STRIPES * 2 + 1
    w = 4.0 / bands
    for k in range(bands):
        d0, d1 = -2 + w * k, -2 + w * (k + 1)
        poly = clip(clip(square, 1, 1, d1), -1, -1, -d0)
        if len(poly) >= 3:
            m.one_sided([(x, y, LIFT) for x, y in poly], "Stripe" if k % 2 else "Shadow", UP)
    return [m.finish()]


def build_ring():
    m = Mesh("SM_Telegraph_Ring", ["Ring"], seed=4)
    r0, r1, h = 1 - RING_BAND / 2, 1 + RING_BAND / 2, RING_THICK / 2
    rings = []
    for i in range(RING_SEGS):
        a = 2 * math.pi * i / RING_SEGS
        c, s = math.cos(a), math.sin(a)
        rings.append(add_ring(m, [(r0 * c, r0 * s, -h), (r1 * c, r1 * s, -h), (r1 * c, r1 * s, h), (r0 * c, r0 * s, h)]))
    for i in range(RING_SEGS):
        bridge(m, rings[i], rings[(i + 1) % RING_SEGS], "Ring")
    return [m.finish()]


ASSETS = [
    Asset("SM_Telegraph_Disc", build_disc, {"Shadow": SHADOW}),
    Asset("SM_Telegraph_Square", build_square, {"Shadow": SHADOW}),
    Asset("SM_Telegraph_SquareStriped", build_square_striped, {"Shadow": SHADOW, "Stripe": STRIPE}),
    Asset("SM_Telegraph_Ring", build_ring, {"Ring": RING}),
]
COMPLEX = []
NO_COLLISION = ["SM_Telegraph_Disc", "SM_Telegraph_Square", "SM_Telegraph_SquareStriped", "SM_Telegraph_Ring"]
