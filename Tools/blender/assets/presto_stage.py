"""Hey Presto's theatre stage: floor, pit, water, footlights, steps, ropes and the magician's giant props.

Sizes come from the game's layout.json (Unreal axes, centimetres), so the meshes, the mock-up and the map agree.
Everything here is written in stage space: metres, x across, y NEGATIVE toward the audience, z up from the stage top.
Geo.done() flips y on the way out because the FBX import flips it back (docs/art-kit.md, "FBX flips Y").

The floor is one flat surface cut into planks, runners and gold lines (no layers, so nothing can flicker), and it
collides with exactly what is drawn. The other pieces are scenery; hidden walls in the map keep balls off them.
Concept: MinigameConcepts/10-hey-presto.jpg. The house round the stage is presto_house.py.
"""
import json, math, os, random
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
import kit_lib as K

LAYOUTS = [os.path.join(K.ROOT, "Tools", "hey_presto_layout.json"),
           os.path.join(K.ROOT, "Saved", "new_games", "hey-presto", "environment", "layout.json")]
LAY = json.load(open(next(p for p in LAYOUTS if os.path.exists(p)), encoding="utf-8"))
KIT = "/Game/BallMania/Art/Stylised/Kit/MI_Kit_"

EXTRA_COLOURS = {
    "PrestoBoardA": ((0.315, 0.142, 0.062), 0.06, 0.0, 0.8),
    "PrestoBoardB": ((0.262, 0.112, 0.047), 0.06, 0.0, 0.8),
    "PrestoBoardC": ((0.355, 0.168, 0.077), 0.06, 0.0, 0.8),
    "PrestoNosing": ((0.17, 0.062, 0.022), 0.08, 0.0, 0.85),
    "PrestoRunner": ((0.17, 0.020, 0.034), 0.10, 0.0, 1.0),
    "PrestoGoldLine": ((0.62, 0.30, 0.075), 0.0, 0.0, 0.7),
    "PrestoTrapRim": ((0.95, 0.45, 0.06), 0.0, 0.15, 0.6),
    "PrestoShaft": ((0.05, 0.03, 0.03), 0.1, 0.0, 1.0),
    "PrestoApron": ((0.035, 0.024, 0.03), 0.14, 0.0, 1.0),
    "PrestoWater": ((0.014, 0.125, 0.185), 0.05, 0.4, 0.3, (0.006, 0.09, 0.135)),
    "PrestoWaterLight": ((0.03, 0.21, 0.27), 0.0, 0.5, 0.3, (0.012, 0.14, 0.185)),
    "PrestoRail": ((0.112, 0.1, 0.135), 0.08, 0.0, 0.9),
    "PrestoPanel": ((0.045, 0.04, 0.095), 0.08, 0.0, 1.0),
    "PrestoBrass": ((0.46, 0.25, 0.03), 0.05, 0.0, 0.45),
    "PrestoLamp": ((1.0, 0.82, 0.42), 0.0, 5.0, 1.0, (1.0, 0.66, 0.24)),
    "PrestoHatBlack": ((0.016, 0.017, 0.024), 0.06, 0.0, 0.6),
    "PrestoRope": ((0.33, 0.01, 0.018), 0.04, 0.0, 0.9),
    "PrestoRibbon": ((0.62, 0.016, 0.022), 0.04, 0.0, 0.8),
    "PrestoCard": ((0.80, 0.76, 0.70), 0.03, 0.0, 0.8),
    "PrestoInk": ((0.014, 0.014, 0.018), 0.0, 0.0, 0.8),
}
VARIATION_SCALE = {"PrestoBoardA": 220, "PrestoBoardB": 220, "PrestoBoardC": 220, "PrestoRunner": 260}
COMPLEX = ["SM_Presto_Floor"]
NO_COLLISION = ["SM_Presto_Pit", "SM_Presto_PitWater", "SM_Presto_TrapWater", "SM_Presto_Footlight", "SM_Presto_LampGlow",
                "SM_Presto_Steps", "SM_Presto_RopePost", "SM_Presto_RopeSpan", "SM_Presto_Hat",
                "SM_Presto_CardHeart", "SM_Presto_CardSpade", "SM_Presto_CardDiamond", "SM_Presto_CardClub",
                "SM_Presto_Wand"]

