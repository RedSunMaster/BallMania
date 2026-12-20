"""Haunt pack: Spooky Hollow, a cartoon-spooky haunted village (Spooky Hollow board, Zombie Tag dressing).

General purpose night dressing that mixes with props_castle / props_cottage stone and slate. Crooked toy shapes that
lean and twist, warm lit windows, a little green glow; never gory. Front faces +X. Pivot at the base centre (z = 0 on
the ground) unless said.

  * SM_Haunt_Manor            8.6 x 10.3 x 14.1 crooked three-storey stone manor: storeys twist against each other,
                                            steep slate gable to the front with a lit round window, leaning turret
                                            with a bent witch-hat spire, porch with a purple door (deck 0.2 m),
                                            lit, dark and boarded windows, broken purple shutters, crooked chimney.
                                            Board landmark. 4 UCX hulls (body, roof, turret, porch).
  * SM_Haunt_Crypt            4.4 x 3.8 x 5.2 (with the apex cross) stone mausoleum on a 0.22 m plinth: columns, pediment, iron door
                                            ajar on a black interior, moss. 2 UCX hulls (body + plinth, portico roof).
  * SM_Haunt_Tree_Twisted     4.3 x 4.6 x 5.8  bare twisted tree, grasping hooked branches, a knot face (+X), a tyre
                                            swing on a rope from the long bough over +Y. Pivot at the trunk base.
                                            1 UCX hull (trunk only).
  * SM_Haunt_JackOLantern     0.6 x 0.6 x 0.53 lobed carved pumpkin (fat flat-crowned lobes, V grooves), glowing face on +X. 1 UCX hull.
  * SM_Haunt_PumpkinPile      1.9 x 1.5 x 1.0 pumpkins and a jack-o'-lantern on a straw heap with fanned wisps. 1 UCX hull.
  * SM_Haunt_Cauldron         1.15 x 1.05 x 1.3 (bubble included) iron pot on three legs over a log fire, green brew, bubbles and a drip.
                                            1 UCX hull.
  * SM_Haunt_Coffin           0.65 x 0.96 x 2.1 six-sided coffin standing upright, foot skirt, head moulding,
                                            brass shoulder band and bar handles, red lining, lid slid aside leaning on its front. 1 UCX hull.
  * SM_Haunt_Wall_Crumbling   4 x 0.6 x 1.0 (moss to 1.1, fallen stones reach y +-0.7) low mossy stone wall along X with a broken top, joints at x = +-2 (both
                                            ends full height so it tiles). 1 UCX box.
  * SM_Haunt_Fence_Crooked    2 x 0.26 x 1.38  crooked picket fence along X, joints at x = +-1. 1 UCX box.
  * SM_Haunt_Bat              0.26 x 0.62 x 0.24 bat with spread wings (span along Y). Pivot at its centre. No collision.
  * SM_Haunt_Ghost            1.0 x 1.0 x 1.2 (arms) bedsheet ghost, wavy hem, hollow eyes. Pivot at its centre
                                            (floats). No collision.
  * SM_Haunt_Candelabra       0.45 x 0.74 x 1.77 floor candelabra, three candles with drips and flames. 1 UCX hull.
  * SM_Haunt_SwampPool        4.6 x 3.5 x 0.35 (reeds to 1.1) murky pool with a muddy lip, lily pads, reeds and green bubbles.
                                            Pivot at the water surface centre. 1 UCX hull: a flat floor 0.12 m under
                                            the water, so a ball wades in; the lip (0.14 m) has no collision.
  * SM_Haunt_Lamppost_Crooked 0.5 x 1.05 x 3.15 leaning gas lamp, lantern hanging out along +Y with a crack.
                                            1 UCX hull (post).
  * SM_Haunt_Scarecrow        0.7 x 1.8 x 2.35 pumpkin-head scarecrow, ragged purple coat, straw, pointed hat.
                                            1 UCX hull (post).
"""
import math
from contextlib import contextmanager
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from kit_lib import *
from props_palette import mi
from magma import hull, blob, obox
from dock import beam
from graveyard import limb

# TUNE
STOREYS = (3.3, 3.1, 2.7)     # manor storey heights, m
MANOR_D, MANOR_W = 6.0, 7.2   # manor ground floor depth (X) and width (Y), m
TWIST = (0.0, 3.5, -3.0)      # yaw of each storey, degrees (the crooked stack)
ROOF_RISE = 3.6               # manor gable rise, m
TURRET_R = 1.35               # turret radius, m
TURRET_H = 10.4               # turret wall top, m
SPIRE_H = 3.6                 # turret spire height, m
PORCH_DECK = 0.2              # manor porch deck height (ball-climbable)
CRYPT_PLINTH = 0.22           # crypt plinth height (ball-climbable)
WALL_LEN, WALL_H, WALL_T = 4.0, 1.0, 0.6
FENCE_LEN, FENCE_H = 2.0, 1.15
POOL_RX, POOL_RY = 2.0, 1.5   # swamp pool water half sizes, m
POOL_FLOOR = -0.12            # swamp pool collision floor under the water surface, m


# ---- helpers -------------------------------------------------------------------------------------------------------
@contextmanager
def xf(m, loc=(0, 0, 0), yaw=0.0, rx=0.0, ry=0.0, about=(0, 0, 0), scale=1.0):
    """Everything built inside the block is scaled, rotated about `about` (X, then Y, then yaw) and moved by `loc`."""
    before = set(m.bm.verts)
    yield
    new = [v for v in m.bm.verts if v not in before]
    ab = Vector(about)
    mat = (Matrix.Translation(Vector(loc) + ab) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
           @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X")
           @ Matrix.Scale(scale, 4) @ Matrix.Translation(-ab))
    for v in new:
        v.co = mat @ v.co


def tx(pts, loc=(0, 0, 0), yaw=0.0, rx=0.0, ry=0.0, about=(0, 0, 0)):
    """The same transform as xf, for collision point lists."""
    ab = Vector(about)
    mat = (Matrix.Translation(Vector(loc) + ab) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
           @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X")
           @ Matrix.Translation(-ab))
    return [tuple(mat @ Vector(p)) for p in pts]


def lathe(m, n, levels, turn=0.0, jit=0.0):
    """Closed round body. levels = [(r, z, slot[, (dx, dy)[, sy]])] bottom up; the slot is for the band to the next
    level (and the caps). r <= 0 makes a pole (a point) instead of a cap. sy squashes the ring along Y."""
    loops = []
    for lv in levels:
        r, z, _ = lv[:3]
        dx, dy = lv[3] if len(lv) > 3 else (0.0, 0.0)
        sy = lv[4] if len(lv) > 4 else 1.0
        if r <= 0.0:
            loops.append([m.bm.verts.new((dx, dy, z))])
            continue
        pts = []
        for i in range(n):
            a = math.radians(turn + 360.0 * i / n)
            j = m.rnd.uniform(-jit, jit) if jit else 0.0
            pts.append((dx + (r + j) * math.cos(a), dy + (r + j) * sy * math.sin(a), z))
        loops.append(add_ring(m, pts))
    for k in range(len(loops) - 1):
        a, b, slot = loops[k], loops[k + 1], levels[k][2]
        if len(a) == 1:
            for i in range(n):
                m.face((a[0], b[(i + 1) % n], b[i]), slot)
        elif len(b) == 1:
            for i in range(n):
                m.face((a[i], a[(i + 1) % n], b[0]), slot)
        else:
            bridge(m, a, b, slot)
    if len(loops[0]) > 1:
        cap(m, loops[0], levels[0][2], up=False)
    if len(loops[-1]) > 1:
        cap(m, loops[-1], levels[-1][2])
    return loops


def jbox(m, centre, size, slot, jit=0.03):
    """Irregular box: a convex hull of eight jittered corners (12 triangles, never a perfect box)."""
    cx, cy, cz = centre
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    r = m.rnd
    pts = [(cx + sx * hx + r.uniform(-jit, jit), cy + sy * hy + r.uniform(-jit, jit), cz + sz * hz + r.uniform(-jit, jit))
           for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return hull(m, pts, slot)


def box(m, x0, x1, y0, y1, z0, z1, slot):
    obox(m, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0), (x1 - x0, y1 - y0, z1 - z0), slot)


def prism_x(m, outline, x0, x1, slot, side=None, front=None):
    """Extrude a (y, z) outline along X from x0 (back) to x1 (front). Concave outlines are fine."""
    back = add_ring(m, [(x0, y, z) for y, z in outline])
    fr = add_ring(m, [(x1, y, z) for y, z in outline])
    bridge(m, back, fr, side or slot)
    cap(m, back, slot, fill=True)
    cap(m, fr, front or slot, fill=True)


def prism_y(m, outline, y0, y1, slot, side=None):
    """Extrude an (x, z) outline along Y."""
    a = add_ring(m, [(x, y0, z) for x, z in outline])
    b = add_ring(m, [(x, y1, z) for x, z in outline])
    bridge(m, a, b, side or slot)
    cap(m, a, slot, fill=True)
    cap(m, b, slot, fill=True)


def decal_x(m, outline, surf, slot, depth=0.05, proud=0.012):
    """A raised flat shape on a curved front (+X) surface: outline (y, z), surf(y, z) gives the surface x there."""
    fr = add_ring(m, [(surf(y, z) + proud, y, z) for y, z in outline])
    bk = add_ring(m, [(surf(y, z) - depth, y, z) for y, z in outline])
    bridge(m, bk, fr, slot)
    cap(m, bk, slot, fill=True)
    cap(m, fr, slot, fill=True)


def densify(outline, step=0.03):
    """Extra points along each edge of a closed outline so a decal can follow a curved surface."""
    out = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        k = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return out


def front_surface(tree, reach):
    """surf(y, z) for decal_x: the x where a ray from +X first hits the BVH tree."""
    def surf(y, z):
        hit = tree.ray_cast(Vector((reach, y, z)), Vector((-1, 0, 0)))
        return hit[0].x if hit[0] is not None else 0.0
    return surf


