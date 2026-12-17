"""The customise pedestal: a low-poly white column the ball stands on while the player dresses it up
(BP_CustomiseStage.Plinth). Richard's reference (17 December 2026) was a classical column stand: round slab on
top, a banded capital, a fluted shaft and a stepped round base. 1 unit = 1 m.

Origin = centre of the top face (z = 0), where the ball's underside touches; the column hangs below.
Slots: Stone (the column), Trim (the capital's band and the base's rings, a shade darker so the shape reads).
TUNE values are at the top.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
SIDES = 16          # TUNE: facets round the slabs and rings
FLUTES = 12         # TUNE: grooves round the shaft
SHAFT_R = 0.205     # TUNE: shaft radius at the top (it swells a little lower down)
FLUTE_D = 0.022     # TUNE: groove depth
TOP_Y, BASE_Y = -0.19, -0.62   # shaft top and bottom (m)


def _rings(m, prof, n, rot):
    return [(add_ring(m, poly_ring(n, r, r, z, rot)), slot) for r, z, slot in prof]


def _loft(m, rings):
    for k in range(len(rings) - 1):
        bridge(m, rings[k][0], rings[k + 1][0], rings[k + 1][1])


def _fluted(z, r):
    """A star ring: a ridge, then a groove, FLUTES times. Flat shading turns each groove into a V."""
    pts = []
    for i in range(FLUTES * 2):
        a = math.pi * i / FLUTES
        rr = r if i % 2 == 0 else r - FLUTE_D
        pts.append((rr * math.cos(a), rr * math.sin(a), z))
    return pts


def build_pedestal(name="SM_Customise_Pedestal", seed=7):
    m = Mesh(name, ["Stone", "Trim"], seed)
    rot = 180.0 / SIDES
    # top slab and capital, top down: (radius, z, slot of the band ABOVE this ring)
    top = [
        (0.315, 0.000, None),
        (0.345, -0.022, "Stone"),   # chamfer
        (0.345, -0.062, "Stone"),   # slab side
        (0.320, -0.082, "Stone"),   # chamfer under
        (0.275, -0.090, "Stone"),
        (0.275, -0.100, "Trim"),    # the band (the reference's key pattern)
        (0.275, -0.148, "Trim"),
        (0.255, -0.160, "Stone"),   # echinus curving in to the neck
        (0.232, -0.176, "Stone"),
        (SHAFT_R + 0.012, TOP_Y, "Stone"),
    ]
    rings = _rings(m, top, SIDES, rot)
    cap(m, rings[0][0], "Stone", up=True)
    _loft(m, rings)
    # the shaft: fluted, swelling slightly in the middle (entasis), joined to the plain rings by fans
    zs = [TOP_Y - 0.01, (TOP_Y + BASE_Y) / 2, BASE_Y + 0.01]
    rs = [SHAFT_R, SHAFT_R + 0.012, SHAFT_R + 0.008]
    shaft = [add_ring(m, _fluted(z, r)) for z, r in zip(zs, rs)]
    # neck ring (SIDES) to the first fluted ring (FLUTES*2): both are 16 or 24 points round; bridge by angle
    _join(m, rings[-1][0], shaft[0], "Stone")
    for k in range(len(shaft) - 1):
        bridge(m, shaft[k], shaft[k + 1], "Stone")
    base = [
        (SHAFT_R + 0.014, BASE_Y, None),
        (0.255, -0.640, "Stone"),
        (0.270, -0.655, "Trim"),    # upper torus
        (0.255, -0.672, "Trim"),
        (0.270, -0.684, "Stone"),
        (0.300, -0.700, "Trim"),    # lower, bigger torus
        (0.312, -0.722, "Trim"),
        (0.300, -0.742, "Trim"),
        (0.350, -0.750, "Stone"),   # square-ish plinth slab, round here
        (0.360, -0.762, "Stone"),
        (0.360, -0.820, "Stone"),
        (0.345, -0.835, "Stone"),
    ]
    brings = _rings(m, base, SIDES, rot)
    _join(m, shaft[-1], brings[0][0], "Stone")
    _loft(m, brings)
    cap(m, brings[-1][0], "Stone", up=False)
    ob = m.finish()
    col = collision_box(name, (0.7, 0.7, 0.835), (0, 0, -0.4175))
    return [ob, col]


def _join(m, a, b, slot):
    """Close the band between two rings with different point counts (both counter-clockwise, `a` above `b`):
    walk round both by angle, always stepping the ring whose next point comes first, one triangle a step."""
    def ang(v):
        return math.atan2(v.co.y, v.co.x) % (2 * math.pi)
    a = a[min(range(len(a)), key=lambda i: ang(a[i])):] + a[:min(range(len(a)), key=lambda i: ang(a[i]))]
    b = b[min(range(len(b)), key=lambda i: ang(b[i])):] + b[:min(range(len(b)), key=lambda i: ang(b[i]))]
    na, nb = len(a), len(b)

    def nxt(ring, i, n):
        return ang(ring[(i + 1) % n]) + (2 * math.pi if i + 1 >= n else 0.0)
    ia = ib = 0
    while ia < na or ib < nb:
        step_a = ib >= nb or (ia < na and nxt(a, ia, na) <= nxt(b, ib, nb))
        if step_a:
            m.face((a[ia % na], a[(ia + 1) % na], b[ib % nb]), slot)
            ia += 1
        else:
            m.face((a[ia % na], b[(ib + 1) % nb], b[ib % nb]), slot)
            ib += 1


ASSETS = [Asset("SM_Customise_Pedestal", build_pedestal, {"Stone": K + "MI_Kit_Sugar", "Trim": K + "MI_Kit_China"})]
