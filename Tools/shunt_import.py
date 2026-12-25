"""Shunt!: import the railway yard and the shared team rings. Editor MCP Python, Play stopped.

    exec(open("G:/Documents/Projects/BallMania/Tools/shunt_import.py").read())
    check()                      # reads only: files, slots, names. Raises with a list if anything is wrong
    await import_shunt()         # materials, then 23 SM_Rail_* and 6 SM_Team_* into Art/Stylised/Kit; saves each by name
    gallery()                    # with KitGallery open: Gallery/Railyard and Gallery/TeamMarkers. Doesn't save the map

Meshes come from Tools/blender/assets/railyard.py and team_markers.py (build both with the kit lock). The materials are their
EXTRA_COLOURS. Safe to run again. Nanite off. The six solid meshes keep their UCX hulls as simple collision, so don't
set them to complex: the banks are one smooth hull on purpose. Close any other editor first, or the saves are refused."""
import json
import os
import unreal

_P = "G:/Documents/Projects/BallMania/"
exec(open(_P + "Tools/kit_import.py", encoding="utf-8").read())
MODULES = ("railyard", "team_markers")
SOLID = {"SM_Rail_Ground": 1, "SM_Rail_GroundLarge": 1, "SM_Rail_Bank": 1, "SM_Rail_BankLong": 1, "SM_Rail_BankEnd": 3, "SM_Rail_Buffer": 1}


def check():
    bad, lib = [], unreal.EditorAssetLibrary
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        bad.append("Stop Play first")
    manifest = json.load(open(ROOT + "manifest.json"))
    new = {n for m in MODULES for n in module_data(m)["EXTRA_COLOURS"]}
    for name in new:                                      # free, or ours from an earlier run
        path = "%s/MI_Kit_%s" % (KIT, name)
        if lib.does_asset_exist(path) and unreal.load_asset(path).get_editor_property("parent") != unreal.load_asset(KIT + "/M_Kit_Master"):
            bad.append("name taken by something else: " + path)
    names = [n for m in MODULES for n in module_meshes(m)]
    if len(names) != 29:
        bad.append("expected 29 meshes in the manifest, found %d" % len(names))
    for n in names:
        if not os.path.exists(ROOT + n + ".fbx"):
            bad.append("no file " + n + ".fbx")
        for path in manifest[n]["slots"].values():
            if path.rsplit("MI_Kit_", 1)[-1] not in new and not lib.does_asset_exist(path):
                bad.append("%s needs %s" % (n, path))
    if bad:
        raise RuntimeError("\n".join(bad))
    return names


async def import_shunt():
    names = check()
    for m in MODULES:                                     # the wagon uses a material of the team markers, so all of them first
        make_materials(m)
    done = await import_kit(*MODULES)
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    wrong = []
    for n in names:
        mesh = unreal.load_asset("%s/%s" % (KIT, n))
        want, got = SOLID.get(n, 0), sub.get_simple_collision_count(mesh) + sub.get_convex_collision_count(mesh)
        if want != got:
            wrong.append("%s: %d collision shapes, expected %d" % (n, got, want))
        if unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() and mesh.get_outermost() in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
            wrong.append(n + " is not saved")
    b = unreal.load_asset(KIT + "/SM_Rail_BankLong").get_bounding_box()
    if not (b.max.y > 1200 and abs(b.max.z - 270) < 2):   # Y flips on import: the bank must rise toward +Y
        wrong.append("SM_Rail_BankLong is the wrong way round: %s" % b)
    unreal.log("SHUNT_IMPORT: %d meshes, problems: %s" % (len(done), wrong or "none"))
    return done, wrong


def gallery(x0=298000):
    """KitGallery bays. Check x0 is free first: Gallery/Bath, the bay before, reaches to X 294000, and this one is 3000 either side of x0."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path()) in ("Gallery/Railyard", "Gallery/TeamMarkers"):
            actors.destroy_actor(a)

    def put(mesh, x, y, z=0, yaw=0, scale=1.0, over=None, folder="Railyard"):
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x0 + x, 7800 + y, 1500 + z), unreal.Rotator(0, 0, yaw))
        c, m = a.static_mesh_component, unreal.load_asset("%s/SM_%s" % (KIT, mesh))
        c.set_static_mesh(m)
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        for slot, mat in (over or {}).items():
            c.set_material(m.get_material_index(slot), unreal.load_asset("%s/MI_Kit_%s" % (KIT, mat)))
        a.set_actor_label(mesh)
        a.set_folder_path("Gallery/" + folder)
    put("Rail_Ground", 0, 0)
    put("Rail_BankLong", 0, -500, yaw=180)
    for i in range(11):
        put("Rail_Track", (i - 5) * 400, 0, 2)
    for x, way, team, glyph in ((-700, 0, "RailOrange", "Ring"), (700, 180, "RailBlue", "Spikes")):
        e = -1 if way == 0 else 1
        put("Rail_Wagon", x, 0, 2, over=dict(Chevron=team))
        put("Rail_WagonArrows", x, 0, 2, way, over=dict(Chevron=team))
        put("Rail_LeverPad", x, 0, 219)
        put("Rail_Lever", x, 0, 221)
        put("Rail_Buffer", e * 2190, 0, 0, way, over=dict(Beam=team))
        put("Rail_Glyph_" + glyph, e * 2130, 0, 100, way, .95, dict(Beam=team))
        put("Rail_EndPaint", e * 2100, 0, 0, way, over=dict(Beam=team))
        put("Rail_EndBoard", e * 2520, 0, 0, way, over=dict(Beam=team))
        put("Rail_Glyph_" + glyph, e * 2480, 0, 475, way, 2.0, dict(Beam=team))
    for mesh, x, y, z, yaw in (("Shed", -900, -3100, 270, 90), ("Store", 1350, -3250, 270, 90), ("WaterTower", 2900, -1200, 0, 90), ("Signal", -300, 800, 0, 90), ("Lamp", 0, 800, 0, 90),
                               ("Fence", 500, 900, 0, 0), ("Bank", 1100, 700, 0, 0), ("BankEnd", 1700, 700, 0, 0)):
        put("Rail_" + mesh, x, y, z, yaw)
    for i, n in enumerate(("Ring", "Spikes", "Square", "Dashes", "Diamond", "Double")):
        put("Team_" + n, -1500 + 160 * i, 900, 2, folder="TeamMarkers", over=dict(Fill=("RailOrange", "RailBlue")[i % 2]))
