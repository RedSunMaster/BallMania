"""Harbour, lighthouse, boats and lakeside: general purpose pack for the Tide Turner board, the pier arcade, Crate
Expectations (dry dock), Glow Net (lakeside camp at dusk) and coastal race courses. Complements SM_Dock_* (deck,
pilings, crates). Front faces +X. Origin at the centre of the foot (z = 0) unless said. Boats run along X, bow to +X,
and sit with their origin on the water line (z = 0 is the water surface; the hull reaches below it).

  * SM_Harbour_Lighthouse     striped octagonal tower on a stone plinth, door and steps facing +X, gallery rail,
        glowing lamp room, slate cap. ~4.8 x 4.8 x 16 m. 3 hulls (plinth, tower, top).
  * SM_Harbour_Rowboat        hollow wooden rowboat, white rub rail, two thwarts, two oars shipped inside.
        ~3.5 x 1.5 x 0.8 m. Origin at the water line. 2 hulls (fore and aft).
  * SM_Harbour_FishingBoat    blue fishing boat with a red bottom, raised foredeck, white wheelhouse with a red roof,
        mast and derrick boom, life ring. ~8 x 3 x 6 m. Origin at the water line. 3 hulls (hull fore, aft, wheelhouse).
  * SM_Harbour_Canoe          red open canoe, upswept ends, wooden gunwales and seats, a paddle across it.
        ~4 x 0.9 x 0.7 m (paddle out to 1.7 m wide). Origin at the water line. 2 hulls.
  * SM_Harbour_Buoy           red marker buoy with a white band, iron cage and glowing lamp. ~1 x 1 x 2 m.
        Origin at the water line. 2 hulls (float, cage).
  * SM_Harbour_Jetty          4 m (along X) x 2 m lake jetty section on posts. Origin at the centre of the deck top.
        Posts every 2 m so sections tile along X with even spacing. 1 box (the deck).
  * SM_Harbour_Bollard        iron mooring bollard with a rope loop trailing off along +X. ~0.85 x 0.5 x 0.62 m.
        1 hull (bollard only).
  * SM_Harbour_NetPile        heap of folded teal net with diagonal mesh cords draped over it, a float line with
        orange floats, a tongue of net spilling out along +X. ~1.8 x 1.2 x 0.5 m (~900 tris, medium). No collision.
  * SM_Harbour_LobsterPot     two stacked D-shaped creels: wood hoops and slats with open gaps, navy net end walls,
        an entrance ring on +X and a net funnel inside; a yellow float. ~1.15 x 0.85 x 0.95 m (~800 tris, medium). 1 box.
  * SM_Harbour_Anchor         big iron anchor (arms along Y, facing +X) leaning back on a wooden post.
        ~0.9 x 1.3 x 1.8 m. 3 hulls (shank, arms, post).
  * SM_Harbour_Seagull        cartoon seagull standing, looking along +X. ~0.6 x 0.2 x 0.43 m. Origin at its feet.
        No collision.
  * SM_Harbour_DockWall       4 m (along Y) painted stone quay wall with tide marks and an iron ladder. Origin at the
        TOP FRONT EDGE centre: the walking top is z = 0, the wall face is the x = 0 plane facing +X and runs down 5 m;
        the wall body runs back to x = -1.5. Tiles along Y. 1 box.
  * SM_Harbour_DockWall_Plain same wall with a mooring ring and no ladder, to tile between ladder sections. 1 box.
  * SM_Harbour_PierLamp       teal double-headed pier lamp, heads along X. ~1.2 x 0.4 x 3.5 m. 1 box (the post).
  * SM_Harbour_Sailboat       small white sailboat, blue stripes, fin keel, white main sail with a blue band, jib on a
        forestay. ~4.2 x 1.6 x 6.5 m (fin keel 0.75 m below the water). Origin at the water line. 4 hulls (hull fore,
        aft, main sail, jib).
  * SM_Harbour_LifeRing       red and white life ring hung on a short post, facing +X. ~0.3 x 0.7 x 1.4 m. 1 box.
"""
import math
from kit_lib import *
from mathutils import Matrix
from props_palette import mi
from magma import hull, blob, obox
from dock import loft, beam
from graveyard import limb

# TUNE
SEG = 8                     # sides of round towers, posts and floats
BOAT_STATIONS = 9           # cross-sections along a boat hull (chunky facets)
LIGHT_H = 11.2              # lighthouse tower height to the gallery, m
LIGHT_R0, LIGHT_R1 = 1.75, 1.15   # lighthouse tower radius at the foot and at the gallery
JETTY_LEN, JETTY_W, JETTY_POST = 4.0, 2.0, 1.5   # jetty section length (X), width (Y), post depth below the deck
WALL_LEN, WALL_H, WALL_D = 4.0, 5.0, 1.5        # quay wall length (Y), height and depth (X)
NET_CORD_GAP, NET_CORD_ANGLE = 0.24, 38   # net pile: spacing and angle of the mesh cords over the heap
SAIL_BAND = [2.2, 2.75]     # sailboat: bottom and top of the coloured band across the main sail
TIDE_H = 1.8                # how far the tide marks (weed) reach up the quay wall from its foot


# ---- helpers -------------------------------------------------------------------------------------------------------
def mark(m):
    return set(m.bm.verts)


def xform(m, before, rot=None, offset=(0, 0, 0), pivot=(0, 0, 0)):
    """Move every vert added since `before`: rotate about `pivot` by the 3x3 Matrix `rot`, then add `offset`."""
    piv, off = Vector(pivot), Vector(offset)
    for v in m.bm.verts:
        if v in before:
            continue
        p = v.co - piv
        if rot is not None:
            p = rot @ p
        v.co = p + piv + off


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 3, "Z")


def ry(deg):
    return Matrix.Rotation(math.radians(deg), 3, "Y")


def rx(deg):
    return Matrix.Rotation(math.radians(deg), 3, "X")


def frames(pts):
    """Parallel-transport frames along a polyline so rings do not twist round a bend."""
    pts = [Vector(p) for p in pts]
    out, u = [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u - d * u.dot(d)).normalized()
        out.append((p, d, u, d.cross(u)))
    return out


def tube(m, pts, radii, slot, n=6, closed=False):
    """Round bar along a polyline; `slot` is one slot or a list per band. closed=True joins the last ring to the
    first (a loop of rope)."""
    loops = []
    for (p, d, u, v), r in zip(frames(pts), radii):
        loops.append(add_ring(m, [p + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r
                                  for k in range(n)]))
    slots = slot if isinstance(slot, list) else [slot] * len(loops)
    pairs = list(zip(loops, loops[1:])) + ([(loops[-1], loops[0])] if closed else [])
    for i, (a, b) in enumerate(pairs):
        bridge(m, a, b, slots[i % len(slots)])
    if not closed:
        cap(m, loops[0], slots[0], up=False)
        cap(m, loops[-1], slots[-1])


def torus(m, centre, R, r, slots, nseg=10, nside=5, rot=None):
    """Ring (life ring, mooring ring, rope loop) in the XY plane, turned by `rot`; band i uses slots[i % len]."""
    rot = rot or Matrix.Identity(3)
    c = Vector(centre)
    loops = []
    for i in range(nseg):
        a = 2 * math.pi * i / nseg
        loops.append(add_ring(m, [c + rot @ Vector(((R + r * math.cos(2 * math.pi * k / nside)) * math.cos(a),
                                                    (R + r * math.cos(2 * math.pi * k / nside)) * math.sin(a),
                                                    r * math.sin(2 * math.pi * k / nside)))
                                  for k in range(nside)]))
    for i in range(nseg):
        bridge(m, loops[i], loops[(i + 1) % nseg], slots[i % len(slots)])


def post(m, a, b, w, slot):
    """Square post from a to b, w wide."""
    a, b = Vector(a), Vector(b)
    d = b - a
    ref = Vector((0, 1, 0)) if abs(d.normalized().y) < 0.9 else Vector((1, 0, 0))
    obox(m, (a + b) / 2, d, ref, (d.length, w, w), slot)


