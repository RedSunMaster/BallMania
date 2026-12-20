"""Works pack: railway yard, building site and junkyard (general purpose).

Used for Shunt! (railway yard), the Midnight Freight board, Demolition Day (building site), Scrap Heap (junkyard),
Crate Expectations (dock cranes and containers) and industrial race courses. Hazard yellow-and-black and rust over
dark metal; corrugated sheet is drawn as stepped (trapezoid) faces; machines are rigid toy blocks with fat bolts.
Front faces +X. Long straight pieces (rail, fence, barrier, wagon, container, car) run along X.

Rail (4 m grid, 1.5 m gauge: rail centres at y = +-0.75; origin on the rail-top line, so the ballast hangs 0.35 m
below the origin; put the origin 0.35 m above the ground):
  * SM_Works_Rail_Straight   4.0 x 2.5 x 0.35  x = -2..2, ends flat and identical so pieces tile.
                                               Origin at the centre of the rail-top line. Collision: 1 box up to the
                                               sleeper tops (z -0.12); the rails themselves do not collide.
  * SM_Works_Rail_Curve      6.6 x 3.6 x 0.35  22.5 degree left turn on a 16 m radius. Origin at the START of the
                                               curve on the centre line, heading +X; it ends at (6.123, 1.218) heading
                                               22.5 degrees toward +Y (curve centre at (0, 16)). Mirror in Y for a
                                               right turn. Collision: 3 hulls along the bed.
  * SM_Works_BufferStop      1.8 x 2.4 x 1.3   end-of-line stop; the striped beam and buffers face +X (the train
                                               comes from +X). Origin at the centre of the foot. Collision: box.
  * SM_Works_Signal          0.6 x 1.9 x 5.4   grey semaphore post with a red cap, red arm out along +Y facing +X,
                                               red/green spectacle glasses, green lamp, dark ladder up the back.
                                               Origin at the foot. Collision: 2 boxes (plinth, post).
  * SM_Works_Wagon_Open      6.5 x 2.6 x 2.65  open wagon along X on 4 wheels at y = +-0.75. Origin at the rail top
                                               under its centre (wheel flanges dip 6 cm below it, inside the rails).
                                               Floor top z 1.33, walls 1.2 m high inside: a ball fits.
                                               Collision: 5 hulls (chassis + floor, four walls).
  * SM_Works_WaterTower      5.5 x 3.7 x 9.7   barrel tank on four splayed legs, spout out toward +X. Origin at the
                                               centre of the foot. Collision: 5 hulls (tank, four legs).
  * SM_Works_Scaffold        2.1 x 2.1 x 3.2   one scaffold bay, origin at its -X -Y CORNER; it fills x, y = 0..2,
                                               deck top z 3.06, so bays tile on a 2 m grid and stack every 3 m
                                               (poles sit 6 cm in from each edge so neighbours don't overlap).
                                               Collision: 5 hulls (deck, four poles).
  * SM_Works_CraneTower      20 x 3.7 x 24.5   tower crane landmark: mast, jib along +X, counter-jib with weights to -X.
                                               Origin at the centre of the mast foot. HOOK POINT (bottom of the hook)
                                               at (12.0, 0, 14.3); trolley at (12, 0, 19.8). Collision: 3 hulls
                                               (mast + footing, jib, counter-jib).
  * SM_Works_WreckingBall    1.6 x 1.6 x 4.4   1.6 m ball on a chain. Origin at the TOP of the top link (the swing
                                               pivot); it hangs down to z -4.4. Collision: 2 hulls (ball, chain).
Building site:
  * SM_Works_CementMixer     2.0 x 1.4 x 1.6   orange drum tilted toward +X on a two-wheel frame, tow bar to -X.
                                               Origin at the foot. Collision: 2 hulls (drum, frame).
  * SM_Works_BrickPallet     1.2 x 1.0 x 0.9   pallet with a stack of bricks. Origin at the foot. Collision: box.
  * SM_Works_RoadBarrier     2.0 x 0.7 x 1.2   striped A-frame barrier along X with an amber lamp. Origin at the foot.
                                               Collision: box.
  * SM_Works_Skip            3.6 x 2.3 x 1.8   yellow builder's skip along X, full of rubble. Origin at the foot.
                                               Collision: 1 hull.                                       (extra)
  * SM_Works_TrafficCone     0.45 x 0.45 x 0.75 Origin at the foot. Collision: 1 hull.                (extra)
Junkyard:
  * SM_Works_CarHulk         4.6 x 2.0 x 1.6   squashed rusty saloon along X, front +X: bonnet popped open over a grey
                                               engine, one flat tyre left (front, -Y), the other arches empty, cabin
                                               crushed lower on -Y, flat roof so hulks stack. Origin at the foot.
                                               Collision: 2 hulls (body, cabin; the open bonnet does not collide).
  * SM_Works_TyreStack       1.4 x 1.0 x 0.9   three tyres stacked (rim in the top one) plus a fourth on a red rim
                                               stood on edge leaning on the +X side. Origin at the centre of the
                                               stack's foot. Collision: 2 hulls (stack, leaning tyre).
  * SM_Works_OilDrum         0.6 x 0.6 x 0.9   ribbed drum with a hazard band. Origin at the foot. Collision: 1 hull.
  * SM_Works_Fence_Corrugated 4.2 x 0.36 x 2.3 corrugated sheet fence along X, posts at x = -2, 0, 2 (the end posts
                                               are shared with the next panel). Origin at the middle of the foot.
                                               Collision: box.
  * SM_Works_Container       6.2 x 2.5 x 2.6   shipping container along X, doors at +X, stackable. Origin at the foot.
                                               Collision: box.                                          (extra)
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from dock import loft, beam
from magma import hull, blob, obox
from graveyard import limb

# TUNE
TRACK = 4.0             # straight rail length (grid), m
GAUGE = 0.75            # half the distance between rail centres, m (1.5 m gauge)
CURVE_R = 16.0          # curve radius on the centre line, m
CURVE_DEG = 22.5        # curve angle, degrees
SLEEPER_STEP = 0.67     # sleeper spacing along the track, m
BALLAST_BOT = -0.35     # ballast underside below the rail top, m
SLEEPER_TOP = -0.12     # sleeper top (rail foot) below the rail top, m
CORR_PITCH = 0.3        # corrugation wave length, m
CORR_DEPTH = 0.06       # corrugation depth, m

NO_COLLISION = []


# ---- helpers -------------------------------------------------------------------------------------------------------
def _mark(m):
    return set(m.bm.verts)


def _place(m, mark, centre=(0, 0, 0), rz=0.0, ry=0.0, rx=0.0):
    """Rotate (degrees, X then Y then Z) and move every vertex added since `mark`."""
    R = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
         @ Matrix.Rotation(math.radians(rx), 3, "X"))
    c = Vector(centre)
    for v in m.bm.verts:
        if v not in mark:
            v.co = R @ v.co + c


def box(m, centre, size, slot, jitter=0.0):
    """Plain 12-triangle box, corners jittered a little."""
    obox(m, centre, (1, 0, 0), (0, 1, 0), size, slot)
    if jitter:
        for v in list(m.bm.verts)[-8:]:
            v.co += Vector((m.rnd.uniform(-jitter, jitter), m.rnd.uniform(-jitter, jitter),
                            m.rnd.uniform(-jitter, jitter)))


def bar(m, a, b, w, slot, h=None, up=None):
    """Square bar from a to b. Its sides stay square to the horizontal (or to `up`)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    if up is not None:
        yd = Vector(up).cross(d)
    elif abs(d.z) < 0.98:
        yd = Vector((0, 0, 1)).cross(d)
    else:
        yd = Vector((0, 1, 0))
    obox(m, (a + b) / 2, d, yd.normalized(), ((b - a).length, w, h or w), slot)


def sweep(m, rings, slots, cap_slot=None, fill=False, caps=True):
    """Loft a list of equal-length point rings; band i uses slots[i % len(slots)]."""
    if isinstance(slots, str):
        slots = [slots]
    loops = [add_ring(m, r) for r in rings]
    if caps:
        cap(m, loops[0], cap_slot or slots[0], up=False, fill=fill)
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], slots[i % len(slots)])
    if caps:
        cap(m, loops[-1], cap_slot or slots[(len(loops) - 2) % len(slots)], fill=fill)
    return loops


def axes(axis):
    a = Vector(axis).normalized()
    u = a.cross(Vector((0, 0, 1))) if abs(a.z) < 0.95 else a.cross(Vector((1, 0, 0)))
    u.normalize()
    return a, u, a.cross(u)


