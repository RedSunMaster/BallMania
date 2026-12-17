"""Pill stickers for buttons and small strips: Imports/UI/T_Pill_<Colour>[_Hover|_Down|_Focus].png.

The square stickers (T_Sticker_*) are 9-slice boxes: on a button shorter than their two corners the corners get
squashed and the ends come out as pointed ovals. A pill has half-circle ends at any size, as long as its brush is
drawn as a Box with margins left/right 0.25, top/bottom 0, and an image size of (2h, h) for a widget h high:
the ends are then exactly h/2 wide, and only the straight middle stretches. The ends are blunted
superellipse halves (END), not half-circles, which read as pointed on a long tilted button. apply() in the editor sets that up.

Same look as the stickers: a 12 px white rim (at 144 px high), the sticker's fill colours, a soft purple shadow
below (longer on hover, shorter when pressed). Focus is the hover pill with a thicker sun-yellow rim.

Run outside the editor:  python Tools/pill_stickers.py
In the editor:           exec(open(r"G:/Documents/Projects/BallMania/Tools/pill_stickers.py").read()); import_pills()
then, for the widgets:   await apply()
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"G:/Documents/Projects/BallMania/Tools"
SRC = os.path.join(HERE, "..", "Imports", "UI")
FILLS = {
    "Blue": ((47, 123, 255), (92, 152, 255), (38, 100, 209)),
    "Green": ((23, 178, 106), (74, 194, 138), (18, 145, 86)),
    "Orange": ((255, 149, 0), (255, 172, 56), (209, 122, 0)),
    "Pink": ((255, 61, 127), (255, 103, 155), (209, 50, 104)),
    "Purple": ((139, 92, 246), (164, 127, 247), (113, 75, 201)),
    "Slate": ((69, 74, 92), (109, 113, 127), (56, 60, 75)),
    "White": ((250, 250, 255), None, None),
}
RIM = (255, 200, 30)
SHADOW = (30, 10, 40)
W, H = 288, 144          # 2:1, so (2h, h) image sizes keep the ends round
SS = 4                   # drawn 4x and scaled down, for smooth edges


END = 2.8                # end shape: 2 is a half-circle, higher is blunter. Richard found 2 too pointy (17 Dec 2026)


def _mask(box):
    """Coverage of a pill in box (x0, y0, x1, y1): straight sides, ends that are superellipse halves
    |dx/r|^END + |dy/r|^END <= 1, drawn 4x and scaled down for smooth edges."""
    import numpy as np
    from PIL import Image
    x0, y0, x1, y1 = box
    xs = (np.arange(W * SS) + 0.5) / SS
    ys = (np.arange(H * SS) + 0.5) / SS
    X, Y = np.meshgrid(xs, ys)
    r = (y1 - y0) / 2
    cy = (y0 + y1) / 2
    dx = np.where(X < x0 + r, x0 + r - X, np.where(X > x1 - r, X - (x1 - r), 0))
    inside = (np.abs(dx) / r) ** END + (np.abs(Y - cy) / r) ** END <= 1
    return Image.fromarray((inside * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)


def _one(fill, shadow_dy, shadow_blur, shadow_alpha, rim=(255, 255, 255), rim_width=12):
    from PIL import Image, ImageFilter
    shadow = _mask((6, 6 + shadow_dy, W - 6, 126 + shadow_dy)).filter(ImageFilter.GaussianBlur(shadow_blur))
    out = Image.new("RGBA", (W, H), SHADOW + (0,))
    out.putalpha(shadow.point(lambda v: int(v * shadow_alpha)))
    for colour, inset in ((rim, 0), (fill, rim_width)):
        layer = Image.new("RGBA", (W, H), colour + (0,))
        layer.putalpha(_mask((6 + inset, 6 + inset, W - 6 - inset, 126 - inset)))
        out.alpha_composite(layer)
    return out


def make():
    for name, (normal, hover, down) in FILLS.items():
        _one(normal, 7, 4, 0.40).save(os.path.join(SRC, "T_Pill_%s.png" % name))
        if hover:
            _one(hover, 9, 5, 0.42).save(os.path.join(SRC, "T_Pill_%s_Hover.png" % name))
            _one(down, 3, 3, 0.25).save(os.path.join(SRC, "T_Pill_%s_Down.png" % name))
            _one(hover, 9, 5, 0.42, rim=RIM, rim_width=15).save(os.path.join(SRC, "T_Pill_%s_Focus.png" % name))
        print("wrote T_Pill_%s" % name)


def _names():
    for name, (normal, hover, down) in FILLS.items():
        yield "T_Pill_" + name
        if hover:
            for v in ("_Hover", "_Down", "_Focus"):
                yield "T_Pill_" + name + v


def import_pills():
    """In the editor: import into UI/Style with the stickers' texture settings."""
    import unreal
    ref = unreal.load_asset("/Game/BallMania/UI/Style/T_Sticker_Blue_Hover")
    tasks = []
    for n in _names():
        t = unreal.AssetImportTask()
        t.filename = os.path.join(SRC, n + ".png")
        t.destination_path = "/Game/BallMania/UI/Style"
        t.replace_existing = True
        t.automated = True
        t.save = False
        tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for n in _names():
        tex = unreal.load_asset("/Game/BallMania/UI/Style/" + n)
        for p in ("compression_settings", "lod_group", "mip_gen_settings", "srgb", "filter", "never_stream"):
            tex.set_editor_property(p, ref.get_editor_property(p))
        unreal.EditorAssetLibrary.save_loaded_asset(tex)


