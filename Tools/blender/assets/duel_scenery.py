"""What stands around Sumo's duel arena: the pillar under it, and palm islands on the sea.

  * SM_Duel_Pillar  pale stone column under the deck. Origin at the CENTRE of the DECK TOP (z = 0), so it is placed
                    with the arena; the sea is 15.3 m below. Narrower than the red dot, so nothing lands on it.
  * SM_Duel_Island  sand beach with a grass mound, about 12 m across. Origin at SEA LEVEL. No collision.
  * SM_Duel_Palm    leaning palm, about 5.5 m. Origin at the foot. No collision.

Everything here is scenery: balls are out when they reach the sea.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
# TUNE
SEA = -15.3             # sea level below the deck top, m (deck at UE z 2000, sea at 470)


def ring(m, n, radius, z, wobble=0.0, centre=(0.0, 0.0), turn=0.0):
    pts = []
    for i in range(n):
        a = math.radians(turn + 360.0 * i / n)
        r = radius * (1 + (m.rnd.uniform(-wobble, wobble) if wobble else 0.0))
        pts.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), z))
    return add_ring(m, pts)


def stack(m, n, levels, wobble=0.0, top="Top", turn=0.0):
    """Loft `levels` = [(radius, z, slot of the band up to the NEXT level)] from the top down."""
    loops = [ring(m, n, r, z, wobble, turn=turn) for r, z, _ in levels]
    cap(m, loops[0], top)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    cap(m, loops[-1], levels[-1][2], up=False)


def build_pillar():
    m = Mesh("SM_Duel_Pillar", ["Stone", "Trim", "Stripe", "Rock"], seed=5)
    stack(m, 16, [(1.00, -1.08, "Trim"), (1.05, -1.45, "Stone"), (0.80, -1.75, "Stripe"), (0.80, -2.30, "Trim"),
                  (0.76, -2.55, "Stone"), (0.90, SEA + 2.2, "Trim"), (1.12, SEA + 1.8, "Trim"),
                  (1.12, SEA + 1.3, "Stone")], top="Trim")
    stack(m, 9, [(1.55, SEA + 1.35, "Rock"), (2.20, SEA + 0.55, "Rock"), (2.55, SEA - 0.2, "Rock"),
                 (2.80, SEA - 1.3, "Rock")], wobble=0.14, top="Rock")
    hull = [(0.75 * math.cos(math.radians(30 * i)), 0.75 * math.sin(math.radians(30 * i)), z)
            for i in range(12) for z in (-1.15, SEA)]
    return [m.finish()] + collision_hulls("SM_Duel_Pillar", [hull])


def build_island():
    m = Mesh("SM_Duel_Island", ["Sand", "Grass", "GrassSide"], seed=17)
    stack(m, 13, [(4.2, 0.45, "Sand"), (5.4, 0.22, "Sand"), (6.3, -0.15, "Sand"), (7.0, -0.9, "Sand")],
          wobble=0.11, top="Sand")
    stack(m, 11, [(2.0, 1.95, "Grass"), (3.3, 1.45, "Grass"), (4.1, 0.75, "GrassSide"), (4.0, 0.30, "GrassSide")],
          wobble=0.13, top="Grass", turn=11)
    return [m.finish()]


def build_palm():
    m = Mesh("SM_Duel_Palm", ["Trunk", "TrunkRing", "Leaf", "Coconut"], seed=23)

    def spine(t):
        return (1.5 * t * t, 0.0, 5.0 * t)

    steps = 7
    for s in range(steps):                                  # trunk: stacked flared segments
        x0, _, z0 = spine(s / steps)
        x1, _, z1 = spine((s + 1) / steps)
        r = 0.30 - 0.12 * s / steps
        a = ring(m, 7, r * 0.82, z0, centre=(x0, 0))
        b = ring(m, 7, r * 1.08, z1, centre=(x1, 0))
        cap(m, a, "TrunkRing", up=False)
        bridge(m, a, b, "Trunk")
        cap(m, b, "TrunkRing")
    top = spine(1.0)
    for i in range(7):                                      # fronds: a solid, drooping blade each
        a = 2 * math.pi * i / 7 + m.rnd.uniform(-0.15, 0.15)
        d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        length = m.rnd.uniform(2.4, 3.0)
        shape = [(0.0, 0.10, 0.10), (0.28, 0.52, 0.55), (0.62, 0.48, 0.30), (0.86, 0.28, -0.20), (1.0, 0.02, -0.75)]
        rows = []
        for t, half, lift in shape:
            c = Vector(top) + d * (length * t) + Vector((0, 0, lift))
            rows.append(add_ring(m, [c + side * half, c + Vector((0, 0, 0.10)), c - side * half,
                                     c - Vector((0, 0, 0.04))]))
        for k in range(len(rows) - 1):
            bridge(m, rows[k], rows[k + 1], "Leaf")
        cap(m, rows[0], "Leaf", up=True)
        cap(m, rows[-1], "Leaf", up=False)
    for dx, dy in ((0.22, 0.0), (-0.14, 0.18), (-0.12, -0.19)):
        chamfer_box(m, (top[0] + dx, dy, top[2] - 0.12), (0.30, 0.30, 0.34), 0.09, "Coconut")
    return [m.finish()]


ASSETS = [
    Asset("SM_Duel_Pillar", build_pillar, {"Stone": K + "MI_Kit_DuelSide", "Trim": K + "MI_Kit_DuelTrim",
                                           "Stripe": K + "MI_Kit_DuelRed", "Rock": K + "MI_Kit_DuelUnder"}),
    Asset("SM_Duel_Island", build_island, {"Sand": K + "MI_Kit_Sand", "Grass": K + "MI_Kit_IslandGrass",
                                           "GrassSide": K + "MI_Kit_IslandGrassDark"}),
    Asset("SM_Duel_Palm", build_palm, {"Trunk": K + "MI_Kit_PalmTrunk", "TrunkRing": K + "MI_Kit_PalmRing",
                                       "Leaf": K + "MI_Kit_PalmLeaf", "Coconut": K + "MI_Kit_Coconut"}),
]
