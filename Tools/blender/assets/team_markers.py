"""Team rings that lie under a ball (25 December 2026): shared by every team game. docs/minigames/shunt.md, "The ring under each ball".

Flat closed shapes, 3 cm thick, origin at the middle of the underside, no collision. A dark plate (Edge) with the coloured shape
(Fill) standing on it. The hole always clears a 0.5 m ball. The shapes are told apart by outline alone: the ring keeps a fixed
turn in the world, so nothing may depend on how it is turned (a square turned 45 degrees is a diamond) or on its proportions
(the follow camera squashes it to a third). So each has a different number of points or pieces:

  * SM_Team_Ring     0.90 across  one plain ring
  * SM_Team_Spikes   1.16         ring with six points
  * SM_Team_Square   0.90 (1.27 corner to corner)  straight sides, four square corners
  * SM_Team_Dashes   0.96         eight separate dashes
  * SM_Team_Diamond  1.40         four long points with hollow sides
  * SM_Team_Double   1.10         two rings with floor showing between
"""
from math import cos, sin, pi
from kit_lib import Asset, Mesh, add_ring, bridge
from props_palette import mi

EXTRA_COLOURS = {
    "TeamMarker": ((1.0, 1.0, 1.0), 0.0, 0.6, 1.0),
    "TeamEdge": ((0.08, 0.05, 0.14), 0.0, 0.0, 1.0),
}
NO_COLLISION = ["SM_Team_Ring", "SM_Team_Spikes", "SM_Team_Square", "SM_Team_Dashes", "SM_Team_Diamond", "SM_Team_Double"]
INK, LOW, HIGH = .025, .02, .03                             # TUNE: dark edge, plate top, colour top
SLOTS = {"Fill": mi("TeamMarker"), "Edge": mi("TeamEdge")}


def polar(r, t):
    return cos(t) * r, sin(t) * r


def offset(pts, d):
    """Move a closed outline (counter-clockwise) outward by d, keeping its corners."""
    out, n = [], len(pts)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        n1, n2 = (by - ay, ax - bx), (cy - by, bx - cx)
        l1, l2 = (n1[0]**2 + n1[1]**2)**.5, (n2[0]**2 + n2[1]**2)**.5
        n1, n2 = (n1[0] / l1, n1[1] / l1), (n2[0] / l2, n2[1] / l2)
        k = d / max(.35, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((bx + (n1[0] + n2[0]) * k, by + (n1[1] + n2[1]) * k))
    return out


def frame(m, outer, inner):
    """Band between two outlines with the same number of points."""
    for slot, a, b, lo, hi in (("Edge", offset(outer, INK), offset(inner, -INK), 0, LOW), ("Fill", outer, inner, LOW - .004, HIGH)):
        A, B, C, D = (add_ring(m, [(x, y, z) for x, y in pts]) for pts, z in ((a, lo), (a, hi), (b, hi), (b, lo)))
        for p, q in ((A, B), (B, C), (C, D), (D, A)):
            bridge(m, p, q, slot)


def patch(m, pts):
    for slot, p, lo, hi in (("Edge", offset(pts, INK), 0, LOW), ("Fill", pts, LOW - .004, HIGH)):
        a, b = (add_ring(m, [(x, y, z) for x, y in p]) for z in (lo, hi))
        bridge(m, a, b, slot)
        m.face(a[::-1], slot)
        m.face(b, slot)


def circle(r, n=36):
    return [polar(r, 2 * pi * i / n) for i in range(n)]


def ring(m):
    frame(m, circle(.425), circle(.335))


def spikes(m):
    n, out = 36, []
    for i in range(n):                                      # every sixth point is a tip, its neighbours the feet
        k = i % 6
        out.append(polar({0: .55, 1: .40, 5: .40}.get(k, .385), 2 * pi * i / n))
    frame(m, out, circle(.31))


def square(m):
    q = lambda h: [(h, -h), (h, h), (-h, h), (-h, -h)]
    frame(m, q(.425), q(.325))


def dashes(m):
    for k in range(8):
        a, w = 2 * pi * k / 8, .25
        t = [a - w + 2 * w * j / 3 for j in range(4)]
        patch(m, [polar(.455, x) for x in t] + [polar(.33, x) for x in t[::-1]])


def diamond(m):
    out = [p for k in range(4) for p in (polar(.66, pi / 2 * k), polar(.41, pi / 2 * k + pi / 7), polar(.37, pi / 2 * k + pi / 4), polar(.41, pi / 2 * k + pi / 2 - pi / 7))]
    frame(m, out, [polar(.29, a) for k in range(4) for a in (pi / 2 * k, pi / 2 * k + pi / 7, pi / 2 * k + pi / 4, pi / 2 * k + pi / 2 - pi / 7)])


def double(m):
    frame(m, circle(.525), circle(.455))
    frame(m, circle(.355), circle(.285))


def asset(name, draw):
    def build():
        m = Mesh(name, list(SLOTS))
        draw(m)
        return [m.finish()]
    return Asset(name, build, dict(SLOTS))


ASSETS = [asset("SM_Team_" + k, f) for k, f in (("Ring", ring), ("Spikes", spikes), ("Square", square), ("Dashes", dashes), ("Diamond", diamond), ("Double", double))]
