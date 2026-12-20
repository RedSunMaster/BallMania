"""High and Dry: a beach cove at low tide (docs/minigames/high-and-dry.md, Art section).

Only the pieces the general prop library does not already have. Reused instead (see the report / spec):
  SM_Beach_Starfish (props_beach), SM_Beach_Mound_A as the crumble pile, SM_Vista_SeaHorizon as the sea,
  SM_Crag_Wall_Tall as the cliff, SM_Duel_Palm / SM_Duel_Island out at sea.

The sea is toward -X and the shore (where players stand and look from) toward +X. X and Z are the same in Blender
and Unreal; FBX flips Y, so anything that must travel +Y in Unreal is built toward -Y here.

Playing pieces (COMPLEX: they collide with the visual mesh, so every top is flat, closed and exactly at its height;
the UCX hulls are a fallback only):
  * SM_Beach_Flats       50 (X) x 45 (Y) m sand slab, 1 m thick, top exactly flat at z 0. Wet band 8 m deep along the
                         sea (-X) edge and a few drawn ripples, all cut into the top (coplanar, not raised).
                         Origin at the centre of the top. Arena x runs -2500..+2000, so place it at arena x -250.
  * SM_Beach_Post        groyne post, 8 facets, 0.8 m across, top at 1.5 m, 1 m buried, rope ring, "1" on the top and
                         on the +X and -X faces. Origin at sand level.
  * SM_Beach_Mound       sand heap, 10 facets, base 3 m across, flat top 1.1 m across at 1.5 m, sides 58 degrees,
                         "1" on the top and on the +X and -X slopes, a shell on the +Y slope. Origin at sand level.
  * SM_Beach_Castle      12-sided keep 1.6 m across with a flat top at 3.0 m; step 1.6 (Y) x 0.8 (X) m at 1.5 m on
                         the +X side (x 0.8..1.6). "3" on the keep top and four sides, "1" on the step. Crenels are
                         flush with the top (the notches drop 15 cm outside the 1.6 m top), so the top stays flat.
                         The flag pole leans out from the -X/+Y wall so it never crosses the top. Origin at sand level.
  * SM_Beach_Tower       lifeguard tower: deck 1.8 x 1.8 m at 4.5 m, four splayed legs, rails 1 m high on three
                         sides, OPEN SIDE toward Blender +Y = Unreal -Y. "5" on the deck and on a red board over the
                         back rail, flag, lifebuoy. Origin on the sand at the centre of the legs.
  * SM_Beach_TowerRamp   1.6 m wide, rising 4.5 m over 15 m. Built rising toward -Y, so it travels +Y in Unreal.
                         Origin at the centre of the LOW end. With both unrotated, put the ramp at tower + (0, -1590, 0)
                         Unreal cm and its high end meets the deck's open side. Ropes hang on the sides below the
                         deck, so nothing rails the top (a ball can be shoved off).
Scenery and markers (NO_COLLISION):
  * SM_Beach_RopeBarrier two posts and two sagging ropes, 2 m wide along X (across a ramp that runs along Y).
                         Origin at the centre, sand level.
  * SM_Beach_WaveCrest   curling wave lip, 50 m long along Y, 3 m tall, curling toward +X (the shore), foam on the
                         lip. Origin at the centre of its base.
  * SM_Beach_Headland    rock arm 20 m long from the shore end (origin, x 0) out toward -X, 6 m tall at the shore
                         end tapering to the sea, grass on the high tops. Origin at the shore end, sand level.
  * SM_Beach_Bucket      giant bucket and spade, 1.2 m tall. Origin at its foot.

Heights the game mode uses (cm above the sand): post, mound and step tops 150, keep top 300, tower deck 450.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


SAND, SAND_WET = mi("Sand"), mi("SandWet")
WOOD, WOOD_DARK, ROPE = mi("DockWood"), mi("DockWoodDark"), mi("Rope")
WHITE, RED, FLAG_RED, BLUE = mi("MilkWhite"), mi("CandyRed"), mi("DuelRed"), mi("DuelBlue")
CASTLE, CASTLE_DARK = mi("BeachCastle"), mi("BeachCastleDark")
SEA, FOAM = mi("BeachSea"), mi("BeachFoam")
ROCK, ROCK_DARK, GRASS = mi("BeachRock"), mi("BeachRockDark"), mi("IslandGrass")

# New instances (the importer makes them with these values).
# (linear colour, variation, glow strength, roughness[, glow colour])
EXTRA_COLOURS = {
    "BeachCastle": ((0.85, 0.72, 0.5), 0.12, 0.0, 1.0),
    "BeachCastleDark": ((0.55, 0.42, 0.28), 0.1, 0.0, 1.0),
    "BeachDoomed": ((1.0, 0.45, 0.1), 0.0, 0.3, 1.0, (1.0, 0.4, 0.08)),
    "BeachStar": ((1.0, 0.75, 0.15), 0.0, 1.5, 1.0, (1.0, 0.6, 0.1)),
    "BeachSea": ((0.05, 0.45, 0.45), 0.08, 0.0, 0.4),
    "BeachShallow": ((0.3, 0.75, 0.7), 0.08, 0.0, 0.4),
    "BeachFoam": ((0.92, 0.95, 0.95), 0.0, 0.2, 1.0, (0.92, 0.95, 0.95)),
    "BeachRock": ((0.45, 0.4, 0.38), 0.2, 0.15, 1.0, (0.45, 0.4, 0.38)),
    "BeachRockDark": ((0.25, 0.22, 0.22), 0.15, 0.0, 1.0),
}

# Preview colours only, for instances that already exist in the editor (not read by the importer).
_PREVIEW_ONLY = {
    "SandWet": (0.5, 0.36, 0.2), "DockWood": (0.5, 0.3, 0.13), "DockWoodDark": (0.2, 0.11, 0.05),
    "MilkWhite": (0.95, 0.95, 0.92), "DuelRed": (0.8, 0.07, 0.06), "DuelBlue": (0.08, 0.25, 0.85),
    "IslandGrass": (0.25, 0.55, 0.1),
}
try:
    import props_palette as _pp
    for _k, _v in _PREVIEW_ONLY.items():
        _pp.EXISTING.setdefault(_k, _v)
except Exception:
    pass

# TUNE ---------------------------------------------------------------------------------------------------------------
NUM_LIFT = 0.01                 # painted numbers sit this far off their surface (m)

FLATS_X, FLATS_Y, FLATS_T = 50.0, 45.0, 1.0
WET_W = 8.0                     # wet band depth from the sea edge
RIPPLES = 7                     # drawn ripple lines in the dry sand
RIPPLE_HALF = 0.2              # half width of a ripple mark at its fattest
FLATS_COLS = 36                 # strips across Y

PERCH_H = 1.5                   # post, mound and step tops
POST_R, POST_BURIED = 0.4, 1.0
MOUND_BASE_R, MOUND_TOP_R = 1.5, 0.55
KEEP_R, KEEP_H = 0.8, 3.0
STEP_X0, STEP_X1, STEP_HALF_Y = 0.8, 1.6, 0.8
CRENEL_DROP, CRENEL_OUT = 0.15, 0.12

DECK_H, DECK_HALF = 4.5, 0.9
RAIL_H = 1.0
LEG_SPLAY = 1.25                # legs' feet at +-this
RAMP_W, RAMP_RUN, RAMP_RISE = 1.6, 15.0, 4.5
RAMP_SOLID = True               # False = open trestle a ball can roll under

WAVE_LEN, WAVE_H = 50.0, 3.0
HEAD_LEN, HEAD_H = 20.0, 6.0


# ---- helpers -------------------------------------------------------------------------------------------------------
def hull(m, pts, slot):
    """Convex hull of points as part of the mesh."""
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    faces = [f for f in ret["geom"] if isinstance(f, bmesh.types.BMFace) and f.is_valid]
    for f in faces:
        f.material_index = m.slots.index(slot)
    return faces


def ngon(n, r, z, rot=0.0, c=(0.0, 0.0), rnd=None, jit=0.0, keep=()):
    """n-gon ring; rot in degrees. Points whose index is in `keep` are not jittered."""
    out = []
    for i in range(n):
        a = math.radians(rot + 360.0 * i / n)
        j = rnd.uniform(-jit, jit) if (rnd and jit and i not in keep) else 0.0
        out.append((c[0] + (r + j) * math.cos(a), c[1] + (r + j) * math.sin(a), z))
    return out


def loft(m, n, rows, rot=0.0, c=(0.0, 0.0), rnd=None, top=None, keep=()):
    """Stack of n-gon rings. rows = (radius, z, slot[, jitter]): slot paints the band BELOW that row (and the
    bottom cap for the first row). The top cap takes `top` or the last row's slot. Returns the rings."""
    rings = []
    for row in rows:
        r, z, slot = row[:3]
        jit = row[3] if len(row) > 3 else 0.0
        rings.append(add_ring(m, ngon(n, r, z, rot, c, rnd, jit, keep)))
    m.face(rings[0], rows[0][2])
    for i in range(1, len(rings)):
        bridge(m, rings[i - 1], rings[i], rows[i][2])
    m.face(rings[-1][::-1], top or rows[-1][2])
    return rings


