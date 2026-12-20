"""Gear pack: generic gameplay and adventure dressing (general purpose, any minigame or board).

Obstacles, signs, start and finish flags, camps (Glow Net), treasure, cannons (Gate Crashers) and gates: the pieces
that fill the gaps between themes. Neutral wood and iron, with one accent slot per asset (Stencil, Flag, Canvas, Post,
Board, Stripe ...) so a theme recolours it with one material swap. Crates and barrels sit on the 1 m grid and stack.
Front faces +X. Origin at the centre of the foot (z = 0) unless said. Sizes are X x Y x Z in metres.

  * SM_Gear_Crate_A        1.0 x 1.0 x 1.0   plank crate with a frame and a diagonal brace on each side. Top frame is
                                             flat at z = 1, so crates stack on the 1 m grid. Collision: box.
  * SM_Gear_Crate_B        1.0 x 1.0 x 2.0   tall crate in two panels, iron corner caps, a stencil arrow ("this way
                                             up") on +X and -X (slot Stencil). Stacks like Crate_A. Collision: box.
  * SM_Gear_Barrel         0.8 x 0.8 x 1.1   ten-stave barrel, two iron hoops, recessed lid. Collision: 1 hull.
  * SM_Gear_Sack           1.4 x 0.65 x 0.8  two tied grain sacks (flared ruffle above the tie), one standing, one
                                             slumped and squashed in front of it along +X.
                                             Collision: 2 hulls.
  * SM_Gear_Chest          0.9 x 1.3 x 0.9   closed treasure chest, domed lid, brass straps and lock facing +X.
                                             Collision: box.
  * SM_Gear_Chest_Base     0.9 x 1.3 x 0.5   the open box (red lining inside) for a chest that opens. Collision: box.
  * SM_Gear_Chest_Lid      0.84 x 1.24 x 0.4 the domed lid. Origin ON THE HINGE (back top edge, the lid reaches along
                                             +X); place it at (-0.42, 0, 0.5) in the base's space to close it, rotate
                                             about Y (negative pitch) to open. No collision.
  * SM_Gear_Ladder         0.13 x 0.63 x 3.0 wooden ladder, rungs along Y, modelled upright: rotate about Y at the
                                             foot to lean it on a wall. Collision: box.
  * SM_Gear_RopeCoil       0.9 x 0.8 x 0.3   three stacked turns of thick rope with a loose end. No collision.
  * SM_Gear_SignArrow      0.2 x 1.2 x 1.6   arrow board on a stake, pointing +Y (to the right as seen from +X).
                                             Flat yellow face both sides (decals), black border. Origin at the stake
                                             foot. Mirror by rotating 180 about Z. Collision: box.
  * SM_Gear_FlagPole       0.4 x 1.7 x 5.2   white pole, brass finial, red waving flag (team colour slot Flag) out
                                             along +Y. Collision: box (pole).
  * SM_Gear_FinishFlag     0.3 x 3.0 x 3.1   two crossed poles with waving chequered flags. Collision: box.
  * SM_Gear_Cannon         2.3 x 1.3 x 1.3   cannon on a two-wheeled field carriage, firing along +X. Collision: 2
                                             hulls (carriage and wheels, barrel).
  * SM_Gear_Cannon_Carriage 2.3 x 1.3 x 1.0  the carriage alone. Collision: 1 hull.
  * SM_Gear_Cannon_Barrel  1.9 x 0.7 x 0.5   the barrel alone, tapering from a fat breech to a flared muzzle.
                                             Origin ON THE TRUNNION AXIS (along Y), muzzle to +X;
                                             place it at (CANNON_TRUNNION) in the carriage's space and pitch about Y
                                             to aim. Collision: 1 hull.
  * SM_Gear_Gate_Wood      0.5 x 4.2 x 3.4   double plank gate in a timber frame, opening along Y, both leaves shut.
                                             Collision: 3 boxes (posts and the shut leaves; the lintel is overhead).
  * SM_Gear_Gate_Wood_Frame 0.5 x 4.2 x 3.4  the frame alone (posts and lintel). Opening 3.36 m wide, 2.75 m high.
                                             Collision: 2 boxes (posts).
  * SM_Gear_Gate_Wood_Leaf 0.26 x 1.7 x 2.5  one leaf, origin ON THE HINGE (ground level, its -Y edge); it reaches
                                             along +Y. Both faces carry the braces and straps, so the right leaf is the
                                             same mesh turned 180 about Z. Shut: left leaf at (0, -GATE_HALF, 0), right
                                             at (0, GATE_HALF, 0) turned 180. Collision: box.
  * SM_Gear_Tent           4.0 x 2.9 x 1.8   orange A-frame tent (body 2.4 x 2.0 x 1.6, size includes guy ropes),
                                             ridge along X sagging between the poles, door open at +X with both flaps
                                             folded back and tied, darker underside and ground sheet (slot Inside),
                                             a lantern glowing inside (slot Glow). Collision: 1 hull.
  * SM_Gear_Campfire       1.2 x 1.2 x 0.9   stone ring, log teepee, chunky layered flame and glowing embers.
                                             Collision: 1 low hull (the ring; set fire damage in the game).
  * SM_Gear_Lantern        0.3 x 0.3 x 0.5   square iron lantern, glowing glass, top handle loop (hang it by the
                                             handle or stand it). No collision.
  * SM_Gear_Bollard        0.44 x 0.44 x 0.9 chunky octagonal post with a domed cap and two black bands. Collision:
                                             1 hull.
  * SM_Gear_Barrier        0.9 x 1.8 x 1.05  sawhorse road block, red and white striped boards, along Y. Collision:
                                             box.
  * SM_Gear_CoinPile       1.0 x 1.0 x 0.4   heap of gold coins with a few loose coins and two gems. No collision.
  * SM_Gear_Torch          0.3 x 0.3 x 1.8   standing torch: stake (sunk 0.1 m), rope-wrapped head, flame.
                                             Collision: box (stake).
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from dock import loft, beam
from magma import hull, blob
from graveyard import limb

# TUNE
CRATE = 1.0             # crate grid size, m (Crate_B is 1 x 1 x 2)
CRATE_FRAME = 0.12      # width of the crate frame timbers
CRATE_JIT = 0.006       # hand-cut wobble on crate timbers (keep tiny: crates stack)
BARREL_N = 10           # staves (sides) of the barrel
FLAG_WAVE = 0.07        # waving amplitude at the free end of a flag
CHEST_W, CHEST_D, CHEST_H = 1.2, 0.84, 0.5      # chest base along Y, along X, height
LID_H = 0.34            # dome height of the chest lid
CANNON_TRUNNION = (0.0, 0.0, 0.86)              # trunnion axis in the carriage's space
CANNON_PITCH = 8.0      # barrel elevation in the assembled cannon, degrees
WHEEL_R = 0.5           # cannon wheel radius
GATE_HALF = 1.68        # half the gate opening (hinge line of each leaf), m
GATE_H = 3.3            # gate post height
LEAF_H = 2.55           # gate leaf height
TENT_L, TENT_W, TENT_H = 2.4, 2.0, 1.6           # tent body length (X), base width (Y), ridge height
TENT_SAG = -0.1         # the ridge dips this much between the poles

EXTRA_COLOURS = {
    "PropGearGold": ((1.0, 0.6, 0.06), 0.06, 0.15, 0.4, (1.0, 0.6, 0.1)),   # treasure gold, a faint glint of glow
}

NO_COLLISION = ["SM_Gear_RopeCoil", "SM_Gear_Lantern", "SM_Gear_CoinPile", "SM_Gear_Chest_Lid"]


# ---- helpers -------------------------------------------------------------------------------------------------------
def _mark(m):
    return set(m.bm.verts)


def _new_verts(m, mark):
    return [v for v in m.bm.verts if v not in mark]


def _place(m, mark, centre, rz=0.0, ry=0.0, rx=0.0):
    """Rotate (degrees, X then Y then Z) and move every vertex added since `mark`."""
    R = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
         @ Matrix.Rotation(math.radians(rx), 3, "X"))
    c = Vector(centre)
    for v in _new_verts(m, mark):
        v.co = R @ v.co + c


def rbox(m, centre, size, slot, rz=0.0, ry=0.0, rx=0.0, chamfer=0.0, jitter=0.0):
    """A box (chamfered if chamfer > 0) rotated about its centre; jitter wobbles the corners."""
    mark = _mark(m)
    if chamfer > 0:
        chamfer_box(m, (0, 0, 0), size, chamfer, slot, jitter=jitter)
    else:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        j = lambda: m.rnd.uniform(-jitter, jitter) if jitter else 0.0
        v = [m.bm.verts.new((sx * hx + j(), sy * hy + j(), sz * hz + j()))
             for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            m.face([v[i] for i in f], slot)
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
    """Extrude a 2D outline (in the plane of axis_a, axis_b) `thick` along `normal`, centred on origin."""
    A, B, N, O = Vector(axis_a), Vector(axis_b), Vector(normal), Vector(origin)
    rings = [add_ring(m, [O + A * u + B * v + N * s for u, v in outline]) for s in (-thick / 2, thick / 2)]
    cap(m, rings[0], slot, up=False, fill=True)
    bridge(m, rings[0], rings[1], edge_slot or slot)
    cap(m, rings[1], slot, fill=True)


def ccw2(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(pts) if area > 0 else list(pts)[::-1]


def inset_poly(pts, d):
    """Offset a counter-clockwise polygon inward by d (each edge moved d along its inner normal)."""
    n, out = len(pts), []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        a, b = p1 + n1 * d, p1 + n2 * d
        cr = e1.x * e2.y - e1.y * e2.x
        if abs(cr) < 1e-6:
            out.append((a.x, a.y))
            continue
        t = ((b - a).x * e2.y - (b - a).y * e2.x) / cr
        q = a + e1 * t
        out.append((q.x, q.y))
    return out


def lathe(m, n, levels, sx=1.0, sy=1.0, jitter=0.0, turn=0.0, centre=(0.0, 0.0)):
    """Like dock.loft (levels = [(radius, z, slot of the band to the next level)]) but elliptical and wobbly."""
    loops = []
    for r, z, _ in levels:
        pts = []
        for i in range(n):
            a = math.radians(turn + 360.0 * i / n)
            k = 1 + (m.rnd.uniform(-jitter, jitter) if jitter else 0.0)
            pts.append((centre[0] + r * sx * k * math.cos(a), centre[1] + r * sy * k * math.sin(a), z))
        loops.append(add_ring(m, pts))
    cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    cap(m, loops[-1], levels[-1][2])


def cloth(m, root, u_dir, v_dir, w, h, cols, rows, slot_fn, amp=FLAG_WAVE, waves=1.0, droop=0.0, thick=0.035):
    """A waving flag: `root` is its top corner at the pole, u_dir runs away from the pole, v_dir down the hoist.
    The wave and the droop grow along u, so every cell stays a flat quad. slot_fn(col, row) picks each cell's slot."""
    R, U, V = Vector(root), Vector(u_dir).normalized(), Vector(v_dir).normalized()
    N = U.cross(V).normalized()
    down = Vector((0, 0, -1))
    grid = {}
    for side in (-1, 1):
        for i in range(cols + 1):
            t = i / cols
            off = N * (amp * math.sin(2 * math.pi * waves * t) * (0.25 + 0.75 * t)) + down * (droop * t * t)
            for j in range(rows + 1):
                p = R + U * (w * t) + V * (h * j / rows) + off + N * (side * thick / 2)
                grid[side, i, j] = m.bm.verts.new(p)
    for i in range(cols):
        for j in range(rows):
            sl = slot_fn(i, j)
            m.face([grid[1, i, j], grid[1, i + 1, j], grid[1, i + 1, j + 1], grid[1, i, j + 1]], sl)
            m.face([grid[-1, i, j + 1], grid[-1, i + 1, j + 1], grid[-1, i + 1, j], grid[-1, i, j]], sl)
    for i in range(cols):                      # top and bottom edges
        for j, flip in ((0, False), (rows, True)):
            q = [grid[1, i, j], grid[-1, i, j], grid[-1, i + 1, j], grid[1, i + 1, j]]
            m.face(q[::-1] if flip else q, slot_fn(i, min(j, rows - 1)))
    for j in range(rows):                      # hoist and fly edges
        for i, flip in ((0, False), (cols, True)):
            q = [grid[1, i, j], grid[1, i, j + 1], grid[-1, i, j + 1], grid[-1, i, j]]
            m.face(q[::-1] if flip else q, slot_fn(min(i, cols - 1), j))


