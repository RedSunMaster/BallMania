"""The graveyard: Zombie Tag's arena, a fenced plot on a foggy hilltop at night.

  * SM_Grave_Ground       hilltop, flat out to 46 m with sides falling away. Origin at the centre of the top.
  * SM_Grave_Fence        4 m of spiked iron railing on a stone kerb, along Y. Origin at the middle, ground level.
  * SM_Grave_Pillar       stone fence pillar with a pointed cap. Origin at its foot.
  * SM_Grave_Gate         4 m gateway along Y: two tall pillars, shut iron gates, an arch with a lamp.
  * SM_Grave_Stone_Round  round-topped headstone.           All five stones: origin at the foot, wide along Y,
  * SM_Grave_Stone_Cross  stone cross.                      one box of collision, so a ball slides round them.
  * SM_Grave_Stone_Slab   leaning headstone with a broken corner.
  * SM_Grave_Stone_Tomb   chest tomb, 2.4 m long and 1 m high.
  * SM_Grave_Stone_Obelisk  2.6 m obelisk.
  * SM_Grave_Lantern      3 m iron lamp post, the lamp hanging out along +Y. Origin at its foot.
  * SM_Grave_Tree         bare dead tree, about 7 m. Scenery, no collision.
  * SM_Grave_Mound        fresh grave: a heap of earth where a zombie climbs out. Scenery, no collision.

The stones are the only obstacles in Zombie Tag and the game mode places them, so keep their footprints simple.
"""
import math
from kit_lib import *
from dock import loft, beam

K = "/Game/BallMania/Art/Stylised/Kit/"
GRASS, GRASS_DARK, DIRT = K + "MI_Kit_GraveGrass", K + "MI_Kit_GraveGrassDark", K + "MI_Kit_GraveDirt"
STONE, STONE_DARK, MOSS = K + "MI_Kit_GraveStone", K + "MI_Kit_GraveStoneDark", K + "MI_Kit_GraveMoss"
IRON, GLOW, BARK = K + "MI_Kit_GraveIron", K + "MI_Kit_GraveGlow", K + "MI_Kit_GraveBark"

# TUNE
TOP_R = 46.0            # flat hilltop radius, m
PLOT = 18.0             # half width of the big plot (the outer fence), m
FENCE_H = 1.9           # railing height, m
WALL_H = 5.0            # collision height of fences and pillars: nothing gets over


def slab(m, profile, thick, slot, lean=0.0, centre=(0.0, 0.0)):
    """Flat stone cut from a (y, z) outline, `thick` along X. `lean` tips it back along +X per metre of height."""
    loops = []
    z0 = min(z for _, z in profile)
    for side in (-1, 1):
        loops.append(add_ring(m, [(centre[0] + side * thick / 2 + (z - z0) * lean, centre[1] + y, z)
                                  for y, z in profile]))
    cap(m, loops[0], slot, up=False)
    bridge(m, loops[0], loops[1], slot)
    cap(m, loops[1], slot)


def limb(m, pts, radii, slot, n=6):
    """Round bar along a bent line, with its own radius at each point."""
    pts = [Vector(p) for p in pts]
    loops = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
        u = d.cross(ref).normalized()
        v = d.cross(u)
        loops.append(add_ring(m, [p + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * radii[i]
                                  for k in range(n)]))
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


def moss(m, spots):
    for x, y, z, s in spots:
        chamfer_box(m, (x, y, z), (s, s * 1.4, s * 0.6), s * 0.2, "Moss", jitter=0.02)