def lens(m, pts3, thick, bulge, normal, slot):
    """A thin faceted plate (sail, blade, fluke) through a 2D-ish outline: the hull of the outline pushed both ways
    along `normal`, with an extra bulge in the middle on the + side."""
    n = Vector(normal).normalized()
    pts = [Vector(p) for p in pts3]
    c = sum(pts, Vector()) / len(pts)
    out = [p + n * thick / 2 for p in pts] + [p - n * thick / 2 for p in pts]
    if bulge:
        out += [p.lerp(c, 0.5) + n * (thick / 2 + bulge) for p in pts]
    return hull(m, out, slot)


def clip_z(poly, zc, keep_above):
    """Clip a closed (x, z) polygon to z >= zc (keep_above) or z <= zc."""
    out = []
    inside = lambda p: p[1] >= zc if keep_above else p[1] <= zc
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        if inside(p):
            out.append(p)
        if inside(p) != inside(q):
            t = (zc - p[1]) / (q[1] - p[1])
            out.append((p[0] + (q[0] - p[0]) * t, zc))
    return out


class Boat:
    """Hollow lofted boat hull along X (bow +X), with thick gunwales.

    outer: [(a, b, slot)] from the gunwale top down: half width a (x the station's half beam) at depth b (x the
    station's depth from gunwale to keel); slot is the band to the next point (the last one: to the keel).
    inner: the same for the inside, from the gunwale top down to the floor; the inside depth fades to a deck at the
    ends (`flo` = |t| where the fade starts and ends), so bow and stern are solid.
    """
    def __init__(s, L, B, zg, zk, th, outer, keel_b, inner, cap_slot, transom_slot, sheer=(0.15, 0.08),
                 rise=(0.3, 0.1), ends=(0.05, 0.55), din=None, flo=(0.55, 0.88), n=BOAT_STATIONS, pw=(2.2, 3.0)):
        s.__dict__.update(L=L, B=B, Zg=zg, Zk=zk, th=th, outer=outer, keel_b=keel_b, inner=inner, cap_slot=cap_slot,
                          transom_slot=transom_slot, sheer=sheer, rise=rise, ends=ends, din=din, flo=flo, n=n, pw=pw)

    def hw(s, t):
        bow = t > 0
        e = s.ends[0] if bow else s.ends[1]
        p = s.pw[0] if bow else s.pw[1]
        return s.B / 2 * max(e, (1 - abs(t) ** p) ** 0.5)

    def zg(s, t):
        return s.Zg + (s.sheer[0] if t > 0 else s.sheer[1]) * t * t

    def zk(s, t):
        return min(s.Zk + (s.rise[0] if t > 0 else s.rise[1]) * abs(t) ** 3, s.zg(t) - 0.12)

    def depth_in(s, t):
        a, b = s.flo
        f = 1.0 if abs(t) <= a else max(0.06, 1.0 - (abs(t) - a) / (b - a))
        f = f * f * (3 - 2 * f) if f < 1 else 1.0
        d = s.din if s.din is not None else (s.zg(t) - s.zk(t) - s.th * 1.3)
        return max(0.03, d * max(0.06, f))

    def floor(s, t):
        return s.zg(t) - s.depth_in(t) * s.inner[-1][1]

    def x(s, t):
        return t * s.L / 2

    def station(s, t):
        x, hw, g = s.x(t), s.hw(t), s.zg(t)
        dep = g - s.zk(t)
        din = s.depth_in(t)
        ol = [(x, hw * a, g - dep * b) for a, b, _ in s.outer]
        il = [(x, max(0.012, hw * a - s.th), g - din * b) for a, b, _ in s.inner]
        keel = (x, 0.0, g - dep * s.keel_b)
        icen = (x, 0.0, g - din * s.inner[-1][1])
        pts = ol + [keel] + [(p[0], -p[1], p[2]) for p in ol[::-1]] + [(p[0], -p[1], p[2]) for p in il] + [icen] + il[::-1]
        so = [sl for _, _, sl in s.outer]
        si = [sl for _, _, sl in s.inner]
        # one slot per loop edge: down the left outside, keel, up the right outside, gunwale cap, down the right
        # inside, floor, up the left inside, gunwale cap
        k, mm = len(so), len(si)
        edges = so[:k - 1] + [so[-1]] + [so[-1]] + so[:k - 1][::-1] + [s.cap_slot] + si[:mm - 1] + [si[-1]] + [si[-1]] + \
            si[:mm - 1][::-1] + [s.cap_slot]
        return pts, edges, ol + [keel]

    def build(s, m):
        rings, hullpts = [], []
        for i in range(s.n):
            t = -1 + 2 * i / (s.n - 1)
            pts, edges, outer = s.station(t)
            rings.append((add_ring(m, pts), edges))
            hullpts.append((t, outer + [(p[0], -p[1], p[2]) for p in outer]))
        for (a, ea), (b, _) in zip(rings, rings[1:]):
            n = len(a)
            for j in range(n):
                m.face((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]), ea[j])
        cap(m, rings[0][0], s.transom_slot, fill=True)
        cap(m, rings[-1][0], s.cap_slot, fill=True)
        s.hullpts = hullpts
        return rings

    def collision(s, name, split=0.0, extra=()):
        aft = [p for t, ps in s.hullpts if t <= split + 1e-6 for p in ps]
        fore = [p for t, ps in s.hullpts if t >= split - 1e-6 for p in ps]
        shrink = lambda ps: [(p[0] * 0.98, p[1] * 0.95, p[2]) for p in ps]
        return collision_hulls(name, [shrink(aft), shrink(fore)] + list(extra))


