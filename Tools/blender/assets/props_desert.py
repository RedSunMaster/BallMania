"""Desert bazaar and wild west props: general purpose pack for Shade Parade (bazaar), Red Rag Rodeo (wild west),
sandstorm weather maps, a Sumo desert variant and canyon races. Front faces +X. Origin at the centre of the foot
(z = 0) unless said. Sizes are x (depth) by y (width) by z (height).

  * SM_Desert_Cactus_A      saguaro, ribbed trunk with two raised arms and pink flowers on top. ~0.8 x 1.5 x 3.6 m.
        3 hulls (trunk, each arm).
  * SM_Desert_Cactus_B      shorter saguaro with one arm and a bud. ~0.7 x 1.0 x 2.5 m. 2 hulls.
  * SM_Desert_Cactus_C      prickly pear: a clump of flat paddles with little pink egg fruit on the rims. ~1.05 x 1.0 x 1.2 m. 1 hull.
  * SM_Desert_Dune_A        barchan dune: gentle windward slope from -X, sharp crest, steep shaded slip face to +X,
        low horns tapering to points downwind (a crescent from above). ~9.3 x 6.4 x 2.6 m. Origin at the centre of the footprint on the ground. Open
        underneath (a skirt runs 0.1 m below ground). 3 hulls (a hair under the surface).
  * SM_Desert_Parasol       square bazaar parasol on a weighted pole, fringe on all four edges, a wire hook under
        each corner (for strings of bunting or lamps). ~3 x 3 x 3 m. Origin at the pole foot. 2 hulls (pole, canopy).
  * SM_Desert_Stall         bazaar stall: four posts, a striped sloping cloth roof with a scalloped valance, a back
        curtain, a counter (front, +X) with fruit and pots on it. ~2.8 x 3.6 x 2.85 m. 3 boxes (counter, back, roof).
  * SM_Desert_Rug_Flat      rug laid flat: field, border band, diamond pattern, tassels on the short ends.
        ~2 x 3.2 x 0.04 m. Origin at the centre on the ground. No collision.
  * SM_Desert_Rug_Rolled    three rolled rugs, two on the ground and one on top, lying along Y, each with a border band near its ends. ~1.05 x 1.55 x 0.8 m.
        1 box.
  * SM_Desert_Pot_A         big round clay urn with a painted band and a thick lip. ~0.8 x 0.8 x 1.0 m. 1 hull.
  * SM_Desert_Pot_B         tall narrow amphora with two handles. ~0.5 x 0.5 x 1.2 m. 1 hull.
  * SM_Desert_Saloon_Front  wild west saloon facade: clapboard wall with a stepped false front and sign board,
        windows on two floors, swing doors, a raised porch (0.3 m step) with posts and a tin awning.
        Flat back at x = -0.35 for backdrop use. ~3.2 x 8.3 x 6.5 m. Origin at the base of the wall's front face,
        centre (the porch runs out to +X). 7 boxes (wall, porch, awning, four posts).
  * SM_Desert_Wanted_Board  notice board on two posts with three wanted posters facing +X, a plank roof. ~0.3 x 1.66 x 2.1 m. 1 box.
  * SM_Desert_HitchRail     hitching rail on two posts with a water trough in front (+X). ~0.9 x 3.0 x 1.05 m. 1 box.
  * SM_Desert_ArenaFence    4 m rodeo fence along Y: posts at y = -2 and y = 0, three plank rails on the +X face
        running y = -2 to +2. Tiles every 4 m along Y; end a run with SM_Desert_ArenaPost at the open end.
        ~0.35 x 4.15 x 1.75 m. Origin at the middle of the 4 m run on the ground. 1 box.
  * SM_Desert_ArenaPost     the fence's post on its own, to close a run. ~0.3 x 0.3 x 1.75 m. 1 box.
  * SM_Desert_CowSkull      cartoon cow skull lying on the ground, snout to +X, horns along Y. ~0.45 x 0.75 x 0.33 m.
        No collision.
  * SM_Desert_Tumbleweed    tumbleweed: chunky twig hoops round a dark tangled core. ~0.85 m across. Origin at its CENTRE (it rolls; lift
        0.45 m to rest it on the ground). 1 hull.
  * SM_Desert_Mesa          sandstone rock pillar (hoodoo): stone and clay strata narrowing to a neck under a wider cap
        rock with a sandy top, a scree apron and fallen boulders. For canyons and backdrops. ~6 x 5 x 5.8 m. 2 hulls.
"""
import math
from kit_lib import *
from props_palette import mi
from mathutils import Matrix
from magma import hull, blob, obox
from dock import loft, beam
from graveyard import limb

# TUNE
CACTUS_RIBS = 7         # ridges round a saguaro (each ridge is a body facet pair and a dark groove)
CACTUS_GROOVE = 0.22    # groove width, fraction of one rib
CACTUS_DEPTH = 0.84     # groove radius as a fraction of the ridge radius
POT_SIDES = 10          # sides of the clay pots
DUNE_ROWS = 11          # dune rows along Y
DUNE_WIND, DUNE_LEE = 5, 3   # dune columns on the windward slope and the slip face
TWIG_R = 0.04           # tumbleweed twig radius, m
PORCH_H = 0.3           # saloon porch height (a ball rolls up a < 0.45 m step)
FENCE_H = 1.6           # arena fence height, m


# ---- helpers -------------------------------------------------------------------------------------------------------
def frames(pts):
    """Parallel-transport frames (point, tangent, u, v) along a polyline, so rings do not twist round a bend."""
    pts = [Vector(p) for p in pts]
    out, u = [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None:
            u = d.orthogonal().normalized()
        else:
            u = (u - d * u.dot(d)).normalized()
        out.append((p, d, u, d.cross(u)))
    return out


def rib_section(ribs, groove, depth, body, rib):
    """(angle fraction, radius factor, slot of the face to the next point) round a ribbed saguaro section."""
    sec, step = [], 1.0 / ribs
    for k in range(ribs):
        a = k * step
        sec += [(a, 1.0, body), (a + (0.5 - groove / 2) * step, depth, rib), (a + (0.5 + groove / 2) * step, depth, body)]
    return sec


def section_tube(m, pts, radii, sec, dome=True, cap0=True, turn=0.0):
    """Tube along a polyline with any section `sec` (see rib_section); dome=True rounds the end to a point."""
    fr = frames(pts)
    loops = []

    def ring(p, u, v, r):
        return add_ring(m, [p + (u * math.cos(2 * math.pi * a + math.radians(turn)) +
                                 v * math.sin(2 * math.pi * a + math.radians(turn))) * r * k for a, k, _ in sec])

    for (p, d, u, v), r in zip(fr, radii):
        loops.append(ring(p, u, v, r))
    n = len(sec)
    if dome:
        p, d, u, v = fr[-1]
        r = radii[-1]
        for t, k in ((0.42, 0.86), (0.75, 0.55)):
            loops.append(ring(p + d * r * t, u, v, r * k))
        apex = m.bm.verts.new(p + d * r * 0.95)
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face((a[i], a[j], b[j], b[i]), sec[i][2])
    if dome:
        last = loops[-1]
        for i in range(n):
            m.face((last[i], last[(i + 1) % n], apex), sec[i][2])
    else:
        cap(m, loops[-1], sec[0][2], fill=True)
    if cap0:
        cap(m, loops[0], sec[0][2], up=False, fill=True)
    return loops


def lathe(m, n, levels, jitter=0.0, turn=0.0):
    """Round body from [(radius, z, slot of the band to the next level)] bottom up, last ring capped.
    Rings may step inward (a lip going into a mouth): faces follow the ring order."""
    loops = []
    for r, z, _ in levels:
        loops.append(add_ring(m, [(r * math.cos(math.radians(turn + 360.0 * i / n)) +
                                   m.rnd.uniform(-jitter, jitter),
                                   r * math.sin(math.radians(turn + 360.0 * i / n)) + m.rnd.uniform(-jitter, jitter), z)
                                  for i in range(n)]))
    cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(levels) - 1):
        bridge(m, loops[i], loops[i + 1], levels[i][2])
    cap(m, loops[-1], levels[-1][2])


