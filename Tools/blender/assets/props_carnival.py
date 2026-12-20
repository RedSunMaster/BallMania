"""Carnival pack: balloon fair, pier arcade, TV game show and concert stage (general purpose, the brightest pack).

Used for Up and Away (balloon fair), Roll Up Roll Up (pier arcade), Buzzer Round (game show), Drum Roll (concert),
Hey Presto stage dressing, the lobby and podium scenes. Candy stripes in red/white and yellow/blue, Bulb slots glow.
Chunky and toy-like: nothing under about 5 cm except strings. Front faces +X unless said.

  * SM_Carnival_Balloon_Cluster  1.6 x 1.7 x 2.6   five party balloons on strings tied to a weight. Origin at the
                                                   base of the weight. No collision.
  * SM_Carnival_Balloon_Single   0.6 x 0.6 x 1.6   one balloon on a dangling string (pickups, decoration). Origin at
                                                   the string's end. No collision.
  * SM_Carnival_HotAirBalloon    6 x 6 x 10        striped envelope, open basket (inner 1.6 m square, room for four
                                                   balls on the four white seat pips; dice pips 1-4 on the outside),
                                                   sandbags and a tether to a ground peg at -X. Origin at the base of
                                                   the basket. Collision: 6 hulls (floor, four walls, envelope).
  * SM_Carnival_Tent_Striped     11.5 x 10 x 8.5   big top: striped drum wall, swooping striped roof, scalloped valance,
                                                   pennant on the king pole, dark doorway under a gabled porch at +X
                                                   (decoration only: the wall hull closes it).
                                                   Origin at the centre of the foot. Collision: 2 hulls (wall, roof).
  * SM_Carnival_Bunting          4 x 0.1 x 0.6     sagging line of 10 triangle flags along +X. Origin at the start
                                                   attach point; the other end is at (4, 0, 0). No collision.
  * SM_Carnival_Carousel         8.6 x 8.6 x 7.2   round deck 0.3 m high, barber-pole centre column, striped canopy with
                                                   bulbs, six ball seats on brass poles. One part: spin it about Z.
                                                   Origin at the centre of the foot. Collision: 3 hulls (deck, column,
                                                   canopy).
  * SM_Carnival_FerrisWheel      15.3 x 4.2 x 17.1   backdrop landmark: wheel in the XZ plane (seen from +-Y) on two
                                                   A-frames, 8 gondolas, bulbs on the rim and spokes. Origin at the
                                                   centre of the foot. Collision: 4 hulls (base, two A-frames, wheel).
  * SM_Carnival_GameStall        2.1 x 3.1 x 2.9   ring-toss booth facing +X: striped counter, bottles and rings,
                                                   striped awning with bulbs, shelves of teddies with blue bows
                                                   (about 2350 tris: budgeted as a building). Origin at the centre of the
                                                   foot. Collision: 2 hulls (counter, back wall).
  * SM_Carnival_BannerArch       0.9 x 8.1 x 6     entrance arch along Y: two striped posts, arched blank banner board
                                                   with bulbs; 6.5 m wide, 3.9 m clear opening. Origin at the centre of
                                                   the opening, ground level. Collision: 3 hulls (posts, board).
  * SM_Carnival_ShowPodium       1.0 x 1.5 x 1.45  game show contestant podium, glowing score panel at +X, big red
                                                   buzzer on top. Origin at the centre of the foot. Collision: box.
  * SM_Carnival_FloorPad         2 x 2 x 0.15      light-up floor pad, glowing rim and inner line. Origin at the centre
                                                   of the TOP (surface at z = 0). Collision: box.
  * SM_Carnival_BigScreen        1.2 x 7.6 x 6     stage screen in a chunky frame on two legs tied by back rails,
                                                   service boxes on the back, screen at +X. Origin at
                                                   the centre of the foot. Collision: 3 hulls (frame, two legs).
  * SM_Carnival_SpeakerStack     1 x 1.5 x 2.9     three stacked speaker cabinets, cones at +X. Origin at the centre of
                                                   the foot. Collision: box.
  * SM_Carnival_LightTruss       4 x 0.5 x 1.0     box truss along X with three spotlights hanging below, aimed down
                                                   and toward +X. Origin at the centre of the truss. No collision.
  * SM_Carnival_DrumGiant        4.4 x 3.8 x 2.6   giant drum, flat skin top at 1.86 m (play surface), V cords, two
                                                   sticks leaning on it at +X. Origin at the centre of the foot.
                                                   Collision: 1 hull (drum; the sticks are decoration).
  * SM_Carnival_ConfettiCannon   1.2 x 0.9 x 1.4   stubby flared cannon on a yoke stand, aimed up toward +X. Origin at
                                                   the centre of the foot. Collision: box.
  * SM_Carnival_Stage            4.45 x 4.25 x 1.2  4 m stage deck section, pleated red skirt all round between brass
                                                   rails and corner posts, black-hooded footlights at +X (they stick out
                                                   past the collision), deck top at 1.2 m. Origin at the centre of the
                                                   foot. Collision: box (4 x 4 x 1.2).
  * SM_Carnival_Barrier          0.4 x 2.4 x 1.0   two brass stanchions 2 m apart along Y with a sagging red rope (queue
                                                   lines, podium scenes). Origin at the middle of the foot. Collision: box.
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from dock import beam
from magma import hull, blob, prism

# TUNE
BALLOON_R = 0.3          # party balloon radius, m
BULB_R = 0.075           # bulb size
TENT_R = 4.6             # big top wall radius
TENT_WALL_H = 2.6
TENT_PEAK = 7.15
CAROUSEL_R = 4.0
CAROUSEL_DECK = 0.3      # deck height (under a step for a ball)
WHEEL_HUB = 9.4          # ferris wheel hub height
WHEEL_R = 7.4
WHEEL_GAP = 1.1          # half distance between the two wheel planes
DRUM_R = 1.75
DRUM_SKIN = 1.86
STAGE_H = 1.2

NO_COLLISION = ["SM_Carnival_Balloon_Cluster", "SM_Carnival_Balloon_Single", "SM_Carnival_Bunting",
                "SM_Carnival_LightTruss"]


# ---- helpers -------------------------------------------------------------------------------------------------------
def _frame(origin=(0, 0, 0), axis=(0, 0, 1)):
    """Map local (x, y, z) with z along `axis` to world space."""
    O, w = Vector(origin), Vector(axis).normalized()
    if abs(w.z) > 0.999:
        u, v = Vector((1, 0, 0)), Vector((0, w.z, 0))
    else:
        u = Vector((0, 0, 1)).cross(w).normalized()
        v = w.cross(u)
    return lambda p: O + u * p[0] + v * p[1] + w * p[2]


def lathe(m, prof, n, slot, origin=(0, 0, 0), axis=(0, 0, 1), turn=0.0, twist=0.0, sx=1.0, sy=1.0, jitter=0.0):
    """Round body from a profile [(r, z)] bottom up (r = 0 makes a pole). `slot` is a name or f(band, segment).
    twist turns each ring a further `twist` degrees (spiral stripes)."""
    xf = _frame(origin, axis)
    sl = slot if callable(slot) else (lambda j, i, s=slot: s)
    loops = []
    for j, (r, z) in enumerate(prof):
        if r <= 1e-6:
            loops.append([m.bm.verts.new(xf((0, 0, z)))])
            continue
        ring = []
        for i in range(n):
            a = math.radians(turn + twist * j + 360.0 * i / n)
            k = 1 + (m.rnd.uniform(-jitter, jitter) if jitter else 0.0)
            ring.append(m.bm.verts.new(xf((r * sx * k * math.cos(a), r * sy * k * math.sin(a), z))))
        loops.append(ring)
    for j in range(len(loops) - 1):
        a, b = loops[j], loops[j + 1]
        for i in range(n):
            k = (i + 1) % n
            s = sl(j, i)
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                m.face([a[0], b[k], b[i]], s)
            elif len(b) == 1:
                m.face([a[i], a[k], b[0]], s)
            else:
                m.face([a[i], a[k], b[k], b[i]], s)
    if len(loops[0]) > 1:
        m.face(loops[0][::-1], sl(0, 0))
    if len(loops[-1]) > 1:
        m.face(loops[-1], sl(len(loops) - 2, 0))


def stripes(a, b, every=1):
    """Slot function: segments alternate a / b."""
    return lambda j, i: a if (i // every) % 2 == 0 else b


def bulb(m, c, r=BULB_R, slot="Bulb"):
    """Faceted bulb (an octahedron, 8 triangles)."""
    lathe(m, [(0, -r * 1.15), (r, 0), (0, r * 1.15)], 4, slot, origin=c, turn=45)


def _mark(m):
    return set(m.bm.verts)


def _place(m, mark, centre, rz=0.0, ry=0.0, rx=0.0):
    R = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
         @ Matrix.Rotation(math.radians(rx), 3, "X"))
    c = Vector(centre)
    for v in m.bm.verts:
        if v not in mark:
            v.co = R @ v.co + c


def rbox(m, centre, size, slot, rz=0.0, ry=0.0, rx=0.0, chamfer=0.0, jitter=0.0, top_slot=None, side_slot=None):
    """A box (chamfered if chamfer > 0) rotated about its centre."""
    mark = _mark(m)
    if chamfer > 0:
        chamfer_box(m, (0, 0, 0), size, chamfer, slot, side_slot=side_slot, top_slot=top_slot, jitter=jitter)
    else:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        j = lambda: m.rnd.uniform(-jitter, jitter) if jitter else 0.0
        v = [m.bm.verts.new((sx * hx + j(), sy * hy + j(), sz * hz + j()))
             for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for k, f in enumerate(((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))):
            m.face([v[i] for i in f], (top_slot or slot) if k == 1 else (side_slot or slot) if k > 1 else slot)
    _place(m, mark, centre, rz, ry, rx)


def bar(m, a, b, w, h, slot, up=(0, 0, 1)):
    """Square-section bar from a to b (w across, h along `up`)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    xd = d.normalized()
    yd = Vector(up).cross(xd).normalized()
    zd = xd.cross(yd)
    c = (a + b) / 2
    hx, hy, hz = d.length / 2, w / 2, h / 2
    v = [m.bm.verts.new(c + xd * (sx * hx) + yd * (sy * hy) + zd * (sz * hz))
         for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        m.face([v[i] for i in f], slot)


def sheet(m, outline, axis_a, axis_b, normal, origin, thick, slot, edge_slot=None):
    """Extrude a 2D outline (in the plane spanned by axis_a, axis_b) `thick` along `normal`, centred on origin."""
    A, B, N, O = Vector(axis_a), Vector(axis_b), Vector(normal), Vector(origin)
    rings = [add_ring(m, [O + A * u + B * v + N * s for u, v in outline]) for s in (-thick / 2, thick / 2)]
    cap(m, rings[0], slot, up=False, fill=True)
    bridge(m, rings[0], rings[1], edge_slot or slot)
    cap(m, rings[1], slot, fill=True)


def scallop(w, h):
    """One valance tab, hanging down from y = 0 (u across, v up)."""
    return [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, -0.35 * h), (w * 0.3, -0.8 * h), (0.0, -h), (-w * 0.3, -0.8 * h),
            (-w / 2, -0.35 * h)]


