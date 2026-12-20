"""Beach and tropical cove props: general purpose pack for High and Dry, the Tide Turner board, the pier arcade, Sumo
island dressing and sea-side race courses. Front faces +X. Origin at the centre of the foot (z = 0) unless said.

  * SM_Beach_Palm_A          curved coconut palm, 6 fronds, 3 coconuts. ~5.7 x 5.9 x 8 m (foot sunk 0.16 m).
        Collision: 2 trunk hulls.
  * SM_Beach_Palm_B          straight tall palm, 7 drooping fronds, 4 coconuts. ~5 x 5 x 10 m. Collision: 2 trunk hulls.
  * SM_Beach_Palm_C          short bushy palm sprout on a stump, fronds from 0.3 m. ~2.3 x 2.3 x 1.3 m. No collision.
  * SM_Beach_Sandcastle_Low  4 squat bucket towers and walls, number plaque facing +X. ~1.7 x 1.7 x 1.0 m. 1 hull.
  * SM_Beach_Sandcastle_Tall central keep with flag, 4 towers, number plaque facing +X. ~2.1 x 2.1 x 2.3 m. 2 hulls.
        The plaque is one flat quad facing +X (slot "Plaque") so a score can be painted on it.
  * SM_Beach_Mound_A         low sand mound a ball rolls over. ~3 x 2.5 x 0.5 m. 1 hull, a hair inside.
  * SM_Beach_Starfish        chunky five-arm starfish, pickup size. ~0.45 x 0.47 x 0.14 m. Origin at its CENTRE
        (so a pickup spins round it; lift 0.06 m to lay it on the ground). No collision.
  * SM_Beach_Shell_A         scallop shell, hinge at -X, fan opening to +X. ~0.4 x 0.5 x 0.14 m. No collision.
  * SM_Beach_Crab            cartoon crab with raised claws (body, two claws as separate pieces). ~0.7 x 0.8 x 0.5 m.
        1 box.
  * SM_Beach_LifeguardTower  hut on stilts, ladder up the front (+X), red cross and band, flag. ~3.3 x 2.2 x 4.9 m.
        4 hulls (hut and deck, ladder, two stilt pairs: a ball can roll under along X).
  * SM_Beach_Umbrella        striped umbrella tilted on a pole. ~2.2 x 2.2 x 2.7 m (pole sunk 0.1 m). Origin at the pole foot. 2 hulls.
  * SM_Beach_Hut             striped beach hut, gable and door facing +X. ~2.8 x 2.9 x 3.4 m. 1 box.
  * SM_Beach_Towel           striped towel with a bucket and spade. ~1.8 x 1.0 x 0.35 m. No collision.
  * SM_Beach_Shore_Edge      4 m (along Y) shoreline strip: wet sand (-X) to foam lip to shallow water (+X). 3 m deep.
        Origin at the centre on the 0 m water line; the water is flat at z = 0. Tiles along Y. No collision.
  * SM_Beach_Driftwood       bleached log with a branch fork. ~2.8 x 1.1 x 0.5 m. 2 hulls.
  * SM_Beach_Deckchair       striped canvas deckchair facing +X. ~1.1 x 0.65 x 0.95 m. 1 hull.
  * SM_Beach_Surfboard       surfboard stuck upright in the sand, face to +X, red stripe and nose, teal fin.
        ~0.4 x 0.6 x 2.0 m (0.35 m buried). 1 hull, leaning with the board.
"""
import math
from kit_lib import *
from props_palette import mi
from mathutils import Matrix
from magma import hull, blob, obox
from dock import loft, beam
from graveyard import limb

# TUNE
SEG = 6                 # sides of palm trunks, poles and logs (chunky)
TRUNK_SEG_LEN = 0.75    # palm trunk segment length, m
FROND_ROWS = 7          # rows along a palm frond (notched every other row)
NOTCH = 0.42            # frond width on notch rows, as a fraction of the full width
CASTLE_BEVEL = 0.03     # chamfer on sandcastle blocks
SHORE_LEN, SHORE_DEPTH = 4.0, 3.0   # shore strip: length along Y (tiles), depth along X
SHORE_COLS = 12         # shore columns along Y (periodic, so strips tile)


# ---- helpers -------------------------------------------------------------------------------------------------------
def frames(pts):
    """Parallel-transport frames (tangent, u, v) along a polyline: rings do not twist round a bend."""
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


def tube(m, pts, radii, bands, n=SEG, cap0=None, cap1=None, turn=0.0, squash=1.0):
    """Round bar along a polyline. bands[i] = slot of the band from ring i to ring i+1; caps default to the end bands.
    squash < 1 flattens the section along v (logs lying down)."""
    loops = []
    for (p, d, u, v), r in zip(frames(pts), radii):
        loops.append(add_ring(m, [p + (u * math.cos(math.radians(turn) + 2 * math.pi * k / n)
                                       + v * squash * math.sin(math.radians(turn) + 2 * math.pi * k / n)) * r
                                  for k in range(n)]))
    cap(m, loops[0], cap0 or bands[0], up=False)
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], bands[i])
    cap(m, loops[-1], cap1 or bands[-1])
    return loops


def bezier(p0, p1, p2, t):
    p0, p1, p2 = Vector(p0), Vector(p1), Vector(p2)
    return p0 * (1 - t) ** 2 + p1 * 2 * (1 - t) * t + p2 * t * t


def palm_trunk(m, p0, p1, p2, r0, r1):
    """Segmented palm trunk along a quadratic curve: each segment tapers, then flares into a ring collar."""
    length = sum((bezier(p0, p1, p2, (i + 1) / 40) - bezier(p0, p1, p2, i / 40)).length for i in range(40))
    nseg = max(3, round(length / TRUNK_SEG_LEN))
    pts, radii, bands = [], [], []
    for s in range(nseg):
        r = r0 + (r1 - r0) * s / (nseg - 1)
        for f, k, slot in ((0.0, 1.0, "Trunk"), (0.72, 0.86, "Trunk"), (0.86, 1.12, "Ring"), (0.97, 1.08, "Ring")):
            pts.append(bezier(p0, p1, p2, (s + f) / nseg))
            radii.append(r * k)
            bands.append(slot)
    pts.append(bezier(p0, p1, p2, 1.0))
    radii.append(r1 * 0.8)
    bands.append("Ring")
    pts[0] = Vector(pts[0]) - Vector((0, 0, 0.15))          # sink the foot a little into the sand
    radii[0] *= 1.15
    tube(m, pts, radii, bands[:-1], cap0="Trunk", cap1="Ring", turn=m.rnd.uniform(0, 60))
    return pts, radii


