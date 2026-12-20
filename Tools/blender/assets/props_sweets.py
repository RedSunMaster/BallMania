"""Sweets pack: candy-land props for the Sugar Switchback board, dessert themes of Cookie Run / Cookie Dash / Crumble,
fair dressing and diner sweets. General kit look (chunky faceted low-poly, flat shading); candy stripes are real
faceted bands (twisted columns of faces), never textures. Front faces +X. Ball is 0.5 m, step limit 0.45 m.

Every slot is named for its job; colours swap per instance (gumdrops, marshmallows, bonbons, swirls), or at import onto
MI_Kit_Frosting / Cream / Chocolate / Mint / CandyRed / Sugar if preferred.

Assets (size x * y * z m; pivot; collision):
  * SM_Candy_Cane_Tall          0.4 x 1.15 x 3.4  hooked cane, hook toward +Y; base centre of the shaft; 1 hull (shaft)
  * SM_Candy_Cane_Arch          0.4 x 3.2 x 3.6   one striped cane bent into a gateway, legs at y = +-1.42 (2.4 m
                                                  clear, 2.45 m to the spring of the arch); base centre; 5 hulls (2 legs,
                                                  3 round the bend)
  * SM_Candy_Lollipop_Tree      0.5 x 1.6 x 3.1   swirl disc on a stick, disc faces +X; base of stick; 1 hull (stick)
  * SM_Candy_Gumdrop_A          0.6 x 0.6 x 0.5   sugared dome; base centre; 1 hull
  * SM_Candy_Gumdrop_B          0.45 x 0.45 x 0.55  taller, narrower drop; base centre; 1 hull
  * SM_Candy_Cupcake_Giant      2.6 x 2.6 x 2.6   pleated case, scalloped frosting with a flat walkable top at
                                                  z = 1.6, kiss ring, sprinkles, swirl and cherry off-centre;
                                                  base centre; 3 hulls (case, frosting top, swirl+cherry)
  * SM_Candy_Donut_Ring         3.1 x 3.1 x 1.0   iced donut lying flat, 1.2 m hole; base centre; 8 hulls round the
                                                  ring (hole stays open)
  * SM_Candy_ChocBar_Wall       4.0 x 0.6 x 1.25  chocolate bar on edge, runs along X, joints at x = +-2; wrapper
                                                  and foil on the +X end; base centre; 1 box
  * SM_Candy_IceCream_Cone      1.6 x 1.6 x 3.05  waffle cone, three scoops, pink drips, tip planted in a melted
                                                  puddle (0.14 m high, no hull: walk-over); base = cone tip on the
                                                  ground; 2 hulls (cone, scoops)
  * SM_Candy_Path_Straight      4.0 x 2.0 x 0.27  biscuit tiles in icing grout, piped kerbs on y = +-1, tiles end to
                                                  end along X; pivot = centre of the walking surface (z = 0, slab to
                                                  -0.15, kerbs to +0.12); 1 box (whole slab)
  * SM_Candy_Marshmallow_Step   0.8 x 0.8 x 0.4   pillowy barrel, 3 twisted pink bands, flat top
                                                  and bottom, stacks; base centre; 1 hull
  * SM_Candy_Licorice_Fence     0.2 x 2.2 x 1.0   twisted licorice posts at y = +-1 and red rails; base centre; 1 box
  * SM_Candy_JellyBush          1.2 x 1.0 x 0.6   heap of jelly beans; base centre; NO collision
  * SM_Candy_SwirlHill          8.3 x 8.3 x 5.4   soft-serve swirl on a 0.4 m terrace ring (walkable, a ball can
                                                  roll up); base centre; 2 hulls (terrace, swirl)
  * SM_Candy_Bonbon             0.8 x 0.35 x 0.35 twist-wrapped sweet along X; pivot = centre (spins as a pickup;
                                                  lift 0.18 m to sit on the ground); NO collision
  * SM_Candy_Gingerbread_House  3.7 x 3.9 x 4.2   gingerbread cottage, door on +X gable end, icing roof with drips,
                                                  gumdrop studs, candy-cane door posts, lit windows, chimney;
                                                  base centre; 2 hulls (walls, roof)
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from magma import hull, blob, ccw, rot2, obox

# TUNE
CANE_R = 0.2           # candy cane shaft radius, m
CANE_TWIST = 30.0      # degrees each ring turns (stripe pitch)
CANE_SIDES = 9
LOLLY_R = 0.82         # lollipop disc radius
LOLLY_Z = 2.25         # lollipop disc centre height
CUP_TOP = 1.6          # cupcake walkable top height
DONUT_R, DONUT_r = 1.05, 0.45   # donut major / minor radius
PATH_L, PATH_W = 4.0, 2.0
HILL_TERRACE = 0.4     # swirl hill terrace height (under the 0.45 m step limit)
HOUSE_W, HOUSE_D, HOUSE_WALL = 3.0, 3.0, 2.1    # gingerbread house walls (y, x) and eave height
HOUSE_PITCH = 1.1      # roof rise per metre


EXTRA_COLOURS = {
    "PropSweetsDough": ((0.72, 0.36, 0.09), 0.12, 0.0, 1.0),     # baked golden brown (donut, waffle cone, biscuit)
}


# ---- helpers -------------------------------------------------------------------------------------------------------
def lathe(m, prof, n, slot, xf=None, rot=0.0, twist=0.0, rmod=None, slot_fn=None, jit=0.0, caps=(True, True),
          cap_slots=None):
    """Round body from a profile [(r, z)] bottom-up (r <= 0 is a pole). twist turns each level by that many degrees
    (so a fixed column of faces becomes a helix: candy stripes). rmod(k, j) scales a point's radius. slot_fn(j, k)
    picks the slot of the face between level j and j+1 in column k. xf maps a local point to the final position."""
    loops = []
    for j, (r, z) in enumerate(prof):
        if r <= 1e-5:
            p = Vector((0, 0, z))
            loops.append([m.bm.verts.new(xf(p) if xf else p)])
            continue
        ring = []
        for k in range(n):
            a = math.radians(rot + twist * j + 360.0 * k / n)
            rr = r * (rmod(k, j) if rmod else 1.0) + (m.rnd.uniform(-jit, jit) if jit else 0.0)
            p = Vector((rr * math.cos(a), rr * math.sin(a), z))
            ring.append(m.bm.verts.new(xf(p) if xf else p))
        loops.append(ring)
    for j in range(len(loops) - 1):
        A, B = loops[j], loops[j + 1]
        for k in range(n):
            sl = slot_fn(j, k) if slot_fn else slot
            k2 = (k + 1) % n
            if len(A) == 1:
                m.face((A[0], B[k2], B[k]), sl)
            elif len(B) == 1:
                m.face((A[k], A[k2], B[0]), sl)
            else:
                m.face((A[k], A[k2], B[k2], B[k]), sl)
    cs = cap_slots or (slot, slot)
    if caps[0] and len(loops[0]) > 1:
        m.face(loops[0][::-1], cs[0])
    if caps[1] and len(loops[-1]) > 1:
        m.face(loops[-1], cs[1])
    return loops


def frame_xf(origin, zdir, xhint=(1, 0, 0)):
    """A transform putting local +Z along zdir at origin (for lathes on a slope or on their side)."""
    z = Vector(zdir).normalized()
    x = Vector(xhint)
    x = (x - z * x.dot(z))
    if x.length < 1e-4:
        x = z.orthogonal()
    x.normalize()
    y = z.cross(x)
    o = Vector(origin)
    return lambda p: o + x * p[0] + y * p[1] + z * p[2]


def sweep(m, path, radii, n, slot_fn, twist=0.0, profile=None, caps=True, cap_slot=None):
    """Tube along a bent path with parallel-transported rings (no flips on spirals). twist = degrees per ring;
    profile = radius multiplier per column (star sections for licorice). slot_fn(i, k) -> slot."""
    path = [Vector(p) for p in path]
    N = len(path)
    tans = []
    for i in range(N):
        a, b = path[max(i - 1, 0)], path[min(i + 1, N - 1)]
        tans.append((b - a).normalized())
    u = tans[0].orthogonal().normalized()
    loops = []
    for i in range(N):
        if i:
            q = tans[i - 1].rotation_difference(tans[i])
            u = q @ u
            u = (u - tans[i] * u.dot(tans[i])).normalized()
        v = tans[i].cross(u)
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n + math.radians(twist * i)
            r = radii[i] * (profile[k] if profile else 1.0)
            ring.append(m.bm.verts.new(path[i] + (u * math.cos(a) + v * math.sin(a)) * r))
        loops.append(ring)
    for i in range(N - 1):
        for k in range(n):
            k2 = (k + 1) % n
            m.face((loops[i][k], loops[i][k2], loops[i + 1][k2], loops[i + 1][k]), slot_fn(i, k))
    if caps:
        cs = cap_slot or slot_fn(0, 0)
        m.face(loops[0][::-1], cs)
        m.face(loops[-1], cap_slot or slot_fn(N - 2, 0))
    return loops


def shrink(pts, k=0.94, floor=None):
    c = sum((Vector(p) for p in pts), Vector()) / len(pts)
    out = []
    for p in pts:
        q = c + (Vector(p) - c) * k
        if floor is not None and p[2] <= floor + 1e-4:
            q.z = floor
        out.append(tuple(q))
    return out


def ring_pts(r, z, n=8, cx=0.0, cy=0.0, rot=0.0):
    return [(cx + r * math.cos(math.radians(rot + 360 * i / n)), cy + r * math.sin(math.radians(rot + 360 * i / n)), z)
            for i in range(n)]


def gumdrop(m, xf, r, h, n, slot, sugar_slot=None, sugar=0):
    """Small dome on a local frame (used for studs and the gumdrop props)."""
    prof = [(r, 0.0), (r * 1.02, h * 0.25), (r * 0.86, h * 0.62), (r * 0.5, h * 0.9), (r * 0.12, h)]
    lathe(m, prof, n, slot, xf=xf, rot=m.rnd.uniform(0, 360), jit=r * 0.04)
    for i in range(sugar):
        a = m.rnd.uniform(0, 2 * math.pi)
        t = m.rnd.uniform(0.25, 0.95)
        z = h * t
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):        # radius of the profile at this height
            if z0 <= z <= z1:
                rr = r0 + (r1 - r0) * (z - z0) / (z1 - z0)
                break
        c = Vector((rr * math.cos(a), rr * math.sin(a), z))
        s = r * m.rnd.uniform(0.13, 0.17)
        u = Vector((-math.sin(a), math.cos(a), 0))
        nrm = Vector((math.cos(a), math.sin(a), 0.5 + t)).normalized()
        w = nrm.cross(u)
        pts = [c + u * s, c - u * s, c + w * s, c - w * s, c + nrm * s * 0.5 + u * s * 0.3, c - nrm * s * 0.6]
        hull(m, [xf(p) for p in pts], sugar_slot)


def cane_path(h, hook_r, hook_dir=(0, 1), base=(0, 0), down=0.35, step=0.2):
    """Shaft from the ground up to h, then a half-circle hook of radius hook_r toward hook_dir, ending `down` lower."""
    bx, by = base
    dx, dy = hook_dir
    pts = []
    ns = max(2, int(h / step))
    for i in range(ns + 1):
        pts.append((bx, by, h * i / ns))
    na = 9
    for i in range(1, na + 1):
        a = math.pi * i / na
        off = hook_r * (1 - math.cos(a))
        pts.append((bx + dx * off, by + dy * off, h + hook_r * math.sin(a)))
    ex, ey = bx + dx * 2 * hook_r, by + dy * 2 * hook_r
    pts.append((ex, ey, h - down * 0.5))
    pts.append((ex, ey, h - down))
    return pts


def cane(m, pts, r, stripe, base_slot, sides=CANE_SIDES, twist=None, taper_end=0.85):
    """Twisted candy cane tube: the columns of faces spiral, every third one in the stripe slot."""
    radii = [r] * len(pts)
    radii[-1] = r * taper_end
    tw = twist if twist is not None else CANE_TWIST

    def sl(i, k):
        return stripe if k % 3 == 0 else base_slot
    return sweep(m, pts, radii, sides, sl, twist=tw, cap_slot=base_slot)


# ---- candy canes ---------------------------------------------------------------------------------------------------
def build_cane_tall():
    m = Mesh("SM_Candy_Cane_Tall", ["Base", "Stripe"], seed=11)
    h, hr = 2.85, 0.38
    cane(m, cane_path(h, hr), CANE_R, "Stripe", "Base")
    col = ring_pts(CANE_R * 0.9, 0.0, 8) + ring_pts(CANE_R * 0.9, h, 8)
    return [m.finish()] + collision_hulls("SM_Candy_Cane_Tall", [col])


def build_cane_arch():
    m = Mesh("SM_Candy_Cane_Arch", ["Base", "Stripe"], seed=12)
    half, h, rise = 1.42, 2.45, 0.95     # shafts at y = +-half, a squashed half-circle over the top
    pts = [(0, -half, h * i / 10) for i in range(11)]
    for i in range(1, 14):
        a = math.pi * i / 14
        pts.append((0, -half * math.cos(a), h + rise * math.sin(a)))
    pts += [(0, half, h * (10 - i) / 10) for i in range(11)]
    cane(m, pts, CANE_R, "Stripe", "Base", taper_end=1.0)
    cols = [ring_pts(CANE_R * 0.9, 0.0, 8, cy=s * half) + ring_pts(CANE_R * 0.9, h, 8, cy=s * half) for s in (-1, 1)]
    rc = CANE_R * 0.85
    for seg in range(3):                      # the bend over the top, in three convex pieces
        pts = []
        for i in range(5):
            a = math.pi * (seg + i / 4) / 3
            cy, cz = -half * math.cos(a), h + rise * math.sin(a)
            ny, nz = rise * math.cos(a), half * math.sin(a)   # outward normal of the squashed half-circle
            ln = math.hypot(ny, nz)
            ny, nz = -ny / ln, nz / ln
            for sx in (-rc, rc):
                for sr in (-rc, rc):
                    pts.append((sx, cy + ny * sr, cz + nz * sr))
        cols.append(pts)
    return [m.finish()] + collision_hulls("SM_Candy_Cane_Arch", cols)


# ---- lollipop ------------------------------------------------------------------------------------------------------
def build_lollipop():
    m = Mesh("SM_Candy_Lollipop_Tree", ["Swirl", "SwirlB", "Stick"], seed=21)
    zc, R, th = LOLLY_Z, LOLLY_R, 0.16
    # stick: plain round dowel
    lathe(m, [(0.09, 0.0), (0.085, zc - 0.1)], 6, "Stick", jit=0.0)
    # disc: thick puck facing +X (axis along X), chamfered rim
    xf = frame_xf((0, 0, zc), (1, 0, 0), (0, 0, 1))
    n = 20
    lathe(m, [(R * 0.86, -th), (R, -th * 0.45), (R, th * 0.45), (R * 0.86, th)], n, "SwirlB", xf=xf, rot=9)
    # raised spiral ridge on each face (diamond section), the coloured swirl
    for side in (1, -1):
        pts, radii = [], []
        turns, steps = 2.6, 16
        N = int(turns * steps)
        for i in range(N + 1):
            t = i / N
            a = side * 2 * math.pi * turns * t
            rr = 0.08 + (R * 0.7 - 0.08) * t
            pts.append((side * (th * 0.92), rr * math.cos(a), zc + rr * math.sin(a)))
            radii.append(0.08 + 0.045 * t)
        sweep(m, pts, radii, 4, lambda i, k: "Swirl", cap_slot="Swirl")
    col = ring_pts(0.08, 0.0, 6) + ring_pts(0.08, zc - 0.2, 6)
    return [m.finish()] + collision_hulls("SM_Candy_Lollipop_Tree", [col])


# ---- gumdrops ------------------------------------------------------------------------------------------------------
def build_gumdrop_a():
    m = Mesh("SM_Candy_Gumdrop_A", ["Body", "Sugar"], seed=31)
    gumdrop(m, lambda p: Vector(p), 0.3, 0.5, 9, "Body", "Sugar", sugar=10)
    col = ring_pts(0.28, 0.0, 8) + ring_pts(0.24, 0.3, 8) + [(0, 0, 0.47)]
    return [m.finish()] + collision_hulls("SM_Candy_Gumdrop_A", [col])


def build_gumdrop_b():
    m = Mesh("SM_Candy_Gumdrop_B", ["Body", "Sugar"], seed=37)
    gumdrop(m, lambda p: Vector(p), 0.22, 0.55, 8, "Body", "Sugar", sugar=8)
    col = ring_pts(0.2, 0.0, 8) + ring_pts(0.17, 0.33, 8) + [(0, 0, 0.52)]
    return [m.finish()] + collision_hulls("SM_Candy_Gumdrop_B", [col])


# ---- cupcake -------------------------------------------------------------------------------------------------------
def build_cupcake():
    m = Mesh("SM_Candy_Cupcake_Giant", ["Case", "Frosting", "Cherry", "SprinkleA", "SprinkleB"], seed=41)
    rnd = m.rnd
    n = 24
    top = CUP_TOP
    # pleated paper case
    lathe(m, [(0.86, 0.0), (1.02, 0.95), (1.05, 1.02)], n, "Case",
          rmod=lambda k, j: 1.0 if k % 2 == 0 else 0.93)
    # frosting: scalloped puffy rim over the case, flat walkable top
    lobes = 8

    def scallop(k, j):
        return 1.0 + 0.09 * math.cos(2 * math.pi * lobes * k / n) * (1 if j in (1, 2, 3) else 0.3)
    lathe(m, [(0.98, 0.92), (1.14, 1.08), (1.2, 1.26), (1.12, 1.45), (0.98, top - 0.03), (0.86, top)], n, "Frosting",
          rmod=scallop)
    # piped kisses round the edge of the top
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        cx, cy = 0.84 * math.cos(a), 0.84 * math.sin(a)
        xf = (lambda cx, cy: (lambda p: Vector((p[0] + cx, p[1] + cy, p[2] + top - 0.02))))(cx, cy)
        lathe(m, [(0.11, 0.0), (0.1, 0.07), (0.05, 0.13), (0.0, 0.19)], 6, "Frosting", xf=xf, rot=rnd.uniform(0, 60),
              twist=25)
    # swirl dollop with a cherry, off-centre
    sx, sy = -0.3, 0.22
    xf = lambda p: Vector((p[0] + sx, p[1] + sy, p[2] + top - 0.02))
    lathe(m, [(0.42, 0.0), (0.44, 0.1), (0.34, 0.2), (0.3, 0.27), (0.18, 0.36), (0.12, 0.42)], 8, "Frosting", xf=xf,
          twist=22, rmod=lambda k, j: 1.0 if k % 2 == 0 else 0.9)
    cz = top + 0.55
    hull(m, blob(rnd, (sx, sy, cz), (0.19, 0.19, 0.17), n=16, rough=0.05), "Cherry")
    limb_pts = [(sx, sy, cz + 0.12), (sx + 0.06, sy - 0.03, cz + 0.3), (sx + 0.17, sy - 0.08, cz + 0.4)]
    sweep(m, limb_pts, [0.025, 0.022, 0.018], 4, lambda i, k: "Cherry")
    # sprinkles laid flat on the top
    placed = []
    while len(placed) < 18:
        r = 0.7 * math.sqrt(rnd.random())
        a = rnd.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if (x - sx) ** 2 + (y - sy) ** 2 < 0.5 ** 2 or any((x - px) ** 2 + (y - py) ** 2 < 0.16 ** 2 for px, py in placed):
            continue
        placed.append((x, y))
        d = rnd.uniform(0, math.pi)
        obox(m, (x, y, top + 0.02), (math.cos(d), math.sin(d), 0), (-math.sin(d), math.cos(d), 0), (0.17, 0.05, 0.05),
             "SprinkleA" if len(placed) % 2 else "SprinkleB")
    case = ring_pts(0.84, 0.01, 12) + ring_pts(1.0, 1.0, 12)
    frost = ring_pts(1.1, 1.05, 12) + ring_pts(1.12, 1.3, 12) + ring_pts(0.92, top - 0.01, 12)
    swirl = ring_pts(0.4, top, 8, sx, sy) + [(sx, sy, cz + 0.15)]
    return [m.finish()] + collision_hulls("SM_Candy_Cupcake_Giant", [case, frost, swirl])


# ---- donut ---------------------------------------------------------------------------------------------------------
def torus_pt(R, r, a, b, zc, rz=1.0):
    return Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), zc + r * rz * math.sin(b)))


def build_donut():
    m = Mesh("SM_Candy_Donut_Ring", ["Dough", "Icing", "SprinkleA", "SprinkleB", "SprinkleC"], seed=51)
    rnd = m.rnd
    R, r = DONUT_R, DONUT_r
    zc = r
    N, n = 16, 8
    # dough body: torus with faceted minor ring
    loops = []
    for i in range(N):
        a = 2 * math.pi * i / N
        loops.append([m.bm.verts.new(torus_pt(R, r * rnd.uniform(0.95, 1.0), a, 2 * math.pi * j / n, zc))
                      for j in range(n)])
    for i in range(N):
        A, B = loops[i], loops[(i + 1) % N]
        for j in range(n):
            j2 = (j + 1) % n
            m.face((A[j], A[j2], B[j2], B[j]), "Dough")
    # icing shell over the top half, with a drippy outer edge
    NI = N
    lo_out = [rnd.uniform(-0.12, 0.0) for _ in range(NI)]
    for i in (1, 5, 8, 12, 14):
        lo_out[i] = rnd.uniform(-0.75, -0.55)               # a few chunky drips
    shell_b = [None]
    outer_rows, inner_rows = [], []
    m_ = 7
    for i in range(NI):
        a = 2 * math.pi * i / NI
        b0 = lo_out[i]                     # outer side, angle below the equator
        b1 = math.pi + 0.35                # inner side (hole), a little below equator
        row_o, row_i = [], []
        for j in range(m_ + 1):
            b = b0 + (b1 - b0) * j / m_
            row_o.append(m.bm.verts.new(torus_pt(R, r * 1.08, a, b, zc)))
            row_i.append(m.bm.verts.new(torus_pt(R, r * 0.97, a, b, zc)))
        outer_rows.append(row_o)
        inner_rows.append(row_i)
    for i in range(NI):
        i2 = (i + 1) % NI
        O, O2, I, I2 = outer_rows[i], outer_rows[i2], inner_rows[i], inner_rows[i2]
        for j in range(m_):
            m.face((O[j], O[j + 1], O2[j + 1], O2[j]), "Icing")
            m.face((I[j], I2[j], I2[j + 1], I[j + 1]), "Icing")
        m.face((O[0], O2[0], I2[0], I[0]), "Icing")          # close the edges of the shell
        m.face((O[-1], I[-1], I2[-1], O2[-1]), "Icing")
    # sprinkles on the icing top
    for s in range(22):
        a = 2 * math.pi * (s + rnd.uniform(-0.3, 0.3)) / 22
        b = rnd.uniform(0.5, 2.4)
        p = torus_pt(R, r * 1.1, a, b, zc)
        nrm = (p - Vector((R * math.cos(a), R * math.sin(a), zc))).normalized()
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        d = (d - nrm * d.dot(nrm)).normalized()
        obox(m, p, d, nrm.cross(d), (0.22, 0.065, 0.06), ("SprinkleA", "SprinkleB", "SprinkleC")[s % 3])
    hulls = []
    for i in range(8):
        pts = []
        for a_ in (2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8):
            for j in range(8):
                pts.append(tuple(torus_pt(R, r * 0.95, a_, 2 * math.pi * j / 8, zc)))
        hulls.append(pts)
    return [m.finish()] + collision_hulls("SM_Candy_Donut_Ring", hulls)


# ---- chocolate bar wall --------------------------------------------------------------------------------------------
def build_chocbar():
    m = Mesh("SM_Candy_ChocBar_Wall", ["Choc", "Wrapper", "Foil"], seed=61)
    rnd = m.rnd
    L, T, H = 4.0, 0.3, 1.2
    chamfer_box(m, (0, 0, H / 2), (L - 0.02, T, H), 0.05, "Choc")
    # pillowed squares on both faces: 4 x 2 grid of frustums
    cols, rows = 4, 2
    cw, rh = L / cols, (H - 0.1) / rows
    for side in (1, -1):
        for c in range(cols):
            for r_ in range(rows):
                x0 = -L / 2 + c * cw + 0.07
                x1 = x0 + cw - 0.14
                z0 = 0.05 + r_ * rh + 0.06
                z1 = z0 + rh - 0.12
                y0 = side * T / 2 * 0.98
                y1 = side * (T / 2 + 0.11)
                i = 0.09
                pts = [(x0, y0, z0), (x1, y0, z0), (x0, y0, z1), (x1, y0, z1),
                       (x0 + i, y1, z0 + i), (x1 - i, y1, z0 + i), (x0 + i, y1, z1 - i), (x1 - i, y1, z1 - i)]
                hull(m, pts, "Choc")
    # wrapper sleeve over the +X end (torn top edge), foil peeking out of it
    wx0, wx1 = 0.95, L / 2 + 0.03
    wy = T / 2 + 0.15

    def torn(x):
        return 0.0
    foil_x0 = wx0 - 0.32
    # foil: a thin crumpled band just proud of the chocolate, longer than the wrapper
    hull(m, [(foil_x0, -wy + 0.03, 0.02), (wx0 + 0.1, -wy + 0.03, 0.02), (foil_x0 + 0.05, -wy + 0.03, H - 0.02),
             (wx0 + 0.1, -wy + 0.03, H + 0.02), (foil_x0, wy - 0.03, 0.02), (wx0 + 0.1, wy - 0.03, 0.02),
             (foil_x0 - 0.04, wy - 0.03, H - 0.06), (wx0 + 0.1, wy - 0.03, H + 0.02)], "Foil")
    # wrapper: ring around the bar with a jagged left edge
    segs = 6
    outline = []
    for k in range(segs + 1):                            # front face (y-) top to bottom along the torn edge
        z = H + 0.05 - (H + 0.05) * k / segs
        outline.append(z)
    xs = [wx0 + (0.0 if k % 2 == 0 else 0.12) + rnd.uniform(-0.03, 0.03) for k in range(segs + 1)]
    # build the sleeve as a box-like hull per vertical strip so the torn edge shows
    for k in range(segs):
        za, zb = outline[k], outline[k + 1]
        xa, xb = xs[k], xs[k + 1]
        hull(m, [(xa, -wy, za), (xb, -wy, zb), (wx1, -wy, za), (wx1, -wy, zb),
                 (xa, wy, za), (xb, wy, zb), (wx1, wy, za), (wx1, wy, zb)], "Wrapper")
    return [m.finish(), collision_box("SM_Candy_ChocBar_Wall", (L - 0.04, 2 * (T / 2 + 0.1), H - 0.02), (0, 0, H / 2))]


# ---- ice cream cone ------------------------------------------------------------------------------------------------
def build_icecream():
    m = Mesh("SM_Candy_IceCream_Cone", ["Cone", "ScoopA", "ScoopB", "ScoopC", "Drip"], seed=71)
    rnd = m.rnd
    n = 10
    ch = 1.45                       # cone height
    # waffle cone: checker of pushed-in points gives diamond facets
    levels = 5
    prof = [(0.06 + (0.5 - 0.06) * j / levels, ch * j / levels) for j in range(levels + 1)]
    lathe(m, prof, n, "Cone", twist=18, rmod=lambda k, j: 1.0 if (k + j) % 2 == 0 else 0.9)
    lathe(m, [(0.52, ch - 0.02), (0.6, ch + 0.04), (0.6, ch + 0.14), (0.5, ch + 0.17)], n, "Cone", twist=0)
    # scoops: fat balls with a ruffled skirt
    z = ch + 0.12
    for slot, r, h in (("ScoopA", 0.64, 0.66), ("ScoopB", 0.56, 0.58), ("ScoopC", 0.47, 0.5)):
        prof = [(r * 0.85, z), (r * 1.05, z + h * 0.12), (r, z + h * 0.42), (r * 0.78, z + h * 0.72),
                (r * 0.38, z + h * 0.94), (0.0, z + h)]
        lathe(m, prof, 11, slot, rot=rnd.uniform(0, 30), jit=0.03,
              rmod=lambda k, j: (1.0 + 0.07 * (k % 2)) if j <= 1 else 1.0)
        z += h * 0.78
    top = z + 0.5 * 0.22
    # drips from the bottom (pink) scoop down over the cone rim
    def cone_r(zz):
        return 0.06 + 0.44 * zz / ch
    for i in range(5):
        a = 2 * math.pi * i / 5 + rnd.uniform(-0.3, 0.3)
        L = rnd.uniform(0.2, 0.45)
        ca, sa = math.cos(a), math.sin(a)
        path = [(0.58, ch + 0.28), (0.63, ch + 0.12), (cone_r(ch - L * 0.4) + 0.06, ch - L * 0.4),
                (cone_r(ch - L) + 0.04, ch - L)]
        sweep(m, [(r_ * ca, r_ * sa, z_) for r_, z_ in path], [0.1, 0.1, 0.08, 0.055], 5, lambda i_, k: "Drip")
    # melted puddle round the tip: plants the cone so it doesn't look like it balances on a point
    lathe(m, [(0.62, 0.0), (0.66, 0.05), (0.5, 0.1), (0.2, 0.13), (0.0, 0.14)], 9, "Drip", rot=rnd.uniform(0, 40),
          rmod=lambda k, j: 1.0 + (0.16 if k % 3 == 0 else 0.0) * (j < 2))
    for i in range(3):              # a few splashed blobs out from the puddle
        a = 2 * math.pi * (i + rnd.uniform(0.1, 0.4)) / 3
        c = (0.7 * math.cos(a), 0.7 * math.sin(a), 0.0)
        hull(m, blob(rnd, c, (0.2, 0.16, 0.08), n=9, rough=0.05, zmin=0.0), "Drip")
    cone = [(0, 0, 0.02)] + ring_pts(0.55, ch + 0.15, 10)
    scoops = ring_pts(0.6, ch + 0.2, 10) + ring_pts(0.6, ch + 0.6, 10) + ring_pts(0.42, ch + 1.2, 8) + [(0, 0, 2.95)]
    return [m.finish()] + collision_hulls("SM_Candy_IceCream_Cone", [cone, scoops])


# ---- biscuit path --------------------------------------------------------------------------------------------------
def build_path():
    m = Mesh("SM_Candy_Path_Straight", ["Biscuit", "Kerb"], seed=81)
    rnd = m.rnd
    L, W = PATH_L, PATH_W
    kerb_w = 0.22
    # icing grout bed
    chamfer_box(m, (0, 0, -0.1), (L, W - 2 * kerb_w + 0.1, 0.1), 0.02, "Kerb")
    # biscuit tiles 4 x 2 with docking pricks
    inner = W - 2 * kerb_w
    tx, ty = L / 4, inner / 2
    for i in range(4):
        for j in range(2):
            cx = -L / 2 + tx * (i + 0.5)
            cy = -inner / 2 + ty * (j + 0.5)
            hz = rnd.uniform(-0.006, 0.0)
            chamfer_box(m, (cx, cy, -0.065 + hz), (tx - 0.05, ty - 0.05, 0.13), 0.035, "Biscuit", jitter=0.006)
            for px, py in ((-0.22, -0.18), (0.22, -0.18), (0.0, 0.0), (-0.22, 0.18), (0.22, 0.18)):
                q = (cx + px * tx / 1.0 * 0.8, cy + py * ty / 0.78 * 0.8)
                hull(m, [(q[0] - 0.03, q[1] - 0.03, 0.002), (q[0] + 0.03, q[1] - 0.03, 0.002),
                         (q[0] - 0.03, q[1] + 0.03, 0.002), (q[0] + 0.03, q[1] + 0.03, 0.002),
                         (q[0], q[1], -0.02)], "Kerb")
    # piped kerbs: a slab plus a row of star kisses on each side
    for s in (-1, 1):
        y = s * (W / 2 - kerb_w / 2)
        chamfer_box(m, (0, y, -0.075), (L, kerb_w, 0.15), 0.03, "Kerb")
        k = 10
        for i in range(k):
            x = -L / 2 + L * (i + 0.5) / k
            xf = (lambda x, y: (lambda p: Vector((p[0] + x, p[1] + y, p[2]))))(x, y)
            lathe(m, [(0.13, -0.01), (0.12, 0.05), (0.06, 0.1), (0.0, 0.13)], 6, "Kerb", xf=xf,
                  rot=rnd.uniform(0, 60), twist=30, rmod=lambda kk, j: 1.0 if kk % 2 == 0 else 0.8)
    return [m.finish(), collision_box("SM_Candy_Path_Straight", (L, W - 0.02, 0.15), (0, 0, -0.075))]


# ---- marshmallow ---------------------------------------------------------------------------------------------------
def build_marshmallow():
    m = Mesh("SM_Candy_Marshmallow_Step", ["Body", "Stripe"], seed=91)
    n = 12
    # pillowy barrel: soft rounded shoulders, flat top and bottom so they stack; three broad twisted pink bands
    prof = [(0.3, 0.0), (0.37, 0.03), (0.405, 0.1), (0.415, 0.2), (0.405, 0.3), (0.37, 0.37), (0.3, 0.4)]
    lathe(m, prof, n, "Body", twist=18, slot_fn=lambda j, k: "Stripe" if k % 4 in (0, 1) and 0 < j < 5 else "Body")
    col = ring_pts(0.3, 0.0, 10) + ring_pts(0.4, 0.2, 10) + ring_pts(0.3, 0.4, 10)
    return [m.finish()] + collision_hulls("SM_Candy_Marshmallow_Step", [col])


# ---- licorice fence ------------------------------------------------------------------------------------------------
STAR6 = [1.0 if k % 2 == 0 else 0.62 for k in range(10)]


def build_fence():
    m = Mesh("SM_Candy_Licorice_Fence", ["Licorice", "Accent"], seed=101)
    H = 0.9
    for y in (-1.0, 1.0):
        pts = [(0, y, H * i / 7) for i in range(8)]
        sweep(m, pts, [0.085] * 8, 10, lambda i, k: "Licorice", twist=14, profile=STAR6)
        xf = (lambda y: (lambda p: Vector((p[0], p[1] + y, p[2] + H - 0.01))))(y)
        lathe(m, [(0.1, 0.0), (0.11, 0.04), (0.06, 0.09), (0.0, 0.1)], 8, "Licorice", xf=xf)
    for z in (0.32, 0.66):
        pts = [(0, -1.0 + 2.0 * i / 10, z) for i in range(11)]
        sweep(m, pts, [0.09] * 11, 10, lambda i, k: "Accent", twist=24, profile=STAR6)
    return [m.finish(), collision_box("SM_Candy_Licorice_Fence", (0.16, 2.1, H), (0, 0, H / 2))]


# ---- jelly bush ----------------------------------------------------------------------------------------------------
def bean(m, c, d, up, L, r, slot):
    d = Vector(d).normalized()
    up = Vector(up)
    side = (up - d * up.dot(d)).normalized()
    c = Vector(c)
    ts = (-0.5, -0.3, 0.0, 0.3, 0.5)                  # a kidney: the ends curl a little toward `side`
    pts = [c + d * L * t + side * r * 0.45 * (4 * t * t) for t in ts]
    sweep(m, pts, [r * 0.5, r * 0.92, r, r * 0.92, r * 0.5], 5, lambda i, k: slot)


def build_jellybush():
    m = Mesh("SM_Candy_JellyBush", ["BeanA", "BeanB", "BeanC", "BeanD"], seed=111)
    rnd = m.rnd
    slots = ["BeanA", "BeanB", "BeanC", "BeanD"]
    rx, ry, rz = 0.5, 0.4, 0.5
    count = 0
    ga = math.pi * (3 - math.sqrt(5))
    N = 24
    for i in range(N):
        t = (i + 0.5) / N
        z = 1 - t          # upper hemisphere
        rr = math.sqrt(max(0.0, 1 - z * z))
        a = ga * i
        p = Vector((rx * rr * math.cos(a), ry * rr * math.sin(a), max(0.095, rz * z * 0.95 + 0.04)))
        nrm = Vector((p.x / rx ** 2, p.y / ry ** 2, (p.z) / rz ** 2)).normalized()
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3)))
        d = (d - nrm * d.dot(nrm)).normalized()
        bean(m, p, d, nrm, rnd.uniform(0.27, 0.33), rnd.uniform(0.085, 0.1), slots[i % 4])
        count += 1
    # filler core so no gaps show through
    hull(m, blob(rnd, (0, 0, 0.18), (0.4, 0.32, 0.3), n=12, rough=0.1, zmin=0.0), "BeanD")
    return [m.finish()]


# ---- swirl hill ----------------------------------------------------------------------------------------------------
def build_swirlhill():
    m = Mesh("SM_Candy_SwirlHill", ["Swirl", "SwirlB"], seed=121)
    rnd = m.rnd
    T = HILL_TERRACE
    # terrace: a low wavy disc with a drip-scalloped edge
    n = 24
    lathe(m, [(3.9, 0.0), (4.0, T * 0.55), (3.82, T), (3.2, T)], n, "SwirlB",
          rmod=lambda k, j: 1.0 + (0.035 * math.cos(2 * math.pi * 8 * k / n) if j < 2 else 0.0))
    # the soft-serve coil: a fat tube spiralling up and in, each turn resting on the one below
    turns, per = 3.5, 15
    N = int(turns * per)
    pts, radii = [], []
    z = T
    for i in range(N + 1):
        t = i / N
        a = 2 * math.pi * turns * t
        R = 2.7 * (1 - t) + 0.15 * t
        tr = (0.95 * (1 - t) + 0.3 * t) * min(1.0, 0.3 + 0.7 * i / 6)     # piped tail thin at the start
        if i:
            z += 2 * tr * 0.97 / per
        pts.append((R * math.cos(a), R * math.sin(a), z + tr * 0.85))
        radii.append(tr)
    # tip: rises to a soft point over the middle
    ex, ey, ez = pts[-1]
    pts += [(ex * 0.4, ey * 0.4, ez + 0.28), (ex * 0.05, ey * 0.05, ez + 0.55), (0.0, 0.0, ez + 0.78)]
    radii += [0.24, 0.13, 0.02]
    sweep(m, pts, radii, 8, lambda i, k: "SwirlB" if k in (1, 2) else "Swirl", twist=0)
    # inner core cone fills between the coils
    lathe(m, [(2.85, T - 0.02), (3.0, T + 0.4), (2.6, T + 0.95), (0.3, ez), (0.0, ez + 0.1)], 12, "Swirl")
    top = ez + 0.75
    terrace = ring_pts(3.95, 0.0, 12) + ring_pts(3.75, T - 0.01, 12)
    swirl = ring_pts(3.3, T, 12) + ring_pts(1.6, T + (top - T) * 0.5, 10) + [(0, 0, top - 0.1)]
    return [m.finish()] + collision_hulls("SM_Candy_SwirlHill", [terrace, swirl])


# ---- bonbon --------------------------------------------------------------------------------------------------------
def build_bonbon():
    m = Mesh("SM_Candy_Bonbon", ["Wrapper", "Stripe"], seed=131)
    xf = frame_xf((0, 0, 0), (1, 0, 0), (0, 0, 1))
    n = 10
    body = [(0.05, -0.2), (0.13, -0.16), (0.175, -0.07), (0.175, 0.07), (0.13, 0.16), (0.05, 0.2)]
    lathe(m, body, n, "Wrapper", xf=xf, slot_fn=lambda j, k: "Stripe" if j in (1, 3) else "Wrapper")
    # twisted ends: neck to a pleated fan
    for s in (1, -1):
        prof = [(0.05, 0.19), (0.04, 0.24), (0.1, 0.32), (0.17, 0.39), (0.12, 0.41)]
        prof = [(r, s * z) for r, z in prof]
        if s < 0:
            prof = prof[::-1]
        lathe(m, prof, n, "Wrapper", xf=xf, twist=s * 20,
              rmod=lambda k, j: 1.0 if (k % 2 == 0 or j in (0, 1)) else 0.7)
    return [m.finish()]


# ---- gingerbread house ---------------------------------------------------------------------------------------------
def build_house():
    m = Mesh("SM_Candy_Gingerbread_House", ["Gingerbread", "Icing", "CandyRed", "CandyGreen", "Window", "Door"],
             seed=141)
    rnd = m.rnd
    hx, hy, hw = HOUSE_D / 2, HOUSE_W / 2, HOUSE_WALL
    ridge = hw + hy * HOUSE_PITCH
    # walls: a pentagon prism along X (gables on +X and -X), slightly irregular
    prof = [(-hy, 0.0), (hy, 0.0), (hy, hw), (0.0, ridge), (-hy, hw)]
    pts = []
    for x in (-hx, hx):
        for y, z in prof:
            pts.append((x + rnd.uniform(-0.03, 0.03), y * (1 - 0.02 * z / ridge) + rnd.uniform(-0.03, 0.03), z))
    hull(m, pts, "Gingerbread")
    # base icing skirt
    chamfer_box(m, (0, 0, 0.07), (2 * hx + 0.12, 2 * hy + 0.12, 0.14), 0.05, "Icing")
    # roof: two thick gingerbread slabs with an icing cover and drips at the eaves
    ang = math.atan(HOUSE_PITCH)
    slope_len = math.hypot(hy, hy * HOUSE_PITCH)
    over = 0.42
    L = slope_len + over
    th = 0.2
    rx = hx + 0.3
    for s in (1, -1):
        dn = Vector((0, s * math.cos(ang), -math.sin(ang)))          # down the slope
        nr = Vector((0, s * math.sin(ang), math.cos(ang)))           # roof normal
        top = Vector((0, 0, ridge))
        c = top + dn * (L / 2 - 0.05) + nr * th / 2
        obox(m, c, (1, 0, 0), dn, (2 * rx, L, th), "Gingerbread")
        # icing cover layer
        ic = top + dn * (L / 2 - 0.12) + nr * (th + 0.035)
        obox(m, ic, (1, 0, 0), dn, (2 * rx + 0.08, L - 0.1, 0.07), "Icing")
        # icing drips hanging over the front edge of the eave
        edge = top + dn * (L - 0.06)
        k = 9
        for i in range(k):
            x = -rx + (2 * rx) * (i + 0.5) / k + rnd.uniform(-0.05, 0.05)
            dl = rnd.uniform(0.22, 0.34) if i % 2 == 0 else rnd.uniform(0.1, 0.16)
            w = (2 * rx) / k * 0.42
            e = edge + Vector((x, 0, 0))
            hull(m, [e + nr * (th + 0.07) + Vector((-w, 0, 0)), e + nr * (th + 0.07) + Vector((w, 0, 0)),
                     e - dn * 0.2 + nr * (th + 0.07) + Vector((-w, 0, 0)),
                     e - dn * 0.2 + nr * (th + 0.07) + Vector((w, 0, 0)),
                     e + dn * 0.05 + nr * (th * 0.5) + Vector((-w * 0.9, 0, 0)),
                     e + dn * 0.05 + nr * (th * 0.5) + Vector((w * 0.9, 0, 0)),
                     e + dn * 0.05 + Vector((0, 0, -dl))], "Icing")
        # gumdrop studs in two rows
        for row, tt in enumerate((0.33, 0.68)):
            for i in range(4):
                x = -rx + 0.45 + (2 * rx - 0.9) * (i + 0.5 * (row % 2)) / 3.5
                p = top + dn * (L * tt) + nr * (th + 0.07) + Vector((x, 0, 0))
                gumdrop(m, frame_xf(p, nr, (1, 0, 0)), 0.16, 0.2, 6,
                        "CandyRed" if (i + row) % 2 == 0 else "CandyGreen")
    # ridge bead
    sweep(m, [(-rx - 0.05, 0, ridge + th + 0.03), (rx + 0.05, 0, ridge + th + 0.03)], [0.1, 0.1], 6,
          lambda i, k: "Icing")
    # piped icing beads up the four wall corners
    for x in (-hx, hx):
        for y in (-hy, hy):
            sweep(m, [(x, y, 0.12), (x, y, hw - 0.05)], [0.07, 0.07], 5, lambda i, k: "Icing")
    # piped beads on the gable ends: across at the eave line and up both rakes under the roof
    for x in (-hx - 0.02, hx + 0.02):
        sweep(m, [(x, -hy, hw), (x, hy, hw)], [0.06, 0.06], 5, lambda i, k: "Icing")
        for s in (1, -1):
            sweep(m, [(x, s * hy, hw + 0.02), (x, 0.0, ridge - 0.06)], [0.065, 0.065], 5, lambda i, k: "Icing")
    # chimney
    cx, cy = -0.6, -0.75
    zb = ridge - abs(cy) * HOUSE_PITCH
    chamfer_box(m, (cx, cy, zb + 0.55), (0.45, 0.45, 1.2), 0.04, "Gingerbread")
    chamfer_box(m, (cx, cy, zb + 1.18), (0.56, 0.56, 0.12), 0.04, "Icing")
    # door on the +X gable: icing arch frame, dark door
    fx = hx

    def arch(w, hgt, n=6):
        pts = [(-w / 2, 0.0), (w / 2, 0.0)]
        for i in range(n + 1):
            a = math.pi * i / n
            pts.append((w / 2 * math.cos(a), hgt - w / 2 + w / 2 * math.sin(a)))
        return pts[:2] + pts[2:]
    for w, hgt, x0, x1, slot in ((1.18, 1.72, -0.02, 0.06, "Icing"), (0.92, 1.55, -0.02, 0.1, "Door")):
        o = arch(w, hgt)
        ring = [(fx + x0, y, z) for y, z in o]
        ring2 = [(fx + x1, y, z) for y, z in o]
        a_ = add_ring(m, ring)
        b_ = add_ring(m, ring2)
        bridge(m, a_, b_, slot)
        m.face(a_[::-1], slot)
        m.face(b_, slot)
    hull(m, [(fx + 0.1, 0.28, 0.75), (fx + 0.18, 0.28, 0.8), (fx + 0.1, 0.33, 0.8), (fx + 0.1, 0.23, 0.8),
             (fx + 0.1, 0.28, 0.85)], "Icing")       # knob
    # candy-cane door posts
    for s in (1, -1):
        y = s * 0.78
        pts = cane_path(1.65, 0.14, (0, s), (fx + 0.12, y), down=0.12, step=0.2)
        cane(m, pts, 0.075, "CandyRed", "Icing", sides=6, twist=40)
    # windows: lit panes with icing frames and cross bars
    def window(c, nrm, w, h):
        nrm = Vector(nrm)
        side = Vector((0, 0, 1)).cross(nrm).normalized()
        c = Vector(c)
        obox(m, c + nrm * 0.02, side, (0, 0, 1), (w, h, 0.06), "Window")
        t = 0.09
        for dx, dz, sw, sh in ((0, h / 2, w + t, t), (0, -h / 2, w + t * 2.2, t * 1.3), (-w / 2, 0, t, h + t),
                               (w / 2, 0, t, h + t), (0, 0, w, t * 0.6), (0, 0, t * 0.6, h)):
            obox(m, c + side * dx + Vector((0, 0, dz)) + nrm * 0.06, side, (0, 0, 1), (sw, sh, 0.08), "Icing")
    for s in (1, -1):
        window((0.25, s * hy, 1.2), (0, s, 0), 0.75, 0.7)
    window((-hx, 0.0, 1.25), (-1, 0, 0), 0.75, 0.7)
    window((hx, 0.0, 2.65), (1, 0, 0), 0.45, 0.45)
    walls = [(x, y, z) for x in (-hx + 0.04, hx - 0.04) for y in (-hy + 0.04, hy - 0.04) for z in (0.0, hw)]
    roof = []
    for x in (-rx + 0.05, rx - 0.05):
        roof += [(x, 0, ridge + th), (x, -hy - over * 0.8, hw - over * 0.8 * HOUSE_PITCH + 0.05),
                 (x, hy + over * 0.8, hw - over * 0.8 * HOUSE_PITCH + 0.05), (x, -hy, hw), (x, hy, hw)]
    return [m.finish()] + collision_hulls("SM_Candy_Gingerbread_House", [walls, roof])


# ---- register ------------------------------------------------------------------------------------------------------
W_, R_ = mi("PropWhite"), mi("PropRed")
EXTRA = mi
ASSETS = [
    Asset("SM_Candy_Cane_Tall", build_cane_tall, {"Base": W_, "Stripe": R_}),
    Asset("SM_Candy_Cane_Arch", build_cane_arch, {"Base": W_, "Stripe": R_}),
    Asset("SM_Candy_Lollipop_Tree", build_lollipop, {"Swirl": mi("PropPink"), "SwirlB": W_, "Stick": W_}),
    Asset("SM_Candy_Gumdrop_A", build_gumdrop_a, {"Body": mi("PropGreen"), "Sugar": W_}),
    Asset("SM_Candy_Gumdrop_B", build_gumdrop_b, {"Body": mi("PropOrange"), "Sugar": W_}),
    Asset("SM_Candy_Cupcake_Giant", build_cupcake, {"Case": mi("PropPink"), "Frosting": W_, "Cherry": R_,
                                                     "SprinkleA": mi("PropYellow"), "SprinkleB": mi("PropBlue")}),
    Asset("SM_Candy_Donut_Ring", build_donut, {"Dough": EXTRA("PropSweetsDough"), "Icing": mi("PropPink"),
                                               "SprinkleA": mi("PropYellow"), "SprinkleB": mi("PropBlue"),
                                               "SprinkleC": W_}),
    Asset("SM_Candy_ChocBar_Wall", build_chocbar, {"Choc": mi("PropWoodDark"), "Wrapper": R_, "Foil": mi("PropMetal")}),
    Asset("SM_Candy_IceCream_Cone", build_icecream, {"Cone": EXTRA("PropSweetsDough"), "ScoopA": mi("PropPink"), "ScoopB": W_,
                                                     "ScoopC": mi("PropWoodMid"), "Drip": mi("PropPink")}),
    Asset("SM_Candy_Path_Straight", build_path, {"Biscuit": mi("PropSand"), "Kerb": W_}),
    Asset("SM_Candy_Marshmallow_Step", build_marshmallow, {"Body": W_, "Stripe": mi("PropPink")}),
    Asset("SM_Candy_Licorice_Fence", build_fence, {"Licorice": mi("PropBlack"), "Accent": R_}),
    Asset("SM_Candy_JellyBush", build_jellybush, {"BeanA": mi("PropGreen"), "BeanB": R_, "BeanC": mi("PropYellow"),
                                                  "BeanD": mi("PropPurple")}),
    Asset("SM_Candy_SwirlHill", build_swirlhill, {"Swirl": mi("PropPink"), "SwirlB": W_}),
    Asset("SM_Candy_Bonbon", build_bonbon, {"Wrapper": mi("PropPurple"), "Stripe": mi("PropYellow")}),
    Asset("SM_Candy_Gingerbread_House", build_house, {"Gingerbread": mi("PropWoodLight"), "Icing": W_,
                                                      "CandyRed": R_, "CandyGreen": mi("PropGreen"),
                                                      "Window": mi("PropWindowLit"), "Door": mi("PropWoodDark")}),
]

NO_COLLISION = ["SM_Candy_JellyBush", "SM_Candy_Bonbon"]
