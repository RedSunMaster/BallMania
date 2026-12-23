"""Make Lightning Rod's materials and import its storm kit meshes. Run in the editor (through its MCP server's
Python, like magma_import.py) after building the meshes:

    blender --background --python Tools/blender/build_kit.py -- storm
    exec(open("G:/Documents/Projects/BallMania/Tools/lightning_rod_import.py").read()); await import_storm()

The Olympus look (Tools/blender/assets/olympus.py) is imported the same way with `await import_olympus()`, and the
height rework's pits, lifts and scorch mark (Tools/blender/assets/olympus_pits.py) with `await import_pits()`.

Safe to run again: materials are updated and meshes reimported. See docs/minigames/lightning-rod.md (Art).
"""
import asyncio
import json
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
ROOT = "G:/Documents/Projects/BallMania/Imports/Meshes/Kit/"

# Same values as EXTRA_COLOURS in Tools/blender/assets/storm.py (which only drives the Blender previews).
# name: (linear colour, variation, glow strength, roughness[, glow colour])
COLOURS = {
    "StormCloud": ((0.82, 0.8, 0.92), 0.15, 0.1, 1.0),
    "StormCloudDark": ((0.08, 0.05, 0.14), 0.12, 0.15, 1.0),
    "StormBandLow": ((0.5, 0.48, 0.6), 0.1, 0.05, 1.0),
    "StormBandMid": ((0.45, 0.65, 0.95), 0.08, 0.08, 1.0),
    "StormBolt": ((1.0, 0.8, 0.2), 0.0, 4.0, 1.0, (1.0, 0.55, 0.08)),
    # Olympus look: same values as EXTRA_COLOURS in Tools/blender/assets/olympus.py
    "OlympusMarble": ((0.86, 0.84, 0.8), 0.1, 0.0, 0.8),
    "OlympusMarbleDark": ((0.58, 0.57, 0.62), 0.1, 0.0, 0.8),
    "OlympusRock": ((0.33, 0.27, 0.3), 0.18, 0.0, 1.0),
    "OlympusPool": ((0.2, 0.62, 0.8), 0.05, 0.2, 0.3),
    "OlympusSun": ((1.0, 0.86, 0.35), 0.03, 0.6, 0.5, (1.0, 0.75, 0.25)),
    "OlympusCloud": ((0.95, 0.95, 1.0), 0.06, 0.55, 1.0),
    "OlympusCloudShade": ((0.8, 0.8, 0.95), 0.08, 0.35, 1.0),
    "OlympusFlame": ((1.0, 0.4, 0.05), 0.0, 5.0, 1.0, (1.0, 0.35, 0.04)),
    "OlympusFlameCore": ((1.0, 0.85, 0.3), 0.0, 6.0, 1.0, (1.0, 0.8, 0.25)),
    "OlympusEmber": ((0.5, 0.12, 0.03), 0.1, 1.5, 1.0, (1.0, 0.3, 0.05)),
    "OlympusRoof": ((0.62, 0.2, 0.1), 0.12, 0.0, 1.0),
    # height rework (Tools/blender/assets/olympus_pits.py)
    "StormScorch": ((0.035, 0.03, 0.045), 0.08, 0.0, 1.0),
    # peaks rework (Tools/blender/assets/olympus_peaks.py): one colour pair per pay band
    "OlympusBand1": ((0.42, 0.64, 0.95), 0.06, 0.06, 0.8),
    "OlympusBand1Lite": ((0.56, 0.74, 0.97), 0.06, 0.06, 0.8),
    "OlympusBand2": ((0.6, 0.48, 0.93), 0.06, 0.06, 0.8),
    "OlympusBand2Lite": ((0.72, 0.62, 0.96), 0.06, 0.06, 0.8),
    "OlympusBand3": ((0.95, 0.47, 0.62), 0.06, 0.06, 0.8),
    "OlympusBand3Lite": ((0.98, 0.63, 0.74), 0.06, 0.06, 0.8),
    # Clockwork Square (Tools/blender/assets/clockwork_square.py)
    "SquareCobble": ((0.13, 0.17, 0.28), 0.14, 0.0, 1.0),
    "SquareCobbleLite": ((0.19, 0.24, 0.37), 0.14, 0.0, 1.0),
    "SquarePay1": ((0.1, 0.42, 0.62), 0.1, 0.03, 1.0),
    "SquarePay2": ((0.42, 0.24, 0.68), 0.1, 0.03, 1.0),
    "SquarePay3": ((0.72, 0.13, 0.12), 0.1, 0.03, 1.0),
    "SquareWall": ((0.42, 0.38, 0.42), 0.18, 0.0, 1.0),
    "SquareWallDark": ((0.22, 0.2, 0.26), 0.18, 0.0, 1.0),
    "SquareKerb": ((0.7, 0.64, 0.56), 0.1, 0.0, 1.0),
    "SquareHill": ((0.07, 0.17, 0.13), 0.18, 0.0, 1.0),
}
# Visual only: the game uses its own invisible walls, and these never block a ball.
NO_COLLISION = ["SM_Storm_Thunderhead", "SM_Storm_Bolt", "SM_Storm_RodMarker", "SM_Storm_Spark", "SM_Storm_Pylon",
                "SM_Olympus_Meander", "SM_Olympus_Flame", "SM_Olympus_CloudBankA", "SM_Olympus_CloudBankB",
                "SM_Olympus_CloudTower", "SM_Olympus_Islet", "SM_Olympus_Temple", "SM_Olympus_Cypress",
                "SM_Olympus_MeanderPits", "SM_Storm_Scorch"]