# ---- lighthouse ----------------------------------------------------------------------------------------------------
def build_lighthouse():
    name = "SM_Harbour_Lighthouse"
    m = Mesh(name, ["Tower", "Stripe", "Gallery", "Lamp", "Roof", "Base"], seed=301)
    rnd = m.rnd
    # plinth: two chunky octagonal steps of stone
    loft(m, SEG, [(2.4, 0.0, "Base"), (2.3, 0.35, "Base"), (2.3, 0.35, "Base")], turn=22.5)
    loft(m, SEG, [(2.05, 0.3, "Base"), (1.98, 0.62, "Base"), (1.98, 0.62, "Base")], turn=22.5)
    # tower: tapered octagon in white and red bands
    z0, z1 = 0.6, LIGHT_H
    bands = ["Tower", "Stripe", "Tower", "Stripe", "Tower", "Stripe"]
    levels = []
    for i in range(len(bands) + 1):
        z = z0 + (z1 - z0) * i / len(bands)
        r = LIGHT_R0 + (LIGHT_R1 - LIGHT_R0) * i / len(bands)
        levels.append((r, z, bands[min(i, len(bands) - 1)]))
    loft(m, SEG, levels, turn=22.5)
    # corbel flaring out under the gallery, then the gallery deck
    loft(m, SEG, [(LIGHT_R1 - 0.02, z1 - 0.35, "Gallery"), (1.75, z1 + 0.05, "Gallery"), (1.85, z1 + 0.1, "Gallery"),
                  (1.85, z1 + 0.3, "Gallery")], turn=22.5)
    deck = z1 + 0.3
    # gallery rail: posts and a top rail, chunky
    rr, rh = 1.72, 0.85
    tops = []
    for i in range(SEG):
        a = math.radians(22.5 + 45 * i)
        p = (rr * math.cos(a), rr * math.sin(a))
        beam(m, (p[0], p[1], deck - 0.02), (p[0], p[1], deck + rh), 0.045, "Gallery", n=5)
        tops.append((p[0], p[1], deck + rh))
    for i in range(SEG):
        beam(m, tops[i], tops[(i + 1) % SEG], 0.04, "Gallery", n=5)
        a, b = Vector(tops[i]), Vector(tops[(i + 1) % SEG])
        beam(m, a - Vector((0, 0, rh * 0.5)), b - Vector((0, 0, rh * 0.5)), 0.03, "Gallery", n=5)
    # lamp room: low white wall, glowing glass with dark mullions, rim
    loft(m, SEG, [(1.05, deck - 0.05, "Tower"), (1.05, deck + 0.45, "Tower"), (1.05, deck + 0.45, "Tower")], turn=22.5)
    g0, g1 = deck + 0.45, deck + 2.0
    loft(m, SEG, [(0.92, g0 - 0.02, "Lamp"), (0.92, g1, "Lamp"), (0.92, g1, "Lamp")], turn=22.5)
    for i in range(SEG):
        a = math.radians(22.5 + 45 * i)
        p = (0.96 * math.cos(a), 0.96 * math.sin(a))
        post(m, (p[0], p[1], g0 - 0.02), (p[0], p[1], g1 + 0.02), 0.09, "Gallery")
    loft(m, SEG, [(1.12, g1, "Gallery"), (1.12, g1 + 0.16, "Gallery"), (1.12, g1 + 0.16, "Gallery")], turn=22.5)
    # roof: faceted cone, ball and spike
    loft(m, SEG, [(1.3, g1 + 0.14, "Roof"), (1.3, g1 + 0.24, "Roof"), (0.16, g1 + 1.45, "Roof"),
                  (0.16, g1 + 1.45, "Roof")], turn=22.5)
    hull(m, blob(rnd, (0, 0, g1 + 1.62), (0.2, 0.2, 0.2), n=10, rough=0.04), "Gallery")
    beam(m, (0, 0, g1 + 1.7), (0, 0, 16.0), 0.035, "Gallery", n=4)
    # door and steps on +X, two small windows up the front and one at the back
    ap = lambda z: (LIGHT_R0 + (LIGHT_R1 - LIGHT_R0) * (z - z0) / (z1 - z0)) * math.cos(math.radians(22.5))
    chamfer_box(m, (ap(1.5) - 0.02, 0, 1.55), (0.14, 0.95, 1.9), 0.04, "Stripe")          # red door
    chamfer_box(m, (ap(1.5) + 0.03, 0, 2.6), (0.16, 1.15, 0.18), 0.04, "Base")          # lintel
    chamfer_box(m, (2.25, 0, 0.18), (0.6, 1.2, 0.36), 0.04, "Base")                      # step 1
    for z, w, h in ((4.6, 0.42, 0.7), (8.1, 0.38, 0.62)):
        chamfer_box(m, (ap(z) - 0.01, 0, z), (0.12, w, h), 0.03, "Gallery")
    for z in (6.3,):
        chamfer_box(m, (-(ap(z) - 0.01), 0, z), (0.12, 0.38, 0.62), 0.03, "Gallery")
    cols = collision_hulls(name, [
        [(2.35 * math.cos(math.radians(22.5 + 45 * i)), 2.35 * math.sin(math.radians(22.5 + 45 * i)), z)
         for i in range(SEG) for z in (0.0, 0.6)],
        [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i)), z)
         for i in range(SEG) for r, z in ((LIGHT_R0 - 0.05, 0.5), (LIGHT_R1 - 0.05, z1))],
        [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i)), z)
         for i in range(SEG) for r, z in ((1.8, z1), (1.8, deck + rh), (1.1, g1 + 0.2))] + [(0, 0, g1 + 1.5)]])
    return [m.finish(triangulate=True)] + cols


# ---- boats ---------------------------------------------------------------------------------------------------------
def rowboat_hull():
    return Boat(L=3.5, B=1.38, zg=0.3, zk=-0.26, th=0.07,
                outer=[(1.0, 0.0, "Trim"), (1.06, 0.09, "Trim"), (1.0, 0.18, "Hull"), (0.93, 0.5, "Hull"),
                       (0.66, 0.86, "Hull"), (0.22, 1.0, "Hull")], keel_b=1.07,
                inner=[(1.0, 0.0, "Hull"), (0.95, 0.45, "Hull"), (0.7, 0.86, "Bench"), (0.22, 1.0, "Bench")],
                cap_slot="Trim", transom_slot="Hull", sheer=(0.2, 0.1), rise=(0.32, 0.1), ends=(0.05, 0.56))


def build_rowboat():
    name = "SM_Harbour_Rowboat"
    m = Mesh(name, ["Hull", "Trim", "Bench", "Oar"], seed=311)
    b = rowboat_hull()
    b.build(m)
    for t, wid in ((-0.5, 0.3), (0.15, 0.26)):                         # stern seat and middle thwart
        x, z = b.x(t), b.zg(t) - 0.17
        half = b.hw(t) * 0.96 - b.th * 0.5
        chamfer_box(m, (x, 0, z), (wid, 2 * half, 0.06), 0.02, "Bench", jitter=0.005)
    for s in (-1, 1):                                                   # oarlocks on the gunwale
        x = b.x(0.15)
        chamfer_box(m, (x, s * (b.hw(0.15) - 0.03), b.zg(0.15) + 0.05), (0.08, 0.08, 0.1), 0.02, "Trim")
    # two oars shipped inside: across the thwarts, blades forward on the bow deck
    for s, lift in ((-1, 0.0), (1, 0.025)):
        y0, y1 = s * 0.32, s * 0.14
        a = Vector((b.x(-0.82), y0, b.zg(-0.5) - 0.06 + lift))
        c = Vector((b.x(0.62), y1, b.zg(0.62) - 0.02 + lift))
        beam(m, a, c, 0.03, "Oar", n=5)
        d = (c - a).normalized()
        tip = c + d * 0.55
        side = Vector((-d.y, d.x, 0)).normalized()
        lens(m, [c - side * 0.04, c + side * 0.04, tip + side * 0.08 + Vector((0, 0, 0.03)),
                 tip - side * 0.08 + Vector((0, 0, 0.03))], 0.03, 0.0, (0, 0, 1), "Oar")
        beam(m, a - d * 0.12, a, 0.04, "Bench", n=5)                     # grip
    return [m.finish(triangulate=True)] + b.collision(name)