# TUNE
FRAME = 0.62            # width of the burgundy frame round each panel
LINE = 0.10             # gold line
TRAP_BAND = (0.16, 0.42, 0.09)      # bright lip, burgundy, gold line round a trapdoor
PANEL = [(2.9, -4.75), (7.5, -4.05), (8.7, -2.5), (8.7, 2.1), (6.75, 4.55), (3.3, 4.55), (3.15, 1.6), (1.95, -1.9)]
RUNNER = [(3.3, -6.3), (2.5, -5.1), (1.2, -1.9), (2.35, 1.6), (1.45, 4.9), (1.45, 7.6)]
BOARD_LENGTH = (3.2, 6.5)


def pts(rows, s=1):
    return [(s * x / 100, y / 100) for x, y in rows]


# ---- mesh collector: every face says which way it looks, so nothing depends on guessed normals -------------------
def tri2(points):
    """Triangles covering a simple polygon given as 2D points."""
    r = delaunay_2d_cdt([Vector(p) for p in points], [], [list(range(len(points)))], 1, 1e-5)
    return [[tuple(r[0][i]) for i in f] for f in r[2]]


def inside(p, poly):
    x, y, hit = p[0], p[1], False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def offset(poly, d, closed=True):
    """Move each side of a polygon (or an open line) d metres to its outside (right of travel when closed is False)."""
    out, n = [], len(poly)
    sign = (1 if area(poly) > 0 else -1) if closed else 1
    for i in range(n):
        p = Vector(poly[i])
        a = (p - Vector(poly[i - 1])).normalized() if closed or i else None
        b = (Vector(poly[(i + 1) % n]) - p).normalized() if closed or i < n - 1 else None
        a, b = a or b, b or a
        na, nb = Vector((a.y, -a.x)) * sign, Vector((b.y, -b.x)) * sign
        out.append(tuple(p + (na + nb) * d / (1 + na.dot(nb))))
    return out