def beam(m, a, b, r, slot, n=4, phase=45.0, ref=(0, 0, 1)):
    """Straight bar between two points (n = 4 gives a square section with flat sides)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    ref = Vector(ref)
    if abs(d.dot(ref)) > 0.95:
        ref = Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u)
    ra, rb = [], []
    for i in range(n):
        t = math.radians(phase + 360.0 * i / n)
        off = (u * math.cos(t) + v * math.sin(t)) * r
        ra.append(m.bm.verts.new(a + off))
        rb.append(m.bm.verts.new(b + off))
    bridge(m, ra, rb, slot)
    m.face(ra, slot)
    m.face(rb[::-1], slot)


def box(m, lo, hi, slot, top=None):
    """Plain axis-aligned box from corner to corner."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    b = add_ring(m, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)])
    t = add_ring(m, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
    bridge(m, b, t, slot)
    m.face(b, slot)
    m.face(t[::-1], top or slot)


def swag(m, a, b, sag, r, slot, segs=5, n=5):
    """Rope hanging between two points."""
    a, b = Vector(a), Vector(b)
    pts = []
    for i in range(segs + 1):
        t = i / segs
        p = a.lerp(b, t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    for p, q in zip(pts, pts[1:]):
        beam(m, p, q, r, slot, n=n, phase=0)


# Blocky digits in a 0.8 x 1.4 box, as convex pieces that do not overlap.
DIGITS = {
    "1": [[(0.3, 0.22), (0.56, 0.22), (0.56, 1.4), (0.3, 1.4)],
          [(0.3, 1.4), (0.3, 1.1), (0.08, 0.92), (0.08, 1.16)],
          [(0.1, 0.0), (0.76, 0.0), (0.76, 0.22), (0.1, 0.22)]],
    "3": [[(0.06, 1.14), (0.54, 1.14), (0.54, 1.4), (0.06, 1.4)],
          [(0.54, 0.76), (0.72, 0.76), (0.8, 0.86), (0.8, 1.28), (0.68, 1.4), (0.54, 1.4)],
          [(0.54, 0.66), (0.72, 0.66), (0.72, 0.76), (0.54, 0.76)],
          [(0.54, 0.0), (0.68, 0.0), (0.8, 0.12), (0.8, 0.56), (0.72, 0.66), (0.54, 0.66)],
          [(0.26, 0.58), (0.54, 0.58), (0.54, 0.84), (0.26, 0.84)],
          [(0.06, 0.0), (0.54, 0.0), (0.54, 0.26), (0.06, 0.26)]],
    "5": [[(0.04, 1.14), (0.78, 1.14), (0.78, 1.4), (0.04, 1.4)],
          [(0.04, 0.83), (0.3, 0.83), (0.3, 1.14), (0.04, 1.14)],
          [(0.04, 0.57), (0.7, 0.57), (0.8, 0.67), (0.8, 0.83), (0.04, 0.83)],
          [(0.54, 0.26), (0.8, 0.26), (0.8, 0.57), (0.54, 0.57)],
          [(0.04, 0.0), (0.7, 0.0), (0.8, 0.1), (0.8, 0.26), (0.04, 0.26)]],
}


def digit(m, ch, centre, right, up, height, slot="Number"):
    """Paint a digit: flat one-sided pieces facing right x up, `height` m tall, centred on `centre`."""
    right, up, c = Vector(right).normalized(), Vector(up).normalized(), Vector(centre)
    s = height / 1.4
    normal = right.cross(up)
    for poly in DIGITS[ch]:
        m.one_sided([c + right * ((x - 0.4) * s) + up * ((y - 0.7) * s) for x, y in poly], slot, normal)


def digit_top(m, ch, x, y, z, height, slot="Number"):
    """On a top face, read from the shore (+X) looking out to sea."""
    digit(m, ch, (x, y, z + NUM_LIFT), (0, 1, 0), (-1, 0, 0), height, slot)


def digit_side(m, ch, centre, normal, height, slot="Number"):
    """On an upright face whose outward normal is `normal` (horizontal)."""
    n = Vector(normal).normalized()
    right = (-n).cross(Vector((0, 0, 1)))
    digit(m, ch, Vector(centre) + n * NUM_LIFT, right, (0, 0, 1), height, slot)


def chamfer_rect(x0, x1, y0, y1, ch, z):
    return [(x1, y0 + ch, z), (x1, y1 - ch, z), (x1 - ch, y1, z), (x0 + ch, y1, z),
            (x0, y1 - ch, z), (x0, y0 + ch, z), (x0 + ch, y0, z), (x1 - ch, y0, z)]


# ---- the flats -----------------------------------------------------------------------------------------------------
def build_flats():
    """One closed slab. The top is a welded grid of strips across Y whose X breakpoints follow the wet edge and
    the ripple marks, so every drawn mark is coplanar with the sand: nothing for a ball to catch on."""
    m = Mesh("SM_Beach_Flats", ["Sand", "Wet"], seed=31)
    rnd = m.rnd
    hx, hy = FLATS_X / 2, FLATS_Y / 2
    ys = [-hy + FLATS_Y * j / FLATS_COLS for j in range(FLATS_COLS + 1)]

    def wet_edge(y):
        return -hx + WET_W + 0.7 * math.sin(0.31 * y + 1.0) + 0.35 * math.sin(0.83 * y + 2.3)

    # ripple marks: a wavy centre line and a few lens-shaped stretches along it
    x_first, x_last = -hx + WET_W + 3.0, hx - 14.0
    marks = []
    for i in range(RIPPLES):
        xc = x_first + (x_last - x_first) * i / (RIPPLES - 1)
        ph, amp = rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.55)
        segs, y = [], -hy + rnd.uniform(0.5, 5.0)
        while y < hy - 4:
            ln = rnd.uniform(5.0, 9.0)
            segs.append((y, min(y + ln, hy - 0.5)))
            y += ln + rnd.uniform(3.0, 8.0)
        marks.append((xc, ph, amp, segs))

    def env(segs, y):
        for a, b in segs:
            if a < y < b:
                return math.sin(math.pi * (y - a) / (b - a))
        return 0.0

    grid, wet = [], []                         # grid[j] = verts along X; wet[j][k] = is strip k a mark at column j
    for y in ys:
        xs, flags = [-hx, wet_edge(y)], [True]
        for xc, ph, amp, segs in marks:
            e = env(segs, y)
            c = xc + amp * math.sin(0.33 * y + ph)
            w = max(0.02, RIPPLE_HALF * e)
            xs += [c - w, c + w]
            flags += [False, e > 0.05]
        xs.append(hx)
        flags.append(False)
        grid.append([m.bm.verts.new((x, y, 0.0)) for x in xs])
        wet.append(flags)
    nk = len(grid[0])
    for j in range(FLATS_COLS):
        for k in range(nk - 1):
            is_wet = wet[j][k] or wet[j + 1][k]
            m.face((grid[j][k], grid[j][k + 1], grid[j + 1][k + 1], grid[j + 1][k]), "Wet" if is_wet else "Sand")
    # rim loop (counter-clockwise from above), a skirt that leans out a little, and a closed underside
    loop = [grid[j][0] for j in range(FLATS_COLS + 1)]
    loop += [grid[FLATS_COLS][k] for k in range(1, nk)]
    loop += [grid[j][nk - 1] for j in range(FLATS_COLS - 1, -1, -1)]
    loop += [grid[0][k] for k in range(nk - 2, 0, -1)]
    low = []
    for v in loop:
        ox = 0.35 * (1 if v.co.x > hx - 1e-4 else -1 if v.co.x < -hx + 1e-4 else 0)
        oy = 0.35 * (1 if v.co.y > hy - 1e-4 else -1 if v.co.y < -hy + 1e-4 else 0)
        low.append(m.bm.verts.new((v.co.x + ox, v.co.y + oy, -FLATS_T)))
    n = len(loop)
    for i in range(n):
        a, b = loop[i], loop[(i + 1) % n]
        m.face((b, a, low[i], low[(i + 1) % n]), "Wet" if (a.co.x < -hx + WET_W and b.co.x < -hx + WET_W) else "Sand")
    c = m.bm.verts.new((0, 0, -FLATS_T))
    for i in range(n):
        m.face((low[i], low[(i + 1) % n], c), "Sand")
    ob = m.finish()
    col = collision_box("SM_Beach_Flats", (FLATS_X, FLATS_Y, FLATS_T - 0.01), (0, 0, -FLATS_T / 2 - 0.005))
    return [ob, col]


# ---- perches -------------------------------------------------------------------------------------------------------
def build_post():
    m = Mesh("SM_Beach_Post", ["Wood", "Rope", "Number"], seed=32)
    R, H = POST_R, PERCH_H
    loft(m, 8, [(R + 0.05, -POST_BURIED, "Wood"), (R + 0.04, 0.0, "Wood", 0.015), (R, 0.3, "Wood"), (R, H, "Wood")],
         rot=22.5, rnd=m.rnd)
    for z in (0.98, 1.13):                                           # two turns of rope
        loft(m, 8, [(R - 0.02, z, "Rope"), (R + 0.075, z + 0.03, "Rope"), (R + 0.075, z + 0.1, "Rope"),
                    (R - 0.02, z + 0.13, "Rope")], rot=22.5)
    hull(m, [(R + 0.04, -0.1, 1.2), (R + 0.16, -0.06, 1.12), (R + 0.16, 0.08, 1.12), (R + 0.04, 0.1, 1.2),
             (R + 0.05, -0.07, 1.02), (R + 0.05, 0.07, 1.02), (R + 0.17, 0.0, 1.0)], "Rope")      # the knot
    digit_top(m, "1", 0, 0, H, 0.5)
    ap = R * math.cos(math.radians(22.5))
    for s in (1, -1):
        digit_side(m, "1", (s * ap, 0, 0.6), (s, 0, 0), 0.5)
    ob = m.finish()
    col = collision_hulls("SM_Beach_Post", [ngon(8, R, -POST_BURIED, 22.5) + ngon(8, R, H - 0.005, 22.5)])
    return [ob] + col


def build_mound():
    m = Mesh("SM_Beach_Mound", ["Castle", "CastleDark", "Edge", "Number"], seed=33)
    B, T, H = MOUND_BASE_R, MOUND_TOP_R, PERCH_H

    def r_at(z):
        return B - (B - T) * z / H

    keep = (9, 0, 4, 5)                        # the facets that carry a number stay flat
    loft(m, 10, [(B, 0.0, "CastleDark", 0.06), (r_at(0.3), 0.3, "CastleDark", 0.05), (r_at(0.75), 0.75, "Castle", 0.05),
                 (r_at(H - 0.12), H - 0.12, "Castle"), (T, H, "Edge"), (T - 0.13, H, "Castle")],
         rot=18, rnd=m.rnd, top="CastleDark", keep=keep)
    digit_top(m, "1", 0, 0, H, 0.52)
    slope = math.atan2(H, B - T)
    for s in (1, -1):                           # a "1" lying on the +X and -X slopes
        z = 1.02
        r = r_at(z) * math.cos(math.radians(18)) + 0.03
        up = Vector((-s * math.cos(slope), 0, math.sin(slope)))
        right = Vector((0, s, 0))
        digit(m, "1", Vector((s * r, 0, z)) + right.cross(up) * NUM_LIFT, right, up, 0.5)
    for ang, slot in ((62, "Castle"), (205, "CastleDark"), (300, "Castle")):      # slumped lumps round the foot
        a = math.radians(ang)
        chunk(m, m.rnd, (1.18 * math.cos(a), 1.18 * math.sin(a)), (0.85, 0.8, m.rnd.uniform(0.38, 0.5)), slot,
              sides=6, taper=0.6, z0=-0.05)
    # a scallop shell stuck in the +Y slope
    a0, zc = math.radians(108), 0.55
    rc = r_at(zc) - 0.05
    o = Vector((rc * math.cos(a0), rc * math.sin(a0), zc))
    out = Vector((math.cos(a0), math.sin(a0), 0.35)).normalized()
    side = Vector((-math.sin(a0), math.cos(a0), 0))
    upv = out.cross(side) * -1
    pts = [o - upv * 0.12 + out * 0.02, o + out * 0.14]
    for i in range(5):
        t = math.radians(-70 + 35 * i)
        pts.append(o + side * (0.26 * math.sin(t)) + upv * (0.26 * math.cos(t) - 0.02) + out * 0.05)
    hull(m, pts, "Number")
    ob = m.finish()
    col = collision_hulls("SM_Beach_Mound", [ngon(10, B, 0.0, 18) + ngon(10, T, H - 0.005, 18)])
    return [ob] + col


def build_castle():
    m = Mesh("SM_Beach_Castle", ["Castle", "CastleDark", "Flag", "Number", "Edge"], seed=34)
    rnd = m.rnd
    R, H = KEEP_R, KEEP_H
    out = R + CRENEL_OUT
    zl = H - CRENEL_DROP                        # the ledge between the crenels
    # keep: vertices at 15, 45 ... degrees, so flat facets face +-X and +-Y
    loft(m, 12, [(R + 0.24, 0.0, "CastleDark", 0.03), (R + 0.14, 0.38, "CastleDark", 0.02), (R, 0.66, "Castle"),
                 (R, zl - 0.32, "Castle"), (out, zl - 0.18, "Edge"), (out, zl, "Edge"), (R, zl, "Edge"),
                 (R, H, "Castle"), (R - 0.2, H, "Castle")], rot=15, rnd=rnd, top="CastleDark")
    for i in range(1, 12, 2):                   # six crenels, tops flush with the keep top
        a0, a1 = math.radians(15 + 30 * i), math.radians(45 + 30 * i)
        pts = []
        for a in (a0, a1):
            for r in (R, out):
                for z in (zl, H):
                    pts.append((r * math.cos(a), r * math.sin(a), z))
        hull(m, pts, "Edge")
    digit_top(m, "3", 0, 0, H, 0.8)
    ap = R * math.cos(math.radians(15))
    for ang, zc in ((0, 2.06), (90, 1.72), (180, 1.72), (270, 1.72)):       # plaques with a "3" on four sides
        n = Vector((round(math.cos(math.radians(ang))), round(math.sin(math.radians(ang))), 0))
        t = Vector((-n.y, n.x, 0))
        c = n * (ap - 0.05) + Vector((0, 0, zc))
        half = n * 0.11 + t * 0.29 + Vector((0, 0, 0.44))
        lo = [min(c[k] - abs(half[k]), c[k] + abs(half[k])) for k in range(3)]
        hi = [max(c[k] - abs(half[k]), c[k] + abs(half[k])) for k in range(3)]
        box(m, lo, hi, "CastleDark")
        digit_side(m, "3", n * (ap + 0.06) + Vector((0, 0, zc)), n, 0.7)
    for ang in (30, 150, 210, 330):             # arrow slits
        a = math.radians(ang)
        n, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        c = n * (ap + NUM_LIFT)
        m.one_sided([c + t * -0.06 + Vector((0, 0, 1.75)), c + t * 0.06 + Vector((0, 0, 1.75)),
                     c + t * 0.06 + Vector((0, 0, 2.2)), c + Vector((0, 0, 2.3)), c + t * -0.06 + Vector((0, 0, 2.2))],
                    "CastleDark", n)
    # step on the +X side
    x0, x1, hy, sh = STEP_X0 - 0.25, STEP_X1, STEP_HALF_Y, PERCH_H
    rows = [(0.12, 0.0, "CastleDark"), (0.05, 0.36, "CastleDark"), (0.0, 0.6, "Castle"), (0.0, sh - 0.14, "Castle"),
            (0.0, sh, "Edge")]
    rings = [add_ring(m, chamfer_rect(x0, x1 + g, -hy - g, hy + g, 0.14, z)) for g, z, _ in rows]
    m.face(rings[0], "CastleDark")
    for i in range(1, len(rings)):
        bridge(m, rings[i - 1], rings[i], rows[i][2])
    patch = add_ring(m, chamfer_rect(STEP_X0 + 0.1, x1 - 0.12, -0.34, 0.34, 0.08, sh))
    bridge(m, rings[-1], patch, "Castle")
    m.face(patch[::-1], "CastleDark")
    digit_top(m, "1", (STEP_X0 + 0.1 + x1 - 0.12) / 2, 0, sh, 0.46)
    # flag: the pole leans out from the wall, so it is never over the top
    a = math.radians(135)
    d = Vector((math.cos(a), math.sin(a), 0))
    p0, p1 = d * (R - 0.05) + Vector((0, 0, 2.15)), d * (R + 0.62) + Vector((0, 0, 3.95))
    beam(m, p0, p1, 0.035, "CastleDark", n=5, phase=0)
    f0, f1 = p0.lerp(p1, 0.68), p0.lerp(p1, 0.98)
    tip = f0.lerp(f1, 0.5) + Vector((-0.62, -0.25, -0.05))
    th = Vector((0.012, -0.012, 0))
    hull(m, [f0 + th, f0 - th, f1 + th, f1 - th, tip + th, tip - th], "Flag")
    ob = m.finish()
    col = collision_hulls("SM_Beach_Castle", [
        ngon(12, R, 0.0, 15) + ngon(12, R, H - 0.005, 15),
        [(x, y, z) for x in (STEP_X0 - 0.2, STEP_X1) for y in (-hy, hy) for z in (0.0, sh - 0.005)]])
    return [ob] + col


# ---- lifeguard tower -----------------------------------------------------------------------------------------------
def build_tower():
    """Open side toward Blender +Y (Unreal -Y): that is where the ramp's high end meets the deck."""
    m = Mesh("SM_Beach_Tower", ["Wood", "WoodDark", "Red", "White", "Number"], seed=35)
    D, hd = DECK_H, DECK_HALF
    # deck: a dark slab with six planks on it, all plank tops exactly at DECK_H
    box(m, (-hd, -hd, D - 0.2), (hd, hd, D - 0.012), "WoodDark")
    pw = 2 * hd / 6
    for i in range(6):
        box(m, (-hd + pw * i + 0.008, -hd, D - 0.05), (-hd + pw * (i + 1) - 0.008, hd, D), "Wood")
    # red and white fascia under the deck edge
    seg = 2 * hd / 4
    for i in range(4):
        slot = "Red" if i % 2 == 0 else "White"
        a, b = -hd + seg * i, -hd + seg * (i + 1)
        box(m, (a, -hd - 0.06, D - 0.42), (b, -hd, D - 0.03), slot)
        box(m, (a, hd, D - 0.42), (b, hd + 0.06, D - 0.2), slot)            # low on the open side: nothing above deck
        box(m, (-hd - 0.06, a, D - 0.42), (-hd, b, D - 0.03), slot)
        box(m, (hd, a, D - 0.42), (hd + 0.06, b, D - 0.03), slot)
    # legs, ties and braces
    top, foot = hd - 0.14, LEG_SPLAY
    zt = 2.3

    def leg_at(sx, sy, z):
        t = (D - 0.2 - z) / (D - 0.2)
        r = top + (foot - top) * t
        return Vector((sx * r, sy * r, z))

    for sx in (1, -1):
        for sy in (1, -1):
            beam(m, leg_at(sx, sy, -0.3), leg_at(sx, sy, D - 0.15), 0.15, "WoodDark", ref=(sx, sy, 0))
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        beam(m, leg_at(a[0], a[1], zt), leg_at(b[0], b[1], zt), 0.09, "Wood")
        if a[1] == 1 and b[1] == 1:
            continue                                                         # no braces under the ramp side
        beam(m, leg_at(a[0], a[1], zt + 0.1), leg_at(b[0], b[1], D - 0.45), 0.06, "Wood")
        beam(m, leg_at(b[0], b[1], zt + 0.1), leg_at(a[0], a[1], D - 0.45), 0.06, "Wood")
    # rails on -Y, +X and -X, standing just outside the deck so the whole 1.8 m is clear
    rp = hd + 0.07
    board_top = D + 2.15
    for sx in (1, -1):
        box(m, (sx * rp - 0.06, -rp - 0.06, D - 0.3), (sx * rp + 0.06, -rp + 0.06, board_top), "WoodDark")   # back posts
        box(m, (sx * rp - 0.06, hd - 0.12, D - 0.3), (sx * rp + 0.06, hd, D + RAIL_H + 0.06), "WoodDark")    # front posts
        box(m, (sx * rp - 0.06, -0.06, D - 0.3), (sx * rp + 0.06, 0.06, D + RAIL_H), "WoodDark")             # mid posts
        for zc in (D + 0.4, D + RAIL_H - 0.07):
            box(m, (sx * rp - 0.035, -rp, zc - 0.07), (sx * rp + 0.035, hd, zc + 0.07), "Wood")
    box(m, (-0.06, -rp - 0.06, D - 0.3), (0.06, -rp + 0.06, D + RAIL_H), "WoodDark")
    for zc in (D + 0.4, D + RAIL_H - 0.07):
        box(m, (-rp, -rp - 0.035, zc - 0.07), (rp, -rp + 0.035, zc + 0.07), "Wood")
    # the "5" board over the back rail, painted on both faces
    bz0, bz1 = D + RAIL_H + 0.15, board_top - 0.05
    box(m, (-rp + 0.06, -rp - 0.04, bz0), (rp - 0.06, -rp + 0.04, bz1), "Red")
    box(m, (-rp + 0.06, -rp - 0.05, bz1 - 0.1), (rp - 0.06, -rp + 0.05, bz1), "White")
    box(m, (-rp + 0.06, -rp - 0.05, bz0), (rp - 0.06, -rp + 0.05, bz0 + 0.1), "White")
    zc = (bz0 + bz1) / 2
    digit_side(m, "5", (0, -rp - 0.04, zc), (0, -1, 0), 0.62)
    digit_side(m, "5", (0, -rp + 0.04, zc), (0, 1, 0), 0.62)
    # the "5" on the deck, read from behind the tower looking toward the ramp
    digit(m, "5", (0, 0, D + NUM_LIFT), (1, 0, 0), (0, 1, 0), 1.15)
    # flag on the back -X corner
    px, py = -rp, -rp
    beam(m, (px, py, board_top), (px, py, board_top + 1.5), 0.04, "WoodDark", n=5, phase=0)
    fz = board_top + 1.45
    for i, slot in enumerate(("Red", "White", "Red")):
        box(m, (px - 0.95, py - 0.015, fz - 0.2 * (i + 1)), (px - 0.03, py + 0.015, fz - 0.2 * i), slot)
    # lifebuoy hung outside the +X rail
    cx, cy, cz, R, r = rp + 0.1, -0.45, D + 0.55, 0.27, 0.085
    segs, sec = 8, 4
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ring = []
        for j in range(sec):
            b = 2 * math.pi * (j + 0.5) / sec
            rr = R + r * math.cos(b)
            ring.append(m.bm.verts.new((cx + r * math.sin(b), cy + rr * math.cos(a), cz + rr * math.sin(a))))
        rings.append(ring)
    for i in range(segs):
        bridge(m, rings[i], rings[(i + 1) % segs], "Red" if i % 2 == 0 else "White")
    ob = m.finish()
    cols = [collision_box("SM_Beach_Tower", (2 * hd, 2 * hd, 0.19), (0, 0, D - 0.1))]
    extra = []
    for sx in (1, -1):
        extra.append([(sx * rp + dx, y, z) for dx in (-0.05, 0.05) for y in (-rp, hd) for z in (D, D + RAIL_H)])
        for sy in (1, -1):
            a, b = leg_at(sx, sy, 0.0), leg_at(sx, sy, D - 0.2)
            extra.append([(p.x + dx, p.y + dy, p.z) for p in (a, b) for dx in (-0.11, 0.11) for dy in (-0.11, 0.11)])
    extra.append([(x, -rp + dy, z) for x in (-rp, rp) for dy in (-0.05, 0.05) for z in (D, D + RAIL_H)])
    hulls = collision_hulls("SM_Beach_Tower", [[(0, 0, 0)]] + extra)       # first slot is the deck box's number
    bpy.data.objects.remove(hulls[0])
    return [ob] + cols + hulls[1:]


def build_tower_ramp():
    """Rises toward -Y here, so +Y in Unreal. The top is one flat plane; the plank joints are coplanar strips."""
    m = Mesh("SM_Beach_TowerRamp", ["Wood", "WoodDark", "Rope"], seed=36)
    hw, run, rise = RAMP_W / 2, RAMP_RUN, RAMP_RISE
    k = rise / run
    planks, gap, thick = 20, 0.05, 0.24
    ys = [0.0]
    step = run / planks
    for i in range(planks):
        ys += [-(step * (i + 1) - gap), -step * (i + 1)]
    ys[-2:] = [-run]                                     # no joint line at the very top
    rows = []
    for y in ys:
        z = -y * k
        rows.append([m.bm.verts.new((-hw, y, z)), m.bm.verts.new((hw, y, z)),
                     m.bm.verts.new((hw, y, z - thick)), m.bm.verts.new((-hw, y, z - thick))])
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        m.face((a[0], a[1], b[1], b[0]), "Wood" if i % 2 == 0 else "WoodDark")
        m.face((a[1], a[2], b[2], b[1]), "Wood")
        m.face((a[2], a[3], b[3], b[2]), "WoodDark")
        m.face((a[3], a[0], b[0], b[3]), "Wood")
    m.face(rows[0], "Wood")
    m.face(rows[-1][::-1], "Wood")
    if RAMP_SOLID:                                       # boarded-in sides: a dark wedge set back under the deck
        iw = hw - 0.09
        y0 = -0.9
        pts = [(-iw, y0, -0.3), (iw, y0, -0.3), (iw, -run, -0.3), (-iw, -run, -0.3),
               (-iw, y0, -y0 * k - 0.1), (iw, y0, -y0 * k - 0.1), (iw, -run, rise - 0.1), (-iw, -run, rise - 0.1)]
        hull(m, pts, "WoodDark")
    # trestles: two posts and a cross beam whose ends carry the ropes
    stations = [-3.0, -6.0, -9.0, -12.0, -14.75]
    px = hw - 0.02
    for y in stations:
        z = -y * k
        for s in (1, -1):
            box(m, (s * px - 0.09, y - 0.09, -0.3), (s * px + 0.09, y + 0.09, z - 0.06), "Wood")
        box(m, (-hw - 0.2, y - 0.08, z - thick - 0.14), (hw + 0.2, y + 0.08, z - thick + 0.01), "Wood")
        if z > 2.2 and not RAMP_SOLID:
            beam(m, (-px, y, 0.2), (px, y, z - thick - 0.2), 0.05, "Wood")
    # ropes along both sides, hung from the cross beam ends, below the walking surface
    for s in (1, -1):
        x = s * (hw + 0.14)
        pts = [(x, -0.6, -0.05)] + [(x, y, -y * k - thick - 0.02) for y in stations]
        for a, b in zip(pts, pts[1:]):
            swag(m, a, b, 0.3, 0.04, "Rope", segs=3, n=4)
        for y in stations:
            z = -y * k - thick - 0.065
            box(m, (x - 0.07, y - 0.1, z - 0.09), (x + 0.07, y + 0.1, z + 0.09), "Rope")
    ob = m.finish()
    col = collision_hulls("SM_Beach_TowerRamp", [[(-hw, 0, 0), (hw, 0, 0), (-hw, -run, 0), (hw, -run, 0),
                                                 (-hw, -run, rise - 0.005), (hw, -run, rise - 0.005)]])
    return [ob] + col


# ---- scenery -------------------------------------------------------------------------------------------------------
def build_rope_barrier():
    m = Mesh("SM_Beach_RopeBarrier", ["WoodDark", "Rope"], seed=37)
    px = 0.9
    for s in (1, -1):
        loft(m, 6, [(0.11, -0.25, "WoodDark"), (0.1, 0.0, "WoodDark", 0.01), (0.09, 0.86, "WoodDark"),
                    (0.06, 0.96, "WoodDark")], c=(s * px, 0), rot=30 * s, rnd=m.rnd)
        for z in (0.36, 0.7):
            loft(m, 6, [(0.085, z, "Rope"), (0.125, z + 0.02, "Rope"), (0.125, z + 0.08, "Rope"),
                        (0.085, z + 0.1, "Rope")], c=(s * px, 0), rot=30 * s)
    swag(m, (-px, 0, 0.75), (px, 0, 0.75), 0.24, 0.04, "Rope", segs=6)
    swag(m, (-px, 0, 0.41), (px, 0, 0.41), 0.17, 0.04, "Rope", segs=6)
    return [m.finish()]


def build_wave_crest():
    """Cross-section in XZ (curling toward +X), swept along Y in faceted sections that die away at both ends."""
    m = Mesh("SM_Beach_WaveCrest", ["Sea", "Foam"], seed=38)
    rnd = m.rnd
    prof = [(-4.6, 0.0), (-2.7, 0.9), (-1.0, 2.15), (0.2, 3.0), (1.1, 2.88), (2.1, 2.2), (1.35, 2.3), (0.45, 1.5),
            (0.7, 0.55), (1.7, 0.22), (2.5, 0.0)]
    slots = ["Sea", "Sea", "Sea", "Foam", "Foam", "Foam", "Sea", "Sea", "Sea", "Foam", "Sea"]
    sc = WAVE_H / 3.0
    n = 22
    rings = []
    for j in range(n + 1):
        y = -WAVE_LEN / 2 + WAVE_LEN * j / n
        e = min(1.0, (WAVE_LEN / 2 - abs(y)) / 6.0)
        e = 0.22 + 0.78 * math.sin(e * math.pi / 2)
        inner = 0 < j < n
        hk = e * (rnd.uniform(0.86, 1.0) if inner else 1.0)
        if j == n // 2:
            hk = 1.0                                     # the middle is the full height
        shift = rnd.uniform(-0.35, 0.35) if inner else 0.0
        curl = rnd.uniform(-0.2, 0.25) if inner else 0.0
        pts = []
        for i, (x, z) in enumerate(prof):
            xx = x * (0.55 + 0.45 * e) + shift + (curl if i in (4, 5, 6) else 0.0)
            yy = y + (rnd.uniform(-0.3, 0.3) if inner else 0.0)
            pts.append((xx * sc, yy, z * hk * sc))
        rings.append(add_ring(m, pts))
    np_ = len(prof)
    for a, b in zip(rings, rings[1:]):
        for i in range(np_):
            j = (i + 1) % np_
            m.face((a[i], a[j], b[j]), slots[i])           # triangles: big clean facets
            m.face((a[i], b[j], b[i]), slots[i])
    cap(m, rings[0], "Sea", up=False, fill=True)
    cap(m, rings[-1], "Sea", fill=True)
    return [m.finish()]


def chunk(m, rnd, c, size, slot, top_slot=None, sides=7, taper=0.72, z0=-0.6):
    """One faceted rock: the hull of three jittered rings, with a near-flat top."""
    cx, cy = c
    lx, ly, h = size
    rot = rnd.uniform(0, 2 * math.pi)
    tx, ty = rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05)
    pts = []
    for i in range(sides):
        a = rot + 2 * math.pi * i / sides + rnd.uniform(-0.18, 0.18)
        ca, sa = math.cos(a), math.sin(a)
        k0, k1, k2 = rnd.uniform(0.9, 1.08), rnd.uniform(0.95, 1.12), taper * rnd.uniform(0.85, 1.1)
        pts.append((cx + lx / 2 * ca * k0, cy + ly / 2 * sa * k0, z0))
        pts.append((cx + lx / 2 * ca * k1, cy + ly / 2 * sa * k1, h * rnd.uniform(0.35, 0.6)))
        x, y = lx / 2 * ca * k2, ly / 2 * sa * k2
        pts.append((cx + x, cy + y, h + tx * x + ty * y))
    faces = hull(m, pts, slot)
    if top_slot:
        m.bm.normal_update()
        for f in faces:
            if abs(f.normal.z) > 0.85 and f.calc_center_median().z > h * 0.75:
                f.material_index = m.slots.index(top_slot)