def build_fishing_boat():
    name = "SM_Harbour_FishingBoat"
    m = Mesh(name, ["Hull", "Bottom", "Trim", "Deck", "Cabin", "Roof", "Mast", "Window"], seed=321)
    b = Boat(L=8.0, B=2.9, zg=0.85, zk=-0.72, th=0.13,
             outer=[(1.0, 0.0, "Trim"), (1.03, 0.07, "Trim"), (1.0, 0.14, "Hull"), (0.97, 0.53, "Bottom"),
                    (0.76, 0.85, "Bottom"), (0.25, 1.0, "Bottom")], keel_b=1.06,
             inner=[(1.0, 0.0, "Trim"), (1.0, 0.96, "Deck"), (0.8, 1.0, "Deck")],
             cap_slot="Trim", transom_slot="Hull", sheer=(0.55, 0.15), rise=(0.75, 0.3), ends=(0.05, 0.7),
             din=0.6, flo=(0.45, 0.92), pw=(1.6, 3.0))
    b.build(m)
    # wheelhouse aft of the middle
    tc = -0.38
    cx, deck = b.x(tc), b.floor(tc)
    cw, cd, ch = 1.9, 1.85, 1.75
    chamfer_box(m, (cx, 0, deck + ch / 2 - 0.05), (cw, cd, ch + 0.1), 0.07, "Cabin")
    chamfer_box(m, (cx + 0.1, 0, deck + ch + 0.08), (cw + 0.55, cd + 0.4, 0.16), 0.05, "Roof")        # roof, overhang
    chamfer_box(m, (cx, 0, deck + 0.3), (cw + 0.04, cd + 0.04, 0.12), 0.03, "Roof")                    # red skirt
    for y in (-0.55, 0.0, 0.55):                                                                       # front windows
        chamfer_box(m, (cx + cw / 2 + 0.01, y, deck + ch - 0.45), (0.05, 0.42, 0.5), 0.02, "Window")
    for s in (-1, 1):                                                                                  # side windows
        for x in (cx + 0.45, cx - 0.35):
            chamfer_box(m, (x, s * (cd / 2 + 0.01), deck + ch - 0.45), (0.5, 0.05, 0.45), 0.02, "Window")
    chamfer_box(m, (cx - cw / 2 - 0.01, 0, deck + 0.85), (0.05, 0.7, 1.4), 0.02, "Roof")                # back door
    # life ring on the wheelhouse side
    torus(m, (cx - 0.05, cd / 2 + 0.07, deck + 0.95), 0.25, 0.065, ["Roof", "Trim"], nseg=8, nside=4, rot=rx(90))
    # mast forward of the wheelhouse, crosstree, derrick boom angled forward
    mx = b.x(0.22)
    md = b.floor(0.22)
    loft(m, 6, [(0.11, md - 0.05, "Mast"), (0.07, 5.25, "Mast"), (0.07, 5.25, "Mast")], centre=(mx, 0))
    beam(m, (mx, -0.75, 4.2), (mx, 0.75, 4.2), 0.05, "Mast", n=5)
    beam(m, (mx + 0.08, 0, md + 1.1), (b.x(0.78), 0, b.zg(0.78) + 1.4), 0.06, "Mast", n=5)               # boom
    beam(m, (mx, 0, 4.1), (b.x(0.78), 0, b.zg(0.78) + 1.42), 0.015, "Mast", n=4)                         # topping lift
    chamfer_box(m, (mx, 0, 5.3), (0.2, 0.2, 0.12), 0.03, "Roof")                                          # masthead light box
    # a couple of fish crates on the aft deck
    for x, y, yaw in ((b.x(-0.78), 0.45, 8), (b.x(-0.72), -0.35, -12)):
        z = b.floor(-0.75)
        v0 = mark(m)
        chamfer_box(m, (0, 0, 0.14), (0.55, 0.4, 0.28), 0.03, "Roof")
        chamfer_box(m, (0, 0, 0.27), (0.48, 0.33, 0.04), 0.01, "Deck")
        xform(m, v0, rz(yaw), (x, y, z))
    extra = [[(x, y, z) for x in (cx - cw / 2, cx + cw / 2) for y in (-cd / 2, cd / 2) for z in (deck, deck + ch + 0.1)]]
    return [m.finish(triangulate=True)] + b.collision(name, split=0.0, extra=extra)


def build_canoe():
    name = "SM_Harbour_Canoe"
    m = Mesh(name, ["Hull", "Gunwale", "Paddle"], seed=331)
    b = Boat(L=4.0, B=0.86, zg=0.2, zk=-0.17, th=0.045,
             outer=[(1.0, 0.0, "Gunwale"), (1.07, 0.13, "Gunwale"), (1.0, 0.26, "Hull"), (0.94, 0.5, "Hull"),
                    (0.66, 0.84, "Hull"), (0.24, 0.98, "Hull")], keel_b=1.02,
             inner=[(1.0, 0.0, "Hull"), (0.94, 0.5, "Hull"), (0.66, 0.85, "Hull"), (0.24, 1.0, "Hull")],
             cap_slot="Gunwale", transom_slot="Hull", sheer=(0.34, 0.34), rise=(0.3, 0.3), ends=(0.04, 0.04),
             flo=(0.72, 0.95), pw=(2.0, 2.0), n=11)
    b.build(m)
    for t, wid in ((-0.62, 0.22), (0.0, 0.12), (0.62, 0.22)):        # stern seat, yoke, bow seat
        x = b.x(t)
        z = b.zg(t) - (0.09 if t != 0 else 0.02)
        half = b.hw(t) * 0.97 - b.th * 0.5
        chamfer_box(m, (x, 0, z), (wid, 2 * half, 0.045), 0.015, "Gunwale")
    # paddle lying across the gunwales, blade out over the +Y side
    a = Vector((b.x(-0.25), -b.hw(-0.25) - 0.15, b.zg(-0.25) + 0.05))
    c = Vector((b.x(0.12), b.hw(0.12) + 0.15, b.zg(0.12) + 0.06))
    d = (c - a).normalized()
    beam(m, a, c, 0.022, "Paddle", n=5)
    side = Vector((-d.y, d.x, 0)).normalized()
    tip = c + d * 0.5
    lens(m, [c - side * 0.05, c + side * 0.05, c + d * 0.12 + side * 0.09, tip + side * 0.07, tip + d * 0.04,
             tip - side * 0.07, c + d * 0.12 - side * 0.09], 0.025, 0.0, (0, 0, 1), "Paddle")
    beam(m, a - side * 0.07, a + side * 0.07, 0.025, "Paddle", n=5)  # T grip
    return [m.finish(triangulate=True)] + b.collision(name)


def build_sailboat():
    name = "SM_Harbour_Sailboat"
    m = Mesh(name, ["Hull", "Stripe", "Deck", "Sail", "Mast"], seed=341)
    b = Boat(L=4.0, B=1.5, zg=0.34, zk=-0.24, th=0.07,
             outer=[(1.0, 0.0, "Stripe"), (1.04, 0.11, "Stripe"), (1.0, 0.22, "Hull"), (0.96, 0.46, "Stripe"),
                    (0.93, 0.58, "Hull"), (0.62, 0.88, "Hull"), (0.2, 1.0, "Hull")], keel_b=1.05,
             inner=[(1.0, 0.0, "Hull"), (0.97, 0.6, "Deck"), (0.6, 0.98, "Deck")],
             cap_slot="Hull", transom_slot="Hull", sheer=(0.22, 0.06), rise=(0.3, 0.08), ends=(0.05, 0.6),
             din=0.4, flo=(0.3, 0.6))
    b.build(m)
    # fin keel and rudder
    kz = b.zk(0.0) * 1.0 - 0.02
    hull(m, [(x, y, z) for x, y in ((0.55, 0.05), (0.55, -0.05), (-0.25, 0.05), (-0.25, -0.05)) for z in (kz + 0.08,)] +
         [(0.25, 0.06, kz - 0.5), (0.25, -0.06, kz - 0.5), (-0.15, 0.06, kz - 0.5), (-0.15, -0.06, kz - 0.5)], "Stripe")
    rx0 = b.x(-1.0)
    hull(m, [(rx0 + 0.02, s * 0.035, z) for s in (-1, 1) for z in (0.25, -0.35)] +
         [(rx0 - 0.25, s * 0.035, z) for s in (-1, 1) for z in (0.05, -0.38)], "Mast")
    beam(m, (rx0 + 0.02, 0, 0.32), (rx0 + 0.55, 0, 0.5), 0.025, "Mast", n=4)   # tiller
    # mast, boom, sail along X
    mx = 0.45
    loft(m, 6, [(0.06, b.floor(0.2) - 0.02, "Mast"), (0.04, 5.75, "Mast"), (0.04, 5.75, "Mast")], centre=(mx, 0))
    bz = 1.0
    beam(m, (mx - 0.05, 0, bz), (-1.65, 0, bz + 0.05), 0.04, "Mast", n=5)
    main = [(mx - 0.08, bz + 0.1), (mx - 0.08, 5.6), (mx - 0.6, 3.6), (-1.0, 2.2), (-1.6, bz + 0.13)]
    # main sail in three panels: white, a bold band, white
    cuts = [-1.0] + SAIL_BAND + [99.0]
    for (lo, hi), slot in zip(zip(cuts, cuts[1:]), ("Sail", "Stripe", "Sail")):
        poly = clip_z(clip_z(main, lo, True), hi, False)
        if len(poly) >= 3:
            lens(m, [(x, 0, z) for x, z in poly], 0.04, 0.1, (0, 1, 0), slot)
    # jib: forestay from the bow to high on the mast, sail sheeted a little to +Y
    bow = (b.x(1.0) - 0.05, 0, b.zg(1.0) + 0.02)
    head = (mx + 0.04, 0, 4.6)
    beam(m, bow, (mx + 0.03, 0, 4.7), 0.012, "Mast", n=4)
    jib = [(bow[0] - 0.15, 0.0, bow[2] + 0.2), (head[0] + 0.06, 0.0, head[2] - 0.1), (mx + 0.25, 0.32, bz + 0.05)]
    lens(m, jib, 0.035, 0.08, (-0.25, 1, 0.05), "Sail")
    # pennant at the masthead
    hull(m, [(mx, 0.0, 5.75), (mx, 0.0, 5.55), (mx - 0.55, 0.0, 5.68), (mx, 0.02, 5.65), (mx, -0.02, 5.65)], "Stripe")
    extra = [[(mx - 0.1, s * 0.04, z) for s in (-1, 1) for z in (bz, 5.5)] + [(-1.55, s * 0.04, bz) for s in (-1, 1)],
             [jib[0], jib[1], jib[2], (jib[0][0], -0.04, jib[0][2]), (jib[1][0], -0.04, jib[1][2])]]
    return [m.finish(triangulate=True)] + b.collision(name, extra=extra)


