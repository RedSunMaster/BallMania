"""Flora pack: grass, flowers and ground cover for instanced-foliage scatter on every outdoor map and board.

General purpose (not dessert-themed). Geometry only, no alpha cards. Every asset: pivot at the centre of its foot,
z = 0 on the ground, front +X, NO collision (all are in NO_COLLISION). Replaces SM_GrassTuft and generic use of
SM_Magma_Grass.

Shared rules:
  * Blades and leaves are thin closed wedges (3-sided), so they show from every side with backface culling on.
  * Grass-coloured slots (Blade, Tip, Leaf, Stem where listed in UP_SLOTS) get custom normals pointing straight up,
    so a tuft lights exactly like the lawn under it and blends in. Flowers, mushrooms and stones keep flat facets.
  * Vertex colour R = wind weight: 0 at the ground, 1 at the top of the asset (curve WIND_POW). G, B = 0, A = 1.
    Mushrooms and stones are 0 everywhere (they do not sway).
  * Colour swaps go through the flower slots (Petal, Flower, FlowerA/B/C, Cap ...), never new meshes.

Assets (size x * y * z, metres; all pivot base centre, no collision):
  * SM_Flora_Tuft_A           0.3 x 0.3 x 0.25   short tuft, 6 blades                      Blade, Tip
  * SM_Flora_Tuft_B           0.25 x 0.2 x 0.17  row of 4 blades swept toward +Y           Blade, Tip
  * SM_Flora_Tuft_Short       0.12 x 0.13 x 0.12  tiny 4-blade lawn speck for dense scatter Blade, Tip
  * SM_Flora_Tuft_Tall        0.5 x 0.5 x 0.6    meadow clump, 6 long bent blades          Blade, Tip
  * SM_Flora_Wheat_A          0.4 x 0.45 x 0.95   wheat clump, chunky grain heads           Stem, Head
  * SM_Flora_Reeds_A          0.45 x 0.5 x 1.0   cattails for pond and river edges         Leaf, Tip, Head
  * SM_Flora_Daisy_A          0.3 x 0.3 x 0.32   three 9-point daisies over a rosette      Leaf, Petal, Centre
  * SM_Flora_Tulip_A          0.25 x 0.25 x 0.45 tulip pair, cup heads                     Leaf, Petal
  * SM_Flora_Sunflower_A      0.75 x 0.65 x 1.9   oversized sunflower, head faces +X        Stem, Petal, Centre
  * SM_Flora_Clover_A         0.55 x 0.55 x 0.15 heart-leaf trefoils, white pom flowers       Leaf, Flower
  * SM_Flora_Dandelion_A      0.22 x 0.22 x 0.4  one yellow head, one seed puff            Leaf, Flower, Puff
  * SM_Flora_Bluebell_A       0.2 x 0.35 x 0.35  arched stems of drooping bells            Leaf, Flower
  * SM_Flora_Mushroom_A       0.25 x 0.25 x 0.3  red toadstool with white spots            Stalk, Cap, Spots
  * SM_Flora_Mushroom_Cluster 0.4 x 0.35 x 0.3   four red and brown mushrooms              Stalk, Cap, CapBrown
  * SM_Flora_Patch_Mixed      1 x 1 x 0.35       meadow patch: tufts and flower dots       Blade, Tip, FlowerA/B/C
  * SM_Flora_PebbleGrass_A    1 x 0.6 x 0.2      path-edge pebbles in short grass (stones sink 3 cm)         Blade, Tip, Stone
"""
import math
from kit_lib import *
from props_palette import mi
from magma import hull, blob, frond
from graveyard import limb

# TUNE
WIND_POW = 1.4          # wind weight = (z / height) ** WIND_POW
BLADE_THICK = 0.35      # blade thickness as a fraction of its width (the back ridge of the wedge)
TIP_FROM = 0.58         # where the lighter tip colour starts, fraction of blade height
PETAL_THICK = 0.025     # flower disc thickness, m
STEM_R = 0.008          # thin flower stem radius, m
LEAN_LIN = 0.45         # share of a blade's lean that is straight (splays the base) rather than curved
CLOVER_N = 10           # trefoils in the clover patch (48 tris each)
DAISY_PETALS = 9        # petal points on a daisy head

GRASS = {"Blade": mi("PropGrass"), "Tip": mi("PropGrassTip")}


# ---- helpers -------------------------------------------------------------------------------------------------------
def frame(axis):
    a = Vector(axis).normalized()
    u = a.orthogonal().normalized()
    return a, u, a.cross(u)


