"""Rock Paper Stampede: a giant school desk seen at ball scale (docs/minigames/rock-paper-stampede.md).

1 unit = 1 m, the player ball is 0.5 m. Sizes are X x Y x Z. FBX flips Y: a Blender +Y arrives as -Y in Unreal.
Meshes in COMPLEX collide with their visual mesh (complex as simple), so their heights are the playing heights.

Arena:
  * SM_Desk_Top          44 x 32 x 1.3    desk slab. Origin at the centre of the TOP: the playing surface is flat and
                                          closed at z = 0 (plank seams, butt joints and grain lines are flush strips
                                          in the WoodDark slot, not grooves). A rounded walnut lip 0.3 m high covers
                                          the outer 0.78 m; the slab is 1 m thick below. Planks run along X.
                                          COMPLEX.
  * SM_Desk_Leg          2.5 x 2.5 x 30   square leg hanging below its origin (origin at the centre of the TOP).
                                          No collision.
  * SM_Desk_BookRow      6 x 0.6 x 1.4    row of upright books (heights 1.05 to 1.4), fence of the small desk. Spines
                                          face Blender -Y (Unreal +Y), page edges the other way. Origin at the foot of
                                          the row's centre. No collision (invisible walls block).
  * SM_Desk_PencilPot    1.6 across, 2.4  twelve-sided tin (wall radius 0.78, rim 0.8) with six pencils and a ruler
                                          standing in it up to 4.5 m (all inside the rim).
                                          Origin at the foot centre. COMPLEX.
  * SM_Desk_Pencil       4 x 0.37 x 0.32  six-sided pencil lying on a flat along X, 0.32 across the flats (0.32 high,
                                          under the 0.45 step), sharpened tip at +X, pink eraser in a metal band
                                          at -X. Origin at the centre of its length, on the desk (z = 0). COMPLEX.
  * SM_Desk_Eraser       1.2 x 0.6 x 0.5  eraser with one top corner (+X, Blender -Y = Unreal +Y) worn to a slant.
                                          Origin at the foot centre. COMPLEX.
  * SM_Desk_Case         3 x 1 x 1        zip pencil case along X, pinched ends, zip and pull on top.
                                          Origin at the foot centre. COMPLEX.
  * SM_Desk_NoteRock / NotePaper / NoteScissors
                         3 x 3 x 0.02     sticky note, flat (the corner at +X, Blender +Y = Unreal -Y curls up to
                                          0.3 m), type glyph 1.8 m printed raised 8 mm in the Print slot. The glyph's
                                          top points +X and is not mirrored in Unreal seen from above.
                                          Origin at the centre of the bottom. No collision.
  * SM_Desk_Ruler        10 x 0.12 x 1.2  ruler standing on edge along X (scale X to the play area), tick marks on
                                          both faces from the top edge, red ends (0.4 m each). Origin at the centre
                                          of the LOWER edge. No collision.
  * SM_Desk_Clip         0.8 x 0.45 x 0.8 bulldog clip, 0.8 m along X, jaws up: the body hangs 0.3 m below the origin
                                          (it sits on the desk lip with the ruler's lower edge 0.6 above the desk),
                                          two wire handles rise 0.5 m either side of the ruler. Origin at the jaw
                                          (centre of the slot the ruler stands in). No collision.
  * SM_Desk_Lamp         7.9 x 4.3 x 12   desk lamp, head pointing +X and down, scenery outside the walls.
                                          Origin at the foot centre. No collision.
On the balls (no collision, made for the 0.25 m radius ball, origin at the BALL'S CENTRE, facing +X like the hats):
  * SM_Desk_CapRock      craggy stone helmet, a brow ridge at +X and three crags.
  * SM_Desk_CapPaper     folded paper hat: the triangle shows from the front and back (ridge across Y), folded brims.
  * SM_Desk_CapScissors  a metal band with a crest of open scissors standing across Y (seen from front and back).
  * SM_Desk_IconRock / IconPaper / IconScissors
                         glyph prisms 0.5 m tall standing in the XZ plane, 0.1 m thick along Y. Origin at the centre.

The three glyphs differ in silhouette (colour-blind players read the shape): rock is a wide lump of three facets,
paper is a tall sheet with a folded corner, scissors are an open V of two blades with ring handles.

Not built here (an existing mesh does the job): SM_Desk_Books -> SM_Giant_BookStack at scale 1.15.
"""
import math
import bmesh
from mathutils import Vector
from kit_lib import *
from magma import hull, blob, ccw, obox, arc_band

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