def frond(m, base, yaw, length, lift, droop, width, slot, roll=0.0):
    """One thick palm leaf: arches out and down, with notched (leaflet) edges and a ridge along the top."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    out = Vector((ca, sa, 0))
    side = Vector((-sa, ca, 0))
    rows = []
    n = FROND_ROWS
    for i in range(n + 1):
        t = i / n
        c = Vector(base) + out * (length * t) + Vector((0, 0, lift * math.sin(t * math.pi * 0.75) - droop * t * t))
        w = width * math.sin(math.pi * min(0.97, 0.12 + 0.88 * t)) ** 0.6
        if i % 2 == 1 and 0 < i < n:
            w *= NOTCH
        if i == n:
            rows.append([m.bm.verts.new(c)] * 4)
            continue
        th = 0.05 + 0.05 * (1 - t)
        sag = w * (0.22 + roll * t)                                   # edges hang below the ridge: a V
        tilt = side * w
        rows.append([m.bm.verts.new(c + tilt + Vector((0, 0, -sag + roll * w * 0.4))),
                     m.bm.verts.new(c + Vector((0, 0, th))),
                     m.bm.verts.new(c - tilt + Vector((0, 0, -sag - roll * w * 0.4))),
                     m.bm.verts.new(c - Vector((0, 0, th)))])
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(4):
            if b[k] is b[(k + 1) % 4]:
                m.face([a[k], a[(k + 1) % 4], b[k]], slot)
            else:
                m.face([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]], slot)
    m.face(rows[0], slot)


def crown(m, top, n_fronds, length, width, slot, lift=0.7, droop=1.9, yaw0=0.0):
    for k in range(n_fronds):
        yaw = yaw0 + 2 * math.pi * k / n_fronds + m.rnd.uniform(-0.18, 0.18)
        frond(m, top, yaw, length * m.rnd.uniform(0.88, 1.08), lift * m.rnd.uniform(0.7, 1.25),
              droop * m.rnd.uniform(0.8, 1.15), width, slot, roll=m.rnd.uniform(-0.25, 0.25))


def trunk_hulls(name, pts, radii, groups):
    """Convex hulls over runs of the trunk's points, a little inside the visual."""
    sets = []
    for a, b in groups:
        s = []
        for p, r in zip(pts[a:b], radii[a:b]):
            p = Vector(p)
            for k in range(6):
                ang = 2 * math.pi * k / 6
                s.append((p.x + 0.8 * r * math.cos(ang), p.y + 0.8 * r * math.sin(ang), max(0.0, p.z)))
        sets.append(s)
    return collision_hulls(name, sets)


# ---- palms ---------------------------------------------------------------------------------------------------------
PALM_SLOTS = {"Trunk": mi("PropWoodLight"), "Ring": mi("PropWoodMid"), "Frond": mi("PropLeafLight"),
              "Coconut": mi("PropWoodDark")}


