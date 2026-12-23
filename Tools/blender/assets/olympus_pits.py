"""Lightning Rod height rework (22 December 2026): deeper lows and moving lifts for the Olympus arena.

Richard's playtest: one high part and a bottom that hardly goes down, so everyone fought over the dome and then over
the base floor. These pieces add two sunken bowls and two lift shafts to the base ring (docs/minigames/lightning-rod.md,
"Height rework"). They keep the Olympus look (olympus.py) and its materials.

  * SM_Olympus_BasePits    SM_Olympus_Base with four round holes on the diagonals of the base ring: two bowls (rim
                           radius 4.7 m) and two lift shafts (2.5 m). The bowls' cones and the shafts' marble liners are
                           part of this mesh, so the hole positions are fixed: place it like the old base (centre, yaw 5).
  * SM_Olympus_MeanderPits The Greek key band with the cells over the holes left out.
  * SM_Olympus_Lift        A marble drum 4.84 m across and 10 m tall that rises and sinks in a shaft
                           (BP_MovingPlatform). Origin at the centre of its top. The top has its own slot ("Top") so the
                           Blueprint can paint it with the colour of the pay band it is in.
  * SM_Storm_Scorch        A burnt star left on the ground where a bolt lands: 2.6 m across, flat, 1 cm thick, with an
                           ember star in the middle. Origin at the centre of its underside.

FBX flips Y: an Unreal angle t (degrees, world) is Blender angle (BASE_YAW - t) inside a base placed at yaw BASE_YAW.
"""
import math
import bpy
from kit_lib import *
from storm import circle, hull, fan
import olympus as O

K = "/Game/BallMania/Art/Stylised/Kit/"

# TUNE (metres; Unreal world angles in degrees, arena centre at the origin)
BASE_YAW = 5.0          # Tools/lightning_rod_build.py places the base at this yaw
BOWL_AT = ((19.8, 135.0), (19.8, 315.0))
BOWL_RIM, BOWL_FLOOR, BOWL_DEPTH = 4.7, 1.8, 2.2         # 37 degree sides (walkable is under 44.8)
SHAFT_AT = ((19.5, 45.0), (19.5, 225.0))
SHAFT_R, SHAFT_DEPTH = 2.5, 4.4
LIFT_R, LIFT_H = 2.42, 10.0                              # 8 cm clearance: a 25 cm ball can't drop in beside it
SHAFT_GAP = 0.06        # the hole is cut this much wider than its marble liner: at the same radius the two walls z-fight
NSEG = 40


def blender_xy(r, ue_deg):
    a = math.radians(BASE_YAW - ue_deg)
    return r * math.cos(a), r * math.sin(a)


def holes():
    """(x, y, radius) in Blender coordinates, bowls first."""
    return [blender_xy(r, a) + (BOWL_RIM,) for r, a in BOWL_AT] + [blender_xy(r, a) + (SHAFT_R,) for r, a in SHAFT_AT]


def ring_at(c, r, z, n=NSEG):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def cutter(name, x, y, r):
    """A tall cylinder through the whole floating island, so no pocket floor is left inside the rock."""
    m = Mesh(name, ["Rock"])
    top = add_ring(m, ring_at((x, y), r, 1.0, NSEG))
    bot = add_ring(m, ring_at((x, y), r, -30.0, NSEG))
    bridge(m, bot, top, "Rock")
    cap(m, top, "Rock")
    cap(m, bot, "Rock", up=False)
    return m.finish()