def pill_brush(texture, height):
    """A brush that draws `texture` (a T_Pill_*) as a pill for a widget `height` high."""
    import unreal
    b = unreal.SlateBrush()
    b.set_editor_property("resource_object", texture)
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.BOX)
    b.set_editor_property("margin", unreal.Margin(0.25, 0.0, 0.25, 0.0))
    b.set_editor_property("image_size", unreal.Vector2D(height * 2, height))
    return b


# Menu buttons: every UMG Button on a T_Sticker_* (not the gear) becomes a pill. Its height is its SizeBox's height.
BUTTON_MENUS = [
    "/Game/BallMania/UI/WBP_MainMenu", "/Game/BallMania/UI/WBP_Pause",
    "/Game/BallMania/Lobby/WBP_HostMenu", "/Game/BallMania/Lobby/WBP_GameToggle",
]
# One-line strips drawn by a Border. Their height comes from their content, so it was measured in play
# (widget.get_desired_size() in a PIE world): change it here if a strip's font or padding changes.
STRIPS = {
    "/Game/BallMania/Lobby/WBP_Ready": {"PromptCard": 96},
    "/Game/BallMania/Lobby/WBP_Lobby": {"HintCard": 88, "SummaryCard": 112},
    "/Game/BallMania/Lobby/WBP_StationPrompt": {"PromptCard": 93},
    "/Game/BallMania/Customise/WBP_Customise": {"Done": 69, "PrimaryChip": 72, "SecondaryChip": 72},
}


def _pill_for(texture):
    """T_Sticker_Blue_Hover -> T_Pill_Blue_Hover, or None if there's no pill for it."""
    import unreal
    if texture is None or not texture.get_name().startswith("T_Sticker_"):
        return None
    path = "/Game/BallMania/UI/Style/" + texture.get_name().replace("T_Sticker_", "T_Pill_")
    return unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None


async def apply():
    import unreal
    report = []
    for path in BUTTON_MENUS + list(STRIPS):
        bp = unreal.load_asset(path)
        info = await call_tool("UMGEditor.WidgetBlueprintEditorSubsystem.GetWidgets",
                               widgetBlueprint={"refPath": bp.get_path_name()})
        for w in info["widgets"]:
            o = unreal.find_object(None, w["widget"]["refPath"])
            if isinstance(o, unreal.Button) and path in BUTTON_MENUS:
                box = o.get_parent()
                if not isinstance(box, unreal.SizeBox) or _pill_for(
                        o.get_editor_property("widget_style").get_editor_property("normal")
                        .get_editor_property("resource_object")) is None:
                    continue
                h = box.get_editor_property("height_override")
                style = o.get_editor_property("widget_style")
                for state in ("normal", "hovered", "pressed", "disabled"):
                    tex = _pill_for(style.get_editor_property(state).get_editor_property("resource_object"))
                    if tex:
                        style.set_editor_property(state, pill_brush(tex, h))
                o.set_editor_property("widget_style", style)
                report.append("%s.%s button h=%d" % (path.split("/")[-1], o.get_name(), h))
            elif isinstance(o, unreal.Border) and o.get_name() in STRIPS.get(path, {}):
                h = STRIPS[path][o.get_name()]
                tex = _pill_for(o.get_editor_property("background").get_editor_property("resource_object"))
                if tex is None:
                    continue
                o.set_editor_property("background", pill_brush(tex, h))
                # the round ends take h/2 each side: keep the words clear of them
                pad = o.get_editor_property("padding")
                side = max(pad.left, pad.right, round(h * 0.5) + 8)
                o.set_editor_property("padding", unreal.Margin(side, pad.top, side, pad.bottom))
                report.append("%s.%s strip h=%d side=%d" % (path.split("/")[-1], o.get_name(), h, side))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return report


if __name__ == "__main__":
    try:
        import unreal  # noqa: F401  (inside the editor: only define the functions)
    except ImportError:
        make()
