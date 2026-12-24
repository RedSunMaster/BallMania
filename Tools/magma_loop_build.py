"""The Crater. Run make_map() once then build() via editor MCP Python."""

import json
import math
from pathlib import Path

import magma_build as B
import magma_loop_layout as L
import unreal as u

MAP = "/Game/BallMania/Board/Maps/Board_MagmaLoop"
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = B._actors
xyz = L.to_ue


def world():
    assert not level.is_in_play_in_editor()
    return u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()


def check_open():
    if world().get_path_name() != MAP + ".Board_MagmaLoop":
        raise RuntimeError("Open " + MAP + " first")


def make_map():
    lib = u.EditorAssetLibrary
    assert world() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    assert not lib.does_asset_exist(MAP)
    assert lib.duplicate_asset(B.TEMPLATE, MAP)
    assert lib.save_asset(MAP, only_if_is_dirty=False)
    u.EditorLoadingAndSavingUtils.load_map(MAP)
    check_open()
    for a in actors.get_all_level_actors():
        name = a.get_class().get_name()
        if str(a.get_folder_path()).startswith(B.KEEP):
            continue
        if name in ("StaticMeshActor", "BlockingVolume", "CameraActor") or name.startswith("BP_"):
            actors.destroy_actor(a)
    B._set_game_mode()
    B.light_dusk()
    B._place_clouds()
    assert level.save_current_level()
    return world().get_path_name()


def graph():
    records = []
    for s in L.SPACES:
        edges = []
        for j in L.exits(s):
            a, b = s["position"], L.SPACES[j]["position"]
            kind, knots = "walk", [a, b]
            if (a, b) == L.TUNNEL:
                kind = "tunnel"
            elif (a, b) in L.BRIDGE_SEGS or a[2] != b[2]:
                kind = "ramp" if (a, b) == L.segment("CJ", 2) else "stairs"
                if (a, b) in L.BRIDGE_SEGS:
                    kind = "bridge"
                c, d = B._along(a, b, L.LAND, L.LAND)
                knots = L.stair_path(a, b) if kind == "stairs" else [a, c, d, b]
                for name, pair in L.DROPS.items():
                    if pair == (a, b):
                        kind = "slide_" + name
                        if name == "FI":
                            knots.insert(2, (*L.mix(c, d, 0.18)[:2], c[2]))
            edges.append({"to": j, "type": kind, "points": [xyz(*p) for p in knots]})
        records.append(
            {
                "index": s["id"],
                "zone": s["zone"],
                "jar_ok": s["jar_ok"],
                "all_prevs": s["all_prevs"],
                "edges": edges,
            }
        )
    return records


def puck(kind):
    return {"R": "SM_Board_Space_Loss", "B": "SM_Board_Space_Blank"}.get(kind) or B.SPACE_MESH[kind]


def spaces():
    made = {}
    for s in L.SPACES:
        i, kind = s["id"], s["kind"]
        loc = xyz(s["x"], s["y"], B.terrain_z(s["x"], s["y"]))
        mesh = puck(kind) if i else None
        yaw = B.L.puck_yaw(loc[0], loc[1])     # the same rule as the race board (magma_layout.puck_yaw)
        a = made[i] = B._board_space(kind, mesh, f"Space_{i:02d}_{kind}", loc, yaw)
        a.set_editor_property("Index", i)
        if not i:
            # ApplyMode selects the race arch at runtime. Hide only this map's
            # start marker, preserving the independent ground and graph node.
            a.set_editor_property("hidden", True)
    apply_data(made)
    for i, a in made.items():
        s = L.SPACES[i]
        for k, v in zip(("NextLabel", "AltLabel"), s["labels"]):
            a.set_editor_property(k, v)
        for k, key in (("Next", "next"), ("AltNext", "alt_next"), ("Prev", "prev")):
            a.set_editor_property(k, made.get(s[key]))
    return validate()


