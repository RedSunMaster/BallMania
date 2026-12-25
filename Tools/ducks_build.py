"""Ducks in a Row: build the bathroom map from Tools/ducks_layout.py. In the editor, not playing, with the saved DucksInARow map open:
    import sys; sys.path.insert(0,"G:/Documents/Projects/BallMania/Tools"); import ducks_build; print(ducks_build.build())
Safe to rerun: it only replaces its own actors (tag DR_Generated). With KitGallery open and saved, ducks_build.gallery() refreshes Gallery/Bath.
From a terminal, python Tools/ducks_build.py only checks the plan. The plug, its chain, the patch rings and the foam flecks aren't placed here: BP_DR_Tub draws them."""
import json
import sys
from pathlib import Path
from math import hypot

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
import ducks_layout as LAY

GAME = "/Game/BallMania/"
DR, CORE = GAME + "Minigames/DucksInARow/", GAME + "Minigames/Core/"
MAP, KIT = DR + "DucksInARow", LAY.KIT
TAG, FLOOR, CUBE = "DR_Generated", 2000, "/Engine/BasicShapes/Cube"
DRAWN = ("SM_Bath_Plug", "SM_Bath_Chain")                 # BP_DR_Tub moves these when the plug goes
SOLID = ("Obstacles",)
# first guesses for Unreal, to be matched by eye against Saved/new_games/2026-12-25/ducks/art/views.png and the concept
SUN = dict(pitch=-50.7, yaw=59.7, power=3.1, colour=(1.0, .88, .73))
FILL = dict(pitch=-35, yaw=240, power=1.2, colour=(.80, .86, .90))
SKY = dict(power=2.0, colour=(.76, .84, .92))


def path_of(mesh):
    return LAY.BORROWED.get(mesh, KIT) + mesh


def plan():
    """Placed meshes: path, place, yaw, scale, group, slot changes, solid, shadow."""
    out = []
    for r in LAY.rows():
        m = r["mesh"]
        if m in DRAWN:
            continue
        s = r["scale"] if isinstance(r["scale"], tuple) else (r["scale"],) * 3
        out.append(dict(path=path_of(m), at=(r["x"], r["y"], FLOOR + r["z"]), yaw=r["yaw"], scale=s, group=r["group"], over=r["over"],
                        solid=m == "SM_Bath_Water" or r["group"] in SOLID, shadow=not (m.startswith("SM_Bath_Wall") or m in ("SM_Kitchen_Garden", "SM_Bath_Water"))))
    return out


def check():
    """Offline: meshes and materials are there, solids are the ones wanted, spawns and walls are sound."""
    kit = ROOT / "Imports/Meshes/Kit"
    manifest = json.loads((kit / "manifest.json").read_text())
    sys.path.insert(0, str(ROOT / "Tools/blender/assets"))
    text = (ROOT / "Tools/blender/assets/bathtub.py").read_text(encoding="utf8")
    rows, disk = plan(), lambda p: (ROOT / "Content" / (p[6:] + ".uasset")).exists()
    for r in rows:
        name = r["path"].rsplit("/", 1)[1]
        if name.startswith("SM_Bath_"):
            assert (kit / manifest[name]["fbx"]).exists(), name
            assert not set(r["over"]) - set(manifest[name]["slots"]), (name, r["over"], "has no such slot")
        else:
            assert disk(r["path"]), r["path"]
        for m in r["over"].values():
            assert '"%s"' % m in text or disk(KIT + "MI_Kit_" + m), m
    solid = sorted(r["path"].rsplit("_", 1)[1] for r in rows if r["solid"])
    assert solid == ["Float", "Soap", "Soap", "Soap", "Sponge", "Water"], solid
    spots = LAY.spawns()
    assert len(spots) == 12 and min(hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(spots) for b in spots[:i]) > 300
    walls = LAY.barrier()
    for x, y, _, _, (t, _, _) in walls:                    # the inner face is on the water's edge: nothing to fall off, nothing to stick to
        assert LAY.inside(x * .955, y * .955) and not LAY.inside(x, y, 1), (x, y)
    return "%d meshes, %d solid, %d walls, %d spawns" % (len(rows), len(solid), len(walls), len(spots))


