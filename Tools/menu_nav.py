"""Pad and key navigation for menus: fills each menu's focus styles.

Menus (main menu, pause, host setup) are children of
/Game/BallMania/UI/WBP_MenuBase, which moves focus with the d-pad, left stick
and arrows and lights the focused control. A WBP_Button lights itself
(SetFocused) and needs nothing here. A plain sticker Button (only the gear) is lit by swapping in a
copy of its style whose Normal and Hovered brushes use the sticker's _Focus
texture (made by Tools/sticker_focus.py). Those copies are worked out here and
stored on each menu's class defaults (FocusNames / FocusStyles), so run
fill() again after adding a button to a menu or changing a button's sticker.

Run inside the editor's Python (MCP execute_python), not during Play In Editor:
    exec(open(r"G:/Documents/Projects/BallMania/Tools/menu_nav.py").read())
    await fill()
"""
import unreal

STYLE = "/Game/BallMania/UI/Style/"
MENUS = {
    "/Game/BallMania/UI/WBP_MainMenu": [],
    "/Game/BallMania/UI/WBP_Pause": [],
    # the game toggles' inner button ("Toggle") is lit by the host menu
    "/Game/BallMania/Lobby/WBP_HostMenu": ["/Game/BallMania/Lobby/WBP_GameToggle"],
}
SOUND = "/Game/BallMania/UI/WBP_SoundSettings"


async def _widgets(path, kinds):
    bp = unreal.load_asset(path)
    info = await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgets",
                           widgetBlueprint={"refPath": bp.get_path_name()})
    found = [unreal.find_object(None, w["widget"]["refPath"]) for w in info["widgets"]]
    return bp, [w for w in found if isinstance(w, kinds)]


def _focus_style(button):
    style = button.get_editor_property("widget_style")
    normal = style.get_editor_property("normal")
    focus = unreal.load_asset(STYLE + normal.get_editor_property("resource_object").get_name() + "_Focus")
    brush = unreal.SlateBrush()
    for key in ("draw_as", "margin", "image_size", "tint_color", "tiling", "mirroring", "image_type"):
        brush.set_editor_property(key, normal.get_editor_property(key))
    brush.set_editor_property("resource_object", focus)
    lit = unreal.ButtonStyle()
    for key in ("normal", "hovered", "pressed", "disabled", "normal_padding", "pressed_padding",
                "pressed_slate_sound", "hovered_slate_sound", "normal_foreground", "hovered_foreground",
                "pressed_foreground", "disabled_foreground"):
        lit.set_editor_property(key, style.get_editor_property(key))
    lit.set_editor_property("normal", brush)
    lit.set_editor_property("hovered", brush)
    return lit


async def fill():
    # sliders step with left and right on the pad and keys without first being "locked" by A
    sound, sliders = await _widgets(SOUND, unreal.Slider)
    for slider in sliders:
        slider.set_editor_property("requires_controller_lock", False)
        slider.set_editor_property("step_size", 0.05)
    unreal.BlueprintEditorLibrary.compile_blueprint(sound)
    unreal.EditorAssetLibrary.save_loaded_asset(sound)
    report = []
    for path, extra in MENUS.items():
        bp, buttons = await _widgets(path, unreal.Button)
        for other in extra:
            buttons += (await _widgets(other, unreal.Button))[1]
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        cdo = unreal.get_default_object(bp.generated_class())
        cdo.set_editor_property("FocusNames", [unreal.Name(b.get_name()) for b in buttons])
        cdo.set_editor_property("FocusStyles", [_focus_style(b) for b in buttons])
        unreal.EditorAssetLibrary.save_loaded_asset(bp)
        report.append("%s: %d buttons" % (path.split("/")[-1], len(buttons)))
    return report