def torus(m, centre, R, r, n, k, slot, axis="x"):
    """Ring (tyre, hoop). axis = the direction the hole looks along."""
    loops = []
    for i in range(n):
        a = 2 * math.pi * i / n
        ring = []
        for j in range(k):
            b = 2 * math.pi * j / k + math.pi / k
            rr = R + r * math.cos(b)
            u, v, w = rr * math.cos(a), rr * math.sin(a), r * math.sin(b)
            if axis == "x":
                p = (w, u, v)
            elif axis == "y":
                p = (u, w, v)
            else:
                p = (u, v, w)
            ring.append((centre[0] + p[0], centre[1] + p[1], centre[2] + p[2]))
        loops.append(add_ring(m, ring))
    for i in range(n):
        bridge(m, loops[i], loops[(i + 1) % n], slot)


def flame(m, base, h, r, slot, lean=(0.0, 0.0), n=5):
    """Teardrop flame standing on `base`, tip bent by `lean`."""
    x, y, z = base
    lathe(m, n, [(r * 0.6, z, slot, (x, y)), (r, z + h * 0.3, slot, (x + lean[0] * 0.2, y + lean[1] * 0.2)),
                 (r * 0.55, z + h * 0.65, slot, (x + lean[0] * 0.6, y + lean[1] * 0.6)),
                 (0.0, z + h, slot, (x + lean[0], y + lean[1]))], turn=m.rnd.uniform(0, 90))


# ---- pumpkins ------------------------------------------------------------------------------------------------------
PUMP_PROFILE = [(0.45, 0.0), (0.86, 0.1), (1.0, 0.38), (0.93, 0.68), (0.58, 0.9)]   # (radius factor, height factor)
PUMP_GROOVE = 0.8             # TUNE radius factor in the grooves between lobes (front of a carved face: PUMP_GROOVE_FACE)
PUMP_GROOVE_FACE = 0.94
PUMP_LOBE = 0.32              # TUNE half-width of a lobe's flat crown, as a fraction of the rib spacing
# carved face in pumpkin-radius units: y across, z up from the face centre
FACE_EYE_L = [(-0.44, 0.1), (-0.1, 0.1), (-0.3, 0.46)]
FACE_EYE_R = [(0.1, 0.1), (0.44, 0.1), (0.3, 0.46)]
FACE_NOSE = [(-0.08, -0.06), (0.08, -0.06), (0.0, 0.08)]
FACE_MOUTH = [(-0.5, -0.08), (-0.3, -0.36), (0.0, -0.44), (0.3, -0.36), (0.5, -0.08), (0.2, -0.18), (0.14, -0.08),
              (0.06, -0.2), (-0.06, -0.2), (-0.14, -0.08), (-0.2, -0.18)]


def pumpkin(m, centre, r, h, ribs=6, face=False, yaw=0.0, tilt=(0.0, 0.0), skin="Skin", stalk="Stalk", glow="Glow"):
    """Ribbed pumpkin standing on `centre` (base point), stalk on top; face=True carves a glowing grin on its front."""
    n = ribs * 3                       # per lobe: two crown corners and a groove, so the lobes read as fat segments
    step = 2 * math.pi / ribs
    ang, kk = [], []
    for j in range(ribs):
        c = j * step
        for a, groove in ((c - PUMP_LOBE * step, False), (c + PUMP_LOBE * step, False), (c + 0.5 * step, True)):
            ang.append(a)
            front = face and math.cos(a) > 0.35                      # flatter grooves under a carved face
            kk.append((PUMP_GROOVE_FACE if front else PUMP_GROOVE) if groove else 1.0)
    jit = [1 + m.rnd.uniform(-0.04, 0.04) for _ in range(ribs)]
    with xf(m, loc=centre, yaw=yaw, rx=tilt[0], ry=tilt[1]):
        loops, ring_pts = [], []
        for li, (rf, hf) in enumerate(PUMP_PROFILE):
            pts = []
            for i in range(n):
                a = ang[i]
                k = kk[i] if 0 < li else 1.0 - (1.0 - kk[i]) * 0.5
                k *= jit[i // 3]
                pts.append((r * rf * k * math.cos(a), r * rf * k * math.sin(a), h * hf))
            loops.append(add_ring(m, pts))
            ring_pts.append(pts)
        cap(m, loops[0], skin, up=False)
        for a, b in zip(loops, loops[1:]):
            bridge(m, a, b, skin)
        dip = m.bm.verts.new((0, 0, h * 0.84))          # the top sinks in round the stalk
        top = loops[-1]
        for i in range(n):
            m.face((top[i], top[(i + 1) % n], dip), skin)
        lean = m.rnd.uniform(-1, 1)
        limb(m, [(0, 0, h * 0.8), (0.03 * r, 0.02 * r * lean, h * 1.0), (0.12 * r, 0.1 * r * lean, h * 1.12)],
             [0.13 * r, 0.11 * r, 0.07 * r], stalk, n=5)
        if face:
            zc = h * 0.47
            verts = [p for ring in ring_pts for p in ring] + [(0, 0, h * 0.84)]
            polys = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)
                     for k in range(len(ring_pts) - 1) for i in range(n)]
            polys += [((len(ring_pts) - 1) * n + i, (len(ring_pts) - 1) * n + (i + 1) % n, len(verts) - 1) for i in range(n)]
            surf = front_surface(BVHTree.FromPolygons(verts, polys), 3 * r)
            for shape in (FACE_EYE_L, FACE_EYE_R, FACE_NOSE, FACE_MOUTH):
                decal_x(m, densify([(u * r * 0.86, zc + v * h * 0.7) for u, v in shape], 0.04 * r / 0.3), surf, glow,
                        depth=0.12 * r, proud=0.012 * r / 0.3)


# ---- manor ---------------------------------------------------------------------------------------------------------
def window(m, fx, yc, zc, w, h, kind, rnd):
    """Window on a face at x = fx looking +X. kind: lit, dark, board (dark with crossed planks), lit_board.
    Shutters (purple) on some, one sometimes hanging off a hinge."""
    glass = "Window" if kind.startswith("lit") else "Dark"
    box(m, fx - 0.05, fx + 0.07, yc - w / 2 - 0.12, yc + w / 2 + 0.12, zc - h / 2 - 0.14, zc + h / 2 + 0.1, "Timber")
    # pointed (gothic) top over the frame
    loft_pts = [(yc - w / 2 - 0.12, zc + h / 2 + 0.1), (yc + w / 2 + 0.12, zc + h / 2 + 0.1), (yc, zc + h / 2 + 0.1 + w * 0.55)]
    prism_x(m, loft_pts, fx - 0.05, fx + 0.07, "Timber")
    box(m, fx, fx + 0.1, yc - w / 2, yc + w / 2, zc - h / 2, zc + h / 2, glass)
    prism_x(m, [(yc - w / 2, zc + h / 2 - 0.01), (yc + w / 2, zc + h / 2 - 0.01), (yc, zc + h / 2 + w * 0.42)],
            fx, fx + 0.1, glass)
    box(m, fx - 0.04, fx + 0.14, yc - w / 2 - 0.16, yc + w / 2 + 0.16, zc - h / 2 - 0.2, zc - h / 2 - 0.08, "Timber")  # sill
    if kind == "lit":
        box(m, fx + 0.08, fx + 0.13, yc - 0.035, yc + 0.035, zc - h / 2, zc + h / 2 + w * 0.3, "Timber")
        box(m, fx + 0.08, fx + 0.13, yc - w / 2, yc + w / 2, zc + 0.02, zc + 0.09, "Timber")
    if "board" in kind:
        for s in (-1, 1):
            a = Vector((fx + 0.15, yc - s * (w / 2 + 0.12), zc - h / 2 + 0.05 + rnd.uniform(-0.05, 0.05)))
            b = Vector((fx + 0.15, yc + s * (w / 2 + 0.12), zc + h / 2 - 0.05 + rnd.uniform(-0.05, 0.05)))
            obox(m, (a + b) / 2, (b - a).normalized(), (1, 0, 0), ((b - a).length, 0.06, 0.2), "Board")
        zb = zc + rnd.uniform(-0.15, 0.15)
        obox(m, (fx + 0.21, yc, zb), (0, 1, rnd.uniform(-0.15, 0.15)), (1, 0, 0), (w + 0.4, 0.06, 0.18), "Board")


def shutters(m, fx, yc, zc, w, h, rnd, broken=0):
    """Purple plank shutters beside a window; broken = -1 / 1 hangs that side's shutter off one hinge."""
    sw = w * 0.55
    for s in (-1, 1):
        y0 = yc + s * (w / 2 + 0.14)
        c = Vector((fx + 0.06, y0 + s * sw / 2, zc))
        if broken == s:                       # hanging off its top hinge, swung down in the wall plane
            with xf(m, rx=-s * rnd.uniform(30, 40), about=(fx + 0.06, y0, zc + h * 0.47)):
                obox(m, c, (0, 1, 0), (0, 0, 1), (sw, h * 0.95, 0.06), "Trim")
        else:
            obox(m, c, (0, 1, 0), (0, 0, 1), (sw, h * 0.95, 0.06), "Trim")
            box(m, fx + 0.08, fx + 0.12, c.y - sw / 2 + 0.06, c.y + sw / 2 - 0.06, zc - 0.05, zc + 0.05, "Timber")


def storey(m, d, w, h, rnd, jitter=0.06):
    """Stone storey body (an irregular hull) with dark timber corner posts and a top band. Returns hull points."""
    hx, hy = d / 2, w / 2
    pts = []
    for z, s in ((0.0, 1.0), (h, 0.985)):
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts.append((sx * hx * s + rnd.uniform(-jitter, jitter), sy * hy * s + rnd.uniform(-jitter, jitter), z))
    hull(m, pts, "Wall")
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(m, sx * hx - 0.14, sx * hx + 0.14, sy * hy - 0.14, sy * hy + 0.14, 0.0, h, "Timber")
    box(m, -hx - 0.12, hx + 0.12, -hy - 0.12, hy + 0.12, h - 0.26, h, "Timber")
    return pts