def box_pts(size, centre):
    """Corner points of an axis-aligned box, for collision_hulls (several boxes on one mesh)."""
    return [(centre[0] + sx * size[0] / 2, centre[1] + sy * size[1] / 2, centre[2] + sz * size[2] / 2)
            for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def flame(m, base, r, height, slot, rnd, lean=(0.0, 0.0), n=5, twist=35.0):
    """Chunky flame tongue: a fat twisted teardrop (convex hull) ending in a short leaning tip."""
    pts = []
    a0 = rnd.uniform(0, 360)
    for k, (rr, zz) in enumerate(((r * 0.75, 0.0), (r * 1.15, height * 0.22), (r * 0.9, height * 0.48),
                                  (r * 0.45, height * 0.74))):
        for i in range(n):
            a = math.radians(a0 + 360.0 * i / n + twist * k)
            s = (zz / height) ** 2.2
            pts.append((base[0] + rr * math.cos(a) + lean[0] * s, base[1] + rr * math.sin(a) + lean[1] * s,
                        base[2] + zz))
    pts.append((base[0] + lean[0], base[1] + lean[1], base[2] + height))
    return hull(m, pts, slot)


def tongue(m, base, h, r, slot, curl=(0.1, 0.0), n=5, twist=25.0):
    """Flame tongue: a fat bulb at the foot that narrows into a tip curling sideways by `curl` (x, y)."""
    bx, by, bz = base
    prof = ((0.0, 0.8), (0.18, 1.15), (0.42, 0.95), (0.66, 0.55), (0.86, 0.22), (1.0, 0.04))
    pts = [(bx + curl[0] * t ** 2.2, by + curl[1] * t ** 2.2, bz + h * t) for t, _ in prof]
    tube(m, pts, [r * k for _, k in prof], slot, n=n, twist=twist)


def tube(m, pts, radius, slot, n=6, twist=0.0):
    """Round bar along a bent line with parallel-transported rings (no flipping on curves like limb()).
    twist turns each ring a little more (degrees per point), so few facets spiral like rope strands."""
    pts = [Vector(p) for p in pts]
    tans = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    u = tans[0].orthogonal().normalized()
    loops = []
    for i, p in enumerate(pts):
        if i:
            u = tans[i - 1].rotation_difference(tans[i]) @ u
            u = (u - tans[i] * u.dot(tans[i])).normalized()
        v = tans[i].cross(u)
        r = radius[i] if isinstance(radius, (list, tuple)) else radius
        loops.append(add_ring(m, [p + (u * math.cos(2 * math.pi * k / n + math.radians(twist * i))
                                       + v * math.sin(2 * math.pi * k / n + math.radians(twist * i))) * r
                                  for k in range(n)]))
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


# ---- crates --------------------------------------------------------------------------------------------------------
def crate(m, s, h, panels, corners=False, stencil=False):
    """Frame timbers on every edge (and between panels), recessed planks, a diagonal brace per panel.
    Slots Plank and Frame, plus Corner / Stencil when asked."""
    e, hs, jt = CRATE_FRAME, s / 2, CRATE_JIT
    rbox(m, (0, 0, h / 2), (s - 0.12, s - 0.12, h - 0.12), "Frame")                     # dark core shows in gaps
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(m, (sx * (hs - e / 2), sy * (hs - e / 2), h / 2), (e, e, h), "Frame", jitter=jt)
    zs = [e / 2] + [h * k / panels for k in range(1, panels)] + [h - e / 2]
    for z in zs:
        for sy in (-1, 1):
            rbox(m, (0, sy * (hs - e / 2), z), (s - 2 * e + 0.01, e * 0.98, e), "Frame", jitter=jt)
        for sx in (-1, 1):
            rbox(m, (sx * (hs - e / 2), 0, z), (e * 0.98, s - 2 * e + 0.01, e), "Frame", jitter=jt)
    L = s - 2 * e + 0.04
    gap = 0.03
    for k in range(panels):
        z0 = zs[k] + e / 2
        z1 = zs[k + 1] - e / 2
        np_ = 3
        ph = (z1 - z0 - gap * (np_ - 1)) / np_
        for face in range(4):
            ang = 90 * face                    # 0: +X, 90: +Y, 180: -X, 270: -Y
            c, sn = round(math.cos(math.radians(ang))), round(math.sin(math.radians(ang)))
            for p in range(np_):
                z = z0 + ph / 2 + p * (ph + gap)
                d = hs - 0.045 + m.rnd.uniform(-0.004, 0.004)
                rbox(m, (c * d, sn * d, z), (0.05, L, ph), "Plank", rz=ang, jitter=0.004)
            painted = stencil and face in (0, 2) and k == panels - 1
            if not painted:                    # diagonal brace, direction alternates
                sgn = 1 if (face + k) % 2 == 0 else -1
                d = hs - 0.03
                a = Vector((0, -sgn * (hs - e - 0.02), z0 + 0.04))
                b = Vector((0, sgn * (hs - e - 0.02), z1 - 0.04))
                R = Matrix.Rotation(math.radians(ang), 3, "Z")
                off = Vector((d, 0, 0))
                bar(m, R @ (a + off), R @ (b + off), 0.11, 0.05, "Frame",
                    up=tuple(R @ Vector((1, 0, 0))))
            if painted:                        # "this way up" stencil arrow
                zc = (z0 + z1) / 2
                arrow = [(-0.11, -0.25), (0.11, -0.25), (0.11, 0.02), (0.25, 0.02), (0.0, 0.27), (-0.25, 0.02),
                         (-0.11, 0.02)]
                R = Matrix.Rotation(math.radians(ang), 3, "Z")
                A = R @ Vector((0, 1, 0))
                N = R @ Vector((1, 0, 0))
                sheet(m, arrow, tuple(A), (0, 0, 1), tuple(N), tuple(N * (hs - 0.016) + Vector((0, 0, zc))), 0.012,
                      "Stencil")
    tp = 4                                     # top planks, along X
    tw = (s - 2 * e + 0.0 - gap * (tp - 1)) / tp
    for p in range(tp):
        y = -hs + e + tw / 2 + p * (tw + gap)
        rbox(m, (0, y, h - 0.045 + m.rnd.uniform(-0.004, 0.0)), (L, tw, 0.05), "Plank", jitter=0.004)
    if corners:
        for sx in (-1, 1):
            for sy in (-1, 1):
                for z in (0.1, h - 0.1):
                    rbox(m, (sx * (hs - 0.09), sy * (hs - 0.09), z), (0.2, 0.2, 0.2), "Corner", chamfer=0.015)


def build_crate_a():
    m = Mesh("SM_Gear_Crate_A", ["Plank", "Frame"], seed=301)
    crate(m, CRATE, CRATE, 1)
    return [m.finish(), collision_box("SM_Gear_Crate_A", (CRATE - 0.01, CRATE - 0.01, CRATE), (0, 0, CRATE / 2))]


def build_crate_b():
    m = Mesh("SM_Gear_Crate_B", ["Plank", "Frame", "Corner", "Stencil"], seed=302)
    crate(m, CRATE, 2 * CRATE, 2, corners=True, stencil=True)
    return [m.finish(), collision_box("SM_Gear_Crate_B", (CRATE - 0.01, CRATE - 0.01, 2 * CRATE), (0, 0, CRATE))]


# ---- barrel --------------------------------------------------------------------------------------------------------
def _barrel_r(z):
    """Barrel radius at height z (a bulge)."""
    t = z / 1.1
    return 0.33 + 0.075 * math.sin(math.pi * t)


def build_barrel():
    m = Mesh("SM_Gear_Barrel", ["Stave", "Hoop", "Lid"], seed=303)
    t = 360.0 / BARREL_N / 2
    zs = [0.0, 0.2, 0.55, 0.9, 1.1]
    lv = [(_barrel_r(z), z, "Stave") for z in zs] + [(0.29, 1.1, "Stave"), (0.29, 1.05, "Lid")]
    lathe(m, BARREL_N, lv, turn=t)
    for z0, z1 in ((0.14, 0.24), (0.86, 0.96)):
        lathe(m, BARREL_N, [(_barrel_r(z0) + 0.022, z0, "Hoop"), (_barrel_r(z1) + 0.022, z1, "Hoop")], turn=t)
    for dy in (-0.09, 0.09):                                             # two lid boards and a bung
        rbox(m, (0.0, dy, 1.06), (0.46, 0.012, 0.012), "Stave")
    loft(m, 6, [(0.045, 1.04, "Stave"), (0.045, 1.085, "Stave")], centre=(0.12, 0.0))
    pts = [(r * math.cos(math.radians(36 * i)), r * math.sin(math.radians(36 * i)), z)
           for i in range(10) for r, z in ((0.3, 0.0), (0.38, 0.55), (0.32, 1.1))]
    return [m.finish()] + collision_hulls("SM_Gear_Barrel", [pts])


# ---- sacks ---------------------------------------------------------------------------------------------------------
def sack(m, scale=1.0, sx=1.0, sy=0.8):
    """Grain sack: a full, flat-sided body with squared shoulders, cinched neck with a rope tie, and a short
    flared ruffle of cloth above the tie (wider than the neck, flat-topped: not a spiky crown)."""
    n = 8
    lv = [(0.29, 0.0, "Sack"), (0.34, 0.05, "Sack"), (0.36, 0.26, "Sack"), (0.33, 0.42, "Sack"), (0.2, 0.53, "Sack"),
          (0.09, 0.59, "Tie"), (0.105, 0.6, "Tie"), (0.105, 0.655, "Tie"), (0.09, 0.665, "Sack"),
          (0.15, 0.73, "Sack")]
    loops = []
    t0 = m.rnd.uniform(0, 40)
    for r, z, _ in lv:
        ring = []
        for i in range(n):
            a = math.radians(t0 + 360.0 * i / n)
            sq = 1.13 if i % 2 == 0 and z < 0.5 else 1.0             # squared-off corners on the body
            k = sq * (1 + m.rnd.uniform(-0.035, 0.035))
            if z > 0.7:                                               # ruffle: alternate long and short folds
                k = 1.25 if i % 2 == 0 else 0.85
            ring.append((r * sx * k * math.cos(a) * scale, r * sy * k * math.sin(a) * scale,
                         (z + (m.rnd.uniform(-0.012, 0.012) if 0 < z < 0.5 else 0.0)
                          + (0.025 if z > 0.7 and i % 2 == 0 else 0.0)) * scale))
        loops.append(add_ring(m, ring))
    cap(m, loops[0], "Sack", up=False)
    for i in range(len(lv) - 1):
        bridge(m, loops[i], loops[i + 1], lv[i][2])
    mid = m.bm.verts.new((0.0, 0.0, 0.7 * scale))                     # the mouth dips into the sack
    for i in range(n):
        m.face([loops[-1][i], loops[-1][(i + 1) % n], mid], "Sack")


def build_sack():
    m = Mesh("SM_Gear_Sack", ["Sack", "Tie"], seed=304)
    mk = _mark(m)
    sack(m, 1.0)
    _place(m, mk, (-0.22, -0.02, 0.0), ry=-5, rz=15)
    mk = _mark(m)
    sack(m, 0.9, sx=0.72, sy=0.95)
    _place(m, mk, (0.08, 0.03, 0.0), ry=78, rz=-14)
    vs = _new_verts(m, mk)
    lo = min(v.co.z for v in vs)
    for v in vs:
        v.co.z = (v.co.z - lo) * 0.8 - 0.01                          # slumped: squashed under its own weight
    hulls = [[(-0.22 + 0.32 * math.cos(a), -0.02 + 0.26 * math.sin(a), z) for a in
              (0, 1.6, 3.1, 4.7) for z in (0.0, 0.56)],
             [(x, y, z) for x in (0.05, 0.62) for y in (-0.24, 0.26) for z in (0.0, 0.34)]]
    return [m.finish()] + collision_hulls("SM_Gear_Sack", hulls)


# ---- chest ---------------------------------------------------------------------------------------------------------
def _rect8(hx, hy, c):
    return [(hx, -hy + c), (hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c), (-hx + c, -hy),
            (hx - c, -hy)]


def chest_base(m):
    hx, hy, h = CHEST_D / 2, CHEST_W / 2, CHEST_H
    t = 0.07
    ob = add_ring(m, [(x, y, 0.0) for x, y in _rect8(hx, hy, 0.04)])
    ot = add_ring(m, [(x, y, h) for x, y in _rect8(hx, hy, 0.04)])
    it = add_ring(m, [(x, y, h) for x, y in _rect8(hx - t, hy - t, 0.02)])
    fl = add_ring(m, [(x, y, 0.16) for x, y in _rect8(hx - t, hy - t, 0.02)])
    cap(m, ob, "Wood", up=False)
    bridge(m, ob, ot, "Wood")
    bridge(m, ot, it, "Wood")
    bridge(m, it, fl, "Inner")
    cap(m, fl, "Inner")
    # brass: straps up the front and back, bottom rim band, corner caps, lock plate
    for y in (-0.36, 0.36):
        for sx in (-1, 1):
            rbox(m, (sx * (hx + 0.008), y, h / 2), (0.03, 0.1, h + 0.01), "Band")
        rbox(m, (0, y, h + 0.004), (CHEST_D - 0.02, 0.1, 0.012), "Band")
    for sy in (-1, 1):
        rbox(m, (0, sy * (hy + 0.008), 0.07), (CHEST_D + 0.02, 0.03, 0.1), "Band")
    for sx in (-1, 1):
        rbox(m, (sx * (hx + 0.008), 0, 0.07), (0.03, CHEST_W + 0.02, 0.1), "Band")
    rbox(m, (hx + 0.022, 0.0, h - 0.1), (0.04, 0.2, 0.18), "Lock", chamfer=0.012)
    rbox(m, (hx + 0.045, 0.0, h - 0.12), (0.012, 0.035, 0.07), "Inner")                  # keyhole


def _lid_profile(n=5):
    """Dome cross-section (x, z) from the hinge (x 0) to the front lip (x CHEST_D), bottom closed."""
    d = CHEST_D + 0.01
    pts = []
    for i in range(n + 1):
        a = math.pi * (1 - i / n)
        pts.append((d / 2 + d / 2 * math.cos(a) * 1.0, 0.07 + (LID_H - 0.07) * math.sin(a)))
    return [(0.0, 0.0)] + pts[0:1] + pts[1:] + [(d, 0.0)]


def chest_lid(m):
    """Lid in hinge space: hinge along Y at the origin, lid reaching +X."""
    hy = CHEST_W / 2 + 0.01
    prof = _lid_profile()
    rings = [add_ring(m, [(x, y, z) for x, z in prof]) for y in (-hy, hy)]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        sl = "Inner" if j == 0 else "Wood"
        m.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], sl)
    cap(m, rings[0], "Wood", fill=True)
    cap(m, rings[1], "Wood", up=False, fill=True)
    outer = [(CHEST_D / 2 + (x - CHEST_D / 2) * 1.04 + 0.0, z * 1.06) for x, z in prof[1:-1]]
    inner = [(CHEST_D / 2 + (x - CHEST_D / 2) * 0.995, z * 0.99) for x, z in prof[1:-1]]
    outline = ccw2(outer + inner[::-1])
    for y in (-0.36, 0.36):
        sheet(m, outline, (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, y, 0), 0.1, "Band")
    for y in (-hy + 0.03, hy - 0.03):                                                       # end trims
        sheet(m, outline, (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, y, 0), 0.07, "Band")
    rbox(m, (CHEST_D + 0.03, 0.0, 0.0), (0.03, 0.12, 0.18), "Lock", chamfer=0.01)        # hasp over the lock
    for y in (-0.36, 0.36):                                                                 # hinge knuckles
        rbox(m, (-0.02, y, 0.0), (0.06, 0.14, 0.06), "Band", chamfer=0.01)