def build_headland():
    m = Mesh("SM_Beach_Headland", ["Rock", "RockDark", "Grass"], seed=39)
    rnd = m.rnd
    L, H = HEAD_LEN, HEAD_H
    k = L / 20.0
    #        x, y, length, width, height (fraction of H), grass
    spine = [(-2.3, 0.0, 5.8, 6.0, 1.0, True), (-6.4, 0.8, 4.8, 4.4, 0.8, True), (-9.8, -0.7, 5.4, 4.8, 0.57, False),
             (-13.4, 0.5, 4.6, 3.6, 0.4, False), (-16.5, -0.3, 4.0, 3.0, 0.22, False), (-18.7, 0.2, 2.6, 2.0, 0.11, False)]
    for x, y, ln, w, hf, grass in spine:
        chunk(m, rnd, (x * k, y), (ln * k, w, hf * H), "Rock", top_slot="Grass" if grass else None, sides=6)
    #           x, y, length, width, height
    shoulders = [(-1.2, 2.5, 2.8, 2.4, 0.62), (-4.2, -2.3, 3.6, 2.6, 0.5), (-8.0, 2.0, 3.0, 2.4, 0.34),
                 (-11.6, -1.9, 2.6, 2.2, 0.24)]
    for x, y, ln, w, hf in shoulders:
        chunk(m, rnd, (x * k, y), (ln * k, w, hf * H), "Rock", sides=5, taper=0.62)
    #          x, y, size: dark boulders in loose clumps, not a row
    boulders = [(-0.8, -3.0, 1.7), (-2.6, 3.6, 1.2), (-6.2, -3.2, 1.9), (-7.0, 3.3, 1.0), (-10.3, 2.8, 1.6),
                (-12.6, -2.6, 1.1), (-14.6, 2.1, 1.3), (-17.4, -1.6, 1.2), (-19.6, 0.9, 0.9), (-19.0, -0.9, 0.6)]
    for x, y, sz in boulders:
        chunk(m, rnd, (x * k + rnd.uniform(-0.3, 0.3), y + rnd.uniform(-0.2, 0.2)),
              (sz * 1.3, sz * 1.05, sz * rnd.uniform(0.55, 0.9)), "RockDark", sides=5, taper=0.55, z0=-0.4)
    return [m.finish()]


