"""Conifer pack: stylised pines, snowy pines, cypress, dead trees, stumps, logs and a giant toadstool. General purpose
(snowy fjord, Frostbite Peak, lakeside camp, castle gardens, Spooky Hollow, Toybox, race and board backdrops).
Replaces the old SM_PineTree.

Pines are 2 to 5 stacked tiers. Each tier is one closed low-poly cone: an apex, a convex shoulder ring and a star
skirt of drooping tips with notches between them, each tier turned and nudged a little so the stack reads wonky.
Snowy versions lay a thin snow shell over the top of each tier with drips down the tip ridges.
Stumps and logs keep flat tops so balls can roll on them.

All pieces: origin at the centre of the foot, z = 0 on the ground (trunks reach SINK m below so they never float),
front +X. Collision is 1-3 convex UCX hulls a little inside the visual (the hollow log: 8, one per wall side).

  * SM_Conifer_Pine_A        3.0 x 7 m      classic three-tier pine                          2 hulls (trunk, canopy)
  * SM_Conifer_Pine_B        3.5 x 9 m      four tiers, offset for a wonky silhouette        2 hulls
  * SM_Conifer_Pine_C        2.5 x 4 m      short squat pine, two tiers                      2 hulls
  * SM_Conifer_Pine_Tall     2.5 x 13 m     slender spruce for backdrop tree lines, 5 tiers  2 hulls
  * SM_Conifer_Sapling       1.3 x 2 m      young pine, two tiers (fills gaps, path edges)   1 hull
  * SM_Conifer_Snowy_A       3.0 x 7 m      three-tier pine, snow cap on every tier          2 hulls
  * SM_Conifer_Snowy_B       2.2 x 4.5 m    small snow-heavy pine, drooping tiers            2 hulls
  * SM_Conifer_Snowy_Tall    2.5 x 12 m     tall snowy spruce for snowy backdrop lines       2 hulls
  * SM_Conifer_Cypress_A     1.5 x 6 m      flame-shaped cypress on a short trunk            2 hulls
  * SM_Conifer_Dead_A        3 x 5 m        dead twisted tree, three crooked branches        1 hull (trunk only)
  * SM_Conifer_Dead_B        1.5 x 3.6 m    dead leaning snag, crown of jagged shards round a light
                                            break face, a snapped stub, a crooked side branch  1 hull
  * SM_Conifer_Stump_A       1.2 x 0.42 m   wide flat-topped stump with a ring face; a step a ball can climb
                                            (kept under the 0.45 m step limit)                1 hull
  * SM_Conifer_Stump_B       1.5 x 1.3 m    tall stump broken into jagged wall shards, roots, axe notch, moss  1 hull
  * SM_Conifer_Log_A         4 x 0.7 m      fallen log along X, cut ends, moss; origin at the middle of its
                                            underside                                        1 hull
  * SM_Conifer_Log_Hollow    5.8 x 2.9 m    10-sided hollow log along X (ridged top, ragged light cut rims, a snapped
                                            stub) with a 1.6 m bore a ball rolls through; the bore floor is ~0.1 m up;
                                            origin at the middle of its underside  8 hulls (octagon tube walls)
  * SM_Conifer_Mushroom_Giant 5 x 5 m       giant toadstool, pale stalk, red spotted cap with a flat top a ball can
                                            stand on (z 5)                                   2 hulls (stalk, cap)
"""
import math
from kit_lib import *
from props_palette import mi
from graveyard import limb

# TUNE
SINK = 0.08           # trunks and stumps reach this far below z = 0
SHOULDER_Z = 0.24     # tier shoulder ring height (fraction of the tier height)
SHOULDER_R = 0.8      # tier shoulder ring radius (fraction of the tier radius): > straight cone = puffy shoulder
UPPER_Z, UPPER_R = 0.6, 0.47   # upper ring, turned half a step from the shoulder (diamond facets up the cone)
NOTCH_R = 0.66        # notch points between the drooping tips (fraction of the radius)
NOTCH_Z = 0.12        # notch lift above the tier base (fraction of the radius)
UNDER_Z = 0.3         # how far the underside rises into the tier (fraction of the tier height)
OVERLAP = 1.6         # tier height = gap to the next tier x OVERLAP, so each apex hides in the tier above
SNOW_OUT = 0.05       # snow shell stands this far off the needles
SNOW_THICK = 0.1      # visible thickness of the snow rim
COL_IN = 0.88         # canopy collision radius as a fraction of the lowest tier


# ---- helpers -------------------------------------------------------------------------------------------------------
def V(*a):
    return Vector(a)


def ring(n, r, z, c=(0.0, 0.0), turn=0.0, rnd=None, rjit=0.0, zjit=0.0):
    out = []
    for i in range(n):
        a = math.radians(turn + 360.0 * i / n)
        k = 1 + (rnd.uniform(-rjit, rjit) if rnd and rjit else 0.0)
        dz = rnd.uniform(-zjit, zjit) if rnd and zjit else 0.0
        out.append(V(c[0] + r * k * math.cos(a), c[1] + r * k * math.sin(a), z + dz))
    return out


