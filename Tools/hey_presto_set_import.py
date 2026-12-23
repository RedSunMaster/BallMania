"""Import the Hey Presto theatre, and rebuild its KitGallery group. Editor only, never during play:

    exec(open("G:/Documents/Projects/BallMania/Tools/hey_presto_set_import.py").read()); await import_set()
    exec(open("G:/Documents/Projects/BallMania/Tools/hey_presto_set_import.py").read()); gallery()      # KitGallery open

Exec it, don't import it: it needs the editor script's own call_tool. It makes two small materials and the 27
SM_Presto_ meshes with their MI_Kit_Presto materials, saves only those by name, and stops if any other kit material changed.
"""
import json
import unreal as u

ROOT = "G:/Documents/Projects/BallMania/"
KIT = "/Game/BallMania/Art/Stylised/Kit/"
HP = "/Game/BallMania/Minigames/HeyPresto/"
MODULES = ("presto_stage", "presto_house")
GLOW, HOUSE = HP + "M_HP_LampGlow", HP + "M_HP_HouseDark"
HOUSE_BLUE = (.16, .17, .42)            # the sky light picks this up as the house's dim ambient colour
SCALARS = ("Variation", "EmissiveStrength", "Roughness", "VariationScale")
VECTORS = ("Color", "EmissiveColor")


def _idle():
    if u.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop play first")


def _material(path, **props):
    """The material, emptied so a rerun rebuilds it. Only ever used on the two materials above."""
    lib = u.MaterialEditingLibrary
    if u.EditorAssetLibrary.does_asset_exist(path):
        m = u.load_asset(path)
        lib.delete_all_material_expressions(m)
    else:
        folder, name = path.rsplit("/", 1)
        m = u.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, u.Material, u.MaterialFactoryNew())
    m.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
    for k, v in props.items():
        m.set_editor_property(k, v)
    return m


