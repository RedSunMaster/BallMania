"""Lightning Rod terrain rework (22 December 2026, second playtest): no flat middle, heights everywhere.

Richard's playtest: one drum with a dome in the middle and a wide flat floor round it. Everyone fought for the one
platform, and the floor had no point (no pay, no safety). SM_Olympus_Peaks replaces the base, terrace, dome, ramps
and step blocks with one sculpted marble floor (docs/minigames/lightning-rod.md, "Peaks rework"):

  * three hills of different heights (PEAKS) with smooth walkable slopes, so every spot has its own height;
  * knolls in the gaps, a bowl in the south and two lift shafts (BP_MovingPlatform, SM_Olympus_Lift);
  * the surface is painted by height like a contour map: marble stripes below the pay line, then one colour per pay
    band with a gold line where each band starts (BANDS). The game mode's band heights are these plus the ball radius;
  * a flat rim (from RIM_FLAT out) carries the Greek key band (SM_Olympus_Meander) and the spawns.

Origin at the arena centre, floor level z 0. Place it like the old base (centre, yaw BASE_YAW). The parapet and the
rock underside are the same as SM_Olympus_Base. Collision is the visual mesh (complex as simple).

FBX flips Y: an Unreal angle t (degrees, world) is Blender angle (BASE_YAW - t).
Tools/lightning_rod_build.py imports this file in the editor for `layout()` and `height_ue()`, so everything that
needs Blender sits under `if bpy:`.
"""
import math
try:
    import bpy
except ImportError:                              # the Unreal editor's Python: layout only
    bpy = None

BASE_YAW = 5.0
FLOOR_R = 25.45         # floor edge = the invisible wall (olympus.FLOOR_R)
RIM_OUT = 27.2          # parapet blocks run out to here (olympus.RIM_R)
RIM_FLAT = 23.0         # flat from here out
RIM_SLOPE = 0.5         # no ground stands above this slope down to the flat rim
GRID = 0.75             # metres between surface points
UNDER = -3.2            # the solid's underside, hidden in the rock

# (name, radius m, Unreal angle deg, height m, slope (rise over run), flat top radius m)
PEAKS = [
    ("Summit", 4.5, 90.0, 6.0, 0.47, 1.5),      # the x4 gold cap
    ("West", 12.5, 213.0, 4.9, 0.47, 1.3),      # tops out in x3
    ("East", 13.0, 327.0, 3.7, 0.45, 1.3),      # tops out in x2
    ("North", 17.8, 92.0, 2.6, 0.45, 1.0),      # knolls and shoulders: x1 on top
    ("South", 20.0, 270.0, 1.4, 0.45, 0.9),
    ("EastKnoll", 17.9, 12.0, 2.1, 0.45, 0.9),
    ("WestKnoll", 17.9, 172.0, 2.3, 0.45, 0.9),
    ("SouthWest", 18.6, 243.0, 1.9, 0.45, 0.8),
    ("SouthEast", 18.6, 297.0, 2.0, 0.45, 0.8),
]
FOOT = 0.9              # below this height a hill flares out into the floor instead of meeting it at a crease
BLEND = 4.0             # how softly two hills join (higher = sharper valley)
# (radius m, Unreal angle deg, side slope (rise over run, 37 degrees), floor radius, depth)
BOWLS = [(13.5, 270.0, 0.75, 1.8, 2.2)]
SHAFT_AT = [(19.5, 40.0), (19.5, 140.0)]
SHAFT_R, SHAFT_DEPTH, SHAFT_GAP = 2.5, 4.4, 0.06
PAD_R, PAD_BLEND = 3.2, 2.4                      # flat floor round a shaft, then the blend back to the terrain
# Surface height (m) where each pay band starts, bottom up. The game pays on the ball's centre: add 0.27 m.
BANDS = [1.5, 3.0, 4.5, 5.7]
STRIPE = 0.5
LINE = 0.09                                      # gold line at the foot of each band