def lathe(m, origin, axis, profile, n, turn=0.0, cap_a=None, cap_b=None, jitter=0.0):
    """Round body along `axis`: profile = [(s, r)] (s along the axis), band slots given per band in `slots`.
    profile entries are (s, r, slot_of_band_to_next)."""
    o = Vector(origin)
    a, u, v = axes(axis)
    rings = []
    for s, r, _ in profile:
        ring = []
        for i in range(n):
            t = math.radians(turn) + 2 * math.pi * i / n
            rr = r + (m.rnd.uniform(-jitter, jitter) if jitter else 0.0)
            ring.append(o + a * s + (u * math.cos(t) + v * math.sin(t)) * rr)
        rings.append(ring)
    loops = [add_ring(m, r) for r in rings]
    cap(m, loops[0], cap_a or profile[0][2], up=False)
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], profile[i][2])
    cap(m, loops[-1], cap_b or profile[-2][2])
    return rings


def wheel(m, c, r, w, slot, axis=(0, 1, 0), n=10, hub=None, hub_r=0.0):
    c, a = Vector(c), Vector(axis).normalized()
    lathe(m, c, a, [(-w / 2, r * 0.9, slot), (-w / 2 + 0.02, r, slot), (w / 2 - 0.02, r, slot),
                    (w / 2, r * 0.9, slot)], n)
    if hub:
        lathe(m, c, a, [(-w / 2 - 0.03, hub_r, hub), (w / 2 + 0.03, hub_r, hub)], 6)