def valance(m, R, z, n, h, slot_fn, turn=0.0, lean=0.12, thick=0.04):
    """A ring of scalloped tabs hanging from radius R at height z, one per polygon side (n sides, first side
    centred on `turn` degrees). slot_fn(i) -> slot."""
    half = math.pi / n
    for i in range(n):
        a = math.radians(turn) + 2 * half * i
        rad = Vector((math.cos(a), math.sin(a), 0))
        tan = Vector((-math.sin(a), math.cos(a), 0))
        down = (Vector((0, 0, 1)) - rad * lean).normalized()
        w = 2 * R * math.sin(half) + 0.01
        sheet(m, scallop(w, h), tan, down, rad, rad * (R * math.cos(half)) + Vector((0, 0, z)), thick, slot_fn(i))


def torus(m, c, R, r, slot, n=10, k=4):
    """Flat ring lying in the XY plane."""
    loops = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = Vector((math.cos(a), math.sin(a), 0))
        loops.append(add_ring(m, [Vector(c) + d * (R + r * math.cos(2 * math.pi * j / k + math.pi / 4))
                                  + Vector((0, 0, r * math.sin(2 * math.pi * j / k + math.pi / 4))) for j in range(k)]))
    for i in range(n):
        bridge(m, loops[i], loops[(i + 1) % n], slot)


def balloon(m, knot, r, slot, lean=(0.0, 0.0), n=8):
    """Party balloon: slightly squashed sphere with a small knot. `knot` is the bottom of the knot."""
    s = r / 0.3
    prof = [(0, 0), (0.05 * s, 0.025 * s), (0.035 * s, 0.075 * s), (0.17 * s, 0.15 * s), (0.29 * s, 0.31 * s),
            (0.3 * s, 0.47 * s), (0.21 * s, 0.63 * s), (0, 0.69 * s)]
    axis = Vector((lean[0], lean[1], 1.0)).normalized()
    lathe(m, prof, n, slot, origin=knot, axis=axis, turn=m.rnd.uniform(0, 45), jitter=0.03)


def pip(m, c, normal, r, slot, h=0.03):
    """Round raised dot (dice pip, seat marker) on a surface."""
    lathe(m, [(r, -0.01), (r, h * 0.6), (r * 0.6, h), (0, h * 1.05)], 8, slot, origin=c, axis=normal)


# ---- balloons ------------------------------------------------------------------------------------------------------
def build_balloon_cluster():
    m = Mesh("SM_Carnival_Balloon_Cluster", ["BalloonA", "BalloonB", "BalloonC", "String", "Weight"], seed=301)
    lathe(m, [(0.15, 0), (0.17, 0.05), (0.13, 0.17), (0.06, 0.21), (0, 0.22)], 6, "Weight", turn=10)
    top = Vector((0, 0, 0.23))
    knots = [((0.0, 0.02, 1.92), "BalloonB"), ((0.38, 0.14, 1.52), "BalloonA"), ((-0.1, 0.4, 1.64), "BalloonC"),
             ((-0.37, -0.12, 1.47), "BalloonA"), ((0.12, -0.4, 1.68), "BalloonC")]
    for p, sl in knots:
        p = Vector(p)
        lean = (p - top)
        lean = (lean.x / lean.z * 1.4, lean.y / lean.z * 1.4)
        balloon(m, p, BALLOON_R * m.rnd.uniform(0.93, 1.05), sl, lean=lean)
        beam(m, top, p + Vector((0, 0, 0.01)), 0.012, "String", n=4)
    return [m.finish()]


