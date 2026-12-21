"""Up and Away: a hot-air balloon fair on a terraced grassy hill (docs/minigames/up-and-away.md).

Sizes are X x Y x Z in metres. Everything a ball can touch is in COMPLEX: it collides with its visual mesh
(complex as simple), so those meshes are closed, their playing surfaces are exact and they carry no UCX hulls.

Hill (the map stacks them: tier 1 on the meadow, tier 2 at z 3 on tier 1, the summit at z 6 on tier 2):
  * SM_Balloon_Meadow     54 x 54 x 1      grass disc, radius 27 m, flat top at z 0, 1 m thick. Flower dots are lone
                                           faces 1 cm above the grass. Origin at the centre of the TOP.
  * SM_Balloon_Tier1      34.6 x 34.6 x 3  solid plateau, top radius 17 m, flat grass top at exactly z 3, near-vertical
                                           earth face (leans out 0.3 m over 3 m, under a small grass lip, so a ball
                                           cannot roll or jump up it). Origin at the centre of its floor.
  * SM_Balloon_Tier2      20.6 x 20.6 x 3  the same with a 10 m top radius.
  * SM_Balloon_Summit     8.6 x 8.6 x 3    the same with a 4 m top radius and a gold landing pad 2 m across, level
                                           with the grass. Origin at the centre of its floor.
  * SM_Balloon_Ramp       4.5 x 6.5 x 3.1  gravel path with a level apron. The top is one flat plane 4 m wide rising
                                           3 m over 5.6 m, then a 90 cm tongue over the curved gap. Built rising toward -Y so it travels +Y in Unreal (FBX flips
                                           Y). Origin at the centre of the LOW end, z 0 (the body reaches 0.1 m below).
  * SM_Balloon_RampFoot   4.5 x 4.9 x 3.1  same width and rise, 4 m run plus landing for the small meadow.
  * SM_Balloon_RampTop    4.5 x 5.7 x 3.1  4.8 m run and the same 90 cm landing for the summit.
  * SM_Balloon_Pad        1.1 m wicker disc scaled to the rim as a cosmetic floor during flight.
  * SM_Balloon_Step       3.2 x 3.2 x 1.5  turf block, flat top 3 x 3 m at exactly z 1.5 (the jump route: ground, step,
                                           tier). Origin at the centre of its foot.
Baskets (wicker ring walls, NO floor; origin at the centre on the ground; place board faces +X):
  * SM_Balloon_Basket1    inner 0.9 m across, wall 0.1 m, 0.9 m high  (1 seat)
  * SM_Balloon_Basket2    inner 1.3 m                                 (2 seats)
  * SM_Balloon_Basket3    inner 1.7 m                                 (3 seats)
                          The inside is a straight 16-sided tube whose FLATS are at the inner radius, so the opening is
                          never narrower than the number above. The padded rim, the weave ridges, the board and the
                          hanging sandbags only stick outwards (0.2 m at most).
Balloon parts (no collision; a Blueprint assembles and flies them, offsets from the basket origin):
  * SM_Balloon_Rigging1/2/3  2.5 m tall    four ropes from the rim of basket 1/2/3 up to a load ring at the envelope
                                           mouth, an iron burner frame and twin burners. One per basket size because
                                           the ropes start on that basket's wall. Origin at the centre of the basket
                                           RIM: place at basket + (0, 0, 0.9).
  * SM_Balloon_Envelope   7 x 7 x 9        teardrop of 12 lobed gores alternating slots PanelA / PanelB, mouth 1.2 m
                                           across, closed inside by a throat cone. Origin at the centre of the mouth:
                                           place at rigging + (0, 0, 2.5) = basket + (0, 0, 3.4).
  * SM_Balloon_Flame      0.35 x 0.35 x 0.6  burner flame. Origin at its base: place at rigging + (0, 0, 1.9)
                                           = basket + (0, 0, 2.8); its tip reaches the mouth.
  * SM_Balloon_Tether     2.2 x 0.15 x 0.85  leaning stake and a slack rope running +X to (2.0, 0, 0.8). Origin at the
                                           stake foot: stand it 2 m outside the basket wall, +X toward the basket.
  * SM_Balloon_Released   same stake and rope at rest, origin and orientation match Tether.
  * SM_Balloon_Surround   grass apron from the meadow edge to the hill rings. Origin at meadow centre.
  * SM_Balloon_PipEmpty   0.18 across, 0.04 thick   hollow ring lying flat (axis +Z). Origin at its centre.
  * SM_Balloon_PipFull    0.18 across, 0.04 thick   filled disc, the same way up.
  * SM_Balloon_Sandbag    0.42 x 0.42 x 0.5  tied sack (the riders' bomb). Origin at its centre.
Scenery (no collision):
  * SM_Balloon_FencePost  0.7 x 0.2 x 1.5  post with a painted band and a pennant pointing +X. Origin at the foot.
                                           Hang SM_Carnival_Bunting (4 m) between posts at z 1.4.
Not built, use the prop library instead: the fair tent (SM_Carnival_Tent_Striped at scale 0.55), the bunting
(SM_Carnival_Bunting) and the fence rails (SM_Street_Fence_Rail).
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"


def mi(name):
    return K + "MI_Kit_" + name


GRASS, EARTH, PATH = mi("Lawn"), mi("BalloonEarth"), mi("BalloonPath")
WICKER, SACK, CREAM = mi("BalloonWicker"), mi("BalloonSack"), mi("Cream")
WOOD, ROPE, IRON = mi("DockWoodDark"), mi("Rope"), mi("Iron")
FLAME = K + "M_Kit_BlastFire"

# New material instances (the importer makes them with these values; read as text, keep them plain literals).
# (linear colour, variation, glow strength, roughness[, glow colour])
EXTRA_COLOURS = {
    "BalloonEarth": ((0.42, 0.28, 0.16), 0.18, 0.1, 1.0),
    "BalloonPath": ((0.72, 0.66, 0.55), 0.15, 0.0, 1.0),
    "BalloonWicker": ((0.62, 0.42, 0.2), 0.2, 0.0, 1.0),
    "BalloonSack": ((0.7, 0.6, 0.42), 0.1, 0.0, 1.0),
    # Envelope panels: the colours of CandyRed, Blueberry, Mint, Gold and Cream with a little glow. Players look up at
    # the underside of a balloon, and downward faces came out black with the plain materials.
    "BalloonRed": ((0.85, 0.05, 0.07), 0.1, 0.3, 1.0),
    "BalloonBlue": ((0.2, 0.4, 0.85), 0.14, 0.3, 1.0),
    "BalloonMint": ((0.12, 0.62, 0.38), 0.14, 0.3, 1.0),
    "BalloonGold": ((1.0, 0.45, 0.02), 0.14, 0.35, 1.0),
    "BalloonCream": ((1.0, 0.72, 0.38), 0.14, 0.3, 1.0),
}
VARIATION_SCALE = {"BalloonWicker": 40}

# TUNE: hill (gameplay numbers, from the spec's Arena section)
MEADOW_R, MEADOW_THICK = 27.0, 1.0
TIER_H = 3.0                    # every tier face
TIER1_R, TIER2_R, SUMMIT_R = 17.0, 10.0, 4.0
PAD_R = 1.0                     # gold landing pad on the summit
RAMP_W, RAMP_RISE, RAMP_RUN = 4.0, 3.0, 5.6
FOOT_RUN, TOP_RUN = 4.0, 4.8
SURROUND_RADII = (26.6, 28.0, 46.0, 55.0, 65.0, 80.0, 105.0, 146.0)
RAMP_APRON = 0.90               # horizontal bridge over the chord gap
PAD_RADIUS, PAD_HEIGHT = .55, 0.02
RAMP_PATH_W = 3.2               # gravel strip down the middle of the ramp top
STEP_SIZE, STEP_H = 3.0, 1.5
FACE_LEAN = 0.3                 # how far a tier's foot stands outside its top edge
LIP_OUT, LIP_DROP = 0.14, 0.32  # grass lip hanging over the earth face
# TUNE: baskets
BASKET_INNER_R = (0.45, 0.65, 0.85)     # 1, 2 and 3 seats
BASKET_WALL, BASKET_H = 0.1, 0.9
BASKET_SEGS = 16
RIM_H = 0.1                     # padded rim, the top of the 0.9 m
# TUNE: balloon
ENV_GORES = 12
ENV_SEAM = 0.93                 # seam radius as a share of the gore's middle (the lobes)
ENV_PROFILE = [(0.0, 0.60), (0.35, 0.68), (1.1, 1.22), (2.3, 2.08), (3.7, 2.92), (5.1, 3.42), (6.2, 3.54),
               (7.2, 3.3), (8.0, 2.75), (8.6, 1.85), (8.9, 0.85)]     # (height above the mouth, radius)
ENV_H = 9.0
MOUTH_R = 0.6
RIG_H = 2.5                     # basket rim to envelope mouth
FRAME_Z = 1.5                   # burner frame above the rim
BURNER_TOP = 1.9                # where the flame sits, above the rim
FLAME_H = 0.6
TETHER_LEN, TETHER_END_Z, TETHER_SAG = 2.0, 0.8, 0.3
PIP_R, PIP_THICK = 0.09, 0.04
POST_H = 1.5


# ---- helpers -------------------------------------------------------------------------------------------------------
def circle(r, z, n, rot=0.0, rnd=None, jitter=0.0, zjitter=0.0):
    out = []
    for i in range(n):
        a = math.radians(rot) + 2 * math.pi * i / n
        rr = r + (rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0)
        zz = z + (rnd.uniform(-zjitter, zjitter) if rnd and zjitter else 0.0)
        out.append((rr * math.cos(a), rr * math.sin(a), zz))
    return out


def flats(apothem, z, n):
    """n-gon whose flat sides are `apothem` from the centre, one flat facing +X."""
    r = apothem / math.cos(math.pi / n)
    return [(r * math.cos(2 * math.pi * (i + 0.5) / n), r * math.sin(2 * math.pi * (i + 0.5) / n), z)
            for i in range(n)]


def hull(m, pts, slot):
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    for f in ret["geom"]:
        if isinstance(f, bmesh.types.BMFace) and f.is_valid:
            f.material_index = m.slots.index(slot)


def blob(rnd, centre, radii, n=14, rough=0.15, zmin=None):
    pts, ga = [], math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        a = ga * i + rnd.uniform(-0.3, 0.3)
        k = 1 + rnd.uniform(-rough, rough)
        p = [centre[0] + radii[0] * r * math.cos(a) * k, centre[1] + radii[1] * r * math.sin(a) * k,
             centre[2] + radii[2] * z * k]
        if zmin is not None:
            p[2] = max(p[2], zmin)
        pts.append(tuple(p))
    return pts


def fan(m, ring, centre, slot, slots=None):
    """Close a ring to one centre vertex. `slots` gives a slot per edge (the envelope's gores)."""
    c = m.bm.verts.new(centre)
    n = len(ring)
    for i in range(n):
        m.face((ring[i], ring[(i + 1) % n], c), slots[i] if slots else slot)


def tube(m, pts, radii, slot, n=4, rot=45.0):
    """Closed tube along a path (ropes, posts, bars). radii: one number or one per point."""
    pts = [Vector(p) for p in pts]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
        u = d.cross(ref).normalized()
        v = d.cross(u)
        rings.append(add_ring(m, [p + (u * math.cos(math.radians(rot) + 2 * math.pi * k / n)
                                       + v * math.sin(math.radians(rot) + 2 * math.pi * k / n)) * radii[i]
                                  for k in range(n)]))
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, slot)
    cap(m, rings[0], slot, up=False)
    cap(m, rings[-1], slot)