WOOD, WOOD_DARK, PAPER, COVER = mi("DeskWood"), mi("DeskWoodDark"), mi("DeskPaper"), mi("DeskCover")
POT_MI, PENCIL_MI, ERASER_MI = mi("DeskPot"), mi("DeskPencil"), mi("DeskEraser")
NOTE_MI, RULER_MI = mi("DeskNote"), mi("DeskRuler")
CHARCOAL, SILVER, RED = mi("BoardCharcoal"), mi("Silver"), mi("CandyRed")
TYPE = {"Rock": mi("DeskTypeRock"), "Paper": mi("DeskTypePaper"), "Scissors": mi("DeskTypeScissors")}

# New instances of M_Kit_Master (made by Tools/desk_import.py with the same values).
# (linear colour, variation, glow strength, roughness[, glow colour])
EXTRA_COLOURS = {
    "DeskWood": ((0.78, 0.58, 0.36), 0.12, 0.0, 1.0),
    "DeskWoodDark": ((0.36, 0.22, 0.12), 0.1, 0.0, 1.0),
    "DeskPaper": ((0.94, 0.92, 0.86), 0.1, 0.0, 1.0),
    "DeskCover": ((0.15, 0.4, 0.3), 0.1, 0.0, 1.0),
    "DeskPot": ((0.2, 0.55, 0.6), 0.1, 0.0, 0.6),
    "DeskPencil": ((1.0, 0.72, 0.08), 0.1, 0.0, 1.0),
    "DeskEraser": ((0.95, 0.5, 0.58), 0.1, 0.0, 1.0),
    "DeskNote": ((1.0, 0.95, 0.55), 0.1, 0.0, 1.0),
    "DeskRuler": ((0.92, 0.8, 0.5), 0.1, 0.0, 1.0),
    "DeskTypeRock": ((1.0, 0.5, 0.1), 0.1, 0.6, 1.0, (1.0, 0.5, 0.1)),
    "DeskTypePaper": ((0.25, 0.55, 1.0), 0.1, 0.6, 1.0, (0.25, 0.55, 1.0)),
    "DeskTypeScissors": ((0.6, 0.3, 0.9), 0.1, 0.6, 1.0, (0.6, 0.3, 0.9)),
}
VARIATION_SCALE = {"DeskWood": 600}

# TUNE
DESK_L, DESK_D, DESK_T = 44.0, 32.0, 1.0   # slab length (X), depth (Y), thickness below the top
LIP_H, LIP_W, LIP_R = 0.3, 0.78, 1.5       # lip height, width in from the edge, plan corner radius
PLANKS = 8                                 # planks across the depth
SEAM = 0.1                                 # width of a plank seam or butt joint (flush dark strip)
GRAIN_W, GRAIN_PER_PLANK = 0.06, 3         # flush grain lines
LEG_W, LEG_L = 2.5, 30.0
ROW_L, ROW_D, ROW_H = 6.0, 0.6, 1.4        # book row
POT_R, POT_H, POT_REACH = 0.8, 2.4, 4.5    # pot radius, height, top of the tallest thing in it
PENCIL_L, PENCIL_AF = 4.0, 0.32            # lying pencil: length, across the flats (= its height)
ERASER = (1.2, 0.6, 0.5)
CASE = (3.0, 1.0, 1.0)
NOTE, NOTE_T, NOTE_CURL = 3.0, 0.02, 0.3   # note side, thickness, lift of the curled corner
NOTE_GLYPH, PRINT_T = 1.8, 0.008           # printed glyph size and how far it stands proud
RULER_L, RULER_H, RULER_T, RULER_END = 10.0, 1.2, 0.12, 0.4
TICK = 0.25                                # ruler tick spacing (long tick every 4th)
CLIP_W, CLIP_BODY, CLIP_HANDLE = 0.8, 0.3, 0.5
LAMP_H = 12.0
BALL_R = 0.25
ICON_H, ICON_T = 0.5, 0.1

PENCIL_R = PENCIL_AF / 2 / math.cos(math.radians(30))      # hexagon corner radius


# ---- helpers -------------------------------------------------------------------------------------------------------
def frame(axis):
    a = Vector(axis).normalized()
    ref = Vector((0, 0, 1)) if abs(a.z) < 0.9 else Vector((0, 1, 0))
    u = ref.cross(a).normalized()
    return a, u, a.cross(u)


def stick(m, p0, axis, parts, n=6, rot=0.0):
    """A closed tube of n sides from p0 along axis. parts = [(distance, radius, slot of the band to the next ring)].
    With the axis along X and rot 0 a hexagon has flats up and down."""
    p0 = Vector(p0)
    a, u, v = frame(axis)
    loops = []
    for t, r, _ in parts:
        c = p0 + a * t
        loops.append(add_ring(m, [c + (u * math.cos(math.radians(rot) + 2 * math.pi * i / n)
                                       + v * math.sin(math.radians(rot) + 2 * math.pi * i / n)) * max(r, 0.004)
                                  for i in range(n)]))
    cap(m, loops[0], parts[0][2], up=False)
    for i in range(len(parts) - 1):
        bridge(m, loops[i], loops[i + 1], parts[i][2])
    cap(m, loops[-1], parts[-2][2] if len(parts) > 1 else parts[-1][2])
    return loops