def stack(m, n, levels, rnd=None, rjit=0.0, twist=0.0, bottom=None, top=None, open_top=False):
    """Round body from levels [(radius, z, (cx, cy), slot of the band to the next level)], bottom up. Each ring is
    turned `twist` degrees more than the last (half a step gives diamond facets). bottom / top: cap slots (None = open
    is not allowed, so they default to the first and last band slot)."""
    loops = []
    for k, (r, z, c, _) in enumerate(levels):
        loops.append(add_ring(m, ring(n, r, z, c, twist * k, rnd, rjit)))
    cap(m, loops[0], bottom or levels[0][3], up=False)
    for k in range(len(loops) - 1):
        if twist:
            zig(m, loops[k], loops[k + 1], levels[k][3])
        else:
            bridge(m, loops[k], loops[k + 1], levels[k][3])
    if not open_top:
        cap(m, loops[-1], top or levels[-1][3])
    return loops


def zig(m, a, b, slot):
    """Triangles between two rings where b is turned half a step forward (diamond facets)."""
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        m.face((a[i], a[j], b[i]), slot)
        m.face((a[j], b[j], b[i]), slot)


def fan(m, centre, rim, slot):
    c = m.bm.verts.new(centre)
    for i in range(len(rim)):
        m.face((c, rim[i], rim[(i + 1) % len(rim)]), slot)


def radial(p, c, d):
    """Move point p d metres away from the vertical axis through c (x, y), keeping z."""
    v = V(p.x - c[0], p.y - c[1], 0.0)
    if v.length < 1e-6:
        return p.copy()
    return p + v.normalized() * d


def tier(m, n, c, z0, R, h, droop, turn, slot, tip_slot, lean=(0.0, 0.0)):
    """One pine tier (a closed shell). Returns its key points so a snow cap can follow it."""
    rnd = m.rnd
    apex = V(c[0] + lean[0], c[1] + lean[1], z0 + h)
    sz = z0 + SHOULDER_Z * h
    sl = (c[0] + lean[0] * SHOULDER_Z, c[1] + lean[1] * SHOULDER_Z)
    shoulder = ring(n, SHOULDER_R * R, sz, sl, turn, rnd, 0.05, 0.03 * h)
    tips, notches = [], []
    for i in range(n):
        a = math.radians(turn + 360.0 * i / n)
        r = R * rnd.uniform(0.92, 1.06)
        tips.append(V(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z0 - droop * rnd.uniform(0.75, 1.2)))
        b = math.radians(turn + 360.0 * (i + 0.5) / n)
        notches.append(V(c[0] + NOTCH_R * R * math.cos(b), c[1] + NOTCH_R * R * math.sin(b), z0 + NOTCH_Z * R))
    ul = (c[0] + lean[0] * UPPER_Z, c[1] + lean[1] * UPPER_Z)
    upper = ring(n, UPPER_R * R, z0 + UPPER_Z * h, ul, turn + 180.0 / n, rnd, 0.06, 0.02 * h)
    va = m.bm.verts.new(apex)
    vu = add_ring(m, upper)
    vs = add_ring(m, shoulder)
    vt = add_ring(m, tips)
    vn = add_ring(m, notches)
    zig(m, vs, vu, slot)
    for i in range(n):
        j = (i + 1) % n
        m.face((va, vu[i], vu[j]), slot)
        m.face((vs[i], vn[i - 1], vt[i]), tip_slot)
        m.face((vs[i], vt[i], vn[i]), tip_slot)
        m.face((vs[i], vn[i], vs[j]), slot)
    rim = []
    for i in range(n):
        rim += [vt[i], vn[i]]
    fan(m, (c[0], c[1], z0 + UNDER_Z * h), rim, slot)
    return {"apex": apex, "upper": upper, "shoulder": shoulder, "tips": tips, "notches": notches, "c": c, "h": h}


def snow_cap(m, t, drip, slot):
    """Thin snow shell over the top of a tier, dripping down the tip ridges."""
    rnd, c, n = m.rnd, t["c"], len(t["tips"])
    up = V(0, 0, SNOW_OUT)
    apex = t["apex"] + V(0, 0, SNOW_OUT * 1.6)
    sh = [radial(p, c, SNOW_OUT) + up for p in t["shoulder"]]
    upr = [radial(p, c, SNOW_OUT) + up for p in t["upper"]]
    rim = []
    for i in range(n):
        j = (i + 1) % n
        s, tip = t["shoulder"][i], t["tips"][i]
        d = drip * rnd.uniform(0.55, 1.15)
        rim.append(radial(s.lerp(tip, d), c, SNOW_OUT) + up)
        mid = (t["shoulder"][i] + t["shoulder"][j]) / 2
        rim.append(radial(mid.lerp(t["notches"][i], drip * rnd.uniform(0.05, 0.3)), c, SNOW_OUT) + up)
    inner = [radial(p, c, -SNOW_THICK - SNOW_OUT) - V(0, 0, SNOW_THICK * 0.5) for p in rim]
    va = m.bm.verts.new(apex)
    vs, vr, vi, vu = add_ring(m, sh), add_ring(m, rim), add_ring(m, inner), add_ring(m, upr)
    zig(m, vs, vu, slot)
    for i in range(n):
        j = (i + 1) % n
        m.face((va, vu[i], vu[j]), slot)
        m.face((vs[i], vr[2 * i - 1], vr[2 * i]), slot)
        m.face((vs[i], vr[2 * i], vr[2 * i + 1]), slot)
        m.face((vs[i], vr[2 * i + 1], vs[j]), slot)
    for k in range(2 * n):
        l = (k + 1) % (2 * n)
        m.face((vr[k], vi[k], vi[l], vr[l]), slot)
    fan(m, t["apex"] - V(0, 0, t["h"] * 0.35), vi[::-1], slot)