def blade(m, base, yaw, h, w, lean, lean_yaw=None, segs=2, slot="Blade", tip_slot="Tip", tip_from=TIP_FROM,
          thick=BLADE_THICK, droop=0.0):
    """One tapered blade: a thin 3-sided wedge from `base` up to a point. Width w faces `yaw` (radians);
    it bends `lean` metres sideways toward lean_yaw (default yaw) along a curve, dipping `droop` at the tip."""
    ly = yaw if lean_yaw is None else lean_yaw
    s = Vector((-math.sin(yaw), math.cos(yaw), 0.0))          # across the blade
    f = Vector((math.cos(yaw), math.sin(yaw), 0.0))            # its face direction (back ridge sits behind)
    L = Vector((math.cos(ly), math.sin(ly), 0.0))
    b = Vector(base)

    def centre(t):
        return b + L * (lean * (LEAN_LIN * t + (1 - LEAN_LIN) * t * t)) + Vector((0, 0, h * t - droop * t ** 3))

    rings = []
    ts = [0.0] + [tip_from * i / segs for i in range(1, segs + 1)]
    for t in ts:
        c = centre(t)
        hw = w * 0.5 * (1.0 - 0.7 * t)
        rings.append(add_ring(m, [c + s * hw, c - f * (w * thick * (1.0 - 0.6 * t)), c - s * hw]))
    tip = m.bm.verts.new(centre(1.0))
    cap(m, rings[0], slot, up=False)
    for i, (a_, b_) in enumerate(zip(rings, rings[1:])):
        bridge(m, a_, b_, slot)
    r = rings[-1]
    for i in range(3):
        m.face([r[i], r[(i + 1) % 3], tip], tip_slot)


def tuft(m, centre, n, h, w, spread, lean, rnd, one_way=None, segs=1, hvar=0.3, slot="Blade", tip_slot="Tip"):
    """n blades fanned round `centre`. one_way = a yaw (radians) makes every blade lean that way."""
    cx, cy = centre[0], centre[1]
    a0 = rnd.uniform(0, 2 * math.pi)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n + rnd.uniform(-0.35, 0.35)
        r = spread * rnd.uniform(0.15, 1.0)
        bx, by = cx + r * math.cos(a), cy + r * math.sin(a)
        hh = h * rnd.uniform(1.0 - hvar, 1.0)
        if one_way is None:
            ly = a + rnd.uniform(-0.3, 0.3)
            ln = lean * rnd.uniform(0.6, 1.2)
        else:
            ly = one_way + rnd.uniform(-0.35, 0.35)
            ln = lean * rnd.uniform(0.8, 1.2)
        yaw = ly + rnd.uniform(-0.4, 0.4)
        blade(m, (bx, by, 0.0), yaw, hh, w * rnd.uniform(0.85, 1.15), ln, ly, segs=segs, slot=slot, tip_slot=tip_slot)


def spike_stem(m, base, top, r, slot, n=3):
    """Thin stem: a 3-sided spike from a ring at `base` to a point at `top` (hidden inside the head)."""
    base = Vector(base)
    ring = add_ring(m, [base + Vector((r * math.cos(2 * math.pi * i / n + 0.3), r * math.sin(2 * math.pi * i / n + 0.3), 0))
                        for i in range(n)])
    tip = m.bm.verts.new(top)
    cap(m, ring, slot, up=False)
    for i in range(n):
        m.face([ring[i], ring[(i + 1) % n], tip], slot)


def disc(m, centre, axis, r, n, thick, slot, star=1.0, side_slot=None, dome=0.0, turn=0.0, under=1.0):
    """Flat flower disc: an n-gon (or a 2n-point star when star < 1, inner radius = r * star) along `axis`,
    `thick` deep, optionally domed by `dome` m at the centre. under scales the back face (a cup or a cone back)."""
    a, u, v = frame(axis)
    c = Vector(centre)
    pts = []
    k = n * 2 if star < 1.0 else n
    for i in range(k):
        ang = turn + 2 * math.pi * i / k
        rr = r * (star if (star < 1.0 and i % 2) else 1.0)
        pts.append(u * (rr * math.cos(ang)) + v * (rr * math.sin(ang)))
    top = add_ring(m, [c + p + a * (thick / 2) for p in pts])
    bot = add_ring(m, [c + p * under - a * (thick / 2) for p in pts])
    bridge(m, bot, top, side_slot or slot)
    if dome > 0:
        apex = m.bm.verts.new(c + a * (thick / 2 + dome))
        for i in range(k):
            m.face([top[i], top[(i + 1) % k], apex], slot)
    else:
        cap(m, top, slot, fill=star < 1.0)
    cap(m, bot, side_slot or slot, up=False, fill=star < 1.0)


