"""Railway goods yard for Shunt! (25 December 2026). docs/minigames/shunt.md has the rules and sizes.

Metres here, X along the track, z = 0 on the yard floor and at the rail tops. Y flips on the way into Unreal, so anything said
below about Y is Unreal's side. Placement: Tools/shunt_layout.py. Import: Tools/shunt_import.py.

Played on (simple UCX hulls, never the visual mesh; the drawn surface dips at most 3 cm under the hull, never above it):
  * SM_Rail_Ground       50 x 40 x 1 yard slab, a 5 m ballast bed sunk 7 cm along y 0. One box, top at 0. Origin: centre of the top.
  * SM_Rail_GroundLarge  50 x 52, two beds at y -6 and +6. One box.
  * SM_Rail_BankLong     the bank that is played on: 48 m long, up 2.7 m over 10 m toward +Y, 3 m of flat crest. ONE hull, so there
                         is no join anywhere for a ball to catch. Origin: middle of the toe. Turn 180 for the other side.
  * SM_Rail_Bank         4 m of the same bank, one hull. For the gallery and other lengths; not used on the map.
  * SM_Rail_BankEnd      quarter cone, 10 m, 15 degrees. Origin: toe corner (x 0, y 0); the high corner is at (0, +10). Three hulls.
  * SM_Rail_Buffer       buffer stop facing +X, 1.8 x 3.2 x 1.6. Head faces at x +0.9: put the origin 0.9 m behind the face. One box.
Moving:
  * SM_Rail_Wagon        box van, 5.0 over the buffers x 2.4 x 2.2. Origin at rail level, centre. Slot Chevron is a band round the
                         eaves to tint; SM_Rail_WagonArrows says which way it is going.
  * SM_Rail_WagonArrows  same origin as the wagon, pointing +X (the way it travels): arrows on both sides and the roof, white
                         lamps and arrows down at the front, red lamps and arrows up at the back. Turn 180 to go -X, hide when still.
  * SM_Rail_Lever        0.6 m post and red ball. Origin at the pivot; goes at z 2.24 on the wagon. SM_Rail_LeverPad is the target
                         disc under it (separate, so it stays flat when the lever folds).
Team ends, scenery (none collide):
  * SM_Rail_Glyph_Ring, SM_Rail_Glyph_Spikes  1 m team signs facing +X, origin at the middle of the back.
  * SM_Rail_EndBoard     6.2 m gantry with a striped team board, facing +X. SM_Rail_EndPaint: floor stripes leading to a buffer stop,
                         origin on the floor under the head faces, stripes at +X. Lies 5 mm over the floor.
  * SM_Rail_Track        4 m of track along X, rail tops at 0. SM_Rail_Fence 4 m of paling along X.
  * SM_Rail_Land, SM_Rail_LandLarge  the ground round each yard, 230 m across, with a hole for the yard and the four bank ends.
  * SM_Rail_Shed         twin-gable engine shed 20 wide x 14 x 9, SM_Rail_Store goods shed 18 wide x 9 x 7.6: fronts face +X.
  * SM_Rail_WaterTower, SM_Rail_Signal (colour lights, as in the concept), SM_Rail_Lamp.
"""
from math import sin, cos, pi, hypot, atan2, radians
from mathutils import Matrix, Vector
from kit_lib import Asset, Mesh, chamfer_box, collision_box, collision_hulls, add_ring, bridge, cap
from props_palette import mi

# linear colour, variation, glow, roughness. Darker and greener than the spec's table, to match the concept
EXTRA_COLOURS = {
    "RailGravel": ((0.44, 0.39, 0.31), 0.14, 0.0, 1.0),
    "RailGravelDark": ((0.35, 0.305, 0.24), 0.14, 0.0, 1.0),
    "RailBallast": ((0.17, 0.165, 0.165), 0.1, 0.0, 1.0),
    "RailBallastLight": ((0.36, 0.35, 0.33), 0.14, 0.0, 1.0),
    "RailGrass": ((0.185, 0.275, 0.045), 0.1, 0.0, 1.0),
    "RailGrassMid": ((0.155, 0.24, 0.04), 0.1, 0.0, 1.0),
    "RailGrassDark": ((0.115, 0.19, 0.035), 0.1, 0.0, 1.0),
    "RailDirt": ((0.28, 0.19, 0.09), 0.12, 0.0, 1.0),
    "RailSteel": ((0.075, 0.075, 0.08), 0.05, 0.05, 0.6),
    "RailHead": ((0.27, 0.26, 0.25), 0.05, 0.0, 0.6),
    "RailSleeper": ((0.16, 0.085, 0.045), 0.14, 0.0, 1.0),
    "RailTimber": ((0.34, 0.195, 0.09), 0.12, 0.0, 1.0),
    "RailOxide": ((0.37, 0.085, 0.035), 0.1, 0.0, 1.0),
    "RailOxideDark": ((0.2, 0.05, 0.028), 0.1, 0.0, 1.0),
    "RailTarget": ((1.0, 0.7, 0.04), 0.0, 0.4, 0.9),
    "RailBrick": ((0.36, 0.075, 0.04), 0.14, 0.15, 1.0),
    "RailBrickDark": ((0.2, 0.045, 0.03), 0.12, 0.1, 1.0),
    "RailSlate": ((0.1, 0.105, 0.125), 0.1, 0.1, 1.0),
    "RailInside": ((0.03, 0.025, 0.028), 0.0, 0.0, 1.0),
    "RailLampWhite": ((1.0, 0.95, 0.75), 0.0, 2.0, 1.0),
    "RailLampRed": ((1.0, 0.03, 0.02), 0.0, 1.6, 1.0),
    "RailOrange": ((1.0, 0.25, 0.02), 0.0, 0.3, 0.9),
    "RailBlue": ((0.05, 0.3, 1.0), 0.0, 0.3, 0.9),
}
VARIATION_SCALE = {"RailGravel": 220, "RailGravelDark": 220, "RailBallast": 40, "RailBallastLight": 60, "RailGrass": 280, "RailGrassMid": 280, "RailGrassDark": 280, "RailDirt": 200, "RailBrick": 120, "RailBrickDark": 120}

SLOT = dict(Gravel="RailGravel", GravelDark="RailGravelDark", Ballast="RailBallast", Stone="RailBallastLight", Grass="RailGrass", Mid="RailGrassMid", Shade="RailGrassDark",
            Dirt="RailDirt", Steel="RailSteel", Rail="RailHead", Sleeper="RailSleeper", Body="RailOxide", BodyDark="RailOxideDark", Frame="RailSteel", Plank="RailTimber", Trim="Cream", Chevron="TeamMarker",
            Edge="TeamEdge", Front="RailLampWhite", Back="RailLampRed", Pad="RailTarget", Black="PropBlack", Handle="CandyRed", Beam="TeamMarker", White="PropWhite",
            Head="Silver", Brick="RailBrick", BrickDark="RailBrickDark", Roof="RailSlate", Inside="RailInside", Window="PropWindow", Wood="RailSleeper",
            Tank="RailOxide", TankDark="RailOxideDark", Arm="RailLampRed", Lamp="Sun", Off="RailInside", Paling="RailTimber")

# TUNE: sizes that the rules use
TOE, RISE, RUN, CREST, HALF = 5.0, 2.7, 10.0, 3.0, 24.0
SINK = .07                                          # how far the ballast lies under the floor
ASSETS = []
NO_COLLISION = ["SM_Rail_Track", "SM_Rail_Wagon", "SM_Rail_WagonArrows", "SM_Rail_Lever", "SM_Rail_LeverPad", "SM_Rail_Glyph_Ring", "SM_Rail_Glyph_Spikes", "SM_Rail_EndBoard", "SM_Rail_EndPaint", "SM_Rail_Fence", "SM_Rail_Land", "SM_Rail_LandLarge", "SM_Rail_Shed", "SM_Rail_Store", "SM_Rail_WaterTower", "SM_Rail_Signal", "SM_Rail_Lamp"]


