"""Makes the focus look of each button sticker: Imports/UI/T_Sticker_<Colour>_Focus.png.

The hover sticker (a lighter fill) with its white rim turned sun yellow and thickened, so the button a gamepad or
the keyboard is on stands out clearly. Import with Tools/sticker_focus.py's import_focus() in the editor.
Run outside the editor:  python Tools/sticker_focus.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "Imports", "UI")
COLOURS = ["Blue", "Green", "Orange", "Pink", "Purple", "Slate", "Gear"]
RIM = (255, 200, 30)


def make():
    from PIL import Image, ImageChops, ImageFilter
    for c in COLOURS:
        base = Image.open(os.path.join(SRC, "T_Sticker_%s_Hover.png" % c)).convert("RGBA")
        normal = Image.open(os.path.join(SRC, "T_Sticker_%s.png" % c)).convert("RGBA")
        r, g, b, a = normal.split()
        # the rim is the white ring round the edge: near-white, opaque, and near the outline (so a white icon
        # inside, like the gear, stays white)
        opaque = Image.eval(a, lambda v: 255 if v > 200 else 0)
        band = ImageChops.subtract(opaque, opaque.filter(ImageFilter.MinFilter(41)))
        white = Image.eval(ImageChops.darker(ImageChops.darker(r, g), b), lambda v: 255 if v > 235 else 0)
        rim = ImageChops.darker(white, band)
        # thickened inward by a few pixels, so the yellow ring is bolder than the white one
        ring = ImageChops.darker(rim.filter(ImageFilter.MaxFilter(7)), opaque)
        out = base.copy()
        yellow = Image.new("RGBA", base.size, RIM + (255,))
        out.paste(yellow, (0, 0), ring)
        out.save(os.path.join(SRC, "T_Sticker_%s_Focus.png" % c))
        print("wrote T_Sticker_%s_Focus.png" % c)


def import_focus():
    """In the editor: import the focus textures beside the others in UI/Style, copying T_Sticker_Blue_Hover's settings."""
    import unreal
    ref = unreal.load_asset("/Game/BallMania/UI/Style/T_Sticker_Blue_Hover")
    tasks = []
    for c in COLOURS:
        t = unreal.AssetImportTask()
        t.filename = os.path.join(SRC, "T_Sticker_%s_Focus.png" % c)
        t.destination_path = "/Game/BallMania/UI/Style"
        t.replace_existing = True
        t.automated = True
        t.save = False
        tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for c in COLOURS:
        tex = unreal.load_asset("/Game/BallMania/UI/Style/T_Sticker_%s_Focus" % c)
        for p in ("compression_settings", "lod_group", "mip_gen_settings", "srgb", "filter", "never_stream"):
            tex.set_editor_property(p, ref.get_editor_property(p))
        unreal.EditorAssetLibrary.save_loaded_asset(tex)


if __name__ == "__main__":
    make()
