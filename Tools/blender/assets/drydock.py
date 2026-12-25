"""Crate Expectations' dry dock: a stone dock flooding through its gates, and the yellow crane that drops the crates.
Spec: docs/minigames/crate-expectations.md (Art). Where everything goes: Tools/crate_expectations_layout.py.

Nothing here collides except the floor. A crate cell is 1.5 x 1.5 m, a crate 1.6 m tall, so level k ends at 1.6 k.
Wall-like pieces face local +X, run along Y and have their origin at the bottom centre of the face players see. Nothing
stands in front of that face, so a piece placed on the edge of the grid never pokes into it.

  * SM_DryDock_Floor         16 x 16 x 1 m, slab joints on the 1.5 m crate grid, two drains. Origin: centre of the top.
  * SM_DryDock_Wall          4 x 12 m of stepped courses, three thin painted lines (`LineBlue`, `LineOchre`, `LineRust`).
  * SM_DryDock_WallNumbered  NOT USED: the first version, with level bands and numbers.
  * SM_DryDock_Corner        2 x 2 x 12 m pier. Origin at the bottom inner corner; the block is behind it on -X and -Y.
  * SM_DryDock_Gate          15 x 12 m pair of timber mitre gates.
  * SM_DryDock_GateSpouts    the leaks, apart so they can start with the tide. Same origin as the gate.
  * SM_DryDock_Sill          3 m of low kerb along Y: shows where an unseen wall stops the balls.
  * SM_DryDock_Water         20 x 20 m faceted sheet, flat at its edges so sheets join. Origin at the centre.
  * SM_DryDock_FoamCell      foam round one crate stack, FoamEdge 4 m of foam along a wall. Origin at the water.
  * SM_DryDock_Quay          8 x 8 x 1 m of quay paving. Origin at the centre of the top.
  * SM_DryDock_Rail          4 m of crane rail along X. Origin at the centre of its base, top at RAIL_H.
  * SM_DryDock_CraneLeg      one 14 m A-frame on two bogies, with half of each cross tie toward +X. Two make a gantry:
                             x -LEG_X yaw 0 and x +LEG_X yaw 180. Origin at the base centre between its bogies.
  * SM_DryDock_CraneBeam     20 m lattice girder along Y, 1.2 m deep, winch house on the quay end (Unreal +Y).
                             Origin at the girder's centre. Its underside rests on the legs' ties at SEAT.
  * SM_DryDock_Trolley       hangs from the girder's lower rails; winch drum. Origin at the bottom centre, its wheels
                             run on the girder when the origin is TROLLEY_DROP under the girder's underside.
  * SM_DryDock_Cable         twin falls, 1 m along -Z. Scale Z to length. Also the crane's stays.
  * SM_DryDock_Hook          block, hook and four-chain spreader. Origin at its top, crate top at -HOOK_H.
  * SM_DryDock_CrateBand1-5  NOT USED: level bands. A number now means "points here" and is only on lids and the drop square.
  * SM_DryDock_Lid           gold lid on a crate the crane dropped, LID_H thick. Origin at the centre of its underside. The next
                             three share that origin and stack on it without touching: put them all at the same point.
  * SM_DryDock_LidFill       flat square for the holder's colour (tint `Fill`): scale X and Y from 0 to 1.
  * SM_DryDock_LidNumber1-5  the points, dark with a white edge, upright for a camera looking along Unreal +Y.
  * SM_DryDock_LidX2         the last drop's "x2", on the right: slide the number X2_SHIFT to the left to make room.
  * SM_DryDock_LidShardA-C   broken planks for the burst. Origin at the middle of each.
  * SM_DryDock_DropMarker    1.5 m red and white square with a plain white middle for the points. Origin on the crate's top.
  * SM_DryDock_Bollard, SM_DryDock_Shed   quay scenery.
  * SM_Marker_YouRing, SM_Marker_YouArrow  "this ball is yours", for any fixed-camera game. Tint slot `Ring`.
"""
import math
from kit_lib import *
from dock import loft, beam
from magma import obox, hull

K = "/Game/BallMania/Art/Stylised/Kit/MI_Kit_"
def mi(n): return K + n

# (linear colour, variation, glow, roughness): the import script and the mock-up both read these
COLOURS = {
    "DryDockStone": ((.3, .245, .185), .13, .06, 1.0),
    "DryDockStoneDark": ((.19, .155, .125), .13, .03, 1.0),
    "DryDockQuay": ((.1, .092, .09), .12, 0.0, 1.0),
    "DryDockWater": ((.006, .205, .215), .1, .06, .4),
    "DryDockWaterLight": ((.01, .245, .25), .1, .06, .4),
    "DryDockFoam": ((.82, .93, .94), .02, .15, 1.0),
    "DryDockSpray": ((.3, .7, .72), .05, .1, .6),
    "DryDockCrane": ((.8, .47, .03), .06, .03, .85),
    "DryDockGold": ((1.0, .4, .004), .02, .4, .7),                  # only ever a lid: it means "points here"
    "DryDockGoldDark": ((.5, .16, .004), .04, .1, .8),
    # the crates: natural wood darker than the shared dock wood, so gold stands out, and the concept's muted teal and brick
    "DryDockCrateWood": ((.38, .185, .075), .12, 0.0, 1.0),
    "DryDockCrateWoodDark": ((.2, .09, .037), .1, 0.0, 1.0),
    "DryDockCrateTeal": ((.105, .235, .165), .12, 0.0, 1.0),
    "DryDockCrateTealDark": ((.05, .12, .085), .1, 0.0, 1.0),
    "DryDockCrateBrick": ((.27, .062, .045), .12, 0.0, 1.0),
    "DryDockCrateBrickDark": ((.14, .03, .024), .1, 0.0, 1.0),
    # thin painted lines on the far wall, and one faint tone for the side walls
    "DryDockLineBlue": ((.06, .15, .26), .15, 0.0, 1.0),
    "DryDockLineOchre": ((.46, .3, .1), .15, 0.0, 1.0),
    "DryDockLineRust": ((.32, .085, .05), .15, 0.0, 1.0),
    "DryDockLineFaint": ((.36, .3, .235), .13, .03, 1.0),
    "DryDockCream": ((.8, .7, .5), .05, .08, 1.0),
    "DryDockStripe": ((.85, .015, .02), 0.0, .35, 1.0),
    "DryDockStripeWhite": ((.95, .95, .92), 0.0, .25, 1.0),
    "DryDockHazard": ((.03, .03, .038), .04, 0.0, .9),
    "DryDockBand1": ((.25, .55, .98), .03, .2, 1.0),
    "DryDockBand2": ((.12, .72, .38), .03, .2, 1.0),
    "DryDockBand3": ((1.0, .87, .16), .03, .2, 1.0),
    "DryDockBand4": ((.42, .16, .9), .03, .2, 1.0),
    "DryDockBand5": ((1.0, .16, .42), .03, .2, 1.0),
}