def trunk(m, r, top, slot, n=6, lean=(0.0, 0.0)):
    stack(m, n, [(r * 1.5, -SINK, (0, 0), slot), (r * 1.15, 0.12, (0, 0), slot),
                 (r, 0.45, (lean[0] * 0.1, lean[1] * 0.1), slot), (r * 0.55, top, lean, slot)],
          rnd=m.rnd, rjit=0.08)


def pine(name, seed, H, W, tiers, n=7, base=0.2, top_base=0.66, shrink=0.55, wonk=0.04, droop=0.27,
         trunk_r=0.17, snow=False, drip=0.45, tip_slot="NeedleTip", tier_n=None, top_lean=(0.0, 0.0)):
    """A stacked pine, H tall and W wide (tips included)."""
    def build():
        slots = ["Trunk", "Needles", "Snow"] if snow else ["Trunk", "Needles", "NeedleTip"]
        tslot = "Needles" if snow else tip_slot
        m = Mesh(name, slots, seed)
        rnd = m.rnd
        R0 = W / 2
        zs = [H * (base + (top_base - base) * k / max(1, tiers - 1)) for k in range(tiers)]
        c = [0.0, 0.0]
        made = []
        turn = rnd.uniform(0, 360)
        for k, z0 in enumerate(zs):
            t = k / max(1, tiers - 1)
            R = R0 * (1 - shrink * t) * rnd.uniform(0.95, 1.03)
            h = H - z0 if k == tiers - 1 else (zs[k + 1] - z0) * OVERLAP
            c = [c[0] + rnd.uniform(-wonk, wonk) * R0, c[1] + rnd.uniform(-wonk, wonk) * R0]
            lean = (rnd.uniform(-wonk, wonk) * R, rnd.uniform(-wonk, wonk) * R)
            if k == tiers - 1:
                lean = (lean[0] + top_lean[0], lean[1] + top_lean[1])
            nn = (tier_n or [n])[k % len(tier_n or [n])]
            turn += 360.0 / nn * rnd.uniform(0.3, 0.7)
            made.append(tier(m, nn, tuple(c), z0, R, h, droop * R * (1.0 + 0.3 * t), turn, "Needles", tslot, lean))
        trunk(m, trunk_r, zs[-1], "Trunk", lean=(c[0], c[1]))
        if snow:
            for t in made:
                snow_cap(m, t, drip, "Snow")
        ob = m.finish()
        col = [[(p.x * 1.25, p.y * 1.25, z) for p in ring(6, trunk_r, 0, (0, 0)) for z in (-SINK, zs[0])]]
        t0 = made[0]
        canopy = [(t0["c"][0] + (p.x - t0["c"][0]) * COL_IN, t0["c"][1] + (p.y - t0["c"][1]) * COL_IN, zs[0])
                  for p in t0["tips"]]
        canopy.append(tuple(made[-1]["apex"]))
        canopy += [(p.x, p.y, p.z) for p in ring(6, R0 * 0.3, zs[0] - 0.05, t0["c"])]
        if H < 2.5:
            col = [col[0] + canopy]
            return [ob] + collision_hulls(name, col)
        return [ob] + collision_hulls(name, col + [canopy])
    return build


def moss_lumps(m, spots, slot="Moss"):
    """Flat irregular moss pads (x, y, z of the surface under the pad, size) lying on near-flat tops."""
    for x, y, z, s in spots:
        a0 = m.rnd.uniform(0, 360)
        lo = add_ring(m, [V(x + p.x, y + p.y * 0.75, z - 0.04) for p in ring(7, s * 0.6, 0, turn=a0, rnd=m.rnd, rjit=0.2)])
        hi = add_ring(m, [V(x + p.x, y + p.y * 0.75, z + 0.07 + s * 0.05) for p in ring(7, s * 0.42, 0, turn=a0 + 20)])
        cap(m, lo, slot, up=False)
        bridge(m, lo, hi, slot)
        cap(m, hi, slot)