def strap(m, base, yaw, length, rise, w, slot, tip_slot=None, droop=0.0):
    """A leaf lying out from the base: a blade that leans `length` outward and rises `rise`."""
    blade(m, base, yaw, rise, w, length, yaw, segs=2, slot=slot, tip_slot=tip_slot or slot, tip_from=0.6,
          thick=0.25, droop=droop)


def finish(m, up_slots=(), height=None, wind=True):
    """Finish the mesh, point the normals of `up_slots` faces straight up, write the wind weight to vertex colour R."""
    ob = m.finish()
    me = ob.data
    idx = {m.slots.index(s) for s in up_slots if s in m.slots}
    if idx:
        nrm = []
        for p in me.polygons:
            n = (0.0, 0.0, 1.0) if p.material_index in idx else tuple(p.normal)
            nrm += [n] * p.loop_total
        # loops are stored polygon by polygon in order
        order = [0] * len(me.loops)
        k = 0
        for p in me.polygons:
            for li in range(p.loop_start, p.loop_start + p.loop_total):
                order[li] = nrm[k]
                k += 1
        me.normals_split_custom_set(order)
    top = height or max((v.co.z for v in me.vertices), default=1.0) or 1.0
    col = me.color_attributes.new("Wind", "BYTE_COLOR", "CORNER")
    for li, lp in enumerate(me.loops):
        w = 0.0
        if wind:
            w = max(0.0, min(1.0, me.vertices[lp.vertex_index].co.z / top)) ** WIND_POW
        col.data[li].color_srgb = (w, 0.0, 0.0, 1.0)
    return [ob]


# ---- grass ---------------------------------------------------------------------------------------------------------
def build_tuft_a():
    m = Mesh("SM_Flora_Tuft_A", ["Blade", "Tip"], seed=11)
    tuft(m, (0, 0), 6, 0.25, 0.062, 0.07, 0.12, m.rnd, hvar=0.4)
    return finish(m, ("Blade", "Tip"))


def build_tuft_b():
    m = Mesh("SM_Flora_Tuft_B", ["Blade", "Tip"], seed=23)
    rnd = m.rnd
    for k, x in enumerate((-0.1, -0.035, 0.03, 0.095)):          # a loose row, every blade swept toward +Y
        ly = math.pi / 2 + rnd.uniform(-0.3, 0.3) + x * 1.5
        blade(m, (x, -0.06 + rnd.uniform(-0.03, 0.03), 0), ly + rnd.uniform(-0.3, 0.3), rnd.uniform(0.15, 0.21),
              0.05, rnd.uniform(0.1, 0.15), ly, segs=2)
    return finish(m, ("Blade", "Tip"))


def build_tuft_short():
    m = Mesh("SM_Flora_Tuft_Short", ["Blade", "Tip"], seed=5)
    tuft(m, (0, 0), 4, 0.12, 0.06, 0.035, 0.06, m.rnd, hvar=0.25)
    return finish(m, ("Blade", "Tip"))


def build_tuft_tall():
    m = Mesh("SM_Flora_Tuft_Tall", ["Blade", "Tip"], seed=37)
    tuft(m, (0, 0), 6, 0.6, 0.07, 0.09, 0.24, m.rnd, segs=2, hvar=0.3)
    return finish(m, ("Blade", "Tip"))


def build_wheat():
    m = Mesh("SM_Flora_Wheat_A", ["Stem", "Head"], seed=41)
    rnd = m.rnd
    for k in range(7):
        a = 2 * math.pi * k / 7 + rnd.uniform(-0.3, 0.3)
        r = rnd.uniform(0.02, 0.09)
        bx, by = r * math.cos(a), r * math.sin(a)
        h = rnd.uniform(0.62, 0.72)
        lean = rnd.uniform(0.04, 0.12)
        top = Vector((bx + math.cos(a) * lean, by + math.sin(a) * lean, h))
        spike_stem(m, (bx, by, 0.0), top + Vector((0, 0, 0.05)), 0.017, "Stem")
        d = (top - Vector((bx, by, 0))).normalized()
        d = (d + Vector((math.cos(a), math.sin(a), 0)) * 0.15).normalized()
        # grain head: three stacked diamonds, each turned 45 degrees from the last
        p = top
        for i in range(4):
            seg = 0.06 - 0.006 * i
            c = p + d * (seg * 0.5)
            a_, u, v = frame(d)
            rr = 0.032 - 0.004 * i
            ring = add_ring(m, [c + (u * math.cos(math.pi / 4 * (i % 2) + math.pi / 2 * j) +
                                     v * math.sin(math.pi / 4 * (i % 2) + math.pi / 2 * j)) * rr for j in range(4)])
            lo, hi = m.bm.verts.new(p - d * 0.01), m.bm.verts.new(p + d * (seg + 0.012))
            for j in range(4):
                m.face([ring[j], ring[(j + 1) % 4], hi], "Head")
                m.face([ring[(j + 1) % 4], ring[j], lo], "Head")
            p = p + d * seg
        tip = p + d * 0.06                                          # one awn spike
        spike_stem(m, p - d * 0.01, tip, 0.006, "Head")
    for k in range(4):                                               # a few stem-coloured leaves at the foot
        a = rnd.uniform(0, 2 * math.pi)
        blade(m, (0.03 * math.cos(a), 0.03 * math.sin(a), 0), a, 0.32, 0.05, 0.12, segs=2, slot="Stem", tip_slot="Stem")
    return finish(m, ("Stem",))