def piece(key, slots, seed=13, recalc=True, solid=None):
    name, colours = "SM_Rail_" + key, {s: mi(SLOT[s]) for s in slots.split()}

    def register(draw):
        def build():
            m = Mesh(name, list(colours), seed=seed)
            draw(m)
            return [m.finish(recalc=recalc)] + (solid(name) if solid else [])
        ASSETS.append(Asset(name, build, colours))
        return draw
    return register


# ---------------------------------------------------------------- helpers
def box(m, slot, x, y, z, a, b, c, ch=None, M=None, jit=0.0):
    """Chamfered box, centre and size; M places it (turned parts)."""
    fs = chamfer_box(m, (x, y, z), (a, b, c), ch or min(.05, a * .2, b * .2, c * .2), slot, jitter=jit)
    if M is not None:
        for v in {v for f in fs for v in f.verts}:
            v.co = M @ v.co
    return fs


def beam(m, slot, p, q, w, h, ch=None, up=(0, 0, 1)):
    """Square bar from p to q."""
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    s = d.cross(Vector(up)).normalized()
    u = s.cross(d)
    M = Matrix(((d.x, s.x, u.x, (p.x + q.x) / 2), (d.y, s.y, u.y, (p.y + q.y) / 2), (d.z, s.z, u.z, (p.z + q.z) / 2), (0, 0, 0, 1)))
    box(m, slot, 0, 0, 0, (q - p).length, w, h, ch, M)


def rod(m, slot, p, q, r0, r1=None, n=10, turn=0.0, end=None):
    """Round bar from p to q; end colours the cap at q."""
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
    u = s.cross(d)
    rings = [add_ring(m, [c + s * cos(turn + 2 * pi * i / n) * r + u * sin(turn + 2 * pi * i / n) * r for i in range(n)]) for c, r in ((p, r0), (q, r1 or r0))]
    bridge(m, rings[0], rings[1], slot)
    cap(m, rings[0], slot)
    cap(m, rings[1], end or slot, up=False)


def prism(m, slot, pts, lo, hi, axis="x", side=None):
    """Extrude a 2D outline between lo and hi. axis x: pts are (y, z). axis y: (x, z). axis z: (x, y)."""
    def at(a, b, c):
        return {"x": (c, a, b), "y": (a, c, b), "z": (a, b, c)}[axis]
    a, b = (add_ring(m, [at(p[0], p[1], c) for p in pts]) for c in (lo, hi))
    bridge(m, a, b, side or slot)
    m.face(a[::-1], slot)
    m.face(b, slot)


def ball(m, slot, c, r, n=8, rows=5):
    rings = [add_ring(m, [(c[0] + r * sin(pi * j / rows) * cos(2 * pi * (i + j % 2 * .5) / n), c[1] + r * sin(pi * j / rows) * sin(2 * pi * (i + j % 2 * .5) / n), c[2] - r * cos(pi * j / rows)) for i in range(n)]) for j in range(1, rows)]
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, slot)
    cap(m, rings[0], slot, up=False)
    cap(m, rings[-1], slot)


def lines(lo, hi, step):
    n = max(1, round((hi - lo) / step))
    return [lo + (hi - lo) * i / n for i in range(n + 1)]


def noise(x, y, s=0.0):
    """Slow patches, about -1 to 1."""
    return (sin(x * .43 + s + 1.7 * sin(y * .31 + s)) + sin(y * .57 - x * .21 + 2 * s) + .6 * sin(x * .93 - y * .77 + 3 * s)) / 2.2


def sheet(m, xs, ys, height, paint, skip=None, wob=0.0, fixed_x=(), fixed_y=()):
    """Open height field wound to face up. Lines in fixed_x / fixed_y are not wobbled, so joins and edges stay exact."""
    grid = {}
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            hx = i in (0, len(xs) - 1) or any(abs(x - f) < 1e-6 for f in fixed_x)
            hy = j in (0, len(ys) - 1) or any(abs(y - f) < 1e-6 for f in fixed_y)
            gx = min(xs[i + 1] - x if i + 1 < len(xs) else 9, x - xs[i - 1] if i else 9)
            gy = min(ys[j + 1] - y if j + 1 < len(ys) else 9, y - ys[j - 1] if j else 9)
            px = x + (0 if hx else m.rnd.uniform(-wob, wob) * gx)
            py = y + (0 if hy else m.rnd.uniform(-wob, wob) * gy)
            grid[i, j] = m.bm.verts.new((px, py, height(px, py, hx or hy)))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            if skip and skip((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2):
                continue
            a, b, c, d = grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]
            for t in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))):
                cx, cy = sum(v.co.x for v in t) / 3, sum(v.co.y for v in t) / 3
                m.face(t, paint(cx, cy))
    return grid


def pebble(m, slot, x, y, z, r, h, M=None):
    n = m.rnd.choice((5, 6))
    t = m.rnd.uniform(0, 6)
    P = lambda k, zz: [Vector((x + cos(t + 2 * pi * i / n) * r * k * m.rnd.uniform(.8, 1.1), y + sin(t + 2 * pi * i / n) * r * k * m.rnd.uniform(.8, 1.1), zz)) for i in range(n)]
    lo, hi = P(1, z - .02), P(.6, z + h)
    if M:
        lo, hi = [M(p) for p in lo], [M(p) for p in hi]
    a, b = add_ring(m, lo), add_ring(m, hi)
    bridge(m, a, b, slot)
    cap(m, b, slot)


# ---------------------------------------------------------------- floor and banks
def ground(m, hy, beds):
    ys = {-hy, hy}
    for b in beds:
        ys |= {b - 3.1, b - 2.3, b - 1.75, b, b + 1.75, b + 2.3, b + 3.1}
    pts = sorted(ys)
    full = []
    for a, b in zip(pts, pts[1:]):
        full += lines(a, b, 1.9)[:-1]
    ys = full + [hy]
    xs = lines(-25, 25, 2.1)
    near = lambda y: min(abs(y - b) for b in beds)

    def height(x, y, edge):
        d = near(y)
        return 0 if d > 2.02 else -SINK
    paint = lambda x, y: "Ballast" if near(y) < 2.35 or near(y) < 2.8 and noise(x * 2.2, y) > .75 else "GravelDark" if noise(x * .8, y * .9, 2) > .42 else "Gravel"
    g = sheet(m, xs, ys, height, paint, wob=.24, fixed_y=[b + k * 1.75 for b in beds for k in (-1, 1)])
    # sides and bottom
    nx, ny = len(xs), len(ys)
    ring = [g[i, 0] for i in range(nx)] + [g[nx - 1, j] for j in range(1, ny)] + [g[i, ny - 1] for i in range(nx - 2, -1, -1)] + [g[0, j] for j in range(ny - 2, 0, -1)]
    low = add_ring(m, [(v.co.x, v.co.y, -1) for v in ring])
    bridge(m, low, ring, "Gravel")
    cap(m, low, "Gravel", up=False)
    for b in beds:                                          # broken stone between and beside the sleepers
        for _ in range(230):
            y = b + m.rnd.uniform(-2.1, 2.1)
            pebble(m, m.rnd.choice(("Ballast", "Stone", "Stone")), m.rnd.uniform(-24.8, 24.8), y, -SINK, m.rnd.uniform(.05, .12), .035)
    for _ in range(130):                                    # small loose stones on the apron, 1.5 cm high
        x, y = m.rnd.uniform(-24.5, 24.5), m.rnd.uniform(-hy + 14, hy - 14) if hy < 25 else m.rnd.uniform(-10.5, 10.5)
        if near(y) > 2.7:
            pebble(m, "Stone", x, y, 0, m.rnd.uniform(.04, .09), .015)