def box(m, lo, hi, slot):
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    obox(m, c, (1, 0, 0), (0, 1, 0), [hi[i] - lo[i] for i in range(3)], slot)


def plates(m, polys, a, b, slot, to3d):
    """Extrude 2D outlines (u, v) between depths a and b; to3d(u, v, w) places the points."""
    for poly in polys:
        poly = ccw(poly)
        lo = add_ring(m, [to3d(u, v, a) for u, v in poly])
        hi = add_ring(m, [to3d(u, v, b) for u, v in poly])
        bridge(m, lo, hi, slot)
        cap(m, hi, slot, fill=True)
        cap(m, lo, slot, up=False, fill=True)


def pencil(m, p0, axis, length, eraser_end=True, rot=0.0):
    """A pencil from p0 along axis: (eraser, band,) yellow body, wood cone, lead point."""
    r = PENCIL_R
    parts = []
    t = 0.0
    if eraser_end:
        parts += [(0.0, r * 0.8, "Eraser"), (0.06, r * 0.9, "Eraser"), (0.26, r * 0.9, "Band"), (0.26, r, "Band"),
                  (0.5, r, "Pencil")]
        t = 0.5
    else:
        parts += [(0.0, r, "Pencil")]
    cone, lead = 0.5, 0.13
    parts += [(length - cone, r, "Wood"), (length - lead, r * lead / cone, "Lead"), (length, 0.0, "Lead")]
    stick(m, p0, axis, parts, n=6, rot=rot)


# ---- the three type glyphs (u right, v up, about a 1 m box) -----------------------------------------------------------
def _shrink(poly, d):
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    out = []
    for x, y in poly:
        ln = math.hypot(x - cx, y - cy)
        out.append((x - (x - cx) / ln * d, y - (y - cy) / ln * d))
    return out


def glyph_rock():
    """A wide lump with a flat foot, split into three facets by thin gaps."""
    p = [(-0.46, -0.38), (0.44, -0.38), (0.56, -0.02), (0.3, 0.34), (-0.08, 0.44), (-0.42, 0.22), (-0.56, -0.08)]
    c = (0.1, 0.0)
    return [_shrink(f, 0.035) for f in ([c, p[1], p[2], p[3]], [c, p[3], p[4], p[5]], [c, p[5], p[6], p[0], p[1]])]


def glyph_paper():
    """A tall sheet with its top-right corner folded down (the flap sits in a notch)."""
    sheet = [(-0.36, -0.48), (0.36, -0.48), (0.36, 0.12), (0.0, 0.12), (0.0, 0.48), (-0.36, 0.48)]
    flap = [(0.07, 0.19), (0.36, 0.19), (0.07, 0.48)]
    return [sheet, flap]


def glyph_scissors():
    """Open blades in a V over a pivot, two ring handles below."""
    out = []
    piv = Vector((0.0, -0.06))
    for s in (1, -1):
        tip = Vector((0.4 * s, 0.54))
        d = (tip - piv).normalized()
        n = Vector((-d.y, d.x))
        back = piv - d * 0.1
        mid = piv + (tip - piv) * 0.7
        w = 0.1
        wa, wb = (w, w * 0.3) if s == 1 else (w * 0.3, w)     # straight cutting edge on the inside of the V
        out.append([tuple(back - n * w), tuple(mid - n * wa), tuple(tip), tuple(mid + n * wb), tuple(back + n * w)])
        ring_c = Vector((-0.24 * s, -0.34))
        e = (ring_c - piv).normalized()
        en = Vector((-e.y, e.x))
        a, b = piv - e * 0.04, ring_c - e * 0.1
        out.append([tuple(a - en * 0.055), tuple(b - en * 0.055), tuple(b + en * 0.055), tuple(a + en * 0.055)])
        ang = math.degrees(math.atan2(-e.y, -e.x))          # gap faces the shank, which covers it
        out.append(arc_band(ring_c.x, ring_c.y, 0.06, 0.14, ang + 8, ang + 352, 9))
    return out


PIVOT_V = (0.48 - 0.06) / 1.02       # the scissors pivot, as a fraction of the glyph height from its foot
GLYPHS = {"Rock": glyph_rock, "Paper": glyph_paper, "Scissors": glyph_scissors}