def build_balloon_single():
    m = Mesh("SM_Carnival_Balloon_Single", ["Balloon", "String"], seed=302)
    pts = [Vector((0.04 * math.sin(math.pi * 1.5 * t), 0.02 * math.sin(math.pi * t), 0.92 * t))
           for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    for a, b in zip(pts, pts[1:]):
        beam(m, a, b, 0.012, "String", n=4)
    balloon(m, pts[-1], BALLOON_R, "Balloon", lean=(0.05, 0.0))
    return [m.finish()]


# ---- hot-air balloon -----------------------------------------------------------------------------------------------
def build_hot_air():
    m = Mesh("SM_Carnival_HotAirBalloon", ["Envelope", "Stripe", "Basket", "Rope", "Sandbag", "Pip", "Burner", "Rim"],
             seed=303)
    B, T, H = 0.92, 0.13, 1.0               # basket half size, wall thickness, height
    rbox(m, (0, 0, 0.07), (2 * B, 2 * B, 0.14), "Basket", chamfer=0.03)
    for s in (-1, 1):
        rbox(m, (s * (B - T / 2), 0, H / 2), (T, 2 * B, H), "Basket", chamfer=0.03, jitter=0.012)
        rbox(m, (0, s * (B - T / 2), H / 2), (2 * B - 2 * T + 0.01, T, H), "Basket", chamfer=0.03, jitter=0.012)
        # padded rim and a woven band
        rbox(m, (s * (B - T / 2), 0, H + 0.04), (T + 0.1, 2 * B + 0.1, 0.14), "Rim", chamfer=0.04)
        rbox(m, (0, s * (B - T / 2), H + 0.04), (2 * B + 0.1, T + 0.1, 0.14), "Rim", chamfer=0.04)
        rbox(m, (s * B, 0, 0.3), (0.05, 2 * B + 0.05, 0.1), "Rim", chamfer=0.015)
        rbox(m, (0, s * B, 0.3), (2 * B + 0.05, 0.05, 0.1), "Rim", chamfer=0.015)
    # seat pips on the floor (one per ball) and dice pips 1-4 on the four outer faces
    for x in (-0.42, 0.42):
        for y in (-0.42, 0.42):
            pip(m, (x, y, 0.14), (0, 0, 1), 0.17, "Pip", h=0.02)
    faces = [((1, 0, 0), [(0, 0)]), ((0, 1, 0), [(-0.3, 0.2), (0.3, -0.2)]),
             ((-1, 0, 0), [(-0.3, 0.2), (0, 0), (0.3, -0.2)]),
             ((0, -1, 0), [(-0.25, 0.18), (0.25, 0.18), (-0.25, -0.18), (0.25, -0.18)])]
    for nrm, dots in faces:
        n = Vector(nrm)
        side = Vector((-n.y, n.x, 0))
        for u, v in dots:
            pip(m, n * B + side * u * 1.1 + Vector((0, 0, 0.66 + v * 0.75)), n, 0.1, "Pip", h=0.035)
    # posts up to the burner and the envelope mouth
    mouth_z, mouth_r = 2.95, 0.78
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(m, (sx * (B - 0.06), sy * (B - 0.06), H + 0.08),
                 (sx * mouth_r * 0.68, sy * mouth_r * 0.68, mouth_z + 0.05), 0.03, "Rope", n=4)
    lathe(m, [(0.24, 2.05), (0.3, 2.15), (0.3, 2.45), (0.22, 2.55), (0, 2.58)], 6, "Burner", turn=30)
    for a in range(4):
        ang = math.radians(45 + 90 * a)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        beam(m, d * 0.28 + Vector((0, 0, 2.3)), d * 0.72 + Vector((0, 0, 2.3)), 0.025, "Burner", n=4)
    # envelope: 12 gores alternating red and yellow, a yellow skirt
    prof = [(0.74, mouth_z), (0.92, 3.45), (1.85, 4.45), (2.72, 5.7), (3.0, 6.9), (2.86, 8.1), (2.25, 9.15),
            (1.2, 9.8), (0, 9.98)]
    last = len(prof) - 2
    lathe(m, prof, 12, lambda j, i: "Stripe" if j == 0 else ("Envelope" if j == last or i % 2 == 0 else "Stripe"),
          origin=(0, 0, 0), jitter=0.0)
    # sandbags hanging off the rim
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0))
        dmax = max(abs(d.x), abs(d.y))
        c = d * (B / dmax + 0.12) + Vector((0, 0, 0.6))
        hull(m, blob(m.rnd, c, (0.17, 0.17, 0.22), n=12, rough=0.08), "Sandbag")
        beam(m, c + Vector((0, 0, 0.12)), d * (B / dmax + 0.03) + Vector((0, 0, H + 0.02)), 0.012, "Rope", n=3)
    # tether to a ground peg at -X
    peg = Vector((-2.4, -0.9, 0.0))
    beam(m, (-B - 0.02, -0.5, 0.3), peg + Vector((0, 0, 0.18)), 0.025, "Rope", n=4)
    lathe(m, [(0.07, -0.05), (0.07, 0.2), (0.1, 0.22), (0.1, 0.27), (0, 0.29)], 6, "Burner", origin=peg)
    cols = [[(x, y, z) for x in (-B, B) for y in (-B, B) for z in (0.0, 0.13)]]
    for s in (-1, 1):
        cols.append([(x, y, z) for x in (s * (B - T), s * B) for y in (-B, B) for z in (0.13, H + 0.08)])
        cols.append([(x, y, z) for x in (-B + T, B - T) for y in (s * (B - T), s * B) for z in (0.13, H + 0.08)])
    env = [(r * 0.96 * math.cos(2 * math.pi * i / 12), r * 0.96 * math.sin(2 * math.pi * i / 12), z)
           for r, z in prof[:-1] for i in range(12)] + [(0, 0, 9.9)]
    cols.append(env)
    return [m.finish()] + collision_hulls("SM_Carnival_HotAirBalloon", cols)


# ---- big top -------------------------------------------------------------------------------------------------------
def build_tent():
    m = Mesh("SM_Carnival_Tent_Striped", ["Canvas", "Stripe", "Pole", "Flag", "Door"], seed=304)
    n = 16
    turn = 180.0 / n                         # a flat side faces +X
    R, WH = TENT_R, TENT_WALL_H
    lathe(m, [(R + 0.08, 0), (R, WH + 0.05)], n, stripes("Canvas", "Stripe"), turn=turn - 180.0 / n)
    # roof: swoops down from the king pole, 16 gores
    prof = [(R + 0.45, WH), (R + 0.45, WH + 0.12), (3.7, 3.35), (2.45, 4.45), (1.35, 5.75), (0.55, 6.85),
            (0.18, TENT_PEAK), (0, TENT_PEAK + 0.02)]
    lathe(m, prof, n, lambda j, i: "Pole" if j == 0 else ("Canvas" if i % 2 == 0 else "Stripe"),
          turn=turn - 180.0 / n)
    valance(m, R + 0.45, WH + 0.02, n, 0.5, lambda i: "Pole" if i % 2 == 0 else "Flag", turn=0.0, lean=0.15)
    # king pole, knob and pennant
    beam(m, (0, 0, TENT_PEAK - 0.2), (0, 0, TENT_PEAK + 1.0), 0.09, "Pole", n=6)
    lathe(m, [(0, TENT_PEAK + 0.95), (0.17, TENT_PEAK + 1.05), (0.17, TENT_PEAK + 1.2), (0, TENT_PEAK + 1.3)], 6,
          "Pole")
    flag = [(0.0, 0.0), (0.0, 0.55), (1.15, 0.22)]
    sheet(m, flag, (0.94, 0.34, 0), (0, 0, 1), (-0.34, 0.94, 0), (0.05, 0, TENT_PEAK + 0.35), 0.04, "Flag")
    # doorway at +X on the flat side, with yellow posts and tied-back flaps
    xf = R * math.cos(math.pi / n) + 0.02
    arch = [(-0.8, 0.0), (0.8, 0.0), (0.8, 1.6), (0.55, 2.08), (0.0, 2.3), (-0.55, 2.08), (-0.8, 1.6)]
    sheet(m, arch, (0, 1, 0), (0, 0, 1), (1, 0, 0), (xf + 0.04, 0, 0.0), 0.06, "Door")
    # entrance porch: two poles and a little striped gable roof
    px, pw, ez, rz_ = xf + 1.7, 1.2, 2.4, 3.15
    for s in (-1, 1):
        beam(m, (px, s * pw, 0), (px, s * pw, ez + 0.05), 0.07, "Pole", n=6)
        lathe(m, [(0, ez + 0.02), (0.11, ez + 0.1), (0.11, ez + 0.2), (0, ez + 0.28)], 6, "Pole",
              origin=(px, s * pw, 0))
        ang = math.degrees(math.atan2(rz_ - ez, pw))
        run = math.hypot(pw, rz_ - ez) + 0.12
        k = 4
        for i in range(k):
            x = xf - 0.1 + (px - xf + 0.3) * (i + 0.5) / k
            rbox(m, (x, s * pw / 2, (ez + rz_) / 2 + 0.03), ((px - xf + 0.3) / k + 0.002, run, 0.07),
                 "Canvas" if i % 2 == 0 else "Stripe", rx=-s * ang, chamfer=0.012)
    sheet(m, [(-pw - 0.05, ez + 0.02), (pw + 0.05, ez + 0.02), (0.0, rz_ + 0.02)], (0, 1, 0), (0, 0, 1), (1, 0, 0),
          (px + 0.12, 0, 0), 0.05, "Flag")
    ring = lambda r, z: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    cols = [ring(R - 0.05, 0.0) + ring(R - 0.05, WH),
            ring(R + 0.35, WH) + ring(2.4, 4.4) + ring(0.5, 6.8)]
    return [m.finish()] + collision_hulls("SM_Carnival_Tent_Striped", cols)


