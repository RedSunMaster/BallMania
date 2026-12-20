"""Arcade pack: a giant pinball table and a pier arcade (general purpose; the ball IS the pinball).

Used for Ball in Play (pinball table) and Roll Up, Roll Up (pier arcade alleys with ringed holes). Pop bumpers are the
existing SM_Bumper / SM_Bumper_Bar; the pier around the alleys comes from props_carnival and props_harbour.
Glossy plastic (PropArcadeGloss*), chrome on PropMetal, light inserts on PropGlow*. Front faces +X unless said.
The table blocks out on a 4 m grid: playfield tiles are 4 x 4, rails 4 m long, the curve has a 4 m radius.

  * SM_Arcade_Flipper          2.42 x 0.63 x 0.53  tapered bat with a red rubber band and a chrome hinge cap. The bat
                                                   points along +X from the hinge (bat floats 2 cm up); it is symmetric about XZ, so the same
                                                   mesh is the left or right flipper (rotate it). Origin on the hinge
                                                   axle at the playfield (spin about Z). Collision: 1 hull.
  * SM_Arcade_Slingshot        1.24 x 1.97 x 0.67   triangular kicker, the 2 m rubber kick face toward +X, apex at -X
                                                   leaning to -Y (mirror Y for the other side), chrome corner posts, pink
                                                   light insert on top. Origin at the centre of the foot. Collision: 1 hull.
  * SM_Arcade_DropTarget       0.24 x 0.86 x 0.6   one drop target, yellow face toward +X with a black spot. Place in
                                                   banks of three, 0.85 m apart. Origin at the centre of the foot; drop it
                                                   along -Z by 0.6 m. Collision: box.
  * SM_Arcade_Saucer           1.2 x 1.2 x 0.42    kick-out saucer: chrome rim round a cyan-lit black cup 0.3 m deep that
                                                   holds a ball. Origin at the playfield top centre (the cup is below
                                                   z = 0: cut a hole in the playfield under it). Collision: 6 sector hulls
                                                   that follow the cup (a ball settles in it).
  * SM_Arcade_Rail_Straight    4.0 x 0.28 x 0.57   chunky chrome two-wire guide rail on dark posts, joints at x = +-2 (tiles along
                                                   X). Origin at the centre of the foot. Collision: box 4 x 0.2 x 0.6.
  * SM_Arcade_Rail_Curve       4.1 x 4.1 x 0.57    90 degree curve at 4 m radius from (4, 0) to (0, 4): meets the straight
                                                   at both ends. Origin at the curve centre on the ground. Collision: 6 hulls.
  * SM_Arcade_Plunger          1.98 x 0.83 x 0.62   shooter lane end: dark end wall with a chrome top band and a sleeve,
                                                   fat chrome spring on the rod, big red pull knob out the back (-X), red
                                                   tip at +X at ball centre height, a 2 cm dark lane plate in front with
                                                   two lit chevrons toward +X. Origin under the end wall's front
                                                   (x -0.92 .. 1.06); the ball sits on the plate at x ~ +0.7.
                                                   Collision: box (x -0.43 .. 0.43; the plate is low enough to roll on).
  * SM_Arcade_Rollover         1.53 x 3.08 x 0.46   lane-top strip: three 0.8 m lanes along X, four white dividers with red
                                                   posts at +X, a chrome-ringed lit rollover button and a lit arrow in
                                                   each lane, on a black base 4 cm high. Origin at the
                                                   centre of the foot. Collision: 4 divider boxes (the base is a ramp-free
                                                   4 cm plate the ball rolls over).
  * SM_Arcade_Playfield_Tile   4 x 4 x 0.21        glossy blue playfield panel, two yellow chevrons toward +X, a lit arrow
                                                   insert and round pink / cyan inserts. Origin at the centre of the TOP
                                                   (surface at z = 0, art stands 1 cm proud). Collision: box.
  * SM_Arcade_Playfield_Plain  4 x 4 x 0.2         the same panel without art, to fill between art tiles. Collision: box.
  * SM_Arcade_Apron            3.14 x 8 x 0.62       table bottom: sloped apron lip at -X, set back in a shallow V over the
                                                   drain, with a dark drain mouth and two yellow score cards, two rubber-edged inlane wedges, outlanes 0.55 m wide inside
                                                   low outer walls, chrome flipper mount pads at (0.55, +-2.35) for
                                                   SM_Arcade_Flipper (drain gap ~0.85 m with flippers at rest, 25 degrees
                                                   down). +X faces up the table. Origin at the centre of the foot.
                                                   Collision: 7 hulls (lip in three, two wedges, two outer walls).
  * SM_Arcade_SkeeLane         6.0 x 2.0 x 1.13    skee-ball alley along +X: wooden lane rising 0.08 -> 0.62 m, red side
                                                   rails with white caps, black foul line, three yellow chevrons, plank
                                                   lines, black kicker hump at the far
                                                   end (top 0.9 m). Origin at the lane start, centre of the foot.
                                                   Collision: 4 hulls (lane, hump, two rails).
  * SM_Arcade_SkeeTarget       2.7 x 3.5 x 3.9     ringed-hole backboard tilted 55 degrees, face toward +X (turn it 180
                                                   and set its front at the lane end): bottom 10 gutter, 20 cup inside the
                                                   yellow ring, 50 cup inside the red ring, two blue-rimmed 100 pockets in
                                                   the top corners (holes 0.56-0.6 m across, cups 0.3 m deep, numbers left
                                                   for decals), red cheeks, yellow header with bulbs. Origin on the ground
                                                   under the board (x -1.5 .. 1.2), board front edge at x 0.9, z 0.45. Collision: 14 hulls, every hole open (trigger in each cup).
  * SM_Arcade_Cabinet          1.02 x 0.83 x 1.93   upright arcade cabinet: purple body, pink sides with purple art bands,
                                                   cyan screen, pink marquee, red joystick, yellow buttons, coin door,
                                                   black kick plate.
                                                   Origin at the centre of the foot. Collision: box.
  * SM_Arcade_ClawMachine      1.37 x 1.27 x 2.6   red claw machine: open glass case (corner posts and glass glints only,
                                                   so the prizes show), heap of prize balls and a teddy, chrome claw on a
                                                   gantry, glowing header band, yellow star topper, prize chute and control
                                                   ledge at +X.
                                                   Origin at the centre of the foot. Collision: box (1.2 x 1.2 x 2.2).
"""
import math
from mathutils import Vector
from kit_lib import *
from props_palette import mi
from dock import beam
from graveyard import limb
from magma import hull, blob, ccw, prism
from props_carnival import lathe, bulb, rbox