# ---- water and lakeside --------------------------------------------------------------------------------------------
def build_buoy():
    name = "SM_Harbour_Buoy"
    m = Mesh(name, ["Float", "Band", "Cage", "Lamp"], seed=351)
    loft(m, SEG, [(0.18, -0.38, "Float"), (0.42, -0.22, "Float"), (0.5, 0.05, "Band"), (0.5, 0.2, "Float"),
                  (0.42, 0.36, "Float"), (0.3, 0.42, "Float")], turn=22.5)
    # white band proud of the float
    loft(m, SEG, [(0.51, 0.06, "Band"), (0.53, 0.07, "Band"), (0.53, 0.2, "Band"), (0.51, 0.21, "Band")], turn=22.5)
    # cage: four legs to a top platform, a mid ring
    top = 1.45
    for i in range(4):
        a = math.radians(45 + 90 * i)
        beam(m, (0.27 * math.cos(a), 0.27 * math.sin(a), 0.38), (0.12 * math.cos(a), 0.12 * math.sin(a), top), 0.035,
             "Cage", n=5)
    for z, r in ((0.95, 0.2),):
        pts = [(r * math.cos(math.radians(45 + 90 * i)), r * math.sin(math.radians(45 + 90 * i)), z) for i in range(4)]
        for i in range(4):
            beam(m, pts[i], pts[(i + 1) % 4], 0.025, "Cage", n=4)
    loft(m, SEG, [(0.18, top - 0.02, "Cage"), (0.18, top + 0.06, "Cage"), (0.18, top + 0.06, "Cage")], turn=22.5)
    loft(m, 6, [(0.1, top + 0.06, "Lamp"), (0.11, top + 0.28, "Lamp"), (0.11, top + 0.28, "Lamp")])
    loft(m, 6, [(0.14, top + 0.28, "Cage"), (0.14, top + 0.33, "Cage"), (0.03, top + 0.43, "Cage")])
    cols = collision_hulls(name, [
        [(r * math.cos(math.radians(45 * i)), r * math.sin(math.radians(45 * i)), z)
         for i in range(8) for r, z in ((0.4, -0.3), (0.47, 0.1), (0.28, 0.4))],
        [(r * math.cos(math.radians(90 * i + 45)), r * math.sin(math.radians(90 * i + 45)), z)
         for i in range(4) for r, z in ((0.26, 0.4), (0.12, top + 0.3))]])
    return [m.finish(triangulate=True)] + cols


def build_jetty():
    name = "SM_Harbour_Jetty"
    m = Mesh(name, ["Plank", "Post"], seed=361)
    rnd = m.rnd
    n = 12
    w = JETTY_LEN / n
    for i in range(n):
        x = -JETTY_LEN / 2 + w * (i + 0.5)
        dl = rnd.uniform(-0.035, 0.035)
        v0 = mark(m)
        chamfer_box(m, (0, dl, -0.045), (w - 0.035, JETTY_W + rnd.uniform(-0.05, 0.03), 0.09), 0.025, "Plank",
                    jitter=0.006)
        xform(m, v0, rz(rnd.uniform(-1.2, 1.2)), (x, 0, rnd.uniform(-0.008, 0.0)))
    for y in (-0.72, 0.72):                                                          # stringers
        chamfer_box(m, (0, y, -0.19), (JETTY_LEN, 0.14, 0.2), 0.03, "Post")
    for x in (-1.0, 1.0):
        chamfer_box(m, (x, 0, -0.33), (0.16, JETTY_W - 0.1, 0.14), 0.03, "Post")     # cross beam
        for y in (-0.84, 0.84):
            v0 = mark(m)
            loft(m, 6, [(0.12, -JETTY_POST, "Post"), (0.11, -0.1, "Post"), (0.08, -0.06, "Post")])
            xform(m, v0, rz(rnd.uniform(0, 60)), (x + rnd.uniform(-0.03, 0.03), y, 0))
        beam(m, (x, -0.84, -0.4), (x, 0.84, -1.25), 0.045, "Post", n=5)               # cross brace
    return [m.finish(), collision_box(name, (JETTY_LEN, JETTY_W - 0.04, 0.3), (0, 0, -0.15))]


def build_bollard():
    name = "SM_Harbour_Bollard"
    m = Mesh(name, ["Iron", "Rope"], seed=371)
    loft(m, SEG, [(0.25, 0.0, "Iron"), (0.25, 0.06, "Iron"), (0.17, 0.08, "Iron"), (0.15, 0.36, "Iron"),
                  (0.24, 0.48, "Iron"), (0.24, 0.55, "Iron"), (0.14, 0.62, "Iron")], turn=22.5)
    # rope loop round the neck, trailing off along +X
    rz0 = 0.3
    torus(m, (0, 0, rz0), 0.185, 0.04, ["Rope"], nseg=10, nside=5, rot=ry(-8))
    tube(m, [(0.17, 0.02, rz0 - 0.02), (0.3, 0.05, 0.2), (0.38, 0.06, 0.06), (0.48, 0.02, 0.035), (0.6, -0.08, 0.035)],
         [0.04, 0.04, 0.04, 0.04, 0.04], "Rope", n=5)
    cols = collision_hulls(name, [[(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i)), z)
                                   for i in range(SEG) for r, z in ((0.24, 0.0), (0.16, 0.36), (0.23, 0.55))]])
    return [m.finish(triangulate=True)] + cols