# ---- bunting -------------------------------------------------------------------------------------------------------
def build_bunting():
    m = Mesh("SM_Carnival_Bunting", ["Line", "FlagA", "FlagB", "FlagC", "FlagD"], seed=305)
    L, sag = 4.0, 0.28
    zline = lambda x: -sag * (1 - (2 * x / L - 1) ** 2)
    k = 10
    pts = [Vector((L * i / k, 0, zline(L * i / k))) for i in range(k + 1)]
    for a, b in zip(pts, pts[1:]):
        beam(m, a, b, 0.012, "Line", n=4)
    slots = ["FlagA", "FlagB", "FlagC", "FlagD"]
    w = 0.3
    for i in range(k):
        cx = L * (i + 0.5) / k
        x0, x1 = cx - w / 2, cx + w / 2
        tip = (cx + m.rnd.uniform(-0.03, 0.03), m.rnd.uniform(-0.04, 0.04), zline(cx) - 0.3)
        tri = [(x0, 0, zline(x0) - 0.008), (x1, 0, zline(x1) - 0.008), tip]
        a = add_ring(m, [Vector(p) + Vector((0, -0.01, 0)) for p in tri])
        b = add_ring(m, [Vector(p) + Vector((0, 0.01, 0)) for p in tri])
        sl = slots[i % 4]
        m.face(a, sl)
        m.face(b[::-1], sl)
        bridge(m, a, b, sl)
    return [m.finish()]


# ---- carousel ------------------------------------------------------------------------------------------------------
def build_carousel():
    m = Mesh("SM_Carnival_Carousel", ["Canopy", "Stripe", "Pole", "Seat", "Base", "Bulb"], seed=306)
    R, D, n = CAROUSEL_R, CAROUSEL_DECK, 16
    lathe(m, [(R, 0), (R + 0.06, 0.08), (R + 0.06, 0.2), (R - 0.02, D), (R - 0.3, D + 0.02)], n,
          lambda j, i: "Pole" if j == 1 else "Base")
    # centre column with barber-pole stripes
    zs = [D] + [D + 0.6 * k for k in range(1, 8)]
    lathe(m, [(0.62, z) for z in zs[:-1]] + [(0.62, 4.45)], 8, stripes("Canopy", "Stripe"), twist=22.5)
    lathe(m, [(0.85, D), (0.85, D + 0.3), (0.65, D + 0.4)], 8, "Base")
    # canopy: fascia band with bulbs, striped cone roof, finial
    eave, fz = R + 0.3, 4.4
    prof = [(eave, fz), (eave, fz + 0.42), (eave - 0.12, fz + 0.5), (3.0, 5.4), (1.7, 6.05), (0.6, 6.45),
            (0, 6.5)]
    lathe(m, prof, n, lambda j, i: "Canopy" if j <= 1 else ("Canopy" if i % 2 == 0 else "Stripe"))
    valance(m, eave, fz + 0.01, n, 0.42, lambda i: "Canopy" if i % 2 == 0 else "Stripe", turn=0.0, lean=0.05)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        rr = eave * math.cos(math.pi / n) + 0.02
        bulb(m, (rr * math.cos(a), rr * math.sin(a), fz + 0.21), r=0.12)
    lathe(m, [(0, 6.42), (0.28, 6.56), (0.28, 6.76), (0, 6.92)], 8, "Pole")
    lathe(m, [(0.09, 6.86), (0, 7.2)], 6, "Pole")
    # six brass poles with ball seats, staggered heights
    for k in range(6):
        a = math.radians(60 * k + 30)
        c = Vector((3.0 * math.cos(a), 3.0 * math.sin(a), 0))
        beam(m, c + Vector((0, 0, D)), c + Vector((0, 0, fz)), 0.055, "Pole", n=6)
        z = 1.3 if k % 2 == 0 else 1.9
        sr = 0.52
        lathe(m, [(0, z - sr), (sr * 0.7, z - sr * 0.7), (sr, z - 0.08), (sr, z + 0.08), (sr * 0.7, z + sr * 0.7),
                  (0, z + sr)], 8, lambda j, i: "Stripe" if j == 2 else "Seat", origin=(c.x, c.y, 0), turn=22.5)
        for dz in (-0.5, 0.5):                          # brass collars above and below
            lathe(m, [(0.09, z + dz * 1.1 - 0.05), (0.09, z + dz * 1.1 + 0.05)], 6, "Pole", origin=(c.x, c.y, 0))
    ring = lambda r, z: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    cols = [ring(R, 0) + ring(R, D - 0.01), ring(0.8, D) + ring(0.6, fz), ring(eave - 0.1, fz) + ring(0.5, 6.4)]
    return [m.finish()] + collision_hulls("SM_Carnival_Carousel", cols)


# ---- ferris wheel --------------------------------------------------------------------------------------------------
def build_ferris():
    m = Mesh("SM_Carnival_FerrisWheel", ["Frame", "Gondola", "GondolaB", "Bulb", "Base"], seed=307)
    H, R, G = WHEEL_HUB, WHEEL_R, WHEEL_GAP
    rbox(m, (0, 0, 0.2), (10.4, 4.2, 0.4), "Base", chamfer=0.08, jitter=0.03)
    P = lambda r, a, y: Vector((r * math.cos(a), y, H + r * math.sin(a)))
    n = 16
    for y in (-G, G):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            bar(m, P(R, a0, y), P(R, a1, y), 0.36, 0.36, "Frame", up=(0, 1, 0))
            bar(m, P(R * 0.56, a0, y), P(R * 0.56, a1, y), 0.22, 0.22, "Frame", up=(0, 1, 0))
            bar(m, P(0.8, a0, y), P(R, a0, y), 0.18, 0.18, "Frame", up=(0, 1, 0))
            yo = y + (0.2 if y > 0 else -0.2)
            bulb(m, P(R, a0, yo), r=0.2)
            bulb(m, P(R * 0.78, a0, yo), r=0.15)
            bulb(m, P(R * 0.56, a0 + math.pi / n, yo - (0.0 if y > 0 else 0.0)), r=0.15)
    lathe(m, [(0.95, -G - 0.3), (0.95, G + 0.3)], 8, "Base", origin=(0, 0, H), axis=(0, 1, 0), turn=22.5)
    for s in (-1, 1):                                    # red hub caps
        lathe(m, [(0.7, 0.0), (0.7, 0.12), (0.4, 0.3), (0, 0.36)], 8, "Gondola", origin=(0, s * (G + 0.28), H),
              axis=(0, s, 0), turn=22.5)
    lathe(m, [(0.3, -1.75), (0.3, 1.75)], 6, "Frame", origin=(0, 0, H), axis=(0, 1, 0))
    # A-frames
    for s in (-1, 1):
        for sx in (-1, 1):
            bar(m, (sx * 4.7, s * 1.85, 0.4), (sx * 0.25, s * 1.6, H), 0.3, 0.3, "Frame", up=(0, 1, 0))
        bar(m, (-3.05, s * 1.76, 3.4), (3.05, s * 1.76, 3.4), 0.22, 0.22, "Frame", up=(0, 1, 0))
    # gondolas at 8 pins between the planes
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        pin = P(R, a, 0)
        bar(m, pin + Vector((0, -G, 0)), pin + Vector((0, G, 0)), 0.16, 0.16, "Frame")
        sl = "Gondola" if k % 2 == 0 else "GondolaB"
        o = (pin.x, pin.y, pin.z)
        beam(m, pin, pin - Vector((0, 0, 1.15)), 0.05, "Frame", n=4)
        lathe(m, [(0.86, -0.78), (0.86, -0.68), (0.48, -0.44), (0, -0.33)], 8, sl, origin=o, turn=22.5)
        lathe(m, [(0, -1.98), (0.5, -1.95), (0.76, -1.68), (0.82, -1.18), (0.74, -1.1), (0, -1.1)], 8,
              lambda j, i: "Frame" if j == 3 else sl, origin=o, turn=22.5)
        bulb(m, pin - Vector((0, 0, 0.3)), r=0.09)
    cols = [[(x, y, z) for x in (-5.2, 5.2) for y in (-2.1, 2.1) for z in (0, 0.4)]]
    for s in (-1, 1):
        cols.append([(sx * 4.6, s * 1.95, z) for sx in (-1, 1) for z in (0.4, 0.5)]
                    + [(0, s * 1.45, H), (0, s * 1.75, H)])
    cols.append([P(R + 0.1, 2 * math.pi * k / 16, y) for k in range(16) for y in (-G - 0.1, G + 0.1)])
    return [m.finish()] + collision_hulls("SM_Carnival_FerrisWheel", cols)