def lathe_hull(name, n, levels, shrink=0.94):
    """Collision hull over a lathe's outside rings."""
    pts = []
    for r, z, _ in levels:
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((r * shrink * math.cos(a), r * shrink * math.sin(a), z))
    return collision_hulls(name, [pts])


def plank(m, centre, size, slot, chamfer=0.015, jitter=0.008):
    return chamfer_box(m, centre, size, min(chamfer, min(size) * 0.3), slot, jitter=jitter)


def box(m, centre, size, slot):
    """Plain axis-aligned box (12 triangles), for trim and small boards where a chamfer is never seen."""
    obox(m, centre, (1, 0, 0), (0, 1, 0), size, slot)


def box_pts(lo, hi):
    return [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]


def ring_tube(m, centre, axis, radius, slot, seg=8, r=TWIG_R, sides=3, wobble=0.0):
    """Closed loop of round bar (a twig hoop, a wire hook) round `axis` through `centre`."""
    c, ax = Vector(centre), Vector(axis).normalized()
    e1 = ax.orthogonal().normalized()
    e2 = ax.cross(e1)
    loops = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rr = radius * (1 + m.rnd.uniform(-wobble, wobble))
        radial = e1 * math.cos(a) + e2 * math.sin(a)
        p = c + radial * rr + ax * m.rnd.uniform(-wobble, wobble) * radius * 0.5
        loops.append(add_ring(m, [p + (radial * math.cos(2 * math.pi * k / sides + 0.3) +
                                       ax * math.sin(2 * math.pi * k / sides + 0.3)) * r for k in range(sides)]))
    for i in range(seg):
        a, b = loops[i], loops[(i + 1) % seg]
        for k in range(sides):
            j = (k + 1) % sides
            m.face((a[k], a[j], b[j], b[k]), slot)


def prism_x(m, profile, x0, x1, slot, side=None):
    """Extrude a (y, z) outline along X from x0 to x1 (flat walls and boards facing +X)."""
    a = add_ring(m, [(x0, y, z) for y, z in profile])
    b = add_ring(m, [(x1, y, z) for y, z in profile])
    bridge(m, a, b, side or slot)
    cap(m, a, slot, fill=True)
    cap(m, b, slot, fill=True)


# ---- cacti ---------------------------------------------------------------------------------------------------------
CACTUS_SEC = rib_section(CACTUS_RIBS, CACTUS_GROOVE, CACTUS_DEPTH, "Body", "Rib")


def saguaro_trunk(m, height, r0, r1, lean=(0.0, 0.0)):
    n = 5
    pts, radii = [], []
    for i in range(n + 1):
        t = i / n
        pts.append((lean[0] * t * t, lean[1] * t * t, -0.05 + (height + 0.05) * t))
        radii.append((r0 + (r1 - r0) * t) * (1.0 + 0.05 * math.sin(t * 5.0)))
    section_tube(m, pts, radii, CACTUS_SEC, turn=m.rnd.uniform(0, 50))
    return pts, radii


def saguaro_arm(m, yaw, z0, reach, rise, r, trunk_r):
    """Arm leaving the trunk at height z0, bending up at the elbow. Returns the points (for collision)."""
    d = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
    up = Vector((0, 0, 1))
    base = Vector((0, 0, z0))
    pts = [base + d * (trunk_r * 0.2) - up * 0.05,
           base + d * (trunk_r + reach * 0.45) + up * 0.02,
           base + d * (trunk_r + reach * 0.85) + up * 0.14,
           base + d * (trunk_r + reach) + up * 0.42,
           base + d * (trunk_r + reach * 1.02) + up * (0.42 + rise * 0.5),
           base + d * (trunk_r + reach * 0.98) + up * (0.42 + rise)]
    radii = [r * 1.05, r, r * 0.98, r * 1.0, r * 0.98, r * 0.93]
    section_tube(m, pts, radii, CACTUS_SEC, turn=m.rnd.uniform(0, 50), cap0=False)
    return pts, radii


def tube_hull(pts, radii, k=0.8):
    out = []
    for p, r in zip(pts, radii):
        p = Vector(p)
        for i in range(6):
            a = 2 * math.pi * i / 6
            out.append((p.x + k * r * math.cos(a), p.y + k * r * math.sin(a), max(0.0, p.z)))
    return out


def flower(m, at, size, slot):
    c = Vector(at)
    hull(m, blob(m.rnd, c, (size, size, size * 0.6), n=9, rough=0.1), slot)


def build_cactus_a():
    m = Mesh("SM_Desert_Cactus_A", ["Body", "Rib", "Flower"], seed=301)
    H = 3.2
    tp, tr = saguaro_trunk(m, H, 0.33, 0.29)
    a1, r1 = saguaro_arm(m, 80, 1.35, 0.38, 0.95, 0.2, 0.31)
    a2, r2 = saguaro_arm(m, -100, 1.85, 0.32, 0.75, 0.18, 0.3)
    top = Vector(tp[-1]) + Vector((0, 0, 0.27))
    for dx, dy, dz in ((0.02, 0.0, 0.03), (0.13, 0.1, -0.05), (-0.1, 0.12, -0.06), (0.05, -0.14, -0.06)):
        flower(m, top + Vector((dx, dy, dz)), 0.075, "Flower")
    flower(m, Vector(a1[-1]) + Vector((0.0, 0.03, 0.17)), 0.06, "Flower")
    cols = collision_hulls("SM_Desert_Cactus_A", [tube_hull(tp, tr), tube_hull(a1[1:], r1[1:]),
                                                  tube_hull(a2[1:], r2[1:])])
    return [m.finish()] + cols


def build_cactus_b():
    m = Mesh("SM_Desert_Cactus_B", ["Body", "Rib"], seed=303)
    tp, tr = saguaro_trunk(m, 2.15, 0.3, 0.27, lean=(0.06, -0.04))
    a1, r1 = saguaro_arm(m, -70, 0.85, 0.46, 0.45, 0.19, 0.29)
    # a young bud higher on the other side
    b = [(0.0, 0.0, 1.32), (-0.1, 0.32, 1.38), (-0.12, 0.4, 1.56)]
    section_tube(m, b, [0.15, 0.15, 0.14], CACTUS_SEC, cap0=False)
    cols = collision_hulls("SM_Desert_Cactus_B", [tube_hull(tp, tr), tube_hull(a1[1:], r1[1:])])
    return [m.finish()] + cols


def paddle(m, centre, yaw, tilt, w, h, t, slot):
    """Flat oval prickly-pear pad standing in a vertical plane facing `yaw`, leaning `tilt` degrees sideways."""
    s = Vector((math.cos(math.radians(yaw + 90)), math.sin(math.radians(yaw + 90)), 0))
    nrm = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
    ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    up = Vector((0, 0, 1)) * ct + s * st
    side = s * ct - Vector((0, 0, 1)) * st
    c = Vector(centre)
    pts = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        k = 1 + m.rnd.uniform(-0.05, 0.05)
        pts.append(c + side * (w / 2 * math.cos(a) * k) + up * (h / 2 * math.sin(a) * k))
    for sgn in (-1, 1):
        for i in range(6):
            a = 2 * math.pi * i / 6 + 0.3
            pts.append(c + side * (w / 2 * 0.72 * math.cos(a)) + up * (h / 2 * 0.72 * math.sin(a)) + nrm * sgn * t / 2)
    hull(m, [tuple(p) for p in pts], slot)
    return c + up * (h / 2), up, side


