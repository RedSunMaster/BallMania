"""Import the Kenney key and button icons made by `prompt_icons_kenney.py`, and
point the controller's icon lookup at the new ones.

Run in the editor's Python (MCP execute_python), with Play In Editor stopped:

    exec(open(r"G:/Documents/Projects/BallMania/Tools/prompt_icons_kenney_import.py").read())
    import_all()          # textures, saved
    await repoint()       # BP_PlayerController_Base.KeyIcon: move, look, Xbox pause

(Top-level `await` only works when this file's text is the execute_python
content, not through exec; see docs/unreal/editor-scripting.md. Either paste
the file as the script and append the two calls, or exec it and run
`import_all()` in one call and `await repoint()` in the next.)

import_all() imports every PNG under `Imports/UI/PromptsKenney/<Device>/` to
`/Game/BallMania/UI/Prompts/<Device>/` under the same name, **replacing the old
texture in place**, so everything that already uses an icon (KeyIcon,
WBP_MainMenu's hint images) shows the new one with no repointing. Eight names
are new (T_Key_WASD, T_Key_Arrows, T_PS_L_Move, T_PS_R_Move, T_Xbox_L_Move,
T_Xbox_R_Move, T_Xbox_Menu, T_PS_Dpad); repoint() wires up the three actions
that should use them. Texture settings match `prompt_icons_import.py`.

The old icons are still in git (Content/BallMania/UI/Prompts and
Imports/UI/Prompts) if the swap is rolled back.
"""
import os

import unreal

SOURCE = os.path.join(unreal.Paths.project_dir(), "Imports", "UI", "PromptsKenney")
DEST = "/Game/BallMania/UI/Prompts"
PC = "/Game/BallMania/Core/Engine/BP_PlayerController_Base"
P = DEST + "/"


def _guard():
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Play In Editor is running: stop it before importing icons or changing the controller")


def import_all():
    _guard()
    tasks = []
    for device in sorted(os.listdir(SOURCE)):
        folder = os.path.join(SOURCE, device)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if not name.lower().endswith(".png"):
                continue
            task = unreal.AssetImportTask()
            task.filename = os.path.join(folder, name).replace("\\", "/")
            task.destination_path = DEST + "/" + device
            task.destination_name = os.path.splitext(name)[0]
            task.automated = True
            task.replace_existing = True
            task.save = False
            tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    done, report = 0, []
    for task in tasks:
        path = task.destination_path + "/" + task.destination_name
        texture = unreal.load_asset(path)
        if texture is None:
            unreal.log_warning("prompt icon not imported: " + path)
            report.append("MISSING " + path)
            continue
        texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        # drawn at 34 to 60 px from a 256 px tall canvas, so they need mips
        texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
        texture.set_editor_property("never_stream", True)
        texture.set_editor_property("srgb", True)
        unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
        report.append("%s %dx%d" % (path, texture.blueprint_get_size_x(), texture.blueprint_get_size_y()))
        done += 1
    return "%d of %d icons imported to %s\n%s" % (done, len(tasks), DEST, "\n".join(report))


def _tex(path):
    """A texture reference as the DSL writes it."""
    name = path.rsplit("/", 1)[1]
    return '"%s%s.%s"' % (P, path, name)


async def _read_keyicon():
    last = None
    for scope in ("KeyIcon", "Functions/KeyIcon", None):
        try:
            args = {"assetPath": PC}
            if scope:
                args["scope"] = scope
            r = await call_tool("BlueprintToolsets.BlueprintDslToolset.Read", **args)
        except Exception as e:      # a wrong scope name: try the next
            last = e
            continue
        if "(fn `KeyIcon`" in r["dsl"]:
            return scope, r
    raise RuntimeError("could not read KeyIcon from %s (%s)" % (PC, last))


def _branch(dsl, action, following):
    """The text of KeyIcon's branch for `action`, up to the next action's test."""
    start = dsl.index('Action "%s")' % action)
    end = dsl.index('Action "%s")' % following, start)
    return dsl[start:end]


async def repoint():
    """move -> WASD / left stick with arrows; look -> right stick with arrows (spin keeps
    the plain stick); pause on Xbox -> the Menu button (it had no icon)."""
    _guard()
    scope, r = await _read_keyicon()
    dsl = r["dsl"]
    swaps = [
        ("move", "tabnext", [
            (_tex("Keyboard/T_Key_W"), _tex("Keyboard/T_Key_WASD")),
            (_tex("PlayStation/T_PS_L"), _tex("PlayStation/T_PS_L_Move")),
            (_tex("Xbox/T_Xbox_L"), _tex("Xbox/T_Xbox_L_Move")),
        ]),
        ("look", "move", [
            (_tex("PlayStation/T_PS_R"), _tex("PlayStation/T_PS_R_Move")),
            (_tex("Xbox/T_Xbox_R"), _tex("Xbox/T_Xbox_R_Move")),
        ]),
        ("pause", "next", [
            (_tex("PlayStation/T_PS_Options") + " null", _tex("PlayStation/T_PS_Options") + " " + _tex("Xbox/T_Xbox_Menu")),
        ]),
    ]
    edits, notes = [], []
    for action, following, pairs in swaps:
        old = _branch(dsl, action, following)
        new = old
        for a, b in pairs:
            if b in new:
                notes.append("%s: already %s" % (action, b))
            elif new.count(a) != 1:
                notes.append("%s: expected one %s, found %d; left alone" % (action, a, new.count(a)))
            else:
                new = new.replace(a, b)
        if new != old:
            edits.append({"oldString": old, "newString": new})
    if not edits:
        return "KeyIcon: nothing to change\n" + "\n".join(notes)
    args = {"assetPath": PC, "revision": r["revision"], "edits": edits}
    if scope:
        args["scope"] = scope
    e = await call_tool("BlueprintToolsets.BlueprintDslToolset.Edit", **args)
    bp = unreal.load_asset(PC)
    c = await call_tool("BlueprintToolsets.BlueprintToolset.CompileBlueprint", blueprint=bp)
    saved = unreal.EditorAssetLibrary.save_loaded_asset(bp)
    # read back: an Edit can parse and still mean something else
    _, after = await _read_keyicon()
    check = [t for t in ("T_Key_WASD", "T_PS_L_Move", "T_Xbox_L_Move", "T_PS_R_Move", "T_Xbox_R_Move", "T_Xbox_Menu")
             if t not in after["dsl"]]
    return "KeyIcon: %d branches edited, warnings %s, compile %s, saved %s, missing after edit %s\n%s" % (
        len(edits), e["warnings"], c, saved, check, "\n".join(notes))