def glyph(kind, size, tall=False):
    """Polygons centred on their bounding box; `size` is the box side (or the height when tall=True)."""
    polys = [ccw(p) for p in GLYPHS[kind]()]
    xs = [p[0] for poly in polys for p in poly]
    ys = [p[1] for poly in polys for p in poly]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = (max(ys) - min(ys)) if tall else max(max(xs) - min(xs), max(ys) - min(ys))
    s = size / span
    return [[((x - cx) * s, (y - cy) * s) for x, y in poly] for poly in polys]


# ---- arena -----------------------------------------------------------------------------------------------------------
def build_top():
    m = Mesh("SM_Desk_Top", ["Wood", "WoodDark"], seed=31)
    rnd = m.rnd
    o = Outline(DESK_L, DESK_D, r=LIP_R, seg=3, step=4.0)
    # one closed shell: hidden floor under the top, the rounded lip, the slab sides and underside
    prof = [(LIP_W, -0.05), (LIP_W - 0.06, LIP_H * 0.45), (LIP_W - 0.18, LIP_H * 0.87), (LIP_W - 0.36, LIP_H),
            (0.24, LIP_H * 0.87), (0.08, LIP_H * 0.4), (0.0, -0.1), (0.0, -DESK_T + 0.1), (0.1, -DESK_T)]
    rings = [add_ring(m, o.ring(inset=i, z=z)) for i, z in prof]
    cap(m, rings[0], "WoodDark")
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "WoodDark")
    cap(m, rings[-1], "WoodDark", up=False)

    # the playing surface: flush rectangles at z = 0, reaching a little way under the lip
    hx, hy = DESK_L / 2 - LIP_W + 0.08, DESK_D / 2 - LIP_W + 0.08

    def rect(x0, x1, y0, y1, slot):
        if x1 - x0 > 1e-4 and y1 - y0 > 1e-4:
            m.one_sided([(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)], slot, (0, 0, 1))

    roww = 2 * hy / PLANKS
    for r in range(PLANKS):
        y0, y1 = -hy + r * roww, -hy + (r + 1) * roww
        if r:
            rect(-hx, hx, y0, y0 + SEAM, "WoodDark")
            y0 += SEAM
        joints = [rnd.uniform(-hx + 5, -3), rnd.uniform(3, hx - 5)][:rnd.choice((1, 2, 2))]
        if len(joints) == 1 and r % 2:
            joints = [-joints[0]]
        gys = [y0 + (k + 1) * (y1 - y0) / (GRAIN_PER_PLANK + 1) + rnd.uniform(-0.3, 0.3)
               for k in range(GRAIN_PER_PLANK)]
        y = y0
        for gy in gys + [None]:
            top = y1 if gy is None else gy
            x = -hx
            for j in joints + [None]:
                xe = hx if j is None else j - SEAM / 2
                rect(x, xe, y, top, "Wood")
                if j is not None:
                    rect(xe, xe + SEAM, y, top, "WoodDark")
                    x = xe + SEAM
            if gy is None:
                break
            x, dark = -hx, False
            x_end = x + rnd.uniform(1.0, 5.0)
            while x < hx:
                xe = min(hx, x_end)
                rect(x, xe, gy, gy + GRAIN_W, "WoodDark" if dark else "Wood")
                x, dark = xe, not dark
                x_end = x + (rnd.uniform(2.5, 6.0) if dark else rnd.uniform(2.0, 5.0))
            y = gy + GRAIN_W
    return [m.finish()]


def build_leg():
    m = Mesh("SM_Desk_Leg", ["WoodDark"], seed=32)
    w = LEG_W / 2
    levels = [(w, 0.0), (w, -LEG_L * 0.12), (w * 0.86, -LEG_L * 0.16), (w * 0.7, -LEG_L + 0.6), (w * 0.8, -LEG_L + 0.3),
              (w * 0.8, -LEG_L)]
    rings = []
    for hw, z in levels:
        c = hw * 0.12
        rings.append(add_ring(m, [(hw, hw - c, z), (hw - c, hw, z), (-hw + c, hw, z), (-hw, hw - c, z),
                                  (-hw, -hw + c, z), (-hw + c, -hw, z), (hw - c, -hw, z), (hw, -hw + c, z)]))
    cap(m, rings[0], "WoodDark")
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "WoodDark")
    cap(m, rings[-1], "WoodDark", up=False)
    return [m.finish()]