class Geo:
    def __init__(self, seed=1):
        self.faces, self.rnd = [], random.Random(seed)

    def add(self, points, slot, look):
        """One face. look: the direction it must be seen from."""
        points = [Vector(p) for p in points]
        if len(points) == 4:        # a bent quad becomes two clean facets
            n = (points[1] - points[0]).cross(points[2] - points[0])
            if n.length > 1e-9 and abs((points[3] - points[0]).dot(n.normalized())) > 1e-4:
                self.add(points[:3], slot, look)
                self.add([points[0], points[2], points[3]], slot, look)
                return
        n = Vector((0, 0, 0))
        for a, b in zip(points, points[1:] + points[:1]):
            n += a.cross(b)
        if n.length < 1e-8:
            return
        self.faces.append((points if n.dot(Vector(look)) > 0 else points[::-1], slot))

    def hull(self, points, slot, pick=None):
        """Convex solid. pick(normal) may name another slot for a face."""
        bm = bmesh.new()
        for p in points:
            bm.verts.new(p)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
        bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
        c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
        bm.normal_update()
        for f in bm.faces:
            look = f.calc_center_median() - c
            n = f.normal if f.normal.dot(look) > 0 else -f.normal
            self.add([v.co.copy() for v in f.verts], (pick and pick(n)) or slot, look)
        bm.free()

    def box(self, centre, size, slot, chamfer=0.03, matrix=None, pick=None, taper=1.0):
        h = [s / 2 for s in size]
        c = min(chamfer, *(v * 0.8 for v in h))
        out = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    k = taper if sz > 0 else 1.0
                    for i in range(3):
                        q = [h[j] - (0 if j == i else c) for j in range(3)]
                        out.append(Vector((sx * q[0] * k, sy * q[1] * k, sz * q[2])))
        c = Vector(centre)
        self.hull([(matrix @ p if matrix else p) + c for p in out], slot, pick)

    def prism(self, poly, z0, z1, slot, side=None, bottom=False):
        for t in tri2(poly):
            self.add([(x, y, z1) for x, y in t], slot, (0, 0, 1))
            if bottom:
                self.add([(x, y, z0) for x, y in t], side or slot, (0, 0, -1))
        self.skirt(poly, z0, z1, side or slot)

    def skirt(self, poly, z0, z1, slot, closed=True, inward=False):
        """Upright faces along a line. A closed polygon looks outward; an open line looks to the right of travel."""
        s = (1 if area(poly) > 0 else -1) if closed else 1
        s = -s if inward else s
        pairs = list(zip(poly, poly[1:] + poly[:1])) if closed else list(zip(poly, poly[1:]))
        for a, b in pairs:
            self.add([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], slot, ((b[1] - a[1]) * s, (a[0] - b[0]) * s, 0))

    def loft(self, rings, slot, caps=(True, True), matrix=None, slots=None):
        """Join rings of points that go round an axis. slots: one per band."""
        rings = [[Vector(p) for p in r] for r in rings]
        if matrix:
            rings = [[matrix @ p for p in r] for r in rings]
        mids = [sum(r, Vector()) / len(r) for r in rings]
        out = []                                        # (points, slot), all wound the same way round
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                out.append(([a[i], a[j], b[j], b[i]], slots[k] if slots else slot, True))
        for r, end, want in ((rings[0][::-1], 0, caps[0]), (rings[-1], -1, caps[1])):
            for i in range(1, len(r) - 1):
                out.append(([r[0], r[i], r[i + 1]], slots[end] if slots else slot, want))
        o = mids[0]                                     # the enclosed volume says which way is out
        vol = sum((q[0] - o).cross(q[i] - o).dot(q[i + 1] - o) for q, _, _ in out for i in range(1, len(q) - 1))
        for q, s, want in out:
            if want:
                self.wound(q if vol > 0 else q[::-1], s)

    def wound(self, q, slot):
        """A face already wound the right way; bent quads split."""
        if len(q) == 4:
            n = (q[1] - q[0]).cross(q[2] - q[0])
            if n.length < 1e-9 or abs((q[3] - q[0]).dot(n.normalized())) > 1e-4:
                self.wound([q[0], q[1], q[2]], slot)
                self.wound([q[0], q[2], q[3]], slot)
                return
        if sum((a.cross(b) for a, b in zip(q, q[1:] + q[:1])), Vector()).length > 1e-8:
            self.faces.append((q, slot))

    def sheet(self, rows, slot, look, pick=None):
        """A grid of points as a one-sided sheet."""
        for r, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(len(a) - 1):
                self.add([a[i], a[i + 1], b[i + 1], b[i]], pick(r, i) if pick else slot, look)

    def flat(self, z, outline, classify, lines, extra=()):
        """The flat top: cut by every line, then each triangle takes the slot at its middle (None leaves a hole)."""
        verts, edges = [], []
        for line in [outline + outline[:1]] + lines:
            for a, b in zip(line, line[1:]):
                edges.append((len(verts), len(verts) + 1))
                verts += [Vector(a), Vector(b)]
        verts += [Vector(p) for p in extra]
        v, _, f = delaunay_2d_cdt(verts, edges, [], 0, 1e-5)[:3]
        for t in f:
            c = sum((v[i] for i in t), Vector((0, 0))) / 3
            slot = classify(c) if inside(c, outline) else None
            if slot:
                self.add([(v[i].x, v[i].y, z) for i in t], slot, (0, 0, 1))

    def move(self, start, matrix):
        """Transform every face added since `start` (len(geo.faces) then)."""
        self.faces[start:] = [([matrix @ p for p in f], s) for f, s in self.faces[start:]]

    def done(self, name, slots):
        """Weld, flip y for the FBX trip and hand over a kit object."""
        m = K.Mesh(name, slots)
        seen, made = {}, set()
        for points, slot in self.faces:
            vs = []
            for p in points:
                key = (round(p.x, 4), round(p.y, 4), round(p.z, 4))
                if key not in seen:
                    seen[key] = m.bm.verts.new((p.x, -p.y, p.z))
                if seen[key] not in vs:
                    vs.append(seen[key])
            tag = frozenset(vs)
            size = sum((a.co.cross(b.co) for a, b in zip(vs, vs[1:] + vs[:1])), Vector()).length
            if len(vs) < 3 or tag in made or size < 4e-6:
                continue
            made.add(tag)
            m.face(vs[::-1], slot)
        return m.finish(triangulate=True, recalc=False)


def ring(n, r, z, c=(0, 0), turn=0.0, squash=1.0):
    return [(c[0] + r * math.cos(turn + math.tau * i / n), c[1] + r * squash * math.sin(turn + math.tau * i / n), z)
            for i in range(n)]


ASSETS = []


def asset(assets, name, slots):
    """Register a function that fills a Geo. slots: slot name -> kit colour."""
    def wrap(fn):
        full = "SM_Presto_" + name

        def build():
            g = Geo(sum(map(ord, name)))
            fn(g)
            return [g.done(full, slots)]
        assets.append(K.Asset(full, build, {s: c if c.startswith("/") else KIT + c for s, c in slots.items()}))
        return fn
    return wrap