def build():
    import unreal as u
    editor, actors = u.get_editor_subsystem(u.UnrealEditorSubsystem), u.get_editor_subsystem(u.EditorActorSubsystem)
    if u.EditorLevelLibrary.get_pie_worlds(False) or editor.get_editor_world().get_path_name() != MAP + ".DucksInARow":
        raise RuntimeError("Open the DucksInARow map with Play stopped")
    if any(p.get_name() == MAP for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()):
        raise RuntimeError("The map has unsaved changes: look at them first")
    check()
    rows = plan()
    mesh = {p: u.load_asset(p) for p in {r["path"] for r in rows} | {CUBE}}
    paint = {m: u.load_asset(KIT + "MI_Kit_" + m) for r in rows for m in r["over"].values()}
    marker, tub = u.load_asset(CORE + "BP_MinigameSpawn"), u.load_asset(DR + "BP_DR_Tub")
    gone = [k for k, v in list(mesh.items()) + list(paint.items()) + [("BP_MinigameSpawn", marker), ("BP_DR_Tub", tub)] if not v]
    if gone:
        raise RuntimeError("Missing, nothing changed: %s" % gone)
    marker, tub = marker.generated_class(), tub.generated_class()

    def light(a, power, colour, pitch=None, yaw=None):
        c = a.get_component_by_class(u.LightComponentBase)
        if pitch is not None:
            a.set_actor_rotation(u.Rotator(roll=0, pitch=pitch, yaw=yaw), False)
        c.set_intensity(power)
        c.set_light_color(u.LinearColor(*colour, 1))
        return c
    left = []
    for a in actors.get_all_level_actors():
        name = a.get_actor_label()
        if a.actor_has_tag(TAG) or name in ("ArenaFloor", "SM_MilkSheet") or name.startswith("BlockingVolume") or a.get_class() == marker \
                or (isinstance(a, u.StaticMeshActor) and name.startswith("SM_")):
            assert actors.destroy_actor(a), name           # ours, or the template's floor, sea, garden, walls and markers in this new map
        elif name == "DirectionalLight":
            light(a, SUN["power"], SUN["colour"], SUN["pitch"], SUN["yaw"])
        elif name == "FillLight":
            light(a, FILL["power"], FILL["colour"], FILL["pitch"], FILL["yaw"]).set_cast_shadows(False)
        elif name == "SkyLight":
            sky = light(a, SKY["power"], SKY["colour"])
        elif isinstance(a, u.PlayerStart):
            a.set_actor_location(u.Vector(-700, 0, FLOOR + 92), False, True)
        else:
            left.append(name)

    def spawn(cls, label, at, yaw=0, folder="Room"):
        a = actors.spawn_actor_from_class(cls, u.Vector(*at), u.Rotator(roll=0, pitch=0, yaw=yaw))
        a.set_actor_label("DR_" + label)
        a.set_folder_path("Bath/" + folder)
        a.set_editor_property("tags", [TAG])
        return a
    for i, r in enumerate(rows):
        a = spawn(u.StaticMeshActor, "%s_%02d" % (r["path"].rsplit("_", 1)[1], i), r["at"], r["yaw"], r["group"])
        c = a.static_mesh_component
        c.set_static_mesh(mesh[r["path"]])
        a.set_actor_scale3d(u.Vector(*r["scale"]))
        c.set_editor_property("use_default_collision", False)
        c.set_collision_profile_name("BlockAll" if r["solid"] else "NoCollision")
        if r["solid"]:
            c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
        c.set_editor_property("cast_shadow", r["shadow"])
        for slot, m in r["over"].items():
            n = c.get_material_index(slot)
            assert n >= 0, (r["path"], slot)
            c.set_material(n, paint[m])
    for i, (x, y, z, yaw, size) in enumerate(LAY.barrier()):
        a = spawn(u.StaticMeshActor, "Side_%02d" % i, (x, y, FLOOR + z), yaw, "Walls")
        c = a.static_mesh_component
        c.set_static_mesh(mesh[CUBE])
        a.set_actor_scale3d(u.Vector(*[s / 100 for s in size]))
        a.set_actor_hidden_in_game(True)
        c.set_editor_property("use_default_collision", False)
        c.set_collision_profile_name("BlockAll")
        c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_BLOCK)
        c.set_editor_property("cast_shadow", False)
    for i, (x, y, z, yaw) in enumerate(LAY.spawns()):
        spawn(marker, "Start_%02d" % i, (x, y, FLOOR + z), yaw, "Starts")
    spawn(tub, "Tub", (0, 0, FLOOR), 0, "Tub")
    sky.recapture_sky()
    if not u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level():
        raise RuntimeError("Built, but the map was not saved")
    return dict(meshes=len(rows), kept_from_the_template=left)


