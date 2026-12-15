"""Track platform variety: longer and bigger slabs, a narrow plank, discs, 45/90 degree turns and ramps.

Every piece is the approved frosting-slab look from track_platform.build_slab, reshaped:
  * straights / plank / discs  -> a different footprint (Outline or Disc), pivot at the CENTRE of the top, z = 0.
  * turns and ramps            -> a straight slab run through a `post` transform (bend or tilt), pivot at the
                                  ENTRY: the centre of the low/entry end of the top surface, travelling +Y.
Lane width is 4 m everywhere (plank 2 m) so pieces butt together on a 4 m grid.

Turns: centreline radius TURN_R = 6 m (inner edge 4 m, outer 8 m). `_L` curves toward -X, `_R` toward +X.
After a 90 degree turn the exit is at (-+6, 6) heading -+X; after 45 degrees at (-+1.76, 4.24) heading 45 degrees.
Ramps climb along +Y: rise is the height of the exit end above the entry end.
Collision: convex hulls (UCX_), 15 degree wedges on turns, one wedge on ramps.
TUNE values at the top. Slots: Frosting, Sponge, Band (shared with track_platform).
"""
import math
from kit_lib import *
from track_platform import build_slab, UE_SLOTS

LANE = 4.0
TURN_R = 6.0         # TUNE: centreline radius of turns (m)
WEDGE = 15.0         # degrees per collision wedge on turns
THICK = 1.5          # collision depth under the top (m)


def bend(L, s):
    """post: slab spanning y in [-L/2, L/2] -> arc of centreline radius TURN_R, entry at the origin. s=+1 left, -1 right."""
    def f(p):
        x, y, z = p
        a = (y + L / 2) / TURN_R
        rho = TURN_R + s * x
        return (-s * (TURN_R - rho * math.cos(a)), -rho * math.sin(a), z)   # -y: the FBX import flips Y, so travel ends up +Y in UE
    return f


def tilt(L, rise):
    """post: slab spanning y in [-L/2, L/2] -> ramp whose entry end is at z = 0 and exit end at z = rise."""
    def f(p):
        x, y, z = p
        return (x, -(y + L / 2), z + rise * (y + L / 2) / L)   # -y: see bend()
    return f


def turn(name, deg, s, seed):
    L = math.radians(deg) * TURN_R
    post = bend(L, s)
    hw = LANE / 2 - 0.025
    n = max(1, round(deg / WEDGE))
    sets = []
    for k in range(n):
        y0, y1 = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n
        sets.append([post((x, y, z)) for x in (-hw, hw) for y in (y0, y1) for z in (0.0, -THICK)])
    return build_slab(name, LANE, L, seed, post=post, collision=collision_hulls(name, sets))


def ramp(name, length, rise, seed):
    post = tilt(length, rise)
    hw = LANE / 2 - 0.025
    pts = [post((x, y, z)) for x in (-hw, hw) for y in (-length / 2 + 0.025, length / 2 - 0.025) for z in (0.0, -THICK)]
    return build_slab(name, LANE, length, seed, post=post, collision=collision_hulls(name, [pts]))


def disc(name, radius, seed):
    o = Disc(radius)
    pts = [(math.cos(2 * math.pi * i / 16) * (radius - 0.03), math.sin(2 * math.pi * i / 16) * (radius - 0.03), z)
           for i in range(16) for z in (0.0, -THICK)]
    return build_slab(name, 0, 0, seed, outline=o, collision=collision_hulls(name, [pts]))


def plank(name, w, d, seed):
    return build_slab(name, w, d, seed, taper=0.45)


ASSETS = [
    Asset("SM_Track_Slab_400x1600", lambda: build_slab("SM_Track_Slab_400x1600", 4.0, 16.0, 31), UE_SLOTS),
    Asset("SM_Track_Slab_800", lambda: build_slab("SM_Track_Slab_800", 8.0, 8.0, 32), UE_SLOTS),
    Asset("SM_Track_Plank_200x800", lambda: plank("SM_Track_Plank_200x800", 2.0, 8.0, 33), UE_SLOTS),
    Asset("SM_Track_Disc_400", lambda: disc("SM_Track_Disc_400", 2.0, 34), UE_SLOTS),
    Asset("SM_Track_Disc_800", lambda: disc("SM_Track_Disc_800", 4.0, 35), UE_SLOTS),
    Asset("SM_Track_Turn90_L", lambda: turn("SM_Track_Turn90_L", 90, 1, 36), UE_SLOTS),
    Asset("SM_Track_Turn90_R", lambda: turn("SM_Track_Turn90_R", 90, -1, 37), UE_SLOTS),
    Asset("SM_Track_Turn45_L", lambda: turn("SM_Track_Turn45_L", 45, 1, 38), UE_SLOTS),
    Asset("SM_Track_Turn45_R", lambda: turn("SM_Track_Turn45_R", 45, -1, 39), UE_SLOTS),
    Asset("SM_Track_Ramp_Gentle", lambda: ramp("SM_Track_Ramp_Gentle", 8.0, 1.2, 40), UE_SLOTS),
    Asset("SM_Track_Ramp_Steep", lambda: ramp("SM_Track_Ramp_Steep", 6.0, 2.4, 41), UE_SLOTS),
    Asset("SM_Track_Ramp_Kicker", lambda: ramp("SM_Track_Ramp_Kicker", 4.0, 1.6, 42), UE_SLOTS),
]