def lathe(m, profile, slot, n=8, centre=(0.0, 0.0), rot=0.0):
    """Closed solid of revolution about Z from (z, radius) pairs, bottom to top."""
    rings = [add_ring(m, [(centre[0] + x, centre[1] + y, zz) for x, y, zz in circle(r, z, n, rot)])
             for z, r in profile]
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, slot)
    cap(m, rings[0], slot, up=False)
    cap(m, rings[-1], slot)


def plateau(m, ringf, h, segs_top=None):
    """Grass-topped earth block: flat top at exactly z = h, a grass lip, a near-vertical earth face, closed below.
    ringf(out, z, jitter, zjitter) returns the outline pushed `out` metres outward. Returns the top ring."""
    k = min(1.0, h / 3.0)
    top = add_ring(m, ringf(0.0, h, 0.0, 0.0))
    lip = add_ring(m, ringf(LIP_OUT, h - LIP_DROP, 0.03, 0.09))
    tuck = add_ring(m, ringf(0.05, h - LIP_DROP - 0.16, 0.0, 0.03))
    mid = add_ring(m, ringf(0.05 + FACE_LEAN * 0.5, h * 0.45, 0.09, 0.3 * k))
    foot = add_ring(m, ringf(FACE_LEAN, 0.0, 0.05, 0.0))
    bridge(m, top, lip, "Grass")
    bridge(m, lip, tuck, "Grass")
    bridge(m, tuck, mid, "Earth")
    bridge(m, mid, foot, "Earth")
    fan(m, foot, (0, 0, 0), "Earth")
    return top


