"""Hot Bomb's bomb: it sits on top of whoever is "it".

  * SM_Bomb        faceted iron bomb, 46 cm across, with a brass cap and a curled fuse. Origin at its CENTRE.
  * SM_Bomb_Spark  the burning end of the fuse: a spiky star. Origin at its centre.
"""
import math
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
FUSE_TIP = (0.17, 0.0, 0.43)        # m from the bomb's centre; BP_HotCookie_Ball puts the spark here


def tube(m, pts, radius, slot, n=6):
    loops = []
    for i, p in enumerate(pts):
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        loops.append(add_ring(m, [Vector(p) + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * radius
                                  for k in range(n)]))
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)


def build_bomb():
    m = Mesh("SM_Bomb", ["Body", "Cap", "Fuse"], seed=3)
    out = bmesh.ops.create_icosphere(m.bm, subdivisions=2, radius=0.23)
    for f in {f for v in out["verts"] for f in v.link_faces}:
        f.material_index = 0
    tube(m, [(0, 0, 0.19), (0, 0, 0.29)], 0.085, "Cap", n=8)
    tube(m, [(0, 0, 0.28), (0.0, 0.0, 0.35), (0.04, 0, 0.41), (0.10, 0, 0.44), FUSE_TIP], 0.028, "Fuse")
    return [m.finish()]


def build_spark():
    m = Mesh("SM_Bomb_Spark", ["Core", "Flame"], seed=4)
    dirs = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if abs(x) + abs(y) + abs(z) in (1, 3)]
    for i, d in enumerate(dirs):
        d = Vector(d).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        length = m.rnd.uniform(0.09, 0.17)
        base = add_ring(m, [(u * math.cos(k * 2.094) + v * math.sin(k * 2.094)) * 0.035 for k in range(3)])
        tip = m.bm.verts.new(d * length)
        for k in range(3):
            m.face((base[k], base[(k + 1) % 3], tip), "Core" if i % 3 == 0 else "Flame")
        m.face(base[::-1], "Flame")
    return [m.finish()]


ASSETS = [
    Asset("SM_Bomb", build_bomb, {"Body": K + "MI_Kit_BombIron", "Cap": K + "MI_Kit_Brass", "Fuse": K + "MI_Kit_Rope"}),
    Asset("SM_Bomb_Spark", build_spark, {"Core": K + "M_Kit_SparkCore", "Flame": K + "M_Kit_SparkFlame"}),
]


def build_puff():
    """A lumpy low-poly ball, 1 m across: the explosion's fire and smoke."""
    m = Mesh("SM_Blast_Puff", ["Puff"], seed=7)
    out = bmesh.ops.create_icosphere(m.bm, subdivisions=2, radius=0.5)
    for v in out["verts"]:
        v.co *= m.rnd.uniform(0.75, 1.2)
    return [m.finish()]


def build_shard():
    """A splinter of the casing."""
    m = Mesh("SM_Blast_Shard", ["Shard"], seed=8)
    v = [m.bm.verts.new(p) for p in ((0.16, 0, 0), (-0.08, 0.09, 0), (-0.09, -0.07, 0.01), (-0.02, 0.0, 0.08))]
    for f in ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)):
        m.face([v[i] for i in f], "Shard")
    return [m.finish()]


def build_ring():
    """A flat shock ring, 1 m across."""
    m = Mesh("SM_Blast_Ring", ["Ring"], seed=9)
    n = 14
    loops = [add_ring(m, [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)])
             for r, z in ((0.5, 0.0), (0.42, 0.05), (0.34, 0.0), (0.42, -0.05))]
    for i in range(4):
        bridge(m, loops[i], loops[(i + 1) % 4], "Ring")
    return [m.finish()]


ASSETS += [
    Asset("SM_Blast_Puff", build_puff, {"Puff": K + "M_Kit_SparkFlame"}),
    Asset("SM_Blast_Shard", build_shard, {"Shard": K + "MI_Kit_BombIron"}),
    Asset("SM_Blast_Ring", build_ring, {"Ring": K + "M_Kit_SparkCore"}),
]
