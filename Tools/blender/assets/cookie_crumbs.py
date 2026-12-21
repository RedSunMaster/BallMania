"""Stylised low-poly cookie crumbs and broken chunks for Cookie Crumble / breakaway platforms.

  * SM_CookieCrumb_A  chunky snapped triangular cookie corner (~0.34 x 0.26 x 0.14 m), origin at centre
  * SM_CookieCrumb_B  irregular faceted biscuit morsel (~0.20 x 0.19 x 0.13 m), origin at centre
  * SM_CookieCrumb_C  flat broken biscuit splinter/flake (~0.20 x 0.13 x 0.06 m), origin at centre

All are particle debris meshes with one material slot ("Crumb") and no collision so Niagara's mesh
renderer can override the material per-flavour or tint via ParticleColor cleanly.
"""
import math
import bmesh
from kit_lib import Mesh, Asset, add_ring, bridge, cap

CRUMB_MAT = "/Game/BallMania/Art/Stylised/MI_CookieChoc_Dough"

# TUNE: sizes in metres (1 BU = 100 UU)
CHUNK_A_SCALE = 1.0
CHUNK_B_SCALE = 1.0
CHUNK_C_SCALE = 1.0

NO_COLLISION = ["SM_CookieCrumb_A", "SM_CookieCrumb_B", "SM_CookieCrumb_C"]


def _snapped_prism(m, poly_xy, half_h, xy_bevel=0.14, z_bevel_frac=0.30, jitter=0.010, slot="Crumb"):
    """Closed, flat-topped broken biscuit piece with faceted bevelled edges and jagged sides."""
    zb = half_h * z_bevel_frac

    def ring_pts(scale, z, jxy, jz):
        return [
            (
                x * scale + m.rnd.uniform(-jxy, jxy),
                y * scale + m.rnd.uniform(-jxy, jxy),
                z + m.rnd.uniform(-jz, jz),
            )
            for x, y in poly_xy
        ]

    top_in = add_ring(m, ring_pts(1.0 - xy_bevel, half_h, jitter * 0.35, jitter * 0.2))
    top_out = add_ring(m, ring_pts(1.0, half_h - zb, jitter, jitter * 0.25))
    bot_out = add_ring(m, ring_pts(0.95, -half_h + zb, jitter, jitter * 0.25))
    bot_in = add_ring(m, ring_pts(0.90 - xy_bevel, -half_h, jitter * 0.35, jitter * 0.2))

    cap(m, top_in, slot, up=True)
    bridge(m, top_in, top_out, slot)
    bridge(m, top_out, bot_out, slot)
    bridge(m, bot_out, bot_in, slot)
    cap(m, bot_in, slot, up=False)


def build_crumb_a():
    """Chunky snapped wedge / corner of a cookie."""
    m = Mesh("SM_CookieCrumb_A", ["Crumb"], seed=41)
    s = CHUNK_A_SCALE
    poly = [
        (0.17 * s, 0.02 * s),
        (0.08 * s, 0.13 * s),
        (-0.09 * s, 0.11 * s),
        (-0.16 * s, -0.02 * s),
        (-0.07 * s, -0.12 * s),
        (0.11 * s, -0.10 * s),
    ]
    _snapped_prism(m, poly, half_h=0.068 * s, xy_bevel=0.14, z_bevel_frac=0.30, jitter=0.012 * s)
    return [m.finish(triangulate=True)]


def build_crumb_b():
    """Faceted blocky biscuit morsel."""
    m = Mesh("SM_CookieCrumb_B", ["Crumb"], seed=42)
    s = CHUNK_B_SCALE
    pts = []
    for i in range(6):
        a = math.tau * i / 6.0 + m.rnd.uniform(-0.22, 0.22)
        r = (0.10 + m.rnd.uniform(-0.020, 0.024)) * s
        pts.append((r * math.cos(a), r * math.sin(a), m.rnd.uniform(-0.022, 0.022) * s))
    for sign in (1.0, -1.0):
        for i in range(3):
            a = math.tau * i / 3.0 + (0.5 if sign < 0 else 0.0)
            r = (0.055 + m.rnd.uniform(-0.010, 0.014)) * s
            pts.append((r * math.cos(a), r * math.sin(a), sign * (0.062 + m.rnd.uniform(-0.008, 0.008)) * s))
    vs = [m.bm.verts.new(p) for p in pts]
    bmesh.ops.convex_hull(m.bm, input=vs)
    for f in m.bm.faces:
        f.material_index = 0
    return [m.finish(triangulate=True)]


def build_crumb_c():
    """Crisp snapped biscuit splinter / flake."""
    m = Mesh("SM_CookieCrumb_C", ["Crumb"], seed=43)
    s = CHUNK_C_SCALE
    poly = [
        (0.105 * s, 0.012 * s),
        (0.032 * s, 0.068 * s),
        (-0.092 * s, 0.044 * s),
        (-0.098 * s, -0.036 * s),
        (0.028 * s, -0.062 * s),
    ]
    _snapped_prism(m, poly, half_h=0.032 * s, xy_bevel=0.16, z_bevel_frac=0.32, jitter=0.006 * s)
    return [m.finish(triangulate=True)]


ASSETS = [
    Asset("SM_CookieCrumb_A", build_crumb_a, {"Crumb": CRUMB_MAT}),
    Asset("SM_CookieCrumb_B", build_crumb_b, {"Crumb": CRUMB_MAT}),
    Asset("SM_CookieCrumb_C", build_crumb_c, {"Crumb": CRUMB_MAT}),
]