# ---- game stall ----------------------------------------------------------------------------------------------------
def build_stall():
    m = Mesh("SM_Carnival_GameStall", ["Wood", "Awning", "Stripe", "Prize", "Bulb"], seed=308)
    LY = 1.45
    # counter with blue/white striped front boards
    rbox(m, (0.5, 0, 0.47), (0.6, 2 * LY - 0.1, 0.94), "Wood")
    k = 7
    for i in range(k):
        y = -LY + 0.05 + (2 * LY - 0.1) * (i + 0.5) / k
        rbox(m, (0.82, y, 0.47), (0.06, (2 * LY - 0.1) / k - 0.02, 0.88), "Awning" if i % 2 == 0 else "Stripe",
             rz=m.rnd.uniform(-1, 1), jitter=0.006)
    rbox(m, (0.55, 0, 0.98), (0.86, 2 * LY + 0.1, 0.08), "Wood", chamfer=0.025)
    # ring-toss bottles and two rings on the counter
    for ix, x in enumerate((0.38, 0.62)):
        for iy, y in enumerate((-0.7, -0.35, 0.0, 0.35, 0.7)):
            lathe(m, [(0.08, 1.02), (0.08, 1.19), (0.036, 1.27), (0.036, 1.37)], 6,
                  "Stripe" if (ix + iy) % 2 else "Awning", origin=(x + 0.03 * (iy % 2), y, 0))
    torus(m, (0.75, -1.1, 1.04), 0.12, 0.022, "Prize", n=8)
    torus(m, (0.7, 1.05, 1.04), 0.12, 0.022, "Prize", n=8)
    # back wall and prize shelves
    rbox(m, (-0.85, 0, 1.25), (0.1, 2 * LY, 2.5), "Wood", chamfer=0.02)
    for i in range(k):                                      # striped boards on the back
        y = -LY + 0.05 + (2 * LY - 0.1) * (i + 0.5) / k
        rbox(m, (-0.92, y, 0.6), (0.05, (2 * LY - 0.1) / k - 0.02, 1.1), "Awning" if i % 2 == 0 else "Stripe",
             jitter=0.004)
    for z in (1.25, 1.85):
        rbox(m, (-0.65, 0, z), (0.34, 2 * LY - 0.2, 0.06), "Wood", chamfer=0.015)
        for i in range(4):                                  # chunky teddies: body, head, snout, ears, blue bow
            y = -1.0 + 0.66 * i + m.rnd.uniform(-0.04, 0.04)
            x = -0.66
            s = m.rnd.uniform(0.84, 0.94)
            zb = z + 0.03
            hull(m, blob(m.rnd, (x, y, zb + 0.15 * s), (0.13 * s, 0.16 * s, 0.15 * s), n=12, rough=0.03, zmin=zb),
                 "Prize")
            hull(m, blob(m.rnd, (x + 0.02, y, zb + 0.38 * s), (0.12 * s, 0.13 * s, 0.11 * s), n=12, rough=0.03),
                 "Prize")
            hull(m, blob(m.rnd, (x + 0.13 * s, y, zb + 0.35 * s), (0.05, 0.055, 0.045), n=6, rough=0.02), "Stripe")
            for dy in (-0.1, 0.1):
                lathe(m, [(0.055, -0.02), (0.055, 0.02), (0, 0.035)], 6, "Prize",
                      origin=(x, y + dy * s, zb + 0.49 * s), axis=(0.6, 0, 1))
            hull(m, [(x + 0.11 * s, y + dy, zb + 0.27 * s + dz) for dy in (-0.09, 0.09) for dz in (-0.04, 0.04)]
                 + [(x + 0.13 * s, y, zb + 0.27 * s)], "Awning")
    # posts
    for y in (-LY, LY):
        rbox(m, (0.86, y, 1.15), (0.12, 0.12, 2.3), "Wood", chamfer=0.02, jitter=0.006)
        rbox(m, (-0.85, y, 1.35), (0.12, 0.12, 2.7), "Wood", chamfer=0.02, jitter=0.006)
    # awning sloping to the front, scalloped valance, bulbs along the front edge
    x0, z0, x1, z1 = -0.95, 2.78, 1.05, 2.3
    run = math.hypot(x1 - x0, z1 - z0)
    ang = math.degrees(math.atan2(z0 - z1, x1 - x0))
    k = 6
    w = (2 * LY + 0.2) / k
    for i in range(k):
        y = -LY - 0.1 + w * (i + 0.5)
        sl = "Awning" if i % 2 == 0 else "Stripe"
        rbox(m, ((x0 + x1) / 2, y, (z0 + z1) / 2 + 0.07), (run, w + 0.002, 0.07), sl, ry=ang, chamfer=0.012)
        sheet(m, scallop(w, 0.3), (0, 1, 0), (0, 0, 1), (1, 0, 0), (x1, y, z1 + 0.09), 0.04, sl)
    for i in range(7):
        y = -LY + 2 * LY * i / 6
        bulb(m, (x1 + 0.04, y, z1 - 0.05), r=0.07)
    counter = [(x, y, z) for x in (0.2, 0.84) for y in (-LY - 0.04, LY + 0.04) for z in (0.0, 1.0)]
    back = [(x, y, z) for x in (-0.91, -0.8) for y in (-LY - 0.04, LY + 0.04) for z in (0.0, 2.7)]
    return [m.finish()] + collision_hulls("SM_Carnival_GameStall", [counter, back])


# ---- banner arch ---------------------------------------------------------------------------------------------------
def build_arch():
    m = Mesh("SM_Carnival_BannerArch", ["Post", "Board", "Trim", "Bulb"], seed=309)
    PY, PH = 3.6, 5.0
    for s in (-1, 1):
        o = (0, s * PY, 0)
        lathe(m, [(0.6, 0), (0.6, 0.4), (0.52, 0.45)], 4, "Trim", origin=o, turn=45)
        lathe(m, [(0.49, 0.45), (0.44, PH)], 4, "Post", origin=o, turn=45)
        for z in (1.4, 2.6, 3.8):
            lathe(m, [(0.53, z), (0.53, z + 0.18)], 4, "Trim", origin=o, turn=45)
        lathe(m, [(0.56, PH), (0.56, PH + 0.12), (0.4, PH + 0.16)], 4, "Trim", origin=o, turn=45)
        lathe(m, [(0, PH + 0.12), (0.22, PH + 0.22), (0.3, PH + 0.42), (0.22, PH + 0.62), (0, PH + 0.72)], 8, "Trim",
              origin=o)
        for z in (0.8, 2.0, 3.2, 4.4):                      # bulbs on the front and back faces
            for sx in (-1, 1):
                bulb(m, (sx * 0.36, s * PY, z), r=0.12)
    # arched board: trim behind, yellow board proud of it on both faces
    def outline(grow):
        pts = [(-PY + 0.25 - grow, 3.85 - grow), (PY - 0.25 + grow, 3.85 - grow)]
        k = 10
        for i in range(k + 1):
            t = 1 - i / k
            y = (PY - 0.25 + grow) * (2 * t - 1)
            pts.append((y, 5.05 + grow + 0.65 * (1 - (2 * t - 1) ** 2)))
        return pts
    sheet(m, outline(0.18), (0, 1, 0), (0, 0, 1), (1, 0, 0), (0, 0, 0), 0.3, "Trim")
    sheet(m, outline(0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0), (0, 0, 0), 0.38, "Board")
    # bulbs round the border on both faces
    ol = outline(0.09)
    ring = ol[:]
    per = 0.0
    segs = list(zip(ring, ring[1:] + ring[:1]))
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs)
    step = total / 24
    acc = 0.0
    for a, b in segs:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc < L:
            t = acc / L
            y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            for sx in (-1, 1):
                bulb(m, (sx * 0.17, y, z), r=0.11)
            acc += step
        acc -= L
    k = 13                                                  # pennants under the board
    w = (2 * PY - 0.9) / k
    for i in range(k):
        y = -PY + 0.45 + w * (i + 0.5)
        tri = [(-w / 2 + 0.02, 0.0), (w / 2 - 0.02, 0.0), (0.0, -0.42)]
        sheet(m, tri, (0, 1, 0), (0, 0, 1), (1, 0, 0), (0, y, 3.7), 0.04, "Post" if i % 2 == 0 else "Trim")
    cols = []
    for s in (-1, 1):
        cols.append([(x, s * PY + y, z) for x in (-0.42, 0.42) for y in (-0.42, 0.42) for z in (0.0, PH + 0.6)])
    cols.append([(x, y, z) for x in (-0.17, 0.17) for y, z in outline(0.1)])
    return [m.finish()] + collision_hulls("SM_Carnival_BannerArch", cols)