# ---- floor --------------------------------------------------------------------------------------------------------
FRONT = pts(LAY["stage"]["front_edge"])
HALF, BACK, NOSE = (LAY["stage"][k] / 100 for k in ("half_width", "back", "nosing"))
TRAPS = pts(LAY["trapdoors"]["centres"])
TRAP_R = LAY["trapdoors"]["radius"] / 100
WATER = LAY["tank"]["water_z"] / 100
HOUSE = LAY["tank"]["house_floor_z"] / 100
OUTLINE = [(-HALF, FRONT[-1][1]), *FRONT[::-1], (HALF, FRONT[0][1]), (HALF, BACK), (-HALF, BACK)]


def octagon(c, apothem):
    r = apothem / math.cos(math.pi / 8)
    return [(c[0] + r * math.cos(math.pi / 8 + math.tau * i / 8), c[1] + r * math.sin(math.pi / 8 + math.tau * i / 8))
            for i in range(8)]


def cross_points(a, b, lines):
    """Where segment ab meets any of the lines, as distances 0..1 along it."""
    out, a, d = [], Vector(a), Vector(b) - Vector(a)
    for line in lines:
        for p, q in zip(line, line[1:]):
            p, e = Vector(p), Vector(q) - Vector(p)
            k = d.x * e.y - d.y * e.x
            if abs(k) > 1e-9:
                w = p - a
                t, u = (w.x * e.y - w.y * e.x) / k, (w.x * d.y - w.y * d.x) / k
                if 1e-6 < t < 1 - 1e-6 and -1e-6 <= u <= 1 + 1e-6:
                    out.append(t)
    return out


@asset(ASSETS, "Floor", dict(BoardA="PrestoBoardA", BoardB="PrestoBoardB", BoardC="PrestoBoardC",
                             Runner="PrestoRunner", GoldLine="PrestoGoldLine", TrapRim="PrestoTrapRim",
                             Nosing="PrestoNosing", Shaft="PrestoShaft"))
def floor(g):
    mirror = lambda poly: [(-x, y) for x, y in poly]
    panels = [PANEL, mirror(PANEL)]
    rings_p = [(d, s) for d, s in ((0, None), (LINE, "GoldLine"), (LINE + FRAME, "Runner"), (2 * LINE + FRAME, "GoldLine"))]
    lip, band, line = TRAP_BAND
    rings_t = [(0, "hole"), (lip, "TrapRim"), (lip + band, "Runner"), (lip + band + line, "GoldLine")]
    zones = []          # first match wins: (polygon, slot); slot None means boards
    for c in TRAPS:
        zones += [(octagon(c, TRAP_R + d), s) for d, s in rings_t]
    for d, s in rings_p:
        zones += [(offset(p, d) if d else p, s) for p in panels]
    centre = RUNNER + mirror(RUNNER)[::-1]
    zones += [(centre, "Runner"), (offset(centre, LINE), "GoldLine")]

    inner = offset(FRONT, -NOSE, closed=False)
    if inner[2][1] < FRONT[2][1]:       # travel runs from +x to -x, so its right side is the audience or the stage
        inner = offset(FRONT, NOSE, closed=False)
    inner[0], inner[-1] = (FRONT[0][0], FRONT[0][1] + NOSE), (FRONT[-1][0], FRONT[-1][1] + NOSE)
    nose_line = [(HALF, FRONT[0][1] + NOSE), *inner, (-HALF, FRONT[0][1] + NOSE)]
    nose_poly = nose_line + [(-HALF, FRONT[-1][1]), *FRONT[::-1], (HALF, FRONT[0][1])]
    # the runner's outline runs past the nosing, so cut every zone line there
    top = nose_line[::-1] + [(HALF, BACK), (-HALF, BACK)]
    borders = [p + p[:1] for p, _ in zones] + [nose_line]

    def zone(c):
        if inside(c, nose_poly):
            return "Nosing"
        return next((s for p, s in zones if inside(c, p)), None)

    def cut(line, keep):
        out = []
        for a, b in zip(line, line[1:]):
            t = sorted({0.0, 1.0, *cross_points(a, b, borders)})
            for u, v in zip(t, t[1:]):
                p, q = Vector(a).lerp(Vector(b), u), Vector(a).lerp(Vector(b), v)
                if (q - p).length > 1e-4 and keep(p.lerp(q, 0.5)):
                    out.append([tuple(p), tuple(q)])
        return out

    lines = [nose_line]
    for i, (p, s) in enumerate(zones):
        lines += cut(p + p[:1], lambda c, i=i: inside(c, top) and not any(inside(c, q) for q, _ in zones[:i]))
    # planks: rows across the stage, joints staggered at random
    w, y0 = LAY["stage"]["plank"] / 100, FRONT[2][1]
    rows, k = [], 0
    while y0 + k * w < BACK:
        x, joints, tones = -HALF - g.rnd.uniform(0, 3), [], []
        while x < HALF:
            joints.append(x)
            t = g.rnd.choice([t for t in "ABC" if not tones or t != tones[-1]])
            tones.append(t)
            x += g.rnd.uniform(*BOARD_LENGTH)
        rows.append((joints, tones))
        k += 1
    is_board = lambda c: inside(c, top) and zone(c) is None
    for k, (joints, _) in enumerate(rows):
        y = y0 + k * w
        lines += cut([(-HALF, y), (HALF, y)], is_board)
        for x in joints:
            if -HALF < x < HALF:
                lines += cut([(x, y), (x, min(y + w, BACK))], is_board)

    def classify(c):
        s = zone(c)
        if s == "hole":
            return None
        if s:
            return s
        joints, tones = rows[min(len(rows) - 1, max(0, int((c[1] - y0) / w)))]
        return "Board" + tones[max(i for i, x in enumerate(joints) if x <= c[0])]

    g.flat(0, OUTLINE, classify, lines)
    drop = LAY["stage"]["apron_height"] / 100
    edge = [(HALF, FRONT[0][1]), *FRONT, (-HALF, FRONT[-1][1])]
    if FRONT[0][0] > 0:
        edge = edge[::-1]           # travelling +x, the right of travel is the audience
    g.skirt(edge, -drop, 0, "Nosing", closed=False)
    back_in = offset(edge, -0.16, closed=False)
    for a, b, c, d in zip(edge, edge[1:], back_in[1:], back_in):
        g.add([(*a, -drop), (*b, -drop), (*c, -drop), (*d, -drop)], "Nosing", (0, 0, -1))
    for c in TRAPS:
        o = octagon(c, TRAP_R)
        g.skirt(o, -0.2, 0, "TrapRim", inward=True)
        g.skirt(o, -1.9, -0.2, "Shaft", inward=True)