# ---- cypress -------------------------------------------------------------------------------------------------------
def build_cypress():
    m = Mesh("SM_Conifer_Cypress_A", ["Trunk", "Needles"], seed=301)
    rnd = m.rnd
    trunk(m, 0.12, 1.2, "Trunk")
    prof = [(0.25, 0.55), (0.68, 0.9), (0.6, 1.45), (0.8, 1.95), (0.66, 2.6), (0.78, 3.1), (0.56, 3.8), (0.62, 4.25),
            (0.36, 4.95), (0.34, 5.25), (0.14, 5.65)]
    levels = []
    for k, (r, z) in enumerate(prof):
        lx = 0.04 * (z / 5.5) ** 2
        levels.append((r * rnd.uniform(0.94, 1.04), z, (lx, 0.02 * math.sin(k)), "Needles"))
    loops = stack(m, 8, levels, rnd=rnd, rjit=0.07, twist=22.5, open_top=True)
    tip = m.bm.verts.new((0.12, -0.04, 6.05))          # bent flame tip
    top = loops[-1]
    for i in range(8):
        m.face((top[i], top[(i + 1) % 8], tip), "Needles")
    ob = m.finish()
    canopy = [(p.x * 0.88, p.y * 0.88, z) for r, z, c, _ in levels[1:8] for p in ring(8, r, z, c)]
    tr = [(p.x, p.y, z) for p in ring(6, 0.15, 0) for z in (-SINK, 1.0)]
    return [ob] + collision_hulls("SM_Conifer_Cypress_A", [tr, canopy])


# ---- dead trees ----------------------------------------------------------------------------------------------------
def branch(m, base, pts, radii, slot, tip_slot, n=5):
    """Crooked branch: `pts` after `base`; the last segment is drawn in tip_slot."""
    allp = [V(*base)] + [V(*p) for p in pts]
    limb(m, allp[:-1], radii[:-1], slot, n=n)
    d = allp[-1] - allp[-2]
    limb(m, [allp[-2] - d * 0.08, allp[-1]], [radii[-2] * 0.98, radii[-1]], tip_slot, n=n)


def build_dead_a():
    m = Mesh("SM_Conifer_Dead_A", ["Trunk", "Tips"], seed=311)
    tr = [(0, 0, -SINK), (0.12, 0.05, 1.1), (-0.12, 0.14, 2.2), (0.1, -0.06, 3.3), (-0.04, 0.05, 4.3), (0.1, 0.02, 5.0)]
    limb(m, tr, [0.4, 0.32, 0.26, 0.19, 0.12, 0.04], "Trunk", n=5)
    branch(m, (0.08, 0.08, 1.9), [(0.7, 0.5, 2.3), (1.0, 0.45, 2.95), (1.45, 0.75, 3.3)], [0.2, 0.15, 0.1, 0.05],
           "Trunk", "Tips")
    branch(m, (-0.05, 0.1, 2.6), [(-0.6, -0.15, 3.0), (-0.85, -0.6, 3.5), (-1.4, -0.75, 3.75)], [0.19, 0.14, 0.09, 0.045],
           "Trunk", "Tips")
    branch(m, (0.05, -0.02, 3.4), [(0.3, -0.55, 3.75), (0.25, -0.95, 4.35), (0.55, -1.2, 4.6)], [0.15, 0.11, 0.075, 0.04],
           "Trunk", "Tips")
    branch(m, (1.0, 0.45, 2.95), [(1.05, 0.05, 3.45), (1.25, -0.1, 3.7)], [0.09, 0.065, 0.035], "Trunk", "Tips", n=4)
    branch(m, (-0.85, -0.6, 3.5), [(-0.7, -0.95, 4.0), (-0.85, -1.05, 4.3)], [0.08, 0.06, 0.03], "Trunk", "Tips", n=4)
    for k in range(4):
        a = math.radians(90 * k + 25)
        limb(m, [(0.2 * math.cos(a), 0.2 * math.sin(a), 0.45), (0.62 * math.cos(a), 0.62 * math.sin(a), 0.08),
                 (0.95 * math.cos(a + 0.2), 0.95 * math.sin(a + 0.2), -0.08)], [0.21, 0.14, 0.06], "Trunk", n=5)
    ob = m.finish()
    col = [(p.x, p.y, z) for p in ring(5, 0.3, 0) for z in (-SINK, 2.5)]
    return [ob] + collision_hulls("SM_Conifer_Dead_A", [col])