slab = lambda hy: lambda name: [collision_box(name, (50, 2 * hy, 1), (0, 0, -.5))]


@piece("Ground", "Gravel GravelDark Ballast Stone", solid=slab(20))
def small_ground(m):
    ground(m, 20, (0,))


@piece("GroundLarge", "Gravel GravelDark Ballast Stone", seed=14, solid=slab(26))
def large_ground(m):
    ground(m, 26, (-6, 6))


def turf(x, y, s):
    """Colour of a bank or the land: y is the way up from the toe."""
    n = noise(x * .55, y * .62, s)
    return "Dirt" if n > .62 else "Shade" if noise(x * .9, y * .8, s + 4) > .42 else "Mid" if noise(x * 7.1, y * 6.3, s) > .12 else "Grass"


def bank(m, half, step, s, fringe=True):
    """Drawn here toward -Y, which is +Y in Unreal."""
    wear = lambda x: 11.4 + .35 * sin(x * .8 + s), lambda x: 12.35 + .3 * sin(x * .6 + 2 * s)

    def height(x, y, edge):
        up = -y
        z = RISE * min(1, up / RUN)
        return z - (0 if edge else m.rnd.uniform(0, .03))

    def paint(x, y):
        up = -y
        if up > RUN and wear[0](x) - .3 < up < wear[1](x) + .1:
            return "Gravel"                                 # cinder path along the crest
        if up < .9 + .8 * noise(x * 1.6, 0, s):
            return "Dirt" if noise(x * 1.2, 1, s) > .1 else "Shade"
        return turf(x, up, s)
    ups = lines(0, RUN, 1.25) + [11.1, 11.75, 12.4, 13.0]
    sheet(m, lines(-half, half, step), sorted(-u for u in ups), height, paint, wob=.26, fixed_y=(0, -RUN), fixed_x=(-half, half))
    # closed underneath, so shadows are right
    shell = [[(x, 0, -.5), (x, -13, -.5), (x, -13, RISE), (x, -RUN, RISE), (x, 0, 0)] for x in (-half, half)]
    for pts, out in ((shell[0], (-1, 0, 0)), (shell[1], (1, 0, 0)), ([shell[0][0], shell[1][0], shell[1][1], shell[0][1]], (0, 0, -1)), ([shell[0][1], shell[1][1], shell[1][2], shell[0][2]], (0, -1, 0)), ([shell[0][0], shell[1][0], shell[1][4], shell[0][4]], (0, 1, 0))):
        f = m.face([m.bm.verts.new(q) for q in pts], "Dirt")
        f.normal_update()
        if f.normal.dot(Vector(out)) < 0:
            f.normal_flip()
    if fringe:                                              # tongues of turf over the gravel, 5 mm up
        prev = None
        for x in lines(-half, half, .55):
            w = 0 if abs(abs(x) - half) < .01 else .18 + .5 * max(0, noise(x * 2.1, 3, s)) + m.rnd.uniform(0, .3)
            pair = m.bm.verts.new((x, -.05, .012)), m.bm.verts.new((x, w, .005))
            if prev:
                m.face((prev[0], pair[0], pair[1], prev[1]), "Shade" if m.rnd.random() < .35 else "Grass")
            prev = pair
    for _ in range(round(half * 3)):
        x, up = m.rnd.uniform(-half + .3, half - .3), m.rnd.uniform(.4, 9.6)
        pebble(m, "Stone", x, 0, 0, m.rnd.uniform(.04, .1), .02, lambda p, up=up: Vector((p.x, -up + p.y, p.z + (up - p.y) * RISE / RUN - .01)))


bank_hull = lambda half: lambda name: collision_hulls(name, [[(x, y, z) for x in (-half, half) for y, z in ((0, 0), (-RUN, RISE), (-RUN - CREST, RISE), (-RUN - CREST, -.5), (0, -.5))]])
BANK = "Grass Mid Shade Dirt Gravel Stone"


@piece("Bank", BANK, seed=3, recalc=False, solid=bank_hull(2))
def bank_4m(m):
    bank(m, 2, 1.3, 5, fringe=False)


@piece("BankLong", BANK, seed=5, recalc=False, solid=bank_hull(HALF))
def bank_long(m):
    bank(m, HALF, 1.6, 1.3)


def cone_hulls(name):
    out = []
    for k in range(3):
        rim = [(sin(radians(a)) * RUN, -RUN + cos(radians(a)) * RUN) for a in lines(30 * k, 30 * k + 30, 6)]
        out.append([(0, -RUN, RISE), (0, -RUN, -.5)] + [(x, y, z) for x, y in rim for z in (0, -.5)])
    return collision_hulls(name, out)


@piece("BankEnd", "Grass Mid Shade Dirt", seed=8, recalc=False, solid=cone_hulls)
def bank_end(m):
    top = m.bm.verts.new((0, -RUN, RISE))
    rows, n = [], 9
    for r in (2.4, 5, 7.6, RUN):
        row = []
        for i in range(n + 1):
            a = radians(90 * i / n)
            edge = i in (0, n) or r == RUN
            rr = r if edge else r + m.rnd.uniform(-.4, .4)
            row.append(m.bm.verts.new((sin(a) * rr, -RUN + cos(a) * rr, RISE * (1 - rr / RUN) - (0 if edge else m.rnd.uniform(0, .03)))))
        rows.append(row)

    def tri(*v):
        c = sum((x.co for x in v), Vector()) / 3
        f = m.face(v, turf(c.x + 30, -c.y, 2.2))
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    for i in range(n):
        tri(top, rows[0][i], rows[0][i + 1])
        for a, b in zip(rows, rows[1:]):
            tri(a[i], b[i], b[i + 1])
            tri(a[i], b[i + 1], a[i + 1])
    # the flat corner outside the cone: gravel, level with the floor, so the land's square hole is filled
    out = [m.bm.verts.new((RUN, 0, 0))]
    rim = rows[-1]
    for i in range(n):
        tri(rim[i], out[0], rim[i + 1])


# ---------------------------------------------------------------- land
def land(m, toe):
    crest, back = toe + RUN, toe + RUN + CREST

    def height(x, y, edge):
        ax, ay = abs(x), abs(y)
        r = hypot(max(0, ax - HALF), max(0, crest - ay))
        z = RISE * max(0, 1 - r / RUN)
        d = max(ax - HALF - 26, ay - 52, 0)
        roll = min(1, d / 30) * (1.3 * sin(x * .061 + 1) * cos(y * .073) + .9 * sin(x * .033 - y * .041)) + 3.4 * min(1, d / 55)
        if ax > HALF and ay < back + 22:
            roll *= min(1, max(0, ax - HALF - 20) / 22)
        # drop the plateau slowly toward the ends instead of a second hard edge
        return z + roll

    def paint(x, y):
        ax, ay = abs(x), abs(y)
        w = .9 * noise(x * .7, y * .7, 5)
        if ax > HALF and ay < toe + .8 + w * 1.4 and ax < HALF + 30 + 4 * w:
            return "GravelDark" if noise(x, y, 2) > .42 else "Gravel"
        if 26.5 + w < ay < 50 + 3 * w and ax < 27 + 4 * w:       # trodden yard round the sheds
            return "Dirt" if y > 0 and noise(x * 2.1, y * 2.3, 1) > -.75 or noise(x * .8, y, 1) > .3 else "Mid"      # the sheds are at -Y in Unreal, +y here
        return turf(x * .8, y * .8, 3)
    xs = [-115, -98, -84, -72, -62, -54, -47, -41, -37, -34, -31.5, -29, -26.5] + lines(-HALF, HALF, 2.7) + [26.5, 29, 31.5, 34, 37, 41, 47, 54, 62, 72, 84, 98, 115]
    half = lines(0, toe, 2.5)[1:] + [toe + 2.5, toe + 5, toe + 7.5, crest, crest + 1.5, back] + [y for y in (20.5, 23, 25, 27.5, 30, 33, 36, 39.5, 43, 47, 51, 56, 63, 72, 84, 98, 115) if y > back + 1.2]
    ys = [-y for y in half[::-1]] + [0] + half
    hole = lambda x, y: abs(x) < HALF and abs(y) < back or HALF < abs(x) < HALF + RUN and toe < abs(y) < crest
    sheet(m, xs, ys, height, paint, skip=hole, wob=.22, fixed_x=[s * v for s in (-1, 1) for v in (HALF, HALF + RUN)], fixed_y=[s * v for s in (-1, 1) for v in (toe, crest, back)])
    for v in list(m.bm.verts):                              # the ground slab reaches 1 m further out than the hole: stay just under it
        if not v.link_faces:
            m.bm.verts.remove(v)
        elif abs(v.co.x) > HALF and abs(v.co.z) < .001:
            v.co.z = -.01 if abs(v.co.x) < 25.5 else 0
    for _ in range(170):
        x, y = m.rnd.uniform(-46, 46), m.rnd.uniform(-46, 46)
        if not hole(x, y) and not (HALF - 1 < abs(x) < HALF + RUN + 1 and toe - 1 < abs(y) < crest + 1) and (abs(x) > HALF + 1.5 or abs(y) > back + .5):
            pebble(m, "Stone", x, y, height(x, y, 0), m.rnd.uniform(.07, .2), .07)