def build_chest():
    m = Mesh("SM_Gear_Chest", ["Wood", "Band", "Lock", "Inner"], seed=305)
    chest_base(m)
    mk = _mark(m)
    chest_lid(m)
    _place(m, mk, (-CHEST_D / 2, 0.0, CHEST_H))
    return [m.finish(triangulate=True),
            collision_box("SM_Gear_Chest", (CHEST_D, CHEST_W, CHEST_H + LID_H - 0.02), (0, 0, (CHEST_H + LID_H) / 2))]


def build_chest_base():
    m = Mesh("SM_Gear_Chest_Base", ["Wood", "Band", "Lock", "Inner"], seed=305)
    chest_base(m)
    return [m.finish(triangulate=True),
            collision_box("SM_Gear_Chest_Base", (CHEST_D, CHEST_W, CHEST_H), (0, 0, CHEST_H / 2))]


def build_chest_lid():
    m = Mesh("SM_Gear_Chest_Lid", ["Wood", "Band", "Lock", "Inner"], seed=306)
    chest_lid(m)
    return [m.finish(triangulate=True)]


# ---- ladder --------------------------------------------------------------------------------------------------------
def build_ladder():
    m = Mesh("SM_Gear_Ladder", ["Rail", "Rung"], seed=307)
    H = 3.0
    for s in (-1, 1):
        bar(m, (0.0, s * 0.27, 0.0), (0.0, s * 0.235, H), 0.09, 0.13, "Rail", up=(1, 0, 0))
    z = 0.3
    while z < H - 0.1:
        w = 0.27 - 0.035 * z / H
        beam(m, (m.rnd.uniform(-0.01, 0.01), -w - 0.03, z + m.rnd.uniform(-0.015, 0.015)),
             (m.rnd.uniform(-0.01, 0.01), w + 0.035, z + m.rnd.uniform(-0.015, 0.015)), 0.042, "Rung", n=5)
        z += 0.32
    return [m.finish(), collision_box("SM_Gear_Ladder", (0.12, 0.6, H), (0, 0, H / 2))]


