"""Turn the Input Prompts Pack into Ball Mania's key and button icons.

Run outside the editor, with the pack's unzipped `Source` folder:

    python Tools/prompt_icons.py <pack>/Source

Takes one style per device (keyboard `Alt`, PlayStation and Xbox `Alt 2`: the
dark keys that match the UI's ink colour), trims each icon to its drawing so a
wide key is as tall as a square one, and adds the white sticker border that
keeps a dark key readable over a dark level. Writes PNGs to
`Imports/UI/Prompts/<Device>/`; `Tools/prompt_icons_import.py` imports them.
"""
import os
import re
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SETS = [
    # folder in the pack, output folder, prefix, pattern giving the icon's name
    ("Keyboard_Mouse/Alt", "Keyboard", "T_Key_", r"^T_(.+?)(?:_Key_Dark)?_Key_Alt$"),
    ("P5Gamepad/Alt 2", "PlayStation", "T_PS_", r"^T_P5_(.+?)_?Alt_2$"),
    ("XGamepad/Alt 2", "Xbox", "T_Xbox_", r"^T_X_(.+?)_Alt_2$"),
]
# files the pack misnames: its name -> ours
RENAME = {
    "T_3_Key_Alt-1": "4",
    "T_Keyboard_R_Key_Alt": "Greater",
    "T_Keyboard_R_Key_Alt-1": "Less",
    "T_X_Share_Alt_2": "View",
    "T_X_Share_Alt_2-1": "Share",
}
BORDER = 6   # sticker border, in pixels of the 128 pixel source
SS = 4       # supersampling for a smooth border edge


def sticker(im):
    """Trim to the drawing and put a white border round it."""
    im = im.convert("RGBA")
    box = im.split()[3].point(lambda a: 255 if a > 8 else 0).getbbox()
    im = im.crop(box)
    pad = BORDER + 2
    canvas = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    canvas.alpha_composite(im, (pad, pad))
    alpha = canvas.split()[3]
    big = alpha.resize((canvas.width * SS, canvas.height * SS), Image.LANCZOS)
    big = big.point(lambda a: 255 if a > 96 else 0)
    # a blur and a low threshold grow the shape by a round border
    big = big.filter(ImageFilter.GaussianBlur(BORDER * SS * 0.55))
    big = big.point(lambda a: 255 if a > 26 else 0)
    grown = big.resize(canvas.size, Image.LANCZOS)
    grown = ImageChops.lighter(grown, alpha)
    out = Image.new("RGBA", canvas.size, (255, 255, 255, 0))
    out.putalpha(grown)
    out.alpha_composite(canvas)
    return out


def label_box(im):
    """Bounds of the white lettering on a dark key."""
    grey = im.convert("L").point(lambda v: 255 if v > 150 else 0)
    solid = im.split()[3].point(lambda a: 255 if a > 200 else 0)
    return ImageChops.multiply(grey, solid).getbbox()


def wide_enter(folder):
    """The pack's Enter keys are L-shaped or tall. This one is wide and low like
    Shift: the Tab key with its lettering swapped for the Enter key's."""
    key = Image.open(os.path.join(folder, "T_Tab_Key_Alt.png")).convert("RGBA")
    enter = Image.open(os.path.join(folder, "T_Enter_Key_Alt.png")).convert("RGBA")
    old = label_box(key)
    face = key.getpixel((old[0] - 6, (old[1] + old[3]) // 2))
    key.paste(face, (old[0] - 2, old[1] - 2, old[2] + 2, old[3] + 2))
    word = enter.crop(label_box(enter))
    key.paste(word, ((old[0] + old[2] - word.width) // 2, (old[1] + old[3] - word.height) // 2))
    return key


def mouse_look(folder):
    """The pack's plain mouse is a dark blob at hint size, and its move-the-mouse
    icons have hairline arrows. This one is the mouse with its white wheel, bold
    button lines and a solid arrow each side: move the mouse to look."""
    mouse = Image.open(os.path.join(folder, "T_Mouse_Middle_Key_Alt.png")).convert("RGBA")
    ink = mouse.getpixel((mouse.width // 2, mouse.height * 3 // 4))
    body = mouse.split()[3].point(lambda a: 255 if a > 200 else 0)
    dark = mouse.convert("L").point(lambda v: 255 if v < 90 else 0)
    lines = Image.new("L", mouse.size, 0)
    draw = ImageDraw.Draw(lines)
    draw.line((0, 60, mouse.width, 60), fill=255, width=5)
    draw.line((mouse.width // 2, 0, mouse.width // 2, 60), fill=255, width=5)
    lines = ImageChops.multiply(lines, ImageChops.multiply(body, dark))
    # keep the lines off the mouse's edge, where they would notch the outline
    lines = ImageChops.multiply(lines, body.filter(ImageFilter.MinFilter(13)))
    mouse.paste((150, 145, 175, 255), (0, 0), lines)
    side = 46
    out = Image.new("RGBA", (mouse.width + side * 2, mouse.height), (0, 0, 0, 0))
    out.alpha_composite(mouse, (side, 0))
    draw = ImageDraw.Draw(out)
    mid, half = 64, 24
    draw.polygon([(48, mid - half), (48, mid + half), (18, mid)], fill=ink)
    right = out.width - 1
    draw.polygon([(right - 48, mid - half), (right - 48, mid + half), (right - 18, mid)], fill=ink)
    return out


def main(source, dest):
    total = 0
    for folder, device, prefix, pattern in SETS:
        out_dir = os.path.join(dest, device)
        os.makedirs(out_dir, exist_ok=True)
        for name in sorted(os.listdir(os.path.join(source, folder))):
            base, ext = os.path.splitext(name)
            if ext.lower() != ".png" or "Sprite" in base:
                continue
            match = re.match(pattern, base)
            if base in RENAME:
                icon_name = RENAME[base]
            elif base.endswith("-1") or not match:
                continue  # the "-1" files left are outline copies of the stick clicks
            else:
                icon_name = match.group(1)
            icon = sticker(Image.open(os.path.join(source, folder, name)))
            icon.save(os.path.join(out_dir, prefix + icon_name + ".png"))
            total += 1
    made = sticker(wide_enter(os.path.join(source, "Keyboard_Mouse/Alt")))
    made.save(os.path.join(dest, "Keyboard", "T_Key_Enter_Wide.png"))
    made = sticker(mouse_look(os.path.join(source, "Keyboard_Mouse/Alt")))
    made.save(os.path.join(dest, "Keyboard", "T_Key_Mouse_Look.png"))
    print(total + 2, "icons written to", dest)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    main(sys.argv[1], os.path.join(here, "..", "Imports", "UI", "Prompts"))