def build_manor():
    m = Mesh("SM_Haunt_Manor", ["Wall", "Base", "Timber", "Roof", "Window", "Dark", "Board", "Trim"], seed=101)
    r = m.rnd
    body_pts = []
    z = 0.0
    # plinth
    jbox(m, (0, 0, 0.22), (MANOR_D + 0.4, MANOR_W + 0.4, 0.44), "Base", jit=0.04)
    dims = [(MANOR_D, MANOR_W), (MANOR_D + 0.3, MANOR_W + 0.2), (MANOR_D - 0.5, MANOR_W - 0.6)]
    #            per storey: front windows (y, kind), side (-Y) windows (x, kind), back/+Y windows
    fronts = [[(-2.3, "board"), (2.3, "lit")], [(-2.4, "lit"), (0.0, "board"), (2.4, "dark")], [(-1.6, "lit"), (1.6, "lit_board")]]
    sides = [[(-1.4, "lit"), (1.4, "dark")], [(-1.5, "board"), (1.5, "lit")], [(0.0, "dark")]]
    backs = [[(0.0, "lit")], [(-1.3, "dark"), (1.3, "lit")], []]
    rears = [[(-2.0, "dark"), (1.8, "board")], [(-2.2, "lit"), (0.4, "dark"), (2.4, "board")], [(-1.2, "lit"), (1.2, "dark")]]
    for k, (h, (d, w)) in enumerate(zip(STOREYS, dims)):
        z0 = 0.44 if k == 0 else z
        hh = h - (0.44 if k == 0 else 0.0)
        with xf(m, loc=(0.0 if k != 2 else -0.15, 0.0 if k != 1 else 0.1, z0), yaw=TWIST[k]):
            pts = storey(m, d, w, hh, r)
            ww, wh = 0.8, 1.15
            zc = hh * 0.5 + (0.1 if k else 0.15)
            for y, kind in fronts[k]:
                window(m, d / 2, y, zc, ww, wh, kind, r)
                if kind in ("lit", "dark") and k < 2:
                    shutters(m, d / 2, y, zc, ww, wh, r, broken=(1 if (k == 1 and y < 0) else 0))
            for x, kind in sides[k]:
                with xf(m, yaw=-90):
                    window(m, w / 2, -x, zc, ww, wh, kind, r)
            for x, kind in backs[k]:
                with xf(m, yaw=90):
                    window(m, w / 2, x, zc, ww, wh, kind, r)
            for y, kind in rears[k]:
                with xf(m, yaw=180):
                    window(m, d / 2, y, zc, ww, wh, kind, r)
            if k == 0:                                          # door: purple planks in a pointed dark frame
                fx = d / 2
                box(m, fx - 0.05, fx + 0.1, -0.8, 0.8, -0.44 + PORCH_DECK, 2.05, "Timber")
                prism_x(m, [(-0.8, 2.05), (0.8, 2.05), (0.0, 2.75)], fx - 0.05, fx + 0.1, "Timber")
                box(m, fx + 0.04, fx + 0.14, -0.6, 0.6, -0.44 + PORCH_DECK, 2.0, "Trim")
                prism_x(m, [(-0.6, 1.99), (0.6, 1.99), (0.0, 2.55)], fx + 0.04, fx + 0.14, "Trim")
                for yy in (-0.3, 0.0, 0.3):
                    box(m, fx + 0.12, fx + 0.17, yy - 0.025, yy + 0.025, -0.3, 2.0 + 0.4 * (1 - abs(yy) / 0.6), "Timber")
                box(m, fx + 0.12, fx + 0.2, 0.36, 0.48, 0.55, 0.67, "Window")   # glowing keyhole plate
        body_pts += tx(pts, loc=(0.0 if k != 2 else -0.15, 0.0 if k != 1 else 0.1, z0), yaw=TWIST[k])
        z = z0 + hh
    # gable roof, ridge along X, slightly bent
    d3, w3 = dims[2]
    eave, ov = 0.55, 0.45
    hw = w3 / 2 + eave
    roof_pts = []
    with xf(m, loc=(-0.15, 0.0, z), yaw=TWIST[2] + 1.5, rx=2.0):
        # gable walls front and back
        for sx in (-1, 1):
            g = [(-w3 / 2, 0.0), (w3 / 2, 0.0), (0.0, ROOF_RISE * (w3 / 2) / hw)]
            prism_x(m, g, sx * d3 / 2 - 0.15, sx * d3 / 2 + 0.05, "Wall")
        # lit round window in the front gable
        fx = d3 / 2 + 0.05
        lathe_pts = [(0.48 * math.cos(math.radians(a)), 1.1 + 0.48 * math.sin(math.radians(a))) for a in range(0, 360, 45)]
        prism_x(m, lathe_pts, fx - 0.05, fx + 0.08, "Timber")
        prism_x(m, [(y * 0.72, 1.1 + (zz - 1.1) * 0.72) for y, zz in lathe_pts], fx, fx + 0.11, "Window")
        box(m, fx + 0.09, fx + 0.13, -0.03, 0.03, 0.75, 1.45, "Timber")
        box(m, fx + 0.09, fx + 0.13, -0.35, 0.35, 1.07, 1.13, "Timber")
        # slopes as thick shingle courses, each a little skewed
        L = d3 + 2 * ov
        courses = 4
        for side in (-1, 1):
            for c in range(courses):
                t0, t1 = c / courses, (c + 1) / courses + 0.06
                ya, yb = side * hw * (1 - t0), side * hw * (1 - min(t1, 1.0))
                za, zb = -0.45 + (ROOF_RISE + 0.45) * t0, -0.45 + (ROOF_RISE + 0.45) * min(t1, 1.0)
                a, b = Vector((0, ya, za)), Vector((0, yb, zb))
                n = Vector((0, side * (zb - za), -(yb - ya) * side)).normalized() * 1.0
                if n.z < 0:
                    n = -n
                mid = (a + b) / 2 + n * (0.1 + 0.03 * c) + Vector((r.uniform(-0.1, 0.1), 0, 0))
                obox(m, mid, (1, 0, r.uniform(-0.03, 0.03)), (b - a).normalized(), (L + r.uniform(-0.1, 0.2), (b - a).length, 0.2),
                     "Roof")
        ridge = Vector((0, 0, ROOF_RISE + 0.28))
        obox(m, ridge, (1, 0, 0), (0, 1, 0), (L + 0.3, 0.36, 0.26), "Timber")
        # crooked chimney on the back slope
        with xf(m, loc=(-1.6, -1.3, 0.8), ry=-6, rx=5):
            jbox(m, (0, 0, 1.6), (0.8, 0.75, 3.2), "Base", jit=0.05)
            jbox(m, (0, 0, 3.3), (1.0, 0.95, 0.25), "Wall", jit=0.03)
            lathe(m, 6, [(0.16, 3.4, "Timber"), (0.2, 3.75, "Timber")], turn=r.uniform(0, 60))
        roof_pts = [(sx * (L / 2), sy * hw, -0.45) for sx in (-1, 1) for sy in (-1, 1)] + \
                   [(sx * (L / 2), 0.0, ROOF_RISE + 0.3) for sx in (-1, 1)]
    roof_pts = tx(roof_pts, loc=(-0.15, 0.0, z), yaw=TWIST[2] + 1.5, rx=2.0)
    # leaning turret on the front +Y corner
    tc = (MANOR_D / 2 - 0.4, MANOR_W / 2 + 0.55)
    tur_pts = []
    with xf(m, loc=(tc[0], tc[1], 0.0), rx=-2.5, ry=2.0):
        n = 8
        lathe(m, n, [(TURRET_R + 0.2, 0.0, "Base"), (TURRET_R + 0.2, 0.5, "Base"), (TURRET_R, 0.5, "Wall"),
                     (TURRET_R * 0.93, TURRET_H, "Wall")], turn=22.5)
        for zb in (STOREYS[0], STOREYS[0] + STOREYS[1], TURRET_H - 0.3):
            rr = TURRET_R * (1 - 0.07 * zb / TURRET_H) + 0.1
            lathe(m, n, [(rr, zb - 0.12, "Timber"), (rr, zb + 0.14, "Timber")], turn=22.5)
        for zb, ang, kind in ((1.8, 0, "lit"), (5.0, 45, "dark"), (8.2, 10, "lit"), (5.0, -50, "lit")):
            rr = TURRET_R * (1 - 0.07 * zb / TURRET_H) * math.cos(math.radians(22.5)) - 0.02
            with xf(m, yaw=ang):
                window(m, rr, 0.0, zb, 0.5, 0.9, kind, r)
        # bent witch-hat spire
        levels = [(TURRET_R + 0.45, TURRET_H - 0.05, "Roof", (0, 0)), (TURRET_R + 0.3, TURRET_H + 0.35, "Roof", (0, 0)),
                  (TURRET_R * 0.62, TURRET_H + 1.2, "Roof", (-0.05, 0.05)), (TURRET_R * 0.34, TURRET_H + 2.0, "Trim", (-0.2, 0.08)),
                  (TURRET_R * 0.24, TURRET_H + 2.3, "Roof", (-0.3, 0.12)),
                  (TURRET_R * 0.12, TURRET_H + 3.0, "Roof", (-0.75, 0.28)),
                  (0.0, TURRET_H + SPIRE_H, "Roof", (-1.45, 0.5))]
        lathe(m, n, levels, turn=22.5)
        tur_pts = [(TURRET_R * math.cos(math.radians(22.5 + 45 * i)), TURRET_R * math.sin(math.radians(22.5 + 45 * i)), zz)
                   for i in range(8) for zz in (0.0, TURRET_H)] + [(0, 0, TURRET_H + 2.4)]
    tur_pts = tx(tur_pts, loc=(tc[0], tc[1], 0.0), rx=-2.5, ry=2.0)
    # porch: stone deck, two crooked posts, slate lean-to
    px0, px1 = MANOR_D / 2, MANOR_D / 2 + 1.7
    jbox(m, ((px0 + px1) / 2, 0.0, PORCH_DECK / 2), (px1 - px0, 3.0, PORCH_DECK), "Base", jit=0.02)
    for sy in (-1, 1):
        beam(m, (px1 - 0.2, sy * 1.25, PORCH_DECK), (px1 - 0.2 + r.uniform(-0.08, 0.08), sy * 1.25 + sy * 0.06, 2.55),
             0.11, "Timber", n=5)
    obox(m, (px1 - 0.2, 0.0, 2.62), (0, 1, 0.03), (1, 0, 0), (3.0, 0.22, 0.2), "Timber")
    a, b = Vector((px0 - 0.1, 0, 3.15)), Vector((px1 + 0.35, 0, 2.45))
    obox(m, (a + b) / 2 + Vector((0, 0, 0.12)), (0, 1, 0.04), (b - a).normalized(), (3.5, (b - a).length, 0.16), "Roof")
    porch_pts = [(px0, sy * 1.5, 0.0) for sy in (-1, 1)] + [(px1, sy * 1.5, 0.0) for sy in (-1, 1)] + \
                [(px0, sy * 1.6, 3.2) for sy in (-1, 1)] + [(px1 + 0.3, sy * 1.6, 2.5) for sy in (-1, 1)]
    cols = collision_hulls("SM_Haunt_Manor", [[(x * 0.97, y * 0.97, zz) for x, y, zz in body_pts], roof_pts, tur_pts,
                                              porch_pts])
    return [m.finish()] + cols