def build_book_row():
    m = Mesh("SM_Desk_BookRow", ["Cover", "Pages", "Spine"], seed=33)
    rnd = m.rnd
    widths = [rnd.uniform(0.32, 0.62) for _ in range(13)]
    k = ROW_L / sum(widths)
    x = -ROW_L / 2
    tallest = rnd.randrange(len(widths))
    for i, w in enumerate(widths):
        w *= k
        x0, x1 = x, x + w
        x = x1
        h = ROW_H if i == tallest else rnd.uniform(1.05, ROW_H - 0.04)
        d = ROW_D if i % 3 == 0 else rnd.uniform(0.5, ROW_D)
        red = i % 4 == 2
        cover, band = ("Spine", "Cover") if red else ("Cover", "Spine")
        ys, yf, c = -ROW_D / 2, -ROW_D / 2 + d, 0.05
        gap = 0.012                                         # sliver between neighbours so each book reads
        a, b = x0 + gap, x1 - gap
        u = [(a, ys), (b, ys), (b, yf), (b - c, yf), (b - c, ys + c), (a + c, ys + c), (a + c, yf), (a, yf)]
        plates(m, [u], 0.0, h, cover, lambda px, py, pz: (px, py, pz))
        box(m, (a + c, ys + c, 0.03), (b - c, yf - 0.05, h - 0.05), "Pages")
        z = h * rnd.uniform(0.5, 0.72)
        box(m, (a + 0.02, ys - 0.015, z), (b - 0.02, ys + 0.02, z + rnd.uniform(0.12, 0.26)), band)
        if w > 0.48:
            box(m, (a + 0.02, ys - 0.015, 0.14), (b - 0.02, ys + 0.02, 0.2), band)
    return [m.finish()]


def build_pencil_pot():
    m = Mesh("SM_Desk_PencilPot", ["Pot", "Pencil", "Lead", "Wood"], seed=34)
    rnd = m.rnd
    n, wall = 12, POT_R - 0.02
    levels = [(wall - 0.05, 0.0, "Pot"), (wall, 0.06, "Pot"), (wall, POT_H - 0.16, "Pot"),
              (POT_R, POT_H - 0.13, "Pot"), (POT_R, POT_H, "Pot"), (wall - 0.07, POT_H, "Pot"),
              (wall - 0.07, POT_H - 0.3, "Lead")]
    loops = [add_ring(m, poly_ring(n, r, r, z, rot=15)) for r, z, _ in levels]
    cap(m, loops[0], "Pot", up=False)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    cap(m, loops[-1], "Lead")                                # the dark inside
    # six pencils, points up, leaning out a little
    for i in range(6):
        a = math.radians(60 * i + 20 + rnd.uniform(-8, 8))
        lean = math.radians(rnd.uniform(4, 8))
        axis = (math.sin(lean) * math.cos(a), math.sin(lean) * math.sin(a), math.cos(lean))
        foot = (0.2 * math.cos(a), 0.2 * math.sin(a), 0.5)
        top = rnd.uniform(3.5, 4.3)
        pencil(m, foot, axis, (top - foot[2]) / axis[2], eraser_end=False, rot=rnd.uniform(0, 60))
    # the ruler: the tallest thing, to exactly POT_REACH
    lean = math.radians(5)
    zd = Vector((-math.sin(lean), 0.0, math.cos(lean)))
    ln = (POT_REACH - 0.5 - 0.012) / zd.z                    # 0.012: the tilted top edge's rise
    c = Vector((0.02, 0.0, 0.5)) + zd * ln / 2
    obox(m, c, (0.25, 1.0, 0.0), zd.cross(Vector((0.25, 1.0, 0.0))), (0.62, 0.09, ln), "Wood")
    return [m.finish()]


def build_pencil():
    m = Mesh("SM_Desk_Pencil", ["Pencil", "Wood", "Lead", "Eraser", "Band"], seed=35)
    pencil(m, (-PENCIL_L / 2, 0.0, PENCIL_AF / 2), (1, 0, 0), PENCIL_L)
    return [m.finish()]


def build_eraser():
    m = Mesh("SM_Desk_Eraser", ["Eraser"], seed=36)
    hx, hy, h = ERASER[0] / 2, ERASER[1] / 2, ERASER[2]
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for top in (False, True):
                worn = top and sx == 1 and sy == -1
                cx, cy, cz = (0.42, 0.24, 0.2) if worn else (0.05, 0.05, 0.05)
                z, zi = (h, h - cz) if top else (0.0, cz)
                pts += [(sx * (hx - cx), sy * hy, z), (sx * hx, sy * (hy - cy), z), (sx * hx, sy * hy, zi)]
    hull(m, pts, "Eraser")
    return [m.finish()]


