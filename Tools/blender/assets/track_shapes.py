"""More track platform shapes: junctions, a widening taper, a fork, humps, dips, an S-ramp and stairs.

Same frosting-slab look as track_platform.build_slab. Every piece is built in a "travel +Y" frame with the pivot at the
ENTRY (centre of the entry edge, top surface z = 0) and a final y-mirror, because the FBX import flips Y (see docs/art-kit.md).
Lane width is 4 m. Collision is convex hulls.

  SM_Track_T_Junction    stem 4 x 6 then a 12 x 4 crossbar; exits left, right (and nothing ahead)
  SM_Track_Cross_Junction  4-way: stem 4 x 4, crossbar 12 x 4 at y 4..8, arm ahead to y 12
  SM_Track_Fork30        a 4 m stem that splits into two 4 m lanes at +-30 degrees
  SM_Track_Taper_400_800 widens from 4 m to 8 m over 4 m
  SM_Track_Hump_400x1200 / Dip_400x1200   smooth 1.2 m crest / valley over 12 m
  SM_Track_Ramp_S_400x1200   smooth S-curve climb of 1.5 m over 12 m (turn it round for a descent)
  SM_Track_Stairs_5      five 0.3 m steps (1.5 m total) over 7.5 m, 4 m wide
Scale like the other platforms (docs/art-kit.md). TUNE values at the top. Slots: Frosting, Sponge, Band.
"""
import math
from kit_lib import *
from track_platform import build_slab, SLOTS, UE_SLOTS

HUMP_H = 1.2
S_RISE = 1.5
STEPS, STEP_RISE, STEP_RUN = 5, 0.3, 1.5     # TUNE: stairs (ball step height is 45 cm, keep risers below that)
THICK = 1.5


def mirror(p):
    return (p[0], -p[1], p[2])


def box_hull(x0, x1, y0, y1, z0=0.0, z1=-THICK):
    return [mirror((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def poly_hull(pts2, z0=0.0, z1=-THICK):
    return [mirror((x, y, z)) for (x, y) in pts2 for z in (z0, z1)]


def poly_piece(name, verts, hulls, seed):
    return build_slab(name, 0, 0, seed, outline=PolyOutline(verts), post=mirror,
                      collision=collision_hulls(name, hulls))


def t_junction(name, seed):
    v = [(-2, 0), (2, 0), (2, 6), (6, 6), (6, 10), (-6, 10), (-6, 6), (-2, 6)]
    return poly_piece(name, v, [box_hull(-1.975, 1.975, 0.025, 6), box_hull(-5.975, 5.975, 6, 9.975)], seed)


def cross_junction(name, seed):
    v = [(-2, 0), (2, 0), (2, 4), (6, 4), (6, 8), (2, 8), (2, 12), (-2, 12), (-2, 8), (-6, 8), (-6, 4), (-2, 4)]
    return poly_piece(name, v, [box_hull(-1.975, 1.975, 0.025, 11.975), box_hull(-5.975, 5.975, 4.025, 7.975)], seed)


def fork30(name, seed):
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
    p4 = (2, 4)
    far = (p4[0] + 6 * s, p4[1] + 6 * c)                       # outer end of the right branch
    q = (far[0] - 4 * c, far[1] + 4 * s)                      # inner end (4 m across the branch)
    t = (q[0]) / s                                            # slide the inner edge back until x = 0
    vtx = (0.0, q[1] - t * c)
    right = [p4, far, q, vtx]
    v = [(-2, 0), (2, 0)] + right[:3] + [vtx, (-q[0], q[1]), (-far[0], far[1]), (-2, 4)]
    hulls = [box_hull(-1.975, 1.975, 0.025, 4)[:],
             poly_hull([(0, 4), p4, far, q, vtx]),
             poly_hull([(0, 4), (-p4[0], p4[1]), (-far[0], far[1]), (-q[0], q[1]), (-vtx[0], vtx[1])])]
    return poly_piece(name, v, hulls, seed)


def taper(name, seed):
    v = [(-2, 0), (2, 0), (4, 4), (-4, 4)]
    return poly_piece(name, v, [poly_hull([(-1.975, 0.025), (1.975, 0.025), (3.975, 4), (-3.975, 4)])], seed)


def profile_piece(name, length, fn, seed):
    """Slab whose top follows z = fn(u), u = 0..1 along the length. Collision = 10 wedges along the profile."""
    def post(p):
        x, y, z = p
        u = (y + length / 2) / length
        return (x, -(y + length / 2), z + fn(u))
    hulls = []
    n = 10
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        pts = []
        for u in (u0, u1):
            y = u * length
            for x in (-1.975, 1.975):
                pts += [(x, -y, fn(u)), (x, -y, fn(u) - THICK)]
        hulls.append(pts)
    return build_slab(name, 4.0, length, seed, post=post, collision=collision_hulls(name, hulls), top_rings=(0.9, 1.7))


def stairs(name, seed):
    m = Mesh(name, SLOTS, seed)
    cols = []
    for i in range(STEPS):
        top = STEP_RISE * (i + 1)
        y0, y1 = i * STEP_RUN, (i + 1) * STEP_RUN
        yc = -(y0 + y1) / 2                                   # -y: FBX flips Y
        chamfer_box(m, (0, yc, (top - 0.2 - 1.5) / 2), (3.9, STEP_RUN + 0.04, top - 0.2 + 1.5), 0.1, "Sponge")
        chamfer_box(m, (0, yc, top - 0.1), (4.0, STEP_RUN + 0.1, 0.2), 0.06, "Frosting")
        chamfer_box(m, (0, yc, top - 0.45), (3.95, STEP_RUN + 0.06, 0.1), 0.02, "Band")
        cols.append([(x, -y, z) for x in (-1.975, 1.975) for y in (y0 + 0.01, y1) for z in (top, -THICK)])
    return [m.finish()] + collision_hulls(name, cols)


def smooth_hump(u):
    return HUMP_H * 0.5 * (1 - math.cos(2 * math.pi * u))


ASSETS = [
    Asset("SM_Track_T_Junction", lambda: t_junction("SM_Track_T_Junction", 51), UE_SLOTS),
    Asset("SM_Track_Cross_Junction", lambda: cross_junction("SM_Track_Cross_Junction", 52), UE_SLOTS),
    Asset("SM_Track_Fork30", lambda: fork30("SM_Track_Fork30", 53), UE_SLOTS),
    Asset("SM_Track_Taper_400_800", lambda: taper("SM_Track_Taper_400_800", 54), UE_SLOTS),
    Asset("SM_Track_Hump_400x1200", lambda: profile_piece("SM_Track_Hump_400x1200", 12.0, smooth_hump, 55), UE_SLOTS),
    Asset("SM_Track_Dip_400x1200", lambda: profile_piece("SM_Track_Dip_400x1200", 12.0, lambda u: -smooth_hump(u), 56), UE_SLOTS),
    Asset("SM_Track_Ramp_S_400x1200", lambda: profile_piece("SM_Track_Ramp_S_400x1200", 12.0,
                                                           lambda u: S_RISE * (0.5 - 0.5 * math.cos(math.pi * u)), 57), UE_SLOTS),
    Asset("SM_Track_Stairs_5", lambda: stairs("SM_Track_Stairs_5", 58), UE_SLOTS),
]