def build_cactus_c():
    m = Mesh("SM_Desert_Cactus_C", ["Body", "Fruit"], seed=305)
    tips = []
    for k, (yaw, tilt, x, y, w, h) in enumerate(((10, -6, 0.0, 0.0, 0.52, 0.7), (75, 16, -0.2, 0.26, 0.46, 0.6),
                                                 (-60, -18, 0.16, -0.28, 0.46, 0.56), (140, 8, -0.24, -0.12, 0.4, 0.5))):
        top, up, side = paddle(m, (x, y, h / 2 - 0.05), yaw, tilt, w, h, 0.075, "Body")
        for j, (tt, ww, hh) in enumerate(((tilt - 28, 0.42, 0.52), (tilt + 30, 0.36, 0.46))):
            if k >= 2 and j == 1:
                continue
            off = side * (0.1 if tt > tilt else -0.1)
            ct, st = math.cos(math.radians(tt)), math.sin(math.radians(tt))
            s = Vector((math.cos(math.radians(yaw + 90)), math.sin(math.radians(yaw + 90)), 0))
            up2 = Vector((0, 0, 1)) * ct + s * st
            c2 = top + off + up2 * (hh / 2 - 0.06)
            t2, _, sd = paddle(m, c2, yaw + m.rnd.uniform(-15, 15), tt, ww, hh, 0.07, "Body")
            tips.append((t2, sd))
    for i, (p, side) in enumerate(tips):
        for k in ((0.0,) if i % 2 else (-0.55, 0.55)):
            c = p + side * (k * 0.16) - Vector((0, 0, 0.02 + abs(k) * 0.05))
            hull(m, blob(m.rnd, c + Vector((0, 0, 0.05)), (0.045, 0.045, 0.065), n=10, rough=0.08), "Fruit")
    pts = [(0.3 * x, 0.3 * y, 0.0) for x in (-1, 1) for y in (-1, 1)] + [(p.x * 0.8, p.y * 0.8, p.z * 0.85) for p, _ in tips]
    return [m.finish(), *collision_hulls("SM_Desert_Cactus_C", [pts])]


# ---- dune ----------------------------------------------------------------------------------------------------------
def build_dune():
    m = Mesh("SM_Desert_Dune_A", ["Sand", "Shade"], seed=307)
    HALF_Y, H = 3.2, 2.5
    rows, grid = DUNE_ROWS, []
    for j in range(rows):
        t = -1 + 2 * j / (rows - 1)
        q = math.sin(t * math.pi / 2)                      # rows bunch up toward the horn tips
        y = HALF_Y * q
        hgt = H * max(0.0, 1 - q * q) ** 1.3               # horns stay low
        xc = 0.2 + 3.4 * q * q                             # crest bends downwind: the horns point to +X
        x0 = -5.6 * math.sqrt(max(0.0, 1 - q * q)) + 3.3 * q * q   # windward foot meets the crest at the tips
        lee = 0.1 + 0.95 * hgt                             # steep slip face, about 45 degrees
        row = []
        for i in range(DUNE_WIND + 1):
            u = i / DUNE_WIND
            s = 0.5 * (1 - math.cos(math.pi * u)) / 2 + 0.5 * u ** 1.3
            jit = m.rnd.uniform(-0.03, 0.03) * hgt if 0 < i < DUNE_WIND else 0.0
            row.append((x0 + (xc - x0) * u, y + m.rnd.uniform(-0.05, 0.05) * (1 - abs(q)), hgt * s + jit))
        for i in range(1, DUNE_LEE + 1):
            v = i / DUNE_LEE
            row.append((xc + lee * (1 - (1 - v) ** 1.6), y, hgt * (1 - v) ** 1.3))
        if j in (0, rows - 1):
            row = [(x, y, 0.0) for x, _, _ in row]
        grid.append(row)
    sx = (min(p[0] for r in grid for p in r) + max(p[0] for r in grid for p in r)) / 2
    grid = [[(x - sx, y, z) for x, y, z in r] for r in grid]
    verts = [[m.bm.verts.new(p) for p in row] for row in grid]
    for j in range(rows - 1):
        a, b = verts[j], verts[j + 1]
        for i in range(len(a) - 1):
            m.face((a[i], a[i + 1], b[i + 1], b[i]), "Shade" if i >= DUNE_WIND else "Sand")
    # a thin skirt down to z = -0.1 all round so no edge shows a gap on uneven ground
    edge = [verts[0][i] for i in range(len(verts[0]))] + [verts[j][-1] for j in range(1, rows)] + \
           [verts[-1][i] for i in range(len(verts[0]) - 2, -1, -1)] + [verts[j][0] for j in range(rows - 2, 0, -1)]
    low = [m.bm.verts.new((v.co.x, v.co.y, -0.1)) for v in edge]
    for i in range(len(edge)):
        k = (i + 1) % len(edge)
        m.face((edge[k], edge[i], low[i], low[k]), "Sand")
    cols = []
    for j0, j1 in ((0, 5), (4, 7), (6, rows)):
        pts = [(x, y, max(0.0, z - 0.06)) for row in grid[j0:j1] for x, y, z in row]
        cols.append(pts)
    return [m.finish(triangulate=True, recalc=False), *collision_hulls("SM_Desert_Dune_A", cols)]


# ---- bazaar --------------------------------------------------------------------------------------------------------
def build_parasol():
    m = Mesh("SM_Desert_Parasol", ["Pole", "Canvas", "Fringe"], seed=309)
    H, A, RIM = 2.85, 1.5, 2.3            # apex height, half side, corner height
    loft(m, 4, [(0.36, 0.0, "Pole"), (0.33, 0.14, "Pole"), (0.12, 0.2, "Pole")], turn=45)   # weighted foot
    beam(m, (0, 0, 0.1), (0, 0, H + 0.15), 0.055, "Pole", n=6)
    loft(m, 6, [(0.08, H + 0.1, "Pole"), (0.09, H + 0.2, "Pole"), (0.0, H + 0.34, "Pole")])   # finial
    corners = [(A, A), (-A, A), (-A, -A), (A, -A)]
    rim, low = [], []
    for k in range(4):
        cx, cy = corners[k]
        nx, ny = corners[(k + 1) % 4]
        rim.append((cx, cy, RIM))
        rim.append(((cx + nx) / 2 * 0.97, (cy + ny) / 2 * 0.97, RIM + 0.1))   # edges sag less than corners droop
    top = m.bm.verts.new((0, 0, H))
    bot = m.bm.verts.new((0, 0, H - 0.1))
    up = [m.bm.verts.new(p) for p in rim]
    dn = [m.bm.verts.new((x * 0.985, y * 0.985, z - 0.06)) for x, y, z in rim]
    for i in range(8):
        j = (i + 1) % 8
        m.face((top, up[i], up[j]), "Canvas")
        m.face((bot, dn[j], dn[i]), "Canvas")
        m.face((up[i], dn[i], dn[j], up[j]), "Fringe")
    # fringe: triangle tabs hanging under each edge
    for i in range(8):
        p, q = Vector(rim[i]), Vector(rim[(i + 1) % 8])
        out = Vector((p.x + q.x, p.y + q.y, 0)).normalized() * 0.012
        for t in range(3):
            a, b = p.lerp(q, (t + 0.08) / 3), p.lerp(q, (t + 0.92) / 3)
            mid = (a + b) / 2 - Vector((0, 0, 0.2))
            hull(m, [tuple(a - Vector((0, 0, 0.04)) + out), tuple(a - Vector((0, 0, 0.04)) - out),
                     tuple(b - Vector((0, 0, 0.04)) + out), tuple(b - Vector((0, 0, 0.04)) - out),
                     tuple(mid + out), tuple(mid - out)], "Fringe")
    # ribs from the pole to each corner, and a wire hook under each corner
    for cx, cy in corners:
        beam(m, (0, 0, H - 0.35), (cx * 0.97, cy * 0.97, RIM - 0.09), 0.025, "Pole", n=4)
        ring_tube(m, (cx * 0.99, cy * 0.99, RIM - 0.14), (-cy, cx, 0), 0.08, "Pole", seg=6, r=0.022, sides=4)
    cols = collision_hulls("SM_Desert_Parasol", [
        box_pts((-0.05, -0.05, 0.0), (0.05, 0.05, H)),
        [(x * 0.95, y * 0.95, RIM - 0.02) for x, y in corners] + [(0, 0, H - 0.05)]])
    return [m.finish()] + cols