def make_materials():
    lib = u.MaterialEditingLibrary
    # the fan of light a footlight throws over the boards: strongest at the lamp, gone 1.9 m on and at its two sides
    m = _material(GLOW, blend_mode=u.BlendMode.BLEND_ADDITIVE)
    where = lib.create_material_expression(m, u.MaterialExpressionWorldPosition, -900, 0)
    local = lib.create_material_expression(m, u.MaterialExpressionTransformPosition, -700, 0)
    local.set_editor_property("transform_source_type", u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    local.set_editor_property("transform_type", u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    fan = lib.create_material_expression(m, u.MaterialExpressionCustom, -400, 0)
    fan.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT3)
    pin = u.CustomInput()
    pin.set_editor_property("input_name", "P")
    fan.set_editor_property("inputs", [pin])
    fan.set_editor_property("code", "float away = saturate(P.y / 190.0);\n"
                                    "float side = saturate(1.0 - abs(P.x) / (16.0 + 59.0 * away));\n"
                                    "return float3(1.0, 0.62, 0.22) * 1.6 * (1.0 - away) * (1.0 - away) * min(2.0 * side, 1.0);")
    links = [lib.connect_material_expressions(where, "", local, ""), lib.connect_material_expressions(local, "", fan, "P"),
             lib.connect_material_property(fan, "", u.MaterialProperty.MP_EMISSIVE_COLOR)]
    lib.recompile_material(m)
    # what lies outside the house: one flat dim blue
    h = _material(HOUSE, two_sided=True)
    c = lib.create_material_expression(h, u.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", u.LinearColor(*HOUSE_BLUE, 1))
    links.append(lib.connect_material_property(c, "", u.MaterialProperty.MP_EMISSIVE_COLOR))
    lib.recompile_material(h)
    if not all(links):
        raise RuntimeError("A material pin didn't connect: %s" % links)
    for x in (m, h):
        u.EditorAssetLibrary.save_loaded_asset(x)


def kit_settings():
    """Every kit material instance's colours and numbers, except this set's own."""
    lib, out = u.MaterialEditingLibrary, {}
    for path in u.EditorAssetLibrary.list_assets(KIT, recursive=False):
        name = path.rsplit(".", 1)[-1]
        if not name.startswith("MI_Kit_") or name.startswith("MI_Kit_Presto"):
            continue
        mi = u.load_asset(path)
        if isinstance(mi, u.MaterialInstanceConstant):
            v = [lib.get_material_instance_vector_parameter_value(mi, k) for k in VECTORS]
            out[name] = [[round(x, 5) for x in (c.r, c.g, c.b, c.a)] for c in v] + \
                        [round(lib.get_material_instance_scalar_parameter_value(mi, k), 5) for k in SCALARS]
    return out


async def import_set():
    _idle()
    kit = {"call_tool": call_tool}
    exec(open(ROOT + "Tools/kit_import.py", encoding="utf-8").read(), kit)
    names = [n for mod in MODULES for n in kit["module_meshes"](mod)]
    colours = [c for mod in MODULES for c in kit["module_data"](mod)["EXTRA_COLOURS"]]
    stray = [n for n in names if not n.startswith("SM_Presto_")] + [c for c in colours if not c.startswith("Presto")]
    if stray or len(names) != 27:
        raise RuntimeError("Not only this set's own names: %s, %d meshes" % (stray, len(names)))
    before = kit_settings()
    make_materials()
    done = await kit["import_kit"](*MODULES)
    after = kit_settings()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    manifest = json.load(open(ROOT + "Imports/Meshes/Kit/manifest.json"))
    meshes, bad = u.get_editor_subsystem(u.StaticMeshEditorSubsystem), []
    for n in done:
        m = u.load_asset(KIT + n)
        # an import during somebody else's play session can give a mesh with no sections and no error
        if m.get_num_sections(0) != len(manifest[n]["slots"]) or meshes.get_nanite_settings(m).enabled:
            bad.append((n, m.get_num_sections(0), len(manifest[n]["slots"])))
    report = dict(imported=len(done), kit_materials_compared=len(before), other_materials_changed=changed, bad_meshes=bad)
    if changed or bad or len(done) != 27:
        raise RuntimeError(json.dumps(report))
    return report


GALLERY_X, GALLERY_Y, GALLERY_Z = 236000, 6200, 1500


def gallery():
    """Rebuild only Gallery/Presto, with a clean KitGallery open. The house shell is left out: it would hide the rest."""
    _idle()
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if world.get_path_name() != KIT + "KitGallery.KitGallery" or u.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("Open KitGallery with nothing unsaved")
    actors, folder = u.get_editor_subsystem(u.EditorActorSubsystem), "Gallery/Presto"
    old = []
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path()) == folder:
            old.append(a)
        else:
            p = a.get_actor_location()
            if abs(p.x - GALLERY_X) < 4500 and abs(p.y - GALLERY_Y) < 3500 and not isinstance(a, u.Light):
                raise RuntimeError("Gallery bay taken by %s" % a.get_actor_label())
    rows = [("Floor", 0, 0, 0, 1), ("Pit", 0, 0, 0, 1), ("PitWater", 0, 0, -100, 1), ("TrapWater", 560, 90, -100, 1), ("TrapWater", -560, 90, -100, 1),
            ("Footlight", 0, -650, 0, 1), ("LampGlow", 0, -650, 0, 1), ("Backdrop", 0, 815, 0, 1), ("Drape_L", 0, 760, 0, 1), ("Drape_R", 0, 760, 0, 1),
            ("Swags", 0, 745, 0, 1), ("Header", 0, 770, 0, 1), ("Column", 1310, 745, 0, 1), ("Column", -1310, 745, 0, 1),
            ("Hat", 900, -250, 0, 1), ("Wand", 700, -350, 0, 1), ("CardHeart", -250, 350, 0, 1), ("CardDiamond", -85, 350, 0, 1), ("CardSpade", 85, 350, 0, 1),
            ("CardClub", 250, 350, 0, 1), ("RopePost", -900, -250, 0, 1), ("RopeSpan", -900, -250, 0, 1), ("RopePost", -700, -250, 0, 1),
            ("Steps", 2400, -400, 0, 1), ("Balustrade", 2400, 200, 0, 1), ("Pillar", 2900, 200, 0, 1), ("SeatRow", -2500, -300, 0, 1),
            ("Balcony_L", -1000, 1800, 0, 1), ("Balcony_R", 1000, 1800, 0, 1)]
    meshes = {k: u.load_asset(KIT + "SM_Presto_" + k) for k, *_ in rows}
    if not all(meshes.values()):
        raise RuntimeError("Import the set first")
    for a in old:
        actors.destroy_actor(a)
    for k, x, y, z, s in rows:
        a = actors.spawn_actor_from_class(u.StaticMeshActor, u.Vector(GALLERY_X + x, GALLERY_Y + y, GALLERY_Z + z))
        a.static_mesh_component.set_static_mesh(meshes[k])
        a.set_actor_scale3d(u.Vector(s, s, s))
        a.set_folder_path(folder)
        a.set_actor_label("Presto_" + k)
    return len(rows), u.EditorLoadingAndSavingUtils.save_packages([world.get_outer()], False)