def build_bucket():
    m = Mesh("SM_Beach_Bucket", ["Red", "Blue"], seed=40)
    loft(m, 10, [(0.33, 0.0, "Red"), (0.46, 0.84, "Red"), (0.52, 0.84, "Blue"), (0.52, 0.94, "Blue"),
                 (0.43, 0.94, "Blue"), (0.41, 0.74, "Red")], rot=18, top="Red")
    # handle folded down over the +X side
    hp = []
    for i in range(7):
        a = math.pi * i / 6
        hp.append(Vector((0.1 + 0.5 * math.sin(a) * 0.95, 0.53 * math.cos(a), 0.89 - 0.42 * math.sin(a))))
    for a, b in zip(hp, hp[1:]):
        beam(m, a, b, 0.03, "Blue", n=5, phase=0)
    # spade stuck in the sand, leaning on the bucket
    base, top = Vector((-0.2, 0.86, 0.0)), Vector((-0.08, 0.62, 1.2))
    d = (top - base).normalized()
    side = d.cross(Vector((1, 0, 0))).normalized()
    fwd = Vector((1, 0, 0))
    b0, b1 = base - d * 0.12, base + d * 0.42
    hull(m, [b0 + fwd * 0.03, b0 - fwd * 0.03,
             b0.lerp(b1, 0.3) + fwd * 0.19 + side * 0.02, b0.lerp(b1, 0.3) - fwd * 0.19 + side * 0.02,
             b1 + fwd * 0.19, b1 - fwd * 0.19, b1 + fwd * 0.15 - side * 0.04, b1 - fwd * 0.15 - side * 0.04,
             b0.lerp(b1, 0.3) - side * 0.03], "Blue")
    beam(m, b1 - d * 0.05, top - d * 0.2, 0.04, "Red", n=6, phase=0)
    g0 = top - d * 0.22
    beam(m, g0 - fwd * 0.14, g0 + fwd * 0.14, 0.04, "Blue", n=5, phase=0)
    beam(m, top - fwd * 0.14, top + fwd * 0.14, 0.045, "Blue", n=5, phase=0)
    for s in (1, -1):
        beam(m, g0 + fwd * 0.13 * s, top + fwd * 0.13 * s, 0.035, "Blue", n=5, phase=0)
    return [m.finish()]