def build_stall():
    m = Mesh("SM_Desert_Stall", ["Wood", "Cloth", "Stripe", "Goods", "Pot"], seed=311)
    BX, FX, HY = -1.15, 1.05, 1.65         # back post x, front post x, half width at the posts
    HB, HF = 2.75, 2.25                    # roof height at back and front posts
    for x, h in ((BX, HB), (FX, HF)):
        for y in (-HY, HY):
            plank(m, (x, y, h / 2), (0.13, 0.13, h), "Wood", jitter=0.006)
    # counter at the front: frame, front boards and a top plank
    CX0, CX1, CZ = 0.55, 1.15, 0.95
    plank(m, ((CX0 + CX1) / 2, 0, CZ - 0.03), (CX1 - CX0 + 0.1, 2 * HY + 0.1, 0.07), "Wood")
    for i, y in enumerate((-1.2, -0.4, 0.4, 1.2)):
        plank(m, (CX1 - 0.02, y, (CZ - 0.07) / 2), (0.05, 0.78, CZ - 0.07), "Wood", jitter=0.012)
    plank(m, (CX0 + 0.05, 0, (CZ - 0.07) / 2), (0.05, 2 * HY - 0.1, CZ - 0.07), "Wood")
    plank(m, (CX1 + 0.02, 0, CZ * 0.55), (0.04, 2 * HY + 0.05, 0.16), "Stripe")   # painted rail along the front
    # goods: a heap of fruit on a tray, a stack of pots
    plank(m, (0.85, -0.8, CZ + 0.04), (0.5, 1.0, 0.06), "Wood")
    for x, y, lay in [(0.72, -1.15, 0), (0.98, -1.1, 0), (0.72, -0.82, 0), (0.98, -0.78, 0), (0.73, -0.5, 0),
                      (0.97, -0.46, 0), (0.85, -0.98, 1), (0.85, -0.64, 1), (0.85, -0.81, 2)]:
        hull(m, blob(m.rnd, (x, y, CZ + 0.17 + 0.17 * lay), (0.11, 0.11, 0.1), n=14, rough=0.04), "Goods")
    for y, s in ((0.35, 1.0), (0.85, 0.8), (1.25, 0.65)):
        old = set(m.bm.verts)
        lathe(m, 8, [(0.06 * s, 0, "Pot"), (0.15 * s, 0.1 * s, "Pot"), (0.16 * s, 0.2 * s, "Pot"),
                     (0.08 * s, 0.33 * s, "Pot"), (0.1 * s, 0.4 * s, "Pot"), (0.07 * s, 0.38 * s, "Pot")])
        bmesh.ops.translate(m.bm, vec=(0.85, y, CZ + 0.01), verts=[v for v in m.bm.verts if v not in old])
    # sloping striped roof: strips across Y, each sagging in the middle, a little overhang
    RX0, RX1 = BX - 0.18, FX + 0.42
    rz = lambda x: HB + 0.05 + (HF + 0.05 - (HB + 0.05)) * (x - BX) / (FX - BX)
    nst = 7
    ys = [-HY - 0.15 + (2 * HY + 0.3) * i / nst for i in range(nst + 1)]
    for i in range(nst):
        sl = "Cloth" if i % 2 == 0 else "Stripe"
        y0, y1 = ys[i], ys[i + 1]
        xs = [RX0, (RX0 + RX1) / 2, RX1]
        sag = [0.0, -0.07, 0.0]
        top0 = [m.bm.verts.new((x, y0, rz(x) + s)) for x, s in zip(xs, sag)]
        top1 = [m.bm.verts.new((x, y1, rz(x) + s)) for x, s in zip(xs, sag)]
        bt0 = [m.bm.verts.new((x, y0, rz(x) + s - 0.04)) for x, s in zip(xs, sag)]
        bt1 = [m.bm.verts.new((x, y1, rz(x) + s - 0.04)) for x, s in zip(xs, sag)]
        for k in range(2):
            m.face((top0[k], top0[k + 1], top1[k + 1], top1[k]), sl)
            m.face((bt0[k], bt1[k], bt1[k + 1], bt0[k + 1]), sl)
            m.face((top0[k], bt0[k], bt0[k + 1], top0[k + 1]), sl)
            m.face((top1[k], top1[k + 1], bt1[k + 1], bt1[k]), sl)
        m.face((top0[0], top1[0], bt1[0], bt0[0]), sl)
        m.face((top0[2], bt0[2], bt1[2], top1[2]), sl)
        # scalloped valance under the front edge
        zf = rz(RX1)
        ym = (y0 + y1) / 2
        hull(m, [(RX1 + 0.01, y0, zf - 0.02), (RX1 - 0.03, y0, zf - 0.02), (RX1 + 0.01, y1, zf - 0.02),
                 (RX1 - 0.03, y1, zf - 0.02), (RX1 + 0.01, y0 + 0.08, zf - 0.17), (RX1 - 0.03, y0 + 0.08, zf - 0.17),
                 (RX1 + 0.01, y1 - 0.08, zf - 0.17), (RX1 - 0.03, y1 - 0.08, zf - 0.17),
                 (RX1 + 0.01, ym, zf - 0.24), (RX1 - 0.03, ym, zf - 0.24)], "Stripe" if sl == "Cloth" else "Cloth")
    # back curtain hanging from the back beam, a little wavy
    plank(m, (BX, 0, HB - 0.05), (0.1, 2 * HY + 0.1, 0.1), "Wood")
    plank(m, (FX, 0, HF - 0.05), (0.1, 2 * HY + 0.1, 0.1), "Wood")
    prof = []
    nw = 8
    for i in range(nw + 1):
        y = -HY + 2 * HY * i / nw
        prof.append((y, 0.04 * (1 if i % 2 else -1)))
    pts_top = [(BX - 0.02 + dx, y, HB - 0.1) for y, dx in prof]
    pts_bot = [(BX - 0.02 + dx * 1.6, y, 0.25) for y, dx in prof]
    a = add_ring(m, pts_top)
    b = add_ring(m, pts_bot)
    a2 = add_ring(m, [(x - 0.03, y, z) for x, y, z in pts_top])
    b2 = add_ring(m, [(x - 0.03, y, z) for x, y, z in pts_bot])
    for i in range(nw):
        m.face((a[i], b[i], b[i + 1], a[i + 1]), "Cloth")
        m.face((a2[i], a2[i + 1], b2[i + 1], b2[i]), "Cloth")
        m.face((b[i], b2[i], b2[i + 1], b[i + 1]), "Cloth")
        m.face((a[i], a[i + 1], a2[i + 1], a2[i]), "Cloth")
    m.face((a[0], a2[0], b2[0], b[0]), "Cloth")
    m.face((a[-1], b[-1], b2[-1], a2[-1]), "Cloth")
    cols = collision_hulls("SM_Desert_Stall", [
        box_pts((CX0, -HY - 0.02, 0), (CX1, HY + 0.02, CZ)),
        box_pts((BX - 0.1, -HY - 0.05, 0), (BX + 0.07, HY + 0.05, HB)),
        [(x, y, rz(x) + dz) for x in (RX0, RX1) for y in (-HY - 0.1, HY + 0.1) for dz in (-0.06, 0.0)]])
    return [m.finish()] + cols