def build_dead_b():
    m = Mesh("SM_Conifer_Dead_B", ["Trunk", "Broken"], seed=313)
    rnd = m.rnd
    tr = [V(0, 0, -SINK), V(0.1, 0.0, 0.9), V(0.32, 0.05, 1.95), V(0.55, 0.02, 2.9)]
    radii = [0.44, 0.33, 0.29, 0.27]           # barely tapers: the top reads snapped, not sharpened
    n = 6
    loops = []
    for i, p in enumerate(tr):
        d = (tr[min(i + 1, 3)] - tr[max(i - 1, 0)]).normalized()
        u = d.cross(V(0, 1, 0)).normalized()  # k = 0 points to -X (the back)
        v = d.cross(u)
        pts = [p + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * radii[i] * rnd.uniform(0.9, 1.08)
               for k in range(n)]
        if i == 0:
            pts = [q + V(q.x - p.x, q.y - p.y, 0) * 0.45 for q in pts]
        loops.append(add_ring(m, pts))
    cap(m, loops[0], "Trunk", up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, "Trunk")
    # broken top: a crown of jagged wall shards round a sunken light break face, tallest at the back
    top = loops[-1]
    c = tr[-1]
    peaks = []
    for k in range(n):
        q = top[k].co
        hgt = (0.55, 0.12, 0.4, 0.02, 0.34, 0.1)[k]      # wall shards, tallest at the back
        peaks.append(m.bm.verts.new(q.lerp(c, 0.05) + V(0.0, 0, hgt)))
    for k in range(n):
        j = (k + 1) % n
        m.face((top[k], top[j], peaks[j], peaks[k]), "Trunk")
    inner = m.bm.verts.new(c + V(0.06, 0, -0.05))
    for k in range(n):
        j = (k + 1) % n
        m.face((peaks[k], peaks[j], inner), "Broken")
    # a thick snapped stub on the front-left with a light end, a thin crooked side branch, three roots
    limb(m, [(0.2, -0.05, 1.45), (0.55, -0.45, 1.7), (0.72, -0.62, 1.82)], [0.17, 0.14, 0.13], "Trunk", n=5)
    limb(m, [(0.7, -0.6, 1.8), (0.76, -0.66, 1.86)], [0.13, 0.11], "Broken", n=5)
    limb(m, [(0.35, 0.1, 2.3), (0.55, 0.6, 2.65), (0.45, 0.95, 3.05), (0.6, 1.1, 3.2)], [0.11, 0.08, 0.05, 0.03],
         "Trunk", n=5)
    for a in (110, 250, 10):
        a = math.radians(a)
        limb(m, [(0.24 * math.cos(a), 0.24 * math.sin(a), 0.4), (0.62 * math.cos(a), 0.62 * math.sin(a), 0.05),
                 (0.85 * math.cos(a), 0.85 * math.sin(a), -0.08)], [0.22, 0.15, 0.06], "Trunk", n=5)
    ob = m.finish()
    col = [(p.x, p.y, z) for p in ring(6, 0.34, 0) for z in (-SINK,)] + \
          [(p.x + 0.55, p.y, 2.9) for p in ring(6, 0.22, 0)]
    return [ob] + collision_hulls("SM_Conifer_Dead_B", [col])


# ---- stumps --------------------------------------------------------------------------------------------------------
def ring_face(m, top, c, z, slot, line_slot, line_at=0.55, line_w=0.07):
    """Cut face inside a top ring: wood with one darker growth ring line."""
    n = len(top)
    ctr = V(c[0], c[1], z)
    a = add_ring(m, [ctr.lerp(v.co, line_at + line_w) for v in top])
    b = add_ring(m, [ctr.lerp(v.co, line_at) for v in top])
    bridge(m, top, a, slot)
    bridge(m, a, b, line_slot)
    cap(m, b, slot)


def build_stump_a():
    m = Mesh("SM_Conifer_Stump_A", ["Bark", "Rings"], seed=321)
    rnd = m.rnd
    n, H = 9, 0.42
    foot = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = (0.62 if i % 2 == 0 else 0.5) * rnd.uniform(0.95, 1.05)
        foot.append(V(r * math.cos(a), r * math.sin(a), -SINK))
    low = ring(n, 0.53, 0.12, rnd=rnd, rjit=0.04)
    rim = ring(n, 0.5, H, rnd=rnd, rjit=0.03, zjit=0.008)
    lip = ring(n, 0.45, H + 0.015)
    lf, ll, lr, lp = add_ring(m, foot), add_ring(m, low), add_ring(m, rim), add_ring(m, lip)
    cap(m, lf, "Bark", up=False)
    bridge(m, lf, ll, "Bark")
    bridge(m, ll, lr, "Bark")
    bridge(m, lr, lp, "Bark")
    ring_face(m, lp, (0, 0), H + 0.015, "Rings", "Bark")
    ob = m.finish()
    col = [(p.x * 0.95, p.y * 0.95, z) for p in ring(n, 0.5, 0) for z in (-SINK, H + 0.01)]
    return [ob] + collision_hulls("SM_Conifer_Stump_A", [col])


def build_stump_b():
    m = Mesh("SM_Conifer_Stump_B", ["Bark", "Rings", "Moss"], seed=323)
    rnd = m.rnd
    n = 7
    r = 0.33
    zs = [(-SINK, 1.4), (0.2, 1.05), (0.48, 1.0), (0.6, 1.0), (0.72, 1.0), (0.84, 0.97)]
    loops = []
    for k, (z, s) in enumerate(zs):
        pts = ring(n, r * s, z, rnd=rnd, rjit=0.05)
        if k == 3:                               # axe notch on +X: pull the front point in
            pts[0] = V(pts[0].x * 0.35, pts[0].y * 0.35, z)
        loops.append(add_ring(m, pts))
    cap(m, loops[0], "Bark", up=False)
    for k in range(len(loops) - 1):
        for i in range(n):
            j = (i + 1) % n
            notch = k in (2, 3) and i in (0, n - 1)
            m.face((loops[k][i], loops[k][j], loops[k + 1][j], loops[k + 1][i]), "Rings" if notch else "Bark")
    # jagged broken top: whole wall shards at mixed heights, a light splintered face sunk inside them
    top = loops[-1]
    hg = [0.2, 0.34, 0.12, 0.26, 0.06, 0.36, 0.22]
    peaks = add_ring(m, [v.co.lerp(V(0, 0, v.co.z), 0.18) + V(0, 0, hg[i]) for i, v in enumerate(top)])
    for i in range(n):
        j = (i + 1) % n
        m.face((top[i], top[j], peaks[j], peaks[i]), "Bark")
    fan(m, (0.02, 0.0, 0.9), peaks, "Rings")
    for a in (40, 160, 270):
        a = math.radians(a)
        limb(m, [(0.2 * math.cos(a), 0.2 * math.sin(a), 0.36), (0.45 * math.cos(a), 0.45 * math.sin(a), 0.1),
                 (0.58 * math.cos(a), 0.58 * math.sin(a), -0.08)], [0.17, 0.13, 0.07], "Bark", n=5)
    moss_lumps(m, [(0.55, -0.32, -0.03, 0.4), (-0.5, 0.36, -0.03, 0.34)])
    ob = m.finish()
    col = [(p.x * 0.95, p.y * 0.95, z) for p in ring(n, r, 0) for z in (-SINK, 0.9)]
    return [ob] + collision_hulls("SM_Conifer_Stump_B", [col])