# ---- the hill ------------------------------------------------------------------------------------------------------
def build_meadow():
    m = Mesh("SM_Balloon_Meadow", ["Grass", "Flowers"], seed=31)
    rnd = m.rnd
    n = 48
    rings = [add_ring(m, circle(MEADOW_R * f, 0.0, n)) for f in (1 / 3, 2 / 3, 1.0)]
    fan(m, rings[0], (0, 0, 0), "Grass")
    bridge(m, rings[0], rings[1], "Grass")
    bridge(m, rings[1], rings[2], "Grass")
    side = add_ring(m, circle(MEADOW_R + 0.1, -0.35, n, rnd=rnd, jitter=0.08))
    under = add_ring(m, circle(MEADOW_R - 0.5, -MEADOW_THICK, n, rnd=rnd, jitter=0.1))
    bridge(m, rings[2], side, "Grass")
    bridge(m, side, under, "Grass")
    fan(m, under, (0, 0, -MEADOW_THICK), "Grass")
    # flower dots: little clusters on the open meadow between tier 1 and the fence
    for c in range(22):
        a = 2 * math.pi * (c + rnd.uniform(-0.35, 0.35)) / 22
        r = rnd.uniform(TIER1_R + 1.2, MEADOW_R - 0.9)
        cx, cy = r * math.cos(a), r * math.sin(a)
        for _ in range(rnd.randint(3, 5)):
            x, y = cx + rnd.uniform(-0.8, 0.8), cy + rnd.uniform(-0.8, 0.8)
            s, rot = rnd.uniform(0.11, 0.19), rnd.uniform(0, 60)
            m.one_sided([(x + px, y + py, 0.01) for px, py, _ in circle(s, 0.0, 5, rot)], "Flowers", (0, 0, 1))
    return [m.finish()]


