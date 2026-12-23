"""Lightning Rod's living storm cloud (22 December 2026): overlapping round puffs in one closed mass, about 48 m in radius.

SM_Storm_Cloud: origin at its centre (place 36 m over the floor). No collision. Smooth normals on purpose: the material
M_LR_StormCloud (Tools/lightning_rod_storm.py) turns them into flat cel bands. Faces hidden inside other puffs are dropped.
"""
import math
from kit_lib import *

MAT = "/Game/BallMania/Minigames/LightningRod/M_LR_StormCloud"


def build_cloud():
    m = Mesh("SM_Storm_Cloud", ["Cloud"], seed=41)
    rnd, puffs = m.rnd, []

    def edge(a):                       # the outline is lobed, not a circle
        return 40.0 + 4.5 * math.sin(3 * a + 0.6) + 3.0 * math.sin(5 * a + 2.1)

    def add(x, y, z, r, flat, detail):
        puffs.append((Vector((x, y, z)), Vector((r, r * rnd.uniform(0.9, 1.1), r * flat)), detail))
    for i in range(34):                # the mass: evenly spread by the golden angle, taller towards the middle
        a, k = i * 2.39996, math.sqrt((i + 0.5) / 34)
        d = k * edge(a)
        add(d * math.cos(a), d * math.sin(a), 3.5 * (1 - k) + rnd.uniform(-0.8, 0.8), rnd.uniform(8.0, 10.5) * (1.1 - 0.25 * k), 0.62, 3)
    for i in range(30):                # smaller puffs hanging under it and round the rim
        a, k = i * 2.39996 + 1.1, math.sqrt((i + 0.5) / 30)
        d = k * (edge(a) + 5.0)
        add(d * math.cos(a), d * math.sin(a), -2.6 + 2.6 * k + rnd.uniform(-0.7, 0.7), rnd.uniform(3.6, 5.6), 0.8, 2)
    for i, (c, s, detail) in enumerate(puffs):
        out = bmesh.ops.create_icosphere(m.bm, subdivisions=detail, radius=1.0)["verts"]
        for v in out:
            v.co = Vector((v.co.x * s.x, v.co.y * s.y, v.co.z * s.z)) + c

        def hidden(p):
            return any(j != i and sum(((p[k] - o[k]) / t[k]) ** 2 for k in range(3)) < 0.8 for j, (o, t, _) in enumerate(puffs))
        inside = {v for v in out if hidden(v.co)}
        bmesh.ops.delete(m.bm, geom=[f for f in {f for v in out for f in v.link_faces} if all(v in inside for v in f.verts)], context="FACES")
    ob = m.finish(recalc=False)
    for p in ob.data.polygons:
        p.use_smooth = True
    print("SM_Storm_Cloud faces", len(ob.data.polygons), "z", min(v.co.z for v in ob.data.vertices), max(v.co.z for v in ob.data.vertices))
    return [ob]


ASSETS = [Asset("SM_Storm_Cloud", build_cloud, {"Cloud": MAT})]
NO_COLLISION = ["SM_Storm_Cloud"]