def blender_xy(r, ue_deg):
    a = math.radians(BASE_YAW - ue_deg)
    return r * math.cos(a), r * math.sin(a)


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def height(x, y):
    """Surface height in metres at Blender (x, y)."""
    total = 0.0
    for _n, r, deg, top, slope, flat in PEAKS:
        cx, cy = blender_xy(r, deg)
        v = top - slope * max(math.hypot(x - cx, y - cy) - flat, 0.0)
        if v < FOOT:
            v = FOOT * math.exp((v - FOOT) / FOOT)
        total += v ** BLEND
    h = min(total ** (1.0 / BLEND), PEAKS[0][3])
    for r, deg, side, floor, depth in BOWLS:             # a cone pit cut out of whatever ground is there
        cx, cy = blender_xy(r, deg)
        h = min(h, -depth + side * max(math.hypot(x - cx, y - cy) - floor, 0.0))
    for r, deg in SHAFT_AT:
        cx, cy = blender_xy(r, deg)
        h *= _smooth((math.hypot(x - cx, y - cy) - PAD_R) / PAD_BLEND)
    h = min(h, RIM_SLOPE * max(RIM_FLAT - math.hypot(x, y), 0.0))
    return h


def layout():
    """What the map builder and the docs need, in Unreal units (cm, world angles)."""
    def ue(r, deg, z=0.0):
        return [round(r * 100 * math.cos(math.radians(deg)), 1), round(r * 100 * math.sin(math.radians(deg)), 1),
                round(z * 100, 1)]
    return {
        "peaks": {n: ue(r, deg, top) for n, r, deg, top, _s, _f in PEAKS},
        "bowls": [ue(r, deg, -depth) for r, deg, _side, _fl, depth in BOWLS],
        "lifts": [ue(r, deg) for r, deg in SHAFT_AT],
        "bands_surface_cm": [round(b * 100) for b in BANDS],
        "rim_flat_cm": RIM_FLAT * 100,
    }


def height_ue(x_cm, y_cm):
    """Surface height in cm above the floor at an Unreal position relative to the arena centre."""
    bx, by = blender_xy(math.hypot(x_cm, y_cm) / 100.0, math.degrees(math.atan2(y_cm, x_cm)))
    return height(bx, by) * 100.0


