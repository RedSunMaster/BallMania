"""Magma Foundry board: the one layout both Blender (terrain, lava) and the editor (spaces, props) build from.

Pure Python (math only), so it runs in Blender, in the editor and from a terminal:

    python Tools/magma_layout.py            # prints route lengths and space counts, writes Saved/MagmaPlan.png

Units are metres in Blender axes (x east, y north, z up). Unreal is centimetres with Y mirrored:
ue = (x * 100, -y * 100, z * 100) and yaw_ue = -yaw. `to_ue` does it.

The board (concept: BoardConcepts/07-magma-foundry.jpg) is a volcanic island in three tiers round a central lava
lake, climbed counter-clockwise from the start pad in the south-west to the golden temple on the summit:

    Tier 0, the shore (z 2)        start pad, the south coast, a stone bridge over the lava river, the geyser
                                   field in the south-east, up the east stairs
    Tier 1, the ledge (z 10)       north side of the lake through the foundry works (an iron bridge over the
                                   lava fall, a crucible pouring into it), up the west stairs
    Tier 2, the shoulder (z 18)    through the crystal grotto (a gorge with crystal walls and arches), round the
                                   back of the summit and up the last stairs to the temple (z 25)
    Shortcut                       from the shore over the lake: a rope drawbridge to a rock in the lava, then a
                                   stone ramp up to the ledge. Saves about ten spaces.
    Mine-cart track                from the temple down the east cliffs and along the south beach to the start pad.
                                   In the cookie jar mode the board is a loop: passing the temple puts the piece in
                                   a cart that rides the track (rail spaces, which cost no moves) back to the start.

About 45 spaces, 5 m apart, from the start to the temple (12 rounds of a 1-6 roll with no placement bonus, see
docs/board-game.md).
"""
import math
import random

# TUNE -------------------------------------------------------------------------------------------------------------
S = 1.0                # design units to metres (the node lists below are in metres)
SPACING = 6.0          # metres between space centres along the route
RAIL_SPACING = 8.0     # metres between the (invisible) rail spaces the mine cart rides through
SPACE_R = 1.1          # space radius (SM_Board_Space_* are 2.2 m across)
CORRIDOR = 3.2         # half width of the flat ledge a route runs on, m
TRACK_W = 1.9          # half width of the shelf the mine-cart track runs on, m
SEA = -1.0             # sea level
LAVA = 0.35            # lava lake surface
LAVA_BED = -0.6        # ground under the lava
T0, T1, T2, TOP = 2.0, 12.0, 22.0, 32.0
SUMMIT = (30.0, 40.0)                # centre of the temple plateau
SUMMIT_PEAK = 48.0                   # height of the rock crown round the back of the temple
ISLAND = (90.0, 80.0)                # island half extents (before the wobble), m
ISLAND_C = (2.0, -2.0)               # island centre, m
SEED = 7


def _p(pts, z):
    return [(x * S, y * S, z) for x, y in pts]


# Routes: lists of (x, y, z). Where z changes between two nodes the stretch is stairs (or a bridge) and has no
# spaces; GAPS are flat stretches with no spaces either (bridges between zones), so the zones feel far apart.
BEACH = _p([(-58, -42), (-45, -53), (-34, -56)], T0)
GEYSER_WALK = _p([(-14, -58), (1, -60), (16, -57), (29, -51)], T0)
LAKESHORE = _p([(44, -44), (54, -32)], T0)
FOUNDRY = _p([(59, -14), (48, 3), (29, 13), (10, 16)], T1)
LEDGE_W = _p([(-6, 16), (-20, 14), (-33, 18)], T1)
GROTTO = _p([(-42, 32), (-38, 44), (-27, 52)], T2)
RIDGE = _p([(-11, 58), (4, 60), (16, 56)], T2)
MAIN = BEACH + GEYSER_WALK + LAKESHORE + FOUNDRY + LEDGE_W + GROTTO + RIDGE + _p([(23, 47)], TOP)
GAPS = {((-34, -56), (-14, -58)),       # the stone bridge over the lava river
        ((10, 16), (-6, 16)),           # the foundry's iron bridge over the lava fall
        ((-27, 52), (-11, 58))}         # out of the grotto
# shortcut: leaves the lakeshore at the fork, over the lake to the foundry ledge
SHORT = (
    _p([(44, -44), (39, -33)], T0)
    + _p([(34, -19), (33, -16)], 5.0)          # rope drawbridge up to the rock, rock in the lava (one space)
    + _p([(25, 12.5)], T1)                     # stone ramp up onto the foundry ledge, joining the main route
)
# bridges: (name, route, index of the node the bridge starts at); the bridge runs to the next node
BRIDGES = [("RopeBridge", "short", 1), ("StoneRamp", "short", 3)]
BRIDGE_SEGS = {(SHORT[1], SHORT[2]), (SHORT[3], SHORT[4])}
TEMPLE = (SUMMIT[0] + 1.0, SUMMIT[1] - 0.5)       # temple centre on the plateau
START = MAIN[0]
START_PAD = (START[0] - 5.0, START[1] + 3.6)        # pad centre: beside the first space, on the land side
# the foundry yard: a flat shelf cut into the cliff on the inland side of the foundry ledge, open to the route
FOUNDRY_C = (46.5, 12.5)
FOUNDRY_R = 7.0
# the gantry pad at the head of the lava fall (the crucible pours into the fall from it)
GANTRY = (19.3, 32.5)
GANTRY_R = 4.8
PLAZAS = [(START_PAD[0], START_PAD[1], T0, 5.6),   # flat round areas (x, y, z, radius)
          (FOUNDRY_C[0], FOUNDRY_C[1], T1, FOUNDRY_R),
          (GANTRY[0], GANTRY[1], TOP, GANTRY_R)]
TEMPLE_FLAT = 10.5            # the temple's plateau is flat at TOP out to here from TEMPLE (the temple is 8.9 m across
                              # half its diagonal), then blends into the crown by TEMPLE_FLAT + 2.5
# stairs and bridges start a landing's length in from the spaces at their ends, so no puck is under a step or plank
LAND = SPACE_R + 0.6

# the mine-cart track (cookie jar mode): temple -> east cliffs -> south beach -> start pad. (x, y, z) with z the rail
# top; the ground is cut to it, or trestles hold it up where the ground is lower
TRACK = [(MAIN[-1][0] + 3.0, MAIN[-1][1] + 6.5, TOP), (41, 51, 30.0), (55, 37, 25.5), (68, 23, 20.5), (77, 5, 15.5),
         (78, -15, 10.5), (68.5, -33, 6.0), (60.5, -39.5, 4.4), (54.5, -47, 3.2), (42, -67, 2.4), (20, -73, 2.4),
         (0, -75, 2.4), (-20, -72, 2.4), (-38, -65, 2.4), (-52, -56, 2.4), (START_PAD[0] - 2.5, START_PAD[1] - 6.2, T0)]
RAIL_END = 3.5                        # the ride's last stop is this far from the track's end (a parked cart stands
                                      # on the end)
