"""Build:
    "G:/Programs/Blender/blender.exe" --background --python Tools/blender/build_kit.py -- board_wayfinding
    blender --background --python Tools/blender/preview_kit.py -- board_wayfinding
and in editor Python: await import_kit("board_wayfinding") (Tools/kit_import.py; it reads EXTRA_COLOURS, NO_COLLISION).

Board wayfinding pieces for The Crater and Magma Foundry (docs/board-loop.md, Fork arrows and route glints):
  * SM_Board_ForkArrow   chunky low-poly arrow that stands on the board at a fork, 1.2 m long, 1.0 m wide at
                         the head, 0.26 m thick. Points along +X (X is not mirrored by the FBX Y flip). Origin at the
                         middle of its underside, so BP_BoardForkArrows can pitch it about its own centre.
                         Slots: Body (tinted per state by a dynamic instance's "Color"), Rim (dark basalt outline
                         band and underside, same family as the pucks' MI_Kit_MagmaBasaltDark), Spark (small
                         raised notch on the top face; glows on the optimal branch).
  * SM_Board_RouteGlint  0.16 x 0.16 x 0.26 m faceted crystal glint (elongated octahedron, 8 faces) for the route
                         trail; origin at its centre. One slot, Glint. Instanced (HISM) along the route, unlit
                         emissive material M_Board_RouteGlint (built in the editor, not here).
No collision on either piece.
"""
import math

from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"

ARROW_SLOTS = {"Body": K + "MI_Kit_BoardArrow", "Rim": K + "MI_Kit_MagmaBasaltDark", "Spark": K + "MI_Kit_BoardArrowSpark"}
GLINT_SLOTS = {"Glint": K + "MI_Kit_BoardArrowSpark"}
# New MI_Kit_* colours (kit_import reads this block as text): warm cream body, gold spark. Glow kept low (art direction).
# name -> (linear colour, variation, glow strength, roughness[, glow colour]), as Tools/kit_import.py expects.
EXTRA_COLOURS = {
    "BoardArrow": ((0.95, 0.90, 0.78), 0.06, 0.25, 0.8),
    "BoardArrowSpark": ((1.0, 0.70, 0.18), 0.0, 1.2, 0.6, (1.0, 0.62, 0.12)),
}
NO_COLLISION = ["SM_Board_ForkArrow", "SM_Board_RouteGlint"]

# TUNE (metres)
LENGTH = 1.20          # tail to tip
SHAFT_HALF = 0.20      # shaft half width
HEAD_HALF = 0.50       # head half width
HEAD_LEN = 0.55        # tip to the back corners of the head
RIM = 0.06             # dark outline band around the body, seen from above
RIM_H = 0.10           # rim plate height
BODY_H = 0.16          # body height above the rim plate
NOTCH = 0.07           # inset of the head's back corners (gives a chevron read at grazing angles)


def outline(grow=0.0):
    """Counter-clockwise arrow outline along +X, centred on x = 0. `grow` pushes every edge outward."""
    x0 = -LENGTH / 2 - grow
    x1 = LENGTH / 2 + grow * 1.6                      # the tip moves further: it is a sharp corner
    neck = x1 - HEAD_LEN - grow * 0.6
    s, h = SHAFT_HALF + grow, HEAD_HALF + grow
    return [(x0, -s), (neck + NOTCH, -s), (neck, -h), (x1, 0.0), (neck, h), (neck + NOTCH, s), (x0, s)]


def prism(m, pts, z0, z1, slot, side=None):
    bot = add_ring(m, [(x, y, z0) for x, y in pts])
    top = add_ring(m, [(x, y, z1) for x, y in pts])
    bridge(m, bot, top, side or slot)
    cap(m, top, slot, fill=True)
    cap(m, bot, slot, up=False, fill=True)
    return top


def build_arrow(name="SM_Board_ForkArrow"):
    m = Mesh(name, ["Body", "Rim", "Spark"], 91)
    prism(m, outline(RIM), 0.0, RIM_H, "Rim")
    # body: slightly bevelled by a second, smaller top ring (a few big facets, not many small ones)
    base = add_ring(m, [(x, y, RIM_H) for x, y in outline(0.0)])
    mid = add_ring(m, [(x, y, RIM_H + BODY_H * 0.7) for x, y in outline(0.0)])
    top = add_ring(m, [(x * 0.94, y * 0.86, RIM_H + BODY_H) for x, y in outline(0.0)])
    cap(m, base, "Body", up=False, fill=True)
    bridge(m, base, mid, "Body")
    bridge(m, mid, top, "Body")
    cap(m, top, "Body", fill=True)
    # spark notch: a small raised diamond on the head, 1 cm proud of the top face
    z = RIM_H + BODY_H + 0.012
    cx = LENGTH / 2 - HEAD_LEN * 0.55
    d = [(cx + 0.11, 0.0), (cx, 0.08), (cx - 0.11, 0.0), (cx, -0.08)]
    prism(m, d, RIM_H + BODY_H - 0.01, z, "Spark")
    return [m.finish()]


def build_glint(name="SM_Board_RouteGlint"):
    m = Mesh(name, ["Glint"], 92)
    w, h = 0.08, 0.13
    ring = add_ring(m, [(w, 0, 0), (0, w, 0), (-w, 0, 0), (0, -w, 0)])
    top, bot = m.bm.verts.new((0, 0, h)), m.bm.verts.new((0, 0, -h))
    for i in range(4):
        j = (i + 1) % 4
        m.face((ring[i], ring[j], top), "Glint")
        m.face((ring[j], ring[i], bot), "Glint")
    return [m.finish()]


ASSETS = [
    Asset("SM_Board_ForkArrow", build_arrow, ARROW_SLOTS),
    Asset("SM_Board_RouteGlint", build_glint, GLINT_SLOTS),
]
