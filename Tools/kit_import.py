"""Import one kit module's meshes and make its new materials. Run in the editor (through its MCP server's Python)
after building the meshes:

    "G:/Programs/Blender/blender.exe" --background --python Tools/blender/build_kit.py -- beach telegraph
    exec(open("G:/Documents/Projects/BallMania/Tools/kit_import.py").read()); await import_kit("beach", "telegraph")
    await import_kit("beach", names=["SM_Beach_Castle"])     # some meshes only

Everything comes from the module itself (Tools/blender/assets/<module>.py), read as text, so there is no second
copy of the colours to keep in step:

  * EXTRA_COLOURS  new MI_Kit_<Name> instances of M_Kit_Master: name -> (linear colour, variation, glow strength,
                   roughness[, glow colour]). An optional VARIATION_SCALE dict sets VariationScale by name.
  * NO_COLLISION   meshes that lose their collision (scenery, markers, overlays).
  * COMPLEX        meshes a ball can touch: they collide with the visual mesh (complex as simple), Richard's rule of
                   20 December 2026.

Meshes go to /Game/BallMania/Art/Stylised/Kit; which meshes belong to a module comes from manifest.json ("module").
Nanite is turned off. Safe to run again: materials are updated and meshes reimported.
"""
import ast
import asyncio
import json
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
PROJECT = "G:/Documents/Projects/BallMania/"
ROOT = PROJECT + "Imports/Meshes/Kit/"


def module_data(module):
    """The literal EXTRA_COLOURS, VARIATION_SCALE, NO_COLLISION and COMPLEX of a Blender asset module."""
    tree = ast.parse(open(PROJECT + "Tools/blender/assets/%s.py" % module, encoding="utf-8").read())
    out = {"EXTRA_COLOURS": {}, "VARIATION_SCALE": {}, "NO_COLLISION": [], "COMPLEX": []}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id in out:
            out[node.targets[0].id] = ast.literal_eval(node.value)
    return out


def module_meshes(module):
    manifest = json.load(open(ROOT + "manifest.json"))
    return [n for n, e in manifest.items() if e.get("module") == module]


def _instance(name):
    path = "%s/MI_Kit_%s" % (KIT, name)
    master = unreal.load_asset(KIT + "/M_Kit_Master")
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        mi = unreal.load_asset(path)
        if mi.get_editor_property("parent") != master:
            raise RuntimeError("%s exists and isn't a kit instance: pick another name" % path)
        return mi
    mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "MI_Kit_" + name, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, master)
    return mi


def make_materials(module):
    lib = unreal.MaterialEditingLibrary
    data = module_data(module)
    for name, spec in data["EXTRA_COLOURS"].items():
        colour, variation, glow, rough = spec[:4]
        glow_rgb = spec[4] if len(spec) > 4 else colour
        mi = _instance(name)
        lib.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*colour, 1.0))
        lib.set_material_instance_vector_parameter_value(mi, "EmissiveColor", unreal.LinearColor(*glow_rgb, 1.0))
        lib.set_material_instance_scalar_parameter_value(mi, "Variation", variation)
        lib.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", glow)
        lib.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
        if name in data["VARIATION_SCALE"]:
            lib.set_material_instance_scalar_parameter_value(mi, "VariationScale", data["VARIATION_SCALE"][name])
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return list(data["EXTRA_COLOURS"])


async def import_kit(*modules, names=None):
    manifest = json.load(open(ROOT + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    done = []
    for module in modules:
        data = module_data(module)
        make_materials(module)
        for name in module_meshes(module):
            if names and name not in names:
                continue
            # check the materials before importing, so a bad path never leaves a half-set mesh behind
            mats = {}
            for slot, material in manifest[name]["slots"].items():
                mats[slot] = unreal.load_asset(material)
                if not mats[slot]:
                    raise RuntimeError("%s: no material %s" % (name, material))
            await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name,
                            sourceFile=ROOT + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                            bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
            mesh = unreal.load_asset("%s/%s" % (KIT, name))
            for slot, mat in mats.items():
                idx = mesh.get_material_index(slot)
                if idx < 0:
                    unreal.log_warning("KIT_IMPORT: %s has no slot %s" % (name, slot))
                else:
                    mesh.set_material(idx, mat)
            settings = meshes.get_nanite_settings(mesh)
            settings.enabled = False
            meshes.set_nanite_settings(mesh, settings, True)
            if name in data["NO_COLLISION"]:
                meshes.remove_collisions(mesh)
            elif name in data["COMPLEX"]:
                body = mesh.get_editor_property("body_setup")
                body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            unreal.EditorAssetLibrary.save_loaded_asset(mesh)
            done.append(name)
            await asyncio.sleep(0)
    return done