def build_case():
    m = Mesh("SM_Desk_Case", ["Case", "Band"], seed=37)
    hl, hw, h = CASE[0] / 2, CASE[1] / 2, CASE[2]
    top = h - 0.04                                          # the zip and its pull make up the rest

    def sect(x, a, z0, z1, c):
        return [(x, a, z0 + c), (x, a, z1 - c), (x, a - c, z1), (x, -(a - c), z1), (x, -a, z1 - c), (x, -a, z0 + c),
                (x, -(a - c), z0), (x, a - c, z0)]

    secs = [(-hl, 0.06, 0.14, top - 0.12, 0.03), (-hl + 0.22, hw * 0.8, 0.02, top - 0.02, 0.14),
            (-hl + 0.65, hw, 0.0, top, 0.24), (hl - 0.65, hw, 0.0, top, 0.24),
            (hl - 0.22, hw * 0.8, 0.02, top - 0.02, 0.14), (hl, 0.06, 0.14, top - 0.12, 0.03)]
    rings = [add_ring(m, sect(*s)) for s in secs]
    cap(m, rings[0], "Case", up=False)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Case")
    cap(m, rings[-1], "Case")
    box(m, (-hl + 0.6, -0.05, top - 0.02), (hl - 0.6, 0.05, h - 0.015), "Band")           # zip
    box(m, (hl - 0.95, -0.09, top - 0.02), (hl - 0.7, 0.09, h), "Band")                   # slider
    return [m.finish()]