LAND = "Grass Mid Shade Dirt Gravel GravelDark Stone"


@piece("Land", LAND, seed=21, recalc=False)
def small_land(m):
    land(m, TOE)


@piece("LandLarge", LAND, seed=22, recalc=False)
def large_land(m):
    land(m, 11.0)


# ---------------------------------------------------------------- track
@piece("Track", "Steel Rail Sleeper", seed=6)
def track(m):
    for i in range(7):
        x = -2 + 4 * (i + .5) / 7
        box(m, "Sleeper", x + m.rnd.uniform(-.015, .015), m.rnd.uniform(-.04, .04), -.1, .27, 2.62 + m.rnd.uniform(-.06, .06), .14, ch=.02)
        for s in (-1, 1):
            box(m, "Steel", x, s * .8, -.03, .2, .3, .03, ch=.008)
    for s in (-1, 1):
        prism(m, "Rail", [(s * .8 - .05, 0), (s * .8 - .05, -.035), (s * .8 - .085, -.06), (s * .8 + .085, -.06), (s * .8 + .05, -.035), (s * .8 + .05, 0)], -2, 2)


# ---------------------------------------------------------------- wagon
def chevron(m, plane, at, w, h, t, face, back=True, rim=.05):
    """A fat arrow head. plane(u, v, out) gives a point: u is the way it points, v across it. t thickness, face offset."""
    def shape(g):
        k = w * .52
        a = [(-w / 2 - g, -h / 2 - g), (-w / 2 + k + g * .4, -h / 2 - g), (w / 2 + g * 1.5, 0), (-w / 2 + k + g * .4, h / 2 + g), (-w / 2 - g, h / 2 + g), (w / 2 - k - g * 1.5, 0)]
        return a
    for slot, g, lo, hi in (("Edge", rim, 0, t * .6), ("Chevron", 0, t * .5, t)):
        a, b = (add_ring(m, [plane(at[0] + u, at[1] + v, face + o) for u, v in shape(g)]) for o in (lo, hi))
        bridge(m, a, b, slot)
        for ring in (a, b):                                 # two quads each, so the notch is never filled
            m.face((ring[0], ring[1], ring[2], ring[5]), slot)
            m.face((ring[5], ring[2], ring[3], ring[4]), slot)


def digits(m, slot, text, y, x0, z0, h, side):
    """Number plate figures from bars, standing out along side * Y."""
    seg = {"1": "bc", "3": "abgcd"}
    w, t = h * .5, h * .17
    where = dict(a=(0, h / 2, w, t), g=(0, 0, w, t), d=(0, -h / 2, w, t), b=(w / 2, h / 4, t, h / 2 + t), c=(w / 2, -h / 4, t, h / 2 + t))
    for i, ch in enumerate(text):
        for s in seg[ch]:
            dx, dz, a, c = where[s]
            u = (i - (len(text) - 1) / 2) * h * .85 + dx
            box(m, slot, x0 - side * u, y, z0 + dz, a, .03, c, ch=.005)


@piece("Wagon", "Body BodyDark Frame Plank Trim Chevron Head", seed=11)
def wagon(m):
    # running gear
    for x in (-1.35, 1.35):
        rod(m, "Frame", (x, -.95, .4), (x, .95, .4), .07, n=8)
        for s in (-1, 1):
            rod(m, "Frame", (x, s * .73, .4), (x, s * .87, .4), .4, n=14)
            rod(m, "Head", (x, s * .86, .4), (x, s * .9, .4), .27, n=14)
            rod(m, "Frame", (x, s * .88, .4), (x, s * .94, .4), .2, n=14)
            box(m, "Frame", x, s * 1.02, .43, .34, .2, .3)                          # axle box, leaf spring, hangers
            for k in range(3):
                box(m, "Frame", x, s * 1.05, .6 + .045 * k, .95 - .24 * k, .12, .04, ch=.01)
        for s in (-1, 1):
            for e in (-.42, .42):
                beam(m, "Frame", (x + e, s * 1.02, .72), (x + e * .45, s * 1.02, .38), .07, .06)
    for s in (-1, 1):
        box(m, "Frame", 0, s * 1.02, .77, 4.5, .14, .2)                              # solebars
        box(m, "Plank", 0, s * 1.08, .26, 1.1, .22, .06)                             # step under the door
        for e in (-.45, .45):
            box(m, "Frame", e, s * 1.05, .48, .06, .05, .44)
        box(m, "Frame", s * 2.2, 0, .8, .16, 2.3, .3)                                # headstocks
        box(m, "Frame", s * 2.32, 0, .8, .12, .26, .2)                               # coupling
        rod(m, "Head", (s * 2.34, -.09, .72), (s * 2.34, .09, .72), .1, n=8)
        for y in (-.8, .8):                                                          # sprung buffers, faces at 2.5
            box(m, "Frame", s * 2.25, y, .95, .1, .42, .42)
            rod(m, "Frame", (s * 2.2, y, .95), (s * 2.4, y, .95), .15, .12, n=10)
            for k in range(3):
                rod(m, "Head", (s * (2.27 + .045 * k), y, .95), (s * (2.295 + .045 * k), y, .95), .165, n=10)
            rod(m, "Frame", (s * 2.4, y, .95), (s * 2.5, y, .95), .23, .25, n=12, end="Head")
    box(m, "BodyDark", 0, 0, .88, 4.42, 2.24, .12)                                   # floor
    box(m, "BodyDark", 0, 0, 1.45, 4.2, 2.04, 1.1, ch=.01)                           # solid core
    z0, z1 = .93, 1.95
    zc, zh = (z0 + z1) / 2, z1 - z0
    # planks, a little proud of each other
    for s in (-1, 1):
        xs = lines(-2.14, 2.14, .306)
        for a, b in zip(xs, xs[1:]):
            p = m.rnd.uniform(0, .022)
            box(m, "Body" if m.rnd.random() > .2 else "BodyDark", (a + b) / 2, s * (1.05 + p / 2), zc, b - a - .02, .1 + p, zh, ch=.014)
        ys = lines(-1.04, 1.04, .3)
        for a, b in zip(ys, ys[1:]):
            p = m.rnd.uniform(0, .022)
            box(m, "Body" if m.rnd.random() > .2 else "BodyDark", s * (2.13 + p / 2), (a + b) / 2, zc, .1 + p, b - a - .02, zh, ch=.014)
        # corner posts, rails and braces
        for e in (-1, 1):
            box(m, "Frame", e * 2.16, s * 1.09, zc + .02, .16, .14, zh + .1)
            box(m, "Frame", e * .74, s * 1.12, zc, .1, .08, zh)
            beam(m, "Frame", (e * .84, s * 1.125, z0 + .06), (e * 2.06, s * 1.125, z1 - .06), .06, .09, up=(0, 1, 0))
            beam(m, "Frame", (s * 2.2, e * .14, z0 + .05), (s * 2.2, e * .98, z1 - .05), .09, .06, up=(1, 0, 0))
        box(m, "Frame", s * 2.2, 0, zc, .07, .11, zh)
        box(m, "Frame", 0, s * 1.12, z0 + .02, 4.36, .08, .1)
        # sliding door
        for k in range(4):
            box(m, "Plank", 0, s * 1.14, z0 + .17 + k * .225, 1.3, .07, .205, ch=.015)
        for e in (-.6, .6):
            box(m, "Plank", e, s * 1.17, z0 + .5, .12, .07, .92, ch=.015)
        beam(m, "Plank", (-.52, s * 1.175, z0 + .12), (.52, s * 1.175, z0 + .88), .055, .11, up=(0, 1, 0))
        box(m, "Frame", .0, s * 1.16, 1.93, 2.7, .07, .06, ch=.012)
        box(m, "Head", .48, s * 1.2, zc, .05, .05, .2, ch=.012)
        box(m, "Trim", 1.45, s * 1.17, 1.16, .62, .03, .34, ch=.01)                  # number plate
        digits(m, "Frame", "13", s * 1.19, 1.45, 1.16, .2, s)
        # eaves band: takes the colour of the team it is going to score for
        box(m, "Chevron", 0, s * 1.15, 2.01, 4.56, .09, .1, ch=.015)
        box(m, "Chevron", s * 2.24, 0, 2.01, .09, 2.2, .1, ch=.015)
    # shallow roof in plates, flat walkway on top
    prof = [(-1.2, 2.055), (-1.16, 2.09), (-.75, 2.16), (.75, 2.16), (1.16, 2.09), (1.2, 2.055)]
    for a, b in zip(lines(-2.3, 2.3, .92), lines(-2.3, 2.3, .92)[1:]):
        prism(m, "BodyDark", prof, a + .008, b - .008)
        if b < 2.2:
            prism(m, "Frame", [(-1.21, 2.06), (-1.17, 2.105), (-.75, 2.175), (.75, 2.175), (1.17, 2.105), (1.21, 2.06)], b - .035, b + .035)
    for y in (-.3, 0, .3):
        for e in (-1, 1):
            box(m, "Plank", e * 1.4, y, 2.185, 1.56, .27, .05, ch=.012)