def build_reeds():
    m = Mesh("SM_Flora_Reeds_A", ["Leaf", "Tip", "Head"], seed=53)
    rnd = m.rnd
    tuft(m, (0, 0), 7, 0.85, 0.055, 0.1, 0.22, rnd, segs=3, hvar=0.35, slot="Leaf", tip_slot="Tip")
    for k in range(3):
        a = 2 * math.pi * k / 3 + rnd.uniform(-0.4, 0.4)
        r = rnd.uniform(0.03, 0.08)
        b = Vector((r * math.cos(a), r * math.sin(a), 0))
        h = rnd.uniform(0.9, 1.05)
        lean = Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.04, 0.1)
        top = b + lean + Vector((0, 0, h))
        limb(m, [b, b + lean * 0.4 + Vector((0, 0, h * 0.5)), top], [0.012, 0.01, 0.008], "Leaf", n=3)
        d = (top - b).normalized()
        c = top - d * 0.18
        # cattail head: a fat 6-sided sausage
        a_, u, v = frame(d)
        rings = [add_ring(m, [c + d * dz + (u * math.cos(math.pi / 3 * j) + v * math.sin(math.pi / 3 * j)) * rr
                              for j in range(6)]) for dz, rr in ((-0.07, 0.022), (-0.04, 0.034), (0.05, 0.034), (0.08, 0.022))]
        cap(m, rings[0], "Head", up=False)
        for x, y in zip(rings, rings[1:]):
            bridge(m, x, y, "Head")
        cap(m, rings[-1], "Head")
    return finish(m, ("Leaf", "Tip"))


# ---- flowers -------------------------------------------------------------------------------------------------------
def build_daisy():
    m = Mesh("SM_Flora_Daisy_A", ["Leaf", "Petal", "Centre"], seed=61)
    rnd = m.rnd
    for k in range(6):                                              # leaf rosette
        a = 2 * math.pi * k / 6 + rnd.uniform(-0.25, 0.25)
        strap(m, (0, 0, 0), a, rnd.uniform(0.1, 0.13), 0.05, 0.06, "Leaf")
    for k, (h, r) in enumerate(((0.28, 0.035), (0.22, 0.06), (0.17, 0.05))):
        a = 2 * math.pi * k / 3 + 0.4
        b = Vector((r * math.cos(a), r * math.sin(a), 0))
        head = b + Vector((math.cos(a) * 0.04, math.sin(a) * 0.04, h))
        tilt = (Vector((math.cos(a), math.sin(a), 0)) * 0.35 + Vector((0.25, 0, 1))).normalized()
        spike_stem(m, b, head, STEM_R, "Leaf")
        disc(m, head, tilt, 0.074, DAISY_PETALS, PETAL_THICK * 0.8, "Petal", star=0.62, turn=rnd.uniform(0, 1))
        disc(m, head + tilt * 0.012, tilt, 0.03, 6, 0.016, "Centre", dome=0.014)
    return finish(m, ("Leaf",))


