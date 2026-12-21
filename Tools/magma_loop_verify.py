"""Run export() on the saved map in Unreal. Run this file in background Blender for the visual-mesh audit."""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import magma_loop_layout as L

OUT = Path(__file__).resolve().parents[1] / "Saved" / "CraterReview"


def export():
    import magma_build as B
    import magma_loop_build as C
    import unreal as u

    C.validate()
    data, meshes, eyes = [], {}, {}

    def pos(v):
        return (v.x / 100, -v.y / 100, v.z / 100)

    def blocked(look, eye):
        return (
            u.SystemLibrary.line_trace_single(
                C.world(),
                u.Vector(*L.to_ue(*look)),
                u.Vector(*L.to_ue(*eye)),
                u.TraceTypeQuery.TRACE_TYPE_QUERY2,
                False,
                [],
                u.DrawDebugTrace.NONE,
                True,
            )
            is not None
        )

    assert not C.collision_report()["wrong"]
    assert (
        C.world().get_world_settings().get_editor_property("default_game_mode")
        == u.load_asset(B.GAME_MODE).generated_class()
    )
    for a in B._actors.get_all_level_actors():
        if not str(a.get_folder_path()).startswith("Board/"):
            continue
        c = a.get_component_by_class(u.StaticMeshComponent)
        p = pos(a.get_actor_location())
        if a.get_class().get_name() == "BP_BoardSpace_C":
            i = a.get_editor_property("Index")
            x, y, z, dx, dy = L.SIGHT[i]
            assert math.dist(p, (x, y, z)) < 0.03
            look = (x, y, p[2] + (0.76 if i else 0.54) + 0.8)

            e = (x + dx * 10.7, y + dy * 10.7, look[2] + 7.49)
            high = blocked(look, e)
            if high:
                e = (x + dx * 3.21, y + dy * 3.21, look[2] + 12.84)
            eyes[i] = e, look, high, blocked(look, e)
        if not c or not c.static_mesh:
            continue
        m = c.static_mesh
        name = m.get_name()
        if name not in meshes:
            verts, faces = [], []
            for k in range(m.get_num_sections(0)):
                v, f, *_ = u.ProceduralMeshLibrary.get_section_from_static_mesh(m, 0, k)
                idx = len(verts)
                verts.extend(map(pos, v))
                faces.extend([(idx + i, idx + j, idx + h) for i, j, h in zip(*[iter(f)] * 3)])
            assert faces and verts, name
            meshes[name] = verts, faces
        t = a.get_actor_scale3d()
        p = pos(a.get_actor_location())
        if name.endswith("Loop_Terrain"):
            B._terrain = c
        data.append((a.get_actor_label(), name, p, (-a.get_actor_rotation().yaw, -a.get_actor_rotation().pitch), (t.x, t.y, t.z)))
    gaps = [
        (round((p[2] - B.terrain_z(*p[:2])) * 100, 3), label)
        for label, name, p, _, _ in data
        if label.startswith("Space_")
        or name.startswith("SM_Magma_")
        and not any(k in name for k in ("Bridge", "Stairs", "Tunnel"))
    ]
    OUT.mkdir(exist_ok=True)
    (OUT / "scene.json").write_text(json.dumps([meshes, data, eyes]))
    assert len(eyes) == 90
    return (
        len(data),
        max(gaps),
        min(gaps),
        [i for i, v in eyes.items() if v[2]],
        [i for i, v in eyes.items() if v[3]],
    )


