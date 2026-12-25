"""Mole in One: the putter and the tees (docs/minigames/mole-in-one.md, "Putting"). 25 December 2026.

Sizes in metres, front faces +X (the way the putt goes). FBX flips Y: a Blender +Y arrives as -Y in Unreal.
All NO_COLLISION: nothing here touches a ball. A module of its own so building it leaves the garden's FBX files alone.

  * SM_Garden_Putter    grip, shaft and mallet head. Origin: the TOP OF THE GRIP, the pivot it swings about. The shaft
                        runs down local -Z for PUTTER_L; the head's middle is at the shaft's end. The game leans the
                        whole club PUTTER_LEAN degrees to the golfer's side (Unreal: roll -PUTTER_LEAN, grip toward -Y,
                        left of the line), so the head is built turned back by that much and lies level when it hangs.
                        Slots: Grip, Shaft, Head, Face.
  * SM_Garden_TeePeg    0.17 across, TEE_H (0.2) high, the ball sits in its cup. Origin: ground centre. Slots: Peg, Band.
  * SM_Garden_TeeMat    1.5 x 1.3 mown patch 1.2 cm thick with a marker ball each side. Origin: ground centre.
                        Slots: Mat, Marker, Line.
BP_MO_Ball holds the same numbers as TeeLift (20) and PutterLen, PutterLean: change both together.
"""
from mathutils import Matrix
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


EXTRA_COLOURS = {}
COMPLEX = []
NO_COLLISION = ["SM_Garden_Putter", "SM_Garden_TeePeg", "SM_Garden_TeeMat"]

PUTTER_L = 1.15
PUTTER_LEAN = 36.0
TEE_H = 0.2


def tube(m, levels, slot, n=6):
    """Closed stack of n-gon rings: (radius, z), top first or bottom first."""
    rings = [add_ring(m, poly_ring(n, r, r, z, rot=30)) for r, z in levels]
    m.face(rings[0], slot)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, slot)
    m.face(rings[-1][::-1], slot)


def build_putter():
    m = Mesh("SM_Garden_Putter", ["Grip", "Shaft", "Head", "Face"], seed=201)
    tube(m, [(0.03, 0.03), (0.042, 0.0), (0.036, -0.14), (0.03, -0.3), (0.022, -0.32)], "Grip")
    tube(m, [(0.017, -0.31), (0.015, -PUTTER_L + 0.02)], "Shaft")
    tube(m, [(0.028, -PUTTER_L + 0.13), (0.032, -PUTTER_L + 0.02)], "Head")
    old = set(m.bm.verts)
    # level frame, the head's middle at 0: a chunky mallet, pale striking face to +X, a sight line along the top
    chamfer_box(m, (-0.045, 0, 0), (0.13, 0.36, 0.13), 0.025, "Head")
    chamfer_box(m, (0.03, 0, 0), (0.035, 0.38, 0.15), 0.01, "Face")
    chamfer_box(m, (-0.05, 0, 0.066), (0.1, 0.03, 0.014), 0.004, "Face")
    turn = Matrix.Translation((0, 0, -PUTTER_L)) @ Matrix.Rotation(math.radians(PUTTER_LEAN), 4, "X")
    for v in m.bm.verts:
        if v not in old:
            v.co = turn @ v.co
    return [m.finish()]


def build_peg():
    m = Mesh("SM_Garden_TeePeg", ["Peg", "Band"], seed=202)
    n = 8
    rings = [add_ring(m, poly_ring(n, r, r, z)) for r, z in
             ((0.012, -0.03), (0.028, 0.03), (0.03, 0.075), (0.031, 0.105), (0.036, 0.13), (0.075, 0.185), (0.088, 0.215),
              (0.07, 0.212), (0.02, 0.19))]
    m.face(rings[0], "Peg")
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        bridge(m, a, b, "Band" if i == 2 else "Peg")
    m.face(rings[-1][::-1], "Peg")
    return [m.finish()]


def build_mat():
    m = Mesh("SM_Garden_TeeMat", ["Mat", "Marker", "Line"], seed=203)
    hx, hy, c = 0.75, 0.65, 0.18
    out = [(hx, -hy + c), (hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c), (-hx + c, -hy), (hx - c, -hy)]
    low = add_ring(m, [(x, y, -0.02) for x, y in out])
    top = add_ring(m, [(x * 0.985, y * 0.985, 0.012) for x, y in out])
    bridge(m, low, top, "Mat")
    m.face(top[::-1], "Mat")
    m.face(low, "Mat")
    chamfer_box(m, (0.42, 0, 0.012), (0.035, 0.86, 0.008), 0.002, "Line")
    for s in (1, -1):
        r, y = 0.085, 0.52 * s
        lv = [(0.045, 0.0), (0.078, 0.035), (0.085, 0.075), (0.062, 0.125), (0.025, 0.15)]
        rings = [add_ring(m, [(x + 0.42, yy + y, z) for x, yy, z in poly_ring(7, q, q, zz, rot=10 * k)])
                 for k, (q, zz) in enumerate(lv) for z in [zz]]
        m.face(rings[0], "Marker")
        for a, b in zip(rings, rings[1:]):
            bridge(m, a, b, "Marker")
        m.face(rings[-1][::-1], "Marker")
    return [m.finish()]


ASSETS = [
    Asset("SM_Garden_Putter", build_putter, {"Grip": mi("PropBlack"), "Shaft": mi("Silver"), "Head": mi("CandyRed"),
                                             "Face": mi("Cream")}),
    Asset("SM_Garden_TeePeg", build_peg, {"Peg": mi("Cream"), "Band": mi("CandyRed")}),
    Asset("SM_Garden_TeeMat", build_mat, {"Mat": mi("PropLeafMid"), "Marker": mi("CandyRed"), "Line": mi("Cream")}),
]