ASSETS = [
    Asset("SM_Beach_Flats", build_flats, {"Sand": SAND, "Wet": SAND_WET}),
    Asset("SM_Beach_Post", build_post, {"Wood": WOOD_DARK, "Rope": ROPE, "Number": WHITE}),
    Asset("SM_Beach_Mound", build_mound, {"Castle": CASTLE, "CastleDark": CASTLE_DARK, "Edge": CASTLE,
                                          "Number": WHITE}),
    Asset("SM_Beach_Castle", build_castle, {"Castle": CASTLE, "CastleDark": CASTLE_DARK, "Flag": FLAG_RED,
                                            "Number": WHITE, "Edge": CASTLE}),
    Asset("SM_Beach_Tower", build_tower, {"Wood": WOOD, "WoodDark": WOOD_DARK, "Red": RED, "White": WHITE,
                                          "Number": WHITE}),
    Asset("SM_Beach_TowerRamp", build_tower_ramp, {"Wood": WOOD, "WoodDark": WOOD_DARK, "Rope": ROPE}),
    Asset("SM_Beach_RopeBarrier", build_rope_barrier, {"WoodDark": WOOD_DARK, "Rope": ROPE}),
    Asset("SM_Beach_WaveCrest", build_wave_crest, {"Sea": SEA, "Foam": FOAM}),
    Asset("SM_Beach_Headland", build_headland, {"Rock": ROCK, "RockDark": ROCK_DARK, "Grass": GRASS}),
    Asset("SM_Beach_Bucket", build_bucket, {"Red": RED, "Blue": BLUE}),
]
COMPLEX = ["SM_Beach_Flats", "SM_Beach_Post", "SM_Beach_Mound", "SM_Beach_Castle", "SM_Beach_Tower",
           "SM_Beach_TowerRamp"]
NO_COLLISION = ["SM_Beach_RopeBarrier", "SM_Beach_WaveCrest", "SM_Beach_Headland", "SM_Beach_Bucket"]