# Richard's rule (20 December 2026): everything a ball can touch collides with its visual mesh, not a hull.
COMPLEX = ["SM_Storm_Base", "SM_Storm_Terrace", "SM_Storm_Ramp", "SM_Storm_Step", "SM_Storm_Dome", "SM_Storm_DomeLarge",
           "SM_Olympus_Base", "SM_Olympus_Terrace", "SM_Olympus_Ramp", "SM_Olympus_Step", "SM_Olympus_Dome",
           "SM_Olympus_DomeLarge", "SM_Olympus_Column", "SM_Olympus_ColumnBroken", "SM_Olympus_Arch",
           "SM_Olympus_Brazier", "SM_Olympus_BasePits", "SM_Olympus_Lift", "SM_Olympus_Peaks", "SM_Square_Arena", "SM_Square_Tower"]


def storm_meshes(prefix="SM_Storm_"):
    manifest = json.load(open(ROOT + "manifest.json"))
    return [n for n in manifest if n.startswith(prefix)]


def _instance(name):
    path = "%s/MI_Kit_%s" % (KIT, name)
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        mi = unreal.load_asset(path)
        if mi.get_editor_property("parent") != unreal.load_asset(KIT + "/M_Kit_Master"):
            raise RuntimeError("%s exists and isn't a kit instance: pick another name" % path)
        return mi
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi = tools.create_asset("MI_Kit_" + name, KIT, unreal.MaterialInstanceConstant,
                            unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, unreal.load_asset(KIT + "/M_Kit_Master"))
    return mi


def make_materials():
    lib = unreal.MaterialEditingLibrary
    for name, spec in COLOURS.items():
        colour, variation, glow, rough = spec[:4]
        glow_rgb = spec[4] if len(spec) > 4 else colour
        mi = _instance(name)
        lib.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*colour, 1.0))
        lib.set_material_instance_vector_parameter_value(mi, "EmissiveColor", unreal.LinearColor(*glow_rgb, 1.0))
        lib.set_material_instance_scalar_parameter_value(mi, "Variation", variation)
        lib.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", glow)
        lib.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
        if name == "StormCloud":
            lib.set_material_instance_scalar_parameter_value(mi, "VariationScale", 300.0)
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)


async def import_storm(names=None):
    make_materials()
    manifest = json.load(open(ROOT + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    done = []
    for name in names or storm_meshes():
        await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name,
                        sourceFile=ROOT + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                        bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
        mesh = unreal.load_asset("%s/%s" % (KIT, name))
        for slot, material in manifest[name]["slots"].items():
            idx = mesh.get_material_index(slot)
            if idx >= 0:
                mat = unreal.load_asset(material)
                if not mat:
                    raise RuntimeError("%s: no material %s" % (name, material))
                mesh.set_material(idx, mat)
        settings = meshes.get_nanite_settings(mesh)
        settings.enabled = False
        meshes.set_nanite_settings(mesh, settings, True)
        if name in NO_COLLISION:
            meshes.remove_collisions(mesh)
        if name in COMPLEX:
            body = mesh.get_editor_property("body_setup")
            body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        done.append(name)
        await asyncio.sleep(0)
    return done


async def import_olympus(names=None):
    return await import_storm(names or storm_meshes("SM_Olympus_"))


PITS = ["SM_Olympus_BasePits", "SM_Olympus_MeanderPits", "SM_Olympus_Lift", "SM_Storm_Scorch"]


async def import_pits():
    """The 22 December 2026 height rework. Refuses during PIE (an import then can give a mesh with no sections)."""
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop PIE before importing")
    done = await import_storm(PITS)
    for name in done:
        mesh = unreal.load_asset("%s/%s" % (KIT, name))
        if mesh.get_num_sections(0) == 0:
            raise RuntimeError("%s imported with no sections: import it again outside PIE" % name)
    return done


async def import_peaks():
    """The 22 December 2026 peaks rework (Tools/blender/assets/olympus_peaks.py). Refuses during PIE."""
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop PIE before importing")
    done = await import_storm(["SM_Olympus_Peaks"])
    mesh = unreal.load_asset(KIT + "/SM_Olympus_Peaks")
    if mesh.get_num_sections(0) == 0:
        raise RuntimeError("SM_Olympus_Peaks imported with no sections: import it again outside PIE")
    return done


async def import_square():
    """The Clockwork Square map's meshes (Tools/blender/assets/clockwork_square.py). Refuses during PIE."""
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop PIE before importing")
    done = await import_storm(["SM_Square_Arena", "SM_Square_Tower"])
    for name in done:
        if unreal.load_asset("%s/%s" % (KIT, name)).get_num_sections(0) == 0:
            raise RuntimeError("%s imported with no sections: import it again outside PIE" % name)
    return done