# ---- rope coil -----------------------------------------------------------------------------------------------------
def build_rope_coil():
    m = Mesh("SM_Gear_RopeCoil", ["Rope"], seed=308)
    rr = 0.06
    pts, radii = [], []
    pts.append((0.08, -0.12, rr))                                       # inner end tucked in
    radii.append(rr)
    turns, per = 2.75, 9
    total = int(turns * per)
    for k in range(total + 1):
        t = k / per
        a = 2 * math.pi * t + 0.4
        r = 0.31 + m.rnd.uniform(-0.01, 0.01) - 0.015 * t
        z = rr + min(2.0, t) * 2 * rr * 0.92 + m.rnd.uniform(-0.006, 0.006)
        pts.append((r * math.cos(a), r * math.sin(a), z))
        radii.append(rr)
    end = pts[-1]
    pts += [(end[0] + 0.12, end[1] + 0.06, 0.2), (0.48, 0.1, 0.09), (0.62, 0.2, rr), (0.78, 0.16, rr)]
    radii += [rr] * 3 + [rr * 0.9]
    tube(m, pts, radii, "Rope", n=6, twist=14)
    return [m.finish()]


# ---- arrow sign ----------------------------------------------------------------------------------------------------
def build_sign_arrow():
    m = Mesh("SM_Gear_SignArrow", ["Board", "Border", "Stake"], seed=309)
    zc = 1.27
    out = [(-0.6, -0.17), (0.16, -0.17), (0.12, -0.31), (0.6, 0.0), (0.12, 0.31), (0.16, 0.17), (-0.6, 0.17)]
    out = [(u + m.rnd.uniform(-0.012, 0.012), v + m.rnd.uniform(-0.012, 0.012)) for u, v in out]
    out = ccw2(out)
    sheet(m, out, (0, 1, 0), (0, 0, 1), (1, 0, 0), (0.0, 0.0, zc), 0.08, "Border")
    sheet(m, inset_poly(out, 0.055), (0, 1, 0), (0, 0, 1), (1, 0, 0), (0.0, 0.0, zc), 0.1, "Board")
    loft(m, 4, [(0.075, -0.05, "Stake"), (0.065, 1.48, "Stake"), (0.0, 1.58, "Stake")], centre=(-0.1, -0.12), turn=45)
    for z in (zc - 0.08, zc + 0.08):                                    # bolts through the board
        rbox(m, (-0.155, -0.12, z), (0.03, 0.05, 0.05), "Border")
    return [m.finish(), collision_box("SM_Gear_SignArrow", (0.12, 1.1, 1.5), (-0.03, 0.0, 0.75))]


