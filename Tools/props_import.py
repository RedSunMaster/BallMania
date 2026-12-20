"""Import the general prop packs (Tools/blender/assets/props_*.py) into Unreal. Run in the editor after

    "G:/Programs/Blender/blender.exe" --background --python Tools/blender/build_kit.py -- props_trees props_rocks ...

which writes the FBX files, manifest.json (slots, "collision") and props_materials.json (colours per MI). Then:

    exec(open("G:/Documents/Projects/BallMania/Tools/props_import.py").read()); await import_props()
    await import_props(packs=["props_trees"])        # one pack
    await import_props(names=["SM_Tree_Oak_A"])      # some meshes

Or run headless (with the editor closed):

    "G:/Programs/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" ^
        "G:/Documents/Projects/BallMania/BallMania.uproject" ^
        -ExecutePythonScript="G:/Documents/Projects/BallMania/Tools/props_import.py" ^
        -unattended -nop4 -nosplash -NullRHI

Meshes go to /Game/BallMania/Art/Stylised/Props/<pack>/ (kept apart from the older kit). Materials are MI_Kit_<Name>
instances of M_Kit_Master in Art/Stylised/Kit, made or updated from props_materials.json. Nanite is turned off on every
mesh (see docs/art-kit.md); meshes listed in a module's NO_COLLISION lose their collision. Safe to run again.
"""
import asyncio
import json
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
PROPS = "/Game/BallMania/Art/Stylised/Props"
ROOT = "G:/Documents/Projects/BallMania/Imports/Meshes/Kit/"


def _instance(name):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = "%s/MI_Kit_%s" % (KIT, name)
    mi = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(
        "MI_Kit_" + name, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, unreal.load_asset(KIT + "/M_Kit_Master"))
    return mi


def make_materials(only=None):
    lib = unreal.MaterialEditingLibrary
    colours = json.load(open(ROOT + "props_materials.json"))["colours"]
    made = 0
    for name, spec in colours.items():
        if only is not None and name not in only:
            continue
        colour, variation, glow, rough = spec[:4]
        glow_rgb = spec[4] if len(spec) > 4 else colour
        mi = _instance(name)
        lib.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*colour, 1.0))
        lib.set_material_instance_vector_parameter_value(mi, "EmissiveColor", unreal.LinearColor(*glow_rgb, 1.0))
        lib.set_material_instance_scalar_parameter_value(mi, "Variation", variation)
        lib.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", glow)
        lib.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
        made += 1
    return made


def prop_meshes(packs=None):
    manifest = json.load(open(ROOT + "manifest.json"))
    return [n for n, e in manifest.items() if e.get("module", "").startswith("props_")
            and (packs is None or e["module"] in packs)]


def _fbx_import_options():
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_textures = False
    opts.import_materials = False
    opts.import_as_skeletal = False
    opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    sm = opts.static_mesh_import_data
    sm.combine_meshes = True
    sm.auto_generate_collision = True
    sm.one_convex_hull_per_ucx = True
    sm.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    sm.vertex_color_import_option = unreal.VertexColorImportOption.REPLACE
    return opts


def _post_import_mesh(name, entry, folder, meshes):
    mesh = unreal.load_asset("%s/%s" % (folder, name))
    if mesh is None:
        unreal.log_error("PROPS_IMPORT_ERR: failed to load %s/%s" % (folder, name))
        return False
    missing_slots = []
    for slot, material in entry["slots"].items():
        idx = mesh.get_material_index(slot)
        if idx >= 0:
            mesh.set_material(idx, unreal.load_asset(material))
        else:
            missing_slots.append(slot)
    if missing_slots:
        unreal.log_warning("PROPS_IMPORT_WARN: %s missing slots %s" % (name, missing_slots))
    settings = meshes.get_nanite_settings(mesh)
    settings.enabled = False
    meshes.set_nanite_settings(mesh, settings, True)
    if not entry.get("collision", True):
        meshes.remove_collisions(mesh)
    else:
        body = mesh.get_editor_property("body_setup")
        if body is not None:
            body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return True


def import_props_sync(packs=None, names=None):
    manifest = json.load(open(ROOT + "manifest.json"))
    names = names or prop_meshes(packs)
    used = {p.rsplit("MI_Kit_", 1)[-1] for n in names for p in manifest[n]["slots"].values() if "MI_Kit_" in p}
    mat_count = make_materials(only=used)
    unreal.log("PROPS_IMPORT: saved %d materials" % mat_count)

    tools = unreal.AssetToolsHelpers.get_asset_tools()
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    opts = _fbx_import_options()

    by_pack = {}
    for n in names:
        by_pack.setdefault(manifest[n]["module"], []).append(n)

    done, failed = [], []
    no_col_warn = []
    for pack, pack_names in sorted(by_pack.items()):
        folder = "%s/%s" % (PROPS, pack)
        tasks = []
        for name in pack_names:
            t = unreal.AssetImportTask()
            t.filename = ROOT + name + ".fbx"
            t.destination_path = folder
            t.destination_name = name
            t.automated = True
            t.replace_existing = True
            t.save = False
            t.options = opts
            tasks.append(t)
        tools.import_asset_tasks(tasks)
        for name in pack_names:
            entry = manifest[name]
            if _post_import_mesh(name, entry, folder, meshes):
                done.append(name)
                mesh = unreal.load_asset("%s/%s" % (folder, name))
                col = meshes.get_simple_collision_count(mesh) + meshes.get_convex_collision_count(mesh)
                if entry.get("collision", True) and col == 0:
                    no_col_warn.append(name)
            else:
                failed.append(name)
        unreal.log("PROPS_IMPORT_PACK: %s %d/%d ok" % (pack, sum(1 for n in pack_names if n in done), len(pack_names)))

    unreal.log("PROPS_IMPORT_DONE: %d/%d imported, %d failed, %d materials, %d collision-expected-but-0: %s" % (
        len(done), len(names), len(failed), mat_count, len(no_col_warn), no_col_warn[:20]))
    return done


async def import_props(packs=None, names=None):
    manifest = json.load(open(ROOT + "manifest.json"))
    names = names or prop_meshes(packs)
    used = {p.rsplit("MI_Kit_", 1)[-1] for n in names for p in manifest[n]["slots"].values() if "MI_Kit_" in p}
    make_materials(only=used)
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    done = []
    for name in names:
        entry = manifest[name]
        folder = "%s/%s" % (PROPS, entry["module"])
        await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=folder, assetName=name,
                        sourceFile=ROOT + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                        bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
        if _post_import_mesh(name, entry, folder, meshes):
            done.append(name)
        await asyncio.sleep(0)
    return done


if __name__ == "__main__":
    import_props_sync()