# ---- pit ----------------------------------------------------------------------------------------------------------
RAIL = pts(LAY["tank"]["rail_inner"])[::-1]        # from -x to +x


@asset(ASSETS, "Pit", dict(Apron="PrestoApron", Rail="PrestoRail", Panel="PrestoPanel"))
def pit(g):
    """The dark wall under the stage front and the railing round the pit."""
    front = offset(FRONT[::-1], -0.16, closed=False)
    top, low = -LAY["stage"]["apron_height"] / 100, HOUSE
    rows = []
    for z in (top, top - 0.75, low):       # big faceted slabs, as in the concept
        row = []
        for a, b in zip(front, front[1:]):
            n = max(1, round((Vector(b) - Vector(a)).length / 2.1))
            for i in range(n):
                p = Vector(a).lerp(Vector(b), i / n)
                j = 0 if z == top else 0.16
                row.append((p.x + g.rnd.uniform(-j, j) * 2, p.y + g.rnd.uniform(0, j), z))
        row.append((*front[-1], z))
        rows.append(row)
    g.sheet(rows, "Apron", (0, -1, 0))
    w, zt = LAY["tank"]["rail_width"] / 100, LAY["tank"]["rail_top_z"] / 100
    line = [(RAIL[0][0], RAIL[0][1]), *RAIL[1:-1], RAIL[-1]]
    out = lambda d: offset(line, d, closed=False)
    # section, from the water up over the coping and down to the house floor: (distance out, height, slot)
    sec = [(0, HOUSE), (0, zt - 0.62), (0.05, zt - 0.62), (0.05, zt - 0.2), (0, zt - 0.2), (-0.05, zt - 0.14), (-0.05, zt - 0.05),
           (0, zt), (w, zt), (w + 0.05, zt - 0.05), (w + 0.05, zt - 0.2), (w - 0.06, zt - 0.26), (w - 0.06, HOUSE + 0.34),
           (w + 0.02, HOUSE + 0.28), (w + 0.02, HOUSE)]
    slots = ["Panel", "Rail", "Panel", "Rail", "Rail", "Rail", "Rail", "Rail", "Rail", "Rail", "Rail", "Panel", "Rail", "Rail"]
    for (a, b), s in zip(zip(sec, sec[1:]), slots):
        la, lb = out(a[0]), out(b[0])
        for i in range(len(line) - 1):
            d = Vector(line[i + 1]) - Vector(line[i])
            across = Vector((d.y, -d.x)).normalized()
            t, h = b[0] - a[0], b[1] - a[1]             # section travel: outward t, up h; its left side is the outside
            look = Vector((across.x * -h, across.y * -h, t))
            g.add([(*la[i], a[1]), (*la[i + 1], a[1]), (*lb[i + 1], b[1]), (*lb[i], b[1])], s, look)
    for i in (0, -1):                                    # the two ends, against the stage corners
        for t in tri2(sec):
            g.add([(*out(d)[i], z) for d, z in t], "Rail", (0, 1, 0))