def build_rug_flat():
    m = Mesh("SM_Desert_Rug_Flat", ["Rug", "Border", "Pattern"], seed=313)
    HX, HY, T, B = 1.0, 1.5, 0.03, 0.2
    outer = [(HX, HY), (-HX, HY), (-HX, -HY), (HX, -HY)]
    inner = [(HX - B, HY - B), (-HX + B, HY - B), (-HX + B, -HY + B), (HX - B, -HY + B)]
    ob = add_ring(m, [(x, y, 0.0) for x, y in outer])
    ot = add_ring(m, [(x, y, T) for x, y in outer])
    it = add_ring(m, [(x, y, T) for x, y in inner])
    cap(m, ob, "Border", up=False)
    bridge(m, ob, ot, "Border")
    for i in range(4):
        j = (i + 1) % 4
        m.face((ot[i], ot[j], it[j], it[i]), "Border")
    cap(m, it, "Rug")

    def diamond(cx, cy, rx, ry, slot, h=0.006):
        prism_pts = [(cx + rx, cy), (cx, cy + ry), (cx - rx, cy), (cx, cy - ry)]
        a = add_ring(m, [(x, y, T - 0.002) for x, y in prism_pts])
        b = add_ring(m, [(x, y, T + h) for x, y in prism_pts])
        bridge(m, a, b, slot)
        cap(m, b, slot)
        cap(m, a, slot, up=False)

    diamond(0, 0, 0.5, 0.75, "Pattern")
    diamond(0, 0, 0.22, 0.34, "Border", h=0.01)
    for sy in (-1, 1):
        diamond(0, sy * 0.95, 0.22, 0.2, "Pattern")
        for sx in (-1, 1):
            diamond(sx * 0.48, sy * 0.95, 0.1, 0.1, "Pattern")
    # thin pattern line just inside the border
    for (x0, y0, x1, y1) in ((-HX + B + 0.05, -HY + B + 0.05, HX - B - 0.05, -HY + B + 0.1),
                             (-HX + B + 0.05, HY - B - 0.1, HX - B - 0.05, HY - B - 0.05),
                             (-HX + B + 0.05, -HY + B + 0.1, -HX + B + 0.1, HY - B - 0.1),
                             (HX - B - 0.1, -HY + B + 0.1, HX - B - 0.05, HY - B - 0.1)):
        a = add_ring(m, [(x1, y1, T - 0.002), (x0, y1, T - 0.002), (x0, y0, T - 0.002), (x1, y0, T - 0.002)])
        b = add_ring(m, [(x1, y1, T + 0.005), (x0, y1, T + 0.005), (x0, y0, T + 0.005), (x1, y0, T + 0.005)])
        bridge(m, a, b, "Pattern")
        cap(m, b, "Pattern")
        cap(m, a, "Pattern", up=False)
    # tassels on the short ends
    for sy in (-1, 1):
        for i in range(9):
            x = -HX + 0.1 + (2 * HX - 0.2) * i / 8
            y = sy * (HY + 0.06)
            box(m, (x, y, 0.01), (0.05, 0.12, 0.02), "Border")
    return [m.finish()]


def rolled(m, centre, length, r, slot, band, yaw=0.0):
    """Rolled rug lying along Y: a spiral body (the loose edge shows as a step), a band of `band` near each end
    (the rug's border) and hollow ends."""
    n = 8
    rot = Matrix.Rotation(math.radians(yaw), 3, "Z")
    old = set(m.bm.verts)

    def spiral(y, k=1.0):
        return [(r * k * (0.84 + 0.16 * i / (n - 1)) * math.cos(2 * math.pi * i / n + 0.4), y,
                 r * k * (0.84 + 0.16 * i / (n - 1)) * 0.92 * math.sin(2 * math.pi * i / n + 0.4)) for i in range(n)]

    h = length / 2
    ys = [-h, -h + 0.08, -h + 0.2, h - 0.2, h - 0.08, h]
    slots = [slot, band, slot, band, slot]
    rings = [add_ring(m, spiral(y)) for y in ys]
    for i in range(len(rings) - 1):
        bridge(m, rings[i], rings[i + 1], slots[i])
    for sy, o in ((-1, rings[0]), (1, rings[-1])):
        mouth = add_ring(m, [(x * 0.36, sy * h, z * 0.36) for x, _, z in spiral(0)])
        inner = add_ring(m, [(x * 0.36, sy * (h - 0.08), z * 0.36) for x, _, z in spiral(0)])
        bridge(m, o, mouth, slot)
        bridge(m, mouth, inner, slot)
        cap(m, inner, slot)
    vs = [v for v in m.bm.verts if v not in old]
    bmesh.ops.rotate(m.bm, verts=vs, cent=(0, 0, 0), matrix=rot)
    bmesh.ops.translate(m.bm, vec=Vector(centre), verts=vs)


def build_rug_rolled():
    m = Mesh("SM_Desert_Rug_Rolled", ["RugA", "RugB", "RugC"], seed=315)
    R = 0.25
    rolled(m, (-R * 0.98, 0.03, R * 0.84), 1.5, R, "RugA", "RugC", yaw=4)
    rolled(m, (R * 0.98, -0.04, R * 0.84), 1.4, R, "RugB", "RugA", yaw=-5)
    rolled(m, (0.03, 0.08, R * 0.84 + 2 * R * 0.8), 1.3, R * 0.95, "RugC", "RugB", yaw=9)
    return [m.finish(), collision_box("SM_Desert_Rug_Rolled", (0.9, 1.4, 0.8), (0.0, 0.0, 0.4))]


POT_A = [(0.17, 0.0, "Clay"), (0.22, 0.04, "Clay"), (0.2, 0.08, "Clay"), (0.33, 0.2, "Clay"), (0.39, 0.34, "Band"),
         (0.4, 0.44, "Clay"), (0.4, 0.6, "Clay"), (0.34, 0.74, "Clay"), (0.21, 0.84, "Clay"), (0.18, 0.9, "Clay"),
         (0.25, 0.96, "Clay"), (0.25, 1.0, "Clay"), (0.17, 1.0, "Clay"), (0.15, 0.88, "Clay")]
POT_B = [(0.09, 0.0, "Clay"), (0.12, 0.05, "Clay"), (0.08, 0.1, "Clay"), (0.17, 0.32, "Clay"), (0.23, 0.58, "Clay"),
         (0.215, 0.7, "Band"), (0.19, 0.8, "Clay"), (0.1, 0.94, "Clay"), (0.085, 1.06, "Clay"), (0.13, 1.12, "Clay"),
         (0.13, 1.16, "Clay"), (0.08, 1.16, "Clay"), (0.07, 1.06, "Clay")]


def build_pot_a():
    m = Mesh("SM_Desert_Pot_A", ["Clay", "Band"], seed=317)
    turn = 9
    lathe(m, POT_SIDES, POT_A, jitter=0.004, turn=turn)
    # painted diamonds on the straight belly, one per facet, sitting just proud of it
    ap = 0.4 * math.cos(math.pi / POT_SIDES)
    for i in range(POT_SIDES):
        a = 2 * math.pi * (i + 0.5) / POT_SIDES + math.radians(turn)
        o = Vector((math.cos(a), math.sin(a), 0))
        t = Vector((-math.sin(a), math.cos(a), 0))
        c = o * (ap + 0.006) + Vector((0, 0, 0.52))
        hull(m, [tuple(c + t * 0.055), tuple(c - t * 0.055), tuple(c + Vector((0, 0, 0.065))),
                 tuple(c - Vector((0, 0, 0.065))), tuple(c - o * 0.02 + t * 0.03), tuple(c - o * 0.02 - t * 0.03)], "Band")
    return [m.finish()] + lathe_hull("SM_Desert_Pot_A", 8, POT_A[:12])


def build_pot_b():
    m = Mesh("SM_Desert_Pot_B", ["Clay", "Band"], seed=319)
    lathe(m, POT_SIDES - 2, POT_B, jitter=0.005)
    for sy in (-1, 1):
        limb(m, [(0, sy * 0.17, 0.8), (0, sy * 0.25, 0.88), (0, sy * 0.24, 1.0), (0, sy * 0.08, 1.04)],
             [0.028, 0.028, 0.026, 0.026], "Clay", n=5)
    return [m.finish()] + lathe_hull("SM_Desert_Pot_B", 8, POT_B[:11])