SHELF = 0.22                          # the track's shelf is cut this far under the rail top (the sleepers' depth)
TRACK_FILLET = 5.0                    # corners of TRACK are rounded off over up to this far each side
TUNNEL = (78.0, -6.0)                 # a rock arch over the track where it cuts through the east cliffs (placed on
                                      # the track nearest this point)

# lava: the lake, the river from the lake to the sea (under the beach route) and the fall from the summit
LAKE_C, LAKE_R = (14.0, -13.0), (32.0, 13.0)
RIVER = _p([(-12, -22), (-17, -34), (-21, -46), (-23, -58), (-25, -72), (-27, -92)], 0.0)   # z filled by river_z
# an inlet of the lake that the shortcut's rope drawbridge crosses (surface LAVA, dead-ends past the bridge)
CREEK = _p([(26.5, -21.5), (31.0, -25.2), (36.5, -26.6), (39.2, -25.6)], 0.0)
CREEK_HALF = 1.8
CREEK_BANK = 0.8              # the creek's carve reaches full depth this far outside a route's EDGE (a steep bank)
# the fall: (x, y, lava surface z). It starts at the gantry's crucible on the crown slope, cascades down the cliff,
# passes under the foundry's iron bridge in the middle of the ledge gap (x 2) and runs down into the lake. Its
# surface only ever falls; fall_z() interpolates it.
FALL = [(17.6, 30.6, TOP - 0.4), (14.0, 26.6, 25.0), (7.8, 23.4, 12.6), (4.4, 20.8, 9.4), (2.6, 18.2, 8.4),
        (2.0, 13.0, 7.2), (2.6, 6.0, 3.6), (4.5, -2.0, 0.35)]
# the geyser field: a low basin of steam vents and hot pools the beach route crosses on a causeway. Pools keep
# CORRIDOR + 1.6 r from the routes and every geyser's mound and steam keep clear of the corridor and the pools
# (check() asserts it).
GEYSER_C, GEYSER_R = (6.0, -61.0), 15.0
POOLS = [(8.0, -51.0, 2.2), (12.5, -64.5, 1.8), (4.0, -66.5, 1.6), (0.5, -53.5, 1.6), (-6.0, -65.5, 1.5),
         (19.0, -63.0, 1.5), (-0.5, -69.6, 1.5)]
GEYSERS = [(15.5, -68.5), (9.0, -68.0), (3.0, -48.5), (-4.5, -53.0), (14.0, -50.5)]
# the crystal grotto: the second tier's first stretch runs through a gorge
GROTTO_WALL = 7.5                     # how high the gorge walls stand over the route
# ------------------------------------------------------------------------------------------------------------------


def to_ue(x, y, z=0.0):
    return (x * 100.0, -y * 100.0, z * 100.0)


def puck_yaw(ue_x, ue_y, centre=(200.0, 200.0)):
    """Static UE yaw (degrees) for a board puck at (ue_x, ue_y) cm: its numeral's up (+X) points away from its own
    turn camera. AimTurn's camera (and its high terrain fallback) sits outside the island, radially out from the
    game mode's ArenaCentre (UE 200, 200), and looks in, so +X points at the centre. Both boards use this, so editor
    shots and any frame without BP_Board_GS's tick read upright from the turn view (docs/board-loop.md)."""
    return math.degrees(math.atan2(centre[1] - ue_y, centre[0] - ue_x))


def _lerp(a, b, t):
    return a + (b - a) * t


def _smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _hash(ix, iy, s):
    h = (ix * 374761393 + iy * 668265263 + s * 1442695040888963407) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def noise(x, y, scale, s=0):
    """Smooth value noise in [0, 1]."""
    x, y = x / scale, y / scale
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(ix, iy, s), _hash(ix + 1, iy, s)
    c, d = _hash(ix, iy + 1, s), _hash(ix + 1, iy + 1, s)
    return _lerp(_lerp(a, b, fx), _lerp(c, d, fx), fy)


def _seg_dist(px, py, a, b):
    """(distance, t) from point to segment a-b in the plane."""
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy or 1e-9
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    qx, qy = ax + dx * t, ay + dy * t
    return math.hypot(px - qx, py - qy), t


def _routes():
    return [MAIN, SHORT, [MAIN[-1], (TEMPLE[0], TEMPLE[1], TOP)]]


def _segments():
    out = []
    for r in _routes():
        for a, b in zip(r, r[1:]):
            if (a, b) not in BRIDGE_SEGS:
                out.append((a, b))
    return out


def _fillet(pts, reach, n=6):
    """The polyline pts with each corner replaced by a quadratic curve reaching up to `reach` (and a third of each
    segment) either side of it."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la, lc = math.dist(a[:2], b[:2]), math.dist(b[:2], c[:2])
        ra, rc = min(reach, la / 3), min(reach, lc / 3)
        p0 = tuple(_lerp(b[i], a[i], ra / la) for i in range(3))
        p2 = tuple(_lerp(b[i], c[i], rc / lc) for i in range(3))
        for k in range(n + 1):
            t = k / n
            out.append(tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * b[i] + t * t * p2[i] for i in range(3)))
    out.append(pts[-1])
    return out


SEGS = _segments()
TRACK_PATH = _fillet(TRACK, TRACK_FILLET)            # the track as laid, corners rounded
TRACK_SEGS = list(zip(TRACK_PATH, TRACK_PATH[1:]))
EDGE = CORRIDOR + 0.8         # the flat ledge is kept out to here, so the 1.5 m terrain grid can't slope into the
                              # corridor; cliffs, walls and lava start beyond it


def _seg_z(a, b, t):
    """Walking height along a route segment. A climb (stairs) has a flat landing of LAND at each end."""
    if abs(a[2] - b[2]) < 0.01:
        return a[2]
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    s = t * ln
    return _lerp(a[2], b[2], max(0.0, min(1.0, (s - LAND) / max(0.1, ln - 2 * LAND))))


def _route_parts(x, y):
    """(distance, height) to every plaza, route segment and the track (the track's shelf widened to a route's)."""
    out = []
    for px, py, pz, r in PLAZAS:
        out.append((max(0.0, math.hypot(x - px, y - py) - r), pz))
    for a, b in SEGS:
        d, t = _seg_dist(x, y, a, b)
        out.append((d, _seg_z(a, b, t)))
    for a, b in TRACK_SEGS:
        d, t = _seg_dist(x, y, a, b)
        out.append((d + CORRIDOR - TRACK_W, _lerp(a[2], b[2], t) - SHELF))
    return out


def path_near(x, y):
    """(distance to the nearest route, height of the route there). The track counts, with its narrower shelf
    made as wide as a route's by adding the difference. Bridges don't count (see bridge_near)."""
    return min(_route_parts(x, y))


def route_z(x, y):
    """(distance to the nearest route, its height, a firm height, a soft height). The firm and soft heights blend
    every route by distance (over 1.5 m and 5 m), so off the routes the ground doesn't jump a whole tier where two
    routes are equally near."""
    parts = _route_parts(x, y)
    d, z = min(parts)
    out = [d, z]
    for temp in (1.5, 5.0):
        wsum = zsum = 0.0
        for di, zi in parts:
            w = math.exp(-(di - d) / temp)
            wsum += w
            zsum += w * zi
        out.append(zsum / wsum)
    return tuple(out)


def bridge_ends(a, b):
    """How far in from each end node a bridge's deck starts: a landing's length from a space, or the corridor's
    edge where the deck joins another route's centre line (the ramp onto the foundry ledge)."""
    def inset(p):
        return CORRIDOR + 0.3 if (p[0], p[1]) == (SHORT[-1][0], SHORT[-1][1]) else LAND
    return inset(a), inset(b)