def water(g, poly, wave, step, z=0.0):
    """Faceted water: one sheet with a few triangles picked out in the lighter colour."""
    x0, x1 = min(p[0] for p in poly), max(p[0] for p in poly)
    y0, y1 = min(p[1] for p in poly), max(p[1] for p in poly)
    grid, j = [], 0
    y = y0 + step / 2
    while y < y1:
        x = x0 + step * (0.5 if j % 2 else 1.0)
        while x < x1:
            p = (x + g.rnd.uniform(-.3, .3) * step, y + g.rnd.uniform(-.25, .25) * step)
            if inside(p, poly) and all(min(abs(Vector(p).x - q[0]) + abs(Vector(p).y - q[1]) for q in poly) > 0.2 for _ in (0,)):
                grid.append(p)
            x += step
        y += step * 0.8
        j += 1
    verts = [Vector(p) for p in poly + grid]
    n = len(poly)
    v, _, f = delaunay_2d_cdt(verts, [(i, (i + 1) % n) for i in range(n)], [], 0, 1e-5)[:3]
    h = [0 if i < n else g.rnd.uniform(-wave, wave) for i in range(len(v))]
    for t in f:
        c = sum((v[i] for i in t), Vector((0, 0))) / 3
        if inside(c, poly):
            g.add([(v[i].x, v[i].y, z + h[i]) for i in t], "Light" if g.rnd.random() < 0.22 else "Water", (0, 0, 1))


WATER_SLOTS = dict(Water="PrestoWater", Light="PrestoWaterLight")


@asset(ASSETS, "PitWater", WATER_SLOTS)
def pit_water(g):
    front = offset(FRONT[::-1], -0.4, closed=False)     # runs in behind the dark wall, so no gap can show
    water(g, front + RAIL[::-1][1:-1] and [*front, *offset(RAIL, 0.02, closed=False)[::-1]], 0.07, 1.15)


@asset(ASSETS, "TrapWater", WATER_SLOTS)
def trap_water(g):
    water(g, octagon((0, 0), TRAP_R + 0.05), 0.05, 0.62)


# ---- fittings -----------------------------------------------------------------------------------------------------
@asset(ASSETS, "Footlight", dict(Brass="PrestoBrass", Lamp="PrestoLamp"))
def footlight(g):
    """Shell-shaped brass hood on a bracket. Origin on the stage's front edge; the stage is toward +y. The top stays
    2 cm under the boards, so it can't trip a ball."""
    y = -0.34
    g.box((0, -0.1, -0.52), (0.24, 0.24, 0.07), "Brass", 0.02)
    turn = math.pi / 7
    def band(r, z, dy=0.0, tilt=0.0):
        return [(x, yy, z + tilt * (y - yy)) for x, yy, _ in ring(7, r, 0, (0, y + dy), turn)]
    g.loft([band(.37, -.54), band(.39, -.49), band(.29, -.46)], "Brass")
    g.loft([band(.235, -.47), band(.29, -.33), band(.27, -.16, -.02, .12), band(.15, -.075, -.05, .2)], "Brass", caps=(False, True))
    g.add([(-.15, y + .285, -.36), (.15, y + .285, -.36), (.12, y + .235, -.12), (-.12, y + .235, -.12)], "Lamp", (0, 1, .1))


@asset(ASSETS, "LampGlow", dict(Glow="/Game/BallMania/Minigames/HeyPresto/M_HP_LampGlow"))
def lamp_glow(g):
    """The fan of light a footlight throws over the boards: one see-through sheet 3 cm up, faded by its material.
    Same origin as the footlight."""
    g.add([(-.16, 0, .03), (.16, 0, .03), (.75, 1.9, .03), (-.75, 1.9, .03)], "Glow", (0, 0, 1))