# ---- flags ---------------------------------------------------------------------------------------------------------
def build_flagpole():
    m = Mesh("SM_Gear_FlagPole", ["Pole", "Flag", "Finial"], seed=310)
    loft(m, 8, [(0.2, 0.0, "Pole"), (0.18, 0.14, "Pole"), (0.1, 0.24, "Pole"), (0.075, 4.95, "Pole")], turn=22.5)
    hull(m, blob(m.rnd, (0, 0, 5.07), (0.13, 0.13, 0.13), n=12, rough=0.05), "Finial")
    loft(m, 8, [(0.12, 0.14, "Finial"), (0.12, 0.22, "Finial")], turn=22.5)
    for z in (4.7, 3.82):
        loft(m, 6, [(0.1, z - 0.035, "Finial"), (0.1, z + 0.035, "Finial")])
    cloth(m, (0.0, 0.05, 4.72), (0, 1, 0), (0, 0, -1), 1.5, 0.95, 6, 1, lambda i, j: "Flag", amp=0.09, waves=1.1,
          droop=0.08)
    return [m.finish(), collision_box("SM_Gear_FlagPole", (0.26, 0.26, 5.0), (0, 0, 2.5))]


def build_finish_flag():
    m = Mesh("SM_Gear_FinishFlag", ["Pole", "Check", "CheckB"], seed=311)
    chk = lambda i, j: "Check" if (i + j) % 2 == 0 else "CheckB"
    for s in (-1, 1):
        foot = Vector((0.0, s * 0.32, 0.0))
        top = Vector((0.06 * s, -s * 0.5, 2.9))
        limb(m, [foot, foot.lerp(top, 0.5), top], [0.06, 0.055, 0.05], "Pole", n=6)
        hull(m, blob(m.rnd, top + Vector((0, 0, 0.07)), (0.09, 0.09, 0.09), n=10, rough=0.05), "Pole")
        d = (top - foot).normalized()
        root = top - d * 0.06
        cloth(m, tuple(root), (0, -s, 0.12), tuple(-d), 1.05, 0.72, 5, 4, chk, amp=0.07, waves=1.0, droop=0.1,
              thick=0.03)
    return [m.finish(), collision_box("SM_Gear_FinishFlag", (0.2, 1.0, 2.9), (0, 0, 1.45))]


# ---- cannon --------------------------------------------------------------------------------------------------------
def wheel(m, y, r, thick, spokes=6):
    """Wooden spoked wheel in the XZ plane at y, axle at (0, y, r)."""
    n = 10
    rings = []
    for rad in (r, r - 0.11):
        for dy in (-thick / 2, thick / 2):
            rings.append(add_ring(m, [(rad * math.cos(2 * math.pi * i / n + 0.1), y + dy,
                                       r + rad * math.sin(2 * math.pi * i / n + 0.1)) for i in range(n)]))
    o0, o1, i0, i1 = rings
    bridge(m, o0, o1, "Wheel")
    bridge(m, i1, i0, "Wheel")
    bridge(m, o1, i1, "Wheel")
    bridge(m, i0, o0, "Wheel")
    for k in range(spokes):
        a = 2 * math.pi * k / spokes + 0.25
        bar(m, (0.1 * math.cos(a), y, r + 0.1 * math.sin(a)), ((r - 0.08) * math.cos(a), y, r + (r - 0.08) * math.sin(a)),
            0.07, 0.07, "Wheel", up=(0, 1, 0))
    mk = _mark(m)
    loft(m, 8, [(0.12, -0.08, "Band"), (0.12, 0.06, "Band"), (0.07, 0.11, "Band")], turn=22.5)
    _place(m, mk, (0, y, r), rx=-90 if y > 0 else 90)


def carriage(m):
    prof = ccw2([(0.42, 0.42), (0.42, 0.7), (0.2, 0.76), (0.13, 0.74), (0.1, 0.8), (-0.1, 0.8), (-0.13, 0.74),
                 (-0.36, 0.7), (-1.15, 0.2), (-1.2, 0.0), (-0.95, 0.0), (-0.35, 0.34), (0.05, 0.34)])
    for s in (-1, 1):
        sheet(m, prof, (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, s * 0.3, 0), 0.11, "Carriage")
        rbox(m, (0.0, s * 0.3, 0.82), (0.26, 0.13, 0.04), "Band")                       # cap squares
    rbox(m, (0.0, 0.0, WHEEL_R), (0.14, 1.12, 0.14), "Carriage", chamfer=0.02)          # axle tree
    rbox(m, (-0.55, 0.0, 0.47), (0.16, 0.55, 0.12), "Carriage", rx=0, ry=33)            # transoms
    rbox(m, (0.3, 0.0, 0.45), (0.14, 0.55, 0.14), "Carriage")
    rbox(m, (-1.08, 0.0, 0.08), (0.18, 0.7, 0.14), "Carriage")                          # trail end
    for s in (-1, 1):
        wheel(m, s * 0.55, WHEEL_R, 0.1)


def cannon_barrel(m):
    """Barrel in trunnion space: trunnion axis along Y at the origin, muzzle to +X."""
    mk = _mark(m)
    lv = [(0.13, -0.6, "Barrel"), (0.22, -0.54, "Band"), (0.265, -0.47, "Band"), (0.265, -0.37, "Barrel"),
          (0.235, -0.3, "Barrel"), (0.225, 0.0, "Band"), (0.225, 0.07, "Barrel"), (0.2, 0.14, "Barrel"),
          (0.155, 0.86, "Barrel"), (0.175, 0.9, "Band"), (0.235, 1.02, "Band"), (0.235, 1.1, "Barrel"),
          (0.12, 1.1, "Barrel"), (0.12, 0.9, "Barrel")]
    loft(m, 8, lv, turn=22.5)
    hull(m, blob(m.rnd, (0, 0, -0.71), (0.1, 0.1, 0.1), n=10, rough=0.04), "Barrel")    # cascabel knob
    loft(m, 6, [(0.055, -0.7, "Barrel"), (0.055, -0.59, "Barrel")])
    _place(m, mk, (0, 0, 0), ry=90)
    for s in (-1, 1):                                                                       # trunnion pins
        mk = _mark(m)
        loft(m, 6, [(0.065, 0.0, "Barrel"), (0.065, 0.33, "Barrel")])
        _place(m, mk, (0, 0, 0), rx=-90 * s)


def build_cannon():
    m = Mesh("SM_Gear_Cannon", ["Barrel", "Carriage", "Wheel", "Band"], seed=312)
    carriage(m)
    mk = _mark(m)
    cannon_barrel(m)
    _place(m, mk, CANNON_TRUNNION, ry=-CANNON_PITCH)
    car = [(x, y, z) for x in (-1.2, 0.45) for y in (-0.62, 0.62) for z in (0.0, 0.8)]
    car = [(x, y, z) for x, y, z in car if not (x < -1 and z > 0.5)] + [(-1.2, -0.4, 0.25), (-1.2, 0.4, 0.25)]
    bar_ = [(x, y, z) for x in (-0.75, 1.1) for y in (-0.22, 0.22) for z in (0.66, 1.12)]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Gear_Cannon", [car, bar_])


def build_cannon_carriage():
    m = Mesh("SM_Gear_Cannon_Carriage", ["Carriage", "Wheel", "Band"], seed=312)
    carriage(m)
    car = [(x, y, z) for x in (-1.2, 0.45) for y in (-0.62, 0.62) for z in (0.0, 0.8)]
    car = [(x, y, z) for x, y, z in car if not (x < -1 and z > 0.5)] + [(-1.2, -0.4, 0.25), (-1.2, 0.4, 0.25)]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Gear_Cannon_Carriage", [car])


def build_cannon_barrel():
    m = Mesh("SM_Gear_Cannon_Barrel", ["Barrel", "Band"], seed=313)
    cannon_barrel(m)
    pts = [(x, y, z) for x in (-0.75, 1.1) for y in (-0.24, 0.24) for z in (-0.24, 0.24)]
    return [m.finish()] + collision_hulls("SM_Gear_Cannon_Barrel", [pts])


