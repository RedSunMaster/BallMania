"""Bowling's alley. 1 unit = 1 m; the lane runs along +X with the foul line at x = 0.

  * SM_Bowling_Pin     1.76 m pin. Origin at its CENTRE (it is a physics body).
  * SM_Bowling_Ball    1 m ball the player bowls as. Origin at its centre.
  * SM_Bowling_Lane    approach, lane, gutters, kerbs and the pit. Origin on the lane at the foul line.
  * SM_Bowling_Return  ball return: track from the pins, hood and rack. Origin on the floor under the hood.
  * SM_Bowling_Hat*    hats for the NPC balls. Origin at the centre of a 0.25 m radius ball.
  * SM_Bowling_Arrow   flat 4 m aim arrow lying on the lane. Origin at its TAIL.
  * SM_Bowling_Room    the hall: other lanes, headers over the pins, windows, lit ceiling, screens and lounge.
                       Same origin as the lane.

Blender +Y arrives in UE as -Y, so the ball return side is handled by placing the actor, not here.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


# TUNE: lane sizes, shared with the Blueprints (in cm there)
HALF = 2.45            # half lane width
GUTTER = 1.30
KERB = 0.40
GUTTER_DEPTH = 0.45
APPROACH = -9.0
DECK_END = 41.0
PIT_END = 44.0
PIN_H = 1.76


def lathe(m, n, levels, z0=0.0):
    """levels = [(radius, z, slot of the band up to the next level)]."""
    loops = [add_ring(m, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z + z0)
                          for i in range(n)]) for r, z, _ in levels]
    cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    cap(m, loops[-1], levels[-1][2])


def box(m, x0, x1, y0, y1, z0, z1, slot, chamfer=0.0):
    c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    s = (x1 - x0, y1 - y0, z1 - z0)
    if chamfer:
        return chamfer_box(m, c, s, chamfer, slot)
    v = [m.bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        m.face([v[i] for i in f], slot)


def flat(m, pts, z, slot):
    """A flat decal facing up."""
    m.one_sided([(x, y, z) for x, y in pts], slot, (0, 0, 1))


PIN_PROFILE = [(0.165, 0.00, "Body"), (0.23, 0.14, "Body"), (0.28, 0.45, "Body"), (0.25, 0.72, "Body"),
               (0.155, 1.02, "Body"), (0.115, 1.17, "Stripe"), (0.115, 1.25, "Body"), (0.122, 1.32, "Stripe"),
               (0.135, 1.40, "Body"), (0.17, 1.55, "Body"), (0.14, 1.69, "Body"), (0.06, PIN_H, "Body")]


def build_pin():
    m = Mesh("SM_Bowling_Pin", ["Body", "Stripe"], seed=1)
    lathe(m, 10, PIN_PROFILE, z0=-PIN_H / 2)
    pts = [[(r * math.cos(2 * math.pi * i / 8), r * math.sin(2 * math.pi * i / 8), z - PIN_H / 2)
            for r, z in ((0.19, 0.0), (0.28, 0.45), (0.12, 1.2), (0.16, 1.55), (0.07, PIN_H)) for i in range(8)]]
    return [m.finish()] + collision_hulls("SM_Bowling_Pin", pts)


def build_ball():
    """Plain, so it looks like the player's own ball: no finger holes."""
    m = Mesh("SM_Bowling_Ball", ["Body"], seed=2)
    bmesh.ops.create_icosphere(m.bm, subdivisions=3, radius=0.5)
    return [m.finish()]