def apply_data(made=None):
    check_open()
    if made is None:
        made = {a.get_editor_property("Index"): a for a in actors.get_all_level_actors()
                if a.get_class().get_name()=="BP_BoardSpace_C"}
    for row in graph():
        a = made[row["index"]]
        a.set_editor_property("Zone",row["zone"])
        a.set_editor_property("JarOK",row["jar_ok"])
        a.set_editor_property("AllPrevs",[made[j] for j in row["all_prevs"]])
        for key,e in zip(("Next","Alt"),row["edges"]):
            kind = e["type"].split("_")[0]
            a.set_editor_property(key+"Type",["walk","stairs","ramp","bridge","tunnel","slide"].index(kind))
            a.set_editor_property(key+"Path",[u.Vector(*p) for p in e["points"]] if kind!="walk" else [])


def apply_kinds():
    """Only what each space is: Kind, JarOK, mesh and label. Nothing moves and no scenery is touched."""
    check_open()
    placed = {a.get_editor_property("Index"): a for a in actors.get_all_level_actors()
              if a.get_class().get_name()=="BP_BoardSpace_C"}
    assert len(placed) == 90
    changed = []
    for s in L.SPACES:
        i, a = s["id"], placed[s["id"]]
        was = a.get_editor_property("Kind")
        if was != B.KIND[s["kind"]]:
            changed.append((i, was, B.KIND[s["kind"]]))
        a.modify()
        a.set_editor_property("Kind", B.KIND[s["kind"]])
        a.set_editor_property("JarOK", s["jar_ok"])
        if i:
            a.get_component_by_class(u.StaticMeshComponent).set_static_mesh(u.load_asset("/Game/BallMania/Art/Stylised/Kit/"+puck(s["kind"])))
            a.set_actor_label(f"Space_{i:02d}_{s['kind']}")
    validate()
    return changed


def validate():
    check_open()
    placed = [a for a in actors.get_all_level_actors() if a.get_class().get_name() == "BP_BoardSpace_C"]
    by_id = {a.get_editor_property("Index"): a for a in placed}
    assert len(by_id) == len(placed) == 90
    records=graph()
    for i, a in by_id.items():
        row=records[i]
        assert str(a.get_editor_property("Zone"))==row["zone"]
        assert a.get_editor_property("JarOK")==row["jar_ok"]
        assert list(a.get_editor_property("AllPrevs"))==[by_id[j] for j in row["all_prevs"]]
        for key,edge in zip(("Next","Alt"),row["edges"]):
            kind=edge["type"].split("_")[0]
            assert a.get_editor_property(key+"Type")==["walk","stairs","ramp","bridge","tunnel","slide"].index(kind)
            actual=a.get_editor_property(key+"Path")
            expected=edge["points"] if kind!="walk" else []
            assert len(actual)==len(expected) and all(v.distance(u.Vector(*p))<.02 for v,p in zip(actual,expected)),(i,key)

        s = L.SPACES[i]
        assert a.get_editor_property("Kind") == B.KIND[s["kind"]]
        for k, key in (("Next", "next"), ("AltNext", "alt_next"), ("Prev", "prev")):
            assert a.get_editor_property(k) == by_id.get(s[key]), (i, k)
        for k, v in zip(("NextLabel", "AltLabel"), s["labels"]):
            assert str(a.get_editor_property(k)) == v
        assert len(L.distances(i)) == 90
        c = a.get_component_by_class(u.StaticMeshComponent)
        if i:
            assert c.static_mesh.get_name() == puck(s["kind"])
        else:
            assert not c.static_mesh and a.get_editor_property("hidden")
    return len(placed)