def tier(name, radius, segs, seed, pad=False):
    m = Mesh(name, ["Grass", "Earth"] + (["Pad"] if pad else []), seed=seed)
    rnd = m.rnd

    def ringf(out, z, jitter, zjitter):
        return circle(radius + out, z, segs, rnd=rnd, jitter=jitter, zjitter=zjitter)

    top = plateau(m, ringf, TIER_H)
    inner = add_ring(m, circle(PAD_R if pad else radius * 0.5, TIER_H, segs))
    bridge(m, inner, top, "Grass")
    fan(m, inner, (0, 0, TIER_H), "Pad" if pad else "Grass")
    return [m.finish()]


def build_tier1():
    return tier("SM_Balloon_Tier1", TIER1_R, 48, 32)


def build_tier2():
    return tier("SM_Balloon_Tier2", TIER2_R, 32, 33)


def build_summit():
    return tier("SM_Balloon_Summit", SUMMIT_R, 20, 34, pad=True)


def ramp(name, run):
    """Rises toward -Y (Unreal +Y). Flat gravel slope with a short apron at the crest."""
    m = Mesh(name, ["Path", "Earth"], seed=35)
    rnd = m.rnd
    hw, k = RAMP_W / 2, 12
    cols = []                                 # per section: top left, path left, path right, top right, foot l, foot r
    for i in range(k + 2):
        t = min(1, i / k)
        y = -run * t - (RAMP_APRON if i > k else 0)
        z = RAMP_RISE * t + (0.009 if i > k else 0)
        pw = RAMP_PATH_W / 2
        pl = -pw + rnd.uniform(-0.12, 0.12)
        pr = pw + rnd.uniform(-0.12, 0.12)
        flare = 0.12 + 0.1 * t + rnd.uniform(-0.03, 0.03)
        cols.append([m.bm.verts.new(p) for p in ((-hw, y, z), (pl, y, z), (pr, y, z), (hw, y, z),
                                                  (-hw - flare, y, -0.1), (hw + flare, y, -0.1))])
    for a, b in zip(cols, cols[1:]):
        m.face((a[0], a[1], b[1], b[0]), "Earth")
        m.face((a[1], a[2], b[2], b[1]), "Path")
        m.face((a[2], a[3], b[3], b[2]), "Earth")
        m.face((a[0], b[0], b[4], a[4]), "Earth")          # left side
        m.face((a[3], a[5], b[5], b[3]), "Earth")          # right side
        m.face((a[4], b[4], b[5], a[5]), "Earth")          # underside
    lo, hi = cols[0], cols[-1]
    m.face((lo[0], lo[4], lo[5], lo[3], lo[2], lo[1]), "Earth")     # low end (a 10 cm kerb below the ground)
    m.face((hi[0], hi[1], hi[2], hi[3], hi[5], hi[4]), "Earth")     # high end, against the tier
    return [m.finish()]


def build_ramp():
    return ramp("SM_Balloon_Ramp", RAMP_RUN)


def build_ramp_foot():
    return ramp("SM_Balloon_RampFoot", FOOT_RUN)


def build_ramp_top():
    return ramp("SM_Balloon_RampTop", TOP_RUN)


