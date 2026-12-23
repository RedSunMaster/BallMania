"""Draw the white meter icons the games need (tinted by the frame): python Tools/hud/games/glyphs.py
Then python Tools/hud/games/glyphs.py --import (editor open, UE_MCP_URL set) brings them in as UI textures with mips."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Tools"))
from rps_icons import CLEAR, canvas, circle, polygon, save
from PIL import ImageDraw


def bomb(d):
    circle(d, 112, 154, 88)
    polygon(d, [(146, 62), (172, 47), (196, 90), (170, 105)])
    d.arc([v * 4 for v in (158, 14, 234, 90)], 190, 330, "white", 14 * 4)
    polygon(d, [(228 + x, 60 + y) for x, y in ((0, -30), (8, -9), (28, 0), (8, 9), (0, 30), (-8, 9), (-28, 0), (-8, -9))])
    d.arc([v * 4 for v in (50, 92, 174, 216)], 180, 250, CLEAR, 13 * 4)


def zombie(d):
    """A round head with uneven eyes, a stitched brow and two teeth: the game's ball zombies"""
    circle(d, 128, 132, 108)
    circle(d, 88, 122, 31, CLEAR); circle(d, 94, 127, 11)
    circle(d, 170, 118, 21, CLEAR); circle(d, 166, 121, 8)
    d.rounded_rectangle([v * 4 for v in (74, 172, 184, 206)], 16 * 4, CLEAR)
    polygon(d, [(96, 170), (118, 170), (107, 192)]); polygon(d, [(142, 208), (164, 208), (153, 186)])
    d.line([(112 * 4, 62 * 4), (172 * 4, 50 * 4)], CLEAR, 8 * 4)
    for x in (126, 142, 158):
        d.line([((x - 3) * 4, (40 + (158 - x) / 6) * 4), ((x + 3) * 4, (66 + (158 - x) / 6) * 4)], CLEAR, 7 * 4)


def gate(d):
    """A timber gate with a hole to roll through"""
    for x in (30, 82, 134, 186):
        polygon(d, [(x, 60), (x + 20, 34), (x + 40, 60), (x + 40, 232), (x, 232)])
    polygon(d, [(14, 84), (242, 84), (242, 108), (14, 108)])
    circle(d, 128, 178, 52, CLEAR)
    d.rectangle([v * 4 for v in (76, 178, 180, 236)], CLEAR)


def ringdrop(d):
    """A platform losing its outer ring"""
    d.ellipse([v * 4 for v in (62, 34, 194, 104)], "white")
    d.arc([v * 4 for v in (14, 62, 242, 178)], 0, 360, "white", 20 * 4)
    d.ellipse([v * 4 for v in (50, 44, 206, 126)], CLEAR)
    d.ellipse([v * 4 for v in (62, 34, 194, 104)], "white")
    for x in (58, 128, 198):
        polygon(d, [(x - 22, 200), (x + 22, 200), (x, 232)])


if __name__ == "__main__":
    for name, f in ({} if "--import" in sys.argv else dict(Bomb=bomb, Zombie=zombie, Gate=gate, RingDrop=ringdrop)).items():
        im = canvas()
        f(ImageDraw.Draw(im))
        save(im, "T_UI_%sGlyph" % name)
    if "--import" in sys.argv:
        from kit import mcp
        print(mcp.py("""import unreal as u
tools = u.AssetToolsHelpers.get_asset_tools()
out = []
for n in ('Bomb', 'Zombie', 'Gate', 'RingDrop'):
    t = u.AssetImportTask()
    for k, v in dict(filename='%s/Imports/UI/T_UI_' + n + 'Glyph.png', destination_path='/Game/BallMania/UI', automated=True, replace_existing=True, save=False).items():
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    a = u.load_asset('/Game/BallMania/UI/T_UI_' + n + 'Glyph')
    a.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_EDITOR_ICON)
    a.set_editor_property('lod_group', u.TextureGroup.TEXTUREGROUP_UI)
    a.set_editor_property('mip_gen_settings', u.TextureMipGenSettings.TMGS_SHARPEN0)
    out.append(u.EditorAssetLibrary.save_loaded_asset(a))
str(out)""".replace("%s", ROOT.as_posix())))