def crossings():
    items = L.BRIDGES + [("Stairs", *p) for p in L.STAIRS] + [("TunnelArch", *L.TUNNEL)]
    for i, (kind, a, b) in enumerate(items):
        c, d = B._along(a, b, L.LAND, L.LAND)
        run = math.dist(c[:2], d[:2])
        origin = c if kind in ("RopeBridge", "Stairs") else L.mix(a, b, 0.5)
        scale = {
            "Stairs": (4.4, run, b[2] - a[2]),
            "IronBridge": (1, run / 12, 1),
            "RopeBridge": (1.4, run / 10, 1),
            "TunnelArch": (1.16, .77, 1.04),
        }[kind]
        yaw = B._yaw_y(*xyz(*a)[:2], *xyz(*b)[:2])
        B.spawn(
            "SM_Magma_" + kind,
            kind + str(i),
            xyz(*origin),
            (0, yaw, 0),
            scale,
            "Board/Crossings",
            collide=kind != "TunnelArch",
            camera=True,
        )

    def steel(label, p, scale, yaw=0):
        actor = B.spawn(
            "/Engine/BasicShapes/Cube", label, xyz(*p), (0, yaw, 0), scale, "Board/Crossings", collide=False
        )
        actor.static_mesh_component.set_material(0, B.mesh("MI_Kit_MagmaIronDark"))

    # Plank gaps above a continuous runner. Leave the shared race asset alone.
    _, a, b = L.BRIDGES[0]
    x, y, z = L.mix(a, b, 0.5)
    steel("Backing", (x, y, z - 0.11), (3.1, math.dist(a, b) - 6, 0.14), B._yaw_y(*xyz(*a)[:2], *xyz(*b)[:2]))
    def timber(label, start, end, width):
        dx, dy, dz = (q-p for p,q in zip(start,end))
        rot=(math.degrees(math.atan2(dz,math.hypot(dx,dy))), math.degrees(math.atan2(-dy,dx)), 0)
        actor=B.spawn("/Engine/BasicShapes/Cube",label,xyz(*L.mix(start,end,.5)),rot,
                      (math.dist(start,end),width,width),"Board/Crossings",collide=False)
        actor.static_mesh_component.set_material(0,B.mesh("MI_Kit_MagmaWood"))

    for key, (a, b) in L.DROPS.items():
        length = math.dist(a[:2], b[:2])
        for d in L.PIERS[key]:
            t = d / length
            x, y, _ = L.mix(a, b, t)
            if L.route_dist(x, y, False, False) < 4.2:
                continue
            z = B.terrain_z(x, y)
            top = L.deck(a, b, (d + 0.57) / length) - 0.06
            if top - z > 0.6:
                steel(f"Pier_{key}_{d}", (x, y, (z - 0.65 + top) / 2), (0.8, 0.8, top - z + 0.65))
                if key=="FG":
                    side=((b[1]-a[1])/length,(a[0]-b[0])/length)
                    def node(offset,h):
                        return x+side[0]*offset,y+side[1]*offset,h
                    cap=L.deck(a,b,t)-.58
                    timber(f"Trestle_{d}_Cap",node(-1.72,cap),node(1.72,cap),.35)
                    for sign in (-1,1):
                        foot=node(1.45*sign,0)
                        foot=(*foot[:2],B.terrain_z(*foot[:2])-.35)
                        if foot[2] < cap:
                            timber(f"Trestle_{d}_Post{sign}",foot,node(1.12*sign,cap),.32)
                            timber(f"Trestle_{d}_Brace{sign}",foot,node(-1.12*sign,cap),.23)


