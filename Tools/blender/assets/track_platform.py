"""Track platform: a frosting slab with fat drips on a chunky layered sponge body.

Look: Peak-style faceted body (irregular, tapering like the rock pillars), pale frosting top with a
rolled lip and a few gumdrop-fat drips, one dark jam band. Flat top for the ball.
Tune the look with the numbers marked TUNE. Slots: Frosting, Sponge, Band.
"""
from kit_lib import *

SLOTS = ["Frosting", "Sponge", "Band"]
UE_SLOTS = {  # filled in on import (see docs/art-kit.md)
    "Frosting": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Frosting",
    "Sponge": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Sponge",
    "Band": "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Band",
}

DRIP_PATTERN = [0.45, 0.92, 1.0, 0.92, 0.45]   # TUNE: depth profile across neighbouring outline points (wider = fatter)
DRIP_MIN, DRIP_MAX = 0.4, 0.7       # TUNE: drip length (m)
DRIP_GAP = 10                       # TUNE: minimum points between drips (~0.35 m each)
BODY_STEP = 3                       # TUNE: body uses every Nth outline point (bigger = chunkier facets)
LIP_OUT = 0.03                      # TUNE: how far the frosting bulges past the sponge


def pick_drips(o, rnd):
    """depth (m) per outline point; drips only on the straight sides, never near a corner."""
    depth = [0.0] * o.count()
    i, n = 0, o.count()
    last = -99
    while i < n:
        h = len(DRIP_PATTERN) // 2
        if o.edge_ids[i] >= 0 and i - last >= DRIP_GAP and h <= i < n - h \
                and all(o.edge_ids[i + k] == o.edge_ids[i] for k in range(-h, h + 1)) and rnd.random() < 0.6:
            L = rnd.uniform(DRIP_MIN, DRIP_MAX)
            for k, f in zip(range(-h, h + 1), DRIP_PATTERN):
                depth[i + k] = max(depth[i + k], L * f)
            last = i
        i += 1
    return depth


def build_slab(name, w, d, seed, outline=None, taper=1.0, post=None, collision=None, top_rings=()):
    """Frosting slab. `outline` replaces the rounded rectangle (e.g. a Disc); `taper` scales the body insets
    (narrow planks need < 1); `post` maps every vertex (x, y, z) -> (x, y, z), used to bend or tilt the piece
    (see track_pieces.py); `top_rings` = extra top insets for curved tops; `collision` is a list of UCX objects, default one box. Bent/tilted pieces fill their top and bottom caps with a constrained triangulation."""
    m = Mesh(name, SLOTS, seed)
    o = outline or Outline(w, d, r=0.5, seg=3, step=0.35)
    rnd = m.rnd
    drips = pick_drips(o, rnd)
    if post is None:
        post = lambda p: p
    add = lambda mm, pts: [mm.bm.verts.new(post(p)) for p in pts]

    top = add(m, o.ring(inset=0.14, z=0.0))
    lip = add(m, o.ring(inset=0.0, z=-0.09, rnd=rnd, jitter=0.012))
    lipb = add(m, o.ring(inset=-LIP_OUT, z=-0.32, rnd=rnd, jitter=0.012))
    under_pts = o.ring(inset=0.06, z=-0.52, rnd=rnd, jitter=0.01)
    under = add(m, [(x, y, z - drips[i]) for i, (x, y, z) in enumerate(under_pts)])
    sponge0 = add(m, o.ring(inset=0.26, z=-0.54, rnd=rnd, jitter=0.01))

    inner = top
    for ins in top_rings:      # extra rings across the top so a curved profile (hump, dip) has vertices to follow
        nxt = add(m, o.ring(inset=ins, z=0.0))
        bridge(m, inner, nxt, "Frosting")
        inner = nxt
    cap(m, inner, "Frosting", fill=post is not None)
    bridge(m, top, lip, "Frosting")
    bridge(m, lip, lipb, "Frosting")
    bridge(m, lipb, under, "Frosting")
    bridge(m, under, sponge0, "Frosting")

    # The body is a COARSE ring stack (every BODY_STEP-th outline point) so it reads as a few big flat
    # facets like the rock pillars, not a crumpled mesh.  (z, inset, radial jitter, vertical jitter, slot above)  TUNE
    idx = coarse_indices(o.count(), BODY_STEP)
    body = [
        (-1.00, 0.30, 0.020, 0.03, "Sponge"),
        (-1.18, 0.33, 0.020, 0.00, "Band"),
        (-1.36, 0.36, 0.020, 0.00, "Sponge"),
        (-1.95, 0.55, 0.050, 0.06, "Sponge"),
        (-2.45, 0.85, 0.060, 0.08, "Sponge"),
        (-2.75, 1.25, 0.040, 0.04, "Sponge"),
    ]
    prev = None
    for z, ins, j, zj, slot in body:
        pts = o.ring(inset=ins * taper, z=z, rnd=rnd, jitter=j, zjitter=zj)
        ring = add(m, [pts[i] for i in idx])
        if prev is None:
            bridge_fan(m, sponge0, ring, idx, slot)
        else:
            bridge(m, prev, ring, slot)
        prev = ring
    cap(m, prev, "Sponge", up=False, fill=post is not None)

    ob = m.finish()
    cols = collision if collision is not None else [collision_box(name, (w - 0.05, d - 0.05, 1.5), (0, 0, -0.75))]
    return [ob] + cols


ASSETS = [
    Asset("SM_Track_Slab_400", lambda: build_slab("SM_Track_Slab_400", 4.0, 4.0, 3), UE_SLOTS),
    Asset("SM_Track_Slab_400x800", lambda: build_slab("SM_Track_Slab_400x800", 4.0, 8.0, 7), UE_SLOTS),
]