# TUNE
FLIP_R0 = 0.27          # flipper hinge radius
FLIP_R1 = 0.11          # flipper tip radius
FLIP_L = 1.95           # hinge to tip centre
RAIL_Z = (0.2, 0.42)    # wire heights (ball centre is 0.25)
RAIL_R = 0.07           # wire radius (chunky toy rail; reads from the party camera)
CURVE_R = 4.0
SAUCER_R = 0.6
SKEE_TILT = 55.0        # skee target board angle from the ground
SKEE_W = 1.5            # half width of the target board
SKEE_LEN = 3.5          # board length up the slope
CUP_DEPTH = 0.3

NO_COLLISION = []

EXTRA_COLOURS = {
    # glossy toy plastic: the palette's paints are matte (roughness 0.85)
    "PropArcadeGlossWhite": ((0.92, 0.92, 0.9), 0.03, 0.0, 0.3),
    "PropArcadeGlossRed": ((0.85, 0.03, 0.04), 0.03, 0.0, 0.3),
    "PropArcadeField": ((0.03, 0.11, 0.6), 0.05, 0.0, 0.35),     # deep blue playfield
}


# ---- helpers -------------------------------------------------------------------------------------------------------
def convex2d(pts):
    """Convex hull of 2D points, counter-clockwise."""
    pts = sorted(set((round(x, 6), round(y, 6)) for x, y in pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 1e-9:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 1e-9:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def offset2d(pts, d):
    """Grow a counter-clockwise polygon outward by d (negative shrinks), mitred corners."""
    n, out = len(pts), []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((e1.y, -e1.x)), Vector((e2.y, -e2.x))
        q = p1 + (n1 + n2) * (d / max(0.25, 1 + n1.dot(n2)))
        out.append((q.x, q.y))
    return out


def layers(m, outline, spec, fill=False):
    """Stack of rings from `outline(offset)` (same point count for every offset), spec = [(offset, z, slot of the
    band to the next ring)], bottom up; the first slot caps the bottom, the last the top."""
    rings = [add_ring(m, [(x, y, z) for x, y in outline(off)]) for off, z, _ in spec]
    cap(m, rings[0], spec[0][2], up=False, fill=fill)
    for i in range(len(rings) - 1):
        bridge(m, rings[i], rings[i + 1], spec[i][2])
    cap(m, rings[-1], spec[-1][2], fill=fill)


def xz_prism(m, pts, y0, y1, slot, side=None, edge_slots=None):
    """Extrude an (x, z) outline (counter-clockwise seen from -Y) along Y. edge_slots[i] colours the band from point
    i to i + 1; `side` colours the two flat ends."""
    a = add_ring(m, [(x, y0, z) for x, z in pts])
    b = add_ring(m, [(x, y1, z) for x, z in pts])
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        m.face((a[i], a[j], b[j], b[i]), edge_slots[i] if edge_slots else slot)
    cap(m, a, side or slot, fill=True)
    cap(m, b, side or slot, fill=True)


def circle(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(math.radians(rot + 360.0 * i / n)), cy + r * math.sin(math.radians(rot + 360.0 * i / n)))
            for i in range(n)]


def box_pts(c, s):
    return [(c[0] + sx * s[0] / 2, c[1] + sy * s[1] / 2, c[2] + sz * s[2] / 2)
            for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def decal(m, pts, z0, z1, slot):
    """Thin raised paint / insert on a flat surface (counter-clockwise outline)."""
    prism(m, ccw(pts), z0, z1, slot)


def corner_centre(v, prev, nxt, r):
    v, a, b = Vector(v), (Vector(prev) - Vector(v)).normalized(), (Vector(nxt) - Vector(v)).normalized()
    half = math.acos(max(-1.0, min(1.0, a.dot(b)))) / 2
    return v + (a + b).normalized() * (r / math.sin(half))


# ---- pinball -------------------------------------------------------------------------------------------------------
def build_flipper():
    name = "SM_Arcade_Flipper"
    m = Mesh(name, ["Body", "Rubber", "Cap"], 1)
    pts = []
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        pts += [(FLIP_R0 * math.cos(a), FLIP_R0 * math.sin(a)), (FLIP_L + FLIP_R1 * math.cos(a), FLIP_R1 * math.sin(a))]
    out = convex2d(pts)
    layers(m, lambda off: offset2d(out, off),
           [(-0.04, 0.02, "Body"), (0.0, 0.07, "Rubber"), (0.05, 0.11, "Rubber"), (0.05, 0.31, "Rubber"),
            (0.0, 0.35, "Body"), (0.0, 0.39, "Body"), (-0.07, 0.45, "Body")])
    lathe(m, [(0.19, 0.42), (0.19, 0.49), (0.13, 0.54), (0.0, 0.545)], 8, "Cap", turn=22.5)
    col = offset2d(out, 0.02)
    return [m.finish()] + collision_hulls(name, [[(x, y, z) for x, y in col for z in (0.0, 0.45)]])


def build_slingshot():
    name = "SM_Arcade_Slingshot"
    m = Mesh(name, ["Body", "Rubber", "Light", "Post"], 2)
    tri = [(0.5, -1.2), (0.5, 1.2), (-0.7, -0.85)]
    po = PolyOutline(tri, r=0.22, rc=0.5, seg=3, step=10.0)
    ring = lambda off: [(p[0], p[1]) for p in po.ring(inset=-off)]
    layers(m, ring, [(-0.03, 0.0, "Body"), (0.0, 0.1, "Rubber"), (0.07, 0.15, "Rubber"), (0.07, 0.34, "Rubber"),
                     (0.0, 0.39, "Body"), (0.0, 0.5, "Body"), (-0.08, 0.56, "Body")])
    # light insert on top, same triangle shrunk
    ins = [(p[0], p[1]) for p in po.ring(inset=0.27)]
    decal(m, ins, 0.54, 0.575, "Light")
    for i in range(3):
        c = corner_centre(tri[i], tri[i - 1], tri[(i + 1) % 3], 0.22)
        lathe(m, [(0.12, 0.5), (0.12, 0.6), (0.09, 0.66), (0.0, 0.67)], 8, "Post", origin=(c.x, c.y, 0), turn=22.5)
    col = [(p[0], p[1], z) for p in po.ring(inset=0.02) for z in (0.0, 0.5)]
    return [m.finish()] + collision_hulls(name, [col])


def build_drop_target():
    name = "SM_Arcade_DropTarget"
    m = Mesh(name, ["Face", "Frame"], 3)
    chamfer_box(m, (0, 0, 0.03), (0.24, 0.86, 0.06), 0.015, "Frame")
    chamfer_box(m, (0, 0, 0.33), (0.18, 0.8, 0.54), 0.04, "Frame")
    chamfer_box(m, (0.09, 0, 0.35), (0.04, 0.64, 0.4), 0.012, "Face")
    m.one_sided([(0.112, y, z) for y, z in circle(0.0, 0.35, 0.1, 8, 22.5)], "Frame", (1, 0, 0))
    return [m.finish(), collision_box(name, (0.2, 0.8, 0.6), (0, 0, 0.3))]


def build_saucer():
    name = "SM_Arcade_Saucer"
    m = Mesh(name, ["Rim", "Cup", "Light"], 4)
    prof = [(0.0, -0.3), (0.2, -0.27), (0.33, -0.15), (0.38, -0.06), (0.4, -0.02), (0.42, 0.05), (0.5, 0.075),
            (SAUCER_R, 0.03), (SAUCER_R, -0.03), (0.47, -0.06), (0.32, -0.34), (0.0, -0.34)]
    band = ["Cup", "Cup", "Cup", "Light", "Rim", "Rim", "Rim", "Rim", "Rim", "Cup", "Cup"]
    lathe(m, prof, 12, lambda j, i: band[j])
    cols = []
    for k in range(6):
        pts = [(0.0, 0.0, -0.3)]
        for a in (k * 60.0, k * 60.0 + 30.0, k * 60.0 + 60.0):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            for r, z in ((SAUCER_R - 0.02, 0.06), (SAUCER_R - 0.02, -0.04), (0.4, 0.05), (0.36, -0.07),
                         (0.2, -0.28)):
                pts.append((r * ca, r * sa, z))
        cols.append(pts)
    return [m.finish()] + collision_hulls(name, cols)


def rail_post(m, x, y):
    lathe(m, [(0.15, 0.0), (0.15, 0.05), (0.095, 0.09), (0.095, 0.46), (0.12, 0.5), (0.08, 0.56), (0.0, 0.57)], 8,
          "Post", origin=(x, y, 0), turn=22.5)


def build_rail_straight():
    name = "SM_Arcade_Rail_Straight"
    m = Mesh(name, ["Rail", "Post"], 5)
    for z in RAIL_Z:
        beam(m, (-2.0, 0, z), (2.0, 0, z), RAIL_R, "Rail", n=6)
    for x in (-1.0, 1.0):
        rail_post(m, x, 0.0)
    return [m.finish(), collision_box(name, (4.0, 0.2, 0.6), (0, 0, 0.3))]


def build_rail_curve():
    name = "SM_Arcade_Rail_Curve"
    m = Mesh(name, ["Rail", "Post"], 6)
    n = 12
    for z in RAIL_Z:
        pts = [(CURVE_R * math.cos(math.radians(90.0 * i / n)), CURVE_R * math.sin(math.radians(90.0 * i / n)), z)
               for i in range(n + 1)]
        limb(m, pts, [RAIL_R] * len(pts), "Rail", n=6)
    for a in (15.0, 45.0, 75.0):
        rail_post(m, CURVE_R * math.cos(math.radians(a)), CURVE_R * math.sin(math.radians(a)))
    cols = []
    for k in range(6):
        pts = []
        for a in (15.0 * k, 15.0 * (k + 1)):
            for r in (CURVE_R - 0.1, CURVE_R + 0.1):
                for z in (0.0, 0.6):
                    pts.append((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z))
        cols.append(pts)
    return [m.finish()] + collision_hulls(name, cols)


def build_plunger():
    name = "SM_Arcade_Plunger"
    m = Mesh(name, ["Housing", "Spring", "Knob", "Light"], 7)
    zc = 0.27
    # end wall of the shooter lane with a sleeve the rod runs through
    chamfer_box(m, (-0.32, 0, 0.31), (0.26, 0.8, 0.62), 0.05, "Housing", jitter=0.004)
    chamfer_box(m, (-0.13, 0, zc), (0.16, 0.34, 0.34), 0.04, "Housing")
    # chrome trim band round the top of the end wall
    chamfer_box(m, (-0.32, 0, 0.6), (0.29, 0.83, 0.05), 0.015, "Spring")
    # shooter-lane floor: two lit chevrons pointing +X where the ball sits
    chev = [(0.16, 0.0), (-0.04, 0.2), (-0.16, 0.2), (0.04, 0.0), (-0.16, -0.2), (-0.04, -0.2)]
    chamfer_box(m, (0.3, 0, 0.01), (1.5, 0.72, 0.02), 0.008, "Housing")      # 2 cm lane plate the ball sits on
    for dx in (0.62, 0.9):
        decal(m, [(x + dx, y) for x, y in chev], 0.015, 0.03, "Light")
    beam(m, (-0.6, 0, zc), (0.4, 0, zc), 0.035, "Spring", n=6)
    coil = [(0.06, 0.0)]
    for i in range(10):
        coil.append((0.14 if i % 2 == 0 else 0.085, 0.034 * (i + 1)))
    lathe(m, coil, 8, "Spring", origin=(-0.05, 0, zc), axis=(1, 0, 0))
    lathe(m, [(0.06, 0.0), (0.14, 0.02), (0.14, 0.07), (0.11, 0.09), (0.0, 0.095)], 10, "Knob",
          origin=(0.33, 0, zc), axis=(1, 0, 0))
    lathe(m, [(0.06, 0.0), (0.06, 0.04)], 8, "Spring", origin=(-0.6, 0, zc), axis=(-1, 0, 0))     # collar
    lathe(m, [(0.0, 0.0), (0.12, 0.03), (0.18, 0.12), (0.17, 0.22), (0.1, 0.28), (0.0, 0.3)], 10, "Knob",
          origin=(-0.62, 0, zc), axis=(-1, 0, 0))                                                 # pull knob
    return [m.finish(), collision_box(name, (0.86, 0.78, 0.6), (0.0, 0, 0.3))]


def build_rollover():
    name = "SM_Arcade_Rollover"
    m = Mesh(name, ["Divider", "Button", "Base", "Post", "Ring"], 8)
    chamfer_box(m, (0, 0, 0.02), (1.5, 3.0, 0.04), 0.015, "Base")
    blade = [(0.7, 0.0), (0.6, 0.075), (-0.62, 0.075), (-0.7, 0.035), (-0.7, -0.035), (-0.62, -0.075), (0.6, -0.075)]
    ys = (-1.42, -0.47, 0.47, 1.42)
    cols = []
    for y in ys:
        sh = [(x, yy + y) for x, yy in blade]
        layers(m, lambda off, sh=sh: offset2d(sh, off),
               [(0.0, 0.03, "Divider"), (0.0, 0.33, "Divider"), (-0.04, 0.4, "Divider")])
        lathe(m, [(0.1, 0.03), (0.1, 0.32), (0.13, 0.34), (0.13, 0.42), (0.09, 0.45), (0.0, 0.46)], 8, "Post",
              origin=(0.66, y, 0), turn=22.5)
        cols.append(box_pts((0, y, 0.2), (1.38, 0.14, 0.4)))
    for k in range(3):
        y = (ys[k] + ys[k + 1]) / 2
        lathe(m, [(0.3, 0.03), (0.3, 0.05), (0.25, 0.06), (0.25, 0.04)], 10, "Ring", origin=(0.05, y, 0))
        lathe(m, [(0.25, 0.03), (0.25, 0.06), (0.18, 0.1), (0.0, 0.11)], 10, "Button", origin=(0.05, y, 0))
        decal(m, [(-0.62, y + 0.22), (-0.62, y - 0.22), (-0.4, y - 0.22), (-0.3, y), (-0.4, y + 0.22)],
              0.03, 0.05, "Button")
    return [m.finish()] + collision_hulls(name, cols)


def field_slab(m):
    chamfer_box(m, (0, 0, -0.1), (4.0, 4.0, 0.2), 0.025, "Field", jitter=0.0)


def build_playfield_tile():
    name = "SM_Arcade_Playfield_Tile"
    m = Mesh(name, ["Field", "Arrow", "InsertA", "InsertB"], 9)
    field_slab(m)
    chev = [(0.55, 0.0), (0.0, 0.75), (-0.42, 0.75), (0.13, 0.0), (-0.42, -0.75), (0.0, -0.75)]
    for dx in (-0.55, 0.35):
        decal(m, [(x + dx, y) for x, y in chev], -0.005, 0.01, "Arrow")
    decal(m, [(1.75, 0.0), (1.2, 0.48), (1.2, -0.48)], -0.005, 0.012, "InsertB")
    for k, y in enumerate((-0.9, 0.0, 0.9)):
        decal(m, circle(-1.45, y, 0.24, 10), -0.005, 0.012, "InsertA" if k != 1 else "InsertB")
    for x in (-0.55, 0.25, 1.05):
        for y in (-1.45, 1.45):
            decal(m, circle(x, y, 0.13, 8, 22.5), -0.005, 0.012, "InsertA")
    return [m.finish(), collision_box(name, (4.0, 4.0, 0.2), (0, 0, -0.1))]


def build_playfield_plain():
    name = "SM_Arcade_Playfield_Plain"
    m = Mesh(name, ["Field"], 10)
    field_slab(m)
    return [m.finish(), collision_box(name, (4.0, 4.0, 0.2), (0, 0, -0.1))]


def build_apron():
    name = "SM_Arcade_Apron"
    m = Mesh(name, ["Apron", "Trim", "Card", "Drain", "Mount"], 11)
    lip = [(-1.6, -4.0), (-0.55, -4.0), (-0.55, -2.7), (-0.78, -1.3), (-0.78, 1.3), (-0.55, 2.7), (-0.55, 4.0),
           (-1.6, 4.0)]
    layers(m, lambda off: offset2d(lip, off),
           [(0.0, 0.0, "Trim"), (0.0, 0.22, "Apron"), (-0.22, 0.56, "Apron"), (-0.27, 0.6, "Apron")], fill=True)
    m.one_sided([(-0.775, -1.1, 0.03), (-0.775, 1.1, 0.03), (-0.775, 1.1, 0.2), (-0.775, -1.1, 0.2)], "Drain",
                (1, 0, 0))
    for s in (-1, 1):
        decal(m, [(-1.38, s * 2.75), (-0.9, s * 2.75), (-0.9, s * 3.75), (-1.38, s * 3.75)], 0.59, 0.615, "Card")
        wedge = [(-0.55, -3.3), (1.5, -3.3), (1.5, -3.05), (0.45, -2.75), (-0.55, -2.75)]
        if s > 0:
            wedge = ccw([(x, -y) for x, y in wedge])
        layers(m, lambda off, w=wedge: offset2d(w, off),
               [(0.0, 0.0, "Apron"), (0.0, 0.08, "Trim"), (0.04, 0.12, "Trim"), (0.04, 0.34, "Trim"),
                (0.0, 0.38, "Apron"), (0.0, 0.46, "Apron"), (-0.08, 0.52, "Apron")])
        chamfer_box(m, (0.48, s * 3.92, 0.25), (2.06, 0.16, 0.5), 0.04, "Apron", top_slot="Trim")
        lathe(m, [(0.36, 0.0), (0.36, 0.015), (0.3, 0.025), (0.0, 0.025)], 10, "Mount", origin=(0.55, s * 2.35, 0))
    decal(m, [(-1.3, -1.1), (-1.1, -1.25), (-1.1, 1.25), (-1.3, 1.1)], 0.59, 0.615, "Trim")
    cols = [[(x, y, z) for x, y in ((-1.58, -1.3), (-0.8, -1.3), (-0.8, 1.3), (-1.58, 1.3)) for z in (0.0, 0.58)]]
    for s in (-1, 1):
        cols.append([(x, s * y, z) for x, y in ((-1.58, -3.98), (-0.57, -3.98), (-0.57, -2.7), (-0.8, -1.3),
                                                (-1.58, -1.3)) for z in (0.0, 0.58)])
    for s in (-1, 1):
        w = offset2d([(-0.55, -3.3), (1.5, -3.3), (1.5, -3.05), (0.45, -2.75), (-0.55, -2.75)], -0.01)
        cols.append([(x, s * y, z) for x, y in w for z in (0.0, 0.5)])
        cols.append(box_pts((0.48, s * 3.92, 0.25), (2.04, 0.14, 0.5)))
    return [m.finish()] + collision_hulls(name, cols)


# ---- pier arcade ---------------------------------------------------------------------------------------------------
def skee_lane_z(x):
    return 0.08 + 0.09 * x


def build_skee_lane():
    name = "SM_Arcade_SkeeLane"
    m = Mesh(name, ["Lane", "Rail", "Hump", "Trim", "Arrow", "Plank"], 12)
    lane = [(0.0, 0.0), (6.0, 0.0), (6.0, skee_lane_z(6.0)), (0.0, skee_lane_z(0.0))]
    xz_prism(m, lane, -0.82, 0.82, "Lane")
    hump = [(4.9, 0.4), (6.0, 0.4), (6.0, 0.86), (5.78, 0.9), (5.5, 0.82), (5.2, 0.66)]
    xz_prism(m, hump, -0.8, 0.8, "Hump")
    rail = [(-0.02, 0.0), (6.02, 0.0), (6.02, 1.06), (-0.02, 0.5)]
    cap_ = [(-0.04, 0.47), (6.04, 1.03), (6.04, 1.11), (-0.04, 0.55)]
    cols = [[(x, y, z) for x, z in lane for y in (-0.8, 0.8)], [(x, y, z) for x, z in hump for y in (-0.8, 0.8)]]
    for s in (-1, 1):
        y0, y1 = sorted((s * 0.8, s * 1.0))
        xz_prism(m, rail, y0, y1, "Rail")
        c0, c1 = sorted((s * 0.77, s * 1.03))
        xz_prism(m, cap_, c0, c1, "Trim")
        cols.append([(x, y, z) for x, z in rail for y in (y0, y1)])
    for x0 in (1.4, 2.4, 3.4):
        chev = [(0.5, 0.0), (-0.05, 0.6), (-0.4, 0.6), (0.15, 0.0), (-0.4, -0.6), (-0.05, -0.6)]
        old = set(m.bm.verts)
        decal(m, [(x + x0, y) for x, y in chev], -0.01, 0.008, "Arrow")
        for v in m.bm.verts:
            if v not in old:
                v.co.z += skee_lane_z(v.co.x)       # lay the flat decal on the sloped lane
    for y in (-0.41, 0.0, 0.41):
        m.one_sided([(0.05, y - 0.012, skee_lane_z(0.05) + 0.003), (4.9, y - 0.012, skee_lane_z(4.9) + 0.003),
                     (4.9, y + 0.012, skee_lane_z(4.9) + 0.003), (0.05, y + 0.012, skee_lane_z(0.05) + 0.003)],
                    "Plank", (0, 0, 1))
    z = skee_lane_z(0.55) + 0.004
    m.one_sided([(0.5, -0.8, z - 0.0045), (0.62, -0.8, z + 0.0063), (0.62, 0.8, z + 0.0063), (0.5, 0.8, z - 0.0045)],
                "Hump", (0, 0, 1))
    return [m.finish()] + collision_hulls(name, cols)


def build_skee_target():
    name = "SM_Arcade_SkeeTarget"
    m = Mesh(name, ["Board", "Frame", "RingOuter", "RingInner", "RingPocket", "Hole", "Light"], 13)
    A = math.radians(SKEE_TILT)
    F = Vector((0.9, 0.0, 0.45))                       # bottom front edge of the board face
    S = Vector((-math.cos(A), 0.0, math.sin(A)))       # up the slope
    N = Vector((math.sin(A), 0.0, math.cos(A)))        # out of the face
    Y = Vector((0.0, 1.0, 0.0))
    mp = lambda u, v, h: F + Y * u + S * v + N * h
    W, L, T = SKEE_W, SKEE_LEN, 0.35
    outer = [(-W, 0.0), (W, 0.0), (W, L - 0.2), (W - 0.2, L), (-W + 0.2, L), (-W, L - 0.2)]
    cv = 2.0                                           # bullseye centre up the slope
    holes = [[(-0.83, 0.15), (0.83, 0.15), (0.95, 0.27), (0.95, 0.63), (0.83, 0.75), (-0.83, 0.75), (-0.95, 0.63),
              (-0.95, 0.27)],                          # 10 gutter
             circle(0.0, cv - 0.72, 0.29, 12, 15),     # 20
             circle(0.0, cv, 0.3, 12, 15),             # 50
             circle(-1.05, 3.1, 0.28, 12, 15),         # 100
             circle(1.05, 3.1, 0.28, 12, 15)]          # 100
    # board slab: front face with holes, cups behind each hole
    front = add_ring(m, [mp(u, v, 0) for u, v in outer])
    back = add_ring(m, [mp(u, v, -T) for u, v in outer])
    bridge(m, front, back, "Board")
    cap(m, back, "Board")
    edges = []
    loops = [front]
    for h in holes:
        lp = add_ring(m, [mp(u, v, 0) for u, v in h])
        bt = add_ring(m, [mp(u, v, -CUP_DEPTH) for u, v in h])
        bridge(m, lp, bt, "Hole")
        cap(m, bt, "Hole")
        loops.append(lp)
    for lp in loops:
        for i in range(len(lp)):
            a, b = lp[i], lp[(i + 1) % len(lp)]
            edges.append(m.bm.edges.get((a, b)) or m.bm.edges.new((a, b)))
    res = bmesh.ops.triangle_fill(m.bm, edges=edges, use_beauty=True, use_dissolve=False)
    for f in res["geom"]:
        if isinstance(f, bmesh.types.BMFace):
            f.material_index = m.slots.index("Board")

    def ring_wall(cu, cvv, r0, r1, h, n, slot):
        def lp(r, hh):
            return add_ring(m, [mp(cu + r * math.cos(math.radians(15 + 360.0 * i / n)),
                                   cvv + r * math.sin(math.radians(15 + 360.0 * i / n)), hh) for i in range(n)])
        rs = [lp(r0, 0.0), lp(r0, h), lp(r1 - 0.04, h), lp(r1, h - 0.04), lp(r1, 0.0)]
        for k in range(5):
            bridge(m, rs[k], rs[(k + 1) % 5], slot)
    ring_wall(0.0, cv, 0.3, 0.42, 0.16, 12, "RingInner")
    ring_wall(0.0, cv, 1.02, 1.14, 0.16, 24, "RingOuter")
    for u in (-1.05, 1.05):
        ring_wall(u, 3.1, 0.28, 0.37, 0.12, 12, "RingPocket")
    # gutter lip
    g = [mp(u, v, h) for u, v, h in ((-0.95, 0.75, 0.0), (0.95, 0.75, 0.0))]
    beam(m, g[0] + N * 0.04, g[1] + N * 0.04, 0.05, "RingOuter", n=6)
    # body under the board, cheeks, header
    Fp, Tp = mp(0, 0, -T), mp(0, L, -T)
    body = [(Fp.x + 0.02, 0.0), (Fp.x, Fp.z), (Tp.x, Tp.z), (-1.5, Tp.z), (-1.5, 0.0)]
    xz_prism(m, body, -W, W, "Board")
    Ft, Tt = mp(0, 0, 0.3), mp(0, L, 0.3)
    cheek = [(Ft.x, 0.0), (Ft.x, Ft.z), (Tt.x, Tt.z), (-1.5, Tt.z), (-1.5, 0.0)]
    for s in (-1, 1):
        y0, y1 = sorted((s * W, s * (W + 0.18)))
        xz_prism(m, cheek, y0, y1, "Frame")
    top = mp(0, L, 0)
    hx = top.x - 0.12
    chamfer_box(m, (hx, 0, Tt.z + 0.12), (0.26, 2 * W + 0.5, 0.62), 0.05, "RingOuter")
    for i in range(7):
        bulb(m, (hx + 0.15, -1.35 + 2.7 * i / 6, Tt.z + 0.12), r=0.08, slot="Light")
    chamfer_box(m, (-1.47, 0, Tt.z / 2), (0.08, 2 * W + 0.1, Tt.z), 0.02, "Frame")
    chamfer_box(m, (Ft.x - 0.02, 0, 0.1), (0.1, 2 * W + 0.36, 0.2), 0.03, "Frame")

    def uv_box(u0, u1, v0, v1):
        return [tuple(mp(u, v, h)) for u in (u0, u1) for v in (v0, v1) for h in (-T, 0.12)]
    cols = [uv_box(-W, W, 0.0, 0.15), uv_box(-W, -0.95, 0.15, 0.75), uv_box(0.95, W, 0.15, 0.75),
            uv_box(-W, -0.3, 0.75, 2.82), uv_box(0.3, W, 0.75, 2.82),
            uv_box(-0.3, 0.3, 0.75, cv - 1.01), uv_box(-0.3, 0.3, cv - 0.43, cv - 0.3),
            uv_box(-0.77, 0.77, cv + 0.3, L), uv_box(-W, -1.33, 2.82, L), uv_box(1.33, W, 2.82, L),
            uv_box(-W, W, 3.38, L)]
    for s in (-1, 1):
        y0, y1 = sorted((s * W, s * (W + 0.18)))
        cols.append([(x, y, z) for x, z in cheek for y in (y0, y1)])
    cols.append([(x, y, z) for x, z in body for y in (-W, W)])
    return [m.finish(triangulate=False)] + collision_hulls(name, cols)


def build_cabinet():
    name = "SM_Arcade_Cabinet"
    m = Mesh(name, ["Body", "Side", "Screen", "Stick", "Button", "Marquee", "Trim"], 14)
    prof = [(-0.45, 0.0), (0.42, 0.0), (0.42, 0.8), (0.55, 0.88), (0.55, 0.95), (0.32, 1.02), (0.24, 1.08),
            (0.1, 1.56), (0.42, 1.64), (0.42, 1.92), (-0.45, 1.88)]
    prof = [(x + m.rnd.uniform(-0.012, 0.012), z + (m.rnd.uniform(-0.012, 0.012) if z > 0 else 0.0)) for x, z in prof]
    xz_prism(m, prof, -0.4, 0.4, "Body", side="Side")
    chamfer_box(m, (prof[1][0] + 0.005, 0, 0.06), (0.03, 0.82, 0.12), 0.01, "Trim")       # kick plate
    # side art: two purple flashes on each side
    for s in (-1, 1):
        y0, y1 = sorted((s * 0.4, s * 0.415))
        for band in ([(-0.38, 0.12), (-0.18, 0.12), (0.15, 1.18), (-0.02, 1.18)],
                     [(-0.38, 0.5), (-0.3, 0.5), (-0.02, 1.36), (-0.1, 1.36)]):
            xz_prism(m, band, y0, y1, "Body")
    # screen and marquee
    a, b = Vector((0.24, 0, 1.08)), Vector((0.1, 0, 1.56))
    d = (b - a).normalized()
    nrm = Vector((d.z, 0, -d.x))                       # out of the screen slope (+X side)
    p0, p1 = a + d * 0.05 + nrm * 0.008, b - d * 0.05 + nrm * 0.008
    m.one_sided([p0 + Vector((0, -0.3, 0)), p0 + Vector((0, 0.3, 0)), p1 + Vector((0, 0.3, 0)),
                 p1 + Vector((0, -0.3, 0))], "Screen", nrm)
    m.one_sided([(0.425, -0.34, 1.68), (0.425, 0.34, 1.68), (0.425, 0.34, 1.88), (0.425, -0.34, 1.88)], "Marquee",
                (1, 0, 0))
    # coin door
    chamfer_box(m, (0.43, 0, 0.45), (0.03, 0.36, 0.34), 0.01, "Trim")
    for y in (-0.08, 0.08):
        m.one_sided([(0.4475, y - 0.03, 0.5), (0.4475, y + 0.03, 0.5), (0.4475, y + 0.03, 0.58),
                     (0.4475, y - 0.03, 0.58)], "Marquee", (1, 0, 0))
    # control panel: stick and buttons on the slope from (0.55, 0.95) to (0.32, 1.02)
    def panel(t):
        return Vector((0.55 + (0.32 - 0.55) * t, 0, 0.95 + (1.02 - 0.95) * t))
    st = panel(0.5) + Vector((0, -0.17, 0))
    lathe(m, [(0.06, -0.02), (0.06, 0.02), (0.0, 0.025)], 8, "Trim", origin=st)
    beam(m, st, st + Vector((0, 0, 0.13)), 0.018, "Trim", n=5)
    lathe(m, [(0.0, 0.0), (0.045, 0.01), (0.06, 0.05), (0.045, 0.09), (0.0, 0.1)], 8, "Stick",
          origin=st + Vector((0, 0, 0.1)))
    for i, y in enumerate((0.02, 0.14, 0.26)):
        p = panel(0.45 + 0.1 * (i % 2))
        lathe(m, [(0.045, -0.02), (0.045, 0.025), (0.035, 0.035), (0.0, 0.035)], 8, "Button",
              origin=(p.x, y, p.z))
    return [m.finish(), collision_box(name, (0.9, 0.8, 1.9), (0.0, 0, 0.95))]


def build_claw_machine():
    name = "SM_Arcade_ClawMachine"
    m = Mesh(name, ["Body", "Glass", "Claw", "PrizeA", "PrizeB", "PrizeC", "Light", "Chute"], 15)
    rnd = m.rnd
    H0, H1 = 0.9, 1.9
    chamfer_box(m, (0, 0, H0 / 2), (1.2, 1.2, H0), 0.05, "Body", jitter=0.003)
    m.one_sided([(0.607, 0.08, 0.28), (0.607, 0.46, 0.28), (0.607, 0.46, 0.62), (0.607, 0.08, 0.62)], "Chute",
                (1, 0, 0))
    m.one_sided([(0.607, -0.38, 0.5), (0.607, -0.12, 0.5), (0.607, -0.12, 0.56), (0.607, -0.38, 0.56)], "Light",
                (1, 0, 0))
    # control ledge with stick and button
    chamfer_box(m, (0.63, 0, H0 - 0.04), (0.2, 1.1, 0.08), 0.02, "Body")
    st = Vector((0.66, -0.2, H0))
    beam(m, st, st + Vector((0, 0, 0.12)), 0.018, "Claw", n=5)
    lathe(m, [(0.0, 0.0), (0.045, 0.01), (0.055, 0.05), (0.04, 0.09), (0.0, 0.1)], 8, "Body",
          origin=st + Vector((0, 0, 0.1)))
    lathe(m, [(0.06, -0.01), (0.06, 0.03), (0.0, 0.035)], 8, "Light", origin=(0.66, 0.15, H0))
    # glass case: corner posts, top and bottom rails, glints
    for sx in (-1, 1):
        for sy in (-1, 1):
            chamfer_box(m, (sx * 0.56, sy * 0.56, (H0 + H1) / 2), (0.08, 0.08, H1 - H0), 0.015, "Body")
    for s in (-1, 1):
        for z in (H0 + 0.03, H1 - 0.03):
            chamfer_box(m, (s * 0.56, 0, z), (0.06, 1.12, 0.06), 0.01, "Body")
            chamfer_box(m, (0, s * 0.56, z), (1.12, 0.06, 0.06), 0.01, "Body")
    for side in range(4):
        ang = math.radians(90 * side)
        ax, ay = math.cos(ang), math.sin(ang)      # face normal
        tx, ty = -ay, ax                           # along the face
        for t0, w in ((-0.44, 0.09), (-0.3, 0.04)):        # short streaks in one upper corner: no X through the case
            pts2 = [(t0, H1 - 0.5), (t0 + w, H1 - 0.5), (t0 + w + 0.2, H1 - 0.12), (t0 + 0.2, H1 - 0.12)]
            q = [Vector((ax * 0.55 + tx * t, ay * 0.55 + ty * t, z)) for t, z in pts2]
            n = Vector((ax, ay, 0))
            m.one_sided(q, "Glass", n)
            m.one_sided(q[::-1], "Glass", -n)
    # header with light band
    chamfer_box(m, (0, 0, H1 + 0.15), (1.24, 1.24, 0.3), 0.04, "Body")
    chamfer_box(m, (0, 0, H1 + 0.13), (1.27, 1.27, 0.09), 0.02, "Light")
    star = [(0.0 + 0.2 * math.cos(math.radians(90 + 36 * i)) * (1 if i % 2 == 0 else 0.45),
             0.2 * math.sin(math.radians(90 + 36 * i)) * (1 if i % 2 == 0 else 0.45)) for i in range(10)]
    xz_prism(m, [(x, y + H1 + 0.5) for x, y in star], -0.05, 0.05, "PrizeA")      # star topper
    # gantry and claw
    for s in (-1, 1):
        chamfer_box(m, (0, s * 0.48, H1 - 0.08), (1.04, 0.05, 0.05), 0.01, "Claw")
    chamfer_box(m, (0.12, 0, H1 - 0.08), (0.06, 1.0, 0.06), 0.01, "Claw")
    chamfer_box(m, (0.12, -0.12, H1 - 0.14), (0.14, 0.14, 0.1), 0.02, "Claw")
    cx, cy, cz = 0.12, -0.12, 1.5
    beam(m, (cx, cy, H1 - 0.18), (cx, cy, cz + 0.12), 0.02, "Claw", n=4)
    lathe(m, [(0.0, 0.0), (0.1, 0.0), (0.13, 0.07), (0.07, 0.14), (0.0, 0.14)], 6, "Claw", origin=(cx, cy, cz))
    for k in range(3):
        a = math.radians(30 + 120 * k)
        ca, sa = math.cos(a), math.sin(a)
        limb(m, [(cx + 0.08 * ca, cy + 0.08 * sa, cz + 0.02), (cx + 0.23 * ca, cy + 0.23 * sa, cz - 0.08),
                 (cx + 0.22 * ca, cy + 0.22 * sa, cz - 0.27), (cx + 0.12 * ca, cy + 0.12 * sa, cz - 0.36)],
             [0.035, 0.035, 0.03, 0.02], "Claw", n=4)
    # prize heap: balls in two layers, a teddy at the back
    slots = ["PrizeA", "PrizeB", "PrizeC"]
    k = 0
    for layer, (rr, zz, count) in enumerate(((0.36, 0.13, 9), (0.17, 0.33, 4))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * layer) / count + rnd.uniform(-0.15, 0.15)
            r = 0.12 + rnd.uniform(0.0, 0.03)
            c = (rr * math.cos(a) + 0.04, rr * math.sin(a), H0 + zz - 0.13 + r)
            hull(m, blob(rnd, c, (r, r, r), n=10, rough=0.04), slots[k % 3])
            k += 1
    hull(m, blob(rnd, (0.0, 0.05, H0 + 0.2), (0.16, 0.16, 0.14), n=12, rough=0.04), "PrizeB")
    tb = Vector((-0.3, 0.28, H0 + 0.2))
    hull(m, blob(rnd, tb, (0.15, 0.14, 0.17), n=14, rough=0.05), "PrizeC")
    hull(m, blob(rnd, tb + Vector((0.03, 0, 0.24)), (0.12, 0.12, 0.11), n=14, rough=0.04), "PrizeC")
    for s in (-1, 1):
        hull(m, blob(rnd, tb + Vector((0.0, s * 0.09, 0.34)), (0.045, 0.045, 0.045), n=8, rough=0.05), "PrizeC")
    hull(m, blob(rnd, tb + Vector((0.13, 0, 0.21)), (0.05, 0.05, 0.04), n=8, rough=0.05), "PrizeA")
    return [m.finish(), collision_box(name, (1.2, 1.2, 2.2), (0, 0, 1.1))]


GLOSS_W, GLOSS_R = mi("PropArcadeGlossWhite"), mi("PropArcadeGlossRed")
RAIL = {"Rail": mi("PropMetal"), "Post": mi("PropMetalDark")}
FIELD = mi("PropArcadeField")

ASSETS = [
    Asset("SM_Arcade_Flipper", build_flipper, {"Body": GLOSS_W, "Rubber": mi("PropRed"), "Cap": mi("PropMetal")}),
    Asset("SM_Arcade_Slingshot", build_slingshot,
          {"Body": GLOSS_W, "Rubber": mi("PropRed"), "Light": mi("PropGlowPink"), "Post": mi("PropMetal")}),
    Asset("SM_Arcade_DropTarget", build_drop_target, {"Face": mi("PropYellow"), "Frame": mi("PropBlack")}),
    Asset("SM_Arcade_Saucer", build_saucer, {"Rim": mi("PropMetal"), "Cup": mi("PropBlack"), "Light": mi("PropGlowCyan")}),
    Asset("SM_Arcade_Rail_Straight", build_rail_straight, RAIL),
    Asset("SM_Arcade_Rail_Curve", build_rail_curve, RAIL),
    Asset("SM_Arcade_Plunger", build_plunger,
          {"Housing": mi("PropMetalDark"), "Spring": mi("PropMetal"), "Knob": GLOSS_R, "Light": mi("PropGlowWarm")}),
    Asset("SM_Arcade_Rollover", build_rollover,
          {"Divider": GLOSS_W, "Button": mi("PropGlowWarm"), "Base": mi("PropBlack"), "Post": mi("PropRed"),
           "Ring": mi("PropMetal")}),
    Asset("SM_Arcade_Playfield_Tile", build_playfield_tile,
          {"Field": FIELD, "Arrow": mi("PropYellow"), "InsertA": mi("PropGlowPink"), "InsertB": mi("PropGlowCyan")}),
    Asset("SM_Arcade_Playfield_Plain", build_playfield_plain, {"Field": FIELD}),
    Asset("SM_Arcade_Apron", build_apron,
          {"Apron": GLOSS_W, "Trim": mi("PropRed"), "Card": mi("PropYellow"), "Drain": mi("PropBlack"),
           "Mount": mi("PropMetal")}),
    Asset("SM_Arcade_SkeeLane", build_skee_lane,
          {"Lane": mi("PropWoodLight"), "Rail": mi("PropRed"), "Hump": mi("PropBlack"), "Trim": mi("PropWhite"),
           "Arrow": mi("PropYellow"), "Plank": mi("PropWoodMid")}),
    Asset("SM_Arcade_SkeeTarget", build_skee_target,
          {"Board": mi("PropWoodMid"), "Frame": mi("PropRed"), "RingOuter": mi("PropYellow"),
           "RingInner": mi("PropRed"), "RingPocket": mi("PropBlue"), "Hole": mi("PropBlack"),
           "Light": mi("PropGlowWarm")}),
    Asset("SM_Arcade_Cabinet", build_cabinet,
          {"Body": mi("PropPurple"), "Side": mi("PropPink"), "Screen": mi("PropGlowCyan"), "Stick": mi("PropRed"),
           "Button": mi("PropYellow"), "Marquee": mi("PropGlowPink"), "Trim": mi("PropBlack")}),
    Asset("SM_Arcade_ClawMachine", build_claw_machine,
          {"Body": mi("PropRed"), "Glass": mi("PropWindow"), "Claw": mi("PropMetal"), "PrizeA": mi("PropYellow"),
           "PrizeB": mi("PropBlue"), "PrizeC": mi("PropPink"), "Light": mi("PropGlowWarm"),
           "Chute": mi("PropBlack")}),
]