def note(kind):
    name = "SM_Desk_Note" + kind

    def build():
        m = Mesh(name, ["Note", "Print"], seed=38)
        n, half = 6, NOTE / 2

        def lift(x, y):
            d = math.hypot(half - x, half - y)                # the +X +Y corner curls
            t = max(0.0, 1.0 - d / 1.1)
            return NOTE_CURL * t * t, 0.18 * t * t

        def pt(i, j, z):
            x, y = -half + NOTE * i / n, -half + NOTE * j / n
            up, pull = lift(x, y)
            return (x - pull, y - pull, z + up)

        top = [[m.bm.verts.new(pt(i, j, NOTE_T)) for j in range(n + 1)] for i in range(n + 1)]
        bot = [[m.bm.verts.new(pt(i, j, 0.0)) for j in range(n + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(n):
                q = (top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])
                if i >= n - 3 and j >= n - 3:                 # bent part: split along the fold
                    m.face((q[0], q[1], q[3]), "Note")
                    m.face((q[1], q[2], q[3]), "Note")
                    m.face((bot[i][j], bot[i][j + 1], bot[i + 1][j]), "Note")
                    m.face((bot[i + 1][j], bot[i][j + 1], bot[i + 1][j + 1]), "Note")
                else:
                    m.face(q, "Note")
                    m.face((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]), "Note")
        for k in range(n):
            m.face((bot[k][0], bot[k + 1][0], top[k + 1][0], top[k][0]), "Note")
            m.face((bot[k + 1][n], bot[k][n], top[k][n], top[k + 1][n]), "Note")
            m.face((bot[0][k + 1], bot[0][k], top[0][k], top[0][k + 1]), "Note")
            m.face((bot[n][k], bot[n][k + 1], top[n][k + 1], top[n][k]), "Note")
        # glyph: top toward +X, u (right) toward Blender -Y so it is not mirrored in Unreal
        plates(m, glyph(kind, NOTE_GLYPH), NOTE_T - 0.004, NOTE_T + PRINT_T, "Print",
               lambda u, v, w: (v - 0.1, -u - 0.1, w))
        return [m.finish()]

    return Asset(name, build, {"Note": NOTE_MI, "Print": TYPE[kind]})



def build_ruler():
    m = Mesh("SM_Desk_Ruler", ["Ruler", "Marks", "Ends"], seed=39)
    hl, ht, h, c = RULER_L / 2, RULER_T / 2, RULER_H, 0.03

    def sect(x):
        return [(x, -ht, 0.0), (x, ht, 0.0), (x, ht, h - c), (x, ht - c, h), (x, -ht + c, h), (x, -ht, h - c)]

    xs = [-hl, -hl + RULER_END, hl - RULER_END, hl]
    rings = [add_ring(m, sect(x)) for x in xs]
    cap(m, rings[0], "Ends", up=False)
    for i, slot in enumerate(("Ends", "Ruler", "Ends")):
        bridge(m, rings[i], rings[i + 1], slot)
    cap(m, rings[-1], "Ends")
    span = hl - RULER_END - 0.25
    count = int(round(2 * span / TICK))
    for i in range(count + 1):
        x = -span + i * TICK
        ln = 0.5 if i % 4 == 0 else (0.34 if i % 2 == 0 else 0.22)
        w = 0.035 if i % 4 == 0 else 0.025
        z0, z1 = h - c - 0.03 - ln, h - c - 0.03
        for s in (1, -1):
            y = s * (ht + 0.004)
            m.one_sided([(x - w, y, z0), (x + w, y, z0), (x + w, y, z1), (x - w, y, z1)], "Marks", (0, s, 0))
    return [m.finish()]


def build_clip():
    m = Mesh("SM_Desk_Clip", ["Band", "Clip"], seed=40)
    hw, hb, slot_y, spine_y = CLIP_W / 2, CLIP_BODY, RULER_T / 2 + 0.01, 0.22
    for s in (1, -1):                                        # two jaws, so the ruler's slot is open between them
        hull(m, [(x, y, z) for x in (-hw, hw) for y, z in ((s * slot_y, 0.0), (s * (slot_y + 0.05), 0.0),
                                                           (s * spine_y, -hb + 0.06), (s * spine_y, -hb),
                                                           (s * slot_y, -hb))], "Clip")
    box(m, (-hw, -slot_y - 0.001, -hb), (hw, slot_y + 0.001, -hb + 0.08), "Clip")          # spine
    t = 0.055
    for s in (1, -1):                                        # wire handles rising either side of the ruler
        foot_y, top_y, top_z = s * (slot_y + 0.06), s * 0.2, CLIP_HANDLE
        for x in (-hw * 0.62, hw * 0.62):
            a, b = Vector((x, foot_y, -0.04)), Vector((x * 0.8, top_y, top_z - t / 2))
            stick(m, a, b - a, [(0.0, t * 0.7, "Band"), ((b - a).length, t * 0.7, "Band")], n=4, rot=45)
        stick(m, (-hw * 0.5 - t / 2, top_y, top_z - t / 2), (1, 0, 0), [(0.0, t * 0.7, "Band"),
                                                                         (hw + t, t * 0.7, "Band")], n=4, rot=45)
    return [m.finish()]


def build_lamp():
    m = Mesh("SM_Desk_Lamp", ["Lamp", "Bulb"], seed=41)
    stick(m, (0, 0, 0), (0, 0, 1), [(0.0, 2.1, "Lamp"), (0.3, 2.1, "Lamp"), (0.62, 1.5, "Lamp"), (0.62, 1.5, "Lamp")],
          n=12)
    elbow, head = Vector((-1.7, 0.0, 6.6)), Vector((2.3, 0.0, 10.9))
    foot = Vector((-0.4, 0.0, 0.5))
    for a, b in ((foot, elbow), (elbow, head)):
        stick(m, a, b - a, [(0.0, 0.27, "Lamp"), ((b - a).length, 0.27, "Lamp")], n=6)
    for p, r in ((foot + Vector((0, 0, 0.25)), 0.55), (elbow, 0.5), (head, 0.5)):        # knuckles across Y
        stick(m, p - Vector((0, 0.42, 0)), (0, 1, 0), [(0.0, r * 0.8, "Lamp"), (0.1, r, "Lamp"), (0.74, r, "Lamp"),
                                                         (0.84, r * 0.8, "Lamp")], n=8)
    d = Vector((0.62, 0.0, -0.78)).normalized()              # the shade points forward and down
    back = head - d * 0.75
    stick(m, back, d, [(0.0, 0.35, "Lamp"), (0.3, 0.7, "Lamp"), (1.1, 0.95, "Lamp"), (3.3, 2.1, "Lamp"),
                       (3.38, 2.1, "Bulb"), (3.38, 1.9, "Bulb")], n=10)
    hull(m, blob(m.rnd, tuple(back + d * 3.3), (0.75, 0.75, 0.75), n=14, rough=0.0), "Bulb")
    ob = m.finish()
    top = max(v.co.z for v in ob.data.vertices)
    for v in ob.data.vertices:                               # exactly LAMP_H tall
        v.co *= LAMP_H / top
    return [ob]


# ---- on the balls ----------------------------------------------------------------------------------------------------
def build_cap_rock():
    m = Mesh("SM_Desk_CapRock", ["Type"], seed=42)
    rnd = m.rnd
    hull(m, blob(rnd, (0.0, 0.0, 0.07), (0.3, 0.3, 0.27), n=22, rough=0.08, zmin=0.04), "Type")
    hull(m, blob(rnd, (0.25, 0.0, 0.16), (0.08, 0.2, 0.07), n=10, rough=0.15), "Type")             # brow
    for x, y, z, r in ((0.0, 0.11, 0.33, 0.12), (-0.11, -0.08, 0.31, 0.1), (0.1, -0.1, 0.3, 0.085)):   # crags
        hull(m, blob(rnd, (x, y, z), (r, r, r * 0.9), n=9, rough=0.3), "Type")
    return [m.finish()]


def build_cap_paper():
    m = Mesh("SM_Desk_CapPaper", ["Type"], seed=43)
    z0, z1, bx, by = 0.15, 0.62, 0.215, 0.36
    hull(m, [(sx * bx, sy * by, z0) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, -0.02, z1), (0.0, 0.02, z1)], "Type")

    def face_x(z):
        return bx * (z1 - z) / (z1 - z0)

    def face_y(z):
        return by * (z1 - z) / (z1 - z0)

    for s in (1, -1):                                        # folded brims front and back
        za, zb = z0 - 0.02, z0 + 0.12
        pts = []
        for z, grow in ((za, 0.035), (zb, 0.03)):
            for y in (-face_y(z) - 0.03, face_y(z) + 0.03):
                pts += [(s * (face_x(z) + 0.045), y, z), (s * (face_x(z) - 0.02), y, z)]
        hull(m, pts, "Type")
    return [m.finish()]


