"""Offline checks of the Hey Presto set: layout sums, floor surface, faces that share a plane, props in the way.
    blender --background --python Tools/blender/check_presto.py     (a few seconds, changes nothing)"""
import sys, os, math, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets"), os.path.dirname(HERE)]
import bpy
from mathutils import Vector, Matrix
import kit_lib as K, presto_stage as A, presto_house as H, props_gear as G, hey_presto_set as S
L, bad = A.LAY, []
def say(ok, text):
    print(("ok    " if ok else "FAIL  ") + text)
    ok or bad.append(text)
def seg(p, a, b):
    a, b, p = Vector(a), Vector(b), Vector(p); d = b - a
    return (p - a - d * max(0, min(1, (p - a).dot(d) / d.length_squared))).length
def edge(p, poly, closed=True): return min(seg(p, a, b) for a, b in zip(poly, poly[1:] + (poly[:1] if closed else [])))
front, traps, R = L["stage"]["front_edge"], L["trapdoors"]["centres"], L["trapdoors"]["corner"]
for mode in ("normal", "wings"):
    area = L["playing_area"][mode]["outline"]
    for kind, water, wall in (("spawns", 180, 60), ("respawns", 150, 60)):
        pts = L[kind]
        say(len(pts) == 12 and all(A.inside(p, area) for p in pts), f"{mode}: 12 {kind} inside")
        w = min(min(edge(p, front, False), min(math.dist(p, t) - R for t in traps)) for p in pts)
        say(w >= water, f"{mode}: {kind} nearest water {w:.0f} cm")
        say(min(math.dist(a, b) for a, b in itertools.combinations(pts, 2)) >= 100, f"{kind} closest pair {min(math.dist(a, b) for a, b in itertools.combinations(pts, 2)):.0f} cm")
        say(min(edge(p, area) for p in pts) >= wall, f"{mode}: {kind} nearest edge {min(edge(p, area) for p in pts):.0f} cm")
    for i, q in enumerate(L["spotlights"]["loops"]):
        line = [(q["cx"] + q["rx"] * math.cos(a), q["cy"] + q["ry"] * math.sin(a)) for a in (math.tau * k / 180 for k in range(180))]
        length = sum(math.dist(a, b) for a, b in zip(line, line[1:] + line[:1]))
        d = L["spotlights"]["disc_radius"]
        t, f, e = min(min(math.dist(p, c) for c in traps) - R for p in line), min(edge(p, front, False) for p in line), min(edge(p, area) for p in line)
        say(abs(length - q["length"]) < 12 and t >= d and e >= d, f"{mode}: loop {i} length {length:.0f}, to trapdoor {t:.0f}, to the pit {f:.0f}, to an edge {e:.0f}")
    # invisible walls plus the pit rail must close the area
    use = [w for w in L["walls"]["lines"] if w["tag"] in ("", "NoExtensionWall" if mode == "normal" else "ExtensionWall")]
    gaps = []
    for w in use:
        for p in (w["from"], w["to"]):
            if not (w['name'].startswith('PitCorner') and abs(p[0]) == 1440) and min(seg(p, o["from"], o["to"]) for o in use if o is not w) > 1: gaps.append((w["name"], p))
    say(not gaps, f"{mode}: walls join {gaps}")
BUILD = {a.name: a for m in (A, H, G) for a in m.ASSETS}
data = {}
for a in A.ASSETS + H.ASSETS + [BUILD[S.CRATE]]:
    me = data[a.name] = a.build()[0].data
    # two different-colour faces in the same or nearly the same plane that overlap would flicker
    P = [(p.normal.copy(), p.center.copy(), [me.vertices[i].co.copy() for i in p.vertices], p.material_index) for p in me.polygons]
    if os.environ.get('SHOW'): [print('    sliver', a.name, tuple(round(x, 3) for x in p.center), p.area) for p in me.polygons if p.area < 1e-6]
    small = sum(1 for p in me.polygons if p.area < 1e-6)
    hits = 0
    if len(P) < 1500 or a.name.endswith("Floor"):
        cells = {}
        for i, (n, c, v, s) in enumerate(P):
            if a.name.endswith("Floor") and abs(n.z) < .9: continue
            cells.setdefault((round(n.x, 1), round(n.y, 1), round(n.z, 1), round(n.dot(c), 2)), []).append(i)
        for group in cells.values():
            for i, j in itertools.combinations(group, 2):
                n, c, v, s = P[i]; m, d, w, t = P[j]
                if n.dot(m) < .999 or abs(n.dot(d - c)) > .004: continue
                u = n.orthogonal(); q = n.cross(u); f = lambda x: (x.dot(u), x.dot(q))
                if A.inside(f(d), [f(x) for x in v]) or A.inside(f(c), [f(x) for x in w]): hits += 1; os.environ.get('SHOW') and hits < 9 and print('   ', a.name, me.materials[s].name, me.materials[t].name, tuple(round(x, 3) for x in c), tuple(round(x, 3) for x in d), tuple(round(x, 2) for x in n))
    if hits or small: say(False, f"{a.name}: {hits} overlapping coplanar faces, {small} slivers")
print("coplanar check done on", len(data), "meshes")
f = data["SM_Presto_Floor"]
up = sum(p.area for p in f.polygons if p.normal.z > .99 and abs(p.center.z) < 1e-5)
want = abs(A.area(A.OUTLINE)) - 2 * abs(A.area(A.octagon((0, 0), A.TRAP_R)))
say(abs(up - want) < .05, f"floor top {up:.2f} m2, wanted {want:.2f}: no gaps and no doubled faces")
SKIP = ("Floor", "LampGlow", "PitWater", "TrapWater", "Shell", "Pit")
for wings in (False, True):
    area = [(x / 100, y / 100) for x, y in L["playing_area"]["wings" if wings else "normal"]["outline"]]
    inn = A.offset(area, -.02)
    out = {}
    for p in S.placements(L, wings):
        n = p["mesh"].replace("SM_Presto_", "")
        if n in SKIP or wings and p["tag"] == "NoExtension": continue
        k = p["scale"] if isinstance(p["scale"], (tuple, list)) else (p["scale"],) * 3
        M = Matrix.Translation((p["x"] / 100, -p["y"] / 100, p["z"] / 100)) @ Matrix.Rotation(-math.radians(p["yaw"]), 4, "Z") @ Matrix.Diagonal((*k, 1))
        for v in data[p["mesh"]].vertices:
            q = M @ v.co
            if -.01 < q.z < L["clear_height"]["swag_hem_z"] / 100 - .02 and A.inside((q.x, -q.y), inn):
                out[n] = max(out.get(n, 0), round(min(seg((q.x, -q.y), a, b) for a, b in zip(area, area[1:] + area[:1])), 2))
    say(not out, f"wings {wings}: nothing stands in the playing area {out}")
print("FAILED" if bad else "ALL CHECKS PASS", len(bad))