def boolean_cut(ob, cutters):
    for c in cutters:
        mod = ob.modifiers.new("cut_" + c.name, "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = c
        mod.use_self = True
        mod.use_hole_tolerant = True
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    return ob


def liners(name, slots):
    """Bowl cones and shaft walls, one mesh with the base's slot list (joined into it afterwards)."""
    m = Mesh(name + "_Liners", slots, seed=71)
    for x, y, r in holes()[:2]:                         # bowls: gold lip, marble cone, dark floor with a pool ring
        lip = add_ring(m, ring_at((x, y), r, 0.0))
        lip_in = add_ring(m, ring_at((x, y), r - 0.25, -0.25 * BOWL_DEPTH / (r - BOWL_FLOOR) * 1.0))
        bridge(m, lip_in, lip, "Gold")
        prev = lip_in
        steps = 4
        for k in range(1, steps + 1):                   # bands of alternating marble so the slope reads
            t = k / steps
            rr = (r - 0.25) + (BOWL_FLOOR - (r - 0.25)) * t
            zz = -0.25 * BOWL_DEPTH / (r - BOWL_FLOOR) + (-BOWL_DEPTH + 0.25 * BOWL_DEPTH / (r - BOWL_FLOOR)) * t
            ring = add_ring(m, ring_at((x, y), rr, zz))
            bridge(m, ring, prev, "MarbleDark" if k % 2 else "Marble")
            prev = ring
        pool = add_ring(m, ring_at((x, y), BOWL_FLOOR - 0.35, -BOWL_DEPTH))
        bridge(m, pool, prev, "Pool")
        fan(m, pool[::-1], (x, y, -BOWL_DEPTH), "MarbleDark", up=True)
    for x, y, r in holes()[2:]:                         # shafts: gold lip, then plain marble walls
        edge = add_ring(m, ring_at((x, y), r + SHAFT_GAP, 0.0))      # covers the gap to the cut wall
        lip = add_ring(m, ring_at((x, y), r, 0.0))
        bridge(m, lip, edge, "Gold")
        lip_in = add_ring(m, ring_at((x, y), r, -0.18))
        bridge(m, lip_in, lip, "Gold")
        bot = add_ring(m, ring_at((x, y), r, -SHAFT_DEPTH))
        bridge(m, bot, lip_in, "MarbleDark")
    ob = m.finish(recalc=False)
    return ob


def fix_inward(ob, centres):
    """Liner faces must face the hole's axis (and up): flip any that face away."""
    import bmesh as B
    bm = B.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        best = min(centres, key=lambda h: (c.x - h[0]) ** 2 + (c.y - h[1]) ** 2)
        to_axis = Vector((best[0] - c.x, best[1] - c.y, 0.0))
        want = to_axis.normalized() if to_axis.length > 1e-4 else Vector((0, 0, 1))
        want = (want + Vector((0, 0, 0.35))).normalized()
        if f.normal.dot(want) < 0:
            f.normal_flip()
    bm.to_mesh(ob.data)
    bm.free()


def build_base_pits():
    objs = O.build_base()                               # visual object + UCX hull(s)
    base = next(o for o in objs if not o.name.startswith("UCX_"))
    for o in objs:
        if o is not base:
            bpy.data.objects.remove(o, do_unlink=True)  # walkable pieces use complex collision in Unreal
    base.name = base.data.name = "SM_Olympus_BasePits"
    boolean_cut(base, [cutter("Cut_%d" % i, x, y, r + (SHAFT_GAP if i >= len(BOWL_AT) else 0.0))
                       for i, (x, y, r) in enumerate(holes())])
    slots = [s.name for s in base.data.materials]
    lin = liners("SM_Olympus_BasePits", slots)
    fix_inward(lin, holes())
    for p in lin.data.polygons:
        p.use_smooth = False
    # join the liners into the base
    bpy.ops.object.select_all(action="DESELECT")
    lin.select_set(True)
    base.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    for p in base.data.polygons:
        p.use_smooth = False
    return [base]


def build_meander_pits():
    """Greek key band without the cells that would hang over a hole."""
    objs = O.build_meander()
    ob = objs[0]
    ob.name = ob.data.name = "SM_Olympus_MeanderPits"
    import bmesh as B
    bm = B.new()
    bm.from_mesh(ob.data)
    hs = holes()
    dead = []
    for f in bm.faces:
        c = f.calc_center_median()
        if any((c.x - x) ** 2 + (c.y - y) ** 2 < (r + 0.35) ** 2 for x, y, r in hs):
            dead.append(f)
    B.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return [ob]


def build_lift():
    """Marble drum, top at z 0. Fluted side panels in two marbles with a gold band under the lip."""
    m = Mesh("SM_Olympus_Lift", ["Top", "Marble", "MarbleDark", "Gold"], seed=72)
    n = NSEG
    top = add_ring(m, circle(LIFT_R - 0.12, 0.0, n))
    lip = add_ring(m, circle(LIFT_R, -0.08, n))
    fan(m, top, (0, 0, 0.0), "Top")
    bridge(m, top, lip, "Gold")
    band = add_ring(m, circle(LIFT_R, -0.4, n))
    bridge(m, lip, band, "Gold")
    prev = band
    for k, z in enumerate((-1.6, -3.0, -4.4, -5.8, -7.2, -LIFT_H)):
        ring = add_ring(m, circle(LIFT_R, z, n))
        for i in range(n):
            j = (i + 1) % n
            m.face((prev[i], prev[j], ring[j], ring[i]), "MarbleDark" if (i // 2 + k) % 2 else "Marble")
        prev = ring
    fan(m, prev, (0, 0, -LIFT_H), "MarbleDark", up=False)
    return [m.finish()]


def build_scorch():
    m = Mesh("SM_Storm_Scorch", ["Scorch", "Ember"], seed=73)
    rnd = m.rnd

    def star(r_out, r_in, z, spikes, slot):
        pts = []
        for i in range(spikes * 2):
            a = math.pi * i / spikes + rnd.uniform(-0.08, 0.08)
            r = (r_out * rnd.uniform(0.75, 1.1)) if i % 2 == 0 else r_in * rnd.uniform(0.85, 1.1)
            pts.append((r * math.cos(a), r * math.sin(a), z))
        ring = add_ring(m, pts)
        fan(m, ring, (0, 0, z), slot)

    star(1.3, 0.62, 0.01, 11, "Scorch")
    star(0.55, 0.22, 0.016, 7, "Ember")
    return [m.finish(recalc=False)]


ASSETS = [
    Asset("SM_Olympus_BasePits", build_base_pits, dict(O.STONE, Pool=O.POOL, Rock=O.ROCK)),
    Asset("SM_Olympus_MeanderPits", build_meander_pits, {"MarbleDark": O.MARBLE_DARK}),
    Asset("SM_Olympus_Lift", build_lift, {"Top": O.MARBLE, "Marble": O.MARBLE, "MarbleDark": O.MARBLE_DARK,
                                          "Gold": O.GOLD}),
    Asset("SM_Storm_Scorch", build_scorch, {"Scorch": K + "MI_Kit_StormScorch", "Ember": O.EMBER}),
]
NO_COLLISION = ["SM_Olympus_MeanderPits", "SM_Storm_Scorch"]
EXTRA_COLOURS = {"StormScorch": ((0.035, 0.03, 0.045), 0.08, 0.0, 1.0)}
