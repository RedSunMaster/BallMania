"""Import the board's cookie shard art (Imports/Board/Shards, see HANDOVER.md there). Run in the editor's Python
(not playing), e.g. python Tools/board/mcp.py py Tools/cookie_shard_import.py, after
    & G:/Programs/Blender/blender.exe -b --python-exit-code 1 -P Tools/blender/assets/cookie_shards.py

Makes MI_Kit_CookieShard_<slot> instances of M_Kit_Master, imports SM_Board_CookieShard_A/B/C/Crumb into the kit
folder (flat normals, no Nanite, no collision, materials by slot name) and the HUD icon /Game/BallMania/UI/Style/
T_CookieShard, plus the crumb icon T_BoardCrumbs (Tools/blender/crumb_icon.py, the board HUD's crumbs since 22 December 2026) and an unused jar icon T_BoardJar (Tools/blender/jar_icon.py). Safe to run again. The shard burst (board_setup.shard_burst) and the HUD (board_hud.py) use them.
"""
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
SRC = "G:/Documents/Projects/BallMania/Imports/Board/Shards/"
STYLE = "/Game/BallMania/UI/Style"
SLOTS = {"Dough": "FFB745", "Toast": "C05A20", "Break": "FFDA83", "Chocolate": "401B24", "Glaze": "874036"}
MESHES = ["SM_Board_CookieShard_A", "SM_Board_CookieShard_B", "SM_Board_CookieShard_C", "SM_Board_CookieShard_Crumb"]


def _linear(hexcode):
    """sRGB hex to linear, as the colour picker does for typed hex."""
    def ch(i):
        v = int(hexcode[i:i + 2], 16) / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return unreal.LinearColor(ch(0), ch(2), ch(4), 1.0)


def materials():
    lib = unreal.MaterialEditingLibrary
    master = unreal.load_asset(KIT + "/M_Kit_Master")
    out = {}
    for slot, hexcode in SLOTS.items():
        name = "MI_Kit_CookieShard_" + slot
        path = KIT + "/" + name
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            mi = unreal.load_asset(path)
        else:
            mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                name, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            lib.set_material_instance_parent(mi, master)
        c = _linear(hexcode)
        lib.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(c.r, c.g, c.b, 1.0))
        lib.set_material_instance_vector_parameter_value(mi, "EmissiveColor", unreal.LinearColor(c.r, c.g, c.b, 1.0))
        lib.set_material_instance_scalar_parameter_value(mi, "Variation", 0.025)
        lib.set_material_instance_scalar_parameter_value(mi, "EmissiveStrength", 0.12)
        lib.set_material_instance_scalar_parameter_value(mi, "Roughness", 0.75)
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
        out[slot] = mi
    return out


async def meshes(mats):
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    report = {}
    for name in MESHES:
        await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name,
                        sourceFile=SRC + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                        bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
        mesh = unreal.load_asset(KIT + "/" + name)
        slots = []
        for slot, mi in mats.items():
            idx = mesh.get_material_index(slot)
            if idx >= 0:
                mesh.set_material(idx, mi)
                slots.append(slot)
        settings = sub.get_nanite_settings(mesh)
        settings.enabled = False
        sub.set_nanite_settings(mesh, settings, True)
        sub.remove_collisions(mesh)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        box = mesh.get_bounding_box()
        report[name] = dict(slots=slots, sections=mesh.get_num_sections(0), verts=sub.get_number_verts(mesh, 0),
                            size=[round(box.max.x - box.min.x, 1), round(box.max.y - box.min.y, 1),
                                  round(box.max.z - box.min.z, 1)])
    return report


def icon(name):
    task = unreal.AssetImportTask()
    task.filename = SRC + name + "_256.png"
    task.destination_path = STYLE
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = unreal.load_asset(STYLE + "/" + name)
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    # mips + trilinear so the icon stays smooth when drawn small (docs/unreal/conventions-and-resources.md#ui-style)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
    tex.set_editor_property("filter", unreal.TextureFilter.TF_TRILINEAR)
    tex.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
    tex.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
    tex.set_editor_property("never_stream", True)
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    return [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()]


async def run():
    mats = materials()
    report = await meshes(mats)
    report["icons"] = [icon("T_CookieShard"), icon("T_BoardJar"), icon("T_BoardCrumbs")]
    return report


await run()
