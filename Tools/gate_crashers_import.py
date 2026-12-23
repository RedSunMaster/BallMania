"""Editor MCP Python, PIE stopped. await import_castle() for the bridge, gate and towers (Tools/blender/assets/castle.py),
await import_env() for the scenery (gate_crashers_env.py), env_gallery() for its KitGallery bay."""
import asyncio
import json
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
GATE = "/Game/BallMania/Minigames/GateCrashers/MI_GC_"
ROOT = "G:/Documents/Projects/BallMania/Imports/Meshes/Kit/"
COLOURS = {
    "CastleStone": ((.47,.36,.24),.15,0,1),
    "CastleStoneDark": ((.27,.2,.135),.12,.1,1),
    "CastleRoof": ((.2,.28,.45),.12,0,.9),
    "CastleTrim": ((.85,.105,.018),.08,.12,.8),
    "CastleMoat": ((.08,.32,.3),.14,0,.4),
}


# Scenery colours: colour, variation, patch size, glow. Court and StonePale are the ground and wall seen through the gate's
# openings: they are often in shade, so they glow a little to keep the openings pale. The greens are softer than the shared ones.
ENV_COLOURS = {
    "CastleGravel": ((.62,.51,.37),.08,260,0), "CastleCourt": ((.62,.52,.385),.06,300,.25),
    "CastleStonePale": ((.64,.55,.42),.04,400,.3), "CastleStoneFar": ((.54,.46,.365),.1,200,.08),
    "CastleGrass": ((.13,.235,.06),.1,300,0), "CastleGrassDark": ((.075,.15,.045),.1,300,0),
    "CastleLeaf": ((.06,.17,.045),.12,170,0), "CastleLeafLight": ((.13,.26,.06),.12,170,0),
    "CastleHill": ((.33,.42,.27),.08,600,.05), "CastleHillShade": ((.25,.335,.21),.08,600,.05),
}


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
        if name == "CastleStone":
            lib.set_material_instance_scalar_parameter_value(mi, "VariationScale", 120.0)
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)


async def import_castle():
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop PIE first")
    make_materials()
    manifest = json.load(open(ROOT + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    done = []
    for name in sorted(n for n in manifest if n.startswith("SM_GC_")):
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
        if "Frame" in name or "Portcullis" in name:   # the moving gate can turn see-through
            for slot, own in dict(Body="Timber", Spike="Iron", Iron="Iron", Trim="Trim", Rim="Rim").items():
                idx = mesh.get_material_index(slot)
                if idx >= 0:
                    mat = unreal.load_asset(GATE + own)
                    if not mat:
                        raise RuntimeError("Make the MI_GC_* materials first")
                    mesh.set_material(idx, mat)
        settings = meshes.get_nanite_settings(mesh)
        settings.enabled = False
        meshes.set_nanite_settings(mesh, settings, True)
        if name not in ("SM_GC_BridgeDeck","SM_GC_Parapet"):
            meshes.remove_collisions(mesh)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        done.append(name)
        await asyncio.sleep(0)
    return done


async def import_env():
    """The eleven SM_GCE_* scenery meshes and their ten colours. Nothing here collides."""
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop PIE first")
    lib = unreal.MaterialEditingLibrary
    for name, (colour, variation, size, glow) in ENV_COLOURS.items():
        mi = _instance(name)
        for key in ("Color", "EmissiveColor"):
            lib.set_material_instance_vector_parameter_value(mi, key, unreal.LinearColor(*colour, 1.0))
        for key, value in dict(Variation=variation, VariationScale=size, Roughness=1.0, EmissiveStrength=glow).items():
            lib.set_material_instance_scalar_parameter_value(mi, key, value)
        lib.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
    manifest = json.load(open(ROOT + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    done = []
    for name in sorted(n for n, e in manifest.items() if e.get("module") == "gate_crashers_env"):
        await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name,
                        sourceFile=ROOT + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                        bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
        mesh = unreal.load_asset("%s/%s" % (KIT, name))
        for slot, material in manifest[name]["slots"].items():
            idx, mat = mesh.get_material_index(slot), unreal.load_asset(material)
            if idx < 0 or not mat:
                raise RuntimeError("%s: no slot %s or material %s" % (name, slot, material))
            mesh.set_material(idx, mat)
        settings = meshes.get_nanite_settings(mesh)
        settings.enabled = False
        meshes.set_nanite_settings(mesh, settings, True)
        meshes.remove_collisions(mesh)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        done.append(name)
        await asyncio.sleep(0)
    return done


def env_gallery(x=256000., y=6200., z=1500.):
    """Rebuild only Gallery/CastleEnv with a clean KitGallery open. The land is at a twelfth and the castle at a quarter of its size."""
    if unreal.EditorLevelLibrary.get_pie_worlds(False) or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("Stop PIE and save or close the open map first")
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() != "KitGallery":
        raise RuntimeError("Open KitGallery first")
    actors, folder, old = unreal.get_editor_subsystem(unreal.EditorActorSubsystem), "Gallery/CastleEnv", []
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path()) == folder:
            old.append(a)
        elif isinstance(a, unreal.StaticMeshActor):
            o, e = a.get_actor_bounds(False)
            if e.x < 100000 and abs(o.x - x) < 3000 + e.x and abs(o.y - (y - 1000)) < 4000 + e.y:
                raise RuntimeError("Gallery bay occupied by " + a.get_actor_label())
    for a in old:
        actors.destroy_actor(a)
    for name, dx, dy, dz, yaw, scale in (
            ("Castle", 0, -3900, 0, -90, .25), ("Land", 0, -600, 0, 0, .083), ("BankWall_A", -1500, 1300, 0, 0, 1), ("BankWall_B", -700, 1300, 0, 0, 1),
            ("Pier", 300, 1300, 0, 0, 1), ("GatePost", 1050, 1300, 550, 0, 1), ("ChainRing", 1450, 1300, 100, 0, 1), ("Threshold", 2000, 1100, 100, 90, .5),
            ("FoamRing", -1500, 2300, 5, 0, .8), ("FoamStrip", -300, 2300, 5, 0, .8), ("Water", 1500, 2500, 0, 0, .2)):
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x + dx, y + dy, z + dz), unreal.Rotator(yaw=yaw))
        a.set_actor_label("CastleEnv_" + name)
        a.set_folder_path(folder)
        a.static_mesh_component.set_static_mesh(unreal.load_asset(KIT + "/SM_GCE_" + name))
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