# ---- game show podium ----------------------------------------------------------------------------------------------
def build_podium():
    m = Mesh("SM_Carnival_ShowPodium", ["Body", "Trim", "Panel", "Buzzer"], seed=310)
    foot = [(0.4, -0.45), (0.4, 0.45), (0.26, 0.6), (-0.33, 0.6), (-0.4, 0.5), (-0.4, -0.5), (-0.33, -0.6),
            (0.26, -0.6)]
    def ring(scale, dx, z):
        return [(x * scale + dx, y * scale, z) for x, y in foot]
    rings = [ring(1.06, 0.0, 0.0), ring(1.06, 0.0, 0.08), ring(0.98, 0.0, 0.1), ring(0.98, 0.0, 0.16),
             ring(0.9, 0.0, 0.16), ring(1.14, 0.05, 1.04),
             ring(1.22, 0.06, 1.04), ring(1.22, 0.06, 1.14), ring(1.16, 0.06, 1.18)]
    slots = ["Trim", "Trim", "Trim", "Trim", "Body", "Trim", "Trim", "Trim"]
    loops = [add_ring(m, r) for r in rings]
    m.face(loops[0][::-1], "Trim")
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], slots[i])
    m.face(loops[-1], "Body")
    # score panel on the front face (leans with the flare), trim frame behind it
    x_at = lambda z: 0.36 + (z - 0.16) / 0.88 * 0.146
    lean = Vector((0.88, 0, -0.146)).normalized()
    for grow, out, sl in ((0.05, 0.02, "Trim"), (0.0, 0.045, "Panel")):
        pts = []
        for y in (-0.33 - grow, 0.33 + grow):
            for z in (0.42 - grow, 0.88 + grow):
                base = Vector((x_at(z), y, z))
                pts += [base - lean * 0.02, base + lean * out]
        hull(m, pts, sl)
    # star decal under the panel
    star = []
    for k in range(10):
        a = math.radians(90 + 36 * k)
        r = 0.12 if k % 2 == 0 else 0.05
        star.append((r * math.cos(a), r * math.sin(a)))
    z = 0.27
    sheet(m, [(-x, y) for x, y in star], (0, 1, 0), (0, 0, 1), lean, Vector((x_at(z) + 0.01, 0, z)), 0.04, "Trim")
    # big buzzer
    lathe(m, [(0.25, 1.18), (0.25, 1.24), (0.21, 1.26)], 10, "Trim", origin=(0.04, 0, 0))
    lathe(m, [(0.2, 1.25), (0.2, 1.3), (0.15, 1.4), (0.07, 1.44), (0, 1.45)], 10, "Buzzer", origin=(0.04, 0, 0))
    return [m.finish(), collision_box("SM_Carnival_ShowPodium", (0.92, 1.3, 1.2), (0.0, 0, 0.6))]


# ---- floor pad -----------------------------------------------------------------------------------------------------
def build_pad():
    m = Mesh("SM_Carnival_FloorPad", ["Pad", "Rim"], seed=311)
    o = Outline(2.0, 2.0, r=0.4, seg=3, step=0.7)
    specs = [(-0.02, -0.15), (0.0, -0.035), (0.04, 0.0), (0.16, 0.0), (0.42, 0.0), (0.5, 0.0)]
    loops = [add_ring(m, o.ring(inset=i, z=z)) for i, z in specs]
    slots = ["Pad", "Rim", "Rim", "Pad", "Rim"]
    m.face(loops[0][::-1], "Pad")
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], slots[i])
    m.face(loops[-1], "Pad")
    return [m.finish(), collision_box("SM_Carnival_FloorPad", (2.0, 2.0, 0.15), (0, 0, -0.075))]


# ---- big screen ----------------------------------------------------------------------------------------------------
def build_screen():
    m = Mesh("SM_Carnival_BigScreen", ["Frame", "Screen", "Leg"], seed=312)
    W, Z0, Z1 = 7.6, 1.85, 6.0                   # frame width (Y) and height range
    zc, h = (Z0 + Z1) / 2, Z1 - Z0
    rbox(m, (-0.05, 0, zc), (0.5, W - 0.2, h - 0.2), "Frame", chamfer=0.06)
    rbox(m, (0.22, 0, zc), (0.06, W - 0.7, h - 0.7), "Screen")
    t = 0.38
    rbox(m, (0.2, 0, Z1 - t / 2), (0.36, W, t), "Frame", chamfer=0.07, jitter=0.02)
    rbox(m, (0.2, 0, Z0 + t / 2), (0.36, W, t), "Frame", chamfer=0.07, jitter=0.02)
    for s in (-1, 1):
        rbox(m, (0.2, s * (W / 2 - t / 2), zc), (0.36, t, h - 2 * t + 0.02), "Frame", chamfer=0.07, jitter=0.02)
        # legs: column up behind the frame, foot plate, brace to the back
        y = s * 2.6
        rbox(m, (-0.42, y, (Z1 - 0.3) / 2), (0.3, 0.3, Z1 - 0.3), "Leg", chamfer=0.04)
        rbox(m, (-0.1, y, 0.06), (1.2, 0.6, 0.12), "Leg", chamfer=0.03, jitter=0.01)
        bar(m, (-0.65, y, 0.12), (-0.5, y, 1.6), 0.12, 0.12, "Leg", up=(0, 1, 0))
        bar(m, (0.4, y, 0.12), (-0.3, y, 1.6), 0.12, 0.12, "Leg", up=(0, 1, 0))
    for z in (Z0 + 0.5, Z1 - 0.7):                     # back rails tie the legs together behind the frame
        rbox(m, (-0.42, 0, z), (0.16, 5.5, 0.18), "Leg", chamfer=0.03)
    for s in (-1, 1):                                  # service boxes on the back of the frame
        rbox(m, (-0.36, s * 1.2, zc), (0.14, 1.1, 1.5), "Leg", chamfer=0.04, jitter=0.01)
    for s in (-1, 1):
        for z in (Z0 + 0.6, Z1 - 0.6):                 # chunky bolts on the frame corners
            lathe(m, [(0.11, 0.0), (0.11, 0.04), (0.06, 0.07), (0, 0.07)], 6, "Leg",
                  origin=(0.38, s * (W / 2 - t / 2), z), axis=(1, 0, 0))
    cols = [[(x, y, z) for x in (-0.3, 0.38) for y in (-W / 2, W / 2) for z in (Z0, Z1)]]
    for s in (-1, 1):
        cols.append([(x, s * 2.6 + y, z) for x in (-0.7, 0.5) for y in (-0.3, 0.3) for z in (0.0, Z0)])
    return [m.finish()] + collision_hulls("SM_Carnival_BigScreen", cols)


# ---- speaker stack -------------------------------------------------------------------------------------------------
def cone(m, centre, fwd, r):
    """Speaker cone on a face: metal rim ring, dished cone, dust cap."""
    prof = [(1.08 * r, -0.01), (1.08 * r, 0.05), (0.9 * r, 0.06), (0.4 * r, 0.02), (0.34 * r, 0.05), (0, 0.07)]
    lathe(m, prof, 10, lambda j, i: "Trim" if j <= 1 else "Cone", origin=centre, axis=fwd)


def build_speakers():
    m = Mesh("SM_Carnival_SpeakerStack", ["Cabinet", "Cone", "Trim"], seed=313)
    z = 0.0
    specs = [((0.9, 1.4, 1.05), 0.0, 0.0), ((0.86, 1.32, 1.0), 3.5, 0.03), ((0.8, 1.2, 0.82), -4.0, -0.02)]
    for k, ((sx, sy, sz), rz, dy) in enumerate(specs):
        cz = z + sz / 2
        rbox(m, (0, dy, cz), (sx, sy, sz), "Cabinet", rz=rz, chamfer=0.05, jitter=0.012)
        R = Matrix.Rotation(math.radians(rz), 3, "Z")
        fwd = R @ Vector((1, 0, 0))
        side = R @ Vector((0, 1, 0))
        front = Vector((0, dy, cz)) + fwd * (sx / 2 - 0.01)
        if k == 0:
            cones = [(-0.33, 0.0, 0.3), (0.33, 0.0, 0.3)]
        elif k == 1:
            cones = [(0.0, -0.08, 0.36), (0.42, 0.3, 0.1), (-0.42, 0.3, 0.1)]
        else:
            cones = [(-0.28, 0.0, 0.24), (0.28, 0.0, 0.24)]
        for u, v, r in cones:
            cone(m, front + side * u + Vector((0, 0, v)), fwd, r)
        for su in (-1, 1):                              # metal corner caps on the front corners
            for sv in (-1, 1):
                c = Vector((0, dy, cz)) + fwd * (sx / 2 - 0.04) + side * (su * (sy / 2 - 0.04)) + Vector(
                    (0, 0, sv * (sz / 2 - 0.04)))
                rbox(m, c, (0.13, 0.13, 0.13), "Trim", rz=rz, chamfer=0.025)
        z += sz
    return [m.finish(), collision_box("SM_Carnival_SpeakerStack", (0.86, 1.36, z - 0.02), (0, 0, z / 2))]


