"""Import the ball customisation assets. Run in the editor after:

    blender --background --python Tools/blender/build_kit.py -- hats pedestal     (hat meshes, station palette, the stage pedestal)
    blender --background --python Tools/blender/hat_icons.py             (hat icons for the menu)
    python Tools/ball_patterns.py                                        (pattern masks)

then, in execute_python:

    exec(open("G:/Documents/Projects/BallMania/Tools/customise_import.py").read()); await import_customise()

Safe to run again: everything is reimported in place.
"""
import json
import os
import unreal

PROJECT = "G:/Documents/Projects/BallMania/"
KIT = "/Game/BallMania/Art/Stylised/Kit"
MESH_SRC = PROJECT + "Imports/Meshes/Kit/"
ICON_SRC = PROJECT + "Imports/UI/Hats/"
ICON_DEST = "/Game/BallMania/UI/Customise/Hats"
PATTERN_SRC = PROJECT + "Imports/Textures/Patterns/"
PATTERN_DEST = "/Game/BallMania/Art/Stylised/Patterns"


def _import_pngs(src, dest):
    tasks = []
    for name in sorted(os.listdir(src)):
        if not name.lower().endswith(".png"):
            continue
        t = unreal.AssetImportTask()
        t.filename = src + name
        t.destination_path = dest
        t.destination_name = os.path.splitext(name)[0]
        t.automated = True
        t.replace_existing = True
        t.save = False
        tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    return [unreal.load_asset(t.destination_path + "/" + t.destination_name) for t in tasks]


def import_textures():
    for tex in _import_pngs(ICON_SRC, ICON_DEST):
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        # mips + trilinear: the 256 px icons are drawn at about 70 px (docs/unreal/conventions-and-resources.md#ui-style)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
        tex.set_editor_property("filter", unreal.TextureFilter.TF_TRILINEAR)
        tex.set_editor_property("never_stream", True)
        unreal.EditorAssetLibrary.save_loaded_asset(tex)
    for tex in _import_pngs(PATTERN_SRC, PATTERN_DEST):
        # one channel, linear: M_Ball reads it as a mask and sharpens the soft edge itself
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("address_x", unreal.TextureAddress.TA_WRAP)
        tex.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
        unreal.EditorAssetLibrary.save_loaded_asset(tex)


async def import_meshes():
    manifest = json.load(open(MESH_SRC + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    names = [n for n in manifest if n.startswith("SM_Hat_")] + ["SM_Station_Palette", "SM_Customise_Pedestal"]
    for name in names:
        await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name,
                        sourceFile=MESH_SRC + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                        bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
        mesh = unreal.load_asset("%s/%s" % (KIT, name))
        for slot, material in manifest[name]["slots"].items():
            mesh.set_material(mesh.get_material_index(slot), unreal.load_asset(material))
        settings = meshes.get_nanite_settings(mesh)
        settings.enabled = False
        meshes.set_nanite_settings(mesh, settings, True)
        meshes.remove_collisions(mesh)                      # cosmetic: nothing collides with a hat
        body = mesh.get_editor_property("body_setup")
        if body:
            body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return names


async def import_customise():
    import_textures()
    return await import_meshes()