@asset(ASSETS, "Steps", dict(BoardA="PrestoBoardA", Riser="PrestoNosing"))
def steps(g):
    """Flight down from the stage to the house floor. Origin at the top edge's middle; goes toward -y. 3.5 m wide."""
    n, run, w = 7, 0.42, 3.5
    rise = -HOUSE / n
    for i in range(1, n):
        z, y = -rise * i, -run * (i - 1)
        g.box((0, y - (run + .06) / 2, z - 0.05), (w, run + 0.06, 0.1), "BoardA", 0.02)
        g.add([(-w/2 + .04, y, z - 0.1 - rise), (w/2 - .04, y, z - 0.1 - rise), (w/2 - .04, y, z + rise - .1), (-w/2 + .04, y, z + rise - .1)], "Riser", (0, -1, 0))
    g.add([(-w/2 + .04, -run * (n - 1), HOUSE), (w/2 - .04, -run * (n - 1), HOUSE), (w/2 - .04, -run * (n - 1), HOUSE + rise - .1),
           (-w/2 + .04, -run * (n - 1), HOUSE + rise - .1)], "Riser", (0, -1, 0))
    for s in (-1, 1):
        x = s * (w / 2 + 0.11)
        L = run * (n - 1) + 0.12
        prof = [(0, 0.02), (0, HOUSE), (-L, HOUSE), (-L, HOUSE + rise + 0.02), (-L + 0.1, HOUSE + rise + 0.08)]
        for dx, look in ((-0.11, -1), (0.11, 1)):
            for t in tri2(prof):
                g.add([(x + dx, y, z) for y, z in t], "Riser", (look, 0, 0))
        c = Vector((x, -L / 2, HOUSE / 2))
        for a, b in zip(prof, prof[1:] + prof[:1]):
            q = [(x - .11, *a), (x + .11, *a), (x + .11, *b), (x - .11, *b)]
            g.add(q, "Riser", sum((Vector(p) for p in q), Vector()) / 4 - c)


@asset(ASSETS, "RopePost", dict(Brass="PrestoBrass"))
def rope_post(g):
    """Brass stanchion, 1 m."""
    prof = [(0.21, 0), (0.21, 0.05), (0.09, 0.12), (0.05, 0.2), (0.045, 0.78), (0.08, 0.82), (0.045, 0.87), (0.1, 0.93), (0.1, 0.99), (0.03, 1.05)]
    g.loft([ring(8, r, z) for r, z in prof], "Brass", caps=(False, True))


@asset(ASSETS, "RopeSpan", dict(Rope="PrestoRope", Brass="PrestoBrass"))
def rope_span(g):
    """Sagging velvet rope, 2 m along x from the origin; scale x to fit."""
    n, rings_ = 8, []
    for i in range(n + 1):
        t = i / n
        z = 0.8 - 0.30 * 4 * t * (1 - t)
        slope = -0.30 * 4 * (1 - 2 * t) / 2
        up = Vector((-slope, 0, 1)).normalized()
        rings_.append([Vector((2 * t, 0, z)) + (Vector((0, 1, 0)) * math.cos(a) + up * math.sin(a)) * 0.055
                       for a in (math.tau * k / 6 for k in range(6))])
    g.loft(rings_, "Rope")
    for i, a in ((0, 0), (n, 1)):
        c = sum(rings_[i], Vector()) / 6
        g.box(c + Vector((0.06 if i == 0 else -0.06, 0, 0)), (0.12, 0.15, 0.15), "Brass", 0.04)


@asset(ASSETS, "Hat", dict(Felt="PrestoHatBlack", Ribbon="PrestoRibbon"))
def hat(g):
    """Giant top hat, 1.9 m tall, 2.4 m across the brim, standing on its brim."""
    n = 14
    def brim(r, z, curl):       # sides curl up a little
        return [(x, y, z + curl * (x / r) ** 2) for x, y, _ in ring(n, r, 0, turn=0.13, squash=0.94)]
    body = [(0.72, 0.17), (0.70, 0.20), (0.715, 0.50), (0.665, 0.50), (0.69, 1.1), (0.80, 1.66), (0.86, 1.86), (0.80, 1.92)]
    rings_ = [brim(0.95, 0.0, 0), brim(1.17, 0.03, 0.13), brim(1.2, 0.11, 0.15), brim(0.78, 0.17, 0.0)]
    rings_ += [ring(n, r, z, turn=0.13, squash=0.94) for r, z in body]
    slots = ["Felt"] * 4 + ["Ribbon"] * 3 + ["Felt"] * 4
    g.loft(rings_, "Felt", caps=(False, True), slots=slots)