# ---- logs ----------------------------------------------------------------------------------------------------------
def xring(n, r, x, zc, turn=0.0, rnd=None, rjit=0.0, dy=0.0, floor=None):
    """Ring in the YZ plane at x (a log along X)."""
    out = []
    for i in range(n):
        a = math.radians(turn + 360.0 * i / n)
        k = 1 + (rnd.uniform(-rjit, rjit) if rnd and rjit else 0.0)
        p = V(x, dy + r * k * math.cos(a), zc + r * k * math.sin(a))
        if floor is not None:
            p.z = max(p.z, floor)
        out.append(p)
    return out


def build_log_a():
    m = Mesh("SM_Conifer_Log_A", ["Bark", "Rings", "Moss"], seed=331)
    rnd = m.rnd
    n, r, L = 8, 0.35, 4.0
    xs = [-L / 2, -L / 2 + 0.06, -0.6, 0.7, L / 2 - 0.06, L / 2]
    loops = []
    for k, x in enumerate(xs):
        rr = r * (0.94 if k in (0, len(xs) - 1) else 1.0) * (1.0 - 0.06 * (x + L / 2) / L)
        loops.append(add_ring(m, xring(n, rr, x, 0.34, 22.5, rnd, 0.04, dy=0.05 * math.sin(x), floor=0.0)))
    for k in range(len(loops) - 1):
        bridge(m, loops[k], loops[k + 1], "Bark")
    for end, sign in ((loops[0], -1), (loops[-1], 1)):
        c = sum((v.co for v in end), V(0, 0, 0)) / n
        a = add_ring(m, [c.lerp(v.co, 0.62) + V(sign * 0.02, 0, 0) for v in end])
        b = add_ring(m, [c.lerp(v.co, 0.5) + V(sign * 0.02, 0, 0) for v in end])
        if sign < 0:
            end_, a_, b_ = end, a, b
            bridge(m, a_, end_, "Rings")
            bridge(m, b_, a_, "Bark")
            m.face(b_, "Rings")
        else:
            bridge(m, end, a, "Rings")
            bridge(m, a, b, "Bark")
            m.face(b[::-1], "Rings")
    # a snapped branch stub and moss on top
    limb(m, [(0.5, 0.1, 0.5), (0.7, 0.32, 0.82), (0.78, 0.4, 0.92)], [0.13, 0.1, 0.09], "Bark", n=5)
    moss_lumps(m, [(-1.0, 0.0, 0.64, 0.6), (1.35, 0.05, 0.6, 0.45)])
    ob = m.finish(triangulate=True)
    col = [(v.x * 0.98, v.y * 0.92, max(0.0, 0.34 + (v.z - 0.34) * 0.92))
           for x in (-L / 2, L / 2) for v in xring(n, r, x, 0.34, 22.5)]
    return [ob] + collision_hulls("SM_Conifer_Log_A", [col])