# ---- wild west -----------------------------------------------------------------------------------------------------
def build_saloon():
    m = Mesh("SM_Desert_Saloon_Front", ["Wood", "Trim", "Sign", "Window", "Roof"], seed=321)
    HW, WT, WH = 4.0, 0.35, 5.2            # half width, wall thickness, wall height (eave)
    # clapboard wall: horizontal boards, each nudged in or out a little, flat back at x = -WT
    nb = 12
    bh = WH / nb
    for i in range(nb):
        dx = m.rnd.uniform(-0.015, 0.02)
        plank(m, (-WT / 2 + dx / 2, 0, bh * (i + 0.5)), (WT + dx, 2 * HW, bh * 1.02), "Wood", chamfer=0.03, jitter=0.0)
    # stepped false front above the eave, with the sign board on it
    prof = [(-HW, WH - 0.05), (HW, WH - 0.05), (HW, WH + 0.3), (3.0, WH + 0.3), (3.0, WH + 0.75), (2.4, WH + 0.75),
            (2.4, WH + 1.2), (-2.4, WH + 1.2), (-2.4, WH + 0.75), (-3.0, WH + 0.75), (-3.0, WH + 0.3), (-HW, WH + 0.3)]
    prism_x(m, [p for p in prof[::-1]], -WT, -0.02, "Wood")
    for y0, y1, z in ((-HW - 0.05, -2.95, WH + 0.3), (2.95, HW + 0.05, WH + 0.3), (-3.05, -2.35, WH + 0.75),
                      (2.35, 3.05, WH + 0.75), (-2.45, 2.45, WH + 1.2)):
        plank(m, (-WT / 2 + 0.02, (y0 + y1) / 2, z + 0.06), (WT + 0.1, y1 - y0, 0.12), "Trim")
    plank(m, (0.06, 0, WH + 0.62), (0.1, 4.0, 0.95), "Sign", chamfer=0.03)
    plank(m, (0.05, 0, WH + 0.62), (0.08, 4.25, 1.15), "Trim", chamfer=0.03)
    # corner boards
    for sy in (-1, 1):
        plank(m, (0.0, sy * (HW - 0.06), (WH + 0.3) / 2), (0.08, 0.16, WH + 0.3), "Trim")
    # doorway: dark opening, frame, two swing doors half open
    DW, DH = 0.75, 2.5
    plank(m, (0.02, 0, DH / 2 + PORCH_H), (0.04, 2 * DW, DH), "Trim", chamfer=0.01)
    for sy in (-1, 1):
        plank(m, (0.07, sy * (DW + 0.07), DH / 2 + PORCH_H + 0.05), (0.1, 0.14, DH + 0.1), "Wood", chamfer=0.02)
    plank(m, (0.07, 0, DH + PORCH_H + 0.1), (0.12, 2 * DW + 0.4, 0.16), "Wood", chamfer=0.02)
    for sy in (-1, 1):
        hinge = Vector((0.12, sy * (DW - 0.03), 0))
        ang = math.radians(28)                                           # swung open, out toward the porch
        xd = Vector((math.sin(ang), -sy * math.cos(ang), 0))             # from the hinge toward the middle
        for z0, z1, sl in ((0.75, 1.75, "Wood"),):
            c = hinge + xd * (DW * 0.46) + Vector((0, 0, PORCH_H + (z0 + z1) / 2))
            out = Vector((math.cos(ang), sy * math.sin(ang), 0)) * 0.035       # the door's outward face
            obox(m, c, xd, (0, 0, 1), (DW * 0.92, z1 - z0, 0.05), "Wood")
            for dz in (0.3, -0.3):
                obox(m, c + Vector((0, 0, dz)) + out, xd, (0, 0, 1), (DW * 0.8, 0.09, 0.03), "Trim")
            obox(m, c + out, xd, (0, 0, 1), (0.07, z1 - z0 - 0.1, 0.03), "Trim")
    # windows: glass with a frame and a cross bar
    def window(y, z, w, h):
        plank(m, (0.03, y, z), (0.04, w, h), "Window", chamfer=0.01, jitter=0.0)
        for dy, dz, sy, sz in ((0, h / 2 + 0.05, w + 0.24, 0.1), (0, -h / 2 - 0.06, w + 0.32, 0.12),
                               (-w / 2 - 0.05, 0, 0.1, h), (w / 2 + 0.05, 0, 0.1, h), (0, 0, 0.05, h), (0, 0, w, 0.05)):
            box(m, (0.06 if sy < w else 0.07, y + dy, z + dz), (0.06, sy, sz), "Trim")

    for sy in (-1, 1):
        window(sy * 2.45, PORCH_H + 1.55, 1.3, 1.3)
        window(sy * 2.45, 4.35, 0.85, 1.1)
    window(0, 4.35, 0.85, 1.1)
    # porch deck with a fascia, posts and a tin awning
    PX = 2.6
    plank(m, (PX / 2, 0, PORCH_H - 0.05), (PX, 2 * HW + 0.2, 0.1), "Wood", chamfer=0.02)
    for i in range(10):
        y = -HW - 0.1 + (2 * HW + 0.2) * (i + 0.5) / 10
        box(m, (PX - 0.1 + m.rnd.uniform(-0.01, 0.01), y, PORCH_H * 0.42), (0.06, (2 * HW + 0.2) / 10 - 0.03,
                                                                            PORCH_H * 0.8), "Trim")
    plank(m, (PX - 0.04, 0, PORCH_H - 0.12), (0.08, 2 * HW + 0.24, 0.16), "Trim")
    posts = (-3.75, -1.25, 1.25, 3.75)
    RZ0, RZ1, RX = 3.6, 3.15, PX + 0.2
    for y in posts:
        plank(m, (PX - 0.2, y, PORCH_H + (RZ1 - PORCH_H) / 2), (0.16, 0.16, RZ1 - PORCH_H), "Wood", chamfer=0.03)
        obox(m, (PX - 0.38, y, RZ1 - 0.2), (0.7, 0, -0.7), (0, 1, 0), (0.42, 0.06, 0.08), "Trim")
    plank(m, (PX - 0.2, 0, RZ1 - 0.05), (0.2, 2 * HW + 0.2, 0.16), "Trim")
    # corrugated awning: zig-zag across Y, sloping from the wall to the posts
    nc = 24
    rz = lambda x: RZ0 + (RZ1 - RZ0) * x / (PX - 0.2)
    tops, bots = [], []
    for i in range(nc + 1):
        y = -HW - 0.15 + (2 * HW + 0.3) * i / nc
        bump = 0.05 if i % 2 else 0.0
        tops.append([m.bm.verts.new((x, y, rz(x) + 0.08 + bump)) for x in (0.0, RX)])
        bots.append([m.bm.verts.new((x, y, rz(x) + 0.03 + bump)) for x in (0.0, RX)])
    for i in range(nc):
        a, b, c, d = tops[i], tops[i + 1], bots[i], bots[i + 1]
        m.face((a[0], a[1], b[1], b[0]), "Roof")
        m.face((c[0], d[0], d[1], c[1]), "Roof")
        m.face((a[1], c[1], d[1], b[1]), "Roof")
        m.face((a[0], b[0], d[0], c[0]), "Roof")
    m.face((tops[0][0], bots[0][0], bots[0][1], tops[0][1]), "Roof")
    m.face((tops[-1][0], tops[-1][1], bots[-1][1], bots[-1][0]), "Roof")
    cols = collision_hulls("SM_Desert_Saloon_Front", [
        box_pts((-WT, -HW, 0), (0.0, HW, WH + 1.2)),
        box_pts((0.0, -HW - 0.1, 0), (PX, HW + 0.1, PORCH_H - 0.01)),
        [(x, y, rz(x) + dz) for x in (0.0, RX) for y in (-HW - 0.1, HW + 0.1) for dz in (0.03, 0.1)]] +
        [box_pts((PX - 0.27, y - 0.07, PORCH_H), (PX - 0.13, y + 0.07, RZ1)) for y in posts])
    return [m.finish()] + cols


