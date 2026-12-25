"""Gate Crashers' shape sorter (25 December 2026): the gate's two walls and one rim for each hole shape. Metres, all visual only.

The outlines come from Tools/gate_crashers_shapes.py, never from here. The walls are whole: the material M_GC_Gate cuts the
holes. A rim is drawn for a hole of size 1 m and lies along X from -0.39 to 0.39, so the Blueprint scales it sideways and up
only (1, size, size). Its inner face is the outline itself and lines the cut, so the hollow wall never shows.

  * SM_GC_ShapeWall      8 m wide, for up to six players. Origin at the deck, in the middle.
  * SM_GC_ShapeWallWide  12 m wide, for seven or more.
  * SM_GC_Rim_<Shape>    glowing lining and an iron band. Floor shapes: origin on the deck. Air shapes: in the middle.
"""
import os
import sys
from math import hypot
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import gate_crashers_shapes as G  # noqa: E402
from kit_lib import Asset, Mesh, chamfer_box  # noqa: E402
from props_castle import tube  # noqa: E402

GATE = "/Game/BallMania/Minigames/GateCrashers/MI_GC_"
ASSETS, NO_COLLISION = [], []


def add(key, slots, draw):
    name = "SM_GC_" + key
    NO_COLLISION.append(name)

    def build():
        m = Mesh(name, list(slots), seed=825)
        draw(m)
        return [m.finish()]
    ASSETS.append(Asset(name, build, {s: GATE + v for s, v in slots.items()}))


def wall(width):
    def draw(m):
        def box(slot, x, y, z, a, b, c, ch=None):
            chamfer_box(m, (x, y, z), (a, b, c), ch or min(.035, a * .18, b * .18, c * .18), slot)
        n = round(width / .5)
        for i in range(n):                                    # upright planks, no two neighbours equally thick
            box("Body", 0, -width / 2 + (i + .5) * .5, 2.5, (.5, .43, .47)[i * 5 % 3], .485, 4.96)
        box("Body", 0, 0, 2.5, .3, width - .02, 4.9)          # no daylight between the planks
        for z in (1.62, 3.72):                                # straps between the rolled and the jumped holes, and above both
            box("Iron", 0, 0, z, .57, width, .17)
            for i in range(n):
                for s in (-1, 1):
                    box("Iron", s * .3, -width / 2 + (i + .5) * .5, z, .06, .1, .1, .03)
        box("Trim", 0, 0, .1, .6, width, .2)
        box("Trim", 0, 0, 4.9, .62, width, .24)
        for s in (-1, 1):
            box("Iron", 0, s * (width / 2 - .1), 2.5, .6, .2, 4.8)
        for i in range(n):
            y = -width / 2 + (i + .5) * .5
            box("Iron", 0, y, 5.12, .15, .15, .3)
            tube(m, 4, [(.15, 5.25, "Iron"), (.005, 5.72, "Iron")], (0, y))
    return draw


def rim(name):
    pts = G.OUTLINES[name]
    floor = G.NAMES.index(name) < G.FLOORS
    if floor:                                                 # from the bottom right corner round to the bottom left one
        k = max(range(len(pts)), key=lambda i: (pts[i][1] == 0, pts[i][0]))
        pts = pts[k:] + pts[:k]

    def push(i, w):
        """The point i moved w outwards, square to both its sides (no more than 1.7 w at a sharp tip)."""
        def out(a, b):
            d = hypot(b[0] - a[0], b[1] - a[1])
            return (b[1] - a[1]) / d, (a[0] - b[0]) / d
        n = len(pts)
        p = pts[i]
        if floor and i in (0, n - 1):                         # its feet stay on the deck
            s = out(p, pts[1]) if i == 0 else out(pts[n - 2], p)
            return p[0] + (w / s[0] if abs(s[0]) > .5 else w), 0
        a, b = out(pts[i - 1], p), out(p, pts[(i + 1) % n])
        x, y = a[0] + b[0], a[1] + b[1]
        k = 2 / max(x * x + y * y, 1e-6)
        k = min(k, 1.7 / hypot(x, y))
        return p[0] + x * k * w, p[1] + y * k * w

    def draw(m):
        glow, band = G.GLOW, G.BAND
        side = [(0, .35, "Glow"), (.03, .39, "Glow"), (glow - .03, .39, "Glow"), (glow, .35, "Glow"), (glow, .325, "Iron"), (band - .03, .325, "Iron"), (band, .29, "Iron"), (band, .2, "Iron")]
        path = [(w, x, s) for w, x, s in side] + [(w, -x, s) for w, x, s in side[::-1]]
        rings = [[m.bm.verts.new((x, *push(i, w))) for w, x, _ in path] for i in range(len(pts))]
        k = len(path)
        slot = [path[j][2] if j < 3 or j >= k - 4 else "Iron" for j in range(k)]
        slot[-1] = "Glow"                                     # the lining
        n = len(pts)
        for i in range(n - 1 if floor else n):
            a, b = rings[i], rings[(i + 1) % n]
            for j in range(k):
                m.face((a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]), slot[j])
        if floor:
            m.face(rings[0], "Iron")
            m.face(rings[-1][::-1], "Iron")
        gone, step = 0, .52                                   # rivets round the band
        mid = [push(i, (glow + band) / 2) for i in range(n)] + ([] if floor else [push(0, (glow + band) / 2)])
        for (ay, az), (by, bz) in zip(mid, mid[1:]):
            d = hypot(by - ay, bz - az)
            t = step / 2 - gone
            while t < d:
                y, z = ay + (by - ay) * t / d, az + (bz - az) * t / d
                for s in (-1, 1):
                    chamfer_box(m, (s * .335, y, z), (.05, .075, .075), .02, "Iron")
                t += step
            gone = (d - (t - step)) - step / 2
            gone = max(-step / 2, gone)
    return draw


add("ShapeWall", dict(Body="Timber", Iron="Iron", Trim="Trim"), wall(8))
add("ShapeWallWide", dict(Body="Timber", Iron="Iron", Trim="Trim"), wall(12))
for _name in G.NAMES:
    add("Rim_" + _name, dict(Glow="RimFloor" if G.NAMES.index(_name) < G.FLOORS else "RimAir", Iron="Iron"), rim(_name))