@piece("WagonArrows", "Chevron Edge Front Back Frame", seed=2)
def wagon_arrows(m):
    for s in (-1, 1):
        for x in (-1.42, 0, 1.42):
            chevron(m, lambda u, v, o, s=s: (u, s * (1.215 + o), v), (x, 1.44), .82, .84, .06, 0)
        for e in (-1, 1):
            chevron(m, lambda u, v, o: (u, v, 2.215 + o), (e * 1.35 + .1, 0), .8, 1.0, .03, 0)
    for k in (0, 1):                                        # front: arrows down at you. back: arrows up and away
        chevron(m, lambda u, v, o: (2.245 + o, v, -u), (-1.7 + .44 * k, 0), .36, .95, .05, 0, rim=.04)
        chevron(m, lambda u, v, o: (-2.245 - o, v, u), (1.24 + .44 * k, 0), .36, .95, .05, 0, rim=.04)
    for e, slot in ((1, "Front"), (-1, "Back")):
        for y in (-.84, .84):
            box(m, "Frame", e * 2.27, y, 1.62, .12, .36, .36)
            rod(m, "Frame", (e * 2.3, y, 1.62), (e * 2.42, y, 1.62), .15, .18, n=10)
            rod(m, slot, (e * 2.38, y, 1.62), (e * 2.44, y, 1.62), .15, .13, n=10)


@piece("Lever", "Handle Steel", seed=2)
def lever(m):
    rod(m, "Steel", (0, -.11, .05), (0, .11, .05), .09, n=8)
    box(m, "Steel", 0, 0, .3, .1, .09, .5, ch=.025)
    for z in (.18, .42):
        box(m, "Handle", 0, 0, z, .125, .115, .06, ch=.015)
    ball(m, "Handle", (0, 0, .66), .175)


@piece("LeverPad", "Pad Black Steel", seed=2)
def lever_pad(m):
    rod(m, "Black", (0, 0, 0), (0, 0, .03), .5, n=24)
    n = 24
    for i in range(0, n, 4):                                # six yellow wedges on black
        pts = [(cos(2 * pi * (i + k) / n) * r, sin(2 * pi * (i + k) / n) * r) for r, ks in ((.47, (0, 1, 2)), (.17, (2, 1, 0))) for k in ks]
        prism(m, "Pad", pts, .02, .045, axis="z")
    rod(m, "Pad", (0, 0, .02), (0, 0, .05), .15, n=12)
    for s in (-1, 1):
        box(m, "Steel", 0, s * .13, .08, .2, .05, .12)


# ---------------------------------------------------------------- the two ends
@piece("Buffer", "Steel Beam White Head Black", seed=4, solid=lambda name: [collision_box(name, (1.8, 3.2, 1.6), (0, 0, .8))])
def buffer(m):
    for s in (-1, 1):
        y = s * 1.0
        box(m, "Steel", -.08, y, .08, 1.64, .4, .16)                                   # foot rail
        box(m, "Beam", .22, y, .82, .3, .34, 1.4, ch=.05)                              # upright
        beam(m, "Beam", (-.76, y, .2), (.16, y, 1.3), .32, .26, ch=.05)                # raking strut
        box(m, "Steel", .22, y, 1.545, .38, .42, .1)
        for z in (.5, 1.05):
            box(m, "Steel", .385, y, z - .22, .05, .24, .1, ch=.015)
        box(m, "Steel", -.78, y, .22, .16, .42, .22)
    # beam in slanted stripes: team colour, white
    n, w = 9, 3.2
    lean = .16
    cut = [-w / 2] + [-w / 2 + w * i / n for i in range(1, n)] + [w / 2]
    for i in range(n):
        a, b = cut[i], cut[i + 1]
        la, lb = (0 if i == 0 else lean), (0 if i == n - 1 else lean)
        prism(m, "White" if i % 2 else "Beam", [(a - la, .7), (b - lb, .7), (b + lb, 1.3), (a + la, 1.3)], .36, .6 + (.012 if i % 2 else .03))
    box(m, "Steel", .47, 0, 1.33, .3, 3.2, .06, ch=.015)
    box(m, "Steel", .47, 0, .67, .3, 3.2, .06, ch=.015)
    for y in (-.8, .8):                                                                # sprung heads
        box(m, "Steel", .63, y, 1.0, .07, .5, .5)
        rod(m, "Steel", (.6, y, 1.0), (.78, y, 1.0), .12, n=10)
        for k in range(3):
            rod(m, "Head", (.67 + .045 * k, y, 1.0), (.695 + .045 * k, y, 1.0), .19, n=10)
        rod(m, "Black", (.79, y, 1.0), (.9, y, 1.0), .27, .3, n=12, end="Head")


def ring_pts(r, n, turn=0.0):
    return [(cos(turn + 2 * pi * i / n) * r, sin(turn + 2 * pi * i / n) * r) for i in range(n)]


def annulus(m, slot, outer, inner, lo, hi):
    """Flat ring between two outlines with the same number of points, standing out along +X."""
    A, B, C, D = (add_ring(m, [(x, a, b) for a, b in pts]) for pts, x in ((outer, lo), (outer, hi), (inner, hi), (inner, lo)))
    for p, q in ((A, B), (B, C), (C, D), (D, A)):
        bridge(m, p, q, slot)