def build_wanted():
    m = Mesh("SM_Desert_Wanted_Board", ["Wood", "Paper", "Ink"], seed=323)
    for sy in (-1, 1):
        plank(m, (-0.04, sy * 0.66, 0.96), (0.12, 0.12, 1.92), "Wood", jitter=0.01)
    for i, z in enumerate((1.03, 1.33, 1.63)):
        plank(m, (0.03, m.rnd.uniform(-0.02, 0.02), z), (0.05, 1.5, 0.28), "Wood", chamfer=0.02, jitter=0.012)
    obox(m, (-0.02, 0, 1.95), (0.8, 0, 0.6), (0, 1, 0), (0.34, 1.66, 0.06), "Wood")   # little roof plank
    for y, z, roll, w, h in ((-0.4, 1.42, 4, 0.36, 0.48), (0.05, 1.45, -3, 0.36, 0.48), (0.46, 1.2, 6, 0.3, 0.4)):
        r = math.radians(roll)
        yd = Vector((0, math.cos(r), math.sin(r)))
        zd = Vector((0, -math.sin(r), math.cos(r)))
        c = Vector((0.065, y, z))
        obox(m, c, (1, 0, 0), yd, (0.01, w, h), "Paper")
        ink = lambda dy, dz, sw, sh, dx=0.008: obox(m, c + yd * dy + zd * dz + Vector((dx, 0, 0)), (1, 0, 0), yd,
                                                    (0.006, sw, sh), "Ink")
        ink(0, h * 0.37, w * 0.8, h * 0.1)                     # WANTED
        hull(m, [tuple(c + yd * (0.075 * math.cos(2 * math.pi * k / 7)) + zd * (0.04 + 0.085 * math.sin(2 * math.pi * k / 7))
                       + Vector((dx, 0, 0))) for k in range(7) for dx in (0.004, 0.011)], "Ink")   # face
        ink(0, -h * 0.22, w * 0.62, h * 0.05)
        ink(0, -h * 0.34, w * 0.44, h * 0.05)
    return [m.finish(), collision_box("SM_Desert_Wanted_Board", (0.16, 1.44, 2.0), (-0.02, 0, 1.0))]


def build_hitchrail():
    m = Mesh("SM_Desert_HitchRail", ["Wood", "Water"], seed=325)
    PX = -0.22
    for sy in (-1, 1):
        plank(m, (PX, sy * 1.35, 0.5), (0.15, 0.15, 1.0), "Wood", jitter=0.012)
    limb(m, [(PX, -1.5, 0.93), (PX + 0.01, -0.5, 0.9), (PX - 0.01, 0.5, 0.91), (PX, 1.5, 0.94)],
         [0.065, 0.06, 0.06, 0.065], "Wood", n=6)
    # trough on stubby legs, in front of the rail
    TX, TW, TL, TH, T = 0.2, 0.56, 2.3, 0.5, 0.05
    for sy in (-1, 1):
        plank(m, (TX, sy * (TL / 2 - 0.2), 0.06), (TW + 0.1, 0.12, 0.12), "Wood")
    z0 = 0.12
    plank(m, (TX, 0, z0 + T / 2), (TW, TL, T), "Wood")
    for sx in (-1, 1):
        obox(m, (TX + sx * (TW / 2 - T / 2) + sx * 0.015, 0, z0 + TH / 2), (1, 0, 0.06 * sx), (0, 1, 0), (T, TL, TH), "Wood")
    for sy in (-1, 1):
        plank(m, (TX, sy * (TL / 2 - T / 2), z0 + TH / 2), (TW + 0.04, T, TH), "Wood")
    for sx in (-1, 1):                             # iron-free bands are just darker planks: keep to the two slots
        plank(m, (TX + sx * (TW / 2 + 0.03), 0, z0 + TH - 0.05), (0.03, TL + 0.04, 0.07), "Wood")
    wl = add_ring(m, [(TX + 0.24, TL / 2 - T, z0 + TH - 0.08), (TX - 0.24, TL / 2 - T, z0 + TH - 0.08),
                      (TX - 0.24, -TL / 2 + T, z0 + TH - 0.08), (TX + 0.24, -TL / 2 + T, z0 + TH - 0.08)])
    wb = add_ring(m, [(x, y, z0 + T) for x, y, _ in [v.co for v in wl]])
    bridge(m, wb, wl, "Water")
    cap(m, wl, "Water")
    cap(m, wb, "Water", up=False)
    return [m.finish(), collision_box("SM_Desert_HitchRail", (0.82, 2.9, 0.98), (0.04, 0, 0.49))]


def fence_post(m, y, h):
    plank(m, (0, y, (h - 0.12) / 2), (0.26, 0.26, h - 0.12), "Post", chamfer=0.04, jitter=0.015)
    hull(m, [(x, y + yy, h - 0.13) for x in (-0.11, 0.11) for yy in (-0.11, 0.11)] +
         [(x * 0.45, y + yy * 0.45, h + 0.02) for x in (-0.11, 0.11) for yy in (-0.11, 0.11)], "Post")


def build_arena_fence():
    m = Mesh("SM_Desert_ArenaFence", ["Post", "Rail"], seed=327)
    fence_post(m, -2.0, FENCE_H + 0.12)
    fence_post(m, 0.0, FENCE_H + 0.06)
    for z in (0.42, 0.92, 1.42):
        tilt = m.rnd.uniform(-0.03, 0.03)
        obox(m, (0.165, 0.0, z + m.rnd.uniform(-0.02, 0.02)), (0, 1, tilt), (1, 0, 0), (3.98, 0.07, 0.24), "Rail")
        # a little chamfer look: a narrow plank lip on top of each rail
        obox(m, (0.14, 0.0, z + 0.13), (0, 1, tilt), (1, 0, 0), (3.94, 0.04, 0.03), "Rail")
    return [m.finish(), collision_box("SM_Desert_ArenaFence", (0.3, 4.0, FENCE_H), (0.05, 0, FENCE_H / 2))]


def build_arena_post():
    m = Mesh("SM_Desert_ArenaPost", ["Post"], seed=329)
    fence_post(m, 0.0, FENCE_H + 0.1)
    return [m.finish(), collision_box("SM_Desert_ArenaPost", (0.24, 0.24, FENCE_H), (0, 0, FENCE_H / 2))]


def build_cow_skull():
    m = Mesh("SM_Desert_CowSkull", ["Bone", "Socket"], seed=331)
    pts = blob(m.rnd, (-0.05, 0, 0.13), (0.13, 0.15, 0.12), n=16, rough=0.06, zmin=0.0)
    pts += [(0.1, y, z) for y in (-0.09, 0.09) for z in (0.02, 0.17)]
    pts += [(0.25, y, z) for y in (-0.06, 0.06) for z in (0.0, 0.085)]
    hull(m, pts, "Bone")
    for sy in (-1, 1):
        # eye sockets: dark lenses half buried in the front of the cranium
        hull(m, blob(m.rnd, (0.03, sy * 0.085, 0.18), (0.05, 0.045, 0.04), n=10, rough=0.05), "Socket")
        # nostrils
        hull(m, blob(m.rnd, (0.255, sy * 0.03, 0.055), (0.02, 0.017, 0.022), n=8, rough=0.05), "Socket")
        # horns: out to the side, curling up and forward
        limb(m, [(-0.08, sy * 0.1, 0.2), (-0.08, sy * 0.22, 0.2), (-0.06, sy * 0.31, 0.23), (-0.02, sy * 0.36, 0.29),
                 (0.03, sy * 0.36, 0.35)], [0.058, 0.048, 0.034, 0.022, 0.006], "Bone", n=5)
    # a brow ridge between the eyes
    hull(m, blob(m.rnd, (0.0, 0, 0.23), (0.05, 0.1, 0.03), n=10, rough=0.05), "Bone")
    return [m.finish()]