def build_tulip():
    m = Mesh("SM_Flora_Tulip_A", ["Leaf", "Petal"], seed=67)
    rnd = m.rnd
    for k, (x, y, h) in enumerate(((0.035, 0.02, 0.33), (-0.04, -0.03, 0.26))):
        b = Vector((x, y, 0))
        head = b + Vector((x * 0.6, y * 0.6, h))
        spike_stem(m, b, head + Vector((0, 0, 0.02)), STEM_R * 1.2, "Leaf")
        # cup: point at the bottom, swelling, three pointed petal tips round a shallow dimple
        c = head
        n = 6
        turn = rnd.uniform(0, 1)
        r1 = add_ring(m, [(c.x + 0.052 * math.cos(turn + 2 * math.pi * i / n), c.y + 0.052 * math.sin(turn + 2 * math.pi * i / n),
                           c.z + 0.04) for i in range(n)])
        r2 = add_ring(m, [(c.x + 0.044 * math.cos(turn + 2 * math.pi * i / n), c.y + 0.044 * math.sin(turn + 2 * math.pi * i / n),
                           c.z + (0.125 if i % 2 == 0 else 0.095)) for i in range(n)])
        bot = m.bm.verts.new((c.x, c.y, c.z - 0.005))
        dim = m.bm.verts.new((c.x, c.y, c.z + 0.085))
        for i in range(n):
            j = (i + 1) % n
            m.face([r1[j], r1[i], bot], "Petal")
            m.face([dim, r2[i], r2[j]], "Petal")
        bridge(m, r1, r2, "Petal")
        for j in range(2):                                          # two broad strap leaves per stem
            a = rnd.uniform(0, 2 * math.pi)
            blade(m, (b.x, b.y, 0), a + math.pi / 2, h * 0.7, 0.085, 0.1, a, segs=2, slot="Leaf", tip_slot="Leaf",
                  thick=0.22)
    return finish(m, ("Leaf",))


def build_sunflower():
    m = Mesh("SM_Flora_Sunflower_A", ["Stem", "Petal", "Centre"], seed=71)
    rnd = m.rnd
    pts = [Vector((0, 0, 0)), Vector((0.02, 0.01, 0.6)), Vector((0.0, -0.02, 1.2)), Vector((0.04, 0.0, 1.55)),
           Vector((0.1, 0.0, 1.62))]
    limb(m, pts, [0.04, 0.034, 0.03, 0.026, 0.024], "Stem", n=5)
    for z, a, ln in ((0.4, 0.3, 0.42), (0.72, 2.6, 0.38), (1.02, 4.4, 0.34), (1.3, 1.4, 0.28)):
        frond(m, (0.02 * math.cos(a), 0.02 * math.sin(a), z), a, ln, 0.1, 0.16, "Stem", "Stem")
    face = Vector((1.0, 0.0, 0.45)).normalized()
    c = Vector((0.16, 0.0, 1.62))
    disc(m, c, face, 0.32, 12, 0.05, "Petal", star=0.55, turn=rnd.uniform(0, 1), under=0.75)
    disc(m, c + face * 0.04, face, 0.175, 9, 0.05, "Centre", dome=0.035, under=1.0)
    disc(m, c - face * 0.05, face, 0.09, 6, 0.05, "Stem", under=0.5)      # green back plate where the stem joins
    return finish(m, (), height=1.9)


def build_clover():
    m = Mesh("SM_Flora_Clover_A", ["Leaf", "Flower"], seed=73)
    rnd = m.rnd
    spots = []
    for k in range(CLOVER_N):
        for _ in range(60):
            x, y = rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25)
            if x * x + y * y < 0.07 and all((x - p) ** 2 + (y - q) ** 2 > 0.012 for p, q in spots):
                spots.append((x, y))
                break
    # one rounded heart leaflet, notch at the outer end (x out from the hub, y across); fanned from a centre point
    heart = [(0.006, 0.0), (0.022, -0.032), (0.046, -0.042), (0.068, -0.026), (0.056, 0.0), (0.068, 0.026),
             (0.046, 0.042), (0.022, 0.032)]
    for x, y in spots:
        h = rnd.uniform(0.035, 0.06)
        sc = rnd.uniform(0.95, 1.2)
        turn = rnd.uniform(0, 2 * math.pi)
        hub = m.bm.verts.new((x, y, 0.0))                           # leaflets close down to the ground: a low leafy dome
        for l in range(3):                                          # trefoil: three heart leaflets that touch
            a = turn + 2 * math.pi * l / 3
            ca, sa = math.cos(a), math.sin(a)

            def at(px, py, dz=0.0):
                px, py = px * sc, py * sc
                return (x + px * ca - py * sa, y + px * sa + py * ca, h + px * 0.22 - abs(py) * 0.35 + dz)
            top = [m.bm.verts.new(at(px, py)) for px, py in heart]
            mid = m.bm.verts.new(at(0.036, 0.0, 0.006))
            for i in range(len(top)):
                m.face([top[i], top[(i + 1) % len(top)], mid], "Leaf")
                m.face([top[(i + 1) % len(top)], top[i], hub], "Leaf")
    for k in range(4):                                              # white puffs on taller stems
        x, y = spots[k * 2]
        h = rnd.uniform(0.08, 0.1)
        spike_stem(m, (x, y, 0), (x, y, h + 0.01), 0.006, "Leaf")
        hull(m, blob(rnd, (x, y, h + 0.022), (0.03, 0.03, 0.034), n=12, rough=0.08), "Flower")   # round white pom
    return finish(m, ("Leaf",))


