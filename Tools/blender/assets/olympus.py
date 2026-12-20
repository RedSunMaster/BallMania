"""Lightning Rod, Olympus look: a marble and gold sky temple above the clouds (docs/minigames/lightning-rod.md).

A reskin of the storm set (storm.py). Every walkable piece keeps the storm piece's size, origin and facing, so the
map builder can swap mesh for mesh and the game mode's height bands do not change:
  * SM_Olympus_Base        marble floor, flat top at z 0 out to 25.45 m (the wall), a low parapet of blocks out to
                           27.2 m and a floating rock underside. A reflecting pool rings the terrace foot (flat, z 0).
  * SM_Olympus_Meander     Greek key band for the floor, radius 23.2 to 24.4 m, 2 cm above it. No collision.
  * SM_Olympus_Terrace     marble drum, radius 13 m, 3 m high; the top ring (7 to 13 m) is the x1 band.
  * SM_Olympus_Ramp        4 m wide, 3 m over 8 m, smooth (a ball rolls it) but striped like treads, with stepped
                           cheek blocks. Rises toward -Y (Unreal +Y). Origin at the centre of the LOW end.
  * SM_Olympus_Step        3 x 3 x 1.5 m marble plinth: the jump route.
  * SM_Olympus_Dome        cap, base radius 7 m, 2.5 m high; gold sunburst above 2.2 m (the x4 band, 2.56 m radius).
  * SM_Olympus_DomeLarge   the same with a 9 m base (gold radius 3.2 m).
Scenery:
  * SM_Olympus_Column / ColumnBroken   fluted columns, 7 m and about 2.6 m. Origin at the foot.
  * SM_Olympus_Arch        two pillars and a round arch with a gold keystone, 5.5 m clear opening along X; stands over
                           a ramp foot. Origin on the floor between the pillars.
  * SM_Olympus_Brazier     gold bowl on a stem with a flame, 2.5 m. SM_Olympus_Flame is the flame alone (origin at its
                           base) for effects that pulse with the storm charge.
  * SM_Olympus_CloudBankA / B   white billows to ring the island and make the cloud sea. Origin at the centre.
  * SM_Olympus_CloudTower  a cumulonimbus tower about 60 m tall for the horizon. Origin at its foot.
  * SM_Olympus_Islet       floating grass-topped rock, about 15 m across. Origin at the centre of the top.
  * SM_Olympus_Temple      small temple, 11 x 7.5 x 7.3 m, for an islet. Origin at the centre of its foot.
  * SM_Olympus_Cypress     4.8 m tree. Origin at the foot.
The dark SM_Storm_Thunderhead, bolt, rod marker and spark stay in use.
"""
import math
from kit_lib import *
from storm import (circle, prism_points, hull, blob, fan, BASE_R, TERRACE_R, TERRACE_H, DOME_INNER, RAMP_W, RAMP_RISE,
                   RAMP_RUN, STEP, DOME_H, GOLD_H, SEGS)

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


MARBLE, MARBLE_DARK, ROCK = mi("OlympusMarble"), mi("OlympusMarbleDark"), mi("OlympusRock")
POOL, SUN, CLOUD, SHADE = mi("OlympusPool"), mi("OlympusSun"), mi("OlympusCloud"), mi("OlympusCloudShade")
FLAME, CORE, EMBER, ROOF = mi("OlympusFlame"), mi("OlympusFlameCore"), mi("OlympusEmber"), mi("OlympusRoof")
GOLD, MID = mi("Gold"), mi("StormBandMid")
GRASS, PINE, BARK = mi("PropGrass"), mi("PropPine"), mi("PropBark")

# (linear colour, variation, glow strength, roughness[, glow colour]); Tools/lightning_rod_import.py makes the same.
EXTRA_COLOURS = {
    "OlympusMarble": ((0.86, 0.84, 0.8), 0.1, 0.0, 0.8),
    "OlympusMarbleDark": ((0.58, 0.57, 0.62), 0.1, 0.0, 0.8),
    "OlympusRock": ((0.33, 0.27, 0.3), 0.18, 0.0, 1.0),
    "OlympusPool": ((0.2, 0.62, 0.8), 0.05, 0.2, 0.3),
    "OlympusSun": ((1.0, 0.86, 0.35), 0.03, 0.6, 0.5, (1.0, 0.75, 0.25)),
    "OlympusCloud": ((0.95, 0.95, 1.0), 0.06, 0.55, 1.0),
    "OlympusCloudShade": ((0.8, 0.8, 0.95), 0.08, 0.35, 1.0),
    "OlympusFlame": ((1.0, 0.4, 0.05), 0.0, 5.0, 1.0, (1.0, 0.35, 0.04)),
    "OlympusFlameCore": ((1.0, 0.85, 0.3), 0.0, 6.0, 1.0, (1.0, 0.8, 0.25)),
    "OlympusEmber": ((0.5, 0.12, 0.03), 0.1, 1.5, 1.0, (1.0, 0.3, 0.05)),
    "OlympusRoof": ((0.62, 0.2, 0.1), 0.12, 0.0, 1.0),
    "Gold": ((1.0, 0.62, 0.08), 0.05, 0.0, 0.4),
    "StormBandMid": ((0.45, 0.65, 0.95), 0.08, 0.08, 1.0),
}