def gallery():
    """Refresh only Gallery/Bath: every bath mesh once and a line of five ducks in five ball colours."""
    import unreal as u
    actors, world = u.get_editor_subsystem(u.EditorActorSubsystem), u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert not u.EditorLevelLibrary.get_pie_worlds(False) and world.get_path_name() == KIT + "KitGallery.KitGallery"
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path()) == "Gallery/Bath" and a.actor_has_tag(TAG):
            assert actors.destroy_actor(a)

    def put(name, x, y, z=0, yaw=0, size=1.0, tint=None):
        a = actors.spawn_actor_from_class(u.StaticMeshActor, u.Vector(GALLERY[0] + x, GALLERY[1] + y, GALLERY[2] + z), u.Rotator(roll=0, pitch=0, yaw=yaw))
        c = a.static_mesh_component
        c.set_static_mesh(u.load_asset(KIT + "SM_Bath_" + name))
        a.set_actor_scale3d(u.Vector(size, size, size))
        a.set_folder_path("Gallery/Bath")
        a.set_editor_property("tags", [TAG])
        a.set_actor_label("Bath_" + name)
        if tint:
            c.set_material(c.get_material_index("Tint"), u.load_asset(KIT + "MI_Kit_" + tint))
    for row in SHOW:
        put(*row)
    for i, t in enumerate(("ChinaBlue", "CandyRed", "BathBottleSage", "BathSoap", "PropBlack")):
        put("Duck", 65 * i, -1500, 60, 0, 1, t)
    return u.EditorLoadingAndSavingUtils.save_packages([world.get_outer()], False)


# past the last group in KitGallery (it ended at x 271611 on 25 December 2026)
GALLERY = (290000, 6500, 1500)
SHOW = [("Tub", 0, 0), ("Water", 0, 0), ("Drain", 0, 0), ("Plug", 0, 0, 2), ("Soap", 575, -575, 0, -45), ("Sponge", 1170, -420, 0, 24), ("Float", 1130, 440), ("PatchRing", -500, 200),
        ("Bubbles", -1358, 986, 22), ("Fleck", 200, 200, 3), ("Chain", 150, 0), ("Taps", 2300, 0, 0, 180, 1.0), ("Bottle", 2300, -500), ("PumpBottle", 2300, 500), ("Jar", 2300, 900),
        ("BrushCup", 2300, -900), ("Towels", 2300, 1400), ("Shelf", 3000, 1400), ("Mat", 0, 1900), ("Slipper", 800, 1900), ("Ledge", -2600, 1500), ("Wall", -5000, -2000), ("WallPlain", -5000, 0),
        ("WallWindow", -5000, 2000), ("WallTop", -5000, 0, 2000), ("Floor", 0, 0, -850)]

if __name__ == "__main__" and "unreal" not in sys.modules:
    print(check())