# TUNE
CELL, LEVEL, LEVELS = 1.5, 1.6, 6             # towers stop at 5; the sixth wall band is only paint
WALL_H, WALL_D, STEP = 12.0, 2.0, .045       # each level of the wall stands back by STEP
BAND_H = .34                                 # painted band on the walls
QUAY = 12.0                                  # quay top above the dock floor
RAIL_H = .22
BEAM_Z = 17.0                                # the girder's centre above the dock floor
BEAM_L, BEAM_D, BEAM_W = 20.0, 1.2, 1.3
SEAT = BEAM_Z - BEAM_D / 2 - QUAY - RAIL_H   # girder underside above the leg's base: 4.18
LEG_H, LEG_X, GAUGE = 14.0, 2.3, 2.2         # leg frames at x +-LEG_X, rails at +-GAUGE from the gantry's middle
TROLLEY_DROP = .62
HOOK_H = 1.5
BAND_OUT = .76
LID_H = .08
X2_SHIFT = .3

SEG = {"a": (.1, .8, .5, 1), "b": (.4, .5, .6, .9), "c": (.4, .1, .6, .5), "d": (.1, 0, .5, .2),
       "e": (0, .1, .2, .5), "f": (0, .5, .2, .9), "g": (.1, .4, .5, .6)}