# ---- crypt ---------------------------------------------------------------------------------------------------------
def build_crypt():
    m = Mesh("SM_Haunt_Crypt", ["Stone", "Roof", "Door", "Dark", "Moss"], seed=111)
    r = m.rnd
    P = CRYPT_PLINTH
    jbox(m, (0, 0, P / 2), (4.1, 3.8, P), "Roof", jit=0.03)                 # plinth step
    bx0, bx1, hw, hb = -1.9, 0.9, 1.45, 2.7                                  # body back, front, half width, wall top
    jbox(m, ((bx0 + bx1) / 2, 0, P + hb / 2), (bx1 - bx0, 2 * hw, hb), "Stone", jit=0.04)
    jbox(m, ((bx0 + bx1) / 2, 0, P + 0.15), (bx1 - bx0 + 0.16, 2 * hw + 0.16, 0.3), "Roof", jit=0.02)   # base course
    for x in (bx0, bx1):                                                     # corner pilasters
        for y in (-hw, hw):
            jbox(m, (x, y, P + hb / 2), (0.36, 0.36, hb), "Stone", jit=0.02)
    jbox(m, ((bx0 + bx1) / 2 + 0.45, 0, P + hb + 0.1), (bx1 - bx0 + 1.3, 2 * hw + 0.36, 0.24), "Roof", jit=0.02)  # cornice
    # pediment roof, ridge along X, overhanging the portico to x = 2.0
    rx0, rx1, rh, rw = bx0 - 0.2, 2.05, 1.05, hw + 0.3
    zr = P + hb + 0.22
    for side in (-1, 1):
        a, b = Vector((0, side * rw, zr)), Vector((0, 0, zr + rh))
        nrm = Vector((0, side * rh, rw)).normalized()
        obox(m, (Vector(((rx0 + rx1) / 2, 0, 0)) + (a + b) / 2 + nrm * 0.1), (1, 0, 0), (b - a).normalized(),
             (rx1 - rx0, (b - a).length + 0.12, 0.2), "Roof")
        # moss creeping down the slope from the ridge and over the eave
        for k in range(3):
            t = r.uniform(0.2, 0.85)
            pos = a.lerp(b, t) + nrm * 0.2
            hull(m, blob(r, (r.uniform(rx0 + 0.4, rx1 - 0.4), pos.y, pos.z - 0.03), (r.uniform(0.4, 0.6), 0.34, 0.09),
                         n=14, rough=0.06), "Moss")
    prism_x(m, [(-rw + 0.1, zr), (rw - 0.1, zr), (0, zr + rh - 0.08)], rx0 + 0.05, rx1 - 0.1, "Stone")
    # round dark vent in the pediment with an iron cross over it, and a stone cross on the apex
    em = [(0.24 * math.cos(math.radians(a)), zr + 0.4 + 0.24 * math.sin(math.radians(a))) for a in range(0, 360, 45)]
    prism_x(m, em, rx1 - 0.14, rx1 - 0.06, "Dark")
    box(m, rx1 - 0.08, rx1 - 0.02, -0.03, 0.03, zr + 0.17, zr + 0.63, "Door")
    box(m, rx1 - 0.08, rx1 - 0.02, -0.21, 0.21, zr + 0.44, zr + 0.5, "Door")
    cx = rx1 - 0.25
    jbox(m, (cx, 0, zr + rh + 0.1), (0.26, 0.3, 0.3), "Stone", jit=0.01)
    box(m, cx - 0.08, cx + 0.08, -0.08, 0.08, zr + rh + 0.2, zr + rh + 0.95, "Stone")
    box(m, cx - 0.08, cx + 0.08, -0.3, 0.3, zr + rh + 0.58, zr + rh + 0.74, "Stone")
    # stone urns on the front corners of the plinth, beside the steps
    for y in (-1.7, 1.7):
        with xf(m, loc=(1.75, y, P)):
            lathe(m, 6, [(0.12, 0.0, "Roof"), (0.07, 0.12, "Stone"), (0.2, 0.3, "Stone"), (0.14, 0.5, "Stone"),
                         (0.18, 0.56, "Stone")], turn=30)
    # portico: two fat columns with square bases and capitals
    for y in (-1.05, 1.05):
        with xf(m, loc=(1.6, y, 0.0)):
            jbox(m, (0, 0, P + 0.1), (0.56, 0.56, 0.2), "Roof", jit=0.01)
            lathe(m, 8, [(0.24, P + 0.2, "Stone"), (0.21, zr - 0.3, "Stone"), (0.25, zr - 0.22, "Stone")], turn=22.5)
            jbox(m, (0, 0, zr - 0.1), (0.6, 0.6, 0.2), "Roof", jit=0.01)
    # door: dark doorway with an iron door swung open
    fx = bx1
    box(m, fx - 0.05, fx + 0.14, -0.8, 0.8, P, 2.05, "Roof")              # frame
    prism_x(m, [(-0.8, 2.04), (0.8, 2.04), (0.0, 2.5)], fx - 0.05, fx + 0.14, "Roof")
    box(m, fx - 0.02, fx + 0.16, -0.55, 0.55, P, 1.95, "Dark")
    prism_x(m, [(-0.55, 1.94), (0.55, 1.94), (0.0, 2.28)], fx - 0.02, fx + 0.16, "Dark")
    with xf(m, loc=(fx + 0.14, -0.55, 0), yaw=-62):                         # the door, hinged at -Y, open outward
        box(m, 0.0, 0.08, 0.0, 1.06, P + 0.02, 1.92, "Door")
        for zz in (P + 0.4, P + 1.4):
            box(m, 0.06, 0.12, 0.05, 1.0, zz, zz + 0.1, "Door")
        for yy in (0.25, 0.53, 0.81):
            box(m, 0.06, 0.1, yy - 0.03, yy + 0.03, P + 0.1, 1.85, "Door")
        box(m, 0.08, 0.16, 0.85, 0.95, 1.0, 1.1, "Door")
    # back: a barred round window
    with xf(m, yaw=180):
        bw = [(0.3 * math.cos(math.radians(a)), P + 1.7 + 0.3 * math.sin(math.radians(a))) for a in range(0, 360, 45)]
        prism_x(m, [(y * 1.35, P + 1.7 + (z - P - 1.7) * 1.35) for y, z in bw], -bx0 - 0.05, -bx0 + 0.06, "Roof")
        prism_x(m, bw, -bx0 - 0.02, -bx0 + 0.09, "Dark")
        for yy in (-0.12, 0.0, 0.12):
            box(m, -bx0 + 0.06, -bx0 + 0.11, yy - 0.025, yy + 0.025, P + 1.4, P + 2.0, "Door")
    # moss at the foot
    for x, y, zz, s in ((-0.5, -1.55, P + 0.2, 0.7), (0.4, 1.55, P + 0.2, 0.55), (1.9, -1.7, P - 0.04, 0.5),
                        (-1.95, 0.7, P + 0.1, 0.6), (1.2, 1.75, P - 0.04, 0.4)):
        hull(m, blob(r, (x, y, zz), (s * 0.6, s * 0.4, s * 0.3), n=9, rough=0.2), "Moss")
    body = [(x, y, zz) for x in (bx0, bx1 + 0.1) for y in (-hw, hw) for zz in (0, P + hb)] + \
           [(x, y, zz) for x in (-1.95, 1.95) for y in (-1.85, 1.85) for zz in (0.0, P)]
    roof = [(x, y, zr - 0.25) for x in (rx0, rx1) for y in (-rw, rw)] + [(x, 0, zr + rh) for x in (rx0, rx1)] + \
           [(1.6, y, P) for y in (-1.3, 1.3)]
    return [m.finish()] + collision_hulls("SM_Haunt_Crypt", [body, roof])