# ---- wooden gate ---------------------------------------------------------------------------------------------------
def gate_frame(m):
    pw = 0.36
    py = GATE_HALF + pw / 2
    for s in (-1, 1):
        rbox(m, (0.0, s * py, GATE_H / 2), (pw, pw, GATE_H), "Frame", jitter=0.015)
        loft(m, 4, [(pw * 0.78, GATE_H - 0.01, "Iron"), (0.04, GATE_H + 0.16, "Iron")], centre=(0, s * py), turn=45)
        for z in (0.35, GATE_H - 0.75):
            rbox(m, (0.0, s * py, z), (pw + 0.03, pw + 0.03, 0.1), "Iron")
        bar(m, (0.0, s * (GATE_HALF + 0.02), 2.5), (0.0, s * (GATE_HALF - 0.42), 2.88), 0.16, 0.16, "Frame",
            up=(1, 0, 0))                                                               # knee braces
    rbox(m, (0.0, 0.0, 2.95), (0.42, 2 * GATE_HALF + 2 * pw + 0.3, 0.3), "Frame", jitter=0.02)   # lintel
    rbox(m, (0.0, 0.0, 3.13), (0.5, 2 * GATE_HALF + 2 * pw + 0.45, 0.08), "Frame", jitter=0.015)


def gate_leaf(m):
    """One leaf in hinge space: hinge at the origin, leaf along +Y, both faces dressed."""
    W = GATE_HALF - 0.02
    n = 6
    pw = (W - 0.02) / n
    for i in range(n):
        y = 0.02 + pw * (i + 0.5)
        top = LEAF_H + m.rnd.uniform(-0.04, 0.03) - 0.12 * (1 - (i + 0.5) / n)
        rbox(m, (0.0, y, (0.08 + top) / 2), (0.08, pw - 0.025, top - 0.08), "Plank", jitter=0.008)
        loft(m, 4, [(pw * 0.55, top - 0.01, "Plank"), (0.02, top + 0.09, "Plank")], centre=(0.0, y), turn=45)
    for s in (-1, 1):
        x = s * 0.065
        for z in (0.45, LEAF_H - 0.55):
            rbox(m, (x, W / 2 + 0.01, z), (0.05, W - 0.06, 0.18), "Frame", jitter=0.006)
        bar(m, (x, 0.12, 0.55), (x, W - 0.12, LEAF_H - 0.65), 0.15, 0.05, "Frame", up=(s, 0, 0))
        for z in (0.45, LEAF_H - 0.55):
            rbox(m, (s * 0.1, 0.42, z), (0.02, 0.8, 0.1), "Iron")                       # hinge straps
            rbox(m, (s * 0.115, 0.78, z), (0.02, 0.07, 0.07), "Iron")
        mk = _mark(m)                                                                    # ring pull
        loft(m, 6, [(0.11, -0.012, "Iron"), (0.11, 0.012, "Iron"), (0.075, 0.012, "Iron"), (0.075, -0.012, "Iron")])
        _place(m, mk, (s * 0.12, W - 0.22, 1.15), ry=90)
    for z in (0.45, LEAF_H - 0.55):
        loft(m, 6, [(0.05, z - 0.09, "Iron"), (0.05, z + 0.09, "Iron")])                 # hinge knuckles


def build_gate():
    m = Mesh("SM_Gear_Gate_Wood", ["Plank", "Frame", "Iron"], seed=314)
    gate_frame(m)
    mk = _mark(m)
    gate_leaf(m)
    _place(m, mk, (0.0, -GATE_HALF, 0.0))
    mk = _mark(m)
    gate_leaf(m)
    _place(m, mk, (0.0, GATE_HALF, 0.0), rz=180)
    py = GATE_HALF + 0.18
    return [m.finish()] + collision_hulls("SM_Gear_Gate_Wood", [
        box_pts((0.34, 0.34, GATE_H), (0, -py, GATE_H / 2)), box_pts((0.34, 0.34, GATE_H), (0, py, GATE_H / 2)),
        box_pts((0.2, 2 * GATE_HALF, LEAF_H), (0, 0, LEAF_H / 2))])


def build_gate_frame():
    m = Mesh("SM_Gear_Gate_Wood_Frame", ["Frame", "Iron"], seed=314)
    gate_frame(m)
    py = GATE_HALF + 0.18
    return [m.finish()] + collision_hulls("SM_Gear_Gate_Wood_Frame", [
        box_pts((0.34, 0.34, GATE_H), (0, -py, GATE_H / 2)), box_pts((0.34, 0.34, GATE_H), (0, py, GATE_H / 2))])


def build_gate_leaf():
    m = Mesh("SM_Gear_Gate_Wood_Leaf", ["Plank", "Frame", "Iron"], seed=315)
    gate_leaf(m)
    return [m.finish(), collision_box("SM_Gear_Gate_Wood_Leaf", (0.18, GATE_HALF - 0.04, LEAF_H - 0.1),
                                      (0, GATE_HALF / 2, (LEAF_H - 0.1) / 2 + 0.05))]


# ---- tent ----------------------------------------------------------------------------------------------------------
def build_tent():
    m = Mesh("SM_Gear_Tent", ["Canvas", "Inside", "Flap", "Pole", "Rope", "Glow"], seed=316)
    hl, hw, H, t = TENT_L / 2, TENT_W / 2, TENT_H, 0.06
    stations = [(-hl, 0.0, 0.0), (0.0, TENT_SAG, 0.07), (hl, 0.0, 0.0)]  # x, ridge sag, eave flare
    rings = []
    for x, sag, fl in stations:
        sec = [(-hw - fl, 0.02), (0.0, H + sag), (hw + fl, 0.02), (hw + fl - t * 1.6, 0.02),
               (0.0, H + sag - t * 1.4), (-hw - fl + t * 1.6, 0.02)]
        rings.append(add_ring(m, [(x, y, z) for y, z in sec]))
    cap(m, rings[0], "Canvas", up=False, fill=True)
    band = ["Canvas", "Canvas", "Canvas", "Inside", "Inside", "Canvas"]   # the underside is darker canvas
    for a, b in zip(rings, rings[1:]):
        for i in range(6):
            j = (i + 1) % 6
            m.face((a[i], a[j], b[j], b[i]), band[i])
    cap(m, rings[-1], "Canvas", fill=True)
    rbox(m, (0.0, 0.0, 0.015), (TENT_L - 0.12, TENT_W - 0.3, 0.03), "Inside")         # ground sheet
    # back wall, closed front-left door half, front-right flap tied back
    back = [(-hw + 0.06, 0.02), (hw - 0.06, 0.02), (0.0, H - 0.1)]
    sheet(m, ccw2(back), (0, 1, 0), (0, 0, 1), (1, 0, 0), (-hl + 0.05, 0, 0), 0.02, "Canvas")
    sheet(m, ccw2(inset_poly(ccw2(back), 0.01)), (0, 1, 0), (0, 0, 1), (1, 0, 0), (-hl + 0.072, 0, 0), 0.02, "Inside")
    for sy in (-1, 1):                         # door flaps folded back onto the outside of the slopes, tied
        apex = Vector((hl + 0.01, 0.0, H))
        corner = Vector((hl + 0.01, sy * hw, 0.02))
        edge = (corner - apex).normalized()
        foot = apex + edge * (Vector((hl, 0.0, 0.0)) - apex).dot(edge)
        dist = (Vector((hl + 0.01, 0.0, 0.02)) - foot).length
        nrm = Vector((0.0, sy * H, hw)).normalized()                     # outward normal of that slope
        fold = foot + Vector((-dist * 0.8, 0, 0)) + nrm * 0.07
        tri = [apex + nrm * 0.045, corner + nrm * 0.045, fold]
        v0 = [m.bm.verts.new(p) for p in tri]
        v1 = [m.bm.verts.new(p - nrm * 0.035) for p in tri]
        m.face(v0, "Flap")
        m.face(v1[::-1], "Flap")
        bridge(m, v0, v1, "Flap")
        tie = foot + Vector((-dist * 0.3, 0, 0)) + nrm * 0.08
        beam(m, tie + edge * 0.07, tie - edge * 0.07, 0.03, "Rope", n=5)
    # poles, ridge, guy ropes and pegs
    for s in (-1, 1):
        x = s * (hl + 0.04)
        loft(m, 6, [(0.045, 0.0, "Pole"), (0.04, H + 0.2, "Pole")], centre=(x, 0.0))
        peg = Vector((s * (hl + 0.75), 0.0, 0.0))
        beam(m, (x, 0.0, H + 0.13), peg + Vector((0, 0, 0.1)), 0.022, "Rope", n=4)
        rbox(m, tuple(peg + Vector((0, 0, 0.06))), (0.06, 0.06, 0.16), "Pole", ry=-20 * s)
        for sy in (-1, 1):
            pg = Vector((s * (hl - 0.25), sy * (hw + 0.38), 0.0))
            beam(m, (s * (hl - 0.25), sy * (hw - 0.05), 0.25), pg + Vector((0, 0, 0.08)), 0.02, "Rope", n=4)
            rbox(m, tuple(pg + Vector((0, 0, 0.05))), (0.05, 0.05, 0.13), "Pole", rx=18 * sy)
    for s_ in (-1, 1):                          # ridge pole stubs where the canvas is lashed to the poles
        beam(m, (s_ * (hl + 0.1), 0.0, H + 0.02), (s_ * (hl - 0.18), 0.0, H + 0.02), 0.035, "Pole", n=6)
    # lantern hanging inside, seen through the door
    rbox(m, (hl - 0.32, 0.0, H - 0.78), (0.22, 0.22, 0.3), "Glow", rz=20, chamfer=0.03)
    beam(m, (hl - 0.32, 0.0, H - 0.63), (hl - 0.32, 0.0, H - 0.12), 0.014, "Rope", n=4)
    hl_ = [(x, y, z) for x in (-hl, hl) for y in (-hw + 0.05, hw - 0.05) for z in (0.0,)] + \
          [(x, 0.0, H - 0.05) for x in (-hl, hl)]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Gear_Tent", [hl_])


