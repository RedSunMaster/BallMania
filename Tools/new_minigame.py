"""Create a new Ball Mania minigame. Run inside the Unreal Editor, not while playing.

In the Output Log, switch the command box to Python and enter:

    import sys; sys.path.append(r"<project folder>/Tools")
    from new_minigame import new_minigame
    new_minigame("BallRace", "BALL RACE", modules=["Timer"])

It makes the game mode, the map (a copy of the template) and the definition asset.
The game is left disabled; tick Enabled on its definition when it is ready to play.
See docs/minigame-framework.md.
"""
import unreal

ROOT = "/Game/BallMania/Minigames"
CORE = ROOT + "/Core"
TEMPLATE_MAP = ROOT + "/Template/Template"
MODULES = ("Elimination", "Score", "Timer")


def _class(path):
    return unreal.load_asset(path).generated_class()


def _add_modules(blueprint, modules):
    subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = subobjects.k2_gather_subobject_data_for_blueprint(blueprint)
    have = [str(library.get_variable_name(subobjects.k2_find_subobject_data_from_handle(h))) for h in handles]
    for module in modules:
        if module in have:
            continue
        params = unreal.AddNewSubobjectParams(
            parent_handle=handles[0],
            new_class=_class(CORE + "/BP_MGModule_" + module),
            blueprint_context=blueprint)
        handle, reason = subobjects.add_new_subobject(params)
        if not reason.is_empty():
            raise RuntimeError("could not add %s: %s" % (module, reason))
        subobjects.rename_subobject(handle, unreal.Text(module))


def _add_to_cook(map_path):
    # maps are only named as text, so the packaged game needs each one listed
    ini = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_config_dir()) + "DefaultGame.ini"
    section = "[/Script/UnrealEd.ProjectPackagingSettings]\n"
    line = '+MapsToCook=(FilePath="%s")\n' % map_path
    with open(ini, encoding="utf-8") as f:
        text = f.read()
    if line not in text:
        if section not in text:
            text += "\n" + section
        with open(ini, "w", encoding="utf-8") as f:
            f.write(text.replace(section, section + line))


def new_minigame(name, display_name, modules=("Elimination",), source_map=TEMPLATE_MAP):
    unknown = [m for m in modules if m not in MODULES]
    if unknown:
        raise ValueError("unknown modules %s; choose from %s" % (unknown, MODULES))
    assets = unreal.EditorAssetLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

    folder = "%s/%s" % (ROOT, name)
    mode_name = "BP_MG_%s_GM" % name
    map_path = "%s/%s" % (folder, name)
    definition_name = "DA_MG_%s" % name
    definition_folder = ROOT + "/Definitions"
    for path in (folder + "/" + mode_name, map_path, definition_folder + "/" + definition_name):
        if assets.does_asset_exist(path):
            raise RuntimeError(path + " already exists")

    definition_class = _class(CORE + "/BP_MinigameDefinition")
    factory = unreal.DataAssetFactory()
    factory.set_editor_property("data_asset_class", definition_class)
    definition = tools.create_asset(definition_name, definition_folder, definition_class, factory)
    for key, value in [("DisplayName", display_name), ("Tagline", ""), ("MapPath", map_path),
                       ("MinPlayers", 1), ("MaxPlayers", 12), ("Enabled", False),
                       ("AccentColour", unreal.LinearColor(0.1, 0.5, 1.0, 1.0))]:
        definition.set_editor_property(key, value)
    assets.save_loaded_asset(definition)

    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", _class(CORE + "/BP_Minigame_GM"))
    mode = tools.create_asset(mode_name, folder, unreal.Blueprint, factory)
    _add_modules(mode, modules)
    unreal.BlueprintEditorLibrary.compile_blueprint(mode)
    defaults = unreal.get_default_object(mode.generated_class())
    defaults.set_editor_property("Definition", definition)
    # games without elimination put a fallen ball back instead of knocking it out
    defaults.set_editor_property("bRespawnOnFall", "Elimination" not in modules)
    assets.save_loaded_asset(mode)

    assets.duplicate_asset(source_map, map_path)
    assets.save_asset(map_path, False)
    levels.load_level(map_path)
    editor.get_editor_world().get_world_settings().set_editor_property("default_game_mode", mode.generated_class())
    levels.save_current_level()
    _add_to_cook(map_path)

    unreal.log("Created %s. Edit %s and %s, then tick Enabled." % (name, map_path, definition_name))
    return mode, definition
