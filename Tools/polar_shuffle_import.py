"""Run await import_fjord() in editor Python after the locked Blender build."""
import asyncio
import json
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
ROOT = "G:/Documents/Projects/BallMania/Imports/Meshes/Kit/"

COLOURS = {
    'IceSnow': ((.72,.81,.92),.06,0,.8), 'IceSheet': ((.6,.85,.95),.03,0,.25),
    'IceBand1': ((.22,.51,.89),0,0,.35), 'IceBand2': ((.09,.62,.56),0,0,.35),
    'IceBand3': ((.48,.28,.84),0,0,.35), 'IceBerg': ((.75,.88,1),.07,.15,.5),
    'IceRock': ((.27,.265,.28),.1,0,.9), 'IceSea': ((.025,.09,.18),.05,.16,.55)}

NO_COLLISION = {'SM_Fjord_'+s for s in 'BandsLong BandsShort FlagPole Pennant Bank Sea Cliff Berg Chunk Stone'.split()}
def fjord_meshes(prefix="SM_Fjord_"):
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
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)


async def import_fjord(names=None):
    if unreal.EditorLevelLibrary.get_pie_worlds(False): raise RuntimeError("PIE running")
    make_materials()
    manifest = json.load(open(ROOT + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    done = []
    for name in names or fjord_meshes():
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
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        done.append(name)
        await asyncio.sleep(0)
    return done