def build_lane():
    m = Mesh("SM_Bowling_Lane", ["Approach", "Lane", "LaneAlt", "Foul", "Gutter", "Kerb", "Mark", "Pit"], seed=3)
    box(m, APPROACH, 0.0, -HALF - GUTTER - KERB, HALF + GUTTER + KERB, -0.45, 0.0, "Approach")
    n = 9                                              # boards, alternately shaded
    w = 2 * HALF / n
    for i in range(n):
        box(m, 0.0, DECK_END, -HALF + i * w, -HALF + (i + 1) * w, -0.45, 0.0, "LaneAlt" if i % 2 else "Lane")
    flat(m, [(-0.08, -HALF), (0.08, -HALF), (0.08, HALF), (-0.08, HALF)], 0.004, "Foul")
    for k in range(-3, 4):                             # the aiming arrows painted on the lane
        y, x = k * 0.55, 9.0 + (3 - abs(k)) * 0.9
        flat(m, [(x, y - 0.14), (x + 0.75, y), (x, y + 0.14)], 0.004, "Mark")
    for k in range(-2, 3):
        y = k * 0.7
        flat(m, [(-2.4, y - 0.07), (-2.26, y), (-2.4, y + 0.07), (-2.54, y)], 0.004, "Mark")
    for s in (-1, 1):
        a, b = sorted((s * HALF, s * (HALF + GUTTER)))
        box(m, 0.0, DECK_END, a, b, -0.65, -GUTTER_DEPTH, "Gutter")
        a, b = sorted((s * (HALF + GUTTER), s * (HALF + GUTTER + KERB)))
        box(m, 0.0, PIT_END, a, b, -0.65, 0.22, "Kerb", 0.08)
    wide = HALF + GUTTER
    box(m, DECK_END, PIT_END, -wide, wide, -1.9, -1.6, "Pit")
    box(m, PIT_END, PIT_END + 0.3, -wide - KERB, wide + KERB, -1.9, 2.2, "Pit")
    edge = wide + KERB
    for s in (-1, 1):                                  # boards beside the pins, so none leave the lane
        box(m, 35.0, 40.7, *sorted((s * (edge - 0.22), s * edge)), 0.2, 1.3, "Kerb", 0.06)
    # the far end is solid: the room's frames are scenery, so their collision lives here
    hulls = [((APPROACH, 0.0), (-edge, edge), (-0.45, 0.0)),
             ((0.0, DECK_END), (-HALF, HALF), (-0.45, 0.0)),
             ((DECK_END, PIT_END), (-wide, wide), (-1.9, -1.6)),
             ((PIT_END, PIT_END + 0.3), (-edge, edge), (-1.9, 5.6)),
             ((40.7, 41.4), (-edge, edge), (2.5, 5.6))]              # header
    for s in (-1, 1):
        hulls.append(((0.0, DECK_END), sorted((s * HALF, s * wide)), (-0.65, -GUTTER_DEPTH)))
        hulls.append(((0.0, PIT_END), sorted((s * wide, s * edge)), (-1.9, 0.22)))
        hulls.append(((35.0, PIT_END), sorted((s * (edge - 0.22), s * edge)), (0.2, 2.5)))    # boards, post, pit side
    pts = [[(x, y, z) for x in xs for y in ys for z in zs] for xs, ys, zs in hulls]
    return [m.finish()] + collision_hulls("SM_Bowling_Lane", pts)