def sign(m):
    rod(m, "Edge", (0, 0, 0), (.05, 0, 0), .5, n=24)
    rod(m, "Beam", (.03, 0, 0), (.07, 0, 0), .455, n=24)


@piece("Glyph_Ring", "Beam White Edge", seed=1)
def glyph_ring(m):
    sign(m)
    annulus(m, "White", ring_pts(.33, 24), ring_pts(.19, 24), .06, .1)


@piece("Glyph_Spikes", "Beam White Edge", seed=1)
def glyph_spikes(m):
    sign(m)
    annulus(m, "White", ring_pts(.24, 24), ring_pts(.13, 24), .06, .1)
    for i in range(6):
        a = 2 * pi * i / 6 + pi / 6
        pts = [(cos(a + d) * r, sin(a + d) * r) for r, d in ((.215, -.42), (.4, 0), (.215, .42))]
        prism(m, "White", pts, .06, .099)


@piece("EndBoard", "Steel Beam White Edge", seed=5)
def end_board(m):
    for s in (-1, 1):
        y = s * 3.1
        box(m, "Steel", 0, y, .25, .9, .9, .5, ch=.08)
        for dx in (-.2, .2):
            for dy in (-.2, .2):
                box(m, "Steel", dx, y + dy, 3.2, .1, .1, 6.0, ch=.02)
        for k in range(5):
            a = 1 if k % 2 else -1
            beam(m, "Steel", (.2, y - .2 * a, .6 + k * 1.05), (.2, y + .2 * a, 1.55 + k * 1.05), .05, .05)
            beam(m, "Steel", (-.2 * a, y - s * .2, .6 + k * 1.05), (.2 * a, y - s * .2, 1.55 + k * 1.05), .05, .05, up=(0, 1, 0))
        box(m, "Steel", 0, y, 6.18, .7, .7, .1)
    box(m, "Edge", .28, 0, 4.75, .16, 6.9, 2.5, ch=.05)
    box(m, "Beam", .36, 0, 4.75, .1, 6.6, 2.2, ch=.03)
    for s in (-1, 1):                                                                 # white slashes either side of the sign
        for k in range(2):
            y = s * (1.75 + k * .85)
            prism(m, "White", [(y - .2 - s * .3, 3.75), (y + .2 - s * .3, 3.75), (y + .2 + s * .3, 5.75), (y - .2 + s * .3, 5.75)], .38, .43)


@piece("EndPaint", "Beam White", seed=5, recalc=False)
def end_paint(m):
    """Arrow stripes on the apron either side of the track, pointing at the buffer stop (-X)."""
    def flat(slot, pts, z=.005):
        f = m.face([m.bm.verts.new((x, y, z)) for x, y in pts], slot)
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    for s in (-1, 1):
        a, c, b = 2.75, 3.65, 4.55
        for k in range(4):
            x = .5 + k * 1.25
            w = .72
            slot = "White" if k % 2 else "Beam"
            flat(slot, [(x + .8, s * a), (x + .8 + w, s * a), (x + w, s * c), (x, s * c)])
            flat(slot, [(x + .8, s * b), (x + .8 + w, s * b), (x + w, s * c), (x, s * c)])
        flat("Beam", [(-2.6, s * 2.75), (-.15, s * 2.75), (-.15, s * 4.55), (-2.6, s * 4.55)])


# ---------------------------------------------------------------- buildings
def arch(hw, spring, z0=0.0, seg=6, rise=1.0):
    return [(-hw, z0)] + [(-hw * cos(pi * k / seg), spring + hw * rise * sin(pi * k / seg)) for k in range(seg + 1)] + [(hw, z0)]


def frame_of(origin, right, out):
    """Turns (along the wall, up, out from it) into a point."""
    o, r, n = Vector(origin), Vector(right), Vector(out)
    return lambda a, b, c: o + r * a + Vector((0, 0, 1)) * b + n * c


def slab_on(m, slot, P, pts, lo, hi):
    a, b = (add_ring(m, [P(p[0], p[1], c) for p in pts]) for c in (lo, hi))
    bridge(m, a, b, slot)
    m.face(a[::-1], slot)
    m.face(b, slot)


def arch_window(m, P, a, z, hw, h, trim="Trim"):
    q = [(a + x, z + y) for x, y in arch(hw, h, rise=.45)]
    slab_on(m, "Window", P, q, 0, .06)
    for x in (-hw / 3, hw / 3):
        slab_on(m, "Inside", P, [(a + x - .05, z), (a + x + .05, z), (a + x + .05, z + h + .3), (a + x - .05, z + h + .3)], .03, .1)
    for y in (h * .35, h * .75):
        slab_on(m, "Inside", P, [(a - hw, z + y - .045), (a + hw, z + y - .045), (a + hw, z + y + .045), (a - hw, z + y + .045)], .03, .1)
    slab_on(m, trim, P, [(a - hw - .25, z - .22), (a + hw + .25, z - .22), (a + hw + .25, z), (a - hw - .25, z)], 0, .22)
    voussoirs(m, P, a, z + h, hw, .45, .3, "BrickDark", .16, 7)


def voussoirs(m, P, a, z, hw, rise, d, slot, out, n):
    for k in range(n):
        t0, t1 = pi * k / n + .025, pi * (k + 1) / n - .025
        pts = [(a - cos(t) * (hw + e), z + sin(t) * (hw * rise + e)) for t, e in ((t0, 0), (t0, d), (t1, d), (t1, 0))]
        slab_on(m, slot, P, pts, -.05, out)


def bricks(m, P, a0, a1, z0, z1, n, avoid=lambda a, z: False):
    """A few bricks standing out from the wall."""
    for _ in range(n * 3):
        a, z = m.rnd.uniform(a0, a1), z0 + .28 * round(m.rnd.uniform(0, z1 - z0) / .28)
        if avoid(a, z):
            continue
        w = m.rnd.uniform(.25, .45)
        slab_on(m, m.rnd.choice(("BrickDark", "Brick")), P, [(a - w, z), (a + w, z), (a + w, z + .22), (a - w, z + .22)], -.02, .045)
        n -= 1
        if n == 0:
            return


def pitched(m, x0, x1, y0, z0, ridge, z1, over=.35, thick=.16, strip=.95):
    """One slope of a slate roof from the eave (y0, z0) to the ridge (ridge, z1), in long plates that step a little."""
    d = Vector((0, ridge - y0, z1 - z0))
    L = d.length
    d.normalize()
    n = d.cross(Vector((1, 0, 0)))
    if n.z < 0:
        n = -n
    xs = lines(x0, x1, strip)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        rows = 3
        for r in range(rows):
            s0, s1 = -over + (L + over) * r / rows, -over + (L + over) * (r + 1) / rows + .06
            up = .02 * (rows - r) + m.rnd.uniform(0, .035)
            c = [Vector((x, y0, z0)) + d * s for x, s in ((a + .02, s0), (b - .02, s0), (b - .02, s1), (a + .02, s1))]
            lo, hi = add_ring(m, [p + n * (up - thick) for p in c]), add_ring(m, [p + n * up for p in c])
            bridge(m, lo, hi, "Roof")
            m.face(lo[::-1], "Roof")
            m.face(hi, "Roof")
    return d, n


BUILDING = "Brick BrickDark Trim Roof Inside Window Wood Steel"