# ---- twisted tree --------------------------------------------------------------------------------------------------
def build_tree():
    m = Mesh("SM_Haunt_Tree_Twisted", ["Bark", "Knot", "Rope", "Tyre"], seed=121)
    r = m.rnd
    trunk = [(0, 0, -0.02), (0.06, -0.04, 0.8), (-0.04, 0.1, 1.8), (0.16, 0.05, 2.7), (0.05, -0.2, 3.5), (-0.22, -0.12, 4.3)]
    rad = [0.7, 0.55, 0.47, 0.36, 0.25, 0.14]
    limb(m, trunk, rad, "Bark", n=7)
    # knot face on the front of the trunk: hollow eyes and an O mouth, heavy brows
    surf = front_surface(BVHTree.FromBMesh(m.bm), 3.0)
    zf = 1.55
    eye = [(0.14 * math.cos(math.radians(a)), 0.17 * math.sin(math.radians(a))) for a in range(0, 360, 40)]
    for sy in (-1, 1):
        decal_x(m, densify([(sy * 0.23 + u, zf + 0.14 + v - sy * 0.3 * u) for u, v in eye], 0.05), surf, "Knot",
                depth=0.1, proud=0.015)
        p0 = Vector((surf(sy * 0.23, zf + 0.36) + 0.02, sy * 0.23, zf + 0.36))
        obox(m, p0, (0, -sy * 0.35, 1.0), (0, 1, 0.0), (0.12, 0.34, 0.14), "Bark")
        obox(m, p0, (0.0, 1, -sy * 0.3), (1, 0, 0), (0.32, 0.18, 0.12), "Bark")
    mouth = [(0.16 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a))) for a in range(0, 360, 40)]
    decal_x(m, densify([(u, zf - 0.3 + v) for u, v in mouth], 0.05), surf, "Knot", depth=0.1, proud=0.015)
    # roots
    for k in range(5):
        a = math.radians(72 * k + 15 + r.uniform(-12, 12))
        d = Vector((math.cos(a), math.sin(a), 0))
        limb(m, [d * 0.35 + Vector((0, 0, 0.7)), d * 0.85 + Vector((0, 0, 0.16)), d * 1.35 + Vector((0, 0, 0.05))],
             [0.3, 0.16, 0.05], "Bark", n=5)

    def claw(base, out, length, rise, rad0):
        """A bough that bends up then hooks over at the end into two or three grasping fingers."""
        side = Vector((-out.y, out.x, 0))
        elbow = base + out * length * 0.5 + Vector((0, 0, rise * 0.7))
        knee = elbow + out * length * 0.4 + Vector((0, 0, rise * 0.4)) + side * r.uniform(-0.3, 0.3)
        limb(m, [base, elbow, knee], [rad0, rad0 * 0.65, rad0 * 0.45], "Bark", n=5)
        for f in range(3):
            s = (f - 1) * 0.35
            tip1 = knee + out * 0.35 + side * s + Vector((0, 0, 0.25))
            tip2 = tip1 + out * 0.3 + side * s * 0.5 + Vector((0, 0, -0.18))
            limb(m, [knee, tip1, tip2], [rad0 * 0.4, rad0 * 0.25, rad0 * 0.08], "Bark", n=4)
    boughs = [(3.7, 200, 1.6, 1.0, 0.2), (3.0, 320, 1.7, 0.8, 0.2), (2.6, 40, 1.4, 1.1, 0.17),
              (4.2, 120, 1.2, 1.2, 0.13), (3.4, 260, 1.0, 1.3, 0.13)]
    for zz, ang, length, rise, rr in boughs:
        a = math.radians(ang)
        out = Vector((math.cos(a), math.sin(a), 0.0))
        base = Vector(trunk[2]).lerp(Vector(trunk[4]), (zz - 1.9) / 1.7)
        claw(base, out, length, rise, rr)
    # the long swing bough over +Y
    b0 = Vector((0.12, 0.25, 2.6))
    bough = [b0, b0 + Vector((0.0, 0.8, 0.45)), b0 + Vector((-0.05, 1.6, 0.6)), b0 + Vector((-0.1, 2.2, 0.45)),
             b0 + Vector((-0.1, 2.55, 0.65))]
    limb(m, bough, [0.26, 0.19, 0.14, 0.1, 0.05], "Bark", n=6)
    hang = b0 + Vector((-0.04, 1.75, 0.56))
    tyre_c = Vector((hang.x, hang.y, 1.0))
    beam(m, hang + Vector((0, 0, 0.05)), tyre_c + Vector((0, 0, 0.36)), 0.03, "Rope", n=4)
    torus(m, tyre_c, 0.3, 0.11, 10, 5, "Tyre", axis="y")
    ring = [(0.5 * math.cos(math.radians(a)), 0.5 * math.sin(math.radians(a)), 0.0) for a in range(0, 360, 45)] + \
           [(0.35 * math.cos(math.radians(a)), 0.35 * math.sin(math.radians(a)), 3.0) for a in range(0, 360, 45)]
    return [m.finish()] + collision_hulls("SM_Haunt_Tree_Twisted", [ring])


# ---- pumpkins ------------------------------------------------------------------------------------------------------
def build_jack():
    m = Mesh("SM_Haunt_JackOLantern", ["Skin", "Stalk", "Glow"], seed=131)
    pumpkin(m, (0, 0, 0), 0.3, 0.46, ribs=8, face=True)
    pts = [(0.28 * math.cos(math.radians(a)), 0.28 * math.sin(math.radians(a)), zz) for a in range(0, 360, 45)
           for zz in (0.0, 0.42)]
    return [m.finish()] + collision_hulls("SM_Haunt_JackOLantern", [pts])


def build_pile():
    m = Mesh("SM_Haunt_PumpkinPile", ["Skin", "Stalk", "Glow", "Straw"], seed=141)
    r = m.rnd
    # straw heap: a low lumpy mound with tufts
    hull(m, blob(r, (0, 0, 0.0), (0.95, 0.72, 0.34), n=18, rough=0.1, zmin=0.0), "Straw")
    for k in range(9):                 # chunky straw wisps fanning out of the heap's edge
        a = math.radians(k * 40 + r.uniform(-12, 12))
        ca, sa = math.cos(a), math.sin(a)
        c = (0.78 * ca, 0.56 * sa, 0.0)
        tang = (-sa * 0.09, ca * 0.09)
        for j in (-1, 1):
            tip = (c[0] + ca * 0.2 + j * tang[0] * 1.4, c[1] + sa * 0.17 + j * tang[1] * 1.4, 0.24 + r.uniform(0, 0.1))
            hull(m, [(c[0] + tang[0], c[1] + tang[1], 0.0), (c[0] - tang[0], c[1] - tang[1], 0.0),
                     (c[0] - ca * 0.14, c[1] - sa * 0.14, 0.2), tip], "Straw")
    pumpkin(m, (-0.2, -0.05, 0.14), 0.42, 0.55, ribs=6, yaw=20)
    pumpkin(m, (0.42, 0.3, 0.1), 0.3, 0.4, ribs=6, yaw=-40, tilt=(6, 0))
    pumpkin(m, (0.35, -0.42, 0.05), 0.27, 0.44, ribs=7, face=True, yaw=-25)
    pumpkin(m, (-0.65, 0.42, 0.03), 0.24, 0.3, ribs=5, yaw=70, tilt=(-8, 5))
    pumpkin(m, (-0.1, 0.1, 0.62), 0.22, 0.32, ribs=5, face=False, yaw=100, tilt=(4, -6))
    pumpkin(m, (-0.72, -0.4, 0.0), 0.2, 0.28, ribs=5, yaw=10)
    pts = blob(r, (0, 0, 0.0), (0.95, 0.75, 0.9), n=16, rough=0.0, zmin=0.0)
    return [m.finish()] + collision_hulls("SM_Haunt_PumpkinPile", [pts])


# ---- cauldron ------------------------------------------------------------------------------------------------------
def build_cauldron():
    m = Mesh("SM_Haunt_Cauldron", ["Iron", "Brew", "Log", "Fire"], seed=151)
    r = m.rnd
    zb = 0.36
    # pot: outer wall, rolled lip, inner wall down to the brew
    lathe(m, 10, [(0.16, zb, "Iron"), (0.42, zb + 0.1, "Iron"), (0.54, zb + 0.3, "Iron"), (0.5, zb + 0.5, "Iron"),
                  (0.42, zb + 0.6, "Iron"), (0.5, zb + 0.64, "Iron"), (0.48, zb + 0.7, "Iron"), (0.4, zb + 0.68, "Iron"),
                  (0.38, zb + 0.56, "Brew")])
    # bubbles on the brew and one rising
    for x, y, s in ((0.1, -0.12, 0.07), (-0.14, 0.05, 0.09), (0.02, 0.18, 0.05), (-0.05, -0.2, 0.05)):
        with xf(m, loc=(x, y, 0.0)):
            lathe(m, 6, [(s, zb + 0.55, "Brew"), (s * 0.8, zb + 0.55 + s * 0.6, "Brew"), (0.0, zb + 0.55 + s, "Brew")],
                  turn=r.uniform(0, 60))
    hull(m, blob(r, (0.05, -0.02, zb + 0.85), (0.06, 0.06, 0.06), n=8, rough=0.05), "Brew")
    # a drip over the lip on the front
    limb(m, [(0.47, 0.1, zb + 0.7), (0.53, 0.12, zb + 0.6), (0.555, 0.13, zb + 0.42), (0.55, 0.13, zb + 0.34)],
         [0.06, 0.05, 0.045, 0.03], "Brew", n=5)
    # handles
    for s in (-1, 1):
        torus(m, (0, s * 0.5, zb + 0.6), 0.1, 0.025, 6, 4, "Iron", axis="y")
    # legs
    for k in range(3):
        a = math.radians(120 * k + 90)
        limb(m, [(0.34 * math.cos(a), 0.34 * math.sin(a), zb + 0.12), (0.44 * math.cos(a), 0.44 * math.sin(a), 0.08),
                 (0.47 * math.cos(a), 0.47 * math.sin(a), 0.0)], [0.06, 0.05, 0.07], "Iron", n=5)
    # logs in a star and flames between them
    for k in range(4):
        a = math.radians(45 * k + 20 + r.uniform(-8, 8))
        d = Vector((math.cos(a), math.sin(a), 0))
        beam(m, -d * 0.5 + Vector((0, 0, 0.08)), d * 0.5 + Vector((0, 0, 0.1 + 0.02 * k)), 0.075, "Log", n=6)
    for x, y, h in ((0.0, 0.0, 0.34), (0.2, 0.14, 0.3), (-0.19, 0.12, 0.28), (0.08, -0.22, 0.3), (-0.16, -0.16, 0.26),
                    (0.25, -0.06, 0.24)):
        flame(m, (x, y, 0.06), h, 0.09, "Fire", lean=(r.uniform(-0.04, 0.04), r.uniform(-0.04, 0.04)))
    pts = [(0.5 * math.cos(math.radians(a)), 0.5 * math.sin(math.radians(a)), zz) for a in range(0, 360, 36)
           for zz in (0.0, zb + 0.68)]
    return [m.finish()] + collision_hulls("SM_Haunt_Cauldron", [pts])


# ---- coffin --------------------------------------------------------------------------------------------------------
LID_SLIDE = 0.36             # TUNE how far the coffin lid is slid aside (+Y), m
COFFIN = [(-0.2, 0.0), (0.2, 0.0), (0.36, 1.42), (0.24, 2.0), (-0.24, 2.0), (-0.36, 1.42)]


