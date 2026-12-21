"""Magma Foundry: the first board (concept BoardConcepts/07-magma-foundry.jpg), a volcanic island climbed to a
golden temple. Layout, heights and lava shapes come from Tools/magma_layout.py, so the terrain and the spaces the
editor places always agree.

Board pieces (any board can use them):
  * SM_Board_Space_Blue / _Red / _Yellow / _Purple / _Green   2.2 m stone puck, coloured face, white icon
        (plus, minus, bolt, question mark, fork arrows). Origin at the centre of the top; icons read along +X.
  * SM_Board_StartPad     7 m checkered start square on a stone slab. Origin at the top centre.
  * SM_Board_Die          0.7 m white die with dark pips, origin at its centre. Faces (Blender axes): +X 1, +Y 2,
        +Z 3, -Z 4, -Y 5, -X 6, so opposite faces add up to 7. BP_BoardDie turns the rolled face to the camera.

Island (bespoke to this layout, origin at the world origin, placed at 0,0,0):
  * SM_Magma_Terrain      the whole island as one faceted height field; routes are flat ledges. Complex collision.
  * SM_Magma_Lava         lava lake, river to the sea and the fall from the summit, with cooled crust plates.
  * SM_Magma_Sea          faceted sea out to 350 m, lighter near the island.
  * SM_Magma_Foam         white surf round the coast.

Props (origin at the foot unless said):
  * SM_Magma_Temple       golden caldera temple, 12 m, steps toward +X, trophy plinth at its centre
  * SM_Magma_Trophy       gold cup on a stone plinth (1.9 m)
  * SM_Magma_Totem        tiki totem, glowing eyes (3.4 m)
  * SM_Magma_Crystal      glowing crystal cluster
  * SM_Magma_Gear_Large / _Small   stone cog standing upright in the XZ plane, origin at its centre
  * SM_Magma_Rock_A / _B / _C      round boulder, tall shard, flat slab (convex collision)
  * SM_Magma_Columns      cluster of basalt hexagonal columns
  * SM_Magma_SeaStack     rock pillar standing in the sea (origin at sea level)
  * SM_Magma_Vent         small cone with a glowing crater
  * SM_Magma_Tree         charred dead tree with ember cracks
  * SM_Magma_Fern / _Grass / _Shrub / _Pebbles   ground cover, no collision
  * SM_Magma_Brazier      stone fire bowl lighting the route
  * SM_Magma_Pillar       broken sandstone column (ruins)
  * SM_Magma_RopeBridge   10 m plank bridge along +Y, deck top at z 0, origin at its start
  * SM_Magma_StoneBridge  10 m arched stone bridge along +Y, deck top at z 0, origin at its middle
  * SM_Magma_Stairs       unit stairs along +Y rising 1 m over 1 m, 1 m wide: scale X width, Y run, Z rise.
"""
import math
import os
import sys

from kit_lib import *
from dock import loft, beam
from graveyard import limb

sys.path.insert(0, os.path.join(ROOT, "Tools"))
import magma_layout as L  # noqa: E402

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


BOARD = {"Rim": mi("BoardRim"), "Base": mi("MagmaBasaltDark"), "Icon": mi("BoardIcon")}
ROCK = {"Basalt": mi("MagmaBasalt"), "BasaltDark": mi("MagmaBasaltDark"), "Ash": mi("MagmaAsh")}
FIRE = K + "M_Kit_BlastFire"

# TUNE
GRID = 1.5            # terrain cell size, m
SPACE_H = 0.22        # puck thickness above the ground
SPACE_SINK = 0.35     # how far the puck reaches below its origin (into uneven ground)


# ---- helpers -------------------------------------------------------------------------------------------------------
def hull(m, pts, slot):
    """Convex hull of points as part of the mesh (faceted rocks, crystals)."""
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    faces = [f for f in ret["geom"] if isinstance(f, bmesh.types.BMFace) and f.is_valid]
    for f in faces:
        f.material_index = m.slots.index(slot)
    return faces


def blob(rnd, centre, radii, n=14, rough=0.18, zmin=None):
    """Points on a lumpy ellipsoid; zmin flattens the bottom."""
    pts = []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        a = ga * i + rnd.uniform(-0.3, 0.3)
        k = 1 + rnd.uniform(-rough, rough)
        p = [centre[0] + radii[0] * r * math.cos(a) * k, centre[1] + radii[1] * r * math.sin(a) * k,
             centre[2] + radii[2] * z * k]
        if zmin is not None:
            p[2] = max(p[2], zmin)
        pts.append(tuple(p))
    return pts


def prism(m, pts, z0, z1, slot, side=None):
    """Extrude a 2D outline (any simple polygon, counter-clockwise) from z0 to z1."""
    bot = add_ring(m, [(x, y, z0) for x, y in pts])
    top = add_ring(m, [(x, y, z1) for x, y in pts])
    bridge(m, bot, top, side or slot)
    cap(m, top, slot, fill=True)
    cap(m, bot, slot, up=False, fill=True)