def build_ground():
    m = Mesh("SM_Grave_Ground", ["Grass", "GrassDark", "Dirt"], seed=31)
    n = 36

    def ring(r, z, wobble):
        return add_ring(m, [(r * (1 + m.rnd.uniform(-wobble, wobble)) * math.cos(2 * math.pi * i / n),
                             r * (1 + m.rnd.uniform(-wobble, wobble)) * math.sin(2 * math.pi * i / n), z)
                            for i in range(n)])

    inner, top = ring(PLOT * 1.6, 0.0, 0.0), ring(TOP_R, 0.0, 0.0)
    rim, foot = ring(TOP_R + 5.0, -2.6, 0.04), ring(TOP_R - 4.0, -16.0, 0.08)
    cap(m, inner, "Grass")
    bridge(m, inner, top, "GrassDark")
    bridge(m, top, rim, "GrassDark")
    bridge(m, rim, foot, "Dirt")
    cap(m, foot, "Dirt", up=False)
    # trodden earth paths, a cross through the plot and out of the gate on -X
    for axis in (0, 1):
        along = -PLOT - 9.0 if axis == 0 else -PLOT + 1.5
        end = PLOT - 1.5
        while along < end:
            step = m.rnd.uniform(2.4, 3.4)
            wide, off = m.rnd.uniform(1.9, 2.5), m.rnd.uniform(-0.2, 0.2)
            c = (along + step / 2, off, 0.0) if axis == 0 else (off, along + step / 2, 0.0)
            size = (step + 0.3, wide, 0.06) if axis == 0 else (wide, step + 0.3, 0.06)
            chamfer_box(m, c, size, 0.02, "Dirt")
            along += step
    return [m.finish(), collision_box("SM_Grave_Ground", (2 * TOP_R, 2 * TOP_R, 1.0), (0, 0, -0.5))]


def build_fence():
    m = Mesh("SM_Grave_Fence", ["Stone", "Iron"], seed=5)
    chamfer_box(m, (0, 0, 0.15), (0.5, 4.0, 0.3), 0.05, "Stone")
    bars = 11
    for i in range(bars):
        y = -1.8 + 3.6 * i / (bars - 1)
        h = FENCE_H + (0.14 if i % 2 == 0 else 0.0)
        beam(m, (0, y, 0.28), (0, y, h), 0.035, "Iron", n=4)
        loft(m, 4, [(0.075, h, "Iron"), (0.012, h + 0.24, "Iron")], centre=(0, y), turn=45)
    for z in (0.62, FENCE_H - 0.3):
        chamfer_box(m, (0, 0, z), (0.07, 4.0, 0.09), 0.015, "Iron")
    return [m.finish(), collision_box("SM_Grave_Fence", (0.5, 4.0, WALL_H), (0, 0, WALL_H / 2))]


def pillar(m, y, height):
    chamfer_box(m, (0, y, 0.2), (0.9, 0.9, 0.4), 0.06, "StoneDark")
    chamfer_box(m, (0, y, 0.4 + (height - 0.4) / 2), (0.68, 0.68, height - 0.4), 0.05, "Stone", jitter=0.012)
    chamfer_box(m, (0, y, height + 0.1), (0.94, 0.94, 0.2), 0.05, "StoneDark")
    loft(m, 4, [(0.56, height + 0.2, "Stone"), (0.07, height + 0.62, "Stone")], centre=(0, y), turn=45)


def build_pillar():
    m = Mesh("SM_Grave_Pillar", ["Stone", "StoneDark", "Moss"], seed=7)
    pillar(m, 0.0, 2.1)
    moss(m, [(0.33, -0.2, 0.5, 0.22), (-0.3, 0.26, 2.32, 0.2)])
    return [m.finish(), collision_box("SM_Grave_Pillar", (0.9, 0.9, WALL_H), (0, 0, WALL_H / 2))]