def audit():
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree

    meshes, data, eyes = json.loads((OUT / "scene.json").read_text())
    def transform(rotation,scale):
        yaw,pitch=rotation if isinstance(rotation,list) else (rotation,0)
        return (Matrix.Rotation(math.radians(yaw),3,"Z") @ Matrix.Rotation(math.radians(pitch),3,"Y")
                @ Matrix.Diagonal(Vector(scale)))

    groups = {}
    for label, name, p, yaw, scale in data:
        if name.startswith(("Matinee", "SM_Board_")):
            continue
        group = (
            "terrain"
            if label == "Terrain"
            else "water"
            if label in ("Sea", "Foam", "Lava")
            else ("deck" if any(k in label for k in ("Bridge", "Stairs", "Slides", "Backing")) else "props")
        )
        v, f, labels = groups.setdefault(group, ([], [], []))
        verts, faces = meshes[name]
        rot = transform(yaw,scale)
        offset = len(v)
        v.extend(Vector(p) + rot @ Vector(x) for x in verts)
        f.extend((a + offset, b + offset, c + offset) for a, b, c in faces)
        labels.extend([label] * len(faces))
    trees = {k: BVHTree.FromPolygons(v, f, all_triangles=True) for k, (v, f, _) in groups.items()}

    def ray(group, p, d, length=200):
        point, _, i, dist = trees[group].ray_cast(Vector(p), Vector(d), length)
        return (dist, groups[group][2][i], point.z) if point is not None else (999, "", None)

    def visible(a, b):
        d = Vector(b) - Vector(a)
        return min(ray(g, a, d, d.length) for g in trees)

    # Test the low vertices of each imported prop against the actual surface.
    feet, piers = [], []
    for label, name, p, yaw, scale in data:
        if label.startswith("Pier_"):
            top = p[2] + scale[2] / 2
            roof = ray("deck", (*p[:2], top + 1), (0, 0, -1))[2]
            bottom = p[2] - scale[2] / 2
            assert ray("terrain", (*p[:2], 60), (0, 0, -1))[2] >= bottom
            # The underside is 38 cm away measured normal to the incline.
            assert roof > top and ray("deck",(*p[:2],bottom),(0,0,1))[2] <= top+.01
            piers.append((round(roof - top, 3), label))
        if (not name.startswith("SM_Magma_") and not label.startswith(("Zone_","SM_MagmaLoop_","Fern_","Shrub_","Grass_"))) or any(k in name for k in ("Bridge", "Stairs", "Arch")):
            continue
        rot = transform(yaw,scale)
        vs = [Vector(p) + rot @ Vector(x) for x in meshes[name][0]]
        low = min(v.z for v in vs)
        gap = min(v.z - ray("terrain", (v.x, v.y, 60), (0, 0, -1))[2] for v in vs if v.z < low + 0.35)
        feet.append((round(gap, 4), label))
    print("feet", len(feet), max(feet), [v for v in feet if v[0] > 0.05], "pier inset", piers)
    a,b=L.segment("JH",4)
    heights=[]
    for i in range(121):
        x,y,z=L.mix(a,b,i/120)
        for offset in (-1.78,0,1.78):
            dist,who,_=ray("deck",(x,y+offset,z+.01),(0,0,1))
            if who=="Slides":
                heights.append(dist+.01)
    assert heights and min(heights)>4,min(heights)
    print("Overpass underside m",min(heights),"samples",len(heights))
    blind = []
    for i, (eye, look, *_) in eyes.items():
        hit = visible(eye, (*look[:2], look[2] - 0.8))
        if hit[0] < 999:
            blind.append((i, hit))
    print("blind", blind)
    assert not blind and not any(v[3] for v in eyes.values())
    assert max(feet)[0] <= 0.05
    for key, a, b in [("tunnel", *L.TUNNEL), ("lower", *L.segment("JH", 4))]:
        blocked = []
        for k in range(21):
            x, y, z = L.mix(a, b, k / 20)
            length = math.hypot(x - 2, y + 2)
            if key == "tunnel":
                # PC.AimTurn sits 165 cm behind HopFrom, 144 cm above it.
                portal = (*L.mix(a,b,-1.65/math.dist(a,b))[:2], a[2] + 2.2)
                assert visible(portal, (x, y, z + 0.76))[0] == 999
            e = x + 10.7 * (x - 2) / length, y + 10.7 * (y + 2) / length, z + 9.05
            hit = visible(e, (x, y, z + 0.76))
            if hit[0] < 999:
                blocked.append((k, hit[1]))
        print("transit", key, blocked)
    near = {}

    def check(p, key, where):
        for k in ("props", "deck", "terrain"):
            _, _, idx, d = trees[k].find_nearest(Vector(p))
            if d < near.get((key, k), (999,))[0]:
                near[key, k] = round(d, 5), where, groups[k][2][idx], tuple(round(x, 2) for x in p)

    errors = []
    samples = 0
    worst = {}

    def record(k, d, who):
        worst[k] = max(worst.get(k, (-999, "")), (round(d, 5), str(who)))

    for i, s in enumerate(L.SPACES):
        a = s["position"]
        prev = L.SPACES[s["prev"]]["position"]
        angle = math.degrees(math.atan2(a[1] - prev[1], a[0] - prev[0])) - 90
        for rank in range(-1, 12):
            dx, dy = L.polar(
                0 if rank < 0 else 0.64 if rank < 3 else 1.78, angle - rank * (120 if rank < 3 else 40)
            )
            x, y, z = a[0] + dx, a[1] + dy, a[2]
            ground = ray("terrain", (x, y, z + 4), (0, 0, -1))[2]
            record("slot ground", abs(ground - z), (i, rank))
            for h in (0.76 if i else 0.54, 1.2, 1.6, 2, 2.4):
                check((x, y, z + h), "slot", (i, rank))
        for j in L.exits(s):
            b = L.SPACES[j]["position"]
            length = math.dist(a[:2], b[:2])
            grade = abs(a[2] - b[2]) / (length - 6) if a[2] != b[2] else 0
            if (a, b) == L.DROPS["FI"]:
                grade /= 0.82
            n = math.ceil(length * math.hypot(1, grade) / 0.5)
            record("grade", grade, (i, j))
            for k in range(n + 1):
                samples += 1
                t = k / n
                x, y, _ = L.mix(a, b, t)
                z = L.deck(a, b, t)
                g = ray("terrain", (x, y, z + 3), (0, 0, -1))[2]
                d = ray("deck", (x, y, z + 1), (0, 0, -1), 2)
                floor = max(g, d[2] if d[2] != None else -100)
                who = (i, j, k)
                record("above", floor - z, who)
                record("below", z - floor, who)
                if z - floor > 0.16:
                    errors.append((who, round(z - floor, 2)))
                centre = z + 0.76
                if (a, b) in L.STAIRS or (b, a) in L.STAIRS:
                    path = L.stair_path(a, b)
                    r = math.dist(a[:2], path[1][:2])
                    fraction = min(1, max(0, (length * t - r) / (length - 6)))
                    centre = a[2] + fraction * (b[2] - a[2]) + 0.76
                for h in (
                    centre - floor,
                    centre - floor + 0.4,
                    centre - floor + 0.8,
                    centre - floor + 1.2,
                    centre - floor + 1.65,
                ):
                    check((x, y, floor + h), "edge", who)
                if ((a, b) in L.BRIDGE_SEGS or a[2] != b[2]) and k == 0:
                    for u in (3 / length, 1 - 3 / length):
                        xx, yy, _ = L.mix(a, b, u)
                        zz = L.deck(a, b, u)
                        record("seam", abs(ray("terrain", (xx, yy, 50), (0, 0, -1))[2] - zz), who)
    print("samples", samples, "worst", worst, "gaps", len(errors), errors[:20], "nearest", near)
    assert not errors and worst["seam"][0] < 0.05 and worst["slot ground"][0] < 0.03
    assert min(v[0] for v in near.values()) > 0.45
    for label in ("Lava", "Sea", "Foam"):
        v = meshes["SM_MagmaLoop_" + label][0]
        z = [p[2] for p in v]
        print(label, min(z), max(z))
        if label == "Lava":
            print("lowest bed", min(ray("terrain", (*p[:2], 50), (0, 0, -1))[2] for p in v))
    if (OUT / "shots.json").exists():
        for name, (a, b, _) in json.loads((OUT / "shots.json").read_text()).items():
            hit = visible(a, b)
            if trees["props"].find_nearest(Vector(a))[3] < 0.5 or trees["deck"].find_nearest(Vector(a))[3] < 0.5:
                print("near eye", name)
            if hit[0] < math.dist(a, b) - 1:
                print("occluded", name, hit[1], round(hit[0], 1))


if __name__ == "__main__":
    audit()
