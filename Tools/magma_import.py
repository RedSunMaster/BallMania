"""Make the Magma Foundry board's materials and import its kit meshes. Run in the editor after
build_kit.py -- magma:

    exec(open("G:/Documents/Projects/BallMania/Tools/magma_import.py").read()); await import_magma()

Safe to run again: materials are updated and meshes reimported. See docs/board-game.md.
"""
import asyncio
import json
import unreal

KIT = "/Game/BallMania/Art/Stylised/Kit"
ROOT = "G:/Documents/Projects/BallMania/Imports/Meshes/Kit/"

# name: (linear colour, variation, glow strength, roughness[, glow colour]). Dusk lighting: rock glows a touch so the
# sides away from the low sun don't go black; lava and crystals carry the light.
COLOURS = {
    "MagmaSteam": ((0.55, 0.5, 0.58), 0.12, 0.35, 1.0, (0.8, 0.55, 0.6)),
    "MagmaBasalt": ((0.062, 0.056, 0.07), 0.16, 0.12, 0.95),
    "MagmaBasaltDark": ((0.034, 0.03, 0.04), 0.14, 0.1, 0.95),
    "MagmaAsh": ((0.12, 0.108, 0.115), 0.18, 0.12, 1.0),
    "MagmaPath": ((0.26, 0.21, 0.17), 0.12, 0.12, 1.0),
    "MagmaSand": ((0.035, 0.032, 0.038), 0.12, 0.08, 0.9),
    "MagmaScorch": ((0.16, 0.045, 0.02), 0.25, 0.5, 1.0, (0.9, 0.12, 0.01)),
    "MagmaLava": ((0.35, 0.04, 0.005), 0.18, 1.6, 1.0, (1.0, 0.13, 0.003)),
    "MagmaLavaHot": ((0.5, 0.12, 0.01), 0.15, 2.2, 1.0, (1.0, 0.26, 0.008)),
    "MagmaCrust": ((0.04, 0.025, 0.025), 0.2, 0.6, 1.0, (0.5, 0.06, 0.0)),
    "MagmaWater": ((0.012, 0.11, 0.15), 0.08, 0.05, 0.75),
    "MagmaSeaMid": ((0.022, 0.2, 0.22), 0.08, 0.06, 0.75),
    "MagmaShallow": ((0.04, 0.3, 0.3), 0.1, 0.08, 0.75),
    "MagmaFoam": ((0.85, 0.9, 0.92), 0.05, 0.25, 0.9),
    "MagmaStone": ((0.16, 0.14, 0.13), 0.15, 0.12, 1.0),
    "MagmaStoneDark": ((0.07, 0.06, 0.06), 0.15, 0.1, 1.0),
    "MagmaSandstone": ((0.62, 0.38, 0.12), 0.12, 0.12, 0.9),
    "MagmaSandstoneDark": ((0.36, 0.19, 0.06), 0.12, 0.1, 0.9),
    "MagmaGlow": ((1.0, 0.3, 0.02), 0.0, 3.0, 1.0, (1.0, 0.25, 0.01)),
    "MagmaCrystal": ((0.5, 0.06, 0.01), 0.1, 1.4, 0.4, (1.0, 0.14, 0.005)),
    "MagmaTotem": ((0.24, 0.17, 0.12), 0.15, 0.12, 1.0),
    "MagmaTotemDark": ((0.1, 0.07, 0.05), 0.15, 0.1, 1.0),
    "MagmaGear": ((0.07, 0.065, 0.07), 0.1, 0.1, 0.6),
    "MagmaWood": ((0.3, 0.15, 0.06), 0.15, 0.1, 1.0),
    "MagmaWoodDark": ((0.13, 0.065, 0.03), 0.15, 0.08, 1.0),
    "MagmaRope": ((0.5, 0.36, 0.17), 0.1, 0.1, 1.0),
    "MagmaCharred": ((0.025, 0.02, 0.02), 0.1, 0.05, 1.0),
    "MagmaEmber": ((0.5, 0.06, 0.01), 0.1, 1.8, 1.0, (1.0, 0.15, 0.005)),
    "MagmaLeaf": ((0.05, 0.13, 0.035), 0.15, 0.1, 1.0),
    "MagmaLeafTip": ((0.2, 0.16, 0.03), 0.12, 0.1, 1.0),
    "MagmaBerry": ((0.55, 0.03, 0.02), 0.05, 0.35, 0.8),
    "MagmaGrass": ((0.2, 0.17, 0.05), 0.15, 0.1, 1.0),
    "MagmaGrassTip": ((0.45, 0.3, 0.06), 0.1, 0.15, 1.0),
    "MagmaBush": ((0.03, 0.08, 0.035), 0.15, 0.1, 1.0),
    "MagmaBushLight": ((0.06, 0.14, 0.05), 0.15, 0.12, 1.0),
    "BoardBlue": ((0.03, 0.22, 1.0), 0.05, 0.6, 0.6),
    "BoardRed": ((0.9, 0.03, 0.035), 0.05, 0.5, 0.6),
    "BoardYellow": ((1.0, 0.6, 0.02), 0.05, 0.55, 0.6),
    "BoardPurple": ((0.36, 0.05, 0.85), 0.05, 0.6, 0.6),
    "BoardGreen": ((0.04, 0.65, 0.14), 0.05, 0.5, 0.6),
    "BoardRim": ((0.82, 0.78, 0.7), 0.06, 0.15, 0.8),
    "BoardIcon": ((1.0, 1.0, 1.0), 0.0, 0.5, 0.6),
    "BoardCheckDark": ((0.02, 0.02, 0.025), 0.03, 0.05, 0.7),
    "BoardOrange": ((1.0, 0.25, 0.015), 0.05, 0.55, 0.6),
    "BoardCharcoal": ((0.03, 0.022, 0.025), 0.05, 0.15, 0.6, (0.6, 0.05, 0.0)),
    "BoardCyan": ((0.02, 0.55, 0.8), 0.05, 0.6, 0.6),
    "BoardBrown": ((0.16, 0.06, 0.025), 0.05, 0.3, 0.6, (0.5, 0.12, 0.02)),
    "JarGlass": ((0.42, 0.68, 0.8), 0.04, 0.4, 0.2),
    "JarGlassDark": ((0.2, 0.4, 0.5), 0.04, 0.3, 0.2),
    "JarCookie": ((0.55, 0.3, 0.09), 0.12, 0.3, 0.9),
    "JarChip": ((0.06, 0.03, 0.02), 0.05, 0.05, 0.8),
    "MagmaIron": ((0.09, 0.09, 0.1), 0.08, 0.1, 0.45),
    "MagmaIronDark": ((0.035, 0.035, 0.04), 0.08, 0.08, 0.5),
    "MagmaSinter": ((0.6, 0.53, 0.4), 0.14, 0.15, 1.0),
    "MagmaSinterDark": ((0.32, 0.27, 0.21), 0.14, 0.12, 1.0),
    "MagmaCrystalBlue": ((0.05, 0.22, 0.6), 0.1, 1.6, 0.4, (0.12, 0.5, 1.0)),
}
BEAM = "/Game/BallMania/Board/Materials/M_Board_Beam"
BISCUIT = ["SM_Board_BiscuitFill", "SM_Board_BiscuitCrock", "SM_Board_BiscuitLid", "SM_Board_CookieHalo"]
NO_COLLISION = BISCUIT + ["SM_Magma_StartArch", "SM_Board_DieGold", "SM_Board_DieSilver", "SM_Board_PlayerDie", "SM_Board_CookieJar", "SM_Board_JarBeam", "SM_Magma_MineCart",
                "SM_Magma_Track", "SM_Magma_TunnelArch", "SM_Magma_Crucible", "SM_Magma_Ingots",
                "SM_Magma_CrystalBig", "SM_Magma_CrystalBlue", "SM_Magma_RockArch", "SM_Magma_Lava", "SM_Magma_Sea", "SM_Magma_Foam", "SM_Magma_Fern", "SM_Magma_Grass",
                "SM_Magma_Shrub", "SM_Magma_Pebbles", "SM_Magma_Trophy", "SM_Magma_Crystal", "SM_Magma_SeaStack",
                "SM_Magma_Gear_Large", "SM_Magma_Gear_Small"] + ["SM_Board_Space_" + c for c in
                                                                ("Blue", "Red", "Yellow", "Purple", "Green",
                                                                 "Orange", "Charcoal", "Cyan", "Brown", "Loss", "Blank")]
