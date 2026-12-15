"""Cookie Run pickups. Each value has its own shape as well as colour, so they read apart at a distance.

  * SM_Pickup_Cookie  worth 1: round chocolate chip cookie, the same one that fills the jar
  * SM_Pickup_Silver  worth 3: iced cream sandwich with blue icing and sprinkles
  * SM_Pickup_Gold    worth 5: triple stack under gold caramel with a cherry
The higher the stack, the more it is worth (a flower and a star were tried and rejected: they did not read as cookies).
All are built at HALF size: BP_Cookie's mesh component is scaled by 2. The component is pitched -90 in game, so
local -X is "up": the regular cookie stands on its edge, and the stacks are turned so their top points that way.
"""
import math
from kit_lib import *
from cookie_jar import cookie

K = "/Game/BallMania/Art/Stylised/Kit/"
RADIUS = 0.20       # TUNE: half of the in-game radius, in metres


def loop(m, n, radius_at, z):
    """A ring of n points around Z; radius_at(i, angle) gives each point's radius."""
    pts = []
    for i in range(n):
        a = math.pi + 2 * math.pi * i / n      # start at -X
        r = radius_at(i, a)
        pts.append((r * math.cos(a), r * math.sin(a), z))
    return add_ring(m, pts)


def hull(name, ring_radius, half_thick):
    pts = [(ring_radius * math.cos(2 * math.pi * i / 10), ring_radius * math.sin(2 * math.pi * i / 10), z)
           for i in range(10) for z in (-half_thick, half_thick)]
    return collision_hulls(name, [pts])


def build_cookie(name):
    m = Mesh(name, ["Cookie", "Chip"], seed=7)
    cookie(m, (0, 0, 0), (0, 0, 1), RADIUS, 0.085, 6, both=True)
    return [m.finish()] + hull(name, RADIUS, 0.06)


# -- the stacks: built Z-up, then turned so that their top ends up at local -X (see the module docstring) --
def biscuit(m, z0, z1, radius):
    cookie(m, (0, 0, (z0 + z1) / 2), (0, 0, 1), radius, z1 - z0, 0, slot="Biscuit")


def filling(m, z0, z1, radius, slot):
    """A squeezed cream layer with a slightly rippled edge."""
    a, b = (loop(m, 20, lambda i, ang: radius * (1.0 if i % 2 else 0.94), z) for z in (z0 - 0.006, z1 + 0.006))
    bridge(m, a, b, slot)
    cap(m, a, slot, up=False)
    cap(m, b, slot)


def drip(m, z, radius, slot):
    """Icing poured over the biscuit whose top is at z, with five runs hanging over the edge."""
    n = 20
    low = add_ring(m, [(radius * 1.04 * math.cos(2 * math.pi * i / n), radius * 1.04 * math.sin(2 * math.pi * i / n),
                        z - (0.050 if i % 4 == 0 else 0.026 if i % 4 in (1, 3) else 0.012)) for i in range(n)])
    lip = loop(m, n, lambda i, a: radius * 0.98, z + 0.012)
    top = loop(m, n, lambda i, a: radius * 0.74, z + 0.024)
    bridge(m, low, lip, slot)
    bridge(m, lip, top, slot)
    under = m.bm.verts.new((0.0, 0.0, z - 0.004))        # a fan closes the uneven underside reliably
    for i in range(n):
        m.face((low[(i + 1) % n], low[i], under), slot)
    cap(m, top, slot)


def sprinkle(m, x, y, z, turn, slot):
    c, s = math.cos(turn), math.sin(turn)
    at = lambda u, v, w: (x + u * c - v * s, y + u * s + v * c, z + w)
    low = add_ring(m, [at(u, v, -0.004) for u, v in ((-0.030, -0.011), (0.030, -0.011), (0.030, 0.011), (-0.030, 0.011))])
    high = add_ring(m, [at(u, v, 0.016) for u, v in ((-0.030, -0.011), (0.030, -0.011), (0.030, 0.011), (-0.030, 0.011))])
    bridge(m, low, high, slot)
    cap(m, low, slot, up=False)
    cap(m, high, slot)