def build_log_hollow():
    m = Mesh("SM_Conifer_Log_Hollow", ["Bark", "Inside", "Rings", "Moss"], seed=333)
    rnd = m.rnd
    n, Ro, Ri, L, zc = 10, 1.1, 0.8, 5.0, 0.9
    xs = [-L / 2, -1.3, 0.2, 1.4, L / 2]
    outer, inner = [], []
    for k, x in enumerate(xs):
        s = 1.0 - 0.05 * (x + L / 2) / L
        dy = 0.08 * math.sin(x * 0.8)
        mid = 0 < k < len(xs) - 1
        bulge = (1.07, 0.95, 1.05)[k - 1] if mid else 1.0
        # 18 deg puts a ridge on top (no flat box lid); each ring turns a little more so the facets twist
        o = xring(n, Ro * s * bulge, x, zc, 18 + (9 if k % 2 else 0), rnd, 0.08 if mid else 0.05, dy, floor=0.0)
        i = xring(n, Ri * s, x, zc, 18, rnd, 0.03 if mid else 0.0, dy)
        if k in (0, len(xs) - 1):                         # ragged ends: some points bite out, some stick out
            sign = -1 if k == 0 else 1
            bite = (0.0, 0.42, 0.18, -0.12, 0.3, 0.05, -0.16, 0.36, 0.1, -0.08) if k == 0 else \
                   (0.2, -0.1, 0.38, 0.12, -0.14, 0.0, 0.32, 0.06, -0.1, 0.26)
            for j in range(n):
                o[j].x += sign * bite[j]
                i[j].x += sign * bite[j] * 0.7
        outer.append(add_ring(m, o))
        inner.append(add_ring(m, i))
    for k in range(len(xs) - 1):
        bridge(m, outer[k], outer[k + 1], "Bark")
        bridge(m, inner[k + 1], inner[k], "Inside")
    bridge(m, inner[0], outer[0], "Rings")              # light cut rims at both ends
    bridge(m, outer[-1], inner[-1], "Rings")
    limb(m, [(0.6, -0.8, 1.25), (0.85, -1.4, 1.6), (0.92, -1.6, 1.72)], [0.22, 0.17, 0.15], "Bark", n=5)
    limb(m, [(0.91, -1.57, 1.7), (0.95, -1.66, 1.76)], [0.15, 0.13], "Rings", n=5)
    moss_lumps(m, [(-1.3, 0.05, zc + Ro * 1.0, 1.0), (1.4, 0.0, zc + Ro * 0.97, 0.7)])
    ob = m.finish(triangulate=True)
    cols = []
    cn = 8                                                # collision stays an octagon tube: 8 wall hulls
    for j in range(cn):
        jj = (j + 1) % cn
        pts = []
        for x in (-L / 2 + 0.1, L / 2 - 0.1):
            o = xring(cn, Ro * 0.92, x, zc, 22.5, floor=0.0)
            i = xring(cn, Ri * 1.04, x, zc, 22.5)
            pts += [tuple(o[j]), tuple(o[jj]), tuple(i[j]), tuple(i[jj])]
        cols.append(pts)
    return [ob] + collision_hulls("SM_Conifer_Log_Hollow", cols)


# ---- giant toadstool -----------------------------------------------------------------------------------------------
CAP = [(1.45, 5.0), (2.05, 4.88), (2.45, 4.55), (2.55, 4.2)]   # (radius, z) of the cap's top side, flat top first


def build_mushroom():
    m = Mesh("SM_Conifer_Mushroom_Giant", ["Stalk", "Cap", "Spots", "Gills"], seed=341)
    rnd = m.rnd
    lean = (0.15, 0.05)
    stack(m, 8, [(1.1, -SINK, (0, 0), "Stalk"), (0.85, 0.35, (0, 0), "Stalk"), (0.68, 1.6, (0.06, 0.02), "Stalk"),
                 (0.64, 2.9, (0.12, 0.04), "Stalk"), (0.78, 3.9, lean, "Stalk")], rnd=rnd, rjit=0.05)
    # frilly skirt ring round the stalk
    so = ring(8, 1.05, 2.55, (0.1, 0.035), 22.5, rnd, 0.06, 0.06)
    si = ring(8, 0.7, 2.95, (0.1, 0.035), 22.5)
    sti = ring(8, 0.58, 2.85, (0.1, 0.035), 22.5)
    sbo = ring(8, 0.9, 2.55, (0.1, 0.035), 22.5)
    a, b, c_, d = add_ring(m, si), add_ring(m, so), add_ring(m, sbo), add_ring(m, sti)
    bridge(m, a, b, "Stalk")
    bridge(m, b, c_, "Stalk")
    bridge(m, c_, d, "Stalk")
    bridge(m, d, a, "Stalk")
    # cap: flat top, domed shoulder, lip, gills underneath
    n = 12
    cx, cy = lean
    loops = [add_ring(m, ring(n, r, z, (cx, cy), 0, rnd, 0.025 if k else 0.0, 0.03 if k else 0.0))
             for k, (r, z) in enumerate(CAP)]
    lip = add_ring(m, ring(n, 2.4, 3.98, (cx, cy), 0, rnd, 0.03, 0.03))
    gi = add_ring(m, ring(n, 0.75, 3.8, (cx, cy), 15))
    cap(m, loops[0], "Cap")
    for k in range(len(loops) - 1):
        bridge(m, loops[k], loops[k + 1], "Cap")
    bridge(m, loops[-1], lip, "Cap")
    bridge(m, lip, gi, "Gills")
    cap(m, gi, "Gills", up=False)
    # spots: flat hexagon plates on the cap
    for k, (ang, band, f, size) in enumerate([(10, 0, 0.0, 0.42), (130, 0, 0.0, 0.34), (250, 0, 0.0, 0.3),
                                              (60, 1, 0.5, 0.36), (175, 1, 0.4, 0.42), (300, 1, 0.6, 0.38),
                                              (20, 1, 0.65, 0.28), (110, 1, 0.7, 0.3), (220, 1, 0.72, 0.28),
                                              (340, 1, 0.3, 0.3), (0, -1, 0.55, 0.3), (200, -1, 0.7, 0.26)]):
        a = math.radians(ang)
        dirv = V(math.cos(a), math.sin(a), 0)
        if band == -1:                           # on the flat top
            p = V(cx, cy, CAP[0][1]) + dirv * CAP[0][0] * f
            nrm = V(0, 0, 1)
        else:
            (r0, z0), (r1, z1) = CAP[band], CAP[band + 1]
            r, z = r0 + (r1 - r0) * f, z0 + (z1 - z0) * f
            p = V(cx, cy, z) + dirv * r
            nrm = (dirv * (z0 - z1) + V(0, 0, r1 - r0)).normalized()
        u = nrm.cross(V(0, 0, 1)) if abs(nrm.z) < 0.99 else V(0, 1, 0)
        u.normalize()
        w = nrm.cross(u)
        hexp = [p + (u * math.cos(2 * math.pi * i / 6 + 0.3 * k) + w * math.sin(2 * math.pi * i / 6 + 0.3 * k)) * size
                * rnd.uniform(0.85, 1.1) for i in range(6)]
        lo = add_ring(m, [q - nrm * 0.04 for q in hexp])
        hi = add_ring(m, [q + nrm * 0.035 for q in hexp])
        cap(m, lo, "Spots", up=False)
        bridge(m, lo, hi, "Spots")
        cap(m, hi, "Spots")
    ob = m.finish(triangulate=True)
    stalk = [(p.x, p.y, z) for p in ring(8, 0.6, 0) for z in (-SINK, 3.9)]
    capc = [(p.x, p.y, p.z) for r, z in CAP for p in ring(n, r * 0.97, z, (cx, cy))] + \
           [(p.x, p.y, p.z) for p in ring(n, 2.3, 3.95, (cx, cy))]
    return [ob] + collision_hulls("SM_Conifer_Mushroom_Giant", [stalk, capc])