# ---- lighting truss ------------------------------------------------------------------------------------------------
def build_truss():
    m = Mesh("SM_Carnival_LightTruss", ["Truss", "Lamp", "Beam"], seed=314)
    L, h = 4.0, 0.2
    corners = [(-h, -h), (h, -h), (h, h), (-h, h)]          # (y, z)
    for y, z in corners:
        beam(m, (-L / 2, y, z), (L / 2, y, z), 0.035, "Truss", n=6)
    k = 8
    for f in range(4):
        (ya, za), (yb, zb) = corners[f], corners[(f + 1) % 4]
        for i in range(k):
            x0, x1 = -L / 2 + L * i / k, -L / 2 + L * (i + 1) / k
            p0 = (x0, ya, za) if i % 2 == 0 else (x0, yb, zb)
            p1 = (x1, yb, zb) if i % 2 == 0 else (x1, ya, za)
            beam(m, p0, p1, 0.018, "Truss", n=4)
    for x in (-L / 2, L / 2):                               # end frames
        for f in range(4):
            (ya, za), (yb, zb) = corners[f], corners[(f + 1) % 4]
            bar(m, (x, ya, za), (x, yb, zb), 0.06, 0.06, "Truss", up=(1, 0, 0))
    for i, x in enumerate((-1.25, 0.0, 1.25)):
        top = Vector((x, 0, -h - 0.03))
        rbox(m, top, (0.14, 0.14, 0.08), "Lamp", chamfer=0.02)                 # clamp
        beam(m, top, top - Vector((0, 0, 0.12)), 0.025, "Lamp", n=4)
        yaw = (-18, 0, 18)[i]
        tilt = 40.0
        d = Vector((math.sin(math.radians(tilt)), 0, -math.cos(math.radians(tilt))))
        d = Matrix.Rotation(math.radians(yaw), 3, "Z") @ d
        c = top - Vector((0, 0, 0.3))
        side = Vector((0, 0, 1)).cross(d).normalized()
        for s in (-1, 1):                                                       # yoke
            bar(m, top - Vector((0, 0, 0.12)) + side * s * 0.17, c + side * s * 0.17, 0.035, 0.035, "Lamp",
                up=d)
        bar(m, top - Vector((0, 0, 0.12)) - side * 0.17, top - Vector((0, 0, 0.12)) + side * 0.17, 0.04, 0.04,
            "Lamp", up=d)
        lathe(m, [(0.07, -0.22), (0.13, -0.17), (0.15, 0.05), (0.17, 0.12), (0.17, 0.16)], 8, "Lamp", origin=c,
              axis=d, turn=22.5)
        lathe(m, [(0.14, 0.15), (0.14, 0.175), (0, 0.185)], 8, "Beam", origin=c, axis=d, turn=22.5)
    return [m.finish()]


# ---- giant drum ----------------------------------------------------------------------------------------------------
def build_drum():
    m = Mesh("SM_Carnival_DrumGiant", ["Shell", "Hoop", "Skin", "Stick"], seed=315)
    R, S, n = DRUM_R, DRUM_SKIN, 16
    prof = [(R + 0.05, 0.0), (R + 0.11, 0.04), (R + 0.11, 0.26), (R, 0.3), (R, S - 0.26), (R + 0.11, S - 0.22),
            (R + 0.11, S), (R - 0.02, S + 0.04), (R - 0.12, S), (0, S)]
    lathe(m, prof, n, lambda j, i: "Shell" if j == 3 else ("Skin" if j >= 7 else "Hoop"))
    # V cords (white) between the hoops, brass lugs where they meet
    k = 12
    for i in range(k):
        a0, a1 = 2 * math.pi * i / k, 2 * math.pi * (i + 0.5) / k
        top = Vector(((R + 0.06) * math.cos(a0), (R + 0.06) * math.sin(a0), S - 0.27))
        bot = Vector(((R + 0.06) * math.cos(a1), (R + 0.06) * math.sin(a1), 0.33))
        top2 = Vector(((R + 0.06) * math.cos(a0 + 2 * math.pi / k), (R + 0.06) * math.sin(a0 + 2 * math.pi / k),
                       S - 0.27))
        beam(m, top, bot, 0.035, "Skin", n=4)
        beam(m, bot, top2, 0.035, "Skin", n=4)
        d = Vector((math.cos(a1), math.sin(a1), 0))
        rbox(m, bot + d * 0.03 + Vector((0, 0, 0.12)), (0.1, 0.16, 0.24), "Hoop", rz=math.degrees(a1), chamfer=0.03)
        d0 = Vector((math.cos(a0), math.sin(a0), 0))
        rbox(m, top + d0 * 0.03 - Vector((0, 0, 0.1)), (0.1, 0.16, 0.24), "Hoop", rz=math.degrees(a0), chamfer=0.03)
    # two sticks leaning on the rim at +X, crossed
    for s in (-1, 1):
        a = Vector((2.4, s * 0.5, 0.0))
        b = Vector((1.72, -s * 0.28, 2.42))
        d = (b - a).normalized()
        u = d.cross(Vector((0, 0, 1))).normalized()
        loops = []
        for t, r in ((0.0, 0.1), (0.5, 0.09), (0.92, 0.07)):
            p = a.lerp(b, t)
            loops.append(add_ring(m, [p + (u * math.cos(2 * math.pi * q / 6) + d.cross(u) * math.sin(2 * math.pi * q / 6))
                                      * r for q in range(6)]))
        m.face(loops[0][::-1], "Stick")
        for la, lb in zip(loops, loops[1:]):
            bridge(m, la, lb, "Stick")
        m.face(loops[-1], "Stick")
        hull(m, blob(m.rnd, b, (0.18, 0.18, 0.17), n=12, rough=0.05), "Stick")
    ring = lambda r, z: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    return [m.finish()] + collision_hulls("SM_Carnival_DrumGiant", [ring(R + 0.06, 0) + ring(R + 0.06, S)])


# ---- confetti cannon -----------------------------------------------------------------------------------------------
def build_cannon():
    m = Mesh("SM_Carnival_ConfettiCannon", ["Barrel", "Band", "Stand"], seed=316)
    lathe(m, [(0.4, 0.0), (0.4, 0.07), (0.3, 0.13), (0, 0.14)], 8, "Stand", turn=22.5)
    lathe(m, [(0.09, 0.12), (0.09, 0.48)], 6, "Stand")
    rbox(m, (0, 0, 0.5), (0.3, 0.74, 0.1), "Stand", chamfer=0.02)
    piv = Vector((0, 0, 0.72))
    for s in (-1, 1):
        rbox(m, (0, s * 0.33, 0.62), (0.2, 0.07, 0.3), "Stand", chamfer=0.02)
        lathe(m, [(0.08, 0.0), (0.08, 0.05), (0.05, 0.07)], 6, "Band", origin=piv + Vector((0, s * 0.36, 0)),
              axis=(0, s, 0))
    lathe(m, [(0.06, -0.36), (0.06, 0.36)], 6, "Stand", origin=piv, axis=(0, 1, 0))
    d = Vector((math.cos(math.radians(38)), 0, math.sin(math.radians(38))))
    prof = [(0, -0.42), (0.17, -0.4), (0.23, -0.32), (0.23, -0.2), (0.25, -0.18), (0.25, -0.08), (0.23, -0.06),
            (0.23, 0.32), (0.25, 0.34), (0.25, 0.42), (0.3, 0.56), (0.36, 0.66), (0.33, 0.7), (0.24, 0.66),
            (0.18, 0.5), (0, 0.5)]
    def sl(j, i):
        if j in (3, 4, 5, 8, 9):
            return "Band"
        if j >= 11:
            return "Band"
        return "Barrel"
    lathe(m, prof, 10, sl, origin=piv, axis=d, turn=18)
    return [m.finish(), collision_box("SM_Carnival_ConfettiCannon", (0.8, 0.76, 1.2), (0.12, 0, 0.6))]