if bpy:
    import bmesh
    from mathutils import Vector
    from kit_lib import Mesh, Asset, add_ring, bridge
    from storm import circle, hull, fan
    import olympus as O
    import olympus_pits as P

    K = "/Game/BallMania/Art/Stylised/Kit/"
    SLOTS = ["Marble", "MarbleDark", "Gold", "Rock", "Pool", "Band1", "Band1Lite", "Band2", "Band2Lite", "Band3",
             "Band3Lite", "BandTop", "Sun"]

    def _slot_for(z, flat):
        """Material for a face whose centre is at height z."""
        if z < -BOWLS[0][4] + 0.04:
            return "Pool"
        for k in range(len(BANDS) - 1, -1, -1):
            if z >= BANDS[k]:
                if z < BANDS[k] + LINE:
                    return "Gold"
                if k == len(BANDS) - 1:
                    return "Sun" if flat else "BandTop"
                stripe = int(math.floor((z - BANDS[k]) / STRIPE + 1e-6))
                return "Band%d%s" % (k + 1, "Lite" if stripe % 2 else "")
        stripe = int(math.floor(z / STRIPE + 1e-6))
        return "MarbleDark" if stripe % 2 else "Marble"

    def _surface(bm):
        n = int(math.ceil((FLOOR_R + 1.0) / GRID))
        rows = [[bm.verts.new((i * GRID, j * GRID, height(i * GRID, j * GRID))) for i in range(-n, n + 1)]
                for j in range(-n, n + 1)]
        for j in range(2 * n):
            for i in range(2 * n):
                a, b, c, d = rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]
                # split along the diagonal whose ends are closer in height: facets follow the slope
                if abs(a.co.z - c.co.z) <= abs(b.co.z - d.co.z):
                    bm.faces.new((a, b, c))
                    bm.faces.new((a, c, d))
                else:
                    bm.faces.new((a, b, d))
                    bm.faces.new((b, c, d))
        # clip to the 72-sided floor edge
        sides = 72
        for k in range(sides):
            a = 2 * math.pi * (k + 0.5) / sides
            nrm = Vector((math.cos(a), math.sin(a), 0.0))
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=nrm * (FLOOR_R * math.cos(math.pi / sides)), plane_no=nrm,
                                   clear_outer=True, dist=1e-5)
        # cut along every contour that changes colour
        levels = set()
        z = math.floor(UNDER)
        while z < PEAKS[0][3] + 0.01:
            levels.add(round(z, 4))
            z += STRIPE
        for b in BANDS:
            levels.update((round(b, 4), round(b + LINE, 4)))
        levels.add(round(-BOWLS[0][4] + 0.04, 4))
        for z in sorted(levels):
            if abs(z) < 1e-6:
                continue                                  # the floor itself: nothing to cut
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), dist=1e-5)

    def build_peaks():
        m = Mesh("SM_Olympus_Peaks", SLOTS, seed=31)
        bm = m.bm
        _surface(bm)
        bm.normal_update()
        for f in bm.faces:
            if f.normal.z < 0:
                f.normal_flip()
        bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median()
            f.material_index = SLOTS.index(_slot_for(c.z, f.normal.z > 0.999))
        # close it into a solid (the lift shafts are cut with a boolean): skirt down from the edge, flat underside
        edge = [e for e in bm.edges if len(e.link_faces) == 1]
        out = bmesh.ops.extrude_edge_only(bm, edges=edge)
        low = [g for g in out["geom"] if isinstance(g, bmesh.types.BMVert)]
        for v in low:
            v.co.z = UNDER
        bottom = [g for g in out["geom"] if isinstance(g, bmesh.types.BMEdge)
                  and all(abs(v.co.z - UNDER) < 1e-6 for v in g.verts)]
        bmesh.ops.triangle_fill(bm, edges=bottom, use_beauty=True)
        for f in bm.faces:
            if all(v.co.z <= UNDER + 1e-6 for v in f.verts) or any(abs(v.co.z - UNDER) < 1e-6 for v in f.verts):
                f.material_index = SLOTS.index("Marble")
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        ob = m.finish(recalc=True)
        shafts = [blender_xy(r, a) for r, a in SHAFT_AT]
        P.boolean_cut(ob, [P.cutter("Cut_%d" % i, x, y, SHAFT_R + SHAFT_GAP) for i, (x, y) in enumerate(shafts)])

        # everything else: shaft liners, the floor's gold line, the parapet and the rock (as SM_Olympus_Base)
        x = Mesh("SM_Olympus_Peaks_Extra", SLOTS, seed=31)
        rnd = x.rnd
        for cx, cy in shafts:
            c = (cx, cy)
            edge_r = add_ring(x, P.ring_at(c, SHAFT_R + SHAFT_GAP, 0.0))
            lip = add_ring(x, P.ring_at(c, SHAFT_R, 0.0))
            bridge(x, lip, edge_r, "Gold")
            lip_in = add_ring(x, P.ring_at(c, SHAFT_R, -0.18))
            bridge(x, lip_in, lip, "Gold")
            bot = add_ring(x, P.ring_at(c, SHAFT_R, -SHAFT_DEPTH))
            bridge(x, bot, lip_in, "MarbleDark")
            pad0 = add_ring(x, P.ring_at(c, SHAFT_R + 0.35, 0.012))   # gold collar on the floor round the shaft
            pad1 = add_ring(x, P.ring_at(c, SHAFT_R + 0.6, 0.012))
            bridge(x, pad0, pad1, "Gold")
        g0 = add_ring(x, circle(24.6, 0.012, 72))
        g1 = add_ring(x, circle(24.9, 0.012, 72))
        bridge(x, g0, g1, "Gold")
        liner = x.finish(recalc=False)
        P.fix_inward(liner, [(cx, cy, SHAFT_R) for cx, cy in shafts])
        import bmesh as B
        bm2 = B.new()
        bm2.from_mesh(liner.data)
        bm2.normal_update()
        for f in bm2.faces:                                 # the flat gold lines face up
            if abs(f.normal.z) > 0.9 and f.normal.z < 0:
                f.normal_flip()
        bm2.to_mesh(liner.data)
        bm2.free()

        r = Mesh("SM_Olympus_Peaks_Rim", SLOTS, seed=31)
        rnd = r.rnd
        blocks = 36
        for i in range(blocks):
            a0 = 2 * math.pi * (i + 0.04) / blocks
            a1 = 2 * math.pi * (i + 0.96) / blocks
            tall = i % 3 == 0
            h = 0.95 if tall else 0.5 + rnd.uniform(-0.04, 0.04)
            hull(r, O.polar_box(FLOOR_R + 0.02, RIM_OUT + (0.15 if tall else 0.0), a0, a1, -1.1, h),
                 "MarbleDark" if tall else "Marble")
            if tall:
                hull(r, O.polar_box(FLOOR_R - 0.03, RIM_OUT + 0.22, a0 - 0.004, a1 + 0.004, h, h + 0.14), "Gold")
        rock = [(RIM_OUT - 0.5, -1.0, 0.5, 0.15), (25.6, -4.0, 1.3, 0.8), (20.0, -9.5, 1.8, 1.2),
                (12.5, -15.5, 1.6, 1.2), (5.5, -21.0, 1.2, 1.2)]
        prev = None
        for k, (rr, z, jit, zj) in enumerate(rock):
            ring = add_ring(r, circle(rr, z, 22, rot=k * 6.0, rnd=rnd, jitter=jit, zjitter=zj))
            if prev is not None:
                bridge(r, prev, ring, "Rock")
            prev = ring
        fan(r, prev, (0.8, -0.5, -26.0), "Rock", up=False)
        rim = r.finish()

        bpy.ops.object.select_all(action="DESELECT")
        for o in (liner, rim, ob):
            o.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.join()
        for p in ob.data.polygons:
            p.use_smooth = False
        return [ob]

    BAND = {"Band1": K + "MI_Kit_OlympusBand1", "Band1Lite": K + "MI_Kit_OlympusBand1Lite",
            "Band2": K + "MI_Kit_OlympusBand2", "Band2Lite": K + "MI_Kit_OlympusBand2Lite",
            "Band3": K + "MI_Kit_OlympusBand3", "Band3Lite": K + "MI_Kit_OlympusBand3Lite"}
    ASSETS = [
        Asset("SM_Olympus_Peaks", build_peaks,
              dict(O.STONE, Pool=O.POOL, Rock=O.ROCK, BandTop=O.GOLD, Sun=O.SUN, **BAND)),
    ]
    NO_COLLISION = []
    COMPLEX = ["SM_Olympus_Peaks"]
    # (linear colour, variation, glow strength, roughness): pastel steps from sky blue up to the gold cap
    EXTRA_COLOURS = {
        "OlympusBand1": ((0.42, 0.64, 0.95), 0.06, 0.06, 0.8),
        "OlympusBand1Lite": ((0.56, 0.74, 0.97), 0.06, 0.06, 0.8),
        "OlympusBand2": ((0.6, 0.48, 0.93), 0.06, 0.06, 0.8),
        "OlympusBand2Lite": ((0.72, 0.62, 0.96), 0.06, 0.06, 0.8),
        "OlympusBand3": ((0.95, 0.47, 0.62), 0.06, 0.06, 0.8),
        "OlympusBand3Lite": ((0.98, 0.63, 0.74), 0.06, 0.06, 0.8),
    }
