"""Cavern pack: caves, crystals, mines and a dragon's hoard (general purpose, cool palette).

For Light Sleeper (dragon's cave), the Midnight Freight mine stretch, Spooky Hollow caves and underground race sections.
Complements SM_Magma_Crystal / TunnelArch / MineCart with a non-volcanic look: dark cool slate, glowing crystals and
mushrooms for the light read, warm gold for the hoard. Everything is built from a few big facets: tapered n-gon towers
(`tower`) for stalagmites, hexagonal prisms with points (`shard`) for crystals, jittered chamfered boxes (`chunk`) for
walls and rock, lofted mounds (`mound`) for coin piles.

Wall pieces follow the crag pack: they run along X, the PLAY SIDE faces -Y with its face about the plane y = 0 and rock
behind it (+Y), cut flat at the joints x = +-2 (wall) or x = +-4 (tunnel mouth), so they line up on a 4 m grid.

  * SM_Cavern_Stalagmite_A  1.4 x 1.3 x 3 m tall faceted cone, two tipped wet drip rings, two stubs at the foot.
                            Base centre. 1 hull.
  * SM_Cavern_Stalagmite_B  1.9 x 1.7 x 2 m cluster of three short stalagmites on a rock foot. Base centre. 3 hulls.
  * SM_Cavern_Stalactite_A  2.1 x 1.8 x 2.5 m ceiling plate with five hanging stalactites. Pivot = TOP centre (z = 0 is
                            the ceiling, everything hangs below). No collision.
  * SM_Cavern_Crystal_A     1.6 x 1.5 x 2 m cluster of five blue hexagonal crystals on a dark rock. Base centre. 2 hulls.
  * SM_Cavern_Crystal_B     3.2 x 3.9 x 4 m big pink crystal formation, eight shards. Base centre. 3 hulls.
  * SM_Cavern_Wall          4 x 4 x 5 m lumpy cave wall module (2.5 m of rock behind the face, the rest is lip and
                            boulders): stacked rocks leaning back slightly, a lumpy skyline, a
                            ceiling lip jutting 1.1 m over the play side (dark underneath), boulders at the foot.
                            Pivot = base, centre of the play face (y = 0). 2 hulls (body, lip).
  * SM_Cavern_TunnelMouth   8 x 3.9 x 6.4 m rock face with a timber-framed tunnel, opening 4 m wide and 3.5 m clear, open
                            right through along +Y (dark lining). Two wall modules wide. Pivot = base, centre of the
                            opening at the front face (y = 0). 3 hulls (two sides, roof).
  * SM_Cavern_MineSupport   4 x 0.5 x 4 m timber frame (posts, cap beam, braces, iron straps) with a hanging lantern;
                            3.2 m wide and 3.45 m clear between the posts, the lantern hangs to z 2.6. Passage along Y.
                            Base centre. 3 hulls (posts, cap beam).
  * SM_Cavern_MineRail      1.6 x 4 x 0.2 m straight mine track along Y: two iron rails (0.55 m off centre, like
                            SM_Magma_MineCart) on six sleepers; tiles every 4 m. Base centre. 1 low box (sleeper tops).
  * SM_Cavern_CoinPile_A    6.8 x 5.2 x 1.7 m hoard mound (3.4 m to the sword's pommel): brass foot, bright gold top
                            about 2 m across and flat enough to stand on, spill heaps, coins, two goblets, a crown,
                            gems and a big sword stuck in the top. Base centre. 1 hull (the mound; the sword has none).
  * SM_Cavern_CoinPile_B    1.6 x 1.6 x 0.5 m small coin heap with a few stray coins. Base centre. 1 hull.
  * SM_Cavern_TreasureChest 1.8 x 1.35 x 1.5 m open chest (lid up at the back, -X), gold heaped over the rim and spilling
                            out of the front (+X). Base centre. 1 box.
  * SM_Cavern_Gem           0.5 x 0.5 x 0.6 m brilliant-cut gem, pickup sized. Pivot = centre. No collision.
  * SM_Cavern_GlowShroom    1.1 x 1 x 0.85 m cluster of five domed glowing cave mushrooms, pale gills. Base centre. No collision.
  * SM_Cavern_Bones         1.5 x 1 x 0.4 m cartoon skull and bones scatter. Base centre. No collision.
  * SM_Cavern_Floor_Pool    4 x 3 x 0.4 m shallow cave pool: rocky rim, water with a glowing spring in the middle.
                            Pivot = centre at the water line (z = 0); the rim reaches 0.15 m below. No collision.
"""
import math
from mathutils import Vector, Matrix, Euler
from kit_lib import *
from props_palette import mi
from magma import hull, blob, obox
from dock import loft, beam

# TUNE
JIT = 0.1               # corner jitter of rock chunks, m
SHRINK = 0.04           # collision sits this far inside the visual, m
WALL_LEN = 4.0          # wall module length along X, m
WALL_DEPTH = 2.5        # rock behind the play face, m
WALL_H = 5.0            # wall height, m
LIP_OUT = 1.1           # how far the ceiling lip juts over the play side, m
TUNNEL_W = 4.0          # tunnel opening between the rock faces, m
TUNNEL_CLEAR = 3.5      # clear height under the lintel, m
GAUGE = 0.55            # half the distance between the rails (matches SM_Magma_MineCart), m
COIN_R = 0.16           # coin radius, m
COIN_T = 0.045          # coin thickness, m
FACE_OUT = (-0.34, 0.1)  # how far each wall chunk bulges out of (or sinks into) the face line, m
COURSE_JIT = 0.18       # each wall chunk shifts up or down from its course by up to this, m
TOP_JIT = 0.4           # lumpy skyline: top-course chunks rise or drop by up to this, m

EXTRA_COLOURS = {
    # cool slate for cave rock (the palette's stones are neutral grey) and a lighter, slightly glossy wet stone
    "PropCavernStone": ((0.1, 0.12, 0.16), 0.16, 0.0, 1.0),
    "PropCavernWet": ((0.26, 0.32, 0.4), 0.12, 0.0, 0.55),
}

STONE = {"Stone": mi("PropCavernStone"), "Wet": mi("PropCavernWet")}