def stripes(m, a, b, up, w, h, cuts, slots, slant=0.0):
    """Bar from a to b (w across, h along `up`) split into bands at fractions `cuts` (0 .. 1 inclusive); inner
    boundaries lean by `slant` m so the bands read as diagonal hazard stripes."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    d = (b - a) / L
    side = d.cross(Vector(up)).normalized()
    upv = side.cross(d).normalized()
    rings = []
    last = len(cuts) - 1
    for k, t in enumerate(cuts):
        ring = []
        for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            along = t * L + (slant * sz * 0.5 if 0 < k < last else 0.0)
            ring.append(a + d * along + side * (sy * w / 2) + upv * (sz * h / 2))
        rings.append(ring)
    sweep(m, rings, slots)


def even(n):
    return [i / n for i in range(n + 1)]


def corr_outline(x0, x1, y, thick, depth=CORR_DEPTH, pitch=CORR_PITCH):
    """Top-view outline of a corrugated sheet running x0 -> x1 at y (trapezoid waves on both faces)."""
    n = max(1, round((x1 - x0) / pitch))
    p = (x1 - x0) / n
    front = []
    for k in range(n):
        x = x0 + k * p
        front += [(x, y), (x + 0.2 * p, y), (x + 0.5 * p, y + depth), (x + 0.7 * p, y + depth)]
    front.append((x1, y))
    back = [(x, yy - thick) for x, yy in front]
    return front + back[::-1]


def corr_sheet(m, x0, x1, y, levels, thick=0.03, lean=0.0, ragged=0.0):
    """Corrugated sheet standing on edge: levels = [(z, slot of the band above)]. Top edge ragged by `ragged` m."""
    out = corr_outline(x0, x1, y, thick)
    rings = []
    for li, (z, _) in enumerate(levels):
        ring = []
        for x, yy in out:
            zz = z + (m.rnd.uniform(-ragged, 0) if ragged and li == len(levels) - 1 else 0.0)
            ring.append((x, yy + lean * zz, zz))
        rings.append(ring)
    sweep(m, rings, [s for _, s in levels[:-1]], fill=True)


def chain_link(m, centre, along, flat, a, b, r, slot, n=8, k=4):
    """Closed oval link: half lengths a (along `along`) and b (along `flat`), bar radius r."""
    c, A, B = Vector(centre), Vector(along).normalized(), Vector(flat).normalized()
    N = A.cross(B)
    loops = []
    for i in range(n):
        t = 2 * math.pi * i / n
        p = c + A * (a * math.cos(t)) + B * (b * math.sin(t))
        out = (A * (math.cos(t) / a) + B * (math.sin(t) / b)).normalized()
        loops.append(add_ring(m, [p + (out * math.cos(2 * math.pi * j / k + math.pi / 4) +
                                       N * math.sin(2 * math.pi * j / k + math.pi / 4)) * r for j in range(k)]))
    for i in range(n):
        bridge(m, loops[i], loops[(i + 1) % n], slot)


def bolt(m, c, axis, r, length, slot):
    """Oversized hex bolt head."""
    lathe(m, c, axis, [(0.0, r, slot), (length, r, slot)], 6, turn=30)


# ---- rail ----------------------------------------------------------------------------------------------------------
RAIL = [(-0.085, -0.12), (0.085, -0.12), (0.085, -0.1), (0.035, -0.085), (0.035, -0.05), (0.06, -0.045),
        (0.06, 0.0), (-0.06, 0.0), (-0.06, -0.045), (-0.035, -0.05), (-0.035, -0.085), (-0.085, -0.1)]
BALLAST = [(-1.25, BALLAST_BOT), (1.25, BALLAST_BOT), (1.06, -0.18), (0.0, -0.15), (-1.06, -0.18)]
TRACK_SLOTS = {"Rail": mi("PropMetal"), "Sleeper": mi("PropWoodDark"), "Ballast": mi("PropStoneMid")}


def _track(m, pos, length, n_rail, n_ballast):
    """pos(s, dy, z) -> point; s 0..length along the centre line, dy to the left."""
    for side in (-1, 1):
        rings = [[pos(length * i / n_rail, side * GAUGE + py, pz) for py, pz in RAIL] for i in range(n_rail + 1)]
        sweep(m, rings, "Rail", fill=True)
    rings = []
    for i in range(n_ballast + 1):
        inner = 0 < i < n_ballast
        ring = []
        for j, (py, pz) in enumerate(BALLAST):
            if inner and j >= 2:
                py += m.rnd.uniform(-0.04, 0.04)
                pz += m.rnd.uniform(-0.025, 0.02)
            ring.append(pos(length * i / n_ballast, py, pz))
        rings.append(ring)
    sweep(m, rings, "Ballast")
    for k in range(n_ballast):                                  # a few fat stones on the shoulders, clear of the ends
        s = length * (k + 0.3 + 0.4 * m.rnd.random()) / n_ballast
        side = 1 if k % 2 else -1
        c = pos(s, side * m.rnd.uniform(1.12, 1.18), -0.27)
        sz = m.rnd.uniform(0.1, 0.14)
        hull(m, blob(m.rnd, tuple(c), (sz * 1.3, sz, sz * 0.8), n=8, rough=0.2), "Ballast")
    n = max(1, round(length / SLEEPER_STEP))
    for k in range(n):
        s = (k + 0.5) * length / n + m.rnd.uniform(-0.04, 0.04)
        c = pos(s, m.rnd.uniform(-0.05, 0.05), SLEEPER_TOP - 0.06)
        tang = (pos(s + 0.01, 0, 0) - pos(s - 0.01, 0, 0)).normalized()
        lat = Vector((-tang.y, tang.x, 0)) + tang * m.rnd.uniform(-0.04, 0.04)
        obox(m, c, lat, tang, (2.0 + m.rnd.uniform(-0.06, 0.06), 0.26, 0.12), "Sleeper")
        for side in (-1, 1):                       # chunky rail chairs
            obox(m, c + lat.normalized() * (side * GAUGE) + Vector((0, 0, 0.075)), lat, tang, (0.26, 0.2, 0.04),
                 "Rail")


def build_rail_straight():
    m = Mesh("SM_Works_Rail_Straight", list(TRACK_SLOTS), seed=401)
    _track(m, lambda s, dy, z: Vector((s - TRACK / 2, dy, z)), TRACK, 1, 4)
    col = collision_box("SM_Works_Rail_Straight", (TRACK, 2.3, SLEEPER_TOP - BALLAST_BOT),
                        (0, 0, (SLEEPER_TOP + BALLAST_BOT) / 2))
    return [m.finish(), col]


def _curve_pos(s, dy, z):
    a = s / CURVE_R
    r = CURVE_R - dy
    return Vector((r * math.sin(a), CURVE_R - r * math.cos(a), z))


def build_rail_curve():
    m = Mesh("SM_Works_Rail_Curve", list(TRACK_SLOTS), seed=402)
    length = CURVE_R * math.radians(CURVE_DEG)
    _track(m, _curve_pos, length, 8, 6)
    hulls = []
    for i in range(3):
        pts = []
        for s in (length * i / 3, length * (i + 1) / 3):
            for dy in (-1.15, 1.15):
                for z in (BALLAST_BOT, SLEEPER_TOP):
                    pts.append(tuple(_curve_pos(s, dy, z)))
        hulls.append(pts)
    return [m.finish()] + collision_hulls("SM_Works_Rail_Curve", hulls)


def build_buffer_stop():
    m = Mesh("SM_Works_BufferStop", ["Frame", "Beam", "Stripe", "Buffer"], seed=403)
    for y in (-GAUGE, GAUGE):
        bar(m, (-0.85, y, 0.09), (0.5, y, 0.09), 0.18, "Frame", h=0.18)              # sole on the rail
        bar(m, (0.3, y, 0.0), (0.3, y, 1.22), 0.2, "Frame")                         # post
        bar(m, (-0.8, y, 0.1), (0.24, y, 1.05), 0.17, "Frame")                      # raking strut
        bar(m, (-0.25, y, 0.1), (0.3, y, 0.62), 0.12, "Frame")                      # brace
    bar(m, (-0.55, -GAUGE - 0.1, 0.55), (-0.55, GAUGE + 0.1, 0.55), 0.12, "Frame")   # tie across the back
    stripes(m, (0.5, -1.2, 1.02), (0.5, 1.2, 1.02), (0, 0, 1), 0.26, 0.42, even(7), ["Beam", "Stripe"], slant=0.32)
    for y in (-0.8, 0.8):
        lathe(m, (0.63, y, 1.02), (1, 0, 0), [(0.0, 0.16, "Frame"), (0.06, 0.16, "Frame"), (0.06, 0.11, "Buffer"),
                                              (0.32, 0.11, "Buffer")], 8)
        lathe(m, (0.95, y, 1.02), (1, 0, 0), [(0.0, 0.22, "Buffer"), (0.03, 0.25, "Buffer"), (0.09, 0.25, "Buffer"),
                                              (0.12, 0.21, "Buffer")], 10)
    for y in (-0.3, 0.3):
        for z in (0.88, 1.16):
            bolt(m, (0.63, y, z), (1, 0, 0), 0.055, 0.05, "Buffer")
    col = collision_box("SM_Works_BufferStop", (1.85, 2.3, 1.22), (0.12, 0, 0.61))
    return [m.finish(), col]


def build_signal():
    m = Mesh("SM_Works_Signal", ["Post", "Arm", "Stripe", "Lamp", "Base", "Ladder"], seed=404)
    chamfer_box(m, (0, 0, 0.15), (0.6, 0.6, 0.3), 0.06, "Base", jitter=0.015)
    loft(m, 4, [(0.21, 0.3, "Ladder"), (0.2, 0.62, "Post"), (0.15, 4.95, "Post")], turn=45)   # dark foot band
    loft(m, 4, [(0.23, 4.95, "Ladder"), (0.23, 5.05, "Arm"), (0.02, 5.36, "Arm")], turn=45)   # red pointed cap
    # arm: red blade along +Y with a white band near its square end
    stripes(m, (0.16, 0.02, 4.4), (0.16, 1.45, 4.4), (0, 0, 1), 0.07, 0.3, [0, 0.6, 0.78, 1.0],
            ["Arm", "Stripe", "Arm"])
    lathe(m, (0.11, 0, 4.4), (1, 0, 0), [(0.0, 0.1, "Ladder"), (0.17, 0.1, "Ladder")], 6)    # pivot boss
    # spectacle plate under the arm root: red and green glass that swing in front of the lamp
    box(m, (0.2, 0.3, 4.1), (0.05, 0.5, 0.26), "Ladder")
    for y, slot in ((0.17, "Arm"), (0.42, "Lamp")):
        lathe(m, (0.22, y, 4.1), (1, 0, 0), [(0.0, 0.09, slot), (0.04, 0.08, slot)], 6, turn=30)
    # lamp housing on the -Y side, green lens facing +X, hood above
    box(m, (0.03, -0.32, 4.4), (0.3, 0.3, 0.34), "Ladder")
    lathe(m, (0.18, -0.32, 4.4), (1, 0, 0), [(0.0, 0.12, "Ladder"), (0.03, 0.12, "Lamp"), (0.07, 0.1, "Lamp")], 8,
          cap_b="Lamp")
    box(m, (0.2, -0.32, 4.59), (0.16, 0.3, 0.04), "Ladder")
    bar(m, (0.03, -0.12, 4.4), (0.03, -0.15, 4.4), 0.1, "Ladder")
    # ladder up the back
    for y in (-0.17, 0.17):
        bar(m, (-0.3, y, 0.3), (-0.3, y, 4.2), 0.06, "Ladder")
        bar(m, (-0.3, y, 4.2), (-0.12, y, 4.3), 0.06, "Ladder")
    for k in range(9):
        z = 0.7 + 0.42 * k
        bar(m, (-0.3, -0.2, z), (-0.3, 0.2, z), 0.045, "Ladder")
    cols = collision_hulls("SM_Works_Signal", [
        [(sx * 0.29, sy * 0.29, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 0.3)],
        [(sx * 0.13, sy * 0.13, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.3, 5.0)]])
    return [m.finish()] + cols


def build_wagon():
    m = Mesh("SM_Works_Wagon_Open", ["Body", "Frame", "Wheel", "Trim"], seed=405)
    WR, SB = 0.46, 1.08                                     # wheel radius, sole bar centre height
    for x in (-1.9, 1.9):
        for y in (-GAUGE, GAUGE):
            sy = math.copysign(1, y)
            wheel(m, (x, y, WR), WR, 0.15, "Wheel", n=10)
            lathe(m, (x, y - sy * 0.095, WR), (0, 1, 0), [(-0.02, WR + 0.06, "Frame"), (0.02, WR + 0.06, "Frame")],
                  10)                                                                         # flange
            for dx in (-0.36, 0.36):                                                          # axle guard (V)
                bar(m, (x + dx, sy * 1.0, SB - 0.1), (x + dx * 0.3, sy * 1.0, WR + 0.02), 0.12, "Frame")
            box(m, (x, sy * 1.0, WR + 0.04), (0.32, 0.2, 0.28), "Trim")                       # axle box
            bolt(m, (x, sy * 1.1, WR + 0.04), (0, sy, 0), 0.08, 0.05, "Frame")
        bar(m, (x, -1.0, WR), (x, 1.0, WR), 0.1, "Frame")                                     # axle
    for y in (-1.0, 1.0):
        box(m, (0, y, SB), (5.7, 0.16, 0.26), "Frame")                                        # sole bars
    for sx in (-1, 1):                                                                        # striped headstocks
        stripes(m, (sx * 2.9, -1.2, SB), (sx * 2.9, 1.2, SB), (0, 0, 1), 0.2, 0.34, even(7), ["Trim", "Frame"],
                slant=0.3)
        for y in (-0.8, 0.8):
            lathe(m, (sx * 3.0, y, SB), (sx, 0, 0), [(0.0, 0.08, "Wheel"), (0.16, 0.08, "Wheel"),
                                                     (0.16, 0.17, "Wheel"), (0.24, 0.16, "Wheel")], 8)
    H0, H1 = SB + 0.25, SB + 1.45
    box(m, (0, 0, H0 - 0.08), (5.7, 2.5, 0.16), "Frame")                                     # floor
    for y in (-1.19, 1.19):
        chamfer_box(m, (0, y, (H0 + H1) / 2), (5.6, 0.12, H1 - H0), 0.025, "Body", jitter=0.01)
        box(m, (0, y, H1 + 0.04), (5.72, 0.2, 0.09), "Trim")                                  # yellow rim
        for k in range(6):                                                                    # stakes
            x = -2.75 + k * 5.5 / 5
            box(m, (x, y * 1.065, (H0 + H1) / 2 - 0.05), (0.13, 0.08, H1 - H0 + 0.1), "Frame")
        box(m, (0, y * 1.06, H0 + 0.3), (5.6, 0.07, 0.09), "Frame")                           # side rail
    for x in (-2.74, 2.74):
        chamfer_box(m, (x, 0, (H0 + H1) / 2), (0.12, 2.26, H1 - H0), 0.025, "Body", jitter=0.01)
        box(m, (x, 0, H1 + 0.04), (0.2, 2.58, 0.09), "Trim")
        for y in (-0.55, 0.55):
            box(m, (x * 1.025, y, (H0 + H1) / 2), (0.07, 0.12, H1 - H0), "Frame")
    hulls = [[(sx * 2.85, sy * 1.25, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.15, H0)]]
    for y in (-1.19, 1.19):
        hulls.append([(sx * 2.8, y + sy * 0.06, z) for sx in (-1, 1) for sy in (-1, 1) for z in (H0, H1)])
    for x in (-2.74, 2.74):
        hulls.append([(x + sx * 0.06, sy * 1.13, z) for sx in (-1, 1) for sy in (-1, 1) for z in (H0, H1)])
    return [m.finish()] + collision_hulls("SM_Works_Wagon_Open", hulls)


def build_water_tower():
    m = Mesh("SM_Works_WaterTower", ["Tank", "Band", "Leg", "Spout", "Roof"], seed=406)
    DECK = 5.0
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = Vector((sx * 1.6, sy * 1.6, 0)), Vector((sx * 1.15, sy * 1.15, DECK))
            bar(m, a, b, 0.26, "Leg")
            box(m, (a.x, a.y, 0.1), (0.5, 0.5, 0.2), "Band")                                  # iron foot
            legs.append((a, b))
    order = [0, 1, 3, 2]
    for i in range(4):
        a0, b0 = legs[order[i]]
        a1, b1 = legs[order[(i + 1) % 4]]
        for t in (0.38, 0.75):
            bar(m, a0.lerp(b0, t), a1.lerp(b1, t), 0.14, "Leg")                                # girts
        bar(m, a0.lerp(b0, 0.05), a1.lerp(b1, 0.36), 0.1, "Leg")                              # cross braces
        bar(m, a1.lerp(b1, 0.05), a0.lerp(b0, 0.36), 0.1, "Leg")
    chamfer_box(m, (0, 0, DECK + 0.12), (3.3, 3.3, 0.24), 0.04, "Leg", jitter=0.02)          # deck
    T0 = DECK + 0.24
    tank = [(1.6, T0, "Tank"), (1.75, T0 + 1.2, "Tank"), (1.75, T0 + 2.3, "Tank"), (1.62, T0 + 3.2, "Tank")]
    loft(m, 12, tank, turn=15)
    for z, r in ((T0 + 0.35, 1.68), (T0 + 1.75, 1.78), (T0 + 2.85, 1.71)):
        loft(m, 12, [(r, z - 0.08, "Band"), (r, z + 0.08, "Band")], turn=15)
    loft(m, 12, [(1.86, T0 + 3.2, "Roof"), (1.86, T0 + 3.3, "Roof"), (0.25, T0 + 4.25, "Roof"),
                 (0.25, T0 + 4.35, "Band"), (0.06, T0 + 4.45, "Band")], turn=15)
    # spout: pipe out of the tank, elbow, drop toward +X
    limb(m, [(1.5, 0, T0 + 0.9), (2.35, 0, T0 + 0.9), (2.9, 0, T0 + 0.35), (3.3, 0, T0 - 0.85)],
         [0.2, 0.2, 0.18, 0.2], "Spout", n=8)
    lathe(m, (3.32, 0, T0 - 0.85), (0.35, 0, -1), [(0.0, 0.26, "Spout"), (0.15, 0.26, "Spout")], 8)  # mouth
    beam(m, (2.35, 0, T0 + 1.1), (2.35, 0, T0 + 2.9), 0.03, "Band", n=4)                     # pull chain
    for y in (-0.25, 0.25):                                                                   # ladder
        bar(m, (-1.85, y, 0.0), (-1.68, y, DECK + 1.0), 0.08, "Band")
    for k in range(12):
        z = 0.45 + 0.45 * k
        x = -1.85 + 0.17 * z / (DECK + 1.0)
        bar(m, (x, -0.25, z), (x, 0.25, z), 0.05, "Band")
    hulls = [[(r * math.cos(math.radians(15 + 30 * i)), r * math.sin(math.radians(15 + 30 * i)), z)
              for i in range(12) for r, z in ((1.6, DECK + 0.05), (1.7, T0 + 3.3))]]
    for a, b in legs:
        hulls.append([(p.x + dx, p.y + dy, p.z) for p in (a, b) for dx in (-0.12, 0.12) for dy in (-0.12, 0.12)])
    return [m.finish()] + collision_hulls("SM_Works_WaterTower", hulls)


def build_scaffold():
    m = Mesh("SM_Works_Scaffold", ["Pole", "Plank", "Clamp"], seed=407)
    I, O, TOP = 0.06, 1.94, 3.0
    corners = [(I, I), (O, I), (O, O), (I, O)]
    for x, y in corners:
        beam(m, (x, y, 0.04), (x, y, TOP), 0.055, "Pole", n=6)
        box(m, (x, y, 0.025), (0.24, 0.24, 0.05), "Clamp")                                 # base plate
    for z in (1.5, TOP - 0.06):
        for i in range(4):
            (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
            zz = z if i % 2 == 0 else z - 0.1                                             # ledgers / transoms
            beam(m, (x0 + (x1 - x0) * -0.03, y0 + (y1 - y0) * -0.03, zz),
                 (x1 + (x1 - x0) * 0.03, y1 + (y1 - y0) * 0.03, zz), 0.045, "Pole", n=6)
        for x, y in corners:
            box(m, (x, y, z - 0.05), (0.15, 0.15, 0.17), "Clamp", jitter=0.008)
    beam(m, (I, I - 0.02, 0.15), (O, I - 0.02, 2.75), 0.04, "Pole", n=6)                    # face braces
    beam(m, (I - 0.02, O, 0.15), (I - 0.02, I, 2.75), 0.04, "Pole", n=6)
    for k in range(5):                                                                     # deck planks
        y = 0.2 + k * 0.4
        chamfer_box(m, (1.0 + m.rnd.uniform(-0.03, 0.03), y, TOP + 0.03), (2.04, 0.37, 0.06), 0.012, "Plank",
                    jitter=0.006)
    for y in (0.02, 1.98):                                                                 # toe boards
        box(m, (1.0, y, TOP + 0.13), (2.0, 0.035, 0.16), "Plank", jitter=0.005)
    hulls = [[(x, y, z) for x in (0.0, 2.0) for y in (0.0, 2.0) for z in (TOP - 0.05, TOP + 0.06)]]
    for x, y in corners:
        hulls.append([(x + dx, y + dy, z) for dx in (-0.05, 0.05) for dy in (-0.05, 0.05) for z in (0.0, TOP - 0.05)])
    return [m.finish()] + collision_hulls("SM_Works_Scaffold", hulls)


def build_crane():
    m = Mesh("SM_Works_CraneTower", ["Lattice", "Cab", "Weight", "Cable"], seed=408)
    chamfer_box(m, (0, 0, 0.3), (3.2, 3.2, 0.6), 0.08, "Weight", jitter=0.03)               # footing
    H, Z0, h = 0.95, 0.6, 19.4
    segs = 10
    for sx in (-1, 1):
        for sy in (-1, 1):
            bar(m, (sx * H, sy * H, Z0), (sx * H, sy * H, h), 0.2, "Lattice")
            bolt(m, (sx * H, sy * H, Z0), (0, 0, 1), 0.16, 0.12, "Cable")
    faces = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]
    for k in range(segs):
        z0 = Z0 + (h - Z0) * k / segs
        z1 = Z0 + (h - Z0) * (k + 1) / segs
        for (ax, ay), (bx, by) in faces:
            bar(m, (ax * H, ay * H, z1), (bx * H, by * H, z1), 0.12, "Lattice")
            if k % 2 == 0:
                bar(m, (ax * H, ay * H, z0), (bx * H, by * H, z1), 0.09, "Lattice")
            else:
                bar(m, (bx * H, by * H, z0), (ax * H, ay * H, z1), 0.09, "Lattice")
    chamfer_box(m, (0, 0, h + 0.25), (2.5, 2.5, 0.5), 0.06, "Cable")                        # slewing ring
    JB, JT = h + 0.6, h + 1.75                                                             # jib bottom / top
    # jib along +X: triangular section, top chord falls toward the tip
    x0, x1, n = 1.0, 13.6, 7

    def jtop(x):
        return JT - 0.55 * (x - x0) / (x1 - x0)

    def jhw(x):
        return 0.6 - 0.2 * (x - x0) / (x1 - x0)

    for side in (-1, 1):
        bar(m, (-1.0, side * 0.6, JB), (x1, side * 0.4, JB), 0.14, "Lattice")
    bar(m, (-1.0, 0, JT), (x1, 0, jtop(x1)), 0.14, "Lattice")
    for k in range(n):
        xa = x0 + (x1 - x0) * k / n
        xb = x0 + (x1 - x0) * (k + 1) / n
        xm = (xa + xb) / 2
        for side in (-1, 1):
            bar(m, (xa, side * jhw(xa), JB), (xm, 0, jtop(xm)), 0.08, "Lattice")
            bar(m, (xm, 0, jtop(xm)), (xb, side * jhw(xb), JB), 0.08, "Lattice")
        bar(m, (xb, -jhw(xb), JB), (xb, jhw(xb), JB), 0.08, "Lattice")
    box(m, (x1 + 0.1, 0, JB + 0.25), (0.25, 0.9, 0.6), "Lattice")                           # tip plate
    # counter-jib along -X with walkway and weights
    cx0, cx1 = -1.0, -6.2
    for side in (-1, 1):
        bar(m, (cx0, side * 0.7, JB), (cx1, side * 0.7, JB), 0.16, "Lattice")
        bar(m, (cx0, side * 0.7, JB + 0.7), (cx1 + 1.6, side * 0.7, JB + 0.7), 0.08, "Lattice")   # hand rail
        for k in range(4):
            x = cx0 + (cx1 + 1.6 - cx0) * k / 3
            bar(m, (x, side * 0.7, JB), (x, side * 0.7, JB + 0.7), 0.07, "Lattice")
    chamfer_box(m, ((cx0 + cx1) / 2 + 0.4, 0, JB + 0.06), (abs(cx1 - cx0) - 0.6, 1.3, 0.06), 0.01, "Cable")
    for k in range(3):                                                                     # concrete weights
        chamfer_box(m, (cx1 + 0.55, 0, JB - 0.55 + k * 0.62), (0.9, 2.0, 0.58), 0.06, "Weight", jitter=0.02)
    # A-frame peak and ties
    APEX = h + 4.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            bar(m, (sx * 0.9, sy * 0.6, JB), (0, sy * 0.12, APEX), 0.14, "Lattice")
    box(m, (0, 0, APEX), (0.4, 0.5, 0.3), "Lattice")
    beam(m, (0.1, 0, APEX), (8.8, 0, jtop(8.8)), 0.04, "Cable", n=4)
    for side in (-1, 1):
        beam(m, (-0.1, side * 0.15, APEX), (cx1 + 0.6, side * 0.6, JB + 0.3), 0.04, "Cable", n=4)
    # operator cab under the jib root on +Y
    chamfer_box(m, (0.9, 1.45, JB - 0.1), (1.6, 1.2, 1.5), 0.08, "Cab")
    box(m, (1.71, 1.45, JB + 0.1), (0.04, 1.0, 0.65), "Cable")                              # front glass
    box(m, (0.9, 2.06, JB + 0.1), (1.2, 0.04, 0.6), "Cable")                                # side glass
    # trolley, cables and hook at the jib end
    HX = 12.0
    box(m, (HX, 0, JB - 0.2), (0.9, 1.0, 0.3), "Cable")
    for y in (-0.15, 0.15):
        beam(m, (HX, y, JB - 0.35), (HX, y, 15.65), 0.025, "Cable", n=4)
    chamfer_box(m, (HX, 0, 15.35), (0.55, 0.45, 0.65), 0.07, "Lattice")
    limb(m, [(HX, 0, 15.05), (HX, 0, 14.65), (HX + 0.1, 0, 14.4), (HX + 0.3, 0, 14.42), (HX + 0.38, 0, 14.6)],
         [0.08, 0.08, 0.08, 0.07, 0.06], "Cable", n=6)
    hulls = [
        [(sx * 1.55, sy * 1.55, 0.0) for sx in (-1, 1) for sy in (-1, 1)] +
        [(sx * 1.0, sy * 1.0, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.6, h + 0.5)],
        [(x, sy * 0.6, z) for x in (1.0, x1 + 0.2) for sy in (-1, 1) for z in (JB - 0.1, JT)],
        [(x, sy * 1.0, z) for x in (cx0, cx1 + 0.1) for sy in (-1, 1) for z in (JB - 0.85, JB + 1.25)],
    ]
    return [m.finish()] + collision_hulls("SM_Works_CraneTower", hulls)


def build_wrecking_ball():
    m = Mesh("SM_Works_WreckingBall", ["Ball", "Chain"], seed=409)
    LINK_A, LINK_B, LINK_R, PITCH = 0.21, 0.13, 0.055, 0.31
    chain_link(m, (0, 0, -0.17), (0, 0, 1), (1, 0, 0), 0.2, 0.17, 0.05, "Chain")             # swivel eye
    n_links = 7
    for k in range(n_links):
        flat = (1, 0, 0) if k % 2 else (0, 1, 0)
        chain_link(m, (0, 0, -0.42 - PITCH * k), (0, 0, 1), flat, LINK_A, LINK_B, LINK_R, "Chain")
    bot = -0.42 - PITCH * (n_links - 1) - LINK_A
    R = 0.8
    cz = bot - 0.28 - R
    lathe(m, (0, 0, bot - 0.32), (0, 0, 1), [(0.0, 0.2, "Chain"), (0.32, 0.12, "Chain")], 6)   # shackle stem
    lathe(m, (0, 0, cz + R - 0.1), (0, 0, 1), [(0.0, 0.34, "Ball"), (0.14, 0.3, "Ball"), (0.18, 0.24, "Ball")], 8)
    bm = m.bm
    ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=R)
    for v in ret["verts"]:
        v.co *= 1 + m.rnd.uniform(-0.015, 0.015)
        v.co.z += cz
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = m.slots.index("Ball")
    cols = collision_hulls("SM_Works_WreckingBall", [
        [tuple(v.co) for v in ret["verts"]],
        [(sx * 0.15, sy * 0.15, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, bot - 0.3)]])
    return [m.finish()] + cols


def build_cement_mixer():
    m = Mesh("SM_Works_CementMixer", ["Drum", "Frame", "Wheel"], seed=410)
    AX = -0.15
    for y in (-0.56, 0.56):
        wheel(m, (AX, y, 0.3), 0.3, 0.16, "Wheel", n=10, hub="Frame", hub_r=0.12)
    bar(m, (AX, -0.62, 0.3), (AX, 0.62, 0.3), 0.08, "Frame")                                # axle
    bar(m, (-0.95, 0, 0.36), (0.75, 0, 0.42), 0.12, "Frame")                                # spine
    bar(m, (-0.95, 0, 0.36), (-0.95, 0, 0.18), 0.08, "Frame")                               # tow eye post
    chain_link(m, (-1.02, 0, 0.18), (1, 0, 0), (0, 1, 0), 0.1, 0.08, 0.03, "Frame", n=6)
    bar(m, (0.72, 0, 0.42), (0.78, 0, 0.0), 0.09, "Frame")                                   # front stand
    box(m, (0.78, 0, 0.03), (0.2, 0.26, 0.06), "Frame")
    for y in (-0.42, 0.42):                                                                 # yoke
        bar(m, (AX - 0.2, y, 0.38), (0.08, y * 1.45, 0.98), 0.1, "Frame")
        bar(m, (AX + 0.4, y, 0.38), (0.08, y * 1.45, 0.98), 0.1, "Frame")
        bolt(m, (0.08, y * 1.45, 0.98), (0, math.copysign(1, y), 0), 0.08, 0.08, "Drum")
    box(m, (-0.62, 0, 0.62), (0.42, 0.5, 0.42), "Drum", jitter=0.01)                       # engine hood
    box(m, (-0.62, 0, 0.86), (0.3, 0.38, 0.06), "Frame")
    tilt = math.radians(42)
    axis = Vector((math.sin(tilt), 0, math.cos(tilt)))
    base = Vector((0.08, 0, 0.98)) - axis * 0.5
    prof = [(0.0, 0.26, "Drum"), (0.18, 0.5, "Drum"), (0.44, 0.58, "Frame"), (0.52, 0.58, "Drum"),
            (0.78, 0.42, "Drum"), (0.98, 0.29, "Drum"), (1.04, 0.32, "Frame"), (1.06, 0.27, "Frame")]
    rings = lathe(m, base, axis, prof, 10, cap_b="Frame")
    lathe(m, base + axis * 1.0, axis, [(0.0, 0.22, "Frame"), (0.055, 0.22, "Frame")], 10)        # dark mouth
    cols = collision_hulls("SM_Works_CementMixer", [
        [tuple(p) for r in rings for p in r],
        [(x, y, z) for x in (-1.05, 0.85) for y in (-0.62, 0.62) for z in (0.0, 0.55)]])
    return [m.finish()] + cols


def build_brick_pallet():
    m = Mesh("SM_Works_BrickPallet", ["Pallet", "Brick"], seed=411)
    for y in (-0.42, 0.0, 0.42):                                                            # bearers
        box(m, (0, y, 0.05), (1.2, 0.14, 0.1), "Pallet", jitter=0.008)
    for k in range(6):                                                                      # deck boards
        x = -0.5 + k * 0.2
        box(m, (x, 0, 0.125), (0.16, 1.0, 0.05), "Pallet", jitter=0.008)
    BL, BW, BH = 0.44, 0.22, 0.14
    z = 0.15
    for layer in range(5):
        rot = layer % 2
        for i in range(2):
            for j in range(4):
                if layer == 4 and (i, j) in ((1, 0), (1, 1), (0, 3)):
                    continue                                                                # top layer half gone
                u, v = -0.23 + i * 0.46, -0.345 + j * 0.23
                x, y = (u, v) if rot == 0 else (v, u)
                size = (BL, BW, BH) if rot == 0 else (BW, BL, BH)
                obox(m, (x + m.rnd.uniform(-0.015, 0.015), y + m.rnd.uniform(-0.015, 0.015), z + BH / 2),
                     (math.cos(m.rnd.uniform(-0.04, 0.04)), math.sin(m.rnd.uniform(-0.04, 0.04)), 0), (0, 1, 0),
                     size, "Brick")
        z += BH + 0.01
    col = collision_box("SM_Works_BrickPallet", (1.18, 0.98, z - 0.02), (0, 0, (z - 0.02) / 2))
    return [m.finish(), col]


def build_road_barrier():
    m = Mesh("SM_Works_RoadBarrier", ["Board", "Stripe", "Leg", "Lamp"], seed=412)
    TOPZ, SPLAY = 1.02, 0.28
    for x in (-0.85, 0.85):
        for sy in (-1, 1):
            bar(m, (x, sy * SPLAY, 0.0), (x, sy * 0.03, TOPZ), 0.07, "Leg")
            box(m, (x, sy * SPLAY, 0.03), (0.16, 0.14, 0.06), "Leg")
        bar(m, (x, -0.18, 0.35), (x, 0.18, 0.35), 0.05, "Leg")                               # spreader
    for z, sy in ((0.9, 1), (0.9, -1), (0.5, 1)):                                            # boards
        y = sy * (SPLAY * (1 - z / TOPZ) + 0.05)
        stripes(m, (-1.0, y, z), (1.0, y, z), (0, 0, 1), 0.04, 0.22, even(6), ["Board", "Stripe"], slant=0.2)
    box(m, (0.85, 0, TOPZ + 0.03), (0.1, 0.12, 0.06), "Leg")                                # lamp
    lathe(m, (0.85, 0, TOPZ + 0.06), (0, 0, 1), [(0.0, 0.08, "Lamp"), (0.1, 0.08, "Lamp"), (0.13, 0.05, "Lamp")], 8)
    col = collision_box("SM_Works_RoadBarrier", (2.0, 0.5, 1.05), (0, 0, 0.525))
    return [m.finish(), col]


def build_car_hulk():
    m = Mesh("SM_Works_CarHulk", ["Body", "Paint", "Window", "Trim", "Tyre"], seed=413)
    r = m.rnd
    j = lambda s=0.04: r.uniform(-s, s)
    # rusty belly pan sitting on the ground (no wheels to hold it up)
    hull(m, [(sx * 1.92, sy * 0.84, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 0.34)], "Body")
    # boxy old saloon body: bonnet and boot decks, dented
    body = []
    for sy in (-1, 1):
        body += [(2.08 + j(), sy * 0.9, 0.26), (-2.08 + j(), sy * 0.9, 0.26),
                 (2.12 + j(), sy * (0.84 + j()), 0.66 + j()), (0.72, sy * 0.92, 0.8 + j(0.02)),
                 (-1.02, sy * 0.92, 0.82 + j(0.02)), (-2.12 + j(), sy * (0.84 + j()), 0.74 + j())]
    hull(m, body, "Paint")
    # cabin: glass box, crushed lower on -Y and shoved a little toward the back
    cab = []
    for sy in (-1, 1):
        roof = 1.32 if sy > 0 else 1.14
        cab += [(0.7, sy * 0.84, 0.78), (-1.0, sy * 0.84, 0.8),
                (0.02 + j(), sy * 0.66 - 0.05, roof - 0.04), (-0.9 + j(), sy * 0.66 - 0.05, roof)]
    hull(m, cab, "Window")
    roof = [(0.06, 0.64, 1.3), (-0.96, 0.64, 1.34), (0.06, -0.76, 1.12), (-0.96, -0.76, 1.16)]
    hull(m, [(x, y, z + dz) for x, y, z in roof for dz in (-0.03, 0.07)], "Paint")              # flat: hulks stack
    for sy in (-1, 1):                                                                        # bent pillars
        rz = 1.28 if sy > 0 else 1.1
        bar(m, (0.7, sy * 0.85, 0.78), (0.04, sy * 0.66 - 0.05, rz), 0.1, "Paint")
        bar(m, (-1.0, sy * 0.85, 0.8), (-0.94, sy * 0.66 - 0.05, rz + 0.04), 0.14, "Paint")
        bar(m, (-0.22, sy * 0.88, 0.8), (-0.42, sy * 0.66 - 0.05, rz + 0.02), 0.09, "Paint")
        for x in (-1.32, 1.32):                                                               # wheel arches
            arc = [(x + 0.42 * math.cos(math.radians(a)), 0.42 * math.sin(math.radians(a)) + 0.04)
                   for a in range(0, 181, 30)]
            loops = [add_ring(m, [(px, sy * yy, pz) for px, pz in arc]) for yy in (0.78, 0.935)]
            cap(m, loops[0] if sy > 0 else loops[0][::-1], "Window", up=sy < 0)
            bridge(m, loops[0], loops[1], "Window") if sy > 0 else bridge(m, loops[1], loops[0], "Window")
            cap(m, loops[1] if sy > 0 else loops[1][::-1], "Window", up=sy > 0)
    # one flat tyre left (front, -Y): squashed flat where it meets the ground
    mark = _mark(m)
    wheel(m, (1.32, -0.88, 0.3), 0.34, 0.26, "Tyre", n=10, hub="Trim", hub_r=0.15)
    for v in m.bm.verts:
        if v not in mark and v.co.z < 0.1:
            v.co.z = 0.0 + (0.1 - v.co.z) * 0.15
            v.co.y += -0.05 if v.co.y < -0.88 else 0.0
    # bonnet popped open, hinged at the windscreen, with the engine showing
    box(m, (1.38, 0, 0.78), (0.8, 0.9, 0.2), "Trim", jitter=0.03)
    ang = math.radians(32)
    d = Vector((math.cos(ang), 0.0, math.sin(ang)))
    obox(m, Vector((0.74, 0.03, 0.84)) + d * 0.68, d, (0, 1, 0.05), (1.36, 1.6, 0.06), "Paint")
    box(m, (2.14, 0, 0.36), (0.16, 1.78, 0.18), "Trim", jitter=0.02)                          # front bumper
    obox(m, (-2.16, 0.12, 0.3), (0.15, 1.0, -0.25), (-1, 0.15, 0), (1.6, 0.16, 0.16), "Trim")   # rear one hanging
    for sy in (-1, 1):
        box(m, (2.13, sy * 0.6, 0.56), (0.08, 0.3, 0.16), "Trim")                             # headlights
        box(m, (-2.13, sy * 0.6, 0.62), (0.08, 0.28, 0.14), "Body")                           # smashed tail lights
    for x, y, s in ((-1.6, -0.35, 0.45), (0.25, 0.93, 0.45), (-0.65, -0.93, 0.5), (1.6, -0.93, 0.32),
                    (-1.75, 0.93, 0.35)):                                                     # rust patches
        if abs(y) > 0.9:
            box(m, (x, y, 0.58), (s * 1.3, 0.04, s * 0.55), "Body", jitter=0.02)
        else:
            box(m, (x, y, 0.8), (s, s * 0.9, 0.08), "Body", jitter=0.025)
    cols = collision_hulls("SM_Works_CarHulk", [
        [(sx * 2.05, sy * 0.88, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 0.76)],
        [(x, sy * 0.66 - 0.05, z) for x in (-0.9, 0.02) for sy in (-1, 1) for z in (0.8, 1.12)] +
        [(x, sy * 0.8, 0.78) for x in (-1.0, 0.7) for sy in (-1, 1)]])
    return [m.finish()] + cols


def tyre(m, c, ro, ri, h, slot, tilt=(0.0, 0.0), n=12):
    prof = [(ri, -0.36 * h), (ro - 0.07, -0.5 * h), (ro, -0.22 * h), (ro, 0.22 * h), (ro - 0.07, 0.5 * h),
            (ri, 0.36 * h)]
    mark = _mark(m)
    loops = []
    for i in range(n):
        t = 2 * math.pi * i / n
        bump = 0.015 if i % 2 else -0.0
        loops.append(add_ring(m, [((r + (bump if r == ro else 0)) * math.cos(t),
                                   (r + (bump if r == ro else 0)) * math.sin(t), z) for r, z in prof]))
    for i in range(n):
        bridge(m, loops[i], loops[(i + 1) % n], slot)
    _place(m, mark, c, rz=m.rnd.uniform(0, 30), ry=tilt[0], rx=tilt[1])


def build_tyre_stack():
    m = Mesh("SM_Works_TyreStack", ["Tyre", "Hub", "Rim"], seed=414)
    H, N = 0.3, 10
    offs = [(0.0, 0.0, 0.0, 0.0), (0.04, -0.03, 2.0, -1.5), (-0.03, 0.04, -2.5, 2.0)]
    for k, (dx, dy, tx, ty) in enumerate(offs):
        tyre(m, (dx, dy, H / 2 + k * (H - 0.005)), 0.46, 0.22, H, "Tyre", tilt=(tx, ty), n=N)
    top = 2.5 * H - 0.01
    lathe(m, (-0.03, 0.04, top - 0.12), (0, 0, 1), [(0.0, 0.25, "Hub"), (0.08, 0.25, "Hub"), (0.08, 0.1, "Hub"),
                                                    (0.12, 0.1, "Hub")], 8)
    # a fourth tyre on a red rim, stood on edge and leaning on the stack's +X side
    LEAN = 72.0
    mark = _mark(m)
    tyre(m, (0, 0, 0), 0.42, 0.2, 0.26, "Tyre", n=N)
    lathe(m, (0, 0, -0.09), (0, 0, 1), [(0.0, 0.21, "Rim"), (0.18, 0.21, "Rim"), (0.18, 0.08, "Hub"),
                                        (0.21, 0.08, "Hub")], 8)
    new = [v for v in m.bm.verts if v not in mark]
    R = Matrix.Rotation(math.radians(LEAN), 3, "Y")
    for v in new:
        v.co = R @ v.co
    zmin = min(v.co.z for v in new)
    for v in new:
        v.co += Vector((0.66, 0.12, -zmin - 0.01))
    col = collision_hulls("SM_Works_TyreStack", [
        [(0.44 * math.cos(math.radians(30 * i)), 0.44 * math.sin(math.radians(30 * i)), z)
         for i in range(12) for z in (0.0, 3 * H - 0.03)],
        [tuple(v.co) for v in new[::3]]])
    return [m.finish()] + col


def hazard_band(m, c, r, z0, z1, n, slots, twist=18.0, depth=0.02):
    """Ring of diagonal stripes standing proud of a cylinder by a hair (n stripes, alternating slots)."""
    cols = 2 * n
    ro, ri = r + 0.03, r - depth
    rings = []
    for k in range(cols):
        a0 = 2 * math.pi * k / cols
        a1 = a0 + math.radians(twist)
        rings.append([Vector((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), z))
                      for rr, a, z in ((ro, a0, z0), (ro, a1, z1), (ri, a1, z1), (ri, a0, z0))])
    loops = [add_ring(m, r_) for r_ in rings]
    for k in range(cols):
        bridge(m, loops[k], loops[(k + 1) % cols], slots[k % 2])


def build_oil_drum():
    m = Mesh("SM_Works_OilDrum", ["Drum", "Rib", "Stripe"], seed=415)
    R = 0.29
    prof = [(0.0, R - 0.02, "Rib"), (0.03, R, "Drum"), (0.27, R, "Rib"), (0.29, R + 0.022, "Rib"),
            (0.32, R + 0.022, "Rib"), (0.34, R, "Drum"), (0.56, R, "Rib"), (0.58, R + 0.022, "Rib"),
            (0.61, R + 0.022, "Rib"), (0.63, R, "Drum"), (0.86, R, "Rib"), (0.89, R - 0.015, "Rib")]
    lathe(m, (0, 0, 0), (0, 0, 1), prof, 12, jitter=0.006, cap_a="Rib", cap_b="Drum")
    hazard_band(m, (0, 0), R, 0.68, 0.8, 8, ["Stripe", "Rib"], twist=14)
    lathe(m, (0, 0, 0.86), (0, 0, 1), [(0.0, R + 0.01, "Rib"), (0.05, R + 0.01, "Rib"), (0.05, R - 0.03, "Rib"),
                                       (0.03, R - 0.03, "Rib")], 12)                         # top chime
    lathe(m, (0.14, 0.08, 0.89), (0, 0, 1), [(0.0, 0.05, "Stripe"), (0.035, 0.05, "Stripe")], 6)    # bung
    col = collision_hulls("SM_Works_OilDrum", [
        [(R * math.cos(math.radians(30 * i)), R * math.sin(math.radians(30 * i)), z) for i in range(12)
         for z in (0.0, 0.9)]])
    return [m.finish()] + col


def build_fence_corrugated():
    m = Mesh("SM_Works_Fence_Corrugated", ["Sheet", "Rust", "Post"], seed=416)
    for x in (-2.0, 0.0, 2.0):
        bar(m, (x, -0.1, 0.0), (x, -0.1, 2.25), 0.12, "Post")
        box(m, (x, -0.1, 2.27), (0.16, 0.16, 0.04), "Post")
        box(m, (x, -0.1, 0.03), (0.24, 0.3, 0.06), "Post")
    for z in (0.4, 1.75):
        bar(m, (-2.0, -0.04, z), (2.0, -0.04, z), 0.06, "Post", h=0.09)                     # rails
    corr_sheet(m, -2.0, 0.08, 0.0, [(0.0, "Rust"), (0.5, "Sheet"), (2.15, "Sheet")], lean=0.012, ragged=0.04)
    corr_sheet(m, -0.08, 2.0, 0.035, [(0.0, "Rust"), (0.3, "Rust"), (1.4, "Sheet"), (2.05, "Sheet")],
               lean=-0.008, ragged=0.06)
    for x in (-1.5, -0.6, 0.6, 1.5):                                                        # fat bolts
        for z in (0.4, 1.75):
            bolt(m, (x, 0.07 if x > 0 else 0.04, z), (0, 1, 0), 0.03, 0.04, "Post")
    col = collision_box("SM_Works_Fence_Corrugated", (4.1, 0.24, 2.2), (0, -0.04, 1.1))
    return [m.finish(), col]


def build_container():
    m = Mesh("SM_Works_Container", ["Body", "Frame", "Bar"], seed=417)
    L, W, H = 3.0, 1.22, 2.6
    # corrugated long walls, flat ends: one closed outline in top view
    n = round(2 * L / CORR_PITCH)
    p = 2 * L / n

    def side(y, sign):
        pts = []
        for k in range(n):
            x = -L + k * p
            pts += [(x, y), (x + 0.2 * p, y), (x + 0.5 * p, y - sign * 0.06), (x + 0.7 * p, y - sign * 0.06)]
        pts.append((L, y))
        return pts
    out = side(-W + 0.02, -1) + [(x, -yy) for x, yy in side(-W + 0.02, -1)][::-1]
    rings = [[(x, y, z) for x, y in out] for z in (0.12, H - 0.12)]
    sweep(m, rings, "Body", fill=True)
    for sx in (-1, 1):                                                                      # corner posts
        for sy in (-1, 1):
            box(m, (sx * (L - 0.08), sy * (W - 0.08), H / 2), (0.16, 0.16, H), "Frame")
            for z in (0.1, H - 0.1):
                box(m, (sx * (L - 0.08), sy * (W - 0.08), z), (0.2, 0.2, 0.2), "Bar")       # corner castings
    for sy in (-1, 1):                                                                      # rails
        for z in (0.1, H - 0.08):
            box(m, (0, sy * (W - 0.06), z), (2 * L - 0.3, 0.12, 0.16), "Frame")
    for sx in (-1, 1):
        for z in (0.1, H - 0.08):
            box(m, (sx * (L - 0.06), 0, z), (0.12, 2 * W - 0.3, 0.2), "Frame")
    # doors at +X: two proud panels, four locking bars with handles
    for sy in (-1, 1):
        box(m, (L + 0.02, sy * 0.53, H / 2), (0.05, 1.0, H - 0.36), "Body")
        for y in (0.22, 0.78):
            yy = sy * y
            bar(m, (L + 0.08, yy, 0.25), (L + 0.08, yy, H - 0.25), 0.05, "Bar")
            box(m, (L + 0.1, yy + sy * 0.06, 1.15), (0.06, 0.14, 0.06), "Bar")
            for z in (0.4, H - 0.4):
                box(m, (L + 0.06, yy, z), (0.06, 0.12, 0.1), "Frame")
    box(m, (L + 0.04, 0, H / 2), (0.06, 0.06, H - 0.36), "Frame")                           # door seam
    col = collision_box("SM_Works_Container", (2 * L, 2 * W - 0.02, H - 0.02), (0, 0, H / 2))
    return [m.finish(), col]


def build_skip():
    m = Mesh("SM_Works_Skip", ["Body", "Frame", "Rubble", "Brick", "Plank"], seed=418)
    bot = [(sx * 0.95, sy * 0.9, 0.08) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    top = [(sx * 1.72, sy * 0.95, 1.25) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    rub = [(sx * 1.62, sy * 0.85, 1.12) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    loops = [add_ring(m, r) for r in (bot, top, rub)]
    cap(m, loops[0], "Frame", up=False)
    bridge(m, loops[0], loops[1], "Body")
    bridge(m, loops[1], loops[2], "Body")
    c0, c1, c2, c3 = loops[2]
    HEAP = 1.5
    rp, rm = m.bm.verts.new((0.75, 0.08, HEAP)), m.bm.verts.new((-0.6, -0.05, HEAP - 0.08))   # rubble heap ridge
    for f in ((c0, c1, rp), (c1, c2, rm, rp), (c2, c3, rm), (c3, c0, rp, rm)):
        m.face(f, "Rubble")
    for sy in (-1, 1):
        box(m, (0, sy * 0.62, 0.04), (1.8, 0.16, 0.08), "Frame")                              # skids
        for x in (-0.45, 0.45):                                                             # stiffeners
            bar(m, (x * 1.6, sy * 0.92, 0.1), (x * 2.9, sy * 0.97, 1.2), 0.12, "Body", up=(0, sy, 0))
        for x in (-0.75, 0.75):                                                             # lifting lugs
            lathe(m, (x, sy * 0.95, 0.95), (0, sy, 0), [(0.0, 0.1, "Frame"), (0.14, 0.1, "Frame"),
                                                          (0.14, 0.15, "Frame"), (0.2, 0.15, "Frame")], 6)
    for k in range(4):                                                                      # rim
        a, b = top[k], top[(k + 1) % 4]
        bar(m, (a[0] * 1.01, a[1] * 1.01, 1.27), (b[0] * 1.01, b[1] * 1.01, 1.27), 0.1, "Body", h=0.07)
    r = m.rnd
    for k in range(9):
        x, y = r.uniform(-1.3, 1.3), r.uniform(-0.6, 0.6)
        h = 1.12 + (HEAP - 1.12) * max(0.0, 1 - abs(y) / 0.85) * (1.0 if abs(x) < 0.75 else (1.62 - abs(x)) / 0.87)
        s = r.uniform(0.2, 0.34)
        slot = ["Rubble", "Brick", "Rubble", "Brick", "Rubble"][k % 5]
        hull(m, blob(r, (x, y, h + s * 0.15), (s, s * 0.8, s * 0.55), n=9, rough=0.2), slot)
    obox(m, (0.3, 0.15, HEAP + 0.08), (math.cos(0.5), math.sin(0.5), 0.2), (0, 1, 0), (1.6, 0.2, 0.07), "Plank")
    obox(m, (-0.9, -0.3, 1.35), (math.cos(-0.3), math.sin(-0.3), -0.25), (0, 1, 0), (1.1, 0.16, 0.07), "Plank")
    col = collision_hulls("SM_Works_Skip", [[(x * 0.99, y * 0.99, z) for x, y, z in bot + top]])
    return [m.finish()] + col


def build_cone():
    m = Mesh("SM_Works_TrafficCone", ["Cone", "Band", "Base"], seed=419)
    chamfer_box(m, (0, 0, 0.03), (0.44, 0.44, 0.06), 0.03, "Base")
    lathe(m, (0, 0, 0.06), (0, 0, 1), [(0.0, 0.18, "Cone"), (0.28, 0.133, "Band"), (0.42, 0.11, "Cone"),
                                       (0.66, 0.067, "Cone"), (0.69, 0.04, "Cone")], 8, turn=22.5)
    col = collision_hulls("SM_Works_TrafficCone", [
        [(sx * 0.21, sy * 0.21, 0.0) for sx in (-1, 1) for sy in (-1, 1)] +
        [(sx * 0.05, sy * 0.05, 0.74) for sx in (-1, 1) for sy in (-1, 1)]])
    return [m.finish()] + col


ASSETS = [
    Asset("SM_Works_Rail_Straight", build_rail_straight, TRACK_SLOTS),
    Asset("SM_Works_Rail_Curve", build_rail_curve, TRACK_SLOTS),
    Asset("SM_Works_BufferStop", build_buffer_stop, {"Frame": mi("PropMetalDark"), "Beam": mi("PropRed"),
                                                     "Stripe": mi("PropWhite"), "Buffer": mi("PropMetal")}),
    Asset("SM_Works_Signal", build_signal, {"Post": mi("PropMetal"), "Arm": mi("PropRed"),
                                            "Stripe": mi("PropWhite"), "Lamp": mi("PropGlowGreen"),
                                            "Base": mi("PropStoneMid"), "Ladder": mi("PropMetalDark")}),
    Asset("SM_Works_Wagon_Open", build_wagon, {"Body": mi("PropRust"), "Frame": mi("PropMetalDark"),
                                               "Wheel": mi("PropMetal"), "Trim": mi("PropYellow")}),
    Asset("SM_Works_WaterTower", build_water_tower, {"Tank": mi("PropWoodMid"), "Band": mi("PropMetalDark"),
                                                     "Leg": mi("PropWoodDark"), "Spout": mi("PropMetal"),
                                                     "Roof": mi("PropRoofRed")}),
    Asset("SM_Works_Scaffold", build_scaffold, {"Pole": mi("PropMetal"), "Plank": mi("PropWoodLight"),
                                                "Clamp": mi("PropYellow")}),
    Asset("SM_Works_CraneTower", build_crane, {"Lattice": mi("PropYellow"), "Cab": mi("PropWhite"),
                                               "Weight": mi("PropStoneMid"), "Cable": mi("PropMetalDark")}),
    Asset("SM_Works_WreckingBall", build_wrecking_ball, {"Ball": mi("PropMetalDark"), "Chain": mi("PropMetal")}),
    Asset("SM_Works_CementMixer", build_cement_mixer, {"Drum": mi("PropOrange"), "Frame": mi("PropMetalDark"),
                                                       "Wheel": mi("PropRubber")}),
    Asset("SM_Works_BrickPallet", build_brick_pallet, {"Pallet": mi("PropWoodLight"), "Brick": mi("PropBrick")}),
    Asset("SM_Works_RoadBarrier", build_road_barrier, {"Board": mi("PropWhite"), "Stripe": mi("PropRed"),
                                                       "Leg": mi("PropMetalDark"), "Lamp": mi("PropGlowWarm")}),
    Asset("SM_Works_Skip", build_skip, {"Body": mi("PropYellow"), "Frame": mi("PropMetalDark"),
                                        "Rubble": mi("PropStoneLight"), "Brick": mi("PropBrick"),
                                        "Plank": mi("PropWoodLight")}),
    Asset("SM_Works_TrafficCone", build_cone, {"Cone": mi("PropOrange"), "Band": mi("PropWhite"),
                                               "Base": mi("PropRubber")}),
    Asset("SM_Works_CarHulk", build_car_hulk, {"Body": mi("PropRust"), "Paint": mi("PropBlue"),
                                               "Window": mi("PropStoneDark"), "Trim": mi("PropMetal"),
                                               "Tyre": mi("PropRubber")}),
    Asset("SM_Works_TyreStack", build_tyre_stack, {"Tyre": mi("PropRubber"), "Hub": mi("PropMetal"),
                                                    "Rim": mi("PropRed")}),
    Asset("SM_Works_OilDrum", build_oil_drum, {"Drum": mi("PropBlue"), "Rib": mi("PropMetalDark"),
                                               "Stripe": mi("PropYellow")}),
    Asset("SM_Works_Fence_Corrugated", build_fence_corrugated, {"Sheet": mi("PropMetal"), "Rust": mi("PropRust"),
                                                                "Post": mi("PropMetalDark")}),
    Asset("SM_Works_Container", build_container, {"Body": mi("PropRed"), "Frame": mi("PropMetalDark"),
                                                  "Bar": mi("PropMetal")}),
]
