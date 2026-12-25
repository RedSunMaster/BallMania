"""Crate Expectations: build the dry dock map from Tools/crate_expectations_layout.py. In the editor, not playing, with the saved CrateExpectations map open:
    import sys; sys.path.insert(0,"G:/Documents/Projects/BallMania/Tools"); import crate_expectations_build as b; print(b.build())
Safe to rerun: it only replaces its own actors (tag CE_Generated) and, the first time, the template's floor, walls and markers.
From a terminal, python Tools/crate_expectations_build.py only checks the plan. The crane, the hook and the rising water's height are BP_CE_Dock's work."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
import crate_expectations_layout as LAY  # noqa: E402

GAME = "/Game/BallMania/"
CE, CORE, KIT = GAME + "Minigames/CrateExpectations/", GAME + "Minigames/Core/", LAY.KIT
MAP, TAG, CUBE = CE + "CrateExpectations", "CE_Generated", "/Engine/BasicShapes/Cube"
FLOOR, HALF = LAY.FLOOR_Z, {"ExtensionWall": 750, "NoExtensionWall": 600}      # the unseen walls of the 10 x 10 and the 8 x 8 dock
SWAP = {"Small": "NoExtension", "Large": "Extension", "Tide": "CESpout"}
D = "SM_DryDock_"
# start spots, twelve, all inside the small dock (balls are placed before the players are counted). The same list as Saved/new_games/2026-12-25/crate/game/schema.py
STARTS = [(sx * 525, sy * 525) for sx in (-1, 1) for sy in (-1, 1)] + [(s * 175, t * 525) for s in (-1, 1) for t in (-1, 1)] + [(t * 525, s * 175) for s in (-1, 1) for t in (-1, 1)]
# first guesses for Unreal, from the mock-up: match them by eye against Saved/new_games/2026-12-25/crate/art/compare.png
SUN = dict(power=4.2, colour=(1.0, .86, .66), pitch=-49, yaw=140)
FILL = dict(power=1.2, colour=(.6, .75, 1.0), pitch=-33, yaw=23)
SKY = dict(power=1.5, colour=(.72, .84, 1.0))
NO_SHADOW = ("Water", "Foam", "Vista", "Spouts", "Floor")


def tide():
    """What floats: two water sheets and the foam where they meet the walls. BP_CE_Dock moves everything tagged CETide."""
    z = LAY.TIDE_START
    out = [(D + "Water", 0, 0, z, 0), (D + "Water", 0, -2000, z, 0)]
    out += [(D + "FoamEdge", -750, y, z + 1, 0) for y in range(-550, 651, 400)] + [(D + "FoamEdge", x, 750, z + 1, -90) for x in range(-550, 651, 400)]
    out += [(D + "FoamEdge", s * 750, y, z + 1, 0 if s < 0 else 180) for s in (-1, 1) for y in range(-1150, -2351, -400)]
    return out


def plan():
    out = []
    for m, x, y, z, yaw, scale, tag, over in LAY.rows():
        out.append(dict(path=LAY.path(m), at=(x, y, FLOOR + z), yaw=yaw, scale=scale if isinstance(scale, tuple) else (scale,) * 3, tags=[SWAP[tag]] if tag else [], over=over,
                        solid=m == D + "Floor", folder=dict(Small="Size", Large="Size", Tide="Water").get(tag, "Scenery")))
    for m, x, y, z, yaw in tide():
        out.append(dict(path=LAY.path(m), at=(x, y, FLOOR + z), yaw=yaw, scale=(1, 1, 1), tags=["CETide"], over={}, solid=False, folder="Water"))
    return out


def walls():
    """(tag, x, y, size x, size y) of eight unseen walls, 2000 high: a boost off five crates and a jump must not clear them."""
    out = []
    for tag, h in HALF.items():
        for s in (-1, 1):
            out += [(tag, s * (h + 50), 0, 100, 2 * h + 200), (tag, 0, s * (h + 50), 2 * h + 200, 100)]
    return out


def check():
    manifest = json.loads((ROOT / "Imports/Meshes/Kit/manifest.json").read_text())
    colours = (ROOT / "Tools/blender/assets/drydock.py").read_text(encoding="utf8")
    disk = lambda p: (ROOT / "Content" / (p[6:] + ".uasset")).exists()
    rows = plan()
    for r in rows:
        name = r["path"].rsplit("/", 1)[1]
        if name in manifest and manifest[name].get("module") == "drydock":
            assert (ROOT / "Imports/Meshes/Kit" / (name + ".fbx")).exists(), name
            assert not set(r["over"]) - set(manifest[name]["slots"]), (name, r["over"])
        else:
            assert disk(r["path"]), r["path"]
        for m in r["over"].values():
            assert '"%s"' % m in colours or disk(KIT + "MI_Kit_" + m), m
    assert len(set(STARTS)) == 12 and all(abs(c) <= HALF["NoExtensionWall"] - 50 for p in STARTS for c in p)
    assert len(walls()) == 8 and all(p.exists() for p in [ROOT / "Content/BallMania/Minigames/Core" / (n + ".uasset") for n in ("BP_MinigameSpawn", "BP_ArenaExtension")])
    return "%d meshes (%d float), 8 walls, 12 starts" % (len(rows), len(tide()))


def build():
    import unreal as u
    editor, actors = u.get_editor_subsystem(u.UnrealEditorSubsystem), u.get_editor_subsystem(u.EditorActorSubsystem)
    if u.EditorLevelLibrary.get_pie_worlds(False) or editor.get_editor_world().get_path_name() != MAP + ".CrateExpectations":
        raise RuntimeError("Open the CrateExpectations map with Play stopped")
    if any(p.get_name() == MAP for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()):
        raise RuntimeError("The map has unsaved changes: look at them first")
    check()
    rows = plan()
    mesh = {p: u.load_asset(p) for p in {r["path"] for r in rows} | {CUBE}}
    paint = {m: u.load_asset(KIT + "MI_Kit_" + m) for r in rows for m in r["over"].values()}
    bps = {n: u.load_asset(n) for n in (CORE + "BP_MinigameSpawn", CORE + "BP_ArenaExtension", CE + "BP_CE_Dock", CE + "BP_CE_See", GAME + "Minigames/MoleInOne/M_MO_SpringSky")}
    gone = [k for k, v in list(mesh.items()) + list(paint.items()) + list(bps.items()) if not v]
    if gone:
        raise RuntimeError("Missing, nothing changed: %s" % gone)
    marker, wide, dock = (bps[n].generated_class() for n in (CORE + "BP_MinigameSpawn", CORE + "BP_ArenaExtension", CE + "BP_CE_Dock"))

    def light(a, power, colour, pitch=None, yaw=None):
        c = a.get_component_by_class(u.LightComponentBase)
        if pitch is not None:
            a.set_actor_rotation(u.Rotator(roll=0, pitch=pitch, yaw=yaw), False)
        c.set_intensity(power)
        c.set_light_color(u.LinearColor(*colour, 1))
        return c
    left, sky = [], None
    GARDEN = ["Environment/" + f for f in ("Grass", "Trees", "Rocks", "Cliffs", "Mountains", "Milk")]      # the template's island
    for a in actors.get_all_level_actors():
        name = a.get_actor_label()
        if a.actor_has_tag(TAG) or name in ("ArenaFloor", "SM_MilkSheet") or name.startswith(("BlockingVolume", "BP_BreakawayEliminationZone")) or a.get_class() == marker or str(a.get_folder_path()) in GARDEN and name.startswith("SM_"):
            assert actors.destroy_actor(a), name           # ours, or the template's floor, sea, walls, fall zone and markers in this new map
        elif name == "DirectionalLight":
            light(a, **SUN)
        elif name == "FillLight":
            light(a, **FILL).set_cast_shadows(False)
        elif isinstance(a, u.SkyLight):
            sky = light(a, **SKY)
            sky.set_editor_property("real_time_capture", False)
        elif name == "SkySphere":
            a.static_mesh_component.set_material(0, bps[GAME + "Minigames/MoleInOne/M_MO_SpringSky"])
        elif isinstance(a, u.PlayerStart):
            a.set_actor_location(u.Vector(0, -525, FLOOR + 92), False, True)
        else:
            left.append(name)

    def spawn(cls, label, at, yaw=0, folder="Scenery", tags=()):
        a = actors.spawn_actor_from_class(cls, u.Vector(*at), u.Rotator(roll=0, pitch=0, yaw=yaw))
        a.set_actor_label("CE_" + label)
        a.set_folder_path("Dock/" + folder)
        a.set_editor_property("tags", [TAG, *tags])
        return a

    def shape(a, m, scale):
        c = a.static_mesh_component
        c.set_static_mesh(m)
        a.set_actor_scale3d(u.Vector(*scale))
        c.set_editor_property("use_default_collision", False)       # first, or the mesh's own profile wins
        return c
    for i, r in enumerate(rows):
        name = r["path"].rsplit("/", 1)[1]
        a = spawn(u.StaticMeshActor, "%s_%03d" % (name[3:], i), r["at"], r["yaw"], r["folder"], r["tags"])
        c = shape(a, mesh[r["path"]], r["scale"])
        c.set_collision_profile_name("BlockAll" if r["solid"] else "NoCollision")
        if r["solid"]:
            c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA, u.CollisionResponseType.ECR_IGNORE)
        c.set_editor_property("generate_overlap_events", False)
        c.set_editor_property("cast_shadow", not any(k in name for k in NO_SHADOW))
        if r["folder"] == "Water":
            c.set_editor_property("mobility", u.ComponentMobility.MOVABLE)
        for slot, m in r["over"].items():
            n = c.get_material_index(slot)
            assert n >= 0, (r["path"], slot)
            c.set_material(n, paint[m])
    for i, (tag, x, y, sx, sy) in enumerate(walls()):
        a = spawn(u.StaticMeshActor, "%s_%d" % (tag, i), (x, y, FLOOR + 1000), 0, "Size", [tag])
        c = shape(a, mesh[CUBE], (sx / 100, sy / 100, 20))
        a.set_actor_hidden_in_game(True)
        c.set_collision_profile_name("BlockAll")
        c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_BLOCK)
        c.set_editor_property("cast_shadow", False)
    for i, (x, y) in enumerate(STARTS):
        yaw = u.MathLibrary.find_look_at_rotation(u.Vector(x, y, 0), u.Vector(0, 0, 0)).yaw
        spawn(marker, "Start_%02d" % i, (x, y, FLOOR + 92), yaw, "Starts")
    spawn(wide, "DockSize", (0, 0, FLOOR), 0, "Size").set_editor_property("MinPlayers", 7)
    spawn(dock, "Dock", (0, 0, FLOOR), 0, "Dock")
    spawn(bps[CE + "BP_CE_See"].generated_class(), "SeeThroughWindow", (0, 0, FLOOR), 0, "Dock")
    if sky:
        sky.recapture_sky()
    if not u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level():
        raise RuntimeError("Built, but the map was not saved")
    return dict(meshes=len(rows), kept_from_the_template=left)


# past Shunt! at 298000 in KitGallery (25 December 2026)
GALLERY = (306000, 6500, 1500)


def gallery():
    """Refresh only Gallery/DryDock: every piece the game uses once, a stack of crates with a gold lid, the drop square and the hook."""
    import unreal as u
    actors, world = u.get_editor_subsystem(u.EditorActorSubsystem), u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert not u.EditorLevelLibrary.get_pie_worlds(False) and world.get_path_name() == KIT + "KitGallery.KitGallery"
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path()) == "Gallery/DryDock" and a.actor_has_tag(TAG):
            assert actors.destroy_actor(a)
        elif not a.actor_has_tag(TAG) and abs(a.get_actor_location().x - GALLERY[0]) < 3500:
            raise RuntimeError("Something else stands there: " + a.get_actor_label())

    def put(name, x, y, z=0, yaw=0, size=(1, 1, 1), paint=None):
        a = actors.spawn_actor_from_class(u.StaticMeshActor, u.Vector(GALLERY[0] + x, GALLERY[1] + y, GALLERY[2] + z), u.Rotator(roll=0, pitch=0, yaw=yaw))
        c = a.static_mesh_component
        c.set_static_mesh(u.load_asset(KIT + "SM_" + name))
        assert c.static_mesh, name
        a.set_actor_scale3d(u.Vector(*size))
        a.set_folder_path("Gallery/DryDock")
        a.set_editor_property("tags", [TAG])
        a.set_actor_label("DryDock_" + name.split("_", 1)[1])
        for slot, m in (paint or {}).items():
            c.set_material(c.get_material_index(slot), u.load_asset(KIT + "MI_Kit_" + m))
    for x, pile in ((0, ["Wood", "Teal", "Brick"]), (400, ["Teal", "Wood"])):
        for i, kind in enumerate(pile):
            put("Dock_Crate", x, 0, 160 * i, 0, (1.154, 1.154, 1.231), LAY.CRATE[kind])
    for part in ("Lid", "LidNumber3"):
        put(D[3:] + part, 0, 0, 480)
    put(D[3:] + "DropMarker", 400, 0, 322)
    for i in range(5):
        put(D[3:] + "Lid", 200 * i, -500)
        put(D[3:] + "LidNumber%d" % (i + 1), 200 * i, -500)
    for i, n in enumerate(("LidX2", "LidFill", "LidShardA", "LidShardB", "LidShardC", "FoamCell")):
        put(D[3:] + n, 200 * i, -800, 5)
    put("Marker_YouRing", 1100, -500, 5, 0, (2, 2, 1))
    put("Marker_YouArrow", 1300, -500, 5, 0, (2, 2, 2))
    put(D[3:] + "Hook", 800, 0, 400)
    put(D[3:] + "Cable", 800, 0, 800, 0, (1, 1, 4))
    for row in (("Bollard", 1200, 0), ("Rail", 1600, 0), ("Trolley", 1600, 500), ("CraneBeam", 1000, 1200, 200), ("CraneLeg", 2300, 1200), ("Floor", 0, 4500), ("Water", -2600, 0), ("FoamEdge", -1300, -500),
                ("Wall", -1500, 2500), ("Corner", -900, 2500), ("Sill", 2600, 3500), ("Gate", 2600, 4500), ("GateSpouts", 2600, 4500), ("Quay", -2600, 3200), ("Shed", 2600, -900)):
        put(D[3:] + row[0], *row[1:])
    return u.EditorLoadingAndSavingUtils.save_packages([world.get_outer()], False)


if __name__ == "__main__" and "unreal" not in sys.modules:
    print(check())