def build_dandelion():
    m = Mesh("SM_Flora_Dandelion_A", ["Leaf", "Flower", "Puff"], seed=79)
    rnd = m.rnd
    for k in range(5):                                              # jagged rosette lying on the ground
        a = 2 * math.pi * k / 5 + rnd.uniform(-0.3, 0.3)
        strap(m, (0, 0, 0), a, rnd.uniform(0.11, 0.14), 0.04, 0.065, "Leaf", droop=0.02)
    # flower
    b, head = Vector((0.02, 0.02, 0)), Vector((0.05, 0.04, 0.24))
    spike_stem(m, b, head, STEM_R * 1.2, "Leaf")
    ax = Vector((0.4, 0.2, 1)).normalized()
    disc(m, head, ax, 0.055, 8, 0.04, "Flower", star=0.82, dome=0.03, under=0.55)
    # seed puff
    b2, head2 = Vector((-0.02, -0.02, 0)), Vector((-0.05, -0.05, 0.31))
    spike_stem(m, b2, head2 + Vector((0, 0, 0.02)), STEM_R * 1.2, "Leaf")
    hull(m, blob(rnd, head2 + Vector((0, 0, 0.045)), (0.06, 0.06, 0.056), n=18, rough=0.1), "Puff")
    return finish(m, ("Leaf",))


def build_bluebell():
    m = Mesh("SM_Flora_Bluebell_A", ["Leaf", "Flower"], seed=83)
    rnd = m.rnd
    for k in range(4):
        a = 2 * math.pi * k / 4 + rnd.uniform(-0.3, 0.3)
        blade(m, (0, 0, 0), a + math.pi / 2, rnd.uniform(0.14, 0.2), 0.045, 0.1, a, segs=2, slot="Leaf",
              tip_slot="Leaf", thick=0.25, droop=0.03)
    for s, (a, h) in enumerate(((-1.3, 0.33), (1.9, 0.27))):
        d = Vector((math.cos(a), math.sin(a), 0))
        b = d * 0.015
        pts = [b, b + d * 0.02 + Vector((0, 0, h * 0.55)), b + d * 0.07 + Vector((0, 0, h * 0.95)),
               b + d * 0.12 + Vector((0, 0, h)), b + d * 0.15 + Vector((0, 0, h * 0.9))]
        limb(m, pts, [0.008, 0.007, 0.006, 0.005, 0.004], "Leaf", n=3)
        for i, t in enumerate((0.45, 0.65, 0.85, 1.0)):              # bells hang down along the arch
            if s == 1 and i == 3:
                continue
            p = pts[1].lerp(pts[2], min(1, t * 1.6)) if t < 0.62 else pts[2].lerp(pts[4], (t - 0.62) / 0.38)
            side = Vector((-d.y, d.x, 0)) * (0.018 if i % 2 else -0.018)
            top = p + side - Vector((0, 0, 0.012))
            r = 0.022 + 0.004 * i
            n = 5
            turn = rnd.uniform(0, 1)
            ring_top = add_ring(m, [top + Vector((r * 0.45 * math.cos(turn + 2 * math.pi * j / n),
                                                  r * 0.45 * math.sin(turn + 2 * math.pi * j / n), 0)) for j in range(n)])
            mouth = add_ring(m, [top + Vector((r * math.cos(turn + 2 * math.pi * j / n), r * math.sin(turn + 2 * math.pi * j / n),
                                               -0.042 - (0.008 if j % 2 else 0))) for j in range(n)])
            cap(m, ring_top, "Flower")
            bridge(m, mouth, ring_top, "Flower")
            inner = m.bm.verts.new(top + Vector((0, 0, -0.02)))
            for j in range(n):
                m.face([mouth[(j + 1) % n], mouth[j], inner], "Flower")
            spike_stem(m, p, top + Vector((0, 0, -0.004)), 0.003, "Leaf")
    return finish(m, ("Leaf",))


