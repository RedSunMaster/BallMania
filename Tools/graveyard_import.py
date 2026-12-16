"""Make the graveyard's materials and import its kit meshes. Run in the editor after build_kit.py -- graveyard:

    exec(open("G:/Documents/Projects/BallMania/Tools/graveyard_import.py").read()); await import_graveyard()

Safe to run again: materials are updated and meshes reimported.
"""
import json
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
ROOT = "G:/Documents/Projects/BallMania/Imports/Meshes/Kit/"

# name: (linear colour, variation, glow strength, roughness). The map is lit by a dim moon, so everything
# glows a little in its own colour or the sides facing away from the moon go black.
COLOURS = {
    "GraveGrass": ((0.045, 0.16, 0.075), 0.22, 0.35, 1.0),
    "GraveGrassDark": ((0.028, 0.095, 0.06), 0.25, 0.3, 1.0),
    "GraveDirt": ((0.13, 0.085, 0.06), 0.2, 0.3, 1.0),
    "GraveDirtDark": ((0.06, 0.04, 0.035), 0.15, 0.25, 1.0),
    "GraveStone": ((0.36, 0.39, 0.46), 0.14, 0.35, 0.9),
    "GraveStoneDark": ((0.17, 0.19, 0.26), 0.14, 0.35, 0.9),
    "GraveMoss": ((0.10, 0.30, 0.09), 0.2, 0.4, 1.0),
    "GraveIron": ((0.025, 0.028, 0.045), 0.05, 0.5, 0.55),
    "GraveBark": ((0.055, 0.045, 0.06), 0.15, 0.5, 1.0),
}
GLOW = ((1.0, 0.5, 0.12), 9.0)          # lamp glass: colour and glow strength
MESHES = ["SM_Grave_Ground", "SM_Grave_Fence", "SM_Grave_Pillar", "SM_Grave_Gate", "SM_Grave_Stone_Round",
          "SM_Grave_Stone_Cross", "SM_Grave_Stone_Slab", "SM_Grave_Stone_Tomb", "SM_Grave_Stone_Obelisk",
          "SM_Grave_Lantern", "SM_Grave_Tree", "SM_Grave_Mound"]
NO_COLLISION = ["SM_Grave_Tree", "SM_Grave_Mound"]      # scenery: the import would wrap one hull round each


def _instance(name):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = "%s/MI_Kit_%s" % (KIT, name)
    mi = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(
        "MI_Kit_" + name, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, unreal.load_asset(KIT + "/M_Kit_Master"))
    return mi


def make_materials():
    lib = unreal.MaterialEditingLibrary
    for name, (colour, variation, glow, rough) in COLOURS.items():
        mi = _instance(name)
        rgb = unreal.LinearColor(*colour, 1.0)
        lib.set_material_instance_vector_parameter_value(mi, "Color", rgb)
        lib.set_material_instance_vector_parameter_value(mi, "EmissiveColor", rgb)
        lib.set_material_instance_scalar_parameter_value(mi, "Variation", variation)
        lib.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", glow)
        lib.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
    mi = _instance("GraveGlow")
    rgb = unreal.LinearColor(*GLOW[0], 1.0)
    lib.set_material_instance_vector_parameter_value(mi, "Color", rgb)
    lib.set_material_instance_vector_parameter_value(mi, "EmissiveColor", rgb)
    lib.set_material_instance_scalar_parameter_value(mi, "Variation", 0.0)
    lib.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", GLOW[1])
    lib.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)


async def import_graveyard():
    make_materials()
    manifest = json.load(open(ROOT + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for name in MESHES:
        await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name,
                        sourceFile=ROOT + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                        bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
        mesh = unreal.load_asset("%s/%s" % (KIT, name))
        for slot, material in manifest[name]["slots"].items():
            mesh.set_material(mesh.get_material_index(slot), unreal.load_asset(material))
        settings = meshes.get_nanite_settings(mesh)
        settings.enabled = False
        meshes.set_nanite_settings(mesh, settings, True)
        if name in NO_COLLISION:
            meshes.remove_collisions(mesh)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        await asyncio.sleep(0)