# ---- helpers -------------------------------------------------------------------------------------------------------
def place(m, build, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Run `build()` (adds geometry to m round the origin), then move what it added: scale, rotate (XYZ, radians),
    translate."""
    before = set(m.bm.verts)
    build()
    mat = Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(scale, 4)
    for v in m.bm.verts:
        if v not in before:
            v.co = mat @ v.co


def tower(m, levels, n=7, centre=(0.0, 0.0), rot=0.0, jit=0.0, lean=(0.0, 0.0), tip_slot=None, wobble=0.0):
    """Tapered faceted n-gon body: levels = [(z, radius, slot of the band to the next level)], in order along the
    body (up or down). A last radius of 0 ends in a point. `lean` shifts each level by lean * |z - z0| ** 1.4.
    `wobble` tips each inner ring by up to that slope (rings no longer level: drip rings look poured, not turned)."""
    rnd = m.rnd
    loops = []
    z0 = levels[0][0]
    phase = [rnd.uniform(-0.1, 0.1) for _ in range(n)]
    for li, (z, r, _) in enumerate(levels):
        k = abs(z - z0) ** 1.4
        cx, cy = centre[0] + lean[0] * k, centre[1] + lean[1] * k
        if r <= 0:
            loops.append(m.bm.verts.new((cx, cy, z)))
            continue
        tx, ty = (rnd.uniform(-wobble, wobble), rnd.uniform(-wobble, wobble)) if 0 < li else (0.0, 0.0)
        ring = []
        for i in range(n):
            a = math.radians(rot) + 2 * math.pi * (i + phase[i]) / n
            q = r * (1 + rnd.uniform(-jit, jit))
            ring.append((cx + q * math.cos(a), cy + q * math.sin(a), z + (tx * math.cos(a) + ty * math.sin(a)) * r))
        loops.append(add_ring(m, ring))
    cap(m, loops[0], levels[0][2], up=False)
    for i in range(len(loops) - 1):
        a, b = loops[i], loops[i + 1]
        if isinstance(b, bmesh.types.BMVert):
            for j in range(n):
                m.face([a[j], a[(j + 1) % n], b], tip_slot or levels[i][2])
        else:
            bridge(m, a, b, levels[i][2])
    if not isinstance(loops[-1], bmesh.types.BMVert):
        cap(m, loops[-1], levels[-1][2])


def shard(m, base, d, r, h, slot, tip=1.7, n=6, spin=0.0):
    """Crystal: n-sided prism from `base` along direction d, `h` long, radius r, ending in a point."""
    base, d = Vector(base), Vector(d).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    s = math.radians(spin)

    def ring(c, q):
        return [c + (u * math.cos(s + 2 * math.pi * i / n) + v * math.sin(s + 2 * math.pi * i / n)) * q for i in range(n)]

    r0, r1 = add_ring(m, ring(base, r)), add_ring(m, ring(base + d * h, r * 0.94))
    t = m.bm.verts.new(base + d * (h + r * tip))
    cap(m, r0, slot, up=False)
    bridge(m, r0, r1, slot)
    for i in range(n):
        m.face([r1[i], r1[(i + 1) % n], t], slot)
    return [tuple(p) for p in ring(base, r)] + [tuple(base + d * (h + r * tip))]


def chunk_pts(rnd, lo, hi, bev=0.25, jit=JIT, clip_x=None, front_jit=0.0):
    """Points of a chamfered, jittered box (24 points, 3 per corner); clip_x clamps x to +-clip_x (a flat joint).
    front_jit moves each front (low y) corner in y by up to that much, so the face slants and facets."""
    pts = []
    for sx in (0, 1):
        for sy in (0, 1):
            for sz in (0, 1):
                c = [hi[0] if sx else lo[0], hi[1] if sy else lo[1], hi[2] if sz else lo[2]]
                if not sy and front_jit:
                    c[1] += rnd.uniform(-front_jit, front_jit)
                sgn = [-1 if sx else 1, -1 if sy else 1, -1 if sz else 1]
                for ax in range(3):
                    p = list(c)
                    for o in range(3):
                        if o != ax:
                            p[o] += sgn[o] * bev * 0.5
                    p = [p[k] + rnd.uniform(-jit, jit) for k in range(3)]
                    if clip_x is not None:
                        p[0] = max(-clip_x, min(clip_x, p[0]))
                    pts.append(tuple(p))
    return pts


def chunk(m, lo, hi, slot, bev=0.25, jit=JIT, clip_x=None, down_slot=None, side_slots=None, front_jit=0.0):
    """A faceted rock chunk. down_slot paints faces pointing down; side_slots = [(normal, min dot, slot)]."""
    faces = hull(m, chunk_pts(m.rnd, lo, hi, bev, jit, clip_x, front_jit), slot)
    m.bm.normal_update()
    for f in faces:
        if not f.is_valid:
            continue
        if down_slot and f.normal.z < -0.5:
            f.material_index = m.slots.index(down_slot)
        for nrm, lim, sl in side_slots or []:
            if f.normal.dot(Vector(nrm)) > lim:
                f.material_index = m.slots.index(sl)
    return faces


def shrink(pts, d=SHRINK, centre=None):
    c = Vector(centre) if centre else sum((Vector(p) for p in pts), Vector()) / len(pts)
    out = []
    for p in pts:
        q = Vector(p) - c
        out.append(tuple(c + q * max(0.0, (q.length - d) / max(q.length, 1e-6))))
    return out


def coin(m, centre, normal=(0, 0, 1), slot="Shine", r=COIN_R, t=COIN_T, spin=0.0):
    """A chunky hexagonal coin lying on `normal`."""
    def build():
        loft(m, 6, [(r, -t / 2, slot), (r, t / 2, slot)], turn=spin)
    q = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
    place(m, build, centre, q.to_euler())


def gem(m, centre, size, slot, rot=(0, 0, 0), n=6, crown=0.45, pav=1.05):
    """Cut gem: flat table, crown, girdle, pointed pavilion. `size` = girdle radius; crown / pav = heights above and
    below the girdle in girdle radii."""
    def build():
        r = size
        t = add_ring(m, [(0.55 * r * math.cos(2 * math.pi * (i + 0.5) / n), 0.55 * r * math.sin(2 * math.pi * (i + 0.5) / n), crown * r) for i in range(n)])
        g0 = add_ring(m, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0.08 * r) for i in range(n)])
        g1 = add_ring(m, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), -0.08 * r) for i in range(n)])
        tip = m.bm.verts.new((0, 0, -pav * r))
        cap(m, t, slot)
        for i in range(n):                                   # crown: a quad from each table edge to the girdle
            j = (i + 1) % n
            m.face([g0[j], t[j], t[i]], slot)
            m.face([g0[i], g0[j], t[i]], slot)
        bridge(m, g1, g0, slot)
        for i in range(n):
            m.face([g1[(i + 1) % n], g1[i], tip], slot)
    place(m, build, centre, rot)


def goblet(m, loc, rot, s=1.0):
    def build():
        loft(m, 8, [(0.13 * s, 0.0, "Gold"), (0.12 * s, 0.04 * s, "Gold"), (0.035 * s, 0.08 * s, "Gold"),
                    (0.035 * s, 0.2 * s, "Gold"), (0.1 * s, 0.24 * s, "Gold"), (0.15 * s, 0.4 * s, "Gold"),
                    (0.12 * s, 0.4 * s, "Shine"), (0.12 * s, 0.37 * s, "Shine")])
    place(m, build, loc, rot)


def mound(m, rx, ry, prof, n, slot, top_slot, jit=0.06, band_slots=None):
    """Lofted mound: prof = [(rho, z)] from the foot (rho 1) to the top; the top ring is capped flat in top_slot.
    Returns all points (for collision) and a height function."""
    loops, pts = [], []
    ph = [m.rnd.uniform(-0.15, 0.15) for _ in range(n)]
    for rho, z in prof:
        ring = []
        for i in range(n):
            a = 2 * math.pi * (i + ph[i]) / n
            k = rho * (1 + m.rnd.uniform(-jit, jit))
            ring.append((rx * k * math.cos(a), ry * k * math.sin(a), z))
        loops.append(add_ring(m, ring))
        pts += ring
    cap(m, loops[0], slot, up=False)
    for k, (a, b) in enumerate(zip(loops, loops[1:])):
        bridge(m, a, b, band_slots[k] if band_slots else slot)
    cap(m, loops[-1], top_slot)

    def height(x, y):
        rho = math.sqrt((x / rx) ** 2 + (y / ry) ** 2)
        if rho <= prof[-1][0]:
            return prof[-1][1]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if r1 <= rho <= r0:
                return z0 + (z1 - z0) * (r0 - rho) / (r0 - r1)
        return 0.0

    def normal(x, y):
        e = 0.05
        gx = (height(x + e, y) - height(x - e, y)) / (2 * e)
        gy = (height(x, y + e) - height(x, y - e)) / (2 * e)
        return Vector((-gx, -gy, 1)).normalized()
    return pts, height, normal


def strew_coins(m, count, rx, ry, height, normal, rho_max=0.95, slot="Shine", sink=0.012, high_slot=None, high_z=99.0):
    """Coins lying on a mound; above high_z they use high_slot (contrast against a differently coloured band)."""
    for _ in range(count):
        a = m.rnd.uniform(0, 2 * math.pi)
        rho = math.sqrt(m.rnd.uniform(0.0, 1.0)) * rho_max
        x, y = rx * rho * math.cos(a), ry * rho * math.sin(a)
        nrm = normal(x, y) + Vector((m.rnd.uniform(-0.25, 0.25), m.rnd.uniform(-0.25, 0.25), 0))
        z = height(x, y)
        coin(m, (x, y, z + COIN_T / 2 - sink), nrm, high_slot if high_slot and z > high_z else slot,
             spin=m.rnd.uniform(0, 60))


# ---- stalagmites ---------------------------------------------------------------------------------------------------
def drip_levels(z_r, rings, top):
    """Stalagmite levels from (z, r) pairs, with a wet drip ring (a bulging lip) at each z in `rings`."""
    out = []
    for z, r in z_r:
        if z in rings:
            out += [(z - 0.06, r, "Wet"), (z + 0.04, r * 1.16, "Wet"), (z + 0.14, r * 1.0, "Stone")]
        else:
            out.append((z, r, "Stone"))
    out.append((top, 0.0, "Wet"))
    return out


def build_stalagmite_a():
    m = Mesh("SM_Cavern_Stalagmite_A", ["Stone", "Wet"], seed=3)
    lv = drip_levels([(-0.1, 0.66), (0.12, 0.6), (0.45, 0.5), (1.05, 0.4), (1.7, 0.27), (2.3, 0.16)], (1.05, 1.7), 3.0)
    tower(m, lv, n=7, jit=0.12, lean=(0.05, -0.035), tip_slot="Wet", wobble=0.35)
    for a, r, h in ((0.6, 0.3, 0.75), (3.4, 0.22, 0.5)):    # stubby side spikes at the foot
        tower(m, [(-0.05, r, "Stone"), (h * 0.55, r * 0.55, "Stone"), (h, 0.0, "Wet")], n=6,
              centre=(0.5 * math.cos(a), 0.5 * math.sin(a)), jit=0.1, lean=(0.08 * math.cos(a), 0.08 * math.sin(a)),
              tip_slot="Wet", wobble=0.2)
    hull_pts = [p for z, r in ((0.0, 0.55), (1.2, 0.36), (2.6, 0.1)) for p in poly_ring(7, r, r, z)]
    return [m.finish()] + collision_hulls(m.name, [hull_pts])


def build_stalagmite_b():
    m = Mesh("SM_Cavern_Stalagmite_B", ["Stone", "Wet"], seed=5)
    hull(m, blob(m.rnd, (0, 0, 0.05), (1.05, 0.95, 0.3), n=14, rough=0.12, zmin=-0.1), "Stone")
    spikes = [((0.15, 0.1), 0.5, 1.9, (0.03, 0.02), (0.8,)),
              ((-0.55, -0.3), 0.36, 1.2, (-0.06, -0.04), (0.55,)),
              ((0.45, -0.55), 0.3, 0.85, (0.06, -0.06), ())]
    cols = []
    for (x, y), r, h, lean, rings in spikes:
        zr = [(0.0, r), (0.15, r * 0.97), (h * 0.42, r * 0.72), (h * 0.75, r * 0.42)]
        zr = [(round(z, 2), q) for z, q in zr]
        rr = tuple(round(h * 0.42, 2) for _ in rings)
        tower(m, drip_levels(zr, rr, h), n=6, centre=(x, y), jit=0.1, lean=lean, rot=m.rnd.uniform(0, 60),
              tip_slot="Wet", wobble=0.3)
        cols.append([(x + p[0], y + p[1], p[2]) for z, q in ((0.0, r * 0.9), (h * 0.8, r * 0.3)) for p in
                     poly_ring(6, q, q, z)])
    return [m.finish()] + collision_hulls(m.name, cols)


def build_stalactite_a():
    m = Mesh("SM_Cavern_Stalactite_A", ["Stone", "Wet"], seed=7)
    hull(m, [(x, y, min(z, 0.0)) for x, y, z in blob(m.rnd, (0, 0, -0.22), (1.1, 1.0, 0.3), n=16, rough=0.12)], "Stone")
    for (x, y), r, h in (((0.1, 0.05), 0.42, 2.5), ((-0.55, 0.4), 0.32, 1.8), ((0.55, -0.45), 0.3, 1.5),
                         ((-0.35, -0.55), 0.24, 1.1), ((0.6, 0.5), 0.22, 0.95)):
        lv = [(-0.16, r, "Stone"), (-0.3, r * 0.95, "Stone"), (-h * 0.45, r * 0.62, "Stone"),
              (-h * 0.45 - 0.06, r * 0.72, "Wet"), (-h * 0.45 - 0.16, r * 0.55, "Stone"),
              (-h * 0.8, r * 0.28, "Wet"), (-h, 0.0, "Wet")]
        tower(m, lv, n=6, centre=(x, y), jit=0.1, lean=(m.rnd.uniform(-0.04, 0.04), m.rnd.uniform(-0.04, 0.04)),
              rot=m.rnd.uniform(0, 60), tip_slot="Wet", wobble=0.3)
    return [m.finish()]


# ---- crystals ------------------------------------------------------------------------------------------------------
def crystal_cluster(name, seed, scale, specs, base_radii):
    """specs = [(azimuth deg, tilt deg, offset from centre, height, radius)] in units of `scale`."""
    def build():
        m = Mesh(name, ["Crystal", "Base"], seed=seed)
        bx, by, bz = (v * scale for v in base_radii)
        base_pts = blob(m.rnd, (0, 0, bz * 0.3), (bx, by, bz), n=14, rough=0.14, zmin=-0.08 * scale)
        hull(m, base_pts, "Base")
        shard_pts = []
        for az, tilt, off, h, r in specs:
            a, t = math.radians(az), math.radians(tilt)
            d = (math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t))
            b = (off * scale * math.cos(a), off * scale * math.sin(a), 0.05 * scale)
            shard_pts.append(shard(m, b, d, r * scale, h * scale, "Crystal", spin=m.rnd.uniform(0, 60)))
        cols = [shrink(base_pts), shrink(shard_pts[0], 0.03)]
        if len(shard_pts) > 6:
            cols.append(shrink([p for s in shard_pts[1:4] for p in s], 0.05))
        return [m.finish()] + collision_hulls(name, cols)
    return build


build_crystal_a = crystal_cluster("SM_Cavern_Crystal_A", 11, 1.0,
                                  [(0, 4, 0.0, 1.45, 0.22), (20, 32, 0.28, 0.95, 0.17), (130, 28, 0.3, 1.1, 0.16),
                                   (215, 38, 0.32, 0.7, 0.14), (290, 24, 0.26, 0.85, 0.15)], (0.72, 0.66, 0.28))
build_crystal_b = crystal_cluster("SM_Cavern_Crystal_B", 13, 2.0,
                                  [(0, 6, 0.0, 1.45, 0.24), (40, 26, 0.32, 1.05, 0.19), (110, 34, 0.34, 0.85, 0.17),
                                   (175, 22, 0.28, 1.15, 0.18), (235, 40, 0.36, 0.6, 0.14), (300, 30, 0.3, 0.9, 0.16),
                                   (70, 55, 0.5, 0.45, 0.11), (260, 58, 0.52, 0.4, 0.1)], (0.78, 0.72, 0.26))


# ---- walls and tunnels ---------------------------------------------------------------------------------------------
def rock_face(m, x0, x1, z0, z1, depth, front, clip, rows=(0.9, 1.5), widths=(1.1, 2.1), top_jit=0.0, **kw):
    """Fill x0..x1, z0..z1 with rows of overlapping rock chunks like rough courses of stone. front(z) gives the play
    face y at that height (smaller = further out over the play side); chunks run back to `depth`. Each chunk sits a
    little higher or lower than its course and bulges out by its own amount, so the face reads as stacked boulders,
    not masonry; top_jit lifts or drops each chunk of the top course so the skyline is lumpy, not a flat slab."""
    z = z0
    while z < z1 - 0.2:
        h = min(m.rnd.uniform(*rows), z1 - z)
        if z1 - (z + h) < 0.5:
            h = z1 - z
        last = z + h >= z1 - 1e-6
        x = x0 - m.rnd.uniform(0.2, 0.6)
        while x < x1:
            w = m.rnd.uniform(*widths)
            if x1 - (x + w) < 0.6:
                w = x1 - x + 0.3
            f = front(z + h / 2) + m.rnd.uniform(*FACE_OUT)
            dz = m.rnd.uniform(-COURSE_JIT, COURSE_JIT) if z > z0 + 0.05 else 0.0
            top = z + h + 0.12 + dz + (m.rnd.uniform(-top_jit, top_jit * 0.6) if last else 0.0)
            chunk(m, (x - 0.12, f, z - 0.12 + dz), (x + w + 0.12, depth, top), "Stone", bev=0.45, jit=0.09,
                  clip_x=clip, front_jit=0.22, **kw)
            x += w
        z += h


def build_wall():
    m = Mesh("SM_Cavern_Wall", ["Stone", "Dark"], seed=17)
    c, D, H = WALL_LEN / 2, WALL_DEPTH, WALL_H
    # dark backing slab: shows in the grooves between chunks
    chunk(m, (-c + 0.03, 0.2, -0.1), (c - 0.03, D - 0.05, H - 1.0), "Dark", bev=0.1, jit=0.02, clip_x=c - 0.03)

    def front(z):                                  # leans back a little, then the lip juts out over the play side
        return 0.1 * z / 3.3 - 0.15 if z < 3.4 else -LIP_OUT + 0.4 * (z - 3.4) / 1.6
    rock_face(m, -c, c, -0.1, 3.4, D, front, c)
    rock_face(m, -c, c, 3.4, H - 0.22, D, front, c, rows=(0.8, 1.0), widths=(1.3, 2.3), top_jit=TOP_JIT,
              down_slot="Dark")
    hull(m, blob(m.rnd, (0.9, -0.5, 0.18), (0.42, 0.34, 0.32), n=10, rough=0.15, zmin=-0.05), "Stone")
    hull(m, blob(m.rnd, (-1.2, -0.42, 0.12), (0.28, 0.24, 0.22), n=9, rough=0.15, zmin=-0.05), "Stone")
    s = SHRINK
    body = [(x, y, z) for x in (-c + s, c - s) for y in (0.0, D - s) for z in (0.0, 3.4)]
    lip = [(x, y, z) for x in (-c + s, c - s) for y in (-LIP_OUT + 0.3, D - s) for z in (3.6, H - 0.2)]
    return [m.finish()] + collision_hulls(m.name, [body, lip])


def build_tunnel_mouth():
    m = Mesh("SM_Cavern_TunnelMouth", ["Stone", "Timber", "Dark"], seed=19)
    hw, D, top = 4.0, 3.0, 6.0
    o = TUNNEL_W / 2                                           # rock inner face
    clear = TUNNEL_CLEAR

    def front(z):
        return 0.06 * z - 0.2
    for side in (-1, 1):
        lining = [((-side, 0, 0), 0.55, "Dark")]
        x0, x1 = (-hw, -o) if side < 0 else (o, hw)
        # inner edge clamped flat so the opening stays clean: build within x0..x1 and clip on the far joint only
        z = -0.1
        while z < clear + 0.6:
            h = m.rnd.uniform(1.0, 1.5)
            f = front(z) + m.rnd.uniform(-0.15, 0.1)
            chunk(m, (x0 - 0.1, f, z - 0.1), (x1 + 0.1, D, z + h + 0.1), "Stone", bev=0.32, jit=0.08, clip_x=hw,
                  side_slots=lining, front_jit=0.2)
            z += h
        hull(m, blob(m.rnd, (side * (o + 1.3), -0.45, 0.2), (0.5, 0.38, 0.36), n=10, rough=0.15, zmin=-0.05), "Stone")
    rock_face(m, -hw, hw, clear + 0.3, top - 0.22, D, lambda z: front(z) - 0.15, hw, rows=(0.9, 1.3), widths=(1.4, 2.4),
              top_jit=TOP_JIT, down_slot="Dark")
    # dark lining of the tunnel: walls and ceiling just inside the rock, seen through the opening
    for side in (-1, 1):
        chamfer_box(m, (side * (o + 0.08), D / 2 + 0.1, clear / 2 + 0.2), (0.2, D - 0.3, clear + 0.6), 0.03, "Dark")
    chamfer_box(m, (0, D / 2 + 0.1, clear + 0.45), (TUNNEL_W + 0.3, D - 0.3, 0.2), 0.03, "Dark")
    # timber portal at the front, a second frame inside
    for y, s in ((-0.45, 1.0), (D - 0.6, 0.9)):
        for side in (-1, 1):
            chamfer_box(m, (side * (o - 0.18), y, clear / 2), (0.34 * s, 0.34 * s, clear), 0.05, "Timber", jitter=0.02)
        chamfer_box(m, (0, y, clear + 0.18), (TUNNEL_W + 0.4, 0.38 * s, 0.36), 0.05, "Timber", jitter=0.02)
        for side in (-1, 1):                                   # corner braces
            beam(m, (side * (o - 0.3), y, clear - 0.75), (side * (o - 1.0), y, clear - 0.02), 0.09, "Timber", n=4)
    s = SHRINK
    sides = [[(sx * x, y, z) for x in (o + 0.05, hw - s) for y in (0.0, D - s) for z in (0.0, clear + 0.4)]
             for sx in (-1, 1)]
    roof = [(x, y, z) for x in (-hw + s, hw - s) for y in (-0.1, D - s) for z in (clear + 0.4, top - 0.3)]
    return [m.finish()] + collision_hulls(m.name, sides + [roof])


def build_mine_support():
    m = Mesh("SM_Cavern_MineSupport", ["Timber", "Iron", "Lamp"], seed=23)
    px, top = 1.78, 3.6
    for side in (-1, 1):
        chamfer_box(m, (side * px, 0, top / 2), (0.3, 0.3, top + 0.02), 0.05, "Timber", jitter=0.02)
        chamfer_box(m, (side * px, 0, 0.12), (0.4, 0.4, 0.24), 0.04, "Iron")             # iron shoe
        beam(m, (side * (px - 0.1), 0, top - 0.85), (side * (px - 0.85), 0, top - 0.06), 0.08, "Timber", n=4)
        for z in (top - 0.05,):                                                      # strap over the joint
            chamfer_box(m, (side * px, 0, z), (0.36, 0.36, 0.12), 0.02, "Iron")
    chamfer_box(m, (0, 0, top + 0.18), (4.0, 0.36, 0.36), 0.05, "Timber", jitter=0.025)
    for x in (-1.0, 1.0):
        chamfer_box(m, (x, 0, top + 0.18), (0.1, 0.4, 0.4), 0.015, "Iron")
    # lantern hanging from the middle of the cap beam
    hook = top
    beam(m, (0, 0, hook), (0, 0, hook - 0.45), 0.02, "Iron", n=4)
    chamfer_box(m, (0, 0, hook - 0.06), (0.14, 0.14, 0.08), 0.02, "Iron")
    lz = hook - 0.45
    loft(m, 4, [(0.27, lz, "Iron"), (0.06, lz + 0.18, "Iron")], turn=45)
    chamfer_box(m, (0, 0, lz - 0.25), (0.3, 0.3, 0.44), 0.05, "Lamp")
    chamfer_box(m, (0, 0, lz - 0.5), (0.38, 0.38, 0.07), 0.015, "Iron")
    for a in (-1, 1):
        for b in (-1, 1):
            beam(m, (a * 0.17, b * 0.17, lz - 0.5), (a * 0.17, b * 0.17, lz), 0.022, "Iron", n=4)
    s = SHRINK
    posts = [[(side * px + dx, dy, z) for dx in (-0.14, 0.14) for dy in (-0.14, 0.14) for z in (0.0, top)]
             for side in (-1, 1)]
    beam_c = [(x, y, z) for x in (-2.0 + s, 2.0 - s) for y in (-0.16, 0.16) for z in (top, top + 0.34)]
    return [m.finish()] + collision_hulls(m.name, posts + [beam_c])


def build_mine_rail():
    m = Mesh("SM_Cavern_MineRail", ["Timber", "Iron"], seed=29)
    n = 6
    for i in range(n):
        y = -2.0 + (i + 0.5) * 4.0 / n + m.rnd.uniform(-0.04, 0.04)
        chamfer_box(m, (m.rnd.uniform(-0.04, 0.04), y, 0.04), (1.55 + m.rnd.uniform(-0.05, 0.05), 0.26, 0.12), 0.03,
                    "Timber", jitter=0.015)
    for x in (-GAUGE, GAUGE):
        chamfer_box(m, (x, 0, 0.14), (0.1, 4.0, 0.12), 0.02, "Iron")
        chamfer_box(m, (x, 0, 0.1), (0.16, 4.0, 0.04), 0.01, "Iron")
    return [m.finish(), collision_box(m.name, (1.5, 4.0, 0.1), (0, 0, 0.05))]


# ---- hoard ---------------------------------------------------------------------------------------------------------
def crown(m, loc, rot, s=1.0):
    def build():
        n, r = 8, 0.3 * s
        rings = [add_ring(m, [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z)
                              for i in range(n)])
                 for q, z in ((r, 0.0), (r * 1.05, 0.16 * s), (r * 0.9, 0.16 * s), (r * 0.86, 0.0))]
        for k in range(4):                                     # hollow band: outside, rim, inside, foot
            bridge(m, rings[k], rings[(k + 1) % 4], "Gold")
        for i in range(0, n, 2):                               # five-ish points round the rim
            a0, a1, am = (2 * math.pi * i / n, 2 * math.pi * (i + 1.6) / n, 2 * math.pi * (i + 0.8) / n)
            hull(m, [(r * k * math.cos(a), r * k * math.sin(a), 0.14 * s) for k in (0.92, 1.05) for a in (a0, a1)]
                 + [(r * 1.08 * math.cos(am), r * 1.08 * math.sin(am), 0.42 * s)], "Shine")
            gem(m, (r * 1.07 * math.cos(am), r * 1.07 * math.sin(am), 0.08 * s), 0.05 * s, "Gem",
                rot=(0, math.pi / 2, am))
    place(m, build, loc, rot)


def sword(m, loc, rot, s=1.0):
    """Sword pointing down (tip at the origin), blade 1.1 m."""
    def build():
        w, t = 0.085 * s, 0.025 * s
        sec = [(w, 0, 0), (0, t, 0), (-w, 0, 0), (0, -t, 0)]
        hull(m, [(x, y, 0.18 * s) for x, y, _ in sec] + [(x, y, 1.1 * s) for x, y, _ in sec] + [(0, 0, 0)], "Steel")
        chamfer_box(m, (0, 0, 1.14 * s), (0.46 * s, 0.09 * s, 0.08 * s), 0.02 * s, "Gold")
        beam(m, (0, 0, 1.16 * s), (0, 0, 1.42 * s), 0.035 * s, "Shine", n=5)
        hull(m, blob(m.rnd, (0, 0, 1.47 * s), (0.065 * s, 0.065 * s, 0.065 * s), n=8, rough=0.05), "Gem")
    place(m, build, loc, rot)


def build_coin_pile_a():
    m = Mesh("SM_Cavern_CoinPile_A", ["Gold", "Shine", "Gem", "Steel"], seed=31)
    rx, ry = 2.75, 2.25
    prof = [(1.0, 0.0), (0.9, 0.22), (0.7, 0.9), (0.5, 1.42), (0.36, 1.66)]
    pts, height, normal = mound(m, rx, ry, prof, 11, "Gold", "Shine", jit=0.08,
                                band_slots=["Gold", "Gold", "Shine", "Shine"])
    # lumpy spill heaps round the foot, so the outline is not a lampshade
    for a, r in ((0.3, 0.8), (1.9, 0.65), (3.3, 0.9), (4.6, 0.7)):
        cx, cy = rx * 0.92 * math.cos(a), ry * 0.92 * math.sin(a)
        hull(m, blob(m.rnd, (cx, cy, 0.0), (r, r * 0.85, r * 0.42), n=12, rough=0.12, zmin=0.0), "Gold")
    strew_coins(m, 34, rx, ry, height, normal, rho_max=0.97, high_slot="Gold", high_z=0.9)
    for _ in range(9):                                         # brass coins on the bright top, so they read
        a, rho = m.rnd.uniform(0, 2 * math.pi), m.rnd.uniform(0.0, 0.33)
        x, y = rx * rho * math.cos(a), ry * rho * math.sin(a)
        coin(m, (x, y, prof[-1][1] + COIN_T / 2 - 0.01), (m.rnd.uniform(-0.2, 0.2), m.rnd.uniform(-0.2, 0.2), 1), "Gold",
             spin=m.rnd.uniform(0, 60))
    top = prof[-1][1]
    goblet(m, (0.55, -0.35, top - 0.05), (0.0, 0.0, 0.0), 2.4)
    goblet(m, (-1.7, 0.9, height(-1.7, 0.9) - 0.1), (-0.5, 0.35, 1.0), 2.0)
    cx, cy = 1.45, -0.95
    up = (normal(cx, cy) + Vector((0, 0, 1))).normalized()   # half-way to upright, so it reads as a crown, not a ring
    crown(m, (cx, cy, height(cx, cy) + 0.04), up.to_track_quat("Z", "Y").to_euler(), 1.7)
    sword(m, (-0.45, 0.1, top - 0.55), (0.18, -0.12, 0.9), 1.5)
    for (x, y), sz in (((0.3, 0.6), 0.2), ((1.9, 0.7), 0.17), ((-1.2, -1.2), 0.2), ((0.9, 1.3), 0.15),
                       ((-2.2, -0.2), 0.16)):
        gem(m, (x, y, height(x, y) + sz * 0.2), sz, "Gem", rot=(m.rnd.uniform(-0.6, 0.6), m.rnd.uniform(-0.6, 0.6), 0))
    for _ in range(7):                                         # coins on the ground round the foot
        a = m.rnd.uniform(0, 2 * math.pi)
        d = m.rnd.uniform(1.12, 1.3)
        coin(m, (rx * d * math.cos(a), ry * d * math.sin(a), COIN_T / 2), (0, 0, 1), spin=m.rnd.uniform(0, 60))
    col = [(p[0] * 0.95, p[1] * 0.95, min(p[2], top - 0.04)) for p in pts]
    return [m.finish()] + collision_hulls(m.name, [col])


def build_coin_pile_b():
    m = Mesh("SM_Cavern_CoinPile_B", ["Gold", "Shine"], seed=37)
    rx, ry = 0.7, 0.62
    prof = [(1.0, 0.0), (0.8, 0.22), (0.45, 0.4), (0.22, 0.45)]
    pts, height, normal = mound(m, rx, ry, prof, 8, "Gold", "Shine", jit=0.08, band_slots=["Gold", "Shine", "Shine"])
    strew_coins(m, 8, rx, ry, height, normal, rho_max=0.9, high_slot="Gold", high_z=0.2)
    for _ in range(5):
        a = m.rnd.uniform(0, 2 * math.pi)
        d = m.rnd.uniform(0.85, 1.12)
        tilt = (m.rnd.uniform(-0.15, 0.15), m.rnd.uniform(-0.15, 0.15), 1)
        coin(m, (rx * d * math.cos(a), ry * d * math.sin(a), COIN_T / 2), tilt, spin=m.rnd.uniform(0, 60))
    return [m.finish()] + collision_hulls(m.name, [[(p[0] * 0.92, p[1] * 0.92, p[2] * 0.92) for p in pts]])


def build_chest():
    m = Mesh("SM_Cavern_TreasureChest", ["Wood", "Band", "Gold", "Gem"], seed=41)
    dx, dy, h = 0.85, 1.3, 0.62                             # body depth (X), width (Y), height
    chamfer_box(m, (0, 0, h / 2), (dx, dy, h), 0.04, "Wood", jitter=0.01)
    for y in (-dy * 0.32, dy * 0.32):                        # straps round the body
        chamfer_box(m, (0, y, h / 2), (dx + 0.05, 0.1, h + 0.04), 0.015, "Band")
    chamfer_box(m, (0, 0, h - 0.04), (dx + 0.05, dy + 0.05, 0.08), 0.015, "Band")       # rim
    chamfer_box(m, (dx / 2 + 0.03, 0, h - 0.17), (0.05, 0.2, 0.24), 0.015, "Band")     # lock plate
    chamfer_box(m, (dx / 2 + 0.05, 0, h - 0.2), (0.03, 0.06, 0.08), 0.01, "Wood")

    def lid():                                               # barrel lid along Y, hinge edge at x = 0, z = 0
        prof = [(0.0, 0.0)] + [(dx / 2 - dx / 2 * math.cos(math.radians(a)), 0.3 * math.sin(math.radians(a)))
                               for a in (40, 90, 140)] + [(dx, 0.0)]
        for i, (ya, yb, sl) in enumerate(((-dy / 2, dy / 2, "Wood"),)):
            loops = [add_ring(m, [(x, y, z) for x, z in prof]) for y in (ya, yb)]
            cap(m, loops[0], sl, up=False)
            bridge(m, loops[0], loops[1], sl)
            cap(m, loops[1], sl)
        for y in (-dy * 0.32, dy * 0.32):                    # straps over the curved top only
            for (xa, za), (xb, zb) in zip(prof, prof[1:]):
                d = Vector((xb - xa, 0, zb - za))
                nrm = Vector((-d.z, 0, d.x)).normalized()
                if nrm.z < 0:
                    nrm = -nrm
                c = Vector(((xa + xb) / 2, y, (za + zb) / 2)) + nrm * 0.012
                obox(m, c, d.normalized(), (0, 1, 0), (d.length + 0.03, 0.1, 0.04), "Band")
    # hinge at the back top edge, lid swung up past vertical (lies back at ~110 degrees)
    place(m, lid, (-dx / 2, 0, h), (0, math.radians(-110), 0))
    # gold heaped over the rim
    hull(m, blob(m.rnd, (0.02, 0, h - 0.02), (dx * 0.5, dy * 0.5, 0.32), n=26, rough=0.14, zmin=h - 0.1), "Gold")
    ax, ay, az = dx * 0.5, dy * 0.5, 0.32
    for _ in range(9):                                       # brass coins lying on the heap
        x, y = m.rnd.uniform(-0.6, 0.6) * ax, m.rnd.uniform(-0.65, 0.65) * ay
        k = max(0.05, 1 - (x / ax) ** 2 - (y / ay) ** 2)
        z = h - 0.02 + az * math.sqrt(k) * 0.9
        nrm = Vector((x / ax ** 2, y / ay ** 2, (z - h + 0.02) / az ** 2)).normalized()
        coin(m, (x, y, z), nrm, "Band", r=0.1, t=0.03, spin=m.rnd.uniform(0, 60))
    # spill down the front and a heap on the ground
    hull(m, blob(m.rnd, (dx / 2 + 0.16, 0.12, 0.0), (0.24, 0.38, 0.2), n=12, rough=0.15, zmin=0.0), "Gold")
    for (x, y, z), nrm in (((dx / 2 + 0.04, -0.1, h - 0.05), (1, 0, 0.6)), ((dx / 2 + 0.05, 0.25, 0.42), (1, 0.2, 0.3)),
                           ((dx / 2 + 0.42, -0.3, 0.015), (0, 0.1, 1)), ((dx / 2 + 0.38, 0.5, 0.015), (0.1, 0, 1)),
                           ((dx / 2 + 0.2, -0.45, 0.015), (0, 0, 1)), ((dx / 2 + 0.25, 0.05, 0.17), (0.4, 0, 1))):
        coin(m, (x, y, z), nrm, "Band", r=0.1, t=0.03, spin=m.rnd.uniform(0, 60))
    gem(m, (0.05, 0.2, h + 0.3), 0.14, "Gem", rot=(0.3, -0.2, 0))
    return [m.finish(), collision_box(m.name, (dx - 0.05, dy - 0.05, 0.85), (0, 0, 0.425))]


def build_gem():
    m = Mesh("SM_Cavern_Gem", ["Gem"], seed=43)
    crown, pav, r = 0.75, 1.45, 0.25
    gem(m, (0, 0, (pav - crown) / 2 * r), r, "Gem", n=8, crown=crown, pav=pav)
    return [m.finish()]


# ---- decor ---------------------------------------------------------------------------------------------------------
def build_glow_shroom():
    m = Mesh("SM_Cavern_GlowShroom", ["Stalk", "Cap"], seed=47)
    # (x, y, height, cap radius): spread round a ring so no cap hides behind the tall one from any side
    for x, y, h, r in ((0.0, 0.02, 0.6, 0.27), (0.42, -0.02, 0.4, 0.18), (-0.32, 0.28, 0.28, 0.15),
                       (0.2, -0.36, 0.26, 0.16), (-0.34, -0.22, 0.16, 0.11)):
        lean = (x * 0.4, y * 0.4)
        tower(m, [(-0.02, r * 0.42, "Stalk"), (h * 0.45, r * 0.26, "Stalk"), (h, r * 0.3, "Stalk")], n=6,
              centre=(x, y), lean=lean, jit=0.08)
        cx, cy = x + lean[0] * h ** 1.4, y + lean[1] * h ** 1.4
        # pale gills under the rim, then a domed glowing cap
        loft(m, 7, [(r * 0.3, h - 0.03, "Stalk"), (r * 1.02, h + r * 0.1, "Stalk"), (r * 1.06, h + r * 0.18, "Cap"),
                    (r * 0.86, h + r * 0.52, "Cap"), (r * 0.42, h + r * 0.78, "Cap"), (r * 0.12, h + r * 0.84, "Cap")],
             centre=(cx, cy), turn=m.rnd.uniform(0, 50))
    return [m.finish()]


def bone(m, a, b, r):
    """Cartoon bone: a bar with two round knobs at each end."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    beam(m, a, b, r, "Bone", n=5)
    for p, out in ((a, -d), (b, d)):
        for s in (-1, 1):
            c = p + side * (s * r * 1.05) + out * (r * 0.5)
            hull(m, blob(m.rnd, c, (r * 1.45, r * 1.45, r * 1.35), n=9, rough=0.05), "Bone")


def build_bones():
    m = Mesh("SM_Cavern_Bones", ["Bone", "Socket"], seed=53)
    # skull facing +X, turned a little toward the camera side
    sx, sy, sz = 0.3, 0.12, 0.2
    hull(m, blob(m.rnd, (sx, sy, sz), (0.2, 0.19, 0.18), n=26, rough=0.03, zmin=0.06), "Bone")
    chamfer_box(m, (sx + 0.09, sy, 0.07), (0.2, 0.24, 0.13), 0.035, "Bone")             # jaw
    for y in (-0.075, 0.075):
        hull(m, blob(m.rnd, (sx + 0.17, sy + y, sz + 0.02), (0.035, 0.058, 0.058), n=10, rough=0.03), "Socket")
    hull(m, [(sx + 0.205, sy, sz - 0.06), (sx + 0.19, sy - 0.028, sz - 0.11), (sx + 0.19, sy + 0.028, sz - 0.11),
             (sx + 0.165, sy, sz - 0.09)], "Socket")
    for y in (-0.06, -0.02, 0.02, 0.06):                                              # teeth
        chamfer_box(m, (sx + 0.19, sy + y, 0.125), (0.03, 0.032, 0.045), 0.006, "Bone")
    r = 0.06
    bone(m, (-0.6, -0.32, r), (0.0, -0.2, r), r)
    bone(m, (-0.58, 0.12, r), (-0.12, 0.4, r), r)
    bone(m, (-0.3, -0.12, r * 0.85), (-0.24, 0.3, 2.0 * r), r * 0.85)   # one end on the ground, one on a bone
    bone(m, (0.42, -0.4, r * 0.8), (0.62, -0.05, r * 0.8), r * 0.75)
    return [m.finish()]


def build_pool():
    m = Mesh("SM_Cavern_Floor_Pool", ["Rim", "Water", "Glow"], seed=59)
    n = 14
    ph = [m.rnd.uniform(-0.15, 0.15) for _ in range(n)]
    jit = [1 + m.rnd.uniform(-0.08, 0.08) for _ in range(n)]

    def ring(rx, ry, z, k=1.0):
        return add_ring(m, [(rx * (1 + (jit[i] - 1) * k) * math.cos(2 * math.pi * (i + ph[i]) / n),
                             ry * (1 + (jit[i] - 1) * k) * math.sin(2 * math.pi * (i + ph[i]) / n), z)
                            for i in range(n)])

    foot, crest, edge, spring = ring(2.0, 1.5, -0.15), ring(1.78, 1.3, 0.12), ring(1.5, 1.08, 0.0), \
        ring(0.6, 0.42, 0.0, 0.5)
    cap(m, foot, "Rim", up=False)
    bridge(m, foot, crest, "Rim")
    bridge(m, crest, edge, "Rim")
    bridge(m, edge, spring, "Water")
    cap(m, spring, "Glow")
    for k in range(6):                                       # rocks on the rim
        a = 2 * math.pi * (k + m.rnd.uniform(-0.2, 0.2)) / 6 + 0.3
        s = m.rnd.uniform(0.22, 0.36)
        hull(m, blob(m.rnd, (1.72 * math.cos(a), 1.25 * math.sin(a), 0.08), (s, s * 0.85, s * 0.7), n=10, rough=0.15,
                     zmin=-0.05), "Rim")
    for a, h in ((2.4, 0.45), (2.75, 0.3), (-0.9, 0.35)):    # glowing crystals poking from the rim
        b = (1.75 * math.cos(a), 1.3 * math.sin(a), 0.0)
        d = (math.cos(a) * 0.4, math.sin(a) * 0.4, 1.0)
        shard(m, b, d, 0.08, h, "Glow", spin=m.rnd.uniform(0, 60))
    return [m.finish()]


ASSETS = [
    Asset("SM_Cavern_Stalagmite_A", build_stalagmite_a, STONE),
    Asset("SM_Cavern_Stalagmite_B", build_stalagmite_b, STONE),
    Asset("SM_Cavern_Stalactite_A", build_stalactite_a, STONE),
    Asset("SM_Cavern_Crystal_A", build_crystal_a, {"Crystal": mi("PropCrystalBlue"), "Base": mi("PropStoneDark")}),
    Asset("SM_Cavern_Crystal_B", build_crystal_b, {"Crystal": mi("PropCrystalPink"), "Base": mi("PropStoneDark")}),
    Asset("SM_Cavern_Wall", build_wall, {"Stone": mi("PropCavernStone"), "Dark": mi("PropStoneDark")}),
    Asset("SM_Cavern_TunnelMouth", build_tunnel_mouth,
          {"Stone": mi("PropCavernStone"), "Timber": mi("PropWoodMid"), "Dark": mi("PropStoneDark")}),
    Asset("SM_Cavern_MineSupport", build_mine_support,
          {"Timber": mi("PropWoodMid"), "Iron": mi("PropMetalDark"), "Lamp": mi("PropGlowWarm")}),
    Asset("SM_Cavern_MineRail", build_mine_rail, {"Timber": mi("PropWoodMid"), "Iron": mi("PropMetalDark")}),
    Asset("SM_Cavern_CoinPile_A", build_coin_pile_a,
          {"Gold": mi("PropBrass"), "Shine": mi("PropYellow"), "Gem": mi("PropCrystalPink"), "Steel": mi("PropMetal")}),
    Asset("SM_Cavern_CoinPile_B", build_coin_pile_b, {"Gold": mi("PropBrass"), "Shine": mi("PropYellow")}),
    Asset("SM_Cavern_TreasureChest", build_chest,
          {"Wood": mi("PropWoodDark"), "Band": mi("PropBrass"), "Gold": mi("PropYellow"), "Gem": mi("PropCrystalGreen")}),
    Asset("SM_Cavern_Gem", build_gem, {"Gem": mi("PropCrystalPink")}),
    Asset("SM_Cavern_GlowShroom", build_glow_shroom, {"Stalk": mi("PropMushroomSpot"), "Cap": mi("PropGlowCyan")}),
    Asset("SM_Cavern_Bones", build_bones, {"Bone": mi("PropPlasterWhite"), "Socket": mi("PropBlack")}),
    Asset("SM_Cavern_Floor_Pool", build_pool,
          {"Rim": mi("PropCavernStone"), "Water": mi("PropWaterShallow"), "Glow": mi("PropGlowCyan")}),
]

NO_COLLISION = ["SM_Cavern_Stalactite_A", "SM_Cavern_Gem", "SM_Cavern_GlowShroom", "SM_Cavern_Bones",
                "SM_Cavern_Floor_Pool"]