def build_gate():
    m = Mesh("SM_Grave_Gate", ["Stone", "StoneDark", "Iron", "Glow"], seed=11)
    for y in (-1.6, 1.6):
        pillar(m, y, 2.9)
    for side in (-1, 1):                                    # two shut leaves, taller toward the middle
        for i in range(5):
            y = side * (0.14 + 0.25 * i)
            h = 2.5 - 0.16 * i
            beam(m, (0, y, 0.12), (0, y, h), 0.035, "Iron", n=4)
            loft(m, 4, [(0.07, h, "Iron"), (0.012, h + 0.22, "Iron")], centre=(0, y), turn=45)
        for z in (0.35, 1.7):
            chamfer_box(m, (0, side * 0.64, z), (0.07, 1.24, 0.09), 0.015, "Iron")
    arch = [(0, 1.3 * math.cos(math.radians(a)), 3.2 + 0.75 * math.sin(math.radians(a))) for a in range(0, 181, 20)]
    for a, b in zip(arch, arch[1:]):
        beam(m, a, b, 0.06, "Iron", n=5)
    beam(m, (0, 0, 3.95), (0, 0, 3.6), 0.02, "Iron", n=4)   # lamp hanging from the arch
    loft(m, 4, [(0.2, 3.6, "Iron"), (0.05, 3.72, "Iron")], turn=45)
    chamfer_box(m, (0, 0, 3.42), (0.26, 0.26, 0.34), 0.03, "Glow")
    chamfer_box(m, (0, 0, 3.23), (0.32, 0.32, 0.05), 0.015, "Iron")
    return [m.finish(), collision_box("SM_Grave_Gate", (0.9, 4.1, WALL_H), (0, 0, WALL_H / 2))]


def arch_profile(half, spring, rise, base=0.2, seg=6):
    """(y, z) outline of a headstone: straight sides to `spring`, then a round top `rise` higher."""
    pts = [(-half, base)]
    pts += [(-half * math.cos(math.radians(180.0 * i / seg)), spring + rise * math.sin(math.radians(180.0 * i / seg)))
            for i in range(seg + 1)]
    return pts + [(half, base)]


def build_round():
    m = Mesh("SM_Grave_Stone_Round", ["Stone", "StoneDark", "Moss"], seed=41)
    chamfer_box(m, (0, 0, 0.1), (0.62, 1.3, 0.2), 0.04, "StoneDark", jitter=0.01)
    slab(m, arch_profile(0.5, 0.95, 0.5), 0.3, "Stone", lean=0.04)
    slab(m, arch_profile(0.36, 0.9, 0.36, base=0.45), 0.34, "StoneDark", lean=0.04)      # sunk panel, both faces
    moss(m, [(0.2, -0.42, 0.26, 0.24), (-0.16, 0.36, 0.24, 0.2)])
    return [m.finish(), collision_box("SM_Grave_Stone_Round", (0.62, 1.3, 1.5), (0, 0, 0.75))]


def build_cross():
    m = Mesh("SM_Grave_Stone_Cross", ["Stone", "StoneDark", "Moss"], seed=43)
    chamfer_box(m, (0, 0, 0.12), (0.7, 1.2, 0.24), 0.04, "StoneDark", jitter=0.01)
    chamfer_box(m, (0, 0, 0.34), (0.52, 0.8, 0.2), 0.04, "Stone")
    a, lo, hi, top, arm = 0.17, 0.44, 1.22, 1.9, 0.55                                    # half thickness, heights
    profile = [(-a, lo), (-a, hi), (-arm, hi), (-arm, hi + 2 * a), (-a, hi + 2 * a), (-a, top),
               (a, top), (a, hi + 2 * a), (arm, hi + 2 * a), (arm, hi), (a, hi), (a, lo)]
    slab(m, profile, 0.3, "Stone", lean=-0.03)
    moss(m, [(0.18, 0.3, 0.3, 0.22)])
    return [m.finish(), collision_box("SM_Grave_Stone_Cross", (0.7, 1.2, 1.9), (0, 0, 0.95))]


def build_slab():
    m = Mesh("SM_Grave_Stone_Slab", ["Stone", "StoneDark", "Moss"], seed=47)
    chamfer_box(m, (0, 0, 0.09), (0.6, 1.25, 0.18), 0.04, "StoneDark", jitter=0.015)
    slab(m, [(-0.48, 0.18), (-0.5, 1.3), (0.16, 1.34), (0.3, 1.16), (0.5, 1.02), (0.48, 0.18)], 0.28, "Stone", lean=0.13)
    moss(m, [(0.22, 0.4, 0.24, 0.26), (0.2, -0.3, 0.22, 0.18)])
    return [m.finish(), collision_box("SM_Grave_Stone_Slab", (0.7, 1.25, 1.35), (0.08, 0, 0.67))]