# ---- campfire ------------------------------------------------------------------------------------------------------
def build_campfire():
    m = Mesh("SM_Gear_Campfire", ["Stone", "Log", "Flame", "Ember"], seed=317)
    n = 8
    for i in range(n):
        a = 2 * math.pi * i / n + m.rnd.uniform(-0.12, 0.12)
        r = 0.47 + m.rnd.uniform(-0.03, 0.03)
        hull(m, blob(m.rnd, (r * math.cos(a), r * math.sin(a), 0.07), (0.15, 0.13, 0.13), n=10, rough=0.12, zmin=0.0),
             "Stone")
    hull(m, blob(m.rnd, (0, 0, 0.0), (0.3, 0.3, 0.07), n=12, rough=0.1, zmin=0.0), "Ember")            # coal bed
    for i in range(5):                                                                                 # log teepee
        a = 2 * math.pi * i / 5 + 0.3
        beam(m, (0.36 * math.cos(a), 0.36 * math.sin(a), 0.05), (0.05 * math.cos(a + 2), 0.05 * math.sin(a + 2), 0.5),
             0.055, "Log", n=5)
    for a in (0.6, 0.6 + math.pi / 2):                                                                 # crossed logs
        d = Vector((math.cos(a), math.sin(a), 0))
        beam(m, d * -0.38 + Vector((0, 0, 0.08)), d * 0.38 + Vector((0, 0, 0.1)), 0.06, "Log", n=5)
    tongue(m, (-0.02, 0.02, 0.04), 0.84, 0.22, "Flame", curl=(0.12, -0.1))
    tongue(m, (0.14, 0.14, 0.04), 0.52, 0.14, "Flame", curl=(0.12, 0.12))
    tongue(m, (-0.17, 0.08, 0.04), 0.5, 0.13, "Flame", curl=(-0.14, 0.05))
    tongue(m, (0.03, -0.18, 0.04), 0.46, 0.13, "Flame", curl=(0.03, -0.14))
    tongue(m, (0.15, -0.05, 0.06), 0.48, 0.12, "Ember", curl=(0.1, 0.02))                        # hot core
    ring = [(0.6 * math.cos(2 * math.pi * i / 8), 0.6 * math.sin(2 * math.pi * i / 8), z)
            for i in range(8) for z in (0.0, 0.25)]
    return [m.finish()] + collision_hulls("SM_Gear_Campfire", [ring])


# ---- lantern -------------------------------------------------------------------------------------------------------
def lantern(m, z0=0.0):
    rbox(m, (0, 0, z0 + 0.025), (0.24, 0.24, 0.05), "Frame", chamfer=0.012)
    rbox(m, (0, 0, z0 + 0.18), (0.18, 0.18, 0.26), "Glass")
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(m, (sx * 0.095, sy * 0.095, z0 + 0.18), (0.035, 0.035, 0.27), "Frame")
    for z in (0.12, 0.24):
        for s in (-1, 1):
            rbox(m, (s * 0.096, 0, z0 + z), (0.018, 0.19, 0.018), "Frame")
            rbox(m, (0, s * 0.096, z0 + z), (0.19, 0.018, 0.018), "Frame")
    loft(m, 4, [(0.17, z0 + 0.31, "Frame"), (0.17, z0 + 0.33, "Frame"), (0.06, z0 + 0.42, "Frame"),
                (0.04, z0 + 0.44, "Frame")], turn=45)
    arc = [(0.075 * math.cos(math.pi * k / 6), 0.0, z0 + 0.43 + 0.065 * math.sin(math.pi * k / 6)) for k in range(7)]
    limb(m, arc, [0.014] * len(arc), "Handle", n=4)


def build_lantern():
    m = Mesh("SM_Gear_Lantern", ["Frame", "Glass", "Handle"], seed=318)
    lantern(m)
    return [m.finish()]


# ---- bollard -------------------------------------------------------------------------------------------------------
def build_bollard():
    m = Mesh("SM_Gear_Bollard", ["Post", "Band"], seed=319)
    lv = [(0.22, 0.0, "Post"), (0.22, 0.06, "Post"), (0.18, 0.1, "Post"), (0.172, 0.5, "Post"),
          (0.182, 0.5, "Band"), (0.18, 0.6, "Post"), (0.17, 0.6, "Post"), (0.169, 0.66, "Post"),
          (0.179, 0.66, "Band"), (0.177, 0.73, "Post"), (0.167, 0.73, "Post"), (0.165, 0.78, "Post"),
          (0.12, 0.87, "Post"), (0.05, 0.9, "Post")]
    lathe(m, 8, lv, turn=22.5)
    pts = [(r * math.cos(math.radians(45 * i + 22.5)), r * math.sin(math.radians(45 * i + 22.5)), z)
           for i in range(8) for r, z in ((0.21, 0.0), (0.17, 0.8), (0.06, 0.9))]
    return [m.finish()] + collision_hulls("SM_Gear_Bollard", [pts])


# ---- extras --------------------------------------------------------------------------------------------------------
def striped_board(m, y0, y1, z, h, t, x, n):
    """Board along Y with diagonal red / white stripes (parallelogram segments)."""
    w = (y1 - y0) / n
    sk = h * 0.7
    for i in range(n):
        a, b = y0 + i * w, y0 + (i + 1) * w
        sa = 0.0 if i == 0 else sk
        sb = 0.0 if i == n - 1 else sk
        out = ccw2([(a - sa / 2, -h / 2), (b - sb / 2, -h / 2), (b + sb / 2, h / 2), (a + sa / 2, h / 2)])
        sheet(m, out, (0, 1, 0), (0, 0, 1), (1, 0, 0), (x, 0, z), t, "Stripe" if i % 2 == 0 else "Board")


def build_barrier():
    m = Mesh("SM_Gear_Barrier", ["Board", "Stripe", "Leg"], seed=320)
    for s in (-1, 1):
        y = s * 0.72
        for sx in (-1, 1):
            bar(m, (sx * 0.36, y, 0.0), (sx * 0.04, y, 0.98), 0.08, 0.08, "Leg", up=(0, 1, 0))
        rbox(m, (0.0, y, 0.98), (0.16, 0.12, 0.06), "Leg")
        rbox(m, (0.0, y, 0.45), (0.5, 0.06, 0.07), "Leg")
    striped_board(m, -0.9, 0.9, 0.86, 0.24, 0.05, 0.1, 7)
    striped_board(m, -0.9, 0.9, 0.86, 0.24, 0.05, -0.1, 7)
    return [m.finish(triangulate=True), collision_box("SM_Gear_Barrier", (0.7, 1.75, 1.0), (0, 0, 0.5))]