def props():
    counts = {}
    for kind, x, y, yaw, s, r, h in L.LANDMARKS:
        z = B.ground_ring(x, y, r * s)[0]
        assert not L.blocks_camera(x, y, z, r * s, h * s)
        B.spawn(L.detail_mesh(kind), kind, xyz(x, y, z), (0, -yaw, 0), (s,) * 3, "Board/Landmarks", collide=False)
    themed = list(L.dressing(B.ground_ring))
    for i,(kind,x,y,z,yaw,s,_) in enumerate(themed):
        mesh=L.detail_mesh(kind)
        assert B.mesh(mesh),mesh
        if kind.startswith("Gear"):
            z+=s*(1.14 if kind=="Gear_Large" else .68)
        B.spawn(mesh,f"Zone_{i}",xyz(x,y,z),(0,-yaw,0),(s,)*3,"Board/Details",collide=False)
    counts["Details"]=len(themed)
    for kind, pts in L.scatter(ground=B.ground_ring,exclude=themed).items():
        counts[kind] = len(pts)
        for i, (x, y, z, yaw, s, r) in enumerate(pts):
            mesh = "SM_MagmaLoop_"+L.COVER[kind] if kind in L.COVER else B.PROP_MESH[kind][i % len(B.PROP_MESH[kind])]
            B.spawn(
                mesh,
                f"{kind}_{i:03d}",
                xyz(x, y, z),
                (0, -yaw, 0),
                (s,) * 3,
                "Board/Props/" + kind,
                collide=kind not in B.SCENERY_ONLY,
                shadow=kind not in ("Grass", "Pebbles"),
            )
    return counts


def collision_report():
    check_open()
    report = B._collision_report()
    for a in actors.get_all_level_actors():
        if not isinstance(a, u.StaticMeshActor) or not str(a.get_folder_path()).startswith("Board/"):
            continue
        c = a.static_mesh_component
        label = a.get_actor_label()
        camera = label == "Terrain" or label.startswith(("IronBridge", "RopeBridge", "Stairs"))
        block = (
            c.get_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA) == u.CollisionResponseType.ECR_BLOCK
        )
        solid = (
            camera
            or (str(a.get_folder_path()).startswith("Board/Props/") and label.split("_")[0] not in B.SCENERY_ONLY)
        )
        if block != camera and solid or (c.get_collision_enabled() != u.CollisionEnabled.NO_COLLISION) != solid:
            report["wrong"].append(label)
            report["ok"] -= 1
    return report


def build():
    check_open()
    errors = L.check()
    assert not errors, errors
    check_open()
    B.clear("Board/")
    B._set_game_mode()
    for name in ("Terrain", "Lava", "Sea", "Foam", "Slides"):
        solid = name == "Terrain"
        a = B.spawn(
            "SM_MagmaLoop_" + name,
            name,
            (0, 0, 0),
            folder="Board/Island",
            collide=solid,
            camera=solid,
            shadow=solid or name == "Slides",
        )
        if solid:
            B._terrain = a.static_mesh_component
    for a, b in L.SEGS:
        if a[2] == b[2]:
            for k in range(25):
                x, y, z = L.mix(a, b, k / 24)
                assert abs(B.terrain_z(x, y) - z) < 0.1, (x, y)
    crossings()
    n = spaces()
    counts = props()
    for a in actors.get_all_level_actors():
        if a.get_actor_label()=="FillLight":
            a.light_component.set_intensity(2.1)
            a.light_component.set_light_color(u.LinearColor(.78,.78,1,1))
        if a.get_class().get_name()=="SkyLight":
            a.light_component.set_intensity(1.6)
    for x, y, z in [(-1, -5, 11), (21, -5, 11), (-54, -14, 10),(-67,-4,11),(-63,-16,11),(52,36,26),(-26,52,35),(23,-44,6)]:
        light = actors.spawn_actor_from_class(u.PointLight, u.Vector(*xyz(x, y, z)))
        light.set_folder_path("Board/FX")
        c = light.point_light_component
        c.set_intensity(320)
        c.set_light_color(u.LinearColor(*((0.28, 0.68, 1, 1) if x < -40 else (1, 0.32, 0.06, 1))))
        c.set_attenuation_radius(1900)
        c.set_cast_shadows(False)
    B._place_cameras()
    check_open()
    assert level.save_current_level()
    Path(__file__).with_suffix(".json").write_text(json.dumps(graph(), indent=2) + "\n")
    return n, counts, collision_report()