# ---- mushrooms -----------------------------------------------------------------------------------------------------
def toadstool(m, c, h, r, rnd, cap_slot, stalk="Stalk", spots_slot=None, flat=0.55, tilt=0.0, n=7):
    """Stalk plus domed cap at (c.x, c.y). Underside (gills) in the stalk slot. Spots in spots_slot if given."""
    x, y = c
    turn = rnd.uniform(0, 60)
    sr = r * 0.32
    st = [add_ring(m, poly_ring(6, sr * k, sr * k, z, rot=turn)) for k, z in ((1.15, 0.0), (0.9, h * 0.5), (0.85, h))]
    for ring in st:
        for v in ring:
            v.co.x += x + tilt * v.co.z * 0.5
            v.co.y += y
    cap(m, st[0], stalk, up=False)
    for a_, b_ in zip(st, st[1:]):
        bridge(m, a_, b_, stalk)
    top = Vector((x + tilt * h * 0.5, y, h))
    levels = [(r * 0.55, -0.01), (r, 0.0), (r * 0.92, r * flat * 0.45), (r * 0.55, r * flat * 0.85)]
    rings = [add_ring(m, [top + Vector((rr * math.cos(math.radians(turn + 360 * i / n)), rr * math.sin(math.radians(turn + 360 * i / n)),
                                        z)) for i in range(n)]) for rr, z in levels]
    cap(m, rings[0], stalk, up=False)
    bridge(m, rings[0], rings[1], stalk)
    bridge(m, rings[1], rings[2], cap_slot)
    bridge(m, rings[2], rings[3], cap_slot)
    apex = m.bm.verts.new(top + Vector((0, 0, r * flat)))
    for i in range(n):
        m.face([rings[3][i], rings[3][(i + 1) % n], apex], cap_slot)
    if spots_slot:                                              # flat spots seated on cap faces
        picks = [(1, k) for k in range(0, n, 2)] + [(2, k) for k in range(1, n, 3)]
        for band, k in picks:
            lo_, hi_ = rings[band], rings[band + 1]
            q = [lo_[k].co, lo_[(k + 1) % n].co, hi_[(k + 1) % n].co, hi_[k].co]
            cen = sum(q, Vector()) / 4
            nrm = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
            if nrm.dot(cen - top) < 0:
                nrm = -nrm
            size = min((q[1] - q[0]).length, (q[3] - q[0]).length) * 0.32
            disc(m, cen + nrm * 0.003, nrm, size, 5, 0.01, spots_slot, turn=rnd.uniform(0, 1))
        disc(m, apex.co + Vector((0, 0, -0.004)), Vector((0, 0, 1)), r * 0.16, 5, 0.012, spots_slot)


def build_mushroom():
    m = Mesh("SM_Flora_Mushroom_A", ["Stalk", "Cap", "Spots"], seed=89)
    toadstool(m, (0, 0), 0.17, 0.12, m.rnd, "Cap", spots_slot="Spots", flat=0.9, n=8)
    return finish(m, (), wind=False)


def build_mushroom_cluster():
    m = Mesh("SM_Flora_Mushroom_Cluster", ["Stalk", "Cap", "CapBrown"], seed=97)
    rnd = m.rnd
    toadstool(m, (0.02, 0.0), 0.2, 0.11, rnd, "Cap", spots_slot="Stalk", flat=0.85, n=8)
    toadstool(m, (-0.11, 0.07), 0.15, 0.1, rnd, "CapBrown", flat=0.6, tilt=-0.25)
    toadstool(m, (0.08, -0.1), 0.08, 0.065, rnd, "Cap", spots_slot="Stalk", flat=0.9, tilt=0.3, n=6)
    toadstool(m, (-0.14, -0.07), 0.07, 0.06, rnd, "CapBrown", flat=0.5, tilt=-0.3, n=6)
    return finish(m, (), wind=False)


# ---- patches -------------------------------------------------------------------------------------------------------
def little_flower(m, p, h, slot, rnd, r=0.03):
    b = Vector((p[0], p[1], 0))
    head = b + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), h))
    spike_stem(m, b, head, 0.009, "Blade")
    disc(m, head, Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 1)), r, 5, 0.022, slot, star=0.6, dome=0.014,
         turn=rnd.uniform(0, 1))


def build_patch_mixed():
    m = Mesh("SM_Flora_Patch_Mixed", ["Blade", "Tip", "FlowerA", "FlowerB", "FlowerC"], seed=101)
    rnd = m.rnd
    centres = []
    for k in range(9):
        for _ in range(40):
            x, y = rnd.uniform(-0.38, 0.38), rnd.uniform(-0.38, 0.38)
            if all((x - p) ** 2 + (y - q) ** 2 > 0.05 for p, q in centres):
                centres.append((x, y))
                break
    for i, c in enumerate(centres):
        tall = i % 3 == 0
        tuft(m, c, 5 if tall else 4, 0.3 if tall else 0.2, 0.055, 0.06, 0.1, rnd, segs=1)
    slots = ["FlowerA", "FlowerB", "FlowerC"]
    for k in range(10):
        x, y = rnd.uniform(-0.42, 0.42), rnd.uniform(-0.42, 0.42)
        little_flower(m, (x, y), rnd.uniform(0.14, 0.22), slots[k % 3], rnd, r=0.048)
    return finish(m, ("Blade", "Tip"))


