"""Make Bowling's materials and import its kit meshes. Run in the editor after build_kit.py -- bowling:

    exec(open("G:/Documents/Projects/BallMania/Tools/bowling_import.py").read()); await import_bowling()

Safe to run again: materials are updated and meshes reimported.
"""
import json
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
ROOT = "G:/Documents/Projects/BallMania/Imports/Meshes/Kit/"

# name: (linear colour, variation, glow strength, roughness)
COLOURS = {
    "PinWhite": ((0.85, 0.83, 0.78), 0.02, 0.22, 0.4),
    "PinRed": ((0.65, 0.02, 0.02), 0.02, 0.2, 0.4),
    "Hole": ((0.012, 0.008, 0.02), 0.0, 0.0, 1.0),
    "Approach": ((0.56, 0.37, 0.17), 0.06, 0.16, 0.4),
    "Lane": ((0.72, 0.48, 0.22), 0.05, 0.14, 0.25),
    "LaneAlt": ((0.66, 0.42, 0.18), 0.05, 0.14, 0.25),
    "Gutter": ((0.07, 0.09, 0.13), 0.03, 0.05, 0.6),
    "Kerb": ((0.36, 0.40, 0.46), 0.03, 0.12, 0.6),
    "Mark": ((0.20, 0.07, 0.02), 0.0, 0.0, 0.6),
    "Rail": ((0.55, 0.56, 0.62), 0.03, 0.15, 0.35),
    "Arrow": ((1.0, 0.12, 0.35), 0.0, 1.0, 1.0),
    "Cream": ((0.85, 0.72, 0.50), 0.05, 0.15, 0.8),
    "Carpet": ((0.03, 0.10, 0.28), 0.12, 0.2, 1.0),
    "Speck": ((0.75, 0.80, 0.85), 0.0, 0.3, 1.0),
    "Wall": ((0.72, 0.62, 0.45), 0.03, 0.35, 1.0),
    "Wood": ((0.30, 0.14, 0.05), 0.12, 0.15, 0.7),
    "Ceiling": ((0.66, 0.70, 0.78), 0.0, 0.62, 1.0),
    "Light": ((1.0, 0.95, 0.82), 0.0, 1.6, 1.0),
    "Sky": ((0.22, 0.55, 0.92), 0.06, 0.8, 1.0),
    "Cloud": ((0.92, 0.95, 1.0), 0.0, 0.8, 1.0),
    "Frame": ((0.78, 0.80, 0.84), 0.02, 0.28, 0.5),
    "Red": ((0.72, 0.05, 0.05), 0.03, 0.3, 0.6),
    "Blue": ((0.03, 0.24, 0.72), 0.03, 0.3, 0.6),
    "Green": ((0.08, 0.48, 0.14), 0.03, 0.3, 0.6),
    "Yellow": ((0.90, 0.55, 0.02), 0.03, 0.3, 0.6),
    "PitBack": ((0.02, 0.05, 0.16), 0.05, 0.3, 1.0),
    "Screen": ((0.015, 0.03, 0.09), 0.0, 0.4, 0.4),
}
MESHES = ["SM_Bowling_Pin", "SM_Bowling_Ball", "SM_Bowling_Lane", "SM_Bowling_Return", "SM_Bowling_Arrow",
          "SM_Bowling_Room",
          "SM_Bowling_HatParty", "SM_Bowling_HatCap", "SM_Bowling_HatTop"]


def make_materials():
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    lib = unreal.MaterialEditingLibrary
    parent = unreal.load_asset(KIT + "/M_Kit_Master")
    for name, (colour, variation, glow, rough) in COLOURS.items():
        path = "%s/MI_Kit_Bowl_%s" % (KIT, name)
        mi = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(
            "MI_Kit_Bowl_" + name, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        lib.set_material_instance_parent(mi, parent)
        rgb = unreal.LinearColor(*colour, 1.0)
        lib.set_material_instance_vector_parameter_value(mi, "Color", rgb)
        lib.set_material_instance_vector_parameter_value(mi, "EmissiveColor", rgb)
        lib.set_material_instance_scalar_parameter_value(mi, "Variation", variation)
        lib.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", glow)
        lib.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)


async def import_bowling():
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
        if name == "SM_Bowling_Ball":
            # a true sphere only: the hull the import generates makes the ball hop
            meshes.remove_collisions(mesh)
            meshes.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.SPHERE)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        await asyncio.sleep(0)