def build_tomb():
    m = Mesh("SM_Grave_Stone_Tomb", ["Stone", "StoneDark", "Moss"], seed=53)
    chamfer_box(m, (0, 0, 0.1), (1.3, 2.4, 0.2), 0.05, "StoneDark", jitter=0.012)
    chamfer_box(m, (0, 0, 0.5), (1.0, 2.1, 0.6), 0.05, "Stone", jitter=0.012)
    chamfer_box(m, (0, 0, 0.88), (1.2, 2.3, 0.16), 0.05, "StoneDark")
    chamfer_box(m, (0, 0, 0.98), (0.14, 1.3, 0.06), 0.02, "Stone")                       # cross cut into the lid
    chamfer_box(m, (0, 0.32, 0.98), (0.6, 0.14, 0.06), 0.02, "Stone")
    moss(m, [(0.5, -0.8, 0.26, 0.3), (-0.42, 0.9, 0.98, 0.26), (0.3, 0.9, 0.24, 0.2)])
    return [m.finish(), collision_box("SM_Grave_Stone_Tomb", (1.3, 2.4, 1.0), (0, 0, 0.5))]


def build_obelisk():
    m = Mesh("SM_Grave_Stone_Obelisk", ["Stone", "StoneDark", "Moss"], seed=59)
    chamfer_box(m, (0, 0, 0.15), (1.0, 1.0, 0.3), 0.05, "StoneDark", jitter=0.012)
    chamfer_box(m, (0, 0, 0.42), (0.74, 0.74, 0.24), 0.04, "Stone")
    loft(m, 4, [(0.44, 0.54, "Stone"), (0.3, 2.25, "StoneDark"), (0.03, 2.62, "StoneDark")], turn=45)
    moss(m, [(0.36, 0.2, 0.36, 0.24)])
    return [m.finish(), collision_box("SM_Grave_Stone_Obelisk", (1.0, 1.0, 2.6), (0, 0, 1.3))]


def build_lantern():
    m = Mesh("SM_Grave_Lantern", ["Stone", "Iron", "Glow"], seed=61)
    loft(m, 8, [(0.3, 0.0, "Stone"), (0.24, 0.32, "Stone")])
    limb(m, [(0, 0, 0.3), (0, 0, 2.75), (0, 0.22, 3.05), (0, 0.55, 3.08), (0, 0.72, 2.95)],
         [0.07, 0.055, 0.05, 0.045, 0.04], "Iron", n=5)
    beam(m, (0, 0.72, 2.95), (0, 0.72, 2.72), 0.018, "Iron", n=4)
    loft(m, 4, [(0.21, 2.72, "Iron"), (0.05, 2.86, "Iron")], centre=(0, 0.72), turn=45)
    chamfer_box(m, (0, 0.72, 2.53), (0.27, 0.27, 0.36), 0.03, "Glow")
    chamfer_box(m, (0, 0.72, 2.33), (0.33, 0.33, 0.05), 0.015, "Iron")
    for a in (-1, 1):
        for b in (-1, 1):
            beam(m, (a * 0.145, 0.72 + b * 0.145, 2.34), (a * 0.145, 0.72 + b * 0.145, 2.72), 0.016, "Iron", n=4)
    hull = [(0.26 * math.cos(math.radians(45 * i)), 0.26 * math.sin(math.radians(45 * i)), z)
            for i in range(8) for z in (0.0, 2.2)]
    return [m.finish()] + collision_hulls("SM_Grave_Lantern", [hull])