def build_coffin():
    m = Mesh("SM_Haunt_Coffin", ["Wood", "Trim", "Inside"], seed=161)
    xb, xfr = -0.2, 0.18
    inner = [(y * 0.78, 0.1 + z * 0.9) for y, z in COFFIN]
    with xf(m, ry=-3.0):
        A = add_ring(m, [(xb, y, z) for y, z in COFFIN])
        B = add_ring(m, [(xfr, y, z) for y, z in COFFIN])
        C = add_ring(m, [(xfr, y, z) for y, z in inner])
        D = add_ring(m, [(xb + 0.08, y, z) for y, z in inner])
        cap(m, A, "Wood", up=False)
        bridge(m, A, B, "Wood")
        bridge(m, B, C, "Wood")
        bridge(m, C, D, "Inside")
        cap(m, D, "Inside")
        # chunky foot skirt and head moulding so the box reads as a coffin from behind too
        prism_x(m, [(-0.25, 0.0), (0.25, 0.0), (0.245, 0.12), (-0.245, 0.12)], xb - 0.035, xfr + 0.03, "Wood")
        prism_x(m, [(-0.235, 0.12), (0.235, 0.12), (0.22, 0.16), (-0.22, 0.16)], xb - 0.02, xfr + 0.015, "Trim")
        prism_x(m, [(-0.275, 1.9), (0.275, 1.9), (0.285, 2.0), (0.27, 2.06), (-0.27, 2.06), (-0.285, 2.0)],
                xb - 0.035, xfr + 0.03, "Wood")
        box(m, xb - 0.02, xb + 0.01, -0.37, 0.37, 1.38, 1.46, "Trim")         # shoulder band (open at the front)
        for s in (-1, 1):
            box(m, xb - 0.02, xfr + 0.015, min(s * 0.34, s * 0.38), max(s * 0.34, s * 0.38), 1.38, 1.46, "Trim")
        # brass bar handles on both sides, each on two mounts
        for s in (-1, 1):
            for zz in (0.55, 1.05):
                side = 0.2 + 0.16 * zz / 1.42
                y = s * (side + 0.06)
                box(m, -0.14, 0.12, y - 0.025, y + 0.025, zz - 0.035, zz + 0.035, "Trim")
                for xm in (-0.11, 0.09):
                    box(m, xm - 0.025, xm + 0.025, min(s * (side - 0.02), y), max(s * (side - 0.02), y),
                        zz - 0.025, zz + 0.025, "Trim")
        # pillow
        hull(m, blob(m.rnd, (xb + 0.12, 0.0, 1.78), (0.06, 0.15, 0.08), n=10, rough=0.1), "Inside")
    # the lid, slid to +Y and leaning on the front
    with xf(m, loc=(xfr + 0.05, LID_SLIDE, 0.0), rx=12.0, ry=-6.0):
        prism_x(m, COFFIN, 0.0, 0.07, "Wood")
        box(m, 0.06, 0.1, -0.05, 0.05, 0.5, 1.75, "Trim")
        box(m, 0.06, 0.1, -0.22, 0.22, 1.35, 1.45, "Trim")
    pts = [(xb, y, z) for y, z in COFFIN] + [(xfr + 0.12, y + LID_SLIDE, z) for y, z in COFFIN]
    pts = [(x, y * 0.95, z * 0.98) for x, y, z in pts]
    return [m.finish()] + collision_hulls("SM_Haunt_Coffin", [pts])


# ---- crumbling wall and crooked fence ------------------------------------------------------------------------------
def build_wall():
    m = Mesh("SM_Haunt_Wall_Crumbling", ["Stone", "Moss"], seed=171)
    r = m.rnd
    L, H, T = WALL_LEN / 2, WALL_H, WALL_T / 2
    top = [(-L, H), (-1.55, H + 0.03), (-1.2, 0.93), (-0.95, 0.68), (-0.6, 0.5), (-0.25, 0.58), (0.05, 0.8),
           (0.45, 0.95), (0.9, 0.9), (1.3, H + 0.02), (L, H)]
    prof = [(-L, 0.0)] + top + [(L, 0.0)]
    # body: two outlines, the back one wobbled, bridged
    def ring(y, wob):
        return add_ring(m, [(x + (r.uniform(-wob, wob) if abs(abs(x) - L) > 0.01 else 0.0), y + r.uniform(-wob, wob) * 0.5,
                             z + (r.uniform(-wob, wob) if 0 < z < H - 0.01 else 0.0)) for x, z in prof])
    a, b = ring(-T * 0.92, 0.03), ring(T * 0.92, 0.03)
    bridge(m, a, b, "Stone")
    cap(m, a, "Stone", fill=True)
    cap(m, b, "Stone", fill=True)
    # proud stones on both faces, rows offset like coursed rubble
    def top_at(x):
        for (x0, z0), (x1, z1) in zip(top, top[1:]):
            if x0 <= x <= x1:
                return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
        return H
    for side in (-1, 1):
        for row, zz in enumerate((0.16, 0.45, 0.76)):
            x = -L + (0.25 if row % 2 else 0.05)
            while x < L - 0.1:
                w = r.uniform(0.42, 0.68)
                xc = min(x + w / 2, L - w / 2)
                if zz + 0.14 < top_at(xc) - 0.04:
                    jbox(m, (xc, side * (T * 0.92 + 0.03), zz), (w - 0.06, 0.1, r.uniform(0.22, 0.28)), "Stone", jit=0.02)
                x += w
    # fallen stones at the foot, moss on the broken top and down the faces
    for x, y, s in ((-0.7, 0.55, 0.26), (-0.35, 0.62, 0.2), (0.2, -0.55, 0.22), (-0.55, -0.5, 0.18)):
        jbox(m, (x, y, s * 0.4), (s, s * 0.8, s * 0.75), "Stone", jit=0.03)
    for x, s in ((-0.8, 0.5), (-0.3, 0.45), (0.25, 0.4), (1.1, 0.35), (-1.7, 0.3)):
        zt = top_at(x)
        hull(m, blob(r, (x, r.uniform(-0.05, 0.05), zt - 0.03), (s * 0.6, T + 0.05, 0.13), n=14, rough=0.06), "Moss")
    hull(m, blob(r, (0.4, -T - 0.02, 0.15), (0.4, 0.06, 0.18), n=8, rough=0.15), "Moss")
    return [m.finish(), collision_box("SM_Haunt_Wall_Crumbling", (WALL_LEN, WALL_T - 0.04, H), (0, 0, H / 2))]


def build_fence():
    m = Mesh("SM_Haunt_Fence_Crooked", ["Picket", "Rail"], seed=181)
    r = m.rnd
    L = FENCE_LEN / 2
    for x in (-L + 0.06, L - 0.06):                                  # posts at the joints (half on each module)
        jbox(m, (x, 0, (FENCE_H + 0.1) / 2), (0.12, 0.14, FENCE_H + 0.1), "Rail", jit=0.01)
        hull(m, [(x - 0.06, -0.07, FENCE_H + 0.1), (x + 0.06, -0.07, FENCE_H + 0.1), (x - 0.06, 0.07, FENCE_H + 0.1),
                 (x + 0.06, 0.07, FENCE_H + 0.1), (x, 0, FENCE_H + 0.22)], "Rail")
    for zz, dz in ((0.32, 0.04), (0.85, -0.06)):
        a, b = Vector((-L, -0.1, zz - dz)), Vector((L, -0.1, zz + dz))
        obox(m, (a + b) / 2, (b - a).normalized(), (0, 1, 0), ((b - a).length, 0.05, 0.1), "Rail")
    n = 6
    for i in range(n):
        x = -L + 0.22 + i * (2 * L - 0.44) / (n - 1) + r.uniform(-0.03, 0.03)
        h = FENCE_H * r.uniform(0.82, 1.02)
        lean = r.uniform(-9, 9)
        with xf(m, loc=(x, -0.16, 0.0), ry=lean):
            prism_y(m, [(-0.08, 0.0), (0.08, 0.0), (0.08, h - 0.12), (0.0, h), (-0.08, h - 0.12)], -0.025, 0.025, "Picket")
    return [m.finish(), collision_box("SM_Haunt_Fence_Crooked", (FENCE_LEN, 0.24, FENCE_H), (0, -0.05, FENCE_H / 2))]


# ---- bat and ghost -------------------------------------------------------------------------------------------------
def build_bat():
    m = Mesh("SM_Haunt_Bat", ["Body", "Wing", "Eye"], seed=191)
    r = m.rnd
    hull(m, blob(r, (-0.02, 0, -0.01), (0.09, 0.065, 0.07), n=12, rough=0.08), "Body")      # body
    hull(m, blob(r, (0.08, 0, 0.03), (0.055, 0.055, 0.05), n=10, rough=0.05), "Body")       # head
    for s in (-1, 1):
        hull(m, [(0.07, s * 0.02, 0.06), (0.1, s * 0.045, 0.06), (0.07, s * 0.05, 0.065), (0.08, s * 0.05, 0.14)], "Body")
        box(m, 0.12, 0.135, s * 0.02 - 0.012, s * 0.02 + 0.012, 0.035, 0.055, "Eye")
        # wing: scalloped outline in x-y, lifted in a V
        out = [(0.03, 0.04), (0.08, 0.14), (0.06, 0.26), (0.01, 0.32), (-0.08, 0.27), (-0.06, 0.2), (-0.11, 0.16),
               (-0.08, 0.1), (-0.11, 0.05)]
        with xf(m, rx=s * -14):
            a = add_ring(m, [(x, s * y, 0.008) for x, y in out])
            b = add_ring(m, [(x, s * y, -0.008) for x, y in out])
            bridge(m, a, b, "Wing")
            cap(m, a, "Wing", fill=True)
            cap(m, b, "Wing", fill=True)
            for (x0, y0), (x1, y1) in (((0.03, 0.04), (0.06, 0.26)), ((0.02, 0.06), (-0.08, 0.27)), ((0.0, 0.05), (-0.11, 0.16))):
                beam(m, (x0, s * y0, 0.0), (x1, s * y1, 0.0), 0.012, "Body", n=4)
    hull(m, [(-0.08, -0.03, -0.05), (-0.08, 0.03, -0.05), (-0.06, 0.0, -0.02), (-0.13, 0.0, -0.1)], "Body")   # feet
    return [m.finish()]