COMPLEX = ["SM_Magma_Terrain"]   # collide with the faces themselves


def magma_meshes():
    manifest = json.load(open(ROOT + "manifest.json"))
    return [n for n in manifest if n.startswith("SM_Magma_") or n.startswith("SM_Board_")]


def _instance(name):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = "%s/MI_Kit_%s" % (KIT, name)
    mi = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(
        "MI_Kit_" + name, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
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


def make_beam():
    """The cookie jar's column of light: unlit, additive, both sides, gold fading out 14 m up its mesh."""
    lib, mel, E = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal
    if lib.does_asset_exist(BEAM):
        lib.delete_asset(BEAM)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_Board_Beam", BEAM.rsplit("/", 1)[0], unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property("two_sided", True)

    def node(cls, x, y):
        return mel.create_material_expression(mat, cls, x, y)

    wp = node(E.MaterialExpressionWorldPosition, -1200, 0)
    op = node(E.MaterialExpressionObjectPositionWS, -1200, 150)
    sub = node(E.MaterialExpressionSubtract, -1000, 50)
    mel.connect_material_expressions(wp, "", sub, "A")
    mel.connect_material_expressions(op, "", sub, "B")
    mask = node(E.MaterialExpressionComponentMask, -850, 50)
    for c, on in (("r", False), ("g", False), ("b", True)):
        mask.set_editor_property(c, on)
    mel.connect_material_expressions(sub, "", mask, "")
    div = node(E.MaterialExpressionDivide, -700, 50)
    div.set_editor_property("const_b", 1400.0)
    mel.connect_material_expressions(mask, "", div, "A")
    one = node(E.MaterialExpressionOneMinus, -550, 50)
    mel.connect_material_expressions(div, "", one, "")
    sat = node(E.MaterialExpressionSaturate, -420, 50)
    mel.connect_material_expressions(one, "", sat, "")
    sq = node(E.MaterialExpressionMultiply, -300, 50)
    mel.connect_material_expressions(sat, "", sq, "A")
    mel.connect_material_expressions(sat, "", sq, "B")
    col = node(E.MaterialExpressionConstant3Vector, -300, -150)
    col.set_editor_property("constant", unreal.LinearColor(1.0, 0.62, 0.15, 1.0))
    out = node(E.MaterialExpressionMultiply, -150, 0)
    mel.connect_material_expressions(col, "", out, "A")
    mel.connect_material_expressions(sq, "", out, "B")
    gain = node(E.MaterialExpressionMultiply, 0, 0)
    gain.set_editor_property("const_b", 0.9)
    mel.connect_material_expressions(out, "", gain, "A")
    mel.connect_material_property(gain, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    lib.save_loaded_asset(mat)
    return mat


def bakery_glass():
    path = "/Game/BallMania/Board/Materials/M_BakeryGlass"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_BakeryGlass", "/Game/BallMania/Board/Materials", unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    lib = unreal.MaterialEditingLibrary
    colour = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
    colour.set_editor_property("constant", unreal.LinearColor(.48, .84, 1.0, 1))
    edge = lib.create_material_expression(mat, unreal.MaterialExpressionFresnel, -300, 180)
    edge.set_editor_property("exponent", 2.2)
    edge.set_editor_property("base_reflect_fraction", .14)
    lib.connect_material_property(colour, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.connect_material_property(edge, "", unreal.MaterialProperty.MP_OPACITY)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat, False)


async def import_magma(names=None):
    if names and set(names).intersection(BISCUIT):
        bakery_glass()
    if not names or not set(names).issubset(BISCUIT):
        make_materials()
    if not unreal.EditorAssetLibrary.does_asset_exist(BEAM):
        make_beam()
    manifest = json.load(open(ROOT + "manifest.json"))
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    done = []
    for name in names or magma_meshes():
        await call_tool("EditorToolset.StaticMeshToolset.ImportFile", folderPath=KIT, assetName=name,
                        sourceFile=ROOT + name + ".fbx", bImportMaterials=False, bImportTextures=False,
                        bRecomputeNormals=False, bReplaceExisting=True, bSave=False)
        mesh = unreal.load_asset("%s/%s" % (KIT, name))
        for slot, material in manifest[name]["slots"].items():
            idx = mesh.get_material_index(slot)
            if idx >= 0:
                mesh.set_material(idx, unreal.load_asset(material))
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


def jar_light(name, beam=False):
    """Soft locator meshes. Keep depth testing and a single front surface."""
    E, lib = unreal, unreal.MaterialEditingLibrary
    folder = "/Game/BallMania/Board/Materials"
    path = folder + "/" + name
    if E.EditorAssetLibrary.does_asset_exist(path):
        mat = E.load_asset(path)
        lib.delete_all_material_expressions(mat)
    else:
        mat = E.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, E.Material, E.MaterialFactoryNew())
    mat.set_editor_property("shading_model", E.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("blend_mode", E.BlendMode.BLEND_TRANSLUCENT)
    create = lambda cls,x,y: lib.create_material_expression(mat, cls, x, y)
    colour = create(E.MaterialExpressionConstant3Vector,-230,-200)
    colour.set_editor_property("constant", E.LinearColor(1.7, .68, .045, 1))
    lib.connect_material_property(colour, "", E.MaterialProperty.MP_EMISSIVE_COLOR)
    args = {"Clock":create(E.MaterialExpressionTime,-780,350)}
    if beam:
        args.update(Position=create(E.MaterialExpressionWorldPosition,-780,-100),
                    Centre=create(E.MaterialExpressionObjectPositionWS,-780,0),
                    Facing=create(E.MaterialExpressionCameraVectorWS,-780,100))
        code = """
            float h=saturate(0.5+(Position.z-Centre.z)/1820.0);
            float n=saturate(dot(normalize(Position.xy-Centre.xy), Facing.xy));
            float fade=smoothstep(0.0,0.16,h)*(1-smoothstep(.14,.92,h));
            return (.57+.065*sin(Clock*2.4))*n*n*n*fade;
        """
    else:
        args.update(Coord=create(E.MaterialExpressionTextureCoordinate,-780,0))
        code = """
            float d=length(Coord-.5)*2;
            float wave=sin(Clock*2.4);
            float r=d-.615-.012*wave;
            float halo=.49*exp(-r*r*35)+.41*exp(-r*r*1250);
            return halo*smoothstep(.50,.595,d)*(1-smoothstep(.88,1,d))*(.92+.08*wave);
        """
    opacity=create(E.MaterialExpressionCustom,-340,100)
    pins=[]
    for arg in args:
        pin=E.CustomInput()
        pin.set_editor_property("input_name", arg)
        pins.append(pin)
    opacity.set_editor_property("inputs",pins)
    opacity.set_editor_property("code",code)
    for arg, node in args.items():
        assert lib.connect_material_expressions(node,"",opacity,arg)
    assert lib.connect_material_property(opacity,"",E.MaterialProperty.MP_OPACITY)
    lib.recompile_material(mat)
    E.EditorAssetLibrary.save_loaded_asset(mat,False)
    return mat