def build_net_pile():
    name = "SM_Harbour_NetPile"
    m = Mesh(name, ["Net", "Float", "Line"], seed=381)
    rnd = m.rnd
    # the heap is a stack of flat folded layers (big slabs), each a little smaller and turned, so it reads as cloth
    # piled up rather than as a rock
    layers = [((0.0, 0.0, 0.0), (0.78, 0.6, 0.13), 0), ((0.1, -0.06, 0.1), (0.62, 0.5, 0.13), 25),
              ((-0.12, 0.08, 0.2), (0.5, 0.4, 0.13), -20), ((0.05, 0.0, 0.3), (0.34, 0.3, 0.12), 40)]
    tops = []
    for (cx, cy, cz), (a, b, h), yaw in layers:
        pts = []
        n = 9
        for i in range(n):
            t = 2 * math.pi * i / n
            k = 1 + rnd.uniform(-0.06, 0.06)
            x, y = a * math.cos(t) * k, b * math.sin(t) * k
            pts += [(x, y, 0.0), (x * 0.85, y * 0.85, h + rnd.uniform(-0.03, 0.03))]
        pts = [tuple(rz(yaw) @ Vector(p) + Vector((cx, cy, cz))) for p in pts]
        hull(m, pts, "Net")
        tops.append((cx, cy, cz + h))
    # a tongue of net spilling out along +X onto the ground
    hull(m, [(0.55, -0.2, 0.0), (0.55, 0.15, 0.0), (0.95, -0.25, 0.0), (1.0, 0.05, 0.0), (0.6, -0.1, 0.07),
             (0.85, -0.12, 0.04)], "Net")

    def height(x, y):
        """Top of the heap at (x, y), from the layer slabs (0 off the heap)."""
        best = 0.0
        for (cx, cy, cz), (a, b, h), yaw in layers:
            p = rz(-yaw) @ Vector((x - cx, y - cy, 0))
            r = math.hypot(p.x / (a * 1.05), p.y / (b * 1.05))
            if r < 1.0:
                best = max(best, cz + (h if r <= 0.85 else h * (1 - r) / 0.15))
        if 0.55 <= x <= 1.0 and -0.22 <= y <= 0.1:
            best = max(best, 0.05 * (1.0 - (x - 0.55) / 0.45))
        return best

    # mesh cords: two sets of diagonal lines draped over the heap, so the teal reads as netting, not a rock
    for ang in (NET_CORD_ANGLE, -NET_CORD_ANGLE):
        d = Vector((math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0))
        nrm = Vector((-d.y, d.x, 0))
        for k in range(-2, 3):
            off = nrm * (k * NET_CORD_GAP + 0.04)
            pts = []
            for i in range(-8, 9):
                q = off + d * (i * 0.13)
                # averaged over a small disc so the cord drapes over the fold steps instead of dropping straight down
                z = sum(height(q.x + dx, q.y + dy) for dx, dy in ((0, 0), (0.1, 0), (-0.1, 0), (0, 0.1), (0, -0.1))) / 5
                if z > 0.07:
                    pts.append((q.x, q.y, z + 0.03))
                elif len(pts) >= 3:
                    break
                else:
                    pts = []
            if len(pts) >= 3:
                tube(m, pts, [0.016] * len(pts), "Line", n=3)
    # float line draped over the heap, floats threaded on it
    line = [(-0.75, -0.1, 0.05), (-0.45, -0.25, 0.27), (-0.1, -0.2, 0.42), (0.2, -0.05, 0.44), (0.45, 0.2, 0.3),
            (0.62, 0.42, 0.12), (0.7, 0.55, 0.02)]
    tube(m, line, [0.02] * len(line), "Line", n=4)
    for i in (1, 3, 5):
        p, q = Vector(line[i]), Vector(line[i + 1])
        d = (q - p).normalized()
        c = p.lerp(q, 0.3)
        tube(m, [c - d * 0.07, c - d * 0.05, c + d * 0.05, c + d * 0.07], [0.045, 0.08, 0.08, 0.045], "Float", n=6)
    for c in ((-0.3, 0.42, 0.12), (0.35, -0.5, 0.08)):                      # two loose floats
        tube(m, [(c[0] - 0.07, c[1], c[2]), (c[0] - 0.05, c[1], c[2]), (c[0] + 0.05, c[1], c[2]),
                 (c[0] + 0.07, c[1], c[2])], [0.045, 0.08, 0.08, 0.045], "Float", n=6)
    return [m.finish(triangulate=True)]

def lobster_pot(m, L, W, H, yaw, offset):
    """One D-shaped creel: base board, three wood hoops, slats along the top with real gaps between them, navy net
    end walls and a net funnel inside from the +X entrance (seen through the gaps). Returns the top slat height."""
    v0 = mark(m)
    chamfer_box(m, (0, 0, 0.025), (L, W, 0.05), 0.015, "Frame")                         # base board
    zb, n = 0.05, 6
    arch = lambda k, grow=0.0: ((W / 2 + grow) * math.cos(math.pi * k / n), zb + (H + grow) * math.sin(math.pi * k / n))
    for x in (-L / 2 + 0.03, 0.0, L / 2 - 0.03):                                       # hoops
        tube(m, [(x, *arch(k)) for k in range(n + 1)], [0.024] * (n + 1), "Frame", n=4)
    for k in range(n + 1):                                                              # slats, gaps between them
        y, z = arch(k, 0.035)
        if k in (0, n):
            z = zb + 0.04
        post(m, (-L / 2 - 0.01, y, z), (L / 2 + 0.01, y, z), 0.04, "Frame")
    for sx in (-1, 1):                                                                  # netting end walls
        ring = add_ring(m, [(sx * (L / 2 - 0.035), *arch(k, -0.02)) for k in range(n + 1)])
        cap(m, ring, "Mesh", up=sx > 0)
    # entrance ring and the net funnel running in from it (both sides, so it shows from any gap)
    ez = zb + H * 0.42
    torus(m, (L / 2 - 0.02, 0, ez), 0.1, 0.022, ["Rope"], nseg=8, nside=3, rot=ry(90))
    for flip in (False, True):
        a = add_ring(m, [(L / 2 - 0.04, 0.1 * math.cos(2 * math.pi * k / 6), ez + 0.1 * math.sin(2 * math.pi * k / 6))
                         for k in range(6)])
        b = add_ring(m, [(L * 0.05, 0.04 * math.cos(2 * math.pi * k / 6), ez - 0.04 + 0.04 * math.sin(2 * math.pi * k / 6))
                         for k in range(6)])
        bridge(m, b, a, "Mesh") if flip else bridge(m, a, b, "Mesh")
    xform(m, v0, rz(yaw), offset)
    return offset[2] + zb + H + 0.035 + 0.02


def build_lobster_pot():
    name = "SM_Harbour_LobsterPot"
    m = Mesh(name, ["Frame", "Mesh", "Float", "Rope"], seed=391)
    top = lobster_pot(m, 0.9, 0.64, 0.4, 0, (0, 0, 0))
    lobster_pot(m, 0.76, 0.56, 0.34, 14, (-0.03, 0.03, top))
    # float tied to the front of the lower pot
    loft(m, 6, [(0.03, 0.0, "Float"), (0.1, 0.05, "Float"), (0.11, 0.2, "Float"), (0.06, 0.27, "Float"),
                (0.02, 0.29, "Float")], centre=(0.55, -0.24))
    tube(m, [(0.55, -0.24, 0.28), (0.52, -0.22, 0.34), (0.45, -0.2, 0.3)], [0.015, 0.015, 0.015], "Rope", n=4)
    return [m.finish(triangulate=True), collision_box(name, (0.88, 0.62, 0.9), (0, 0, 0.45))]


def build_anchor():
    name = "SM_Harbour_Anchor"
    m = Mesh(name, ["Iron", "Rust", "Post"], seed=401)
    lean = 15
    v0 = mark(m)
    zc = 0.2                                                       # crown height
    top = 1.82
    # shank: tapered octagon-ish bar
    loft(m, 6, [(0.09, zc, "Iron"), (0.075, top - 0.2, "Iron"), (0.075, top - 0.2, "Iron")], turn=30)
    hull(m, blob(m.rnd, (0, 0, zc), (0.13, 0.13, 0.12), n=10, rough=0.05), "Iron")       # crown knob
    # stock across the top (along X), rusty
    chamfer_box(m, (0, 0, top - 0.38), (0.75, 0.1, 0.1), 0.03, "Rust")
    for s in (-1, 1):
        hull(m, blob(m.rnd, (s * 0.4, 0, top - 0.38), (0.06, 0.06, 0.06), n=8, rough=0.03), "Rust")
    # ring
    torus(m, (0, 0, top - 0.08), 0.15, 0.04, ["Iron"], nseg=8, nside=5, rot=rx(90))
    # arms: arc from the crown up and out along Y
    R = 0.55
    for s in (-1, 1):
        pts, radii = [], []
        for i in range(5):
            th = math.radians(8 + 64 * i / 4)
            pts.append((0, s * R * math.sin(th), zc + R - R * math.cos(th)))
            radii.append(0.08 - 0.022 * i / 4)
        limb(m, pts, radii, "Iron", n=6)
        tip = Vector(pts[-1])
        out = (Vector(pts[-1]) - Vector(pts[-2])).normalized()
        sideways = Vector((0, -out.z, out.y)) * s                   # in the YZ plane, pointing back toward the shank
        fl = [tip - out * 0.18, tip + out * 0.2, tip - out * 0.12 + sideways * 0.18 * s,
              tip - out * 0.12 - sideways * 0.18 * s]
        lens(m, [tuple(p) for p in fl], 0.05, 0.03, (1, 0, 0), "Rust")
    xform(m, v0, ry(-lean))                                        # top leans back toward -X
    # wooden post the anchor leans on
    loft(m, 6, [(0.12, 0.0, "Post"), (0.11, 1.25, "Post"), (0.06, 1.32, "Post")], centre=(-0.52, 0.0))
    torus(m, (-0.52, 0, 1.0), 0.13, 0.03, ["Iron"], nseg=6, nside=4)
    shank = [Vector(p) for p in [(x, y, z) for x in (-0.07, 0.07) for y in (-0.07, 0.07) for z in (zc, top)]]
    arms = [Vector((x, s * yy, z)) for x in (-0.04, 0.04) for s in (-1, 1) for yy, z in ((0.0, zc - 0.1), (0.62, 0.75))]
    rot = ry(-lean)
    cols = collision_hulls(name, [[tuple(rot @ p) for p in shank], [tuple(rot @ p) for p in arms],
                                  [(-0.52 + 0.1 * math.cos(a), 0.1 * math.sin(a), z) for a in (0, 2.1, 4.2)
                                   for z in (0.0, 1.3)]])
    return [m.finish(triangulate=True)] + cols