def digit(n):
    """Convex polygons of a chunky stencil digit in a .6 x 1 box, counter-clockwise."""
    def r(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if n == 1:
        return [r(.24, 0, .46, 1), [(.06, .72), (.24, .72), (.24, 1)], r(.08, 0, .62, .17)]
    if n == 4:
        return [r(.36, 0, .58, 1), r(0, .24, .7, .42), [(0, .42), (.2, .42), (.44, 1), (.24, 1)]]
    segs, ends = {2: ("abged", "tl tr bl br"), 3: ("abgcd", "tl tr bl br"), 5: ("afgcd", "tl tr bl br"),
                  6: ("afgedc", "tl tr bl br")}[n]
    out = [r(*SEG[s]) for s in segs]
    solid = {"tl": [(0, .8), (.2, .8), (.2, 1), (.1, 1), (0, .9)], "tr": [(.4, .8), (.6, .8), (.6, .9), (.5, 1), (.4, 1)],
             "bl": [(0, .1), (.1, 0), (.2, 0), (.2, .2), (0, .2)], "br": [(.4, 0), (.5, 0), (.6, .1), (.6, .2), (.4, .2)]}
    out += [solid[c] for c in ends.split()]
    joints = {2: [(.4, .4, .6, .6), (0, .4, .2, .6)], 3: [(.4, .4, .6, .6)], 5: [(0, .4, .2, .6), (.4, .4, .6, .6)],
              6: [(0, .4, .2, .6), (.4, .4, .6, .6)]}[n]
    return out + [r(*j) for j in joints]


def number(m, n, origin, across, up, height, slot):
    """Paint a digit centred at `origin`; `across` is the reader's right."""
    o, a, u = Vector(origin), Vector(across), Vector(up)
    for poly in digit(n):
        m.one_sided([o + a * ((x - .31) * height) + u * ((y - .5) * height) for x, y in poly], slot, a.cross(u))


def box(m, slot, x, y, z, w, d, h, ch=.05):
    return chamfer_box(m, (x, y, z), (w, d, h), min(ch, w * .3, d * .3, h * .3), slot)


def panel(m, y0, y1, z0, z1, x, slot, bevel=.05, deep=.09):
    """One cut stone seen from +X: a face and its four bevels, no back."""
    a = add_ring(m, [(x, y0 + bevel, z0 + bevel), (x, y1 - bevel, z0 + bevel), (x, y1 - bevel, z1 - bevel), (x, y0 + bevel, z1 - bevel)])
    b = add_ring(m, [(x - deep, y0, z0), (x - deep, y1, z0), (x - deep, y1, z1), (x - deep, y0, z1)])
    m.face(a, slot)
    bridge(m, b, a, slot)


# ---- the dock ------------------------------------------------------------------------------------------------------
def build_floor():
    m = Mesh("SM_DryDock_Floor", ["Stone", "Wet", "Iron"], seed=11)
    edges = [-8.0] + [-7.5 + CELL * i for i in range(11)] + [8.0]
    drains = {(3, 6), (8, 6)}
    g, d = .035, .05
    for i in range(12):
        for j in range(12):
            x0, x1, y0, y1 = edges[i], edges[i + 1], edges[j], edges[j + 1]
            iron = (i, j) in drains
            slot = "Wet" if iron or i in (0, 11) or j in (0, 11) or m.rnd.random() < .1 else "Stone"
            low = add_ring(m, [(x0, y0, -d), (x1, y0, -d), (x1, y1, -d), (x0, y1, -d)])
            z = -d if iron else 0
            if iron:
                m.face(low, "Wet")
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                for k in range(7):
                    box(m, "Iron", cx - .54 + .18 * k, cy, -.045, .08, 1.24, .09, .015)
                for s in (-1, 1):
                    box(m, "Iron", cx, cy + s * .62, -.045, 1.3, .1, .09, .015)
                    box(m, "Iron", cx + s * .62, cy, -.045, .1, 1.3, .09, .015)
                continue
            top = add_ring(m, [(x0 + g, y0 + g, z), (x1 - g, y0 + g, z), (x1 - g, y1 - g, z), (x0 + g, y1 - g, z)])
            m.face(top, slot)
            bridge(m, low, top, "Wet")
    r = add_ring(m, [(-8, -8, -d), (8, -8, -d), (8, 8, -d), (-8, 8, -d)])
    b = add_ring(m, [(-8, -8, -1), (8, -8, -1), (8, 8, -1), (-8, 8, -1)])
    bridge(m, b, r, "Wet")
    cap(m, b, "Wet", up=False)
    return [m.finish(recalc=False), collision_box("SM_DryDock_Floor", (16, 16, 1), (0, 0, -.5))]


LINES = {5: "LineBlue", 10: "LineOchre", 11: "LineRust"}             # painted courses on the plain wall, by row


def wall(name, numbered):
    """numbered: the first version, with level bands and numbers. Not used in the map any more."""
    m = Mesh(name, ["Stone", "StoneDark"] + (["Band1", "Band2", "Band3", "Band4", "Band5", "BandTop", "Number", "Plate"] if numbered else list(LINES.values())), seed=23)
    def face_x(z): return -STEP * int(z / LEVEL + 1e-4)
    rows = []                                                       # z0, z1, slot
    for k in range(1, LEVELS + 1):
        top = LEVEL * k
        rows += [(top - LEVEL, top - LEVEL + .58, None), (top - LEVEL + .58, top - BAND_H, None),
                 (top - BAND_H, top, "BandTop" if k == LEVELS else "Band%d" % k)]
    rows += [(9.6, 10.4, None), (10.4, 11.2, None)]
    if not numbered:                                                # calm courses with three thin lines
        rows = [(0, .8), (.8, 1.6), (1.6, 2.4), (2.4, 3.2), (3.2, 4.0), (4.0, 4.2), (4.2, 4.8), (4.8, 5.6), (5.6, 6.4), (6.4, 7.0),
                (7.0, 7.2), (7.2, 7.4), (7.4, 8.0), (8.0, 8.8), (8.8, 9.6), (9.6, 10.4), (10.4, 11.2)]
        rows = [(a, b, LINES.get(i)) for i, (a, b) in enumerate(rows)]
    for i, (z0, z1, band) in enumerate(rows):
        x = face_x(z0)
        cuts = [-1.4, 0.0 if i % 2 else -.55, 1.4] if not i % 3 else [-1.4, .5 if i % 2 else -.2, 1.4]
        for y0, y1 in zip([-2] + cuts, cuts + [2]):
            pier = y0 == -2 or y1 == 2
            back = 0 if pier else .1
            wet = z1 < LEVEL * 1.1 or m.rnd.random() < (.07 if numbered else .04)
            slot = band or ("StoneDark" if wet else "Stone")
            panel(m, y0, y1, z0, z1, x - back - m.rnd.uniform(0, .025), slot, .02 if band else .045)
        # ledge behind the row's top, so no gap shows where the next course stands back
        m.one_sided([(x - .02, -2, z1 - .012), (x - .02, 2, z1 - .012), (x - .4, 2, z1 - .012), (x - .4, -2, z1 - .012)], band or "StoneDark", (0, 0, 1))
        m.one_sided([(x - .12, -2, z0), (x - .12, 2, z0), (x - .12, 2, z1), (x - .12, -2, z1)], "StoneDark", (1, 0, 0))
    box(m, "StoneDark", -1.24, 0, 5.6, 1.48, 4, 11.2, .01)          # the body: nothing shows between two sections
    x = face_x(11.2)
    for y0, y1 in ((-2, -.05), (-.05, 2)):                            # coping
        box(m, "Stone", -WALL_D / 2 + (x + .06) / 2 + .0, (y0 + y1) / 2, 11.6, WALL_D + x + .06, y1 - y0 - .02, .8, .1)
    if numbered:
        for k in range(1, LEVELS + 1):
            z, x = LEVEL * k - BAND_H - .56, face_x(LEVEL * (k - .5))
            box(m, "Plate", x - .06, 0, z, .16, 1.12, 1.12, .04)
            number(m, k, (x + .026, 0, z), (0, 1, 0), (0, 0, 1), .86, "Number")
    return [m.finish(recalc=False)]


def build_corner():
    m = Mesh("SM_DryDock_Corner", ["Stone", "StoneDark"], seed=31)
    z = 0
    for i, h in enumerate((1.6, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6)):
        box(m, "StoneDark" if i == 0 else "Stone", -1, -1, z + h / 2, 2, 2, h - .02, .05)
        z += h
    box(m, "StoneDark", -1, -1, 5.6, 1.96, 1.96, 11.2, .01)           # straight and solid, so no sky shows where the walls lean back
    box(m, "Stone", -1.03, -1.03, 11.6, 1.94, 1.94, .8, .1)
    return [m.finish()]


GATE_IN = 1.3                                                      # how far the mitre points out to sea


def leaf(s, y):
    """x of a gate leaf's face at distance y from the middle."""
    return -.55 - GATE_IN * (1 - abs(y) / 7.5)


def build_gate():
    m = Mesh("SM_DryDock_Gate", ["Wood", "WoodLight", "Iron", "Stone"], seed=41)
    t = Vector((GATE_IN, 7.5, 0)).normalized()
    for s in (-1, 1):
        along = Vector((t.x, s * t.y, 0))
        out = Vector((t.y, -s * t.x, 0))                           # toward the dock
        L = 7.5 / t.y
        foot = Vector((-.55 - GATE_IN, 0, 0))
        def at(d, z, o=0.0): return foot + along * d + out * o + Vector((0, 0, z))
        n = 14
        for i in range(n):                                          # upright planks
            w = (L - .2) / n
            h = 11.3 + m.rnd.uniform(-.06, .06)
            obox(m, at(.05 + w * (i + .5), h / 2, m.rnd.uniform(-.02, .02)), along, out, (w - .035, .3, h), "WoodLight" if m.rnd.random() < .12 else "Wood")
        obox(m, at(L / 2, 5.6, -.16), along, out, (L - .1, .1, 11.1), "Wood")
        for k in range(1, LEVELS + 1):                              # plain timber rails
            obox(m, at(L / 2, LEVEL * k - .225, .24), along, out, (L - .16, .2, .45), "Wood")
            for d in (.9, 3.8, 6.7):
                obox(m, at(d, LEVEL * k - .225, .37), along, out, (.34, .08, .56), "Iron")
        for d in (.16, L - .2):                                     # meeting and heel posts
            obox(m, at(d, 5.7, .2), along, out, (.34, .5, 11.4), "Wood")
        for z0, z1, d0, d1 in ((9.4, 1.8, .5, L - .5),):               # one long iron tie per leaf
            a, b = at(d0, z0, .4), at(d1, z1, .4)
            v = (b - a)
            obox(m, (a + b) / 2, v.normalized(), out, (v.length, .07, .2), "Iron")
        obox(m, at(L / 2, 11.5, .25), along, out, (L, 1.0, .16), "WoodLight")     # walkway and rail
        for i in range(6):
            obox(m, at(.4 + (L - .8) * i / 5, 12.05, -.18), along, out, (.08, .08, 1.0), "Iron")
        for z in (12.1, 12.52):
            obox(m, at(L / 2, z, -.18), along, out, (L - .6, .06, .07), "Iron")
        box(m, "Stone", -1.2, s * 7.42, 5.95, 1.7, .5, 11.9, .08)  # quoins the leaves close against
    box(m, "Stone", -1.35, 0, .12, 2.5, 14.4, .24, .06)
    return [m.finish()]


def build_spouts():
    """Each leak is a fan of thin falls that spreads on the way down and ends in a heap of foam."""
    m = Mesh("SM_DryDock_GateSpouts", ["Water", "Foam"], seed=43)
    for y, z, w, throw in ((0, 6.9, .5, 1.5), (-2.6, 4.9, .34, 1.1), (3.4, 5.4, .4, 1.2), (5.6, 3.4, .3, .9), (-5.2, 6.2, .36, 1.2)):
        x0, strands = leaf(0, y) + .36, 5
        for q in range(strands):
            u = q - (strands - 1) / 2
            reach, drop = throw * m.rnd.uniform(.72, 1.05), z - m.rnd.uniform(-.1, .12)
            rows = []
            for i in range(7):
                f = i / 6
                yy = y + u * w * (.2 + .34 * f)
                wide = w * (.13 + .17 * f)
                x, zz = x0 + reach * f, drop * (1 - f * f)
                rows.append(add_ring(m, [(x + .07, yy, zz + .05), (x, yy + wide, zz), (x - .05, yy, zz - .02), (x, yy - wide, zz)]))
            cap(m, rows[0], "Foam", up=False)
            for a, c in zip(rows, rows[1:]):
                bridge(m, a, c, "Foam" if q % 2 else "Water")
            cap(m, rows[-1], "Foam")
        for q in range(4):                                          # foam heap, kept above any water level by the Blueprint
            cx, cy, rr = x0 + throw * m.rnd.uniform(.8, 1.15), y + (q - 1.5) * w * .6, w * m.rnd.uniform(.4, .65)
            hull(m, [(cx + rr * math.cos(k * 1.05) * (1 - .45 * t), cy + rr * math.sin(k * 1.05) * (1 - .45 * t), rr * .7 * t) for k in range(6) for t in (0, 1)], "Foam")
    return [m.finish()]


def build_sill():
    m = Mesh("SM_DryDock_Sill", ["Stone", "StoneDark"], seed=47)
    for i, s in enumerate(("Stone", "StoneDark")):
        box(m, s, -.22, -.75 + 1.5 * i, .14, .44, 1.47, .32, .07)
    return [m.finish()]


def build_water():
    """Ripple facets. The rim is flat and evenly spaced, so two sheets join without a gap."""
    m = Mesh("SM_DryDock_Water", ["Water", "WaterLight"], seed=53)
    n, s = 12, 20 / 12
    v = [[m.bm.verts.new((-10 + s * i + (0 if i in (0, n) or j in (0, n) else m.rnd.uniform(-.45, .45)),
                          -10 + s * j + (0 if i in (0, n) or j in (0, n) else m.rnd.uniform(-.45, .45)),
                          0 if i in (0, n) or j in (0, n) else m.rnd.uniform(-.09, .09))) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            a, b, c, d = v[i][j], v[i + 1][j], v[i + 1][j + 1], v[i][j + 1]
            for tri in (((a, b, c), (a, c, d)) if m.rnd.random() < .5 else ((a, b, d), (b, c, d))):
                m.face(tri, "WaterLight" if m.rnd.random() < .16 else "Water")
    return [m.finish(recalc=False)]


def foam_strip(m, inner, outer, closed):
    n = len(inner)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        m.one_sided([inner[i], outer[i], outer[j], inner[j]], "Foam", (0, 0, 1))


def build_foam_cell():
    m = Mesh("SM_DryDock_FoamCell", ["Foam"], seed=59)
    inner, outer, h = [], [], .73
    for side in range(4):
        a = math.pi / 2 * side
        c, s = round(math.cos(a)), round(math.sin(a))
        for i in range(5):
            t = -1 + 2 * i / 5
            w = h + (.13 if i == 0 else m.rnd.uniform(.06, .2))
            p, q = (h, h * t), (w, (w if i == 0 else h) * t)
            for lst, (x, y) in ((inner, p), (outer, q)):
                lst.append((x * c - y * s, x * s + y * c, .06))
    foam_strip(m, inner, outer, True)
    return [m.finish(recalc=False)]


def build_foam_edge():
    m = Mesh("SM_DryDock_FoamEdge", ["Foam"], seed=61)
    ys = [-2 + 4 * i / 9 for i in range(10)]
    foam_strip(m, [(-.4, y, .06) for y in ys], [(.12 if i in (0, 9) else m.rnd.uniform(.05, .26), y, .06) for i, y in enumerate(ys)], False)
    return [m.finish(recalc=False)]


def build_quay():
    m = Mesh("SM_DryDock_Quay", ["Quay", "StoneDark"], seed=67)
    cuts = [[-4, -1.2, 1.6, 4], [-4, -2.2, .7, 4], [-4, -.6, 2.4, 4]]
    ys = [-4, -1.4, 1.2, 4]
    for j in range(3):
        for i in range(3):
            x0, x1, y0, y1 = cuts[j][i], cuts[j][i + 1], ys[j], ys[j + 1]
            box(m, "StoneDark" if (i + j * 2) % 5 == 3 else "Quay", (x0 + x1) / 2, (y0 + y1) / 2, -.2, x1 - x0 - .015, y1 - y0 - .015, .4, .035)
    box(m, "StoneDark", 0, 0, -.62, 8, 8, .76, .03)
    return [m.finish()]


# ---- the crane -----------------------------------------------------------------------------------------------------
def build_rail():
    m = Mesh("SM_DryDock_Rail", ["Iron", "Wood"], seed=71)
    for i in range(5):
        box(m, "Wood", -1.6 + .8 * i, 0, .05, .26, .9, .1, .02)
    box(m, "Iron", 0, 0, .115, 4, .24, .05, .012)
    box(m, "Iron", 0, 0, .155, 4, .07, .06, .01)
    box(m, "Iron", 0, 0, RAIL_H - .025, 4, .12, .05, .015)
    return [m.finish()]


def bar(m, a, b, w, slot, face=(1, 0, 0), h=None):
    """Square steel bar between two points."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    obox(m, (a + b) / 2, d, Vector(face), ((b - a).length, w, h or w), slot)


def hazard(m, centre, xdir, ydir, w, h, n=5, lift=.004):
    """Black slashes on a yellow face: xdir across, ydir up, facing xdir x ydir."""
    c, x, y = Vector(centre), Vector(xdir), Vector(ydir)
    z = x.cross(y)
    p = w / n
    for i in range(-2, n + 2):
        poly = [(-w / 2 + p * i, -h / 2), (-w / 2 + p * (i + .5), -h / 2), (-w / 2 + p * (i + .5) + h * .6, h / 2), (-w / 2 + p * i + h * .6, h / 2)]
        out = []                                                    # clip to the width
        for lim, sgn in ((w / 2, 1), (-w / 2, -1)):
            src, out = (out or poly), []
            for k in range(len(src)):
                a, b = src[k], src[(k + 1) % len(src)]
                da, db = sgn * (a[0] - lim), sgn * (b[0] - lim)
                if da <= 0:
                    out.append(a)
                if da * db < 0:
                    t = da / (da - db)
                    out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if len(out) < 3:
                break
        if len(out) >= 3:
            clean = [q for k, q in enumerate(out) if (Vector(q) - Vector(out[k - 1])).length > 1e-4]
            if len(clean) >= 3:
                m.one_sided([c + x * u + y * v + z * lift for u, v in clean], "Hazard", z)


def leg_y(z):
    """Half the A-frame's width at height z."""
    return GAUGE + (.42 - GAUGE) * (z - .9) / (LEG_H - .9 - .3)


def build_leg():
    m = Mesh("SM_DryDock_CraneLeg", ["Crane", "Hazard", "Iron"], seed=73)
    for s in (-1, 1):
        y = s * GAUGE
        for x in (-.62, -.22, .22, .62):                            # wheels stand on the rail
            loops = [add_ring(m, [(x + .19 * math.cos(math.pi * (k + .5) / 5), y + dy, .19 + .19 * math.sin(math.pi * (k + .5) / 5)) for k in range(10)]) for dy in (-.07, .07)]
            cap(m, loops[0], "Iron")
            bridge(m, loops[0], loops[1], "Iron")
            cap(m, loops[1], "Iron", up=False)
        for dy in (-.16, .16):
            box(m, "Crane", 0, y + dy, .34, 1.9, .13, .34, .04)
        box(m, "Crane", 0, y, .6, 1.3, .52, .26, .06)
        for e in (-1, 1):
            box(m, "Iron", e * 1.02, y, .34, .16, .3, .2, .04)
            hazard(m, (e * .72, y + s * .226, .34), (-s, 0, 0), (0, 0, 1), .44, .26, 3)
        bar(m, (0, y, .7), (0, s * leg_y(LEG_H - .3), LEG_H - .3), .46, "Crane")
        # half of each tie across the gantry: the other leg brings the rest. The girder rests on the lower pair.
        ty = s * leg_y(SEAT - .2)
        box(m, "Crane", LEG_X / 2, ty, SEAT - .203, LEG_X, .4, .4, .05)
        bar(m, (.1, ty * 1.02, SEAT - 1.5), (1.15, ty, SEAT - .35), .2, "Crane", (0, 1, 0))
        hazard(m, (LEG_X / 2 + .1, ty + s * .2, SEAT - .2), (-s, 0, 0), (0, 0, 1), LEG_X - .5, .36, 6)
    for z, w in ((1.55, .34), (SEAT - .2, .4), (9.2, .28)):         # ties in the frame
        box(m, "Crane", 0, 0, z, w, 2 * leg_y(z), w, .05)
    for z0, z1 in ((1.7, SEAT - .3), (SEAT + .1, 9.1)):
        bar(m, (0, -leg_y(z0), z0), (0, leg_y(z1), z1), .17, "Crane")
        bar(m, (0, leg_y(z0), z0), (0, -leg_y(z1), z1), .165, "Crane")
    box(m, "Crane", LEG_X / 2 - .12, 0, LEG_H - .35, LEG_X + .24, .8, .7, .1)  # head and its tie
    box(m, "Iron", 0, 0, LEG_H - .04 - .05, .5, .5, .18, .05)
    for i in range(24):                                             # ladder up the outside of the frame
        z = 1.2 + .5 * i
        if z < LEG_H - 1.3:
            box(m, "Iron", -.34, -leg_y(z), z, .06, .44, .05, .01)
    for s in (-.22, .22):
        bar(m, (-.34, -leg_y(1.0) + s, 1.0), (-.34, -leg_y(LEG_H - 1.2) + s, LEG_H - 1.2), .06, "Iron")
    return [m.finish()]


def build_beam():
    m = Mesh("SM_DryDock_CraneBeam", ["Crane", "Hazard", "Iron", "Window"], seed=79)
    L, D, W = BEAM_L / 2, BEAM_D / 2, BEAM_W / 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(m, "Crane", sx * (W - .12), 0, sz * (D - .11), .24, 2 * L, .22, .03)
        box(m, "Iron", sx * (W + .05), 0, -D + .05, .14, 2 * L - .5, .06, .01)          # the trolley's rail
        n = 14
        for i in range(n):                                          # lattice sides
            y0, y1 = -L + .7 + (2 * L - 1.4) * i / n, -L + .7 + (2 * L - 1.4) * (i + 1) / n
            a, b = (-D + .15, D - .15) if i % 2 else (D - .15, -D + .15)
            bar(m, (sx * (W - .12), y0, a), (sx * (W - .12), y1, b), .13, "Crane")
        for e in (-1, 1):                                             # plated, striped ends
            box(m, "Crane", sx * (W - .06), e * (L - .75), 0, .12, 1.5, 2 * D, .02)
            hazard(m, (sx * W, e * (L - .75), 0), (0, sx, 0), (0, 0, 1), 1.46, 1.12, 4)
    for i in range(9):
        y = -L + .7 + (2 * L - 1.4) * i / 8
        for z in (-D + .1, D - .1):
            box(m, "Crane", 0, y, z, 2 * W - .3, .16, .14, .02)
    for e in (-1, 1):
        box(m, "Crane", 0, e * (L - .06), 0, 2 * W - .2, .12, 2 * D, .02)
        hazard(m, (0, e * L, 0), (-e, 0, 0), (0, 0, 1), 2 * W - .3, 1.12, 4)
        box(m, "Iron", 0, e * (L + .08), -.2, .5, .2, .3, .05)
    # winch house on the quay end (Blender -Y is Unreal +Y), inside the legs
    y = -L + 1.3
    box(m, "Crane", 0, y, D + .95, 2.1, 2.3, 1.9, .1)
    box(m, "Iron", 0, y, D + 1.96, 2.4, 2.6, .16, .05)
    for s in (-1, 1):
        m.one_sided([(s * 1.054, y - .8, D + .95), (s * 1.054, y + .8, D + .95), (s * 1.054, y + .8, D + 1.6), (s * 1.054, y - .8, D + 1.6)], "Window", (s, 0, 0))
    m.one_sided([(-.8, y + 1.154, D + .95), (.8, y + 1.154, D + .95), (.8, y + 1.154, D + 1.6), (-.8, y + 1.154, D + 1.6)], "Window", (0, 1, 0))
    return [m.finish()]


def drum(m, y0, x0, x1, r, z, slot, n=10):
    loops = [add_ring(m, [(x, y0 + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]) for x in (x0, x1)]
    cap(m, loops[0], slot)
    bridge(m, loops[0], loops[1], slot)
    cap(m, loops[1], slot, up=False)


def build_trolley():
    m = Mesh("SM_DryDock_Trolley", ["Crane", "Iron", "Hazard"], seed=83)
    X, top = BEAM_W / 2 + .25, TROLLEY_DROP + .08                    # rail top above the trolley's origin
    for s in (-1, 1):
        box(m, "Crane", s * X, 0, .46, .14, 1.6, .92, .04)
        hazard(m, (s * (X + .07), 0, .3), (0, s, 0), (0, 0, 1), 1.46, .4, 5)
        for y in (-.5, .5):
            drum(m, y, s * (BEAM_W / 2 + .0), s * (X - .06), .13, top + .13, "Iron", 8)
    for y in (-.72, .72):
        box(m, "Crane", 0, y, .12, 2 * X, .16, .24, .04)
    drum(m, 0, -.62, .62, .2, .26, "Iron")
    for x in (-.62, .62, 0):
        drum(m, 0, x - .035, x + .035, .28, .285, "Crane", 10)
    for s in (-1, 1):
        drum(m, 0, s * .6, s * X, .07, .26, "Iron", 6)
    return [m.finish()]


CABLE_X = .14


def build_cable():
    m = Mesh("SM_DryDock_Cable", ["Iron"], seed=89)
    for s in (-1, 1):
        rings = [add_ring(m, [(s * CABLE_X + .032 * math.cos(math.pi * k / 3), .032 * math.sin(math.pi * k / 3), z) for k in range(6)]) for z in (-1, 0)]
        bridge(m, rings[0], rings[1], "Iron")
        cap(m, rings[0], "Iron", up=False)
        cap(m, rings[1], "Iron")
    return [m.finish()]


def build_hook():
    m = Mesh("SM_DryDock_Hook", ["Iron", "Crane", "Hazard"], seed=97)
    pts = [(.3 * math.cos(math.pi * k / 4 + math.pi / 8), -.277 + .3 * math.sin(math.pi * k / 4 + math.pi / 8)) for k in range(8)]
    a, b = (add_ring(m, [(x, y, z) for x, z in pts]) for y in (-.13, .13))
    cap(m, a, "Crane")
    bridge(m, a, b, "Crane")
    cap(m, b, "Crane", up=False)
    for s in (-1, 1):
        hazard(m, (0, s * .13, -.29), (-s, 0, 0), (0, 0, 1), .4, .3, 3)
        box(m, "Iron", 0, s * .15, -.29, .1, .06, .1, .02)
    path = [(0, 0, -.55), (0, 0, -.68), (.13, 0, -.76), (.12, 0, -.9), (0, 0, -.96), (-.12, 0, -.9), (-.14, 0, -.8)]
    for p, q, r in zip(path, path[1:], (.07, .06, .06, .06, .055, .045)):
        beam(m, p, q, r, "Iron")
    zc = -HOOK_H
    beam(m, (0, -.2, -.9), (0, .2, -.9), .05, "Iron")
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * .72, sy * .72, zc + .16)
            beam(m, (0, sy * .12, -.9), c, .028, "Iron", 5)
            box(m, "Iron", sx * .72, sy * .72, zc + .12, .2, .2, .16, .04)
            box(m, "Crane", sx * .785, sy * .5, zc - .1, .03, .24, .36, .008)      # claws over the crate's edge
            box(m, "Crane", sx * .5, sy * .785, zc - .1, .24, .03, .36, .008)
    for s in (-1, 1):
        box(m, "Crane", s * .74, 0, zc + .07, .12, 1.6, .11, .03)
        box(m, "Crane", 0, s * .74, zc + .07, 1.6, .12, .11, .03)
    return [m.finish()]


# ---- crates --------------------------------------------------------------------------------------------------------
PLATE = (.62, .6)


def build_band(k):
    m = Mesh("SM_DryDock_CrateBand%d" % k, ["Band", "Number", "Plate"], seed=k)
    o, i, c, t = BAND_OUT, BAND_OUT - .15, .03, .014
    ring = lambda h, z: add_ring(m, [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)])
    loops = [ring(o - .03, -.25), ring(o, -.23), ring(o, t - c), ring(o - c, t), ring(i, t), ring(i - .01, -.02)]
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Band")
    for s in range(4):
        a = math.pi / 2 * s
        c, sn = round(math.cos(a)), round(math.sin(a))
        x0, x1 = o - .08, o + .014
        w, h, z = PLATE[0], PLATE[1], -.05 - PLATE[1] / 2
        if c:
            box(m, "Plate", c * (x0 + x1) / 2, 0, z, x1 - x0, w, h, .01)
        else:
            box(m, "Plate", 0, sn * (x0 + x1) / 2, z, w, x1 - x0, h, .01)
        number(m, k, (c * (x1 + .003), sn * (x1 + .003), z), (-sn, c, 0), (0, 0, 1), .5, "Number")
    return [m.finish(recalc=False)]


# ---- gold lids -----------------------------------------------------------------------------------------------------
def grow(poly, e):
    """A convex counter-clockwise polygon pushed out by e."""
    n, out = len(poly), []
    p = [Vector((x, y)) for x, y in poly]
    for i in range(n):
        d0, d1 = (p[i] - p[i - 1]).normalized(), (p[(i + 1) % n] - p[i]).normalized()
        n0, n1 = Vector((d0.y, -d0.x)), Vector((d1.y, -d1.x))
        q = p[i] + (n0 + n1) * (e / (1 + n0.dot(n1)))
        out.append((q.x, q.y))
    return out


def lid_paint(m, polys, height, at=(0, 0), mid=.31):
    """Dark figures with a white edge, flat on the lid. The reader looks along Unreal +Y: their right is -X, their up Blender -Y."""
    for slot, e, z in (("Rim", .055, LID_H + .012), ("Number", 0, LID_H + .018)):
        for poly in polys:
            m.one_sided([(-((x - mid) * height + at[0]), -((y - .5) * height + at[1]), z) for x, y in grow(poly, e / height)], slot, (0, 0, 1))


def build_lid():
    m = Mesh("SM_DryDock_Lid", ["Gold", "GoldDark"], seed=111)
    box(m, "GoldDark", 0, 0, .03, 1.5, 1.5, .06, .015)
    for s in (-1, 1):
        box(m, "Gold", 0, s * .665, .044, 1.52, .19, .072, .018)
        box(m, "Gold", s * .665, 0, .044, .19, 1.12, .072, .018)
    for i in range(3):                                              # wide boards, no gap under the number's strokes to speak of
        box(m, "Gold", (i - 1) * .376, 0, .04, .368, 1.12, .07, .008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(m, "GoldDark", sx * .665, sy * .665, .078, .09, .09, .022, .008)
    return [m.finish()]


def build_lid_fill():
    m = Mesh("SM_DryDock_LidFill", ["Fill"], seed=112)
    h, c = .74, .1
    m.one_sided([(h - c, -h, LID_H + .006), (h, -h + c, LID_H + .006), (h, h - c, LID_H + .006), (h - c, h, LID_H + .006),
                 (-h + c, h, LID_H + .006), (-h, h - c, LID_H + .006), (-h, -h + c, LID_H + .006), (-h + c, -h, LID_H + .006)], "Fill", (0, 0, 1))
    return [m.finish(recalc=False)]


def build_lid_number(n):
    m = Mesh("SM_DryDock_LidNumber%d" % n, ["Number", "Rim"], seed=n)
    lid_paint(m, digit(n), 1.12)
    return [m.finish(recalc=False)]


def build_x2():
    m = Mesh("SM_DryDock_LidX2", ["Number", "Rim"], seed=7)
    cross = [[(0, .1), (.2, .1), (.5, .66), (.3, .66)], [(.3, .1), (.5, .1), (.2, .66), (0, .66)]]
    lid_paint(m, cross + [[(x + .62, y) for x, y in p] for p in digit(2)], .56, (.38, -.18), .61)
    return [m.finish(recalc=False)]


def build_shard(name, length, width, seed):
    """One snapped plank: sawn at one end, splintered at the other."""
    m = Mesh(name, ["Gold", "GoldDark"], seed=seed)
    n, h = 4, .04
    end = [length / 2 - (0 if i % 2 else .13) - m.rnd.uniform(0, .06) for i in range(n + 1)]
    pts = [(-length / 2, -width / 2)] + [(end[i], -width / 2 + width * i / n) for i in range(n + 1)] + [(-length / 2, width / 2)]
    low, top = add_ring(m, [(x, y, -h) for x, y in pts]), add_ring(m, [(x, y, h) for x, y in pts])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        m.face((low[i], low[j], top[j], top[i]), "GoldDark" if 1 <= i <= n else "Gold")
    cap(m, top, "Gold", fill=True)
    cap(m, low, "GoldDark", up=False, fill=True)
    return [m.finish()]


def build_drop_marker():
    from telegraph import clip
    m = Mesh("SM_DryDock_DropMarker", ["Red", "White"], seed=113)
    h, i, z = .75, .46, .02
    for x0, y0, x1, y1 in ((-h, -h, h, -i), (-h, i, h, h), (-h, -i, -i, i), (i, -i, h, i)):
        w = 3.0 / 11
        for k in range(11):
            d0 = -1.5 + w * k
            poly = clip(clip([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1, 1, d0 + w), -1, -1, -d0)
            poly = [q for a, q in enumerate(poly) if (Vector(q) - Vector(poly[a - 1])).length > 1e-4]
            if len(poly) >= 3:
                m.one_sided([(x, y, z) for x, y in poly], "White" if k % 2 else "Red", (0, 0, 1))
    m.one_sided([(-i, -i, z), (i, -i, z), (i, i, z), (-i, i, z)], "White", (0, 0, 1))
    return [m.finish(recalc=False)]


# ---- quay scenery --------------------------------------------------------------------------------------------------
def build_bollard():
    m = Mesh("SM_DryDock_Bollard", ["Iron"], seed=101)
    loft(m, 8, [(.3, 0, "Iron"), (.3, .07, "Iron"), (.17, .13, "Iron"), (.15, .4, "Iron"), (.27, .47, "Iron"), (.27, .55, "Iron"), (.17, .61, "Iron")], turn=22.5)
    beam(m, (0, -.3, .3), (0, .3, .3), .045, "Iron")
    return [m.finish()]


def build_shed():
    """10 m along Y, doors toward +X."""
    m = Mesh("SM_DryDock_Shed", ["Wood", "WoodDark", "Roof", "Stone", "Window"], seed=103)
    box(m, "Stone", 0, 0, .3, 6.1, 10.1, .6, .08)
    n = 20
    for s in (-1, 1):
        for i in range(n):
            y = -5 + 10 * (i + .5) / n
            obox(m, (s * 2.9 + m.rnd.uniform(-.02, .02), y, 2.3), (1, 0, 0), (0, 1, 0), (.16, 10 / n - .03, 3.6), "Wood")
    for s in (-1, 1):                                               # gable ends up to the roof
        for i in range(12):
            x = -3 + 6 * (i + .5) / 12
            h = 4.1 + (3 - abs(x)) * .56 - .5
            obox(m, (x, s * 4.9 + m.rnd.uniform(-.02, .02), .5 + h / 2), (1, 0, 0), (0, 1, 0), (.47, .16, h), "Wood")
    for s in (-1, 1):                                               # corrugated roof: ridges run down the slope
        k = 26
        slope = Vector((s * 3.5, 0, -3.5 * .56)).normalized()
        up = Vector((s * .56, 0, 1)).normalized()
        L = 4.02
        for i in range(k):
            y = -5.3 + 10.6 * (i + .5) / k
            c = Vector((0, y, 5.98)) + slope * L / 2 + up * (.05 if i % 2 else 0)
            obox(m, c, slope, Vector((0, 1, 0)), (L, 10.6 / k, .1), "Roof")
    box(m, "Roof", 0, 0, 5.98, .5, 10.7, .2, .06)
    for y in (-2.5, 2.5):                                           # two sliding doors
        box(m, "WoodDark", 3.02, y, 2.05, .12, 2.9, 3.0, .03)
        for z in (.75, 3.35):
            box(m, "Wood", 3.1, y, z, .08, 2.9, .24, .02)
        bar(m, (3.1, y - 1.3, .85), (3.1, y + 1.3, 3.25), .08, "Wood", (1, 0, 0), .2)
        box(m, "WoodDark", 3.1, y, 3.72, .2, 3.3, .14, .03)
    box(m, "WoodDark", 3.0, 0, 2.9, .1, 1.2, 1.0, .03)
    m.one_sided([(3.056, -.45, 2.55), (3.056, .45, 2.55), (3.056, .45, 3.25), (3.056, -.45, 3.25)], "Window", (1, 0, 0))
    return [m.finish()]


# ---- "your ball" markers -------------------------------------------------------------------------------------------
def build_you_ring():
    """0.7 m across: 6 cm of colour with a thin white rim either side, 2 cm thick."""
    m = Mesh("SM_Marker_YouRing", ["Ring", "Rim"], seed=107)
    n = 32
    def ring(r, z): return add_ring(m, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)])
    prof = [(.275, -.01, "Rim"), (.35, -.01, "Rim"), (.35, .01, "Rim"), (.336, .01, "Ring"), (.289, .01, "Rim"), (.275, .01, "Rim")]
    loops = [ring(r, z) for r, z, _ in prof]
    for i in range(len(prof)):
        bridge(m, loops[i], loops[(i + 1) % len(prof)], prof[i][2])
    return [m.finish()]


def build_you_arrow():
    """Tip at the origin, flat across X, so it faces a camera looking along Y."""
    m = Mesh("SM_Marker_YouArrow", ["Ring", "Rim"], seed=109)
    def arrow(e, half, slot):
        pts = [(0, 0 + e * 1.45), (.2 - e * 1.1, .2 + e * .4), (.09 - e, .2 + e * .4), (.09 - e, .4 - e), (-.09 + e, .4 - e), (-.09 + e, .2 + e * .4), (-.2 + e * 1.1, .2 + e * .4)]
        a = add_ring(m, [(x, -half, z) for x, z in pts])
        b = add_ring(m, [(x, half, z) for x, z in pts])
        bridge(m, a, b, slot)
        cap(m, a, slot, fill=True)
        cap(m, b, slot, up=False, fill=True)
    arrow(0, .035, "Rim")
    arrow(.028, .05, "Ring")
    return [m.finish()]


# ---- list ----------------------------------------------------------------------------------------------------------
STONE, DARK, IRON = mi("DryDockStone"), mi("DryDockStoneDark"), mi("Iron")
CRANE, HAZARD, WATER, FOAM = mi("DryDockCrane"), mi("DryDockHazard"), mi("DryDockWater"), mi("DryDockFoam")
WHITE, WINDOW = mi("MilkWhite"), mi("PropWindow")
WOOD, LIGHT, WDARK = mi("DockWood"), mi("DockWoodLight"), mi("DockWoodDark")
BANDS = {**{"Band%d" % k: mi("DryDockBand%d" % k) for k in range(1, 6)}, "BandTop": mi("DryDockCream")}
LID = {"Gold": mi("DryDockGold"), "GoldDark": mi("DryDockGoldDark")}
WALLS = {"Stone": STONE, "StoneDark": DARK, **BANDS}

ASSETS = [
    Asset("SM_DryDock_Floor", build_floor, {"Stone": STONE, "Wet": DARK, "Iron": IRON}),
    Asset("SM_DryDock_Wall", lambda: wall("SM_DryDock_Wall", False), {"Stone": STONE, "StoneDark": DARK, **{s: mi("DryDock" + s) for s in LINES.values()}}),
    Asset("SM_DryDock_WallNumbered", lambda: wall("SM_DryDock_WallNumbered", True), {**WALLS, "Number": WHITE, "Plate": HAZARD}),
    Asset("SM_DryDock_Corner", build_corner, {"Stone": STONE, "StoneDark": DARK}),
    Asset("SM_DryDock_Gate", build_gate, {"Wood": WDARK, "WoodLight": WOOD, "Iron": IRON, "Stone": STONE}),
    Asset("SM_DryDock_GateSpouts", build_spouts, {"Water": mi("DryDockSpray"), "Foam": FOAM}),
    Asset("SM_DryDock_Sill", build_sill, {"Stone": STONE, "StoneDark": DARK}),
    Asset("SM_DryDock_Water", build_water, {"Water": WATER, "WaterLight": mi("DryDockWaterLight")}),
    Asset("SM_DryDock_FoamCell", build_foam_cell, {"Foam": FOAM}),
    Asset("SM_DryDock_FoamEdge", build_foam_edge, {"Foam": FOAM}),
    Asset("SM_DryDock_Quay", build_quay, {"Quay": mi("DryDockQuay"), "StoneDark": DARK}),
    Asset("SM_DryDock_Rail", build_rail, {"Iron": IRON, "Wood": WDARK}),
    Asset("SM_DryDock_CraneLeg", build_leg, {"Crane": CRANE, "Hazard": HAZARD, "Iron": IRON}),
    Asset("SM_DryDock_CraneBeam", build_beam, {"Crane": CRANE, "Hazard": HAZARD, "Iron": IRON, "Window": WINDOW}),
    Asset("SM_DryDock_Trolley", build_trolley, {"Crane": CRANE, "Iron": IRON, "Hazard": HAZARD}),
    Asset("SM_DryDock_Cable", build_cable, {"Iron": IRON}),
    Asset("SM_DryDock_Hook", build_hook, {"Iron": IRON, "Crane": CRANE, "Hazard": HAZARD}),
    *[Asset("SM_DryDock_CrateBand%d" % k, (lambda k=k: build_band(k)),
            {"Band": BANDS["Band%d" % k], "Number": WHITE, "Plate": HAZARD}) for k in range(1, 6)],
    Asset("SM_DryDock_Lid", build_lid, LID),
    Asset("SM_DryDock_LidFill", build_lid_fill, {"Fill": WHITE}),
    *[Asset("SM_DryDock_LidNumber%d" % k, (lambda k=k: build_lid_number(k)), {"Number": HAZARD, "Rim": WHITE}) for k in range(1, 6)],
    Asset("SM_DryDock_LidX2", build_x2, {"Number": HAZARD, "Rim": WHITE}),
    *[Asset("SM_DryDock_LidShard" + n, (lambda n=n, a=a: build_shard("SM_DryDock_LidShard" + n, *a)), LID)
      for n, a in (("A", (.7, .22, 114)), ("B", (.55, .26, 115)), ("C", (.4, .19, 116)))],
    Asset("SM_DryDock_DropMarker", build_drop_marker, {"Red": mi("DryDockStripe"), "White": mi("DryDockStripeWhite")}),
    Asset("SM_DryDock_Bollard", build_bollard, {"Iron": IRON}),
    Asset("SM_DryDock_Shed", build_shed, {"Wood": WOOD, "WoodDark": WDARK, "Roof": mi("DuelBlue"), "Stone": STONE, "Window": WINDOW}),
    Asset("SM_Marker_YouRing", build_you_ring, {"Ring": WHITE, "Rim": WHITE}),
    Asset("SM_Marker_YouArrow", build_you_arrow, {"Ring": WHITE, "Rim": WHITE}),
]
NO_COLLISION = [a.name for a in ASSETS if a.name != "SM_DryDock_Floor"]
EXTRA_COLOURS = {**COLOURS, "Iron": ((.147, .178, .254),), "DockWood": ((.694, .352, .133),), "DockWoodLight": ((.863, .533, .231),),
                 "DockWoodDark": ((.332, .147, .063),), "MilkWhite": ((.965, .896, .738),), "DuelBlue": ((.028, .159, .672),)}   # previews only