def deck_z(a, b, t):
    """Deck height of a bridge at t along a -> b: flush with each end's ground where the deck starts, flat beyond."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    ia, ib = bridge_ends(a, b)
    return _lerp(a[2], b[2], max(0.0, min(1.0, (t * ln - ia) / max(0.1, ln - ia - ib))))


def bridge_near(x, y):
    """(distance to the nearest bridge or ramp deck line, deck height there, distance in from the deck's nearer
    end: negative on the landing before it)."""
    best = (1e9, 0.0, 0.0)
    for a, b in BRIDGE_SEGS:
        d, t = _seg_dist(x, y, a, b)
        if d < best[0]:
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            ia, ib = bridge_ends(a, b)
            best = (d, deck_z(a, b, t), min(t * ln - ia, (1 - t) * ln - ib))
    return best


def route_dist(x, y, plazas=True):
    """Distance to anything players or the cart travel on: routes, plazas, the track (as a route) and bridges.
    plazas=False leaves the plazas out, for placing things inside one (the foundry yard)."""
    if plazas:
        return min(path_near(x, y)[0], bridge_near(x, y)[0])
    d = min(_seg_dist(x, y, a, b)[0] for a, b in SEGS)
    d = min(d, min(_seg_dist(x, y, a, b)[0] for a, b in TRACK_SEGS) + CORRIDOR - TRACK_W)
    return min(d, bridge_near(x, y)[0])


def nearest_route_point(x, y):
    """The nearest point on any route, bridge or track centre line (x, y)."""
    best, bp = 1e9, (x, y)
    for a, b in SEGS + TRACK_SEGS + list(BRIDGE_SEGS):
        d, t = _seg_dist(x, y, a, b)
        if d < best:
            best, bp = d, (_lerp(a[0], b[0], t), _lerp(a[1], b[1], t))
    return bp


def track_near(x, y):
    """(distance to the track's centre line, rail height there)."""
    best, bz = 1e9, 0.0
    for a, b in TRACK_SEGS:
        d, t = _seg_dist(x, y, a, b)
        if d < best:
            best, bz = d, _lerp(a[2], b[2], t)
    return best, bz


def island_r(theta):
    """Coast radius scale (1 = on the ellipse) at an angle; a few harmonics make the outline irregular."""
    return (1.0 + 0.07 * math.sin(3 * theta + 0.6) + 0.05 * math.sin(5 * theta + 2.1)
            + 0.035 * math.sin(9 * theta + 4.0))


def coast(x, y):
    """< 1 inside the island, 1 on the coast."""
    x, y = x - ISLAND_C[0], y - ISLAND_C[1]
    th = math.atan2(y / ISLAND[1], x / ISLAND[0])
    return math.hypot(x / ISLAND[0], y / ISLAND[1]) / island_r(th)


def lake(x, y):
    """< 1 inside the lava lake."""
    dx, dy = (x - LAKE_C[0]) / LAKE_R[0], (y - LAKE_C[1]) / LAKE_R[1]
    th = math.atan2(dy, dx)
    return math.hypot(dx, dy) / (1.0 + 0.12 * math.sin(3 * th + 1.0) + 0.08 * math.sin(5 * th + 3.0))


def pool(x, y):
    """< 1 inside one of the geyser field's hot pools."""
    return min(math.hypot(x - px, y - py) / r for px, py, r in POOLS)


def _poly_near(x, y, pts):
    best, bt, bi = 1e9, 0.0, 0
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d, t = _seg_dist(x, y, a, b)
        if d < best:
            best, bt, bi = d, t, i
    return best, (bi + bt) / (len(pts) - 1)


def river_z(u):
    """Lava river surface along the river, u = 0 at the lake to 1 at the sea."""
    return _lerp(LAVA, SEA + 0.12, _smooth(0.5, 0.85, u))


FALL_HALF = 2.4               # half width of the lava fall's ribbon, m


def fall_half(u):
    """Half width of the fall at u: narrow where the crucible pours, so the channel stays off the gantry pad."""
    return _lerp(0.9, FALL_HALF, _smooth(0.0, 0.1, u))


def fall_z(u):
    """Lava fall surface, u = 0 at the crucible to 1 at the lake (FALL's node heights, never rising)."""
    n = len(FALL) - 1
    i = min(n - 1, int(u * n))
    return _lerp(FALL[i][2], FALL[i + 1][2], u * n - i)


def fall_near(x, y):
    """(distance to the fall's centre line, u along it, how far behind its head the point is)."""
    d, u = _poly_near(x, y, FALL)
    a, b = FALL[0], FALL[1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    behind = -((x - a[0]) * dx + (y - a[1]) * dy) / math.hypot(dx, dy)
    return d, u, max(0.0, behind)


def in_gap_span(x, y):
    """True between the ends of a bridge gap (GAPS), a landing's length in from its spaces: where lava may cut
    under the route because a bridge spans it."""
    for a, b in GAPS:
        d, t = _seg_dist(x, y, a, b)
        ln = math.dist(a, b)
        if d < EDGE + 3.0 and LAND + 0.3 < t * ln < ln - LAND - 0.3:
            return True
    return False


def grotto_wall(x, y):
    """Extra height of the crystal grotto's walls at (x, y): high just off the gorge, nothing further out. height()
    keeps it off every other route (the stairs up into the gorge and the gap out of it)."""
    d, _ = _poly_near(x, y, GROTTO)
    if d > CORRIDOR + 9.5:
        return 0.0
    ends = min(math.hypot(x - GROTTO[0][0], y - GROTTO[0][1]), math.hypot(x - GROTTO[-1][0], y - GROTTO[-1][1]))
    open_ends = _smooth(2.0, 7.0, ends)              # the gorge opens out at both ends
    wall = _smooth(EDGE + 0.2, EDGE + 2.4, d) * (1.0 - _smooth(CORRIDOR + 5.0, CORRIDOR + 9.5, d))
    return wall * open_ends * (GROTTO_WALL + noise(x, y, 2.5, 5) * 2.2)


def height(x, y):
    """Ground height at (x, y), metres. Routes are flat ledges; rock rises between them."""
    d, z_near, z_firm, z_soft = route_z(x, y)
    hz = _lerp(z_near, z_firm, _smooth(EDGE, EDGE + 1.0, d))
    hz = _lerp(hz, z_soft, _smooth(EDGE + 1.0, EDGE + 10.0, d))
    rough = noise(x, y, 10.0, 1) * 3.2 + noise(x, y, 4.0, 2) * 0.6 - 0.8
    away = _smooth(EDGE, EDGE + 4.0, d)
    # cliffs: the ground climbs fast off a ledge, so the tiers read as tiers
    h = hz + away * (rough + 3.5 * _smooth(EDGE + 1.0, EDGE + 9.0, d))
    # the summit crown rises round the back of the temple and fades out down the mountain; never onto a route. The
    # temple stands on a flat plateau at TOP in front of it
    ds = math.hypot(x - SUMMIT[0], y - SUMMIT[1])
    crown = SUMMIT_PEAK - 0.75 * ds + noise(x, y, 5.0, 3) * 4.5
    # (a tall crown over a low ledge rises over a longer run, so it is a steep slope, not a sheer wall)
    reach = _smooth(EDGE, EDGE + max(4.0, 0.55 * (crown - hz)), d)
    h = max(h, _lerp(h, crown, reach * (1.0 - _smooth(24.0, 34.0, ds))))
    # the temple's plateau: flat at TOP under the whole temple whatever is near, except routes at other heights and
    # the track's shelf
    dt = math.hypot(x - TEMPLE[0], y - TEMPLE[1])
    if dt < TEMPLE_FLAT + 2.5:
        plate = 1.0 - _smooth(TEMPLE_FLAT, TEMPLE_FLAT + 2.5, dt)
        if abs(z_near - TOP) > 0.5:
            plate *= _smooth(EDGE, EDGE + 2.0, d)
        plate *= _smooth(TRACK_W + 0.3, TRACK_W + 1.8, track_near(x, y)[0])
        h = _lerp(h, TOP, plate)
    # the crystal grotto's walls, kept off the stairs and the gap at its ends
    h += grotto_wall(x, y) * _smooth(EDGE + 0.2, EDGE + 2.4, d)
    # bridges and the ramp: the ground stays under the deck (flush at its ends, 2 m under it between them)
    db, deck, end = bridge_near(x, y)
    if db < EDGE + 4.0:
        # flush for a metre past each deck end, then 2 m under the deck; never into another route's corridor
        target = deck - 2.0 * _smooth(1.0, 3.0, end)
        cut = _lerp(target, h, _smooth(CORRIDOR - 0.5, EDGE + 4.0, db))
        h = min(h, _lerp(h, cut, max(1.0 - _smooth(1.6, 2.6, db), _smooth(EDGE, EDGE + 1.5, d))))
    # lava lake and channels sink the ground (routes stay: bridges and ledges)
    lk = lake(x, y)
    keep = _smooth(EDGE, EDGE + 2.0, d)
    if lk < 1.25:
        h = _lerp(h, LAVA_BED, (1.0 - _smooth(0.92, 1.25, lk)) * keep)
    dd, u = _poly_near(x, y, RIVER)
    if dd < 2.2 + 2.5:
        k = 1.0 - _smooth(2.2, 2.2 + 2.5, dd)
        h = _lerp(h, min(h, max(river_z(u) - 0.9, SEA + 0.03)), k)      # the bed stays above the sea
    # the drawbridge's lava inlet (kept off the route corridors at its ends)
    dd, u = _poly_near(x, y, CREEK)
    if dd < CREEK_HALF + 2.5:
        k = (1.0 - _smooth(CREEK_HALF + 0.3, CREEK_HALF + 2.0, dd)) * _smooth(EDGE, EDGE + CREEK_BANK, d)
        h = _lerp(h, min(h, LAVA_BED), k)
    # the fall cuts a channel down the cliffs and through the ledge gap (the iron bridge spans it)
    dd, u, behind = fall_near(x, y)
    w = fall_half(u)
    if dd < w + 3.0:
        fz = fall_z(u)
        ahead = 1.0 - _smooth(0.3, 1.5, behind)
        k = (1.0 - _smooth(w * 1.05, w * 1.05 + w / FALL_HALF * 3.0, dd)) * ahead
        if u > 0.12 and not in_gap_span(x, y):
            # off the routes and the landings either side of the iron bridge, but not off the gantry's pad: the
            # fall runs down past its shelf, and keeping it off there buried the fall under rock for 4 m
            k *= _smooth(EDGE, EDGE + 2.0, route_dist(x, y, plazas=False))
        h = _lerp(h, min(h, fz - 0.6), k)
        # a bank each side, so the ribbon's edge (1.15 w) tucks into it instead of hanging over a slope. It never
        # rises above a route (the fall stays under them), and it fades out before the lake
        bank = _smooth(w * 0.98, w * 1.12, dd) * (1.0 - _smooth(w + 0.8, w + 2.2, dd)) * ahead
        bank *= 1.0 - _smooth(0.975, 0.998, u)
        h = max(h, _lerp(h, fz + 0.25, bank))
    # the geyser field: a shallow basin a little below the shore, with hot pools sunk into it
    dg = math.hypot(x - GEYSER_C[0], y - GEYSER_C[1])
    if dg < GEYSER_R + 6:
        basin = T0 - 1.1 + noise(x, y, 3.0, 6) * 0.5
        h = _lerp(h, min(h, basin), (1.0 - _smooth(GEYSER_R, GEYSER_R + 6, dg)) * keep)
        p = pool(x, y)
        if p < 1.6:
            h = _lerp(h, min(h, LAVA_BED + 0.3), (1.0 - _smooth(1.1, 1.6, p)) * keep)
    # coast: fall to the sea floor, except under a route, plaza or the track's shelf
    c = coast(x, y)
    h = _lerp(h, SEA - 3.0, _smooth(0.9, 1.04, c) * _smooth(EDGE, EDGE + 3.0, d))
    return h


# ---- spaces --------------------------------------------------------------------------------------------------------
# B blue, R red, Y yellow (forward 3), E purple (chance), W swap, X eruption, G geyser (forward 8), C lava chute (back 8)
PATTERN = "BBEBYBWBRBXBBEBYBRBWBBXBBEBRBYB"
# fixed spaces: (kind, near this point); placed on the main route space nearest the point
FIXED = [("G", (8, -59)), ("G", (-20, 14)), ("C", (4, 60))]
SHORT_KINDS = "YER"


def _gap(a, b):
    return ((a[0], a[1]), (b[0], b[1])) in GAPS or (a, b) in BRIDGE_SEGS


def _spaces_on(route, name, skip_first=False):
    out = []
    joined = skip_first           # True when the last segment ended on a space this segment starts from
    for i, (a, b) in enumerate(zip(route, route[1:])):
        if abs(a[2] - b[2]) > 0.01 or _gap(a, b):
            joined = False
            continue                     # stairs, a bridge or a gap between zones
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(round(L / SPACING)))
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for k in range(n + 1):
            if k == 0 and joined:
                continue
            t = k / n
            out.append(dict(x=_lerp(a[0], b[0], t), y=_lerp(a[1], b[1], t), z=a[2], yaw=yaw, route=name))
        joined = True
    # drop near-duplicates at corners
    clean = []
    for s in out:
        if clean and math.hypot(s["x"] - clean[-1]["x"], s["y"] - clean[-1]["y"]) < SPACING * 0.6:
            continue
        clean.append(s)
    return clean


def spaces():
    """Every board space: dict(x, y, z, yaw, route, index, kind). Kind: Start, Fork, or a letter of PATTERN.
    The goal (the temple) and the rail spaces are made by the editor build (rails())."""
    main = _spaces_on(MAIN, "main")
    short = _spaces_on(SHORT, "short", skip_first=True)
    short = [s for s in short if all(math.hypot(s["x"] - o["x"], s["y"] - o["y"]) > SPACING * 0.75 for o in main)]
    out, k = [], 0
    for i, s in enumerate(main):
        if i == 0:
            s["kind"] = "Start"
        elif abs(s["x"] - SHORT[0][0]) < 0.6 and abs(s["y"] - SHORT[0][1]) < 0.6:
            s["kind"] = "Fork"
        else:
            s["kind"] = PATTERN[k % len(PATTERN)]
            k += 1
        s["index"] = i
        out.append(s)
    # the geysers and the chute go where they were designed to be; each takes a blue space's place
    for kind, (px, py) in FIXED:
        cands = [s for s in out if s["kind"] not in ("Start", "Fork", "G", "C")]
        best = min(cands, key=lambda s: math.hypot(s["x"] - px, s["y"] - py))
        best["kind"] = kind
    for i, s in enumerate(short):
        s["kind"] = SHORT_KINDS[i % len(SHORT_KINDS)]
        s["index"] = i
        out.append(s)
    return out


def track_point(s):
    """(x, y, z, yaw) at s metres along the laid track (TRACK_PATH) from the temple end."""
    for a, b in TRACK_SEGS:
        ln = math.dist(a[:2], b[:2])
        if s <= ln or (a, b) == TRACK_SEGS[-1]:
            t = max(0.0, min(1.0, s / ln))
            return (_lerp(a[0], b[0], t), _lerp(a[1], b[1], t), _lerp(a[2], b[2], t),
                    math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        s -= ln
    return None


TRACK_LEN = sum(math.dist(a[:2], b[:2]) for a, b in TRACK_SEGS)


def rails():
    """The mine cart's stops along the track, temple end first: dict(x, y, z, yaw). The first is on the track's
    first sleeper and the last on its end beside the start pad, so the ride runs on the rails all the way and only
    steps on and off at the ends. The ride passes through them without counting them as moves; they have no puck."""
    n = max(2, int(round(TRACK_LEN / RAIL_SPACING)))
    out = []
    for k in range(n + 1):
        x, y, z, yaw = track_point(0.3 + (TRACK_LEN - 0.3 - RAIL_END) * k / n)
        out.append(dict(x=x, y=y, z=z, yaw=yaw))
    return out


def _cross(a, b, c, d):
    """Intersection point (t along a-b) of segments a-b and c-d in the plane, or None."""
    r = (b[0] - a[0], b[1] - a[1])
    q = (d[0] - c[0], d[1] - c[1])
    den = r[0] * q[1] - r[1] * q[0]
    if abs(den) < 1e-9:
        return None
    t = ((c[0] - a[0]) * q[1] - (c[1] - a[1]) * q[0]) / den
    u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den
    return t if 0 <= t <= 1 and 0 <= u <= 1 else None


def crossings():
    """Where the lava river and fall pass under a route: dict(x, y, z, yaw, what) for a bridge each (the fall's is
    the foundry's iron bridge)."""
    out = []
    for what, line in (("River", RIVER), ("Fall", FALL)):
        for route in (MAIN, SHORT):
            for a, b in zip(route, route[1:]):
                if abs(a[2] - b[2]) > 0.01:
                    continue
                for c, d in zip(line, line[1:]):
                    t = _cross(a, b, c, d)
                    if t is not None:
                        x, y = _lerp(a[0], b[0], t), _lerp(a[1], b[1], t)
                        if any(math.hypot(x - o["x"], y - o["y"]) < 2.0 for o in out):
                            continue           # on a node: both segments found it
                        out.append(dict(x=x, y=y, z=a[2], what=what,
                                        yaw=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
    return out


def track_crossings():
    """Where the river passes under the track: dict(x, y, z, yaw) for a trestle bridge."""
    out = []
    for a, b in TRACK_SEGS:
        for c, d in zip(RIVER, RIVER[1:]):
            t = _cross(a, b, c, d)
            if t is not None:
                out.append(dict(x=_lerp(a[0], b[0], t), y=_lerp(a[1], b[1], t), z=_lerp(a[2], b[2], t),
                                yaw=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
    return out


def stairs():
    """Each climb on a route: (bottom node, top node). Bridges are not included."""
    out = []
    for route in (MAIN, SHORT):
        for a, b in zip(route, route[1:]):
            if abs(a[2] - b[2]) > 0.01 and (a, b) not in BRIDGE_SEGS:
                out.append((a, b) if a[2] < b[2] else (b, a))
    return out


def route_length(route):
    return sum(math.dist(a, b) for a, b in zip(route, route[1:]))


# ---- props ---------------------------------------------------------------------------------------------------------
# footprint radius of each prop kind's mesh at scale 1 (from the kit's bounds), m
PROP_R = {"Rock": 1.4, "Columns": 2.2, "Crystal": 1.0, "Totem": 0.7, "Gear": 2.0, "Vent": 1.5, "Tree": 1.4,
          "Fern": 1.1, "Grass": 0.45, "Shrub": 1.0, "Pebbles": 0.9, "Brazier": 0.9}
# radius of the part that stands on the ground (a tree's trunk, a gear's rim in the ground), for the flatness test
PROP_FOOT = dict(PROP_R, Tree=0.6, Gear=1.0, Shrub=0.7, Fern=0.8, Vent=2.1)
PROP_H = {"Rock": 2.6, "Columns": 4.5, "Tree": 6.0, "Totem": 3.7}   # heights kept out of the cameras' view, m
SMALL = ("Fern", "Grass", "Pebbles", "Shrub")     # ground cover: may grow at the foot of bigger props
TALL = ("Rock", "Columns", "Tree")                 # kept off the camera's side of nearby routes
GEYSER_MOUND = 2.4 * 1.05                          # a geyser's mound and steam column radius at its largest scale


def bridge_gears():
    """Where the rope drawbridge's two winch gears stand: either side of its shore end, outside the corridor.
    (x, y, yaw of the bridge in layout degrees)."""
    a, b = SHORT[1], SHORT[2]
    ia, _ = bridge_ends(a, b)
    ln = math.dist(a[:2], b[:2])
    ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    sx, sy = a[0] + ux * ia, a[1] + uy * ia
    off = CORRIDOR + 0.8
    return [(sx - uy * off * s, sy + ux * off * s) for s in (-1, 1)]


def grotto_arches():
    """The two rock arches over the grotto's gorge: (x, y, yaw across the route in layout degrees), halfway between
    the second pair of spaces and the second last."""
    sp = [s for s in spaces() if s["route"] == "main"
          and min(_seg_dist(s["x"], s["y"], a, b)[0] for a, b in zip(GROTTO, GROTTO[1:])) < 0.1]
    pairs = list(zip(sp, sp[1:]))
    out = []
    for p, q in ([pairs[1], pairs[-2]] if len(pairs) > 2 else pairs):
        out.append(((p["x"] + q["x"]) / 2, (p["y"] + q["y"]) / 2,
                    math.degrees(math.atan2(q["y"] - p["y"], q["x"] - p["x"]))))
    return out


_FEATURE_CACHE = {}


def _features():
    if "gears" not in _FEATURE_CACHE:
        _FEATURE_CACHE["gears"] = bridge_gears()
        _FEATURE_CACHE["arches"] = [(x, y) for x, y, _ in grotto_arches()]
    return _FEATURE_CACHE


def _in_feature(x, y, r=0.0):
    """Spots kept clear of scattered props: the geyser field, its geysers and pools, the grotto's walls and arches,
    the temple, the foundry yard, the gantry, the drawbridge's winch gears and the lava fall's channel."""
    f = _features()
    return (math.hypot(x - GEYSER_C[0], y - GEYSER_C[1]) < GEYSER_R + 2 + r
            or any(math.hypot(x - gx, y - gy) < 1.6 + r for gx, gy in f["gears"])
            or any(math.hypot(x - ax, y - ay) < 6.5 + r for ax, ay in f["arches"])
            or math.hypot(x - FOUNDRY_C[0], y - FOUNDRY_C[1]) < FOUNDRY_R + 1.0 + r
            or math.hypot(x - GANTRY[0], y - GANTRY[1]) < GANTRY_R + 1.0 + r
            or any(math.hypot(x - gx, y - gy) < GEYSER_MOUND + 1.0 + r for gx, gy in GEYSERS)
            or any(math.hypot(x - px, y - py) < 1.6 * pr + 0.5 + r for px, py, pr in POOLS)
            or grotto_wall(x, y) > 0.5
            or math.hypot(x - TEMPLE[0], y - TEMPLE[1]) < 13.5 + r
            or fall_near(x, y)[0] < FALL_HALF + 3.5 + r)


def ground_ring(x, y, r):
    """(lowest, highest, centre) ground height over a prop's footprint: the centre and 8 points at 0.7 r."""
    zc = height(x, y)
    zs = [zc] + [height(x + 0.7 * r * math.cos(a * math.pi / 4), y + 0.7 * r * math.sin(a * math.pi / 4))
                 for a in range(8)]
    return min(zs), max(zs), zc


# kind: (clearance from the route corridor's edge to the prop's edge, min, max; lowest ground; spacing within the
# kind; scale range; most ground height change allowed across the footprint)
RULES = {
    "Rock": (0.6, 38.0, -0.5, 3.5, (0.8, 2.2), 0.9),
    "Columns": (2.0, 38.0, 0.0, 6.0, (0.9, 1.6), 0.8),
    "Crystal": (0.4, 5.0, 0.5, 6.0, (0.55, 1.0), 0.5),
    "Totem": (0.4, 2.5, 0.5, 14.0, (0.9, 1.1), 0.3),
    "Gear": (0.6, 6.0, 0.5, 16.0, (0.8, 1.2), 0.8),
    "Vent": (1.5, 22.0, 0.0, 9.0, (0.8, 1.4), 0.7),
    "Tree": (0.8, 16.0, 0.5, 6.0, (0.8, 1.4), 0.6),
    "Fern": (0.2, 9.0, 0.5, 2.2, (0.7, 1.3), 0.45),
    "Grass": (0.1, 13.0, 0.2, 1.4, (0.7, 1.4), 0.35),
    "Shrub": (0.3, 11.0, 0.5, 3.0, (0.8, 1.3), 0.4),
    "Pebbles": (0.2, 14.0, 0.2, 2.5, (0.8, 1.4), 0.35),
    "Brazier": (0.3, 1.2, 0.5, 18.0, (1.0, 1.0), 0.25),
}


CAM_CENTRE = (2.0, -2.0)     # the board camera looks in from outside the island, away from here (BP_Board_GM's
                             # ArenaCentre)
CAM_BACK, CAM_UP = 21.0, 14.7   # the turn camera stands this far out from and above the piece it watches
CAM_CONE = 0.3                  # how fast the kept-clear strip widens toward the camera, m per m


def _sightlines():
    """Every stop a piece can stand on, with the direction its turn camera looks from: (x, y, z, ux, uy)."""
    if "sight" not in _FEATURE_CACHE:
        out = []
        for p in [s for s in spaces()] + rails():
            dx, dy = p["x"] - CAM_CENTRE[0], p["y"] - CAM_CENTRE[1]
            ln = math.hypot(dx, dy) or 1.0
            out.append((p["x"], p["y"], p["z"], dx / ln, dy / ln))
        _FEATURE_CACHE["sight"] = out
    return _FEATURE_CACHE["sight"]


CAM_FALL_OUT, CAM_FALL_UP = 0.3, 1.2   # BP_Board_PC.AimTurn's fallback eye when the terrain blocks the normal one:
CAM_FALL_CONE = 30.0                    # this far out and up (times CAM_BACK); half the frame's height, degrees
CAM_FALL_SIZE = 0.3                     # a prop in that frame may stand this tall per metre from the eye


def _fallback_eyes():
    """(look point, fallback eye) for every stop whose normal turn camera the terrain blocks, as AimTurn finds."""
    if "fall_eyes" not in _FEATURE_CACHE:
        out = []
        for sx, sy, sz, ux, uy in _sightlines():
            if any(height(sx + ux * t, sy + uy * t) > sz + CAM_UP * t / CAM_BACK
                   for t in [k * 0.5 for k in range(2, int(CAM_BACK * 2) + 1)]):
                out.append(((sx, sy, sz), (sx + ux * CAM_BACK * CAM_FALL_OUT, sy + uy * CAM_BACK * CAM_FALL_OUT,
                                           sz + CAM_BACK * CAM_FALL_UP)))
        _FEATURE_CACHE["fall_eyes"] = out
    return _FEATURE_CACHE["fall_eyes"]


def blocks_camera(x, y, z, r, height_):
    """True when a prop (footprint r, standing at z, this tall) would stand between a stop and its turn camera, or,
    for a stop whose camera falls back to the high view, would fill the near part of that steep frame."""
    for (lx, ly, lz), (ex, ey, ez) in _fallback_eyes():
        vx, vy, vz = lx - ex, ly - ey, lz - ez
        vl = math.sqrt(vx * vx + vy * vy + vz * vz)
        for fz in (z + height_, z + 0.5 * height_):
            # the prop's edge nearest the eye (its centre pulled toward the eye by up to r)
            hx, hy = x - ex, y - ey
            hl = math.hypot(hx, hy)
            pull = min(r, hl) / hl if hl > 1e-3 else 0.0
            px, py = x - hx * pull, y - hy * pull
            wx, wy, wz = px - ex, py - ey, fz - ez
            wl = math.sqrt(wx * wx + wy * wy + wz * wz)
            if wl > 0.85 * vl or wl < 1e-3 or height_ < CAM_FALL_SIZE * wl:
                continue                    # behind the piece, or small in the frame from up there
            cos = (wx * vx + wy * vy + wz * vz) / (wl * vl)
            if cos > math.cos(math.radians(CAM_FALL_CONE)):
                return True
    for sx, sy, sz, ux, uy in _sightlines():
        t = (x - sx) * ux + (y - sy) * uy
        if t < -r or t > CAM_BACK:
            continue
        lat = abs((x - sx) * uy - (y - sy) * ux)
        if lat > r + 1.0 + CAM_CONE * max(0.0, t):       # the frame widens toward the camera: the spaces either
            continue                                      # side of the piece are in it too
        line = sz + 0.8 + (CAM_UP / CAM_BACK) * max(0.0, t - r)
        if z + height_ > line:
            return True
    return False


def scatter(kind_counts, seed=SEED, ground=None):
    """Seeded prop spots: dict kind -> list of (x, y, z, yaw, scale, footprint radius). z is the lowest ground under
    the footprint (the centre for ground cover). Props keep their whole footprint off routes, bridges, the track,
    lava, the sea and each other, and stand on ground flat enough for their size. `ground(x, y, r)` returns
    (lowest, highest, centre) ground height or None; the editor passes one that traces the real terrain mesh."""
    ground = ground or ground_ring
    placed, allpts = {}, []
    for kind, count in kind_counts.items():
        rnd = random.Random("%d-%s" % (seed, kind))     # one stream per kind: changing one kind moves no other
        c0, c1, zmin, gap, (s0, s1), flat = RULES[kind]
        R = PROP_R[kind]
        pts, tries = [], 0
        while len(pts) < count and tries < 30000:
            tries += 1
            x, y = rnd.uniform(-ISLAND[0], ISLAND[0]) + ISLAND_C[0], rnd.uniform(-ISLAND[1], ISLAND[1]) + ISLAND_C[1]
            yaw, s = rnd.uniform(0, 360), rnd.uniform(s0, s1)
            r = R * s
            if coast(x, y) > 0.88:
                continue
            d = route_dist(x, y)
            if not (CORRIDOR + c0 + r <= d <= CORRIDOR + c1 + r) or lake(x, y) < 1.3:
                continue
            if _poly_near(x, y, RIVER)[0] < 4.5 + r or _poly_near(x, y, CREEK)[0] < 4.5 + r or _in_feature(x, y, r):
                continue
            if math.hypot(x - START_PAD[0], y - START_PAD[1]) < 8 + r:
                continue
            if any(math.hypot(x - p[0], y - p[1]) < max(gap, (0.0 if kind in SMALL else 1.0) * (p[5] + r) + 0.2)
                   for p in pts):
                continue
            if any(math.hypot(x - p[0], y - p[1]) < (0.5 if kind in SMALL else 1.0) * p[5] + r + 0.2
                   for p in allpts):
                continue
            if kind in TALL and d < CORRIDOR + 9.0:
                # tall props on the seaward side of a route stand between it and the board camera, which looks in
                # from outside the island
                qx, qy = nearest_route_point(x, y)
                if (x - qx) * (qx - CAM_CENTRE[0]) + (y - qy) * (qy - CAM_CENTRE[1]) > 0:
                    continue
            g = ground(x, y, PROP_FOOT[kind] * s)
            if g is None:
                continue
            lo, hi, zc = g
            if lo < zmin or hi - lo > flat:
                continue
            if kind in PROP_H and blocks_camera(x, y, lo, r, PROP_H[kind] * s):
                continue
            if kind in TALL:             # not jutting over a cliff edge: the ground round the whole footprint
                g2 = ground(x, y, r / 0.7)
                if g2 is None or g2[0] < lo - 0.5:
                    continue
            # ground cover sits halfway between the centre and the lowest ground, so it neither floats on a slope's
            # low side nor buries itself on the high side
            pts.append((x, y, (zc + lo) / 2 if kind in SMALL else lo, yaw, s, r))
        placed[kind] = pts
        allpts += pts
    return placed


def check():
    """Layout rules the build relies on; returns a list of broken ones (empty when the layout is sound). Run by
    `python Tools/magma_layout.py` and by magma_build.build()."""
    bad = []
    for i, (px, py, pr) in enumerate(POOLS):
        if route_dist(px, py) < CORRIDOR + 1.6 * pr + 0.5:
            bad.append("pool %d too near a route (%.1f m)" % (i, route_dist(px, py)))
        if math.hypot(px - GEYSER_C[0], py - GEYSER_C[1]) > GEYSER_R - 1.0 * pr:
            bad.append("pool %d outside the basin" % i)
        if pr < 1.5:
            bad.append("pool %d smaller than the terrain grid can carve (r %.1f)" % (i, pr))
        for j, (qx, qy, qr) in enumerate(POOLS[:i]):
            if math.hypot(px - qx, py - qy) < 1.6 * (pr + qr) + 0.5:
                bad.append("pools %d and %d overlap" % (j, i))
    for i, (gx, gy) in enumerate(GEYSERS):
        if route_dist(gx, gy) < CORRIDOR + GEYSER_MOUND + 0.3:
            bad.append("geyser %d too near a route (%.1f m)" % (i, route_dist(gx, gy)))
        if math.hypot(gx - GEYSER_C[0], gy - GEYSER_C[1]) > GEYSER_R - 1.5:
            bad.append("geyser %d outside the basin" % i)
        for j, (px, py, pr) in enumerate(POOLS):
            if math.hypot(gx - px, gy - py) < 1.6 * pr + GEYSER_MOUND * 0.8:
                bad.append("geyser %d runs into pool %d" % (i, j))
        for j, (hx, hy) in enumerate(GEYSERS[:i]):
            if math.hypot(gx - hx, gy - hy) < 2 * GEYSER_MOUND:
                bad.append("geysers %d and %d overlap" % (j, i))
    if any(b[2] > a[2] for a, b in zip(FALL, FALL[1:])):
        bad.append("the lava fall rises somewhere")
    if math.hypot(GANTRY[0] - TEMPLE[0], GANTRY[1] - TEMPLE[1]) < 13.0:
        bad.append("the gantry is too near the temple")
    if fall_near(*FOUNDRY_C)[0] < FOUNDRY_R + 6.0:
        bad.append("the foundry yard is in the lava fall")
    for (px, py, pz, pr), name in zip(PLAZAS[1:], ("foundry yard", "gantry pad")):
        if abs(pz - TOP) > 0.5 and math.hypot(px - TEMPLE[0], py - TEMPLE[1]) < TEMPLE_FLAT + 2.5 + pr + 8.0:
            bad.append("the %s is under the temple's cliff" % name)
    for (a, b) in zip(CREEK, CREEK[1:]):           # the ground is under the creek's lava all across its ribbon
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        for k in range(int(ln) + 1):
            for f in (-1.0, -0.5, 0.0, 0.5, 1.0):
                x = a[0] + dx * k / ln - dy / ln * f * (CREEK_HALF + 0.25)
                y = a[1] + dy * k / ln + dx / ln * f * (CREEK_HALF + 0.25)
                if height(x, y) > LAVA - 0.05:
                    bad.append("ground over the creek's lava at (%.1f, %.1f)" % (x, y))
    gz = height(*GANTRY)
    if abs(gz - TOP) > 0.05:
        bad.append("the gantry pad is not flat (%.2f)" % gz)
    # the fall stays under every route it passes beside, and under the iron bridge's deck
    n = 400
    for k in range(n + 1):
        u = k / n
        i = min(len(FALL) - 2, int(u * (len(FALL) - 1)))
        t = u * (len(FALL) - 1) - i
        a, b = FALL[i], FALL[i + 1]
        cx, cy = _lerp(a[0], b[0], t), _lerp(a[1], b[1], t)
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        for f in (-1.0, 0.0, 1.0):
            x, y = cx - dy / ln * fall_half(u) * 1.12 * f, cy + dx / ln * fall_half(u) * 1.12 * f
            dr, zr = path_near(x, y)
            if dr < CORRIDOR + 0.5 and fall_z(u) > zr - 0.3:
                bad.append("the lava fall is above the route at (%.1f, %.1f)" % (x, y))
                break
    for a, b in TRACK_SEGS:                       # the track stays on the island
        n = max(1, int(math.dist(a[:2], b[:2])))
        for k in range(n + 1):
            x, y = _lerp(a[0], b[0], k / n), _lerp(a[1], b[1], k / n)
            if coast(x, y) > 0.96:
                bad.append("the track leaves the island at (%.0f, %.0f)" % (x, y))
                break
    # the ground holds every route flat out to the corridor edge, and stays under stairs and bridge decks
    for a, b in SEGS:
        n = max(2, int(math.dist(a[:2], b[:2]) / 1.0))
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        worst = 0.0
        for k in range(n + 1):
            t = k / n
            z = _seg_z(a, b, t)
            for off in (-CORRIDOR + 0.3, -1.6, 0.0, 1.6, CORRIDOR - 0.3):
                x, y = _lerp(a[0], b[0], t) + nx * off, _lerp(a[1], b[1], t) + ny * off
                if (fall_near(x, y)[0] < FALL_HALF + 3.0 or bridge_near(x, y)[0] < CORRIDOR
                        or _poly_near(x, y, RIVER)[0] < 4.7):
                    continue               # the iron and river bridges span the lava; ramps join here
                dz = height(x, y) - (z if height(x, y) > z else path_near(x, y)[1])   # sags: vs the nearest route
                if abs(dz) > abs(worst):
                    worst = dz
        if abs(worst) > 0.15:
            bad.append("ground %+.1f m off the route %s -> %s" % (worst, a, b))
    for a, b in BRIDGE_SEGS:
        n = max(2, int(math.dist(a[:2], b[:2])))
        worst = max(height(_lerp(a[0], b[0], k / n), _lerp(a[1], b[1], k / n)) - deck_z(a, b, k / n)
                    for k in range(1, n))
        if worst > 0.05:
            bad.append("ground %.1f m over the deck %s -> %s" % (worst, a, b))
    return bad


def plan(path="Saved/MagmaPlan.png", px=5):
    """Top view: height as colour, lava orange, routes, track and spaces on top."""
    from PIL import Image, ImageDraw
    X0, X1, Y0, Y1 = -100, 105, -98, 85
    W, H = int((X1 - X0) * px), int((Y1 - Y0) * px)
    img = Image.new("RGB", (W, H))
    pix = img.load()
    for j in range(0, H, px):
        for i in range(0, W, px):
            x, y = i / px + X0, Y1 - j / px
            if coast(x, y) > 1.15:
                col = (30, 110, 120)
            else:
                h = height(x, y)
                if h < SEA:
                    col = (30, 110, 120)
                elif h < LAVA + 0.05 and (lake(x, y) < 1.1 or _poly_near(x, y, RIVER)[0] < 4 or pool(x, y) < 1.0
                                          or _poly_near(x, y, CREEK)[0] < CREEK_HALF):
                    col = (240, 110, 20)
                else:
                    v = int(max(0, min(255, 55 + h * 4.0)))
                    col = (v, int(v * 0.9), int(v * 0.95))
            for a in range(px):
                for b in range(px):
                    if i + a < W and j + b < H:
                        pix[i + a, j + b] = col
    d = ImageDraw.Draw(img)
    P = lambda x, y: ((x - X0) * px, (Y1 - y) * px)
    for line in (RIVER, FALL, CREEK):
        d.line([P(p[0], p[1]) for p in line], fill=(255, 150, 30), width=3)
    d.line([P(p[0], p[1]) for p in TRACK], fill=(120, 80, 40), width=4)
    for r in rails():
        x, y = P(r["x"], r["y"])
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(200, 150, 90))
    for r, c in ((MAIN, (255, 255, 255)), (SHORT, (255, 230, 90))):
        d.line([P(p[0], p[1]) for p in r], fill=c, width=2)
    cols = dict(B=(60, 140, 255), R=(230, 50, 60), Y=(255, 210, 30), E=(160, 70, 220), Start=(255, 255, 255),
                Fork=(40, 230, 120), W=(255, 140, 20), X=(30, 20, 20), G=(60, 230, 240), C=(90, 40, 30))
    for s in spaces():
        x, y = P(s["x"], s["y"])
        r = SPACE_R * px
        d.ellipse([x - r, y - r, x + r, y + r], fill=cols[s["kind"]], outline=(255, 255, 255) if s["kind"] in "XC" else (0, 0, 0))
    for gx, gy in GEYSERS:
        x, y = P(gx, gy)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(230, 250, 255), width=2)
    tx, ty = P(*TEMPLE)
    d.rectangle([tx - 5 * px, ty - 5 * px, tx + 5 * px, ty + 5 * px], outline=(255, 200, 0), width=2)
    fx, fy = P(*FOUNDRY_C)
    d.rectangle([fx - 3 * px, fy - 3 * px, fx + 3 * px, fy + 3 * px], outline=(200, 200, 200), width=2)
    img.save(path)
    return path


if __name__ == "__main__":
    sp = spaces()
    main = [s for s in sp if s["route"] == "main"]
    short = [s for s in sp if s["route"] == "short"]
    fork = next(i for i, s in enumerate(main) if s["kind"] == "Fork")
    join = min(range(len(main)), key=lambda i: math.hypot(main[i]["x"] - SHORT[-1][0], main[i]["y"] - SHORT[-1][1]))
    print("main route %.0f m, %d spaces (start included); shortcut %d spaces, skips %d; rails %d" % (
        route_length(MAIN), len(main), len(short), join - fork - 1 - len(short), len(rails())))
    from collections import Counter
    print(Counter(s["kind"] for s in sp))
    print("crossings", [(c["what"], round(c["x"], 1), round(c["y"], 1)) for c in crossings()],
          "track crossings", len(track_crossings()))
    print("stairs", len(stairs()))
    problems = check()
    print("check:", "ok" if not problems else "\n  " + "\n  ".join(problems))
    print(plan())