def build_pebble_grass():
    m = Mesh("SM_Flora_PebbleGrass_A", ["Blade", "Tip", "Stone"], seed=107)
    rnd = m.rnd
    stones = [(-0.3, -0.08, 0.11), (-0.05, 0.12, 0.08), (0.18, -0.1, 0.13), (0.38, 0.1, 0.07), (0.05, -0.17, 0.06),
              (-0.4, 0.17, 0.06)]
    for x, y, s in stones:
        hull(m, blob(rnd, (x, y, 0.0), (s, s * rnd.uniform(0.7, 0.9), s * 0.5), n=14, rough=0.08, zmin=-0.03), "Stone")
    for x, y in ((-0.17, 0.1), (0.05, 0.02), (0.3, -0.18), (-0.4, -0.15), (0.32, 0.22), (-0.22, -0.22), (0.15, 0.2),
                 (0.45, -0.05)):
        tuft(m, (x, y), 4, rnd.uniform(0.12, 0.2), 0.05, 0.05, 0.08, rnd, segs=1)
    return finish(m, ("Blade", "Tip"), height=0.2)


ASSETS = [
    Asset("SM_Flora_Tuft_A", build_tuft_a, dict(GRASS)),
    Asset("SM_Flora_Tuft_B", build_tuft_b, dict(GRASS)),
    Asset("SM_Flora_Tuft_Short", build_tuft_short, dict(GRASS)),
    Asset("SM_Flora_Tuft_Tall", build_tuft_tall, dict(GRASS)),
    Asset("SM_Flora_Wheat_A", build_wheat, {"Stem": mi("PropThatch"), "Head": mi("PropLeafGold")}),
    Asset("SM_Flora_Reeds_A", build_reeds, {"Leaf": mi("PropGrass"), "Tip": mi("PropGrassTip"), "Head": mi("PropWoodMid")}),
    Asset("SM_Flora_Daisy_A", build_daisy, {"Leaf": mi("PropGrass"), "Petal": mi("PropFlowerWhite"),
                                            "Centre": mi("PropFlowerYellow")}),
    Asset("SM_Flora_Tulip_A", build_tulip, {"Leaf": mi("PropGrass"), "Petal": mi("PropFlowerRed")}),
    Asset("SM_Flora_Sunflower_A", build_sunflower, {"Stem": mi("PropLeafMid"), "Petal": mi("PropFlowerYellow"),
                                                    "Centre": mi("PropWoodDark")}),
    Asset("SM_Flora_Clover_A", build_clover, {"Leaf": mi("PropLeafLight"), "Flower": mi("PropFlowerWhite")}),
    Asset("SM_Flora_Dandelion_A", build_dandelion, {"Leaf": mi("PropGrass"), "Flower": mi("PropFlowerYellow"),
                                                    "Puff": mi("PropFlowerWhite")}),
    Asset("SM_Flora_Bluebell_A", build_bluebell, {"Leaf": mi("PropGrass"), "Flower": mi("PropFlowerBlue")}),
    Asset("SM_Flora_Mushroom_A", build_mushroom, {"Stalk": mi("PropMushroomSpot"), "Cap": mi("PropMushroomRed"),
                                                  "Spots": mi("PropMushroomSpot")}),
    Asset("SM_Flora_Mushroom_Cluster", build_mushroom_cluster, {"Stalk": mi("PropMushroomSpot"), "Cap": mi("PropMushroomRed"),
                                                                "CapBrown": mi("PropWoodLight")}),
    Asset("SM_Flora_Patch_Mixed", build_patch_mixed, {"Blade": mi("PropGrass"), "Tip": mi("PropGrassTip"),
                                                      "FlowerA": mi("PropFlowerPurple"), "FlowerB": mi("PropFlowerYellow"),
                                                      "FlowerC": mi("PropFlowerWhite")}),
    Asset("SM_Flora_PebbleGrass_A", build_pebble_grass, {"Blade": mi("PropGrass"), "Tip": mi("PropGrassTip"),
                                                         "Stone": mi("PropStoneLight")}),
]
NO_COLLISION = [a.name for a in ASSETS]