@piece("Shed", BUILDING + " Lamp", seed=17)
def shed(m):
    D, W, eave, top = 14.0, 10.0, 5.6, 8.7
    for s in (-1, 1):
        c = s * W / 2
        door = arch(2.1, 3.1)
        front = [(c - W / 2 + (.05 if s > 0 else 0), 0)] + [(c + a, b) for a, b in door] + [(c + W / 2 - (.05 if s < 0 else 0), 0), (c + W / 2 - (.05 if s < 0 else 0), eave), (c, top), (c - W / 2 + (.05 if s > 0 else 0), eave)]
        prism(m, "Brick", front, -.6, 0)
        prism(m, "Brick", [(c - W / 2 + .02, 0), (c + W / 2 - .02, 0), (c + W / 2 - .02, eave), (c, top), (c - W / 2 + .02, eave)], -D, -D + .5)
        box(m, "Inside", -3.4, c, 2.75, 5.4, W - .8, 5.5, ch=.02)
        P = frame_of((0, c, 0), (0, 1, 0), (1, 0, 0))
        voussoirs(m, P, 0, 3.1, 2.1, 1.0, .5, "Trim", .2, 9)
        for e in (-1, 1):
            box(m, "Trim", .05, c + e * 2.35, .45, .45, .55, .9)
            # doors standing open
            box(m, "Wood", 1.0, c + e * 2.42, 1.95, 1.9, .14, 3.7, ch=.03)
            for z in (.7, 3.1):
                box(m, "Steel", 1.0, c + e * 2.42, z, 1.8, .2, .16, ch=.03)
        slab_on(m, "Window", P, [(cos(t) * .62, 6.85 + sin(t) * .62) for t in [2 * pi * i / 12 for i in range(12)]], -.02, .06)
        for i in range(12):
            t0, t1 = 2 * pi * i / 12 + .03, 2 * pi * (i + 1) / 12 - .03
            slab_on(m, "Trim", P, [(cos(t) * r, 6.85 + sin(t) * r) for r, t in ((.6, t0), (.88, t0), (.88, t1), (.6, t1))], -.02, .16)
        slab_on(m, "Inside", P, [(-.05, 6.25), (.05, 6.25), (.05, 7.45), (-.05, 7.45)], .03, .1)
        slab_on(m, "Inside", P, [(-.6, 6.8), (.6, 6.8), (.6, 6.9), (-.6, 6.9)], .03, .1)
        bricks(m, P, -4.4, 4.4, .9, 6, 26, lambda a, z: abs(a) < 2.95 and z < 5.9 or z > eave + (4.6 - abs(a)) * .55 or abs(a) < 1.4 and z > 5.3)
        for e in (-1, 1):                                                              # coping up the gable
            beam(m, "Trim", (-.3, c + e * (W / 2 + .1), eave + .02), (-.3, c, top + .12), .85, .22, ch=.05)
            pitched(m, -D - .2, -.55, c + e * W / 2, eave, c, top, over=.4 if e == s else 0)
        box(m, "Roof", -D / 2 - .4, c, top + .14, D - .9, .5, .22)
        for x in (-4.5, -9.0):                                                         # smoke vents
            box(m, "BrickDark", x, c, top + .4, 1.7, .9, .7)
            box(m, "Roof", x, c, top + .82, 2.0, 1.3, .16)
    for y in (-W, 0, W):                                                              # piers
        box(m, "Brick", .1, y, 2.95, .8, .9, 5.9)
        box(m, "Trim", .1, y, 6.0, 1.0, 1.1, .3)
        box(m, "Trim", .12, y, .3, .95, 1.05, .6)
        if y == 0:
            box(m, "Steel", .7, 0, 4.9, .7, .08, .08)
            rod(m, "Steel", (1.0, 0, 4.9), (1.0, 0, 4.6), .06, .32, n=8)
            rod(m, "Lamp", (1.0, 0, 4.62), (1.0, 0, 4.5), .18, .12, n=8)
    for s in (-1, 1):                                                                 # side walls
        box(m, "Brick", -D / 2, s * (W - .25), eave / 2, D - .1, .5, eave, ch=.02)
        P = frame_of((-D / 2, s * W, 0), (-s, 0, 0), (0, s, 0))
        for a in (-4.4, 0, 4.4):
            arch_window(m, P, a, 1.7, .85, 1.7)
        for a in (-6.6, -2.2, 2.2, 6.6):
            slab_on(m, "Brick", P, [(a - .4, 0), (a + .4, 0), (a + .4, 5.2), (a - .4, 5.2)], -.1, .28)
        slab_on(m, "Trim", P, [(-7, 0), (7, 0), (7, .55), (-7, .55)], -.1, .34)
        bricks(m, P, -6.6, 6.6, .8, 5, 14, lambda a, z: min(abs(a - k) for k in (-4.4, 0, 4.4)) < 1.5)


@piece("Store", BUILDING + " Lamp", seed=19)
def store(m):
    """Goods shed: long front toward +X, three arched windows, a raised lantern roof and an open lean-to at one end."""
    W, D, eave, top = 18.0, 9.0, 4.4, 6.4
    box(m, "Brick", -D / 2, 0, eave / 2, D, W, eave, ch=.03)
    P = frame_of((0, 0, 0), (0, 1, 0), (1, 0, 0))
    for a in (-6.4, -2.2, 6.4):
        arch_window(m, P, a, 1.35, .95, 1.6)
    d = [(2.2 + x, y) for x, y in arch(1.45, 2.3, rise=.6)]
    slab_on(m, "Inside", P, d, 0, .04)
    voussoirs(m, P, 2.2, 2.3, 1.45, .6, .4, "Trim", .22, 7)
    box(m, "Wood", .2, 4.6, 1.6, .16, 1.9, 2.9, ch=.03)                                # sliding door, open
    box(m, "Steel", .24, 3.6, 3.2, .1, 5.4, .1)
    for a in (-8.8, -4.3, 0, 4.4, 8.8):
        if a != 4.4:
            slab_on(m, "Brick", P, [(a - .35, 0), (a + .35, 0), (a + .35, 4.2), (a - .35, 4.2)], -.1, .28)
    for lo, hi in ((-9, .7), (3.7, 9)):
        slab_on(m, "Trim", P, [(lo, 0), (hi, 0), (hi, .5), (lo, .5)], -.1, .34)
    slab_on(m, "BrickDark", P, [(-9, 4.02), (9, 4.02), (9, 4.3), (-9, 4.3)], -.1, .2)
    bricks(m, P, -8.4, 8.4, .8, 3.9, 20, lambda a, z: min(abs(a - k) for k in (-6.4, -2.2, 2.2, 4.6, 6.4)) < 1.6)
    # gable ends, roof along Y: build the slopes turned a quarter
    for s in (-1, 1):
        prism(m, "Brick", [(-D, eave), (0, eave), (-D / 2, top)], s * (W / 2 - .5), s * W / 2, axis="y")
        for e in (0, -D):
            beam(m, "Trim", (e, s * (W / 2 - .2), eave + .05), (-D / 2, s * (W / 2 - .2), top + .12), .8, .2, ch=.05, up=(0, 0, 1))
    before = set(m.bm.verts)
    for e in (-1, 1):
        pitched(m, -W / 2 + .2, W / 2 - .2, e * D / 2, eave, 0, top, over=.5, strip=1.1)
    for v in set(m.bm.verts) - before:                                                 # (x, y) -> (y - D/2, x)
        v.co = Vector((v.co.y - D / 2, v.co.x, v.co.z))
    # lantern along the ridge
    box(m, "BrickDark", -D / 2, 0, top + .1, 2.6, 12.4, 1.3, ch=.03)
    for s in (-1, 1):
        for a in lines(-5.4, 5.4, 1.55):
            box(m, "Window", -D / 2 + s * 1.3, a, top + .32, .08, 1.15, .55, ch=.01)
    before = set(m.bm.verts)
    for e in (-1, 1):
        pitched(m, -6.5, 6.5, e * 1.5, top + .72, 0, top + 1.25, over=.25, strip=1.1)
    for v in set(m.bm.verts) - before:
        v.co = Vector((v.co.y - D / 2, v.co.x, v.co.z))
    # lean-to
    for x in (-.4, -4.5, -8.6):
        box(m, "Wood", x, 12.6, 1.35, .26, .26, 2.7)
        beam(m, "Wood", (x, 12.6, 2.0), (x, 11.8, 2.8), .16, .16)
        beam(m, "Wood", (x, 12.9, 2.7), (x, 8.9, 3.85), .2, .2)
    for i, (a, b) in enumerate(zip(lines(-9, .1, .95), lines(-9, .1, .95)[1:])):
        beam(m, "Roof", ((a + b) / 2, 13.1, 2.8 + .03 * (i % 2)), ((a + b) / 2, 8.95, 3.99 + .03 * (i % 2)), b - a - .03, .12, ch=.03)
    box(m, "Steel", .35, 2.2, 3.95, .7, .08, .08)
    rod(m, "Steel", (.7, 2.2, 3.95), (.7, 2.2, 3.7), .06, .3, n=8)
    rod(m, "Lamp", (.7, 2.2, 3.72), (.7, 2.2, 3.6), .17, .12, n=8)


