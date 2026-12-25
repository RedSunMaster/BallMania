"""Editor MCP Python, Play stopped: exec this file, then
    check_names()                 # first time only: nothing of these names exists yet
    make_materials()              # the MI_Kit_DryDock* instances of M_Kit_Master; names=[...] for some of them
    await import_drydock()        # the SM_DryDock_* and SM_Marker_You* meshes; names=[...] for some of them
Nanite off, only the floor collides, saves its own assets by name. Run again, it puts every colour back:
name only what you want. Colours live in COLOURS in
Tools/blender/assets/drydock.py, meshes and slots in the manifest that build_kit.py writes."""
import ast
import asyncio
import json
import unreal

PROJECT = "G:/Documents/Projects/BallMania/"
KIT = "/Game/BallMania/Art/Stylised/Kit"
ROOT = PROJECT + "Imports/Meshes/Kit/"
COLLIDES = {"SM_DryDock_Floor"}
UNUSED = ("SM_DryDock_CrateBand", "SM_DryDock_WallNumbered")     # built but not in the map: numbers mean points, so they stay out


def colours():
    """{name: (colour, variation, glow, roughness)}, read from the Blender module without running it."""
    for node in ast.parse(open(PROJECT + "Tools/blender/assets/drydock.py", encoding="utf8").read()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "COLOURS":
            used = {m.split("MI_Kit_")[1] for e in entries().values() for m in e["slots"].values()}
            return {n: c for n, c in ast.literal_eval(node.value).items() if n in used or n.startswith(("DryDockCrate", "DryDockLine"))}
    raise RuntimeError("No COLOURS in drydock.py")


def entries():
    return {n: e for n, e in json.load(open(ROOT + "manifest.json")).items() if e.get("module") == "drydock" and not n.startswith(UNUSED)}


def _stopped():
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop Play first")


def check_names():
    paths = ["%s/%s" % (KIT, n) for n in entries()] + ["%s/MI_Kit_%s" % (KIT, n) for n in colours()]
    taken = [p for p in paths if unreal.EditorAssetLibrary.does_asset_exist(p)]
    if taken:
        raise RuntimeError("Already there (fine if this script made them): " + ", ".join(taken))
    return "%d names free" % len(paths)


def _save(asset):
    if not unreal.EditorAssetLibrary.save_loaded_asset(asset):
        raise RuntimeError("Not saved: " + asset.get_path_name())


def make_materials(names=None):
    _stopped()
    lib, master = unreal.MaterialEditingLibrary, unreal.load_asset(KIT + "/M_Kit_Master")
    todo = {n: c for n, c in colours().items() if names is None or n in names}
    for name, (colour, variation, glow, rough) in todo.items():
        path = "%s/MI_Kit_%s" % (KIT, name)
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            mi = unreal.load_asset(path)
            if mi.get_editor_property("parent") != master:
                raise RuntimeError(path + " exists and isn't a kit instance: pick another name")
        else:
            mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_Kit_" + name, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            lib.set_material_instance_parent(mi, master)
        for key in ("Color", "EmissiveColor"):
            lib.set_material_instance_vector_parameter_value(mi, key, unreal.LinearColor(*colour, 1.0))
        for key, value in dict(Variation=variation, EmissiveStrength=glow, Roughness=rough).items():
            lib.set_material_instance_scalar_parameter_value(mi, key, value)
        lib.update_material_instance(mi)
        _save(mi)
    return len(todo)


async def import_drydock(names=None):
    _stopped()
    todo, done = entries(), []
    missing = sorted({m for e in todo.values() for m in e["slots"].values() if not unreal.EditorAssetLibrary.does_asset_exist(m)})
    if missing:
        raise RuntimeError("make_materials() first. Missing: " + ", ".join(missing))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for name in names or sorted(todo):
        await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name,  # noqa: F821 (the editor's MCP provides it)
                        sourceFile=ROOT + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                        bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
        mesh = unreal.load_asset("%s/%s" % (KIT, name))
        if not mesh or not mesh.get_num_sections(0):
            raise RuntimeError(name + " came in empty: import it again")
        for slot, material in todo[name]["slots"].items():
            idx = mesh.get_material_index(slot)
            if idx < 0:
                raise RuntimeError("%s has no slot %s" % (name, slot))
            mesh.set_material(idx, unreal.load_asset(material))
        settings = meshes.get_nanite_settings(mesh)
        settings.enabled = False
        meshes.set_nanite_settings(mesh, settings, True)
        if name not in COLLIDES:
            meshes.remove_collisions(mesh)
        _save(mesh)
        done.append(name)
        await asyncio.sleep(0)
    return done
