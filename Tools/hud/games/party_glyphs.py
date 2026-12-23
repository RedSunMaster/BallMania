"""The ruler for Rock Paper Stampede's bar and the mole for Mole in One's, made as glyphs.py makes its own: python Tools/hud/games/party_glyphs.py draws it,
--import (editor open, UE_MCP_URL set) brings it in as a UI texture with mips."""
import math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Tools"))


def ruler(d):
    """A chunky ruler lying corner to corner, with its marks cut out of one edge"""
    from rps_icons import CLEAR, polygon
    a = math.radians(-45)
    at = lambda x, y: (128 + x * math.cos(a) - y * math.sin(a), 128 + x * math.sin(a) + y * math.cos(a))
    box = lambda x0, y0, x1, y1, *c: polygon(d, [at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1)], *c)
    box(-138, -46, 138, 46)
    for i, x in enumerate((-96, -48, 0, 48, 96)):
        box(x - 9, -50, x + 9, 6 if i % 2 else -10, CLEAR)


def mole(d):
    """The golden mole looking out of its mound: ears, eyes, a big nose and two teeth"""
    from rps_icons import CLEAR, circle, polygon
    circle(d, 62, 66, 26); circle(d, 194, 66, 26)
    circle(d, 128, 112, 88)
    d.rectangle([v * 4 for v in (40, 112, 216, 206)], "white")
    circle(d, 92, 94, 15, CLEAR); circle(d, 164, 94, 15, CLEAR)
    d.ellipse([v * 4 for v in (92, 118, 164, 166)], CLEAR)
    d.rectangle([v * 4 for v in (108, 176, 148, 204)], CLEAR)
    d.rectangle([v * 4 for v in (125, 176, 131, 204)], "white")
    d.rounded_rectangle([v * 4 for v in (6, 200, 250, 246)], 23 * 4, "white")
    d.line([(20 * 4, 202 * 4), (236 * 4, 202 * 4)], CLEAR, 8 * 4)


def icecrack(d):
    """A slab of ice split in two by a jagged crack, with a chip coming off"""
    from rps_icons import polygon
    polygon(d, [(12, 92), (52, 48), (128, 48), (104, 92), (134, 120), (96, 160), (118, 208), (54, 208), (12, 168)])
    polygon(d, [(158, 48), (212, 48), (244, 92), (244, 164), (206, 208), (148, 208), (126, 162), (166, 120), (134, 90)])
    polygon(d, [(120, 226), (138, 218), (150, 240), (128, 246)])


if __name__ == "__main__":
    if "--import" in sys.argv:
        import hud_frame_wire as w
        for name in [a for a in sys.argv[1:] if a != "--import"]:       # by name: python party_glyphs.py --import Mole
            print(w.mcp.py("""import unreal as u
t = u.AssetImportTask()
for k, v in dict(filename='%s/Imports/UI/T_UI_NAMEGlyph.png', destination_path='/Game/BallMania/UI', automated=True, replace_existing=True, save=False).items():
    t.set_editor_property(k, v)
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
a = u.load_asset('/Game/BallMania/UI/T_UI_NAMEGlyph')
b = u.load_asset('/Game/BallMania/UI/T_UI_SeatGlyph')
for k in ('compression_settings', 'lod_group', 'mip_gen_settings'):
    a.set_editor_property(k, b.get_editor_property(k))
str((u.EditorAssetLibrary.save_loaded_asset(a), a.blueprint_get_size_x()))""".replace("NAME", name) % ROOT.as_posix()))
    else:
        from rps_icons import canvas, save
        from PIL import ImageDraw
        for name, f in dict(Ruler=ruler, Mole=mole, IceCrack=icecrack).items():
            im = canvas()
            f(ImageDraw.Draw(im))
            save(im, "T_UI_%sGlyph" % name)
