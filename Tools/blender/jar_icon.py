"""HUD icon for a collected cookie jar: the board's biscuit crock (Tools/blender/assets/biscuit.py) rendered flat in the
sticker style of T_CookieShard (thick dark-purple rim, stepped cel light). From the project root:

    & G:/Programs/Blender/blender.exe -b --python-exit-code 1 -P Tools/blender/jar_icon.py

Blender builds the crock, lid and filling and hands their triangles to system Python (Pillow, NumPy), which writes
Imports/Board/Shards/T_BoardJar_256.png, T_BoardJar_512.png and JarPreview.png (24 and 48 px on white and dark pills).
Import with Tools/cookie_shard_import.py (it brings in T_BoardJar as /Game/BallMania/UI/Style/T_BoardJar).
"""
from pathlib import Path
import json, subprocess, sys, tempfile

HERE = Path(__file__).resolve()
OUT = HERE.parents[2] / "Imports/Board/Shards"
INK = "#2a193f"
# sRGB of the crock's engine materials (MI_Kit_BoardRim, BoardRed, BoardYellow, JarCookie, JarChip, BoardIcon), with
# the glass drawn as a pale blue behind the cookies
PALETTE = dict(Cream="eae5da", Berry="f33035", Honey="ffcb27", Biscuit="d9a35e", Cocoa="453027", Milk="ffffff",
               Glass="cfeefa")
LID_Z = 1.68     # BP_BoardJar puts the lid 168 cm up


def triangles():
    import biscuit
    out = {}
    for name, fn, dz in [("crock", biscuit.body, 0.0), ("lid", biscuit.lid, LID_Z), ("fill", biscuit.filling, 0.0)]:
        for obj in fn():
            me = obj.data
            me.calc_loop_triangles()
            for t in me.loop_triangles:
                slot = me.materials[t.material_index].name.split(".")[0]
                slot = "Biscuit" if slot == "Dough" else slot
                layer = "glass" if slot == "Glass" else "solid"
                out.setdefault(layer, []).append(([[v.co.x, v.co.y, v.co.z + dz] for v in
                                                   (me.vertices[i] for i in t.vertices)], slot))
    return out


def render(tris, angle=0.42, tilt=1.2, scale=300, size=1100, palette=None):
    palette = palette or PALETTE
    import numpy as np
    from math import sin, cos
    from PIL import Image, ImageColor
    a, b, c, d = cos(angle), sin(angle), cos(tilt), sin(tilt)
    view = np.array([[a, -b, 0], [-b * c, -a * c, -d], [-b * d, -a * d, c]])
    im = np.zeros((size, size, 4), np.uint8)
    depth = np.full(im.shape[:2], -np.inf)
    for verts, slot in tris:
        p, q, r = np.array(verts) @ view.T * scale + [size / 2, size * 0.85, 0]
        u, v = q - p, r - p
        normal = np.cross(u, v)
        if normal[2] >= -1e-7:
            continue
        x, y = np.floor(np.minimum.reduce([p, q, r])[:2]).astype(int)
        X, Y = np.ceil(np.maximum.reduce([p, q, r])[:2]).astype(int)
        j, i = np.mgrid[y:Y, x:X]
        s = ((i - p[0]) * v[1] - (j - p[1]) * v[0]) / normal[2]
        t = ((j - p[1]) * u[0] - (i - p[0]) * u[1]) / normal[2]
        z = p[2] + u[2] * s + v[2] * t
        sub = depth[y:Y, x:X]
        mask = (s >= -1e-7) & (t >= -1e-7) & (s + t <= 1.0000001) & (z > sub)
        sub[mask] = z[mask]
        light = -normal @ [-.5, -.65, .58] / np.linalg.norm(normal)
        rgb = np.array(ImageColor.getrgb("#" + palette[slot]))
        im[y:Y, x:X][mask] = [*np.minimum(255, rgb * (1.07 if light > .75 else .94 if light > .28 else .76)), 255]
    return Image.fromarray(im)


def draw(data):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    glass, solid = render(data["glass"]), render(data["solid"])
    pic = glass.copy()
    pic.alpha_composite(solid)
    pen = ImageDraw.Draw(pic)
    # a glass shine, as on the board's jar
    box = glass.getbbox()
    gx, gy = box[0] + (box[2] - box[0]) * 0.2, box[1] + (box[3] - box[1]) * 0.28
    pen.rounded_rectangle((gx, gy, gx + 34, gy + 190), 17, "#ffffff")
    pic = pic.crop(pic.getbbox())
    icon = Image.new("RGBA", (1024, 1024))
    w = round(pic.width * 860 / pic.height)
    small = pic.resize((w, 860), Image.Resampling.LANCZOS)
    icon.paste(small, (512 - w // 2, 82), small)
    alpha = icon.getchannel("A").point(lambda n: 255 if n > 128 else 0)
    rim = Image.new("RGBA", icon.size, INK)
    rim.putalpha(alpha.resize((256, 256)).filter(ImageFilter.MaxFilter(19)).resize(icon.size))
    rim.alpha_composite(icon)
    for n in [256, 512]:
        rim.resize((n, n), Image.Resampling.LANCZOS).save(OUT / f"T_BoardJar_{n}.png")
    sheet = Image.new("RGB", (960, 200), "#796393")
    pen = ImageDraw.Draw(sheet)
    for i, s in enumerate([24, 48, 24, 48]):
        x = 120 + 240 * i
        pen.rounded_rectangle((x - 88, 60, x + 88, 140), 40, "white" if i < 2 else INK)
        ic = rim.resize((s, s), Image.Resampling.LANCZOS)
        sheet.paste(ic, (x - 24 - s // 2, 100 - s // 2), ic)
        pen.text((x + 22, 100), "2", font=ImageFont.truetype("arialbd.ttf", round(s * .75)),
                 fill=INK if i < 2 else "white", anchor="mm")
    sheet.save(OUT / "JarPreview.png")


if __name__ == "__main__":
    if "bpy" in sys.modules:
        sys.path.insert(0, str(HERE.parent))
        sys.path.insert(0, str(HERE.parent / "assets"))
        import kit_lib as kit
        kit.reset_scene()
        data = triangles()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "jar.json"
            path.write_text(json.dumps(data))
            subprocess.run(["python", str(HERE), str(path)], check=True)
    else:
        draw(json.loads(Path(sys.argv[1]).read_text()))