def build_ghost():
    m = Mesh("SM_Haunt_Ghost", ["Sheet", "Eye"], seed=201)
    n = 15                             # 3 verts per hem lobe
    z0 = -0.6
    prof = [(0.0, 1.21, (0.04, 0)), (0.17, 1.185, (0.04, 0)), (0.28, 1.12, (0.03, 0)), (0.35, 1.0, (0.01, 0)),
            (0.37, 0.85, (0.0, 0)), (0.37, 0.66, (-0.02, 0)), (0.4, 0.45, (-0.06, 0)), (0.44, 0.24, (-0.11, 0)),
            (0.47, 0.08, (-0.16, 0))]
    loops = []
    for i, (rr, zz, (dx, dy)) in enumerate(prof):
        if rr == 0:
            loops.append([m.bm.verts.new((dx, dy, zz + z0))])
            continue
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n
            wave = 0.0
            if i == len(prof) - 1:
                wave = 0.09 * math.cos(5 * a + 0.4)
            pts.append((dx + rr * math.cos(a), dy + rr * math.sin(a), zz + z0 + wave))
        loops.append(add_ring(m, pts))
    for k in range(n):
        m.face((loops[0][0], loops[1][k], loops[1][(k + 1) % n]), "Sheet")
    for a, b in zip(loops[1:], loops[2:]):
        bridge(m, a, b, "Sheet")
    # hem: inside of the sheet, a hollow cone up to z0 + 0.5
    hem = loops[-1]
    inner = add_ring(m, [((v.co.x + 0.13) * 0.88 - 0.13, v.co.y * 0.88, v.co.z + 0.03) for v in hem])
    bridge(m, hem, inner, "Sheet")
    apex = m.bm.verts.new((-0.1, 0, z0 + 0.55))
    for k in range(n):
        m.face((inner[k], inner[(k + 1) % n], apex), "Eye")
    # little arms
    for s in (-1, 1):
        limb(m, [(0.0, s * 0.31, z0 + 0.62), (0.1, s * 0.45, z0 + 0.52), (0.2, s * 0.48, z0 + 0.42)],
             [0.1, 0.07, 0.035], "Sheet", n=5)

    def surf(y, z):
        zz = z - z0
        rr = 0.36 if zz > 0.7 else 0.36 + (0.7 - zz) * 0.1
        return math.sqrt(max(rr * rr - y * y, 0.01)) + 0.01
    for s in (-1, 1):
        eye = [(s * 0.11 + 0.055 * math.cos(math.radians(a)), z0 + 0.92 + 0.085 * math.sin(math.radians(a)))
               for a in range(0, 360, 45)]
        decal_x(m, eye, surf, "Eye", depth=0.05, proud=0.008)
    mouth = [(0.045 * math.cos(math.radians(a)), z0 + 0.74 + 0.06 * math.sin(math.radians(a))) for a in range(0, 360, 45)]
    decal_x(m, mouth, surf, "Eye", depth=0.05, proud=0.008)
    return [m.finish()]


# ---- candelabra ----------------------------------------------------------------------------------------------------
def build_candelabra():
    m = Mesh("SM_Haunt_Candelabra", ["Metal", "Candle", "Flame"], seed=211)
    r = m.rnd
    lathe(m, 6, [(0.17, 0.0, "Metal"), (0.17, 0.05, "Metal"), (0.12, 0.1, "Metal"), (0.05, 0.2, "Metal"),
                 (0.05, 0.42, "Metal"), (0.09, 0.47, "Metal"), (0.05, 0.53, "Metal"), (0.045, 0.85, "Metal"),
                 (0.08, 0.9, "Metal"), (0.045, 0.95, "Metal"), (0.045, 1.05, "Metal"), (0.07, 1.1, "Metal")], turn=30)
    for k in range(3):                                                 # three feet
        a = math.radians(120 * k)
        limb(m, [(0.1 * math.cos(a), 0.1 * math.sin(a), 0.1), (0.22 * math.cos(a), 0.22 * math.sin(a), 0.06),
                 (0.27 * math.cos(a), 0.27 * math.sin(a), 0.035)], [0.05, 0.04, 0.035], "Metal", n=5)
    tops = [(0.0, 0.0, 1.32)]
    for s in (-1, 1):
        limb(m, [(0, 0, 1.08), (0.0, s * 0.18, 1.02), (0.0, s * 0.27, 1.12), (0.0, s * 0.28, 1.18)],
             [0.035, 0.03, 0.03, 0.03], "Metal", n=5)
        tops.append((0.0, s * 0.28, 1.18))
    beam(m, (0, 0, 1.08), (0, 0, 1.32), 0.035, "Metal", n=6)
    for i, (x, y, z) in enumerate(tops):
        h = (0.24, 0.2, 0.16)[i] + r.uniform(-0.02, 0.02)
        z1 = z + 0.045
        with xf(m, loc=(x, y, 0.0)):
            lathe(m, 6, [(0.03, z - 0.02, "Metal"), (0.09, z + 0.02, "Metal"), (0.09, z + 0.045, "Metal")], turn=30)
            lathe(m, 6, [(0.05, z1, "Candle"), (0.05, z1 + h, "Candle"), (0.03, z1 + h + 0.015, "Candle")],
                  turn=r.uniform(0, 60))
        for d in range(2):                                             # wax drips
            a = math.radians(r.uniform(0, 360))
            dx, dy = 0.05 * math.cos(a), 0.05 * math.sin(a)
            dl = r.uniform(0.05, 0.12)
            limb(m, [(x + dx, y + dy, z1 + h - 0.005), (x + dx * 1.15, y + dy * 1.15, z1 + h - dl * 0.6),
                     (x + dx * 1.1, y + dy * 1.1, z1 + h - dl)], [0.022, 0.02, 0.016], "Candle", n=4)
        beam(m, (x, y, z1 + h), (x, y, z1 + h + 0.03), 0.008, "Metal", n=4)
        flame(m, (x, y, z1 + h + 0.015), 0.15, 0.04, "Flame", lean=(r.uniform(-0.02, 0.02), r.uniform(-0.02, 0.02)))
    pts = [(0.2 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a)), 0.0) for a in range(0, 360, 60)] + \
          [(0.0, s * 0.3, 1.4) for s in (-1, 1)] + [(0.05, 0.0, 1.55), (-0.05, 0.0, 1.55)]
    return [m.finish()] + collision_hulls("SM_Haunt_Candelabra", [pts])


# ---- swamp pool ----------------------------------------------------------------------------------------------------
def build_pool():
    m = Mesh("SM_Haunt_SwampPool", ["Water", "Rim", "Moss", "Bubble"], seed=221)
    r = m.rnd
    n = 18
    wob = [1 + r.uniform(-0.08, 0.08) for _ in range(n)]

    def ring(scale, z, jz=0.0):
        return [(POOL_RX * scale * wob[i] * math.cos(2 * math.pi * i / n),
                 POOL_RY * scale * wob[i] * math.sin(2 * math.pi * i / n), z + (r.uniform(-jz, jz) if jz else 0.0))
                for i in range(n)]
    low, crest, out, under = (add_ring(m, ring(0.94, -0.2)), add_ring(m, ring(1.03, 0.14, 0.03)),
                              add_ring(m, ring(1.15, 0.02)), add_ring(m, ring(1.12, -0.12)))
    bridge(m, low, crest, "Rim")
    bridge(m, crest, out, "Rim")
    bridge(m, out, under, "Rim")
    bridge(m, under, low, "Rim")
    m.one_sided(ring(0.99, 0.0), "Water", (0, 0, 1))
    # lily pads with a notch
    for x, y, s in ((0.6, 0.3, 0.26), (-0.9, -0.4, 0.22), (-0.2, 0.75, 0.18), (1.1, -0.55, 0.2), (0.1, -0.6, 0.15)):
        a0 = r.uniform(0, 360)
        pts = [(x, y)] + [(x + s * math.cos(math.radians(a0 + 25 + a)), y + s * math.sin(math.radians(a0 + 25 + a)))
                          for a in range(0, 320, 40)]
        bot = add_ring(m, [(px, py, 0.005) for px, py in pts])
        top = add_ring(m, [(px, py, 0.035) for px, py in pts])
        bridge(m, bot, top, "Moss")
        cap(m, bot, "Moss", up=False, fill=True)
        cap(m, top, "Moss", fill=True)
    # bubbles
    for x, y, s in ((-0.3, -0.1, 0.08), (-0.15, 0.05, 0.05), (0.9, 0.4, 0.06), (-1.2, 0.3, 0.07), (0.3, -0.25, 0.04)):
        with xf(m, loc=(x, y, 0.0)):
            lathe(m, 6, [(s, -0.01, "Bubble"), (s * 0.85, s * 0.5, "Bubble"), (0.0, s * 0.9, "Bubble")],
                  turn=r.uniform(0, 60))
    # reed clumps and moss on the lip
    for k in range(6):
        i = int(k * n / 6 + r.uniform(0, 2)) % n
        a = 2 * math.pi * i / n
        cx, cy = POOL_RX * 1.02 * wob[i] * math.cos(a), POOL_RY * 1.02 * wob[i] * math.sin(a)
        hull(m, blob(r, (cx, cy, 0.1), (0.32, 0.24, 0.12), n=9, rough=0.2), "Moss")
        if k % 2 == 0:
            for j in range(4):
                bx, by = cx + r.uniform(-0.15, 0.15), cy + r.uniform(-0.12, 0.12)
                h = r.uniform(0.55, 0.95)
                tip = (bx + r.uniform(-0.12, 0.12), by + r.uniform(-0.12, 0.12), h)
                hull(m, [(bx - 0.03, by, 0.05), (bx + 0.03, by, 0.05), (bx, by + 0.02, 0.05), tip], "Moss")
                if j < 2:
                    tx_, ty_ = bx + (tip[0] - bx) * 0.75, by + (tip[1] - by) * 0.75
                    beam(m, (tx_, ty_, h * 0.68), (tx_ + (tip[0] - bx) * 0.12, ty_ + (tip[1] - by) * 0.12, h * 0.85),
                         0.05, "Rim", n=5)
    floor = [(x * 0.96, y * 0.96, z) for x, y, _ in ring(1.0, 0.0) for z in (POOL_FLOOR - 0.2, POOL_FLOOR)]
    return [m.finish(triangulate=True)] + collision_hulls("SM_Haunt_SwampPool", [floor])