def build_tree():
    m = Mesh("SM_Grave_Tree", ["Bark"], seed=67)
    r = m.rnd
    trunk = [(0, 0, -0.3), (0.1, 0.05, 1.6), (-0.12, 0.12, 3.1), (0.08, -0.05, 4.4), (0.2, 0.1, 5.6)]
    limb(m, trunk, [0.52, 0.4, 0.31, 0.22, 0.12], "Bark", n=7)
    for k in range(5):                                       # bare boughs, each forking once
        base = Vector(trunk[2 + k % 3]) + Vector((0, 0, r.uniform(-0.4, 0.4)))
        turn = math.radians(72 * k + r.uniform(-20, 20))
        out = Vector((math.cos(turn), math.sin(turn), 0))
        reach = r.uniform(1.6, 2.6)
        elbow = base + out * reach * 0.55 + Vector((0, 0, r.uniform(0.5, 1.0)))
        tip = elbow + out * reach * 0.6 + Vector((0, 0, r.uniform(0.7, 1.5)))
        limb(m, [base, elbow, tip], [0.17, 0.11, 0.035], "Bark", n=5)
        side = Vector((-out.y, out.x, 0)) * r.choice((-1, 1))
        limb(m, [elbow, elbow + side * 0.7 + out * 0.3 + Vector((0, 0, 0.6)),
                 elbow + side * 1.2 + out * 0.5 + Vector((0, 0, 1.4))], [0.08, 0.055, 0.025], "Bark", n=4)
    for k in range(4):                                       # roots
        turn = math.radians(90 * k + 30)
        limb(m, [(0.3 * math.cos(turn), 0.3 * math.sin(turn), 0.5), (0.8 * math.cos(turn), 0.8 * math.sin(turn), 0.05),
                 (1.25 * math.cos(turn), 1.25 * math.sin(turn), -0.2)], [0.2, 0.14, 0.06], "Bark", n=5)
    return [m.finish()]


def build_mound():
    m = Mesh("SM_Grave_Mound", ["Dirt", "DirtDark"], seed=71)

    def ring(rx, ry, z, wobble):
        return add_ring(m, [(rx * (1 + m.rnd.uniform(-wobble, wobble)) * math.cos(2 * math.pi * i / 10),
                             ry * (1 + m.rnd.uniform(-wobble, wobble)) * math.sin(2 * math.pi * i / 10), z)
                            for i in range(10)])

    loops = [ring(0.75, 1.25, 0.0, 0.08), ring(0.55, 1.0, 0.14, 0.1), ring(0.3, 0.7, 0.2, 0.1)]
    cap(m, loops[0], "DirtDark", up=False)
    bridge(m, loops[0], loops[1], "Dirt")
    bridge(m, loops[1], loops[2], "DirtDark")                # the top is dug out: darker, fresher earth
    cap(m, loops[2], "DirtDark")
    for x, y, s in ((0.85, 0.5, 0.2), (-0.8, -0.7, 0.16), (0.6, -1.2, 0.14), (-0.7, 0.9, 0.18)):
        chamfer_box(m, (x, y, s * 0.3), (s, s * 1.2, s * 0.7), s * 0.22, "Dirt", jitter=0.03)
    return [m.finish()]


STONE_SLOTS = {"Stone": STONE, "StoneDark": STONE_DARK, "Moss": MOSS}
ASSETS = [
    Asset("SM_Grave_Ground", build_ground, {"Grass": GRASS, "GrassDark": GRASS_DARK, "Dirt": DIRT}),
    Asset("SM_Grave_Fence", build_fence, {"Stone": STONE_DARK, "Iron": IRON}),
    Asset("SM_Grave_Pillar", build_pillar, STONE_SLOTS),
    Asset("SM_Grave_Gate", build_gate, {"Stone": STONE, "StoneDark": STONE_DARK, "Iron": IRON, "Glow": GLOW}),
    Asset("SM_Grave_Stone_Round", build_round, STONE_SLOTS),
    Asset("SM_Grave_Stone_Cross", build_cross, STONE_SLOTS),
    Asset("SM_Grave_Stone_Slab", build_slab, STONE_SLOTS),
    Asset("SM_Grave_Stone_Tomb", build_tomb, STONE_SLOTS),
    Asset("SM_Grave_Stone_Obelisk", build_obelisk, STONE_SLOTS),
    Asset("SM_Grave_Lantern", build_lantern, {"Stone": STONE_DARK, "Iron": IRON, "Glow": GLOW}),
    Asset("SM_Grave_Tree", build_tree, {"Bark": BARK}),
    Asset("SM_Grave_Mound", build_mound, {"Dirt": DIRT, "DirtDark": K + "MI_Kit_GraveDirtDark"}),
]