def cherry(m, z):
    rings = [loop(m, 8, lambda i, a: r, z + dz) for r, dz in ((0.035, 0.0), (0.062, 0.028), (0.058, 0.064), (0.026, 0.084))]
    for k in range(3):
        bridge(m, rings[k], rings[k + 1], "Cherry")
    cap(m, rings[0], "Cherry", up=False)
    cap(m, rings[-1], "Cherry")
    low = add_ring(m, [(u, v, z + 0.075) for u, v in ((-0.008, -0.008), (0.008, -0.008), (0.008, 0.008), (-0.008, 0.008))])
    high = add_ring(m, [(0.045 + u, v, z + 0.150) for u, v in ((-0.007, -0.007), (0.007, -0.007), (0.007, 0.007), (-0.007, 0.007))])
    bridge(m, low, high, "Stem")
    cap(m, low, "Stem", up=False)
    cap(m, high, "Stem")


def upright(m, name, radius, z0, z1):
    for v in m.bm.verts:
        v.co = (-v.co.z, v.co.y, v.co.x)
    pts = [(-z, radius * math.cos(2 * math.pi * i / 10), radius * math.sin(2 * math.pi * i / 10))
           for i in range(10) for z in (z0, z1)]
    return [m.finish()] + collision_hulls(name, [pts])


def build_silver(name):
    """Iced cream sandwich."""
    m = Mesh(name, ["Biscuit", "Cream", "Icing", "Sprinkle"], seed=11)
    biscuit(m, -0.110, -0.040, RADIUS)
    filling(m, -0.040, 0.000, RADIUS * 0.95, "Cream")
    biscuit(m, 0.000, 0.070, RADIUS)
    drip(m, 0.064, RADIUS * 1.04, "Icing")
    for i, (r, a) in enumerate(((0.0, 0.0), (0.095, 0.3), (0.10, 1.6), (0.09, 2.8), (0.105, 4.0), (0.095, 5.2))):
        sprinkle(m, r * math.cos(a), r * math.sin(a), 0.090, i * 1.1, "Cream" if i % 2 else "Sprinkle")
    return upright(m, name, RADIUS, -0.11, 0.10)


def build_gold(name):
    """Triple stack under gold caramel, with a cherry on top."""
    m = Mesh(name, ["Biscuit", "Cream", "Caramel", "Cherry", "Stem"], seed=13)
    r = RADIUS * 0.96
    biscuit(m, -0.150, -0.092, r)
    filling(m, -0.092, -0.066, r * 0.95, "Cream")
    biscuit(m, -0.066, -0.008, r * 0.95)
    filling(m, -0.008, 0.018, r * 0.90, "Cream")
    biscuit(m, 0.018, 0.076, r * 0.90)
    drip(m, 0.070, r * 0.94, "Caramel")
    cherry(m, 0.090)
    return upright(m, name, r, -0.15, 0.17)


ASSETS = [
    Asset("SM_Pickup_Cookie", lambda: build_cookie("SM_Pickup_Cookie"), {"Cookie": K + "MI_Pickup_Dough", "Chip": K + "MI_Pickup_Chip"}),
    Asset("SM_Pickup_Silver", lambda: build_silver("SM_Pickup_Silver"),
          {"Biscuit": K + "MI_Pickup_Dough", "Cream": K + "MI_Pickup_Icing", "Icing": K + "MI_Pickup_Silver",
           "Sprinkle": K + "MI_Pickup_Sprinkle"}),
    Asset("SM_Pickup_Gold", lambda: build_gold("SM_Pickup_Gold"),
          {"Biscuit": K + "MI_Pickup_Dough", "Cream": K + "MI_Pickup_Cream", "Caramel": K + "MI_Pickup_Gold",
           "Cherry": K + "MI_Pickup_Gem", "Stem": K + "MI_Pickup_Chip"}),
]