def build_cap_scissors():
    m = Mesh("SM_Desk_CapScissors", ["Type", "Band"], seed=44)
    stick(m, (0, 0, 0.15), (0, 0, 1), [(0.0, 0.212, "Band"), (0.04, 0.205, "Band"), (0.075, 0.17, "Band"),
                                       (0.1, 0.09, "Band"), (0.1, 0.09, "Band")], n=10)
    size = 0.5
    polys = glyph("Scissors", size, tall=True)
    plates(m, polys, -0.025, 0.025, "Type", lambda u, v, w: (w, -u, v + 0.225 + size / 2))
    stick(m, (-0.04, 0.0, 0.225 + size * PIVOT_V), (1, 0, 0), [(0.0, 0.03, "Band"), (0.08, 0.03, "Band")], n=6)   # pivot
    return [m.finish()]


def icon(kind):
    name = "SM_Desk_Icon" + kind

    def build():
        m = Mesh(name, ["Type"], seed=45)
        plates(m, glyph(kind, ICON_H, tall=True), -ICON_T / 2, ICON_T / 2, "Type", lambda u, v, w: (u, w, v))
        return [m.finish()]

    return Asset(name, build, {"Type": TYPE[kind]})


PENCIL_SLOTS = {"Pencil": PENCIL_MI, "Wood": WOOD, "Lead": CHARCOAL, "Eraser": ERASER_MI, "Band": SILVER}

ASSETS = [
    Asset("SM_Desk_Top", build_top, {"Wood": WOOD, "WoodDark": WOOD_DARK}),
    Asset("SM_Desk_Leg", build_leg, {"WoodDark": WOOD_DARK}),
    Asset("SM_Desk_BookRow", build_book_row, {"Cover": COVER, "Pages": PAPER, "Spine": RED}),
    Asset("SM_Desk_PencilPot", build_pencil_pot, {"Pot": POT_MI, "Pencil": PENCIL_MI, "Lead": CHARCOAL, "Wood": WOOD}),
    Asset("SM_Desk_Pencil", build_pencil, PENCIL_SLOTS),
    Asset("SM_Desk_Eraser", build_eraser, {"Eraser": ERASER_MI}),
    Asset("SM_Desk_Case", build_case, {"Case": mi("Cloth"), "Band": SILVER}),
    note("Rock"), note("Paper"), note("Scissors"),
    Asset("SM_Desk_Ruler", build_ruler, {"Ruler": RULER_MI, "Marks": CHARCOAL, "Ends": RED}),
    Asset("SM_Desk_Clip", build_clip, {"Band": SILVER, "Clip": CHARCOAL}),
    Asset("SM_Desk_Lamp", build_lamp, {"Lamp": mi("ChinaBlue"), "Bulb": mi("Sun")}),
    Asset("SM_Desk_CapRock", build_cap_rock, {"Type": TYPE["Rock"]}),
    Asset("SM_Desk_CapPaper", build_cap_paper, {"Type": TYPE["Paper"]}),
    Asset("SM_Desk_CapScissors", build_cap_scissors, {"Type": TYPE["Scissors"], "Band": SILVER}),
    icon("Rock"), icon("Paper"), icon("Scissors"),
]

# Balls touch these: they collide with their visual mesh (complex as simple).
COMPLEX = ["SM_Desk_Top", "SM_Desk_PencilPot", "SM_Desk_Pencil", "SM_Desk_Eraser", "SM_Desk_Case"]
# Scenery, markers and cosmetics (the book row and desk edge are blocked by invisible walls).
NO_COLLISION = ["SM_Desk_Leg", "SM_Desk_BookRow", "SM_Desk_NoteRock", "SM_Desk_NotePaper", "SM_Desk_NoteScissors",
                "SM_Desk_Ruler", "SM_Desk_Clip", "SM_Desk_Lamp", "SM_Desk_CapRock", "SM_Desk_CapPaper",
                "SM_Desk_CapScissors", "SM_Desk_IconRock", "SM_Desk_IconPaper", "SM_Desk_IconScissors"]