def build_seagull():
    name = "SM_Harbour_Seagull"
    m = Mesh(name, ["Body", "Wing", "Tip", "Beak", "Eye"], seed=411)
    rnd = m.rnd
    hull(m, blob(rnd, (0.0, 0, 0.21), (0.16, 0.1, 0.095), n=16, rough=0.03), "Body")           # white body
    hull(m, blob(rnd, (0.12, 0, 0.36), (0.085, 0.075, 0.08), n=14, rough=0.03), "Body")         # round head
    hull(m, [(0.06, s * 0.07, 0.24) for s in (-1, 1)] + [(0.13, s * 0.06, 0.32) for s in (-1, 1)] +
         [(0.12, 0, 0.2), (0.05, 0, 0.3)], "Body")                                              # neck
    hull(m, [(-0.12, s * 0.05, 0.26) for s in (-1, 1)] + [(-0.12, 0, 0.18), (-0.27, 0.04, 0.26),
                                                            (-0.27, -0.04, 0.26), (-0.27, 0, 0.24)], "Body")   # tail
    hull(m, [(0.195, s * 0.025, 0.37) for s in (-1, 1)] + [(0.195, s * 0.022, 0.335) for s in (-1, 1)] +
         [(0.3, 0, 0.35), (0.305, 0, 0.33), (0.27, 0, 0.325)], "Beak")                          # beak, hooked tip
    hull(m, [(0.23, s * 0.012, 0.335) for s in (-1, 1)] + [(0.25, 0, 0.322), (0.24, 0, 0.345)], "Tip")   # beak spot
    for s in (-1, 1):
        hull(m, [(0.15 + dx, s * (0.056 + dy), 0.375 + dz) for dx in (-0.011, 0.011) for dy in (0.0, 0.018)
                 for dz in (-0.014, 0.014)], "Eye")
        # grey folded wing on the upper side of the back, black tip crossing over the tail
        hull(m, [(0.08, s * 0.08, 0.27), (0.07, s * 0.1, 0.22), (-0.12, s * 0.1, 0.21), (-0.16, s * 0.07, 0.27),
                 (0.0, s * 0.03, 0.31), (-0.14, s * 0.03, 0.29), (-0.2, s * 0.05, 0.27)], "Wing")
        hull(m, [(-0.15, s * 0.085, 0.235), (-0.17, s * 0.06, 0.285), (-0.32, s * 0.02, 0.29),
                 (-0.18, s * 0.08, 0.27), (-0.31, s * 0.04, 0.28)], "Tip")
        # leg and webbed foot
        beam(m, (0.0, s * 0.045, 0.15), (0.01, s * 0.05, 0.015), 0.013, "Beak", n=4)
        hull(m, [(0.01, s * 0.05, 0.0), (0.01, s * 0.05, 0.02), (0.075, s * 0.085, 0.0), (0.08, s * 0.025, 0.0),
                 (0.075, s * 0.085, 0.012), (0.08, s * 0.025, 0.012), (-0.02, s * 0.05, 0.0)], "Beak")
    return [m.finish(triangulate=True)]

def build_dock_wall(ladder=True, name="SM_Harbour_DockWall", seed=421):
    m = Mesh(name, ["Stone", "Paint", "TideMark", "Metal"], seed=seed)
    rnd = m.rnd
    hy = WALL_LEN / 2
    # core behind the facing blocks
    chamfer_box(m, (-WALL_D / 2 - 0.15, 0, -WALL_H / 2 - 0.15), (WALL_D - 0.3, WALL_LEN - 0.02, WALL_H - 0.3), 0.02,
                "Stone")
    # facing blocks in staggered courses, cut flush at the tile ends
    rows = 4
    top = -0.32
    rh = (WALL_H - 0.32) / rows
    for r in range(rows):
        z1 = top - r * rh
        z0 = z1 - rh
        bl = WALL_LEN / 3
        off = (bl / 2) if r % 2 else 0.0
        edges = sorted({-hy, hy} | {-hy + off + bl * k for k in range(4) if -hy < -hy + off + bl * k < hy})
        for y0, y1 in zip(edges, edges[1:]):
            zc = (z0 + z1) / 2
            slot = "TideMark" if zc < -WALL_H + TIDE_H else "Stone"
            chamfer_box(m, (-0.22 + rnd.uniform(-0.02, 0.02), (y0 + y1) / 2, zc),
                        (0.44, y1 - y0 - 0.03, rh - 0.03), 0.07, slot, jitter=0.018)
    # weed fringe at the top of the tide line: a ragged band in front of the blocks
    zt = -WALL_H + TIDE_H
    for k in range(6):
        y0 = -hy + WALL_LEN * k / 6
        y1 = y0 + WALL_LEN / 6
        dz = rnd.uniform(-0.15, 0.1)
        hull(m, [(0.0, y0 + 0.01, zt - 0.35), (0.0, y1 - 0.01, zt - 0.35), (0.05, y0 + 0.01, zt - 0.3),
                 (0.05, y1 - 0.01, zt - 0.3), (0.02, y0 + 0.1, zt + 0.05 + dz), (0.02, y1 - 0.2, zt + 0.15 + dz)],
             "TideMark")
    # coping stones on top, overhanging the face, with a painted safety edge
    for y0, y1 in ((-hy, 0.0), (0.0, hy)):
        chamfer_box(m, (-WALL_D / 2 + 0.06, (y0 + y1) / 2, -0.16), (WALL_D + 0.12, y1 - y0 - 0.03, 0.32), 0.05,
                    "Stone", jitter=0.006)
    chamfer_box(m, (0.0, 0, -0.16), (0.16, WALL_LEN - 0.01, 0.335), 0.03, "Paint")
    if ladder:
        ly = 0.6
        for s in (-1, 1):
            limb(m, [(0.17, ly + s * 0.24, -WALL_H + 0.4), (0.17, ly + s * 0.24, 0.45), (0.1, ly + s * 0.24, 0.72),
                     (-0.1, ly + s * 0.24, 0.72), (-0.2, ly + s * 0.24, 0.45), (-0.2, ly + s * 0.24, -0.02)],
                 [0.03] * 6, "Metal", n=6)
            for z in (-3.8, -2.0, -0.6):
                beam(m, (0.0, ly + s * 0.24, z), (0.17, ly + s * 0.24, z), 0.025, "Metal", n=4)
        z = -WALL_H + 0.55
        while z < -0.05:
            beam(m, (0.17, ly - 0.24, z), (0.17, ly + 0.24, z), 0.022, "Metal", n=5)
            z += 0.32
    else:
        # iron mooring ring on a plate
        chamfer_box(m, (0.03, 0.4, -0.9), (0.06, 0.24, 0.24), 0.03, "Metal")
        torus(m, (0.07, 0.4, -1.12), 0.18, 0.035, ["Metal"], nseg=8, nside=5, rot=ry(90))
    return [m.finish(), collision_box(name, (WALL_D, WALL_LEN - 0.02, WALL_H), (-WALL_D / 2, 0, -WALL_H / 2))]