# ---- stage ---------------------------------------------------------------------------------------------------------
def build_stage():
    m = Mesh("SM_Carnival_Stage", ["Deck", "Skirt", "Trim", "Light", "Hood"], seed=317)
    S, Hh = 4.0, STAGE_H
    k = 8
    w = S / k
    for i in range(k):                                     # planks run front to back
        y = -S / 2 + w * (i + 0.5)
        rbox(m, (0, y, Hh - 0.04), (S, w - 0.025, 0.08), "Deck", chamfer=0.012, jitter=0.004)
    # pleated skirt all the way round (counter-clockwise outline, pleats poke out 7 cm)
    h, np_ = S / 2 - 0.03, 20
    corners = [(h, -h), (h, h), (-h, h), (-h, -h)]
    pts = []
    for c in range(4):
        (ax, ay), (bx, by) = corners[c], corners[(c + 1) % 4]
        nx, ny = (by - ay) / (2 * h), -(bx - ax) / (2 * h)       # outward normal of this side
        for i in range(np_):
            t = i / np_
            o = 0.07 if i % 2 else 0.0
            pts.append((ax + (bx - ax) * t + nx * o, ay + (by - ay) * t + ny * o))
    prism(m, pts, 0.0, Hh - 0.08, "Skirt")
    # brass rails top and bottom on every side, chunky corner posts
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0))
        rbox(m, d * (S / 2 + 0.06) + Vector((0, 0, Hh - 0.12)), (0.14, S + 0.06, 0.1), "Trim", rz=ang,
             chamfer=0.025)
        rbox(m, d * (S / 2 + 0.05) + Vector((0, 0, 0.05)), (0.12, S + 0.04, 0.1), "Trim", rz=ang, chamfer=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(m, (sx * (S / 2 + 0.04), sy * (S / 2 + 0.04), (Hh - 0.1) / 2), (0.16, 0.16, Hh - 0.1), "Trim",
                 chamfer=0.03, jitter=0.005)
    # footlights: black hoods on the lip with a glowing slanted lens
    for i in range(5):
        y = -1.6 + 0.8 * i
        rbox(m, (S / 2 + 0.19, y, Hh - 0.2), (0.26, 0.5, 0.2), "Hood", chamfer=0.035)
        hull(m, [(x, y + dy, z) for dy in (-0.2, 0.2)
                 for x, z in ((S / 2 + 0.1, Hh - 0.12), (S / 2 + 0.3, Hh - 0.1), (S / 2 + 0.3, Hh - 0.07),
                              (S / 2 + 0.1, Hh - 0.03))], "Light")
    return [m.finish(), collision_box("SM_Carnival_Stage", (S, S, Hh), (0, 0, Hh / 2))]


# ---- queue barrier -------------------------------------------------------------------------------------------------
def build_barrier():
    m = Mesh("SM_Carnival_Barrier", ["Post", "Rope"], seed=318)
    for s in (-1, 1):
        o = (0, s * 1.0, 0)
        lathe(m, [(0.19, 0.0), (0.19, 0.04), (0.12, 0.08), (0.04, 0.1), (0.035, 0.88), (0.06, 0.9), (0.07, 0.94),
                  (0.06, 0.98), (0, 1.0)], 8, "Post", origin=o, turn=22.5)
    pts = []
    for i in range(9):
        t = i / 8
        pts.append(Vector((0.0, -0.96 + 1.92 * t, 0.86 - 0.28 * (1 - (2 * t - 1) ** 2))))
    for a, b in zip(pts, pts[1:]):
        beam(m, a, b, 0.03, "Rope", n=6)
    return [m.finish(), collision_box("SM_Carnival_Barrier", (0.3, 2.2, 0.95), (0, 0, 0.475))]


ASSETS = [
    Asset("SM_Carnival_Balloon_Cluster", build_balloon_cluster,
          {"BalloonA": mi("PropRed"), "BalloonB": mi("PropYellow"), "BalloonC": mi("PropBlue"),
           "String": mi("PropWhite"), "Weight": mi("PropMetal")}),
    Asset("SM_Carnival_Balloon_Single", build_balloon_single, {"Balloon": mi("PropRed"), "String": mi("PropWhite")}),
    Asset("SM_Carnival_HotAirBalloon", build_hot_air,
          {"Envelope": mi("PropRed"), "Stripe": mi("PropYellow"), "Basket": mi("PropThatch"), "Rope": mi("PropRope"),
           "Sandbag": mi("PropCanvas"), "Pip": mi("PropWhite"), "Burner": mi("PropMetalDark"),
           "Rim": mi("PropWoodMid")}),
    Asset("SM_Carnival_Tent_Striped", build_tent,
          {"Canvas": mi("PropRed"), "Stripe": mi("PropWhite"), "Pole": mi("PropYellow"), "Flag": mi("PropBlue"),
           "Door": mi("PropBlack")}),
    Asset("SM_Carnival_Bunting", build_bunting,
          {"Line": mi("PropWhite"), "FlagA": mi("PropRed"), "FlagB": mi("PropYellow"), "FlagC": mi("PropBlue"),
           "FlagD": mi("PropGreen")}),
    Asset("SM_Carnival_Carousel", build_carousel,
          {"Canopy": mi("PropPink"), "Stripe": mi("PropWhite"), "Pole": mi("PropBrass"), "Seat": mi("PropBlue"),
           "Base": mi("PropPurple"), "Bulb": mi("PropGlowWarm")}),
    Asset("SM_Carnival_FerrisWheel", build_ferris,
          {"Frame": mi("PropWhite"), "Gondola": mi("PropRed"), "GondolaB": mi("PropYellow"),
           "Bulb": mi("PropGlowWarm"), "Base": mi("PropMetal")}),
    Asset("SM_Carnival_GameStall", build_stall,
          {"Wood": mi("PropWoodLight"), "Awning": mi("PropBlue"), "Stripe": mi("PropWhite"), "Prize": mi("PropPink"),
           "Bulb": mi("PropGlowWarm")}),
    Asset("SM_Carnival_BannerArch", build_arch,
          {"Post": mi("PropRed"), "Board": mi("PropYellow"), "Trim": mi("PropWhite"), "Bulb": mi("PropGlowWarm")}),
    Asset("SM_Carnival_ShowPodium", build_podium,
          {"Body": mi("PropPurple"), "Trim": mi("PropYellow"), "Panel": mi("PropGlowCyan"), "Buzzer": mi("PropRed")}),
    Asset("SM_Carnival_FloorPad", build_pad, {"Pad": mi("PropBlue"), "Rim": mi("PropGlowCyan")}),
    Asset("SM_Carnival_BigScreen", build_screen,
          {"Frame": mi("PropBlack"), "Screen": mi("PropGlowCyan"), "Leg": mi("PropMetal")}),
    Asset("SM_Carnival_SpeakerStack", build_speakers,
          {"Cabinet": mi("PropBlack"), "Cone": mi("PropMetalDark"), "Trim": mi("PropMetal")}),
    Asset("SM_Carnival_LightTruss", build_truss,
          {"Truss": mi("PropMetal"), "Lamp": mi("PropBlack"), "Beam": mi("PropGlowWarm")}),
    Asset("SM_Carnival_DrumGiant", build_drum,
          {"Shell": mi("PropRed"), "Hoop": mi("PropBrass"), "Skin": mi("PropWhite"), "Stick": mi("PropWoodLight")}),
    Asset("SM_Carnival_ConfettiCannon", build_cannon,
          {"Barrel": mi("PropPink"), "Band": mi("PropYellow"), "Stand": mi("PropMetal")}),
    Asset("SM_Carnival_Stage", build_stage,
          {"Deck": mi("PropWoodLight"), "Skirt": mi("PropRed"), "Trim": mi("PropBrass"), "Light": mi("PropGlowWarm"),
           "Hood": mi("PropBlack")}),
    Asset("SM_Carnival_Barrier", build_barrier, {"Post": mi("PropBrass"), "Rope": mi("PropRed")}),
]