def arch(w, h, n=8):
    """An upright arch outline (y, z) standing on the floor: straight sides and a rounded top."""
    r = min(w, h * 0.6)
    pts = [(-w, 0.0)]
    pts += [(-w * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    return pts + [(w, 0.0)]


def solid_arch(m, ox, oy, stations, slot, front=None):
    """Loft a solid arch along X through (x, half width, height) stations."""
    loops = [add_ring(m, [(ox + x, oy + y, z) for y, z in arch(w, h)]) for x, w, h in stations]
    cap(m, loops[0], front or slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


def hollow_arch(m, ox, oy, x0, x1, outer, inner, slot, lining):
    """A short tunnel: the closed shell between an outer and an inner arch."""
    o, i = arch(*outer), arch(*inner)
    n = len(o)
    ends = [[add_ring(m, [(ox + x, oy + y, z) for y, z in pts]) for pts in (o, i)] for x in (x0, x1)]
    (o0, i0), (o1, i1) = ends
    for k in range(n - 1):
        m.face([o0[k], o0[k + 1], o1[k + 1], o1[k]], slot)
        m.face([i0[k], i0[k + 1], i1[k + 1], i1[k]], lining)
        m.face([o0[k], o0[k + 1], i0[k + 1], i0[k]], slot)
        m.face([o1[k], o1[k + 1], i1[k + 1], i1[k]], slot)
    for k in (0, n - 1):                               # the two feet
        m.face([o0[k], o1[k], i1[k], i0[k]], slot)


def return_unit(m, ox, oy, s):
    """A ball return built into the decking between two lanes; the mouth faces -X. (ox, oy) is under the hood."""
    # floor plinth tying the hood and rack to the deck
    box(m, ox - 3.95, ox + 1.5, oy - 1.42, oy + 1.42, 0.0, 0.07, s["Trim"], 0.02)
    box(m, ox - 3.85, ox + 1.4, oy - 1.34, oy + 1.34, 0.0, 0.14, s["Shell"], 0.04)
    # the hood: a blue lip, a hollow mouth, then a solid back that slopes down into the channel
    hollow_arch(m, ox, oy, -0.92, -0.72, (1.06, 2.1), (0.62, 1.74), s["Trim"], s["Trim"])
    hollow_arch(m, ox, oy, -0.72, 0.55, (0.98, 2.0), (0.66, 1.78), s["Shell"], s["Dark"])
    solid_arch(m, ox, oy, [(0.56, 0.98, 2.0), (1.2, 0.9, 1.75), (2.0, 0.72, 1.1), (3.0, 0.62, 0.62)],
               s["Shell"], front=s["Dark"])
    # the covered track the balls come back along, all the way from the pins
    solid_arch(m, ox, oy, [(3.0, 0.62, 0.62), (43.3, 0.62, 0.62)], s["Shell"])
    box(m, ox + 2.9, ox + 43.3, oy - 0.2, oy + 0.2, 0.56, 0.66, s["Trim"], 0.02)
    box(m, ox - 0.25, ox + 0.25, oy - 0.25, oy + 0.25, 1.95, 2.1, s["Button"], 0.08)
    # the cradle the balls roll out into
    box(m, ox - 3.45, ox - 0.7, oy - 0.72, oy + 0.72, 0.08, 0.52, s["Shell"], 0.12)
    for side in (-1, 1):
        box(m, ox - 3.45, ox - 0.8, *sorted((oy + side * 0.56, oy + side * 0.76)), 0.42, 0.9, s["Trim"], 0.08)
        box(m, ox - 3.4, ox - 0.7, *sorted((oy + side * 0.27, oy + side * 0.41)), 0.45, 0.76, s["Rail"], 0.03)
    box(m, ox - 3.72, ox - 3.36, oy - 0.78, oy + 0.78, 0.08, 1.05, s["Trim"], 0.14)


def build_return():
    m = Mesh("SM_Bowling_Return", ["Shell", "Trim", "Dark", "Rail", "Button"], seed=4)
    return_unit(m, 0.0, 0.0, {k: k for k in ("Shell", "Trim", "Dark", "Rail", "Button")})
    return [m.finish()]


def build_arrow():
    m = Mesh("SM_Bowling_Arrow", ["Arrow", "Edge"], seed=5)
    shape = [(0.0, -0.16), (2.9, -0.16), (2.9, -0.46), (4.0, 0.0), (2.9, 0.46), (2.9, 0.16), (0.0, 0.16)]
    rim = [(-0.08, -0.24), (2.82, -0.24), (2.82, -0.60), (4.18, 0.0), (2.82, 0.60), (2.82, 0.24), (-0.08, 0.24)]
    flat(m, rim, 0.0, "Edge")
    flat(m, shape, 0.012, "Arrow")
    return [m.finish()]


def flat_down(m, x0, x1, y0, y1, z, slot):
    """A panel seen only from below, so cameras above the room look straight through it."""
    m.one_sided([(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)], slot, (0, 0, -1))


def face_front(m, x, pts, slot):
    """A shape on a wall that faces the players (-X)."""
    m.one_sided([(x, y, z) for y, z in pts], slot, (-1, 0, 0))


def deco_pin(m, px, py):
    """A standing pin for the other lanes."""
    loops = [add_ring(m, [(px + r * math.cos(k * 0.785), py + r * math.sin(k * 0.785), z) for k in range(8)])
             for r, z in ((0.17, 0.0), (0.28, 0.45), (0.115, 1.17), (0.115, 1.27), (0.17, 1.55), (0.06, PIN_H))]
    for i, (a, b) in enumerate(zip(loops, loops[1:])):
        bridge(m, a, b, "PinRed" if i == 2 else "Pin")
    cap(m, loops[-1], "Pin")


def star(m, x, cy, cz, r, slot):
    pts = [(cy + (r if i % 2 == 0 else r * 0.45) * math.cos(math.pi / 2 + i * math.pi / 5),
            cz + (r if i % 2 == 0 else r * 0.45) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    face_front(m, x, pts, slot)


def spare_ball(m, bx, by, bz, slot, r=0.37):
    loops = [add_ring(m, [(bx + r * math.sin(p) * math.cos(t * 0.628), by + r * math.sin(p) * math.sin(t * 0.628),
                           bz - r * math.cos(p)) for t in range(10)]) for p in (0.35, 0.9, 1.57, 2.24, 2.8)]
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


def build_room():
    slots = ["Approach", "Lane", "LaneAlt", "Gutter", "Kerb", "Mark", "Carpet", "Speck", "Wall", "Wood", "Ceiling",
             "Light", "Sky", "Cloud", "Frame", "Red", "Blue", "Green", "Yellow", "Pin", "PinRed", "PitBack",
             "Screen"]
    m = Mesh("SM_Bowling_Room", slots, seed=6)
    edge = HALF + GUTTER + KERB
    x0, x1, far, top = -24.0, 46.0, 36.0, 12.0
    others = (-30.7, -19.5, -11.2, 11.2, 19.5, 30.7)
    colours = ("Red", "Blue", "Green", "Yellow")
    # the floor: one long wooden approach for every lane, a lounge carpet behind it, pale decking between lanes
    for s in (-1, 1):
        a, b = sorted((s * edge, s * far))
        box(m, APPROACH, 0.0, a, b, -2.2, -0.01, "Approach")
        box(m, 0.0, x1, a, b, -2.2, -0.08, "Kerb")
    box(m, x0, APPROACH, -far, far, -2.2, -0.01, "Carpet")
    box(m, APPROACH - 0.25, APPROACH + 0.05, -far, far, -0.3, 0.03, "Wood", 0.02)
    for _ in range(260):
        x, y = m.rnd.uniform(x0 + 1, APPROACH - 0.8), m.rnd.uniform(-far + 1, far - 1)
        a, r = m.rnd.uniform(0, 6.28), m.rnd.uniform(0.2, 0.45)
        flat(m, [(x + r * math.cos(a + k * 2.094), y + r * math.sin(a + k * 2.094)) for k in range(3)],
             0.0, m.rnd.choice(["Speck", "Yellow", "Green"]))
    # the other lanes
    w = 2 * HALF / 9
    for c in others:
        for i in range(9):
            box(m, 0.0, DECK_END, c - HALF + i * w, c - HALF + (i + 1) * w, -0.1, 0.0,
                "LaneAlt" if i % 2 else "Lane")
        flat(m, [(-0.08, c - HALF), (0.08, c - HALF), (0.08, c + HALF), (-0.08, c + HALF)], 0.004, "Red")
        for k in range(-3, 4):
            y, x = c + k * 0.55, 9.0 + (3 - abs(k)) * 0.9
            flat(m, [(x, y - 0.14), (x + 0.75, y), (x, y + 0.14)], 0.004, "Mark")
        for side in (-1, 1):
            a, b = sorted((c + side * HALF, c + side * (HALF + GUTTER)))
            box(m, 0.0, PIT_END, a, b, -0.1, -0.04, "Gutter")
            box(m, 0.0, PIT_END, *sorted((c + side * (HALF + GUTTER), c + side * edge)), -0.1, 0.16, "Frame", 0.04)
        for row in range(4):
            for i in range(row + 1):
                deco_pin(m, 36.0 + row * 1.22, c + (i - row / 2) * 1.41)
    # the far end: every lane has a framed opening with a bright header over it
    box(m, x1, x1 + 1.0, -far, far, -2.2, top, "Wall")
    lanes = sorted(others + (0.0,))
    for n, c in enumerate(lanes):
        box(m, PIT_END + 0.35, PIT_END + 0.45, c - edge, c + edge, -0.08, 2.5, "PitBack")
        box(m, 40.7, 41.4, c - edge, c + edge, 2.5, 5.6, "Frame", 0.12)
        face_front(m, 40.68, [(c - edge + 0.35, 2.85), (c + edge - 0.35, 2.85), (c + edge - 0.35, 5.25),
                              (c - edge + 0.35, 5.25)], colours[n % 4])
        for k, r in ((-1, 0.45), (0, 0.85), (1, 0.45)):
            star(m, 40.66, c + k * 1.7, 4.05, r, "Cloud")
        for side in (-1, 1):
            box(m, 40.6, 41.4, c + side * edge - 0.22, c + side * edge + 0.22, -0.08, 2.5, "Frame", 0.08)
    for a, b in zip(lanes, lanes[1:]):                  # close the gaps between openings
        if b - a > 2 * edge:
            box(m, 40.8, 41.3, a + edge, b - edge, -0.08, 5.6, "Wall")
    box(m, x1 - 0.1, x1, -far, far, 7.0, 7.5, "Wood")
    for k in range(-4, 5):                              # pennants high on the end wall
        face_front(m, x1 - 0.12, [(k * 7.5 - 2.6, 10.4), (k * 7.5 + 2.6, 10.4), (k * 7.5, 8.0)], colours[k % 4])
    # side walls: wood skirting, cream plaster and tall windows onto a blue sky
    for s in (-1, 1):
        box(m, x0, x1 + 1.0, *sorted((s * far, s * (far + 1.0))), -2.2, top, "Wall")
        inner = s * (far - 0.02)
        box(m, x0, x1, *sorted((inner, inner - s * 0.15)), -0.1, 1.5, "Wood")
        box(m, x0, x1, *sorted((inner, inner - s * 0.2)), 1.5, 1.75, "Frame")
        for k in range(8):
            cx = x0 + 5.0 + k * 8.6
            box(m, cx - 3.3, cx + 3.3, *sorted((inner, inner - s * 0.12)), 2.6, 9.0, "Frame", 0.05)
            box(m, cx - 3.0, cx + 3.0, *sorted((inner - s * 0.1, inner - s * 0.16)), 2.9, 8.7, "Sky")
            for dx, dz, rx in ((-1.1, 6.9, 1.2), (-0.3, 7.25, 0.8), (1.5, 5.0, 0.9)):
                box(m, cx + dx - rx, cx + dx + rx, *sorted((inner - s * 0.15, inner - s * 0.19)),
                    dz - 0.3, dz + 0.3, "Cloud", 0.02)
            box(m, cx - 0.1, cx + 0.1, *sorted((inner - s * 0.16, inner - s * 0.24)), 2.9, 8.7, "Frame")
    box(m, x0 - 1.0, x0, -far - 1.0, far + 1.0, -2.2, top, "Wall")
    box(m, x0, x0 + 0.15, -far, far, -0.1, 1.5, "Wood")
    # ceiling with rows of lamps and colourful beams
    flat_down(m, x0, x1, -far, far, top, "Ceiling")
    for i, x in enumerate((-14.0, -2.0, 10.0, 22.0, 34.0)):
        flat_down(m, x - 0.35, x + 0.35, -far, far, top - 0.02, "Blue" if i % 2 else "Frame")
        for c in lanes:
            flat_down(m, x + 3.5, x + 6.5, c - 1.1, c + 1.1, top - 0.02, "Light")
    # score screens hanging over the neighbouring lanes
    for n, c in enumerate(others):
        box(m, 6.0, 6.4, c - 2.0, c + 2.0, 5.0, 7.4, "Frame", 0.12)
        face_front(m, 5.98, [(c - 1.75, 5.25), (c + 1.75, 5.25), (c + 1.75, 7.15), (c - 1.75, 7.15)], "Screen")
        for k in range(5):
            z = 6.85 - k * 0.34
            face_front(m, 5.96, [(c - 1.5, z - 0.1), (c - 1.5 + 0.5, z - 0.1), (c - 1.0, z), (c - 1.5, z)],
                       colours[(n + k) % 4])
            face_front(m, 5.96, [(c - 0.8, z - 0.1), (c + 1.5, z - 0.1), (c + 1.5, z), (c - 0.8, z)], "Cloud")
        for dy in (-1.4, 1.4):
            box(m, 6.15, 6.25, c + dy - 0.05, c + dy + 0.05, 7.4, top, "Frame")
    # the lounge: two tiers of sofas where the other players wait, tables and racks of spare balls
    for row, x in enumerate((-11.5, -13.5)):
        h = 0.45 + row * 0.55
        for k in range(12):                             # in blocks, so the sofa reads as cushions
            a = -6.6 + k * 1.1
            box(m, x - 0.6, x + 0.6, a + 0.03, a + 1.07, -0.05, h, "Red" if k % 2 else "Yellow", 0.14)
        box(m, x - 0.95, x - 0.6, -6.7, 6.7, -0.05, h + 0.55, "Blue", 0.15)
        for s in (-1, 1):
            box(m, x - 0.95, x + 0.65, *sorted((s * 6.65, s * 7.05)), -0.05, h + 0.3, "Blue", 0.14)
    for s in (-1, 1):
        for y in (9.5, 16.5, 25.0):
            cy = s * y
            for r0, r1, z0, z1, slot in ((0.5, 0.5, 0.0, 0.1, "Frame"), (0.13, 0.13, 0.1, 0.85, "Frame"),
                                         (0.95, 0.95, 0.85, 1.0, "Wood")):
                lo = add_ring(m, [(-12.5 + r0 * math.cos(k * 0.524), cy + r0 * math.sin(k * 0.524), z0)
                                  for k in range(12)])
                hi = add_ring(m, [(-12.5 + r1 * math.cos(k * 0.524), cy + r1 * math.sin(k * 0.524), z1)
                                  for k in range(12)])
                bridge(m, lo, hi, slot)
                cap(m, hi, slot)
            for dx, dy, slot in ((-1.6, 0.0, "Green"), (1.5, 0.5, "Red"), (0.0, -1.7, "Blue")):
                box(m, -12.9 + dx, -12.1 + dx, cy + dy - 0.4, cy + dy + 0.4, 0.0, 0.55, slot, 0.2)
        for y in (8.5, 15.3, 24.0):                     # ball racks at the back of the approach
            cy = s * y
            box(m, -8.4, -7.6, cy - 1.7, cy + 1.7, 0.0, 0.45, "Frame", 0.1)
            for k in range(4):
                bx, by, bz = -8.0, cy - 1.2 + k * 0.8, 0.8
                spare_ball(m, bx, by, bz, colours[k])
    # ball returns between the other lanes (ours is its own actor, on the -Y side here)
    for n, cy in enumerate((5.6, -25.1, 25.1)):
        return_unit(m, -2.5, cy, {"Shell": "Frame", "Trim": colours[(n + 1) % 4], "Dark": "PitBack",
                                  "Rail": "Gutter", "Button": "Yellow"})
        for k in range(2):
            spare_ball(m, -5.4 + k * 0.95, cy, 1.1, colours[(n + k) % 4], r=0.45)
    return [m.finish()]


def cylinder(m, r0, r1, z0, z1, slot, n=10, dx=0.0, sx=1.0):
    lo = add_ring(m, [(dx + r0 * sx * math.cos(k * 2 * math.pi / n), r0 * math.sin(k * 2 * math.pi / n), z0) for k in range(n)])
    hi = add_ring(m, [(dx + r1 * sx * math.cos(k * 2 * math.pi / n), r1 * math.sin(k * 2 * math.pi / n), z1) for k in range(n)])
    cap(m, lo, slot, up=False)
    bridge(m, lo, hi, slot)
    cap(m, hi, slot)


def build_hat_party():
    m = Mesh("SM_Bowling_HatParty", ["Hat", "Trim"], seed=7)
    cylinder(m, 0.125, 0.115, 0.205, 0.235, "Trim")
    cylinder(m, 0.115, 0.012, 0.235, 0.47, "Hat")
    cylinder(m, 0.035, 0.035, 0.455, 0.51, "Trim", n=6)
    return [m.finish()]


def build_hat_cap():
    m = Mesh("SM_Bowling_HatCap", ["Hat", "Trim"], seed=8)
    cylinder(m, 0.19, 0.16, 0.175, 0.25, "Hat")
    cylinder(m, 0.16, 0.06, 0.25, 0.30, "Hat")
    cylinder(m, 0.12, 0.12, 0.185, 0.205, "Hat", dx=0.17, sx=1.2)
    cylinder(m, 0.035, 0.02, 0.29, 0.32, "Trim", n=6)
    return [m.finish()]


def build_hat_top():
    m = Mesh("SM_Bowling_HatTop", ["Hat", "Trim"], seed=9)
    cylinder(m, 0.21, 0.21, 0.19, 0.22, "Hat")
    cylinder(m, 0.135, 0.135, 0.22, 0.265, "Trim")
    cylinder(m, 0.13, 0.14, 0.265, 0.45, "Hat")
    return [m.finish()]


# room slot -> material instance name
ROOM_MATERIALS = {n: n for n in (
    "Approach", "Lane", "LaneAlt", "Gutter", "Kerb", "Mark", "Carpet", "Speck", "Wall", "Wood", "Ceiling", "Light",
    "Sky", "Cloud", "Frame", "Red", "Blue", "Green", "Yellow", "PinRed", "PitBack", "Screen")}
ROOM_MATERIALS["Pin"] = "PinWhite"

ASSETS = [
    Asset("SM_Bowling_Pin", build_pin, {"Body": mi("Bowl_PinWhite"), "Stripe": mi("Bowl_PinRed")}),
    Asset("SM_Bowling_Ball", build_ball, {"Body": mi("Bowl_Gutter")}),
    Asset("SM_Bowling_Lane", build_lane, {
        "Approach": mi("Bowl_Approach"), "Lane": mi("Bowl_Lane"), "LaneAlt": mi("Bowl_LaneAlt"),
        "Foul": mi("Bowl_PinRed"), "Gutter": mi("Bowl_Gutter"), "Kerb": mi("Bowl_Kerb"),
        "Mark": mi("Bowl_Mark"), "Pit": mi("Bowl_PitBack")}),
    Asset("SM_Bowling_Return", build_return, {
        "Shell": mi("Bowl_Frame"), "Trim": mi("Bowl_Blue"), "Dark": mi("Bowl_PitBack"), "Rail": mi("Bowl_Rail"),
        "Button": mi("Bowl_Yellow")}),
    Asset("SM_Bowling_Arrow", build_arrow, {"Arrow": mi("Bowl_Arrow"), "Edge": mi("Bowl_Cream")}),
    Asset("SM_Bowling_Room", build_room, {
        slot: mi("Bowl_" + name) for slot, name in ROOM_MATERIALS.items()}),
    Asset("SM_Bowling_HatParty", build_hat_party, {"Hat": mi("Bowl_Red"), "Trim": mi("Bowl_Yellow")}),
    Asset("SM_Bowling_HatCap", build_hat_cap, {"Hat": mi("Bowl_Blue"), "Trim": mi("Bowl_Frame")}),
    Asset("SM_Bowling_HatTop", build_hat_top, {"Hat": mi("Bowl_PitBack"), "Trim": mi("Bowl_Red")}),
]