def build_dock_wall_plain():
    return build_dock_wall(ladder=False, name="SM_Harbour_DockWall_Plain", seed=422)


def build_pier_lamp():
    name = "SM_Harbour_PierLamp"
    m = Mesh(name, ["Post", "Lamp", "Cap"], seed=431)
    loft(m, SEG, [(0.2, 0.0, "Post"), (0.2, 0.18, "Post"), (0.12, 0.32, "Post"), (0.09, 0.45, "Post"),
                  (0.065, 2.72, "Post"), (0.09, 2.78, "Post"), (0.09, 2.92, "Post"), (0.06, 2.96, "Post")], turn=22.5)
    loft(m, 6, [(0.06, 2.95, "Cap"), (0.06, 3.02, "Cap"), (0.0, 3.3, "Cap")])                        # finial
    hx, az = 0.42, 2.84
    # one chunky crossarm along X, turned up at the ends under the lanterns
    limb(m, [(-hx, 0, az + 0.1), (-hx + 0.06, 0, az), (-0.2, 0, az - 0.02), (0.2, 0, az - 0.02), (hx - 0.06, 0, az),
             (hx, 0, az + 0.1)], [0.04, 0.045, 0.045, 0.045, 0.045, 0.04], "Post", n=6)
    for s in (-1, 1):
        # scroll brace under the arm
        limb(m, [(s * 0.05, 0, 2.4), (s * 0.16, 0, 2.5), (s * 0.27, 0, 2.66), (s * 0.3, 0, 2.8)],
             [0.028, 0.028, 0.028, 0.028], "Post", n=5)
        cx, z = s * hx, az + 0.1
        loft(m, 6, [(0.06, z, "Cap"), (0.1, z + 0.04, "Cap"), (0.1, z + 0.07, "Cap")], centre=(cx, 0), turn=30)
        loft(m, 6, [(0.1, z + 0.07, "Lamp"), (0.15, z + 0.2, "Lamp"), (0.15, z + 0.36, "Lamp"), (0.11, z + 0.42, "Lamp")],
             centre=(cx, 0), turn=30)
        loft(m, 6, [(0.19, z + 0.4, "Cap"), (0.19, z + 0.45, "Cap"), (0.04, z + 0.58, "Cap"), (0.04, z + 0.58, "Cap")],
             centre=(cx, 0), turn=30)
    return [m.finish(triangulate=True), collision_box(name, (0.3, 0.3, 3.0), (0, 0, 1.5))]

def build_life_ring():
    name = "SM_Harbour_LifeRing"
    m = Mesh(name, ["Post", "Ring", "Band", "Rope"], seed=441)
    chamfer_box(m, (-0.05, 0, 0.65), (0.14, 0.14, 1.3), 0.03, "Post", jitter=0.006)
    chamfer_box(m, (-0.05, 0, 1.35), (0.18, 0.2, 0.1), 0.03, "Post")                     # cap
    beam(m, (-0.05, 0, 1.12), (0.12, 0, 1.12), 0.025, "Post", n=4)                      # peg
    torus(m, (0.08, 0, 0.83), 0.27, 0.075, ["Ring", "Ring", "Band"], nseg=12, nside=5, rot=ry(90) @ rz(15))
    # rope hanging from the peg round the ring
    tube(m, [(0.1, 0, 1.12), (0.12, 0.18, 1.0), (0.14, 0.3, 0.78), (0.14, 0.2, 0.55)], [0.015] * 4, "Rope", n=4)
    return [m.finish(triangulate=True), collision_box(name, (0.3, 0.6, 1.4), (0.0, 0, 0.7))]


ASSETS = [
    Asset("SM_Harbour_Lighthouse", build_lighthouse, {
        "Tower": mi("PropWhite"), "Stripe": mi("PropRed"), "Gallery": mi("PropMetalDark"), "Lamp": mi("PropGlowWarm"),
        "Roof": mi("PropRoofSlate"), "Base": mi("PropStoneLight")}),
    Asset("SM_Harbour_Rowboat", build_rowboat, {
        "Hull": mi("PropWoodLight"), "Trim": mi("PropWhite"), "Bench": mi("PropWoodMid"), "Oar": mi("PropWoodLight")}),
    Asset("SM_Harbour_FishingBoat", build_fishing_boat, {
        "Hull": mi("PropBlue"), "Bottom": mi("PropRed"), "Trim": mi("PropWhite"), "Deck": mi("PropWoodLight"),
        "Cabin": mi("PropWhite"), "Roof": mi("PropRed"), "Mast": mi("PropWoodMid"), "Window": mi("PropWindow")}),
    Asset("SM_Harbour_Canoe", build_canoe, {
        "Hull": mi("PropRed"), "Gunwale": mi("PropWoodLight"), "Paddle": mi("PropWoodMid")}),
    Asset("SM_Harbour_Buoy", build_buoy, {
        "Float": mi("PropRed"), "Band": mi("PropWhite"), "Cage": mi("PropMetalDark"), "Lamp": mi("PropGlowWarm")}),
    Asset("SM_Harbour_Jetty", build_jetty, {"Plank": mi("PropWoodLight"), "Post": mi("PropWoodDark")}),
    Asset("SM_Harbour_Bollard", build_bollard, {"Iron": mi("PropMetalDark"), "Rope": mi("PropRope")}),
    Asset("SM_Harbour_NetPile", build_net_pile, {"Net": mi("PropTeal"), "Float": mi("PropOrange"),
                                                 "Line": mi("PropRope")}),
    Asset("SM_Harbour_LobsterPot", build_lobster_pot, {
        "Frame": mi("PropWoodLight"), "Mesh": mi("PropRoofBlue"), "Float": mi("PropYellow"),
        "Rope": mi("PropRope")}),
    Asset("SM_Harbour_Anchor", build_anchor, {
        "Iron": mi("PropMetalDark"), "Rust": mi("PropRust"), "Post": mi("PropWoodMid")}),
    Asset("SM_Harbour_Seagull", build_seagull, {
        "Body": mi("PropWhite"), "Wing": mi("PropStoneLight"), "Tip": mi("PropBlack"), "Beak": mi("PropYellow"),
        "Eye": mi("PropBlack")}),
    Asset("SM_Harbour_DockWall", build_dock_wall, {
        "Stone": mi("PropStoneMid"), "Paint": mi("PropYellow"), "TideMark": mi("PropMoss"), "Metal": mi("PropMetal")}),
    Asset("SM_Harbour_DockWall_Plain", build_dock_wall_plain, {
        "Stone": mi("PropStoneMid"), "Paint": mi("PropYellow"), "TideMark": mi("PropMoss"), "Metal": mi("PropMetal")}),
    Asset("SM_Harbour_PierLamp", build_pier_lamp, {
        "Post": mi("PropTeal"), "Lamp": mi("PropGlowWarm"), "Cap": mi("PropMetalDark")}),
    Asset("SM_Harbour_Sailboat", build_sailboat, {
        "Hull": mi("PropWhite"), "Stripe": mi("PropBlue"), "Deck": mi("PropWoodLight"), "Sail": mi("PropFlowerWhite"),
        "Mast": mi("PropWoodMid")}),
    Asset("SM_Harbour_LifeRing", build_life_ring, {
        "Post": mi("PropWoodMid"), "Ring": mi("PropRed"), "Band": mi("PropWhite"), "Rope": mi("PropRope")}),
]

NO_COLLISION = ["SM_Harbour_NetPile", "SM_Harbour_Seagull"]