# ---- assets --------------------------------------------------------------------------------------------------------
BARK, PINE, TIP, DARKTIP = mi("PropBark"), mi("PropPine"), mi("PropLeafMid"), mi("PropLeafDark")
PINE_SLOTS = {"Trunk": BARK, "Needles": PINE, "NeedleTip": TIP}
SNOW_SLOTS = {"Trunk": BARK, "Needles": PINE, "Snow": mi("PropSnow")}
WOOD = {"Bark": BARK, "Rings": mi("PropWoodLight"), "Moss": mi("PropMoss")}

ASSETS = [
    Asset("SM_Conifer_Pine_A", pine("SM_Conifer_Pine_A", 201, 7.0, 3.0, 3), PINE_SLOTS),
    Asset("SM_Conifer_Pine_B", pine("SM_Conifer_Pine_B", 203, 9.0, 3.5, 4, wonk=0.16, tier_n=[8, 7, 6, 7],
                                    top_lean=(0.1, 0.5)), PINE_SLOTS),
    Asset("SM_Conifer_Pine_C", pine("SM_Conifer_Pine_C", 205, 4.0, 2.5, 2, base=0.14, top_base=0.46, shrink=0.32,
                                    trunk_r=0.15, n=8), PINE_SLOTS),
    Asset("SM_Conifer_Pine_Tall", pine("SM_Conifer_Pine_Tall", 207, 13.0, 2.5, 5, base=0.14, top_base=0.72, shrink=0.6,
                                       n=6, trunk_r=0.18), {"Trunk": BARK, "Needles": PINE, "NeedleTip": DARKTIP}),
    Asset("SM_Conifer_Sapling", pine("SM_Conifer_Sapling", 209, 2.0, 1.3, 2, base=0.14, top_base=0.5, shrink=0.4,
                                     n=6, trunk_r=0.06), PINE_SLOTS),
    Asset("SM_Conifer_Snowy_A", pine("SM_Conifer_Snowy_A", 211, 7.0, 3.0, 3, snow=True, drip=0.3), SNOW_SLOTS),
    Asset("SM_Conifer_Snowy_B", pine("SM_Conifer_Snowy_B", 213, 4.5, 2.2, 3, base=0.16, droop=0.32, snow=True, drip=0.65,
                                     trunk_r=0.13), SNOW_SLOTS),
    Asset("SM_Conifer_Snowy_Tall", pine("SM_Conifer_Snowy_Tall", 215, 12.0, 2.5, 5, base=0.14, top_base=0.72,
                                        shrink=0.6, n=6, snow=True), SNOW_SLOTS),
    Asset("SM_Conifer_Cypress_A", build_cypress, {"Trunk": BARK, "Needles": mi("PropLeafDark")}),
    Asset("SM_Conifer_Dead_A", build_dead_a, {"Trunk": mi("PropWoodDark"), "Tips": mi("PropWoodMid")}),
    Asset("SM_Conifer_Dead_B", build_dead_b, {"Trunk": mi("PropWoodDark"), "Broken": mi("PropWoodLight")}),
    Asset("SM_Conifer_Stump_A", build_stump_a, {"Bark": BARK, "Rings": mi("PropWoodLight")}),
    Asset("SM_Conifer_Stump_B", build_stump_b, WOOD),
    Asset("SM_Conifer_Log_A", build_log_a, WOOD),
    Asset("SM_Conifer_Log_Hollow", build_log_hollow, {"Bark": BARK, "Inside": mi("PropWoodMid"),
                                                      "Rings": mi("PropWoodLight"), "Moss": mi("PropMoss")}),
    Asset("SM_Conifer_Mushroom_Giant", build_mushroom, {"Stalk": mi("PropMushroomSpot"), "Cap": mi("PropMushroomRed"),
                                                        "Spots": mi("PropMushroomSpot"), "Gills": mi("PropCanvas")}),
]

NO_COLLISION = []