def build_tumbleweed():
    m = Mesh("SM_Desert_Tumbleweed", ["Twig", "Core"], seed=333)
    R = 0.42
    golden = math.pi * (3 - math.sqrt(5))
    n = 7
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(1 - z * z)
        ax = (rr * math.cos(golden * i), rr * math.sin(golden * i), z)
        off = Vector((m.rnd.uniform(-0.03, 0.03), m.rnd.uniform(-0.03, 0.03), m.rnd.uniform(-0.03, 0.03)))
        ring_tube(m, off, ax, R * m.rnd.uniform(0.86, 1.02), "Twig", seg=7, r=TWIG_R, sides=4, wobble=0.13)
    for i in range(2):
        ax = (m.rnd.uniform(-1, 1), m.rnd.uniform(-1, 1), m.rnd.uniform(-1, 1))
        ring_tube(m, (0, 0, 0), ax, R * 0.6, "Twig", seg=5, r=TWIG_R * 0.9, sides=4, wobble=0.1)
    # a dark tangle at the heart so the ball reads as dense, not as an empty cage
    hull(m, blob(m.rnd, (0, 0, 0), (0.24, 0.24, 0.22), n=12, rough=0.15), "Core")
    return [m.finish(), *collision_hulls("SM_Desert_Tumbleweed", [blob(m.rnd, (0, 0, 0), (0.37, 0.37, 0.37), n=16,
                                                                        rough=0.0)])]


def build_mesa():
    m = Mesh("SM_Desert_Mesa", ["Rock", "Band", "Top"], seed=335)
    nv = 9
    base = []
    for i in range(nv):
        a = 2 * math.pi * i / nv + m.rnd.uniform(-0.15, 0.15)
        r = m.rnd.uniform(1.55, 2.1)
        base.append((r * math.cos(a) * 1.08, r * math.sin(a) * 0.92))
    # (z bottom, z top, scale, centre shift, slot): strata that step in, a soft clay band, a wider cap rock
    tiers = [(0.0, 0.55, 1.28, (0.0, 0.0), "Rock"), (0.5, 2.0, 1.0, (0.05, 0.0), "Rock"),
             (1.95, 2.55, 0.9, (0.12, -0.05), "Band"), (2.5, 4.1, 0.82, (0.1, -0.1), "Rock"),
             (4.05, 4.55, 0.7, (0.12, -0.08), "Band"), (4.5, 5.5, 0.88, (0.15, -0.12), "Rock")]
    sets = []
    for k, (z0, z1, s, (ox, oy), sl) in enumerate(tiers):
        jit = [1 + m.rnd.uniform(-0.1, 0.1) for _ in base]
        lo = [(ox + x * s * j, oy + y * s * j) for (x, y), j in zip(base, jit)]
        top_k = 0.72 if k == 0 else (0.93 if k != len(tiers) - 1 else 1.02)
        hi = [(ox + x * s * j * top_k * (1 + m.rnd.uniform(-0.05, 0.05)),
               oy + y * s * j * top_k * (1 + m.rnd.uniform(-0.05, 0.05))) for (x, y), j in zip(base, jit)]
        mid = [(ox + x * s * j * (1 + top_k) / 2 * 1.04, oy + y * s * j * (1 + top_k) / 2 * 1.04)
               for (x, y), j in zip(base, jit)]
        zt = [z1 + m.rnd.uniform(-0.1, 0.1) for _ in base]
        pts = [(x, y, z0 - 0.02) for x, y in lo] + [(x, y, (z0 + zt[i]) / 2) for i, (x, y) in enumerate(mid)][::2] + \
              [(x, y, zt[i]) for i, (x, y) in enumerate(hi)]
        hull(m, pts, sl)
        sets.append(pts)
    # sandy top, set into the cap rock
    top = sets[-1][-nv:]
    cz = sum(p[2] for p in top) / nv
    hull(m, [(x * 0.92 + 0.15 * 0.08, y * 0.92, cz - 0.15) for x, y, z in top] +
         [(x * 0.62 + 0.06, y * 0.62 - 0.05, cz + 0.22 + m.rnd.uniform(-0.05, 0.05)) for x, y, z in top[::2]], "Top")
    # fallen boulders round the foot
    for i in (0, 3, 6):
        x, y = base[i]
        hull(m, blob(m.rnd, (x * 1.5, y * 1.5, 0.3), (0.7, 0.6, 0.55), n=12, rough=0.15, zmin=0.0), "Rock")
    shrink = lambda pts: [(x * 0.95, y * 0.95, z) for x, y, z in pts]
    cols = collision_hulls("SM_Desert_Mesa", [shrink(sets[0] + sets[1] + sets[2]), shrink(sets[3] + sets[4] + sets[5])])
    return [m.finish()] + cols


# ---- registry ------------------------------------------------------------------------------------------------------
CACTUS = {"Body": mi("PropLeafMid"), "Rib": mi("PropLeafDark")}

ASSETS = [
    Asset("SM_Desert_Cactus_A", build_cactus_a, dict(CACTUS, Flower=mi("PropPink"))),
    Asset("SM_Desert_Cactus_B", build_cactus_b, CACTUS),
    Asset("SM_Desert_Cactus_C", build_cactus_c, {"Body": mi("PropLeafLight"), "Fruit": mi("PropPink")}),
    Asset("SM_Desert_Dune_A", build_dune, {"Sand": mi("PropSand"), "Shade": mi("PropSandDark")}),
    Asset("SM_Desert_Parasol", build_parasol, {"Pole": mi("PropWoodMid"), "Canvas": mi("PropTeal"),
                                               "Fringe": mi("PropYellow")}),
    Asset("SM_Desert_Stall", build_stall, {"Wood": mi("PropWoodLight"), "Cloth": mi("PropPurple"),
                                           "Stripe": mi("PropYellow"), "Goods": mi("PropOrange"), "Pot": mi("PropClay")}),
    Asset("SM_Desert_Rug_Flat", build_rug_flat, {"Rug": mi("PropRed"), "Border": mi("PropYellow"),
                                                 "Pattern": mi("PropBlue")}),
    Asset("SM_Desert_Rug_Rolled", build_rug_rolled, {"RugA": mi("PropRed"), "RugB": mi("PropTeal"),
                                                     "RugC": mi("PropPurple")}),
    Asset("SM_Desert_Pot_A", build_pot_a, {"Clay": mi("PropClay"), "Band": mi("PropTeal")}),
    Asset("SM_Desert_Pot_B", build_pot_b, {"Clay": mi("PropStoneWarm"), "Band": mi("PropBlue")}),
    Asset("SM_Desert_Saloon_Front", build_saloon, {"Wood": mi("PropWoodLight"), "Trim": mi("PropWoodDark"),
                                                   "Sign": mi("PropYellow"), "Window": mi("PropWindow"),
                                                   "Roof": mi("PropRust")}),
    Asset("SM_Desert_Wanted_Board", build_wanted, {"Wood": mi("PropWoodMid"), "Paper": mi("PropCanvas"),
                                                   "Ink": mi("PropWoodDark")}),
    Asset("SM_Desert_HitchRail", build_hitchrail, {"Wood": mi("PropWoodMid"), "Water": mi("PropWater")}),
    Asset("SM_Desert_ArenaFence", build_arena_fence, {"Post": mi("PropWoodMid"), "Rail": mi("PropWoodLight")}),
    Asset("SM_Desert_ArenaPost", build_arena_post, {"Post": mi("PropWoodMid")}),
    Asset("SM_Desert_CowSkull", build_cow_skull, {"Bone": mi("PropPlasterWhite"), "Socket": mi("PropBlack")}),
    Asset("SM_Desert_Tumbleweed", build_tumbleweed, {"Twig": mi("PropThatch"), "Core": mi("PropWoodLight")}),
    Asset("SM_Desert_Mesa", build_mesa, {"Rock": mi("PropStoneWarm"), "Band": mi("PropClay"), "Top": mi("PropSand")}),
]

NO_COLLISION = ["SM_Desert_Rug_Flat", "SM_Desert_CowSkull"]
