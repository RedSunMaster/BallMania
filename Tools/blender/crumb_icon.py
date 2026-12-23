"""HUD icon for crumbs, the board's small currency: a pile of three SM_Board_CookieShard_Crumb lumps
(Tools/blender/assets/cookie_shards.py) drawn flat in the sticker style of the other icons (thick dark-purple rim,
stepped cel light, jar_icon.render). From the project root:

    & G:/Programs/Blender/blender.exe -b --python-exit-code 1 -P Tools/blender/crumb_icon.py

Writes Imports/Board/Shards/T_BoardCrumbs_256.png, T_BoardCrumbs_512.png and CrumbPreview.png (24 and 48 px on white
and dark pills). Import with Tools/cookie_shard_import.py (/Game/BallMania/UI/Style/T_BoardCrumbs).
"""
from pathlib import Path
from math import cos, sin, radians
import json, subprocess, sys, tempfile

HERE = Path(__file__).resolve()
OUT = HERE.parents[2] / "Imports/Board/Shards"
INK = "#2a193f"
PALETTE = dict(Dough="ffb745", Toast="c05a20", Break="ffda83", Chocolate="401b24", Glaze="874036")
# three crumbs: (x, y, z, yaw, tilt about x, scale), in metres of the crumb's own units
# drawn back to front, each with its own thin ink line so the three read apart at 24 px
PILE = [(-0.036, 0.01, 0.0, 20, 8, 0.95), (0.04, 0.02, 0.0, 115, -6, 0.9), (0.002, -0.012, 0.042, 250, 26, 0.85)]


def triangles():
    import cookie_shards
    piece = [p for p in cookie_shards.PIECES if p[0] == "Crumb"][0]
    obj = cookie_shards.build(piece)
    me = obj.data
    me.calc_loop_triangles()
    out = []
    for x, y, z, yaw, tilt, s in PILE:
        out.append([])
        cy, sy, ct, st = cos(radians(yaw)), sin(radians(yaw)), cos(radians(tilt)), sin(radians(tilt))
        for t in me.loop_triangles:
            vs = []
            for i in t.vertices:
                vx, vy, vz = (c * s for c in me.vertices[i].co)
                vy, vz = vy * ct - vz * st, vy * st + vz * ct
                vx, vy = vx * cy - vy * sy, vx * sy + vy * cy
                vs.append([vx + x, vy + y, vz + z])
            out[-1].append((vs, me.materials[t.material_index].name.split(".")[0]))
    return out


def draw(tris):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    sys.path.insert(0, str(HERE.parent))
    from jar_icon import render
    pic = Image.new("RGBA", (1100, 1100))
    for crumb in tris:
        one = render(crumb, angle=0.3, tilt=1.12, scale=3600, palette=PALETTE)
        line = Image.new("RGBA", one.size, INK)
        line.putalpha(one.getchannel("A").filter(ImageFilter.MaxFilter(9)))
        pic.alpha_composite(line)
        pic.alpha_composite(one)
    pic = pic.crop(pic.getbbox())
    icon = Image.new("RGBA", (1024, 1024))
    w = min(880, round(pic.width * 820 / pic.height))
    h = round(pic.height * w / pic.width)
    small = pic.resize((w, h), Image.Resampling.LANCZOS)
    icon.paste(small, (512 - w // 2, 512 - h // 2), small)
    alpha = icon.getchannel("A").point(lambda n: 255 if n > 128 else 0)
    rim = Image.new("RGBA", icon.size, INK)
    rim.putalpha(alpha.resize((256, 256)).filter(ImageFilter.MaxFilter(19)).resize(icon.size))
    rim.alpha_composite(icon)
    for n in [256, 512]:
        rim.resize((n, n), Image.Resampling.LANCZOS).save(OUT / f"T_BoardCrumbs_{n}.png")
    sheet = Image.new("RGB", (960, 200), "#796393")
    pen = ImageDraw.Draw(sheet)
    for i, s in enumerate([24, 48, 24, 48]):
        x = 120 + 240 * i
        pen.rounded_rectangle((x - 88, 60, x + 88, 140), 40, "white" if i < 2 else INK)
        ic = rim.resize((s, s), Image.Resampling.LANCZOS)
        sheet.paste(ic, (x - 24 - s // 2, 100 - s // 2), ic)
        pen.text((x + 22, 100), "15", font=ImageFont.truetype("arialbd.ttf", round(s * .75)),
                 fill=INK if i < 2 else "white", anchor="mm")
    sheet.save(OUT / "CrumbPreview.png")


if __name__ == "__main__":
    if "bpy" in sys.modules:
        sys.path.insert(0, str(HERE.parent))
        sys.path.insert(0, str(HERE.parent / "assets"))
        import kit_lib as kit
        kit.reset_scene()
        sys.modules["cookie_shards"] = None
        del sys.modules["cookie_shards"]
        import cookie_shards
        cookie_shards.kit = kit
        data = triangles()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "crumbs.json"
            path.write_text(json.dumps(data))
            subprocess.run(["python", str(HERE), str(path)], check=True)
    else:
        draw(json.loads(Path(sys.argv[1]).read_text()))