def build_palm_a():
    m = Mesh("SM_Beach_Palm_A", ["Trunk", "Ring", "Frond", "Coconut"], seed=101)
    pts, radii = palm_trunk(m, (0, 0, 0), (-0.2, 0, 4.2), (1.5, 0.3, 7.0), 0.3, 0.19)
    top = Vector(pts[-1])
    hull(m, blob(m.rnd, top + Vector((0, 0, 0.05)), (0.3, 0.3, 0.22), n=10, rough=0.1), "Ring")
    crown(m, top + Vector((0, 0, 0.12)), 6, 3.1, 0.62, "Frond", yaw0=0.3, lift=1.0, droop=1.8)
    for k in range(3):                                        # coconut cluster under the crown
        a = 2 * math.pi * k / 3 + 0.4
        c = top + Vector((0.3 * math.cos(a), 0.3 * math.sin(a), -0.3 - 0.06 * k))
        hull(m, blob(m.rnd, c, (0.2, 0.2, 0.19), n=10, rough=0.08), "Coconut")
    cols = trunk_hulls("SM_Beach_Palm_A", pts, radii, [(0, len(pts) // 2 + 1), (len(pts) // 2, len(pts))])
    return [m.finish()] + cols


def build_palm_b():
    m = Mesh("SM_Beach_Palm_B", ["Trunk", "Ring", "Frond", "Coconut"], seed=103)
    pts, radii = palm_trunk(m, (0, 0, 0), (0.15, -0.1, 5.0), (0.35, -0.15, 9.2), 0.32, 0.2)
    top = Vector(pts[-1])
    hull(m, blob(m.rnd, top + Vector((0, 0, 0.05)), (0.3, 0.3, 0.22), n=10, rough=0.1), "Ring")
    crown(m, top + Vector((0, 0, 0.12)), 7, 2.7, 0.66, "Frond", yaw0=1.1, lift=0.6, droop=2.3)
    for k in range(4):                                        # a heavier coconut bunch than Palm_A
        a = 2 * math.pi * k / 4 + 0.2
        c = top + Vector((0.28 * math.cos(a), 0.28 * math.sin(a), -0.28 - 0.08 * (k % 2)))
        hull(m, blob(m.rnd, c, (0.19, 0.19, 0.18), n=10, rough=0.08), "Coconut")
    cols = trunk_hulls("SM_Beach_Palm_B", pts, radii, [(0, len(pts) // 2 + 1), (len(pts) // 2, len(pts))])
    return [m.finish()] + cols


def build_palm_c():
    m = Mesh("SM_Beach_Palm_C", ["Frond", "Base"], seed=107)
    loft(m, 6, [(0.34, -0.05, "Base"), (0.28, 0.16, "Base"), (0.12, 0.36, "Base")], turn=15)
    for k in range(7):                                        # outer ring, low and wide
        yaw = 2 * math.pi * k / 7 + m.rnd.uniform(-0.15, 0.15)
        frond(m, (0, 0, 0.3), yaw, m.rnd.uniform(1.1, 1.3), m.rnd.uniform(0.55, 0.7), m.rnd.uniform(0.5, 0.7), 0.3,
              "Frond", roll=m.rnd.uniform(-0.2, 0.2))
    for k in range(3):                                        # three young fronds standing up in the middle
        yaw = 2 * math.pi * k / 3 + 0.5
        frond(m, (0, 0, 0.38), yaw, 0.6, 0.9, 0.3, 0.2, "Frond")
    return [m.finish()]


# ---- sandcastles ---------------------------------------------------------------------------------------------------
CASTLE_SLOTS_LOW = {"Sand": mi("PropSand"), "Shade": mi("PropSandDark"), "Plaque": mi("PropWhite"),
                    "Flag": mi("PropRed")}
CASTLE_SLOTS_TALL = dict(CASTLE_SLOTS_LOW, Flag=mi("PropBlue"))


def bucket_tower(m, x, y, r, h, merlons=6, z0=0.0):
    """A bucket-moulded tower: wide foot, narrow top, a groove band, little battlements. h = top height."""
    t = m.rnd.uniform(0, 30)
    hh = h - z0
    loft(m, 8, [(r * 1.12, z0 - 0.02, "Sand"), (r * 1.0, z0 + hh * 0.45, "Shade"), (r * 0.93, z0 + hh * 0.53, "Sand"),
                (r * 0.86, h, "Sand"), (r * 0.6, h, "Shade"), (r * 0.6, h - 0.06, "Shade")], centre=(x, y), turn=t)
    for k in range(merlons):
        a = math.radians(t) + 2 * math.pi * (k + 0.5) / merlons
        rr = r * 0.73
        obox(m, (x + rr * math.cos(a), y + rr * math.sin(a), h + 0.06), (math.cos(a), math.sin(a), 0),
             (-math.sin(a), math.cos(a), 0), (r * 0.26, r * 0.42, 0.13), "Sand")


def castle_wall(m, a, b, h, thick):
    a, b = Vector(a), Vector(b)
    d = (b - a)
    xd = d.normalized()
    yd = Vector((-xd.y, xd.x, 0))
    obox(m, ((a + b) / 2) + Vector((0, 0, h / 2 - 0.02)), xd, yd, (d.length, thick, h + 0.04), "Sand")
    n = max(2, int(d.length / 0.18))
    for k in range(n):
        if k % 2 == 0:
            p = a.lerp(b, (k + 0.5) / n)
            obox(m, p + Vector((0, 0, h + 0.05)), xd, yd, (d.length / n * 0.95, thick * 0.9, 0.1), "Sand")


def plaque(m, x, y, z, w, h):
    """Number plaque: a sand frame and one flat +X quad (painted score)."""
    chamfer_box(m, (x - 0.01, y, z), (0.06, w + 0.08, h + 0.08), 0.015, "Shade")
    m.one_sided([(x + 0.021, y - w / 2, z - h / 2), (x + 0.021, y + w / 2, z - h / 2),
                 (x + 0.021, y + w / 2, z + h / 2), (x + 0.021, y - w / 2, z + h / 2)], "Plaque", (1, 0, 0))


def flag(m, x, y, z, h, slot):
    beam(m, (x, y, z - 0.05), (x, y, z + h), 0.018, "Shade", n=4)
    v = [m.bm.verts.new(p) for p in [(x, y + 0.01, z + h - 0.02), (x, y + 0.3, z + h - 0.1), (x, y + 0.01, z + h - 0.2)]]
    v2 = [m.bm.verts.new((p.co.x + 0.025, p.co.y, p.co.z)) for p in v]
    m.face(v[::-1], slot)
    m.face(v2, slot)
    for i in range(3):
        m.face([v[i], v[(i + 1) % 3], v2[(i + 1) % 3], v2[i]], slot)


def castle_base(m, r, h):
    loft(m, 9, [(r * 1.08, -0.03, "Shade"), (r, h * 0.6, "Sand"), (r * 0.94, h, "Sand")], turn=10)


def build_castle_low():
    m = Mesh("SM_Beach_Sandcastle_Low", ["Sand", "Shade", "Plaque", "Flag"], seed=111)
    castle_base(m, 0.82, 0.12)
    c = 0.5
    corners = [(c, c), (-c, c), (-c, -c), (c, -c)]
    for x, y in corners:
        bucket_tower(m, x, y, 0.24, 0.62 + m.rnd.uniform(-0.04, 0.05), merlons=5)
    for i in range(4):
        x0, y0 = corners[i]
        x1, y1 = corners[(i + 1) % 4]
        castle_wall(m, (x0, y0, 0.1), (x1, y1, 0.1), 0.38, 0.14)
    hull(m, blob(m.rnd, (0, 0, 0.3), (0.42, 0.42, 0.28), n=12, rough=0.08, zmin=0.1), "Sand")   # courtyard heap
    chamfer_box(m, (0.565, 0.0, 0.33), (0.05, 0.22, 0.26), 0.02, "Shade")   # gate
    plaque(m, 0.6, 0.0, 0.66, 0.34, 0.24)
    flag(m, c, c, 0.68, 0.3, "Flag")
    cols = collision_hulls("SM_Beach_Sandcastle_Low", [[(x * 0.76, y * 0.76, z) for x in (-1, 1) for y in (-1, 1)
                                                        for z in (0.0, 0.62)]])
    return [m.finish()] + cols


def build_castle_tall():
    m = Mesh("SM_Beach_Sandcastle_Tall", ["Sand", "Shade", "Plaque", "Flag"], seed=113)
    castle_base(m, 1.0, 0.14)
    c = 0.66
    corners = [(c, c), (-c, c), (-c, -c), (c, -c)]
    for x, y in corners:
        bucket_tower(m, x, y, 0.26, 0.78 + m.rnd.uniform(-0.04, 0.06))
    for i in range(4):
        x0, y0 = corners[i]
        x1, y1 = corners[(i + 1) % 4]
        castle_wall(m, (x0, y0, 0.12), (x1, y1, 0.12), 0.42, 0.14)
    # the keep: a square block, a bucket tower on top
    chamfer_box(m, (0, 0, 0.55), (0.86, 0.86, 0.9), CASTLE_BEVEL, "Sand", jitter=0.012)
    for k in range(4):
        a = k * math.pi / 2
        for j in (-1, 1):
            obox(m, (0.38 * math.cos(a) - j * 0.27 * math.sin(a), 0.38 * math.sin(a) + j * 0.27 * math.cos(a), 1.04),
                 (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0.12, 0.2, 0.12), "Sand")
    chamfer_box(m, (0.44, 0, 0.96), (0.04, 0.86, 0.06), 0.01, "Shade")      # groove under the battlements
    bucket_tower(m, 0, 0, 0.3, 1.6, merlons=6, z0=1.0)
    plaque(m, 0.45, 0.0, 0.58, 0.4, 0.28)
    chamfer_box(m, (0.73, 0.0, 0.3), (0.05, 0.24, 0.3), 0.02, "Shade")      # gate in the front wall
    flag(m, 0, 0, 1.9, 0.38, "Flag")
    cols = collision_hulls("SM_Beach_Sandcastle_Tall", [
        [(x * 0.9, y * 0.9, z) for x in (-1, 1) for y in (-1, 1) for z in (0.0, 0.7)],
        [(x * 0.4, y * 0.4, z) for x in (-1, 1) for y in (-1, 1) for z in (0.7, 1.9)]])
    return [m.finish()] + cols


# ---- mound ---------------------------------------------------------------------------------------------------------
def build_mound():
    m = Mesh("SM_Beach_Mound_A", ["Sand", "Shade"], seed=117)
    rx, ry, h, n = 1.5, 1.25, 0.5, 12
    fr = [1.0, 0.82, 0.55, 0.25]
    rings = []
    for j, s in enumerate(fr):
        z = h * (math.cos(math.pi * s) + 1) / 2
        rings.append(add_ring(m, [(rx * s * (1 + m.rnd.uniform(-0.06, 0.06)) * math.cos(2 * math.pi * (i + 0.5 * j) / n),
                                   ry * s * (1 + m.rnd.uniform(-0.06, 0.06)) * math.sin(2 * math.pi * (i + 0.5 * j) / n),
                                   max(0.0, z + (m.rnd.uniform(-0.025, 0.025) if j else 0.0))) for i in range(n)]))
    for j in range(len(rings) - 1):                           # offset rings: triangle bands, big facets
        a, b = rings[j], rings[j + 1]
        for i in range(n):
            sl = "Shade" if j == 0 else "Sand"
            m.face([a[i], a[(i + 1) % n], b[i]], sl)
            m.face([a[(i + 1) % n], b[(i + 1) % n], b[i]], sl)
    peak = m.bm.verts.new((0.05, -0.03, h))
    for i in range(n):
        m.face([rings[-1][i], rings[-1][(i + 1) % n], peak], "Sand")
    cap(m, rings[0], "Shade", up=False)
    pts = [(v.co.x * 0.97, v.co.y * 0.97, v.co.z * 0.92) for r in rings[1:] for v in r] + \
          [(v.co.x * 0.95, v.co.y * 0.95, 0.0) for v in rings[0]] + [(0.05, -0.03, h * 0.92)]
    return [m.finish(), *collision_hulls("SM_Beach_Mound_A", [pts])]


# ---- small things --------------------------------------------------------------------------------------------------
def build_starfish():
    m = Mesh("SM_Beach_Starfish", ["Body", "Dots"], seed=121)
    arms, R, r_in = 5, 0.25, 0.1
    zc = -0.06
    top_c = m.bm.verts.new((0, 0, zc + 0.12))
    bot_c = m.bm.verts.new((0, 0, zc))
    ring = []
    for k in range(arms * 2):
        a = math.pi * k / arms
        tip = k % 2 == 0
        r = R * m.rnd.uniform(0.93, 1.03) if tip else r_in
        z = zc + (0.035 if tip else 0.075)
        ring.append((r * math.cos(a), r * math.sin(a), z))
    up = add_ring(m, ring)
    low = add_ring(m, [(x * 0.92, y * 0.92, zc + (0.0 if i % 2 else 0.012)) for i, (x, y, z) in enumerate(ring)])
    n = len(up)
    for i in range(n):
        m.face([up[i], up[(i + 1) % n], top_c], "Body")
        m.face([low[(i + 1) % n], low[i], bot_c], "Body")
    bridge(m, low, up, "Body")
    for k in range(arms):                                     # bumps along each arm
        a = 2 * math.pi * k / arms
        for t, s in ((0.38, 0.028), (0.66, 0.022)):
            rr = R * t
            z = zc + 0.12 - (0.12 - 0.035) * (rr / R) - 0.012
            loft(m, 5, [(s, z, "Dots"), (s * 0.75, z + s * 0.55, "Dots"), (s * 0.2, z + s * 0.8, "Dots")],
                 centre=(rr * math.cos(a), rr * math.sin(a)), turn=math.degrees(a))
    loft(m, 5, [(0.04, zc + 0.11, "Dots"), (0.03, zc + 0.13, "Dots"), (0.01, zc + 0.138, "Dots")], turn=18)
    return [m.finish()]


def build_shell():
    m = Mesh("SM_Beach_Shell_A", ["Shell", "Ridge"], seed=123)
    ribs, rows = 7, 4
    spread = math.radians(96)
    hinge = Vector((-0.17, 0, 0.0))
    R = 0.33
    cols = ribs * 2 + 1
    grid = []
    for j in range(1, rows + 1):
        t = j / rows
        row = []
        for i in range(cols):
            a = -spread / 2 + spread * i / (cols - 1)
            rr = R * t * (1.0 + (0.05 if i % 2 == 1 else 0.0) * t)
            dome = 0.13 * math.sin(math.pi * (0.25 + 0.6 * t)) * math.cos(a * 0.9) + (0.022 * t if i % 2 == 1 else 0.0)
            row.append(m.bm.verts.new(hinge + Vector((rr * math.cos(a), rr * math.sin(a), dome))))
        grid.append(row)
    tip = m.bm.verts.new(hinge + Vector((0, 0, 0.03)))
    for i in range(cols - 1):
        m.face([tip, grid[0][i], grid[0][i + 1]], "Shell" if i % 2 == 0 else "Ridge")
        for j in range(rows - 1):
            m.face([grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]], "Shell" if i % 2 == 0 else "Ridge")
    # flat underside: the rim dropped to z = 0
    outer = grid[-1]
    low = [m.bm.verts.new((v.co.x, v.co.y, 0.0)) for v in outer]
    for i in range(cols - 1):
        m.face([outer[i + 1], outer[i], low[i], low[i + 1]], "Shell")
    side0 = [tip] + [grid[j][0] for j in range(rows)]
    side1 = [tip] + [grid[j][cols - 1] for j in range(rows)]
    lo_tip = m.bm.verts.new((hinge.x, hinge.y, 0.0))
    for side, lo_end in ((side0, low[0]), (side1, low[-1])):
        lows = [lo_tip] + [m.bm.verts.new((v.co.x, v.co.y, 0.0)) for v in side[1:-1]] + [lo_end]
        for k in range(len(side) - 1):
            m.face([side[k], side[k + 1], lows[k + 1], lows[k]], "Shell")
        side.append(None)
        side[-1] = lows
    bottom = [lo_tip] + side0[-1][1:-1] + low + side1[-1][1:-1][::-1]
    m.face(bottom, "Shell")
    # hinge ears
    for s in (-1, 1):
        hull(m, [hinge + Vector(p) for p in [(0.0, 0.0, 0.0), (0.0, 0.0, 0.035), (-0.05, s * 0.045, 0.0),
                                              (-0.05, s * 0.045, 0.03), (0.05, s * 0.08, 0.0), (0.04, s * 0.075, 0.03),
                                              (-0.04, s * 0.09, 0.0), (-0.04, s * 0.09, 0.025)]], "Shell")
    return [m.finish(triangulate=True)]


def build_crab():
    m = Mesh("SM_Beach_Crab", ["Shell", "Eye", "Pupil"], seed=127)
    hull(m, blob(m.rnd, (-0.02, 0, 0.19), (0.19, 0.25, 0.13), n=16, rough=0.05, zmin=0.08), "Shell")
    for s in (-1, 1):
        for k, (x, sweep) in enumerate(((0.05, 0.06), (-0.05, -0.03), (-0.14, -0.13))):    # three legs a side
            hip = (x, s * 0.19, 0.15)
            knee = (x + sweep * 0.5, s * 0.3, 0.2)
            foot = (x + sweep * 1.0, s * 0.35, 0.0)
            limb(m, [hip, knee, foot], [0.055, 0.048, 0.03], "Shell", n=4)
        # arm up to a big raised claw: a mitten with a fixed finger and a moving one, open forward
        limb(m, [(0.08, s * 0.18, 0.18), (0.16, s * 0.3, 0.22), (0.2, s * 0.33, 0.3)], [0.045, 0.04, 0.04], "Shell", n=5)
        c = Vector((0.22, s * 0.34, 0.37))
        hull(m, blob(m.rnd, c, (0.1, 0.075, 0.1), n=12, rough=0.04), "Shell")
        hull(m, [c + Vector(p) for p in [(0.04, s * -0.03, 0.04), (0.04, s * 0.03, 0.04), (0.0, 0.0, 0.08),
                                         (0.17, s * 0.0, 0.11), (0.15, s * 0.01, 0.08)]], "Shell")       # top finger
        hull(m, [c + Vector(p) for p in [(0.06, s * -0.03, -0.03), (0.06, s * 0.03, -0.03), (0.04, 0.0, -0.07),
                                         (0.16, s * 0.0, -0.0), (0.15, s * 0.01, 0.02)]], "Shell")       # lower finger
        # eye on a stalk
        beam(m, (0.08, s * 0.07, 0.27), (0.11, s * 0.08, 0.38), 0.02, "Shell", n=4)
        hull(m, blob(m.rnd, (0.12, s * 0.08, 0.41), (0.055, 0.055, 0.055), n=10, rough=0.03), "Eye")
        hull(m, blob(m.rnd, (0.165, s * 0.085, 0.415), (0.02, 0.024, 0.026), n=8, rough=0.03), "Pupil")
    return [m.finish(), collision_box("SM_Beach_Crab", (0.4, 0.6, 0.3), (0.0, 0, 0.15))]


# ---- buildings -----------------------------------------------------------------------------------------------------
def post(m, a, b, w, slot):
    a, b = Vector(a), Vector(b)
    d = (b - a)
    ref = Vector((0, 1, 0)) if abs(d.normalized().y) < 0.9 else Vector((1, 0, 0))
    obox(m, (a + b) / 2, d, ref, (d.length, w, w), slot)


def build_lifeguard():
    m = Mesh("SM_Beach_LifeguardTower", ["Wood", "Hut", "Trim", "Roof"], seed=131)
    deck = 2.0
    hx, hy = -0.25, 0.0                                       # hut centre (sits back from the front porch)
    # stilts, splayed out at the foot
    for x in (-0.95, 0.55):
        for y in (-0.75, 0.75):
            sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
            post(m, (x + sx * 0.12, y + sy * 0.12, -0.05), (x, y, deck - 0.06), 0.14, "Wood")
    for y in (-0.8, 0.8):                                     # X braces on the sides
        post(m, (-0.97, y, 0.25), (0.57, y, deck - 0.3), 0.08, "Wood")
        post(m, (0.57, y, 0.25), (-0.97, y, deck - 0.3), 0.08, "Wood")
    post(m, (-1.0, -0.8, 1.0), (-1.0, 0.8, 1.0), 0.08, "Wood")   # back rail
    chamfer_box(m, (0.1, 0, deck), (2.3, 1.85, 0.12), 0.03, "Wood", jitter=0.01)
    # porch rail on the front, open where the ladder lands
    for y in (-0.88, 0.88):
        post(m, (1.2, y, deck), (1.2, y, deck + 0.75), 0.07, "Wood")
        post(m, (0.6, y, deck + 0.72), (1.22, y, deck + 0.72), 0.06, "Trim")
    # hut
    w, d, h = 1.4, 1.6, 1.3
    z0 = deck + 0.06
    chamfer_box(m, (hx - w / 2 + 0.05, hy, z0 + h / 2), (0.1, d, h), 0.02, "Hut")                  # back wall
    for s in (-1, 1):
        chamfer_box(m, (hx, s * (d / 2 - 0.05), z0 + h / 2), (w, 0.1, h), 0.02, "Hut")             # side walls
    chamfer_box(m, (hx + w / 2 - 0.05, hy, z0 + 0.3), (0.1, d, 0.6), 0.02, "Hut")                  # front half wall
    chamfer_box(m, (hx + w / 2 - 0.05, hy, z0 + h - 0.12), (0.1, d, 0.24), 0.02, "Hut")           # header
    for s in (-1, 1):
        chamfer_box(m, (hx + w / 2 - 0.05, s * (d / 2 - 0.08), z0 + h / 2), (0.14, 0.16, h), 0.02, "Trim")  # corner posts
    chamfer_box(m, (hx + w / 2 - 0.02, hy, z0 + 0.62), (0.16, d + 0.06, 0.06), 0.015, "Trim")    # sill
    chamfer_box(m, (hx - w / 2 + 0.03, hy, z0 + 0.62), (0.1, d + 0.06, 0.14), 0.015, "Trim")     # band, back
    for s in (-1, 1):
        chamfer_box(m, (hx - 0.03, s * (d / 2 - 0.02), z0 + 0.62), (w - 0.1, 0.1, 0.14), 0.015, "Trim")  # band, sides
    # red cross on the front half wall
    cx = hx + w / 2 + 0.005
    chamfer_box(m, (cx, 0, z0 + 0.3), (0.04, 0.12, 0.4), 0.01, "Trim")
    chamfer_box(m, (cx, 0, z0 + 0.3), (0.04, 0.4, 0.12), 0.01, "Trim")
    # trim band under the roof
    chamfer_box(m, (hx, hy, z0 + h + 0.04), (w + 0.08, d + 0.08, 0.1), 0.02, "Trim")
    # low hipped roof with a deep overhang
    ez = z0 + h + 0.09
    ox, oy = w / 2 + 0.35, d / 2 + 0.3
    eave = [(hx + sx * ox, sy * oy, ez) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    pts = eave + [(x, y, z + 0.1) for x, y, z in eave] + [(hx - 0.25, 0, ez + 0.75), (hx + 0.25, 0, ez + 0.75)]
    faces = hull(m, pts, "Roof")
    loft(m, 6, [(0.08, ez + 0.7, "Wood"), (0.04, ez + 0.85, "Wood")], centre=(hx, 0))
    # flag pole on the roof
    beam(m, (hx - 0.5, 0.55, ez + 0.0), (hx - 0.5, 0.55, ez + 1.4), 0.025, "Wood", n=5)
    fv = [(hx - 0.5, 0.57, ez + 1.38), (hx - 0.5, 1.05, ez + 1.22), (hx - 0.5, 0.57, ez + 1.06)]
    a = add_ring(m, [(x - 0.015, y, z) for x, y, z in fv])
    b = add_ring(m, [(x + 0.015, y, z) for x, y, z in fv])
    cap(m, a, "Trim", up=False)
    bridge(m, a, b, "Trim")
    cap(m, b, "Trim")
    # ladder up the front, landing at the porch edge
    foot, topx = 2.0, 1.15
    for y in (-0.3, 0.3):
        post(m, (foot, y, -0.02), (topx, y, deck + 0.05), 0.08, "Wood")
    for k in range(1, 7):
        t = k / 7
        post(m, (foot + (topx - foot) * t, -0.32, deck * t), (foot + (topx - foot) * t, 0.32, deck * t), 0.06, "Wood")
    cols = collision_hulls("SM_Beach_LifeguardTower", [
        [(x, y, z) for x in (-0.95, 1.2) for y in (-0.9, 0.9) for z in (deck - 0.06, deck + 1.4)],
        [(foot - 0.05, y, 0.0) for y in (-0.33, 0.33)] + [(topx, y, deck) for y in (-0.33, 0.33)] +
        [(foot - 0.15, y, 0.0) for y in (-0.33, 0.33)],
        [(x, y, z) for x in (-1.05, 0.65) for y in (-0.83, -0.68) for z in (0.0, deck - 0.1)],
        [(x, y, z) for x in (-1.05, 0.65) for y in (0.68, 0.83) for z in (0.0, deck - 0.1)]])
    return [m.finish()] + cols


def build_umbrella():
    m = Mesh("SM_Beach_Umbrella", ["Pole", "Canopy", "Stripe"], seed=137)
    H, R, n = 2.15, 1.1, 8
    old = set(m.bm.verts)
    beam(m, (0, 0, -0.1), (0, 0, H + 0.36), 0.05, "Pole", n=6)
    apex = m.bm.verts.new((0, 0, H + 0.4))
    apex_u = m.bm.verts.new((0, 0, H + 0.28))
    rim, lip, mid = [], [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        rim.append(m.bm.verts.new((R * math.cos(a), R * math.sin(a), H)))
        lip.append(m.bm.verts.new((R * 1.03 * math.cos(a), R * 1.03 * math.sin(a), H - 0.1)))
        am = a + math.pi / n                                   # scallop: the edge lifts between ribs
        mid.append(m.bm.verts.new((R * 0.98 * math.cos(am), R * 0.98 * math.sin(am), H + 0.02)))
    for k in range(n):
        j = (k + 1) % n
        sl = "Canopy" if k % 2 == 0 else "Stripe"
        m.face([apex, rim[k], mid[k]], sl)
        m.face([apex, mid[k], rim[j]], sl)
        m.face([rim[k], lip[k], mid[k]], sl)
        m.face([mid[k], lip[j], rim[j]], sl)
        m.face([lip[k], apex_u, mid[k]], sl)
        m.face([mid[k], apex_u, lip[j]], sl)
    loft(m, 6, [(0.07, H + 0.38, "Pole"), (0.06, H + 0.5, "Pole"), (0.0, H + 0.55, "Pole")])
    new = [v for v in m.bm.verts if v not in old]
    bmesh.ops.rotate(m.bm, verts=new, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-13), 3, "Y") @
                     Matrix.Rotation(math.radians(8), 3, "X"))
    loft(m, 6, [(0.14, -0.02, "Stripe"), (0.08, 0.07, "Stripe")])   # sand ring round the foot is the pole's collar
    tip = Matrix.Rotation(math.radians(-13), 3, "Y") @ Matrix.Rotation(math.radians(8), 3, "X")
    top = tip @ Vector((0, 0, H))
    can = [tip @ Vector((R * 0.9 * math.cos(2 * math.pi * k / 8), R * 0.9 * math.sin(2 * math.pi * k / 8), H - 0.05))
           for k in range(8)] + [tip @ Vector((0, 0, H + 0.35))]
    cols = collision_hulls("SM_Beach_Umbrella", [[(x * 0.03, y * 0.03, 0.0) for x in (-1, 1) for y in (-1, 1)] +
                                                [tuple(top + Vector((x * 0.03, y * 0.03, 0.0))) for x in (-1, 1)
                                                 for y in (-1, 1)], [tuple(p) for p in can]])
    return [m.finish()] + cols


def build_hut():
    m = Mesh("SM_Beach_Hut", ["Wall", "Stripe", "Roof", "Door"], seed=139)
    X, Y, H = 2.0, 2.2, 2.2                                   # body depth, width, wall height
    base = 0.22
    chamfer_box(m, (0.1, 0, base / 2 - 0.02), (X + 0.3, Y + 0.16, base + 0.04), 0.03, "Stripe", jitter=0.01)   # deck
    chamfer_box(m, (0, 0, base + H / 2), (X, Y, H), 0.03, "Wall", jitter=0.008)
    # gable: a teal prism above the walls, ridge along X
    rz = base + H + 0.75
    prof = [(-Y / 2, base + H), (Y / 2, base + H), (0, rz)]
    a = add_ring(m, [(-X / 2, y, z) for y, z in prof][::-1])
    b = add_ring(m, [(X / 2, y, z) for y, z in prof][::-1])
    cap(m, a, "Wall", up=False)
    bridge(m, a, b, "Wall")
    cap(m, b, "Wall")
    # vertical white stripes on all four walls (clear of the door at the front)
    sw, step = 0.2, 0.44
    k = -Y / 2 + 0.22
    while k < Y / 2 - 0.1:
        if abs(k) > 0.62:                                     # clear of the door
            chamfer_box(m, (X / 2 + 0.01, k, base + H / 2), (0.04, sw, H - 0.04), 0.01, "Stripe")
        chamfer_box(m, (-X / 2 - 0.01, k, base + H / 2), (0.04, sw, H - 0.04), 0.01, "Stripe")
        k += step
    for s in (-1, 1):
        k = -X / 2 + 0.22
        while k < X / 2 - 0.1:
            chamfer_box(m, (k, s * (Y / 2 + 0.01), base + H / 2), (sw, 0.04, H - 0.04), 0.01, "Stripe")
            k += step
    # roof: two slabs with an overhang, white barge boards along the gable
    ov, th = 0.28, 0.12
    hw = Y / 2 + ov
    slope = math.atan2(rz - (base + H), Y / 2)
    L = hw / math.cos(slope)
    for s in (-1, 1):
        mid = Vector((0.0, s * hw / 2, rz - (hw / 2) * math.tan(slope) + 0.08))
        obox(m, mid, (1, 0, 0), (0, s * math.cos(slope), -math.sin(slope)), (X + 2 * 0.25, L + 0.06, th), "Roof")
        for x in (X / 2 + 0.26, -X / 2 - 0.26):
            obox(m, (x, mid.y, mid.z - 0.04), (1, 0, 0), (0, s * math.cos(slope), -math.sin(slope)), (0.06, L, 0.2),
                 "Stripe")
    chamfer_box(m, (0, 0, rz + 0.12), (X + 0.6, 0.16, 0.1), 0.03, "Roof")     # ridge cap
    # door with a porthole and a knob, a sign board over it
    chamfer_box(m, (X / 2 + 0.03, 0, base + 0.92), (0.06, 0.9, 1.8), 0.02, "Door")
    chamfer_box(m, (X / 2 + 0.06, 0, base + 1.45), (0.04, 0.34, 0.34), 0.06, "Stripe")
    chamfer_box(m, (X / 2 + 0.07, 0.3, base + 0.9), (0.06, 0.07, 0.07), 0.015, "Stripe")
    chamfer_box(m, (X / 2 + 0.02, 0, base + H + 0.3), (0.06, 0.9, 0.3), 0.02, "Door")
    # front step
    chamfer_box(m, (X / 2 + 0.32, 0, 0.08), (0.36, 1.1, 0.18), 0.02, "Stripe")
    return [m.finish(), collision_box("SM_Beach_Hut", (X + 0.2, Y + 0.1, rz), (0.05, 0, rz / 2))]


# ---- towel, shore, driftwood ---------------------------------------------------------------------------------------
def build_towel():
    m = Mesh("SM_Beach_Towel", ["Towel", "Stripe", "Bucket", "Spade"], seed=141)
    xs = [-0.9, -0.74, -0.6, -0.1, 0.4, 0.6, 0.74, 0.9]
    slots = ["Towel", "Stripe", "Towel", "Towel", "Towel", "Stripe", "Towel"]
    ys = [-0.5, 0.0, 0.5]
    top = {}
    for x in xs:
        for y in ys:
            lift = 0.0
            if x == xs[-1] and y == ys[0]:
                lift = 0.09                                    # a corner flipped up by the wind
            top[(x, y)] = (x + (0.0 if abs(x) == 0.9 else m.rnd.uniform(-0.02, 0.02)),
                           y + m.rnd.uniform(-0.02, 0.02), 0.03 + lift + m.rnd.uniform(0.0, 0.012))
    T = {k: m.bm.verts.new(p) for k, p in top.items()}
    B = {k: m.bm.verts.new((p[0], p[1], 0.0 + (p[2] - 0.03))) for k, p in top.items()}
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            k = [(xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])]
            m.face([T[q] for q in k], slots[i])
            m.face([B[q] for q in k][::-1], slots[i])
    edge = [(x, ys[0]) for x in xs] + [(xs[-1], y) for y in ys[1:]] + [(x, ys[-1]) for x in xs[::-1][1:]] + \
           [(xs[0], y) for y in ys[::-1][1:-1]]
    for i in range(len(edge)):
        a, b = edge[i], edge[(i + 1) % len(edge)]
        m.face([B[a], B[b], T[b], T[a]], "Towel")
    # bucket: tapered, with a rim and a wire handle
    bx, by = 0.42, 0.2
    loft(m, 8, [(0.12, 0.02, "Bucket"), (0.16, 0.26, "Bucket"), (0.18, 0.26, "Bucket"), (0.18, 0.3, "Bucket"),
                (0.14, 0.3, "Spade"), (0.14, 0.24, "Spade")], centre=(bx, by), turn=22.5)
    arc = [(bx, by + 0.17 * math.cos(math.radians(a)), 0.27 + 0.13 * math.sin(math.radians(a))) for a in range(0, 181, 36)]
    for p, q in zip(arc, arc[1:]):
        beam(m, p, q, 0.012, "Bucket", n=4)
    # spade lying on the towel
    sx, sy = 0.0, -0.22
    post(m, (sx - 0.36, sy - 0.12, 0.065), (sx + 0.1, sy + 0.03, 0.065), 0.05, "Spade")
    obox(m, (sx - 0.4, sy - 0.13, 0.065), (0.3, -1, 0), (1, 0.3, 0), (0.18, 0.07, 0.05), "Spade")
    obox(m, (sx + 0.22, sy + 0.07, 0.045), (1, 0.32, 0), (-0.32, 1, 0), (0.26, 0.2, 0.035), "Spade")
    return [m.finish()]


def build_shore():
    m = Mesh("SM_Beach_Shore_Edge", ["Sand", "Foam", "Water"], seed=143)
    hx, hy = SHORE_DEPTH / 2, SHORE_LEN / 2
    n = SHORE_COLS
    ys = [-hy + SHORE_LEN * i / n for i in range(n + 1)]

    def wave(y, amp, ph):                                    # periodic over the strip, so strips tile along Y
        return amp * math.sin(2 * math.pi * 2 * (y + hy) / SHORE_LEN + ph) + amp * 0.5 * math.sin(
            2 * math.pi * 3 * (y + hy) / SHORE_LEN + ph * 2)

    # columns of the top surface, -X to +X: (x(y), z, slot of the strip to the next column)
    def cols(y):
        f0 = -0.25 + wave(y, 0.16, 0.0)                       # wet sand meets foam
        f1 = 0.25 + wave(y, 0.2, 0.9)                         # foam meets water
        f2 = 0.75 + wave(y, 0.14, 2.1)                        # a second, thinner foam line out in the water
        return [(-hx, 0.16, "Sand"), (-hx * 0.45, 0.09, "Sand"), (f0 - 0.15, 0.025, "Sand"), (f0, 0.045, "Foam"),
                (f1, 0.04, "Foam"), (f1 + 0.08, 0.0, "Water"), (f2, 0.0, "Foam"), (f2 + 0.05, 0.015, "Foam"),
                (f2 + 0.12, 0.0, "Water"), (hx * 0.75, 0.0, "Water"), (hx, 0.0, None)]

    grid = []
    for y in ys:
        grid.append([m.bm.verts.new((x, y, z)) for x, z, _ in cols(y)])
    slots = [s for _, _, s in cols(0)]
    for i in range(n):
        for j in range(len(slots) - 1):
            m.face([grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]], slots[j])
    # skirt down to a flat bottom so the strip is closed
    zb = -0.06
    low = [[m.bm.verts.new((v.co.x, v.co.y, zb)) for v in row] for row in grid]
    for i in range(n):
        for j in (0, len(slots) - 1):
            m.face([grid[i][j], low[i][j], low[i + 1][j], grid[i + 1][j]], "Sand" if j == 0 else "Water")
    for i in (0, n):
        for j in range(len(slots) - 1):
            m.face([grid[i][j], grid[i][j + 1], low[i][j + 1], low[i][j]], slots[j])
    for i in range(n):
        m.face([low[i][0], low[i][-1], low[i + 1][-1], low[i + 1][0]], "Sand")
    return [m.finish()]


def build_driftwood():
    m = Mesh("SM_Beach_Driftwood", ["Wood", "End"], seed=147)
    main = [(-1.15, 0.12, 0.2), (-0.6, 0.0, 0.21), (0.05, -0.04, 0.19), (0.6, 0.08, 0.16), (1.1, 0.22, 0.12)]
    tube(m, main, [0.2, 0.19, 0.17, 0.14, 0.1], ["Wood"] * 4, cap0="End", cap1="End", turn=15, squash=0.85)
    # the fork: a long branch splitting off toward -Y and lifting its tip off the sand
    tube(m, [(0.0, -0.05, 0.2), (0.55, -0.35, 0.26), (1.05, -0.55, 0.38), (1.3, -0.6, 0.5)], [0.12, 0.09, 0.065, 0.045],
         ["Wood"] * 3, cap0="Wood", cap1="End", n=5)
    tube(m, [(-0.55, 0.0, 0.3), (-0.62, 0.1, 0.5)], [0.07, 0.045], ["Wood"], cap0="Wood", cap1="End", n=5)   # snapped stub
    # roots splaying off the thick end
    for a, l in ((2.3, 0.42), (3.1, 0.36), (3.8, 0.38)):
        tube(m, [(-1.1, 0.12, 0.2), (-1.1 + l * math.cos(a), 0.12 + l * math.sin(a), 0.12 + 0.1 * math.sin(a * 3))],
             [0.09, 0.04], ["Wood"], cap0="Wood", cap1="End", n=4)
    cols = collision_hulls("SM_Beach_Driftwood", [
        [(x, y + dy, z + dz) for x, y, z in main for dy in (-0.14, 0.14) for dz in (-0.15, 0.12)],
        [(x, y + dy, z) for x, y, z in [(0.1, -0.1, 0.2), (1.2, -0.58, 0.45)] for dy in (-0.05, 0.05)]])
    for o in cols:                                            # keep the log's hull on the ground
        for v in o.data.vertices:
            v.co.z = max(0.0, v.co.z)
    return [m.finish()] + cols


# ---- extras --------------------------------------------------------------------------------------------------------
def build_deckchair():
    m = Mesh("SM_Beach_Deckchair", ["Frame", "Canvas", "Stripe"], seed=151)
    W = 0.3
    for s in (-1, 1):
        y = s * W
        post(m, (0.5, y, 0.0), (-0.42, y, 0.92), 0.06, "Frame")       # back leg up to the top rail
        post(m, (-0.35, y, 0.0), (0.4, y, 0.42), 0.06, "Frame")       # front leg up under the seat
        post(m, (0.48, y, 0.42), (0.12, y, 0.42), 0.045, "Frame")     # arm rest
    for x, z in ((-0.42, 0.92), (0.48, 0.42), (0.08, 0.2)):
        post(m, (x, -W - 0.02, z), (x, W + 0.02, z), 0.045, "Frame")
    # sling: canvas sagging from the top rail to the front rail, in three stripes
    nseg = 5
    path = []
    for i in range(nseg + 1):
        t = i / nseg
        x = -0.4 + (0.46 + 0.4) * t
        z = 0.9 + (0.42 - 0.9) * t - 0.22 * math.sin(math.pi * t)
        path.append((x, z))
    ys = [-W + 0.03, -W / 3, W / 3, W - 0.03]
    for j in range(3):
        sl = "Stripe" if j == 1 else "Canvas"
        for (x0, z0), (x1, z1) in zip(path, path[1:]):
            a = [(x0, ys[j], z0), (x1, ys[j], z1), (x1, ys[j + 1], z1), (x0, ys[j + 1], z0)]
            top = add_ring(m, a)
            bot = add_ring(m, [(x, y, z - 0.025) for x, y, z in a])
            cap(m, top, sl)
            bridge(m, top, bot, sl)
            cap(m, bot, sl, up=False)
    cols = collision_hulls("SM_Beach_Deckchair", [[(x, y, z) for x in (-0.4, 0.48) for y in (-W, W) for z in (0.0, 0.4)]
                                                  + [(-0.4, y, 0.88) for y in (-W, W)]])
    return [m.finish()] + cols


def build_surfboard():
    m = Mesh("SM_Beach_Surfboard", ["Board", "Stripe", "Fin"], seed=153)
    # stations along the board (u, from the tail stuck in the sand up to the nose) and half widths
    us = [0.0, 0.2, 0.55, 1.0, 1.15, 1.3, 1.6, 1.85, 2.0]
    half = [0.12, 0.24, 0.29, 0.29, 0.28, 0.27, 0.22, 0.12, 0.0]
    th, sw, sink = 0.04, 0.05, 0.35
    rings = []
    for u, h in zip(us, half):
        z = u - sink
        if h == 0.0:
            rings.append([m.bm.verts.new((0, 0, z))] * 8)
            continue
        rings.append([m.bm.verts.new(p) for p in [(0, -h, z), (th, -h * 0.6, z), (th, -sw, z), (th, sw, z),
                                                  (th, h * 0.6, z), (0, h, z), (-th * 0.8, h * 0.6, z),
                                                  (-th * 0.8, -h * 0.6, z)]])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        nose = us[i] >= 1.6                                   # a red nose and a red stripe down the face
        for j in range(8):
            sl = "Stripe" if (j == 2 or nose) else "Board"
            if b[0] is b[1]:
                m.face([a[j], a[(j + 1) % 8], b[0]], sl)
            else:
                m.face([a[j], a[(j + 1) % 8], b[(j + 1) % 8], b[j]], sl)
    m.face(rings[0][::-1], "Board")
    # fin on the back, near the tail (just above the sand)
    hull(m, [(-th * 0.6, -0.015, 0.05), (-th * 0.6, 0.015, 0.05), (-th * 0.6, -0.015, 0.5), (-th * 0.6, 0.015, 0.5),
             (-0.24, -0.012, 0.1), (-0.24, 0.012, 0.1), (-0.2, -0.01, 0.2), (-0.2, 0.01, 0.2)], "Fin")
    lean = Matrix.Rotation(math.radians(-8), 3, "Y")
    bmesh.ops.rotate(m.bm, verts=m.bm.verts[:], cent=(0, 0, 0), matrix=lean)
    # the tail stays buried in the sand; the hull follows the lean
    box = [tuple(lean @ Vector((x, y, z))) for x in (-0.04, 0.04) for y in (-0.24, 0.24) for z in (0.0, 1.5)]
    return [m.finish(triangulate=True),
            *collision_hulls("SM_Beach_Surfboard", [[(x, y, max(0.0, z)) for x, y, z in box]])]


ASSETS = [
    Asset("SM_Beach_Palm_A", build_palm_a, PALM_SLOTS),
    Asset("SM_Beach_Palm_B", build_palm_b, PALM_SLOTS | {"Frond": mi("PropLeafMid")}),
    Asset("SM_Beach_Palm_C", build_palm_c, {"Frond": mi("PropLeafLight"), "Base": mi("PropWoodLight")}),
    Asset("SM_Beach_Sandcastle_Low", build_castle_low, CASTLE_SLOTS_LOW),
    Asset("SM_Beach_Sandcastle_Tall", build_castle_tall, CASTLE_SLOTS_TALL),
    Asset("SM_Beach_Mound_A", build_mound, {"Sand": mi("PropSand"), "Shade": mi("PropSandDark")}),
    Asset("SM_Beach_Starfish", build_starfish, {"Body": mi("PropYellow"), "Dots": mi("PropOrange")}),
    Asset("SM_Beach_Shell_A", build_shell, {"Shell": mi("PropPink"), "Ridge": mi("PropWhite")}),
    Asset("SM_Beach_Crab", build_crab, {"Shell": mi("PropRed"), "Eye": mi("PropWhite"), "Pupil": mi("PropBlack")}),
    Asset("SM_Beach_LifeguardTower", build_lifeguard, {"Wood": mi("PropWoodLight"), "Hut": mi("PropWhite"),
                                                       "Trim": mi("PropRed"), "Roof": mi("PropRed")}),
    Asset("SM_Beach_Umbrella", build_umbrella, {"Pole": mi("PropWhite"), "Canopy": mi("PropRed"),
                                                "Stripe": mi("PropWhite")}),
    Asset("SM_Beach_Hut", build_hut, {"Wall": mi("PropTeal"), "Stripe": mi("PropWhite"), "Roof": mi("PropRoofRed"),
                                      "Door": mi("PropYellow")}),
    Asset("SM_Beach_Towel", build_towel, {"Towel": mi("PropBlue"), "Stripe": mi("PropYellow"), "Bucket": mi("PropRed"),
                                          "Spade": mi("PropYellow")}),
    Asset("SM_Beach_Shore_Edge", build_shore, {"Sand": mi("PropSandDark"), "Foam": mi("PropWhite"),
                                               "Water": mi("PropWaterShallow")}),
    Asset("SM_Beach_Driftwood", build_driftwood, {"Wood": mi("PropBarkBirch"), "End": mi("PropWoodLight")}),
    Asset("SM_Beach_Deckchair", build_deckchair, {"Frame": mi("PropWoodLight"), "Canvas": mi("PropRed"),
                                                  "Stripe": mi("PropWhite")}),
    Asset("SM_Beach_Surfboard", build_surfboard, {"Board": mi("PropYellow"), "Stripe": mi("PropRed"),
                                                  "Fin": mi("PropTeal")}),
]

NO_COLLISION = ["SM_Beach_Palm_C", "SM_Beach_Starfish", "SM_Beach_Shell_A", "SM_Beach_Towel", "SM_Beach_Shore_Edge"]