@piece("WaterTower", "Tank TankDark Steel Trim Wood", seed=23)
def water_tower(m):
    legs = [(sx * 1.75, sy * 1.75) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    k = lambda z: 1 - .22 * z / 6
    for x, y in legs:
        box(m, "Trim", x, y, .15, .8, .8, .5)
        beam(m, "Steel", (x, y, .3), (x * k(6), y * k(6), 6), .26, .26, ch=.04, up=(0, 1, 0))
    for z0, z1 in ((.6, 3.1), (3.1, 5.7)):
        for i in range(4):
            a, b = legs[i], legs[(i + 1) % 4]
            for p, q in ((a, b), (b, a)):
                beam(m, "Steel", (p[0] * k(z0), p[1] * k(z0), z0), (q[0] * k(z1), q[1] * k(z1), z1), .07, .07)
            beam(m, "Steel", (a[0] * k(z1), a[1] * k(z1), z1), (b[0] * k(z1), b[1] * k(z1), z1), .16, .16)
    box(m, "Wood", 0, 0, 6.05, 4.3, 4.3, .22)
    n, z = 14, 6.16
    for i, (h, slot) in enumerate(((.95, "Tank"), (.95, "Tank"), (.95, "Tank"))):
        rod(m, slot, (0, 0, z + i * .95), (0, 0, z + (i + 1) * .95), 1.95, n=n)
        rod(m, "TankDark", (0, 0, z + (i + 1) * .95 - .09), (0, 0, z + (i + 1) * .95 + .05), 2.03, n=n)
    rod(m, "TankDark", (0, 0, z - .02), (0, 0, z + .12), 2.05, n=n)
    rod(m, "TankDark", (0, 0, z + 2.86), (0, 0, 9.85), 2.15, .3, n=n)
    rod(m, "Steel", (0, 0, 9.8), (0, 0, 10.0), .22, .12, n=8)
    for i in range(n):                                                                # rivets on the seams
        a = 2 * pi * (i + .5) / n
        for j in range(3):
            c = 1.95 * cos(pi / n) + .02
            box(m, "TankDark", cos(a) * c, sin(a) * c, z + .45 + .95 * j, .07, .07, .07, ch=.02)
    rod(m, "Steel", (1.7, 0, 6.6), (2.35, 0, 6.6), .2, n=8)                           # spout on its swivel
    beam(m, "Steel", (2.3, 0, 6.75), (3.3, 0, 4.6), .32, .32, ch=.08, up=(0, 1, 0))
    rod(m, "Trim", (3.25, 0, 4.7), (3.42, 0, 4.3), .22, .27, n=8)
    beam(m, "Steel", (1.9, 0, 8.6), (3.0, 0, 5.3), .04, .04, up=(0, 1, 0))
    for s in (-1, 1):                                                                 # ladder
        beam(m, "Steel", (-1.95, s * .25, .2), (-2.1, s * .25, 9.0), .06, .06, up=(0, 1, 0))
    for i in range(17):
        box(m, "Steel", -1.96 - .0085 * i, 0, .6 + .5 * i, .05, .5, .05, ch=.01)


@piece("Signal", "Steel Black Arm Off Trim", seed=7)
def signal(m):
    """Colour light signal as in the concept: concrete foot, lattice post, hooded three-lamp head toward +X."""
    box(m, "Trim", 0, 0, .12, .8, .8, .28, ch=.05)
    box(m, "Steel", 0, 0, .4, .5, .5, .35, ch=.05)
    for a in (-.13, .13):
        for b in (-.13, .13):
            box(m, "Steel", a, b, 2.05, .06, .06, 3.2, ch=.012)
    for k in range(7):
        s = 1 if k % 2 else -1
        for e in (-.13, .13):
            beam(m, "Steel", (e, -.13 * s, .6 + k * .43), (e, .13 * s, 1.03 + k * .43), .035, .035)
            beam(m, "Steel", (-.13 * s, e, .6 + k * .43), (.13 * s, e, 1.03 + k * .43), .035, .035, up=(0, 1, 0))
    box(m, "Steel", 0, 0, 3.7, .42, .42, .12)
    box(m, "Black", 0, 0, 4.35, .3, .62, 1.3, ch=.09)
    box(m, "Steel", 0, 0, 5.03, .4, .7, .08, ch=.02)
    for i, slot in enumerate(("Off", "Off", "Arm")):
        z = 3.95 + i * .4
        rod(m, slot, (.13, 0, z), (.19, 0, z), .13, n=10)
        for t in lines(-70, 70, 28):                                                  # hood
            a = radians(t + 90)
            beam(m, "Black", (.13, cos(a) * .165, z + sin(a) * .165), (.36, cos(a) * .165, z + sin(a) * .165), .03, .085, ch=.006, up=(0, cos(a + pi / 2), sin(a + pi / 2)))
    for i in range(8):
        box(m, "Steel", -.24, 0, .8 + .36 * i, .05, .34, .04, ch=.008)
    for s in (-1, 1):
        box(m, "Steel", -.24, s * .17, 2.1, .04, .04, 3.2, ch=.008)


@piece("Lamp", "Steel Lamp Trim", seed=7)
def lamp(m):
    box(m, "Trim", 0, 0, .15, .6, .6, .34, ch=.05)
    rod(m, "Steel", (0, 0, .3), (0, 0, 1.0), .16, .12, n=8)
    rod(m, "Steel", (0, 0, 1.0), (0, 0, 5.7), .09, .06, n=8)
    rod(m, "Steel", (0, 0, .98), (0, 0, 1.1), .15, n=8)
    beam(m, "Steel", (0, 0, 5.55), (1.1, 0, 5.9), .08, .08, up=(0, 1, 0))
    beam(m, "Steel", (0, 0, 4.9), (.6, 0, 5.7), .05, .05, up=(0, 1, 0))
    rod(m, "Steel", (1.1, 0, 5.98), (1.1, 0, 5.8), .08, .14, n=8)
    rod(m, "Steel", (1.1, 0, 5.82), (1.1, 0, 5.52), .15, .5, n=10)
    rod(m, "Lamp", (1.1, 0, 5.58), (1.1, 0, 5.4), .24, .16, n=8)


@piece("Fence", "Paling", seed=9)
def fence(m):
    for z in (.35, .88):
        box(m, "Paling", 0, .06, z, 4.0, .06, .12, ch=.015)
    for i in range(13):
        x = -2 + 4 * (i + .5) / 13
        h = 1.12 + m.rnd.uniform(-.05, .08)
        t = m.rnd.uniform(-.015, .015)
        w = .095
        prism(m, "Paling", [(x - w, 0), (x + w, 0), (x + w + t, h - .13), (x + t, h), (x - w + t, h - .13)], -.03, .03, axis="y")
    box(m, "Paling", -1.95, .1, .55, .1, .14, 1.2, ch=.02)