# TUNE
FLOOR_R = 25.45        # floor edge = the invisible wall
RIM_R = 27.2           # parapet blocks run out to here
POOL_R = 15.5          # reflecting pool from the terrace foot to here
KEY_R0, KEY_R1 = 23.2, 24.4
COLUMN_H, COLUMN_R = 7.0, 0.55
ARCH_HALF = 3.3        # pillar centres at +-this on X
PILLAR_H = 3.6


# ---- helpers -------------------------------------------------------------------------------------------------------
def tube(m, z0, r0, z1, r1, slot, n=12, flute=0.0, centre=(0.0, 0.0), rot=0.0, close=True):
    """A closed cone frustum. flute > 0 pulls every other vertex in by that fraction (fluted shaft)."""
    def ring(r, z):
        pts = circle(r, z, n, rot=rot)
        return [((p[0] * (1 - flute) if i % 2 else p[0]) + centre[0],
                 (p[1] * (1 - flute) if i % 2 else p[1]) + centre[1], z) for i, p in enumerate(pts)]
    a, b = add_ring(m, ring(r0, z0)), add_ring(m, ring(r1, z1))
    bridge(m, a, b, slot)
    if close:
        cap(m, a, slot, up=False)
        cap(m, b, slot)
    return a, b


def box_pts(centre, size):
    cx, cy, cz = centre
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    return [(cx + sx * hx, cy + sy * hy, cz + sz * hz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def box(m, centre, size, slot):
    hull(m, box_pts(centre, size), slot)


def polar_box(r0, r1, a0, a1, z0, z1):
    return [(r * math.cos(a), r * math.sin(a), z) for r in (r0, r1) for a in (a0, a1) for z in (z0, z1)]


def column(m, x, y, z0, height, r, flutes=10, marble="Marble", gold="Gold", plinth=True):
    """Doric-style column standing at (x, y, z0)."""
    c = (x, y)
    n = flutes * 2
    foot = 0.0
    if plinth:
        chamfer_box(m, (x, y, z0 + 0.15), (r * 2.9, r * 2.9, 0.3), 0.05, marble)
        foot = 0.3
    tube(m, z0 + foot, r * 1.3, z0 + foot + 0.2, r * 1.15, marble, n=flutes, centre=c)
    top = height - 0.75 * r * 2
    tube(m, z0 + foot + 0.2, r, z0 + top, r * 0.84, marble, n=n, flute=0.1, centre=c)
    tube(m, z0 + top, r * 0.9, z0 + top + 0.2, r * 0.9, gold, n=flutes, centre=c)
    tube(m, z0 + top + 0.2, r * 0.9, z0 + height - 0.28, r * 1.4, marble, n=flutes, centre=c)
    box(m, (x, y, z0 + height - 0.14), (r * 3.0, r * 3.0, 0.28), marble)


# ---- arena ---------------------------------------------------------------------------------------------------------
def build_base():
    m = Mesh("SM_Olympus_Base", ["Marble", "MarbleDark", "Pool", "Gold", "Rock"], seed=31)
    rnd = m.rnd
    n = 72
    radii = [TERRACE_R - 0.3, POOL_R, POOL_R + 0.3, 19.2, 22.9, 24.6, 24.9, FLOOR_R]
    rings = [add_ring(m, circle(r, 0.0, n)) for r in radii]
    fan(m, rings[0], (0, 0, 0), "Marble")
    bridge(m, rings[0], rings[1], "Pool")
    bridge(m, rings[1], rings[2], "Gold")
    for band in (2, 3):                                  # two rings of paving slabs, chequered
        a, b = rings[band], rings[band + 1]
        for i in range(n):
            j = (i + 1) % n
            dark = ((i // 3) + band) % 2 == 0
            m.face((a[i], a[j], b[j], b[i]), "MarbleDark" if dark else "Marble")
    bridge(m, rings[4], rings[5], "Marble")              # the Greek key lies on this band
    bridge(m, rings[5], rings[6], "Gold")
    bridge(m, rings[6], rings[7], "Marble")
    low = add_ring(m, circle(FLOOR_R, -0.9, n))
    bridge(m, rings[7], low, "Marble")
    fan(m, low, (0, 0, -0.9), "Marble", up=False)
    # parapet: a ring of marble blocks outside the wall, alternately tall and short, with gold-capped posts
    blocks = 36
    for i in range(blocks):
        a0 = 2 * math.pi * (i + 0.04) / blocks
        a1 = 2 * math.pi * (i + 0.96) / blocks
        tall = i % 3 == 0
        h = 0.95 if tall else 0.5 + rnd.uniform(-0.04, 0.04)
        hull(m, polar_box(FLOOR_R + 0.02, RIM_R + (0.15 if tall else 0.0), a0, a1, -1.1, h),
             "MarbleDark" if tall else "Marble")
        if tall:
            hull(m, polar_box(FLOOR_R - 0.03, RIM_R + 0.22, a0 - 0.004, a1 + 0.004, h, h + 0.14), "Gold")
    # floating rock underside
    rock = [(RIM_R - 0.5, -1.0, 0.5, 0.15), (25.6, -4.0, 1.3, 0.8), (20.0, -9.5, 1.8, 1.2), (12.5, -15.5, 1.6, 1.2),
            (5.5, -21.0, 1.2, 1.2)]
    prev = None
    for k, (r, z, jit, zj) in enumerate(rock):
        ring = add_ring(m, circle(r, z, 22, rot=k * 6.0, rnd=rnd, jitter=jit, zjitter=zj))
        if prev is None:
            fan(m, ring, (0, 0, z), "Rock")
        else:
            bridge(m, prev, ring, "Rock")
        prev = ring
    fan(m, prev, (0.8, -0.5, -26.0), "Rock", up=False)
    ob = m.finish()
    col = collision_hulls("SM_Olympus_Base", [prism_points(RIM_R, -1.0, -0.01)])
    return [ob] + col


KEY = ["XXXXXX..",
       "X....X..",
       "X.XX.X..",
       "X..X.X..",
       "XXXX.XXX"]


def build_meander():
    """Greek key as flat quads lying 2 cm above the floor. Rows run outward, columns round the ring."""
    m = Mesh("SM_Olympus_Meander", ["MarbleDark"], seed=32)
    repeats, cols, rows = 60, len(KEY[0]), len(KEY)
    da = 2 * math.pi / (repeats * cols)
    dr = (KEY_R1 - KEY_R0) / rows
    z = 0.02
    for rep in range(repeats):
        for row, line in enumerate(KEY):
            r1 = KEY_R1 - dr * row
            r0 = r1 - dr
            c = 0
            while c < cols:
                if line[c] != "X":
                    c += 1
                    continue
                e = c
                while e < cols and line[e] == "X":
                    e += 1
                for k in range(c, e):                    # one quad per cell keeps the band round
                    a0, a1 = (rep * cols + k) * da, (rep * cols + k + 1) * da
                    m.one_sided([(r0 * math.cos(a0), r0 * math.sin(a0), z), (r1 * math.cos(a0), r1 * math.sin(a0), z),
                                 (r1 * math.cos(a1), r1 * math.sin(a1), z), (r0 * math.cos(a1), r0 * math.sin(a1), z)],
                                "MarbleDark", (0, 0, 1))
                c = e
    # a thin border line each side
    for r0, r1 in ((KEY_R0 - 0.28, KEY_R0 - 0.14), (KEY_R1 + 0.14, KEY_R1 + 0.28)):
        for i in range(120):
            a0, a1 = 2 * math.pi * i / 120, 2 * math.pi * (i + 1) / 120
            m.one_sided([(r0 * math.cos(a0), r0 * math.sin(a0), z), (r1 * math.cos(a0), r1 * math.sin(a0), z),
                         (r1 * math.cos(a1), r1 * math.sin(a1), z), (r0 * math.cos(a1), r0 * math.sin(a1), z)],
                        "MarbleDark", (0, 0, 1))
    bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts[:], dist=0.0005)
    return [m.finish(recalc=False)]


def build_terrace():
    m = Mesh("SM_Olympus_Terrace", ["Marble", "MarbleDark", "BandMid", "Gold"], seed=33)
    n = 48
    H = TERRACE_H
    inner = add_ring(m, circle(DOME_INNER, H, n))
    edge = add_ring(m, circle(TERRACE_R - 0.3, H, n))
    top = add_ring(m, circle(TERRACE_R, H, n))
    fan(m, inner, (0, 0, H), "Marble")
    bridge(m, inner, edge, "BandMid")
    bridge(m, edge, top, "Gold")                         # thin gold edge line
    c1 = add_ring(m, circle(TERRACE_R, H - 0.45, n))
    c2 = add_ring(m, circle(TERRACE_R - 0.15, H - 0.45, n))
    w = add_ring(m, circle(TERRACE_R - 0.15, 0.45, n))
    p1 = add_ring(m, circle(TERRACE_R + 0.2, 0.45, n))
    p2 = add_ring(m, circle(TERRACE_R + 0.2, 0.0, n))
    bridge(m, top, c1, "Gold")
    bridge(m, c1, c2, "Gold")
    for i in range(n):                                   # wall panels, alternating
        j = (i + 1) % n
        m.face((c2[i], c2[j], w[j], w[i]), "MarbleDark" if (i // 2) % 2 else "Marble")
    bridge(m, w, p1, "Gold")
    bridge(m, p1, p2, "Gold")
    fan(m, p2, (0, 0, 0), "Marble", up=False)
    ob = m.finish()
    col = collision_hulls("SM_Olympus_Terrace", [prism_points(TERRACE_R - 0.02, 0.0, H - 0.01)])
    return [ob] + col


def build_ramp():
    """Smooth ramp striped like treads (stairs would shake a rolling ball). Upper stripes are the x1 colour."""
    m = Mesh("SM_Olympus_Ramp", ["Marble", "MarbleDark", "BandMid", "Gold"], seed=34)
    hw, run, rise = RAMP_W / 2, RAMP_RUN, RAMP_RISE
    k, e = 8, 0.22                                       # stripes, gold edge width
    xs = [-hw, -hw + e, hw - e, hw]
    rows = [[m.bm.verts.new((x, -run * i / k, rise * i / k)) for x in xs] for i in range(k + 1)]
    gl = [m.bm.verts.new((-hw, -run * i / k, 0.0)) for i in range(k + 1)]
    gr = [m.bm.verts.new((hw, -run * i / k, 0.0)) for i in range(k + 1)]
    for i in range(k):
        a, b = rows[i], rows[i + 1]
        pays = rise * i / k >= 1.74                      # ball centre 200 cm up = surface 1.75 m
        mid = "BandMid" if pays else ("MarbleDark" if i % 2 else "Marble")
        m.face((a[0], a[1], b[1], b[0]), "Gold")
        m.face((a[1], a[2], b[2], b[1]), mid)
        m.face((a[2], a[3], b[3], b[2]), "Gold")
        if i == 0:
            m.face((a[0], b[0], gl[1]), "Marble")
            m.face((a[3], gr[1], b[3]), "Marble")
        else:
            m.face((a[0], b[0], gl[i + 1], gl[i]), "Marble")
            m.face((a[3], gr[i], gr[i + 1], b[3]), "Marble")
            m.face((gl[i], gl[i + 1], gr[i + 1], gr[i]), "Marble")
    m.face((gl[0], gl[1], gr[1], gr[0]), "Marble")
    m.face((rows[k][0], rows[k][1], rows[k][2], rows[k][3], gr[k], gl[k]), "Marble")
    bmesh.ops.remove_doubles(m.bm, verts=m.bm.verts[:], dist=0.0005)
    # stepped cheek blocks: each top is the ramp height at the block's low end, so none stands above the surface
    steps = 4
    for side in (-1, 1):
        for j in range(1, steps):
            y0, y1 = -run * j / steps, -run * (j + 1) / steps
            h = rise * j / steps
            box(m, (side * (hw + 0.24), (y0 + y1) / 2, h / 2), (0.5, y0 - y1, h), "MarbleDark")
            box(m, (side * (hw + 0.24), (y0 + y1) / 2, h + 0.04), (0.58, y0 - y1 + 0.06, 0.08), "Gold")
    ob = m.finish()
    col = collision_hulls("SM_Olympus_Ramp", [[(-hw, 0, 0), (hw, 0, 0), (-hw, -run, 0), (hw, -run, 0),
                                               (-hw, -run, rise - 0.01), (hw, -run, rise - 0.01)]])
    return [ob] + col


def build_step():
    m = Mesh("SM_Olympus_Step", ["Marble", "MarbleDark", "Gold"], seed=35)
    sx, sy, sz = STEP
    chamfer_box(m, (0, 0, 0.15), (sx + 0.3, sy + 0.3, 0.3), 0.06, "Gold")
    chamfer_box(m, (0, 0, sz / 2), (sx, sy, sz), 0.12, "Marble", top_slot="MarbleDark")
    ob = m.finish()
    col = collision_box("SM_Olympus_Step", (sx - 0.1, sy - 0.1, sz - 0.02), (0, 0, sz / 2 - 0.01))
    return [ob, col]


def dome(name, base_r, seed):
    """Marble cap with a gold sunburst. The gold starts exactly at the x4 height; the star is two golds inside it."""
    R = (base_r ** 2 + DOME_H ** 2) / (2 * DOME_H)
    gold_r = math.sqrt(R ** 2 - (R - DOME_H + GOLD_H) ** 2)
    m = Mesh(name, ["Marble", "MarbleDark", "BandTop", "Sun"], seed=seed)

    def h(r):
        return math.sqrt(R ** 2 - r ** 2) - (R - DOME_H)

    radii = [base_r, base_r * 0.9, base_r * 0.72, base_r * 0.54, gold_r, gold_r * 0.5]
    rings = [add_ring(m, circle(r, h(r), SEGS, rot=(7.5 if i % 2 else 0.0))) for i, r in enumerate(radii)]
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        gold = radii[i] <= gold_r + 1e-6
        for j in range(SEGS):
            jn = (j + 1) % SEGS
            if gold:                                     # rays: outward triangles pale, inward ones deep gold
                m.face((a[j], a[jn], b[j]), "BandTop")
                m.face((a[jn], b[jn], b[j]), "Sun")
            else:
                slot = "MarbleDark" if i == 0 else "Marble"
                m.face((a[j], a[jn], b[j]), slot)
                m.face((a[jn], b[jn], b[j]), slot)
    fan(m, rings[-1], (0, 0, DOME_H), "BandTop")
    skirt = add_ring(m, circle(base_r, -0.05, SEGS))
    bridge(m, skirt, rings[0], "MarbleDark")
    fan(m, skirt, (0, 0, -0.05), "MarbleDark", up=False)
    ob = m.finish()
    pts = [v for r in radii for v in circle(r, h(r), SEGS)] + [(0, 0, DOME_H)] + circle(base_r, 0.0, SEGS)
    return [ob] + collision_hulls(name, [pts])


def build_dome():
    return dome("SM_Olympus_Dome", 7.0, 36)


def build_dome_large():
    return dome("SM_Olympus_DomeLarge", 9.0, 37)


# ---- scenery -------------------------------------------------------------------------------------------------------
def build_column():
    m = Mesh("SM_Olympus_Column", ["Marble", "Gold"], seed=38)
    column(m, 0, 0, 0, COLUMN_H, COLUMN_R)
    ob = m.finish()
    return [ob, collision_box("SM_Olympus_Column", (1.2, 1.2, COLUMN_H), (0, 0, COLUMN_H / 2))]


def build_column_broken():
    m = Mesh("SM_Olympus_ColumnBroken", ["Marble", "MarbleDark"], seed=39)
    rnd, r = m.rnd, COLUMN_R
    chamfer_box(m, (0, 0, 0.15), (r * 2.9, r * 2.9, 0.3), 0.05, "Marble")
    tube(m, 0.3, r * 1.3, 0.5, r * 1.15, "Marble", n=10)
    n = 20
    low = add_ring(m, [(p[0] * (0.9 if i % 2 else 1), p[1] * (0.9 if i % 2 else 1), 0.5)
                       for i, p in enumerate(circle(r, 0.5, n))])
    top = add_ring(m, [(p[0] * (0.9 if i % 2 else 1) * 0.95, p[1] * (0.9 if i % 2 else 1) * 0.95,
                        2.3 + 0.5 * math.sin(i / n * 2 * math.pi) + rnd.uniform(-0.2, 0.2))
                       for i, p in enumerate(circle(r, 0.0, n))])
    bridge(m, low, top, "Marble")
    cap(m, low, "Marble", up=False)
    fan(m, top, (0.05, 0.0, 2.1), "MarbleDark")
    for x, y, s in ((1.0, 0.5, 0.45), (0.7, -0.9, 0.32), (-1.0, 0.3, 0.26)):          # rubble
        hull(m, blob(rnd, (x, y, s * 0.6), (s, s * 0.85, s * 0.7), n=10, rough=0.25, zmin=0.0), "MarbleDark")
    ob = m.finish()
    return [ob, collision_box("SM_Olympus_ColumnBroken", (1.2, 1.2, 2.4), (0, 0, 1.2))]


def build_arch():
    m = Mesh("SM_Olympus_Arch", ["Marble", "MarbleDark", "Gold"], seed=40)
    w, d = 1.1, 1.1
    spring = PILLAR_H + 0.75
    for s in (-1, 1):
        x = s * ARCH_HALF
        chamfer_box(m, (x, 0, 0.2), (w + 0.4, d + 0.4, 0.4), 0.06, "MarbleDark")
        chamfer_box(m, (x, 0, 0.4 + PILLAR_H / 2), (w, d, PILLAR_H), 0.08, "Marble")
        chamfer_box(m, (x, 0, 0.4 + PILLAR_H + 0.175), (w + 0.3, d + 0.3, 0.35), 0.05, "Gold")
    r0, r1 = ARCH_HALF - w / 2, ARCH_HALF + w / 2
    segs = 9
    for i in range(segs):
        key = i == segs // 2
        a0 = math.pi * (i + 0.03) / segs
        a1 = math.pi * (i + 0.97) / segs
        ri, ro, dd = (r0 - 0.12, r1 + 0.3, d + 0.2) if key else (r0, r1, d)
        pts = [(r * math.cos(a), y, spring + r * math.sin(a)) for r in (ri, ro) for a in (a0, a1)
               for y in (-dd / 2, dd / 2)]
        hull(m, pts, "Gold" if key else ("MarbleDark" if i % 2 else "Marble"))
    ob = m.finish()
    col = collision_hulls("SM_Olympus_Arch", [box_pts((s * ARCH_HALF, 0, spring / 2), (w + 0.3, d + 0.3, spring))
                                              for s in (-1, 1)])
    return [ob] + col


def flame(m, base_z=0.0, scale=1.0):
    """Three leaning tongues, yellow at the root and orange above, so it reads as fire without transparency."""
    rnd = m.rnd
    for cx, cy, s, lean in ((0.0, 0.0, 1.0, 0.0), (0.2, 0.12, 0.6, 0.9), (-0.19, -0.1, 0.7, 3.6)):
        s *= scale
        rings, n = [], 6
        for z, r, off in ((0.0, 0.26, 0.0), (0.3, 0.34, 0.03), (0.62, 0.24, 0.1), (0.95, 0.1, 0.16)):
            ox, oy = off * math.cos(lean), off * math.sin(lean)
            rings.append(add_ring(m, [(cx * scale + (p[0] + ox) * s, cy * scale + (p[1] + oy) * s, base_z + z * s)
                                      for p in circle(r, 0.0, n, rot=z * 60, rnd=rnd, jitter=0.02)]))
        cap(m, rings[0], "FlameCore", up=False)
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            bridge(m, a, b, "FlameCore" if i == 0 else "Flame")
        fan(m, rings[-1], (cx * scale + 0.2 * math.cos(lean) * s, cy * scale + 0.2 * math.sin(lean) * s,
                           base_z + 1.3 * s), "Flame")


def build_brazier():
    m = Mesh("SM_Olympus_Brazier", ["Gold", "Ember", "Flame", "FlameCore"], seed=41)
    n = 10
    tube(m, 0.0, 0.52, 0.14, 0.42, "Gold", n=n)
    tube(m, 0.14, 0.16, 0.95, 0.11, "Gold", n=8)
    tube(m, 0.5, 0.2, 0.62, 0.2, "Gold", n=8)
    prof = [(0.95, 0.2), (1.2, 0.56), (1.5, 0.74), (1.56, 0.8)]
    rings = [add_ring(m, circle(r, z, n)) for z, r in prof]
    cap(m, rings[0], "Gold", up=False)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Gold")
    inner = add_ring(m, circle(0.66, 1.56, n))
    bridge(m, rings[-1], inner, "Gold")
    coals = add_ring(m, circle(0.6, 1.42, n))
    bridge(m, inner, coals, "Ember")
    fan(m, coals, (0, 0, 1.5), "Ember")
    flame(m, base_z=1.42, scale=0.95)
    ob = m.finish()
    return [ob, collision_box("SM_Olympus_Brazier", (1.1, 1.1, 1.56), (0, 0, 0.78))]


def build_flame():
    m = Mesh("SM_Olympus_Flame", ["Flame", "FlameCore"], seed=42)
    flame(m)
    return [m.finish()]


def cloud(name, seed, puffs):
    """puffs: (x, y, z, size). Low puffs take the shade colour so the bank has a lit top."""
    m = Mesh(name, ["Cloud", "Shade"], seed=seed)
    zs = sorted(p[2] for p in puffs)
    cut = zs[len(zs) // 3]
    for x, y, z, s in puffs:
        hull(m, blob(m.rnd, (x, y, z), (s, s, s * 0.8), n=34, rough=0.04), "Shade" if z < cut else "Cloud")
    return [m.finish()]


def bank_puffs(seed, count, rx, ry, s0, s1):
    rnd = random.Random(seed)
    out = []
    for i in range(count):
        a = 2 * math.pi * i / count + rnd.uniform(-0.3, 0.3)
        k = math.sqrt(rnd.uniform(0.05, 1.0))
        s = rnd.uniform(s0, s1) * (1.25 - 0.5 * k)
        out.append((rx * k * math.cos(a), ry * k * math.sin(a), rnd.uniform(-0.4, 0.6) * s + (1 - k) * s * 0.9, s))
    return out


def build_cloud_a():
    return cloud("SM_Olympus_CloudBankA", 43, bank_puffs(43, 13, 5.5, 3.8, 2.6, 3.8))


def build_cloud_b():
    return cloud("SM_Olympus_CloudBankB", 44, bank_puffs(44, 19, 9.5, 5.0, 2.8, 4.4))


def build_cloud_tower():
    rnd = random.Random(45)
    puffs = []
    for level, (z, spread, count, s0, s1) in enumerate(((5, 17, 9, 8, 11), (15, 13, 7, 8, 10), (25, 10, 6, 7, 9.5),
                                                        (35, 8, 5, 7, 9), (44, 9, 6, 7, 9), (52, 15, 9, 6.5, 8.5))):
        for i in range(count):
            a = 2 * math.pi * i / count + rnd.uniform(-0.4, 0.4) + level
            k = rnd.uniform(0.35, 1.0)
            puffs.append((spread * k * math.cos(a), spread * k * 0.7 * math.sin(a), z + rnd.uniform(-2.5, 2.5),
                          rnd.uniform(s0, s1)))
    return cloud("SM_Olympus_CloudTower", 45, puffs)


def build_islet():
    m = Mesh("SM_Olympus_Islet", ["Grass", "Rock", "Cloud"], seed=46)
    rnd = m.rnd
    n = 14
    top = add_ring(m, circle(7.2, 0.0, n, rnd=rnd, jitter=0.9))
    fan(m, top, (0, 0, 0.35), "Grass")
    lip = add_ring(m, circle(7.6, -0.9, n, rnd=rnd, jitter=0.6, zjitter=0.2))
    bridge(m, top, lip, "Grass")
    prev = lip
    for k, (r, z) in enumerate(((6.4, -3.2), (4.2, -6.5), (1.8, -9.5))):
        ring = add_ring(m, circle(r, z, n, rot=k * 9, rnd=rnd, jitter=0.7, zjitter=0.6))
        bridge(m, prev, ring, "Rock")
        prev = ring
    fan(m, prev, (0.3, -0.2, -12.0), "Rock", up=False)
    for a, r, s in ((0.4, 7.4, 2.1), (2.3, 7.0, 1.7), (4.4, 7.6, 2.3), (5.5, 6.6, 1.5)):          # cloud at its skirt
        hull(m, blob(rnd, (r * math.cos(a), r * math.sin(a), -2.6), (s * 1.2, s * 1.2, s * 0.8), n=18, rough=0.08),
             "Cloud")
    return [m.finish()]


def build_temple():
    m = Mesh("SM_Olympus_Temple", ["Marble", "MarbleDark", "Gold", "Roof"], seed=47)
    for i, (sx, sy) in enumerate(((11.0, 7.5), (10.2, 6.7), (9.4, 5.9))):
        box(m, (0, 0, 0.175 + 0.35 * i), (sx, sy, 0.35), "MarbleDark" if i % 2 else "Marble")
    floor, ch = 1.05, 3.6
    xs = [-4.0, -2.4, -0.8, 0.8, 2.4, 4.0]
    spots = [(x, y) for x in xs for y in (-2.45, 2.45)] + [(x, y) for x in (-4.0, 4.0) for y in (-0.82, 0.82)]
    for x, y in spots:
        column(m, x, y, floor, ch, 0.3, flutes=4, plinth=False)
    box(m, (0, 0, floor + ch / 2), (5.6, 3.0, ch), "MarbleDark")                      # the inner room
    box(m, (0, -1.5, floor + 1.2), (1.2, 0.12, 2.4), "Gold")                          # its door
    ez = floor + ch
    box(m, (0, 0, ez + 0.275), (9.5, 6.0, 0.55), "Marble")
    box(m, (0, 0, ez + 0.66), (9.7, 6.2, 0.22), "Gold")
    z0, ridge, hx, hy = ez + 0.77, ez + 2.45, 5.0, 3.3
    v = [m.bm.verts.new(p) for p in ((-hx, -hy, z0), (-hx, hy, z0), (-hx, 0, ridge),
                                     (hx, -hy, z0), (hx, hy, z0), (hx, 0, ridge))]
    m.face((v[0], v[2], v[1]), "Marble")
    m.face((v[3], v[4], v[5]), "Marble")
    m.face((v[0], v[3], v[5], v[2]), "Roof")
    m.face((v[1], v[2], v[5], v[4]), "Roof")
    m.face((v[0], v[1], v[4], v[3]), "Marble")
    for x in (-hx, hx):
        hull(m, blob(m.rnd, (x, 0, ridge + 0.15), (0.3, 0.3, 0.35), n=8, rough=0.0), "Gold")
    return [m.finish()]


def build_cypress():
    m = Mesh("SM_Olympus_Cypress", ["Pine", "Bark"], seed=48)
    rnd = m.rnd
    tube(m, 0.0, 0.16, 0.9, 0.12, "Bark", n=6)
    prev = None
    for k, (z, r) in enumerate(((0.6, 0.3), (1.3, 0.78), (2.5, 0.72), (3.7, 0.45))):
        ring = add_ring(m, circle(r, z, 7, rot=k * 22, rnd=rnd, jitter=0.07, zjitter=0.1))
        if prev is None:
            cap(m, ring, "Pine", up=False)
        else:
            bridge(m, prev, ring, "Pine")
        prev = ring
    fan(m, prev, (0.05, 0.0, 4.8), "Pine")
    return [m.finish()]


STONE = {"Marble": MARBLE, "MarbleDark": MARBLE_DARK, "Gold": GOLD}
ASSETS = [
    Asset("SM_Olympus_Base", build_base, dict(STONE, Pool=POOL, Rock=ROCK)),
    Asset("SM_Olympus_Meander", build_meander, {"MarbleDark": MARBLE_DARK}),
    Asset("SM_Olympus_Terrace", build_terrace, dict(STONE, BandMid=MID)),
    Asset("SM_Olympus_Ramp", build_ramp, dict(STONE, BandMid=MID)),
    Asset("SM_Olympus_Step", build_step, STONE),
    Asset("SM_Olympus_Dome", build_dome, {"Marble": MARBLE, "MarbleDark": MARBLE_DARK, "BandTop": GOLD, "Sun": SUN}),
    Asset("SM_Olympus_DomeLarge", build_dome_large,
          {"Marble": MARBLE, "MarbleDark": MARBLE_DARK, "BandTop": GOLD, "Sun": SUN}),
    Asset("SM_Olympus_Column", build_column, {"Marble": MARBLE, "Gold": GOLD}),
    Asset("SM_Olympus_ColumnBroken", build_column_broken, {"Marble": MARBLE, "MarbleDark": MARBLE_DARK}),
    Asset("SM_Olympus_Arch", build_arch, STONE),
    Asset("SM_Olympus_Brazier", build_brazier, {"Gold": GOLD, "Ember": EMBER, "Flame": FLAME, "FlameCore": CORE}),
    Asset("SM_Olympus_Flame", build_flame, {"Flame": FLAME, "FlameCore": CORE}),
    Asset("SM_Olympus_CloudBankA", build_cloud_a, {"Cloud": CLOUD, "Shade": SHADE}),
    Asset("SM_Olympus_CloudBankB", build_cloud_b, {"Cloud": CLOUD, "Shade": SHADE}),
    Asset("SM_Olympus_CloudTower", build_cloud_tower, {"Cloud": CLOUD, "Shade": SHADE}),
    Asset("SM_Olympus_Islet", build_islet, {"Grass": GRASS, "Rock": ROCK, "Cloud": CLOUD}),
    Asset("SM_Olympus_Temple", build_temple, dict(STONE, Roof=ROOF)),
    Asset("SM_Olympus_Cypress", build_cypress, {"Pine": PINE, "Bark": BARK}),
]
# walkable pieces use the visual mesh as collision in Unreal (complex as simple); these have none at all
NO_COLLISION = ["SM_Olympus_Meander", "SM_Olympus_Flame", "SM_Olympus_CloudBankA", "SM_Olympus_CloudBankB",
                "SM_Olympus_CloudTower", "SM_Olympus_Islet", "SM_Olympus_Temple", "SM_Olympus_Cypress"]