def build_surround():
    """Leave a level shelf for tent poles, roll up toward the backdrop. Never reachable."""
    m = Mesh("SM_Balloon_Surround", ["Grass"], seed=55)
    prev = None
    for radius in SURROUND_RADII:
        pts = []
        for i in range(96):
            a = 2 * math.pi * i / 96
            k = min(1, max(0, (radius - 46) / 28))
            h = -.06 + k * (1.6 + 1.05 * math.sin(a * 7 + radius / 14) +
                            .6 * math.cos(4 * a - radius / 8) + m.rnd.uniform(-.32, .32))
            pts.append((radius*math.cos(a), radius*math.sin(a), h))
        ring = add_ring(m, pts)
        if prev:
            bridge(m, ring, prev, "Grass")
        prev = ring
    return [m.finish(recalc=False)]


def build_pad():
    """Wicker basket floor for the flight only. Planks share edges and a single collision plane."""
    m = Mesh("SM_Balloon_Pad", ["Boards", "Light", "Rim"], seed=54)
    n = 24
    top = add_ring(m, circle(PAD_RADIUS, PAD_HEIGHT, n))
    rim = add_ring(m, circle(PAD_RADIUS - .046, PAD_HEIGHT, n))
    base = add_ring(m, circle(PAD_RADIUS, -.04, n))
    bridge(m, base, top, "Rim")
    bridge(m, top, rim, "Rim")
    cap(m, base, "Rim", up=False)
    for i in range(n // 2):
        ids = list(dict.fromkeys([i, i+1, (-i-1) % n, -i % n]))
        m.face(tuple(rim[k] for k in ids), "Light" if i % 2 else "Boards")
    return [m.finish()]


def build_step():
    m = Mesh("SM_Balloon_Step", ["Grass", "Earth"], seed=36)
    rnd = m.rnd
    ol = Outline(STEP_SIZE, STEP_SIZE, r=0.35, seg=2, step=0.8)

    def ringf(out, z, jitter, zjitter):
        return ol.ring(inset=-out * 0.35, z=z, rnd=rnd, jitter=jitter * 0.5, zjitter=zjitter)

    top = plateau(m, ringf, STEP_H)
    cap(m, top, "Grass")
    return [m.finish()]


# ---- baskets -------------------------------------------------------------------------------------------------------
def basket(name, ri, seed, bags):
    m = Mesh(name, ["Wicker", "Rim", "Board"], seed=seed)
    rnd = m.rnd
    n, ro = BASKET_SEGS, ri + BASKET_WALL
    weave_top = BASKET_H - RIM_H
    ridge = 0.03
    # outside, bottom to top: a foot band, three woven ridges, then the padded rim
    outer = [(0.0, ro + ridge), (0.1, ro + ridge), (0.13, ro), (0.3, ro), (0.33, ro + ridge), (0.45, ro + ridge),
             (0.48, ro), (0.65, ro), (0.68, ro + ridge), (weave_top, ro + ridge)]
    rings = [add_ring(m, flats(r, z, n)) for z, r in outer]
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Wicker")
    pad = [(weave_top, ro + 0.06), (BASKET_H - 0.035, ro + 0.075), (BASKET_H, ro + 0.03), (BASKET_H, ri),
           (weave_top, ri)]
    pads = [add_ring(m, flats(r, z, n)) for z, r in pad]
    bridge(m, rings[-1], pads[0], "Rim")
    for a, b in zip(pads, pads[1:]):
        bridge(m, a, b, "Rim")
    inner_foot = add_ring(m, flats(ri, 0.0, n))
    bridge(m, pads[-1], inner_foot, "Wicker")          # the straight inside wall
    bridge(m, inner_foot, rings[0], "Wicker")          # under the wall
    # place board on the +X side: a backing plank and a lone cream face for the place widget
    bx, bw, bh, bz = ro + 0.02, 0.56, 0.36, 0.4
    chamfer_box(m, (bx + 0.03, 0, bz), (0.1, bw, bh), 0.02, "Rim")
    fx = bx + 0.03 + 0.05 + 0.012
    m.one_sided([(fx, -bw / 2 + 0.04, bz - bh / 2 + 0.04), (fx, bw / 2 - 0.04, bz - bh / 2 + 0.04),
                 (fx, bw / 2 - 0.04, bz + bh / 2 - 0.04), (fx, -bw / 2 + 0.04, bz + bh / 2 - 0.04)],
                "Board", (1, 0, 0))
    # sandbags hanging outside on a strap
    for deg in bags:
        a = math.radians(deg + rnd.uniform(-6, 6))
        ca, sa = math.cos(a), math.sin(a)
        r = ro + 0.14
        z = rnd.uniform(0.42, 0.5)
        hull(m, blob(rnd, (r * ca, r * sa, z), (0.105, 0.105, 0.15), n=12, rough=0.1), "Rim")
        tube(m, [((ro + 0.09) * ca, (ro + 0.09) * sa, BASKET_H - 0.03), ((ro + 0.12) * ca, (ro + 0.12) * sa, z + 0.1)],
             0.022, "Wicker")
    return [m.finish()]


def build_basket1():
    return basket("SM_Balloon_Basket1", BASKET_INNER_R[0], 41, (115, 245))


def build_basket2():
    return basket("SM_Balloon_Basket2", BASKET_INNER_R[1], 42, (90, 180, 270))


def build_basket3():
    return basket("SM_Balloon_Basket3", BASKET_INNER_R[2], 43, (70, 180, 250, 300))


# ---- balloon parts -------------------------------------------------------------------------------------------------
def build_envelope():
    m = Mesh("SM_Balloon_Envelope", ["PanelA", "PanelB"], seed=44)
    rnd = m.rnd
    n = ENV_GORES * 2                       # a seam vertex and a mid-gore vertex per gore
    gore = ["PanelA" if (i // 2) % 2 == 0 else "PanelB" for i in range(n)]
    rings = []
    for k, (z, r) in enumerate(ENV_PROFILE):
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r if (i % 2 or k == 0) else r * (ENV_SEAM + (1 - ENV_SEAM) * max(0.0, 1 - k / 2.0))
            if k:
                rr *= 1 + rnd.uniform(-0.012, 0.012)
            pts.append((rr * math.cos(a), rr * math.sin(a), z))
        rings.append(add_ring(m, pts))
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face((a[i], a[j], b[j], b[i]), gore[i])
    fan(m, rings[-1], (0, 0, ENV_H), None, slots=gore)
    # throat: closes the mouth from inside so nobody sees through the balloon from below
    throat = add_ring(m, circle(MOUTH_R * 0.8, 0.9, n))
    for i in range(n):
        j = (i + 1) % n
        m.face((rings[0][j], rings[0][i], throat[i], throat[j]), gore[i])
    c = m.bm.verts.new((0, 0, 1.5))
    for i in range(n):
        m.face((throat[(i + 1) % n], throat[i], c), gore[i])
    return [m.finish()]


def rigging(name, ri, seed):
    m = Mesh(name, ["Iron", "Rope"], seed=seed)
    rb = ri + BASKET_WALL / 2                 # the ropes start on the middle of the wall
    rf = rb + (MOUTH_R - rb) * FRAME_Z / RIG_H
    corners = []
    for q in range(4):
        a = math.radians(45 + 90 * q)
        ca, sa = math.cos(a), math.sin(a)
        tube(m, [(rb * ca, rb * sa, -0.04), (MOUTH_R * ca, MOUTH_R * sa, RIG_H)], 0.028, "Rope")
        corners.append((rf * ca, rf * sa, FRAME_Z))
    for q in range(4):                        # square load frame through the ropes, with a cross for the burners
        tube(m, [corners[q], corners[(q + 1) % 4]], 0.035, "Iron")
    tube(m, [corners[0], corners[2]], 0.03, "Iron")
    tube(m, [corners[1], corners[3]], 0.03, "Iron")
    for x in (-0.14, 0.14):                   # twin burners
        lathe(m, [(FRAME_Z - 0.12, 0.07), (FRAME_Z - 0.05, 0.11), (FRAME_Z + 0.22, 0.11), (FRAME_Z + 0.27, 0.08),
                  (FRAME_Z + 0.33, 0.13), (BURNER_TOP, 0.1)], "Iron", n=8, centre=(x, 0.0))
    # load ring at the envelope mouth
    sec = [(MOUTH_R + 0.05, RIG_H - 0.08), (MOUTH_R + 0.05, RIG_H), (MOUTH_R - 0.04, RIG_H),
           (MOUTH_R - 0.04, RIG_H - 0.08)]
    loops = [add_ring(m, circle(r, z, 12)) for r, z in sec]
    for i in range(4):
        bridge(m, loops[i], loops[(i + 1) % 4], "Iron")
    return [m.finish()]


def build_rigging1():
    return rigging("SM_Balloon_Rigging1", BASKET_INNER_R[0], 45)


def build_rigging2():
    return rigging("SM_Balloon_Rigging2", BASKET_INNER_R[1], 46)


def build_rigging3():
    return rigging("SM_Balloon_Rigging3", BASKET_INNER_R[2], 47)


def build_flame():
    m = Mesh("SM_Balloon_Flame", ["Flame"], seed=48)

    def tongue(cx, cy, h, r, lean):
        prof = [(0.0, 0.55), (0.2, 1.0), (0.48, 0.8), (0.75, 0.42)]
        rings = [add_ring(m, [(cx + x + lean * t * h, cy + y, zz) for x, y, zz in
                              circle(r * k, t * h, 6, rot=20 * i)]) for i, (t, k) in enumerate(prof)]
        for a, b in zip(rings, rings[1:]):
            bridge(m, a, b, "Flame")
        cap(m, rings[0], "Flame", up=False)
        fan(m, rings[-1], (cx + lean * h * 1.2, cy, h), "Flame")

    tongue(0.0, 0.0, FLAME_H, 0.15, 0.04)
    tongue(-0.1, 0.06, FLAME_H * 0.55, 0.085, -0.1)
    tongue(0.09, -0.07, FLAME_H * 0.45, 0.075, 0.12)
    return [m.finish()]


def tether(name, loose):
    m = Mesh(name, ["Wood", "Rope"], seed=49)
    top = Vector((-0.16, 0.0, 0.5))
    tube(m, [(0.02, 0, -0.02), top * 0.5, top], [0.065, 0.07, 0.06], "Wood", n=6, rot=0)
    hull(m, [(top.x + x, y, top.z + z) for x, y, z in circle(0.085, 0.0, 6)] +
         [(top.x - 0.02, 0, top.z + 0.06)], "Wood")                       # mushroomed head
    knot = top * 0.72
    hull(m, [(knot.x + x * 1.0, y, knot.z + x * 0.32 + dz) for x, y, _ in circle(0.1, 0, 6) for dz in (-0.035, 0.035)],
         "Rope")
    pts, k = [], 7
    for i in range(k + 1):
        t = i / k
        pts.append((knot.x + 0.08 + (TETHER_LEN - knot.x - 0.08) * t, 0.0,
                    knot.z + (TETHER_END_Z - knot.z) * t - TETHER_SAG * 4 * t * (1 - t)))
    if loose:
        pts = [(knot.x + .08, 0, knot.z), (.14, .025, .07), (.46, .02, .029), (.84, -.08, .029),
               (1.25, -.14, .029), (1.56, -.03, .029), (1.69, .18, .029), (1.59, .31, .029)]
    tube(m, pts, 0.028, "Rope")
    return [m.finish()]


def build_tether():
    return tether("SM_Balloon_Tether", False)


def build_released():
    return tether("SM_Balloon_Released", True)


def build_pip_empty():
    m = Mesh("SM_Balloon_PipEmpty", ["Pip"], seed=50)
    h, hole = PIP_THICK / 2, PIP_R * 0.55
    sec = [(PIP_R, 0.0), ((PIP_R + hole) / 2 + 0.008, h), ((PIP_R + hole) / 2 - 0.008, h), (hole, 0.0),
           ((PIP_R + hole) / 2 - 0.008, -h), ((PIP_R + hole) / 2 + 0.008, -h)]
    loops = [add_ring(m, circle(r, z, 12)) for r, z in sec]
    for i in range(len(loops)):
        bridge(m, loops[i], loops[(i + 1) % len(loops)], "Pip")
    return [m.finish()]


def build_pip_full():
    m = Mesh("SM_Balloon_PipFull", ["Pip"], seed=51)
    h = PIP_THICK / 2
    lathe(m, [(-h, PIP_R * 0.82), (0.0, PIP_R), (h, PIP_R * 0.82)], "Pip", n=12)
    return [m.finish()]


def build_sandbag():
    m = Mesh("SM_Balloon_Sandbag", ["Sack", "Rope"], seed=52)
    rnd = m.rnd
    hull(m, blob(rnd, (0, 0, -0.06), (0.23, 0.22, 0.21), n=18, rough=0.07, zmin=-0.25), "Sack")
    lathe(m, [(0.12, 0.07), (0.14, 0.082), (0.16, 0.07)], "Rope", n=6)                   # the tie
    lathe(m, [(0.1, 0.06), (0.17, 0.05), (0.25, 0.1)], "Sack", n=6, rot=30)              # flared ruffle
    return [m.finish()]


# ---- scenery -------------------------------------------------------------------------------------------------------
def build_fence_post():
    m = Mesh("SM_Balloon_FencePost", ["Wood", "PanelA", "PanelB"], seed=53)
    tube(m, [(0, 0, -0.05), (0.01, 0.005, 0.8), (0, 0, POST_H - 0.06), (0, 0, POST_H)], [0.095, 0.085, 0.075, 0.04],
         "Wood", n=6, rot=0)
    lathe(m, [(1.02, 0.095), (1.06, 0.105), (1.14, 0.105), (1.18, 0.095)], "PanelB", n=6)
    # pennant: a thin wedge so both sides show, with a kink for a little wave
    t = 0.012
    z0, z1 = POST_H - 0.3, POST_H - 0.04
    zm = (z0 + z1) / 2
    for side in (1, -1):
        y = side * t
        a = m.bm.verts.new((0.06, y, z0))
        b = m.bm.verts.new((0.06, y, z1))
        c = m.bm.verts.new((0.36, y + 0.05, zm + 0.11))
        d = m.bm.verts.new((0.36, y + 0.05, zm - 0.09))
        e = m.bm.verts.new((0.68, y - 0.03, zm))
        for f in ((a, d, c, b), (d, e, c)):
            m.face(f if side > 0 else f[::-1], "PanelA")
    # edges of the wedge
    vs = list(m.bm.verts)[-10:]
    a1, b1, c1, d1, e1, a2, b2, c2, d2, e2 = vs
    for p, q, r, s in ((b1, c1, c2, b2), (c1, e1, e2, c2), (e1, d1, d2, e2), (d1, a1, a2, d2), (a1, b1, b2, a2)):
        m.face((p, q, r, s), "PanelA")
    return [m.finish()]


ASSETS = [
    Asset("SM_Balloon_Meadow", build_meadow, {"Grass": GRASS, "Flowers": mi("Sun")}),
    Asset("SM_Balloon_Tier1", build_tier1, {"Grass": GRASS, "Earth": EARTH}),
    Asset("SM_Balloon_Tier2", build_tier2, {"Grass": GRASS, "Earth": EARTH}),
    Asset("SM_Balloon_Summit", build_summit, {"Grass": GRASS, "Earth": EARTH, "Pad": mi("Gold")}),
    Asset("SM_Balloon_Ramp", build_ramp, {"Path": PATH, "Earth": EARTH}),
    Asset("SM_Balloon_RampFoot", build_ramp_foot, {"Path": PATH, "Earth": EARTH}),
    Asset("SM_Balloon_RampTop", build_ramp_top, {"Path": PATH, "Earth": EARTH}),
    Asset("SM_Balloon_Pad", build_pad, {"Boards": WICKER, "Light": SACK, "Rim": WICKER}),
    Asset("SM_Balloon_Surround", build_surround, {"Grass": GRASS}),
    Asset("SM_Balloon_Released", build_released, {"Wood": WOOD, "Rope": ROPE}),
    Asset("SM_Balloon_Step", build_step, {"Grass": GRASS, "Earth": EARTH}),
    Asset("SM_Balloon_Basket1", build_basket1, {"Wicker": WICKER, "Rim": SACK, "Board": CREAM}),
    Asset("SM_Balloon_Basket2", build_basket2, {"Wicker": WICKER, "Rim": SACK, "Board": CREAM}),
    Asset("SM_Balloon_Basket3", build_basket3, {"Wicker": WICKER, "Rim": SACK, "Board": CREAM}),
    Asset("SM_Balloon_Envelope", build_envelope, {"PanelA": mi("BalloonRed"), "PanelB": mi("BalloonCream")}),
    Asset("SM_Balloon_Rigging1", build_rigging1, {"Iron": IRON, "Rope": ROPE}),
    Asset("SM_Balloon_Rigging2", build_rigging2, {"Iron": IRON, "Rope": ROPE}),
    Asset("SM_Balloon_Rigging3", build_rigging3, {"Iron": IRON, "Rope": ROPE}),
    Asset("SM_Balloon_Flame", build_flame, {"Flame": FLAME}),
    Asset("SM_Balloon_Tether", build_tether, {"Wood": WOOD, "Rope": ROPE}),
    Asset("SM_Balloon_PipEmpty", build_pip_empty, {"Pip": CREAM}),
    Asset("SM_Balloon_PipFull", build_pip_full, {"Pip": CREAM}),
    Asset("SM_Balloon_Sandbag", build_sandbag, {"Sack": SACK, "Rope": ROPE}),
    Asset("SM_Balloon_FencePost", build_fence_post, {"Wood": WOOD, "PanelA": mi("CandyRed"),
                                                     "PanelB": mi("Blueberry")}),
]
# Collide with the visual mesh (complex as simple): everything a ball can touch.
COMPLEX = ["SM_Balloon_RampFoot", "SM_Balloon_RampTop", "SM_Balloon_Meadow", "SM_Balloon_Tier1", "SM_Balloon_Tier2", "SM_Balloon_Summit", "SM_Balloon_Ramp",
           "SM_Balloon_Step", "SM_Balloon_Basket1", "SM_Balloon_Basket2", "SM_Balloon_Basket3"]
NO_COLLISION = ["SM_Balloon_Released", "SM_Balloon_Surround", "SM_Balloon_Pad", "SM_Balloon_Envelope", "SM_Balloon_Rigging1", "SM_Balloon_Rigging2", "SM_Balloon_Rigging3",
                "SM_Balloon_Flame", "SM_Balloon_Tether", "SM_Balloon_PipEmpty", "SM_Balloon_PipFull",
                "SM_Balloon_Sandbag", "SM_Balloon_FencePost"]