@asset(ASSETS, "Wand", dict(Felt="PrestoHatBlack", Tip="PrestoCard"))
def wand(g):
    """Magic wand, 3.2 m along x, resting on the floor. Origin under its middle."""
    r = 0.12
    xs = [(-1.6, .8), (-1.57, 1.0), (-1.13, 1.0), (-1.13, .86), (1.13, .86), (1.13, 1.0), (1.57, 1.0), (1.6, .8)]
    rings_ = [[(x, y * k, z * k + r) for y, z, _ in ((a[0], a[1], 0) for a in ring(8, r / math.cos(math.pi / 8), 0, turn=math.pi / 8))]
              for x, k in xs]
    g.loft(rings_, "Felt", slots=["Tip"] * 3 + ["Felt"] + ["Tip"] * 3)


# ---- playing cards ------------------------------------------------------------------------------------------------
def blob_circle(c, r, n=9, a0=0.0):
    return [(c[0] + r * math.cos(a0 + math.tau * i / n), c[1] + r * math.sin(a0 + math.tau * i / n)) for i in range(n)]


def half(points):
    """Mirror the right half of a pip, given bottom to top."""
    return points + [(-x, y) for x, y in points[::-1] if abs(x) > 1e-6]


STEM = half([(0.21, -0.52), (0.07, -0.34), (0.05, -0.05)])
PIPS = {
    "Heart": ("Ribbon", [half([(0, -0.5), (0.3, -0.17), (0.47, 0.08), (0.47, 0.3), (0.33, 0.44), (0.15, 0.43), (0, 0.26)])]),
    "Diamond": ("Ribbon", [half([(0, -0.55), (0.2, -0.26), (0.38, 0), (0.2, 0.26), (0, 0.55)])]),
    "Spade": ("Ink", [half([(0, -0.2), (0.13, -0.33), (0.31, -0.34), (0.45, -0.2), (0.45, 0.0), (0.28, 0.24), (0, 0.55)]), STEM]),
    "Club": ("Ink", [blob_circle((0, 0.28), 0.235, 9, 0.17), blob_circle((-0.27, -0.12), 0.235, 9), blob_circle((0.27, -0.12), 0.235, 9),
                     [(-0.13, -0.16), (0.13, -0.16), (0.1, 0.2), (-0.1, 0.2)], STEM]),
}


def card(suit):
    slot, shapes = PIPS[suit]

    def make(g):
        """1.75 x 2.45 m, leaning back 11 degrees on a strut. Origin on the floor under the front edge; faces -y."""
        w, h, r, t = 1.75, 2.45, 0.17, 0.07
        o = []
        for cx, cy, a in ((w/2 - r, r, -90), (w/2 - r, h - r, 0), (-w/2 + r, h - r, 90), (-w/2 + r, r, 180)):
            o += [(cx + r * math.cos(math.radians(a + d)), cy + r * math.sin(math.radians(a + d))) for d in (0, 45, 90)]
        k = 1.06
        shapes_ = [[(x * k, y * k + h / 2) for x, y in s] for s in shapes]
        top = Geo()
        top.flat(0, o, lambda c: slot if any(inside(c, s) for s in shapes_) else "Card", [s + s[:1] for s in shapes_])
        lean = math.radians(11)
        up, back = Vector((0, math.sin(lean), math.cos(lean))), Vector((0, math.cos(lean), -math.sin(lean)))
        at = lambda x, y, d: Vector((x, 0, 0)) + up * y + back * d + Vector((0, 0, 0.012))
        for f, s in top.faces:
            g.add([at(p.x, p.y, 0) for p in f], s, -back)
            g.add([at(p.x, p.y, t) for p in f], "Card", back)
        for a, b in zip(o, o[1:] + o[:1]):
            mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - h / 2))
            g.add([at(*a, 0), at(*b, 0), at(*b, t), at(*a, t)], "Card", up * mid.y + Vector((mid.x, 0, 0)))
        foot, head = Vector((0, 1.05, 0.03)), at(0, 1.55, t + 0.03)
        for s in (-1, 1):
            c = Vector((s * 0.45, 0, 0))
            g.loft([[c + p + Vector((dx, 0, dz)) for dx, dz in ((-.05, -.03), (.05, -.03), (.05, .03), (-.05, .03))]
                    for p in (foot, head)], "Strut")
    return make


for _suit in PIPS:
    asset(ASSETS, "Card" + _suit, {"Card": "PrestoCard", PIPS[_suit][0]: "Presto" + PIPS[_suit][0], "Strut": "PrestoNosing"})(card(_suit))