def arc_band(cx, cy, r0, r1, a0, a1, n):
    """Outline of a thick arc (angles in degrees, a0 -> a1)."""
    outer = [(cx + r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
              cy + r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    inner = [(cx + r0 * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
              cy + r0 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pts = outer + inner[::-1]
    return pts if a1 > a0 else pts[::-1]


def ccw(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0 else pts[::-1]


def rot2(pts, deg, s=1.0):
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(s * (x * c - y * n), s * (x * n + y * c)) for x, y in pts]


# ---- board spaces --------------------------------------------------------------------------------------------------
# icon outlines in a 1 m box, +X is "up" on the icon (forward along the route)
def icon_plus():
    a, b = 0.12, 0.42
    return [ccw([(-b, -a), (b, -a), (b, a), (-b, a)]), ccw([(-a, -b), (a, -b), (a, b), (-a, b)])]


def icon_minus():
    return [ccw([(-0.14, -0.42), (0.14, -0.42), (0.14, 0.42), (-0.14, 0.42)])]


def icon_bolt():
    # lightning bolt pointing down the route (+X is up)
    pts = [(0.55, 0.1), (0.05, -0.28), (0.05, -0.02), (-0.55, -0.12), (-0.05, 0.28), (-0.05, 0.02)]
    return [ccw([(x, -y) for x, y in pts])]


def icon_question():
    # +X is up: build in (u = right, v = up) then map (u, v) -> (x = v, y = -u)
    hook = arc_band(0.0, 0.2, 0.11, 0.29, 165, -90, 10)
    stem = [(-0.09, -0.27), (0.09, -0.27), (0.09, -0.06), (-0.09, -0.06)]
    dot = [(-0.1, -0.55), (0.1, -0.55), (0.1, -0.37), (-0.1, -0.37)]
    out = []
    for poly in (hook, stem, dot):
        out.append(ccw([(v, -u) for u, v in poly]))
    return out


def icon_fork():
    # stem with two arrow heads splitting left and right (+X is forward)
    stem = [(-0.45, -0.08), (0.0, -0.08), (0.0, 0.08), (-0.45, 0.08)]
    out = [ccw(stem)]
    for side in (-1, 1):
        arm = [(-0.04, -0.07), (0.25, -0.07), (0.25, 0.07), (-0.04, 0.07)]
        head = [(0.2, -0.17), (0.48, 0.0), (0.2, 0.17)]
        for poly in (arm, head):
            out.append(ccw(rot2(poly, side * 38)))
    return out


def _arrow(x0, x1, half=0.12, head=0.35, head_len=0.32):
    """An arrow along +X from x0 to x1 (x1 < x0 points it the other way)."""
    s = 1 if x1 > x0 else -1
    neck = x1 - s * head_len
    return [ccw([(x0, -half), (neck, -half), (neck, half), (x0, half)]), ccw([(neck, -head), (x1, 0.0), (neck, head)])]


def icon_swap():
    # two arrows passing each other: one up the route on the left, one down it on the right
    out = []
    for poly in _arrow(-0.42, 0.45, 0.08, 0.2, 0.22):
        out.append(ccw([(x, y + 0.2) for x, y in poly]))
    for poly in _arrow(0.42, -0.45, 0.08, 0.2, 0.22):
        out.append(ccw([(x, y - 0.2) for x, y in poly]))
    return out


def icon_eruption():
    # a volcano (+X is up) with three blobs flying out of it
    out = [ccw([(-0.48, -0.44), (-0.48, 0.44), (0.02, 0.14), (0.02, -0.14)])]
    for cx, cy, r in [(0.3, 0.0, 0.1), (0.22, -0.3, 0.08), (0.22, 0.3, 0.08)]:
        out.append(ccw([(cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r)]))
    return out


def icon_up():
    return _arrow(-0.45, 0.48, 0.13, 0.36, 0.34)


def icon_down():
    # down the route with a ripple across the shaft: the lava chute
    return _arrow(0.45, -0.48, 0.13, 0.36, 0.34) + [ccw([(0.2, -0.3), (0.28, -0.3), (0.28, 0.3), (0.2, 0.3)])]


ICONS = {"Blue": icon_plus, "Red": icon_minus, "Yellow": icon_bolt, "Purple": icon_question, "Green": icon_fork,
         "Orange": icon_swap, "Charcoal": icon_eruption, "Cyan": icon_up, "Brown": icon_down}
SPACE_COLOURS = ("Blue", "Red", "Yellow", "Purple", "Green", "Orange", "Charcoal", "Cyan", "Brown", "Blank", "Loss")


def three_glyph():
    """The "3" (21 December 2026): a flat top, a diagonal and a round lower bowl, so it can't read as an E (or a
    reversed one) from any angle. The old block 3 (three bars on a right-hand spine) read "E+" turned half round.
    Same box as before: u (right) .03 to .35, v (up) -.75 to -.19, strokes about .09 thick; (u, v) -> (x = v, y = -u)."""
    top = [(.03, -.1925), (.35, -.1925), (.35, -.2875), (.03, -.2875)]
    slash = [(.255, -.2875), (.35, -.2875), (.20, -.47), (.10, -.47)]
    bowl = arc_band(.18, -.575, .0825, .1725, 125, -150, 9)
    return [ccw([(v, -u) for u, v in poly]) for poly in (top, slash, bowl)]


def signed_mark(colour):
    # Raised strokes, in the near half of the puck with an arrow or cookie opposite.
    negative = colour in ("Red", "Brown", "Loss")
    eight = colour in ("Cyan", "Brown")
    def bar(u, v, w, h):
        return ccw([(v + y*h/2, -u - x*w/2) for x, y in ((-1,-1),(1,-1),(1,1),(-1,1))])
    out = [bar(-.24, -.47, .36, .10)]
    if not negative:
        out.append(bar(-.24, -.47, .10, .36))
    if eight:
        for v in (-.24, -.47, -.70):
            out.append(bar(.19, v, .32, .095))
        for u in (.075, .305):
            out.append(bar(u, -.47, .09, .45))
    else:
        out += three_glyph()
    if colour in ("Blue", "Loss"):
        # A scalloped biscuit, with three chocolate chips inset below.
        for i in range(12):
            a, b = i*math.pi/6, (i+1)*math.pi/6
            out.append(ccw([(.46+r*math.cos(t), r*math.sin(t))
                            for t,r in [(a,.01),(a,.30),(b,.30),(b,.01)]]))
    else:
        for poly in _arrow(-.25, .29, .094, .28, .23):
            out.append(ccw([(.46 + (-x if negative else x), y) for x,y in poly]))
    return out


def build_space(colour):
    def build():
        m = Mesh("SM_Board_Space_" + colour, ["Rim", "Face", "Icon", "Base"], seed=3)
        R = L.SPACE_R
        n = 20
        loft(m, n, [(R * 1.04, -SPACE_SINK, "Base"), (R * 1.04, -0.04, "Rim"), (R, SPACE_H - 0.05, "Rim"),
                    (R * 0.93, SPACE_H, "Rim")])
        # coloured face, slightly raised inside the rim
        loft(m, n, [(R * 0.8, SPACE_H - 0.03, "Face"), (R * 0.8, SPACE_H + 0.03, "Face")])
        if colour in ("Blue", "Loss", "Red", "Yellow", "Brown", "Cyan"):
            polys = signed_mark(colour)
        elif colour == "Blank":
            polys = []
        else:
            polys = [[(x * R * 1.25, y * R * 1.25) for x, y in p] for p in ICONS[colour]()]
        if colour in ("Blue", "Loss"):
            for cx,cy in ((.55,-.1),(.53,.13),(.32,.01)):
                chip = [(cx+.065*math.cos(t*math.pi/3),cy+.065*math.sin(t*math.pi/3)) for t in range(6)]
                prism(m, chip, SPACE_H+.074, SPACE_H+.083, "Base")
        for poly in polys:
            prism(m, poly, SPACE_H + 0.02, SPACE_H + 0.075, "Icon")
        return [m.finish(triangulate=True)]
    return build


def build_start_pad():
    m = Mesh("SM_Board_StartPad", ["Rim", "Base"], seed=4)
    chamfer_box(m, (0, 0, -0.27), (7.6, 7.6, 0.7), 0.18, "Rim")
    chamfer_box(m, (0, 0, -0.75), (7.9, 7.9, 0.4), 0.1, "Base")
    return [m.finish(), collision_box("SM_Board_StartPad", (7.5, 7.5, .8), (0, 0, -.4))]


def build_start_arch():
    # Space_Start origin, +X points down the route. Wide opening clears shared slots.
    m = Mesh("SM_Magma_StartArch", ["Stone", "Dark", "Lava", "Gold"], seed=41)
    def block(x, y, z, a, b, c, mat, bevel=.05):
        chamfer_box(m, (x,y,z), (a,b,c), bevel, mat)
    for side in (-1, 1):
        y = side * 3.05
        block(3.2, y, .18, 1.35, 1.35, .65, "Dark")
        for i in range(4):
            block(3.2, y, .85 + .76*i, .88, .92, .73, "Stone", .1)
            block(3.2, y, 1.23 + .76*i, .78, .82, .075, "Lava")
        block(3.2, y, 3.57, 1.15, 1.15, .45, "Dark")
        block(3.2, y, 4.1, .82, .82, .78, "Lava", .18)
    block(3.2, 0, 3.62, .58, 5.38, .87, "Dark", .09)
    block(3.2, 0, 4.08, .65, 5.42, .10, "Gold", .035)
    glyphs = {"S":"111100111001111","T":"111010010010010","A":"111101111101101","R":"111101110101101"}
    for j, letter in enumerate("START"):
        for i, bit in enumerate(glyphs[letter]):
            if bit == "1":
                block(2.89, -.60*(j-2)-.135*(i%3-1), 3.62+.135*(2-i//3), .08, .137, .137, "Gold", .006)
    return [m.finish()]


# ---- the die -------------------------------------------------------------------------------------------------------
DIE = 0.7             # edge length, m
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
        5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
# value: (face normal, u, v) in Blender axes; opposite faces add up to 7
DIE_FACES = {1: ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 6: ((-1, 0, 0), (0, 1, 0), (0, 0, 1)),
             2: ((0, 1, 0), (1, 0, 0), (0, 0, 1)), 5: ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
             3: ((0, 0, 1), (1, 0, 0), (0, 1, 0)), 4: ((0, 0, -1), (1, 0, 0), (0, 1, 0))}


def build_die(name="SM_Board_Die"):
    m = Mesh(name, ["Body", "Pip"], seed=8)
    h = DIE / 2
    chamfer_box(m, (0, 0, 0), (DIE, DIE, DIE), DIE * 0.14, "Body")
    step, r, seg = DIE * 0.26, DIE * 0.085, 10
    for value, (n, u, v) in DIE_FACES.items():
        n, u, v = Vector(n), Vector(u), Vector(v)
        if u.cross(v).dot(n) < 0:          # wind every pip anticlockwise seen from outside
            u, v = v, u
        for a, b in PIPS[min(value, 7-value) if name.endswith("Silver") else value]:
            c = n * h + u * (a * step) + v * (b * step)
            ring = []
            for k in range(seg):
                t = 2 * math.pi * k / seg
                ring.append(c + u * (r * math.cos(t)) + v * (r * math.sin(t)))
            top = [m.bm.verts.new(p + n * 0.012) for p in ring]
            low = [m.bm.verts.new(p - n * 0.01) for p in ring]
            m.face(top, "Pip")
            for k in range(seg):
                m.face([low[k], low[(k + 1) % seg], top[(k + 1) % seg], top[k]], "Pip")
    return [m.finish(recalc=False)]     # pips are open cylinders: keep the winding they were made with


def build_player_die():
    """The player die: blank faces the game tints with each candidate's colour ("Body", tinted at run time through
    the master material's Color), a white ball disc on every face."""
    m = Mesh("SM_Board_PlayerDie", ["Body", "Disc"], seed=9)
    h = DIE / 2
    chamfer_box(m, (0, 0, 0), (DIE, DIE, DIE), DIE * 0.16, "Body")
    r, seg = DIE * 0.27, 16
    for value, (n, u, v) in DIE_FACES.items():
        n, u, v = Vector(n), Vector(u), Vector(v)
        if u.cross(v).dot(n) < 0:
            u, v = v, u
        c = n * h
        ring = [c + u * (r * math.cos(2 * math.pi * k / seg)) + v * (r * math.sin(2 * math.pi * k / seg))
                for k in range(seg)]
        top = [m.bm.verts.new(p + n * 0.014) for p in ring]
        low = [m.bm.verts.new(p - n * 0.01) for p in ring]
        m.face(top, "Disc")
        for k in range(seg):
            m.face([low[k], low[(k + 1) % seg], top[(k + 1) % seg], top[k]], "Disc")
    return [m.finish(recalc=False)]


# ---- cookie jar ----------------------------------------------------------------------------------------------------
def _cookie(m, centre, r, thick, rnd, tilt=0.0):
    """A cookie: a fat lumpy disc with chocolate chips on top."""
    cx, cy, cz = centre
    n = 12
    bot = add_ring(m, [(cx + r * (1 + rnd.uniform(-0.06, 0.06)) * math.cos(2 * math.pi * i / n),
                        cy + r * (1 + rnd.uniform(-0.06, 0.06)) * math.sin(2 * math.pi * i / n),
                        cz + tilt * r * math.cos(2 * math.pi * i / n)) for i in range(n)])
    top = add_ring(m, [(v.co.x, v.co.y, v.co.z + thick) for v in bot])
    cap(m, bot, "Cookie", up=False)
    bridge(m, bot, top, "Cookie")
    cap(m, top, "Cookie")
    for k in range(6):
        a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.15, 0.7) * r
        chamfer_box(m, (cx + rr * math.cos(a), cy + rr * math.sin(a), cz + thick + 0.015 + tilt * rr * math.cos(a)),
                    (r * 0.2, r * 0.2, 0.05), 0.01, "Chip")


def build_cookie_jar():
    """The cookie jar (cookie jar mode): a glass jar with a red lid, a gold band with a cookie on the front, cookies
    stacked on the lid. 1.9 m, origin at the foot. It floats over its space."""
    m = Mesh("SM_Board_CookieJar", ["Glass", "GlassDark", "Lid", "Band", "Cookie", "Chip"], seed=111)
    loft(m, 18, [(0.5, 0.0, "GlassDark"), (0.62, 0.1, "Glass"), (0.7, 0.85, "Glass"), (0.6, 1.12, "Glass"),
                 (0.46, 1.22, "GlassDark"), (0.46, 1.3, "GlassDark")])
    loft(m, 18, [(0.735, 0.38, "Band"), (0.735, 0.62, "Band")])
    loft(m, 18, [(0.56, 1.28, "Lid"), (0.58, 1.38, "Lid"), (0.42, 1.5, "Lid"), (0.12, 1.55, "Lid"), (0.14, 1.62, "Lid"),
                 (0.0, 1.66, "Lid")])
    # the cookie on the band, facing +X
    n = 14
    front = []
    for i in range(n):
        a = 2 * math.pi * i / n
        front.append((0.76, 0.24 * math.cos(a), 0.5 + 0.24 * math.sin(a)))
    a0 = add_ring(m, front)
    a1 = add_ring(m, [(p[0] + 0.06, p[1], p[2]) for p in front])
    bridge(m, a0, a1, "Cookie")
    cap(m, a1, "Cookie")
    for y, z in [(-0.08, 0.56), (0.09, 0.45), (0.05, 0.62), (-0.1, 0.4)]:
        chamfer_box(m, (0.83, y, z), (0.03, 0.06, 0.06), 0.01, "Chip")
    # cookies stacked on the lid, the top one leaning
    _cookie(m, (0.02, 0.0, 1.6), 0.36, 0.09, m.rnd)
    _cookie(m, (-0.04, 0.05, 1.7), 0.33, 0.09, m.rnd)
    _cookie(m, (0.06, -0.04, 1.8), 0.3, 0.08, m.rnd, tilt=0.18)
    return [m.finish(triangulate=True)]


def build_jar_beam():
    """A column of light over the jar so it can be seen across the island: an open tube, 14 m, origin at its foot.
    M_Board_Beam fades it out upward and draws both sides."""
    m = Mesh("SM_Board_JarBeam", ["Beam"], seed=113)
    n = 16
    rings = [add_ring(m, poly_ring(n, r, r, z)) for r, z in [(0.95, 0.0), (1.1, 4.0), (1.25, 14.0)]]
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Beam")
    return [m.finish(recalc=False)]


# ---- island --------------------------------------------------------------------------------------------------------
def _scorched(cen, nrm):
    """Hot ground at the lava's edge: the lake's shore, and the river's and creek's banks up to a little above their
    own surface (the river falls toward the sea, so a fixed height painted the banks at its mouth)."""
    if cen.z < L.LAVA + 0.25 and L.lake(cen.x, cen.y) < 1.2:
        return True
    if nrm.z <= 0.7 or cen.z <= L.SEA + 0.3:
        return False
    dr, u = L._poly_near(cen.x, cen.y, L.RIVER)
    if dr < 4.7 and cen.z < L.river_z(u) + 0.25:
        return True
    return cen.z < L.LAVA + 0.25 and L._poly_near(cen.x, cen.y, L.CREEK)[0] < 4.7


def build_terrain():
    m = Mesh("SM_Magma_Terrain", ["Ash", "Basalt", "Path", "Sand", "Scorch", "Sinter"], seed=11)
    cx, cy = L.ISLAND_C
    hx, hy = L.ISLAND[0] * 1.22, L.ISLAND[1] * 1.22
    nx, ny = int(2 * hx / GRID), int(2 * hy / GRID)
    verts, hs = {}, {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = cx - hx + i * GRID, cy - hy + j * GRID
            jx, jy = m.rnd.uniform(-0.3, 0.3) * GRID, m.rnd.uniform(-0.3, 0.3) * GRID
            # jitter breaks up the grid, but not on or beside a ledge: there it would slope the edge into the corridor
            if 0 < i < nx and 0 < j < ny and L.path_near(x, y)[0] > L.EDGE + GRID and L.bridge_near(x, y)[0] > L.EDGE:
                x += jx
                y += jy
            h = L.height(x, y)
            hs[i, j] = h
            verts[i, j] = (x, y, h)
    bmv = {}

    def v(i, j):
        if (i, j) not in bmv:
            bmv[i, j] = m.bm.verts.new(verts[i, j])
        return bmv[i, j]

    deep = L.SEA - 2.6
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            if max(hs[a], hs[b], hs[c], hs[d]) < deep:
                continue
            # split along the diagonal that keeps cliffs crisp
            tris = ([a, b, c], [a, c, d]) if abs(hs[a] - hs[c]) < abs(hs[b] - hs[d]) else ([a, b, d], [b, c, d])
            for t in tris:
                pts = [Vector(verts[k]) for k in t]
                nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
                cen = (pts[0] + pts[1] + pts[2]) / 3
                dist, _ = L.path_near(cen.x, cen.y)
                in_field = math.hypot(cen.x - L.GEYSER_C[0], cen.y - L.GEYSER_C[1]) < L.GEYSER_R + 3
                if in_field and max(L.pool(q.x, q.y) for q in pts) < 1.3:          # round rims, not stars
                    slot = "Scorch"
                elif _scorched(cen, nrm):
                    slot = "Scorch"
                elif in_field and dist > L.CORRIDOR + 0.3 and cen.z < L.T0 - 0.2:
                    slot = "Sinter"
                elif nrm.z < 0.62:
                    slot = "Basalt"
                elif dist < L.CORRIDOR + 0.3 and nrm.z > 0.97:
                    slot = "Path"
                elif cen.z < L.SEA + 0.9:
                    slot = "Sand"
                elif L.lake(cen.x, cen.y) < 1.45 and cen.z < L.T0 + 1.0:
                    slot = "Scorch"
                else:
                    slot = "Ash"
                m.face([v(*k) for k in t], slot)
    return [m.finish(recalc=False)]


def _lake_radius(theta, level):
    lo, hi = 0.0, 40.0
    for _ in range(30):
        mid = (lo + hi) / 2
        x, y = L.LAKE_C[0] + mid * math.cos(theta), L.LAKE_C[1] + mid * math.sin(theta)
        if L.lake(x, y) < level:
            lo = mid
        else:
            hi = mid
    return lo


def _ribbon(m, pts, half, zfn, slot, hot_slot, step=1.0, stop=None):
    """Lava strip along a polyline: zfn(x, y, u) gives the surface height; half is a width or a function of u."""
    pts = [Vector((p[0], p[1], 0)) for p in pts]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    n = max(2, int(total / step))
    rows = []
    for k in range(n + 1):
        s, u = total * k / n, k / n
        acc = 0.0
        for a, b in zip(pts, pts[1:]):
            seg = (b - a).length
            if acc + seg >= s - 1e-6:
                t = (s - acc) / seg
                p, d = a.lerp(b, t), (b - a).normalized()
                break
            acc += seg
        if stop and stop(p.x, p.y):
            break
        side = Vector((-d.y, d.x, 0))
        j = m.rnd.uniform(-0.12, 0.12)               # (drawn either way, so the rest of the mesh stays the same)
        w = half(u) if callable(half) else half * (1 + j)     # a width function is exact: the bank is cut to it
        row = []
        for f in (-1.0, -0.33, 0.33, 1.0):
            q = p + side * (w * f)
            row.append(m.bm.verts.new((q.x, q.y, zfn(q.x, q.y, u, f) + m.rnd.uniform(-0.03, 0.03))))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for c in range(3):
            # forward then left: the normal points up (the lava materials are one-sided)
            m.face([r0[c], r1[c], r1[c + 1], r0[c + 1]], hot_slot if c == 1 and m.rnd.random() < 0.45 else slot)


def build_lava():
    m = Mesh("SM_Magma_Lava", ["Lava", "LavaHot", "Crust"], seed=13)
    n, levels = 44, [1.18, 0.9, 0.62, 0.34]
    rings = []
    for lv in levels:
        ring = []
        for i in range(n):
            th = 2 * math.pi * i / n + (0.04 if lv < 1 else 0)
            r = _lake_radius(th, lv) if lv > 1 else _lake_radius(th, 1.18) * lv / 1.18
            r *= 1 + m.rnd.uniform(-0.04, 0.04)
            ring.append(m.bm.verts.new((L.LAKE_C[0] + r * math.cos(th), L.LAKE_C[1] + r * math.sin(th),
                                        L.LAVA + m.rnd.uniform(-0.04, 0.04))))
        rings.append(ring)
    centre = m.bm.verts.new((L.LAKE_C[0], L.LAKE_C[1], L.LAVA))
    for ra, rb in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            hot = L.noise(ra[i].co.x, ra[i].co.y, 6.0, 9) > 0.62
            m.face([ra[i], ra[j], rb[j], rb[i]], "LavaHot" if hot else "Lava")
    for i in range(n):
        m.face([rings[-1][i], rings[-1][(i + 1) % n], centre], "LavaHot")
    # cooled crust plates drifting on the lake
    for k in range(16):
        th, rr = m.rnd.uniform(0, 2 * math.pi), m.rnd.uniform(0.2, 0.8)
        r = _lake_radius(th, 1.0) * rr
        x, y = L.LAKE_C[0] + r * math.cos(th), L.LAKE_C[1] + r * math.sin(th)
        if L.path_near(x, y)[0] < L.CORRIDOR + 1.5 or L.height(x, y) > L.LAVA:
            continue
        s = m.rnd.uniform(0.6, 1.6)
        hull(m, blob(m.rnd, (x, y, L.LAVA + 0.02), (s, s * m.rnd.uniform(0.6, 1.0), 0.14), n=10, zmin=L.LAVA - 0.05),
             "Crust")
    # strips that start in the lake sit a little under the lake's surface there, so the two don't flicker
    def under_lake(x, y, z):
        return z - 0.1 if L.lake(x, y) < 1.22 else z

    # river to the sea, surface set by river_z; where the ground drops under the sea it slides under the water
    # instead of ending in a cut edge over it, and it stops once it is well under
    def river_surface(x, y, u, f):
        z = under_lake(x, y, L.river_z(L._poly_near(x, y, L.RIVER)[1]))
        return L._lerp(z, L.SEA - 0.2, L._smooth(0.0, 0.5, L.SEA - L.height(x, y)))

    _ribbon(m, L.RIVER, 3.1, river_surface, "Lava", "LavaHot",
            stop=lambda x, y: L.coast(x, y) > 1.0 or L.height(x, y) < L.SEA - 0.9)
    # the inlet under the rope drawbridge, ending in a round pool
    _ribbon(m, L.CREEK, L.CREEK_HALF + 0.25, lambda x, y, u, f: under_lake(x, y, L.LAVA), "Lava", "LavaHot")
    ex, ey = L.CREEK[-1][0], L.CREEK[-1][1]
    ring = [m.bm.verts.new((ex + (L.CREEK_HALF + 0.3) * math.cos(2 * math.pi * i / 14),
                            ey + (L.CREEK_HALF + 0.3) * math.sin(2 * math.pi * i / 14), L.LAVA + 0.01)) for i in range(14)]
    c = m.bm.verts.new((ex, ey, L.LAVA + 0.01))
    for i in range(14):
        m.face([ring[i], ring[(i + 1) % 14], c], "Lava")
    # the fall: its surface is the layout's falling profile (the terrain is carved 0.6 m under it)
    _ribbon(m, [p[:2] for p in L.FALL], lambda u: 1.15 * L.fall_half(u),
            lambda x, y, u, f: under_lake(x, y, L.fall_z(L._poly_near(x, y, L.FALL)[1]) + 0.05),
            "Lava", "LavaHot", step=0.8)
    # the geyser field's hot pools: lava discs, a little below the rim of each
    for px, py, pr in L.POOLS:
        n = 16
        z = L.LAVA_BED + 0.75
        jit = [1 + m.rnd.uniform(-0.04, 0.04) for i in range(n)]
        rings = [[m.bm.verts.new((px + pr * f * jit[i] * math.cos(2 * math.pi * i / n),
                                  py + pr * f * jit[i] * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
                 for f in (1.2, 0.6)]
        c = m.bm.verts.new((px, py, z + 0.02))
        for i in range(n):               # a cooler outer ring round a hot middle
            j = (i + 1) % n
            m.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], "Lava")
            m.face([rings[1][i], rings[1][j], c], "LavaHot")
    return [m.finish(recalc=False)]


def build_sea():
    m = Mesh("SM_Magma_Sea", ["Water", "Shallow", "Mid"], seed=17)
    cx, cy = L.ISLAND_C
    k = L.ISLAND[0] / 51.0                     # the radii were made for a 51 m island
    radii = [r * k for r in (20, 40, 56, 64, 74, 90, 120, 170)] + [320, 420, 560]
    n = 64
    rings = []
    for r in radii:
        ring = []
        for i in range(n):
            th = 2 * math.pi * (i + (0.5 if len(rings) % 2 else 0)) / n
            rr = r * (1 + m.rnd.uniform(-0.03, 0.03))
            ring.append(m.bm.verts.new((cx + rr * math.cos(th) * 1.08, cy + rr * math.sin(th) * 0.95,
                                        L.SEA + m.rnd.uniform(-0.14, 0.14))))
        rings.append(ring)
    centre = m.bm.verts.new((cx, cy, L.SEA))
    for i in range(n):
        m.face([rings[0][(i + 1) % n], rings[0][i], centre], "Shallow")
    k_ = k
    for k, (ra, rb) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            slot = "Shallow" if radii[k + 1] <= 64 * k_ else ("Mid" if radii[k + 1] <= 90 * k_ else "Water")
            m.face([ra[i], rb[j], ra[j]], slot)          # wound to face up
            m.face([ra[i], rb[i], rb[j]], slot)
    return [m.finish(recalc=False)]


def coast_points(n=360):
    cx, cy = L.ISLAND_C
    out = []
    for i in range(n):
        th = 2 * math.pi * i / n
        r = 160.0
        # march in to the waterline, but not up the lava river's channel (it is below the sea there)
        while (r > 5 and L.height(cx + r * math.cos(th), cy + r * math.sin(th)) < L.SEA
               and L.coast(cx + r * math.cos(th), cy + r * math.sin(th)) > 0.97):
            r -= 0.25
        out.append((th, r))
    return out


def build_foam():
    m = Mesh("SM_Magma_Foam", ["Foam"], seed=19)
    cx, cy = L.ISLAND_C
    inner, outer = [], []
    for th, r in coast_points():
        z = L.SEA + 0.2            # over the sea's ±0.14 m ripple everywhere
        inner.append(m.bm.verts.new((cx + (r - 0.7) * math.cos(th), cy + (r - 0.7) * math.sin(th), z)))
        w = 1.0 + m.rnd.uniform(0.0, 1.4)
        outer.append(m.bm.verts.new((cx + (r + w) * math.cos(th), cy + (r + w) * math.sin(th), z)))
    n = len(inner)
    for i in range(n):
        j = (i + 1) % n
        m.face([inner[i], outer[i], outer[j], inner[j]], "Foam")
    return [m.finish(recalc=False)]


# ---- landmarks -----------------------------------------------------------------------------------------------------
def build_temple():
    m = Mesh("SM_Magma_Temple", ["Sandstone", "SandstoneDark", "Gold", "Glow"], seed=23)
    # foundation sunk into the summit rock, then the stepped base, steps down toward +X
    chamfer_box(m, (0, 0, -2.0), (11.6, 11.6, 4.0), 0.1, "SandstoneDark", jitter=0.06)
    for k, (w, z) in enumerate([(12.0, 0.0), (10.4, 0.8), (8.8, 1.6)]):
        chamfer_box(m, (0, 0, z + 0.4), (w, w, 0.8), 0.08, "Sandstone" if k % 2 == 0 else "SandstoneDark", jitter=0.02)
    for s in range(6):                                    # stair flight up the front, each step solid to the ground
        t = 0.4 + s * 0.4
        chamfer_box(m, (6.0 + 0.6 - s * 0.45 + 0.3, 0, (t - 0.3) / 2), (0.6, 3.2, t + 0.3), 0.04, "Sandstone")
    top = 2.4
    # columns: four corners and two framing the door
    for x, y in [(-3.6, -3.6), (-3.6, 3.6), (3.6, -3.6), (3.6, 3.6), (3.6, -1.6), (3.6, 1.6)]:
        h = 4.6
        chamfer_box(m, (x, y, top + 0.2), (1.0, 1.0, 0.4), 0.06, "SandstoneDark")
        loft(m, 8, [(0.38, top + 0.4, "Sandstone"), (0.34, top + h - 0.4, "Sandstone"), (0.34, top + h - 0.4, "Sandstone")],
             centre=(x, y), turn=22.5)
        chamfer_box(m, (x, y, top + h - 0.2), (0.95, 0.95, 0.4), 0.06, "Gold")
    # lintel ring and stepped roof
    z = top + 4.6
    for w, h, slot in [(9.0, 0.6, "SandstoneDark"), (8.0, 0.7, "Sandstone"), (6.4, 0.7, "SandstoneDark"),
                       (4.8, 0.7, "Sandstone"), (3.2, 0.7, "Gold")]:
        chamfer_box(m, (0, 0, z + h / 2), (w, w, h), 0.07, slot)
        z += h
    loft(m, 4, [(1.3, z, "Gold"), (0.05, z + 1.4, "Gold")], turn=45)
    # gold trim band and the glowing sun emblem over the door
    chamfer_box(m, (4.5, 0, top + 4.9), (0.12, 4.0, 0.35), 0.03, "Gold")
    em = [(4.58, 0.8 * math.cos(2 * math.pi * i / 10), top + 5.75 + 0.8 * math.sin(2 * math.pi * i / 10)) for i in range(10)]
    em2 = [(p[0] + 0.15, p[1], p[2]) for p in em]
    a, b = add_ring(m, em), add_ring(m, em2)
    bridge(m, a, b, "Gold")
    cap(m, a, "Glow")
    cap(m, b, "Glow")
    # inner plinth for the trophy
    chamfer_box(m, (0, 0, top + 0.5), (2.2, 2.2, 1.0), 0.08, "SandstoneDark")
    chamfer_box(m, (0, 0, top + 1.05), (2.5, 2.5, 0.12), 0.04, "Gold")
    cols = [collision_box("SM_Magma_Temple", (12.0, 12.0, top + 4.0), (0, 0, top / 2 - 2.0))]
    return [m.finish(triangulate=True)] + cols


def build_trophy():
    m = Mesh("SM_Magma_Trophy", ["Gold", "Base", "Glow"], seed=29)
    loft(m, 12, [(0.42, 0.0, "Base"), (0.42, 0.25, "Base"), (0.3, 0.3, "Gold"), (0.12, 0.45, "Gold"),
                 (0.1, 0.8, "Gold"), (0.18, 0.88, "Gold"), (0.5, 1.15, "Gold"), (0.62, 1.55, "Gold"),
                 (0.55, 1.6, "Glow"), (0.0, 1.62, "Glow")])
    for side in (-1, 1):
        limb(m, [(0, side * 0.55, 1.45), (0, side * 0.85, 1.4), (0, side * 0.82, 1.1), (0, side * 0.4, 1.0)],
             [0.06, 0.07, 0.07, 0.06], "Gold", n=6)
    return [m.finish()]


def build_totem():
    m = Mesh("SM_Magma_Totem", ["Stone", "StoneDark", "Glow"], seed=31)
    chamfer_box(m, (0, 0, 0.3), (1.2, 1.2, 0.6), 0.08, "StoneDark", jitter=0.03)
    chamfer_box(m, (0, 0, 1.45), (1.0, 1.0, 1.7), 0.1, "Stone", jitter=0.03)
    chamfer_box(m, (0.0, 0, 2.55), (1.15, 1.15, 0.45), 0.08, "StoneDark", jitter=0.02)     # brow
    for y in (-0.24, 0.24):                                                              # glowing eyes
        chamfer_box(m, (0.48, y, 1.95), (0.12, 0.26, 0.2), 0.03, "Glow")
        chamfer_box(m, (0.46, y, 2.16), (0.14, 0.34, 0.08), 0.02, "StoneDark")
    chamfer_box(m, (0.5, 0, 1.6), (0.24, 0.22, 0.42), 0.05, "StoneDark")               # nose
    chamfer_box(m, (0.48, 0, 1.08), (0.14, 0.66, 0.2), 0.04, "StoneDark")              # grimace
    for y in (-0.22, -0.07, 0.07, 0.22):
        chamfer_box(m, (0.52, y, 1.08), (0.08, 0.1, 0.14), 0.02, "Stone")
    loft(m, 6, [(0.62, 2.78, "Stone"), (0.7, 3.05, "Stone"), (0.2, 3.45, "StoneDark")])   # headdress
    return [m.finish(), collision_box("SM_Magma_Totem", (1.1, 1.1, 3.0), (0, 0, 1.5))]


def build_crystal():
    m = Mesh("SM_Magma_Crystal", ["Crystal", "Basalt"], seed=37)
    hull(m, blob(m.rnd, (0, 0, 0.15), (0.9, 0.8, 0.4), n=12, zmin=-0.2), "Basalt")
    for k in range(6):
        a = m.rnd.uniform(0, 2 * math.pi)
        tilt = m.rnd.uniform(0.0, 0.55) if k else 0.0
        h = m.rnd.uniform(0.9, 1.9) * (1.3 if k == 0 else 1.0)
        r = m.rnd.uniform(0.15, 0.26)
        base = Vector((0.35 * math.cos(a) * (k > 0), 0.35 * math.sin(a) * (k > 0), 0.2))
        d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
        u = d.orthogonal().normalized()
        v = d.cross(u)
        ring = lambda c, rr: [c + (u * math.cos(2 * math.pi * i / 6) + v * math.sin(2 * math.pi * i / 6)) * rr
                              for i in range(6)]
        r0, r1 = add_ring(m, ring(base, r)), add_ring(m, ring(base + d * h, r * 0.95))
        tip = m.bm.verts.new(base + d * (h + r * 1.8))
        cap(m, r0, "Crystal", up=False)
        bridge(m, r0, r1, "Crystal")
        for i in range(6):
            m.face([r1[i], r1[(i + 1) % 6], tip], "Crystal")
    return [m.finish()]


def gear(name, radius, teeth, thick):
    def build():
        m = Mesh(name, ["Gear", "Bolt"], seed=41)
        outline = []
        n = teeth * 4
        for i in range(n):
            a = 2 * math.pi * i / n
            r = radius if (i % 4) in (1, 2) else radius * 0.82
            outline.append((r * math.cos(a), r * math.sin(a)))
        # body in the XZ plane, axis along Y
        f0 = add_ring(m, [(x, -thick / 2, z) for x, z in outline])
        f1 = add_ring(m, [(x, thick / 2, z) for x, z in outline])
        hole = radius * 0.22
        h0 = add_ring(m, [(hole * math.cos(2 * math.pi * i / n), -thick / 2, hole * math.sin(2 * math.pi * i / n))
                          for i in range(n)])
        h1 = add_ring(m, [(hole * math.cos(2 * math.pi * i / n), thick / 2, hole * math.sin(2 * math.pi * i / n))
                          for i in range(n)])
        bridge(m, f0, f1, "Gear")
        bridge(m, h1, h0, "Gear")
        for i in range(n):
            j = (i + 1) % n
            m.face([f0[i], f0[j], h0[j], h0[i]], "Gear")
            m.face([f1[j], f1[i], h1[i], h1[j]], "Gear")
        for k in range(6):                                   # bolts round the hub
            a = 2 * math.pi * k / 6
            chamfer_box(m, (radius * 0.45 * math.cos(a), 0, radius * 0.45 * math.sin(a)),
                        (radius * 0.12, thick + 0.12, radius * 0.12), 0.02, "Bolt")
        return [m.finish()]
    return build


def rock(name, radii, n, seed, slot_top=True):
    def build():
        m = Mesh(name, ["Basalt", "Ash"], seed=seed)
        pts = blob(m.rnd, (0, 0, radii[2] * 0.7), radii, n=n, rough=0.22, zmin=-0.3)
        faces = hull(m, pts, "Basalt")
        m.bm.normal_update()
        for f in faces:
            if f.is_valid and f.normal.z > 0.75:
                f.material_index = m.slots.index("Ash")
        cols = collision_hulls(name, [[(p[0] * 0.95, p[1] * 0.95, p[2] * 0.95) for p in pts]])
        return [m.finish()] + cols
    return build


def build_columns():
    m = Mesh("SM_Magma_Columns", ["Basalt", "Ash"], seed=43)
    spots = [(0, 0, 5.5), (1.05, 0.2, 4.2), (-0.9, 0.6, 3.6), (0.3, -1.0, 4.8), (-0.6, -0.9, 2.6),
             (1.2, -1.1, 3.0), (-1.6, -0.3, 2.2), (0.6, 1.2, 2.8), (-0.4, 1.6, 1.8)]
    for x, y, h in spots:
        h *= m.rnd.uniform(0.9, 1.1)
        r = 0.62
        tilt = (m.rnd.uniform(-0.15, 0.15), m.rnd.uniform(-0.15, 0.15))
        bot = add_ring(m, poly_ring(6, r, r, -0.5, rot=30))
        top = add_ring(m, [(px + 0, py + 0, h + tilt[0] * px + tilt[1] * py) for px, py, _ in poly_ring(6, r * 0.96, r * 0.96, 0, rot=30)])
        for vv in bot + top:
            vv.co.x += x
            vv.co.y += y
        bridge(m, bot, top, "Basalt")
        cap(m, top, "Ash")
        cap(m, bot, "Basalt", up=False)
    return [m.finish(), collision_box("SM_Magma_Columns", (3.2, 3.0, 4.0), (0, 0, 2.0))]


def build_seastack():
    m = Mesh("SM_Magma_SeaStack", ["Basalt", "Ash", "Sand"], seed=47)
    levels = [(-3.0, 3.4), (0.0, 3.0), (0.6, 2.6), (3.5, 2.1), (6.0, 1.8), (8.0, 1.2), (8.6, 0.6)]
    rings = []
    for z, r in levels:
        rings.append(add_ring(m, poly_ring(7, r, r * 0.85, z, rot=m.rnd.uniform(0, 30), rnd=m.rnd, jitter=r * 0.15)))
    cap(m, rings[0], "Basalt", up=False)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        bridge(m, a, b, "Sand" if k == 0 else "Basalt")
    cap(m, rings[-1], "Ash")
    return [m.finish()]


def build_vent():
    m = Mesh("SM_Magma_Vent", ["Basalt", "Ash", "Glow"], seed=53)
    loft(m, 9, [(1.5, -0.3, "Basalt"), (1.3, 0.3, "Basalt"), (0.75, 1.2, "Ash"), (0.55, 1.25, "Ash"),
                (0.45, 0.95, "Glow"), (0.0, 0.9, "Glow")])
    for v in m.bm.verts:
        if 0.0 < v.co.z < 1.3:
            v.co.x += m.rnd.uniform(-0.08, 0.08)
            v.co.y += m.rnd.uniform(-0.08, 0.08)
    return [m.finish(triangulate=True), collision_box("SM_Magma_Vent", (2.2, 2.2, 1.2), (0, 0, 0.5))]


def build_tree():
    m = Mesh("SM_Magma_Tree", ["Charred", "Ember"], seed=59)
    limb(m, [(0, 0, -0.3), (0.05, 0, 1.6), (-0.1, 0.1, 3.0), (0.2, 0.0, 4.3)], [0.36, 0.28, 0.2, 0.1], "Charred", n=6)
    branches = [[(0, 0.05, 2.2), (0.8, 0.4, 3.0), (1.5, 0.5, 3.4)], [(-0.05, 0.05, 2.7), (-0.9, -0.3, 3.4), (-1.4, -0.7, 4.0)],
                [(0.1, 0, 3.4), (0.4, -0.8, 4.0), (0.5, -1.2, 4.6)], [(0.0, 0.1, 1.7), (-0.6, 0.7, 2.2), (-1.0, 1.0, 2.4)]]
    for b in branches:
        limb(m, b, [0.14, 0.08, 0.04], "Charred", n=5)
    for z in (0.6, 1.3, 2.1):                                  # glowing cracks in the trunk
        chamfer_box(m, (0.26, 0, z), (0.12, 0.08, 0.35), 0.02, "Ember")
    return [m.finish(), collision_box("SM_Magma_Tree", (0.6, 0.6, 3.0), (0, 0, 1.5))]


def frond(m, base, angle, length, droop, width, slot, tip_slot):
    """One leaf: a shallow V strip that arches out and down."""
    ca, sa = math.cos(angle), math.sin(angle)
    rows = []
    n = 5
    for i in range(n + 1):
        t = i / n
        r = length * t
        z = base[2] + math.sin(t * math.pi * 0.8) * length * 0.45 - droop * t * t
        w = width * math.sin(math.pi * min(0.98, t * 0.9 + 0.08))
        c = Vector((base[0] + ca * r, base[1] + sa * r, z))
        side = Vector((-sa, ca, 0))
        rows.append([m.bm.verts.new(c + side * w), m.bm.verts.new(c + Vector((0, 0, 0.04))), m.bm.verts.new(c - side * w),
                     m.bm.verts.new(c - Vector((0, 0, 0.03)))])
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        sl = tip_slot if i >= n - 1 else slot
        for k in range(4):
            m.face([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]], sl)
    m.face(rows[-1][::-1], tip_slot)
    m.face(rows[0], slot)


def build_fern():
    m = Mesh("SM_Magma_Fern", ["Leaf", "LeafTip"], seed=61)
    for k in range(8):
        a = 2 * math.pi * k / 8 + m.rnd.uniform(-0.2, 0.2)
        frond(m, (0, 0, 0.05), a, m.rnd.uniform(0.9, 1.25), m.rnd.uniform(0.15, 0.3), 0.24, "Leaf", "LeafTip")
    return [m.finish()]


def build_grass():
    m = Mesh("SM_Magma_Grass", ["Grass", "GrassTip"], seed=67)
    for k in range(9):
        a = m.rnd.uniform(0, 2 * math.pi)
        r = m.rnd.uniform(0.0, 0.25)
        x, y = r * math.cos(a), r * math.sin(a)
        h = m.rnd.uniform(0.45, 0.85)
        lean = Vector((math.cos(a), math.sin(a), 0)) * m.rnd.uniform(0.1, 0.3)
        base = add_ring(m, poly_ring(3, 0.06, 0.06, 0.0, rot=m.rnd.uniform(0, 120)))
        for vv in base:
            vv.co.x += x
            vv.co.y += y
        mid = add_ring(m, [(p.co.x + lean.x * 0.5 - (p.co.x - x) * 0.4, p.co.y + lean.y * 0.5 - (p.co.y - y) * 0.4, h * 0.55)
                           for p in base])
        tip = m.bm.verts.new((x + lean.x, y + lean.y, h))
        bridge(m, base, mid, "Grass")
        for i in range(3):
            m.face([mid[i], mid[(i + 1) % 3], tip], "GrassTip")
        cap(m, base, "Grass", up=False)
    return [m.finish()]


def build_shrub():
    m = Mesh("SM_Magma_Shrub", ["Bush", "BushLight", "Berry"], seed=71)
    for c, r in [((0, 0, 0.55), (0.75, 0.7, 0.55)), ((0.55, 0.3, 0.4), (0.5, 0.5, 0.4)), ((-0.5, 0.2, 0.42), (0.55, 0.5, 0.42))]:
        faces = hull(m, blob(m.rnd, c, r, n=12, zmin=0.0), "Bush")
        m.bm.normal_update()
        for f in faces:
            if f.is_valid and f.normal.z > 0.6:
                f.material_index = m.slots.index("BushLight")
    for k in range(14):                                        # red berries scattered over the top
        a = m.rnd.uniform(0, 2 * math.pi)
        r = m.rnd.uniform(0.2, 0.62)
        z = 0.55 + 0.5 * math.sqrt(max(0.0, 1 - (r / 0.75) ** 2))
        chamfer_box(m, (r * math.cos(a), 0.9 * r * math.sin(a), z), (0.08, 0.08, 0.08), 0.02, "Berry")
    return [m.finish()]


def build_pebbles():
    m = Mesh("SM_Magma_Pebbles", ["Basalt", "Ash"], seed=73)
    for k in range(6):
        x, y = m.rnd.uniform(-0.9, 0.9), m.rnd.uniform(-0.9, 0.9)
        s = m.rnd.uniform(0.12, 0.3)
        hull(m, blob(m.rnd, (x, y, 0.0), (s, s * 0.8, s * 0.6), n=8, zmin=-0.1), "Basalt" if k % 2 else "Ash")
    return [m.finish()]


def build_brazier():
    m = Mesh("SM_Magma_Brazier", ["Stone", "StoneDark", "Coal", "Flame"], seed=79)
    loft(m, 8, [(0.45, 0.0, "StoneDark"), (0.4, 0.2, "Stone"), (0.26, 0.3, "Stone"), (0.24, 0.85, "Stone"),
                (0.3, 0.9, "StoneDark"), (0.62, 1.15, "StoneDark"), (0.66, 1.3, "StoneDark"), (0.55, 1.3, "Coal"),
                (0.0, 1.22, "Coal")], turn=22.5)
    for k, (h, r, off) in enumerate([(1.0, 0.36, 0.0), (0.7, 0.22, 0.18), (0.6, 0.2, -0.2)]):
        a = 2.1 * k
        cx, cy = off * math.cos(a), off * math.sin(a)
        loft(m, 5, [(r, 1.22, "Flame"), (r * 0.8, 1.22 + h * 0.4, "Flame"), (0.02, 1.22 + h, "Flame")],
             centre=(cx, cy), turn=m.rnd.uniform(0, 72))
    return [m.finish(), collision_box("SM_Magma_Brazier", (0.9, 0.9, 1.3), (0, 0, 0.65))]


def build_pillar():
    m = Mesh("SM_Magma_Pillar", ["Sandstone", "SandstoneDark"], seed=83)
    chamfer_box(m, (0, 0, 0.2), (1.1, 1.1, 0.4), 0.06, "SandstoneDark", jitter=0.03)
    ring = poly_ring(8, 0.4, 0.4, 0.4, rot=22.5)
    top = [(x, y, 2.6 + 0.5 * (x + y) + m.rnd.uniform(-0.15, 0.15)) for x, y, _ in poly_ring(8, 0.38, 0.38, 0, rot=22.5)]
    a, b = add_ring(m, ring), add_ring(m, top)
    bridge(m, a, b, "Sandstone")
    cap(m, b, "SandstoneDark")
    cap(m, a, "Sandstone", up=False)
    hull(m, blob(m.rnd, (0.9, 0.5, 0.2), (0.35, 0.3, 0.25), n=8, zmin=0.0), "Sandstone")       # fallen chunk
    return [m.finish(), collision_box("SM_Magma_Pillar", (1.0, 1.0, 2.6), (0, 0, 1.3))]


def build_rope_bridge():
    m = Mesh("SM_Magma_RopeBridge", ["Wood", "WoodDark", "Rope"], seed=89)
    length, half = 10.0, 1.3
    y = 0.15
    while y < length - 0.1:
        w = m.rnd.uniform(0.28, 0.36)
        chamfer_box(m, (m.rnd.uniform(-0.06, 0.06), y, -0.06), (2 * half, w, 0.12), 0.03,
                    "Wood" if m.rnd.random() < 0.75 else "WoodDark", jitter=0.015)
        y += w + 0.1
    for x in (-half + 0.2, half - 0.2):                    # stringers under the planks
        chamfer_box(m, (x, length / 2, -0.2), (0.16, length, 0.14), 0.03, "WoodDark")
    for x in (-half - 0.05, half + 0.05):
        for yy in (0.0, length):                         # posts at both ends
            chamfer_box(m, (x, yy, 0.25), (0.26, 0.26, 1.6), 0.05, "WoodDark", jitter=0.02)
            loft(m, 4, [(0.2, 1.05, "WoodDark"), (0.03, 1.3, "WoodDark")], centre=(x, yy), turn=45)
        sag = [(x, length * t / 8, 0.95 - 0.35 * math.sin(math.pi * t / 8)) for t in range(9)]
        for a, b in zip(sag, sag[1:]):
            beam(m, a, b, 0.045, "Rope", n=5)
        for p in sag[1:-1]:                              # hangers down to the deck
            beam(m, p, (p[0], p[1], 0.0), 0.025, "Rope", n=4)
    return [m.finish(), collision_box("SM_Magma_RopeBridge", (2 * half, length, 0.3), (0, length / 2, -0.15))]


def build_stone_bridge():
    m = Mesh("SM_Magma_StoneBridge", ["Stone", "StoneDark", "Path"], seed=97)
    length, half = 10.0, 2.4
    n = 10
    # deck with an arch underneath, lofted along Y
    prev = None
    for i in range(n + 1):
        y = -length / 2 + length * i / n
        t = i / n
        arch = -0.8 - 1.8 * ((2 * t - 1) ** 2)
        sec = [(half, y, 0.0), (-half, y, 0.0), (-half, y, arch), (half, y, arch)]
        ring = add_ring(m, sec)
        if prev:
            m.face([prev[0], prev[1], ring[1], ring[0]], "Path")
            m.face([prev[1], prev[2], ring[2], ring[1]], "Stone")
            m.face([prev[2], prev[3], ring[3], ring[2]], "StoneDark")
            m.face([prev[3], prev[0], ring[0], ring[3]], "Stone")
        else:
            m.face(ring, "Stone")
        prev = ring
    m.face(prev[::-1], "Stone")
    # parapet blocks with gaps
    for x in (-half + 0.2, half - 0.2):
        y = -length / 2 + 0.3
        while y < length / 2 - 0.5:
            w = m.rnd.uniform(0.9, 1.4)
            chamfer_box(m, (x, y + w / 2, 0.3), (0.4, w, 0.6), 0.06, "StoneDark", jitter=0.03)
            y += w + m.rnd.uniform(0.3, 0.7)
    return [m.finish(triangulate=True),
            collision_box("SM_Magma_StoneBridge", (2 * half, length, 0.6), (0, 0, -0.3))]


def build_stairs():
    m = Mesh("SM_Magma_Stairs", ["Step", "Basalt"], seed=101)
    # scaled to a 10 m rise in the map (all three flights): 24 steps make 0.42 m risers, and the last tread is flush
    # with the upper ledge (tops are exact fractions; nothing is subtracted that would grow with the scale)
    steps = 24
    for s in range(steps):
        y0, y1 = s / steps, (s + 1) / steps
        z1 = (s + 1) / steps
        chamfer_box(m, (0, (y0 + y1) / 2, (z1 - 0.3) / 2), (0.9, y1 - y0 + 0.004, z1 + 0.3), 0.004, "Basalt",
                    top_slot="Step")
    for x in (-0.5, 0.5):                                 # cheek walls, a little over the treads all the way up
        pts = [(x, 0.0, -0.3), (x, 1.0, 1.0 - 0.3), (x, 1.0, 1.03), (x, 0.0, 0.03)]
        wall = []
        for dx in (-0.07, 0.07):
            wall.append(add_ring(m, [(p[0] + dx, p[1], p[2]) for p in pts]))
        cap(m, wall[0], "Basalt", up=False)
        bridge(m, wall[0], wall[1], "Basalt")
        cap(m, wall[1], "Basalt")
    cols = collision_hulls("SM_Magma_Stairs", [[(-0.5, 0, -0.3), (0.5, 0, -0.3), (-0.5, 1, 0.7), (0.5, 1, 0.7),
                                                (-0.5, 0, 0.0), (0.5, 0, 0.0), (-0.5, 1, 1.0), (0.5, 1, 1.0)]])
    return [m.finish()] + cols


# ---- oriented boxes (track sleepers, girders) ----------------------------------------------------------------------
def obox(m, centre, xdir, ydir, size, slot):
    """A box centred at `centre` with its X along xdir and Y along ydir (both unit, not parallel); size (x, y, z)."""
    c, xd, yd = Vector(centre), Vector(xdir).normalized(), Vector(ydir)
    zd = xd.cross(yd).normalized()
    yd = zd.cross(xd).normalized()
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    v = [m.bm.verts.new(c + xd * (sx * hx) + yd * (sy * hy) + zd * (sz * hz))
         for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        m.face([v[i] for i in f], slot)


# ---- mine cart and track -------------------------------------------------------------------------------------------
GAUGE = 0.55          # half the distance between the rails, m


def build_mine_cart():
    """A wooden mine cart on iron wheels, running along +Y; origin at rail top centre. A ball sits in the tub with
    its centre 0.95 m over the rails."""
    m = Mesh("SM_Magma_MineCart", ["Wood", "WoodDark", "Iron", "IronDark"], seed=121)
    for x in (-GAUGE, GAUGE):
        for y in (-0.5, 0.5):
            n = 10
            ring = [(x - 0.07, y + 0.24 * math.cos(2 * math.pi * i / n), 0.24 + 0.24 * math.sin(2 * math.pi * i / n))
                    for i in range(n)]
            a = add_ring(m, ring)
            b = add_ring(m, [(p[0] + 0.14, p[1], p[2]) for p in ring])
            cap(m, a, "IronDark", up=False)
            bridge(m, a, b, "IronDark")
            cap(m, b, "IronDark")
        chamfer_box(m, (x, 0, 0.26), (0.1, 1.2, 0.1), 0.02, "Iron")                    # axle beams
    chamfer_box(m, (0, 0, 0.44), (1.4, 1.5, 0.14), 0.03, "WoodDark")                   # floor
    for sx in (-1, 1):                                                                 # flared sides
        chamfer_box(m, (sx * 0.72, 0, 0.82), (0.12, 1.62, 0.78), 0.03, "Wood", jitter=0.01)
    for sy in (-1, 1):
        chamfer_box(m, (0, sy * 0.79, 0.82), (1.5, 0.12, 0.78), 0.03, "Wood", jitter=0.01)
    for z in (0.58, 1.12):                                                             # iron bands
        for sx in (-1, 1):
            chamfer_box(m, (sx * 0.79, 0, z), (0.04, 1.66, 0.08), 0.01, "Iron")
        for sy in (-1, 1):
            chamfer_box(m, (0, sy * 0.86, z), (1.6, 0.04, 0.08), 0.01, "Iron")
    return [m.finish()]


def _track_samples(step):
    """Points along the track every `step` metres: (position, direction)."""
    pts = [Vector(p) for p in L.TRACK_PATH]
    out = []
    for a, b in zip(pts, pts[1:]):
        seg = b - a
        n = max(1, int(seg.length / step))
        for k in range(n):
            out.append((a.lerp(b, k / n), seg.normalized()))
    out.append((pts[-1], (pts[-1] - pts[-2]).normalized()))
    return out


def build_track():
    """The mine-cart track from the temple to the start pad (layout TRACK): two iron rails on wooden sleepers, and
    timber trestles wherever the ground drops away under it. Origin at the world origin, placed at 0, 0, 0."""
    m = Mesh("SM_Magma_Track", ["Rail", "Sleeper", "Trestle"], seed=127)
    up = Vector((0, 0, 1))
    samples = _track_samples(0.6)
    # rails: a continuous bar each side
    for side in (-1, 1):
        prev = None
        for p, d in samples:
            lat = d.cross(up).normalized() * (side * GAUGE)
            c = p + lat
            ring = [c + d.cross(up).normalized() * dx + up * dz for dx, dz in
                    ((-0.05, 0.0), (0.05, 0.0), (0.05, 0.12), (-0.05, 0.12))]
            vs = [m.bm.verts.new(q) for q in ring]
            if prev:
                for i in range(4):
                    m.face([prev[i], prev[(i + 1) % 4], vs[(i + 1) % 4], vs[i]], "Rail")
            else:
                m.face(vs[::-1], "Rail")
            prev = vs
        m.face(prev, "Rail")
    # sleepers
    acc = 0.0
    for k, (p, d) in enumerate(samples):
        if k % 1 == 0 and m.rnd.random() < 0.95:
            lat = d.cross(up).normalized()
            # from just under the rails down into the shelf the layout cuts SHELF under them
            obox(m, p - up * (L.SHELF / 2 - 0.02), lat, d, (1.6 + m.rnd.uniform(-0.05, 0.05), 0.24, L.SHELF + 0.06),
                 "Sleeper")
    # trestles every 3 m where the ground is more than 0.8 m below the rails
    for p, d in _track_samples(3.0):
        lat = d.cross(up).normalized()
        ground = min(L.height(p.x + lat.x * o, p.y + lat.y * o) for o in (-0.9, 0.0, 0.9))
        if ground > p.z - 0.45:
            continue
        foot = ground - 0.4
        for side in (-1, 1):
            top = p + lat * (side * 0.75) - up * 0.15
            leg = top + lat * (side * 0.35)
            bottom = Vector((leg.x, leg.y, L.height(leg.x, leg.y) - 0.4))
            beam(m, top, bottom, 0.11, "Trestle", n=4)
        obox(m, p - up * 0.22, lat, d, (1.9, 0.22, 0.2), "Trestle")                  # cap beam
        if p.z - foot > 2.5:                                                          # cross brace
            mid = (p.z + foot) / 2
            beam(m, p + lat * 0.85 - up * (p.z - mid + 0.6), p - lat * 0.85 - up * (p.z - mid - 0.6), 0.07,
                 "Trestle", n=4)
            obox(m, Vector((p.x, p.y, mid)), lat, d, (2.2, 0.16, 0.16), "Trestle")
    return [m.finish(recalc=False)]


def build_tunnel_arch():
    """A rock arch over the track where it cuts through the east cliffs, with a timber portal at each end. Runs
    along +Y, origin at rail top centre."""
    m = Mesh("SM_Magma_TunnelArch", ["Basalt", "Ash", "Wood"], seed=131)
    for sx in (-1, 1):
        hull(m, blob(m.rnd, (sx * 3.0, 0, 2.4), (1.6, 4.2, 3.2), n=18, zmin=-0.6), "Basalt")
    faces = hull(m, blob(m.rnd, (0, 0, 5.4), (4.4, 4.0, 1.8), n=20), "Basalt")
    m.bm.normal_update()
    for f in faces:
        if f.is_valid and f.normal.z > 0.6:
            f.material_index = m.slots.index("Ash")
    for y in (-3.6, 3.6):
        for sx in (-1, 1):
            chamfer_box(m, (sx * 1.35, y, 1.8), (0.3, 0.3, 3.6), 0.04, "Wood", jitter=0.02)
        chamfer_box(m, (0, y, 3.7), (3.2, 0.36, 0.34), 0.04, "Wood", jitter=0.02)
    return [m.finish()]


# ---- geyser field --------------------------------------------------------------------------------------------------
def build_geyser():
    """A geyser: a pale sinter mound with a hot pool in its crater and a column of steam (static). Origin at the
    foot, 7 m tall."""
    m = Mesh("SM_Magma_Geyser", ["Sinter", "SinterDark", "Hot", "Steam"], seed=137)
    loft(m, 12, [(2.4, -0.4, "SinterDark"), (2.2, 0.1, "Sinter"), (1.4, 0.65, "Sinter"), (0.85, 0.95, "Sinter"),
                 (0.7, 0.92, "Hot"), (0.1, 0.8, "Hot")])
    for v in m.bm.verts:
        if 0.0 < v.co.z < 0.75:
            v.co.x += m.rnd.uniform(-0.1, 0.1)
            v.co.y += m.rnd.uniform(-0.1, 0.1)
    z, r = 1.1, 0.5
    while z < 7.0:
        hull(m, blob(m.rnd, (m.rnd.uniform(-0.15, 0.15) + (z - 1) * 0.08, m.rnd.uniform(-0.15, 0.15), z),
                     (r, r, r * 0.9), n=10, rough=0.15), "Steam")
        z += r * 1.1
        r = min(1.5, r * 1.18)
    return [m.finish(), collision_box("SM_Magma_Geyser", (3.6, 3.6, 1.0), (0, 0, 0.3))]


# ---- foundry works -------------------------------------------------------------------------------------------------
def build_crucible():
    """A giant iron crucible tipped 38 degrees toward +X, pouring a stream of lava 9 m down. Origin at its pivot
    (the trunnions, along Y), which hang from SM_Magma_Gantry's chains."""
    m = Mesh("SM_Magma_Crucible", ["Iron", "IronDark", "Lava", "LavaHot"], seed=139)
    before = len(m.bm.verts)
    loft(m, 14, [(1.0, -1.4, "IronDark"), (1.35, -1.2, "Iron"), (1.6, 0.6, "Iron"), (1.7, 0.75, "IronDark"),
                 (1.5, 0.75, "LavaHot"), (0.0, 0.62, "LavaHot")])
    for sy in (-1, 1):                                    # trunnions
        loft_y = [(sy * 1.65, 0.0), (sy * 2.1, 0.0)]
        chamfer_box(m, (0, sy * 1.85, 0), (0.5, 0.5, 0.5), 0.06, "IronDark")
    tilt = math.radians(-38)
    c, sn = math.cos(tilt), math.sin(tilt)
    for v in list(m.bm.verts)[before:]:
        x, z = v.co.x, v.co.z
        v.co.x, v.co.z = x * c - z * sn, x * sn + z * c
    lip = Vector((1.7 * c - 0.75 * sn + 0.15, 0, 1.7 * sn + 0.75 * c))
    beam(m, lip, lip + Vector((0.35, 0, -0.6)), 0.3, "LavaHot", n=8)
    beam(m, lip + Vector((0.35, 0, -0.6)), lip + Vector((0.55, 0, -9.0)), 0.32, "Lava", n=8)
    return [m.finish()]


def build_gantry():
    """An iron gantry: two A-frames 9 m tall joined at the top, chains hanging to a crucible's trunnions 4.2 m
    below the top beam (y = +-1.85). Origin at the ground centre; the crucible hangs at z 4.8."""
    m = Mesh("SM_Magma_Gantry", ["Iron", "IronDark", "Chain", "Stone"], seed=149)
    top = 9.0
    for sy in (-1, 1):
        y = sy * 2.9
        for sx in (-1, 1):
            beam(m, (sx * 2.6, y, 0.0), (0, y, top), 0.2, "Iron", n=6)
            chamfer_box(m, (sx * 2.6, y, 0.3), (1.0, 1.0, 0.6), 0.06, "Stone")
        beam(m, (-1.3, y, top / 2), (1.3, y, top / 2), 0.12, "IronDark", n=6)
    chamfer_box(m, (0, 0, top + 0.2), (0.6, 6.6, 0.5), 0.05, "IronDark")
    for sy in (-1, 1):                                     # chains: links alternating flat and edge-on
        z = top - 0.1
        k = 0
        while z > 5.0:
            size = (0.08, 0.24, 0.34) if k % 2 else (0.24, 0.08, 0.34)
            chamfer_box(m, (0, sy * 1.85, z), size, 0.02, "Chain")
            z -= 0.26
            k += 1
    return [m.finish(), collision_box("SM_Magma_Gantry", (6.0, 6.6, 1.0), (0, 0, 0.5))]


def build_smelter():
    """A smelting furnace: a stone base, a tapering brick stack with a glowing mouth toward +X and a chimney.
    Origin at the foot, 12 m tall."""
    m = Mesh("SM_Magma_Smelter", ["Stone", "StoneDark", "Iron", "Glow"], seed=151)
    chamfer_box(m, (0, 0, 1.0), (6.0, 6.0, 2.0), 0.12, "StoneDark", jitter=0.05)
    loft(m, 8, [(2.7, 2.0, "Stone"), (2.2, 5.5, "Stone"), (1.3, 7.0, "StoneDark"), (1.1, 7.0, "StoneDark")],
         turn=22.5)
    loft(m, 8, [(0.75, 6.8, "StoneDark"), (0.7, 11.5, "StoneDark"), (0.95, 11.7, "Iron"), (0.95, 12.1, "Iron"),
                (0.5, 12.1, "Glow")], turn=22.5)
    for z in (2.6, 4.2):
        loft(m, 8, [(2.72 - (z - 2) * 0.14, z, "Iron"), (2.72 - (z - 2) * 0.14, z + 0.25, "Iron")], turn=22.5)
    chamfer_box(m, (2.45, 0, 2.9), (0.6, 1.7, 1.5), 0.08, "Glow")          # the furnace mouth
    chamfer_box(m, (2.6, 0, 3.8), (0.5, 2.3, 0.35), 0.05, "Iron")
    return [m.finish(), collision_box("SM_Magma_Smelter", (5.6, 5.6, 7.0), (0, 0, 3.5))]


def build_iron_bridge():
    """The foundry's iron bridge over the lava fall: a riveted girder bridge 12 m long along +Y, deck top at z 0,
    origin at its middle, with truss sides."""
    m = Mesh("SM_Magma_IronBridge", ["Iron", "IronDark", "Deck"], seed=157)
    length, half = 12.0, 2.5
    chamfer_box(m, (0, 0, -0.15), (2 * half, length, 0.3), 0.03, "Deck")
    for sx in (-1, 1):
        x = sx * (half - 0.1)
        chamfer_box(m, (x, 0, -0.55), (0.25, length, 0.6), 0.03, "IronDark")       # girder
        chamfer_box(m, (x, 0, 1.25), (0.2, length, 0.18), 0.03, "Iron")            # top chord
        n = 6
        for i in range(n + 1):
            y = -length / 2 + length * i / n
            beam(m, (x, y, -0.25), (x, y, 1.2), 0.07, "Iron", n=4)
            if i < n:
                y2 = -length / 2 + length * (i + 1) / n
                beam(m, (x, y, -0.25), (x, y2, 1.2), 0.05, "IronDark", n=4)
    return [m.finish(), collision_box("SM_Magma_IronBridge", (2 * half, length, 0.4), (0, 0, -0.2))]


def build_ingots():
    """A stack of gold and iron ingots on a pallet."""
    m = Mesh("SM_Magma_Ingots", ["Gold", "Iron", "Wood"], seed=163)
    chamfer_box(m, (0, 0, 0.08), (1.4, 1.0, 0.16), 0.02, "Wood")
    for layer in range(3):
        for i in range(3 - (layer > 1)):
            along = layer % 2 == 0
            off = (i - 1) * 0.42
            pos = (off, 0, 0.26 + layer * 0.2) if along else (0, off * 0.7, 0.26 + layer * 0.2)
            size = (0.34, 0.9, 0.18) if along else (1.2, 0.26, 0.18)
            chamfer_box(m, pos, size, 0.04, "Gold" if (i + layer) % 3 else "Iron")
    return [m.finish()]


# ---- crystal grotto ------------------------------------------------------------------------------------------------
def crystal(name, scale, shards, seed):
    """A crystal cluster: `shards` hexagonal prisms with points from a rocky base, `scale` times the small one."""
    def build():
        m = Mesh(name, ["Crystal", "Basalt"], seed=seed)
        hull(m, blob(m.rnd, (0, 0, 0.15 * scale), (0.9 * scale, 0.8 * scale, 0.4 * scale), n=12,
                     zmin=-0.2 * scale), "Basalt")
        for k in range(shards):
            a = m.rnd.uniform(0, 2 * math.pi)
            tilt = m.rnd.uniform(0.1, 0.6) if k else 0.05
            h = m.rnd.uniform(0.9, 1.9) * (1.4 if k == 0 else 1.0) * scale
            rr = m.rnd.uniform(0.15, 0.26) * scale
            base = Vector((0.35 * scale * math.cos(a) * (k > 0), 0.35 * scale * math.sin(a) * (k > 0), 0.2 * scale))
            d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
            u = d.orthogonal().normalized()
            v = d.cross(u)
            ring = lambda c, q: [c + (u * math.cos(2 * math.pi * i / 6) + v * math.sin(2 * math.pi * i / 6)) * q
                                 for i in range(6)]
            r0, r1 = add_ring(m, ring(base, rr)), add_ring(m, ring(base + d * h, rr * 0.95))
            tip = m.bm.verts.new(base + d * (h + rr * 1.8))
            cap(m, r0, "Crystal", up=False)
            bridge(m, r0, r1, "Crystal")
            for i in range(6):
                m.face([r1[i], r1[(i + 1) % 6], tip], "Crystal")
        return [m.finish()]
    return build


def build_rock_arch():
    """A natural stone arch spanning 12 m across X, 9 m high (7.4 m clear underneath), from overlapping boulders
    round a half circle. Origin at the ground centre."""
    m = Mesh("SM_Magma_RockArch", ["Basalt", "Ash", "Crystal"], seed=167)
    n = 16
    for k in range(n):
        th = math.pi * k / (n - 1)
        x, z = 6.0 * math.cos(th), 7.6 * math.sin(th) + 0.6
        leg = 1.0 - math.sin(th)                       # 1 at the feet, 0 at the top
        rr = 1.6 + 0.9 * leg + m.rnd.uniform(-0.15, 0.15)
        # each boulder is stretched along the arch so neighbours overlap into one band of rock
        tx, tz = -math.sin(th), math.cos(th)
        pts = blob(m.rnd, (0, 0, 0), (rr * 1.5, rr * 1.15, rr * 0.95), n=14, rough=0.22)
        pts = [(x + px * tx - pz * tz, py, max(z + px * tz + pz * tx, -0.6)) for px, py, pz in pts]
        faces = hull(m, pts, "Basalt")
        m.bm.normal_update()
        for f in faces:
            if f.is_valid and f.normal.z > 0.7:
                f.material_index = m.slots.index("Ash")
    for x in (-5.4, 5.6):                                  # crystals growing at the feet
        for k in range(3):
            a = m.rnd.uniform(0, 2 * math.pi)
            base = Vector((x + 0.8 * math.cos(a), 0.9 * math.sin(a), 0.3))
            d = Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, 1.0)).normalized()
            u = d.orthogonal().normalized()
            v = d.cross(u)
            rr, h = 0.32, m.rnd.uniform(1.6, 2.6)
            ring = lambda c, q: [c + (u * math.cos(2 * math.pi * i / 6) + v * math.sin(2 * math.pi * i / 6)) * q
                                 for i in range(6)]
            r0, r1 = add_ring(m, ring(base, rr)), add_ring(m, ring(base + d * h, rr))
            tip = m.bm.verts.new(base + d * (h + 0.55))
            cap(m, r0, "Crystal", up=False)
            bridge(m, r0, r1, "Crystal")
            for i in range(6):
                m.face([r1[i], r1[(i + 1) % 6], tip], "Crystal")
    return [m.finish()]


SPACE_SLOTS = lambda colour: {"Rim": BOARD["Rim"], "Face": mi("Board" + {"Blank":"Rim", "Loss":"Red", "Cyan":"Yellow", "Brown":"Red", "Orange":"Cyan"}.get(colour, colour)), "Icon": mi("BoardCheckDark") if colour in ("Yellow", "Cyan") else BOARD["Icon"], "Base": BOARD["Base"]}
STONE = {"Stone": mi("MagmaStone"), "StoneDark": mi("MagmaStoneDark")}
SAND = {"Sandstone": mi("MagmaSandstone"), "SandstoneDark": mi("MagmaSandstoneDark")}

ASSETS = [Asset("SM_Board_Space_" + c, build_space(c), SPACE_SLOTS(c)) for c in SPACE_COLOURS]
ASSETS += [
    Asset("SM_Board_DieGold", lambda: build_die("SM_Board_DieGold"), {"Body": mi("BoardYellow"), "Pip": mi("BoardCheckDark")}),
    Asset("SM_Board_DieSilver", lambda: build_die("SM_Board_DieSilver"), {"Body": mi("BoardRim"), "Pip": mi("BoardCheckDark")}),
    Asset("SM_Board_Die", build_die, {"Body": mi("BoardIcon"), "Pip": mi("BoardCheckDark")}),
    Asset("SM_Magma_StartArch", build_start_arch, {"Stone": mi("MagmaTotem"), "Dark": mi("MagmaTotemDark"),
                                                   "Lava": mi("MagmaLavaHot"), "Gold": mi("BoardYellow")}),
    Asset("SM_Board_StartPad", build_start_pad, {"Rim": BOARD["Rim"], "Base": ROCK["BasaltDark"]}),
    Asset("SM_Magma_Terrain", build_terrain, {"Ash": ROCK["Ash"], "Basalt": ROCK["Basalt"], "Path": mi("MagmaPath"),
                                              "Sand": mi("MagmaSand"), "Scorch": mi("MagmaScorch"),
                                              "Sinter": mi("MagmaSinter")}),
    Asset("SM_Magma_Lava", build_lava, {"Lava": mi("MagmaLava"), "LavaHot": mi("MagmaLavaHot"), "Crust": mi("MagmaCrust")}),
    Asset("SM_Magma_Sea", build_sea, {"Water": mi("MagmaWater"), "Shallow": mi("MagmaShallow"), "Mid": mi("MagmaSeaMid")}),
    Asset("SM_Magma_Foam", build_foam, {"Foam": mi("MagmaFoam")}),
    Asset("SM_Magma_Temple", build_temple, dict(SAND, Gold=mi("Gold"), Glow=mi("MagmaGlow"))),
    Asset("SM_Magma_Trophy", build_trophy, {"Gold": mi("Gold"), "Base": mi("MagmaSandstoneDark"), "Glow": mi("MagmaGlow")}),
    Asset("SM_Magma_Totem", build_totem, {"Stone": mi("MagmaTotem"), "StoneDark": mi("MagmaTotemDark"), "Glow": mi("MagmaGlow")}),
    Asset("SM_Magma_Crystal", build_crystal, {"Crystal": mi("MagmaCrystal"), "Basalt": ROCK["Basalt"]}),
    Asset("SM_Magma_Gear_Large", gear("SM_Magma_Gear_Large", 2.0, 10, 0.6), {"Gear": mi("MagmaGear"), "Bolt": mi("MagmaStoneDark")}),
    Asset("SM_Magma_Gear_Small", gear("SM_Magma_Gear_Small", 1.2, 8, 0.45), {"Gear": mi("MagmaGear"), "Bolt": mi("MagmaStoneDark")}),
    Asset("SM_Magma_Rock_A", rock("SM_Magma_Rock_A", (1.2, 1.0, 0.9), 14, 1), ROCK),
    Asset("SM_Magma_Rock_B", rock("SM_Magma_Rock_B", (0.8, 0.7, 2.2), 12, 2), ROCK),
    Asset("SM_Magma_Rock_C", rock("SM_Magma_Rock_C", (1.6, 1.2, 0.55), 12, 3), ROCK),
    Asset("SM_Magma_Columns", build_columns, ROCK),
    Asset("SM_Magma_SeaStack", build_seastack, dict(ROCK, Sand=mi("MagmaSand"))),
    Asset("SM_Magma_Vent", build_vent, dict(ROCK, Glow=mi("MagmaLavaHot"))),
    Asset("SM_Magma_Tree", build_tree, {"Charred": mi("MagmaCharred"), "Ember": mi("MagmaEmber")}),
    Asset("SM_Magma_Fern", build_fern, {"Leaf": mi("MagmaLeaf"), "LeafTip": mi("MagmaLeafTip")}),
    Asset("SM_Magma_Grass", build_grass, {"Grass": mi("MagmaGrass"), "GrassTip": mi("MagmaGrassTip")}),
    Asset("SM_Magma_Shrub", build_shrub, {"Bush": mi("MagmaBush"), "BushLight": mi("MagmaBushLight"), "Berry": mi("MagmaBerry")}),
    Asset("SM_Magma_Pebbles", build_pebbles, ROCK),
    Asset("SM_Magma_Brazier", build_brazier, dict(STONE, Coal=mi("MagmaCharred"), Flame=FIRE)),
    Asset("SM_Magma_Pillar", build_pillar, SAND),
    Asset("SM_Magma_RopeBridge", build_rope_bridge, {"Wood": mi("MagmaWood"), "WoodDark": mi("MagmaWoodDark"), "Rope": mi("MagmaRope")}),
    Asset("SM_Magma_StoneBridge", build_stone_bridge, dict(STONE, Path=mi("MagmaPath"))),
    Asset("SM_Magma_Stairs", build_stairs, {"Step": mi("MagmaPath"), "Basalt": ROCK["Basalt"]}),
    Asset("SM_Board_PlayerDie", build_player_die, {"Body": mi("BoardIcon"), "Disc": mi("BoardIcon")}),
    Asset("SM_Board_CookieJar", build_cookie_jar, {"Glass": mi("JarGlass"), "GlassDark": mi("JarGlassDark"),
                                                   "Lid": mi("BoardRed"), "Band": mi("Gold"),
                                                   "Cookie": mi("JarCookie"), "Chip": mi("JarChip")}),
    Asset("SM_Board_JarBeam", build_jar_beam, {"Beam": "/Game/BallMania/Board/Materials/M_Board_Beam"}),
    Asset("SM_Magma_MineCart", build_mine_cart, {"Wood": mi("MagmaWood"), "WoodDark": mi("MagmaWoodDark"),
                                                 "Iron": mi("MagmaIron"), "IronDark": mi("MagmaIronDark")}),
    Asset("SM_Magma_Track", build_track, {"Rail": mi("MagmaIron"), "Sleeper": mi("MagmaWoodDark"),
                                          "Trestle": mi("MagmaWood")}),
    Asset("SM_Magma_TunnelArch", build_tunnel_arch, dict(ROCK, Wood=mi("MagmaWoodDark"))),
    Asset("SM_Magma_Geyser", build_geyser, {"Sinter": mi("MagmaSinter"), "SinterDark": mi("MagmaSinterDark"),
                                            "Hot": mi("MagmaLavaHot"), "Steam": mi("MagmaSteam")}),
    Asset("SM_Magma_Crucible", build_crucible, {"Iron": mi("MagmaIron"), "IronDark": mi("MagmaIronDark"),
                                                "Lava": mi("MagmaLava"), "LavaHot": mi("MagmaLavaHot")}),
    Asset("SM_Magma_Gantry", build_gantry, {"Iron": mi("MagmaIron"), "IronDark": mi("MagmaIronDark"),
                                            "Chain": mi("MagmaIronDark"), "Stone": mi("MagmaStoneDark")}),
    Asset("SM_Magma_Smelter", build_smelter, dict(STONE, Iron=mi("MagmaIron"), Glow=mi("MagmaGlow"))),
    Asset("SM_Magma_IronBridge", build_iron_bridge, {"Iron": mi("MagmaIron"), "IronDark": mi("MagmaIronDark"),
                                                     "Deck": mi("MagmaIronDark")}),
    Asset("SM_Magma_Ingots", build_ingots, {"Gold": mi("Gold"), "Iron": mi("MagmaIron"), "Wood": mi("MagmaWoodDark")}),
    Asset("SM_Magma_CrystalBig", crystal("SM_Magma_CrystalBig", 3.2, 7, 173),
          {"Crystal": mi("MagmaCrystalBlue"), "Basalt": ROCK["Basalt"]}),
    Asset("SM_Magma_CrystalBlue", crystal("SM_Magma_CrystalBlue", 1.0, 6, 179),
          {"Crystal": mi("MagmaCrystalBlue"), "Basalt": ROCK["Basalt"]}),
    Asset("SM_Magma_RockArch", build_rock_arch, dict(ROCK, Crystal=mi("MagmaCrystalBlue"))),
]