# ---- lamppost ------------------------------------------------------------------------------------------------------
def build_lamppost():
    m = Mesh("SM_Haunt_Lamppost_Crooked", ["Iron", "Glass"], seed=231)
    lathe(m, 8, [(0.24, 0.0, "Iron"), (0.24, 0.12, "Iron"), (0.15, 0.2, "Iron"), (0.11, 0.45, "Iron"),
                 (0.14, 0.5, "Iron")], turn=22.5)
    post = [(0, 0, 0.45), (0.04, 0.0, 1.3), (0.13, -0.03, 2.2), (0.15, 0.02, 2.75), (0.12, 0.18, 3.05),
            (0.1, 0.42, 3.1), (0.08, 0.62, 3.0)]
    limb(m, post, [0.075, 0.065, 0.06, 0.055, 0.05, 0.045, 0.04], "Iron", n=6)
    # curl under the arm
    limb(m, [(0.15, 0.0, 2.6), (0.14, 0.2, 2.72), (0.12, 0.35, 2.9), (0.11, 0.28, 2.98)], [0.025, 0.025, 0.025, 0.02],
         "Iron", n=4)
    torus(m, (0.15, 0.03, 2.4), 0.09, 0.025, 8, 4, "Iron", axis="x")
    # lantern hanging from the arm tip, swung a little
    hx, hy = 0.08, 0.62
    with xf(m, loc=(hx, hy, 0.0), rx=8.0, about=(0, 0, 3.0)):
        beam(m, (0, 0, 3.0), (0, 0, 2.88), 0.02, "Iron", n=4)
        lathe(m, 4, [(0.2, 2.72, "Iron"), (0.2, 2.76, "Iron"), (0.04, 2.9, "Iron")], turn=45)
        lathe(m, 4, [(0.1, 2.38, "Glass"), (0.15, 2.72, "Glass")], turn=45)
        lathe(m, 4, [(0.09, 2.3, "Iron"), (0.13, 2.38, "Iron"), (0.13, 2.4, "Iron")], turn=45)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            beam(m, (0.11 * math.cos(a) * 1.3, 0.11 * math.sin(a) * 1.3, 2.38),
                 (0.155 * math.cos(a) * 1.4, 0.155 * math.sin(a) * 1.4, 2.73), 0.018, "Iron", n=4)
        # the crack: a dark zigzag across the front pane
        pts = [(0.0, -0.08, 2.66), (0.0, -0.02, 2.58), (0.0, -0.06, 2.52), (0.0, 0.02, 2.45)]
        for a, b in zip(pts, pts[1:]):
            av = Vector(a) + Vector((0.13, 0, 0))
            bv = Vector(b) + Vector((0.12, 0, 0))
            beam(m, av, bv, 0.012, "Iron", n=4)
    pts = [(0.13 * math.cos(math.radians(a)), 0.13 * math.sin(math.radians(a)), zz) for a in range(0, 360, 60)
           for zz in (0.0, 0.4)] + [(0.13, -0.04, 2.8), (0.17, 0.04, 2.8), (0.0, 0.0, 0.5)]
    return [m.finish()] + collision_hulls("SM_Haunt_Lamppost_Crooked", [pts])


# ---- scarecrow -----------------------------------------------------------------------------------------------------
def build_scarecrow():
    m = Mesh("SM_Haunt_Scarecrow", ["Wood", "Cloth", "Straw", "Skin", "Stalk", "Glow", "Hat"], seed=241)
    r = m.rnd
    with xf(m, ry=-4.0, rx=3.0):
        jbox(m, (0, 0, 0.95), (0.12, 0.12, 1.9), "Wood", jit=0.01)
        obox(m, (0.0, 0.0, 1.45), (0, 1, 0.06), (1, 0, 0), (1.5, 0.1, 0.1), "Wood")
        # coat: a tapered body and two sleeves along the crossbar, ragged hem points
        coat = [(0.15, 0.8, "Cloth"), (0.2, 1.05, "Cloth"), (0.2, 1.5, "Cloth"), (0.12, 1.62, "Cloth")]
        lathe(m, 6, [(rr, zz, s, (0.0, 0.0), 1.5) for rr, zz, s in coat], turn=30)
        for k in range(6):
            a = math.radians(30 + 60 * k)
            c = (0.2 * math.cos(a), 0.3 * math.sin(a))
            hull(m, [(c[0] * 0.9, c[1] * 0.9, 1.06), (c[0] + 0.07 * math.sin(a), c[1] - 0.1 * math.cos(a), 1.06),
                     (c[0] - 0.07 * math.sin(a), c[1] + 0.1 * math.cos(a), 1.06),
                     (c[0] * 1.1, c[1] * 1.1, 0.8 - r.uniform(0, 0.15))], "Cloth")
        for s in (-1, 1):
            limb(m, [(0, s * 0.18, 1.48), (0.0, s * 0.45, 1.47), (0.0, s * 0.68, 1.43)], [0.12, 0.11, 0.13], "Cloth", n=5)
            for j in range(3):                                          # straw out of the cuffs
                hull(m, [(0.0, s * 0.68, 1.43), (0.04, s * 0.7, 1.4), (-0.03, s * 0.69, 1.46),
                         (r.uniform(-0.1, 0.1), s * (0.85 + r.uniform(0, 0.08)), 1.32 + 0.08 * j)], "Straw")
            hull(m, [(0.0, s * 0.1, 0.82), (0.04, s * 0.13, 0.84), (-0.03, s * 0.08, 0.84),
                     (0.03, s * 0.16, 0.6)], "Straw")
            box(m, 0.17, 0.215, s * 0.08 - 0.04, s * 0.08 + 0.04, 1.2 - 0.05 * s, 1.27 - 0.05 * s, "Straw")   # patch
        for j in range(5):                                              # straw collar
            a = math.radians(72 * j)
            hull(m, [(0.0, 0.0, 1.66), (0.05 * math.cos(a + 1), 0.05 * math.sin(a + 1), 1.66),
                     (0.05 * math.cos(a - 1), 0.05 * math.sin(a - 1), 1.66),
                     (0.18 * math.cos(a), 0.22 * math.sin(a), 1.58)], "Straw")
        pumpkin(m, (0.0, 0.0, 1.6), 0.24, 0.38, ribs=8, face=True, yaw=0, tilt=(8, 0), stalk="Stalk")
        # pointed hat, brim and a bent tip
        lathe(m, 7, [(0.36, 1.9, "Hat", (0.0, 0.03)), (0.36, 1.94, "Hat", (0.0, 0.03)), (0.17, 1.96, "Hat", (0.0, 0.03)),
                     (0.15, 2.12, "Hat", (-0.02, 0.05)), (0.08, 2.28, "Hat", (-0.06, 0.08)), (0.0, 2.36, "Hat", (-0.2, 0.12))],
              turn=r.uniform(0, 50))
    pts = [(0.1 * math.cos(math.radians(a)), 0.1 * math.sin(math.radians(a)), zz) for a in range(0, 360, 60)
           for zz in (0.0, 1.9)]
    return [m.finish()] + collision_hulls("SM_Haunt_Scarecrow", [pts])


# ---- assets --------------------------------------------------------------------------------------------------------
EXTRA_COLOURS = {
    "PropHauntMurk": ((0.03, 0.1, 0.06), 0.1, 0.05, 0.4),     # murky swamp water
}

P = mi
PUMPKIN = {"Skin": P("PropPumpkin"), "Stalk": P("PropLeafMid"), "Glow": P("PropGlowWarm")}
ASSETS = [
    Asset("SM_Haunt_Manor", build_manor, {"Wall": P("PropStoneMid"), "Base": P("PropStoneDark"), "Timber": P("PropWoodDark"),
                                          "Roof": P("PropRoofSlate"), "Window": P("PropWindowLit"), "Dark": P("PropBlack"),
                                          "Board": P("PropWoodMid"), "Trim": P("PropPurple")}),
    Asset("SM_Haunt_Crypt", build_crypt, {"Stone": P("PropStoneLight"), "Roof": P("PropStoneMid"), "Door": P("PropMetalDark"),
                                          "Dark": P("PropBlack"), "Moss": P("PropMoss")}),
    Asset("SM_Haunt_Tree_Twisted", build_tree, {"Bark": P("PropBark"), "Knot": P("PropBlack"), "Rope": P("PropRope"),
                                                "Tyre": P("PropRubber")}),
    Asset("SM_Haunt_JackOLantern", build_jack, PUMPKIN),
    Asset("SM_Haunt_PumpkinPile", build_pile, {**PUMPKIN, "Straw": P("PropThatch")}),
    Asset("SM_Haunt_Cauldron", build_cauldron, {"Iron": P("PropMetalDark"), "Brew": P("PropGlowGreen"), "Log": P("PropBark"),
                                                "Fire": P("PropFire")}),
    Asset("SM_Haunt_Coffin", build_coffin, {"Wood": P("PropWoodDark"), "Trim": P("PropBrass"), "Inside": P("PropRed")}),
    Asset("SM_Haunt_Wall_Crumbling", build_wall, {"Stone": P("PropStoneMid"), "Moss": P("PropMoss")}),
    Asset("SM_Haunt_Fence_Crooked", build_fence, {"Picket": P("PropWoodMid"), "Rail": P("PropWoodDark")}),
    Asset("SM_Haunt_Bat", build_bat, {"Body": P("PropBlack"), "Wing": P("PropPurple"), "Eye": P("PropYellow")}),
    Asset("SM_Haunt_Ghost", build_ghost, {"Sheet": P("PropWhite"), "Eye": P("PropBlack")}),
    Asset("SM_Haunt_Candelabra", build_candelabra, {"Metal": P("PropBrass"), "Candle": P("PropPlasterWhite"),
                                                    "Flame": P("PropGlowWarm")}),
    Asset("SM_Haunt_SwampPool", build_pool, {"Water": P("PropHauntMurk"), "Rim": P("PropDirt"), "Moss": P("PropMoss"),
                                             "Bubble": P("PropGlowGreen")}),
    Asset("SM_Haunt_Lamppost_Crooked", build_lamppost, {"Iron": P("PropMetalDark"), "Glass": P("PropGlowWarm")}),
    Asset("SM_Haunt_Scarecrow", build_scarecrow, {"Wood": P("PropWoodMid"), "Cloth": P("PropPurple"), "Straw": P("PropThatch"),
                                                  "Skin": P("PropPumpkin"), "Stalk": P("PropLeafMid"),
                                                  "Glow": P("PropGlowWarm"), "Hat": P("PropBlack")}),
]

NO_COLLISION = ["SM_Haunt_Bat", "SM_Haunt_Ghost"]