def coin(m, centre, r=0.09, t=0.025, rx=0.0, ry=0.0, rz=0.0):
    mk = _mark(m)
    loft(m, 8, [(r, -t / 2, "Gold"), (r, t / 2, "Gold")])
    _place(m, mk, centre, rz=rz, ry=ry, rx=rx)


def build_coin_pile():
    m = Mesh("SM_Gear_CoinPile", ["Gold", "Gem"], seed=321)
    lathe(m, 9, [(0.44, 0.0, "Gold"), (0.4, 0.1, "Gold"), (0.28, 0.22, "Gold"), (0.12, 0.29, "Gold")],
          jitter=0.05)                                                   # the heap under the coins
    for i in range(12):                                                  # coins lying on the slopes
        a = 2 * math.pi * i / 12 + m.rnd.uniform(-0.2, 0.2)
        r = 0.32 if i % 2 else 0.18
        z = 0.19 if i % 2 else 0.28
        tilt = 42 if i % 2 else 24
        coin(m, (r * math.cos(a), r * math.sin(a), z), rx=m.rnd.uniform(-8, 8), ry=tilt, rz=math.degrees(a))
    coin(m, (0.0, 0.0, 0.31), rx=6)
    for a, r in ((0.3, 0.52), (2.2, 0.5), (4.0, 0.54), (5.2, 0.48)):    # loose coins on the ground
        coin(m, (r * math.cos(a), r * math.sin(a), 0.0125), rz=m.rnd.uniform(0, 90))
    for cx, cy, k in ((0.38, -0.3, 4), (-0.32, 0.36, 3)):               # coin stacks
        for j in range(k):
            coin(m, (cx + m.rnd.uniform(-0.012, 0.012), cy + m.rnd.uniform(-0.012, 0.012), 0.014 + j * 0.028),
                 rz=m.rnd.uniform(0, 45))
    coin(m, (0.42, 0.1, 0.1), rx=0, ry=75)                               # one standing on edge
    for c, s in (((0.13, -0.1, 0.25), 0.11), ((-0.16, 0.15, 0.22), 0.1)):
        hull(m, [(c[0] + s * math.cos(a), c[1] + s * math.sin(a), c[2]) for a in
                 (0, 2.1, 4.2)] + [(c[0], c[1], c[2] + s * 1.3), (c[0], c[1], c[2] - s * 0.8)], "Gem")
    return [m.finish()]


def build_torch():
    m = Mesh("SM_Gear_Torch", ["Post", "Wrap", "Flame", "Ember"], seed=322)
    loft(m, 5, [(0.045, -0.1, "Post"), (0.055, 1.2, "Post"), (0.08, 1.24, "Post")], turn=18)
    lathe(m, 6, [(0.08, 1.2, "Wrap"), (0.105, 1.26, "Wrap"), (0.11, 1.34, "Wrap"), (0.1, 1.42, "Wrap"),
                 (0.07, 1.44, "Wrap")], jitter=0.06)
    tongue(m, (0.0, 0.0, 1.34), 0.46, 0.12, "Flame", curl=(0.06, 0.05))
    tongue(m, (0.06, -0.03, 1.38), 0.26, 0.07, "Ember", curl=(0.05, -0.03))
    return [m.finish(), collision_box("SM_Gear_Torch", (0.1, 0.1, 1.4), (0, 0, 0.7))]


# ---- assets --------------------------------------------------------------------------------------------------------
CHEST = {"Wood": mi("PropWoodMid"), "Band": mi("PropBrass"), "Lock": mi("PropBrass"), "Inner": mi("PropRed")}
CANNON = {"Barrel": mi("PropMetalDark"), "Carriage": mi("PropWoodMid"), "Wheel": mi("PropWoodDark"),
          "Band": mi("PropBrass")}
GATE = {"Plank": mi("PropWoodLight"), "Frame": mi("PropWoodDark"), "Iron": mi("PropMetalDark")}

ASSETS = [
    Asset("SM_Gear_Crate_A", build_crate_a, {"Plank": mi("PropWoodLight"), "Frame": mi("PropWoodMid")}),
    Asset("SM_Gear_Crate_B", build_crate_b, {"Plank": mi("PropWoodLight"), "Frame": mi("PropWoodMid"),
                                             "Corner": mi("PropMetalDark"), "Stencil": mi("PropRed")}),
    Asset("SM_Gear_Barrel", build_barrel, {"Stave": mi("PropWoodMid"), "Hoop": mi("PropMetalDark"),
                                           "Lid": mi("PropWoodLight")}),
    Asset("SM_Gear_Sack", build_sack, {"Sack": mi("PropCanvas"), "Tie": mi("PropRope")}),
    Asset("SM_Gear_Chest", build_chest, CHEST),
    Asset("SM_Gear_Chest_Base", build_chest_base, CHEST),
    Asset("SM_Gear_Chest_Lid", build_chest_lid, CHEST),
    Asset("SM_Gear_Ladder", build_ladder, {"Rail": mi("PropWoodLight"), "Rung": mi("PropWoodMid")}),
    Asset("SM_Gear_RopeCoil", build_rope_coil, {"Rope": mi("PropRope")}),
    Asset("SM_Gear_SignArrow", build_sign_arrow, {"Board": mi("PropYellow"), "Border": mi("PropBlack"),
                                                  "Stake": mi("PropWoodMid")}),
    Asset("SM_Gear_FlagPole", build_flagpole, {"Pole": mi("PropWhite"), "Flag": mi("PropRed"),
                                               "Finial": mi("PropBrass")}),
    Asset("SM_Gear_FinishFlag", build_finish_flag, {"Pole": mi("PropMetal"), "Check": mi("PropBlack"),
                                                    "CheckB": mi("PropWhite")}),
    Asset("SM_Gear_Cannon", build_cannon, CANNON),
    Asset("SM_Gear_Cannon_Carriage", build_cannon_carriage,
          {k: v for k, v in CANNON.items() if k != "Barrel"}),
    Asset("SM_Gear_Cannon_Barrel", build_cannon_barrel, {"Barrel": CANNON["Barrel"], "Band": CANNON["Band"]}),
    Asset("SM_Gear_Gate_Wood", build_gate, GATE),
    Asset("SM_Gear_Gate_Wood_Frame", build_gate_frame, {"Frame": GATE["Frame"], "Iron": GATE["Iron"]}),
    Asset("SM_Gear_Gate_Wood_Leaf", build_gate_leaf, GATE),
    Asset("SM_Gear_Tent", build_tent, {"Canvas": mi("PropOrange"), "Flap": mi("PropYellow"), "Pole": mi("PropWoodMid"),
                                       "Rope": mi("PropRope"), "Glow": mi("PropGlowWarm"),
                                       "Inside": mi("PropClay")}),
    Asset("SM_Gear_Campfire", build_campfire, {"Stone": mi("PropStoneMid"), "Log": mi("PropWoodDark"),
                                               "Flame": mi("PropFire"), "Ember": mi("PropGlowWarm")}),
    Asset("SM_Gear_Lantern", build_lantern, {"Frame": mi("PropMetalDark"), "Glass": mi("PropGlowWarm"),
                                             "Handle": mi("PropMetal")}),
    Asset("SM_Gear_Bollard", build_bollard, {"Post": mi("PropYellow"), "Band": mi("PropBlack")}),
    Asset("SM_Gear_Barrier", build_barrier, {"Board": mi("PropWhite"), "Stripe": mi("PropRed"),
                                             "Leg": mi("PropWoodMid")}),
    Asset("SM_Gear_CoinPile", build_coin_pile, {"Gold": mi("PropGearGold"), "Gem": mi("PropCrystalPink")}),
    Asset("SM_Gear_Torch", build_torch, {"Post": mi("PropWoodMid"), "Wrap": mi("PropRope"), "Flame": mi("PropFire"),
                                         "Ember": mi("PropGlowWarm")}),
]
